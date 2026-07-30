# Student Roster Import - Implementation Status

> **⚠ Cập nhật 2026-07-29:** phần dưới mô tả đợt refactor "booking-scoped privacy model" ban đầu (chỉ 3 bảng). Module NAY đã mở rộng thành hệ thống roster-chuyến đầy đủ — xem banner trong `EDS_Student_Roster_Import.md` v2.0. Không còn "chỉ 3 bảng".

## Current Model

Status: booking-scoped privacy model + mở rộng roster-chuyến.

Bảng roster hiện có (không còn chỉ 3):

- `roster_import_batches`, `booking_roster_students` (thêm `operation_plan_id`), `roster_audit_events`
- `booking_roster_accompanying` (người lớn đi kèm), `roster_student_medical` (y tế), `parent_child_links`/`parent_links`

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

## Đã bổ sung sau đợt refactor (2026-07-29)

- **F2 linkage:** `booking_roster_students.operation_plan_id NOT NULL` — roster gắn Operation Plan; attendance/livestream/tracking/parent-link tiêu thụ qua đây (`booking_roster_student_id`).
- **Accompanying adults** (`booking_roster_accompanying`), **medical** (`roster_student_medical`, severity NONE/LOW/MEDIUM/CRITICAL), **parent-child links**, **vehicle assignment** (`RosterVehicleAssignmentService`, scope `VEHICLE_ASSIGNMENT`).
- **Re-import modes** (REPLACE/SKIP_EXISTING/UPDATE_EXISTING) + **scopes** (STUDENTS/ACCOMPANYING/VEHICLE_ASSIGNMENT).

## Follow-Up còn lại

- Kiểm tra `RosterRetentionService` đã có scheduled job wrapper chưa (retention tự động).
