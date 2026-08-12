# ENGINEERING DESIGN SPECIFICATION
# Student Roster Import - Booking-Scoped Privacy Model

| Field | Value |
|-------|-------|
| **Version** | `2.0` |
| **Date** | `2026-07-29` |
| **Status** | `Reconciled to code` |

> ## ⚠ HIỆN TRẠNG CODE (2026-07-29) — module đã MỞ RỘNG nhiều so với tài liệu
> Tài liệu này (mô hình students-import) vẫn ĐÚNG cho phần import học sinh, nhưng `features.roster` NAY là hệ thống roster-chuyến đầy đủ. Các phần **đã có trong code nhưng CHƯA có trong tài liệu này** (`RosterController` @ `/api/v1/bookings/{bookingId}/rosters`):
> - **`operation_plan_id NOT NULL` trên `booking_roster_students`** (F2 — gắn roster vào Operation Plan; xem KTBMS-OPPLAN). Bổ sung vào Required fields §2.3.
> - **Re-import mode + scope:** `POST /import` nhận `reImportMode` (`REPLACE | SKIP_EXISTING(default) | UPDATE_EXISTING`) và `importScope` (`STUDENTS(default) | ACCOMPANYING | VEHICLE_ASSIGNMENT`).
> - **Người lớn đi kèm (accompanying):** bảng `booking_roster_accompanying` + endpoint `GET/POST /accompanying`, `POST /accompanying/guide`, `DELETE /accompanying/{id}`. Role `AccompanyingParticipantRole = TEACHER | ACCOMPANYING_PARENT | TOUR_GUIDE | MEDICAL_STAFF`; status `AccompanyingRosterStatus = ACTIVE | WITHDRAWN | ANONYMIZED | DELETED`; provision status; xếp xe qua `operation_vehicle_id`.
> - **Y tế học sinh:** `roster_student_medical` + `GET /students/medical`, `GET/PUT /students/{id}/medical`. `MedicalSeverity = NONE | LOW | MEDIUM | CRITICAL` (nuôi gate G17 dị ứng bữa ăn ở Operation Plan).
> - **Parent-child links** (`parent_child_links` / `parent_links`) — liên kết phụ huynh↔học sinh (nuôi tracking/livestream/attendance của phụ huynh).
> - **Query endpoints:** `GET /students` (paged), `/students/notes`, `/students/{id}`, `GET /imports/{batchId}` (batch status), `GET /operation-plan` (ref OperationPlan của booking).
> - **Mã hoá PII:** `AesStringConverter` (AES) cho các cột `*_encrypted`; `RosterRetentionService` (anonymize theo hạn); `RosterAuthorizationService` (scope quyền); `FileUploadSecurityValidator`.
> - **`RosterImportStatus` đầy đủ:** `STARTED, SUCCESS, PARTIAL_SUCCESS, FAILED, REJECTED, ANONYMIZED` (§5 chỉ nêu SUCCESS/PARTIAL_SUCCESS).
> - **Gate import:** `ROSTER_BOOKING_NOT_CONFIRMED` (chỉ import khi booking CONFIRMED), `ROSTER_LOCKED` (sau khi Ops chốt danh sách — `roster_locked_at`).
> - **Error codes bổ sung** (§7): `ROSTER_CLASS_AUTO_CREATE_FAILED`, `ROSTER_DUPLICATE_ACCOMPANYING`, `ROSTER_INVALID_PARTICIPANT_ROLE`, `ROSTER_INVALID_ACCOMPANYING_PHONE`, `ROSTER_BOOKING_NOT_CONFIRMED`, `ROSTER_LOCKED`. *(`ROSTER_IMPORT_ALREADY_EXISTS` trong §7 không có trong `RosterErrorCode` enum — dedupe file trả lỗi khác.)*
> `ddl-auto: none` — schema qua SQL tay.

## 1. Module Overview

Student Roster Import cho phep dai dien truong upload file Excel/CSV danh sach hoc sinh cho mot booking/tour cu the. He thong khong luu hoc sinh nhu master data dai han. Moi dong hoc sinh duoc luu trong `booking_roster_students`, scoped theo `booking_id`, co ma hoa PII, hash phuc vu dedupe trong booking, va co retention/anonymization.

## 2. Data Model

### 2.1 Tables

Chi con 3 bang roster:

- `roster_import_batches`: mot lan upload file roster cho mot booking.
- `booking_roster_students`: tung dong hoc sinh cua booking, co PII ma hoa/hash/mask.
- `roster_audit_events`: audit khong chua PII cho import va cleanup.

Khong con dung cac bang master sau trong module roster:

- `students`
- `school_classes`
- `student_class_memberships`

### 2.2 Relationships

```text
schools 1 --- N roster_import_batches
bookings 1 --- N roster_import_batches
bookings 1 --- N booking_roster_students
schools 1 --- N booking_roster_students
roster_import_batches 1 --- N booking_roster_students
roster_import_batches 1 --- N roster_audit_events
```

`schools` va `bookings` van la scope chinh de phan quyen, hop dong, booking lifecycle va audit.

### 2.3 `booking_roster_students`

Required fields:

- `id`
- `booking_id`
- `school_id`
- `import_batch_id`
- `row_number`
- `full_name_encrypted`
- `roster_identity_hash`
- `class_name`
- `normalized_class_name`
- `roster_status`
- `retention_expires_at`
- `created_at`
- `updated_at`

Optional/privacy fields:

- `full_name_masked`
- `date_of_birth_encrypted`
- `gender`
- `student_code_hash`
- `parent_name_encrypted`
- `parent_phone_encrypted`
- `parent_phone_masked`
- `notes_encrypted`
- `anonymized_at`

Unique rules:

- Active rows must be unique by `(booking_id, roster_identity_hash)`.
- Active rows with student code must be unique by `(booking_id, student_code_hash)`.

### 2.4 `roster_import_batches`

Stores file metadata and import result:

- `booking_id`
- `school_id`
- `uploaded_by_account_id`
- `file_name`
- `file_hash`
- `status`
- `total_rows`
- `success_rows`
- `failed_rows`
- `failure_code`
- `retention_expires_at`
- `anonymized_at`
- `started_at`
- `completed_at`

Unique rule: `(booking_id, school_id, file_hash)` prevents duplicate import of the same file.

### 2.5 `roster_audit_events`

PII-free audit fields:

- `batch_id`
- `booking_id`
- `school_id`
- `actor_account_id`
- `action`
- `status`
- `total_rows`
- `success_rows`
- `failed_rows`
- `reason_code`
- `metadata`
- `created_at`

Allowed actions: `IMPORT_STARTED`, `IMPORT_COMPLETED`, `IMPORT_FAILED`, `IMPORT_DENIED`, `ROSTER_ANONYMIZED`, `ROSTER_DELETED`.

## 3. Import Flow

1. Client calls `POST /api/v1/bookings/{bookingId}/rosters/import`.
2. System validates authentication and booking visibility.
3. System validates file type, size, MIME, template header, and formula-like cells.
4. System parses Excel/CSV into normalized rows.
5. System validates required row fields.
6. System computes:
   - `file_hash`
   - `student_code_hash`
   - `roster_identity_hash`
   - `normalized_class_name`
7. System rejects duplicate rows within the same file or same active booking roster.
8. System creates one `roster_import_batches` record.
9. System writes valid rows directly to `booking_roster_students`.
10. System returns PII-free import summary and writes `roster_audit_events`.

## 4. Privacy And Retention

Default retention:

- `roster.retention.days=30`
- `roster.retention.cleanup-mode=ANONYMIZE`

Retention deadline:

- `booking.desired_tour_date + retention days`
- fallback: current time + retention days

When retention expires:

- clear encrypted full name, date of birth, parent name, parent phone, notes;
- clear student code hash;
- set `roster_status=ANONYMIZED`;
- set `anonymized_at`;
- set batch `status=ANONYMIZED`;
- record `ROSTER_ANONYMIZED` audit event.

Audit must never store raw student PII.

## 5. API Contract

### `POST /api/v1/bookings/{bookingId}/rosters/import`

Request:

- `Authorization: Bearer <JWT>`
- `Content-Type: multipart/form-data`
- `file`: `.xlsx`, `.xls`, or `.csv`

Success response:

```json
{
  "success": true,
  "message": "Roster import completed",
  "data": {
    "importBatchId": "uuid",
    "status": "SUCCESS",
    "totalRows": 3,
    "successCount": 3,
    "failedCount": 0,
    "classSummary": [
      { "className": "6A1", "normalizedClassName": "6a1", "studentCount": 2 },
      { "className": "6A2", "normalizedClassName": "6a2", "studentCount": 1 }
    ],
    "errors": []
  }
}
```

Partial success response uses status `PARTIAL_SUCCESS` and includes row-level errors without PII.

## 6. Template

Required columns:

- `full_name`
- `date_of_birth`
- `class_name`
- `parent_phone`
- `student_code` or `identity_number` or fallback identity fields

Optional columns:

- `gender`
- `parent_name`
- `notes`

Header matching is case-insensitive after trimming and alias normalization. Formula-like values starting with `=`, `+`, `-`, or `@` must be rejected.

## 7. Error Codes

- `ROSTER_INVALID_FILE_FORMAT`
- `ROSTER_FILE_SIZE_EXCEEDED`
- `ROSTER_UPLOAD_SECURITY_REJECTED`
- `ROSTER_TEMPLATE_MISMATCH`
- `ROSTER_REQUIRED_FIELD_MISSING`
- `ROSTER_INVALID_PARENT_PHONE`
- `ROSTER_INVALID_DATE_OF_BIRTH`
- `ROSTER_MISSING_IDENTITY_FALLBACK`
- `ROSTER_CLASS_NAME_REQUIRED`
- `ROSTER_INVALID_CLASS_NAME`
- `ROSTER_DUPLICATE_STUDENT`
- `ROSTER_IMPORT_ALREADY_EXISTS`
- `ROSTER_UNAUTHORIZED_BOOKING_ACCESS`
- `ROSTER_ENCRYPTION_FAILED`
- `ROSTER_ALL_ROWS_INVALID`

`ROSTER_STUDENT_CLASS_CONFLICT` is obsolete in the booking-scoped model because class membership is not persisted as school-level master data.

## 8. Verification SQL

```sql
SELECT status, total_rows, success_rows, failed_rows
FROM roster_import_batches
WHERE id = :import_batch_id;

SELECT normalized_class_name, count(*)
FROM booking_roster_students
WHERE booking_id = :booking_id
  AND roster_status = 'ACTIVE'
GROUP BY normalized_class_name;

SELECT action, status, total_rows, success_rows, failed_rows
FROM roster_audit_events
WHERE booking_id = :booking_id
ORDER BY created_at DESC;
```
