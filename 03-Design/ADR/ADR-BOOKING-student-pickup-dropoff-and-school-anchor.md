# ADR-BOOKING — Student pickup/dropoff as activities + school anchor destination

**Status:** `Implemented — 2026-07-13`
**Date:** 2026-07-13
**Deciders:** GiapPQ (chốt hướng), Claude (AI-assisted)
**Context tags:** #booking #itinerary #destination #activity #attendance #tracking #school

---

## Tóm tắt vấn đề

Mỗi chuyến luôn có 2 mốc cố định: **đón HS tại trường** (đầu) và **trả HS tại trường** (cuối). Cần mô hình hoá sao cho:
- **Điểm danh** gắn được vào 2 mốc này (định hướng: mỗi đợt điểm danh quan hệ với một `activity`) → đón/trả phải là **activity thật**.
- Activity bắt buộc có **destination** (FK cứng) → cần một "địa điểm" cho đón/trả = chính trường.
- Lưu được **toạ độ (lat/long) của trường** cho **tracking** sau này.

## Quyết định (đã chốt)

**Gộp về Destination** (KHÔNG để toạ độ trên School + query 2 nguồn):

1. **Destination-neo cho mỗi trường.** Thêm `school_id` (nullable FK) vào `destinations`. Một trường có đúng một destination-neo (`school_id = trường`), giữ `latitude`/`longitude` (cột đã có sẵn trên Destination). Đây là nguồn toạ độ DUY NHẤT cho đón/trả → tracking + điểm danh đọc một nguồn (`destinations`/`activity_templates`), không tách 2 chỗ.
   - **Lý do bác phương án "toạ độ trên School":** activity đón/trả VẪN cần một destination cho trường, nên để toạ độ trên School sẽ thành trùng lặp (vừa School.coords vừa vẫn phải có destination). Gộp về Destination loại bỏ trùng lặp.

2. **Hai activity hệ thống "Đón/Trả" trỏ vào destination-neo.** Khi tạo trường → tự tạo destination-neo + 2 activity "Đón học sinh tại [trường]" / "Trả học sinh tại [trường]".

3. **Cờ loại riêng để không rác danh mục đối tác.** Destination có `school_id != null` là điểm-neo, KHÔNG hiện trong ô "chọn điểm đến/hoạt động có sẵn" (partner venues). Loại trừ ở `ActivityService.findAll` / `DestinationService.findAll` (lọc `destination.school_id IS NULL`, hoặc thêm cột `kind` để rõ nghĩa).

4. **Tự chèn + khoá trong đề xuất.** Mọi đề xuất của trường tự có đón (đầu) + trả (cuối); sale chỉ sửa GIỜ, không xoá/đổi vị trí. Đảm bảo chuyến nào cũng đủ 2 mốc cho điểm danh/tracking. (Cơ chế: `booking_itinerary_items` có thêm 2 dòng trỏ activity đón/trả; FE hiển thị 2 dòng khoá, chỉ input giờ.)

## Phạm vi implement (đợt riêng)

- **Schema:** `destinations.school_id` (FK nullable) + index; (cân nhắc `destinations.kind` hoặc suy từ `school_id`). SQL tay (ddl-auto:none) + **backfill**: mọi trường hiện có phải có destination-neo + 2 activity — làm bằng `ApplicationRunner` idempotent (không backfill activity bằng SQL thuần vì cần sinh UUID).
- **Tạo trường:** hook vào MỌI đường tạo School (managed qua `ManagedSchoolService`, và luồng đăng ký trường) để sinh destination-neo + 2 activity. Cân nhắc thêm input lat/long ở form tạo trường managed (`CreateManagedSchoolRequest`) — hoặc để trống, điền sau qua sửa destination.
- **Loại trừ picker:** `ActivityService.findAll` + `DestinationService.findAll` bỏ các bản ghi neo.
- **Đề xuất:** `createProposal` đảm bảo 2 activity neo có mặt (đón đầu/trả cuối) kể cả khi FE không gửi; FE `CreateProposalPage` render 2 dòng khoá (chỉ giờ), loại chúng khỏi danh sách có thể xoá/kéo.
- **Hợp đồng/hiển thị:** `itinerarySummary` + `danh_sach_hoat_dong` gồm đón/trả; `computeDisplayName` đã dedupe tên trường (đón/trả trỏ destination-neo trùng tên trường sẽ tự bị loại — đã làm 2026-07-13).
- **Test:** auto-create khi tạo trường; loại trừ picker; auto-inject đón/trả vào đề xuất; ordering đầu/cuối.

## Liên quan / phụ thuộc tương lai

- **Điểm danh:** đợt điểm danh trỏ `activity_id` → đón/trả (là activity) tham gia tự nhiên.
- **Tracking:** đọc `latitude`/`longitude` từ destination (gồm destination-neo của trường) — một nguồn.
- Thay thế hướng "2 cột giờ trên booking_version" (phương án A cũ) — đã bị thay bằng thiết kế activity này theo yêu cầu tích hợp điểm danh.

## Đã implement (2026-07-13)

- `destinations.school_id` (raw UUID) + `activity_templates.kind` (NORMAL/PICKUP/DROPOFF). SQL tay `database/sql-reference/V35__school_anchor_destination_and_activity_kind.sql`.
- `SchoolAnchorService` (`management.schoolanchor`): `ensureAnchor(schoolId, name, address)` idempotent tạo destination-neo + 2 activity đón/trả; `findAnchor(schoolId)` chỉ đọc.
- Tạo neo: `ManagedSchoolService.create` gọi ensureAnchor; `SchoolAnchorBackfillRunner` (ApplicationRunner) backfill mọi trường lúc khởi động; `createProposal` lazy-ensure (bao mọi đường tạo trường khác).
- Loại trừ picker: `ActivityService.findAll` bỏ kind != NORMAL; `DestinationService.findAll` bỏ school_id != null.
- Đề xuất: `createProposal` tự chèn đón (đầu) + trả (cuối) nếu thiếu; `BookingResponse` trả `pickup/dropoffActivityId/Name`; FE `CreateProposalPage` render 2 dòng khoá (chỉ sửa giờ), loại khỏi picker + không xoá được.
- Tên nhận diện booking: destination-neo mang tên trường → `computeDisplayName` dedupe đã loại (không lặp).
- Test: `createProposal_shouldInjectPickupAndDropoffActivities` (BE 88 test GREEN).

**Chạy tay:** V35 + RESTART BE (runner tạo neo cho trường hiện có). Toạ độ trường điền sau qua sửa destination-neo (module tracking).

## Lưu ý cho Tour Package (đọc khi thiết kế map activity ↔ package)

Vấn đề để dev Tour Package cân nhắc — vì đón/trả giờ là activity **per-trường**:

- Trong `erd_v1`, package map activity qua bảng trung gian **`tour_package_itinerary_item(tour_package_id, activity_id)`**. Nhưng package là **template TÁI DÙNG cho nhiều trường** → **không thể** nhét activity đón/trả của MỘT trường cụ thể (những activity đó `kind = PICKUP/DROPOFF`, gắn destination-neo của đúng trường đó, và đã bị ẩn khỏi picker). Package vẫn cần **mô tả chỗ đón/chỗ trả** để thể hiện giờ xuất phát / giờ về trong template.
- Cần một **activity "chung chung" để trám chỗ** cho slot đón/trả trong package. Hai hướng (dev package chọn, nên chốt cùng Booking):
  - **(A) Activity đón/trả GENERIC** (school-less: `kind = PICKUP/DROPOFF` nhưng KHÔNG gắn trường/destination-neo cụ thể) — package tham chiếu activity generic này; khi **map package → booking** cho trường X thì THAY generic bằng activity đón/trả của trường X.
  - **(B) `tour_package_itinerary_item` thêm "slot kind"** (NORMAL/PICKUP/DROPOFF); slot đón/trả **không trỏ activity cụ thể**, khi map sang booking mới resolve ra activity neo của trường.
- **Khoá map nên là `activity.kind`**: package nói "đây là chỗ đón / chỗ trả", còn Booking đã có sẵn cách lấy đúng activity đón/trả của trường (`SchoolAnchorService.ensureAnchor/findAnchor`, khớp theo `kind`). Nhờ vậy khi làm luồng **"tạo booking từ package"** sau này, mapping generic → per-trường là một phép thay theo `kind` + `school_id`, không phải dò tên.
- Ràng buộc đi kèm: **package KHÔNG được nhét activity đón/trả cứng của một trường**; và nếu đi hướng (A), cần thống nhất bộ activity generic PICKUP/DROPOFF là dữ liệu chuẩn dùng chung (ai seed, ai quản).
