# ADR-OPPLAN — Operation Plan: state machine đầy đủ + seed từ booking + tour_id ≡ operation_plans.id

**Status:** `Proposed` (chờ review GiapPQ + DuyHV)
**Date:** 2026-07-19
**Deciders:** GiapPQ (owner Operation Plan core), DuyHV (owner OPPLAN-EDS-001 creation+sync), Claude (AI-assisted)
**Context tags:** #operation-plan #state-machine #seed #booking #tour-id #cross-team
**Supersedes/Amends:** bổ sung & cập nhật `ADR-10` (nay chỉ còn đúng phần "tạo stub idempotent tại CONFIRMED") và phần Operation Plan của `ADR-BOOKING-roster-and-operation-plan-02` (đã lỗi thời một điểm — xem §Bối cảnh)

> Nguồn chuẩn: `03-Design/businessflow.md` (§3.4 state machine, §11.2 hợp đồng đóng băng F1/F2). ddl-auto:none → mọi thay đổi schema là SQL tay trong `database/sql-reference/V*.sql`.

---

## Tóm tắt vấn đề

`operation_plans` hiện là **stub trần** (id/booking_id/booking_version_id/status/timestamps) với enum status cũ chỉ 4 giá trị. Để làm được GĐ Prep (phân nhóm/xe/HDV/checkpoint, chốt READY) cần trả lời 4 câu:

1. Bộ **trạng thái** của operation plan là gì (bộ cũ `PENDING_PLANNING/IN_REVIEW/APPROVED/LOCKED` không phủ pha thực thi PLANNING/READY/IN_PROGRESS/COMPLETED)?
2. Dữ liệu chuyến (checkpoint, xe) lấy từ đâu — nhập tay lại hay **seed từ booking**?
3. Khái niệm "chuyến đi" (`tour_id`) mà media/face/attendance/tracking trỏ vào là gì?
4. Sau khi V37 bỏ `operation_plan_students`, **học sinh gắn vào nhóm** như thế nào?

## Bối cảnh — hiện trạng đã xác minh trong code/dump (2026-07-19)

- `operation_plans`: CHECK status ∈ {PENDING_PLANNING, IN_REVIEW, APPROVED, LOCKED}. Không có `planned_date`, `roster_locked_at`, `lead_operator_staff_profile_id`.
- **V37 đã DROP `operation_plan_students`**; `booking_roster_students` nay có `operation_plan_id NOT NULL` (roster gắn thẳng plan) + `class_id` (uuid rời, hướng tới `school_classes`, chưa có FK) + `roster_status` (ACTIVE/ANONYMIZED/DELETED). **Không có** `participation_status`/`group_id`. → Thiết kế "operation_plan_students với REGISTERED/WITHDRAWN/group_id" trong `ADR-BOOKING-roster-and-operation-plan-02` **không còn khớp code** — cần cập nhật cách mô hình nhóm.
- `booking_itinerary_items`: có `kind` (NORMAL/PICKUP/DROPOFF), `activity_id` nullable (slot Đón/Trả không activity), `start_datetime`. → nguồn seed checkpoint.
- `booking_version_vehicles`: `vehicle_type` (text), `quantity`, `note`, `sort_order`. → nguồn seed xe.
- `attendance_sessions.tour_id` **hiện = booking_id** và `checkpoint_id` là uuid rời không có bảng checkpoint → **vi phạm F1**, phải reconcile.
- Chưa tồn tại `operation_groups` / `operation_vehicles` / `operation_checkpoints`.

## Quyết định

### D1 — State machine đầy đủ (thay bộ 4 trạng thái cũ)

```
PENDING_PLANNING → PLANNING → IN_REVIEW → APPROVED → READY → IN_PROGRESS → COMPLETED
                                              ↑__________|                    (+ CANCELLED từ mọi trạng thái trước COMPLETED)
```

- Giữ `PENDING_PLANNING` (tạo tại CONFIRMED), `IN_REVIEW`, `APPROVED`.
- Thêm `PLANNING` (operator đã nhận, đang xếp), `READY` (**thay `LOCKED`** — ngữ nghĩa "đủ điều kiện xuất phát"), `IN_PROGRESS` (ngày đi), `COMPLETED`, `CANCELLED`.
- Migration: `LOCKED` cũ (nếu có dữ liệu) → map `READY`. Mở rộng CHECK constraint.
- `IN_PROGRESS`/`COMPLETED` đồng bộ ngược Booking → `ONGOING`/`COMPLETED` (booking enum đã có sẵn 2 giá trị này).
- Thực thi qua **một** `OperationPlanStateMachine` (mẫu `BookingStateMachine`, transition×actor tường minh, ghi history) — không rải if/else.

### D2 — Seed vận hành từ cam kết thương mại (không nhập lại tay)

Mở rộng `ensureForConfirmedBooking()` (giữ idempotent) để khi tạo plan lần đầu thì seed:
- `operation_checkpoints` ◄ `booking_itinerary_items` của `booking_version_id` được chấp nhận: mỗi item → 1 checkpoint (`activity_id` copy khi kind=NORMAL; slot PICKUP/DROPOFF → checkpoint không activity, tên "Đón/Trả tại trường", địa chỉ lấy từ `schools.address_line`); `planned_start` seed từ `start_datetime`.
- `operation_vehicles` ◄ `booking_version_vehicles`: mỗi dòng (loại xe × quantity) → tạo `quantity` bản ghi `operation_vehicles` rỗng biển số/tài xế để operator điền dần.
- `planned_date` khởi tạo = `bookings.desired_tour_date` (tách cột — dời ngày do thời tiết không đụng cam kết thương mại).
- Seed **một lần** lúc tạo plan; re-seed không ghi đè chỉnh sửa của operator (idempotent theo tồn tại checkpoint/vehicle).

### D3 — `tour_id` ≡ `operation_plans.id` (F1, đóng băng)

Toàn hệ dùng `operation_plans.id` làm `tour_id`; `operation_checkpoints.id` làm `checkpoint_id`; `operation_groups.id` làm `group_id`. Attendance/media/face/tracking hiện trỏ `booking_id`/uuid rời **phải reconcile** về nguồn này (việc của team attendance/media, điều phối qua F1 — xem EDS-000 §Hợp đồng đóng băng).

### D4 — Nhóm học sinh: gắn thẳng lên roster row (tiếp nối V37), KHÔNG tái lập bảng mapping

- Học sinh-trong-chuyến = `booking_roster_students WHERE operation_plan_id = plan AND roster_status='ACTIVE'` (đã có nhờ V37).
- Thêm cột `operation_group_id uuid NULL` (FK `operation_groups`) trên `booking_roster_students` để xếp em vào nhóm/xe. `NULL` = "đã vào chuyến, chưa xếp nhóm".
- **Trạng thái rút khỏi chuyến**: dùng `roster_status` hiện có (re-import loại em → xử lý theo luồng roster), KHÔNG thêm enum REGISTERED/WITHDRAWN mới (bộ cũ của ADR roster-02 đã bị V37 thay).
- Trade-off (ghi nhận): cột vận hành nằm chung bảng roster (trường-sở-hữu) — `ADR-BOOKING-roster-and-operation-plan-02` từng cảnh báo điều này, nhưng V37 đã chọn hướng gắn-thẳng; giữ nhất quán 1 hướng tốt hơn tái lập mapping layer. `operation_group_id` là metadata vận hành (không PII), rủi ro thấp.

## Hệ quả

**Tích cực:** vận hành seed sẵn từ đề xuất (không nhập lại); một nguồn `tour_id` cho toàn hệ; nhóm học sinh đơn giản (1 cột), khớp hướng V37.
**Trade-off:** phải viết migration mở rộng status + 3 bảng mới + cột group; attendance/media phải sửa theo F1 (nợ kỹ thuật hiện hữu, làm sớm F1 để sửa 1 lần); cột ops trên bảng roster.
**Compliance:** không copy PII sang bảng vận hành; `operation_group_id` phi PII.

## Phương án đã cân nhắc & loại

| PA | Mô tả | Vì sao loại |
|---|---|---|
| Tái lập `operation_plan_students` (như ADR roster-02) | mapping table riêng | đi ngược V37 vừa mới đơn giản hóa; thêm join mọi query |
| Bảng `tours` riêng tách operation_plans | thực thể tour trung gian | thêm join, không mang thêm dữ liệu — plan đã 1-1 chuyến |
| Không seed, operator nhập tay | đơn giản code | lệch cam kết thương mại, nhập lại tốn công, dễ sai |

## Liên quan
- Cách gán operator: `ADR-OPPLAN-operator-self-claim.md`.
- `businessflow.md` §3.4 (state machine chuẩn), §5 (gate G11/G16/G17/G-COORD), §11.6/11.7 (hiện trạng code).
- `ADR-10` (giữ phần ensure idempotent), `ADR-BOOKING-roster-and-operation-plan-01/02` (target design, phần operation_plan_students đã lỗi thời — dẫn chiếu có ghi chú).
