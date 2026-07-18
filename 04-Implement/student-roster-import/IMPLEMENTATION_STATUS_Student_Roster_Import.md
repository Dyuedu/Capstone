# Student Roster Import - Implementation Status

## Current Model

Status: refactored to booking-scoped privacy model.

The roster import feature now targets only:

- `roster_import_batches`
- `booking_roster_students`
- `roster_audit_events`

The previous school-level master model is obsolete for roster import:

- `students`
- `school_classes`
- `student_class_memberships`

## Completed

- Import rows are persisted directly into `booking_roster_students`.
- Class grouping is calculated from `class_name` and `normalized_class_name` on roster rows.
- Duplicate detection is scoped to a booking by `roster_identity_hash` and `student_code_hash`.
- Import batches include retention metadata.
- Roster rows include anonymization metadata.
- Audit events are PII-free and support import/retention actions.
- `features.roster.repository.BookingRepository` has been removed to avoid bean-name collision with the booking module repository.
- Frontend roster upload API unwraps `ApiResponse.data`.
- EDS/TDD have been rewritten for the booking-scoped model.

## Verification

Commands run:

```powershell
.\mvnw.cmd -q -DskipTests compile
.\mvnw.cmd -q -Dtest=*Roster* test
```

Both passed after refactor.

## Follow-Up

- Attendance, face, media, and tracking modules still use `student_id` concepts outside this roster refactor scope. If those flows need to consume imported roster rows, plan a separate migration to `booking_roster_student_id`.
- Add a scheduled job wrapper for `RosterRetentionService` if automatic retention cleanup should run without manual/admin trigger.
