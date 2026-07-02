# TEST-DRIVEN DEVELOPMENT SPECIFICATION
# Đặc tả Kiểm thử — Student Roster Import & Classification

**Document ID:** `VTK-SCH-ROSTER-TDD-001`  
**Version:** `1.3`  
**Date:** `2026-06-27`  
**Status:** `Draft`  
**Standard:** `ISO/IEC/IEEE 29119-3:2021 — Software Testing Part 3: Test Documentation`  
**Author:** `Antigravity / AI Agent`  
**Reviewed by:** `[ ] Tech Lead — Pending`  
**DPO Sign-off:** `[ ] Pending`  
**Approved by:** `[ ] Pending`  
**Classification:** `Internal — Confidential`

**References:**

- `02-Requirement/Report3_Software_Requirement_Specification.docx.md` — Functional requirements (UC-SCH-03)
- `EDS_Student_Roster_Import.md` / `VTK-SCH-ROSTER-IMP-001` — Technical Specification

> **TDD convention:** Write test → Run test → Confirm RED 🔴 → Implement minimal code → Confirm GREEN 🟢 → Refactor 🔵.  
> Do not mark tests as pass until the actual test suite is green.  
> Test data must be synthetic. Plaintext synthetic PII may appear only in input fixtures; DB and log assertions must verify encrypted/no-PII behavior.

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-06-27 | Antigravity | Khởi tạo tài liệu TDD spec cho Import Student Roster |
| 2026-06-27 | AI Agent | Align TDD with revised roster import EDS: clarify partial success policy, add upload security, parser, duplicate, encryption, no-PII-log, authorization, audit, batch, integration and performance tests. |
| 2026-06-27 | AI Agent | Add test coverage for multi-class import classification: class normalization, auto-create/reuse `school_classes`, upsert `students`, create `student_class_memberships`, create `booking_roster_students`, class summary response and class conflict handling. |

---

## 1. Thông tin Module

| Field | Value |
|-------|-------|
| **Feature / Gap ID** | `UC-SCH-03` |
| **Module** | `Student Roster Import & Classification` |
| **Spec gốc** | `VTK-SCH-ROSTER-IMP-001` |
| **Priority** | 🔴 P0 |
| **Data Classification** | `Sensitive-PII / PII / Internal` |
| **Compliance Scope** | `Vietnamese personal data protection principles / DPO verification required` |
| **MVP Import Policy** | `PARTIAL_SUCCESS` |
| **Classification Policy** | `Excel class_name → school_classes → students → student_class_memberships → booking_roster_students` |

### 1.1 AI Generation Context (CASE 2.0)

| Field | Value |
|-------|-------|
| **AI Assisted?** | `Yes` |
| **Constraint Source** | `VTK-SCH-ROSTER-IMP-001 §19 AI Prompt Constraints` |
| **Constraints Injected** | C1 booking ownership auth; C2 encrypted PII; C3 streaming parser; C4 AppException/ErrorResponse; C5 upload security; C6 partial success; C7 import batch/audit; C8 multi-class classification; C9 separate student master from booking roster; C10 no silent class reassignment |
| **Model** | `Gemini 3.1 Pro / AI Agent` |
| **Trust Level** | `T3 (pending Red Gate)` |

---

## 2. Logic Issues Resolved

| # | Spec issue / Risk | Correct Decision | Fix áp dụng trong test |
|---|-------------------|------------------|------------------------|
| L1 | File size limit chưa test đầy đủ | File > 50MB bị reject | Add `ROSTER-TC-004` |
| L2 | Partial success chưa rõ | Valid rows persisted, invalid rows returned as row-level errors | Add `ROSTER-TC-015`, `ROSTER-TC-016` |
| L3 | Upload file có nguy cơ macro/formula injection | Unsafe file/cell rejected or sanitized | Add `ROSTER-TC-007`, `ROSTER-TC-008` |
| L4 | PII encryption chưa có test | DB must not store plaintext parent phone/safety notes | Add `ROSTER-TC-SEC-005`, `ROSTER-TC-INT-002` |
| L5 | Authorization mới chỉ test school khác | Need 401/403 matrix | Add `ROSTER-TC-SEC-001` to `SEC-004` |
| L6 | Duplicate roster rows chưa test | Duplicate in file/DB rejected | Add `ROSTER-TC-013`, `ROSTER-TC-014` |
| L7 | Audit/event chưa test | Import and unauthorized attempts are audited | Add `ROSTER-TC-INT-003`, `ROSTER-TC-INT-004` |
| L8 | Một file Excel có nhiều lớp chưa có thiết kế test | System classifies rows into `school_classes` automatically | Add `ROSTER-TC-CLS-001` to `CLS-008` |
| L9 | Student master và tour roster dễ bị trộn | `students` is master; `booking_roster_students` links student to booking/tour | Add `ROSTER-TC-CLS-004`, `CLS-005`, `INT-005` |
| L10 | Existing student class conflict có thể bị overwrite im lặng | Reject conflict in MVP | Add `ROSTER-TC-CLS-007` |

---

## 3. Test Design Specification (TDS)

### TDS-01 — Scope

Backend Java/Spring Boot scope:

```text
Controller: RosterController
Services: RosterImportService, SchoolClassService, StudentUpsertService, StudentClassMembershipService, BookingRosterService
Validators: FileUploadSecurityValidator, RosterTemplateValidator, RosterRowValidator, RosterDuplicateDetector
Parser: ExcelParsingService / CsvParsingService
Repositories: RosterImportBatchRepository, SchoolClassRepository, StudentRepository, StudentClassMembershipRepository, BookingRosterStudentRepository
Integration: PostgreSQL / Testcontainers
JPA relationships: explicit `@ManyToOne(fetch = LAZY)`, `@OneToMany(mappedBy)`, FK constraints, no entity serialization
Security: Spring Security / @PreAuthorize / authorization service
```

### TDS-02 — Test Basis

| Source | Items Derived |
|--------|---------------|
| `SRS` UC-SCH-03 | School Representative uploads student roster |
| EDS ADR-001 | PII/Sensitive-PII encryption and no plaintext storage |
| EDS ADR-002 | Streaming Excel/CSV parser |
| EDS ADR-003 | Authorization by booking/school ownership |
| EDS ADR-004 | Duplicate detection |
| EDS ADR-005 | RosterImportBatch auditability |
| EDS ADR-006 | Upload security validation |
| EDS ADR-007 | Automatic class classification from `class_name` |
| EDS ADR-008 | Separate `students` master data from `booking_roster_students` |
| EDS ADR-009 | No silent class reassignment in MVP |
| EDS ADR-010 | Explicit JPA relationship mapping and aggregate boundaries |
| EDS §7.3 | Authoritative JPA entity relationships |
| EDS §11 | API contract and ApiResponse format |
| EDS §12 | Error codes |
| EDS §18 | Authorization Matrix |
| Project Context | No PII in logs, AppException/ErrorResponse pattern |

### TDS-03 — Test Conditions and Coverage Items

| Condition ID | Test Condition | Coverage Item | Test Cases |
|-------------|---------------|---------------|-----------|
| TC-COND-001 | Upload valid Excel file saves rows | `RosterController`, `RosterImportService` | `ROSTER-TC-001` |
| TC-COND-002 | File with invalid rows returns row-level errors | `RosterImportService` | `ROSTER-TC-002`, `ROSTER-TC-015` |
| TC-COND-003 | School Rep from another school denied | `RosterAuthorizationService` | `ROSTER-TC-SEC-001` |
| TC-COND-004 | Unsupported file extension rejected | `FileUploadSecurityValidator` | `ROSTER-TC-003` |
| TC-COND-005 | File > 50MB rejected | `FileUploadSecurityValidator` | `ROSTER-TC-004` |
| TC-COND-006 | Empty file rejected | `RosterTemplateValidator` | `ROSTER-TC-005` |
| TC-COND-007 | Header mismatch rejected | `RosterTemplateValidator` | `ROSTER-TC-006` |
| TC-COND-008 | Macro file rejected | `FileUploadSecurityValidator` | `ROSTER-TC-007` |
| TC-COND-009 | Formula injection rejected/sanitized | `FileUploadSecurityValidator` | `ROSTER-TC-008` |
| TC-COND-010 | Missing full name row error | `RosterRowValidator` | `ROSTER-TC-009` |
| TC-COND-011 | Invalid parent phone row error | `RosterRowValidator` | `ROSTER-TC-010` |
| TC-COND-012 | Invalid/future DOB row error | `RosterRowValidator` | `ROSTER-TC-011` |
| TC-COND-013 | Missing identity fallback row error | `RosterRowValidator` | `ROSTER-TC-012` |
| TC-COND-014 | Duplicate in file detected | `RosterDuplicateDetector` | `ROSTER-TC-013` |
| TC-COND-015 | Duplicate in DB detected | `RosterDuplicateDetector` | `ROSTER-TC-014` |
| TC-COND-016 | Partial success import | `RosterImportService` | `ROSTER-TC-015` |
| TC-COND-017 | All rows invalid saves nothing | `RosterImportService` | `ROSTER-TC-016` |
| TC-COND-018 | Duplicate import file hash | `RosterImportBatchService` | `ROSTER-TC-017` |
| TC-COND-019 | Import batch status success | `RosterImportBatchService` | `ROSTER-TC-018` |
| TC-COND-020 | Import batch status partial success | `RosterImportBatchService` | `ROSTER-TC-019` |
| TC-COND-021 | Import batch status failed | `RosterImportBatchService` | `ROSTER-TC-020` |
| TC-COND-022 | Guest rejected | `RosterController` | `ROSTER-TC-SEC-002` |
| TC-COND-023 | Parent rejected | `RosterController` | `ROSTER-TC-SEC-003` |
| TC-COND-024 | Sales Staff denied by default | `RosterController` | `ROSTER-TC-SEC-004` |
| TC-COND-025 | PII encrypted in DB | `RosterEncryptionService` | `ROSTER-TC-SEC-005`, `ROSTER-TC-INT-002` |
| TC-COND-026 | No PII in logs | Logging config | `ROSTER-TC-SEC-006` |
| TC-COND-027 | Unauthorized attempt audited | `AuditLogService` | `ROSTER-TC-SEC-007` |
| TC-COND-028 | RosterImported event has no PII | Domain Event | `ROSTER-TC-INT-003` |
| TC-COND-029 | Audit log created for import result | `AuditLogService` | `ROSTER-TC-INT-004` |
| TC-COND-030 | Parser streaming mode | `ExcelParsingService` | `ROSTER-TC-PERF-001` |
| TC-COND-031 | Max file/row performance | Parser and memory behavior | `ROSTER-TC-PERF-002` |
| TC-COND-032 | Batch insert behavior | repositories | `ROSTER-TC-PERF-003` |
| TC-COND-033 | Normalize class name | `ClassNameNormalizer` | `ROSTER-TC-CLS-001` |
| TC-COND-034 | Auto-create missing class | `SchoolClassService` | `ROSTER-TC-CLS-002` |
| TC-COND-035 | Reuse existing class | `SchoolClassService` | `ROSTER-TC-CLS-003` |
| TC-COND-036 | Upsert student master | `StudentUpsertService` | `ROSTER-TC-CLS-004` |
| TC-COND-037 | Create class membership | `StudentClassMembershipService` | `ROSTER-TC-CLS-005` |
| TC-COND-038 | Create booking roster link with classId | `BookingRosterService` | `ROSTER-TC-CLS-006` |
| TC-COND-039 | Existing student class conflict rejected | `StudentClassMembershipService` | `ROSTER-TC-CLS-007` |
| TC-COND-040 | Import response includes class summary | `ImportResultDTO` | `ROSTER-TC-CLS-008` |
| TC-COND-041 | Multi-class E2E creates class/student/membership/roster rows | Integration | `ROSTER-TC-INT-005` |
| TC-COND-042 | JPA ManyToOne references use LAZY loading | Entity mapping | `ROSTER-TC-JPA-001` |
| TC-COND-043 | Student to SchoolClass membership persists through relationships | Entity mapping / repository | `ROSTER-TC-JPA-002` |
| TC-COND-044 | BookingRosterStudent links Booking, Student, SchoolClass and ImportBatch | Entity mapping / repository | `ROSTER-TC-JPA-003` |
| TC-COND-045 | RosterImportBatch has rosterStudents via mappedBy | Entity mapping | `ROSTER-TC-JPA-004` |
| TC-COND-046 | API responses use DTOs and do not serialize JPA entities | Controller/mapper boundary | `ROSTER-TC-JPA-005` |
| TC-COND-047 | Deleting/removing roster row does not cascade delete Student or SchoolClass | Cascade safety | `ROSTER-TC-JPA-006` |
| TC-COND-048 | Repository fetch queries avoid accidental N+1 for roster list/class summary | Repository query design | `ROSTER-TC-JPA-007` |

### TDS-04 — Test Techniques

| Technique | Applied To | Rationale |
|----------|------------|-----------|
| Equivalence Partitioning | valid/invalid file, valid/invalid row, existing/missing class | Cover normal and invalid inputs |
| Boundary Value Analysis | 50MB file limit, max row count, phone length | Verify boundaries |
| Decision Table Testing | role + booking ownership, student identity matching | Authorization and upsert logic |
| Error Guessing | malformed Excel, empty file, formula injection | Security and parser robustness |
| State Transition Testing | import batch status, class membership status | VALIDATING → SUCCESS/PARTIAL_SUCCESS/FAILED |
| Security Testing | encryption/no PII logs/unauthorized access | Sensitive child data protection |
| Data Normalization Testing | class name and full name normalization | Prevent duplicate class/student records |
| JPA Mapping Testing | entity relationships, FK constraints, cascade policy, lazy loading | Verify domain model matches EDS §7.3 |

### TDS-05 — Test Data Requirements

| Fixture ID | Type | Value / Logic | Mục đích |
|-----------|------|---------------|---------|
| `FX-ROSTER-001` | Mock file | `valid_students.xlsx` with 2 valid records | Happy path |
| `FX-ROSTER-002` | Mock file | `invalid_extension.txt` | Unsupported format |
| `FX-ROSTER-003` | Mock file | `empty.xlsx` | Empty file |
| `FX-ROSTER-004` | Mock file | `wrong_header.xlsx` | Template mismatch |
| `FX-ROSTER-005` | Mock file | `formula_injection.csv` | Upload security |
| `FX-ROSTER-006` | Mock file | `partial_invalid_rows.xlsx` | Partial success |
| `FX-ROSTER-007` | Mock file | `duplicate_rows.xlsx` | Duplicate in file |
| `FX-ROSTER-008` | Mock file | `all_invalid_rows.xlsx` | All invalid |
| `FX-ROSTER-009` | Mock file | `oversized_50mb_plus.xlsx` | File size limit |
| `FX-ROSTER-010` | JWT | `SCHOOL_REP` school A | Authorized user |
| `FX-ROSTER-011` | JWT | `SCHOOL_REP` school B | Unauthorized school |
| `FX-ROSTER-012` | JWT | `PARENT` | Forbidden |
| `FX-ROSTER-013` | JWT | `SALES_STAFF` no support scope | Forbidden by default |
| `FX-ROSTER-014` | Mock file | `multi_class_students.xlsx`: 6A1, 6A2, 7A1 | Multi-class classification |
| `FX-ROSTER-015` | DB seed | Existing `school_classes` 6A1 | Reuse existing class |
| `FX-ROSTER-016` | DB seed | Existing student already in 6A1 | Existing membership reuse |
| `FX-ROSTER-017` | DB seed | Existing student in 6A1 but import row says 6A2 | Class conflict |
| `FX-ROSTER-018` | DB seed | Booking + School + Student + SchoolClass + ImportBatch entity graph | JPA relationship persistence tests |
| `FX-ROSTER-019` | DB seed | BookingRosterStudent row linked to all parent entities | Join/fetch/DTO boundary tests |

---

## 4. Test Case Specification

### 4.1 Props Isolation Boilerplate

```java
@BeforeEach
void setUp() {
    Mockito.reset(
        rosterImportService,
        fileUploadSecurityValidator,
        rosterTemplateValidator,
        rosterRowValidator,
        schoolClassService,
        studentUpsertService,
        membershipService,
        bookingRosterService,
        auditLogService,
        eventPublisher
    );
}
```

### 4.2 Core Import Test Cases

#### ROSTER-TC-001 — Import danh sách học sinh hợp lệ thành công

| Field | Value |
|-------|-------|
| Severity | `CRITICAL` |
| Feature Under Test | `RosterController.importRoster()` + `RosterImportService.importRoster()` |
| Test File | `RosterControllerTest.java`, `RosterImportServiceTest.java` |
| TDD Phase | 🔴 RED |
| Condition Ref | `TC-COND-001` |
| Oracle Source | `EDS §2`, `EDS §11` |

Expected:

- Controller test: HTTP `201 Created`, `ApiResponse.success = true`, `data.status = SUCCESS`, service called once.
- Service test: parser, validator, class service, student upsert, membership service, booking roster service, audit and event publisher are called.
- Repository saves valid booking roster rows.

#### ROSTER-TC-002 — Import danh sách xử lý lỗi dòng thiếu dữ liệu

| Field | Value |
|-------|-------|
| Severity | `HIGH` |
| Feature Under Test | `RosterImportService` |
| Test File | `RosterImportServiceTest.java` |
| TDD Phase | 🔴 RED |
| Condition Ref | `TC-COND-002` |
| Oracle Source | `EDS §2` |

Expected:

- HTTP `200 OK` through controller when at least one row succeeds.
- `data.status = PARTIAL_SUCCESS`.
- `successCount = 1`, `failedCount = 1`.
- `errors[0].rowNumber` is correct.
- `errors[0].code = ROSTER_REQUIRED_FIELD_MISSING`.
- Valid row persisted; invalid row not persisted.

### 4.3 File Validation Test Cases

| TC ID | Title | Severity | Feature Under Test | Test File | Expected Result |
|-------|-------|----------|--------------------|-----------|-----------------|
| `ROSTER-TC-003` | Reject unsupported file extension | HIGH | `FileUploadSecurityValidator` | `FileUploadSecurityValidatorTest.java` | 400 `ROSTER_INVALID_FILE_FORMAT` |
| `ROSTER-TC-004` | Reject file size > 50MB | HIGH | `FileUploadSecurityValidator` | `FileUploadSecurityValidatorTest.java` | 413 `ROSTER_FILE_SIZE_EXCEEDED` |
| `ROSTER-TC-005` | Reject empty file | MEDIUM | `RosterTemplateValidator` | `RosterTemplateValidatorTest.java` | 400 `ROSTER_TEMPLATE_MISMATCH` |
| `ROSTER-TC-006` | Reject template header mismatch | HIGH | `RosterTemplateValidator` | `RosterTemplateValidatorTest.java` | 400 `ROSTER_TEMPLATE_MISMATCH` |
| `ROSTER-TC-007` | Reject macro-enabled Excel file | HIGH | `FileUploadSecurityValidator` | `FileUploadSecurityValidatorTest.java` | 400 `ROSTER_UPLOAD_SECURITY_REJECTED` |
| `ROSTER-TC-008` | Reject or sanitize CSV/Excel formula injection | CRITICAL | `FileUploadSecurityValidator` | `RosterUploadSecurityTest.java` | Unsafe cell rejected/sanitized; no formula persisted |

### 4.4 Row Validation and Duplicate Test Cases

| TC ID | Title | Severity | Feature Under Test | Test File | Expected Result |
|-------|-------|----------|--------------------|-----------|-----------------|
| `ROSTER-TC-009` | Missing required full name | HIGH | `RosterRowValidator` | `RosterRowValidatorTest.java` | Row error `ROSTER_REQUIRED_FIELD_MISSING`, field `fullName` |
| `ROSTER-TC-010` | Invalid parent phone format | HIGH | `RosterRowValidator` | `RosterRowValidatorTest.java` | Row error `ROSTER_INVALID_PARENT_PHONE` |
| `ROSTER-TC-011` | Invalid/future date of birth | MEDIUM | `RosterRowValidator` | `RosterRowValidatorTest.java` | Row error `ROSTER_INVALID_DATE_OF_BIRTH` |
| `ROSTER-TC-012` | Missing fallback identity fields | HIGH | `RosterRowValidator` | `RosterRowValidatorTest.java` | Row error `ROSTER_MISSING_IDENTITY_FALLBACK` |
| `ROSTER-TC-013` | Duplicate student within same file | HIGH | `RosterDuplicateDetector` | `RosterDuplicateDetectorTest.java` | Duplicate row receives `ROSTER_DUPLICATE_STUDENT`; duplicate row not persisted |
| `ROSTER-TC-014` | Duplicate student against existing booking roster | HIGH | `RosterDuplicateDetector` | `RosterDuplicateDetectorTest.java` | Existing duplicate rejected with `ROSTER_DUPLICATE_STUDENT` |

### 4.5 Import Policy and Batch Status Test Cases

| TC ID | Title | Severity | Feature Under Test | Expected Result |
|-------|-------|----------|--------------------|-----------------|
| `ROSTER-TC-015` | Partial success persists valid rows and returns failed row details | CRITICAL | `RosterImportService` | Valid rows persisted, invalid rows not persisted, batch `PARTIAL_SUCCESS`, HTTP 200, safe row errors |
| `ROSTER-TC-016` | All rows invalid returns ROSTER_ALL_ROWS_INVALID and saves nothing | CRITICAL | `RosterImportService` | HTTP 400, code `ROSTER_ALL_ROWS_INVALID`, no student rows, batch `FAILED` |
| `ROSTER-TC-017` | Duplicate import file hash is rejected or idempotent | MEDIUM | `RosterImportBatchService` | `ROSTER_IMPORT_ALREADY_EXISTS` or existing batch returned; no duplicate rows |
| `ROSTER-TC-018` | Import batch status becomes SUCCESS | HIGH | `RosterImportBatchService` | Batch status `SUCCESS`, counts match |
| `ROSTER-TC-019` | Import batch status becomes PARTIAL_SUCCESS | HIGH | `RosterImportBatchService` | Batch status `PARTIAL_SUCCESS`, counts correct |
| `ROSTER-TC-020` | Import batch status becomes FAILED | HIGH | `RosterImportBatchService` | Batch status `FAILED`, no rows persisted |

### 4.6 Class Classification Test Cases

| TC ID | Title | Severity | Feature Under Test | Test File | Expected Result |
|-------|-------|----------|--------------------|-----------|-----------------|
| `ROSTER-TC-CLS-001` | Normalize class names consistently | HIGH | `ClassNameNormalizer` | `ClassNameNormalizerTest.java` | `" 6A1 "`, `"6a1"` normalize to same key; no duplicate classes |
| `ROSTER-TC-CLS-002` | Auto-create missing class during import | CRITICAL | `SchoolClassService.findOrCreateClass` | `SchoolClassServiceTest.java` | Missing class `6A2` is inserted with `schoolId`, `academicYear`, `normalizedClassName`; `createdClass=true` in summary |
| `ROSTER-TC-CLS-003` | Reuse existing class during import | HIGH | `SchoolClassService.findOrCreateClass` | `SchoolClassServiceTest.java` | Existing class `6A1` reused; no duplicate class insert |
| `ROSTER-TC-CLS-004` | Upsert student master record | CRITICAL | `StudentUpsertService` | `StudentUpsertServiceTest.java` | New student is created if not found; existing student is reused by student code/identity hash/fallback |
| `ROSTER-TC-CLS-005` | Create or reuse student-class membership | CRITICAL | `StudentClassMembershipService` | `StudentClassMembershipServiceTest.java` | Membership created for new student/class/year; existing same membership reused |
| `ROSTER-TC-CLS-006` | Create booking roster link with classId | CRITICAL | `BookingRosterService` | `BookingRosterServiceTest.java` | `booking_roster_students` row contains `bookingId`, `studentId`, `classId`, `importBatchId`, `rowNumber` |
| `ROSTER-TC-CLS-007` | Reject existing student class conflict | CRITICAL | `StudentClassMembershipService` | `StudentClassMembershipServiceTest.java` | Existing student in 6A1 imported as 6A2 receives `ROSTER_STUDENT_CLASS_CONFLICT`; no membership change |
| `ROSTER-TC-CLS-008` | Response includes class summary | HIGH | `ImportResultDTO` | `RosterImportServiceTest.java` | Response has one summary item per class with `className`, `studentCount`, `createdClass` |

### 4.7 JPA Relationship and Persistence Test Cases

| TC ID | Title | Severity | Feature Under Test | Test File | Expected Result |
|-------|-------|----------|--------------------|-----------|-----------------|
| `ROSTER-TC-JPA-001` | Entity relationships use LAZY ManyToOne | HIGH | `Student`, `SchoolClass`, `StudentClassMembership`, `RosterImportBatch`, `BookingRosterStudent` | `RosterJpaMappingTest.java` | All parent references are mapped with `@ManyToOne(fetch = FetchType.LAZY)`; no `FetchType.EAGER` in roster entity relationships |
| `ROSTER-TC-JPA-002` | Persist student-class membership through JPA relationships | CRITICAL | `StudentClassMembershipRepository` | `RosterJpaPersistenceTest.java` | Saved membership references `Student` and `SchoolClass`; FK columns populated; relationship can be fetched when needed |
| `ROSTER-TC-JPA-003` | Persist booking roster link through relationships | CRITICAL | `BookingRosterStudentRepository` | `RosterJpaPersistenceTest.java` | Saved row links `Booking`, `Student`, `SchoolClass`, `RosterImportBatch`; unique `(booking_id, student_id)` enforced |
| `ROSTER-TC-JPA-004` | Import batch maps roster rows by `mappedBy` | HIGH | `RosterImportBatch` | `RosterJpaMappingTest.java` | `RosterImportBatch.rosterStudents` uses `@OneToMany(mappedBy = "importBatch")`; no join table is created |
| `ROSTER-TC-JPA-005` | API uses DTOs instead of serializing JPA entities | CRITICAL | Controller/mapper boundary | `RosterDtoBoundaryTest.java` | Response body contains IDs and summaries only; no nested `booking`, `student`, `schoolClass`, or `importBatch` entity graph |
| `ROSTER-TC-JPA-006` | Removing roster row does not cascade delete master data | CRITICAL | Cascade policy | `RosterCascadeSafetyTest.java` | Deleting/removing `BookingRosterStudent` leaves `Student`, `SchoolClass`, and `RosterImportBatch` intact |
| `ROSTER-TC-JPA-007` | Roster list/class summary query avoids N+1 | MEDIUM | Repository query/projection | `RosterRepositoryQueryTest.java` | Roster list/class summary uses projection or controlled fetch joins; no unbounded lazy loading loop |

### 4.8 Security and Privacy Test Cases

| TC ID | Title | Severity | Expected Result |
|-------|-------|----------|-----------------|
| `ROSTER-TC-SEC-001` | Unauthorized Roster Upload Guard | CRITICAL | School Rep from other school receives 403 `ROSTER_UNAUTHORIZED_BOOKING_ACCESS`, service not called, denied attempt audited |
| `ROSTER-TC-SEC-002` | Guest receives 401 | CRITICAL | HTTP 401, no service/repository call |
| `ROSTER-TC-SEC-003` | Parent receives 403 | CRITICAL | HTTP 403, no import performed |
| `ROSTER-TC-SEC-004` | Sales Staff denied by default unless support scope is explicitly granted | CRITICAL | Sales Staff without support scope receives 403 |
| `ROSTER-TC-SEC-005` | Parent phone and safety notes are encrypted in DB | CRITICAL | Raw DB columns do not contain plaintext; masked fields are safe |
| `ROSTER-TC-SEC-006` | Logs do not contain parent phone, identity number, health/safety notes, or uploaded row content | CRITICAL | Captured logs contain no raw PII values from fixtures |
| `ROSTER-TC-SEC-007` | Unauthorized attempt creates audit log | HIGH | Audit record contains actor, bookingId, action, result `DENIED`, timestamp, reason code |

### 4.9 Performance and Integration Test Cases

| TC ID | Title | Severity | Expected Result |
|-------|-------|----------|-----------------|
| `ROSTER-TC-PERF-001` | Parser uses streaming mode for file > 1MB | MEDIUM | Parser chooses streaming strategy for files >1MB |
| `ROSTER-TC-PERF-002` | 50MB or max-row file does not exceed memory threshold | MEDIUM | File <=50MB or <=2,000 rows completes within target and memory threshold |
| `ROSTER-TC-PERF-003` | Batch insert is used instead of one insert per row | MEDIUM | Repository batch save is called once or in configured chunks, not once per row |
| `ROSTER-TC-INT-001` | Multipart upload E2E saves valid rows | CRITICAL | HTTP 201, import batch exists, booking roster rows exist |
| `ROSTER-TC-INT-002` | DB stores encrypted fields, not plaintext | CRITICAL | Raw DB query does not return plaintext parent phone/notes |
| `ROSTER-TC-INT-003` | RosterImported event emitted without PII | HIGH | Event payload includes counts and IDs only; no fullName, phone, identity, or notes |
| `ROSTER-TC-INT-004` | Audit log created for import result | HIGH | Audit log exists for success/partial success/failure result without PII |
| `ROSTER-TC-INT-005` | Multi-class upload E2E creates class/student/membership/roster rows | CRITICAL | File with 6A1/6A2/7A1 creates/reuses `school_classes`, upserts `students`, creates memberships and booking roster links; response classSummary counts correct |
| `ROSTER-TC-INT-006` | Full import persists a valid JPA relationship graph | CRITICAL | After import, DB rows join correctly across `bookings`, `roster_import_batches`, `students`, `school_classes`, `student_class_memberships`, and `booking_roster_students` |

---

## 5. Red-Green-Refactor Tracker

### 5.1 Controller Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN commit | 🔵 REFACTOR note |
|-------|-----------|-----------------|-----------------|------------------|
| `ROSTER-TC-001` | `RosterControllerTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-003` | `RosterControllerTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-004` | `RosterControllerTest.java` | `[ ]` | `[ ]` | |
| `ROSTER-TC-005` | `RosterControllerTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-006` | `RosterControllerTest.java` | `[x]` | `[x]` | |

### 5.2 Service Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN commit | 🔵 REFACTOR note |
|-------|-----------|-----------------|-----------------|------------------|
| `ROSTER-TC-002` | `RosterImportServiceTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-015` | `RosterImportServiceTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-016` | `RosterImportServiceTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-017` | `RosterImportBatchServiceTest.java` | `[ ]` | `[ ]` | |
| `ROSTER-TC-018` | `RosterImportBatchServiceTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-019` | `RosterImportBatchServiceTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-020` | `RosterImportBatchServiceTest.java` | `[x]` | `[x]` | |

### 5.3 Parser / Validator Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN commit | 🔵 REFACTOR note |
|-------|-----------|-----------------|-----------------|------------------|
| `ROSTER-TC-007` | `FileUploadSecurityValidatorTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-008` | `RosterUploadSecurityTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-009` | `RosterRowValidatorTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-010` | `RosterRowValidatorTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-011` | `RosterRowValidatorTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-012` | `RosterRowValidatorTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-013` | `RosterDuplicateDetectorTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-014` | `RosterDuplicateDetectorTest.java` | `[x]` | `[x]` | |

### 5.4 Classification Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN commit | 🔵 REFACTOR note |
|-------|-----------|-----------------|-----------------|------------------|
| `ROSTER-TC-CLS-001` | `ClassNameNormalizerTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-CLS-002` | `SchoolClassServiceTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-CLS-003` | `SchoolClassServiceTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-CLS-004` | `StudentUpsertServiceTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-CLS-005` | `StudentClassMembershipServiceTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-CLS-006` | `BookingRosterServiceTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-CLS-007` | `StudentClassMembershipServiceTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-CLS-008` | `RosterImportServiceTest.java` | `[ ]` | `[ ]` | |

### 5.5 Security / Privacy Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN commit | 🔵 REFACTOR note |
|-------|-----------|-----------------|-----------------|------------------|
| `ROSTER-TC-SEC-001` | `RosterControllerSecurityTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-SEC-002` | `RosterControllerSecurityTest.java` | `[ ]` | `[ ]` | |
| `ROSTER-TC-SEC-003` | `RosterControllerSecurityTest.java` | `[ ]` | `[ ]` | |
| `ROSTER-TC-SEC-004` | `RosterControllerSecurityTest.java` | `[x]` | `[x]` | |
| `ROSTER-TC-SEC-005` | `RosterEncryptionIntegrationTest.java` | `[ ]` | `[ ]` | |
| `ROSTER-TC-SEC-006` | `RosterPrivacyLogTest.java` | `[ ]` | `[ ]` | |
| `ROSTER-TC-SEC-007` | `RosterAuditTest.java` | `[ ]` | `[ ]` | |

### 5.6 JPA Relationship Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN commit | 🔵 REFACTOR note |
|-------|-----------|-----------------|-----------------|------------------|
| `ROSTER-TC-JPA-001` | `RosterJpaMappingTest.java` | `[ ]` | `[ ]` | |
| `ROSTER-TC-JPA-002` | `RosterJpaPersistenceTest.java` | `[ ]` | `[ ]` | |
| `ROSTER-TC-JPA-003` | `RosterJpaPersistenceTest.java` | `[ ]` | `[ ]` | |
| `ROSTER-TC-JPA-004` | `RosterJpaMappingTest.java` | `[ ]` | `[ ]` | |
| `ROSTER-TC-JPA-005` | `RosterDtoBoundaryTest.java` | `[ ]` | `[ ]` | |
| `ROSTER-TC-JPA-006` | `RosterCascadeSafetyTest.java` | `[ ]` | `[ ]` | |
| `ROSTER-TC-JPA-007` | `RosterRepositoryQueryTest.java` | `[ ]` | `[ ]` | |

### 5.7 Integration / Performance Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN commit | 🔵 REFACTOR note |
|-------|-----------|-----------------|-----------------|------------------|
| `ROSTER-TC-PERF-001` | `RosterParserPerformanceTest.java` | `[ ]` | `[ ]` | |
| `ROSTER-TC-PERF-002` | `RosterParserPerformanceTest.java` | `[ ]` | `[ ]` | |
| `ROSTER-TC-PERF-003` | `RosterBatchInsertTest.java` | `[ ]` | `[ ]` | |
| `ROSTER-TC-INT-001` | `RosterImportIntegrationTest.java` | `[ ]` | `[ ]` | |
| `ROSTER-TC-INT-002` | `RosterEncryptionIntegrationTest.java` | `[ ]` | `[ ]` | |
| `ROSTER-TC-INT-003` | `RosterEventIntegrationTest.java` | `[ ]` | `[ ]` | |
| `ROSTER-TC-INT-004` | `RosterAuditIntegrationTest.java` | `[ ]` | `[ ]` | |
| `ROSTER-TC-INT-005` | `RosterMultiClassImportIntegrationTest.java` | `[ ]` | `[ ]` | |
| `ROSTER-TC-INT-006` | `RosterRelationshipIntegrationTest.java` | `[ ]` | `[ ]` | |

### 5.8 Red Gate Protocol

Red Phase must compile and fail meaningfully due to missing implementation, not because test classes or DTOs do not exist.

Recommended stub:

```java
@PostMapping(value = "/{bookingId}/rosters/import", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
public ResponseEntity<ApiResponse<ImportResultDTO>> importRoster(
        @PathVariable UUID bookingId,
        @RequestParam("file") MultipartFile file
) {
    throw new UnsupportedOperationException("Not implemented — Red Phase stub");
}
```

---

## 6. Entry / Exit Criteria

### 6.1 Entry Criteria

- [ ] EDS `VTK-SCH-ROSTER-IMP-001` reviewed.
- [ ] Approved roster template columns defined.
- [ ] Booking module can provide `schoolId` and `academicYear`.
- [ ] Testcontainers PostgreSQL available for integration tests.

### 6.2 Exit Criteria (DoD)

- [ ] `mvn test` passes for backend module.
- [ ] Red Gate passed and documented.
- [ ] Test coverage ≥ 80% line coverage for service/parser/classification logic.
- [ ] File validation tests pass.
- [ ] Row validation tests pass.
- [ ] Partial success policy tests pass.
- [ ] Duplicate detection tests pass.
- [ ] Multi-class classification tests pass.
- [ ] `school_classes` auto-create/reuse tests pass.
- [ ] `students` upsert tests pass.
- [ ] `student_class_memberships` tests pass.
- [ ] `booking_roster_students` link tests pass.
- [ ] JPA relationship mapping tests pass.
- [ ] DTO boundary tests confirm no entity graph is serialized.
- [ ] Cascade safety tests confirm roster rows do not delete student/class master data.
- [ ] Repository tests confirm class summary/roster list avoids accidental N+1 behavior.
- [ ] Authorization matrix tests pass.
- [ ] Audit log tests pass.
- [ ] RosterImported event contains no PII.
- [ ] Parser streaming/memory tests pass or are manually verified.
- [ ] Test data is synthetic.
- [ ] Plaintext synthetic PII appears only in input fixtures.
- [ ] DB assertions verify encrypted storage.
- [ ] Log assertions verify no PII appears in logs.

---

## 7. Rollback Plan

```bash
# Rollback code deployment
kubectl rollout undo deployment/ventourkid-api
kubectl rollout status deployment/ventourkid-api
```

Data rollback must be import-batch-scoped:

```sql
-- Review only; do not run without approval
SELECT * FROM roster_import_batches WHERE id = '[import_batch_id]';
SELECT * FROM booking_roster_students WHERE import_batch_id = '[import_batch_id]';
```

Do not delete `students` or `school_classes` automatically if they may be reused by other bookings. Cleanup must be approved and audit-preserving.

---

## 8. CASE 2.0 Anti-Pattern Detection

| AP detected | TC ID / Section | Mô tả | Fix action | Fixed? |
|-------------|-----------------|-------|------------|--------|
| AP-AI-003 | `ROSTER-TC-002` | Partial success policy ambiguous | Define fixed policy in EDS/TDD | `[x]` |
| AP-AI-004 | `ROSTER-TC-001` | Controller test verified repository directly | Split controller/service expectations | `[x]` |
| AP-AI-001 | TDS-02/TDS-03 | Missing references for upload security, duplicate, audit | Add ADR/test basis/conditions | `[x]` |
| AP-AI-005 | Response contract | Expected status used “201/207/400 tùy nghiệp vụ” | Replace with fixed ApiResponse contract | `[x]` |
| AP-AI-003 | Classification design | Multi-class import behavior was implicit | Add ADR-007/008/009 and classification tests | `[x]` |
| AP-AI-004 | Data model | Student and roster data could be mixed | Add tests for `students`, memberships and `booking_roster_students` separation | `[x]` |
| AP-AI-003 | JPA relationships | EDS originally described FK fields but not object relationships | Add ADR-010, EDS §7.3 and JPA mapping tests | `[x]` |

---

## 9. Final Verification Commands

```bash
./mvnw test -Dtest="com.ventourkids.features.roster.*Test"
./mvnw test -Dtest="*Roster*IntegrationTest"
```

Grep checks:

```bash
grep -R "parent_phone[^_].*varchar\|identity_number[^_].*varchar" src/main/resources/db/migration src/main/java || true
grep -R "students.*class_name\|private String className" src/main/java/com/ventourkids/features/school src/main/java/com/ventourkids/features/roster || true
grep -R "fullName\|parentPhone\|identityNumber\|medicalNotes\|allergyNotes" logs || true
```

Expected:

- No plaintext PII storage columns except masked/hash fields.
- No `class_name` directly on `students` entity.
- No raw PII values in logs.
