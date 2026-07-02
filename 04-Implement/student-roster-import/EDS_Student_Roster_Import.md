# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0
# Đặc tả Kỹ thuật — Student Roster Import & Classification

| Field | Value |
|-------|-------|
| **Document ID** | `VTK-SCH-ROSTER-IMP-001` |
| **Version** | `1.3` |
| **Date** | `2026-06-27` |
| **Status** | `Draft` |
| **Document Owner** | `Team Development` |
| **Author** | `Antigravity / AI Agent` |
| **Reviewed by** | `[ ] Tech Lead — Pending` |
| **DPO Sign-off** | `[ ] Pending` |
| **Approved by** | `[ ] Principal Architect — Pending` |
| **Last Review** | `2026-06-27` |
| **Based on EDS** | `v2.0` |
| **Classification** | `Internal — Confidential` |

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-06-27 | Antigravity | Tạo tài liệu lần đầu cho tính năng Import Student Roster (UC-SCH-03) |
| 2026-06-27 | AI Agent | Align roster import EDS with VentourKids scope: add import batch model, clarify partial success policy, strengthen PII encryption/upload security, add duplicate detection, semantic error codes, audit requirements, and detailed authorization matrix. |
| 2026-06-27 | AI Agent | Update design for multi-class Excel import: normalize class names, auto classify into `school_classes`, upsert `students`, create `student_class_memberships`, and link students to tour roster through `booking_roster_students`. |
| 2026-06-27 | AI Agent | Add authoritative JPA entity relationship mapping for School, Booking, Student, SchoolClass, StudentClassMembership, RosterImportBatch and BookingRosterStudent; define LAZY loading, aggregate boundaries, cascade rules and persistence verification requirements. |

---

## 1. Tổng quan Module

> Module Student Roster Import cho phép đại diện trường học tải lên danh sách học sinh tham gia tour bằng file Excel/CSV. Một file có thể chứa nhiều học sinh thuộc nhiều lớp khác nhau. Hệ thống phải parse file, validate từng dòng, tự phân loại lớp, tạo/cập nhật student master, tạo membership học sinh-lớp theo năm học, và gắn học sinh vào roster của booking/tour.
>
> Module xử lý dữ liệu PII/Sensitive-PII gồm số định danh học sinh, số điện thoại phụ huynh, liên hệ khẩn cấp, ghi chú dị ứng/bệnh lý/nhu cầu đặc biệt. Vì vậy mọi xử lý phải tuân thủ least privilege, mã hóa trường nhạy cảm, audit và không ghi log dữ liệu nhạy cảm.

| Field | Value |
|-------|-------|
| **Module Name** | `Student Roster Import & Classification` |
| **Bounded Context** | `School / Booking & Operation` |
| **Feature / Use Case** | `UC-SCH-03 — Upload Student Roster` |
| **Data Classification** | `PII / Sensitive-PII` |
| **Compliance Scope** | `Vietnamese personal data protection principles / DPO verification required` |
| **Upstream Dependencies** | `Booking Module, Auth Module, School Module, Audit Module` |
| **Downstream Consumers** | `Operation Module, Attendance Module, Parent Linking, Notification Module, Tracking Visibility` |
| **MVP Policy** | `Partial success import with row-level validation errors` |
| **Classification Policy** | `Excel class_name → school_classes → students → student_class_memberships → booking_roster_students` |

### 1.1 MVP Scope

MVP scope bao gồm:

- School Representative imports roster for own school booking.
- One Excel/CSV file may contain students from multiple classes.
- System validates file template, extension, MIME type, file size, macro/formula risks, row-level required fields, duplicate rows, booking ownership and school ownership.
- System derives `schoolId` and `academicYear` from booking/tour context, not from untrusted file values.
- System normalizes `class_name`, finds or creates `school_classes` per school and academic year.
- System finds or creates `students` in the student master table.
- System creates or reuses `student_class_memberships` for the derived academic year.
- System creates `booking_roster_students` rows to link students, classes and the specific booking/tour roster.
- Valid rows may be imported while invalid rows are returned as row-level errors according to Partial Success policy.
- PII/Sensitive-PII fields are encrypted at rest and must never be logged.
- Original uploaded file is not retained after processing unless explicitly enabled by encrypted retention policy.
- Import results are auditable by import batch.
- Import events must not contain raw PII.

Out of MVP / future scope:

- Parent self-edit roster data.
- Auto-link parent accounts during import without explicit verification.
- Real-time roster collaboration.
- Storing original roster file without encrypted retention and DPO-approved policy.
- Auto-changing an existing student's class when a conflict is detected, unless a future `replaceExisting=true` import mode is explicitly approved.

---

## 2. Import Result Policy

Default MVP policy: `PARTIAL_SUCCESS`.

| Scenario | HTTP Status | Import Status | Persistence Behavior |
|----------|-------------|---------------|----------------------|
| All rows valid | `201 Created` | `SUCCESS` | Persist all rows, classes, student master records, memberships and booking roster links |
| Some valid, some invalid | `200 OK` | `PARTIAL_SUCCESS` | Persist valid rows only; reject invalid rows |
| All rows invalid | `400 Bad Request` | `FAILED` | Persist no student rows; store failed batch if audit requires |
| File-level validation fails | `400 Bad Request` or `413 Payload Too Large` | `FAILED` | Persist no student rows |
| Unauthorized booking access | `403 Forbidden` | `REJECTED` | Persist no student rows; audit denied attempt |
| Class conflict on existing student | `200 OK` or `400 Bad Request` depending on row mix | `PARTIAL_SUCCESS` or `FAILED` | Reject conflicting row; do not move student automatically in MVP |

Rules:

- Valid rows are persisted.
- Invalid rows are not persisted.
- Row-level errors must include `rowNumber`, `field`, `code`, and safe message.
- Error messages must not include raw PII values.
- Partial success response must include per-class summary for successfully imported rows.
- File-level errors stop processing before row persistence.

---

## 3. Multi-Class Import Classification Policy

### 3.1 Processing pipeline

```text
Excel / CSV file
  ↓
RosterImportBatch created
  ↓
FileUploadSecurityValidator
  ↓
RosterTemplateValidator
  ↓
Streaming parser reads rows
  ↓
Row validation and normalization
  ↓
Normalize class_name
  ↓
Find or create SchoolClass
  ↓
Find or create Student master record
  ↓
Create/reuse StudentClassMembership
  ↓
Create BookingRosterStudent link
  ↓
Update import counts, class summary, audit log, domain event
```

### 3.2 Class normalization

`class_name` from the uploaded file is not trusted as-is. The system must normalize it before lookup.

Recommended normalization:

```java
String normalizeClassName(String rawClassName) {
    return rawClassName == null ? null : rawClassName.trim()
        .toLowerCase(Locale.ROOT)
        .replaceAll("\\s+", "")
        .replace("–", "-")
        .replace("—", "-");
}
```

MVP rule:

- `class_name` is required.
- Lookup key: `school_id + academic_year + normalized_class_name`.
- If class does not exist and class name is valid, create a new `school_classes` record.
- If class name is missing or invalid, reject row with `ROSTER_CLASS_NAME_REQUIRED` or `ROSTER_INVALID_CLASS_NAME`.

### 3.3 Student master lookup / upsert

`students` stores the school-level student master record. It must not store tour-specific roster data such as row number, import batch, or tour authorization status.

Lookup priority:

1. `school_id + student_internal_code` if `student_internal_code` is provided.
2. `school_id + identity_number_hash` if `identity_number` is provided.
3. Fallback composite: `school_id + normalized_full_name + dob + parent_phone_hash`.

MVP behavior:

- If no matching student is found: create a new student master record.
- If a matching student is found: reuse the existing student record and update only safe non-conflicting fields if policy allows.
- Do not overwrite encrypted identity/phone fields silently if the new value conflicts with existing identity data.
- Reject duplicate students within the same file or same booking roster.

### 3.4 Student-class membership policy

`student_class_memberships` represents class membership by academic year.

Rules:

- Unique key: `student_id + academic_year` for a single active class per student per academic year, or `student_id + class_id + academic_year` if historical/multiple membership is allowed.
- MVP recommendation: one active class per student per school academic year.
- If the student already belongs to the same class/year: reuse membership.
- If the student belongs to another class in the same academic year: reject row with `ROSTER_STUDENT_CLASS_CONFLICT` unless a future replace mode is explicitly enabled.

### 3.5 Booking roster link policy

`booking_roster_students` links a student to a specific booking/tour roster.

Rules:

- Unique key: `booking_id + student_id`.
- Store `class_id` as the class snapshot used for this booking.
- Store tour-specific parent/contact/medical notes if they are collected for this trip.
- Do not use `students.class_name`; class belongs to `school_classes` and membership belongs to `student_class_memberships`.

---

## 4. Ma trận Truy vết (Traceability Matrix)

| Requirement ID | Loại (BR/ADR/US) | Mô tả yêu cầu | Thành phần Code | Compliance Target | ADR liên quan |
|----------------|------------------|---------------|-----------------|-------------------|---------------|
| UC-SCH-03 | User Story | Upload Student Roster | `RosterController.importRoster()` | Bảo mật PII | ADR-001 |
| BR-ROSTER-01 | Business Rule | Only authorized School Representative can import roster for own school booking | `RosterAuthorizationService` | Least privilege | ADR-003 |
| BR-ROSTER-02 | Business Rule | File must match approved roster template | `RosterTemplateValidator` | Data integrity | ADR-002 |
| BR-ROSTER-03 | Business Rule | PII/Sensitive-PII must be encrypted and masked | `RosterEncryptionService`, `Student`, `BookingRosterStudent` | Privacy by design | ADR-001 |
| BR-ROSTER-04 | Business Rule | Duplicate student rows must be detected | `RosterDuplicateDetector` | Data quality | ADR-004 |
| BR-ROSTER-05 | Business Rule | Import result must be auditable by batch | `RosterImportBatch`, `AuditLogService` | Accountability | ADR-005 |
| BR-ROSTER-06 | Business Rule | Uploaded files must be validated and temporary files removed | `FileUploadSecurityValidator` | Upload security | ADR-006 |
| BR-ROSTER-07 | Business Rule | Multi-class files must be classified into school classes automatically | `SchoolClassService`, `ClassNameNormalizer` | Data normalization | ADR-007 |
| BR-ROSTER-08 | Business Rule | Student master data must be separated from tour-specific roster data | `StudentService`, `BookingRosterService` | Data integrity / minimization | ADR-008 |
| BR-ROSTER-09 | Business Rule | Existing student class conflicts must not be silently overwritten | `StudentClassMembershipService` | Data integrity | ADR-009 |

---

## 5. Architecture Decision Records (ADR)

### ADR-001 — PII/Sensitive-PII field encryption and masking

| Field | Value |
|-------|-------|
| **Status** | `Accepted — pending DPO sign-off` |
| **Deciders** | `Tech Lead, DPO` |
| **Date** | `2026-06-27` |

#### Context

Roster import handles children's identity data, parent phone numbers, emergency contact data and health/safety notes.

#### Decision

Use application-level field encryption through JPA `AttributeConverter` or equivalent service-level encryption.

Encrypted fields:

- `identityNumberEncrypted`
- `parentPhoneEncrypted`
- `emergencyContactPhoneEncrypted`
- `allergyNotesEncrypted`
- `medicalNotesEncrypted`
- `medicationNotesEncrypted`
- `specialNeedsNotesEncrypted`
- `safetyNotesEncrypted`

Requirements:

- Encryption key comes from environment/secret manager.
- No encryption key is hardcoded.
- Store encrypted value only.
- Provide masked values for UI/search where needed.
- Do not log plaintext or ciphertext values.
- Key rotation strategy must be planned.

### ADR-002 — Streaming Excel/CSV parsing

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead` |
| **Date** | `2026-06-27` |

#### Decision

- Use streaming parsing for files > 1MB.
- Do not load the entire workbook into memory for large files.
- Limit file size to 50MB.
- Limit row count to a configurable maximum, default 2,000 rows/import.
- Use batch insert with batch size 100–500.

### ADR-003 — Authorization by booking ownership

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead` |
| **Date** | `2026-06-27` |

School Representative can import roster only for bookings belonging to their school. Sales Staff is denied by default unless assigned support scope is explicitly granted and audited. Admin/Tour Manager access must be support/audit scoped and logged.

### ADR-004 — Duplicate detection

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead` |
| **Date** | `2026-06-27` |

Duplicate detection priority:

1. `identityNumberHash` if identity number is available.
2. `studentInternalCode` if available.
3. Fallback composite: `normalizedFullName + dob + parentPhoneHash + className`.

MVP default: reject duplicate rows and report row-level errors. Do not silently create duplicate students in the same school or duplicate roster rows in the same booking.

### ADR-005 — RosterImportBatch auditability

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead` |
| **Date** | `2026-06-27` |

Every import creates a `RosterImportBatch` record. Batch stores counts, status, uploadedBy, fileHash, timestamps and per-class summary. Audit log is created for success, partial success, failure, duplicate import and unauthorized attempts.

### ADR-006 — Upload security

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead, Security Reviewer` |
| **Date** | `2026-06-27` |

Validate extension, MIME type, file size, header template, macro-enabled Excel rejection, and CSV/Excel formula injection. Reject or sanitize cells starting with `=`, `+`, `-`, `@` in text fields. Temporary files must be deleted after processing.

### ADR-007 — Automatic class classification from uploaded roster

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead, Domain Owner` |
| **Date** | `2026-06-27` |

A roster import file may contain many classes. The system automatically classifies rows by normalized `class_name`. Class records are found or created in `school_classes` using `school_id + academic_year + normalized_class_name`.

Consequences:

- School Representatives do not need to pre-create classes manually.
- Class creation is audited through the import batch.
- Invalid class names are row-level errors.

### ADR-008 — Separate student master from booking roster

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead, Principal Architect` |
| **Date** | `2026-06-27` |

`students` is the school-level master table. `booking_roster_students` is the tour/booking roster table. A student may appear in many bookings across time. Class membership is represented through `student_class_memberships`, not by storing `class_name` directly on `students`.

### ADR-009 — No silent class reassignment in MVP

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead, Domain Owner` |
| **Date** | `2026-06-27` |

If an existing student is already assigned to a different active class in the same school academic year, the import row must be rejected with `ROSTER_STUDENT_CLASS_CONFLICT`. Future `replaceExisting` mode may allow explicit reassignment with audit.

### ADR-010 — Explicit JPA relationship mapping and aggregate boundaries

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead, Principal Architect` |
| **Date** | `2026-06-27` |

JPA entities must model domain relationships explicitly instead of storing only foreign-key UUID fields inside aggregate entities. The roster import module uses `@ManyToOne(fetch = FetchType.LAZY)` for parent references and `@OneToMany(mappedBy = ...)` for read-side navigation where useful.

Accepted relationship policy:

- `School` 1 — N `SchoolClass`.
- `School` 1 — N `Student`.
- `Booking` 1 — N `RosterImportBatch`.
- `Booking` 1 — N `BookingRosterStudent`.
- `Student` 1 — N `StudentClassMembership`.
- `SchoolClass` 1 — N `StudentClassMembership`.
- `Student` 1 — N `BookingRosterStudent`.
- `SchoolClass` 1 — N `BookingRosterStudent`.
- `RosterImportBatch` 1 — N `BookingRosterStudent`.

Implementation constraints:

- All `@ManyToOne` relationships must be `FetchType.LAZY` unless a query explicitly fetches the relation.
- Controllers must never expose JPA entities directly; use DTOs/projections.
- Do not use `FetchType.EAGER` for roster relationships.
- Use cascade only from aggregate owner to child records when safe. Do not cascade delete master data such as `Student` or `SchoolClass` from `BookingRosterStudent`.
- Store FK columns through `@JoinColumn`; DTOs and command objects may still use UUIDs.
- Prevent recursive JSON serialization by not returning entity graphs directly.

---

## 6. Non-Functional Requirements & SLA

### 6.1 Performance & Availability

| Category | Requirement | Target SLA | Measurement Method |
|----------|-------------|------------|---------------------|
| Latency | Parse + validate file <= 1MB | `< 2s` | Integration test / APM |
| Latency | Parse + validate file <= 50MB or <= 2,000 rows | `< 10s` | Integration/performance test |
| Memory | Parser memory overhead | Bounded; no full DOM for large files | Profiling / unit instrumentation |
| Batch insert | DB write efficiency | 100–500 rows/batch | Repository integration test |
| Availability | Uptime monthly | `99.9%` | Uptime monitor |

### 6.2 Data Integrity & Retention

| Category | Requirement | Target | Verification Method |
|----------|-------------|--------|---------------------|
| Durability | Zero valid-row loss on partial failure | Valid rows persisted atomically per row/batch policy | DB transaction tests |
| Class consistency | No duplicate class per school/year/name | Unique constraint | Migration test |
| Student consistency | No duplicate student master for strong identity | Unique constraints / duplicate detector | Integration test |
| Booking roster consistency | No duplicate student in same booking | Unique constraint `booking_id + student_id` | Integration test |
| Retention | Delete/minimize PII after retention window | Configurable post-tour retention | Data purging job test |

### 6.3 Security

| Category | Requirement | Target | Verification Method |
|----------|-------------|--------|---------------------|
| Encryption at rest | PII/Sensitive-PII fields | Encrypted values only | Raw DB inspection |
| Transport security | File upload in transit | TLS required in deployed environment | Deployment/security checklist |
| Upload security | Reject unsupported/macro files and formula injection | 100% | Security tests |
| PII logging | No parent phone, identity number, health/safety notes in logs | 0 occurrences | Log capture tests |
| Authorization | Booking ownership enforced | 100% | Security tests |

---

## 7. Static Modeling

### 7.1 Class Diagram (PlantUML)

```plantuml
@startuml RosterImport_ClassDiagram
skinparam classAttributeIconSize 0
hide circle

class RosterImportBatch {
  + id: UUID
  + bookingId: UUID
  + uploadedByAccountId: UUID
  + fileName: String
  + fileHash: String
  + totalRows: int
  + successCount: int
  + failedCount: int
  + status: RosterImportStatus
  + createdAt: Instant
  + completedAt: Instant
}

class SchoolClass {
  + id: UUID
  + schoolId: UUID
  + academicYear: String
  + className: String
  + normalizedClassName: String
  + status: SchoolClassStatus
}

class Student {
  + id: UUID
  + schoolId: UUID
  + fullName: String
  + normalizedFullName: String
  + dob: LocalDate
  + gender: String
  + studentInternalCode: String
  + identityNumberEncrypted: String
  + identityNumberMasked: String
  + identityNumberHash: String
}

class StudentClassMembership {
  + id: UUID
  + studentId: UUID
  + classId: UUID
  + academicYear: String
  + status: MembershipStatus
  + createdAt: Instant
}

class BookingRosterStudent {
  + id: UUID
  + bookingId: UUID
  + studentId: UUID
  + classId: UUID
  + importBatchId: UUID
  + rowNumber: Integer
  + parentName: String
  + parentPhoneEncrypted: String
  + parentPhoneMasked: String
  + emergencyContactPhoneEncrypted: String
  + allergyNotesEncrypted: String
  + medicalNotesEncrypted: String
  + authorizationStatus: AuthorizationStatus
  + rosterStatus: RosterStatus
}

class RosterImportService
class FileUploadSecurityValidator
class RosterTemplateValidator
class RosterRowValidator
class ClassNameNormalizer
class SchoolClassService
class StudentUpsertService
class StudentClassMembershipService
class BookingRosterService
class RosterDuplicateDetector
class AuditLogService

RosterImportService --> FileUploadSecurityValidator
RosterImportService --> RosterTemplateValidator
RosterImportService --> RosterRowValidator
RosterImportService --> ClassNameNormalizer
RosterImportService --> SchoolClassService
RosterImportService --> StudentUpsertService
RosterImportService --> StudentClassMembershipService
RosterImportService --> BookingRosterService
RosterImportService --> RosterDuplicateDetector
RosterImportService --> AuditLogService
RosterImportBatch "1" --> "0..*" BookingRosterStudent
SchoolClass "1" --> "0..*" StudentClassMembership
Student "1" --> "0..*" StudentClassMembership
Student "1" --> "0..*" BookingRosterStudent
SchoolClass "1" --> "0..*" BookingRosterStudent
@enduml
```

### 7.2 Data Structure (Column-Level JPA Entity Draft)

#### RosterImportBatch

```java
@Entity
@Table(name = "roster_import_batches")
public class RosterImportBatch {
    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @Column(name = "booking_id", nullable = false)
    private UUID bookingId;

    @Column(name = "school_id", nullable = false)
    private UUID schoolId;

    @Column(name = "academic_year", nullable = false)
    private String academicYear;

    @Column(name = "uploaded_by_account_id", nullable = false)
    private UUID uploadedByAccountId;

    @Column(name = "file_name")
    private String fileName;

    @Column(name = "file_hash", nullable = false)
    private String fileHash;

    @Column(name = "total_rows")
    private int totalRows;

    @Column(name = "success_count")
    private int successCount;

    @Column(name = "failed_count")
    private int failedCount;

    @Enumerated(EnumType.STRING)
    @Column(name = "status", nullable = false)
    private RosterImportStatus status;

    @Column(name = "created_at", nullable = false)
    private Instant createdAt;

    @Column(name = "completed_at")
    private Instant completedAt;
}
```

#### SchoolClass

```java
@Entity
@Table(
    name = "school_classes",
    uniqueConstraints = @UniqueConstraint(
        name = "uk_school_class_year_normalized",
        columnNames = {"school_id", "academic_year", "normalized_class_name"}
    )
)
public class SchoolClass {
    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @Column(name = "school_id", nullable = false)
    private UUID schoolId;

    @Column(name = "academic_year", nullable = false)
    private String academicYear;

    @Column(name = "class_name", nullable = false)
    private String className;

    @Column(name = "normalized_class_name", nullable = false)
    private String normalizedClassName;

    @Enumerated(EnumType.STRING)
    @Column(name = "status", nullable = false)
    private SchoolClassStatus status;

    @Column(name = "created_at", nullable = false)
    private Instant createdAt;
}
```

#### Student

```java
@Entity
@Table(name = "students")
public class Student {
    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @Column(name = "school_id", nullable = false)
    private UUID schoolId;

    @Column(name = "full_name", nullable = false)
    private String fullName;

    @Column(name = "normalized_full_name", nullable = false)
    private String normalizedFullName;

    @Column(name = "dob")
    private LocalDate dob;

    @Column(name = "gender")
    private String gender;

    @Column(name = "student_internal_code")
    private String studentInternalCode;

    @Convert(converter = AESStringConverter.class)
    @Column(name = "identity_number_encrypted")
    private String identityNumberEncrypted;

    @Column(name = "identity_number_masked")
    private String identityNumberMasked;

    @Column(name = "identity_number_hash")
    private String identityNumberHash;

    @Column(name = "created_at", nullable = false)
    private Instant createdAt;

    @Column(name = "updated_at")
    private Instant updatedAt;
}
```

#### StudentClassMembership

```java
@Entity
@Table(
    name = "student_class_memberships",
    uniqueConstraints = @UniqueConstraint(
        name = "uk_student_academic_year_active",
        columnNames = {"student_id", "academic_year"}
    )
)
public class StudentClassMembership {
    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @Column(name = "student_id", nullable = false)
    private UUID studentId;

    @Column(name = "class_id", nullable = false)
    private UUID classId;

    @Column(name = "academic_year", nullable = false)
    private String academicYear;

    @Enumerated(EnumType.STRING)
    @Column(name = "status", nullable = false)
    private MembershipStatus status;

    @Column(name = "created_at", nullable = false)
    private Instant createdAt;
}
```

#### BookingRosterStudent

```java
@Entity
@Table(
    name = "booking_roster_students",
    uniqueConstraints = @UniqueConstraint(
        name = "uk_booking_roster_student",
        columnNames = {"booking_id", "student_id"}
    )
)
public class BookingRosterStudent {
    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @Column(name = "booking_id", nullable = false)
    private UUID bookingId;

    @Column(name = "student_id", nullable = false)
    private UUID studentId;

    @Column(name = "class_id", nullable = false)
    private UUID classId;

    @Column(name = "import_batch_id", nullable = false)
    private UUID importBatchId;

    @Column(name = "row_number", nullable = false)
    private Integer rowNumber;

    @Column(name = "parent_name")
    private String parentName;

    @Convert(converter = AESStringConverter.class)
    @Column(name = "parent_phone_encrypted")
    private String parentPhoneEncrypted;

    @Column(name = "parent_phone_masked")
    private String parentPhoneMasked;

    @Column(name = "emergency_contact_name")
    private String emergencyContactName;

    @Convert(converter = AESStringConverter.class)
    @Column(name = "emergency_contact_phone_encrypted")
    private String emergencyContactPhoneEncrypted;

    @Column(name = "emergency_contact_phone_masked")
    private String emergencyContactPhoneMasked;

    @Convert(converter = AESStringConverter.class)
    @Column(name = "allergy_notes_encrypted")
    private String allergyNotesEncrypted;

    @Convert(converter = AESStringConverter.class)
    @Column(name = "medical_notes_encrypted")
    private String medicalNotesEncrypted;

    @Convert(converter = AESStringConverter.class)
    @Column(name = "medication_notes_encrypted")
    private String medicationNotesEncrypted;

    @Convert(converter = AESStringConverter.class)
    @Column(name = "special_needs_notes_encrypted")
    private String specialNeedsNotesEncrypted;

    @Convert(converter = AESStringConverter.class)
    @Column(name = "safety_notes_encrypted")
    private String safetyNotesEncrypted;

    @Enumerated(EnumType.STRING)
    @Column(name = "authorization_status", nullable = false)
    private AuthorizationStatus authorizationStatus;

    @Enumerated(EnumType.STRING)
    @Column(name = "roster_status", nullable = false)
    private RosterStatus rosterStatus;

    @Column(name = "created_by_account_id", nullable = false)
    private UUID createdByAccountId;

    @Column(name = "created_at", nullable = false)
    private Instant createdAt;
}
```

### 7.3 JPA Entity Relationships (Authoritative Mapping)

This section is authoritative for JPA relationship implementation. The column-level draft in §7.2 shows important fields, but actual entity implementation must use object relationships for domain references.

#### Relationship summary

```text
School 1 --- N SchoolClass
School 1 --- N Student
Booking 1 --- N RosterImportBatch
Booking 1 --- N BookingRosterStudent
Student 1 --- N StudentClassMembership
SchoolClass 1 --- N StudentClassMembership
Student 1 --- N BookingRosterStudent
SchoolClass 1 --- N BookingRosterStudent
RosterImportBatch 1 --- N BookingRosterStudent
```

#### General JPA rules

- Use `@ManyToOne(fetch = FetchType.LAZY)` for references to `School`, `Booking`, `Student`, `SchoolClass`, and `RosterImportBatch`.
- Use `@OneToMany(mappedBy = ...)` only for navigation/read convenience; avoid loading these collections in normal import flow.
- Do not expose JPA entities from controller responses.
- Use DTOs/projections for roster API responses, especially when building class summaries.
- Avoid bidirectional serialization loops; keep entities out of JSON serialization or use DTO mapping.
- Do not cascade delete `Student`, `SchoolClass`, or `Booking` from roster rows.
- `BookingRosterStudent` is a participation/roster row, not the student master record.

#### Student

```java
@Entity
@Table(
    name = "students",
    indexes = {
        @Index(name = "idx_students_school_name_dob", columnList = "school_id, normalized_full_name, dob")
    }
)
public class Student {
    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "school_id", nullable = false)
    private School school;

    @Column(name = "full_name", nullable = false)
    private String fullName;

    @Column(name = "normalized_full_name", nullable = false)
    private String normalizedFullName;

    @Column(name = "dob")
    private LocalDate dob;

    @Column(name = "gender")
    private String gender;

    @Column(name = "student_internal_code")
    private String studentInternalCode;

    @Convert(converter = AESStringConverter.class)
    @Column(name = "identity_number_encrypted")
    private String identityNumberEncrypted;

    @Column(name = "identity_number_masked")
    private String identityNumberMasked;

    @Column(name = "identity_number_hash")
    private String identityNumberHash;

    @OneToMany(mappedBy = "student")
    private List<StudentClassMembership> classMemberships = new ArrayList<>();

    @OneToMany(mappedBy = "student")
    private List<BookingRosterStudent> bookingRosterStudents = new ArrayList<>();
}
```

#### SchoolClass

```java
@Entity
@Table(
    name = "school_classes",
    uniqueConstraints = @UniqueConstraint(
        name = "uk_school_class_year_normalized",
        columnNames = {"school_id", "academic_year", "normalized_class_name"}
    )
)
public class SchoolClass {
    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "school_id", nullable = false)
    private School school;

    @Column(name = "academic_year", nullable = false)
    private String academicYear;

    @Column(name = "class_name", nullable = false)
    private String className;

    @Column(name = "normalized_class_name", nullable = false)
    private String normalizedClassName;

    @Enumerated(EnumType.STRING)
    @Column(name = "status", nullable = false)
    private SchoolClassStatus status;

    @OneToMany(mappedBy = "schoolClass")
    private List<StudentClassMembership> studentMemberships = new ArrayList<>();

    @OneToMany(mappedBy = "schoolClass")
    private List<BookingRosterStudent> bookingRosterStudents = new ArrayList<>();
}
```

#### StudentClassMembership

```java
@Entity
@Table(
    name = "student_class_memberships",
    uniqueConstraints = @UniqueConstraint(
        name = "uk_student_academic_year_active",
        columnNames = {"student_id", "academic_year"}
    )
)
public class StudentClassMembership {
    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "student_id", nullable = false)
    private Student student;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "class_id", nullable = false)
    private SchoolClass schoolClass;

    @Column(name = "academic_year", nullable = false)
    private String academicYear;

    @Enumerated(EnumType.STRING)
    @Column(name = "status", nullable = false)
    private MembershipStatus status;
}
```

#### RosterImportBatch

```java
@Entity
@Table(name = "roster_import_batches")
public class RosterImportBatch {
    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "booking_id", nullable = false)
    private Booking booking;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "school_id", nullable = false)
    private School school;

    @Column(name = "academic_year", nullable = false)
    private String academicYear;

    @Column(name = "uploaded_by_account_id", nullable = false)
    private UUID uploadedByAccountId;

    @Column(name = "file_hash", nullable = false)
    private String fileHash;

    @Enumerated(EnumType.STRING)
    @Column(name = "status", nullable = false)
    private RosterImportStatus status;

    @OneToMany(mappedBy = "importBatch")
    private List<BookingRosterStudent> rosterStudents = new ArrayList<>();
}
```

#### BookingRosterStudent

```java
@Entity
@Table(
    name = "booking_roster_students",
    uniqueConstraints = @UniqueConstraint(
        name = "uk_booking_roster_student",
        columnNames = {"booking_id", "student_id"}
    )
)
public class BookingRosterStudent {
    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "booking_id", nullable = false)
    private Booking booking;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "student_id", nullable = false)
    private Student student;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "class_id", nullable = false)
    private SchoolClass schoolClass;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "import_batch_id", nullable = false)
    private RosterImportBatch importBatch;

    @Column(name = "row_number", nullable = false)
    private Integer rowNumber;

    @Column(name = "group_name")
    private String groupName;

    @Convert(converter = AESStringConverter.class)
    @Column(name = "parent_phone_encrypted")
    private String parentPhoneEncrypted;

    @Column(name = "parent_phone_masked")
    private String parentPhoneMasked;

    @Enumerated(EnumType.STRING)
    @Column(name = "authorization_status", nullable = false)
    private AuthorizationStatus authorizationStatus;

    @Enumerated(EnumType.STRING)
    @Column(name = "roster_status", nullable = false)
    private RosterStatus rosterStatus;
}
```

#### DTO boundary rule

DTOs may expose IDs such as `studentId`, `classId`, `bookingId`, and `importBatchId`, but DTOs must not expose JPA entity references. API responses must not serialize `Student`, `SchoolClass`, `Booking`, or `RosterImportBatch` entities directly.

### 7.4 Required DB constraints and indexes

| Table | Constraint / Index | Purpose |
|-------|--------------------|---------|
| `school_classes` | unique `(school_id, academic_year, normalized_class_name)` | Prevent duplicate class records |
| `students` | unique `(school_id, student_internal_code)` where code is not null | Strong student lookup |
| `students` | unique `(school_id, identity_number_hash)` where hash is not null | Strong identity lookup without plaintext |
| `students` | index `(school_id, normalized_full_name, dob)` | Fallback lookup |
| `student_class_memberships` | unique active `(student_id, academic_year)` | Prevent silent multi-class conflict in MVP |
| `booking_roster_students` | unique `(booking_id, student_id)` | Prevent duplicate student in same tour roster |
| `booking_roster_students` | index `(booking_id, class_id)` | Class summary and operation grouping |
| `roster_import_batches` | index `(booking_id, created_at desc)` | Import history |
| `roster_import_batches` | unique `(booking_id, file_hash)` where status in SUCCESS/PARTIAL_SUCCESS | Duplicate import prevention |

---

## 8. Dynamic Modeling

### 8.1 Sequence Diagram — Multi-Class Import Happy Path

```plantuml
@startuml RosterImport_MultiClass_Sequence
actor "School Rep" as Client
participant "RosterController" as Controller
participant "RosterImportService" as Service
participant "BookingService" as Booking
participant "FileUploadSecurityValidator" as FileValidator
participant "ExcelParsingService" as Parser
participant "RosterRowValidator" as RowValidator
participant "SchoolClassService" as ClassService
participant "StudentUpsertService" as StudentService
participant "StudentClassMembershipService" as MembershipService
participant "BookingRosterService" as RosterService
database "PostgreSQL" as DB
participant "AuditLogService" as Audit

Client -> Controller : POST /api/v1/bookings/{bookingId}/rosters/import(file)
Controller -> Service : importRoster(bookingId, file, actor)
Service -> Booking : resolve booking schoolId + academicYear
Booking --> Service : bookingContext
Service -> FileValidator : validate extension/MIME/size/macro/formula
Service -> Parser : stream rows
Parser --> Service : row iterator

loop each row
  Service -> RowValidator : validate required fields
  Service -> ClassService : findOrCreate(schoolId, academicYear, className)
  ClassService -> DB : SELECT/INSERT school_classes
  Service -> StudentService : findOrCreate student
  StudentService -> DB : SELECT/INSERT students
  Service -> MembershipService : ensureMembership(student, class, academicYear)
  MembershipService -> DB : SELECT/INSERT membership
  Service -> RosterService : createBookingRosterStudent(booking, student, class, row)
  RosterService -> DB : INSERT booking_roster_students
end

Service -> Audit : log import result
Service --> Controller : ImportResultDTO with classSummary
Controller --> Client : 201 Created / 200 Partial Success
@enduml
```

---

## 9. Domain Event Catalog

### 9.1 Events Published

| Event Name | Trigger | Publisher | Subscriber(s) | Payload Schema | Async? | PII Allowed? |
|------------|---------|-----------|---------------|----------------|--------|--------------|
| `RosterImportStarted` | Import batch created | `RosterImportService` | Audit/Monitoring | `{ importBatchId, bookingId, uploadedByAccountId, occurredAt }` | Yes | No |
| `SchoolClassAutoCreated` | New class created during import | `SchoolClassService` | Audit/Operation | `{ importBatchId, schoolId, academicYear, classId, className, occurredAt }` | Yes | No raw PII |
| `StudentUpsertedFromRoster` | Student master created/reused | `StudentUpsertService` | Audit/Parent Linking queue | `{ importBatchId, bookingId, studentId, createdNew, occurredAt }` | Yes | No raw PII |
| `RosterImported` | Import success | `RosterImportService` | NotificationService | `{ importBatchId, bookingId, totalRows, successCount, failedCount, classSummary, uploadedByAccountId, occurredAt }` | Yes | No |
| `RosterImportPartialSuccess` | Import partial success | `RosterImportService` | NotificationService | `{ importBatchId, bookingId, totalRows, successCount, failedCount, errorCount, classSummary, occurredAt }` | Yes | No |
| `RosterImportFailed` | Import failed | `RosterImportService` | Audit/Monitoring | `{ importBatchId, bookingId, reasonCode, occurredAt }` | Yes | No |

---

## 10. Interface Specification

### 10.1 Service Interface

```java
public interface RosterImportService {
    ImportResultDTO importRoster(UUID bookingId, MultipartFile file, UserPrincipal actor);
}
```

```java
public interface SchoolClassService {
    SchoolClass findOrCreateClass(UUID schoolId, String academicYear, String rawClassName, UUID importBatchId);
}
```

```java
public interface StudentUpsertService {
    Student findOrCreateStudent(UUID schoolId, NormalizedRosterRow row);
}
```

```java
public interface StudentClassMembershipService {
    StudentClassMembership ensureMembership(Student student, SchoolClass schoolClass, String academicYear);
}
```

```java
public interface BookingRosterService {
    BookingRosterStudent addStudentToBookingRoster(UUID bookingId, Student student, SchoolClass schoolClass, NormalizedRosterRow row, UUID importBatchId);
}
```

### 10.2 DTOs

```java
public record ImportResultDTO(
    UUID importBatchId,
    RosterImportStatus status,
    int totalRows,
    int successCount,
    int failedCount,
    List<ClassImportSummaryDTO> classSummary,
    List<RosterRowErrorDTO> errors
) {}

public record ClassImportSummaryDTO(
    UUID classId,
    String className,
    String normalizedClassName,
    int studentCount,
    boolean createdClass
) {}

public record RosterRowErrorDTO(
    int rowNumber,
    String field,
    String code,
    String message
) {}
```

---

## 11. API Specification

### 11.1 Endpoints Table

| Method | Path | Auth Level | Required Roles | Rate Limit | Idempotent? |
|--------|------|------------|----------------|------------|-------------|
| `POST` | `/api/v1/bookings/{bookingId}/rosters/import` | JWT Bearer | `SCHOOL_REP` own school booking; support roles by scope | 10/min | No; duplicate file hash guarded |
| `GET` | `/api/v1/bookings/{bookingId}/rosters/imports/{importBatchId}` | JWT Bearer | Same booking visibility | 60/min | Yes |
| `GET` | `/api/v1/bookings/{bookingId}/rosters` | JWT Bearer | Same booking visibility | 60/min | Yes |

### 11.2 Request / Response Schemas

#### `POST /api/v1/bookings/{bookingId}/rosters/import`

**Request Headers:**

- `Authorization: Bearer <JWT>`
- `Content-Type: multipart/form-data`

**Request Body:**

- `file`: `<binary file data>` (`.xlsx` or `.csv` only)

**Response — 201 Created (SUCCESS):**

```json
{
  "success": true,
  "message": "Roster import completed",
  "data": {
    "importBatchId": "uuid",
    "status": "SUCCESS",
    "totalRows": 120,
    "successCount": 120,
    "failedCount": 0,
    "classSummary": [
      {
        "classId": "uuid",
        "className": "6A1",
        "normalizedClassName": "6a1",
        "studentCount": 40,
        "createdClass": false
      },
      {
        "classId": "uuid",
        "className": "6A2",
        "normalizedClassName": "6a2",
        "studentCount": 40,
        "createdClass": true
      },
      {
        "classId": "uuid",
        "className": "7A1",
        "normalizedClassName": "7a1",
        "studentCount": 40,
        "createdClass": false
      }
    ],
    "errors": []
  },
  "timestamp": "2026-06-27T10:30:00Z"
}
```

**Response — 200 OK (PARTIAL_SUCCESS):**

```json
{
  "success": true,
  "message": "Roster import partially completed",
  "data": {
    "importBatchId": "uuid",
    "status": "PARTIAL_SUCCESS",
    "totalRows": 4,
    "successCount": 3,
    "failedCount": 1,
    "classSummary": [
      { "classId": "uuid", "className": "6A1", "normalizedClassName": "6a1", "studentCount": 2, "createdClass": false },
      { "classId": "uuid", "className": "6A2", "normalizedClassName": "6a2", "studentCount": 1, "createdClass": true }
    ],
    "errors": [
      {
        "rowNumber": 5,
        "field": "className",
        "code": "ROSTER_STUDENT_CLASS_CONFLICT",
        "message": "Student already belongs to another class in the same academic year"
      }
    ]
  },
  "timestamp": "2026-06-27T10:30:00Z"
}
```

**Response — 400 Bad Request (File-level error):**

```json
{
  "success": false,
  "code": "ROSTER_TEMPLATE_MISMATCH",
  "message": "Roster file does not match the approved template",
  "timestamp": "2026-06-27T10:30:00Z"
}
```

### 11.3 Approved Excel/CSV Template

Required columns:

```text
full_name
date_of_birth
class_name
parent_phone
student_code or identity_number
```

Optional columns:

```text
gender
group_name
parent_name
emergency_contact_name
emergency_contact_phone
allergy_notes
medical_notes
medication_notes
special_needs_notes
safety_notes
```

Template rules:

- Header matching is case-insensitive after trimming.
- Unknown critical template mismatch is rejected in MVP.
- Empty trailing columns may be ignored.
- Formula-like cells in text fields must be rejected or sanitized.

---

## 12. Error Codes

| Code | HTTP Status | Message (EN) | Message (VI) | Trigger Condition |
|------|-------------|--------------|--------------|-------------------|
| `ROSTER_INVALID_FILE_FORMAT` | 400 | Invalid file format | Định dạng file không hợp lệ | File không phải xlsx/csv |
| `ROSTER_FILE_SIZE_EXCEEDED` | 413 | File size limit exceeded | Kích thước file vượt mức cho phép | File > 50MB |
| `ROSTER_TEMPLATE_MISMATCH` | 400 | Roster template mismatch | File không đúng mẫu danh sách | Header thiếu/sai |
| `ROSTER_ROW_VALIDATION_FAILED` | 200/400 | Row validation failed | Có dòng dữ liệu không hợp lệ | Một hoặc nhiều dòng lỗi |
| `ROSTER_ALL_ROWS_INVALID` | 400 | All rows invalid | Tất cả dòng đều không hợp lệ | Không có dòng nào import được |
| `ROSTER_REQUIRED_FIELD_MISSING` | 200/400 | Required field missing | Thiếu trường bắt buộc | Required field missing |
| `ROSTER_INVALID_PARENT_PHONE` | 200/400 | Invalid parent phone | Số điện thoại phụ huynh không hợp lệ | Sai format |
| `ROSTER_INVALID_DATE_OF_BIRTH` | 200/400 | Invalid date of birth | Ngày sinh không hợp lệ | Future date or invalid date |
| `ROSTER_MISSING_IDENTITY_FALLBACK` | 200/400 | Missing identity fallback | Thiếu thông tin định danh dự phòng | No student code/identity/fallback data |
| `ROSTER_CLASS_NAME_REQUIRED` | 200/400 | Class name required | Thiếu tên lớp | `class_name` empty |
| `ROSTER_INVALID_CLASS_NAME` | 200/400 | Invalid class name | Tên lớp không hợp lệ | Invalid class pattern |
| `ROSTER_CLASS_AUTO_CREATE_FAILED` | 500 | Class auto-create failed | Không thể tự tạo lớp | DB/constraint failure |
| `ROSTER_STUDENT_CLASS_CONFLICT` | 200/400 | Student class conflict | Học sinh đang thuộc lớp khác trong cùng năm học | Existing active membership conflict |
| `ROSTER_DUPLICATE_STUDENT` | 200/400 | Duplicate student | Học sinh bị trùng | Duplicate in file or same booking roster |
| `ROSTER_IMPORT_ALREADY_EXISTS` | 409 | Import already exists | File đã được import trước đó | Duplicate file hash for booking |
| `ROSTER_UNAUTHORIZED_BOOKING_ACCESS` | 403 | Unauthorized booking access | Không có quyền với booking | User không thuộc trường/booking |
| `ROSTER_ENCRYPTION_FAILED` | 500 | Encryption failed | Lỗi mã hóa dữ liệu | Converter/encryption error |
| `ROSTER_UPLOAD_SECURITY_REJECTED` | 400 | Upload rejected for security reason | File bị từ chối vì lý do bảo mật | Macro/formula injection/unsafe file |

---

## 13. Quy trình Triển khai

### 13.1 Prerequisites

- [x] Approved Excel/CSV roster template.
- [x] Flyway migration for `school_classes`, `students`, `student_class_memberships`, `roster_import_batches`, `booking_roster_students`.
- [ ] Encryption secret configured through environment/secret manager.
- [x] Audit module available.
- [x] Booking module exposes `schoolId` and `academicYear` for booking.

### 13.2 Implementation Steps

1. Add/verify migrations, constraints and JPA relationship mappings.
2. Implement file upload security validator.
3. Implement streaming parser and template validator.
4. Implement class name normalization and `SchoolClassService.findOrCreateClass`.
5. Implement student lookup/upsert service.
6. Implement class membership service and class conflict detection.
7. Implement booking roster link service.
8. Implement partial success import orchestration.
9. Implement audit/domain events without PII.
10. Add controller and security guard.
11. Run unit, integration, security, and migration tests.

---

## 14. Rollback & Incident Runbook

### 14.1 Rollback triggers

| Điều kiện | Ngưỡng | Người quyết định |
|-----------|--------|------------------|
| OOM khi upload file | Repeated pod restarts due to memory limit | On-call Engineer |
| Internal Server Error | HTTP 500 rate > 10% for roster import | Tech Lead |
| Duplicate classes created incorrectly | More than one class for same school/year/normalized name | Tech Lead / DBA |
| Incorrect class membership assignment | Any confirmed wrong class membership in production | Tech Lead + Domain Owner |
| PII leakage in logs | Any raw PII detected | DPO + Security Lead |

### 14.2 Rollback procedure

```bash
kubectl rollout undo deployment/ventourkid-api
kubectl rollout status deployment/ventourkid-api
```

Data rollback must be performed by script using `import_batch_id` only after approval. Do not manually delete rows without preserving audit trail.

---

## 15. Kịch bản Kiểm thử Chi tiết

Tham khảo `TDD_Student_Roster_Import.md` / `VTK-SCH-ROSTER-TDD-001`.

---

## 16. Phương pháp Xác minh

### 16.1 Database verification

```sql
-- Class uniqueness
SELECT school_id, academic_year, normalized_class_name, COUNT(*)
FROM school_classes
GROUP BY school_id, academic_year, normalized_class_name
HAVING COUNT(*) > 1;

-- Booking roster grouping by class
SELECT class_id, COUNT(*)
FROM booking_roster_students
WHERE booking_id = '[booking_id]'
GROUP BY class_id;


-- JPA relationship / join verification
SELECT brs.id, brs.booking_id, brs.student_id, brs.class_id, brs.import_batch_id
FROM booking_roster_students brs
JOIN students s ON s.id = brs.student_id
JOIN school_classes sc ON sc.id = brs.class_id
JOIN roster_import_batches rib ON rib.id = brs.import_batch_id
WHERE brs.booking_id = '[booking_id]'
LIMIT 10;

-- Encrypted storage check
SELECT parent_phone_encrypted, parent_phone_masked
FROM booking_roster_students
LIMIT 10;
```

### 16.2 Log verification

```bash
grep -i "parentPhone\|identityNumber\|medicalNotes\|allergyNotes" /var/log/ventourkids/app.log
# Expected: Empty or safe field names only, no raw values.
```

### 16.3 Import summary verification

```sql
SELECT id, status, total_rows, success_count, failed_count
FROM roster_import_batches
WHERE booking_id = '[booking_id]'
ORDER BY created_at DESC
LIMIT 5;
```

---

## 17. API Verification Samples

```bash
curl -X POST "https://[host]/api/v1/bookings/[booking_id]/rosters/import" \
  -H "Authorization: Bearer [JWT_TOKEN]" \
  -F "file=@students_multi_class.xlsx"
```

Expected: response includes `classSummary` with one item per class detected from the file.

---

## 18. Authorization Matrix

| Endpoint | `GUEST` | `PARENT` | `SCHOOL_REP` | `TEACHER` | `SALES_STAFF` | `TOUR_OPERATOR_STAFF` | `TOUR_MANAGER` | `ADMIN` |
|----------|---------|----------|--------------|-----------|---------------|-----------------------|----------------|---------|
| `POST /api/v1/bookings/{bookingId}/rosters/import` | ❌ | ❌ | ✅ Own school booking | ❌ | ❌ default; support scope only, logged | ✅ Managed operation | ✅ Managed tour | ✅ Support/audit scope, logged |
| `GET /api/v1/bookings/{bookingId}/rosters` | ❌ | Own child only via parent view, not raw roster | ✅ Own school booking | ✅ Assigned trip only | ❌ default | ✅ Managed operation | ✅ Managed tour | ✅ Support/audit scope, logged |
| `GET /api/v1/bookings/{bookingId}/rosters/imports/{importBatchId}` | ❌ | ❌ | ✅ Own school booking | ❌ | ❌ default | ✅ Managed operation | ✅ Managed tour | ✅ Support/audit scope, logged |

---

## 19. AI Prompt Constraints (CASE 2.0)

| # | Constraint | Source (ADR/BR) |
|---|------------|-----------------|
| C1 | Bắt buộc kiểm tra quyền truy cập theo `bookingId` và school ownership trước khi parse file. | ADR-003 |
| C2 | PII/Sensitive-PII phải được encrypt/mask; không lưu plaintext phone/identity/medical notes. | ADR-001 |
| C3 | Parser file phải dùng stream mode cho file lớn; không load toàn bộ workbook khi file >1MB. | ADR-002 |
| C4 | Exception logic phải đi qua AppException/ErrorResponse hoặc error handling chuẩn của backend. | Backend Policy |
| C5 | Upload security phải kiểm tra extension, MIME, size, macro, formula injection và temp cleanup. | ADR-006 |
| C6 | Partial success policy phải nhất quán: valid rows persist, invalid rows rejected with row errors. | Section 2 |
| C7 | Mỗi lần import phải tạo `RosterImportBatch`, audit result và event không chứa PII. | ADR-005 |
| C8 | File nhiều lớp phải tự phân loại qua `school_classes`; không lưu `class_name` trực tiếp trên `students`. | ADR-007 / ADR-008 |
| C9 | `students` là master data; `booking_roster_students` là dữ liệu roster theo booking/tour. | ADR-008 |
| C10 | Không tự động chuyển lớp học sinh khi phát hiện class conflict trong MVP. | ADR-009 |
| C11 | JPA entity phải dùng relationship rõ ràng bằng `@ManyToOne(fetch = FetchType.LAZY)` / `@OneToMany(mappedBy = ...)`; không chỉ lưu UUID fields trong entity domain. | ADR-010 / §7.3 |
