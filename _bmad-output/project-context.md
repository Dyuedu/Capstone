---
project_name: 'VentourKids'
user_name: 'Duy'
date: '2026-06-24'
status: 'complete'
document_purpose: 'Implementation guardrails for EDS, TDD/Test Spec, Story, and Dev Agent'
source_artifacts:
  - '_bmad-output/planning-artifacts/prds/prd-VentourKids-2026-06-24/prd.md'
  - '_bmad-output/planning-artifacts/architecture/ventourkids-architecture.md'
  - '_bmad-output/planning-artifacts/architecture/ventourkids-adrs.md'
  - '_bmad-output/planning-artifacts/architecture/ventourkids-api-boundary.md'
  - '_bmad-output/planning-artifacts/architecture/ventourkids-data-boundary.md'
  - '_bmad-output/planning-artifacts/ux/ventourkids-ux-spec.md'
  - '_bmad-output/planning-artifacts/ux/ventourkids-screen-inventory.md'
  - '_bmad-output/planning-artifacts/ux/ventourkids-critical-flows.md'
---

# Project Context for AI Agents - VentourKids

Tài liệu này là context chuẩn cho các bước **EDS**, **Test Spec**, **Story**, và **Dev Agent**. Mục tiêu là khóa những gì agent **không được tự suy đoán**: stack, folder structure, API/security convention, business constraints, data safety, và readiness rules trước khi implement.

---

## 1. Current Tech Stack

### 1.1 Confirmed codebase stack

- **Backend:** `05-Development/ventourkid-api`
  - Java 17
  - Spring Boot `3.5.15`
  - Spring Web
  - Spring Security
  - Spring Data JPA
  - Spring Data Redis
  - Spring Validation
  - Spring OAuth2 Client
  - PostgreSQL driver
  - Flyway
  - JJWT `0.12.6`
  - springdoc OpenAPI `2.8.5`
  - SendGrid Java `4.10.3`

- **Web:** `05-Development/ventourkid-web`
  - React
  - Vite
  - Axios
  - Zustand
  - React Router DOM
  - React Hook Form
  - Zod

- **Mobile:** `05-Development/ventourkid-mobile`
  - Flutter
  - Dart SDK `^3.10.0`
  - Dio `^5.9.2`
  - GoRouter `^17.3.0`
  - Riverpod `flutter_riverpod ^2.6.1`
  - flutter_secure_storage
  - Freezed / json_serializable toolchain is expected by project rules, but actual usage should be confirmed per feature module

- **AI / Media Worker:** planned in architecture as `photo-ai-worker` using Python + InsightFace 512D.
  - Current workspace này chưa thể hiện đầy đủ worker code như backend/web/mobile.

### 1.2 Database and infrastructure

- **Primary relational database:** PostgreSQL
- **Cache / token control / ephemeral sync coordination:** Redis 7
- **Schema migration:** Flyway
- **Object storage:** architecture assumes Cloudinary hoặc S3-compatible object storage
- **Realtime / livestream integration:** LiveKit (demo-limited / policy-controlled)
- **GPS/LBS integration:** MQTT/HTTPS ingestion adapters
- **Notification integration:** FCM / email gateway
- **OTP / SMS:** self-hosted hoặc configurable SMS adapter, currently residual-risk/demo-limited

### 1.3 Deployment shape

- Web, API, DB, Redis, and supporting services are expected to be Docker-friendly.
- Project context cũ và architecture đều yêu cầu đồng bộ `Dockerfile`, `docker-compose.yml`, env, và startup scripts khi thay đổi runtime dependencies.

---

## 2. Actual Folder Structure

### 2.1 Top-level relevant areas

- `05-Development/ventourkid-api` - Spring Boot backend
- `05-Development/ventourkid-web` - React/Vite web app
- `05-Development/ventourkid-mobile` - Flutter mobile app
- `_bmad-output/` - BMAD planning artifacts and generated context
- `_bmad-output/planning-artifacts/prds/` - validated PRD
- `_bmad-output/planning-artifacts/ux/` - UX planning artifacts
- `_bmad-output/planning-artifacts/architecture/` - architecture artifacts

### 2.2 Backend structure observed

- Base package: `com.ventourkids`
- Domain packages currently present under `features/`:
  - `aiassistant`
  - `attendance`
  - `booking`
  - `consent`
  - `document`
  - `identity`
  - `incident`
  - `livestream`
  - `media`
  - `notification`
  - `offline`
  - `profile`
  - `roster`
  - `tour`
  - `tracking`
- Supporting packages:
  - `config`
  - `common`
  - `security`
  - `integration`

### 2.3 Web structure observed

- `src/core/` - network and storage primitives
- `src/features/` - feature-first organization
- Existing feature folders include:
  - `ai-assistant`
  - `attendance`
  - `auth`
  - `booking`
  - `consent`
  - `dashboard`
  - `document`
  - `identity`
  - `incident`
  - `legal`
  - `livestream`
  - `marketing`
  - `media`
  - `notification`
  - `profile`
  - `roster`
  - `school`
  - `tour`
  - `tracking`

### 2.4 Mobile structure observed

- `lib/core/` - config, network, permission, error, storage-like primitives
- `lib/features/` - feature-first organization
- Existing feature folders include:
  - `ai-assistant`
  - `attendance`
  - `auth`
  - `child-linking`
  - `consent`
  - `document`
  - `guide`
  - `identity`
  - `incident`
  - `livestream`
  - `media`
  - `notification`
  - `offline-sync`
  - `offline_sync`
  - `parent`
  - `profile`
  - `teacher`
  - `tour`
  - `tracking`

**Important note:** `offline-sync` và `offline_sync` cùng tồn tại ở mobile. EDS và Story phải khóa naming chuẩn trước khi Dev Agent thêm code mới.

---

## 3. Backend Conventions

### 3.1 Package / module convention

- Backend đang đi theo **feature/domain package** dưới `com.ventourkids.features.*`.
- Shared concerns đặt dưới `common`, `config`, `security`, `integration`.
- Khi thêm feature mới, ưu tiên giữ đúng shape feature package thay vì đẩy logic vào `common`.
- Các module mới phải map về boundary đã được chốt trong architecture:
  - `auth/rbac`
  - `school`
  - `booking/contract`
  - `roster/student`
  - `parent-linking`
  - `consent`
  - `document`
  - `face-attendance`
  - `operation-planning`
  - `field-operation`
  - `tracking`
  - `tracker-device`
  - `incident`
  - `media`
  - `livestream metadata`
  - `notification`
  - `audit`
  - `policy/configuration`
  - `report/archive`

### 3.2 Controller / Service / Repository pattern

- Existing backend code follows Spring layered design.
- Controllers should remain thin:
  - accept request DTO
  - call service
  - return API wrapper
- Services own business logic and authorization-aware orchestration.
- Repositories own persistence only.
- **Do not put business rule branching into controllers.**

### 3.3 DTO / request / response convention

- Request DTOs exist under feature DTO packages, e.g. `features.identity.dto.RegisterRequest`.
- Request DTOs use **Jakarta Validation** annotations and sometimes custom validators.
- API should not expose JPA entities directly.
- Every new endpoint in EDS must declare:
  - request DTO
  - response DTO
  - validation rules
  - auth scope
  - error codes

### 3.4 ApiResponse convention

- Backend currently uses `common/api/ApiResponse.java`.
- Controllers already return `ApiResponse.success(...)`.
- New endpoints should keep using the **same response envelope convention** unless EDS explicitly changes the contract.
- Do **not** mix raw entity responses and wrapped responses in the same feature area.

### 3.5 Error / exception convention

- Backend uses `AppException` with explicit error code strings, e.g. auth flows.
- `common/exception/ErrorResponse.java` exists.
- New business errors must be mapped through the existing error response pattern.
- **Do not invent ad-hoc error body shapes.**
- **Do not invent new error codes outside EDS.**

### 3.6 Validation convention

- Request validation uses `jakarta.validation`.
- Custom validators already exist, e.g. phone/password validation.
- Validation logic must live in DTO validation or dedicated validator classes, not be duplicated in controllers and clients.

### 3.7 Security / JWT convention

- Security config exists at `config/security/SecurityConfig.java`.
- JWT provider exists at `security/jwt/JwtTokenProvider.java`.
- Current backend uses:
  - access token
  - refresh token
  - HttpOnly cookie path for web
  - bearer token path for clients when applicable
- Cookie settings in auth controller/security flow indicate:
  - `HttpOnly`
  - `SameSite=Strict`
  - conditional secure flag
- Web client currently refreshes via `/v1/auth/refresh`.
- New auth-sensitive endpoints must not bypass the established token lifecycle.

### 3.8 RBAC convention

- `RolePermissionService` exists and maps role permissions centrally.
- Role/permission logic is not allowed to drift into UI-only assumptions.
- EDS must define:
  - authorization matrix
  - role-scoped action
  - masked/limited data visibility
- Dev Agent must **not** change authorization rule outside EDS.

### 3.9 Audit logging convention

- Architecture requires audit logging for:
  - auth
  - consent changes
  - attendance override
  - tracker replacement
  - incident lifecycle
  - media/livestream decisions
  - policy changes
  - sensitive data access
- Even if full audit implementation is partial today, **safety-critical and sensitive flows must be designed with audit hooks from the start**.
- Story/EDS must explicitly call out audit events.

### 3.10 Migration convention

- Flyway is enabled.
- Existing migration naming pattern: `V#__description.sql`
- All DB contract changes must be defined in EDS before migration creation.
- **Do not change DB schema ad hoc during Dev Agent implementation.**

---

## 4. Frontend and Mobile Conventions

### 4.1 Web conventions

- Feature-first structure under `src/features`.
- Shared network/storage primitives under `src/core`.
- Axios client exists in `src/core/network/axiosClient.js`.
- Auth/session state exists in `src/features/auth/store/authStore.js`.
- Storage helpers exist under `src/core/storage/*`.

#### Web state management

- Zustand is used for auth/session store.
- React Query is the preferred pattern for server-state fetching/caching per project rules, even if current code surface is still partial.

#### Web API client convention

- Central Axios client with interceptors.
- Refresh token retry path already exists.
- Session cleanup redirects to `/login` when refresh fails.
- New API hooks/clients should extend this central client, not create raw duplicated fetch logic.

#### Web route / screen convention

- Screen-level UI is page-first under features.
- Role-based UI must be enforced in routing and data loading, but backend remains source of truth.

### 4.2 Mobile conventions

- Flutter + Riverpod + GoRouter stack is confirmed.
- `core/network/dio_client.dart` and `core/network/api_exception.dart` exist.
- Mobile auth/login UI exists under feature presentation.
- Mobile features follow feature folders with presentation/data/domain layering intent, though some modules are still skeletal.

#### Mobile state management

- Riverpod is the expected standard.
- Dev Agent should not introduce another state management library.

#### Mobile API client convention

- Use central Dio client.
- Preserve shared auth refresh behavior.
- Preserve `ApiException` mapping.

#### Mobile route / screen convention

- Use GoRouter for navigation.
- Role-based screen exposure must follow PRD + UX scope:
  - Parent: monitoring/linking/document/media review
  - Teacher/School Supervisor: supervision/enrollment/headcount
  - Tour Guide: field operations/incident/tracker/media upload

### 4.3 Role-based UI convention

- UI may hide inaccessible actions, but **backend authorization remains mandatory**.
- Sensitive flows must have role-based rendering and data masking:
  - consent
  - face enrollment
  - selected-student location
  - incident evidence
  - media/livestream control
  - audit logs
  - offline sync traces if they reveal sensitive operational state

---

## 5. Testing Conventions

### 5.1 Current testing frameworks

- **Backend:** Spring Boot Test, JUnit 5, Spring Security Test
- **Web:** package scan does not yet show active test files in current workspace snapshot
- **Mobile:** `flutter_test` with existing feature/viewmodel tests under `test/features/...`

### 5.2 Unit test conventions

- Backend:
  - use JUnit 5
  - use Mockito only for external dependencies
  - keep service logic testable without controller wiring when possible
- Mobile:
  - prefer `flutter_test`
  - Riverpod state should be tested around providers/viewmodels, not only widget snapshots
- Web:
  - project rules expect Vitest + RTL style, but current visible test footprint is minimal; EDS/Test Spec should define expected test location before Dev Agent proceeds

### 5.3 Integration test conventions

- Backend integration tests should cover:
  - auth/session lifecycle
  - role-protected endpoints
  - persistence + migration assumptions
  - security-sensitive flow boundaries
- Security test is required for:
  - forbidden role access
  - masked vs full data visibility
  - refresh/logout/session invalidation

### 5.4 Naming conventions for tests

- Backend Java tests: `*Test.java`
- Mobile Dart tests: mirror feature path, end with `_test.dart`
- Web tests, when added, should mirror feature path and use `.test` or `.spec` consistently

### 5.5 Test data rules

- **Never use real PII in tests**
  - no real CCCD
  - no real phone numbers of people
  - no real student records
  - no real parent document uploads
- Use synthetic IDs and clearly fake names.

### 5.6 Red Gate evidence format

Before Dev Agent implementation on any **critical story**, a Red Gate evidence block must exist in Story or linked artifact:

- `Story ID`
- `EDS status`
- `Test Spec status`
- `Authorization reviewed`
- `Sensitive data reviewed`
- `DB impact reviewed`
- `API contract frozen`
- `Result: PASS | BLOCKED`
- `Blocking reasons` if not pass

If Red Gate is absent or blocked, **do not implement**.

---

## 6. Data Safety Constraints

- Không log PII.
- Không expose JPA entity trực tiếp qua API.
- Không hardcode secret, token secret, device secret, storage key, email provider key.
- Không tự tạo endpoint ngoài EDS.
- Không tự đổi service contract ngoài EDS.
- Không tự đổi authorization rule ngoài EDS.
- Không tự bịa error code.
- Không tự bypass `ApiResponse` / error wrapper pattern.
- Không tự mở quyền xem selected-student location, incident evidence, audit logs, consent evidence.

---

## 7. VentourKids-Specific Business Constraints

- School-led booking: Parent không tự book seat.
- School Representative là actor xác nhận booking phía trường.
- QR attendance out of scope.
- Attendance dùng **face attendance support + manual headcount**.
- Group/vehicle GPS/LBS là lớp tracking mặc định.
- Selected individual tracker chỉ dùng cho học sinh cần giám sát cao hơn, có lý do vận hành và consent.
- Sensitive data gồm:
  - CCCD / fallback identifiers
  - parent documents
  - consent records
  - face data
  - GPS/LBS telemetry
  - media
  - livestream metadata / recordings
  - incident evidence
  - audit logs
- Safety-critical flows phải có:
  - authorization rõ
  - audit logging
  - data masking đúng role
  - offline / sync-state handling nếu là field operation
- VentourKids hỗ trợ safety operations nhưng không thay thế headcount con người hoặc emergency services.

---

## 8. EDS and Test Spec Integration Notes

- **EDS là source of truth** cho:
  - API contract
  - request/response DTO
  - service contract
  - DB impact
  - migration impact
  - authorization matrix
  - error codes
  - audit hooks
  - data sensitivity notes

- **Test Spec phải map từ**:
  - Story
  - EDS
  - business rules / use cases
  - authorization matrix
  - risk level

- **Red Gate bắt buộc trước Dev Agent** với story critical.

- **Không được chạy `bmad-dev-story`** nếu thiếu:
  - EDS cho story có API/DB/security impact
  - Test Spec cho story critical / sensitive / safety-related

---

## 9. Implementation Guardrails for AI Agents

- Read validated PRD, UX, architecture, and this project context before proposing code.
- Treat backend as modular monolith with bounded domain ownership.
- Preserve existing feature-first folder structure on web/mobile.
- Reuse central network/auth/session clients instead of ad-hoc API calls.
- Add DTOs and service methods in the owning module only.
- Keep security-sensitive logic server-side even if UI hides actions.
- Any story touching auth, consent, attendance, tracking, incident, media, livestream, or audit must explicitly reference PRD rule + architecture rule + EDS contract.
- If the requested change conflicts with PRD/architecture constraints, stop and surface the conflict instead of “helpfully implementing around it”.

---

## 10. EDS and Test Spec Readiness Checklist

Một story chỉ được coi là ready khi tất cả câu sau là `YES`:

- Story có mapping về PRD section / FR / BR liên quan?
- Story có mapping về architecture module owner?
- EDS đã khóa endpoint / DTO / error code / auth matrix?
- DB impact đã được mô tả rõ? Có cần migration không?
- Audit requirement đã được nêu rõ nếu là sensitive/safety flow?
- Test Spec đã có unit/integration/security cases?
- Test data plan đã tránh PII thật?
- Red Gate evidence đã `PASS`?
- Nếu là mobile field flow, offline/sync behavior đã được định nghĩa?
- Nếu là media/livestream/tracking flow, visibility masking rule đã được định nghĩa?

Nếu một trong các mục trên là `NO`, story chưa sẵn sàng cho Dev Agent.

---

## 11. Known Gaps Before EDS

- `docs/standards/EDS.md` **không hiện diện trong workspace hiện tại**. Cần xác nhận vị trí thật hoặc bổ sung tài liệu chuẩn EDS.
- `docs/standards/TDD_SPEC_TEMPLATE.md` **không hiện diện trong workspace hiện tại**. Cần xác nhận vị trí thật hoặc bổ sung template chuẩn Test Spec.
- Thư mục `docs/` hiện không tồn tại trong repo snapshot này, nên `_bmad-output/project-context.md` đang là bản context chuẩn thực tế.
- Backend hiện mới lộ rõ một phần implementation, chủ yếu identity/security/common/config; nhiều module PRD vẫn cần EDS trước khi mở rộng code.
- Web hiện có auth/network/storage shape nhưng test footprint gần như chưa thấy rõ.
- Mobile có test và feature shells, nhưng naming còn chưa thống nhất (`offline-sync` vs `offline_sync`).
- Full audit pipeline, policy/configuration depth, và data governance enforcement nhiều khả năng chưa hoàn thiện trong code hiện tại dù đã được chốt trong PRD/architecture.
- AI worker / InsightFace integration chưa thấy hiện thực đầy đủ trong workspace code hiện tại.

---

## 12. Final Rules for Agents

- Prefer the more restrictive interpretation when auth or privacy is ambiguous.
- Do not widen scope beyond validated PRD and architecture.
- Do not treat missing standards docs as permission to improvise API/security/testing contracts.
- If EDS/Test Spec/Red Gate are missing, stop and ask for them or create them first.

