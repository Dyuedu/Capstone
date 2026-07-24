# ADR-ALT-01 — Kênh Booking OFFLINE: trường không dùng hệ thống, Sales quản lý toàn bộ

**Status:** `Proposed`
**Date:** 2026-07-09
**Deciders:** GiapPQ (chờ review), Claude (AI-assisted)
**Context tags:** #booking #offline-channel #identity #school-representative #sales-managed
**US References:** *(chưa có US chính thức — phát sinh từ yêu cầu stakeholder 2026-07-09: "trường hợp nhà trường không sử dụng hệ thống mà tất cả đều do sale quản lý, nhà trường chỉ liên hệ qua sale")*
**BR References:** `BR-02` (ai được tạo booking), `BR-49` (ownership scoping) — sẽ cần bổ sung BR mới cho kênh offline (xem §Consequences)

> **Ghi chú đặt tên:** bộ ADR cho luồng booking alternative dùng tiền tố **`ADR-ALT-xx`** thay vì tiếp series `ADR-0x` — (a) tránh lặp lại sự cố va chạm số hiệu đã xảy ra giữa ADR-07/ADR-08 (2 phiên làm việc song song), (b) nhận biết ngay nhóm quyết định thuộc luồng alternative. Tài liệu implement tương ứng đặt tại `04-Implement/booking-alternative/` (tách khỏi `04-Implement/booking/` theo yêu cầu stakeholder).

---

## Context — Bối cảnh

Luồng booking hiện tại (ADR-02/03/04, đã implement trên nhánh `feature/booking`) giả định School Representative là **actor trong hệ thống**: trường tự tạo booking request, tự bấm chấp nhận/từ chối đề xuất. Thực tế kinh doanh có nhóm trường **không dùng hệ thống** — mọi trao đổi qua điện thoại/Zalo/email với Sales Staff, và hệ thống chỉ đóng vai trò công cụ quản lý quy trình nội bộ cho sale.

**Hai điểm chặn đã xác minh trong code hiện tại:**

1. `Booking.schoolRepresentativeProfileId` là `NOT NULL` và trỏ tới `SchoolRepresentativeProfile` — bảng này có `account_id NOT NULL UNIQUE` (`@OneToOne(optional = false)`). Sale muốn tạo booking hộ trường vẫn bắt buộc trường phải có tài khoản → không tạo được booking cho trường offline.
2. Chấp nhận/từ chối đề xuất bị khoá cứng vào vai `SCHOOL_REPRESENTATIVE` (cả `@PreAuthorize` trong `BookingVersionController` lẫn `allowedRoles` của `BookingStateMachineImpl` cho event `PROPOSAL_ACCEPTED`/`PROPOSAL_REJECTED`) → không actor nội bộ nào ghi nhận được quyết định trường đưa ra ngoài hệ thống. *(Việc xử lý điểm chặn 2 tách sang `ADR-ALT-02`.)*

**Khảo sát entity liên quan (đã xác minh trực tiếp, 2026-07-09):**

- `SchoolRepresentativeProfile` **đã có sẵn đầy đủ trường dữ liệu người liên hệ**: `fullName (NOT NULL)`, `positionTitle (NOT NULL)`, `department`, `contactEmail`, `contactPhone`, `participationReason` + FK `school_id NOT NULL`. Nghĩa là profile hiện tại đã là một "contact record" hoàn chỉnh — dữ liệu định danh người liên hệ **không** nằm trên `Account` như phỏng đoán ban đầu. Điều duy nhất buộc phải có tài khoản là ràng buộc `account_id NOT NULL`.
- `School` đã có `status` (`SchoolStatus`, mặc định `PENDING_VERIFICATION`) và cơ chế chống trùng `SchoolDedupeKey` — tái dùng được cho trường do sale tạo.
- Booking tham chiếu profile bằng **UUID thô** (bounded-context, ADR-01/02) — đổi ràng buộc bảng profile không đòi sửa entity Booking.

## Options Considered — Các lựa chọn đã xem xét

| Option | Mô tả | Pros | Cons |
|---|---|---|---|
| A | Bảng mới `school_contacts` (CRM-style, tách khỏi Identity); `Booking` thêm nhánh tham chiếu thứ 2 | Bounded context Identity giữ nguyên tuyệt đối | `Booking.schoolRepresentativeProfileId` phải nullable + thêm FK mới → **mọi** ownership check, `computeDisplayName`, query… phải phân nhánh 2 kiểu tham chiếu; onboarding sau này phải migrate dữ liệu contacts → profile |
| B | **Nới `school_representative_profiles.account_id` thành nullable** — profile không tài khoản = người liên hệ của trường offline. `Booking` giữ nguyên NOT NULL, không nhánh mới | Code Booking hiện tại **không đổi dòng nào** (ownership, display name, FK); profile đã sẵn là contact record (fullName/phone/email có sẵn); onboarding = gắn `account_id` vào row có sẵn, không migrate; Postgres cho phép nhiều NULL trong unique index | Bảng thuộc bounded context Identity — booking team ghi row vào cần auth-dev sign-off; mọi consumer của bảng profile phải chịu được `account IS NULL` |
| C | Tạo "shadow account" (tài khoản không đăng nhập được) cho trường offline | Không sửa schema | Tài khoản giả là bề mặt tấn công + rác dữ liệu định danh; luồng reset password/notification xử lý ngoại lệ khắp nơi — bị loại |

## Decision — Quyết định

Chọn **Option B**, kèm 4 điều kiện ràng buộc:

1. **`Booking.channel`** (`ONLINE` / `OFFLINE`, NOT NULL, default `ONLINE`) thêm vào `bookings` — là guard cho mọi khác biệt hành vi (ai được ghi nhận quyết định, route duyệt hợp đồng — xem ADR-ALT-02), không suy diễn từ "profile có account hay không" (vì sau khi trường onboard, booking offline cũ vẫn phải giữ nguyên lịch sử hành vi offline).
2. **Booking OFFLINE do sale tạo và gán thẳng cho sale đó** — không đi qua round-robin (round-robin chỉ áp dụng cho booking kênh ONLINE do trường tự tạo, theo hành vi đã implement trong `BookingServiceImpl.create`).
3. **Quy ước đọc dữ liệu profile:** profile "managed" = `account_id IS NULL` (suy diễn, không thêm cờ). Khi có account → tên/email hiển thị ưu tiên nguồn account (nếu account có), fallback về cột profile. Thêm cột audit `created_by_account_id` (nullable) để biết sale nào tạo profile managed.
4. **Điều kiện tiên quyết tổ chức:** thay đổi này đụng bảng thuộc bounded context Identity & Access — **phải được dev phụ trách auth/identity sign-off trước khi implement** (liên quan trực tiếp tới lỗ hổng provisioning profile đã note riêng cho auth dev, và luồng đăng ký trường hiện tại tự tạo profile mới khi admin duyệt — luồng claim ở Phase 3 sẽ phải sửa thành "tìm profile managed có sẵn và gắn account", xem EDS-000 §Roadmap).

## Rationale — Lý do

- Bằng chứng thực tế từ khảo sát entity đảo ngược nhược điểm lớn nhất của Option B trong phân tích ban đầu: profile **không phải** cái vỏ rỗng cần thêm cột contact — nó đã mang đủ `fullName/positionTitle/contactEmail/contactPhone` từ luồng đăng ký trường. Thay đổi thực tế chỉ còn: nới 1 ràng buộc NOT NULL + 1 cột audit + 1 cột `channel` trên bookings.
- Option A trả giá bằng phân nhánh vĩnh viễn trong toàn bộ code Booking cho một sự "sạch context" mang tính hình thức — trong khi row profile managed vẫn mô tả đúng ngữ nghĩa "người đại diện trường", chỉ là chưa có tài khoản.
- Đường onboarding (trường bắt đầu dùng hệ thống) của Option B là ngắn nhất có thể: gắn `account_id` vào profile có sẵn → toàn bộ booking lịch sử tự nhiên thuộc về tài khoản mới, không migrate, không merge FK.

## Consequences — Hệ quả

**Phải làm (Phase 1 — chi tiết tại `KTBMS-BOOKING-ALT-EDS-001`):**
- Schema: `school_representative_profiles.account_id` → nullable (+ `created_by_account_id`); `bookings.channel`. Migration reference V20 (ddl-auto không tự nới NOT NULL — cần chạy SQL tay trên dev DB, đúng quy trình hiện hành).
- Endpoint tạo trường + người liên hệ managed (đặt trong Identity feature, chờ auth-dev sign-off về vị trí); endpoint tạo booking OFFLINE của sale.
- Rà consumer của bảng profile (user management, notification) thêm guard `account IS NOT NULL` — việc này thuộc auth dev, booking team liệt kê điểm chạm trong EDS-001 §9.

**BR mới đề xuất (bổ sung vào `business_rule.md` khi ADR được Accept):**
- `BR-ALT-01`: Booking kênh OFFLINE bắt buộc gắn 1 trường + 1 người liên hệ (profile managed hoặc profile thường); sale tạo là sale sở hữu.
- `BR-ALT-02`: Profile managed (account IS NULL) không xuất hiện trong danh sách người dùng đăng nhập được; không gửi notification đăng nhập.
- `BR-ALT-03`: Một trường có thể đồng thời có booking ONLINE và OFFLINE — `channel` là thuộc tính của booking, không phải của trường.

**Rủi ro tồn dư:** trùng lặp trường do sale nhập tay (giảm thiểu bằng `SchoolDedupeKey` + màn chọn-trước-tạo-sau); chất lượng dữ liệu liên hệ tự khai (chấp nhận ở Phase 1, cân nhắc OTP xác minh SĐT ở Phase 2+).

**Liên quan:** `ADR-ALT-02` (ghi nhận quyết định của trường + duyệt hợp đồng), `ADR-ALT-03` (template hợp đồng), `ADR-07` (hợp nhất staff profile — KHÔNG ảnh hưởng: `school_representative_profiles` không thuộc 6 bảng staff trong phạm vi ADR-07).

**Confidence:** Cao cho mô hình dữ liệu (khảo sát code trực tiếp); Trung bình cho quy trình nghiệp vụ (chờ stakeholder xác nhận các câu hỏi mở tại EDS-000 §8).
