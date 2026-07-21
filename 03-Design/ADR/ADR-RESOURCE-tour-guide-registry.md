# ADR-RESOURCE-01 — Tour Guide Registry: mở rộng `tour_guide_profiles` theo ERD v1, không chờ ADR-07

**Status:** `Proposed`
**Date:** 2026-07-18
**Deciders:** GiapPQ (chờ review), Claude (AI-assisted)
**Context tags:** #resource-management #tourguide #identity #data-model #erd-conflict #provisioning-gap
**US References:** *(SRS KHÔNG có UC "Manage Tour Guide" riêng — gap đã biết; downstream: `UC-OPS-05` Assign Tour Guide, screen `08-tour-management-web.md` "Available Guides")* ⭐ *CASE 2.0*
**BR References:** `BR-33` (HDV không trùng lịch — thuộc module assignment, KHÔNG thuộc registry này), `BR-65` (audit) ⭐ *CASE 2.0*

---

## Context — Bối cảnh

Muốn xếp HDV vào chuyến (UC-OPS-05, bảng `operation_tour_guides` trong ERD v1 — thuộc Operation Plan core đã giao GiapPQ), hệ thống phải có trước một **danh bạ HDV** trả lời được: công ty đang có những HDV nào, ai đang hoạt động, hồ sơ (thẻ HDV) ở đâu. SRS **không có UC quản lý HDV riêng** (Epic 11 chỉ có transport/destination partner) — đây là gap requirement; nhu cầu được xác nhận gián tiếp qua UC-OPS-05 + màn "Available Guides… qualifications" (screen 08 §140/148) + chính sự tồn tại của box `tour_guide_profiles` trong ERD v1.

Hiện trạng 3 nguồn:

1. **ERD v1 (`02-Requirement/erd_v1.drawio.html`, mới nhất)** — box `tour_guide_profiles`: `id, account_id, guide_code, license_url, status, created_at, updated_at`. Vẫn vẽ **bảng riêng theo role** (cùng kiểu `teacher_profiles` có thêm `status/verified_at`).
2. **Code (`ventourkid-api`)** — bảng `tour_guide_profiles` đã tồn tại từ `V5` nhưng **trần trụi** (`id, account_id, created_at, updated_at`); entity `TourGuideProfile` là scaffold chưa ai dùng (khảo sát ADR-07 §Context vẫn đúng đến 2026-07-18).
3. **ADR-07 (Proposed, 2026-07-02)** — đề xuất gộp 6 bảng profile theo role thành 1 `staff_profiles` chung. **Chưa được Accept, chưa implement**, và ERD v1 (ra sau) vẫn vẽ bảng theo role — tức nguồn mới nhất đi ngược đề xuất đó.

**Phân xử mâu thuẫn ADR-07 vs ERD v1** (theo nguyên tắc ưu tiên tài liệu mới nhất + code): feature này bám **ERD v1 + bảng hiện có trong DB** — mở rộng `tour_guide_profiles`, không tạo `staff_profiles`. ADR-07 giữ nguyên trạng thái Proposed; nếu sau này được Accept, chi phí hợp nhất của module này đã được khoanh vùng (1 repository + 1 service, không lan sang bảng assignment vì assignment chỉ giữ `tour_guide_id` UUID).

**Gap provisioning đã biết** (đã ghi nhận với auth dev): gán role `TOUR_GUIDE` cho account (hoặc duyệt đăng ký) **không** tự tạo dòng profile → account có role nhưng không có `tour_guide_profiles` row. Registry này phải sống chung với gap đó chứ không được giả định "có role là có profile".

## Options Considered — Các lựa chọn đã xem xét

| Option | Mô tả | Pros | Cons |
|--------|-------|------|------|
| A | Chờ ADR-07 Accept, xây trên `staff_profiles` chung | Không phải hợp nhất về sau | Block feature vô thời hạn theo 1 ADR Proposed mà ERD mới nhất đi ngược; ADR-07 tự ghi cần BA chốt staff_code/status trước |
| B | Tạo bảng mới `tour_guides` tách khỏi identity (registry thuần resource) | Bounded context sạch | Trùng dữ liệu với `tour_guide_profiles` có sẵn; ERD v1 không có bảng này; 2 nơi cùng trả lời "ai là HDV" |
| C | Mở rộng `tour_guide_profiles` hiện có đúng theo ERD v1 (`guide_code, license_url, status`) + tầng management CRUD ở `management/tourguide`; profile row do module này tạo tường minh (find-account → create profile) | Khớp ERD mới nhất + DB thật; vá luôn provisioning gap trong phạm vi HDV; 0 bảng mới | Entity `TourGuideProfile` thuộc package `identity` — module management thao tác chéo package (chấp nhận: cùng 1 monolith, xem Rationale) |

## Decision — Quyết định

Chọn **Option C**.

1. **Bảng**: giữ `tour_guide_profiles`, thêm 3 cột theo ERD v1: `guide_code VARCHAR(20) UNIQUE NOT NULL`, `license_url VARCHAR(500) NULL`, `status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE'` (SQL tay — `ddl-auto:none`).
2. **Đăng ký HDV là hành động tường minh của người quản trị** (permission `TOURGUIDE_MANAGE`, tạm thời là Admin theo ADR-RESOURCE-00): chọn account đã có role `TOUR_GUIDE` nhưng chưa có profile → hệ thống tạo profile + sinh `guide_code`. KHÔNG auto-create khi gán role (đó là domain identity — giữ nguyên gap cho auth dev xử lý tổng thể).
3. **`guide_code`**: sinh tự động dạng `TG-0001` từ PostgreSQL sequence `tour_guide_code_seq` — không nhập tay (tránh câu hỏi format lặp lại kiểu ADR-07 staff_code).
4. **`status`**: 2 giá trị `ACTIVE ⇄ INACTIVE` (pattern ADR-06). "HDV đang bận chuyến" KHÔNG phải status của registry — đó là dữ liệu assignment (BR-33), suy ra từ `operation_tour_guides`.
5. **Ranh giới**: registry KHÔNG biết gì về plan/nhóm/lịch. Module assignment (Operation Plan core) khi gán HDV phải tự check `status = ACTIVE` tại thời điểm gán (cùng nguyên tắc phân định trách nhiệm ADR-06 §Consequences).

## Rationale — Lý do

ERD v1 là nguồn mới nhất và trùng khớp với DB thật (bảng đã tồn tại, chỉ thiếu cột) — mở rộng nó là con đường ngắn nhất không tạo nợ. Chọn tạo-profile-tường-minh thay vì auto-provision vì (a) đây đúng là nghiệp vụ "đăng ký HDV vào danh bạ công ty" chứ không phải side-effect kỹ thuật của việc gán role, (b) không dẫm lên phạm vi identity mà auth dev đang giữ (gap provisioning là vấn đề chung của mọi profile, sửa một chỗ trong module HDV không giải quyết gốc). `guide_code` sinh máy từ sequence vì mọi giá trị nhập tay đều đòi quy tắc format + xử lý trùng — đúng loại câu hỏi đã khiến ADR-07 kẹt ở "cần BA xác nhận".

## Consequences — Hệ quả

**Positive:**
- Có danh bạ HDV phục vụ UC-OPS-05 mà không thêm bảng mới; provisioning gap được vá cục bộ cho HDV theo cách có kiểm soát.
- `operation_tour_guides.tour_guide_id` (F1 tương lai) có nguồn tham chiếu ổn định ngay từ giờ — interface đóng băng: `tour_guide_profiles.id` (UUID) + enum `ACTIVE/INACTIVE`.

**Negative (trade-offs accepted):**
- Module `management/tourguide` import entity/repository từ `features/identity` (cross-package trong cùng monolith). Chấp nhận vì tách bảng mới còn tệ hơn (dữ liệu trùng); nếu ADR-07 được Accept sau này, điểm chạm đã gom về 1 service.
- `license_url` là URL thuần (nhập link hoặc để trống) — luồng upload scan thẻ HDV lên S3 (presigned URL, pattern hợp đồng) để phase sau; ghi nhận gap.
- Màn "qualifications, language capabilities" (screen 08) KHÔNG được model hóa — không có cột nào trong ERD v1 xác nhận; ghi nhận gap đã biết (cùng cách ADR-06 xử lý capacity/safetyRules).

**Risks:**
- Nếu auth dev sau này auto-provision profile khi gán role, có thể sinh profile thiếu `guide_code` (NULL) → vi phạm NOT NULL. Giảm rủi ro: ràng buộc NOT NULL + UNIQUE ngay từ SQL, và ghi chú tường minh trong V43 để auth dev thấy khi đụng bảng.

**Compliance Impact:** ⭐ *CASE 2.0*
- PII nhân viên nội bộ mức thấp (họ tên/SĐT nằm ở `accounts`, không copy sang profile). Không thuộc phạm vi NĐ 13/2023 dữ liệu trẻ em.

**Decisions unlocked:**
- Operation Plan core có thể định nghĩa `operation_tour_guides.tour_guide_id → tour_guide_profiles.id` (UUID thô cross-context theo ADR-02 pattern).

---

## §AI Prompt Constraint ⭐ CASE 2.0 — BẮT BUỘC

```
Theo ADR-RESOURCE-01:
1. KHÔNG tạo bảng mới cho HDV — mở rộng tour_guide_profiles (V5) thêm đúng 3 cột guide_code/license_url/status theo ERD v1, bằng SQL tay idempotent (ddl-auto:none).
2. KHÔNG implement ADR-07 (staff_profiles) trong phạm vi feature này; KHÔNG xóa/đổi tên 6 bảng profile theo role.
3. guide_code PHẢI sinh từ sequence tour_guide_code_seq dạng TG-%04d — KHÔNG cho nhập tay, KHÔNG dùng UUID/random.
4. Tạo profile CHỈ qua endpoint quản trị (TOURGUIDE_MANAGE) trên account có role TOUR_GUIDE và chưa có profile — KHÔNG auto-create khi gán role, KHÔNG tự gán role TOUR_GUIDE cho account.
5. status CHỈ có ACTIVE/INACTIVE; "đang bận chuyến" là dữ liệu assignment, KHÔNG thêm trạng thái BUSY/ON_TOUR vào registry.
6. Registry KHÔNG kiểm tra lịch/plan khi deactivate — module assignment tự check ACTIVE tại thời điểm gán (pattern ADR-06).
7. Phân quyền theo ADR-RESOURCE-00: hasAuthority('TOURGUIDE_VIEW'/'TOURGUIDE_MANAGE'), seed grant chỉ cho ADMIN.
```

---
*Template version 2.0 — PrivacyOps Architecture Team — Tích hợp CASE 2.0*
*Section đánh dấu ⭐ là bổ sung mới từ CASE 2.0 methodology.*
