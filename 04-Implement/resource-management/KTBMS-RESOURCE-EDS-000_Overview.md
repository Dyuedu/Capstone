# KTBMS-RESOURCE-EDS-000 — Resource Management Overview (Tour Guide / Transport Provider / Vehicle / Tracker)

| Field                 | Value                                                                                                                                                                                                 |
| --------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Document ID** | `KTBMS-RESOURCE-EDS-000`                                                                                                                                                                            |
| **Version**     | `2.0` — đối chiếu code 2026-07-29                                                                                                                                                                |
| **Date**        | `2026-07-29`                                                                                                                                                                                        |
| **Status**      | Approved — reconciled to code                                                                                                                                                                        |

> ## ⚠ HIỆN TRẠNG CODE (2026-07-29) — 2 điểm cần sửa
> - **Seed permission KHÔNG qua `ResourcePermissionSeeder` (class này KHÔNG tồn tại) và cũng KHÔNG qua SQL riêng.** Thực tế: permission resource codes (`TOURGUIDE_/TRANSPORT_PROVIDER_/VEHICLE_/TRACKER_ VIEW|MANAGE`) khai báo trong **`PermissionCatalog`** (metadata) + gán role qua **`RbacBootstrapRunner.ROLE_GRANTS`** (Java, `identity.config`). Post-pull `RbacBootstrapRunner` **merge additive** default grants vào role (không xoá tuỳ biến admin). Bỏ mọi tham chiếu "ResourcePermissionSeeder"/"seed qua SQL V39".
> - **Không còn "admin-first" thuần:** `TOUR_OPERATOR_STAFF` NAY được cấp `TOURGUIDE_MANAGE` (2026-07-24), `VEHICLE_MANAGE`, `TRACKER_MANAGE` (V46) để **tự đăng ký** HDV/xe/tracker ngoài biên chế công ty. Cập nhật Authorization Matrix §3 (operator có MANAGE, không chỉ ADMIN).
> - **TrackerStatus** thực tế có **5 giá trị**: `AVAILABLE, IN_USE, MAINTENANCE, LOST, RETIRED` — `IN_USE` **có tồn tại** (khác EDS-004 §cũ). Xem EDS-004 v2.0.
> Phần còn lại (CRUD + activate/deactivate cho guide/vehicle/provider; `PATCH /trackers/{id}/status`; permission codes; error prefix `TGD_/TSP_/VHC_/TRK_`) đã khớp code. `@EnableMethodSecurity` đã bật; `ddl-auto: none`.
| **Applies to**  | `05-Development/ventourkid-api`                                                                                                                                                                     |
| **ADRs**        | `ADR-RESOURCE-00` (permission admin-first), `ADR-RESOURCE-01` (Tour Guide), `ADR-RESOURCE-02` (Transport Provider), `ADR-RESOURCE-03` (Vehicle & Vehicle Type), `ADR-RESOURCE-04` (Tracker) |
| **Children**    | `KTBMS-RESOURCE-EDS-001..004`, `KTBMS-RESOURCE-TDD-000..004`                                                                                                                                      |

> Tài liệu dùng chung cho 4 feature resource management. Nguyên tắc chọn nguồn khi tài liệu lệch nhau (theo chỉ đạo stakeholder 2026-07-18): **businessflow.md → ADR mới nhất → code `ventourkid-api` → ERD v1 → 04-Implement → SRS/screen-req cũ**.

---

## 1. Phạm vi & Vị trí trong roadmap

4 module này là **registry tài nguyên** (master data) của nhánh "phân bổ tài nguyên" trong GĐ Prep (businessflow §11.3 — các node `GDA`/`VEH`/`TRK` ⬜). Chúng phải có **trước** khi Operation Plan core (đã giao GiapPQ) làm phần gán (`operation_tour_guides`, `operation_vehicles`, `vehicle_tracker_assignments`, `student_tracker_assignment`).

| Feature                    | Package (scaffold có sẵn, rỗng) | Bảng                                   | Trả lời câu hỏi                                    |
| -------------------------- | ---------------------------------- | --------------------------------------- | ------------------------------------------------------ |
| Manage Tour Guide          | `management/tourguide`           | `tour_guide_profiles` (mở rộng)     | Công ty có những HDV nào, ai đang hoạt động    |
| Manage Transport Provider  | `management/transportsupplier`   | `transport_providers` (mới)          | Đối tác nhà xe nào còn hợp tác                 |
| Manage Transport (Vehicle) | `management/transportsupplier`   | `vehicle_types` + `vehicles` (mới) | Xe nào, loại gì, bao nhiêu chỗ, của nhà xe nào |
| Manage Tracker             | `management/gpsdevice`           | `trackers` (mới)                     | Thiết bị GPS/LBS nào sẵn sàng gán                |

**KHÔNG thuộc phạm vi** (thuộc Operation Plan core / tracking / consent): gán resource vào chuyến, lịch bận HDV (BR-33), tài xế theo chuyến, capacity check lúc gán (BR-32), telemetry/pin/tín hiệu (UC-TRK-03/04), tracker cá nhân + ủy quyền (BR-28, F3), swap QR hiện trường (UC-GUI-06 — chỉ dùng lookup `device_code` từ đây).

### 1.1 Hợp đồng giao diện ĐÓNG BĂNG cho các module sau (kiểu F1 — businessflow §11.2)

| #  | Nội dung đóng băng                                                                                                                                                                                   | Consumer                                                                   |
| -- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| R1 | `tour_guide_profiles.id` (UUID) + enum `ACTIVE/INACTIVE`; gán HDV phải check ACTIVE tại thời điểm gán                                                                                         | `operation_tour_guides`                                                  |
| R2 | `transport_providers.id`, `vehicles.id`, `vehicle_types.id` (UUID) + enum `ACTIVE/INACTIVE`; `vehicle_types.capacity` là căn cứ BR-32; gán xe phải check vehicle ACTIVE + provider ACTIVE | `operation_vehicles`, validator READY                                    |
| R3 | `trackers.id` + `device_code` (≡ QR) + enum `AVAILABLE/MAINTENANCE/LOST/RETIRED`; gán phải check AVAILABLE **và** không có assignment mở; IN_USE không tồn tại trong registry      | `vehicle_tracker_assignments`, `student_tracker_assignment`, UC-GUI-06 |
| R4 | 8 permission code (§3) + error code prefix (§4) + tên domain event (§5)                                                                                                                              | FE, module assignment                                                      |

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Ref       | Loại                     | Nội dung                                                     | Thực thi tại                                             | ADR                |
| --------- | ------------------------- | ------------------------------------------------------------- | ---------------------------------------------------------- | ------------------ |
| UC-TM-01  | UC                        | Manage Transport Provider (provider + vehicles)               | EDS-002, EDS-003                                           | ADR-RESOURCE-02/03 |
| UC-TRK-01 | UC                        | Register Tracker Device                                       | EDS-004                                                    | ADR-RESOURCE-04    |
| UC-TRK-06 | UC                        | Deactivate or Retire Tracker                                  | EDS-004                                                    | ADR-RESOURCE-04    |
| UC-OPS-05 | UC                        | Assign Tour Guide (downstream — cần danh bạ HDV)           | EDS-001 (registry), phần gán ngoài phạm vi             | ADR-RESOURCE-01    |
| *(gap)* | UC                        | SRS không có UC "Manage Tour Guide" riêng                  | ghi nhận tại ADR-RESOURCE-01 §Context                   | ADR-RESOURCE-01    |
| BR-32     | BR (`business_rule.md`) | Capacity xe ≥ sĩ số + provider status khi gán             | dữ liệu nguồn tại EDS-003; check tại assignment       | ADR-RESOURCE-03    |
| BR-65     | BR                        | Audit log thao tác nhạy cảm                                | domain events §5 + auditlog subscriber (tương lai)      | tất cả           |
| BR-71     | BR                        | Config chỉ Admin/TM ủy quyền                               | permission model §3                                       | ADR-RESOURCE-00    |
| BR-SRS-50 | BR phụ lục SRS          | Provider/vehicle/driver do Tour Manager quản lý             | grant runtime (chưa seed) — §3                          | ADR-RESOURCE-00    |
| BR-SRS-53 | BR phụ lục SRS          | Chỉ provider/vehicle active được gán                     | status 2-state + check tại assignment                     | ADR-RESOURCE-02/03 |
| G10       | Gate businessflow §5     | Tracker cá nhân: thiết bị AVAILABLE + consent + TM duyệt | registry cấp trạng thái AVAILABLE; gate tại assignment | ADR-RESOURCE-04    |

---

## 3. Authorization Matrix (ADR-RESOURCE-00 — admin-first)

Cơ chế: `@PreAuthorize("hasAuthority('<CODE>'))` — permission codes nằm trong JWT, đọc từ DB (`account_roles ⋈ role_permissions`) lúc issue token. **Seed/merge grant: `RbacBootstrapRunner`** (`identity.config`, ApplicationRunner, merge additive default grants; metadata ở `PermissionCatalog`) — KHÔNG phải `ResourcePermissionSeeder` (không tồn tại).

| Permission code               | ADMIN (seed mặc định) | TOUR_MANAGER | TOUR_OPERATOR_STAFF | TOUR_GUIDE | Khác |
| ----------------------------- | ------------------------ | ------------ | ------------------- | ---------- | ----- |
| `TOURGUIDE_VIEW`            | ✅ seed                  | ⏳ runtime   | ⏳ runtime          | —         | —    |
| `TOURGUIDE_MANAGE`          | ✅ seed                  | ⏳ runtime   | —                  | —         | —    |
| `TRANSPORT_PROVIDER_VIEW`   | ✅ seed                  | ⏳ runtime   | ⏳ runtime          | —         | —    |
| `TRANSPORT_PROVIDER_MANAGE` | ✅ seed                  | ⏳ runtime   | —                  | —         | —    |
| `VEHICLE_VIEW`              | ✅ seed                  | ⏳ runtime   | ⏳ runtime          | —         | —    |
| `VEHICLE_MANAGE`            | ✅ seed                  | ⏳ runtime   | —                  | —         | —    |
| `TRACKER_VIEW`              | ✅ seed                  | ⏳ runtime   | ⏳ runtime          | ⏳ runtime | —    |
| `TRACKER_MANAGE`            | ✅ seed                  | ⏳ runtime   | —                  | —         | —    |

> ⏳ runtime = **KHÔNG seed**. Khi BA chốt ownership, Admin cấp qua màn Role & Permission (`PUT /api/v1/admin/roles/{roleId}/permissions`, guard `ROLE_MANAGE`); hiệu lực sau login/refresh token kế tiếp. Đây chính là yêu cầu "phân quyền động, tạm giao Admin trước".

---

## 4. Error Codes (format `AppException(code, message, HttpStatus)` — SCREAMING_SNAKE_CASE)

| Prefix   | Module                 |
| -------- | ---------------------- |
| `TGD_` | Tour Guide             |
| `TSP_` | Transport Provider     |
| `VHC_` | Vehicle & Vehicle Type |
| `TRK_` | Tracker                |

| Code                                               | HTTP | Khi nào                                              |
| -------------------------------------------------- | ---- | ----------------------------------------------------- |
| `TGD_GUIDE_NOT_FOUND`                            | 404  | id không tồn tại                                   |
| `TGD_ACCOUNT_NOT_FOUND`                          | 404  | tạo profile cho account không tồn tại             |
| `TGD_ACCOUNT_NOT_TOUR_GUIDE`                     | 422  | account chưa có role TOUR_GUIDE                     |
| `TGD_PROFILE_ALREADY_EXISTS`                     | 409  | account đã có profile                              |
| `TGD_ALREADY_ACTIVE` / `TGD_ALREADY_INACTIVE`  | 409  | transition thừa                                      |
| `TGD_VALIDATION_FAILED`                          | 400  | bean validation                                       |
| `TGD_ACCESS_DENIED`                              | 403* | thiếu permission                                     |
| `TSP_PROVIDER_NOT_FOUND`                         | 404  | id không tồn tại                                   |
| `TSP_ALREADY_ACTIVE` / `TSP_ALREADY_INACTIVE`  | 409  | transition thừa                                      |
| `TSP_VALIDATION_FAILED`                          | 400  | bean validation                                       |
| `TSP_ACCESS_DENIED`                              | 403* | thiếu permission                                     |
| `VHC_VEHICLE_NOT_FOUND` / `VHC_TYPE_NOT_FOUND` | 404  | id không tồn tại                                   |
| `VHC_PLATE_DUPLICATE`                            | 409  | plate_number trùng (sau chuẩn hóa)                 |
| `VHC_TYPE_NAME_DUPLICATE`                        | 409  | tên loại xe trùng                                  |
| `VHC_PROVIDER_NOT_ACTIVE`                        | 422  | tạo xe dưới provider INACTIVE                      |
| `VHC_ALREADY_ACTIVE` / `VHC_ALREADY_INACTIVE`  | 409  | transition thừa                                      |
| `VHC_VALIDATION_FAILED`                          | 400  | bean validation (capacity ≤ 0…)                     |
| `VHC_ACCESS_DENIED`                              | 403* | thiếu permission                                     |
| `TRK_DEVICE_NOT_FOUND`                           | 404  | id / device_code không tồn tại                     |
| `TRK_DEVICE_CODE_DUPLICATE`                      | 409  | device_code trùng                                    |
| `TRK_INVALID_STATUS_TRANSITION`                  | 409  | transition ngoài state machine (kể cả từ RETIRED) |
| `TRK_REASON_REQUIRED`                            | 400  | chuyển LOST/RETIRED thiếu reason                    |
| `TRK_VALIDATION_FAILED`                          | 400  | bean validation                                       |
| `TRK_ACCESS_DENIED`                              | 403* | thiếu permission                                     |

\* Convention `GlobalExceptionHandler` hiện tại: 401/403/500 map về HTTP 200 với `status` trong body (businessflow §10 mục 11 — F5 chưa chốt lại; tài liệu này theo hiện trạng code, nếu F5 đổi thì đổi tập trung, không đổi từng module).

---

## 5. Domain Event Catalog (ApplicationEventPublisher — pattern Destination, KHÔNG bảng history riêng)

| Event                                                   | Payload tối thiểu                                              | Khi nào                 |
| ------------------------------------------------------- | ---------------------------------------------------------------- | ------------------------ |
| `TourGuideRegisteredEvent`                            | guideProfileId, accountId, guideCode, actorAccountId, occurredAt | tạo profile             |
| `TourGuideStatusChangedEvent`                         | guideProfileId, fromStatus, toStatus, actorAccountId             | activate/deactivate      |
| `TransportProviderCreated/Updated/StatusChangedEvent` | providerId, (from/to nếu status), actorAccountId                | CRUD + lifecycle         |
| `VehicleCreated/Updated/StatusChangedEvent`           | vehicleId, plateNumber, (from/to), actorAccountId                | CRUD + lifecycle         |
| `VehicleTypeCreated/UpdatedEvent`                     | vehicleTypeId, actorAccountId                                    | CRUD (không có status) |
| `TrackerRegisteredEvent`                              | trackerId, deviceCode, actorAccountId                            | đăng ký thiết bị    |
| `TrackerStatusChangedEvent`                           | trackerId, fromStatus, toStatus,**reason**, actorAccountId | mọi transition (BR-65)  |

Subscriber audit log dùng chung (`management/auditlog`) xử lý khi module đó được xây — hiện tại event chỉ cần được publish đúng payload (test bằng ArgumentCaptor).

---

## 6. Data Structure — SQL tay dùng chung (ddl-auto: none)

> File đề xuất: `database/sql-reference/V38__resource_management_registries.sql` (V37 là số mới nhất tại 2026-07-18 — **kiểm tra lại trước khi commit**, team từng trùng V-number giữa các workstream). Idempotent, chạy tay trên dev DB rồi RESTART BE.

```sql
-- V38 — Resource Management registries (ADR-RESOURCE-01..04). Idempotent.

-- 1. Tour Guide: mở rộng bảng có sẵn từ V5 (ADR-RESOURCE-01, ERD v1)
CREATE SEQUENCE IF NOT EXISTS tour_guide_code_seq START 1;
ALTER TABLE tour_guide_profiles
    ADD COLUMN IF NOT EXISTS guide_code  VARCHAR(20),
    ADD COLUMN IF NOT EXISTS license_url VARCHAR(500),
    ADD COLUMN IF NOT EXISTS status      VARCHAR(20) NOT NULL DEFAULT 'ACTIVE';
-- Backfill guide_code cho row cũ (V5 seed) trước khi siết NOT NULL/UNIQUE:
UPDATE tour_guide_profiles
   SET guide_code = 'TG-' || LPAD(nextval('tour_guide_code_seq')::text, 4, '0')
 WHERE guide_code IS NULL;
ALTER TABLE tour_guide_profiles ALTER COLUMN guide_code SET NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS ux_tour_guide_profiles_guide_code ON tour_guide_profiles (guide_code);
-- LƯU Ý cho auth dev (gap provisioning): nếu sau này auto-provision profile khi gán role,
-- PHẢI sinh guide_code qua sequence này — cột NOT NULL sẽ chặn insert thiếu code.

-- 2. Transport Provider (ADR-RESOURCE-02 — box ERD "transport_provider", chuẩn hóa số nhiều)
CREATE TABLE IF NOT EXISTS transport_providers (
    id                       UUID PRIMARY KEY,
    name                     VARCHAR(200) NOT NULL,
    contact_person_full_name VARCHAR(200),
    contact_person_gender    VARCHAR(10),
    contact                  VARCHAR(200),
    address                  VARCHAR(500),
    status                   VARCHAR(20)  NOT NULL DEFAULT 'ACTIVE',
    created_at               TIMESTAMPTZ  NOT NULL,
    updated_at               TIMESTAMPTZ  NOT NULL
);

-- 3. Vehicle Type + Vehicle (ADR-RESOURCE-03)
CREATE TABLE IF NOT EXISTS vehicle_types (
    id                 UUID PRIMARY KEY,
    name               VARCHAR(100) NOT NULL UNIQUE,
    capacity           INT          NOT NULL CHECK (capacity > 0),
    last_updated_price NUMERIC(14, 2),
    created_at         TIMESTAMPTZ  NOT NULL,
    updated_at         TIMESTAMPTZ  NOT NULL
);

CREATE TABLE IF NOT EXISTS vehicles (
    id              UUID PRIMARY KEY,
    plate_number    VARCHAR(20)  NOT NULL UNIQUE,
    vehicle_type_id UUID         NOT NULL REFERENCES vehicle_types (id),
    provider_id     UUID         NOT NULL REFERENCES transport_providers (id),
    status          VARCHAR(20)  NOT NULL DEFAULT 'ACTIVE',
    created_at      TIMESTAMPTZ  NOT NULL,
    updated_at      TIMESTAMPTZ  NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_vehicles_provider ON vehicles (provider_id);
CREATE INDEX IF NOT EXISTS idx_vehicles_type     ON vehicles (vehicle_type_id);

-- 4. Tracker (ADR-RESOURCE-04 — ERD v1 tối giản)
CREATE TABLE IF NOT EXISTS trackers (
    id          UUID PRIMARY KEY,
    device_code VARCHAR(50) NOT NULL UNIQUE,
    status      VARCHAR(20) NOT NULL DEFAULT 'AVAILABLE',
    created_at  TIMESTAMPTZ NOT NULL,
    updated_at  TIMESTAMPTZ NOT NULL
);
```

Permission seed/merge đi qua **`RbacBootstrapRunner`** (Java, `identity.config` — merge additive default grants; metadata `PermissionCatalog`). *(`ResourcePermissionSeeder` không tồn tại — xem banner đầu tài liệu.)*

---

## 7. Quy ước chung cho 4 EDS con

- Entity: `@Entity` thường, `@Id UUID`, `@PrePersist/@PreUpdate` timestamps, manual getters/setters (không Lombok `@Data`); constructor injection; `ApiResponse<T>` wrapper; `AppException` cho business error.
- Controller: `@PreAuthorize("hasAuthority(...)")` per endpoint; `actorAccountId` lấy từ `authentication.getName()` (JWT subject) — pattern `DestinationController`.
- Status change qua endpoint riêng (`/activate`, `/deactivate`, tracker: `/status`) — KHÔNG qua PATCH update chung.
- Không endpoint DELETE ở cả 4 module.
- List endpoint: filter `?status=&keyword=`, search đẩy xuống repository query (không filter in-memory).

---

*EDS-000 Overview v1.0 — Resource Management, tạo 2026-07-18, hiện thực hóa ADR-RESOURCE-00..04.*
