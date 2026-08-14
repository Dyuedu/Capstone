# ADR-07 — Hợp nhất Staff Profile: từ 6 bảng theo-role sang 1 bảng `staff_profiles` chung

**Status:** `Proposed`
**Date:** 2026-07-02
**Deciders:** GiapPQ (chờ review), Claude (AI-assisted)
**Context tags:** #identity #staff-profile #refactor #erd-conflict #booking
**US References:** *(không có US riêng — phát sinh từ việc đối chiếu ERD khi trả lời câu hỏi về `bookings.sale_staff_id`)* ⭐ *CASE 2.0*
**BR References:** `BR-02`, `BR-49` (Booking dùng sales/tour-manager profile) ⭐ *CASE 2.0*

---

## Context — Bối cảnh

Khi đối chiếu `02-Requirement/erd_v0.drawio.html` với entity thật trong `identity` feature (nhân dịp trả lời câu hỏi "booking có gán sale theo quy tắc nào" và "staff_profile có khớp ERD không"), phát hiện **dự án có 2 file ERD mâu thuẫn nhau** về cách model hồ sơ nhân viên nội bộ:

1. **`02-Requirement/erd_v0.drawio.html`** — vẽ **1 bảng `staff_profiles` chung** cho mọi nhân viên nội bộ: `id, account_id, staff_code, status, created_at, updated_at`. Bảng này được tham chiếu bởi `bookings.sale_staff_id` (quan hệ 0..1, optional — đúng ERzeroToOne), `operation_plan.operator_id` (bắt buộc), và các cột audit generic `created_by_staff_profile_id`/`updated_by_staff_profile_id` ở nơi khác trong ERD.
2. **`03-Design/ventourkids_erd.drawio.html`** — vẽ **6 bảng riêng theo role**: `sales_staff_profiles`, `tour_manager_profiles`, `admin_profiles`, `teacher_profiles`, `tour_guide_profiles`, `tour_operator_staff_profiles`.

**ADR-01 §3** (Accepted, 2026-06-30 — trước cả 2 file ERD trên được đối chiếu chéo) đã tường minh so sánh "Phương án A: 1 bảng `users` chung" vs "Phương án B: tách bảng theo role" và **chọn Phương án B**, dựa trên `ventourkids_erd.drawio.html`. Code hiện tại (`com.ventourkids.features.identity.entity.{AdminProfile,TeacherProfile,TourGuideProfile,TourOperatorStaffProfile,SalesStaffProfile,TourManagerProfile}`) khớp đúng ADR-01 — 6 entity riêng biệt, mỗi bảng chỉ có `id + account_id (OneToOne, unique) + created_at + updated_at`, **không có `staff_code`/`status`**. Các entity này đã tồn tại từ commit `234b6da` (trước khi Booking bắt đầu), Booking chỉ thêm `SalesStaffProfileRepository`/`TourManagerProfileRepository` để dùng chúng, không tạo mới.

Nói cách khác: code đã theo đúng 1 trong 2 nguồn ERD của dự án (`ventourkids_erd.drawio.html` + ADR-01), nhưng lệch với nguồn còn lại (`erd_v0.drawio.html`) — vốn là file được ADR-02/03/04 (Booking) khai là "nguồn tham khảo ưu tiên cao nhất" cho các quyết định khác. ADR này đề xuất hướng xử lý mâu thuẫn đó, **không tự ý implement** — chờ review.

### Khảo sát tác động (đã thực hiện, không phải suy đoán)

| Entity | Trạng thái dùng | Repository | Nơi tham chiếu | Field riêng ngoài id/account_id/timestamps |
|---|---|---|---|---|
| `AdminProfile` | **Chưa dùng** — scaffold thuần | Không có | Không có | Không |
| `TeacherProfile` | **Chưa dùng** — scaffold thuần | Không có | Không có | Không |
| `TourGuideProfile` | **Chưa dùng** — scaffold thuần | Không có | Không có | Không |
| `TourOperatorStaffProfile` | **Chưa dùng** — scaffold thuần | Không có | Không có | Không |
| `SalesStaffProfile` | **Đang dùng** (Booking) | `SalesStaffProfileRepository.findByAccount_Id` | `BookingActorResolver`, `BookingServiceImpl`, `ContractServiceImpl`, `BookingRepository.findBySalesStaffProfileIdOrUnclaimed` (chỉ dùng UUID, không JPA relation) | Không |
| `TourManagerProfile` | **Đang dùng** (Booking) | `TourManagerProfileRepository.findByAccount_Id` | `BookingActorResolver`, `BookingServiceImpl`, `ContractServiceImpl` (`reviewedByTourManagerProfileId`, cũng chỉ UUID) | Không |

Cả 6 bảng đều **không có field riêng theo role** — hình dạng schema thực tế giống hệt `staff_profiles` của `erd_v0.drawio.html` (trừ 2 cột `staff_code`/`status` chưa tồn tại ở đâu cả). Quan trọng nhất: `Booking.salesStaffProfileId` và `Contract.reviewedByTourManagerProfileId` là **cột UUID thô, không có JPA `@ManyToOne`** (theo quyết định bounded-context của ADR-01/ADR-02) — nghĩa là việc đổi tên/hợp nhất bảng nguồn **không đòi hỏi sửa entity/migration của Booking hay Contract**, miễn là giữ nguyên giá trị UUID khi merge dữ liệu.

## Options Considered — Các lựa chọn đã xem xét

| Option | Mô tả | Pros | Cons |
|---|---|---|---|
| A | Giữ nguyên hiện trạng (6 bảng riêng, theo ADR-01) | 0 công sức, không rủi ro regression | Tiếp tục lệch `erd_v0.drawio.html`; mỗi role mới (Tour Operator, Tour Guide...) khi có tính năng thật sẽ phải tự tạo thêm 1 bảng nữa, lặp lại vấn đề |
| B | Hợp nhất **toàn bộ 6 bảng** thành 1 `staff_profiles` (id, account_id, staff_code, status, created_at, updated_at) — khớp `erd_v0.drawio.html` | Khớp ERD; dọn 4 bảng scaffold chết ngay lúc rẻ nhất (0 dependent); 2 bảng đang dùng chỉ cần đổi 1 repository + `BookingActorResolver`, không đổi Booking/Contract | Cần định nghĩa thêm `staff_code` (quy tắc sinh?) và `status` (giá trị enum nào?) — 2 field này chưa có nguồn nào xác nhận |
| C | Hợp nhất **một phần**: chỉ gộp 2 bảng đang dùng thật (`sales_staff_profiles`, `tour_manager_profiles`), giữ nguyên 4 bảng scaffold chưa dùng | Phạm vi nhỏ hơn, ít việc hơn ngay bây giờ | Không giải quyết dứt điểm mâu thuẫn ERD; 4 bảng scaffold sẽ phải merge lại lần nữa (tốn công gấp đôi) ngay khi Admin/Teacher/TourGuide/TourOperatorStaff có tính năng thật dùng tới chúng |

## Decision — Quyết định

**Đề xuất chọn Option B** — hợp nhất toàn bộ 6 bảng thành 1 `staff_profiles`, khớp `erd_v0.drawio.html`. Đây là **Proposed**, chưa Accepted — cần review trước khi implement (không đổi code trong lần viết ADR này).

## Rationale — Lý do

4/6 bảng (`admin_profiles`, `teacher_profiles`, `tour_guide_profiles`, `tour_operator_staff_profiles`) là scaffold thuần, **0 dependent trong code** — đây là thời điểm rẻ nhất để hợp nhất; càng để lâu, càng nhiều tính năng xây trên chúng thì chi phí migration sau này càng cao. 2 bảng đang dùng thật (`sales_staff_profiles`, `tour_manager_profiles`) không có field riêng theo role nào, nên việc merge dữ liệu chỉ là `UNION ALL` thuần, không cần transform/reconcile cột. Quan trọng nhất, nhờ quyết định bounded-context sẵn có (ADR-01/02: Booking dùng UUID thô, không JPA relation tới Identity), việc đổi bảng nguồn **không chạm tới** `Booking`/`Contract` entity hay 41 test đã GREEN của Booking — chỉ cần đổi tầng resolve profile (`BookingActorResolver` + 1 repository hợp nhất). Đây là mức rủi ro thấp hiếm có cho một refactor xuyên bảng.

Việc **không** thêm cột discriminator/role_type vào `staff_profiles` là có chủ đích: role của account đã được xác định qua `account_roles` (1 role/account, theo quy ước JWT hiện có — xem `KTBMS-BOOKING-EDS-001_Backend.md` §11.1), và bản thân `erd_v0.drawio.html` cũng không vẽ cột đó — thêm vào sẽ là suy diễn không có căn cứ, vi phạm nguyên tắc "không tự thêm field không nguồn" mà dự án đã áp dụng nhất quán (xem ADR-06 §Rationale, cùng nguyên tắc).

## Consequences — Hệ quả

**Positive:**
- Đồng bộ đúng `erd_v0.drawio.html` — xoá bỏ 1 trong 2 mâu thuẫn ERD lớn nhất phát hiện được trong dự án tới nay.
- Dọn 4 bảng scaffold chết đúng lúc chi phí thấp nhất (trước khi có tính năng thật dùng tới).
- Không cần đổi entity/migration/test của Booking — chỉ đổi tầng resolve profile trong `identity`.
- Chuẩn bị sẵn 1 pattern dùng chung (`StaffProfileRepository.findByAccount_Id`) cho mọi role nội bộ tương lai, thay vì tạo thêm 1 bảng mỗi lần có role mới.

**Negative (trade-offs accepted):**
- Cần định nghĩa **quy tắc sinh `staff_code`** (format, tự động hay nhập tay?) và **giá trị enum của `status`** (`ACTIVE`/`INACTIVE`? có `SUSPENDED` như `DestinationStatus` ở ADR-06 không?) — **không có nguồn nào** (ERD, business_rule.md, ui_prototype) xác nhận 2 điều này. Đây là gap cần Product/BA xác nhận trước khi Accepted, tương tự cách ADR-06 xử lý gap `capacity`/`safetyRules` của Destination.
- Cần chạy lại 41 test Booking sau khi đổi `BookingActorResolver` (rủi ro thấp nhưng bắt buộc phải verify GREEN lại, không giả định).
- ADR-01 §3 (Accepted) cần 1 dòng amendment ghi nhận ADR này thay thế phần "staff profile theo role" — **không ảnh hưởng** `school_representative_profiles`/`parent_profiles` (vẫn tách riêng, khớp cả 2 nguồn ERD).

**Risks:**
- Nếu một role sau này cần field rất riêng (vd Tour Guide cần `certification_number`, Tour Operator Staff cần `vehicle_license_class`), bảng chung sẽ cần thêm cột nullable-với-role-khác — chấp nhận được ở quy mô hiện tại (chưa role nào có field riêng thật), cần theo dõi nếu phát sinh.
- ADR-05/ADR-06 (Catalog Management, cùng ngày 2026-07-02, khác người/phiên làm việc) cho thấy có ít nhất 1 luồng phát triển song song khác trong dự án. Nếu nhóm đó (hoặc nhóm khác) đang có kế hoạch dùng `SalesStaffProfile`/`TourManagerProfile`/4 bảng scaffold còn lại, cần đồng bộ với họ trước khi Accept ADR này — chưa xác nhận được trong phạm vi khảo sát này.

**Compliance Impact:** ⭐ *CASE 2.0*
- N/A — hồ sơ nhân viên nội bộ không thuộc phạm vi GDPR/PDPA nhạy cảm (khác dữ liệu học sinh, xem phân loại tương tự ở Booking EDS-000 §1).

**Decisions unlocked (khi Accepted):**
- Cần 1 vòng xác nhận riêng (Product/BA) cho `staff_code` generation rule + `status` enum values trước khi entity `StaffProfile` được viết chính thức.
- Migration reference SQL mới (`V19__consolidate_staff_profiles.sql` hoặc số tiếp theo chưa dùng — cần kiểm tra lại số V hiện tại trước khi implement) — merge dữ liệu 6 bảng cũ (`UNION ALL`, giữ nguyên `id`), sau đó drop 6 bảng cũ. Thuần tài liệu tham chiếu, không auto-apply (dự án không có công cụ migration tự động, `ddl-auto:update`).

---

## §AI Prompt Constraint ⭐ CASE 2.0 — BẮT BUỘC (chỉ áp dụng SAU KHI ADR này Accepted)

```
Theo ADR-07 (khi được Accept):
1. Entity mới `StaffProfile` (table staff_profiles) PHẢI có đúng field: id, account (OneToOne, unique), staffCode, status, createdAt, updatedAt — KHÔNG thêm cột discriminator/role_type (role đã xác định qua account_roles).
2. PHẢI xoá 6 entity cũ (AdminProfile, TeacherProfile, TourGuideProfile, TourOperatorStaffProfile, SalesStaffProfile, TourManagerProfile) và các repository tương ứng (SalesStaffProfileRepository, TourManagerProfileRepository) — thay bằng 1 StaffProfileRepository.findByAccount_Id(UUID) dùng chung.
3. KHÔNG được sửa Booking.salesStaffProfileId, Contract.reviewedByTourManagerProfileId, hay bất kỳ entity/migration nào của feature booking — chỉ sửa tầng resolve profile (BookingActorResolver) để dùng StaffProfileRepository thay vì SalesStaffProfileRepository/TourManagerProfileRepository.
4. Khi merge dữ liệu (migration reference SQL), PHẢI giữ nguyên giá trị `id` (UUID) của 6 bảng cũ khi insert vào staff_profiles — nếu đổi id, mọi FK thô trong Booking/Contract sẽ trỏ sai.
5. TRƯỚC KHI implement, PHẢI có xác nhận Product/BA về quy tắc sinh staff_code và giá trị enum status — KHÔNG tự suy diễn (xem gap đã ghi ở §Consequences Negative).
6. SAU KHI đổi BookingActorResolver, PHẢI chạy lại toàn bộ test booking (`./mvnw -q -o test -Dtest="com.ventourkids.features.booking.**"`) và xác nhận vẫn GREEN trước khi coi là hoàn tất.
7. `school_representative_profiles` và `parent_profiles` KHÔNG nằm trong phạm vi ADR này — giữ nguyên tách biệt.
```

---
*Template version 2.0 — PrivacyOps Architecture Team — Tích hợp CASE 2.0*
*Section đánh dấu ⭐ là bổ sung mới từ CASE 2.0 methodology.*
