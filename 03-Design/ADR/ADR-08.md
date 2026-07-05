# ADR-08 — Activity Catalog: Data Model & liên kết Destination

**Status:** `Proposed`
**Date:** 2026-07-02
**Deciders:** GiapPQ, Claude (AI-assisted)
**Context tags:** #activity #catalog #data-model #destination-link #br-54
**US References:** *(chưa có US chính thức — module catalog mới)* ⭐ *CASE 2.0*
**BR References:** *(không có BR trực tiếp trong `business_rule.md` — xem §Rationale "Sửa lỗi trích dẫn BR", cùng vấn đề đã phát hiện và sửa ở ADR-06)* ⭐ *CASE 2.0*

---

## Context — Bối cảnh

Module `com.ventourkids.management.activity` là scaffold rỗng. Đây là module catalog thứ 2 trong bounded context "Tour Catalog Management" (sau Destination, `ADR-06`). Theo quyết định đã thống nhất với stakeholder: **Activity = catalog/master data** (hoạt động cụ thể diễn ra tại 1 Destination, có thể tái sử dụng khi lắp ráp itinerary cho Tour Package) — **khác** với "Checkpoint" trong Operation Planning (lịch trình vận hành theo giờ của 1 tour đã CONFIRMED, module khác, ngoài phạm vi).

> **Ghi chú số hiệu ADR:** ban đầu dự định đánh số ADR này là `ADR-07`, nhưng khi viết phát hiện `03-Design/ADR/ADR-07.md` đã tồn tại — do một phiên làm việc khác (song song, cùng ngày 2026-07-02) tạo ra, nội dung về "Hợp nhất Staff Profile" (6 bảng theo-role → 1 bảng `staff_profiles`), hoàn toàn không liên quan tới Catalog Management. ADR đó đang ở trạng thái `Proposed`, chưa Accepted — **không đụng tới nội dung của nó**, chỉ dời số ADR của Activity sang `ADR-08` để tránh ghi đè. Cần báo lại cho GiapPQ về việc có 2 luồng làm việc song song trên cùng dự án.

**Nguồn dữ liệu:**

1. **ERD (`erd_v0.drawio.html`, box `activity_templates`)** — cột thực tế: `id, name, detail, destination_id, created_at, updated_at`. Có FK `destination_id` (bắt buộc, không thấy đánh dấu optional) tới `destinations`. **Không có cột `status`.**
2. **`BookingItineraryItem.activityId`** (đã implement trong `features.booking.entity`) — xác nhận `Activity` được tham chiếu bởi ID từ booking itinerary item, đúng với vai trò catalog item.
3. **`tour_package_itinerary_item.activity_id`** (ERD) — xác nhận Tour Package lắp ráp itinerary bằng cách tham chiếu `activity_templates`, KHÔNG có bảng `TourPackageDestination` link thẳng tới Destination (link 2 tầng: TourPackage → Activity → Destination).
4. **UI prototype (`03-Design/ui_prototype/`)** — **không có màn hình CRUD Activity nào.** Chỗ duy nhất gần giống ("hoạt động") trong `TourPackageDetail.tsx`/`tour-manager/data.ts` chỉ là text tự do mô tả lịch trình theo ngày (`{day, plan}` / `{time, item}`), không phải entity Activity có cấu trúc. Không dùng làm căn cứ thiết kế form.

**Vấn đề cần quyết định:** (a) Activity có cần field `status` riêng hay không (ERD không có, nhưng Destination đã có theo ADR-06 vì lý do cụ thể — không nên tự động suy diễn tương tự mà không nêu rõ lý do); (b) Activity liên kết với Destination bằng JPA FK thật hay UUID-only; (c) ai/khi nào enforce BR-54 ("chỉ dùng destination ACTIVE khi tạo reference mới") — đây chính là bài toán ADR-06 để ngỏ cho "module đang tạo reference" giải quyết, và Activity chính là module đó.

## Options Considered — Các lựa chọn đã xem xét

| Option | Mô tả | Pros | Cons |
|--------|-------|------|------|
| A | Activity đúng 100% cột ERD, không có `status`; xoá vĩnh viễn record khi không dùng nữa | Bám sát ERD tuyệt đối | Cùng vấn đề kỹ thuật đã áp dụng cho Destination (ADR-06) — nếu 1 Activity đã dùng trong `BookingItineraryItem`/`tour_package_itinerary_item` bị hard-delete, dữ liệu lịch sử sẽ mất tham chiếu (orphan FK) |
| B | Activity có `status` (ACTIVE/INACTIVE) theo suy diễn tương tự Destination, nhưng không nêu rõ đây là suy diễn (không có bằng chứng UI trực tiếp như Destination có) | Nhất quán với Destination | Nếu không ghi rõ confidence level, vi phạm nguyên tắc "không suy diễn field không có căn cứ" đã áp dụng nghiêm ngặt ở ADR-06 |
| C | Activity có `status` (ACTIVE/INACTIVE), áp dụng **bằng suy luận tường minh** từ nguyên tắc soft-delete đã dùng cho Destination (ADR-06 — bản thân đó cũng KHÔNG trích BR cụ thể, xem ADR-06 §Context) + tính nhất quán UX, đánh dấu Confidence "Trung bình" (khác Destination's "Cao" vì thiếu bằng chứng UI trực tiếp) | Tránh orphan FK khi Activity bị "xoá" sau khi đã dùng trong booking/tour package lịch sử; nhất quán trải nghiệm quản trị; minh bạch về mức độ suy diễn | Có thể phải điều chỉnh nếu sau này phát hiện field/yêu cầu khác khi có UI mockup thật |

## Decision — Quyết định

Chọn **Option C**.

## Rationale — Lý do

**Sửa lỗi trích dẫn BR (phát hiện khi viết ADR này):** bản nháp đầu của ADR này trích dẫn "BR-52" và "BR-54" (`business_rule.md`) làm căn cứ. Khi đối chiếu trực tiếp `02-Requirement/business_rule.md`, xác nhận **BR-52 thật sự là rule validate payload GPS/LBS telemetry** (device identifier, timestamp, toạ độ, battery, signal quality — SRS UC-TRK-03), hoàn toàn không liên quan tới soft-delete hay destination/activity. Đây là lỗi trích dẫn kế thừa từ ADR-06 (đã tự sửa, xem ADR-06 §Context "Sửa lỗi trích dẫn BR") — không phải mâu thuẫn dữ liệu mới. **Sửa lại:** quyết định "Activity có `status` để soft-delete" trong ADR này là **design decision suy luận theo tương tự** từ chính quyết định của ADR-06 (bản thân ADR-06 cũng đã tự sửa lại thành "không có BR trực tiếp, là design decision"), KHÔNG phải trích dẫn BR-52. Việc không có `status` trong ERD nhiều khả năng là ERD chưa cập nhật đầy đủ (tương tự trường hợp Destination), không phải chủ đích loại trừ. Khác với Destination (có UI prototype xác nhận trực tiếp 2-state), Activity không có bằng chứng UI nào — vì vậy quyết định này được đánh dấu **Confidence: Trung bình**, không phải "Cao", và sẽ được review lại nếu có mockup/prototype Activity xuất hiện sau này.

## Consequences — Hệ quả

**Positive:**
- Nhất quán vòng đời với Destination (cùng bounded context, cùng nguyên tắc soft-delete — design decision, không phải BR cụ thể, xem §Rationale), giúp Admin/Tour Manager thao tác quen tay giữa 2 màn hình.
- Tránh orphan FK khi Activity đã được dùng trong Booking/Tour Package lịch sử.
- **Hiện thực hoá quy tắc còn để ngỏ ở ADR-06** (chặn dùng destination không ACTIVE khi tạo reference mới, suy luận tương tự BR-54 — xem ADR-06 §Context): `ActivityService.create()`/`update()` (khi set/đổi `destinationId`) **PHẢI** validate `Destination.status == ACTIVE` tại thời điểm tạo/đổi reference — nếu không, trả lỗi `ACT_DESTINATION_NOT_ACTIVE` (409). Đây chính xác là "module đang tạo reference" mà ADR-06 §Consequences đã chỉ định phải tự chịu trách nhiệm.
- Activity dùng JPA `@ManyToOne` FK thật tới `Destination` (không phải UUID-only) — vì cùng bounded context "Tour Catalog Management" (ADR-06 §Consequences đã quyết định pattern này cho toàn bộ context, khác cross-context UUID-only của Booking→Identity ở ADR-02).
- Không tạo bảng `activity_status_history` riêng — cùng pattern domain event `ApplicationEventPublisher` như Destination (ADR-06 §Consequences), publish `ActivityCreated`/`ActivityUpdated`/`ActivityStatusChanged`.

**Negative (trade-offs accepted):**
- `status` là field **suy diễn, không có trong ERD, không có UI prototype xác nhận** — đánh dấu Confidence "Trung bình" trong EDS-001 §5.2, khác Destination "Cao". Nếu sau này có UI mockup thật cho Activity và không khớp (vd chỉ có nút "Xoá" thật sự, không có deactivate), cần ADR bổ sung điều chỉnh lại.
- Destination bị deactivate **không** tự động deactivate các Activity đang tham chiếu tới nó (theo đúng nguyên tắc "không cascade side-effect tự động" của ADR-06) — nghĩa là có thể tồn tại 1 Activity `status=ACTIVE` nhưng `destination.status=INACTIVE`. Đây là **gap đã biết, chấp nhận được ở MVP**: Activity đó sẽ không bị chặn khi *đọc*, nhưng Tour Package (module tiếp theo, ADR sắp viết) khi lắp ráp itinerary mới cần tự kiểm tra xuyên suốt 2 tầng (`Activity.status` VÀ `Activity.destination.status`) nếu muốn đảm bảo BR-54 hoàn chỉnh — ghi chú lại để ADR Tour Package xử lý, không phải trách nhiệm của Activity module.

**Risks:**
- Nếu domain owner xác nhận Activity không cần trạng thái riêng (vd chỉ ẩn/hiện theo Destination), sẽ cần bỏ field `status` và rework — nhưng rủi ro thấp vì Hibernate `ddl-auto:update` cho phép bỏ cột không cần migration thủ công phức tạp.
- **Rủi ro trùng lặp công việc:** một phiên làm việc khác đang đề xuất `ADR-07` (hợp nhất staff profile) cùng ngày — nếu người/nhóm đó cũng đang động tới `management/activity` hoặc bounded context "Tour Catalog Management", cần đồng bộ trước khi cả 2 ADR được Accept để tránh xung đột.

**Compliance Impact:** N/A.

**Decisions unlocked (ADR tiếp theo có thể viết):**
- ADR-09 (dự kiến): Tour Package Composition & Publish Lifecycle — dùng `tour_package_itinerary_item.activity_id → activity_templates.destination_id` (link 2 tầng đã xác nhận qua ERD), cần quyết định cách xử lý gap "Activity ACTIVE nhưng Destination INACTIVE" nêu ở trên.

---

## §AI Prompt Constraint ⭐ CASE 2.0 — BẮT BUỘC

```
Theo ADR-08:
1. Entity Activity PHẢI có field theo ERD (name, detail, destinationId FK bắt buộc) + status (ACTIVE/INACTIVE, Confidence Trung bình — xem §Consequences) — KHÔNG thêm field khác không có căn cứ.
2. destinationId PHẢI là @ManyToOne JPA FK thật tới Destination (cùng bounded context Tour Catalog Management) — KHÔNG dùng UUID-only cross-context như Booking→Identity.
3. ActivityService.create()/update() (khi set/đổi destinationId) PHẢI validate Destination.status == ACTIVE, trả lỗi ACT_DESTINATION_NOT_ACTIVE (409) nếu vi phạm — đây là cách hiện thực hoá quy tắc (suy luận tương tự BR-54, KHÔNG phải trích dẫn trực tiếp) mà ADR-06 để ngỏ.
4. Mọi endpoint dùng @PreAuthorize("hasAuthority('ACTIVITY_VIEW')") hoặc hasAuthority('ACTIVITY_MANAGE') (2 code, theo ADR-05 và convention accessControl.js) — KHÔNG hardcode hasRole().
5. KHÔNG tự động deactivate Activity khi Destination liên quan bị deactivate — không cascade side-effect tự động, khớp nguyên tắc ADR-06.
```

---
*Template version 2.0 — PrivacyOps Architecture Team — Tích hợp CASE 2.0*
*Section đánh dấu ⭐ là bổ sung mới từ CASE 2.0 methodology.*
