# ADR-05 — Dynamic Permission Enforcement cho các module Catalog Management (Destination / Activity / Tour Package)

**Status:** `Proposed`
**Date:** 2026-07-02
**Deciders:** GiapPQ (chờ review), Claude (AI-assisted)
**Context tags:** #catalog #rbac #permission #destination #activity #tourpackage #admin-configurable
**US References:** *(chưa có US chính thức cho UC-ADM-01 — xem BR References)* ⭐ *CASE 2.0*
**BR References:** `BR-51`, `BR-65`, `BR-71` ⭐ *CASE 2.0*

---

## Context — Bối cảnh

Ba module mới (Destination Management, Activity Management, Tour Package Management) ban đầu được SRS mô tả với actor sở hữu cố định theo từng màn hình (Destination = Tour Manager; Activity/Tour Package = Tour Operator Staff, Tour Manager review). Stakeholder yêu cầu thiết kế lại theo hướng **phân quyền động**: Admin phải có thể điều chỉnh vai trò nào được thao tác trên từng feature này thông qua giao diện quản trị, **không cần deploy lại code** — khớp BR-71 ("System configuration policies must only be modifiable by Admin hoặc Tour Manager được uỷ quyền, trong phạm vi cho phép").

Dự án đã có sẵn schema `roles` / `permissions` / `role_permissions` / `account_roles` (xác nhận qua `02-Requirement/erd_v0.drawio.html`, đối chiếu đúng với entity đã implement `Role`/`Permission`/`RolePermissionAssignment`/`AccountRoleAssignment` trong `com.ventourkids.features.identity.entity`), nhưng theo `KTBMS-BOOKING-EDS-001_Backend.md` §11.1, khi implement Booking, `RolePermissionService` (map tĩnh, hardcode trong code) được xác nhận là **dead code — không được gọi ở đâu**, và toàn bộ Booking controller đã "đổi hướng" dùng `@PreAuthorize("hasRole('X')")` hardcode theo role cố định (xem ADR-04 §Consequences, không lặp lại ở đây). Đây là hướng **ngược lại** với yêu cầu phân quyền động cho 3 module lần này.

**Lỗi ERD cần lưu ý:** box `role_permissions` trong `erd_v0.drawio.html` liệt kê cột `role_id`, `account_id`, `granted_at` — cột `account_id` gần như chắc chắn là **lỗi đặt tên** (phải là `permission_id`), vì quan hệ account↔role đã có bảng riêng `account_roles{account_id, role_id, assigned_at}` (đúng với `AccountRoleAssignment` đã code). ADR này lấy code hiện có (`RolePermissionAssignment{roleId, permissionId, grantedAt}`) làm nguồn đúng, ERD cần được sửa lại (ghi chú tại Phụ lục B).

## Options Considered — Các lựa chọn đã xem xét

| Option | Mô tả | Pros | Cons |
|--------|-------|------|------|
| A | Theo tiền lệ Booking: hardcode `@PreAuthorize(hasRole('X'))` per method | Đơn giản, nhất quán với module gần nhất trong codebase, 0 công việc phát sinh | Ngược lại yêu cầu "admin điều chỉnh được role"; mỗi lần đổi role phải sửa code + deploy lại |
| B | Permission-code động (`hasAuthority(code)`), nạp từ DB (`role_permissions`) vào JWT lúc login/refresh; Admin sửa `role_permissions` qua UI (UC-ADM-01, hiện chưa có backend) | Đáp ứng đúng yêu cầu; tái dùng schema đã có sẵn trong ERD; không tốn thêm DB round-trip mỗi request (permission nằm sẵn trong JWT như role hiện tại) | Cần rework `RolePermissionService`/`JwtTokenProvider` (việc tiên quyết, không nằm trong phạm vi 3 feature); permission "đông cứng" trong JWT tới khi refresh token |
| C | Check quyền real-time mỗi request (query trực tiếp `account_roles ⋈ role_permissions`, không cache vào JWT) | Admin đổi quyền có hiệu lực ngay lập tức, không cần chờ refresh token | Round-trip DB mỗi endpoint có auth check; quá mức cần thiết ở quy mô dự án (~200 trường đối tác, xem Booking EDS-000 §4.4); không có tiền lệ nào trong codebase dùng cách này |

## Decision — Quyết định

Chọn **Option B**.

## Rationale — Lý do

Option B là thay đổi tối thiểu để vừa đáp ứng đúng yêu cầu "admin điều chỉnh được role" vừa tái dùng đúng schema mà dự án đã cam kết trong ERD (`roles`/`permissions`/`role_permissions`/`account_roles`), thay vì phát minh cơ chế mới. Độ trễ (permission chỉ cập nhật sau khi user đăng nhập lại / refresh token) là đặc tính đã được chấp nhận sẵn trong codebase hiện tại — role hiện tại cũng đã được nạp vào JWT một lần lúc issue token và không re-evaluate mỗi request, nên mở rộng permission theo cùng cơ chế là lựa chọn nhất quán nhất. Lợi ích "cập nhật tức thời" của Option C không đủ bù cho chi phí round-trip DB mỗi request ở quy mô dự án này.

## Consequences — Hệ quả

**Positive:**
- Admin có thể cấp/thu hồi permission `DESTINATION_*` / `ACTIVITY_*` / `TOURPACKAGE_*` cho bất kỳ role nào qua màn hình Role & Permission (khi được xây dựng) mà không cần deploy lại.
- Thiết lập 1 pattern dùng chung cho cả 3 catalog feature (và các feature tương lai), thay vì mỗi feature tự chế cơ chế phân quyền riêng như Booking đã làm.

**Negative (trade-offs accepted):**
- Cần các việc tiên quyết **ngoài phạm vi trực tiếp của 3 feature này**, phải được flag rõ cho team trước/khi implement:
  1. Rework `RolePermissionService` để đọc `role_permissions` từ DB runtime (thay map tĩnh đã bị xác nhận là dead code ở Booking EDS-001 §11.1).
  2. Xây dựng backend CRUD cho `management/rolepermission` (UC-ADM-01, màn hình ADM-04/05) — nếu không có, admin không có cách nào thực sự sửa `role_permissions`, lời hứa "phân quyền động" chỉ tồn tại trên giấy.
  3. Seed idempotent các dòng `Permission` mới cho mỗi permission code do 3 feature này giới thiệu (dùng `ApplicationRunner`/`CommandLineRunner`, KHÔNG dùng file migration SQL — dự án không có công cụ migration tự động).
- Permission thay đổi chỉ có hiệu lực sau lần đăng nhập/refresh token kế tiếp của user bị ảnh hưởng (độ trễ tương tự role hiện tại).
- ADR này **không tự triển khai** 3 việc tiên quyết ở trên — chỉ thiết lập pattern (`hasAuthority(code)` + seed `Permission` row) mà endpoint của 3 catalog feature phải tuân theo. Việc tiên quyết là dependency liên-module cần nêu rõ trong EDS §11 Prerequisites của từng feature.

**Risks:**
- Nếu 3 việc tiên quyết trên không được xây dựng, `hasAuthority(code)` sẽ luôn fail-closed cho mọi role (JWT không mang authority nào) — đây là risk về tiến độ/triển khai (chặn go-live rõ ràng), không phải lỗ hổng bảo mật âm thầm.

**Compliance Impact:** ⭐ *CASE 2.0*
- N/A — dữ liệu catalog (destination/activity/tour package) không thuộc phạm vi GDPR/PDPA (Confidential/Internal, tương tự phân loại của Booking — xem `KTBMS-BOOKING-EDS-000` §1).

**Decisions unlocked (ADR tiếp theo có thể viết):**
- ADR-06: Destination Partner — Data Model & Lifecycle (dùng permission code `DESTINATION_*` định nghĩa tại ADR này)
- ADR-07 (Activity, khi tới lượt): Activity Catalog — Data Model & liên kết Destination
- ADR-08 (Tour Package, khi tới lượt): Tour Package Composition & Publish Lifecycle
- *(Ngoài phạm vi ADR này, cần theo dõi riêng)* ADR rework `RolePermissionService` thành DB-driven runtime lookup

---

## §AI Prompt Constraint ⭐ CASE 2.0 — BẮT BUỘC

```
Theo ADR-05:
1. PHẢI dùng @PreAuthorize("hasAuthority('<CODE>')") cho mọi endpoint của Destination/Activity/Tour Package — KHÔNG dùng hasRole('X') hardcode theo pattern Booking (ADR-04).
2. KHÔNG tạo cơ chế phân quyền mới ngoài bảng permissions/role_permissions/account_roles đã có trong com.ventourkids.features.identity.
3. Dùng ApplicationRunner/CommandLineRunner idempotent (upsert theo permissions.code) để seed Permission mặc định — KHÔNG dùng file migration SQL (dự án không có công cụ migration tự động).
4. Identity/authorities PHẢI lấy từ SecurityContext (JWT), và JWT authorities phải phản ánh đúng role_permissions từ DB tại thời điểm issue token — KHÔNG hardcode danh sách permission theo role trong code.
5. Trước khi bật hasAuthority(code) trên bất kỳ endpoint nào, PHẢI xác nhận RolePermissionService/JwtTokenProvider đã rework để đọc DB runtime (xem §Consequences Negative) — nếu chưa, ghi rõ trong EDS §11 Prerequisites là BLOCKED, không được coi như đã sẵn sàng.
```

---
*Template version 2.0 — PrivacyOps Architecture Team — Tích hợp CASE 2.0*
*Section đánh dấu ⭐ là bổ sung mới từ CASE 2.0 methodology.*
