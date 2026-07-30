# KTBMS-OPPLAN-TDD-002 — Backend Test Cases

# Operation Plan Core (lifecycle, seed, groups/vehicles/checkpoints, self-claim, READY)

**Document ID:** `KTBMS-OPPLAN-TDD-002` · **Version:** `2.0` · **Date:** `2026-07-29` · **Status:** `Reconciled to code`
**Owner:** `GiapPQ` · **Parent EDS:** `KTBMS-OPPLAN-EDS-002_Backend` (v2.0)

---

> ⚠ **CẬP NHẬT 2026-07-29 — plan core NAY đã code đầy đủ** (`OperationPlanServiceImpl`, `OperationPlanStateMachineImpl`, `OperationPlanReadyValidator`, `OperationVehicleServiceImpl`, `OperationPrepTaskServiceImpl`, `OperationPlanInsuranceServiceImpl`). Bộ test dưới đây (Red-Gate v1.0) cần chỉnh khỏi mô hình cũ khi viết:
> - "xếp học sinh vào **nhóm** / `operation_group_id`" → **xếp vào XE qua `operation_vehicle_rosters`** (TC-131, TC-133). Bảng `operation_groups`/cột `operation_group_id` chưa từng tồn tại.
> - **Seed prep-task từ `booking_additional_items`** (TC-134/136) **CHƯA implement** — prep-task hiện chỉ tạo MANUAL. Test seed prep-task sẽ FAIL đúng nghĩa cho tới khi seed được code; TC-135 (thêm MANUAL + đổi status) áp dụng được ngay.
> - Seed checkpoint/vehicle đọc từ **`booking_versions.itinerary`/`.vehicles` JSONB** (không phải bảng `booking_itinerary_items`/`booking_version_vehicles`).
> - Lịch sử transition ghi vào **`AuditLog`** (không phải `operation_plan_status_history`).
> - Số migration thực tế **V54–V65** (không phải V44) — TC-INT-101 chỉnh theo migration hiện có.

## 1. Test Design Specification

- **Scope:** state machine §3.4, seed từ booking, self-claim + TM override, CRUD nhóm/xe/checkpoint, xếp học sinh vào nhóm, READY validator + gates.
- **Out of scope:** creation stub + roster gate (TDD-001); UI (TDD-003); nội dung gate bảo hiểm/y tế/tọa độ (feature riêng — ở đây chỉ test validator GỌI gate qua interface, dùng mock).
- **Techniques:** unit (Mockito) cho service/state-machine/validator; integration (Postgres) cho migration hiện có (V54–V65) + seed thật + F1.
- **Fixtures:** `FX-OP-CONFIRMED` = booking CONFIRMED + accepted `booking_versions` với `itinerary` JSONB 3 mục (1 PICKUP, 1 NORMAL, 1 DROPOFF) + `vehicles` JSONB 2 dòng; `FX-ROSTER-ACTIVE` = 30 `booking_roster_students` ACTIVE gắn `operation_plan_id`.

---

## 2. Test Cases (Red-Gate — 🔴 chưa viết)

### Nhóm A — Seed (EDS-002 §4)

- **OPPLAN-TC-101** — Seed checkpoints từ `booking_versions.itinerary` JSONB: sau ensure, `operation_checkpoints` = số mục itinerary; slot PICKUP/DROPOFF có `activity_id=null` + name "Đón/Trả học sinh tại trường" + lat/long từ `schools`; NORMAL có activity → lat/long từ destination; `sort_order` theo `sort_order`→`start_datetime`. 🔴
- **OPPLAN-TC-102** — Seed vehicles từ `booking_versions.vehicles` JSONB: 1 dòng quantity=2 → tạo 2 `operation_vehicles` cùng `vehicle_type`, biển số/HDV/tracker null. Thêm: boarding ATTENDANCE `operation_plan_items` tự seed mỗi chặng. 🔴
- **OPPLAN-TC-103** — `planned_date` seed = `bookings.desired_tour_date`. 🔴
- **OPPLAN-TC-104** — Idempotent: gọi ensure lần 2 KHÔNG nhân đôi checkpoint/vehicle, KHÔNG đè sửa của operator. 🔴

### Nhóm B — State machine (EDS-002 §3, BR-118)

- **OPPLAN-TC-111** — Transition hợp lệ PENDING_PLANNING→PLANNING→IN_REVIEW→APPROVED→READY→IN_PROGRESS→COMPLETED đều ghi 1 dòng `AuditLog` (`entityType=OPERATION_PLAN`, action `STATUS_CHANGE`, from/to). START→Booking TOUR_STARTED; COMPLETE→Booking TOUR_COMPLETED; COMPLETED/CANCELLED → `TripFieldGrantService.expireAllForPlan`. 🔴
- **OPPLAN-TC-112** — Transition ngoài bảng (vd PENDING_PLANNING→READY) → `OPPLAN_INVALID_STATUS_TRANSITION` 409. 🔴
- **OPPLAN-TC-113** — Sai role (operator không phải lead submit) → `OPPLAN_NOT_LEAD` 403. 🔴
- **OPPLAN-TC-114** — IN_PROGRESS/COMPLETED đồng bộ Booking → ONGOING/COMPLETED. 🔴
- **OPPLAN-TC-115** — Sửa nhóm/xe khi READY mà không qua TM authorize → `OPPLAN_LOCKED_CHANGE_FORBIDDEN` (BR-36). 🔴

### Nhóm C — Self-claim (EDS-002 §5, ADR-OPPLAN-operator-self-claim)

- **OPPLAN-TC-121** — Operator claim plan lead=NULL → set lead=actor, status PLANNING, publish `OperationPlanClaimedEvent`. 🔴
- **OPPLAN-TC-122** — Claim plan đã có lead khác → `OPPLAN_ALREADY_CLAIMED` 409. 🔴
- **OPPLAN-TC-123** — TM `assign` override lead → đổi lead + ghi history + lý do; role khác gọi → 403. 🔴
- **OPPLAN-TC-124** — Hàng đợi `?unassigned=true` chỉ trả plan lead=NULL, status PENDING_PLANNING. 🔴

### Nhóm D — Xe/HDV/tracker + xếp học sinh (EDS-002 §2, F2)

- **OPPLAN-TC-131** — Xếp em vào **xe**: tạo dòng `operation_vehicle_rosters` active; reassign → dòng cũ `active=false` + dòng mới active (audit-preserving), KHÔNG dùng `operation_group_id`. 🔴
- **OPPLAN-TC-132** — Gán HDV INACTIVE (registry R1) → chặn (`TGD_GUIDE_NOT_ACTIVE`); gán tracker unavailable → `TRK_DEVICE_NOT_AVAILABLE`. 🔴
- **OPPLAN-TC-133** — Học sinh-trong-chuyến đọc từ `operation_plan_id` + roster_status ACTIVE (F2), KHÔNG từ `operation_plan_students`. 🔴
- **OPPLAN-TC-137** — `auto-assign` tự xếp học sinh theo lớp vào xe (`POST …/vehicles/auto-assign`). 🔴

### Nhóm D2 — Prep tasks (EDS-002 §2/§4)

- **OPPLAN-TC-134** — *(SEEDED CHƯA implement)* Khi seed prep-task được code: line `booking_additional_items` ops_relevant=true → 1 item jsonb SEEDED; ops_relevant=false KHÔNG seed. Hiện tại: assert plan seed KHÔNG tạo prep-task nào (chỉ MANUAL). 🔴
- **OPPLAN-TC-135** — Operator thêm task MANUAL (`POST …/prep-tasks`) + đổi status TODO→DONE / NOT_APPLICABLE (`PATCH …/prep-tasks/{id}`); item lưu trong `operation_plans.prep_tasks` jsonb. 🔴
- **OPPLAN-TC-136** — *(cho SEEDED tương lai)* Seed idempotent: re-run không nhân đôi task SEEDED, không đè status operator đã đổi. 🔴

### Nhóm E — READY validator (EDS-002 §6, gates)

- **OPPLAN-TC-141** — Thiếu `school_roster_confirmed_at` hoặc `roster_locked_at` → gate `G11-roster` fail (cần CẢ HAI). 🔴
- **OPPLAN-TC-142** — Còn em chưa xếp xe (không có dòng `operation_vehicle_rosters` active) → gate `G11-group` fail. 🔴
- **OPPLAN-TC-143** — Sức chứa xe < sĩ số nhóm (học sinh + `accompanying_adults_count`, BR-32) → gate `G11-vehicle` fail. 🔴
- **OPPLAN-TC-143b** — Còn prep-task `important=true` chưa DONE → gate `G-PREP` fail; task thường chưa DONE → chỉ cảnh báo, không chặn. 🔴
- **OPPLAN-TC-144** — Checkpoint thiếu lat/long → gate `G-COORD` fail. 🔴
- **OPPLAN-TC-145** — Gate bảo hiểm (G16) / bữa ăn (G17) gọi qua interface (mock): trả fail → lock fail; trả pass (hoặc feature-flag off) → không chặn. 🔴
- **OPPLAN-TC-146** — Đủ mọi gate → lock thành công, status READY, publish `OperationPlanReadyEvent`. 🔴

### Nhóm F — Integration / F1

- **OPPLAN-TC-INT-101** — Migration hiện có (V57/V58/V60/V61/V65 …) áp được idempotent (`IF NOT EXISTS`, chạy 2 lần không lỗi); `operation_plans.status` CHECK nhận đủ 8 giá trị; `operation_plan_items.item_kind` CHECK = ATTENDANCE/LIVESTREAM. 🔴
- **OPPLAN-TC-INT-102** — (điều phối team attendance) `attendance_sessions.tour_id` = `operation_plans.id` (F1) sau reconcile. 🔴

---

## 3. Verification

```bash
cd 05-Development/ventourkid-api
./mvnw -q -Dtest='*OperationPlan*,*OpPlan*' test
```

Invariants kiểm tra: ≤1 plan/booking; mọi transition ghi `AuditLog`; không tồn tại code trỏ `operation_plan_students`/`operation_groups`/`operation_group_id`; học sinh-trong-chuyến luôn qua `operation_plan_id` + xếp xe qua `operation_vehicle_rosters`.

---

*TDD-002 — Red-Gate cho Operation Plan core, 2026-07-19.*
