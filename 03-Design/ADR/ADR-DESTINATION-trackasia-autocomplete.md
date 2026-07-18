# ADR-DESTINATION-TRACKASIA — TrackAsia autocomplete for Tour Manager destination creation

**Status:** `Accepted`
**Date:** 2026-07-15
**Deciders:** DuyHV, Codex
**Context tags:** #destination #tour-manager #trackasia #geocoding #rbac
**US References:** `UC-TM-02`, `UC-OPS-15`
**BR References:** `BR-51`, `BR-52`, `BR-54`, `BR-65`

---

## Context — Bối cảnh

Theo SRS, `UC-TM-02 Manage Destination Partner` có **Primary Actor** là `Tour Manager`; chức năng này tạo, cập nhật, deactivate và review destination partners, activities, venue constraints và partner status. SRS cũng định nghĩa TrackAsia/Map Provider là external map service cung cấp map display, route visualization, geolocation và position data.

Trong code hiện tại:

- Backend dùng Spring Boot, Spring Security method authorization, JPA/Hibernate và PostgreSQL.
- Frontend dùng React/Vite, `react-hook-form`, `zod`, `lucide-react`, runtime env qua `window.__ENV__`.
- `destinations` đã có `address`, `latitude`, `longitude`; backend chỉ validate/lưu dữ liệu nhận từ request.
- Route tạo destination đang được guard bằng `DESTINATION_MANAGE`; danh sách/chi tiết bằng `DESTINATION_VIEW`.

Vấn đề cần giải quyết: khi Tour Manager tạo destination, hệ thống cần hỗ trợ nhập địa điểm bằng autocomplete và tự điền tọa độ thay vì bắt nhập latitude/longitude thủ công.

## Options Considered — Các lựa chọn đã xem xét

| Option | Mô tả | Pros | Cons |
|--------|-------|------|------|
| A | Frontend gọi trực tiếp TrackAsia autocomplete/details bằng key runtime `VITE_TRACKASIA_API_KEY` | Nhanh, ít thay đổi backend, khớp Vite/browser map integration, không lưu cache địa điểm ngoài DB chính | Browser key lộ trên client; cần giới hạn domain/rate limit ở TrackAsia console nếu có |
| B | Backend proxy `/api/v1/integrations/trackasia/*` gọi TrackAsia, frontend chỉ gọi backend | Che key tốt hơn, có thể rate-limit/audit tập trung | Tăng backend scope, cần thêm client HTTP, retry/circuit breaker, cache và test integration |
| C | Không autocomplete, cho Tour Manager nhập tọa độ thủ công | Ít thay đổi nhất | UX kém, dễ nhập sai tọa độ, không tận dụng TrackAsia đã có trong SRS/env |

## Decision — Quyết định

Chọn **Option A** cho giai đoạn hiện tại: frontend gọi trực tiếp TrackAsia Place Autocomplete và Place Details, sau đó gửi `name`, `address`, `latitude`, `longitude` vào API destination hiện có.

Backend không gọi TrackAsia ở phase này; backend tiếp tục là nguồn lưu trữ chính và enforce RBAC qua `DESTINATION_MANAGE`.

## Rationale — Lý do

- TrackAsia key hiện đang tồn tại theo dạng `VITE_TRACKASIA_API_KEY`, nghĩa là đã được thiết kế để đọc ở frontend build/runtime.
- Autocomplete là tương tác UI tức thời, phù hợp xử lý ở React với debounce và abort request.
- Backend đã có DTO và entity cho tọa độ; không cần đổi schema.
- Tách trách nhiệm rõ: TrackAsia chỉ hỗ trợ gợi ý/lấy tọa độ; `DestinationService` vẫn quyết định dữ liệu nào được lưu.

## Consequences — Hệ quả

**Positive:**
- Tour Manager nhập địa điểm nhanh hơn và ít sai tọa độ.
- Tour Operator Staff khi tạo tour package có thể dùng destination đã có tọa độ chuẩn.
- Không cần migration DB vì `latitude`/`longitude` đã tồn tại.

**Negative (trade-offs accepted):**
- TrackAsia API key xuất hiện ở client bundle/runtime. Key phải được xem là browser public key và nên được restrict theo domain/referrer nếu TrackAsia hỗ trợ.
- Nếu TrackAsia lỗi hoặc hết quota, Tour Manager vẫn phải có fallback nhập tên/địa chỉ thủ công.

**Risks:**
- Cấu trúc response TrackAsia thay đổi có thể làm không fill được `geometry.location`.
- Prediction không có `place_id` phải bị bỏ qua hoặc không gọi details.
- Tọa độ trả về có thể sai lệch; UI không được coi tọa độ là dữ liệu safety-critical tuyệt đối.

**Compliance Impact:**
- Destination partner address và tọa độ là dữ liệu nội bộ doanh nghiệp, không phải student PII.
- Không gửi dữ liệu học sinh/phụ huynh lên TrackAsia trong flow này.
- Không lưu TrackAsia raw response; chỉ lưu các field nghiệp vụ cần thiết vào `destinations`.

**Decisions unlocked:**
- Có thể viết ADR backend proxy TrackAsia riêng nếu cần che key, rate limit tập trung hoặc audit external integration.

---

## §AI Prompt Constraint

```
Theo ADR-DESTINATION-TRACKASIA:
1. Chỉ Tour Manager/Admin hoặc actor có DESTINATION_MANAGE được tạo/cập nhật destination; không hardcode role ở controller, dùng hasAuthority.
2. TrackAsia autocomplete/details được gọi ở frontend bằng runtime env TRACKASIA_API_KEY/WEB_TRACKASIA_API_KEY/VITE_TRACKASIA_API_KEY; backend không gọi TrackAsia trong phase này.
3. Khi user chọn prediction, phải gọi place details để lấy geometry.location rồi fill latitude/longitude; không tự suy đoán tọa độ từ text.
4. Nếu TrackAsia lỗi/thiếu key/zero results, form vẫn cho nhập destination thủ công và không được block submit hợp lệ.
5. Không gửi dữ liệu học sinh, phụ huynh, booking roster hoặc PII nào sang TrackAsia trong flow tạo destination.
6. Backend chỉ lưu name/address/latitude/longitude sau khi DTO validation pass; status lifecycle vẫn qua activate/deactivate riêng.
```

---

*Template version 2.0 — adapted for VentourKids destination management.*
