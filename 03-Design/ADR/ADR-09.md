# ADR-09 — Tour Package: Data Model, Public/Staff Split & Publish Lifecycle

**Status:** `Proposed`
**Date:** 2026-07-02
**Deciders:** GiapPQ (chờ review), Claude (AI-assisted)
**Context tags:** #tourpackage #catalog #data-model #public-access #br-04 #br-54 #br-69
**US References:** `UC-OPS-15` (Manage Tour Packages), `UC-PUB-02/03/04` (List/Search/View published packages) ⭐ *CASE 2.0*
**BR References:** `BR-04`, `BR-54`, `BR-69` ⭐ *CASE 2.0* — cả 3 đã **tự xác minh trực tiếp** trong `02-Requirement/business_rule.md` (không kế thừa lỗi trích dẫn của ADR-06/08, xem ghi chú tại ADR-06 §Context)

---

## Context — Bối cảnh

Module `com.ventourkids.management.tourcatalog` là scaffold rỗng. Đây là module catalog thứ 3 (và cuối) trong bounded context "Tour Catalog Management" (sau Destination `ADR-06`, Activity `ADR-08`).

**Nguồn dữ liệu (đã xác minh trực tiếp):**

1. **ERD (`erd_v0.drawio.html`)** — bảng `tour_packages`: `id, name, target_grade, description, status, created_at, updated_at, created_by_staff_profile_id, updated_by_staff_profile_id`. Bảng `tour_package_itinerary_item`: `id, tour_package_id, start_time, activity_id, created_at, updated_at` — xác nhận TourPackage lắp ráp itinerary bằng cách tham chiếu `activity_templates` (2 tầng: TourPackage → Activity → Destination, KHÔNG có FK thẳng TourPackage→Destination). Bảng `tags`/`tour_package_tags` — hỗ trợ gắn thẻ chủ đề. **Đã kiểm tra lại toàn bộ ERD (`grep` theo từ khoá `price`/`capacity`/`duration`) — xác nhận `tour_packages` KHÔNG có cột giá, sức chứa, hay thời lượng.** Cột `capacity`/`last_updated_price` duy nhất trong ERD thuộc về `vehicle_types` (loại xe), không phải destination hay tour package.
2. **UI prototype — 2 màn hình thật, khác actor:**
   - `03-Design/ui_prototype/src/routes/tour-operator/pages/TourPackageManagement.tsx` — Tour Operator Staff CRUD (khớp `UC-OPS-15` primary actor). Cột hiển thị: `id, name, destination (string đơn), grade, days, price`.
   - `03-Design/ui_prototype/src/routes/school-rep/pages/BrowseTourPackages.tsx` + `TourPackageDetail.tsx` — hiển thị công khai gói tour PUBLISHED, có `price`, `days`, `capacity`, `destination` (string đơn).
3. **SRS (`Report3_...`.md)** — `UC-OPS-15`: "Create, update, publish, or deactivate reusable tour packages based on destinations, activities, **duration, capacity, target grade, price**, and safety notes." `UC-PUB-03`: filter theo "destination, grade/age range, **duration, theme, capacity, price range**, and safety conditions." `UC-PUB-04`: hiển thị "itinerary preview, destinations, activities, expected **duration**, target students, **capacity**, inclusions, safety notes."
4. **business_rule.md (đã tự xác minh, không kế thừa lỗi trích dẫn của ADR-06/08):**
   - **BR-04:** "Tour packages must have status `PUBLISHED` to be visible to Guest or School Representative users. Unpublished, draft, or deactivated packages must not appear in public listings."
   - **BR-54:** "Tour package search and filter results must be restricted to published, non-expired packages only. Archived or deactivated packages must be excluded from public results."
   - **BR-69:** "Public-facing content (homepage, tour packages, news, contact) must not require authentication. Authentication must only be enforced for protected data and operations."

**Mâu thuẫn/gap đã phát hiện:**

- **Gap field (khác tình huống Destination):** ERD hoàn toàn không có `price`/`capacity`/`duration`, nhưng **2 nguồn độc lập** (UI prototype thật của CẢ 2 phía staff + public, và SRS narrative của CẢ `UC-OPS-15` lẫn `UC-PUB-03/04`) đều xác nhận các field này **bắt buộc phải có** để hiện thực đúng use case đã xác nhận trong phạm vi (`UC-PUB-02/03/04`). Đây là bằng chứng mạnh hơn hẳn tình huống `capacity`/`safetyRules` của Destination (ADR-06 — nơi chỉ có 1 câu văn xuôi SRS, không có prototype nào xác nhận, và trích dẫn BR-51 hoá ra sai hoàn toàn). Ở đây **2 artifact độc lập đồng thuận + đúng ngay use case đang trong phạm vi implement** — đủ căn cứ để đưa vào entity chính thức (không phải loại bỏ như Destination), nhưng vẫn đánh dấu Confidence "Trung bình" (không phải "Cao") vì ERD schema thật sự im lặng.
- **Gap composition:** prototype model hoá `destination` là 1 field string đơn cho mỗi gói tour, nhưng ERD xác nhận composition thật là đa tầng (`tour_package_itinerary_item.activity_id → activity_templates.destination_id`), về mặt lý thuyết 1 tour package có thể trải qua NHIỀU destination khác nhau (mỗi ngày 1 activity ở 1 destination khác). Prototype đơn giản hoá sai — theo đúng nguyên tắc ưu tiên ERD, entity thật KHÔNG lưu field `destination` đơn, mà destination hiển thị là **danh sách suy ra (derived)** từ các `activity.destination` distinct trong itinerary.
- **Mâu thuẫn BR-69 vs prototype:** `BrowseTourPackages.tsx`/`TourPackageDetail.tsx` được dựng **bên trong `DashboardLayout` đã đăng nhập của School Representative** (`roleLabel="Vũ Kim Ngân"`), không phải route công khai thật sự cho Guest chưa đăng nhập. BR-69 (đã xác minh) yêu cầu rõ "Public-facing content... must not require authentication." → route thật (`ventourkid-web`) PHẢI tách biệt: 1 route public thật sự (`/tours`, không cần login, cho Guest) — KHÔNG dựng lại bên trong dashboard shell như prototype.
- **Mâu thuẫn actor sở hữu (nội bộ SRS):** `FR-05` (bảng tổng hợp functional requirement) ghi "Tour Manager manages... tour packages", nhưng `UC-OPS-15` (đặc tả chi tiết, đáng tin hơn) ghi rõ Primary Actor là **Tour Operator Staff**. Đây chính là bằng chứng ủng hộ hướng phân quyền động (ADR-05) — SRS tự mâu thuẫn về actor cố định, nên thiết kế không nên cứng theo 1 actor nào cả.

## Options Considered — Các lựa chọn đã xem xét

| Option | Mô tả | Pros | Cons |
|--------|-------|------|------|
| A | Entity đúng 100% cột ERD, không có `price`/`capacity`/`duration`; public detail page chỉ hiển thị itinerary, không hiển thị giá/sức chứa | Bám sát ERD tuyệt đối | KHÔNG thể hiện thực `UC-PUB-03` (filter theo price range/capacity) hay `UC-PUB-04` (hiển thị capacity/price) — 2 use case đã xác nhận trong phạm vi; vi phạm mục tiêu chính của module (School có thể xem giá trước khi đặt) |
| B | Thêm `price`/`capacity`/`duration` NHƯNG không đánh dấu confidence, coi như chắc chắn 100% giống các field khác từ ERD | Đơn giản | Không trung thực về mức độ suy diễn — vi phạm nguyên tắc minh bạch confidence đã áp dụng nhất quán |
| C | Thêm `durationDays`/`minCapacity`/`maxCapacity`/`basePrice` vào entity, đánh dấu Confidence "Trung bình" (2 nguồn độc lập đồng thuận, đúng use case trong phạm vi); `destination` KHÔNG lưu trực tiếp, suy ra từ itinerary; tách route Public thật sự không cần đăng nhập (sửa gap BR-69 so với prototype) | Đủ để hiện thực UC-PUB-02/03/04; trung thực về nguồn gốc field; sửa đúng gap bảo mật quan trọng (BR-69) mà prototype bỏ sót | Cần EDS ghi rõ 4 field này có thể cần điều chỉnh khi domain owner xác nhận lại; route Public cần thiết kế mới hoàn toàn (không copy nguyên prototype) |

## Decision — Quyết định

Chọn **Option C**.

## Rationale — Lý do

Khác với Destination (nơi field suy diễn hoàn toàn không có bằng chứng ngoài 1 câu SRS mơ hồ và 1 trích dẫn BR hoá ra sai), ở đây `price`/`capacity`/`duration` được xác nhận độc lập bởi **cả UI prototype thật (2 màn hình, 2 actor khác nhau) lẫn SRS narrative (2 use case khác nhau)**, và trực tiếp phục vụ đúng use case đã xác nhận trong phạm vi (`UC-PUB-02/03/04`, đã có trong Booking's upstream dependency note — `KTBMS-BOOKING-EDS-000` §1 từng ghi "Tour Package Management module chưa tồn tại"). Không đưa các field này vào sẽ khiến module không thể phục vụ đúng mục đích chính (School xem giá/sức chứa trước khi gửi yêu cầu đặt tour). Việc tách bạch route Public thật sự (không yêu cầu đăng nhập) khỏi route quản trị nội bộ là bắt buộc theo BR-69 đã xác minh — đây không phải tuỳ chọn kiến trúc mà là yêu cầu nghiệp vụ rõ ràng bị prototype bỏ sót.

## Consequences — Hệ quả

**Positive:**
- Đủ field để hiện thực trọn vẹn `UC-OPS-15` (staff CRUD) và `UC-PUB-02/03/04` (public browse/search/detail).
- Kiến trúc tách 2 nhóm endpoint rõ ràng: `/api/v1/tour-packages/**` (nội bộ, `hasAuthority('TOURPACKAGE_*')`, ADR-05) và `/api/v1/public/tour-packages/**` (không auth, chỉ trả `PUBLISHED` + chưa `ARCHIVED`/`DEACTIVATED`, đúng BR-04 + BR-54).
- `destination` hiển thị công khai là danh sách suy ra từ `TourPackageItineraryItem → Activity → Destination` — phản ánh đúng khả năng đa điểm đến của ERD, không giới hạn giả tạo như prototype.
- Cùng bounded context "Tour Catalog Management" (ADR-06 §Consequences) → `TourPackageItineraryItem.activityId` là JPA `@ManyToOne` FK thật tới `Activity` (không UUID-only), tận dụng lại `Activity.destination` đã có FK thật tới `Destination` (ADR-08) — chuỗi quan hệ FK thật xuyên suốt cả 3 entity trong cùng context.
- Không cứng actor sở hữu — dùng `hasAuthority('TOURPACKAGE_*')` (ADR-05), seed mặc định `TOUR_OPERATOR_STAFF` (theo `UC-OPS-15`, đáng tin hơn `FR-05` tổng hợp) + `ADMIN`, admin có thể thêm `TOUR_MANAGER` sau nếu cần (giải quyết đúng mâu thuẫn actor nội bộ SRS đã phát hiện).
- Đưa `Tag`/`TourPackageTag` (ERD đã có) vào cùng EDS backend, hỗ trợ filter "theme" của `UC-PUB-03` — không tạo ADR/EDS riêng vì đây là entity phụ trợ đơn giản (id, name, description), không có lifecycle phức tạp.

**Negative (trade-offs accepted):**
- `durationDays`/`minCapacity`/`maxCapacity`/`basePrice` là field **Confidence Trung bình** — nếu domain owner sau này xác nhận đây không phải field cố định trên TourPackage (vd giá luôn thương lượng qua BookingVersion.pricePerStudent như model hiện tại của Booking, và các con số hiển thị public chỉ là "giá tham khảo"), cần ADR bổ sung điều chỉnh lại ngữ nghĩa field (đổi tên thành `indicativeBasePrice` chẳng hạn) — không đổi cấu trúc bảng.
- `publish()` KHÔNG bắt buộc phải có ít nhất 1 `TourPackageItineraryItem` trước khi publish (không có BR nào xác nhận ràng buộc này) — 1 gói tour có thể PUBLISHED chỉ với thông tin cơ bản (tên, khối lớp, giá, sức chứa, thời lượng), itinerary chi tiết bổ sung sau. Nếu sau này phát hiện yêu cầu ngược lại, cần điều chỉnh state machine.
- Route Public thật sự (không cần đăng nhập) là thiết kế MỚI, không có prototype nào làm đúng mẫu này để tham khảo (`BrowseTourPackages.tsx` dựng sai bên trong dashboard đã đăng nhập) — rủi ro lệch UI/UX nhẹ so với "prototype gốc", nhưng bắt buộc để đúng BR-69.

**Risks:**
- Nếu 4 field gap (`durationDays`/`minCapacity`/`maxCapacity`/`basePrice`) sai ngữ nghĩa so với ý định thật của domain owner, sẽ cần rework public detail page sau khi có phản hồi thật.

**Compliance Impact:** N/A.

**Decisions unlocked:** Không còn ADR catalog nào tiếp theo dự kiến — đây là ADR cuối trong loạt Destination/Activity/TourPackage. Việc rework `RolePermissionService` (ADR-05 dependency) và xây `management/rolepermission` admin CRUD vẫn là việc tồn đọng cần theo dõi riêng, ngoài phạm vi 3 feature này.

---

## §AI Prompt Constraint ⭐ CASE 2.0 — BẮT BUỘC

```
Theo ADR-09:
1. Entity TourPackage PHẢI có field ERD (name, targetGrade, description, status, createdByStaffProfileId, updatedByStaffProfileId — UUID thô không FK) + 4 field gap (durationDays, minCapacity, maxCapacity, basePrice — Confidence Trung bình) — KHÔNG lưu field "destination" đơn, PHẢI suy ra danh sách destination từ itinerary.
2. TourPackageItineraryItem.activityId PHẢI là @ManyToOne JPA FK thật tới Activity (cùng bounded context) — KHÔNG UUID-only.
3. PHẢI tách 2 controller/route riêng: nội bộ (hasAuthority('TOURPACKAGE_VIEW'|'TOURPACKAGE_MANAGE')) và public (permitAll(), KHÔNG yêu cầu JWT) — public chỉ trả status=PUBLISHED, loại trừ ARCHIVED/DEACTIVATED (BR-04, BR-54).
4. Status CHỈ có 4 giá trị DRAFT/PUBLISHED/ARCHIVED/DEACTIVATED (BR-04/BR-54 đã xác minh) — ARCHIVED là terminal, không có transition ra khỏi ARCHIVED.
5. Public endpoint KHÔNG được có @PreAuthorize hay yêu cầu Authorization header — vi phạm BR-69 nếu route public đòi hỏi JWT dưới bất kỳ hình thức nào.
```

---
*Template version 2.0 — PrivacyOps Architecture Team — Tích hợp CASE 2.0*
*Section đánh dấu ⭐ là bổ sung mới từ CASE 2.0 methodology.*
