# ADR-BOOKING — Multiple vehicle types in a proposal/contract

**Status:** `Accepted — đã implement Option B (2026-07-13)`
**Date:** 2026-07-12 (cập nhật 2026-07-13)
**Deciders:** GiapPQ (phát hiện khi nhập đề xuất thật), Claude (AI-assisted)
**Context tags:** #booking #proposal #vehicle #schema

---

## Tóm tắt vấn đề

Khi nhập đề xuất thực tế (2026-07-12) phát hiện: nhà trường có thể đặt **nhiều xe khác loại nhau trong cùng một chuyến** — ví dụ 2 xe 45 chỗ cho học sinh + 1 xe 16 chỗ cho giáo viên/ban giám hiệu. Mô hình hiện tại trên `booking_versions` chỉ có **`number_of_vehicles` (int) + `vehicle_type` (varchar đơn)** → chỉ diễn đạt được một loại xe duy nhất; nhiều loại xe hiện phải nhét vào "Thông tin khác" dạng text, không tính được vào cấu trúc giá và không đưa được vào điều khoản hợp đồng một cách máy-đọc-được.

## Bối cảnh

- `erd_v0`/`erd_v1` đều có bảng **`vehicle_types`** (capacity, last_updated_price — ghi nhận từ khảo sát ADR-09) nhưng chưa có entity/module nào implement.
- Contract template (ADR-ALT-03) đang dùng placeholder `{{so_xe}}` + `{{loai_xe}}` — cũng giả định một loại xe.
- Form đề xuất (`CreateProposalPage`) có 2 ô: Số xe + Loại xe (text tự do).

## Options

| Option | Mô tả | Pros | Cons |
|---|---|---|---|
| A | Giữ nguyên, hướng dẫn sale ghi chi tiết xe vào "Thông tin khác" | 0 công sức | Không cấu trúc; hợp đồng/giá không phản ánh đúng; chính là hiện trạng gây vướng |
| B | **Bảng con `booking_version_vehicles`** (`booking_version_id, vehicle_type (text hoặc FK vehicle_types), quantity, note?`) — form đề xuất thành danh sách dòng xe (thêm/xoá dòng, như itinerary items); placeholder hợp đồng `{{danh_sach_xe}}` render danh sách, thay `{{so_xe}}`/`{{loai_xe}}` | Diễn đạt đúng thực tế; snapshot theo version (immutable như các field đề xuất khác); mở đường tính giá theo xe sau này | Thêm 1 bảng + sửa form/DTO/render; câu hỏi kèm: dùng text tự do hay chốt catalog `vehicle_types` |
| C | Ghép chuỗi có cấu trúc trong 1 cột text (vd "45:2;16:1") | Không thêm bảng | Anti-pattern; parse mong manh |

## Đề xuất

**Option B**, với `vehicle_type` là **text tự do ở Phase này** (nhất quán với quyết định grade tự do trước đây), nâng cấp lên FK `vehicle_types` khi module catalog xe được làm thật (ERD đã chừa sẵn). Impact khi implement: entity con + DTO (`CreateProposalRequest.vehicles[]`) + form dòng xe + `ProposalVersionsCard`/`ProposalReviewPage` hiển thị + placeholder `{{danh_sach_xe}}` trong template mặc định (tạo template version 2 theo quy tắc bất biến ADR-ALT-03) + migration reference (giữ 2 cột cũ để đọc dữ liệu lịch sử, đánh dấu deprecated).

## Ghi chú liên quan

Đã note vào changelog `KTBMS-BOOKING-EDS-001` §11.1 như known-gap của phần booking hiện tại.

## Đã implement (2026-07-13)

Option B với `vehicle_type` text tự do:
- Bảng con `booking_version_vehicles` (`vehicle_type`, `quantity`, `note`, `sort_order`) — entity `BookingVersionVehicle`, snapshot theo version (cascade + orphanRemoval như itinerary items). SQL tay: `database/sql-reference/V34__booking_version_vehicles.sql` (ddl-auto:none).
- DTO: `CreateProposalRequest.vehicles[]` + `BookingVersionResponse.vehicles[]`. 2 cột cũ `number_of_vehicles`/`vehicle_type` giữ lại (deprecated) — server tự ghi lại = tổng số lượng + tóm tắt, nên client cũ và template dùng `{{so_xe}}`/`{{loai_xe}}` vẫn chạy.
- Placeholder hợp đồng mới `{{danh_sach_xe}}` (render "2 Xe 45 chỗ; 1 Xe 16 chỗ (giáo viên)"); clause mặc định trong seeder đổi `{{so_xe}} xe ({{loai_xe}})` → `{{danh_sach_xe}}` (contract_templates đang rỗng nên đổi trực tiếp, chưa cần template v2).
- FE: `CreateProposalPage` — khối "Phương tiện (nhiều loại xe)" thêm/xoá dòng (loại + số lượng + ghi chú); `ProposalVersionsCard` + `ProposalReviewPage` render danh sách xe (fallback dữ liệu cũ).

Vẫn để **text tự do** ở Phase này; nâng cấp lên FK `vehicle_types` khi module catalog xe được làm thật.

## Cập nhật 2026-07-20 — điều kiện hoãn đã tới

Module catalog xe (`vehicle_types`/`vehicles`) đã được code (ADR-RESOURCE-vehicle-and-vehicle-type-registry). Xem `ADR-BOOKING-vehicle-type-catalog-link.md` cho quyết định nâng cấp: thêm `vehicle_type_id` **tuỳ chọn** cạnh `vehicle_type` text (KHÔNG đổi cột text hiện có, KHÔNG backfill dữ liệu cũ).
