# ADR-06 — Destination Partner: Data Model & Lifecycle

**Status:** `Proposed`
**Date:** 2026-07-02
**Deciders:** GiapPQ (chờ review), Claude (AI-assisted)
**Context tags:** #destination #catalog #data-model #lifecycle #erd-conflict
**US References:** `UC-TM-02` (Manage Destination Partner) ⭐ *CASE 2.0*
**BR References:** *(không có BR trực tiếp trong `business_rule.md` — xem §Context "Sửa lỗi trích dẫn BR" bên dưới)* ⭐ *CASE 2.0*

---

## Context — Bối cảnh

Module `com.ventourkids.management.destination` hiện là scaffold rỗng (chỉ có thư mục `controller/dto/entity/event/mapper/repository/service`, chưa có file nào). Cần chốt entity `Destination` và vòng đời trạng thái trước khi implement, dựa trên 3 nguồn theo đúng thứ tự ưu tiên đã thống nhất:

1. **ERD (`02-Requirement/erd_v0.drawio.html`, box `destinations`)** — cột thực tế: `id, destination_name, contact_full_name, phone, email, address, last_updated_price, latitude, longtitude` (ERD viết sai chính tả `longtitude`), `created_at, updated_at`. **Không có cột `status`, `capacity`, hay `safety_rules` nào trong ERD.**
2. **UI prototype (`03-Design/ui_prototype/src/routes/tour-manager/pages/DestinationPartnerList.tsx` + `DestinationPartnerDetail.tsx`)** — form thực tế có: tên, địa điểm (location/address), người liên hệ, email, và **trạng thái 2 giá trị `ACTIVE`/`INACTIVE`** (dropdown `<option>ACTIVE</option><option>INACTIVE</option>`). Không có trường capacity hay safety rules.
3. **SRS (`Report3_Software_Requirement_Specification.docx.md`)** — mô tả bằng văn xuôi trong UC-TM-02 "Tour Manager quản lý destination partners, destination activities, venue rules and capacity" — đây là mô tả nghiệp vụ chung trong SRS, **không map được tới cột schema cụ thể nào** trong ERD hay prototype.

**Mâu thuẫn đã phát hiện và cách xử lý:** một báo cáo research trước đó (không xác minh được nguồn file cụ thể trong repo) đưa ra một "class diagram MF05" với `capacity: Integer`, `safetyRules: String`, và `status: PartnerStatus` **3 giá trị** (ACTIVE/INACTIVE/SUSPENDED), đồng thời trích dẫn nhầm "BR-51"/"BR-52" (`business_rule.md`) làm căn cứ. Khi tự đối chiếu trực tiếp `02-Requirement/business_rule.md`, phát hiện **BR-51 thật sự nói về khả năng xem vị trí tracker** (không liên quan destination) và **BR-52 thật sự nói về validate payload GPS/LBS telemetry** — cả 2 đều KHÔNG liên quan tới destination/soft-delete. Đây là lỗi trích dẫn (rất có thể nhầm giữa số thứ tự BR trong văn bản SRS thô và số hiệu chính thức trong `business_rule.md`), không phải mâu thuẫn ERD thật. **Sửa lại:** ADR này không dùng số hiệu BR nào cho quyết định "Tour Manager sở hữu Destination" (chỉ còn căn cứ vào `UC-TM-02`) và cho quyết định "soft-delete thay vì hard-delete" (không có BR nào trong `business_rule.md` quy định trực tiếp cho destination — xem §Rationale, dùng làm design decision suy ra từ pattern soft-delete đã có sẵn trong codebase, vd `AccountStatus` có `DEACTIVATED`/`SUSPENDED` thay vì xoá row). Không tìm thấy file nào trong `03-Design/` hay ERD chứa `capacity`/`safetyRules`/`SUSPENDED` — nhiều khả năng suy diễn từ câu chữ SRS chứ không phải schema thật. Theo đúng thứ tự ưu tiên tài liệu đã thống nhất (ERD > 03-Design > 02-Requirement), ADR này **loại bỏ** `capacity`/`safetyRules`/trạng thái `SUSPENDED` khỏi entity chính thức, và ghi nhận đây là **gap đã biết** (§Consequences) thay vì tự ý thêm field không có căn cứ.

**BR-54 (`business_rule.md`, đã xác minh, nội dung thật):** "Tour package search and filter results must be restricted to published, non-expired packages only. Archived or deactivated packages must be excluded from public results." — đây là rule về **hiển thị công khai Tour Package**, KHÔNG phải rule "Destination ACTIVE mới được dùng để tạo reference mới". Quy tắc "chỉ Destination ACTIVE mới được dùng khi tạo Activity/Tour Package mới" trong ADR này là **design decision suy luận theo tương tự** (áp dụng cùng triết lý toàn vẹn dữ liệu của BR-54 sang 1 tầng khác trong cùng bounded context catalog), không phải trích dẫn trực tiếp BR-54. Ghi rõ ở đây để không bị hiểu nhầm là BR-54 quy định thẳng việc này.

Ngoài ra, cần chốt: Destination có dùng chung bounded context với Activity/Tour Package (cả 2 module cũng đang là scaffold rỗng, dự kiến làm ngay sau module này) hay không, và ai chịu trách nhiệm chặn "chỉ Destination ACTIVE mới được dùng khi tạo Activity/Tour Package mới" khi 2 module kia chưa tồn tại.

## Options Considered — Các lựa chọn đã xem xét

| Option | Mô tả | Pros | Cons |
|--------|-------|------|------|
| A | Entity đúng 100% cột ERD, không có `status` — dựa hoàn toàn vào việc modul khác (Activity/TourPackage) tự kiểm tra "còn tồn tại hay không" | Bám sát ERD tuyệt đối | Không thể hiện thực soft-delete (tránh hard-delete record đã dùng lịch sử) hay chặn dùng destination không còn hoạt động — thiếu cơ chế khả thi nhất để enforce 2 nguyên tắc này |
| B | Entity theo ERD + thêm `status` 3 giá trị (ACTIVE/INACTIVE/SUSPENDED) theo báo cáo "class diagram" chưa xác minh được nguồn | Có state riêng cho "an toàn tạm ngưng" khác với "ngừng hợp tác" | Không có căn cứ trong ERD/prototype/03-Design; UI chưa có màn hình/nút nào cho SUSPENDED; vi phạm nguyên tắc ưu tiên nguồn tài liệu đã thống nhất |
| C | Entity theo ERD + thêm `status` 2 giá trị (ACTIVE/INACTIVE) khớp đúng UI prototype hiện có, ghi nhận `capacity`/`safetyRules`/`SUSPENDED` là gap tương lai (không chặn implement) | Khớp 100% với artifact cụ thể nhất (prototype), đủ để hiện thực soft-delete + chặn dùng destination không hoạt động, không suy diễn field | Nếu sau này thật sự cần safety-hold riêng biệt với deactivate thường, sẽ cần ADR bổ sung + migration cột mới |

## Decision — Quyết định

Chọn **Option C**.

## Rationale — Lý do

ERD (nguồn ưu tiên #1) không có cột status nào cả — nghĩa là ERD không phản đối việc thêm status, chỉ đơn giản chưa mô tả nó. UI prototype (nguồn ưu tiên #2, cụ thể nhất) đã có sẵn đúng 2 giá trị ACTIVE/INACTIVE với UI thật (dropdown, StatusPill, FilterSelect) — đây là tín hiệu rõ ràng nhất về "trạng thái nào thực sự cần" tính tới thời điểm hiện tại. Thêm SUSPENDED hay các field capacity/safetyRules mà không có bất kỳ artifact nào (ERD, prototype, mockup, screenflow) xác nhận là vi phạm chính nguyên tắc "không suy diễn field không có căn cứ" mà dự án đã áp dụng nhất quán ở Booking (`BookingAdditionalItem` được đánh dấu Confidence "Trung bình" thay vì tự đoán cột, `Transaction` được đánh dấu "Thấp — Preliminary" thay vì tự thêm field `REFUND`).

## Consequences — Hệ quả

**Positive:**
- Entity `Destination` bám sát ERD + prototype, không có field suy diễn không căn cứ.
- Đủ cơ sở hiện thực soft-delete (deactivate thay vì hard-delete) và chặn dùng destination không ACTIVE khi tạo reference mới (suy luận tương tự BR-54 — xem §Context) qua đúng 2 trạng thái đã có UI thật.
- Destination, Activity (ADR-07 sắp tới), Tour Package (ADR-08 sắp tới) được xếp vào cùng 1 bounded context mới — tạm gọi **"Tour Catalog Management"** (ADR-01 §4 liệt kê 9 bounded context nhưng chưa có mục này — catalog management là phần bổ sung, không mâu thuẫn với ADR-01, chỉ là phần chưa được liệt kê tại thời điểm ADR-01 viết). Vì cùng 1 bounded context và được implement liền kề nhau, Activity sẽ dùng `@ManyToOne` JPA FK thật tới `Destination` (khớp ERD `activity_templates.destination_id`) — **khác** với pattern UUID-only cross-context của Booking→Identity (ADR-02), vì đó là 2 bounded context tách biệt (Sales & Booking vs Identity & Access) còn Destination/Activity/TourPackage nằm chung 1 context.
- **Phân định trách nhiệm rõ ràng:** `Destination` KHÔNG tự kiểm tra "có đang được Activity/TourPackage nào tham chiếu không" trước khi cho phép deactivate — việc kiểm tra "chỉ được tạo reference mới tới Destination đang ACTIVE" là trách nhiệm của module đang tạo reference (Activity/TourPackage), tại thời điểm module đó tạo mới, không phải của Destination. Điều này giữ Destination độc lập, không phải biết trước về các module downstream chưa tồn tại.
- Không tạo bảng `destination_status_history` riêng — mọi thay đổi status publish domain event `DestinationStatusChanged` (Spring `ApplicationEventPublisher`, cùng pattern Domain Event Catalog của Booking EDS-000 §5), để một Audit Log subscriber chung (`management/auditlog`, hiện cũng là scaffold rỗng) xử lý khi module đó được xây dựng — tránh xây bảng lịch sử riêng cho 1 state machine chỉ 2 trạng thái, không có approval gate (khác Booking — 10 trạng thái, nhiều actor duyệt, cần `BookingStatusHistory` riêng theo ADR-03).

**Negative (trade-offs accepted):**
- `capacity`, `safetyRules`, trạng thái `SUSPENDED` **không được model hoá** ở phiên bản này. Nếu Operation Planning (module khác, ngoài phạm vi) sau này thật sự cần validate sức chứa cứng theo destination, hoặc cần 1 trạng thái "tạm ngưng vì lý do an toàn" tách biệt khỏi deactivate thông thường, sẽ cần ADR bổ sung + thêm cột (Hibernate `ddl-auto:update` cho phép thêm cột không cần migration thủ công, nhưng cần EDS amendment).
- `last_updated_price`, `latitude`, `longitude` có trong ERD nhưng **không có trong UI prototype hiện tại** — vẫn đưa vào entity/API (theo ERD) nhưng đánh dấu Confidence "Trung bình" trong EDS-001 §5.2, màn hình MVP không bắt buộc phải render bản đồ, chỉ cần input số thường.

**Risks:**
- Nếu stakeholder thực sự cần safety-hold/capacity trong MVP (chưa được xác nhận), phát hiện muộn sẽ cần thêm 1 vòng ADR + rework entity sau khi đã có dữ liệu thật.

**Compliance Impact:** ⭐ *CASE 2.0*
- N/A — không có PII.

**Decisions unlocked (ADR tiếp theo có thể viết):**
- ADR-08: Activity Catalog — Data Model & liên kết `destination_id` (FK thật trong cùng bounded context) — *đã viết, đánh số ADR-08 thay vì ADR-07 do trùng số với 1 ADR khác từ phiên làm việc song song, xem ADR-08 §Context*
- ADR-09 (dự kiến): Tour Package Composition & Publish Lifecycle (dùng `tour_package_itinerary_item.activity_id` → `activity_templates.destination_id`, KHÔNG có bảng `TourPackageDestination` riêng — ERD xác nhận link 2 tầng qua Activity, không link thẳng TourPackage→Destination)

---

## §AI Prompt Constraint ⭐ CASE 2.0 — BẮT BUỘC

```
Theo ADR-06:
1. Entity Destination PHẢI đúng field ERD (destination_name, contact_full_name, phone, email, address, last_updated_price, latitude, longitude) + status bổ sung — KHÔNG thêm capacity/safetyRules trừ khi có ADR bổ sung sau này.
2. Status CHỈ có 2 giá trị ACTIVE/INACTIVE (enum DestinationStatus) — KHÔNG thêm SUSPENDED trừ khi có ADR bổ sung.
3. Mọi endpoint dùng @PreAuthorize("hasAuthority('DESTINATION_*')") theo ADR-05 — KHÔNG hardcode hasRole().
4. KHÔNG tạo bảng destination_status_history riêng — publish event DestinationStatusChanged qua ApplicationEventPublisher (Spring @EventListener), cùng pattern Booking EDS-000 §5.
5. Destination.deactivate()/activate() KHÔNG tự kiểm tra tham chiếu từ Activity/TourPackage — enforcement "chỉ dùng destination ACTIVE khi tạo reference mới" (design decision suy luận tương tự BR-54, xem §Context — KHÔNG phải trích dẫn trực tiếp BR-54) là trách nhiệm của module Activity/TourPackage tại thời điểm tạo mới, không phải của Destination service.
```

---

## Phụ lục — Ghi chú lỗi ERD phát hiện khi phân tích (không thuộc scope Destination, ghi lại để tránh mất thông tin)

Box `role_permissions` trong `erd_v0.drawio.html` liệt kê cột `role_id`, `account_id`, `granted_at` — cột `account_id` gần như chắc chắn là lỗi đặt tên (đúng phải là `permission_id`), vì quan hệ account↔role đã có bảng riêng `account_roles{account_id, role_id, assigned_at}`. Xem ADR-05 §Context để biết cách xử lý (dùng code hiện có `RolePermissionAssignment{roleId, permissionId, grantedAt}` làm nguồn đúng).

---
*Template version 2.0 — PrivacyOps Architecture Team — Tích hợp CASE 2.0*
*Section đánh dấu ⭐ là bổ sung mới từ CASE 2.0 methodology.*
