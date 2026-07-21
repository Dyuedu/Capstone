# KTBMS-OPPLAN-EDS-002 — Backend Specification

# Operation Plan Core: lifecycle, seed, groups/vehicles/checkpoints, operator self-claim, READY gate

| Field                    | Value                                                                     |
| ------------------------ | ------------------------------------------------------------------------- |
| **Document ID**    | `KTBMS-OPPLAN-EDS-002`                                                  |
| **Version**        | `1.0`                                                                   |
| **Date**           | `2026-07-19`                                                            |
| **Status**         | `Approved`                                                              |
| **Document Owner** | `GiapPQ`                                                                |
| **Author**         | `Claude (AI-assisted)`                                                  |
| **Parent**         | `KTBMS-OPPLAN-EDS-000_Overview`                                         |
| **ADRs**           | `ADR-OPPLAN-state-machine-and-seed`, `ADR-OPPLAN-operator-self-claim` |

## CHANGELOG

| Ngày      | Người              | Nội dung                                                       |
| ---------- | -------------------- | --------------------------------------------------------------- |
| 2026-07-19 | Claude (AI-assisted) | Tạo lần đầu — plan core (nối tiếp EDS-001 creation+sync) |

---

## 1. Tổng quan module

| Field                     | Value                                                                                                                                                                                                                                      |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Module**          | Operation Plan Core                                                                                                                                                                                                                        |
| **Bounded Context** | Tour Operations                                                                                                                                                                                                                            |
| **Upstream**        | Booking (`booking_itinerary_items`, `booking_version_vehicles`, `desired_tour_date`), Roster (`booking_roster_students.operation_plan_id`), Resource Management (registry HDV/xe/tracker — R1–R4), Assurance (bảo hiểm — G16) |
| **Downstream**      | Attendance/Media/Face/Tracking (qua F1`tour_id`), Parent trip links, Ops planning UI                                                                                                                                                     |
| **Tech**            | Java 17, Spring Boot, Spring Data JPA, PostgreSQL (ddl-auto:none)                                                                                                                                                                          |

Tài liệu này đặc tả phần **biến plan stub thành plan vận hành đầy đủ**: nâng cấp `operation_plans`, state machine §3.4, seed từ booking, 3 bảng con, gán học sinh vào nhóm, operator self-claim, và READY validator với các gate an toàn.

---

## 2. Data structure (SQL tay — `V44__operation_plan_core.sql`)

> **Số V (chốt 2026-07-19):** V42 là cao nhất hiện có; `resource-management` nhắm V43 → **OPPLAN core = V44**. Điều phối với resource-management trước khi commit (team từng trùng V-number).

> Idempotent. Chạy tay trên dev DB + RESTART BE.

```sql
-- V44 — Operation Plan core (ADR-OPPLAN-state-machine-and-seed / operator-self-claim). Idempotent.

-- 1. Nâng cấp operation_plans
ALTER TABLE public.operation_plans
    ADD COLUMN IF NOT EXISTS planned_date date,
    ADD COLUMN IF NOT EXISTS roster_locked_at timestamptz,
    ADD COLUMN IF NOT EXISTS lead_operator_staff_profile_id uuid;

-- backfill planned_date từ booking trước khi (tùy chọn) siết NOT NULL
UPDATE public.operation_plans op
   SET planned_date = b.desired_tour_date
  FROM public.bookings b
 WHERE b.id = op.booking_id AND op.planned_date IS NULL;

-- mở rộng enum status (bỏ CHECK cũ 4 giá trị → set §3.4); map LOCKED cũ → READY
UPDATE public.operation_plans SET status = 'READY' WHERE status = 'LOCKED';
ALTER TABLE public.operation_plans DROP CONSTRAINT IF EXISTS operation_plans_status_check;
ALTER TABLE public.operation_plans
    ADD CONSTRAINT operation_plans_status_check CHECK (status IN
    ('PENDING_PLANNING','PLANNING','IN_REVIEW','APPROVED','READY','IN_PROGRESS','COMPLETED','CANCELLED'));

-- 2. operation_checkpoints (seed từ booking_itinerary_items)
CREATE TABLE IF NOT EXISTS public.operation_checkpoints (
    id             uuid PRIMARY KEY,
    operation_plan_id uuid NOT NULL REFERENCES public.operation_plans(id) ON DELETE CASCADE,
    sort_order     int  NOT NULL DEFAULT 0,
    kind           varchar(20) NOT NULL DEFAULT 'NORMAL',   -- NORMAL/PICKUP/DROPOFF/MEAL
    activity_id    uuid,                                     -- null cho PICKUP/DROPOFF/MEAL phi-catalog
    name           varchar(200) NOT NULL,
    planned_start  timestamptz,
    planned_end    timestamptz,
    latitude       double precision,
    longitude      double precision,
    created_at     timestamptz NOT NULL,
    updated_at     timestamptz NOT NULL,
    CONSTRAINT ck_operation_checkpoints_kind CHECK (kind IN ('NORMAL','PICKUP','DROPOFF','MEAL'))
);
CREATE INDEX IF NOT EXISTS idx_operation_checkpoints_plan_sort
    ON public.operation_checkpoints (operation_plan_id, sort_order);

-- 3. operation_vehicles (seed từ booking_version_vehicles)
CREATE TABLE IF NOT EXISTS public.operation_vehicles (
    id             uuid PRIMARY KEY,
    operation_plan_id uuid NOT NULL REFERENCES public.operation_plans(id) ON DELETE CASCADE,
    vehicle_type   varchar(100) NOT NULL,     -- seed từ booking_version_vehicles.vehicle_type
    vehicle_id     uuid,                       -- FK vehicles (R2) khi operator chọn xe thật; null lúc seed
    seat_capacity  int,
    plate_number   varchar(20),
    driver_name    varchar(150),
    driver_phone   varchar(20),
    created_at     timestamptz NOT NULL,
    updated_at     timestamptz NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_operation_vehicles_plan ON public.operation_vehicles (operation_plan_id);

-- 4. operation_groups (đơn vị quản lý hiện trường)
CREATE TABLE IF NOT EXISTS public.operation_groups (
    id             uuid PRIMARY KEY,
    operation_plan_id uuid NOT NULL REFERENCES public.operation_plans(id) ON DELETE CASCADE,
    name           varchar(120) NOT NULL,
    operation_vehicle_id uuid REFERENCES public.operation_vehicles(id) ON DELETE SET NULL,
    tour_guide_profile_id uuid,               -- FK tour_guide_profiles (R1); check ACTIVE lúc gán
    teacher_name   varchar(150),              -- GV trường cử — text (module teacher hoãn)
    teacher_phone  varchar(20),
    tracker_device_code varchar(50),          -- lookup trackers.device_code (R3)
    created_at     timestamptz NOT NULL,
    updated_at     timestamptz NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_operation_groups_plan ON public.operation_groups (operation_plan_id);

-- 5. Gán học sinh vào nhóm (tiếp nối V37 — cột trên roster row, không mapping table)
ALTER TABLE public.booking_roster_students
    ADD COLUMN IF NOT EXISTS operation_group_id uuid;
ALTER TABLE public.booking_roster_students
    DROP CONSTRAINT IF EXISTS fk_brs_operation_group;
ALTER TABLE public.booking_roster_students
    ADD CONSTRAINT fk_brs_operation_group
    FOREIGN KEY (operation_group_id) REFERENCES public.operation_groups(id) ON DELETE SET NULL;

-- 6b. operation_prep_tasks — task chuẩn bị (seed từ service line ops_relevant + thêm tay). Remind được.
CREATE TABLE IF NOT EXISTS public.operation_prep_tasks (
    id             uuid PRIMARY KEY,
    operation_plan_id uuid NOT NULL REFERENCES public.operation_plans(id) ON DELETE CASCADE,
    title          varchar(200) NOT NULL,
    description    varchar(1000),
    category       varchar(30),                 -- MEAL/TICKET/GIFT/STAFF/MEDIA/EXPERIENCE/OTHER
    quantity       int,                          -- vd 80 suất bữa phụ, 25 mũ
    status         varchar(20) NOT NULL DEFAULT 'TODO',  -- TODO/IN_PROGRESS/DONE/NOT_APPLICABLE
    source         varchar(20) NOT NULL DEFAULT 'MANUAL', -- SEEDED (từ line item) / MANUAL (operator thêm)
    source_service_item_id uuid,                 -- link về booking_additional_items khi SEEDED
    important      boolean NOT NULL DEFAULT false, -- true → phải DONE mới cho READY
    due_offset_days int,                          -- hạn = planned_date - due_offset_days (nền remind)
    assignee_account_id uuid,
    created_at     timestamptz NOT NULL,
    updated_at     timestamptz NOT NULL,
    CONSTRAINT ck_operation_prep_tasks_status CHECK (status IN ('TODO','IN_PROGRESS','DONE','NOT_APPLICABLE'))
);
CREATE INDEX IF NOT EXISTS idx_operation_prep_tasks_plan ON public.operation_prep_tasks (operation_plan_id, status);

-- 6. History (BR-118, mẫu booking_status_history)
CREATE TABLE IF NOT EXISTS public.operation_plan_status_history (
    id uuid PRIMARY KEY,
    operation_plan_id uuid NOT NULL REFERENCES public.operation_plans(id) ON DELETE CASCADE,
    from_status varchar(40),
    to_status   varchar(40) NOT NULL,
    actor_account_id uuid NOT NULL,
    reason      varchar(2000),
    occurred_at timestamptz NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_opplan_status_history_plan
    ON public.operation_plan_status_history (operation_plan_id, occurred_at);
```

**Quyết định mô hình (ADR-OPPLAN-state-machine-and-seed):** học sinh-trong-chuyến đọc từ `booking_roster_students WHERE operation_plan_id=? AND roster_status='ACTIVE'` (F2); nhóm qua `operation_group_id` (null = chưa xếp). KHÔNG dùng `operation_plan_students` (đã bỏ V37).

---

## 3. State machine (§3.4 businessflow — thay bộ 4 trạng thái cũ)

```plantuml
@startuml
[*] --> PENDING_PLANNING : Booking CONFIRMED / ensureForConfirmedBooking (EDS-001) + SEED
PENDING_PLANNING --> PLANNING : operator claim (self-claim)
PLANNING --> IN_REVIEW : lead submit (đủ BR-31)
IN_REVIEW --> PLANNING : TM trả lại + ghi chú
IN_REVIEW --> APPROVED : TM duyệt (BR-37)
APPROVED --> READY : lock — đủ gate G11/G16/G17/G-COORD (BR-55)
READY --> IN_PROGRESS : ngày đi (Guide bắt đầu) → Booking ONGOING
IN_PROGRESS --> COMPLETED : end-tour checklist đạt → Booking COMPLETED
PENDING_PLANNING --> CANCELLED
PLANNING --> CANCELLED
IN_REVIEW --> CANCELLED
APPROVED --> CANCELLED
READY --> CANCELLED : TM (kèm xử lý hợp đồng/refund)
@enduml
```

- Transition qua `OperationPlanStateMachine` (bảng transition×actor tường minh; mẫu `BookingStateMachineImpl`). Sai transition → `OPPLAN_INVALID_STATUS_TRANSITION`; sai role → `OPPLAN_NOT_LEAD`/`OPPLAN_ACCESS_DENIED`. Mỗi transition ghi `operation_plan_status_history` cùng transaction (BR-118).
- Thay đổi sau READY (BR-36): chỉ TM authorize (temporary unlock → sửa → re-lock → notify + audit); sửa khi không phải lead/TM → `OPPLAN_LOCKED_CHANGE_FORBIDDEN`.

---

## 4. Seed từ booking (mở rộng `ensureForConfirmedBooking`)

Khi tạo plan lần đầu (idempotent — chỉ seed nếu chưa có checkpoint/vehicle nào cho plan):

| Nguồn                                                                                                              | Đích                            | Quy tắc                                                                                                                                                                                                                                                                                                                                                     |
| ------------------------------------------------------------------------------------------------------------------- | --------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `booking_itinerary_items` (theo `booking_version_id` chấp nhận, order `sort_order` rồi `start_datetime`) | `operation_checkpoints`         | kind copy;`name` ưu tiên `title` của itinerary item (nay có — booking đã align với package, xem BOOKING-EDS-001 §5.4c), fallback tên Activity; copy `description`, `sort_order`; NORMAL → copy `activity_id`; PICKUP/DROPOFF → `activity_id=null`, name "Đón/Trả học sinh tại trường"; `planned_start` = `start_datetime` |
| `booking_version_vehicles`                                                                                        | `operation_vehicles`            | mỗi dòng tạo`quantity` bản ghi `operation_vehicles` (vehicle_type copy; biển số/tài xế để trống điền sau)                                                                                                                                                                                                                                   |
| `bookings.desired_tour_date`                                                                                      | `operation_plans.planned_date`  | copy (tách cột — dời ngày không đụng cam kết)                                                                                                                                                                                                                                                                                                       |
| `booking_additional_items` WHERE `ops_relevant=true`                                                            | `operation_prep_tasks` (SEEDED) | mỗi line → 1 task TODO;`title`=name, `quantity`=quantity, `category` copy; `important` suy từ category (vd MEAL có dị ứng CRITICAL); operator thêm task MANUAL sau                                                                                                                                                                            |

Không seed `operation_groups` (operator tự tạo khi PLANNING). Re-run không ghi đè sửa của operator (idempotent theo tồn tại checkpoint/vehicle/task-SEEDED).

**Số người lớn đi kèm:** `booking_versions.accompanying_adults_count` (thêm bởi `ADR-BOOKING-service-line-items-and-contract-modeling` §D3) — capacity gate (§6) tính sĩ số nhóm = học sinh + người lớn được phân vào xe đó.

---

## 5. Operator self-claim (ADR-OPPLAN-operator-self-claim)

- `GET /api/v1/operation-plans?status=PENDING_PLANNING&unassigned=true` — hàng đợi plan chưa ai nhận (lead=NULL).
- `PATCH /api/v1/operation-plans/{id}/claim` (role `TOUR_OPERATOR_STAFF`): set `lead_operator_staff_profile_id=actor`, transition `PENDING_PLANNING→PLANNING`; đã có lead khác → `OPPLAN_ALREADY_CLAIMED`.
- `PATCH /api/v1/operation-plans/{id}/assign` (role `TOUR_MANAGER`): override lead (đổi người); ghi history + lý do.
- Bê pattern hàng đợi/claim từ booking (`findBy...OrUnclaimed`).

---

## 6. READY validator (gate — businessflow §5)

`lock()` (APPROVED→READY) chỉ pass khi TẤT CẢ gate đạt, ngược lại `OPPLAN_READY_PRECONDITION_FAILED` kèm danh sách gate thiếu:

| Gate          | Điều kiện                                                                                                                      | Nguồn                                             |
| ------------- | --------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------- |
| G11-roster    | `roster_locked_at != null` + SchoolRep xác nhận sĩ số (BR-55)                                                               | roster                                             |
| G11-group     | Mọi học sinh ACTIVE đã có`operation_group_id` (không còn em chưa xếp nhóm)                                            | F2                                                 |
| G11-vehicle   | Mỗi nhóm có xe;`seat_capacity ≥ sĩ số nhóm (học sinh + người lớn đi kèm)` (BR-32)                                  | operation_vehicles + accompanying_adults_count     |
| G-PREP        | Mọi`operation_prep_tasks` có `important=true` ở trạng thái DONE (task thường chưa DONE chỉ CẢNH BÁO, không chặn) | operation_prep_tasks                               |
| G11-guide     | Mỗi nhóm có`tour_guide_profile_id` ACTIVE, không trùng lịch (BR-33)                                                       | R1                                                 |
| G-COORD       | Mọi checkpoint có lat/long (điểm Đón/Trả lấy tọa độ trường — Map4D)                                                 | §11.7, câu hỏi#15                               |
| G16-insurance | ≥1 bảo hiểm VERIFIED phủ`planned_date` + đủ sĩ số                                                                       | `operation_plan_insurances` (feature bảo hiểm) |
| G17-meal      | Mọi checkpoint kind=MEAL đã xác nhận dị ứng thực phẩm cho em CRITICAL                                                    | checklist bữa ăn (feature y tế)                 |

> G16/G17/G-COORD phụ thuộc feature khác (bảo hiểm, y tế, tọa độ) — validator gọi qua interface, MVP có thể feature-flag tắt tạm nếu feature đó chưa xong (ghi rõ trong config, không xóa gate).

---

## 7. Interface (service/repo/API)

```java
public interface OperationPlanCoreService {
    OperationPlanResponse claim(UUID planId, UUID actorAccountId);
    OperationPlanResponse assignLead(UUID planId, UUID operatorProfileId, UUID tmAccountId, String reason);
    OperationPlanResponse submitForReview(UUID planId, UUID actorAccountId);
    OperationPlanResponse review(UUID planId, boolean approve, String note, UUID tmAccountId);
    OperationPlanResponse lockToReady(UUID planId, UUID actorAccountId);   // chạy READY validator
    ReadyCheckResponse   checkReady(UUID planId);                          // trả danh sách gate thiếu (không đổi status)
}
// + OperationGroupService / OperationVehicleService / OperationCheckpointService: CRUD khi PLANNING
```

| Method            | Path                                                          | Role              | Ghi chú                                                                  |
| ----------------- | ------------------------------------------------------------- | ----------------- | ------------------------------------------------------------------------- |
| GET               | `/operation-plans?status=&unassigned=&mine=`                | OPERATOR/TM/ADMIN | hàng đợi + của tôi                                                   |
| GET               | `/operation-plans/{id}`                                     | OPERATOR/TM/ADMIN | chi tiết + checkpoints/vehicles/groups                                   |
| PATCH             | `/operation-plans/{id}/claim`                               | OPERATOR          | self-claim                                                                |
| PATCH             | `/operation-plans/{id}/assign`                              | TM                | override lead                                                             |
| POST/PATCH/DELETE | `/operation-plans/{id}/groups\|vehicles\|checkpoints...`      | lead OPERATOR/TM  | CRUD khi PLANNING                                                         |
| POST              | `/operation-plans/{id}/students/{rosterStudentId}/group`    | lead OPERATOR     | xếp em vào nhóm (set operation_group_id)                               |
| GET/POST/PATCH    | `/operation-plans/{id}/prep-tasks` `/prep-tasks/{taskId}` | lead OPERATOR/TM  | liệt kê/thêm(MANUAL)/đổi status (tick DONE/NOT_APPLICABLE) prep task |
| PATCH             | `/operation-plans/{id}/submit` `/review` `/lock`        | theo §3          | transition                                                                |
| GET               | `/operation-plans/{id}/ready-check`                         | lead/TM           | danh sách gate thiếu                                                    |

---

## 8. Quy trình triển khai (chặng)

1. **Migration V44** (schema §2) + entity/repo (`OperationPlan` thêm 3 field + enum; `OperationCheckpoint/Vehicle/Group` entity; `operation_group_id` trên roster entity; `OperationPlanStatusHistory`).
2. **State machine** `OperationPlanStateMachine` + history ghi cùng transaction (mẫu booking).
3. **Seed** mở rộng `ensureForConfirmedBooking` (§4) — chú ý idempotent, không đè.
4. **Self-claim** (§5) — bê pattern claim booking.
5. **CRUD** groups/vehicles/checkpoints + xếp học sinh vào nhóm (khi PLANNING; check R1/R2/R3 ACTIVE lúc gán).
6. **READY validator** (§6) — gọi interface gate (bảo hiểm/y tế/tọa độ feature-flag được).
7. **Reconcile F1** (điều phối với team attendance/media): đổi `attendance_sessions.tour_id` → `operation_plans.id`, `checkpoint_id` → `operation_checkpoints.id`.
8. Verify: `./mvnw -q -Dtest='*OperationPlan*' test`.

---

## 9. Bảng mã lỗi

Xem EDS-000 §5 (prefix `OPPLAN_`).

## 10. Kiểm thử

Xem `KTBMS-OPPLAN-TDD-002_Backend.md`.

## 11. AI Prompt Constraints (CASE 2.0)

1. Java/Spring/JPA trong `ventourkid-api` — không Prisma/Node.
2. Học sinh-trong-chuyến đọc từ `booking_roster_students.operation_plan_id` (F2); **KHÔNG** tạo lại `operation_plan_students`.
3. Mọi transition qua `OperationPlanStateMachine` + ghi history cùng transaction (BR-118) — không rải if/else status.
4. Seed idempotent, không ghi đè chỉnh sửa operator.
5. Gán HDV/xe/tracker phải check registry ACTIVE tại thời điểm gán (R1–R4).
6. READY validator gọi gate qua interface (bảo hiểm/y tế/tọa độ) — feature-flag được, KHÔNG hard-code bỏ gate.
7. `tour_id ≡ operation_plans.id` (F1) — không dùng booking_id làm tour_id ở code mới.
