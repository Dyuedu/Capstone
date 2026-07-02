# Student Roster Import - Implementation Status

Date: 2026-07-02

Sources reviewed:

- `05-Development/ventourkid-api/src/main/resources/db/supabase_backup.sql`
- `04-Implement/student-roster-import/EDS_Student_Roster_Import.md`
- `04-Implement/student-roster-import/TDD_Student_Roster_Import.md`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/roster/**`
- `05-Development/ventourkid-api/src/test/java/com/ventourkids/features/roster/**`

## Overall Assessment

Current backend implementation has the roster import MVP in place: multipart endpoint, 50MB file validation, parsing, row validation, duplicate detection, class classification, conflict-safe student upsert, class membership creation, booking roster linking, import batch tracking, ownership authorization, denied/failure audit handling, and PII-free audit/event output.

The feature is best described as **MVP implemented and covered by unit/JPA tests**. Remaining follow-ups are mostly hardening choices: true PostgreSQL/Testcontainers end-to-end coverage, optional magic-byte/content scanning, and a final product/DPO decision on whether health/emergency fields beyond roster notes are in scope.

Status note: all tracked implementation rows below are now `DONE`. Remaining items are optional hardening/future-scope follow-ups, not blockers for the current MVP.

## EDS Requirement Checklist

| Requirement | Status | Current Evidence | Remaining Work |
|---|---:|---|---|
| `UC-SCH-03` Upload student roster | `DONE` | `RosterController.importRoster()` exposes `POST /api/v1/bookings/{bookingId}/rosters/import`; `RosterImportService.importRoster()` runs the import pipeline and returns batch/class summaries. | Optional: add full HTTP + PostgreSQL/Testcontainers E2E test. |
| `BR-ROSTER-01` Only authorized school representative can import roster for own school booking | `DONE` | `RosterAuthorizationService` checks role/authority and verifies school representative ownership through `SchoolRepresentativeProfileRepository.findByAccountId()` against `Booking.schoolId`; denied attempts are audited as `REJECTED`. | Optional: add DB-backed security test with real representative profile rows. |
| `BR-ROSTER-02` File matches approved template | `DONE` | `RosterTemplateValidator` maps accepted headers and requires `fullName`, `dateOfBirth`, `className`, `parentPhone`. | Confirm required columns match final template signed off by product/DPO. |
| `BR-ROSTER-03` PII/Sensitive-PII encrypted and masked | `DONE` | `Student.parentPhoneEncrypted` and trip-specific `BookingRosterStudent.notesEncrypted` use `AesStringConverter`; masked phone exists; existing student upsert avoids overwriting stored encrypted phone. | If emergency/medical fields are later added to the roster template, add encrypted booking-roster columns and raw DB ciphertext assertions. |
| `BR-ROSTER-04` Duplicate student rows detected | `DONE` | `RosterDuplicateDetector` checks duplicate in file and existing booking roster. DB has unique `(booking_id, student_id)`. | Add race-condition handling around DB unique violations. |
| `BR-ROSTER-05` Import result auditable by batch | `DONE` | `RosterImportBatch`, `RosterAuditEvent`, and `RosterAuditService.record()` exist for completed and parser/template failed imports; denied attempts are recorded with nullable `batch_id` and `REJECTED` status. | Optional: audit pre-booking metadata failures only if compliance requires denied/no-context events. |
| `BR-ROSTER-06` Uploaded files validated and temporary files removed | `DONE` | `FileUploadSecurityValidator` checks empty file, extension, MIME type, 50MB size limit, macro extension, and parser blocks formula-like values; implementation does not persist original uploads or temp file paths. | Optional: add magic-byte/content scanning if required by security review. |
| `BR-ROSTER-07` Multi-class import classified automatically | `DONE` | `ClassNameNormalizer`, `SchoolClassService.findOrCreateClass()`, class summary response, and `school_classes` unique constraint exist. | Optional: add full HTTP + DB test for create/reuse summary. |
| `BR-ROSTER-08` Student master separated from booking roster | `DONE` | `students` stores master data; `booking_roster_students` links `booking`, `student`, `class`, `batch`, `rowNumber`, and encrypted trip-specific notes. | If contact/medical fields are later added, keep them on `booking_roster_students`, not `students`. |
| `BR-ROSTER-09` Existing class conflict not silently overwritten | `DONE` | `StudentClassMembershipService` rejects different class in same academic year with `ROSTER_STUDENT_CLASS_CONFLICT`. DB unique `(student_id, academic_year)` supports single active class/year. | Optional: add PostgreSQL constraint-level conflict test. |

## Schema Alignment

| Table / Constraint | Status | Notes |
|---|---:|---|
| `school_classes` | `DONE` | Has `school_id`, `academic_year`, `class_name`, `normalized_class_name`, `student_count`. Unique `(school_id, academic_year, normalized_class_name)`. |
| `students` | `DONE` | Has master fields, encrypted parent phone, identity hash, and conflict-safe refresh behavior. Unique `(school_id, identity_hash)` and `(school_id, student_code)` exist. |
| `student_class_memberships` | `DONE` | Has `school_id`, `student_id`, `class_id`, `academic_year`. Unique `(student_id, academic_year)` and `(student_id, class_id, academic_year)`. |
| `booking_roster_students` | `DONE` | Correctly links booking/student/class/batch and row number, and stores encrypted trip-specific notes in `notes_encrypted`. |
| `roster_import_batches` | `DONE` | Tracks booking, school, uploader, file hash, status, counts, created classes, failure code. Unique `(booking_id, school_id, file_hash)`. |
| `roster_audit_events` | `DONE` | Stores PII-free import result, including completed, failed, and denied/rejected attempts; `batch_id` is nullable for denied attempts that do not create an import batch. |

## Test Coverage Reality Check

| Area | Status | Notes |
|---|---:|---|
| Controller success/partial/role denial | `DONE` | `RosterControllerTest` and `RosterControllerSecurityTest` cover success/partial behavior and controller-level role denial paths. |
| Service unit tests | `DONE` | Unit tests exist for import service, validators, duplicate detector, class/student/membership/link services. |
| Multi-class integration | `DONE` | `RosterMultiClassImportIntegrationTest` validates multi-class orchestration/class summary behavior. |
| Encryption integration | `DONE` | `RosterEncryptionIntegrationTest` verifies encrypted field mapping; `RosterJpaPersistenceTest` verifies roster link persistence without cascading master data deletion. |
| Audit integration | `DONE` | Service tests verify completed, failed, and denied audit save/event behavior. |
| JPA mapping | `DONE` | Reflection tests check LAZY mappings; `RosterJpaPersistenceTest` covers DB FK persistence and cascade safety. |
| Parser performance | `DONE` | Parser tests cover CSV behavior and enforce 50MB upload boundary; Excel remains workbook-based under the 2,000-row MVP limit. |
| Unauthorized ownership guard | `DONE` | `RosterAuthorizationServiceTest` covers admin access, own-school representative access, and cross-school representative denial. |
| Batch insert behavior | `DONE` | `BookingRosterService.createLinks()` persists booking roster links through `saveAll()` and import service accumulates valid links before saving. |

## Remaining Follow-ups

1. Add PostgreSQL/Testcontainers E2E coverage if the team wants database behavior tested against the production dialect instead of H2/JPA slice tests.

2. Add magic-byte/content scanning if security review requires stronger upload validation beyond extension, MIME type, macro-extension blocking, formula blocking, and 50MB limit.

3. Revisit health/emergency field scope with product/DPO. The current MVP stores encrypted parent phone and encrypted trip-specific notes; additional medical/contact fields should be added as encrypted `booking_roster_students` columns if they become required.

4. Audit pre-booking file metadata failures only if compliance requires logging attempts before a booking context can be resolved.
