# KTBMS-OPPLAN-TDD-002 — Backend Test Cases

# Operation Plan Core (lifecycle, seed, groups/vehicles/checkpoints, self-claim, READY)

**Document ID:** `KTBMS-OPPLAN-TDD-002` · **Version:** `1.0` · **Date:** `2026-07-19` · **Status:** `Approved (Red-Gate)`
**Owner:** `GiapPQ` · **Parent EDS:** `KTBMS-OPPLAN-EDS-002_Backend`

---

## 1. Test Design Specification

- **Scope:** state machine §3.4, seed từ booking, self-claim + TM override, CRUD nhóm/xe/checkpoint, xếp học sinh vào nhóm, READY validator + gates.
- **Out of scope:** creation stub + roster gate (TDD-001); UI (TDD-003); nội dung gate bảo hiểm/y tế/tọa độ (feature riêng — ở đây chỉ test validator GỌI gate qua interface, dùng mock).
- **Techniques:** unit (Mockito) cho service/state-machine/validator; integration (Postgres) cho migration V44 + seed thật + F1.
- **Fixtures:** `FX-OP-CONFIRMED` = booking CONFIRMED + accepted version có 3 `booking_itinerary_items` (1 PICKUP, 1 NORMAL, 1 DROPOFF) + 2 `booking_version_vehicles`; `FX-ROSTER-ACTIVE` = 30 `booking_roster_students` ACTIVE gắn `operation_plan_id`.

---

## 2. Test Cases (Red-Gate — 🔴 chưa viết)

### Nhóm A — Seed (EDS-002 §4)

- **OPPLAN-TC-101** — Seed checkpoints từ itinerary: sau ensure, `operation_checkpoints` = số `booking_itinerary_items`; slot PICKUP/DROPOFF có `activity_id=null` + name "Đón/Trả…"; `sort_order` theo `start_datetime`. 🔴
- **OPPLAN-TC-102** — Seed vehicles từ `booking_version_vehicles`: 1 dòng quantity=2 → tạo 2 `operation_vehicles` cùng `vehicle_type`, biển số null. 🔴
- **OPPLAN-TC-103** — `planned_date` seed = `bookings.desired_tour_date`. 🔴
- **OPPLAN-TC-104** — Idempotent: gọi ensure lần 2 KHÔNG nhân đôi checkpoint/vehicle, KHÔNG đè sửa của operator. 🔴

### Nhóm B — State machine (EDS-002 §3, BR-118)

- **OPPLAN-TC-111** — Transition hợp lệ PENDING_PLANNING→PLANNING→IN_REVIEW→APPROVED→READY→IN_PROGRESS→COMPLETED đều ghi 1 dòng `operation_plan_status_history`. 🔴
- **OPPLAN-TC-112** — Transition ngoài bảng (vd PENDING_PLANNING→READY) → `OPPLAN_INVALID_STATUS_TRANSITION` 409. 🔴
- **OPPLAN-TC-113** — Sai role (operator không phải lead submit) → `OPPLAN_NOT_LEAD` 403. 🔴
- **OPPLAN-TC-114** — IN_PROGRESS/COMPLETED đồng bộ Booking → ONGOING/COMPLETED. 🔴
- **OPPLAN-TC-115** — Sửa nhóm/xe khi READY mà không qua TM authorize → `OPPLAN_LOCKED_CHANGE_FORBIDDEN` (BR-36). 🔴

### Nhóm C — Self-claim (EDS-002 §5, ADR-OPPLAN-operator-self-claim)

- **OPPLAN-TC-121** — Operator claim plan lead=NULL → set lead=actor, status PLANNING, publish `OperationPlanClaimedEvent`. 🔴
- **OPPLAN-TC-122** — Claim plan đã có lead khác → `OPPLAN_ALREADY_CLAIMED` 409. 🔴
- **OPPLAN-TC-123** — TM `assign` override lead → đổi lead + ghi history + lý do; role khác gọi → 403. 🔴
- **OPPLAN-TC-124** — Hàng đợi `?unassigned=true` chỉ trả plan lead=NULL, status PENDING_PLANNING. 🔴

### Nhóm D — Nhóm/xe/HDV + xếp học sinh (EDS-002 §2, F2)

- **OPPLAN-TC-131** — Xếp em vào nhóm: set `booking_roster_students.operation_group_id`; đọc học sinh-trong-nhóm đúng. 🔴
- **OPPLAN-TC-132** — Gán HDV INACTIVE (registry R1) → chặn (`...NOT_ACTIVE`). 🔴
- **OPPLAN-TC-133** — Học sinh-trong-chuyến đọc từ `operation_plan_id` + roster_status ACTIVE (F2), KHÔNG từ `operation_plan_students`. 🔴

### Nhóm D2 — Prep tasks (EDS-002 §2/§4, ADR-BOOKING-service-line-items)

- **OPPLAN-TC-134** — Seed prep-task: line `booking_additional_items` ops_relevant=true → 1 `operation_prep_tasks` SEEDED (title/quantity/category copy, status TODO); line ops_relevant=false KHÔNG seed. 🔴
- **OPPLAN-TC-135** — Operator thêm task MANUAL + đổi status TODO→DONE / NOT_APPLICABLE (vé "nếu có"). 🔴
- **OPPLAN-TC-136** — Seed idempotent: re-run không nhân đôi task SEEDED, không đè status operator đã đổi. 🔴

### Nhóm E — READY validator (EDS-002 §6, gates)

- **OPPLAN-TC-141** — Thiếu `roster_locked_at` → lock fail `OPPLAN_READY_PRECONDITION_FAILED`, danh sách gate thiếu chứa `G11-roster`. 🔴
- **OPPLAN-TC-142** — Còn em chưa xếp nhóm (`operation_group_id` null) → gate `G11-group` fail. 🔴
- **OPPLAN-TC-143** — Sức chứa xe < sĩ số nhóm (học sinh + `accompanying_adults_count`, BR-32) → gate `G11-vehicle` fail. 🔴
- **OPPLAN-TC-143b** — Còn prep-task `important=true` chưa DONE → gate `G-PREP` fail; task thường chưa DONE → chỉ cảnh báo, không chặn. 🔴
- **OPPLAN-TC-144** — Checkpoint thiếu lat/long → gate `G-COORD` fail. 🔴
- **OPPLAN-TC-145** — Gate bảo hiểm (G16) / bữa ăn (G17) gọi qua interface (mock): trả fail → lock fail; trả pass (hoặc feature-flag off) → không chặn. 🔴
- **OPPLAN-TC-146** — Đủ mọi gate → lock thành công, status READY, publish `OperationPlanReadyEvent`. 🔴

### Nhóm F — Integration / F1

- **OPPLAN-TC-INT-101** — Migration V44 áp được idempotent (chạy 2 lần không lỗi); status CHECK nhận đủ 8 giá trị. 🔴
- **OPPLAN-TC-INT-102** — (điều phối team attendance) `attendance_sessions.tour_id` = `operation_plans.id` (F1) sau reconcile. 🔴

---

## 3. Verification

```bash
cd 05-Development/ventourkid-api
./mvnw -q -Dtest='*OperationPlan*,*OpPlan*' test
```

Invariants kiểm tra: ≤1 plan/booking; mọi transition có history; không tồn tại code trỏ `operation_plan_students`; học sinh-trong-chuyến luôn qua `operation_plan_id`.

---

*TDD-002 — Red-Gate cho Operation Plan core, 2026-07-19.*
