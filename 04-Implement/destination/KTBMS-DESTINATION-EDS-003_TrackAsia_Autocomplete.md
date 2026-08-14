# KTBMS-DESTINATION-EDS-003 — Map Autocomplete for Tour Manager Destination Creation

| Field | Value |
|-------|-------|
| **Document ID** | `KTBMS-DESTINATION-EDS-003` |
| **Version** | `2.0` |
| **Date** | `2026-07-29` |
| **Status** | `Reconciled to code — provider đổi TrackAsia → Map4D` |

> ## ⚠ HIỆN TRẠNG CODE (2026-07-29) — nhà cung cấp bản đồ đã đổi
> Tài liệu này viết cho **TrackAsia** Place API, nhưng code FE thực tế dùng **Map4D** (`05-Development/ventourkid-web/src/features/destination/api/map4dApi.js` + test). "TrackAsia" **không xuất hiện ở đâu** trong code (FE lẫn BE). Thay mọi chỗ "TrackAsia" ở dưới bằng **Map4D**:
> - FE gọi Map4D autocomplete + place details → fill `address`, `latitude`, `longitude` vào form tạo/sửa destination.
> - **Backend KHÔNG geocode và KHÔNG có endpoint autocomplete** — chỉ nhận payload (`CreateDestinationRequest` có `address`/`latitude`/`longitude`) và lưu bảng `destinations` (đúng như mô tả). Đây là tích hợp **FE-only**.
> - API key/env: khoá Map4D cấu hình phía Vite env của FE (không phải TrackAsia).
> Phần còn lại (backend chỉ lưu toạ độ, không geocode) vẫn đúng.
| **Document Owner** | `DuyHV` |
| **Author** | `Codex — Engineering Assistant` |
| **Reviewed by** | `[ ] Pending` |
| **DPO Sign-off** | `N/A — Internal destination catalog, no student/parent PII` |
| **Approved by** | `[ ] Pending` |
| **Last Review** | `2026-07-15` |
| **Based on EDS** | `v2.0` |

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-07-15 | Codex — Engineering Assistant | Tạo tài liệu lần đầu cho TrackAsia autocomplete khi Tour Manager tạo destination |

---

## 1. Tổng quan Module

| Field | Value |
|-------|-------|
| **Module Name** | `Destination Partner Management — TrackAsia Assisted Create/Edit` |
| **Bounded Context** | `Tour Management & Operation Governance` |
| **Data Classification** | `Internal` |
| **Compliance Scope** | `N/A for PII; security/audit scope via RBAC` |
| **Upstream Dependencies** | `TrackAsia Place API`, `Vite runtime env`, `Authentication/RBAC` |
| **Downstream Consumers** | `Activity Management`, `Tour Package Management`, `Public tour package display` |

Mục tiêu: khi **Tour Manager** tạo/cập nhật destination partner, màn hình quản lý hỗ trợ tìm địa điểm bằng TrackAsia autocomplete; khi chọn gợi ý, hệ thống gọi TrackAsia Place Details để lấy `formatted_address`, `geometry.location.lat`, `geometry.location.lng`, rồi tự fill `address`, `latitude`, `longitude` vào form.

Backend không geocode. Backend chỉ nhận payload đã được frontend fill và lưu vào bảng `destinations`.

## 2. Ma trận Truy vết

| Requirement ID | Loại | Mô tả yêu cầu | Thành phần Code | Compliance Target | ADR liên quan |
|----------------|------|---------------|-----------------|-------------------|---------------|
| `UC-TM-02` | SRS | Tour Manager quản lý destination partner: create, update, deactivate, review | `DestinationController`, `DestinationDetailPage.jsx` | RBAC | `ADR-DESTINATION-TRACKASIA` |
| `BR-51` | SRS BR | Destination partners/activities/venue rules/capacity được quản lý bởi Tour Manager | `@PreAuthorize("hasAuthority('DESTINATION_MANAGE')")`, role permission UI | Least privilege | `ADR-DESTINATION-TRACKASIA` |
| `BR-52` | SRS BR | Destination đã dùng trong lịch sử nên deactivate thay vì hard-delete | `PATCH /destinations/{id}/deactivate` | Audit/history preservation | `ADR-06`, `ADR-DESTINATION-TRACKASIA` |
| `BR-54` | SRS BR | Chỉ destination ACTIVE được dùng trong tour package mới | `TourPackageServiceImpl` validates activity/destination usable | Catalog consistency | `ADR-09` |
| `TrackAsia / Map Provider` | SRS external actor | Cung cấp geolocation/position data cho hiển thị và tracking | `trackAsiaApi.js`, `env.trackAsiaApiKey` | External integration governance | `ADR-DESTINATION-TRACKASIA` |

Ghi chú: `traceability_matrix.md` hiện map `UC-TM-02` với `BR-65` audit logging, trong khi SRS chi tiết của UC-TM-02 liệt kê `BR-51`, `BR-52`, `BR-54`. Tài liệu này dùng cả hai: authorization/audit là cross-cutting, còn ownership/lifecycle đến từ SRS UC chi tiết.

## 3. Architecture Decision Records

### ADR-DESTINATION-TRACKASIA — Frontend TrackAsia integration for destination coordinates

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Date** | `2026-07-15` |
| **Supersedes** | `None` |

Quyết định: frontend gọi trực tiếp TrackAsia Place Autocomplete và Place Details bằng runtime/browser key; backend không gọi TrackAsia trong phase này. Chi tiết ở `03-Design/ADR/ADR-DESTINATION-trackasia-autocomplete.md`.

## 4. Non-Functional Requirements & SLA

| Category | Requirement | Target SLA | Measurement Method |
|----------|-------------|------------|--------------------|
| UX latency | Autocomplete debounce | `350ms` sau lần nhập cuối | Component test with fake timers |
| API result size | Số gợi ý mỗi request | `<= 5` predictions | Unit test `trackAsiaApi.autocompletePlaces` |
| Resilience | TrackAsia lỗi hoặc thiếu key | Form vẫn nhập thủ công được | RTL integration test |
| Security | Create/update destination | Chỉ actor có `DESTINATION_MANAGE` | Backend/web route test |
| Data validation | Latitude/longitude ranges | lat `[-90, 90]`, lng `[-180, 180]` | zod + backend validation extension |

## 5. Static Modeling

### 5.1. Component/Class Diagram

```plantuml
@startuml Destination_TrackAsia_Static
skinparam classAttributeIconSize 0
skinparam backgroundColor #FAFAFA

class DestinationDetailPage {
  - placeQuery: string
  - placeSuggestions: Prediction[]
  - placeLoading: boolean
  - placeError: string
  + applyTrackAsiaPlace(prediction)
  + onSubmit(values)
}

class trackAsiaApi {
  + autocompletePlaces(input, options): Promise<Prediction[]>
  + getPlaceDetail(placeId, options): Promise<PlaceDetail>
}

class env {
  + trackAsiaApiKey: string?
}

class DestinationController {
  + create(req, authentication)
  + update(id, req, authentication)
}

class DestinationServiceImpl {
  + create(req, actorAccountId)
  + update(id, req, actorAccountId)
}

entity Destination {
  id: UUID
  name: String
  address: String?
  latitude: Double?
  longitude: Double?
  status: DestinationStatus
}

DestinationDetailPage --> trackAsiaApi : autocomplete/details
trackAsiaApi --> env : reads key
DestinationDetailPage --> DestinationController : POST/PATCH payload
DestinationController --> DestinationServiceImpl
DestinationServiceImpl --> Destination
@enduml
```

### 5.2. Data Structure

PostgreSQL table: `destinations`.

| Field | Java Type | DB Column | Source |
|-------|-----------|-----------|--------|
| `name` | `String` | `destination_name` | Form or TrackAsia detail/prediction name |
| `address` | `String` | `address` | TrackAsia `formatted_address` fallback prediction description |
| `latitude` | `Double` | `latitude` | TrackAsia `geometry.location.lat` |
| `longitude` | `Double` | `longitude` | TrackAsia `geometry.location.lng` |
| `status` | `DestinationStatus` | `status` | Backend default `ACTIVE`; lifecycle endpoints |

No new migration is required because the current entity and schema already include `address`, `latitude`, `longitude`.

## 6. Dynamic Modeling

### 6.1. Sequence Diagram — Happy Path

```plantuml
@startuml Destination_TrackAsia_HappyPath
skinparam sequenceArrowThickness 2
skinparam backgroundColor #FAFAFA

actor "Tour Manager" as TM
participant "DestinationDetailPage" as Page
participant "trackAsiaApi.js" as TAClient
participant "TrackAsia Place API" as TrackAsia
participant "DestinationController" as Ctrl
participant "DestinationServiceImpl" as Service
database "PostgreSQL" as DB

TM -> Page : Type place keyword
Page -> Page : debounce 350ms\nignore if length < 2
Page -> TAClient : autocompletePlaces(keyword, AbortSignal)
TAClient -> TrackAsia : GET /autocomplete/json?input=&size=5&key=
TrackAsia --> TAClient : predictions[]
TAClient --> Page : suggestions
TM -> Page : Select prediction
Page -> TAClient : getPlaceDetail(place_id)
TAClient -> TrackAsia : GET /details/json?place_id=&key=
TrackAsia --> TAClient : result.geometry.location
TAClient --> Page : detail
Page -> Page : setValue(name/address/latitude/longitude)
TM -> Page : Submit destination
Page -> Ctrl : POST /api/v1/destinations\n{name,address,latitude,longitude,...}
Ctrl -> Ctrl : hasAuthority('DESTINATION_MANAGE')
Ctrl -> Service : create(req, actorAccountId)
Service -> DB : INSERT destinations
DB --> Service : saved row
Service --> Ctrl : DestinationResponse
Ctrl --> Page : 201 Created
Page --> TM : Toast success + navigate detail
@enduml
```

### 6.2. Failure/Alternative Paths

| Case | Expected Behavior |
|------|-------------------|
| Keyword length `< 2` | Không gọi TrackAsia, clear suggestions |
| User tiếp tục gõ nhanh | Abort request cũ bằng `AbortController` |
| Missing API key | Hiển thị lỗi tại field tìm kiếm/toast; form vẫn nhập thủ công được |
| TrackAsia `ZERO_RESULTS` | Hiển thị empty suggestions, không block submit |
| Prediction thiếu `place_id` | Không gọi details, không mutate form |
| Details thiếu location | Fill name/address nếu có; không tự bịa tọa độ |
| Actor thiếu `DESTINATION_MANAGE` | Search input disabled trên create/edit; backend trả 403 nếu gọi API trực tiếp |

## 7. Domain Event Catalog

Không thêm event mới. Flow vẫn dùng event hiện tại của destination nếu có:

- `DestinationCreated`
- `DestinationUpdated`
- `DestinationStatusChanged`

TrackAsia autocomplete không tạo audit/domain event vì chưa thay đổi business state cho tới khi form submit.

## 8. Interface Specification

### 8.1. Frontend API Client

File: `05-Development/ventourkid-web/src/features/destination/api/trackAsiaApi.js`.

```js
autocompletePlaces(input, { signal, size = 5 })
getPlaceDetail(placeId, { signal })
```

Base URL:

```text
https://maps.track-asia.com/api/v2/place
```

Parameters:

| Function | Endpoint | Required Params | Notes |
|----------|----------|-----------------|-------|
| `autocompletePlaces` | `/autocomplete/json` | `input`, `key` | `size=5`, `new_admin=true`, `include_old_admin=true` |
| `getPlaceDetail` | `/details/json` | `place_id`, `key` | `new_admin=true`, `include_old_admin=true` |

### 8.2. Runtime Env

File: `05-Development/ventourkid-web/src/core/config/env.js`.

Resolution order:

```text
window.__ENV__.TRACKASIA_API_KEY
window.__ENV__.WEB_TRACKASIA_API_KEY
window.__ENV__.VITE_TRACKASIA_API_KEY
import.meta.env.VITE_TRACKASIA_API_KEY
import.meta.env.WEB_TRACKASIA_API_KEY
import.meta.env.TRACKASIA_API_KEY
```

Docker runtime injection:

```text
05-Development/ventourkid-web/docker-entrypoint.sh
05-Development/ventourkid-web/public/env-config.js
```

## 9. API Specification

Backend endpoints remain unchanged:

| Method | Path | Permission | Purpose |
|--------|------|------------|---------|
| `POST` | `/api/v1/destinations` | `DESTINATION_MANAGE` | Create destination with optional TrackAsia-derived coordinates |
| `PATCH` | `/api/v1/destinations/{id}` | `DESTINATION_MANAGE` | Update destination fields |
| `GET` | `/api/v1/destinations` | `DESTINATION_VIEW` | List destinations for management/package selection |
| `GET` | `/api/v1/destinations/{id}` | `DESTINATION_VIEW` | View detail |
| `PATCH` | `/api/v1/destinations/{id}/activate` | `DESTINATION_MANAGE` | Reactivate |
| `PATCH` | `/api/v1/destinations/{id}/deactivate` | `DESTINATION_MANAGE` | Soft deactivate |

Payload example:

```json
{
  "name": "Bao Tang Dan Toc Hoc Viet Nam",
  "contactFullName": null,
  "phone": null,
  "email": null,
  "address": "Duong Nguyen Van Huyen, Quan Cau Giay, Ha Noi",
  "lastUpdatedPrice": null,
  "latitude": 21.0405,
  "longitude": 105.7983
}
```

## 10. Bảng mã lỗi

| Code/Source | Meaning | UI Handling |
|-------------|---------|-------------|
| `DST_VALIDATION_FAILED` | Backend DTO validation failed | Toast/field errors, do not navigate |
| `DST_DESTINATION_NOT_FOUND` | Destination id not found | Toast + return list |
| `403 Forbidden` | Missing `DESTINATION_MANAGE`/`DESTINATION_VIEW` | AccessRoute block or toast |
| `TRACKASIA_KEY_MISSING` | `env.trackAsiaApiKey` empty | Show "Thieu VITE_TRACKASIA_API_KEY", allow manual form |
| `TRACKASIA_NETWORK_ERROR` | Fetch failed or non-OK response | Show error, allow manual form |
| `TRACKASIA_PROVIDER_ERROR` | TrackAsia status not `OK`/`ZERO_RESULTS` | Show provider error |

## 11. Quy trình Triển khai

1. Confirm role permission on UI/DB:
   - `TOUR_MANAGER`: `DESTINATION_VIEW`, `DESTINATION_MANAGE`, `ACTIVITY_VIEW`, `ACTIVITY_MANAGE`, `TOURPACKAGE_VIEW`, `TOURPACKAGE_MANAGE`.
   - `TOUR_OPERATOR_STAFF`: `DESTINATION_VIEW`, `ACTIVITY_VIEW`, `TOURPACKAGE_VIEW`, `TOURPACKAGE_MANAGE`.
2. Configure `.env` or deployment env:
   - `VITE_TRACKASIA_API_KEY=<browser key>`.
3. Ensure web runtime exposes the key through `env-config.js` in container deployments.
4. In `DestinationDetailPage`, enable autocomplete only when user has `DESTINATION_MANAGE`.
5. On prediction select, call details endpoint and fill `name`, `address`, `latitude`, `longitude`.
6. Submit existing destination API payload.
7. Verify create/edit/list with Tour Manager login.

## 12. Rollback & Incident Runbook

| Incident | Immediate Action | Rollback |
|----------|------------------|----------|
| TrackAsia outage | Tell users to enter destination manually | Disable/ignore search UI; backend unaffected |
| Wrong coordinates saved | Tour Manager edits destination manually | Update destination record via UI/API |
| Key leaked/abused | Rotate TrackAsia key and restrict domain | Update `.env`/deployment secret, redeploy web |
| Browser CORS/provider API change | Disable autocomplete temporarily | Keep manual destination create flow |

## 13. Kịch bản Kiểm thử Chi tiết

Covered in `KTBMS-DESTINATION-TDD-003_TrackAsia_Autocomplete.md`.

## 14. Phương pháp Xác minh

| Verification | Command/Method |
|--------------|----------------|
| Backend compile | `cd 05-Development/ventourkid-api && ./mvnw -q -DskipTests compile` |
| Frontend build | `cd 05-Development/ventourkid-web && npm run build` |
| Manual happy path | Login Tour Manager → `/management/destinations/new` → search place → select → verify lat/lng filled → save |
| Authorization | Login Tour Operator Staff → verify no create route access unless `DESTINATION_MANAGE` is granted |

## 15. API Verification Samples

```bash
curl -X POST "$API_BASE/api/v1/destinations" \
  -H "Authorization: Bearer $TM_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Bao Tang Dan Toc Hoc Viet Nam",
    "address": "Duong Nguyen Van Huyen, Quan Cau Giay, Ha Noi",
    "latitude": 21.0405,
    "longitude": 105.7983
  }'
```

## 16. Bảng tổng hợp phân quyền

| Actor/Role | Destination List | Create Destination | Edit Destination | Activate/Deactivate | Use TrackAsia Search |
|------------|------------------|--------------------|------------------|---------------------|----------------------|
| `TOUR_MANAGER` | `DESTINATION_VIEW` | `DESTINATION_MANAGE` | `DESTINATION_MANAGE` | `DESTINATION_MANAGE` | Yes |
| `ADMIN` | `DESTINATION_VIEW` | `DESTINATION_MANAGE` | `DESTINATION_MANAGE` | `DESTINATION_MANAGE` | Yes |
| `TOUR_OPERATOR_STAFF` | `DESTINATION_VIEW` | No by default | No by default | No by default | No by default |
| `SALES_STAFF` | Optional/configured | No by default | No by default | No by default | No by default |

## 17. AI Prompt Constraints

```
1. Implement destination TrackAsia autocomplete in the React management form, not in backend geocoding.
2. Use existing env resolution and do not hardcode TrackAsia key in source.
3. Never send student, parent, roster, booking, phone hash, medical or attendance data to TrackAsia.
4. Keep backend authorization permission-based: DESTINATION_MANAGE for mutations, DESTINATION_VIEW for reads.
5. Selecting a TrackAsia prediction must call place details before filling coordinates.
6. TrackAsia failure must degrade to manual destination entry.
```

---

*EDS-003 v1.0 — TrackAsia-assisted destination creation for Tour Manager.*
