# ADR-RESOURCE-03 — Vehicle & Vehicle Type Registry: xe là master data, tài xế là dữ liệu theo chuyến

**Status:** `Proposed`
**Date:** 2026-07-18
**Deciders:** GiapPQ (chờ review), Claude (AI-assisted)
**Context tags:** #resource-management #transport #vehicle #vehicle-type #data-model #capacity
**US References:** `UC-TM-01` (Manage Transport Provider — bao gồm vehicles), `UC-OPS-04` (Select or Assign Vehicle — downstream) ⭐ *CASE 2.0*
**BR References:** `BR-32` (capacity xe ≥ sĩ số nhóm + provider status — kiểm tra lúc GÁN, thuộc assignment), `BR-65` (audit); `BR-SRS-53` (chỉ xe active được gán) ⭐ *CASE 2.0*

---

## Context — Bối cảnh

"Manage Transport" = quản lý **xe** của các nhà xe đối tác. Xe là mắt xích giữa thương mại và vận hành:

- **Thương mại** (đã chạy): đề xuất booking cam kết *loại xe + số lượng* — bảng `booking_version_vehicles` (V34) với cột `vehicle_type VARCHAR(100)` **text tự do**.
- **Vận hành** (Operation Plan core, đang làm): `operation_vehicles` gán *xe cụ thể* (biển số, tài xế) cho chuyến — ERD v1: `operation_vehicles{id, operation_id, vehicle_id, status}`.
- **Registry** (feature này): danh mục xe thật của nhà xe, để tầng vận hành chọn.

Nguồn:

1. **ERD v1** — `vehicles{id, plate_number, vehicle_type_id, provider_id, status}` + `vehicle_types{id, name, capacity, last_updated_price, created_at, updated_at}`. **Không có cột tài xế** trên vehicles. ERD còn vẽ `vehicle_plans{booking_version_id, vehicle_type_id, number_of_vehicle}` — bản tương lai của `booking_version_vehicles` chuyển từ text tự do sang FK.
2. **SRS UC-TM-01** (văn xuôi): "vehicles, drivers … capacity, safety documentation" — driver gắn vehicle.
3. **businessflow.md GĐ3/§3.4**: `operation_vehicles` "loại xe seed từ đề xuất → **điền biển số/tài xế dần**" — tức tài xế là thông tin **theo chuyến**, chốt sát ngày đi.
4. **Code hiện tại**: booking dùng `vehicle_type` text tự do (V34) — đang chạy, có dữ liệu; không được đụng (state machine/hợp đồng đã render từ đó).

Mâu thuẫn phải phân xử: (a) driver nằm ở đâu (SRS: theo xe; ERD v1 + businessflow: theo chuyến); (b) `vehicle_types` FK (ERD v1) vs text tự do (code V34).

## Options Considered — Các lựa chọn đã xem xét

| Option | Mô tả | Pros | Cons |
|--------|-------|------|------|
| A | Chỉ bảng `vehicles`, loại xe là VARCHAR tự do (đồng bộ kiểu V34), driver theo xe (SRS) | Ít bảng nhất | Không có `capacity` chuẩn → BR-32 (capacity ≥ sĩ số) không kiểm tra máy được; driver theo xe sai với thực tế nhà xe thay tài xế theo chuyến (businessflow GĐ3) |
| B | `vehicles` + `vehicle_types` FK theo ERD v1; driver KHÔNG nằm trong master data; đồng thời sửa luôn booking sang `vehicle_type_id` (theo `vehicle_plans`) | Data model "đẹp" ngay | Đụng vào booking đang chạy (V34, snapshot hợp đồng) — vi phạm nguyên tắc đóng băng F-contract của businessflow §11; rework ngoài phạm vi resource |
| C | `vehicles` + `vehicle_types` FK theo ERD v1; driver là dữ liệu theo chuyến (thuộc `operation_vehicles`); **không đụng booking** — `booking_version_vehicles.vehicle_type` text giữ nguyên, việc quy đổi text→FK để ADR riêng khi Operation Plan seed xe | Khớp ERD v1 + businessflow; BR-32 có `vehicle_types.capacity` làm căn cứ máy; phạm vi khoanh gọn trong registry | Tồn tại tạm thời 2 cách ghi "loại xe" (text ở booking, FK ở registry) — phải ghi chú tường minh để không ai "sửa giúp" |

## Decision — Quyết định

Chọn **Option C**.

- **Bảng `vehicle_types`** (danh mục loại xe): `id, name (unique), capacity (số ghế, > 0), last_updated_price (giá tham khảo/chuyến — KHÔNG tự cộng vào giá booking, cùng semantics `last_updated_price` của Destination), created_at, updated_at`. Không có status — loại xe là danh mục tra cứu thuần, không soft-delete (ERD không vẽ); không có DELETE (bị `vehicles` tham chiếu).
- **Bảng `vehicles`**: `id, plate_number (unique, chuẩn hóa upper-case trim), vehicle_type_id FK → vehicle_types, provider_id FK → transport_providers, status (ACTIVE/INACTIVE), created_at, updated_at` (2 cột timestamp bổ sung theo convention codebase — ERD box không vẽ nhưng mọi bảng khác đều có).
- **Ràng buộc tạo mới**: chỉ tạo vehicle dưới provider `ACTIVE` (lỗi `VHC_PROVIDER_NOT_ACTIVE`) — mirror đúng quy tắc Activity→Destination ACTIVE (ADR-08). Vehicle type phải tồn tại.
- **Driver KHÔNG có trong registry** — tài xế (tên/SĐT) sẽ là cột trên `operation_vehicles` (Operation Plan core), điền dần sát ngày đi.
- **FK thật trong cùng bounded context**: `vehicles.provider_id`/`vehicle_type_id` dùng `@ManyToOne` JPA thật (cùng context Transport Resource — giống Destination↔Activity của ADR-08), KHÔNG phải UUID thô cross-context.
- **Vòng đời vehicle**: `create() → ACTIVE`; `ACTIVE ⇄ INACTIVE` (xe bảo dưỡng dài hạn/thanh lý → INACTIVE). Trạng thái MAINTENANCE riêng không được model — gap đã biết.

## Rationale — Lý do

ERD v1 tách `vehicle_types` là có lý do vận hành cụ thể: BR-32 cần một con số `capacity` đáng tin để validate "capacity xe ≥ sĩ số nhóm" bằng máy — text tự do "45 chỗ" không validate được. Driver để ở tầng chuyến vì businessflow (nguồn SSOT) mô tả rõ tài xế được điền dần trong GĐ3 trên `operation_vehicles`; ghim driver vào master data sẽ sai ngay khi nhà xe đổi tài xế giữa 2 chuyến — đúng nguyên tắc xương sống "đề xuất cam kết SỐ LƯỢNG — kế hoạch gán DANH TÍNH". Không đụng `booking_version_vehicles` vì đó là state đã đóng băng của luồng thương mại (hợp đồng render từ snapshot); quy đổi text→FK là việc của điểm seed plan (khi Operation Plan core làm `operation_vehicles`), có ADR riêng lúc đó.

## Consequences — Hệ quả

**Positive:**
- BR-32 có căn cứ máy (`vehicle_types.capacity`); UC-OPS-04 có danh mục xe thật để chọn.
- Interface đóng băng cho Operation Plan core: `vehicles.id`, `vehicle_types.id` (UUID) + enum `ACTIVE/INACTIVE` + rule "chỉ gán xe ACTIVE của provider ACTIVE".

**Negative (trade-offs accepted):**
- 2 cách ghi loại xe tồn tại song song (booking text V34 vs registry FK) cho tới khi có ADR seed plan — PHẢI ghi chú trong code cả 2 phía để tránh "sửa giúp".
- Trạng thái MAINTENANCE, hồ sơ đăng kiểm/bảo hiểm xe (safety documentation) không được model — gap đã biết theo văn xuôi UC-TM-01.
- `last_updated_price` trên vehicle_types là giá tham khảo thuần (Confidence: Trung bình — có trong ERD, chưa có UI dùng).
  **Review 2026-07-20 (khi làm UI đầu tiên cho field này):** stakeholder đặt câu hỏi giá có nên gắn theo (nhà xe × loại xe) thay vì global, vì cùng capacity 2 nhà xe có thể báo giá khác nhau. Đã cân nhắc 3 phương án (giữ global / chuyển xuống `vehicles` theo từng xe cụ thể / bảng giá riêng `provider_vehicle_type_prices`) — **chốt giữ global**, vì (a) hệ thống đang tracking-only finance (EX-05), không có nơi nào tự động tính giá booking từ số này; (b) chưa có khái niệm giá theo km/thời gian ở bất kỳ đâu trong hệ thống (BookingAdditionalItem.unitPrice cũng là giá phẳng) nên việc mô hình hoá sâu hơn (theo nhà xe, theo km) vượt quá nhu cầu hiện tại; (c) đổi hướng nếu sau này có yêu cầu nghiệp vụ rõ ràng (vd: hiển thị giá ước tính khi sales lập đề xuất) thì làm ADR bổ sung lúc đó. Đã đổi nhãn UI thành "Giá tham khảo thị trường" + hint giải thích rõ không đại diện giá hợp đồng 1 nhà xe cụ thể, để tránh hiểu nhầm là giá thật. Field này chính thức là ước lượng ngân sách thô cho ops, KHÔNG phải input cho bất kỳ tính toán tự động nào.

**Risks:**
- Khi seed `operation_vehicles` từ `booking_version_vehicles`, matching text "xe 45 chỗ" → `vehicle_types` có thể không khớp máy được — chấp nhận matching tay bởi Operator ở màn plan (đúng tinh thần "kế hoạch gán danh tính"), không tự động hóa sớm.

**Compliance Impact:** ⭐ *CASE 2.0*
- N/A — dữ liệu xe/loại xe không chứa PII (biển số xe là dữ liệu doanh nghiệp đối tác).

**Decisions unlocked:**
- Operation Plan core: `operation_vehicles.vehicle_id → vehicles.id` + cột tài xế theo chuyến.
- ~~ADR tương lai (khi cần): quy đổi `booking_version_vehicles.vehicle_type` text → `vehicle_type_id` FK~~ — **đã viết: `ADR-BOOKING-vehicle-type-catalog-link.md` (2026-07-20)**, chọn liên kết tuỳ chọn (nullable) thay vì FK bắt buộc, giữ nguyên cột text làm snapshot đóng băng.

---

## §AI Prompt Constraint ⭐ CASE 2.0 — BẮT BUỘC

```
Theo ADR-RESOURCE-03:
1. Tạo đúng 2 bảng vehicle_types + vehicles theo §Decision — KHÔNG thêm cột driver/tài xế vào vehicles (driver thuộc operation_vehicles, module khác).
2. KHÔNG sửa booking_version_vehicles / BookingVersionVehicle / bất kỳ code booking nào — 2 cách ghi loại xe (text vs FK) là trạng thái chấp nhận có chủ đích.
3. vehicles.plate_number UNIQUE, chuẩn hóa trim + upper-case trước khi lưu; trùng biển số → lỗi VHC_PLATE_DUPLICATE 409.
4. Tạo vehicle PHẢI validate provider.status == ACTIVE (VHC_PROVIDER_NOT_ACTIVE) và vehicle_type tồn tại — trong cùng transaction.
5. vehicles.provider_id / vehicle_type_id dùng @ManyToOne FK thật (cùng bounded context Transport Resource) — KHÔNG dùng UUID thô như cross-context.
6. vehicle_types KHÔNG có status/DELETE; vehicles status CHỈ ACTIVE/INACTIVE qua activate()/deactivate() riêng.
7. Phân quyền theo ADR-RESOURCE-00: hasAuthority('VEHICLE_VIEW'/'VEHICLE_MANAGE') cho cả vehicles lẫn vehicle_types, seed grant chỉ cho ADMIN.
```

---
*Template version 2.0 — PrivacyOps Architecture Team — Tích hợp CASE 2.0*
*Section đánh dấu ⭐ là bổ sung mới từ CASE 2.0 methodology.*
