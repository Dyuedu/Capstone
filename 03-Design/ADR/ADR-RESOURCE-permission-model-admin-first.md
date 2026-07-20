# ADR-RESOURCE-00 — Phân quyền động cho 4 module Resource Management (Tour Guide / Transport Provider / Vehicle / Tracker) — seed ADMIN trước, cấp role thật qua runtime

**Status:** `Proposed`
**Date:** 2026-07-18
**Deciders:** GiapPQ (chờ review), Claude (AI-assisted)
**Context tags:** #resource-management #rbac #permission #tourguide #transport #vehicle #tracker #admin-first
**US References:** `UC-TM-01` (Manage Transport Provider), `UC-TRK-01` (Register Tracker Device), `UC-TRK-06` (Deactivate or Retire Tracker), `UC-OPS-04/05/06` (assignment — chỉ là downstream consumer) ⭐ *CASE 2.0*
**BR References:** `BR-65` (audit), `BR-71` (chỉ Admin/TM được ủy quyền sửa system config); `BR-SRS-50`, `BR-SRS-53` (phụ lục SRS §5.1 — quy ước tiền tố `BR-SRS-` theo `03-Design/businessflow.md` §8 Q1) ⭐ *CASE 2.0*

---

## Context — Bối cảnh

Bốn module resource management mới (scaffold rỗng, chỉ có `.gitkeep`): `management/tourguide`, `management/transportsupplier` (gồm cả vehicle), `management/gpsdevice` — cần chốt mô hình phân quyền **trước khi** viết endpoint đầu tiên.

**Tài liệu đang mâu thuẫn về "role nào sở hữu feature nào":**

| Nguồn | Nói gì |
|---|---|
| SRS UC-TM-01 + BR-SRS-50 | Transport provider / vehicle / driver do **Tour Manager** quản lý |
| SRS UC-TRK-01/06 | Tracker registry do **Admin, Tour Manager** |
| Screen req `08-tour-management-web.md` (Available Guides/Vehicles/Trackers) + `09-operation-planning-web.md` | **Tour Operator Staff** cần đọc danh sách resource khi xếp plan |
| `businessflow.md` §2 (RACI) | TM là A/R cho Destination/Activity; các registry vận hành chưa được phân định tường minh |
| Stakeholder (2026-07-18) | Tài liệu chưa đồng bộ → **tạm giao toàn bộ quyền cho Admin trước**, phân lại sau |

**Hạ tầng phân quyền động ADR-05 nay ĐÃ CHẠY THẬT trong code** (khác thời điểm ADR-05 viết, khi 3 việc tiên quyết còn BLOCKED — đã xác minh trực tiếp 2026-07-18):

1. `AuthService.generateAccessToken()` → `resolvePermissions()` → `AccountPermissionRepository.findPermissionCodesByAccountId()` — permission codes đọc **từ DB** (`account_roles ⋈ role_permissions`) tại thời điểm issue token, nhúng vào JWT claim `permissions`.
2. `JwtAuthenticationFilter` dựng authorities từ claim `permissions` → `@PreAuthorize("hasAuthority(...)")` hoạt động; `@EnableMethodSecurity` đã bật trên `SecurityConfig` (dòng 32) — đã được businessflow.md ghi nhận tại §11.6 (bản cập nhật 2026-07-18): hết là blocker.
3. **Pattern seed permission hiện hành là SQL reference file, KHÔNG còn ApplicationRunner** (cập nhật sau merge origin/dev 2026-07-18): `CatalogPermissionSeeder` (ApplicationRunner của ADR-05) đã bị **xóa khỏi code**, thay bằng `V39__catalog_role_hierarchy_permissions.sql` — INSERT với UUID cố định + `ON CONFLICT DO NOTHING` (idempotent, không ghi đè customization của admin). Ghi nhận tường minh: điều này **thay thế** ADR-05 §AI Prompt Constraint mục 3 ("KHÔNG dùng file migration SQL") — convention của team đã đổi, ADR này theo convention mới nhất trong code.
4. Admin đã có backend chỉnh grant runtime: `PUT /api/v1/admin/roles/{roleId}/permissions` (guard `ROLE_MANAGE`, xem `KTBMS-IAM-EDS-003`, còn nguyên sau merge) — lời hứa "phân quyền động" không còn nằm trên giấy.
5. Tham chiếu tương phản: V39 cấp thẳng catalog codes cho TM/OPS/ADMIN — vì ownership catalog **đã được chốt** (ADR-05/06/08/09). Với 4 module resource, ownership **chưa chốt** (bảng mâu thuẫn ở trên) → không được sao chép kiểu grant của V39.

Nghĩa là: **chi phí để trì hoãn quyết định "role nào sở hữu gì" gần bằng 0** — chỉ cần seed đúng permission code, việc gán role về sau là thao tác dữ liệu (UI admin), không phải deploy.

## Options Considered — Các lựa chọn đã xem xét

| Option | Mô tả | Pros | Cons |
|--------|-------|------|------|
| A | Hardcode `hasRole('TOUR_MANAGER')`/`hasRole('ADMIN')` theo SRS | Nhanh, không cần seeder | Ngược ADR-05; mỗi lần tài liệu chốt lại ownership phải sửa code + deploy; lặp lại sai lầm Booking (ADR-04 §Consequences) |
| B | Permission code động + seed grant ngay cho các role "dự kiến cuối" (TM manage, OPS view…) theo SRS | Không cần bước cấp quyền tay sau này | Tài liệu đang mâu thuẫn — seed theo bản nào cũng là đoán; nếu đoán sai phải thu hồi grant trên mọi môi trường (dirty data hơn là chưa cấp) |
| C | Permission code động + seed grant **chỉ cho ADMIN**; role thật (TM/OPS/…) do Admin cấp runtime qua màn Role & Permission khi ownership được chốt | Đúng chỉ đạo stakeholder; fail-safe (thiếu quyền = 403, không phải lỗ hổng); quyết định ownership trở thành quyết định dữ liệu, không phải quyết định code | TM/OPS chưa dùng được module cho tới khi admin cấp quyền + user re-login (độ trễ JWT refresh — đặc tính đã chấp nhận từ ADR-05) |

## Decision — Quyết định

Chọn **Option C**.

**8 permission code mới** (2 code/module, theo convention 1 cặp VIEW/MANAGE của catalog — xem DESTINATION-EDS-001 §9.1):

| Module | VIEW | MANAGE |
|---|---|---|
| Tour Guide | `TOURGUIDE_VIEW` | `TOURGUIDE_MANAGE` |
| Transport Provider | `TRANSPORT_PROVIDER_VIEW` | `TRANSPORT_PROVIDER_MANAGE` |
| Vehicle (+ Vehicle Type) | `VEHICLE_VIEW` | `VEHICLE_MANAGE` |
| Tracker | `TRACKER_VIEW` | `TRACKER_MANAGE` |

**Seed mặc định: cấp cả 8 code cho duy nhất role `ADMIN`** qua **SQL reference file** (nằm chung file V43 với schema của 4 registry — xem EDS-000 §6), theo đúng pattern V39: INSERT `permissions` với UUID cố định + `ON CONFLICT (code) DO NOTHING`, INSERT `role_permissions` JOIN theo `roles.code = 'ADMIN'` + `ON CONFLICT DO NOTHING` — không tạo role, không ghi đè grant có sẵn. (Không viết ApplicationRunner mới — `CatalogPermissionSeeder` đã bị xóa, xem §Context mục 3.)

**Lộ trình cấp quyền dự kiến (KHÔNG seed — chỉ để admin tham chiếu khi ownership được chốt):**

| Role | Dự kiến sẽ được cấp | Căn cứ |
|---|---|---|
| TOUR_MANAGER | cả 8 code (VIEW + MANAGE) | UC-TM-01, UC-TRK-01/06, BR-SRS-50 |
| TOUR_OPERATOR_STAFF | 4 code VIEW | Xếp plan cần đọc registry (UC-OPS-04/05/06, screen 08/09) |
| TOUR_GUIDE | `TRACKER_VIEW` | UC-TRK-04 (xem pin/tín hiệu), UC-GUI-06 (swap QR — phần swap thuộc module assignment) |

## Rationale — Lý do

Stakeholder đã chỉ đạo tường minh "tạm giao quyền cho admin trước do tài liệu chưa đồng bộ" — Option C là bản dịch trực tiếp của chỉ đạo đó sang cơ chế ADR-05 đã sẵn sàng trong code. Điểm khác biệt quan trọng so với thời điểm viết ADR-05: toàn bộ 3 việc tiên quyết (rework RolePermissionService thành DB-driven, backend role-permission UI, seeder idempotent) **đã tồn tại và chạy**, nên "phân quyền động" giờ là đường ray có sẵn, không phải lời hứa. Seed ADMIN-only là điểm bắt đầu an toàn nhất: mọi role khác fail-closed (403) cho tới khi được cấp tường minh, và việc cấp là thao tác runtime có audit (BR-65, qua `PUT /roles/{roleId}/permissions`), không cần deploy.

## Consequences — Hệ quả

**Positive:**
- 4 module resource dùng chung đúng 1 pattern phân quyền với catalog (ADR-05) — không phát sinh cơ chế mới.
- Đổi ownership sau này (TM/OPS) = thao tác UI admin + user re-login; không sửa code, không migration.
- Fail-closed: chưa cấp = 403, không có lỗ hổng âm thầm.

**Negative (trade-offs accepted):**
- Cho tới khi admin cấp quyền, TM/OPS không thấy các màn resource — FE cần ẩn menu theo permission trong JWT (đã có pattern `accessControl.js`).
- Permission mới chỉ có hiệu lực sau login/refresh token kế tiếp (độ trễ kế thừa ADR-05, đã chấp nhận).
- Bảng "lộ trình cấp quyền dự kiến" ở trên là tài liệu tham chiếu, có thể lỗi thời nếu BA chốt khác — khi chốt, cập nhật ADR này (amendment) thay vì sửa seeder.

**Risks:**
- Nếu quên chạy admin-grant trên môi trường mới sau khi ownership chốt, TM/OPS bị chặn ngoài — risk vận hành (nhìn thấy ngay qua 403), không phải risk bảo mật.
- Seed bằng SQL tay (không có Flyway) = quên chạy V43 trên một môi trường thì Admin cũng fail-closed 403 toàn bộ 4 module — dễ thấy ngay nhưng phải nhớ đưa vào checklist deploy (khác ApplicationRunner tự chạy mỗi boot). Đây là trade-off của việc theo convention V39.
- Seed SQL chạy TRƯỚC khi `RbacBootstrapRunner` tạo role trên DB trống tinh sẽ grant được 0 dòng (JOIN roles rỗng, không lỗi) — trên môi trường mới phải chạy V43 **sau** lần boot đầu tiên, ghi rõ trong EDS-000 §6.

**Compliance Impact:** ⭐ *CASE 2.0*
- Registry resource không chứa PII học sinh. `tour_guide_profiles` gắn account nhân sự nội bộ (PII nhân viên mức thấp — họ tên/SĐT trên `accounts`, đã có sẵn); không thuộc phạm vi NĐ 13/2023 dữ liệu trẻ em.

**Decisions unlocked:**
- ADR-RESOURCE-01 (Tour Guide Registry), ADR-RESOURCE-02 (Transport Provider), ADR-RESOURCE-03 (Vehicle & Vehicle Type), ADR-RESOURCE-04 (Tracker Registry) — cả 4 dùng permission code định nghĩa tại đây.

---

## §AI Prompt Constraint ⭐ CASE 2.0 — BẮT BUỘC

```
Theo ADR-RESOURCE-00:
1. Mọi endpoint của 4 module resource PHẢI dùng @PreAuthorize("hasAuthority('<CODE>')") với đúng 8 code ở §Decision — KHÔNG dùng hasRole(), KHÔNG thêm code ngoài danh sách khi chưa có ADR amendment.
2. Seed qua SQL reference file (chung V43 với schema, pattern V39__catalog_role_hierarchy_permissions.sql): INSERT permissions UUID cố định + ON CONFLICT (code) DO NOTHING; INSERT role_permissions JOIN roles.code='ADMIN' + ON CONFLICT DO NOTHING. KHÔNG viết ApplicationRunner mới (CatalogPermissionSeeder đã bị xóa — pattern cũ của ADR-05 không còn hiệu lực), KHÔNG tạo role trong SQL.
3. KHÔNG seed grant cho TOUR_MANAGER / TOUR_OPERATOR_STAFF / TOUR_GUIDE — bảng "lộ trình dự kiến" chỉ là tham chiếu cho admin cấp runtime (khác V39: catalog đã chốt ownership nên seed thẳng; resource CHƯA chốt).
4. KHÔNG sửa RbacBootstrapRunner; KHÔNG khôi phục CatalogPermissionSeeder.
5. FE ẩn/hiện menu resource theo permission codes trong JWT (pattern accessControl.js) — KHÔNG hardcode theo role.
```

---
*Template version 2.0 — PrivacyOps Architecture Team — Tích hợp CASE 2.0*
*Section đánh dấu ⭐ là bổ sung mới từ CASE 2.0 methodology.*
