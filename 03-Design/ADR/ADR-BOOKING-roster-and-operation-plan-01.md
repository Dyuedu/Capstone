# ADR-BOOKING — Roster ownership (Booking vs Operation Plan): collection timing + target Booking × Operation Plan design

**Status:** `Proposed — để thảo luận liên nhóm (Booking × Roster × Ops)`
**Date:** 2026-07-12
**Deciders:** GiapPQ + dev Roster/Ops (chờ thảo luận), Claude (AI-assisted, phân tích & thiết kế)
**Context tags:** #booking #roster #operation-plan #privacy #cross-team #target-design

> **Ghi chú convention đặt tên (áp dụng từ ADR này):** bỏ đánh số thứ tự (đã 2 lần va số giữa các nhánh song song: ADR-07/08 và các file migration V-số trùng), tên file = `ADR-<FEATURE>-<tóm-tắt-vấn-đề>`, mỗi ADR một quyết định, phần "Tóm tắt vấn đề" đặt ngay đầu.

---

## Tóm tắt vấn đề

Team Roster đã gắn danh sách học sinh (`booking_roster_students`) trực tiếp vào `bookings` và đề xuất giữ nguyên như vậy, thêm lớp ánh xạ sang operation plan khi cần vận hành. Cần trả lời: **(1)** thực tế trường có gửi danh sách học sinh trước khi ký hợp đồng không — tức roster có được phép tồn tại trên booking chưa CONFIRMED? **(2)** tạo operation plan "khung" từ booking rồi mới nạp roster có thuận vận hành hơn không? **(3)** lớp ánh xạ mới đề xuất quan hệ thế nào với bảng pilot `student_tour_assignments` đã tồn tại? Và từ đó: **(4)** thiết kế target của cụm Booking × Operation Plan × Roster trông như thế nào để cả 3 team cùng nhắm về một đích.

## Bối cảnh — hiện trạng 2 workstream (đã xác minh trong code, 2026-07-12)

**Phía Roster (origin/dev):**
- `roster_import_batches` + `booking_roster_students` gắn `@ManyToOne Booking` (JPA thật); PII mã hoá AES; authorize theo `bookings.school_id`.
- **Không có bất kỳ kiểm tra `Booking.status` nào trong toàn bộ roster service** — trường có thể upload PII học sinh khi booking còn `PENDING`, thậm chí chưa có đề xuất nào.
- `student_tour_assignments` (student → `tour_id` + tên tour denormalize): bảng **pilot cho AI data tool PARENT_ASSIGNED_TOURS**, hiện không service nào ghi trong luồng thật, `tour_id` không FK tới bảng nào (bảng tour instance chưa tồn tại).

**Phía Booking (nhánh feature/booking):**
- Finalize hợp đồng đã ký → booking `CONFIRMED` → **`OperationPlan` stub tự tạo** (`operation_plans`, unique theo `booking_id`, idempotent — BR-30). Tức "operation khung từ booking" **đã tồn tại trong code**.
- `booking_versions` giữ cam kết thương mại: giá/HS, đặt cọc, số HDV, số tracker, số xe + loại xe (đơn — xem `ADR-BOOKING-multiple-vehicle-types-in-proposal.md`), danh sách hoạt động + giờ dự kiến (`booking_itinerary_items`).

**Đề xuất của dev Roster (trao đổi 2026-07-12):** roster gắn booking là đúng nếu nó là danh sách đăng ký gốc — booking là nguồn nghiệp vụ, plan sinh sau, booking có thể chưa có plan, re-import ở cấp booking hợp lý hơn. Nếu vận hành cần "học sinh trong kế hoạch cụ thể" thì thêm `operation_plan_students`/`operation_plan_roster_assignments` làm lớp ánh xạ; thông tin vận hành (xe nào, nhóm nào, HDV nào, attendance, pickup/dropoff) nằm theo plan, không nằm ở roster gốc.

## Phân tích thực tiễn vận hành

### Q1 — Trường có gửi danh sách học sinh TRƯỚC hợp đồng không?

**Không, và không nên thiết kế cho việc đó làm mặc định.** Bốn căn cứ:

1. **Báo giá chỉ cần SỐ LƯỢNG, không cần danh tính.** Đơn giá × số học sinh dự kiến — `bookings.expected_student_count` phục vụ đủ toàn bộ giai đoạn tư vấn/đề xuất/ký. Không bước nào trước hợp đồng cần biết *em nào* đi.
2. **Rủi ro pháp lý dữ liệu trẻ em.** Nghị định 13/2023/NĐ-CP xếp dữ liệu trẻ em vào nhóm cần bảo vệ chặt; thu PII học sinh khi chưa có quan hệ hợp đồng là rủi ro cho cả trường lẫn công ty (chính team Roster cũng đã mã hoá AES + mask — cùng nhận thức). Consent phụ huynh trên thực tế chỉ thu **sau khi chuyến đi chắc chắn diễn ra**.
3. **Danh sách thật dao động đến sát ngày đi** (đăng ký thêm/rút, ốm). Quy trình thực tế: hợp đồng ký theo số lượng dự kiến + điều khoản chốt danh sách X ngày trước khởi hành → trường nộp → chỉnh sửa đến mốc chốt. Roster bản chất là **dữ liệu hậu hợp đồng, nhiều lần sửa**.
4. Trường gửi sớm "danh sách nháp để ước lượng xe" có tồn tại — nhưng cái cần là **bảng số lượng theo lớp**, không phải PII từng em; không đưa vào hệ thống.

→ **Gap phải sửa:** đề xuất BR mới **`BR-ROSTER-GATE` — chỉ cho import/re-import roster khi `Booking.status = CONFIRMED`**, khoá sau mốc chốt danh sách (`operation_plans.roster_locked_at`, xem thiết kế bên dưới).

### Q2 — Operation khung từ booking rồi mới nạp roster có thuận hơn không?

**Có — và trình tự này đã có sẵn một nửa, chỉ cần ghép 2 phía lại:**

```
Hợp đồng ký (SIGNED) → finalize → Booking CONFIRMED
   → OperationPlan KHUNG tự tạo (đã implement, idempotent)      ← phía Booking đã có
   → Trường nộp roster (gate CONFIRMED — BR-ROSTER-GATE)         ← phía Roster thêm gate
   → Roster tự đổ vào plan (operation_plan_students, upsert)     ← lớp ánh xạ (thiết kế dưới)
   → Ops xếp nhóm / gán xe / gán HDV / lịch trình checkpoint
   → Trường re-import → plan nhận cảnh báo out-of-sync           ← đúng ý 4 của dev Roster
```

### Q3 — Lớp ánh xạ: đồng thuận, nhưng phải HỢP NHẤT với bảng pilot

`operation_plan_students` đề xuất **trùng ngữ nghĩa với `student_tour_assignments`** đang tồn tại. Không được để 2 bảng mapping song song — AI data tool PARENT_ASSIGNED_TOURS đang đọc bảng pilot, ops sẽ ghi bảng mới → phụ huynh hỏi chatbot nhận câu trả lời từ bảng không ai ghi. Hợp nhất theo thiết kế target dưới đây.

---

## THIẾT KẾ TARGET — Booking × Operation Plan × Roster

### Nguyên tắc trung tâm: "Đề xuất cam kết SỐ LƯỢNG — Kế hoạch gán DANH TÍNH"

Mọi quyết định thiết kế dưới đây suy ra từ một quan sát vận hành: giai đoạn **thương mại** (booking/đề xuất/hợp đồng) chỉ nói *bao nhiêu* — 80 học sinh, 2 xe 45 chỗ + 1 xe 16 chỗ, 3 HDV, 5 điểm tham quan với giờ *dự kiến*. Giai đoạn **vận hành** (operation plan) biến từng con số thành *ai/cái nào cụ thể* — 78 em này, xe biển 29B-12345 tài xế anh Hùng, HDV Trang + Minh, checkpoint 08:15 cổng Lăng Bác. Hai giai đoạn có nhịp thay đổi khác nhau (thương mại bất biến sau ký — BR-112; vận hành sửa đến sát giờ đi) nên **không được dùng chung bảng**, nhưng vận hành phải **seed từ thương mại** để không nhập lại từ đầu và không lệch cam kết.

```
  SALES & BOOKING (thương mại — bất biến sau ký)   │   OPERATIONS (vận hành — sống đến ngày đi)
                                                   │
  bookings ─1:N─ booking_versions ─1:N─ contracts  │   operation_plans  (id ≡ tour_id toàn hệ)
     │               │ booking_itinerary_items ────┼──seed──► operation_checkpoints
     │               │ booking_version_vehicles ───┼──seed──► operation_vehicles
     │               │ (số HDV, số tracker) ───────┼──seed──► operation_groups (gán người thật)
     │               └ snapshot người đại diện     │        └ operation_plan_students ◄─┐
     │                                             │                                    │ sync
  ROSTER (dữ liệu gốc HS — GIỮ NGUYÊN SCHEMA)      │                                    │
  roster_import_batches ─► booking_roster_students ┼────────────────────────────────────┘
                                                   │
  MEDIA / FACE / ATTENDANCE / AI-TOOL: tour_id ≔ operation_plans.id;
  checkpoint_id ≔ operation_checkpoints.id; group_id ≔ operation_groups.id
  (chỉ chốt NGUỒN GIÁ TRỊ — không đổi schema các bảng đã có)
```

### Entity chi tiết + lý do

**1. `operation_plans` — nâng cấp stub hiện có**

| Cột | Kiểu | Lý do (dữ liệu/vận hành thực tế) |
|---|---|---|
| `id` | UUID | **≡ `tour_id` toàn hệ thống** — media, face, attendance, AI tool trỏ về đây. Một chuyến đi thật = một plan; không tạo thêm bảng "tours" trung gian vì không có dữ liệu nào của "tour" nằm ngoài plan |
| `booking_id` | UUID, UNIQUE | 1 booking = 1 chuyến (đúng nghiệp vụ hiện tại); unique chặn double-plan |
| `booking_version_id` | UUID | Bản đề xuất ĐƯỢC CHẤP NHẬN — nguồn seed + mốc đối chiếu "vận hành có lệch cam kết không" |
| `status` | enum | `PENDING_PLANNING → PLANNING → READY → IN_PROGRESS → COMPLETED`, `CANCELLED`. Vận hành cần biết plan nào chưa ai nhận (PENDING), đang xếp (PLANNING), đủ điều kiện xuất phát (READY = roster chốt + đủ nhóm/xe/HDV) |
| `planned_date` | date | Khởi tạo = `desired_tour_date` của booking nhưng **tách cột** — ngày thương mại và ngày vận hành có thể lệch (mưa bão dời ngày: hợp đồng không đổi, plan đổi) |
| `roster_locked_at` | timestamptz null | Mốc chốt danh sách (điều khoản hợp đồng X ngày trước khởi hành). Sau mốc: trường hết quyền re-import, chỉ ops override — trả lời câu hỏi "ai được sửa sau chốt" bằng dữ liệu thay vì quy ước miệng |
| `lead_operator_staff_profile_id` | UUID null | Ops nhận plan — giống sale nhận booking; cần cho phân công & truy trách nhiệm |
| `created_at/updated_at` | | audit |

**2. `operation_plan_students` — HỢP NHẤT từ `student_tour_assignments`**

| Cột | Kiểu | Lý do |
|---|---|---|
| `operation_plan_id` | UUID FK | thay `tour_id` mồ côi của bảng pilot |
| `roster_student_id` | UUID → `booking_roster_students.id` | nối vào **dữ liệu gốc** của team Roster — PII vẫn chỉ nằm một chỗ (mã hoá), bảng này không copy tên/ngày sinh |
| `group_id` | UUID null → `operation_groups` | phân nhóm — null = "đã vào chuyến, chưa xếp nhóm" (trạng thái tự nhiên ngay sau import) |
| `participation_status` | enum | `REGISTERED / WITHDRAWN` — trạng thái **trước ngày đi** (rút do ốm, phụ huynh đổi ý). Điểm danh **trong ngày đi** KHÔNG nằm ở đây — đã có `face_attendance_match_log`/attendance session theo checkpoint, tránh 2 nguồn sự thật |
| `note` | text null | ghi chú vận hành theo em (dị ứng, thuốc — bổ sung cho dữ liệu roster) |
| ~~`tour_name`, `tour_start_date`~~ | **bỏ** | denormalize của bảng pilot — đọc qua plan → booking (`displayName`, `planned_date`); giữ 2 nguồn tên là mời gọi lệch dữ liệu |

*Quy tắc sync (điểm dev Roster cần implement cùng):* roster import/re-import → **upsert** theo `roster_identity_hash`: em mới → thêm `REGISTERED` (group null, plan hiện cảnh báo "N em chưa xếp nhóm"); em biến mất khỏi file → `WITHDRAWN` (**không DELETE** — giữ audit + nhóm đã xếp); sau `roster_locked_at` → import bị từ chối, ops sửa tay từng dòng.

**3. `operation_groups` — đơn vị quản lý hiện trường**

| Cột | Kiểu | Lý do |
|---|---|---|
| `operation_plan_id` | UUID FK | |
| `name` | varchar | "Nhóm 1 — Lớp 4A" — thực tế chia đoàn theo lớp/xe |
| `vehicle_id` | UUID null → `operation_vehicles` | thực tế 1 nhóm ≈ 1 xe; FK thay vì gộp bảng vì nhóm có thể đổi xe (xe hỏng thay xe) mà không phá lịch sử nhóm |
| `tour_guide_profile_id` | UUID null | HDV phụ trách nhóm — "3 HDV" trong đề xuất thành 3 con người ở đây |
| `teacher_name`, `teacher_phone` | varchar null | GV phụ trách nhóm do **trường cử** — không phải user hệ thống (chưa chắc có tài khoản) → text; nâng lên FK `teacher_profiles` khi module teacher thật sự có |
| `tracker_device_id` | varchar null | "5 tracker" trong đề xuất → thiết bị cụ thể gắn theo nhóm |

*`media.group_id` (đã tồn tại) trỏ về đây — ảnh chụp theo nhóm.*

**4. `operation_vehicles` — xe thật của chuyến**

| Cột | Kiểu | Lý do |
|---|---|---|
| `operation_plan_id` | UUID FK | |
| `vehicle_type` | varchar | seed từ `booking_version_vehicles` (xem `ADR-BOOKING-multiple-vehicle-types-in-proposal.md`) — text phase này, FK `vehicle_types` (ERD có sẵn) khi catalog xe được làm |
| `seat_capacity` | int null | đối chiếu sĩ số nhóm ≤ số ghế — check an toàn cơ bản nhất của nghề |
| `plate_number`, `driver_name`, `driver_phone` | varchar null | **danh tính** — điền dần trong lúc PLANNING; trường/phụ huynh ngày đi cần biết "con lên xe biển gì, tài xế nào" |

**5. `operation_checkpoints` — lịch trình vận hành theo giờ**

| Cột | Kiểu | Lý do |
|---|---|---|
| `operation_plan_id` | UUID FK | |
| `sort_order` | int | thứ tự trong ngày |
| `activity_id` | UUID null | seed từ `booking_itinerary_items`; **nullable** vì checkpoint vận hành có điểm không phải hoạt động catalog: tập trung ở trường, ăn trưa, điểm dừng vệ sinh |
| `name` | varchar | tên hiển thị ("Tập trung cổng trường", "Tham quan Lăng Bác") |
| `planned_start`, `planned_end` | timestamptz | giờ VẬN HÀNH — seed từ `startDatetime` dự kiến của đề xuất rồi ops tinh chỉnh; tách khỏi itinerary vì bản đề xuất là **cam kết thương mại bất biến** (BR-112), không được sửa đè |

*`media.checkpoint_id` và `face_attendance_match_log.checkpoint_id` (đã tồn tại) trỏ về đây — điểm danh và ảnh gắn theo mốc lịch trình.*

**6. Các bảng GIỮ NGUYÊN (điểm trấn an quan trọng cho dev Roster/Media/Face):** `roster_import_batches`, `booking_roster_students`, `roster_audit_events`, `parent_child_links`, `tour_media`, `media_face_matches`, `face_profile/sample/model`, `face_attendance_match_log` — **không đổi schema**. Chỉ có 2 thay đổi ngữ nghĩa: (a) `tour_id`/`checkpoint_id`/`group_id` từ nay lấy giá trị từ `operation_plans`/`operation_checkpoints`/`operation_groups`; (b) roster service thêm gate `CONFIRMED` + hook sync sang `operation_plan_students`.

### Vòng đời dữ liệu end-to-end (kịch bản chuẩn)

```
1. Booking CONFIRMED ──► plan khung (PENDING_PLANNING, planned_date = desired_tour_date)
   + seed: checkpoints ◄─ itinerary items │ vehicles ◄─ version vehicles (số lượng/loại)
2. Trường nộp roster (gate CONFIRMED) ──► upsert operation_plan_students (REGISTERED, chưa nhóm)
3. Ops nhận plan (PLANNING): tạo nhóm, gán xe/HDV/GV/tracker, kéo học sinh vào nhóm,
   tinh chỉnh giờ checkpoint; trường re-import → cảnh báo out-of-sync
4. Chốt danh sách (roster_locked_at) + đủ phân công ──► READY
5. Ngày đi (IN_PROGRESS): điểm danh face theo checkpoint, upload media theo nhóm/checkpoint
   — tất cả gắn tour_id = plan.id
6. COMPLETED ──► phụ huynh xem ảnh con (media_face_matches × parent_child_links),
   AI tool trả lời từ operation_plan_students (join plan → booking)
```

### Vì sao KHÔNG chọn các phương án khác

- **Roster chuyển hẳn sang plan:** vỡ ngay ở re-import (danh sách là tài sản của trường theo *booking*, không theo kế hoạch nội bộ của ops) và ở quyền riêng tư (trường không được thấy phân công nội bộ) — đồng ý với dev Roster.
- **Không có lớp ánh xạ, gắn cột vận hành (nhóm/xe) thẳng vào `booking_roster_students`:** trộn dữ liệu trường-sở-hữu với dữ liệu ops-sở-hữu vào một bảng, re-import sẽ giẫm lên phân công; bảng PII mã hoá phải mở cho ops ghi thường xuyên — mở rộng bề mặt truy cập không cần thiết.
- **Tạo bảng `tours` riêng tách khỏi `operation_plans`:** thêm 1 join cho mọi truy vấn mà không mang thêm dữ liệu nào — plan đã 1-1 với chuyến đi thật.

## Quyết định đề xuất (chờ thảo luận nhóm)

1. **Roster thuộc Booking** — giữ như hiện tại (danh sách đăng ký gốc). ✅ đồng thuận với dev Roster.
2. **Gate import theo trạng thái:** chỉ khi `CONFIRMED`; re-import tự do đến `roster_locked_at`. ← mới (BR-ROSTER-GATE)
3. **Operation plan khung tạo tại CONFIRMED** — đã có; nâng cấp theo thiết kế target §trên. ✅
4. **Một lớp ánh xạ duy nhất `operation_plan_students`** — hợp nhất/thay `student_tour_assignments`; dữ liệu vận hành (nhóm/xe/HDV/checkpoint) chỉ nằm phía plan. ← cần dev Roster + Ops gật
5. **`tour_id ≡ operation_plans.id`** cho media/face/attendance/AI-tool. ← cần cả 3 team gật
6. **Seed thương mại → vận hành** (itinerary→checkpoints, version vehicles→vehicles) thay vì nhập lại tay. ← mới

## Phân công triển khai đề xuất (khi Accepted)

| Phase | Team | Việc |
|---|---|---|
| 1 | Roster | Gate `CONFIRMED` trong import; hook upsert `operation_plan_students` (đổi tên/migrate từ `student_tour_assignments`); AI tool đổi query |
| 1 | Booking/Ops | Nâng `operation_plans` (status/planned_date/roster_locked_at/lead) + seed checkpoints/vehicles trong `createForConfirmedBooking` |
| 2 | Ops | Màn PLANNING: nhóm/xe/HDV/kéo học sinh vào nhóm; READY checklist |
| 3 | Media/Face | Chốt nguồn `tour_id`/`checkpoint_id`/`group_id` theo plan |

## Câu hỏi mở cho buổi thảo luận

1. Mốc chốt danh sách: X ngày trước khởi hành là bao nhiêu (đưa vào điều khoản template hợp đồng)? Ops override sau chốt cần lý do bắt buộc không?
2. Có trường nào cần nộp roster ở `ACCEPTED` (đồng ý miệng, chưa ký) không — cho phép ngoại lệ hay tuyệt đối CONFIRMED?
3. `student_tour_assignments`: nâng cấp tại chỗ (rename + thêm cột) hay tạo bảng mới + bỏ pilot? (dữ liệu hiện tại chỉ là seed)
4. Auto-copy toàn bộ roster vào plan khi import (mặc định mọi em đều đi — đề xuất của ADR này) hay ops chọn tay từng em?
5. `teacher_name/phone` dạng text trên group đã đủ cho phase này, hay cần `teacher_profiles` ngay (module teacher đang trống)?
