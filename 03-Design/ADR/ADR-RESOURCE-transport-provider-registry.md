# ADR-RESOURCE-02 — Transport Provider Registry: Data Model & Lifecycle

**Status:** `Proposed`
**Date:** 2026-07-18
**Deciders:** GiapPQ (chờ review), Claude (AI-assisted)
**Context tags:** #resource-management #transport #partner #data-model #lifecycle
**US References:** `UC-TM-01` (Manage Transport Provider); downstream `UC-OPS-04` (Select or Assign Vehicle) ⭐ *CASE 2.0*
**BR References:** `BR-32` (validate provider status khi gán xe — thuộc module assignment), `BR-65` (audit); `BR-SRS-50` ("Transport providers, vehicles and drivers can be managed by Tour Manager"), `BR-SRS-53` ("Only active transport providers and vehicles can be assigned to new tours") — tiền tố `BR-SRS-` theo quy ước businessflow.md §8 Q1 ⭐ *CASE 2.0*

---

## Context — Bối cảnh

Nhà xe (đối tác vận chuyển) là master data đứng đầu chuỗi FK `transport_providers ← vehicles ← operation_vehicles` — phải có trước khi làm Manage Transport (vehicle, ADR-RESOURCE-03) và trước khi Operation Plan gán xe thật (UC-OPS-04, BR-32). Package scaffold: `com.ventourkids.management.transportsupplier` (rỗng).

Nguồn theo thứ tự ưu tiên:

1. **ERD v1** — box `transport_provider`: `id, provider_name, person_gender, person_full_name, contact, address`. **Không có `status`**, không có email/phone tách riêng, không có service area/safety documentation.
2. **SRS UC-TM-01** (văn xuôi): "providers, vehicles, drivers, service areas, capacity, safety documentation, and provider status" — rộng hơn ERD rất nhiều, không map được sang cột cụ thể (cùng tình huống ADR-06 đã gặp với capacity/safetyRules của Destination).
3. **BR-SRS-53** yêu cầu "only **active** transport providers … can be assigned" — nghiệp vụ cần phân biệt được nhà xe còn hợp tác hay đã ngừng.
4. **Tiền lệ trong codebase**: `Destination` (ADR-06) — cùng bản chất "đối tác bên ngoài", đã chốt pattern: bám cột ERD + bổ sung `status` 2 giá trị cho soft-delete, gap ghi nhận thay vì suy diễn field.

Ghi chú chuẩn hóa: box ERD đặt tên **số ít** `transport_provider` trong khi mọi bảng khác trong hệ đặt số nhiều (`destinations`, `bookings`, `schools`…) — chuẩn hóa thành `transport_providers` khi tạo bảng (cùng loại chuẩn hóa "longtitude→longitude" của ADR-06, ghi lại discrepancy để script đối chiếu ERD không báo nhầm).

## Options Considered — Các lựa chọn đã xem xét

| Option | Mô tả | Pros | Cons |
|--------|-------|------|------|
| A | Entity đúng 100% cột ERD, không `status` | Bám ERD tuyệt đối | Không thực thi được BR-SRS-53 (không biết nhà xe nào còn active); không có soft-delete — xóa cứng làm gãy lịch sử xe/chuyến |
| B | Model đầy đủ theo văn xuôi SRS: service areas, safety documentation, driver dưới provider | "Đủ" theo UC-TM-01 | Không có bất kỳ artifact schema/prototype nào xác nhận; vi phạm nguyên tắc "không suy diễn field" đã áp dụng nhất quán (ADR-06, Booking) |
| C | Cột ERD (chuẩn hóa tên) + `status` 2 giá trị ACTIVE/INACTIVE; service area/safety doc/driver ghi nhận là gap | Nhất quán tuyệt đối với ADR-06 (cùng loại đối tác); đủ thực thi BR-SRS-53 + soft-delete | Nếu MVP thật sự cần hồ sơ an toàn nhà xe, cần ADR bổ sung + cột mới |

## Decision — Quyết định

Chọn **Option C**.

- Bảng `transport_providers`: `id UUID PK`, `name` (ERD: `provider_name`), `contact_person_full_name` (ERD: `person_full_name`), `contact_person_gender` (ERD: `person_gender` — VARCHAR(10), giá trị tự do `MALE/FEMALE/OTHER`, không enum cứng vì ERD không định nghĩa), `contact` (VARCHAR tự do — SĐT/Zalo/email gộp, đúng như ERD chỉ có 1 cột contact), `address`, `status` (`ACTIVE`/`INACTIVE`, default ACTIVE), `created_at`, `updated_at`.
- Vòng đời: `create() → ACTIVE`; `ACTIVE ⇄ INACTIVE` qua endpoint `activate/deactivate` riêng (không đổi status qua update chung) — y hệ ADR-06.
- **Không có DELETE** — nhà xe từng được tham chiếu bởi vehicle/chuyến phải giữ lại vĩnh viễn.
- **Ranh giới trách nhiệm**: provider KHÔNG tự kiểm tra "còn vehicle nào đang ACTIVE không" khi deactivate. Quy tắc "chỉ tạo vehicle mới dưới provider ACTIVE" do module Vehicle enforce lúc tạo (ADR-RESOURCE-03); quy tắc "chỉ gán xe của provider active vào chuyến" (BR-32/BR-SRS-53) do module assignment enforce lúc gán.

## Rationale — Lý do

Transport provider và Destination là cùng một loài dữ liệu (đối tác bên ngoài, ít trường, cần soft-delete, bị tham chiếu bởi tầng dưới) — dùng lại nguyên khuôn ADR-06 vừa nhất quán codebase vừa không phải tranh luận lại các câu hỏi đã phân xử (2-state vs 3-state, ai enforce ACTIVE, có history table riêng không). Giữ `contact` là 1 cột tự do thay vì tách phone/email vì ERD v1 vẽ đúng 1 cột — tách là suy diễn; thực tế liên hệ nhà xe qua Zalo/SĐT cá nhân là phổ biến, cột tự do phản ánh đúng độ trưởng thành dữ liệu hiện tại.

## Consequences — Hệ quả

**Positive:**
- Mở khóa chuỗi FK cho Vehicle (ADR-RESOURCE-03) và xa hơn là `operation_vehicles`.
- Interface đóng băng cho các module sau: `transport_providers.id` (UUID) + enum `ACTIVE/INACTIVE`.

**Negative (trade-offs accepted):**
- `service_areas`, `safety_documentation`, hồ sơ tài xế **không được model hóa** — gap đã biết theo văn xuôi UC-TM-01; cần ADR bổ sung nếu stakeholder xác nhận cần trong MVP. Driver về nguyên tắc là dữ liệu vận hành theo chuyến (điền trên `operation_vehicles` — businessflow GĐ3), không phải master data — xem ADR-RESOURCE-03.
- Không dedupe tên nhà xe (ERD không có unique constraint) — hai bản ghi trùng tên có thể tồn tại; xử lý bằng quy trình (search trước khi tạo trên UI), không bằng constraint.

**Risks:**
- Nếu sau này cần "tạm ngưng vì sự cố an toàn" tách khỏi "ngừng hợp tác" (kiểu SUSPENDED), cần ADR bổ sung — cùng risk đã chấp nhận ở ADR-06.

**Compliance Impact:** ⭐ *CASE 2.0*
- Thông tin liên hệ người đại diện nhà xe là PII người lớn mức thấp (B2B contact) — Confidential/Internal, không thuộc phạm vi dữ liệu trẻ em.

**Decisions unlocked:**
- ADR-RESOURCE-03: Vehicle & Vehicle Type (FK thật `vehicles.provider_id → transport_providers.id` — cùng bounded context Transport Resource).

---

## §AI Prompt Constraint ⭐ CASE 2.0 — BẮT BUỘC

```
Theo ADR-RESOURCE-02:
1. Bảng đặt tên transport_providers (số nhiều, chuẩn hóa từ box ERD "transport_provider") — cột đúng ERD + status; KHÔNG thêm service_areas/safety_documentation/driver trừ khi có ADR bổ sung.
2. status CHỈ có ACTIVE/INACTIVE; đổi status CHỈ qua activate()/deactivate() riêng, KHÔNG qua update() chung; KHÔNG có endpoint DELETE.
3. contact giữ 1 cột VARCHAR tự do — KHÔNG tách thành phone/email khi ERD chưa đổi.
4. deactivate() KHÔNG kiểm tra vehicle đang tham chiếu — enforcement "provider ACTIVE mới được tạo vehicle/gán chuyến" thuộc module Vehicle và module assignment (pattern ADR-06).
5. Mọi thay đổi status publish event TransportProviderStatusChangedEvent qua ApplicationEventPublisher — KHÔNG tạo bảng history riêng.
6. Phân quyền theo ADR-RESOURCE-00: hasAuthority('TRANSPORT_PROVIDER_VIEW'/'TRANSPORT_PROVIDER_MANAGE'), seed grant chỉ cho ADMIN.
```

---
*Template version 2.0 — PrivacyOps Architecture Team — Tích hợp CASE 2.0*
*Section đánh dấu ⭐ là bổ sung mới từ CASE 2.0 methodology.*
