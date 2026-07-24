# KTBMS-OPPLAN-EDS-000 — Operation Plan Overview

| Field                    | Value                                                                                                                                                                                                                                          |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Document ID**    | `KTBMS-OPPLAN-EDS-000`                                                                                                                                                                                                                       |
| **Version**        | `1.0`                                                                                                                                                                                                                                        |
| **Date**           | `2026-07-19`                                                                                                                                                                                                                                 |
| **Status**         | Approved                                                                                                                                                                                                                                       |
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
| Tạo plan stub idempotent tại CONFIRMED + gate roster + gắn roster vào plan                                                                                                                                                                                                                                                                                         | `EDS-001_Backend`  | ✅ đã viết, code 🟢 (cần cập nhật staleness — §7) |
| **Plan core**: mở rộng `operation_plans` (planned_date/roster_locked_at/lead), state machine đầy đủ §3.4, **seed** checkpoint/xe/**prep-task** từ booking, 4 bảng con (`operation_checkpoints/vehicles/groups` + `operation_prep_tasks`), gán học sinh vào nhóm, **operator self-claim**, **READY validator** + gates | `EDS-002_Backend`  | 🆕                                                        |
| Màn Ops planning (kéo-thả nhóm/xe/HDV, checklist prep-task, READY)                                                                                                                                                                                                                                                                                                 | `EDS-003_Frontend` | 🆕 tài liệu này mở                                    |

**KHÔNG thuộc phạm vi** (feature/doc khác): registry HDV/xe/tracker (`resource-management/` — R1–R4), import roster (`student-roster-import/`), ủy quyền 4 scope (F3, feature riêng), bảo hiểm chuyến (`operation_plan_insurances` — EDS con/feature nhỏ riêng), điểm danh/media/livestream/tracking (GĐ Vận hành — chỉ tiêu thụ F1).

---

## 2. Hợp đồng giao diện ĐÓNG BĂNG (kiểu F1/F2 — businessflow §11.2)

> Đây là mặt tiếp xúc để các nhánh khác code song song mà không chờ core xong. **Không đổi sau khi chốt** trừ khi có ADR mới.

| #                   | Nội dung đóng băng                                                                                                                                                                                                                                                    | Consumer                                                  |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| **F1**        | `tour_id ≡ operation_plans.id` · `checkpoint_id ≡ operation_checkpoints.id` · `group_id ≡ operation_groups.id`                                                                                                                                                 | attendance, media, face, tracking, AI tool                |
| **F2**        | Học sinh-trong-chuyến =`booking_roster_students WHERE operation_plan_id = <plan> AND roster_status='ACTIVE'`; nhóm qua `booking_roster_students.operation_group_id` (nullable). **Không** dùng bảng `operation_plan_students` (đã bỏ V37)            | roster sync, attendance, parent link                      |
| **F-SERVICE** | Dịch vụ (bữa ăn/mũ/vé...) =`booking_additional_items` (line item, ADR-BOOKING-service-line-items); dòng `ops_relevant=true` → seed `operation_prep_tasks`. Số người lớn đi kèm = `booking_versions.accompanying_adults_count` (nuôi capacity gate) | Ops UI (checklist), READY validator                       |
| **F-STATUS**  | Enum`OperationPlanStatus` = `PENDING_PLANNING, PLANNING, IN_REVIEW, APPROVED, READY, IN_PROGRESS, COMPLETED, CANCELLED` (§3.4 businessflow)                                                                                                                          | Ops UI, booking (đồng bộ ONGOING/COMPLETED), báo cáo |
| **F-SEED**    | `operation_checkpoints` seed từ `booking_itinerary_items` (kind NORMAL/PICKUP/DROPOFF); `operation_vehicles` seed từ `booking_version_vehicles`                                                                                                                 | Ops UI, hiển thị lịch trình                           |
| **F-CLAIM**   | `operation_plans.lead_operator_staff_profile_id` (nullable) = operator sở hữu; `PATCH /operation-plans/{id}/claim`                                                                                                                                                  | Ops queue UI, phân công                                 |

Nợ F1 hiện hữu: `attendance_sessions.tour_id` đang = `booking_id`, `checkpoint_id` uuid rời → team attendance reconcile theo F1 khi core xong.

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
| `OPPLAN_INVALID_STATUS_TRANSITION` | 409  | transition ngoài state machine                                    |
| `OPPLAN_ALREADY_CLAIMED`           | 409  | claim khi plan đã có lead khác                                 |
| `OPPLAN_NOT_LEAD`                  | 403  | sửa/submit/lock khi không phải lead (và không phải TM/Admin) |
| `OPPLAN_READY_PRECONDITION_FAILED` | 409  | lock→READY khi chưa đủ gate (kèm danh sách gate thiếu)      |
| `OPPLAN_LOCKED_CHANGE_FORBIDDEN`   | 409  | sửa sau READY mà không qua TM authorize                         |
| `OPPLAN_ROSTER_SYNC_PLAN_MISSING`  | 409  | (EDS-001) sync không thấy plan                                   |
| `ROSTER_BOOKING_NOT_CONFIRMED`     | 409  | (EDS-001) gate roster                                              |

> Convention lỗi HTTP (map 401/403/409 → 200 body-status?) theo hiện trạng codebase — F5 chưa chốt (businessflow §10 mục 11); nếu F5 đổi thì đổi tập trung, không đổi từng module.

---

## 6. Domain event catalog

| Event                               | Trigger                                | Publisher                              | Consumer                                                 |
| ----------------------------------- | -------------------------------------- | -------------------------------------- | -------------------------------------------------------- |
| `OperationPlanEnsured`            | tạo/tìm thấy plan tại CONFIRMED    | `OperationPlanServiceImpl` (EDS-001) | Ops notification                                         |
| `OperationPlanClaimedEvent`       | operator claim                         | `OperationPlanServiceImpl`           | notification (TM)                                        |
| `OperationPlanStatusChangedEvent` | mọi transition (from/to/actor/reason) | `OperationPlanStateMachine`          | audit (BR-118), notification                             |
| `OperationPlanReadyEvent`         | plan → READY                          | `OperationPlanServiceImpl`           | publish kế hoạch xuống app Guide/Teacher; parent link |
| `OperationPlanRosterSynced`       | sync sau import (EDS-001)              | `RosterImport`/sync                  | attendance readiness                                     |

---

## 7. Bảng dữ liệu — tổng quan (chi tiết ở EDS-002)

**Nâng cấp** `operation_plans`: + `planned_date date`, `roster_locked_at timestamptz null`, `lead_operator_staff_profile_id uuid null`; mở rộng CHECK status theo F-STATUS.
**Mới**: `operation_checkpoints`, `operation_vehicles`, `operation_groups`, `operation_prep_tasks` (+ cột `booking_roster_students.operation_group_id`).
**Giữ nguyên/đổi ngữ nghĩa**: `booking_roster_students` (đã có `operation_plan_id` từ V37 — là F2).

> ⚠ **Cảnh báo lỗi thời:** `ADR-BOOKING-roster-and-operation-plan-01/02` và `EDS-001` mô tả bảng `operation_plan_students` (participation_status REGISTERED/WITHDRAWN, group_id). **V37 đã DROP bảng này**; roster gắn thẳng `operation_plan_id`, nhóm qua `operation_group_id`. Khi đọc 2 ADR đó, bỏ qua phần `operation_plan_students` — thay bằng F2 ở đây.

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
| Số migration:**V42 cao nhất** (2026-07-19); resource-management nhắm V43 → **OPPLAN core = V44** (điều phối trước khi commit) | ⚠ điều phối                                           |
| Phụ thuộc cross-team (xem §9.3)                                                                                                                 | ⚠ core chạy được không cần chờ (degrade graceful) |

### 9.2 Trình tự build (hợp nhất EDS-001 đã code + EDS-002 mới)

```
[Chặng 0 ✅ đã có] ensureForConfirmedBooking tạo stub + gate roster CONFIRMED + roster gắn operation_plan_id
[Chặng 1] Migration V44 (EDS-002 §2): nâng operation_plans (planned_date/roster_locked_at/lead + enum §3.4)
          + operation_checkpoints/vehicles/groups/prep_tasks + operation_group_id + status_history
          + entity/repo + enum OperationPlanStatus mở rộng
[Chặng 2] OperationPlanStateMachine (transition×actor + ghi history, mẫu BookingStateMachine)
[Chặng 3] Mở rộng ensureForConfirmedBooking: seed checkpoints/vehicles/prep-tasks từ booking (§4)
[Chặng 4] Self-claim + TM assign (§5) — bê pattern claim booking
[Chặng 5] CRUD groups/vehicles/checkpoints + xếp học sinh vào nhóm (operation_group_id) — check registry ACTIVE
[Chặng 6] READY validator + gates (§6) — G16/G17/G-COORD gọi qua interface (feature-flag)
[Chặng 7] Reconcile F1 (điều phối attendance/media): attendance_sessions.tour_id → operation_plans.id
[Chặng 8] Frontend (EDS-003): queue+claim → workspace 7 tab → ready-check
```

### 9.3 Bắt đầu NGAY được vs chờ điều phối

| Nhóm                                                                                                                                                                                                                                                                                                                                  | Trạng thái |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------ |
| **Bắt đầu ngay** (không chờ ai): Chặng 1–6 core — migration, entity, state machine, seed từ field booking ĐANG CÓ, self-claim, CRUD, READY skeleton                                                                                                                                                                   | ✅           |
| **Degrade graceful** (chạy được, đầy đủ dần khi booking xong): seed prep-task cần booking `service line items (ops_relevant)`; seed checkpoint `title/description` cần booking itinerary migration (§BOOKING-EDS-001 §5.4). Chưa có → seed 0 prep-task (operator thêm tay) / dùng tên Activity thay title | ⚠           |
| **Chờ điều phối:** Chặng 7 (F1) cần team attendance/media; gate G16/G17/G-COORD cần feature bảo hiểm/y tế/Map4D → **feature-flag off**, không chặn core                                                                                                                                                       | ⚠           |

### 9.4 Definition of Done cho "core sẵn sàng vận hành"

Booking CONFIRMED → plan PENDING_PLANNING seed sẵn checkpoint/xe → operator claim → xếp nhóm/xe/HDV/kéo học sinh → prep-task tick → ready-check pass các gate cứng → lock READY → (ngày đi) IN_PROGRESS. TDD-002 (Red-Gate) chuyển xanh; TDD-001 TC-006/007/008 refactor sang F2 hoặc bỏ.

---

*EDS-000 Overview — Operation Plan, tạo 2026-07-19. Con: EDS-001 (creation+sync, có sẵn), EDS-002 (plan core, mới), EDS-003 (frontend, mới).*
