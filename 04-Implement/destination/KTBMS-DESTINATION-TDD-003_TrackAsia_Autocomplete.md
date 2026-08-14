# KTBMS-DESTINATION-TDD-003 — Map Autocomplete Test Specification

**Document ID:** `KTBMS-DESTINATION-TDD-003`
**Version:** `2.0`
**Date:** `2026-07-29`
**Status:** `Reconciled to code — TrackAsia → Map4D`

> **⚠ Đối chiếu code (2026-07-29):** nhà cung cấp bản đồ thực tế là **Map4D** (`features/destination/api/map4dApi.js` + `map4dApi.test.js`), KHÔNG phải TrackAsia. Test bám `map4dApi` (autocomplete + place details → fill address/lat/long). Backend không có endpoint autocomplete (FE-only). Xem `KTBMS-DESTINATION-EDS-003` v2.0.
**Standard:** ISO/IEC/IEEE 29119-3:2021
**Author:** `Codex — Engineering Assistant`
**Reviewed by:** `[ ] Pending`
**DPO Sign-off:** `N/A — no student/parent PII`
**Approved by:** `[ ] Pending`
**Classification:** `Internal`

**References:**
- `02-Requirement/Report3_Software_Requirement_Specification.docx.md` — `UC-TM-02`, `BR-51`, `BR-52`, `BR-54`
- `02-Requirement/traceability_matrix.md` — `UC-TM-02`, `BR-65`
- `03-Design/ADR/ADR-DESTINATION-trackasia-autocomplete.md`
- `04-Implement/destination/KTBMS-DESTINATION-EDS-003_TrackAsia_Autocomplete.md`

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-07-15 | Codex — Engineering Assistant | Khởi tạo TDD spec cho TrackAsia autocomplete khi tạo destination |

---

## 1. Thông tin Module

| Field | Value |
|-------|-------|
| **Feature / Gap ID** | `GAP-DST-TRACKASIA-001` |
| **Module** | `Destination Partner Management` |
| **Spec gốc** | `KTBMS-DESTINATION-EDS-003` |
| **Priority** | `P1` |
| **Sprint** | `S-2026-07` |
| **Milestone** | `Destination catalog usability` |
| **Data Classification** | `Internal` |
| **Compliance Scope** | `RBAC, audit; no student/parent PII` |
| **Upstream Dependencies** | `TrackAsia Place API`, `env.trackAsiaApiKey` |
| **Downstream Consumers** | `TourPackage itinerary selection`, `Activity catalog` |

### 1.1 AI Generation Context

| Field | Value |
|-------|-------|
| **AI Assisted?** | `Yes` |
| **Constraint Source** | `ADR-DESTINATION-TRACKASIA §AI Prompt Constraint`, `EDS-003 §17` |
| **Constraints Injected** | Frontend TrackAsia only; permission-based RBAC; no PII to TrackAsia; graceful manual fallback |
| **Model** | `Codex GPT-5` |
| **Trust Level** | `T2 -> T3 pending Red Gate` |

## 2. Logic Issues Resolved

| # | Spec gốc sai/thiếu | Thực tế schema/policy/codebase | Fix áp dụng trong test |
|---|--------------------|-------------------------------|------------------------|
| L1 | SRS nói TrackAsia/Map Provider nhưng không mô tả autocomplete cho destination create | `.env` có `VITE_TRACKASIA_API_KEY`; destination form đã có `latitude`/`longitude` | Test frontend gọi autocomplete/details và fill tọa độ |
| L2 | Có thể hiểu Tour Operator Staff tạo package cũng tạo destination | SRS `UC-TM-02` và `BR-51` giao destination partner cho Tour Manager | Test create route/search chỉ enabled khi có `DESTINATION_MANAGE` |
| L3 | TrackAsia failure chưa có fallback | Backend không phụ thuộc TrackAsia | Test lỗi TrackAsia không block manual submit |
| L4 | Browser key có thể thiếu ở môi trường runtime | `env.js` đọc runtime env và Vite env | Test missing key hiển thị lỗi rõ ràng |

## 3. Test Design Specification

### TDS-01 — Scope

```
Destination TrackAsia feature bao gồm:
├── Frontend API client: trackAsiaApi.js
├── Frontend component: DestinationDetailPage.jsx
├── Frontend validation: destinationSchema.js
├── Backend authorization: DestinationController
└── Backend persistence: DestinationServiceImpl + DestinationRepository
```

### TDS-02 — Test Basis

| Source | Items Derived |
|--------|---------------|
| `UC-TM-02` | Tour Manager creates/updates destination partner |
| `BR-51` | Destination partner management belongs to Tour Manager |
| `BR-52` | Deactivate instead of hard delete |
| `BR-54` | Active destination used by new tour packages |
| `ADR-DESTINATION-TRACKASIA` | Frontend TrackAsia integration, manual fallback, no PII |
| `EDS-003 §8` | TrackAsia client functions and env behavior |

### TDS-03 — Test Conditions and Coverage Items

| Condition ID | Test Condition | Coverage Item | Test Cases |
|--------------|----------------|---------------|------------|
| `DST-TA-COND-001` | Autocomplete starts only for manageable users and keyword length >= 2 | `DestinationDetailPage` | `DST-TA-FE-001`, `DST-TA-FE-002` |
| `DST-TA-COND-002` | Selecting prediction fills name/address/lat/lng from details | `applyTrackAsiaPlace` | `DST-TA-FE-003` |
| `DST-TA-COND-003` | TrackAsia failure does not block manual destination creation | `DestinationDetailPage`, `trackAsiaApi.js` | `DST-TA-FE-004` |
| `DST-TA-COND-004` | API client sends required TrackAsia params | `trackAsiaApi.js` | `DST-TA-API-001` |
| `DST-TA-COND-005` | Backend rejects mutation without `DESTINATION_MANAGE` | `DestinationController` | `DST-TA-BE-001` |
| `DST-TA-COND-006` | Coordinate boundaries are enforced | `destinationSchema.js` | `DST-TA-FE-005` |

### TDS-04 — Test Techniques

| Technique | Applied To | Rationale |
|-----------|------------|-----------|
| Equivalence Partitioning | keyword length `<2` vs `>=2`; permission present/absent | Covers UI gating |
| Boundary Value Analysis | lat/lng ranges | Prevent invalid persisted map coordinates |
| Error Guessing | missing key/network/provider errors | External dependency resilience |
| State Transition Testing | create then detail page with filled coordinates | Verifies full user flow |
| Security Testing | missing `DESTINATION_MANAGE` | Prevent unauthorized destination creation |

### TDS-05 — Test Data Requirements

| Fixture ID | Type | Value / Logic | Mục đích |
|------------|------|---------------|----------|
| `FX-DST-TA-001` | Auth user | permissions `['DESTINATION_VIEW','DESTINATION_MANAGE']` | Tour Manager happy path |
| `FX-DST-TA-002` | Auth user | permissions `['DESTINATION_VIEW']` | View-only user |
| `FX-DST-TA-003` | TrackAsia prediction | `{ place_id: 'pid-001', description: 'Bao Tang Dan Toc Hoc' }` | Autocomplete result |
| `FX-DST-TA-004` | TrackAsia detail | `{ name, formatted_address, geometry: { location: { lat, lng } } }` | Coordinate fill |
| `FX-DST-TA-005` | Env | `VITE_TRACKASIA_API_KEY=test-key` | API client request |

## 4. Test Case Specification

### DST-TA-API-001 — `trackAsiaApi` builds autocomplete request with required params

**Severity:** `HIGH`
**Feature Under Test:** `src/features/destination/api/trackAsiaApi.js`
**Test File:** `src/features/destination/api/trackAsiaApi.test.js`
**TDD Phase:** `RED`
**Condition Ref:** `DST-TA-COND-004`
**Oracle Source:** `EDS-003 §8.1`

**Preconditions:**
- Mock `global.fetch`.
- Set `env.trackAsiaApiKey = 'test-key'`.

**Test Steps:**
1. Call `autocompletePlaces('Bao tang', { size: 5 })`.
2. Capture requested URL.
3. Assert path `/autocomplete/json` and query params `input`, `size=5`, `new_admin=true`, `include_old_admin=true`, `key=test-key`.

**Expected Result (PASS):**
- Returns `predictions` array from TrackAsia JSON.

**Expected Result (FAIL):**
- Missing key or missing `new_admin/include_old_admin` params.

**Current Status:** `Not written`

### DST-TA-FE-001 — Search input hidden/disabled for user without `DESTINATION_MANAGE`

**Severity:** `HIGH`
**Feature Under Test:** `DestinationDetailPage.jsx`
**Test File:** `src/features/destination/pages/DestinationDetailPage.test.jsx`
**TDD Phase:** `RED`
**Condition Ref:** `DST-TA-COND-001`
**Oracle Source:** `BR-51`, `EDS-003 §16`

**Preconditions:**
- Render create/detail page with auth user `FX-DST-TA-002`.

**Test Steps:**
1. Render `DestinationDetailPage`.
2. Find input label `Tìm địa điểm`.
3. Assert input is disabled.
4. Type attempt should not call `autocompletePlaces`.

**Expected Result (PASS):**
- View-only actor cannot trigger TrackAsia lookup or submit destination mutation.

**Expected Result (FAIL):**
- Staff/view-only user can call TrackAsia or see enabled create controls.

**Current Status:** `Not written`

### DST-TA-FE-002 — Debounce autocomplete for keyword length >= 2

**Severity:** `MEDIUM`
**Feature Under Test:** `DestinationDetailPage.jsx`
**Test File:** `DestinationDetailPage.test.jsx`
**TDD Phase:** `RED`
**Condition Ref:** `DST-TA-COND-001`
**Oracle Source:** `EDS-003 §4`

**Preconditions:**
- Render with `FX-DST-TA-001`.
- Mock `autocompletePlaces`.
- Use fake timers.

**Test Steps:**
1. Type one character into `Tìm địa điểm`.
2. Advance timers 350ms; assert no call.
3. Type second character.
4. Advance timers 349ms; assert no call.
5. Advance to 350ms; assert one call with latest keyword and AbortSignal.

**Expected Result (PASS):**
- Autocomplete is debounced and skips short keyword.

**Expected Result (FAIL):**
- Calls TrackAsia on every keystroke or for one-character keyword.

**Current Status:** `Not written`

### DST-TA-FE-003 — Selecting TrackAsia prediction fills address and coordinates

**Severity:** `CRITICAL`
**Feature Under Test:** `DestinationDetailPage.applyTrackAsiaPlace`
**Test File:** `DestinationDetailPage.integration.test.jsx`
**TDD Phase:** `RED`
**Condition Ref:** `DST-TA-COND-002`
**Oracle Source:** `ADR-DESTINATION-TRACKASIA §Decision`

**Preconditions:**
- Mock autocomplete response with `FX-DST-TA-003`.
- Mock details response with `FX-DST-TA-004`.

**Test Steps:**
1. Type keyword.
2. Wait for suggestion button.
3. Click suggestion.
4. Assert `name`, `address`, `latitude`, `longitude` inputs are filled.
5. Assert extra info section opens if coordinates are filled.

**Expected Result (PASS):**
- Coordinates come from `geometry.location.lat/lng`, not from prediction text.

**Expected Result (FAIL):**
- Only address is filled; lat/lng remain empty; or code guesses coordinates.

**Current Status:** `Not written`

### DST-TA-FE-004 — TrackAsia error degrades to manual entry

**Severity:** `HIGH`
**Feature Under Test:** `DestinationDetailPage.jsx`
**Test File:** `DestinationDetailPage.integration.test.jsx`
**TDD Phase:** `RED`
**Condition Ref:** `DST-TA-COND-003`
**Oracle Source:** `ADR-DESTINATION-TRACKASIA §Consequences`

**Preconditions:**
- Mock `autocompletePlaces` throws `Không thể kết nối TrackAsia.`
- Mock destination create API succeeds.

**Test Steps:**
1. Type search keyword.
2. Verify error text/toast is shown.
3. Manually fill `name` and `address`.
4. Submit form.

**Expected Result (PASS):**
- Destination is created successfully despite TrackAsia failure.

**Expected Result (FAIL):**
- TrackAsia error disables submit or blocks valid manual data.

**Current Status:** `Not written`

### DST-TA-FE-005 — Coordinate boundary validation

**Severity:** `MEDIUM`
**Feature Under Test:** `destinationSchema.js`
**Test File:** `src/features/destination/schemas/destinationSchema.test.js`
**TDD Phase:** `RED`
**Condition Ref:** `DST-TA-COND-006`
**Oracle Source:** `EDS-003 §4`

**Preconditions:**
- Import `destinationSchema`.

**Test Steps:**
1. Validate lat `91`; expect validation error.
2. Validate lat `-91`; expect validation error.
3. Validate lng `181`; expect validation error.
4. Validate lng `-181`; expect validation error.
5. Validate lat `21.04`, lng `105.79`; expect pass.

**Expected Result (PASS):**
- Invalid coordinates cannot be submitted from frontend form.

**Expected Result (FAIL):**
- Out-of-range coordinates pass schema validation.

**Current Status:** `Not written`

### DST-TA-BE-001 — Backend rejects create destination without `DESTINATION_MANAGE`

**Severity:** `CRITICAL`
**OWASP:** `A01:2021 — Broken Access Control`
**CWE:** `CWE-862 — Missing Authorization`
**Feature Under Test:** `DestinationController.create`
**Test File:** `src/test/java/com/ventourkids/management/destination/DestinationControllerSecurityTest.java`
**TDD Phase:** `RED`
**Condition Ref:** `DST-TA-COND-005`
**Oracle Source:** `BR-51`, `EDS-003 §16`

**Preconditions:**
- Mock user/JWT has `DESTINATION_VIEW` only.

**Test Steps:**
1. POST `/api/v1/destinations` with valid name/address/coordinates.
2. Assert response `403 Forbidden`.
3. Assert repository save not called or DB row not created.

**Expected Result (PASS):**
- Unauthorized actor cannot create destination even if frontend is bypassed.

**Expected Result (FAIL):**
- Destination is created with only `DESTINATION_VIEW`.

**Current Status:** `Not written`

## 5. Red-Green-Refactor Tracker

| TC ID | Test File | RED confirmed | GREEN |
|-------|-----------|---------------|-------|
| `DST-TA-API-001` | `trackAsiaApi.test.js` | `[ ]` | `[ ]` |
| `DST-TA-FE-001` | `DestinationDetailPage.test.jsx` | `[ ]` | `[ ]` |
| `DST-TA-FE-002` | `DestinationDetailPage.test.jsx` | `[ ]` | `[ ]` |
| `DST-TA-FE-003` | `DestinationDetailPage.integration.test.jsx` | `[ ]` | `[ ]` |
| `DST-TA-FE-004` | `DestinationDetailPage.integration.test.jsx` | `[ ]` | `[ ]` |
| `DST-TA-FE-005` | `destinationSchema.test.js` | `[ ]` | `[ ]` |
| `DST-TA-BE-001` | `DestinationControllerSecurityTest.java` | `[ ]` | `[ ]` |

### 5.1 Red Gate Protocol

Before implementation, stub `trackAsiaApi.autocompletePlaces` to throw or return empty and remove the search input from `DestinationDetailPage`; frontend tests must fail because the field/suggestions are missing. Backend security test must fail only if the endpoint lacks `@PreAuthorize("hasAuthority('DESTINATION_MANAGE')")`.

## 6. Entry / Exit Criteria

**Entry:**
- `DESTINATION_VIEW` and `DESTINATION_MANAGE` permissions exist in DB or are configured manually in UI.
- TrackAsia browser key is available in `.env` or runtime env for manual verification.
- Destination backend endpoints compile.

**Exit:**
- Backend compile passes.
- Frontend build passes.
- All tests listed above are implemented and passing.
- Manual Tour Manager flow verifies autocomplete, coordinate fill, save, detail reload.
- Manual Tour Operator Staff flow verifies no destination create access by default.

## 7. Rollback Plan

- Disable TrackAsia search UI by hiding the search block or setting the key empty.
- Keep destination manual form active.
- No DB rollback required because no schema change is introduced.
- If wrong coordinates were saved, edit the destination record through the management UI.

## 8. CASE 2.0 Anti-Pattern Detection

| Anti-pattern | Detection |
|--------------|-----------|
| Green-from-birth frontend tests | Tests must fail if search input and TrackAsia client are removed |
| Over-mocked API behavior | At least one integration test must mock real TrackAsia-shaped JSON with `geometry.location` |
| Authorization blind spot | Backend 403 test required even if frontend disables UI |
| PII leakage | Tests/docs must verify no booking/student/parent payload is sent to TrackAsia client |

---

*TDD-003 v1.0 — TrackAsia-assisted destination creation for Tour Manager.*
