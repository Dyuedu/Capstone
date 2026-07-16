# ADR-BOOKING — Catalog & anchor data completeness lifecycle and ownership

**Status:** `Proposed — chưa implement (ghi nhận 2026-07-13)`
**Date:** 2026-07-13
**Deciders:** GiapPQ, Claude (AI-assisted)
**Context tags:** #booking #catalog #destination #activity #operation-plan #data-quality #ownership

---

## Tóm tắt vấn đề

Nhiều bản ghi được tạo NHANH và THIẾU thông tin như một hệ quả phụ, cần chốt **ai / khi nào / thế nào** hoàn thiện:

1. **Destination-neo của trường** (ADR-BOOKING-student-pickup-dropoff-and-school-anchor): tạo tự động (backfill / lúc tạo trường) chỉ có tên + địa chỉ, **thiếu toạ độ** — mà toạ độ là bắt buộc cho tracking.
2. **Activity/điểm đến do sale tạo nhanh lúc tạo đề xuất**: chỉ có tên (+ điểm đến), thiếu chi tiết đối tác (SĐT, địa chỉ chuẩn, giá tham khảo, toạ độ), mô tả, thời lượng.

Ghi tạo nhanh lúc bán hàng là **cố ý** — không bắt sale điền đủ trường mới gửi được báo giá. Vấn đề không phải "cấm tạo thiếu" mà là **để lộ chỗ thiếu + gán chủ sở hữu rõ ràng** để bản ghi không mục ruỗng trong im lặng. (Người dùng cũng nhận xét: tạo activity/điểm đến vốn "lấn sân" catalog, không thuộc booking.)

## Nguyên tắc

- **Vòng đời hoàn thiện của bản ghi**: *stub* (đủ để báo giá) → *đã xác minh* (đủ trường để vận hành). Hai mốc này do **role khác nhau** làm, ở **thời điểm khác nhau** — chấp nhận được, miễn hệ thống theo dõi được khoảng trống.
- **Ai có thông tin thì người đó nhập, đúng lúc họ tự nhiên có nó.** Không bắt sale đoán toạ độ; không bắt operator suy lại ý đồ thương mại.
- **Đặt "cổng" bắt buộc đúng nơi dữ liệu thực sự cần** (op plan / tracking), không chặn ở điểm bán.

## Quyết định — quyền sở hữu

| Dữ liệu thiếu | Chủ sở hữu | Thời điểm |
|---|---|---|
| **Toạ độ bản đồ** (điểm-neo trường + điểm đến) | **Operator** (`TOUR_OPERATOR_STAFF`) | Khi chuẩn bị operation plan, **sau CONFIRMED**; **cổng cứng**: không finalize op plan nếu còn địa điểm thiếu toạ độ |
| **Chi tiết điểm đến** (liên hệ, SĐT, địa chỉ chuẩn, giá tham khảo) | **Tour Manager** (`DESTINATION_MANAGE`) | Bất đồng bộ — hàng đợi "chờ xác minh", không gắn booking cụ thể |
| **Chi tiết activity** (mô tả, thời lượng) | **Tour Manager** (`ACTIVITY_MANAGE`) | Như trên |
| **Thông tin trường của điểm-neo** (địa chỉ, liên hệ) | *Tự động* — hệ thống copy từ `School`/profile | Lúc tạo neo |

**Sale**: giữ nguyên UX tạo nhanh, tối thiểu; KHÔNG chịu trách nhiệm toạ độ hay chi tiết catalog.

## Thời điểm (timeline & cổng)

1. **Proposal (sale):** cho tạo nhanh; không bắt buộc toạ độ/chi tiết; bản ghi đánh dấu *tạm (provisional)*.
2. **Sau CONFIRMED → operation plan (operator):** hệ thống liệt kê địa điểm của chuyến còn thiếu toạ độ; operator ghim bản đồ. **Cổng cứng đặt ở finalize op plan.**
3. **Curation catalog (Tour Manager) — async:** hàng đợi điểm đến/hoạt động mới do sale tạo → bổ sung chi tiết + **gộp trùng**; độc lập với từng booking.

## Điểm nhấn

- **Toạ độ trường là dữ liệu MỘT LẦN, ổn định qua mọi chuyến** → điền một lần dùng mãi. Lý tưởng: geocode hàng loạt từ địa chỉ cho toàn bộ trường (task admin/data); nếu không, operator điền ở op plan đầu tiên dùng trường đó. Có thể geocode-thô để ghim sẵn gần đúng, operator chỉ chỉnh.
- **Trùng lặp (sale gõ "Lăng Bác" 5 kiểu)**: cần cảnh báo fuzzy-match khi tạo + bước merge trong hàng đợi Tour Manager. Nếu không catalog phình rác nhanh. Đây là lý do bản ghi tạo nhanh nên ở trạng thái *tạm* để catalog owner gộp trước khi nó lan.
- **Hoà giải "lấn sân" catalog**: giữ tiện lợi cho sale, nhưng coi bản ghi inline là **stub do booking "đặt hàng", catalog module sở hữu để hoàn thiện**.

## Cơ chế tối thiểu (khi implement)

- Cờ *trạng thái hoàn thiện* trên destination/activity (vd `PENDING_VERIFICATION` khi tạo nhanh; điểm-neo mặc định thiếu toạ độ) — **tách khỏi** `status` ACTIVE/INACTIVE (cái đó là "còn dùng không", khác "đã đủ thông tin chưa").
- **Hai worklist**: (a) Tour Manager — catalog mới chờ xác minh + nghi trùng; (b) Operator — địa điểm thiếu toạ độ của chuyến đang lên kế hoạch.
- **Cổng finalize op plan** theo điều kiện đủ toạ độ.
- Cảnh báo fuzzy-match khi sale tạo điểm đến/hoạt động mới.

## Phạm vi / phụ thuộc

- Cờ provisional + hàng đợi Tour Manager + cảnh báo trùng: **làm được ngay trong booking/catalog**.
- Cổng toạ độ + worklist operator: thuộc **module Operation Plan** (chưa tồn tại — xem ADR-BOOKING-roster-and-operation-plan). Ghi nhận để module đó hiện thực.
- Chưa implement — ADR này chỉ chốt hướng để triển khai sau.
