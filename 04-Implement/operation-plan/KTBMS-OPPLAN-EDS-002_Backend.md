# KTBMS-OPPLAN-EDS-002 — Backend Specification

# Operation Plan Core: lifecycle, seed, vehicles/checkpoints/plan-items, operator self-claim, roster confirmation, insurance, READY gate

| Field                    | Value                                                                     |
| ------------------------ | ------------------------------------------------------------------------- |
| **Document ID**    | `KTBMS-OPPLAN-EDS-002`                                                  |
| **Version**        | `2.0`                                                                   |
| **Date**           | `2026-07-29`                                                            |
| **Status**         | `Approved — reconciled to code`                                         |
| **Document Owner** | `GiapPQ`                                                                |
| **Author**         | `Claude (AI-assisted)`                                                  |
| **Parent**         | `KTBMS-OPPLAN-EDS-000_Overview`                                         |
| **ADRs**           | `ADR-OPPLAN-state-machine-and-seed`, `ADR-OPPLAN-operator-self-claim` |
| **Reconciled with**| `05-Development/ventourkid-api` @ branch `feature/tourprep_management` |

## CHANGELOG

| Ngày      | Người              | Nội dung                                                       |
| ---------- | -------------------- | --------------------------------------------------------------- |
| 2026-07-19 | Claude (AI-assisted) | Tạo lần đầu — plan core (thiết kế, chưa code) |
| 2026-07-30 | Claude (AI-assisted) | Đồng bộ pull mới (`358e091`+`d9627ee`): (1) `attendance_sessions`/`livestream_sessions` nay gắn **`operation_plan_item_id`** (planned↔actual); (2) thêm `OperationPlanExecutionService` + `PlanItemExecutionSummary` (planned vs actual, `OperationPlanItemResponse.executionSummary`); (3) thêm `OperationResourceAvailabilityService` (chống trùng lịch xe/tracker); (4) READY gate mới **`G-EXECUTION-ITEMS`**; (5) **bỏ `planned_end` khỏi `operation_checkpoints`** (plan-item vẫn giữ). |
| 2026-07-29 | Claude (AI-assisted) | **Đồng bộ toàn bộ với code base thực tế (code = nguồn sự thật).** Các thay đổi lớn so với v1.0: (1) bảng `operation_groups` bị BỎ — HDV/tracker gắn thẳng vào `operation_vehicles`; xếp học sinh qua bảng mới `operation_vehicle_rosters` (audit-preserving) thay cho cột `operation_group_id`; (2) prep-tasks/staff/tracking_policy/insurance_documents là **JSONB trên `operation_plans`**, KHÔNG có bảng riêng; (3) lịch sử transition dùng `AuditLog` chung, KHÔNG có bảng `operation_plan_status_history`; (4) thêm bảng `operation_plan_items` (ATTENDANCE/LIVESTREAM); (5) seed đọc từ `booking_versions.itinerary`/`.vehicles` JSONB + tự seed boarding attendance + backfill toạ độ trường; (6) roster confirmation 2 kênh (School online / Ops phone-proxy); (7) permission `OPERATIONPLAN_VIEW/MANAGE/APPROVE` đã triển khai `@PreAuthorize`; (8) số migration thực tế V54–V65 (không phải V44); (9) đầy đủ error code + API surface thực tế. |

---

## 1. Tổng quan module

| Field                     | Value                                                                                                                                                                                                                                      |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Module**          | Operation Plan Core                                                                                                                                                                                                                        |
| **Package**         | `com.ventourkids.management.operationplan` (controller/dto/entity/event/repository/service)                                                                                                                                              |
| **Bounded Context** | Tour Operations                                                                                                                                                                                                                            |
| **Upstream**        | Booking (`booking_versions.itinerary` + `.vehicles` JSONB, `bookings.desired_tour_date`, `schools.latitude/longitude`), Roster (`booking_roster_students`, `booking_roster_accompanying`), Resource Management (registry HDV/xe/tracker — R1–R3) |
| **Downstream**      | Attendance/Media/Face/Tracking (qua F1 `tour_id`), Parent trip field grants (`TripFieldGrantService`), Ops planning UI                                                                                                                    |
| **Tech**            | Java 17, Spring Boot, Spring Data JPA, PostgreSQL (ddl-auto:none), Hibernate JSON (`@JdbcTypeCode(SqlTypes.JSON)`)                                                                                                                          |

Tài liệu này đặc tả phần **biến plan stub thành plan vận hành đầy đủ**: nâng cấp `operation_plans`, state machine §3.4, seed từ booking, các bảng con (`operation_checkpoints`, `operation_vehicles`, `operation_vehicle_rosters`, `operation_plan_items`), xếp học sinh/người-lớn vào xe, operator self-claim, xác nhận sĩ số 2 kênh, bảo hiểm (G16), và READY validator với các gate an toàn.

---

## 2. Data structure (hiện trạng — reconciled từ entity + migration V54–V65)

> **Lưu ý về migration numbering:** thiết kế v1.0 dự kiến gộp core vào `V44__operation_plan_core.sql`. **Thực tế**: các bảng lõi (`operation_plans`, `operation_checkpoints`, `operation_vehicles`, `operation_vehicle_rosters`) đã được tạo trong các migration trước V49 (không còn trong cửa sổ `sql-reference` được giữ lại). Các thay đổi bổ sung nằm ở: `V57__operation_plan_insurance_documents_jsonb`, `V58__operation_checkpoint_meal_allergy`, `V60__operation_plan_items`, `V61__operation_plan_roster_confirmation`, `V65__operation_vehicle_external_label`. ddl-auto:none → chạy SQL tay + RESTART BE.

### 2.1 `operation_plans` (nâng cấp)

Cột hiện tại (từ `OperationPlan` entity):

| Cột                                   | Kiểu           | Ghi chú                                                                 |
| -------------------------------------- | --------------- | ---------------------------------------------------------------------- |
| `id`                                 | uuid PK         | **≡ `tour_id`** toàn hệ (F1)                                   |
| `booking_id`                         | uuid UNIQUE     | 1 plan / booking                                                       |
| `booking_version_id`                 | uuid            | bản đề xuất được chấp nhận                                     |
| `status`                             | varchar(40)     | enum §3.4 (8 giá trị); CHECK 8 giá trị                            |
| `planned_date`                       | date            | seed = `bookings.desired_tour_date` (tách khỏi cam kết thương mại) |
| `roster_locked_at`                   | timestamptz     | mốc chốt danh sách (khoá re-import)                                |
| `school_roster_confirmed_at`         | timestamptz     | BR-55 — khi sĩ số được xác nhận                                  |
| `school_roster_confirmed_by`         | uuid            | actor xác nhận                                                       |
| `school_roster_confirmation_channel` | varchar(32)     | `SCHOOL_ONLINE` \| `PHONE_PROXY`                                   |
| `school_roster_confirmation_note`    | text            | ghi chú xác nhận (bắt buộc khi PHONE_PROXY)                     |
| `lead_operator_staff_profile_id`     | uuid            | operator sở hữu plan (self-claim)                                   |
| `tracking_policy`                    | jsonb           | cấu hình GPS/tracking cấp plan                                       |
| `prep_tasks`                         | jsonb           | **mảng `OperationPrepTaskItem`** (KHÔNG có bảng riêng)         |
| `staff`                              | jsonb           | mảng staff phân công (map tự do)                                  |
| `insurance_documents`                | jsonb           | **mảng `InsuranceDocument`** (G16 — KHÔNG có bảng riêng)      |
| `created_at`/`updated_at`          | timestamptz     | `@PrePersist/@PreUpdate`                                            |

### 2.2 `operation_checkpoints` (seed từ itinerary)

`id` là `checkpoint_id` toàn hệ (F1). Cột: `operation_plan_id`, `sort_order`, `kind` (NORMAL/PICKUP/DROPOFF/MEAL — CHECK), `activity_id` (null cho slot phi-catalog), `name`, `description` (text), `planned_start`, `latitude`, `longitude`, `meal_allergy_confirmed_at`, `meal_allergy_confirmed_by` (G17), timestamps. *(Cập nhật 2026-07-30 `d9627ee`: **bỏ `planned_end`** trên checkpoint — chỉ còn `planned_start`.)*

### 2.3 `operation_vehicles` (seed từ vehicles — cũng là đơn vị quản lý hiện trường)

> **Thay đổi mô hình lớn:** bảng `operation_groups` đã bị BỎ. Việc gán HDV + tracker được gộp thẳng vào `operation_vehicles`. "Xe" chính là đơn vị quản lý hiện trường.

Cột: `operation_plan_id`, `vehicle_type` (text seed từ booking), `vehicle_id` (FK registry R2 khi link xe thật; null lúc seed), `seat_capacity`, `plate_number`, `driver_name`, `driver_phone`, `tour_guide_profile_id` (FK R1, check ACTIVE khi gán), `tracker_device_code` (lookup `trackers.device_code` R3), `external_label` (nhãn xe trường từ roster import, vd "Xe số 01"), timestamps.

> **Cập nhật 2026-07-29:** gán tracker cho xe không chỉ ghi `tracker_device_code` — `OperationVehicleServiceImpl.assignTracker` NAY gọi `trackerAssignmentService.assignTracker(...)` (feature tracking) để **tạo bản ghi assignment thật**; khi đổi/bỏ tracker sẽ `unassignTracker` (release) các assignment cũ của xe. Tích hợp với module Tracking (R3), không còn chỉ là lookup device_code.

### 2.4 `operation_vehicle_rosters` (xếp học sinh vào xe — thay `operation_group_id`)

> **Thay đổi mô hình:** không dùng cột `booking_roster_students.operation_group_id`. Học sinh↔xe là bảng riêng **audit-preserving**: reassign KHÔNG ghi đè mà `active=false` dòng cũ + tạo/kích hoạt dòng mới, giữ lịch sử.

Cột: `id`, `operation_plan_id`, `operation_vehicle_id`, `roster_student_id`, `assigned_by_account_id`, `active` (bool), `assigned_at`, `unassigned_at`, timestamps. (Người lớn đi kèm xếp xe qua `booking_roster_accompanying.operation_vehicle_id` — feature roster.)

### 2.5 `operation_plan_items` (V60 — spine ATTENDANCE/LIVESTREAM)

Bảng mới (không có trong thiết kế v1.0). Item vận hành gắn trên trục lịch trình: boarding **ATTENDANCE** (bắt buộc mỗi chặng di chuyển, tự seed) + **LIVESTREAM** tuỳ chọn. Cột: `operation_plan_id`, `item_kind` (ATTENDANCE/LIVESTREAM — CHECK), `anchor_checkpoint_id` (FK checkpoint, SET NULL), `activity_id`, `required` (bool), `title`, `planned_start`, `planned_end`, `sort_order`, `config` jsonb (vd `{"perVehicle":true,"legType":"BOARDING","operationVehicleId":"..."}`), timestamps.

> **Cập nhật 2026-07-30 (`358e091`) — planned ↔ actual:** phiên chạy thực tế nay **gắn ngược về plan-item**: `attendance_sessions.operation_plan_item_id` + `livestream_sessions.operation_plan_item_id` (FK, có index). `StartAttendanceSessionRequest` **bắt buộc `planItemId`** (validate `tourId`/`checkpointId` khớp plan-item); `StartLivestreamRequest` nhận `planItemId`. `OperationPlanItemResponse` bổ sung **`executionSummary`** (`PlanItemExecutionSummary`: `status`, `completedVehicles/totalVehicles`, `latestSessionId`, `actualStartedAt/EndedAt`, `scheduleWarning`) — do `OperationPlanExecutionService` tổng hợp từ session thật (`summarize`, `hasRuntimeSessions`, `findIncompleteRequiredAttendanceItems`, `scheduleWarning`).

### 2.6 Lịch sử transition — `AuditLog` chung (KHÔNG có `operation_plan_status_history`)

> **Thay đổi:** thiết kế v1.0 dự kiến bảng `operation_plan_status_history`. **Thực tế** dùng bảng `AuditLog` dùng chung: `entityType='OPERATION_PLAN'`, `action='STATUS_CHANGE'` (hoặc `ROSTER_LOCKED`), `fromStatus`/`toStatus`/`reason`/`actorAccountId`/`entityId=plan.id`. Mỗi transition ghi 1 dòng cùng transaction (BR-118).

**Quyết định mô hình:** học sinh-trong-chuyến đọc từ `booking_roster_students WHERE operation_plan_id=? AND roster_status='ACTIVE'` (F2); xếp xe qua `operation_vehicle_rosters` (dòng active). KHÔNG dùng `operation_plan_students` (đã bỏ V37) và KHÔNG dùng `operation_group_id`.

---

## 3. State machine (§3.4 businessflow)

Transition qua `OperationPlanStateMachine` với enum sự kiện `OperationPlanTransitionEvent`:

```plantuml
@startuml
[*] --> PENDING_PLANNING : Booking CONFIRMED / ensureForConfirmedBooking (EDS-001) + SEED
PENDING_PLANNING --> PLANNING : CLAIM (operator self-claim)
PLANNING --> IN_REVIEW : SUBMIT (lead submit)
IN_REVIEW --> PLANNING : RETURN (TM trả lại + ghi chú)
IN_REVIEW --> APPROVED : APPROVE (TM duyệt, BR-37)
APPROVED --> READY : LOCK (đủ gate READY validator §6)
READY --> IN_PROGRESS : START (thủ công) → đồng bộ Booking TOUR_STARTED (ONGOING)
IN_PROGRESS --> COMPLETED : COMPLETE (thủ công) → đồng bộ Booking TOUR_COMPLETED
PENDING_PLANNING --> CANCELLED : CANCEL
PLANNING --> CANCELLED : CANCEL
IN_REVIEW --> CANCELLED : CANCEL
APPROVED --> CANCELLED : CANCEL
READY --> CANCELLED : CANCEL (TM — kèm xử lý hợp đồng/refund)
@enduml
```

- Bảng transition tường minh (`TransitionRule(from, event, to)`) trong `OperationPlanStateMachineImpl`. Sai transition → `OPPLAN_INVALID_STATUS_TRANSITION` (409). Ủy quyền theo actor nằm ở **service layer** (không ở state machine): sai lead → `OPPLAN_NOT_LEAD` (403).
- **Đồng bộ ngược Booking:** `START` → `BookingTransitionEvent.TOUR_STARTED`; `COMPLETE` → `TOUR_COMPLETED` (chạy như actor `SYSTEM`).
- **Hết hạn field grant:** khi vào `COMPLETED` hoặc `CANCELLED` → `TripFieldGrantService.expireAllForPlan(planId)` (thu hồi quyền theo dõi của phụ huynh).
- **Thay đổi sau READY (BR-36):** service dùng `LOCKED_STATUSES` (READY, IN_PROGRESS, COMPLETED) → sửa khi không phải TM/Admin → `OPPLAN_LOCKED_CHANGE_FORBIDDEN`.
- `START`/`COMPLETE` là endpoint **thủ công** (`PATCH /start`, `/complete`) — chưa có scheduler tự chuyển theo ngày.

---

## 4. Seed từ booking (`ensureForConfirmedBooking`)

Gọi idempotent tại thời điểm booking CONFIRMED (EDS-001). Chuỗi thực thi thực tế:

```
ensureForConfirmedBooking(bookingId, bookingVersionId):
  1. findByBookingId hoặc createPlan (status PENDING_PLANNING, planned_date = desired_tour_date)
  2. seedCheckpointsIfEmpty      — nếu plan chưa có checkpoint
  3. seedVehiclesIfEmpty         — nếu plan chưa có vehicle
  4. dedupeCheckpointsBySortOrder
  5. seedBoardingAttendanceIfEmpty  — tạo operation_plan_items ATTENDANCE mỗi chặng
  6. dedupeBoardingAttendance
  7. backfillSchoolCoordsOnSchoolSlots — điền lat/long trường cho PICKUP/DROPOFF
```

| Nguồn                                                                | Đích                     | Quy tắc thực tế                                                                                                                                                                                                                                              |
| -------------------------------------------------------------------- | -------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `booking_versions.itinerary` (JSONB, sort `sort_order` → `start_datetime`) | `operation_checkpoints` | `kind` copy; `name` ưu tiên `title` của item, PICKUP→"Đón học sinh tại trường"/DROPOFF→"Trả học sinh tại trường", NORMAL fallback tên Activity, cuối cùng "Checkpoint"; copy `description`, `planned_start`; NORMAL có activity → lat/long từ destination catalog; PICKUP/DROPOFF → lat/long từ `schools` |
| `booking_versions.vehicles` (JSONB)                                | `operation_vehicles`    | mỗi dòng `quantity` → tạo `quantity` bản ghi (vehicle_type copy; biển số/tài xế/HDV/tracker để trống)                                                                                                                                          |
| `bookings.desired_tour_date`                                       | `operation_plans.planned_date` | copy khi tạo plan                                                                                                                                                                                                                                     |
| chặng di chuyển (giữa các checkpoint)                        | `operation_plan_items` ATTENDANCE | tự seed boarding attendance mỗi chặng (`required=true`, config `legType=BOARDING`)                                                                                                                                                          |

> **Prep-tasks KHÔNG được auto-seed.** Enum `OperationPrepTaskSource.SEEDED` đã định nghĩa và dự trù seed từ `booking_additional_items` (ops_relevant) nhưng **chưa có code seed** — hiện tại prep-task chỉ tạo **MANUAL** qua API. Ghi nhận là backlog, không phải hành vi hiện tại.

Idempotent theo tồn tại (`existsByOperationPlanId`) — re-run không nhân đôi, không đè sửa của operator. `getDetail`/`getDetailByBooking` còn gọi `backfillSeedIfEmpty` để tự bù seed khi mở plan cũ chưa seed.

**Người lớn đi kèm:** từ `booking_roster_accompanying` (feature roster) — capacity gate (§6) tính sĩ số trên xe = học sinh (`operation_vehicle_rosters` active) + người lớn (`booking_roster_accompanying.operation_vehicle_id`).

---

## 5. Operator self-claim + xác nhận sĩ số

### 5.1 Self-claim (ADR-OPPLAN-operator-self-claim)

- `GET /api/v1/operation-plans?status=PENDING_PLANNING&unassigned=true` — hàng đợi plan chưa ai nhận (lead=NULL). `?mine=true` → plan của tôi.
- `PATCH /api/v1/operation-plans/{id}/claim` (permission `OPERATIONPLAN_MANAGE`): set `lead_operator_staff_profile_id=actor`, transition `PENDING_PLANNING→PLANNING`; đã có lead khác → `OPPLAN_ALREADY_CLAIMED` (409).
- `PATCH /api/v1/operation-plans/{id}/assign` (permission `OPERATIONPLAN_APPROVE`, body `AssignLeadRequest`): TM override lead; ghi `AuditLog` + lý do (`recordLeadReassignment`).

### 5.2 Xác nhận sĩ số (BR-55) — 2 kênh

- **Online (School Rep):** `POST /api/v1/operation-plans/{id}/confirm-roster` (role `SCHOOL_REPRESENTATIVE`) → set `school_roster_confirmed_at/by`, channel `SCHOOL_ONLINE`.
- **Phone-proxy (Ops xác nhận hộ):** khi trường không thao tác online, Ops chốt qua `PATCH /api/v1/operation-plans/{id}/lock-roster` (`LockRosterRequest`) — nếu booking yêu cầu phone attestation mà thiếu ghi chú/attestation → `OPPLAN_ROSTER_PHONE_ATTESTATION_REQUIRED`; kênh `PHONE_PROXY`.
- `lock-roster` set `roster_locked_at` + ghi `AuditLog` action `ROSTER_LOCKED`; khoá rồi gọi lại → `OPPLAN_ROSTER_ALREADY_LOCKED`; roster rỗng → `OPPLAN_ROSTER_EMPTY`.

---

## 6. READY validator (`OperationPlanReadyValidator`, EDS-002 §6)

`lockToReady()` (APPROVED→READY) chỉ pass khi **mọi gate cứng** đạt, ngược lại `OPPLAN_READY_PRECONDITION_FAILED` kèm danh sách gate thiếu. `checkReady()` (`GET /ready-check`) trả `ReadyCheckResponse(ready, gates[], warnings[])` không đổi status. `ReadyGateResult(code, passed, detail)`.

| Gate (code)     | Điều kiện thực tế                                                                                                                     | Feature-flag                |
| ---------------- | -------------------------------------------------------------------------------------------------------------------------------------- | --------------------------- |
| `G11-roster`   | `school_roster_confirmed_at != null` **VÀ** `roster_locked_at != null` (BR-55)                                                    | luôn bật                   |
| `G11-group`    | mọi học sinh ACTIVE có 1 dòng `operation_vehicle_rosters` active (`countUnassignedActiveStudents==0`)                            | luôn bật                   |
| `G11-vehicle`  | mỗi xe có người: `seat_capacity ≥ học sinh + người lớn đi kèm` đã xếp (BR-32)                                              | luôn bật                   |
| `G-PREP`       | mọi prep-task `important=true` ở DONE/NOT_APPLICABLE; task thường chưa xong → chỉ đưa vào `warnings`                            | luôn bật                   |
| `G11-guide`    | mỗi xe **có chở học sinh** phải có `tour_guide_profile_id` còn ACTIVE (registry R1); xe rỗng không bắt buộc; chưa check trùng lịch | luôn bật                   |
| `G-COORD`      | mọi checkpoint có lat/long                                                                                                            | `coordinateEnabled` (default on) |
| `G16-insurance`| ≥1 `InsuranceDocument` VERIFIED phủ `planned_date` (`InsuranceReadyGate`)                                                       | `insuranceEnabled`        |
| `G17-meal`     | checkpoint MEAL đã xác nhận dị ứng (`MealAllergyReadyGate`)                                                                       | `mealAllergyEnabled`      |
| `G-EXECUTION-ITEMS` | *(mới 2026-07-30)* mọi `operation_plan_items` có `anchor_checkpoint_id` + `planned_start` (không có item "treo" thiếu checkpoint/giờ) — `checkExecutionItems` | luôn bật |

> Cờ gate ở `OperationReadyGateProperties`; khi tắt, gate trả `passed=true` (degrade graceful, EDS-000 §9.3). Insurance/meal-allergy là gate NỘI BỘ module (dữ liệu jsonb trên plan / cột trên checkpoint), không phụ thuộc feature ngoài như thiết kế v1.0 giả định.

> **Chống trùng lịch tài nguyên (`OperationResourceAvailabilityService`, mới 2026-07-30):** `validateVehicle(planId, vehicleId)` / `validateTracker(planId, deviceCode)` / `validatePlanResources(plan)` — kiểm tra xe/tracker không bị gán trùng vào 2 plan có cửa sổ thời gian (`planned_date`) chồng lấn khi link/gán và trước khi READY. Bổ sung cho check registry ACTIVE (R1–R3).

### 6.1 Bảo hiểm (G16) — nội bộ module

`operation_plans.insurance_documents` (jsonb, `InsuranceDocument`: id, documentId, originalFilename, uploadedAt/By, status PENDING→VERIFIED, verifiedAt/By). API `…/insurances`: upload multipart (PENDING), TM `PATCH …/verify` → VERIFIED, DELETE.

---

## 7. Interface (service/API) — surface thực tế

### 7.1 `OperationPlanController` (`/api/v1/operation-plans`)

| Method | Path                                             | Permission                         | Ghi chú                                   |
| ------ | ------------------------------------------------ | ---------------------------------- | ------------------------------------------ |
| GET    | `/`  (`status`,`unassigned`,`mine`)            | `OPERATIONPLAN_VIEW`             | hàng đợi + của tôi                     |
| GET    | `/{id}`                                        | `OPERATIONPLAN_VIEW`             | chi tiết (`OperationPlanDetailResponse`) |
| GET    | `/by-booking/{bookingId}`                      | `OPERATIONPLAN_VIEW`\|`ROSTER_VIEW`\|`BOOKING_VIEW` | chi tiết theo booking      |
| PATCH  | `/{id}/claim`                                  | `OPERATIONPLAN_MANAGE`          | self-claim                                 |
| PATCH  | `/{id}/assign`                                 | `OPERATIONPLAN_APPROVE`         | TM override lead                           |
| PATCH  | `/{id}/submit`                                 | `MANAGE`\|`APPROVE`             | PLANNING→IN_REVIEW                        |
| PATCH  | `/{id}/review`                                 | `OPERATIONPLAN_APPROVE`         | approve/return (`ReviewDecisionRequest`) |
| PATCH  | `/{id}/lock`                                   | `MANAGE`\|`APPROVE`             | APPROVED→READY (chạy validator)         |
| PATCH  | `/{id}/lock-roster`                            | `MANAGE`\|`APPROVE`             | chốt danh sách (phone-proxy)             |
| POST   | `/{id}/confirm-roster`                         | role `SCHOOL_REPRESENTATIVE`     | trường xác nhận online                  |
| PATCH  | `/{id}/start`                                  | `MANAGE`\|`APPROVE`             | READY→IN_PROGRESS (đồng bộ Booking)     |
| PATCH  | `/{id}/complete`                               | `MANAGE`\|`APPROVE`             | IN_PROGRESS→COMPLETED                     |
| GET    | `/{id}/ready-check`                            | `OPERATIONPLAN_VIEW`            | danh sách gate + warnings                 |
| POST   | `/{id}/students/{rosterStudentId}/vehicle`     | `MANAGE`\|`APPROVE`            | xếp học sinh vào xe                     |
| POST   | `/{id}/accompanying/{accompanyingId}/vehicle`  | `MANAGE`\|`APPROVE`            | xếp người lớn vào xe                   |
| PATCH  | `/{id}/checkpoints/{checkpointId}`             | `MANAGE`\|`APPROVE`            | sửa checkpoint (giờ/tên/toạ độ/meal) |

### 7.2 `OperationVehicleController` (`/api/v1/operation-plans/{planId}/vehicles`)

`GET /`, `POST /`, `PATCH /{vehicleRowId}`, `DELETE /{vehicleRowId}`, `PATCH /{vehicleRowId}/link` (gán xe registry R2), `PATCH /{vehicleRowId}/guide` (gán HDV R1), `PATCH /{vehicleRowId}/tracker` (gán tracker R3), `POST /auto-assign` (tự xếp học sinh theo lớp). Đọc = VIEW; ghi = MANAGE\|APPROVE.

### 7.3 `OperationPlanItemController` (`/api/v1/operation-plans/{planId}/plan-items`)

`POST /` (tạo ATTENDANCE/LIVESTREAM), `PATCH /{itemId}`, `DELETE /{itemId}`. Ghi = MANAGE\|APPROVE.

### 7.4 `OperationPrepTaskController` (`/api/v1/operation-plans/{planId}/prep-tasks`)

`GET /` (VIEW), `POST /` (tạo MANUAL), `PATCH /{taskId}` (đổi status TODO/IN_PROGRESS/DONE/NOT_APPLICABLE). Ghi = MANAGE\|APPROVE. Không chặn bởi BR-36 (đổi status task được sau READY).

### 7.5 `OperationPlanInsuranceController` (`/api/v1/operation-plans/{planId}/insurances`)

`GET /` (VIEW), `POST /` multipart upload (MANAGE\|APPROVE), `PATCH /{insuranceDocumentId}/verify` (chỉ `OPERATIONPLAN_APPROVE` — TM), `DELETE /{insuranceDocumentId}`.

---

## 8. Domain events

`OperationPlanEvents` (record nội bộ package): `Claimed(operationPlanId, operatorProfileId, actorAccountId, occurredAt)` và `Ready(operationPlanId, actorAccountId, occurredAt)`. (Không có class Spring event riêng cho Ensured/StatusChanged/RosterSynced như thiết kế v1.0 liệt kê — lịch sử transition đi qua `AuditLog`.)

---

## 9. Bảng mã lỗi (prefix `OPPLAN_`, thực tế trong code)

`OPPLAN_NOT_FOUND`, `OPPLAN_BOOKING_NOT_FOUND`, `OPPLAN_INVALID_STATUS_TRANSITION`, `OPPLAN_ALREADY_CLAIMED`, `OPPLAN_NOT_LEAD`, `OPPLAN_READY_PRECONDITION_FAILED`, `OPPLAN_LOCKED_CHANGE_FORBIDDEN`, `OPPLAN_CHECKPOINT_NOT_FOUND`, `OPPLAN_VEHICLE_NOT_FOUND`, `OPPLAN_ITEM_NOT_FOUND`, `OPPLAN_ITEM_KIND_INVALID`, `OPPLAN_ITEM_REQUIRED`, `OPPLAN_ITEM_REQUIRED_FORBIDDEN`, `OPPLAN_PREP_TASK_NOT_FOUND`, `OPPLAN_INSURANCE_NOT_FOUND`, `OPPLAN_MEAL_ALLERGY_INVALID`, `OPPLAN_PROFILE_NOT_FOUND`, `OPPLAN_SCHOOL_REP_NOT_FOUND`, `OPPLAN_ROSTER_EMPTY`, `OPPLAN_ROSTER_ALREADY_LOCKED`, `OPPLAN_ROSTER_CONFIRM_FORBIDDEN`, `OPPLAN_ROSTER_CONFIRM_OFFLINE_CHANNEL`, `OPPLAN_ROSTER_NOT_CONFIRMED_BY_SCHOOL`, `OPPLAN_ROSTER_PHONE_ATTESTATION_REQUIRED`.

Lỗi mượn từ registry khi gán (bubble qua): `TGD_GUIDE_NOT_FOUND`/`TGD_GUIDE_NOT_ACTIVE` (R1), `VHC_VEHICLE_NOT_FOUND`/`VHC_VEHICLE_NOT_ACTIVE` (R2), `TRK_DEVICE_NOT_FOUND`/`TRK_DEVICE_NOT_AVAILABLE` (R3), `ROSTER_STUDENT_NOT_FOUND`, `ACCOMPANYING_NOT_FOUND`.

## 10. Kiểm thử

Xem `KTBMS-OPPLAN-TDD-002_Backend.md`.

## 11. AI Prompt Constraints (CASE 2.0)

1. Java/Spring/JPA trong `com.ventourkids.management.operationplan` — không Prisma/Node.
2. Học sinh-trong-chuyến đọc từ `booking_roster_students.operation_plan_id` (F2) + xếp xe qua `operation_vehicle_rosters`; **KHÔNG** tạo lại `operation_plan_students` và **KHÔNG** dùng `operation_group_id`/`operation_groups`.
3. Mọi transition qua `OperationPlanStateMachine` + ghi `AuditLog` cùng transaction (BR-118) — không rải if/else status.
4. Seed idempotent (`existsByOperationPlanId`), không ghi đè chỉnh sửa operator.
5. Gán HDV/xe/tracker phải check registry ACTIVE tại thời điểm gán (R1–R3).
6. READY validator gọi gate G-COORD/G16/G17 sau cờ `OperationReadyGateProperties` — KHÔNG hard-code bỏ gate.
7. `tour_id ≡ operation_plans.id` và `checkpoint_id ≡ operation_checkpoints.id` (F1) — không dùng booking_id làm tour_id ở code mới.
8. prep-tasks/staff/insurance là JSONB trên `operation_plans` — thao tác qua service (`OperationPrepTaskService`/`OperationPlanInsuranceService`), không tạo bảng riêng.

---

## 🔗 NOTE THÊM MỚI (2026-07-30) — INTEGRATION: Vận hành tour do Tour Guide điều khiển (OPPLAN là HUB)

> **Mục đích:** phát triển tích hợp các module để **giai đoạn vận hành (IN_PROGRESS)** chạy trơn tru, với **Tour Guide** là người điều khiển tại hiện trường. Note này mô tả **toàn bộ việc phải làm ở phía Operation Plan** để làm hub, và trách nhiệm móc nối sang các module khác (tracking/attendance/livestream/incident/notification — mỗi module có note riêng trong EDS của nó).

### A. Bức tranh luồng vận hành (mục tiêu cuối)
1. HDV mở app → thấy **"Chuyến của tôi"** = plan mà HDV được gán (`operation_vehicles.tour_guide_profile_id = mình`), trạng thái READY/IN_PROGRESS.
2. HDV mở plan → xem **lịch trình** (checkpoints + nội dung activity + plan-items).
3. HDV bấm **"Bắt đầu tour"** → plan READY→IN_PROGRESS (cấp-plan = đồng bộ cả đoàn, 1 người bấm) → phát `OperationPlanStartedEvent` → **tracking bật**, notification.
4. Trong tour: HDV **tick hoàn thành checkpoint** (cấp-plan, 1 người tick = cả đoàn), mở **attendance** (bắt buộc + phát sinh, theo lớp/xe), phát **livestream**, **báo incident** (gắn checkpoint hiện tại).
5. HDV bấm **"Kết thúc tour"** → plan IN_PROGRESS→COMPLETED → phát `OperationPlanCompletedEvent` → **tracking dừng + release tracker**, **livestream auto-end**, notification, expire parent-grant.
6. Xuyên suốt: mọi thao tác của HDV **giới hạn theo phạm vi được giao** (plan/xe của chính HDV đó).

### B. Việc phải làm Ở PHÍA OPERATION PLAN (module này)
1. **Quyền + scope cho Tour Guide (khoảng trống A — chặn mục tiêu 1/2/3/7):**
   - Cấp `TOUR_GUIDE` quyền đọc plan ở phạm vi hẹp (đề xuất permission mới `OPERATIONPLAN_OPERATE` hoặc mở `OPERATIONPLAN_VIEW` **kèm scope**). Hiện `TOUR_GUIDE` KHÔNG có `OPERATIONPLAN_VIEW/MANAGE` → không truy cập được.
   - Thêm truy vấn **"plan của tôi theo tư cách HDV"**: `findQueue` hiện chỉ lọc theo operator-lead; cần nhánh lọc `operation_vehicles.tour_guide_profile_id = actor` (join qua guide profile). Trả về plan READY/IN_PROGRESS.
   - `getDetail(planId)` phải **kiểm tra HDV được gán vào plan** trước khi trả (không cho HDV xem plan không phải của mình).
2. **START/COMPLETE bởi Tour Guide (mục tiêu 1/6):**
   - Cho phép HDV gọi `PATCH /start` và `/complete` **có scope**: chỉ HDV được gán 1 xe trên plan mới bấm được (mẫu chuẩn: `LivestreamAccessService.assertCanStartGuide` — so `guideProfile.id == vehicle.tourGuideProfileId`). Hiện `/start`,`/complete` yêu cầu `OPERATIONPLAN_MANAGE|APPROVE` → HDV chưa bấm được.
   - `START`/`COMPLETE` **phát domain event** `OperationPlanStartedEvent(planId)` / `OperationPlanCompletedEvent(planId)` để các module nghe. Hiện state machine chỉ sync Booking + expire field-grant, **chưa phát event cascade**.
3. **Tick hoàn thành checkpoint cấp-plan (khoảng trống D — mục tiêu 2):**
   - Thêm `operation_checkpoints.completed_at` + `completed_by` (+ có thể `started_at`/`started_by` cho mốc "bắt đầu checkpoint").
   - Thêm endpoint `PATCH /operation-plans/{id}/checkpoints/{checkpointId}/complete` (và `/start` nếu cần) — **cấp-plan, 1 HDV bất kỳ trên plan tick = cả đoàn thấy**. KHÁC với `PlanItemExecutionSummary` (suy ra theo xe từ session); đây là mốc thủ công đồng bộ toàn đoàn.
   - Ghi `AuditLog` cho mỗi tick; realtime đẩy cho các HDV khác (SSE/poll).
4. **Đồng bộ vòng đời (điều phối cascade — mục tiêu 6):** khi COMPLETE, ngoài sync Booking + expire grant hiện có, **phát event để**: Tracking release tracker (`unassignTracker`) + dừng ingest-gate; Livestream auto-end session LIVE; Notification báo. Operation Plan **không tự làm** các việc đó — chỉ phát event; module đích tự xử lý (loose coupling).
5. **(Nên có) `TripContextService`**: service đọc chung `tourId (+studentId/vehicleId/checkpointId)` → xe → HDV/tracker → attendance/telemetry cuối → livestream đang phát. Là nền để Incident lấp snapshot thật (P0) và để scope quyền các module khác.

### C. Đã có sẵn (không phải làm lại)
- `PATCH /start`,`/complete` (state machine READY→IN_PROGRESS→COMPLETED) ✅; `operation_plan_items` + `PlanItemExecutionSummary` planned↔actual ✅; `OperationResourceAvailabilityService` (chống trùng lịch xe/tracker) ✅; gate `G-EXECUTION-ITEMS` ✅; checkpoint có `activity_id` để hiện nội dung ✅.

### ⚠️ 3 BƯỚC BẮT BUỘC trước khi code phần integration này
1. **Đọc lại code hiện tại của bạn trên nhánh** và **so sánh với EDS này** — liệt kê rõ: phần nào code ĐÃ có, phần nào CHƯA có, phần nào LỆCH so với đặc tả integration §A/§B ở trên (đặc biệt: quyền TOUR_GUIDE, scope findQueue/getDetail, endpoint tick checkpoint, phát event START/COMPLETE).
2. **So sánh với kế hoạch develop của bạn** — phần integration này khớp / xung đột / bổ sung gì so với backlog/plan hiện tại của bạn? Ghi ra chỗ trùng và chỗ mới.
3. **Phân tích kỹ phần note integration** và **cho ý kiến đánh giá** trước khi bắt tay: khả thi không, thứ tự làm hợp lý, rủi ro (nhất là phân quyền/scope), phần nào phải phối hợp cross-team (tracking/notification), ước lượng công sức. Gửi đánh giá rồi mới code.
