# KTBMS-OPPLAN-EDS-000 — Operation Plan Overview

| Field                    | Value                                                                                                                                                                                                                                          |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Document ID**    | `KTBMS-OPPLAN-EDS-000`                                                                                                                                                                                                                       |
| **Version**        | `2.0`                                                                                                                                                                                                                                        |
| **Date**           | `2026-07-29`                                                                                                                                                                                                                                 |
| **Status**         | Approved — reconciled to code (`feature/tourprep_management`)                                                                                                                                                                              |
| **Document Owner** | `GiapPQ` (Operation Plan core)                                                                                                                                                                                                               |
| **Co-owner**       | `DuyHV` (creation + roster sync — EDS-001)                                                                                                                                                                                                  |
| **Applies to**     | `05-Development/ventourkid-api`                                                                                                                                                                                                              |
| **ADRs**           | `ADR-OPPLAN-state-machine-and-seed`, `ADR-OPPLAN-operator-self-claim`, `ADR-10` (phần ensure idempotent), `ADR-BOOKING-roster-and-operation-plan-01/02` (target design — phần `operation_plan_students` đã lỗi thời, xem §7) |
| **Children**       | `EDS-001_Backend` (creation + roster sync — ĐÃ CÓ), `EDS-002_Backend` (plan core — MỚI), `EDS-003_Frontend` (Ops planning UI — sau), `TDD-000/001/002`                                                                          |

> Nguyên tắc chọn nguồn khi tài liệu lệch nhau: **businessflow.md → ADR mới nhất → code `ventourkid-api` → dump DB → ERD v1 → 04-Implement cũ → SRS**. ddl-auto:none → schema đổi bằng SQL tay `database/sql-reference/V*.sql` + RESTART BE.

---

## 1. Phạm vi & vị trí trong roadmap

Operation Plan là **feature lõi của GĐ Prep** (businessflow §11.3 node `OPC`), biến một booking đã CONFIRMED thành một **chuyến đi vận hành được** (`operation_plans.id ≡ tour_id` toàn hệ). Nó là chìa khóa mở các nhánh song song của GĐ Prep và toàn bộ GĐ Vận hành.

**Chia tài liệu theo lát cắt** (một feature, nhiều EDS con — mẫu `booking/`, `resource-management/`):

| Lát cắt                                                                                                                                                                                                                                                                                                                                                              | Tài liệu           | Trạng thái                                              |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------- | --------------------------------------------------------- |
| Tạo plan stub idempotent tại CONFIRMED + gate roster + gắn roster vào plan                                                                                                                                                                                                                                                                                         | `EDS-001_Backend`  | ✅ code 🟢 (banner staleness — §7)                     |
| **Plan core**: mở rộng `operation_plans`, state machine §3.4, **seed** checkpoint/xe/plan-item từ booking, bảng con (`operation_checkpoints/vehicles/vehicle_rosters/plan_items`), xếp học sinh vào **xe**, **operator self-claim**, xác nhận sĩ số 2 kênh, bảo hiểm (G16), **READY validator** + gates | `EDS-002_Backend`  | ✅ **code 🟢, đã đồng bộ v2.0**                  |
| Màn Ops planning (workspace nhiều tab: xe/HDV/checkpoint/học sinh/người-lớn/prep-task/bảo hiểm/ready-check, TM review)                                                                                                                                                                                                                                    | `EDS-003_Frontend` | ✅ **code 🟢, đã đồng bộ v2.0**                  |

**KHÔNG thuộc phạm vi** (feature/doc khác): registry HDV/xe/tracker (`resource-management/` — R1–R3), import roster + người-lớn-đi-kèm (`student-roster-import/`), ủy quyền field grant (feature parent), điểm danh/media/livestream/tracking (GĐ Vận hành — chỉ tiêu thụ F1). **Bảo hiểm chuyến (G16) NAY thuộc module** (jsonb `insurance_documents` + `…/insurances` API), không còn là feature riêng.

---

## 2. Hợp đồng giao diện ĐÓNG BĂNG (kiểu F1/F2 — businessflow §11.2)

> Đây là mặt tiếp xúc để các nhánh khác code song song mà không chờ core xong. **Không đổi sau khi chốt** trừ khi có ADR mới.

| #                   | Nội dung đóng băng                                                                                                                                                                                                                                                    | Consumer                                                  |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| **F1**        | `tour_id ≡ operation_plans.id` · `checkpoint_id ≡ operation_checkpoints.id`. **(Bỏ `group_id ≡ operation_groups.id` — bảng `operation_groups` đã bị BỎ, xem §7.)** Đơn vị hiện trường = `operation_vehicles.id`                                        | attendance, media, face, tracking, AI tool                |
| **F2**        | Học sinh-trong-chuyến =`booking_roster_students WHERE operation_plan_id = <plan> AND roster_status='ACTIVE'`; **xếp xe qua bảng `operation_vehicle_rosters` (dòng `active`)** thay cho cột `operation_group_id`. **Không** dùng `operation_plan_students` (bỏ V37)            | roster sync, attendance, parent link                      |
| **F-SERVICE** | Người lớn đi kèm & capacity gate: `booking_roster_accompanying` (xếp xe qua `operation_vehicle_id`). *(Prep-task từ `booking_additional_items ops_relevant` là backlog — hiện prep-task chỉ tạo MANUAL, xem EDS-002 §4.)* | Ops UI (checklist), READY validator                       |
| **F-STATUS**  | Enum`OperationPlanStatus` = `PENDING_PLANNING, PLANNING, IN_REVIEW, APPROVED, READY, IN_PROGRESS, COMPLETED, CANCELLED` (§3.4 businessflow) — ✅ khớp code                                                                                                          | Ops UI, booking (đồng bộ ONGOING/COMPLETED), báo cáo |
| **F-SEED**    | `operation_checkpoints` seed từ `booking_versions.itinerary` (JSONB; NORMAL/PICKUP/DROPOFF/MEAL); `operation_vehicles` seed từ `booking_versions.vehicles` (JSONB); thêm `operation_plan_items` ATTENDANCE tự seed mỗi chặng                              | Ops UI, hiển thị lịch trình                           |
| **F-CLAIM**   | `operation_plans.lead_operator_staff_profile_id` (nullable) = operator sở hữu; `PATCH /operation-plans/{id}/claim` (permission `OPERATIONPLAN_MANAGE`)                                                                                                            | Ops queue UI, phân công                                 |

Nợ F1: attendance/tracking tiêu thụ `operation_plans.id`/`operation_checkpoints.id` — reconcile theo F1 do team attendance/media điều phối.

---

## 3. Ma trận truy vết (Traceability)

| Ref                 | Loại                 | Nội dung                                                                           | EDS                            | ADR                               |
| ------------------- | --------------------- | ----------------------------------------------------------------------------------- | ------------------------------ | --------------------------------- |
| BR-30               | BR                    | Plan chỉ cho booking CONFIRMED                                                     | 001                            | ADR-10                            |
| BR-31               | BR                    | Plan đủ: itinerary, xe, HDV, attendance list, liên hệ khẩn cấp trước review | 002                            | ADR-OPPLAN-state-machine-and-seed |
| BR-32               | BR                    | Sức chứa xe ≥ sĩ số nhóm                                                      | 002 (READY validator)          | ADR-OPPLAN-state-machine-and-seed |
| BR-33               | BR                    | HDV rảnh, không trùng lịch                                                      | 002 (READY validator)          | —                                |
| BR-36               | BR                    | Thay đổi sau READY cần TM authorize + audit                                      | 002                            | ADR-OPPLAN-state-machine-and-seed |
| BR-37               | BR                    | TM duyệt plan (IN_REVIEW→APPROVED)                                                | 002                            | ADR-OPPLAN-state-machine-and-seed |
| BR-55               | BR                    | SchoolRep xác nhận sĩ số cuối trước READY                                    | 002 (gate G11)                 | —                                |
| BR-100              | BR                    | Checkpoint theo thứ tự thời gian                                                 | 002 (seed + sort_order)        | ADR-OPPLAN-state-machine-and-seed |
| BR-118              | BR                    | Ghi history mọi transition                                                         | 002 (state machine)            | ADR-10                            |
| UC-OPS-02           | UC                    | Create Operation Plan                                                               | 001                            | ADR-10                            |
| UC-OPS-05/06/07     | UC                    | Assign guide/vehicle/tracker                                                        | 002 (dùng registry R1–R4)    | ADR-OPPLAN-state-machine-and-seed |
| UC-TM-03            | UC                    | Gán tour cho Operator                                                              | 002 (self-claim + TM override) | ADR-OPPLAN-operator-self-claim    |
| G11/G16/G17/G-COORD | Gate businessflow §5 | Điều kiện READY (sĩ số/bảo hiểm/bữa ăn/tọa độ)                          | 002 (READY validator)          | ADR-OPPLAN-state-machine-and-seed |

---

## 4. Ma trận phân quyền (permission — hasAuthority, `@EnableMethodSecurity` đã bật)

| Hành động                                    | TOUR_OPERATOR_STAFF | TOUR_MANAGER          | ADMIN | Khác                                                 |
| ----------------------------------------------- | ------------------- | --------------------- | ----- | ----------------------------------------------------- |
| Xem hàng đợi plan + chi tiết                | ✅                  | ✅                    | ✅    | SchoolRep: chỉ plan trường mình (đọc hạn chế) |
| Claim plan (nhận việc)                        | ✅ (lead=NULL)      | —                    | —    | —                                                    |
| Reassign lead (override)                        | ❌                  | ✅                    | ✅    | —                                                    |
| Sửa nhóm/xe/HDV/checkpoint (khi PLANNING)     | ✅ (lead của plan) | ✅                    | ✅    | —                                                    |
| Submit review (PLANNING→IN_REVIEW)             | ✅ (lead)           | ✅                    | —    | —                                                    |
| Duyệt/trả plan (IN_REVIEW→APPROVED/PLANNING) | ❌                  | ✅                    | ✅    | —                                                    |
| Lock → READY                                   | ✅ (lead)           | ✅                    | —    | —                                                    |
| Thay đổi sau READY                            | ❌                  | ✅ (authorize, BR-36) | ✅    | —                                                    |

> Permission code đề xuất: `OPERATIONPLAN_VIEW`, `OPERATIONPLAN_MANAGE` (sửa/claim/submit/lock), `OPERATIONPLAN_APPROVE` (TM duyệt/override/thay-đổi-sau-READY). Seed **admin-first** (chỉ ADMIN seed; TM/Operator cấp runtime qua Role & Permission) — theo `ADR-RESOURCE-permission-model-admin-first`.

---

## 5. Error codes (prefix `OPPLAN_`)

| Code                                 | HTTP | Khi nào                                                           |
| ------------------------------------ | ---- | ------------------------------------------------------------------ |
| `OPPLAN_NOT_FOUND`                 | 404  | plan id không tồn tại                                           |
| `OPPLAN_BOOKING_NOT_FOUND`         | 404  | booking của plan không tồn tại                                |
| `OPPLAN_INVALID_STATUS_TRANSITION` | 409  | transition ngoài state machine                                    |
| `OPPLAN_ALREADY_CLAIMED`           | 409  | claim khi plan đã có lead khác                                 |
| `OPPLAN_NOT_LEAD`                  | 403  | sửa/submit/lock khi không phải lead (và không phải TM/Admin) |
| `OPPLAN_READY_PRECONDITION_FAILED` | 409  | lock→READY khi chưa đủ gate (kèm danh sách gate thiếu)      |
| `OPPLAN_LOCKED_CHANGE_FORBIDDEN`   | 409  | sửa sau READY/IN_PROGRESS/COMPLETED khi không phải TM/Admin    |
| `OPPLAN_CHECKPOINT_NOT_FOUND` / `OPPLAN_VEHICLE_NOT_FOUND` / `OPPLAN_ITEM_NOT_FOUND` / `OPPLAN_PREP_TASK_NOT_FOUND` / `OPPLAN_INSURANCE_NOT_FOUND` | 404 | con của plan không tồn tại |
| `OPPLAN_ITEM_KIND_INVALID` / `OPPLAN_ITEM_REQUIRED` / `OPPLAN_ITEM_REQUIRED_FORBIDDEN` | 409/403 | validate plan-item (ATTENDANCE/LIVESTREAM) |
| `OPPLAN_ROSTER_EMPTY` / `OPPLAN_ROSTER_ALREADY_LOCKED` | 409 | lock-roster: danh sách rỗng / đã khoá |
| `OPPLAN_ROSTER_CONFIRM_FORBIDDEN` / `OPPLAN_ROSTER_CONFIRM_OFFLINE_CHANNEL` / `OPPLAN_ROSTER_NOT_CONFIRMED_BY_SCHOOL` / `OPPLAN_ROSTER_PHONE_ATTESTATION_REQUIRED` | 403/409 | xác nhận sĩ số 2 kênh (School online / Ops phone-proxy, BR-55) |
| `OPPLAN_MEAL_ALLERGY_INVALID` / `OPPLAN_PROFILE_NOT_FOUND` / `OPPLAN_SCHOOL_REP_NOT_FOUND` | 409/404 | meal-allergy confirm / resolve actor |
| `ROSTER_BOOKING_NOT_CONFIRMED`     | 409  | (EDS-001) gate roster                                              |

> Lỗi mượn từ registry khi gán (bubble qua): `TGD_*` (HDV R1), `VHC_*` (xe R2), `TRK_*` (tracker R3), `ROSTER_STUDENT_NOT_FOUND`, `ACCOMPANYING_NOT_FOUND`.
> Convention lỗi HTTP theo hiện trạng codebase — F5 chưa chốt (businessflow §10 mục 11); nếu F5 đổi thì đổi tập trung. `OPPLAN_ROSTER_SYNC_PLAN_MISSING` (thiết kế EDS-001 cũ) không còn trong code.

---

## 6. Domain event catalog

> **Hiện trạng code:** chỉ có 2 record trong `OperationPlanEvents` (nội bộ package). Lịch sử transition đi qua `AuditLog` (không có Spring event `StatusChanged` riêng).

| Event (record `OperationPlanEvents`) | Trigger        | Publisher                    | Consumer                                                 |
| ----------------------------------- | -------------- | ---------------------------- | -------------------------------------------------------- |
| `Claimed(planId, operatorProfileId, actorAccountId, occurredAt)` | operator claim | `OperationPlanServiceImpl` | notification (TM) |
| `Ready(planId, actorAccountId, occurredAt)` | plan → READY | `OperationPlanServiceImpl` | publish kế hoạch xuống app Guide/Teacher; parent link |

*Audit (thay cho các event thiết kế cũ):* mỗi transition + roster-lock + lead-reassign ghi 1 dòng `AuditLog` (`entityType=OPERATION_PLAN`, action `STATUS_CHANGE`/`ROSTER_LOCKED`, from/to/reason). Đồng bộ Booking ONGOING/COMPLETED thực hiện trực tiếp trong state machine (`START`/`COMPLETE`).

---

## 7. Bảng dữ liệu — tổng quan (chi tiết ở EDS-002)

**`operation_plans` (nâng cấp):** + `planned_date`, `roster_locked_at`, `lead_operator_staff_profile_id`, `school_roster_confirmed_at/by`, `school_roster_confirmation_channel/note`, `tracking_policy` (jsonb), **`prep_tasks` (jsonb)**, **`staff` (jsonb)**, **`insurance_documents` (jsonb)**; CHECK status 8 giá trị.
**Bảng con:** `operation_checkpoints` (bỏ `planned_end` từ 2026-07-30), `operation_vehicles` (HDV+tracker gộp vào đây), **`operation_vehicle_rosters`** (xếp học sinh vào xe, audit-preserving), **`operation_plan_items`** (ATTENDANCE/LIVESTREAM, V60 — phiên chạy thật `attendance_sessions`/`livestream_sessions` gắn `operation_plan_item_id`, có `PlanItemExecutionSummary` planned↔actual).
**F2:** `booking_roster_students.operation_plan_id` (V37) + `operation_vehicle_rosters`.

> ⚠ **Thay đổi mô hình so với thiết kế v1.0 (đã đồng bộ code 2026-07-29):**
> 1. Bảng **`operation_groups` KHÔNG được tạo** — HDV/tracker gắn thẳng `operation_vehicles`; xếp học sinh qua `operation_vehicle_rosters` (không có cột `operation_group_id`).
> 2. **`operation_prep_tasks` KHÔNG là bảng** — prep-task là mảng jsonb `operation_plans.prep_tasks` (`OperationPrepTaskItem`). Tương tự bảo hiểm (`insurance_documents` jsonb) và staff (`staff` jsonb).
> 3. **`operation_plan_status_history` KHÔNG được tạo** — dùng `AuditLog` chung.
> 4. `operation_plan_students` (ADR-BOOKING-roster-and-operation-plan-01/02, EDS-001) đã bị DROP (V37) — dùng F2.

---

## 8. Quy ước chung (như các feature khác)

- Entity `@Entity` + `@Id UUID` + `@PrePersist/@PreUpdate`; constructor injection; `ApiResponse<T>`; `AppException(code, msg, HttpStatus)`.
- Mọi transition status qua `OperationPlanStateMachine` + ghi `operation_plan_status_history` (mẫu `booking_status_history`, BR-118).
- Không endpoint DELETE (soft qua CANCELLED). `actorAccountId` lấy từ JWT subject.
- SQL tay idempotent (`CREATE TABLE IF NOT EXISTS`, `ADD COLUMN IF NOT EXISTS`), số V tiếp theo — **kiểm tra số mới nhất trước khi commit** (team từng trùng V-number).

---

## 9. Definition of Ready + Trình tự triển khai (sẵn sàng implement)

### 9.1 Checklist "sẵn sàng bắt tay code" (Definition of Ready)

| Hạng mục                                                                                                                                         | Trạng thái                                              |
| -------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| Bộ tài liệu đầy đủ (EDS-000/001/002/003, TDD-000/002, 2 ADR-OPPLAN)                                                                         | ✅                                                        |
| Quyết định khóa (ADR): state machine+seed, self-claim                                                                                          | ✅ Proposed (đủ để code; chờ review chính thức)    |
| Hợp đồng đóng băng F1/F2/F-STATUS/F-SEED/F-CLAIM/F-SERVICE (§2)                                                                             | ✅ chốt                                                  |
| Schema hiện tại đã verify từ dump (operation_plans stub, roster có operation_plan_id, KHÔNG còn operation_plan_students)                   | ✅                                                        |
| Doc lỗi thời đã đánh dấu (EDS-001 §banner, TDD-001 §banner, ADR roster-01/02)                                                             | ✅                                                        |
| Số migration: **as-built V54–V65** (V57 insurance jsonb, V58 meal-allergy, V60 plan-items, V61 roster-confirm, V65 vehicle external_label); bảng lõi tạo trước V49 | ✅ đã áp |
| Phụ thuộc cross-team (xem §9.3)                                                                                                                 | ⚠ core chạy được không cần chờ (degrade graceful) |

### 9.2 Trình tự build — **as-built (đã hoàn thành, đồng bộ code 2026-07-29)**

```
[Chặng 0 ✅] ensureForConfirmedBooking tạo stub + gate roster CONFIRMED + roster gắn operation_plan_id
[Chặng 1 ✅] Schema: operation_plans (+planned_date/roster_locked_at/lead + jsonb prep_tasks/staff/insurance_documents
             + school_roster_confirm*; enum 8 giá trị) + operation_checkpoints/vehicles/vehicle_rosters/plan_items
             (migration V54–V65; KHÔNG có operation_groups/operation_prep_tasks/status_history riêng)
[Chặng 2 ✅] OperationPlanStateMachine (transition×event + ghi AuditLog + đồng bộ Booking + expire field grants)
[Chặng 3 ✅] seed checkpoints/vehicles từ booking_versions JSONB + boarding attendance plan-items (prep-task seed = backlog)
[Chặng 4 ✅] Self-claim (MANAGE) + TM assign (APPROVE)
[Chặng 5 ✅] CRUD vehicles/checkpoints/plan-items + gán HDV/tracker vào xe + xếp học sinh/người-lớn vào xe (vehicle_rosters)
             + auto-assign theo lớp — check registry R1/R2/R3 ACTIVE
[Chặng 6 ✅] READY validator + 8 gate (G-COORD/G16/G17 feature-flag) + insurance upload/verify (G16 nội bộ)
[Chặng 7 ⚠] Reconcile F1 (điều phối attendance/media) — theo team tiêu thụ operation_plans.id/operation_checkpoints.id
[Chặng 8 ✅] Frontend (EDS-003): queue+claim → workspace nhiều tab → ready-check → start/complete
```

### 9.3 Bắt đầu NGAY được vs chờ điều phối

| Nhóm                                                                                                                                                                                                                                                                                                                                  | Trạng thái |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------ |
| **Bắt đầu ngay** (không chờ ai): Chặng 1–6 core — migration, entity, state machine, seed từ field booking ĐANG CÓ, self-claim, CRUD, READY skeleton                                                                                                                                                                   | ✅           |
| **Degrade graceful** (chạy được, đầy đủ dần khi booking xong): seed prep-task cần booking `service line items (ops_relevant)`; seed checkpoint `title/description` cần booking itinerary migration (§BOOKING-EDS-001 §5.4). Chưa có → seed 0 prep-task (operator thêm tay) / dùng tên Activity thay title | ⚠           |
| **Chờ điều phối:** Chặng 7 (F1) cần team attendance/media; gate G16/G17/G-COORD cần feature bảo hiểm/y tế/Map4D → **feature-flag off**, không chặn core                                                                                                                                                       | ⚠           |

### 9.4 Definition of Done cho "core sẵn sàng vận hành"

Booking CONFIRMED → plan PENDING_PLANNING seed sẵn checkpoint/xe/plan-item → operator claim → gán HDV/tracker vào xe + xếp học sinh/người-lớn vào xe → prep-task tick + bảo hiểm VERIFIED → xác nhận sĩ số + lock-roster → ready-check pass các gate cứng → lock READY → start IN_PROGRESS → complete COMPLETED (đồng bộ Booking). **Trạng thái: đã đạt (code 🟢).** Còn lại: viết test TDD-002 theo mô hình mới; TDD-001 TC-006/007/008 refactor sang F2 hoặc bỏ.

---

*EDS-000 Overview — Operation Plan, tạo 2026-07-19. Con: EDS-001 (creation+sync, có sẵn), EDS-002 (plan core, mới), EDS-003 (frontend, mới).*
