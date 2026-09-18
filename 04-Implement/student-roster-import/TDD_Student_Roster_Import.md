# TEST-DRIVEN DEVELOPMENT SPECIFICATION
# Student Roster Import - Booking-Scoped Privacy Model

> **⚠ Đối chiếu code (2026-07-29):** TDD này chỉ phủ import HỌC SINH. Module đã mở rộng (xem `EDS_Student_Roster_Import.md` v2.0): cần bổ sung test cho **accompanying adults** (role/dedupe/phone), **medical** (severity, PUT medical), **re-import modes** (REPLACE/SKIP_EXISTING/UPDATE_EXISTING) + **scopes** (STUDENTS/ACCOMPANYING/VEHICLE_ASSIGNMENT), gate `ROSTER_BOOKING_NOT_CONFIRMED`/`ROSTER_LOCKED`, và `operation_plan_id` linkage (F2). Chạy `*Roster*` test.

## 1. Scope

This TDD covers import of student roster rows into booking-scoped storage:

- `roster_import_batches`
- `booking_roster_students`
- `roster_audit_events`

The module must not depend on school-level student/class master tables. The following services/entities/repositories are intentionally out of scope and must not be used:

- `Student`
- `SchoolClass`
- `StudentClassMembership`
- `StudentUpsertService`
- `SchoolClassService`
- `StudentClassMembershipService`

## 2. Test Conditions

| Condition | Target | Expected |
|---|---|---|
| Valid upload | `RosterController`, `RosterImportService` | `201 Created`, `SUCCESS`, batch + roster rows persisted |
| Partial invalid rows | `RosterImportService` | `200 OK`, `PARTIAL_SUCCESS`, only valid rows persisted |
| All invalid rows | `RosterImportService` | `400`, `FAILED`, no roster rows persisted |
| Duplicate same file | `RosterDuplicateDetector` | row error `ROSTER_DUPLICATE_STUDENT` |
| Duplicate same booking | `RosterDuplicateDetector` | row error `ROSTER_DUPLICATE_STUDENT` |
| Same student other booking | `RosterDuplicateDetector` | allowed |
| Duplicate file hash | `RosterImportBatchService` | `ROSTER_IMPORT_ALREADY_EXISTS` |
| Class summary | `RosterImportService` | grouped by `normalized_class_name` |
| PII encryption | `BookingRosterStudent` | encrypted fields use `AesStringConverter` |
| Retention anonymization | `RosterRetentionService` | expired active rows anonymized, audit written |
| Unauthorized upload | `RosterAuthorizationService`, `RosterController` | `403`, denied audit |

## 3. Required Unit Tests

### Controller

- `returnsCreatedForSuccessfulImport`
- `returnsOkForPartialSuccess`
- `rejectsSalesStaffByDefault`
- `importRoster_Guest_Returns401`
- `importRoster_Parent_Returns403`

### Parser And Validation

- accepts valid CSV/XLSX headers
- rejects missing required headers
- rejects unsupported file format
- rejects macro-enabled Excel
- rejects formula-like cells
- rejects invalid DOB, parent phone, blank class name, missing identity fallback

### Import Service

- all valid rows produce `SUCCESS`
- valid rows are sent to `BookingRosterService.createRows`
- class summary is calculated from row `className`
- partial invalid rows produce `PARTIAL_SUCCESS`
- all invalid rows produce `FAILED` and throw `RosterImportException`
- import response contains no raw PII

### Duplicate Detector

- duplicate in same file by `rosterIdentityHash`
- duplicate existing active booking row by `rosterIdentityHash`
- duplicate existing active booking row by `studentCodeHash`
- no duplicate when same identity appears in another booking

### Retention

- expired active roster rows clear encrypted PII and become `ANONYMIZED`
- non-expired rows remain unchanged
- expired batches become `ANONYMIZED`
- `ROSTER_ANONYMIZED` audit event is written without PII

## 4. Required Integration/JPA Tests

- `BookingRosterStudent` has LAZY `ManyToOne` only to `Booking` and `RosterImportBatch`.
- `RosterImportBatch` has LAZY `ManyToOne` to `Booking`.
- `BookingRosterStudent` persists booking id, school id, batch id, class name, normalized class name, hashes, retention deadline.
- Unique active roster identity prevents duplicate active rows in same booking.
- Unique active student code prevents duplicate active coded rows in same booking.
- Deleted obsolete master types are not referenced by roster services/tests.

## 5. Acceptance Commands

```powershell
.\mvnw.cmd -q -DskipTests compile
.\mvnw.cmd -q -Dtest=*Roster* test
```

Both commands must pass.

## 6. Documentation Checks

Search checks:

```powershell
rg "StudentUpsertService|SchoolClassService|StudentClassMembershipService|student_class_memberships|school_classes|students is master" 04-Implement/student-roster-import
```

Expected: no active design statement depends on student/class master data. Mentions are allowed only when explicitly marked obsolete/out of scope.
