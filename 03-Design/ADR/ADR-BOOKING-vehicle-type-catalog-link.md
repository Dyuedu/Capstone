# ADR-BOOKING — Vehicle Type Catalog Link (booking_version_vehicles → vehicle_types)

**Status:** `Proposed`
**Date:** 2026-07-20
**Deciders:** GiapPQ (chờ review), Claude (AI-assisted)
**Context tags:** #booking #resource-management #vehicle #vehicle-type #data-model #catalog-link
**Supersedes/Amends:** thực thi điều kiện hoãn lại của `ADR-BOOKING-multiple-vehicle-types-in-proposal.md` §Đã implement ("nâng cấp lên FK vehicle_types khi module catalog xe được làm thật") và giải toả constraint #2 của `ADR-RESOURCE-vehicle-and-vehicle-type-registry.md` ("KHÔNG sửa booking_version_vehicles ... cho tới khi có ADR seed plan")
**US References:** `UC-TM-01` (nguồn gốc vehicle_types), `MF02` (Booking), downstream `UC-OPS-04` (Select or Assign Vehicle)
**BR References:** `BR-32` (capacity xe ≥ sĩ số nhóm — enforce tại tầng assignment, NGOÀI phạm vi ADR này), `BR-65` (audit)

---

## Context — Bối cảnh

`ADR-BOOKING-multiple-vehicle-types-in-proposal.md` (2026-07-13) tạo bảng con `booking_version_vehicles` với cột `vehicle_type VARCHAR(100)` **text tự do**, ghi rõ trong §Đã implement: *"Vẫn để text tự do ở Phase này; nâng cấp lên FK vehicle_types khi module catalog xe được làm thật."* Module đó (`vehicle_types`/`vehicles`, `ADR-RESOURCE-vehicle-and-vehicle-type-registry.md`) vừa được code xong (2026-07-19/20; migration V43 chưa chạy trên DB nào) — điều kiện hoãn đã tới.

Vấn đề thực tế: sale vẫn gõ tay "Xe 45 chỗ" mỗi lần lập đề xuất (`CreateProposalPage.jsx`, ô input text tự do) — không có gợi ý, không tránh được lệch chính tả/thiếu nhất quán ("Xe 45 chỗ" vs "xe 45 cho" vs "45 chỗ"). Khi Operation Plan (EDS-002, chưa code) cần seed `operation_vehicles` từ đề xuất đã duyệt, việc khớp text→catalog phải làm tay từng chữ — rủi ro này đã được chính `ADR-RESOURCE-vehicle-and-vehicle-type-registry.md` §Risks ghi nhận trước khi có ADR này.

Ràng buộc phải tôn trọng: `BookingVersion` là snapshot **đóng băng** của đề xuất tại thời điểm gửi — hợp đồng render từ đúng snapshot này (nguyên tắc "F-contract frozen interface", businessflow.md §11). Không được retrofit/backfill dữ liệu lịch sử theo cách làm mất hoặc bóp méo nội dung đã gửi cho trường.

## Options Considered — Các lựa chọn đã xem xét

| Option | Mô tả | Pros | Cons |
|---|---|---|---|
| A | Đổi hẳn `vehicle_type` VARCHAR → `vehicle_type_id` FK bắt buộc; backfill dữ liệu cũ bằng match tên gần đúng | Data model "sạch" tuyệt đối, 1 nguồn duy nhất | Sửa trực tiếp bảng snapshot đã đóng băng — vi phạm nguyên tắc F-contract; backfill lossy cho các dòng không khớp tên chính xác; blast radius lớn (DTO, service, FE form, contract template render) cho lợi ích không tương xứng với rủi ro |
| B | Thêm cột **tuỳ chọn** `vehicle_type_id` (nullable, raw UUID) cạnh `vehicle_type` text hiện có; text vẫn là nguồn hiển thị/đóng băng, id chỉ là liên kết truy vết thêm vào | Additive thuần — 0 rủi ro dữ liệu cũ (mọi row cũ tự động `NULL`, không đụng); sale vẫn gõ được tự do khi loại xe chưa có trong danh mục (nhất quán tinh thần ADR-RESOURCE-02 về `contact`); mở khoá matching FK chính xác cho Operation Plan seed sau này khi có link | Tồn tại khả năng text và catalog lệch nhau nếu người dùng sửa tay sau khi chọn gợi ý (chấp nhận được — text vốn LÀ snapshot, không bắt buộc đồng bộ vĩnh viễn với catalog) |
| C | Như B nhưng bắt buộc chọn từ danh mục (`<select>`), không cho gõ tự do | 100% liên kết cho dòng mới, ép catalog phải đầy đủ | Chặn cứng luồng sale khi gặp loại xe hiếm/mới ngay giữa lúc đàm phán; `VEHICLE_MANAGE` hiện admin-first (V43) — sale gặp loại xe lạ sẽ bị kẹt chờ admin thêm danh mục, đúng lúc cần linh hoạt nhất |

## Decision — Quyết định

Chọn **Option B**.

- **`booking_version_vehicles`**: thêm cột `vehicle_type_id UUID NULL` (raw UUID, KHÔNG FK constraint cứng ở DB — theo đúng quy ước cross-bounded-context đã dùng nhất quán trong codebase, vd. `OperationPlan.bookingId`, `OperationCheckpoint.activityId`, vì `booking` và `management.transportsupplier` là 2 bounded context khác nhau). Cột `vehicle_type` VARCHAR giữ nguyên, vẫn NOT NULL, vẫn là giá trị hiển thị/đóng băng duy nhất dùng để render hợp đồng/danh sách — KHÔNG BAO GIỜ tự động bị server ghi đè từ tên catalog.
- **Toàn bộ row hiện có** (trước migration này) giữ `vehicle_type_id = NULL` vĩnh viễn — không backfill, không cần job đối chiếu.
- **DTO**: `CreateProposalRequest.VehicleLine` + `BookingVersionResponse.VehicleLine` thêm field `vehicleTypeId` (UUID, optional). Khi client gửi `vehicleTypeId` khác null, backend validate tồn tại trong `vehicle_types` (404 `VHC_TYPE_NOT_FOUND` nếu không có) trong cùng transaction lưu đề xuất — KHÔNG validate gì thêm (vehicle_types không có cột status — xem ADR-RESOURCE-03 §Decision, không có khái niệm "loại xe active/inactive" ở tầng danh mục).
- **FE (`CreateProposalPage.jsx`)**: đổi ô input text loại xe thành combobox/autocomplete gợi ý từ `listVehicleTypes()`. Chọn gợi ý → set cả `vehicleType` (text) lẫn `vehicleTypeId`. Người dùng vẫn gõ tự do được (loại xe chưa có trong danh mục) → `vehicleTypeId` giữ `null`. Nếu người dùng sửa tay text sau khi đã chọn gợi ý (không còn khớp đúng tên) → FE tự xoá `vehicleTypeId` đã chọn, tránh gửi lên cặp dữ liệu lệch nhau giả danh chính xác.
- **KHÔNG đổi** 2 cột legacy tổng hợp (`booking_versions.number_of_vehicles`/`vehicle_type`) — vẫn tự tổng hợp từ `vehicles[]` như hiện tại (`BookingVersionServiceImpl.applyVehicles()`), không cần biết `vehicleTypeId`.
- **Ngoài phạm vi ADR này**: validate capacity (BR-32) tại thời điểm lập đề xuất; tự động seed `operation_vehicles` khi Operation Plan matching (EDS-002, ADR riêng khi làm) — ADR này chỉ tạo liên kết truy vết, không tự triển khai các nghiệp vụ tiêu thụ liên kết đó.

## Rationale — Lý do

Option B là lựa chọn duy nhất tôn trọng đồng thời 2 ràng buộc đang giữ: (1) không được sửa hình dạng dữ liệu đã đóng băng của snapshot đề xuất (nguyên tắc F-contract), và (2) danh mục `vehicle_types` còn non — `VEHICLE_MANAGE` admin-first, chưa chắc phủ hết loại xe thực tế nhà xe có — nên bắt buộc chọn từ danh mục (Option C) sẽ chặn đúng lúc sale cần linh hoạt nhất. Cùng tinh thần đã áp dụng cho `TransportProvider.contact` (ADR-RESOURCE-02 — dữ liệu chưa đủ trưởng thành thì không siết cấu trúc, ghi nhận gap thay vì ép). Thêm cột optional là additive-only nên không có rủi ro nào với dữ liệu/hợp đồng đã đóng băng của các booking đang chạy.

## Consequences — Hệ quả

**Positive:**
- Đề xuất MỚI (sau khi implement) có liên kết đáng tin cậy tới `vehicle_types` khi sale chọn từ gợi ý — Operation Plan seed sau này match được bằng FK thay vì fuzzy text.
- Không cần migration backfill, không cần xử lý dữ liệu lịch sử.
- Giữ nguyên trải nghiệm gõ tự do cho trường hợp ngoại lệ — không thêm friction vào luồng sale đang chạy.

**Negative (trade-offs accepted):**
- Text và `vehicleTypeId` có thể lệch nhau theo thời gian nếu tên catalog đổi sau khi đề xuất đã gửi — CHẤP NHẬN ĐƯỢC vì `vehicle_type` vốn LÀ snapshot, đúng tinh thần các field snapshot khác trong `BookingItineraryItem`/`BookingVersion`.
- Đề xuất trước ADR này vĩnh viễn không có liên kết — Operation Plan vẫn phải fuzzy-match tay cho các booking cũ, y hệ rủi ro đã ghi nhận ở ADR-RESOURCE-03 §Risks (không thay đổi, không tệ hơn).
- 2 field tưởng như trùng lặp (`vehicleType` text + `vehicleTypeId`) trên cùng 1 dòng — cần comment rõ trong code (như style đã dùng ở `TourGuideProfile`/`OperationCheckpoint`) để tránh người sau "dọn dẹp" nhầm.

**Risks:**
- Nếu FE không xoá `vehicleTypeId` đúng lúc khi user sửa tay text, dữ liệu có thể tuyên bố liên kết sai — hệ quả thấp vì đây chỉ là gợi ý-truy-vết, không phải nguồn sự thật duy nhất, không có nghiệp vụ nào tự động dựa 100% vào cặp này còn khớp.

**Compliance Impact:**
- N/A — cùng bản chất dữ liệu vận hành B2B như ADR-RESOURCE-03, không có PII trẻ em.

**Decisions unlocked:**
- Operation Plan seed `operation_vehicles` từ `booking_version_vehicles` (EDS-002): khi có `vehicle_type_id`, match trực tiếp bằng FK; khi `NULL` (đề xuất cũ hoặc gõ tự do), fallback về matching tay bởi Operator — đúng tinh thần ADR-RESOURCE-03 §Risks đã chấp nhận trước.

---

## §AI Prompt Constraint — BẮT BUỘC

```
Theo ADR-BOOKING-vehicle-type-catalog-link:
1. vehicle_type_id trên booking_version_vehicles LUÔN nullable, raw UUID — KHÔNG @ManyToOne, KHÔNG FK constraint cứng ở DB (2 bounded context khác nhau).
2. KHÔNG backfill/migrate dữ liệu vehicle_type_id cho row cũ — giữ NULL vĩnh viễn là trạng thái hợp lệ.
3. vehicle_type (text) KHÔNG BAO GIỜ bị server tự động ghi đè từ tên vehicle_types — client luôn là nguồn cho giá trị hiển thị/đóng băng.
4. KHÔNG đổi 2 cột legacy booking_versions.number_of_vehicles/vehicle_type — vẫn tổng hợp từ vehicles[] như hiện tại, không phụ thuộc vehicle_type_id.
5. FE vẫn PHẢI cho gõ tự do (không ép chọn từ danh mục) — xem lại ADR này nếu muốn siết, vì hiện VEHICLE_MANAGE đang admin-first (V43).
6. Validate vehicleTypeId (nếu có) chỉ kiểm tra TỒN TẠI trong vehicle_types — KHÔNG kiểm tra status (vehicle_types không có cột status).
7. Migration mới, KHÔNG sửa V34 (booking_version_vehicles gốc) — ALTER TABLE ADD COLUMN riêng; kiểm tra lại số V mới nhất lúc implement để tránh trùng (vấn đề đã từng xảy ra trong team — V43/V44 hiện là cao nhất, migration này nên là V45 trở lên tuỳ tình trạng lúc code).
```

---
*ADR tạo 2026-07-20 — thực thi điều kiện hoãn của `ADR-BOOKING-multiple-vehicle-types-in-proposal.md` + giải toả `ADR-RESOURCE-vehicle-and-vehicle-type-registry.md` §Risks.*
