# TEST-DRIVEN DEVELOPMENT SPECIFICATION
# Đặc tả Kiểm thử — Tracking Product Integration

**Document ID:** `VTK-TRK-PROD-TDD-001`
**Version:** `1.0`
**Date:** `2026-06-25`
**Status:** `Draft`
**Standard:** ISO/IEC/IEEE 29119-3:2021 — Software Testing Part 3: Test Documentation
**Author:** `AI Agent — Test Spec Generator`
**Reviewed by:** `[ ] Pending — Tech Lead`
**DPO Sign-off:** `[ ] Pending` *(bắt buộc — module xử lý GPS/LBS PII, dữ liệu vị trí trẻ em)*
**Approved by:** `[ ] Pending`
**Classification:** `Internal — Confidential`

**References:**
- `04-Implement/tracking/product/TRACKING_PRODUCT_INTEGRATION_EDS.md` (VTK-TRK-PROD-IMP-001 v1.0) — EDS
- `_bmad-output/planning-artifacts/prds/prd-VentourKids-2026-06-24/prd.md` — PRD
- `02-Requirement/Report3_Software_Requirement_Specification.docx.md` — SRS
- `03-Design/Report4_Software_Design_Document.md` — SDD
- `_bmad-output/project-context.md` — Project Context

> **Quy ước TDD:** Tài liệu này mô tả test cases TRƯỚC khi viết production code.
> Thứ tự bắt buộc: viết test → chạy → xác nhận FAIL 🔴 → implement → PASS 🟢 → refactor 🔵.
> Không mark test là ✅ nếu test suite chưa xanh.
> Test data dùng SYNTHETIC. Không dùng PII thật, GPS thật của trẻ, dữ liệu trường thật hoặc token thật.

---

## CHANGELOG

> **Policy 4.4 — Immutable History:** Không bao giờ xóa thông tin cũ.

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-06-25 | AI Agent | Khởi tạo tài liệu — TDD spec cho Tracking Product Integration |

---

## MỤC LỤC

1. [Thông tin Module](#1-thông-tin-module)
2. [Logic Issues Resolved](#2-logic-issues-resolved)
3. [Test Design Specification (TDS)](#3-test-design-specification-tds)
4. [Test Case Specification](#4-test-case-specification)
   - 4.1 [Backend Unit Tests](#41-backend-unit-tests)
   - 4.2 [Backend Integration Tests](#42-backend-integration-tests)
   - 4.3 [Backend Security Tests](#43-backend-security-tests)
   - 4.4 [Mobile Tests / Manual QA](#44-mobile-tests--manual-qa)
   - 4.5 [Web Tests / Manual QA](#45-web-tests--manual-qa)
5. [Red-Green-Refactor Tracker](#5-red-green-refactor-tracker)
6. [Entry / Exit Criteria](#6-entry--exit-criteria)
7. [Rollback Plan](#7-rollback-plan)
8. [CASE 2.0 Anti-Pattern Detection](#8-case-20-anti-pattern-detection)

---

## 1. Thông tin Module

| Field | Value |
|-------|-------|
| **Feature / Gap ID** | `GAP-TRK-PROD` |
| **Module** | `Tracking Product Integration — Tracking Bounded Context` |
| **Spec gốc** | `VTK-TRK-PROD-IMP-001` (EDS) |
| **Priority** | 🔴 P0 |
| **Sprint** | `TBD` |
| **Milestone** | `M3 Alpha — 2026-07-11` |
| **Data Classification** | `Sensitive-PII` |
| **Compliance Scope** | `Luật 91/2025 — Bảo vệ dữ liệu cá nhân` |
| **Upstream Dependencies** | `Identity, Operation, School, Tracker Device, Mosquitto, TrackAsia` |
| **Downstream Consumers** | `Web Dashboard, Mobile Map, Incident Module, Notification Module` |

### 1.1 AI Generation Context (CASE 2.0)

| Field | Value |
|-------|-------|
| **AI Assisted?** | `Yes` |
| **Constraint Source** | `VTK-TRK-PROD-IMP-001 §19 AI Prompt Constraints, ADR-001 → ADR-010` |
| **Constraints Injected** | C1: Backend source of truth, C2: No direct MQTT subscribe, C3: Raw GPS restricted, C4: Selected tracker consent, C5: No hardcode secrets, C6: ApiResponse pattern, C7: Jakarta Validation, C8: No PII logging, C9: Flyway migrations, C10: TrackAsia fault tolerance, C11: No direct TrackAsia from client, C12: No auto emergency |
| **Model** | `Claude Opus 4.6 (Thinking)` |
| **Trust Level** | `T2 → T3 (pending Red Gate)` |

---

## 2. Logic Issues Resolved

| # | Spec gốc (sai / thiếu) | Thực tế (schema / policy) | Fix áp dụng trong test |
|---|------------------------|--------------------------|------------------------|
| L1 | SDD `telemetry_events` không có cột `ingestion_source` | Cần phân biệt REST vs MQTT ingestion | Test sẽ assert `ingestion_source` = REST hoặc MQTT sau khi migration thêm cột |
| L2 | SDD `gps_devices` không có cột `device_secret` rõ ràng | PRD FR-19 yêu cầu xác thực device | Test sẽ assert device secret validation; nếu cột chưa tồn tại → migration cần thêm trước |
| L3 | SDD không mô tả geofence table | EDS định nghĩa `geofence_zones` và `geofence_events` | Test sẽ sử dụng schema từ EDS §5.2 |
| L4 | PRD/SRS không chỉ rõ TrackAsia API contract cụ thể | EDS mô tả adapter contract | Test mock TrackAsia responses theo EDS §8.3 DTOs, không giả định API cụ thể |
| L5 | SDD không mô tả web/mobile map SDK API | EDS mô tả rendering contract | Web/mobile test chỉ assert API call + response handling, không test SDK internals |

---

## 3. Test Design Specification (TDS)

### TDS-01 — Scope / Phạm vi

```
[Tracking Product Integration] bao gồm các layer:
├── Domain (TrackerStateService, GeofenceService — pure logic)
├── Application (TelemetryService, TrackingVisibilityService — mock repos)
├── Adapter (TrackAsiaAdapter, MqttTelemetryListener — mock external)
├── Controller (TelemetryController, LocationSnapshotController — MockMvc)
├── Integration (REST API + DB — Testcontainers PostgreSQL nếu phù hợp)
├── Web UI (tracking dashboard — manual/semi-automated QA)
└── Mobile UI (trackasia_gl map — manual QA)
```

### TDS-02 — Test Basis / Cơ sở Kiểm thử

| Source | Items Derived |
|--------|--------------|
| PRD §4.6 FR-17, FR-18, FR-19 | Telemetry ingestion, device management, state calculation |
| PRD §4.7 FR-22 | Parent/Observer xem location có điều kiện |
| EDS ADR-001 | Backend source of truth → visibility service tests |
| EDS ADR-002, ADR-003 | No direct MQTT subscribe → web/mobile không gọi MQTT |
| EDS ADR-004 | REST cho phone-as-tracker → REST telemetry tests |
| EDS ADR-005 | MQTT cho IoT → MQTT listener tests |
| EDS ADR-006 | TrackAsia adapter → geocoding/route/ETA tests |
| EDS ADR-009 | Raw GPS restricted → security tests |
| EDS ADR-010 | Selected tracker consent → visibility tests |
| EDS §13 Error Codes | Error response validation |
| EDS §18 Auth Matrix | Role-based access tests |
| Project Context §3.4 | ApiResponse convention |
| Project Context §6 | No PII in logs |
| Luật 91/2025 | Data protection compliance |

### TDS-03 — Test Conditions and Coverage Items

| Condition ID | Test Condition | Coverage Item | Test Cases |
|-------------|---------------|---------------|-----------|
| TC-COND-001 | REST telemetry hợp lệ được accept | `TelemetryService.ingestFromRest()` | TRK-PROD-TC-001 |
| TC-COND-002 | REST telemetry không hợp lệ bị reject | `TelemetryController` validation | TRK-PROD-TC-002 |
| TC-COND-003 | Device secret validation | `TelemetryService` | TRK-PROD-TC-003 |
| TC-COND-004 | Tọa độ invalid | DTO validation | TRK-PROD-TC-004 |
| TC-COND-005 | MQTT telemetry hợp lệ | `MqttTelemetryListener` | TRK-PROD-TC-005 |
| TC-COND-006 | MQTT payload invalid JSON | `MqttTelemetryListener` | TRK-PROD-TC-006 |
| TC-COND-007 | MQTT device secret invalid | `TelemetryService` | TRK-PROD-TC-007 |
| TC-COND-008 | REST và MQTT dùng cùng normalization | `TelemetryService` | TRK-PROD-TC-008 |
| TC-COND-009 | Raw telemetry lưu DB | `TelemetryEventRepository` | TRK-PROD-TC-009 |
| TC-COND-010 | Location history lưu DB | `TelemetryEventRepository` | TRK-PROD-TC-010 |
| TC-COND-011 | Last known location cập nhật | `GpsDevice.lastSeenAt` | TRK-PROD-TC-011 |
| TC-COND-012 | Tracker state tính lại | `TrackerStateService` | TRK-PROD-TC-012 |
| TC-COND-013 | Low battery detection | `TrackerStateService` | TRK-PROD-TC-013 |
| TC-COND-014 | Stale/offline behavior | `TrackerStateService` | TRK-PROD-TC-014 |
| TC-COND-015 | Authorized viewer nhận sanitized location | `TrackingVisibilityService` | TRK-PROD-TC-015, TRK-PROD-TC-016 |
| TC-COND-016 | Viewer chưa đăng nhập → 401 | Controller | TRK-PROD-TC-SEC-001 |
| TC-COND-017 | Viewer không đủ quyền → 403 | Controller | TRK-PROD-TC-SEC-002 |
| TC-COND-018 | Parent không truy cập raw GPS | `TrackingVisibilityService` | TRK-PROD-TC-SEC-003 |
| TC-COND-019 | Selected tracker cần consent | `TrackingVisibilityService` | TRK-PROD-TC-SEC-004 |
| TC-COND-020 | Audit event ghi nhận | `AuditLogService` | TRK-PROD-TC-017 |
| TC-COND-021 | Reverse geocoding | `TrackAsiaAdapter` | TRK-PROD-TC-018 |
| TC-COND-022 | Reverse geocoding timeout | `TrackAsiaAdapter` | TRK-PROD-TC-019 |
| TC-COND-023 | Forward geocoding | `TrackAsiaAdapter` | TRK-PROD-TC-020 |
| TC-COND-024 | Route calculation | `TrackAsiaAdapter` | TRK-PROD-TC-021 |
| TC-COND-025 | Route not found | `TrackAsiaAdapter` | TRK-PROD-TC-022 |
| TC-COND-026 | ETA calculation | `TrackAsiaAdapter` | TRK-PROD-TC-023 |
| TC-COND-027 | ETA update on new location | Pipeline | TRK-PROD-TC-024 |
| TC-COND-028 | Geofence inside | `GeofenceService` | TRK-PROD-TC-025 |
| TC-COND-029 | Geofence exit | `GeofenceService` | TRK-PROD-TC-026 |
| TC-COND-030 | Geofence GPS drift tolerance | `GeofenceService` | TRK-PROD-TC-027 |
| TC-COND-031 | Geofence no auto emergency | `GeofenceService` | TRK-PROD-TC-028 |
| TC-COND-032 | TrackAsia API key not hardcoded | Config | TRK-PROD-TC-SEC-005 |
| TC-COND-033 | TrackAsia errors not crash pipeline | `TrackAsiaAdapter` | TRK-PROD-TC-029 |

### TDS-04 — Test Techniques

| Technique (ISO 29119-4) | Applied To | Rationale |
|------------------------|------------|-----------|
| Equivalence Partitioning | Telemetry input (valid/invalid lat/lng/battery) | Phân nhóm input hợp lệ/không hợp lệ |
| Boundary Value Analysis | lat=90/-90, lng=180/-180, battery=0/20/100 | Kiểm tra ranh giới |
| State Transition Testing | TrackerState FSM (ACTIVE→STALE→OFFLINE) | EDS §6.7 state machine |
| Error Guessing | Invalid device secret, MQTT invalid JSON, TrackAsia timeout | Security + reliability |
| Role-based Partitioning | Auth matrix per role | EDS §18 |

### TDS-05 — Test Data Requirements

| Fixture ID | Type | Value / Logic | Mục đích |
|-----------|------|---------------|---------|
| `FX-TRK-001` | DB seed | `gps_device: {id, deviceCode: "VTK-GPS-TEST-001", deviceSecret: "test-secret-abc", status: ACTIVE}` | Happy path telemetry |
| `FX-TRK-002` | DB seed | `tracker_assignment: {deviceId: FX-TRK-001.id, targetType: VEHICLE, vehicleId: ..., status: ACTIVE}` | Active assignment |
| `FX-TRK-003` | DB seed | `operation_plan: {id, status: ACTIVE}` | Tour context |
| `FX-TRK-004` | DB seed | `geofence_zone: {operationPlanId, centerLat: 21.028, centerLng: 105.804, radiusMeters: 200}` | Geofence test |
| `FX-TRK-005` | JWT | `{sub: "parent-001", roles: ["PARENT"]}` | Parent viewer |
| `FX-TRK-006` | JWT | `{sub: "admin-001", roles: ["ADMIN"]}` | Admin viewer |
| `FX-TRK-007` | JWT | `{sub: "guide-001", roles: ["TOUR_GUIDE"]}` | Guide (phone-as-tracker) |
| `FX-TRK-008` | JWT | `{sub: "manager-001", roles: ["TOUR_MANAGER"]}` | Tour Manager |
| `FX-TRK-009` | DB seed | `tracker_assignment: {targetType: SELECTED_STUDENT, tourParticipantId: ...}` | Selected tracker test |
| `FX-TRK-010` | DB seed | `student_tour_authorization: {selectedTrackerAllowed: true}` | Consent granted |
| `FX-TRK-011` | DB seed | `student_tour_authorization: {selectedTrackerAllowed: false}` | Consent denied |

> **Test data classification:** `SYNTHETIC` — tất cả dữ liệu test là giả.

---

## 4. Test Case Specification

### Props Isolation Boilerplate (CASE 2.0 — BẮT BUỘC)

> Mỗi test PHẢI tạo fresh instance. Không shared mutable state giữa test cases.

```java
// Backend: Test factory pattern (Java/JUnit 5)
class TelemetryTestFactory {
    static final String DEFAULT_DEVICE_CODE = "VTK-GPS-TEST-001";
    static final String DEFAULT_SECRET = "test-secret-abc";
    static final BigDecimal DEFAULT_LAT = new BigDecimal("21.028511");
    static final BigDecimal DEFAULT_LNG = new BigDecimal("105.804817");

    static RestTelemetryRequest validRequest() {
        return new RestTelemetryRequest(
            DEFAULT_DEVICE_CODE, DEFAULT_SECRET,
            DEFAULT_LAT, DEFAULT_LNG,
            new BigDecimal("5.0"), "GPS", 85, 90,
            Instant.now()
        );
    }

    static RestTelemetryRequest withOverrides(
        String deviceCode, String secret, BigDecimal lat, BigDecimal lng
    ) {
        return new RestTelemetryRequest(
            deviceCode != null ? deviceCode : DEFAULT_DEVICE_CODE,
            secret != null ? secret : DEFAULT_SECRET,
            lat != null ? lat : DEFAULT_LAT,
            lng != null ? lng : DEFAULT_LNG,
            new BigDecimal("5.0"), "GPS", 85, 90,
            Instant.now()
        );
    }

    static GpsDevice testDevice() {
        GpsDevice d = new GpsDevice();
        d.setId(UUID.randomUUID());
        d.setDeviceCode(DEFAULT_DEVICE_CODE);
        // d.setDeviceSecret(DEFAULT_SECRET); // assumption: cột tồn tại
        d.setStatus("ACTIVE");
        return d;
    }
}
```

---

### 4.1 Backend Unit Tests

---

#### TRK-PROD-TC-001 — Mobile gửi REST telemetry hợp lệ

**Severity:** `CRITICAL`
**Feature Under Test:** `TelemetryService.ingestFromRest()`
**Test File:** `src/test/java/com/ventourkids/features/tracking/service/TelemetryServiceTest.java`
**TDD Phase:** 🔴 RED — chưa implement
**Condition Ref:** `TC-COND-001`
**Oracle Source:** `FR-19, ADR-001, EDS §8.1`

**Preconditions:**
- Mock GpsDeviceRepository trả về device hợp lệ (FX-TRK-001)
- Mock TrackerAssignmentRepository trả về assignment active (FX-TRK-002)

**Test Steps:**
1. Arrange: Tạo `RestTelemetryRequest` hợp lệ qua factory
2. Act: Gọi `telemetryService.ingestFromRest(request)`
3. Assert: `telemetryEventRepository.save()` được gọi 1 lần với đúng fields

**Expected Result (PASS):** TelemetryEvent được lưu với `ingestionSource=REST`, `latitude/longitude` đúng, `receivedAt` không null.
**Expected Result (FAIL):** Method throw exception hoặc không gọi save.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-002 — Mobile gửi REST telemetry không hợp lệ

**Severity:** `HIGH`
**Feature Under Test:** `TelemetryController` + Jakarta Validation
**Test File:** `src/test/java/com/ventourkids/features/tracking/controller/TelemetryControllerTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-002`
**Oracle Source:** `EDS §13 TRK-001`

**Preconditions:** MockMvc configured

**Test Steps:**
1. Arrange: Tạo request body thiếu `deviceCode` và `latitude`
2. Act: POST `/api/v1/tracking/telemetry`
3. Assert: HTTP 400, error code `TRK-001`

**Expected Result (PASS):** 400 Bad Request, body chứa `TRK-001` và validation details.
**Expected Result (FAIL):** 200 OK hoặc 500.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-003 — Device secret không hợp lệ

**Severity:** `CRITICAL`
**CWE:** `CWE-287 — Improper Authentication`
**Feature Under Test:** `TelemetryService.validateDeviceSecret()`
**Test File:** `src/test/java/com/ventourkids/features/tracking/service/TelemetryServiceTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-003`
**Oracle Source:** `EDS §13 TRK-003, ADR-005`

**Test Steps:**
1. Arrange: Request với `deviceSecret = "wrong-secret"`, mock device có secret khác
2. Act: Gọi `ingestFromRest(request)`
3. Assert: Throw `AppException` với code `TRK-003`

**Expected Result (PASS):** AppException thrown, code = TRK-003.
**Expected Result (FAIL):** Telemetry accepted despite wrong secret.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-004 — Tọa độ không hợp lệ

**Severity:** `HIGH`
**Feature Under Test:** DTO Validation
**Test File:** `src/test/java/com/ventourkids/features/tracking/controller/TelemetryControllerTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-004`
**Oracle Source:** `EDS §13 TRK-002`

**Test Steps:**
1. Arrange: Request với `latitude = 91.0` (ngoài range [-90, 90])
2. Act: POST `/api/v1/tracking/telemetry`
3. Assert: HTTP 400, error code `TRK-002`

**Expected Result (PASS):** 400, TRK-002.
**Expected Result (FAIL):** Request accepted.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-005 — IoT tracker gửi MQTT telemetry hợp lệ

**Severity:** `CRITICAL`
**Feature Under Test:** `MqttTelemetryListener.onMessage()` → `TelemetryService.ingestFromMqtt()`
**Test File:** `src/test/java/com/ventourkids/features/tracking/mqtt/MqttTelemetryListenerTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-005`
**Oracle Source:** `FR-19, ADR-005, EDS §10`

**Test Steps:**
1. Arrange: Valid JSON payload as byte[]
2. Act: Gọi `listener.onMessage("ventourkids/telemetry/VTK-GPS-TEST-001", payload)`
3. Assert: `telemetryService.ingestFromMqtt()` được gọi với parsed payload

**Expected Result (PASS):** ingestFromMqtt called, event saved with `ingestionSource=MQTT`.
**Expected Result (FAIL):** Exception thrown or ignored.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-006 — MQTT payload không phải JSON hợp lệ

**Severity:** `HIGH`
**Feature Under Test:** `MqttTelemetryListener.onMessage()`
**Test File:** `src/test/java/com/ventourkids/features/tracking/mqtt/MqttTelemetryListenerTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-006`
**Oracle Source:** `EDS §10.5`

**Test Steps:**
1. Arrange: `byte[]` chứa "not-a-json-{{"
2. Act: `listener.onMessage(topic, payload)`
3. Assert: Không throw unhandled exception, log error metric

**Expected Result (PASS):** Error logged, no crash, no event saved.
**Expected Result (FAIL):** Unhandled exception hoặc event saved.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-007 — MQTT payload có device secret không hợp lệ

**Severity:** `CRITICAL`
**Feature Under Test:** `TelemetryService.ingestFromMqtt()`
**Test File:** `src/test/java/com/ventourkids/features/tracking/service/TelemetryServiceTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-007`
**Oracle Source:** `EDS §13 TRK-012`

**Test Steps:**
1. Arrange: Valid JSON nhưng `deviceSecret = "invalid"`
2. Act: `ingestFromMqtt(payload)`
3. Assert: Throw hoặc discard, no event saved

**Expected Result (PASS):** Rejected, no persistence.
**Expected Result (FAIL):** Event saved with invalid secret.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-008 — REST và MQTT dùng cùng normalization pipeline

**Severity:** `HIGH`
**Feature Under Test:** `TelemetryService` normalization
**Test File:** `src/test/java/com/ventourkids/features/tracking/service/TelemetryServiceTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-008`
**Oracle Source:** `EDS §6.1, §6.2`

**Test Steps:**
1. Arrange: Same coordinates/battery via REST request and MQTT payload
2. Act: Ingest both
3. Assert: Both produce TelemetryEvent with same lat/lng/battery, different `ingestionSource`

**Expected Result (PASS):** Normalization produces equivalent events except ingestionSource.
**Expected Result (FAIL):** Different field mapping.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-012 — Tracker state được tính lại

**Severity:** `CRITICAL`
**Feature Under Test:** `TrackerStateService.calculateState()`
**Test File:** `src/test/java/com/ventourkids/features/tracking/service/TrackerStateServiceTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-012`
**Oracle Source:** `PRD FR-19, EDS §6.7 State Machine`

**Test Steps:**
1. Arrange: Device with `lastSeenAt` = now(), battery = 85
2. Act: `calculateState(device, latestEvent)`
3. Assert: returns `ACTIVE`
4. Arrange: lastSeenAt = 6 minutes ago → STALE
5. Arrange: lastSeenAt = 16 minutes ago → OFFLINE

**Expected Result (PASS):** Correct state per EDS state machine.
**Expected Result (FAIL):** Wrong state returned.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-013 — Low battery state/alert behavior

**Severity:** `HIGH`
**Feature Under Test:** `TrackerStateService.isLowBattery()`
**Test File:** `src/test/java/com/ventourkids/features/tracking/service/TrackerStateServiceTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-013`
**Oracle Source:** `PRD FR-19: battery < 20% → LOW_BATTERY`

**Test Steps:**
1. Arrange: battery = 19
2. Act: `isLowBattery(19)` → true
3. Arrange: battery = 20
4. Act: `isLowBattery(20)` → false

**Expected Result (PASS):** 19 → true, 20 → false (boundary).
**Expected Result (FAIL):** Wrong threshold.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-018 — Reverse geocoding trả về địa chỉ

**Severity:** `MEDIUM`
**Feature Under Test:** `TrackAsiaAdapter.reverseGeocode()`
**Test File:** `src/test/java/com/ventourkids/features/tracking/adapter/TrackAsiaAdapterTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-021`
**Oracle Source:** `EDS §8.3 GeocodingResult, ADR-006`

**Test Steps:**
1. Arrange: Mock HTTP client trả về address JSON
2. Act: `reverseGeocode(21.028, 105.804)`
3. Assert: GeocodingResult.address != null

**Expected Result (PASS):** Address returned.
**Expected Result (FAIL):** Null or exception.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-019 — Reverse geocoding xử lý TrackAsia timeout

**Severity:** `HIGH`
**Feature Under Test:** `TrackAsiaAdapter.reverseGeocode()`
**Test File:** `src/test/java/com/ventourkids/features/tracking/adapter/TrackAsiaAdapterTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-022`
**Oracle Source:** `EDS §4.4 TrackAsia timeout = 5000ms, EDS §13 TRK-008`

**Test Steps:**
1. Arrange: Mock HTTP client throws SocketTimeoutException
2. Act: `reverseGeocode(lat, lng)`
3. Assert: Returns GeocodingResult with `error="TRACKASIA_TIMEOUT"`, address=null, **no exception thrown**

**Expected Result (PASS):** Graceful degradation, no crash.
**Expected Result (FAIL):** Unhandled exception.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-021 — Route calculation trả về distance/duration/polyline

**Severity:** `MEDIUM`
**Feature Under Test:** `TrackAsiaAdapter.calculateRoute()`
**Test File:** `src/test/java/com/ventourkids/features/tracking/adapter/TrackAsiaAdapterTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-024`
**Oracle Source:** `EDS §8.3 RouteResult`

**Test Steps:**
1. Arrange: Mock HTTP client returns route JSON
2. Act: `calculateRoute(originLat, originLng, destLat, destLng)`
3. Assert: RouteResult has distanceMeters > 0, durationSeconds > 0, polylineEncoded not blank

**Expected Result (PASS):** Valid RouteResult.
**Expected Result (FAIL):** Null or missing fields.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-023 — ETA calculation

**Severity:** `MEDIUM`
**Feature Under Test:** ETA logic
**Test File:** `src/test/java/com/ventourkids/features/tracking/service/TelemetryServiceTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-026`
**Oracle Source:** `EDS §8.3 RouteEtaDto`

**Test Steps:**
1. Arrange: Route duration = 1800 seconds, current time = T
2. Act: Calculate ETA
3. Assert: estimatedArrival ≈ T + 1800s

**Expected Result (PASS):** ETA within acceptable range.
**Expected Result (FAIL):** Null or wrong calculation.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-025 — Geofence phát hiện tracker trong vùng an toàn

**Severity:** `HIGH`
**Feature Under Test:** `GeofenceService.checkGeofence()`
**Test File:** `src/test/java/com/ventourkids/features/tracking/service/GeofenceServiceTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-028`
**Oracle Source:** `EDS §6.8`

**Test Steps:**
1. Arrange: Zone center = (21.028, 105.804), radius = 200m, tracker at (21.0281, 105.8041)
2. Act: `checkGeofence(lat, lng, zones)`
3. Assert: Result = INSIDE

**Expected Result (PASS):** INSIDE status.
**Expected Result (FAIL):** OUTSIDE or error.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-026 — Geofence phát hiện tracker rời khỏi vùng an toàn

**Severity:** `HIGH`
**Feature Under Test:** `GeofenceService.checkGeofence()`
**Test File:** `src/test/java/com/ventourkids/features/tracking/service/GeofenceServiceTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-029`
**Oracle Source:** `EDS §6.8`

**Test Steps:**
1. Arrange: Zone center = (21.028, 105.804), radius = 200m, tracker at (21.035, 105.815) (>200m away)
2. Act: `checkGeofence(lat, lng, zones)`
3. Assert: Result = OUTSIDE

**Expected Result (PASS):** OUTSIDE status.
**Expected Result (FAIL):** INSIDE.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-027 — Geofence xử lý GPS drift bằng tolerance

**Severity:** `MEDIUM`
**Feature Under Test:** `GeofenceService.isInsideZone()` with tolerance
**Test File:** `src/test/java/com/ventourkids/features/tracking/service/GeofenceServiceTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-030`
**Oracle Source:** `EDS §B Assumptions: tolerance 50m`

**Test Steps:**
1. Arrange: Tracker at distance = radius + 30m (within 50m tolerance)
2. Act: `isInsideZone(lat, lng, zone, 50.0)`
3. Assert: Returns true (within tolerance)

**Expected Result (PASS):** true — GPS drift tolerated.
**Expected Result (FAIL):** false — premature exit detection.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-028 — Geofence violation không tự động kích hoạt Emergency

**Severity:** `HIGH`
**Feature Under Test:** `GeofenceService` → pipeline after exit
**Test File:** `src/test/java/com/ventourkids/features/tracking/service/GeofenceServiceTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-031`
**Oracle Source:** `Feature Scope — Out of scope: auto emergency`

**Test Steps:**
1. Arrange: Geofence exit detected
2. Act: Process geofence event
3. Assert: `tracking_alert` created but NO emergency workflow triggered, NO notification to parents/school

**Expected Result (PASS):** Alert record created, no external escalation.
**Expected Result (FAIL):** Emergency dispatch triggered.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-029 — TrackAsia errors không crash pipeline

**Severity:** `CRITICAL`
**Feature Under Test:** Telemetry pipeline when TrackAsia is down
**Test File:** `src/test/java/com/ventourkids/features/tracking/service/TelemetryServiceTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-033`
**Oracle Source:** `ADR-006, EDS §19 C10`

**Test Steps:**
1. Arrange: TrackAsiaAdapter throws timeout for all calls
2. Act: Ingest valid telemetry
3. Assert: Telemetry saved successfully, location returned without address/route

**Expected Result (PASS):** Telemetry persisted, degraded response.
**Expected Result (FAIL):** Pipeline crashes, telemetry lost.

**Current Status:** 🔴 Not written

---

### 4.2 Backend Integration Tests

---

#### TRK-PROD-TC-INT-001 — REST telemetry E2E persistence

**Severity:** `CRITICAL`
**Feature Under Test:** `POST /api/v1/tracking/telemetry` → DB
**Test File:** `src/test/java/com/ventourkids/features/tracking/integration/TelemetryIntegrationTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-001, TC-COND-009, TC-COND-010`

**Preconditions:**
- Testcontainers PostgreSQL running (hoặc H2 in-memory)
- Seed: FX-TRK-001, FX-TRK-002, FX-TRK-003

**Test Steps:**
1. POST valid telemetry via MockMvc
2. Assert HTTP 200
3. Query `telemetry_events` table → record exists with correct fields
4. Query `gps_devices.last_seen_at` → updated

**Expected Result (PASS):** DB record matches request, last_seen_at updated.
**Expected Result (FAIL):** No DB record or wrong values.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-INT-002 — Location snapshot API response contract

**Severity:** `HIGH`
**Feature Under Test:** `GET /api/v1/tracking/locations`
**Test File:** `src/test/java/com/ventourkids/features/tracking/integration/LocationSnapshotIntegrationTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-015`

**Test Steps:**
1. Seed DB with device, assignment, telemetry event
2. GET locations with Tour Manager JWT (FX-TRK-008)
3. Assert response contains TrackerLocationDto with all required fields

**Expected Result (PASS):** Response matches EDS §9.2 schema.
**Expected Result (FAIL):** Missing fields or wrong structure.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-INT-003 — Geofence status API

**Severity:** `MEDIUM`
**Feature Under Test:** `GET /api/v1/tracking/geofence-status`
**Test File:** `src/test/java/com/ventourkids/features/tracking/integration/GeofenceIntegrationTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-028, TC-COND-029`

**Test Steps:**
1. Seed geofence_zone + telemetry event inside zone
2. GET geofence-status
3. Assert: INSIDE

**Expected Result (PASS):** GeofenceStatusDto.status = "INSIDE".

**Current Status:** 🔴 Not written

---

### 4.3 Backend Security Tests

---

#### TRK-PROD-TC-SEC-001 — Unauthenticated 401

**Severity:** `CRITICAL`
**OWASP:** `A07:2021 — Identification and Authentication Failures`
**CWE:** `CWE-306 — Missing Authentication`
**Feature Under Test:** `GET /api/v1/tracking/locations`
**Test File:** `src/test/java/com/ventourkids/features/tracking/security/TrackingSecurityTest.java`
**TDD Phase:** 🔴 RED

**Test Steps:**
1. GET `/api/v1/tracking/locations` without Authorization header
2. Assert: HTTP 401, error code TRK-006

**Expected Result (PASS):** 401.
**Expected Result (FAIL):** 200 or 500.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-SEC-002 — Unauthorized 403

**Severity:** `CRITICAL`
**OWASP:** `A01:2021 — Broken Access Control`
**CWE:** `CWE-862 — Missing Authorization`
**Feature Under Test:** `GET /api/v1/tracking/raw-telemetry`
**Test File:** `src/test/java/com/ventourkids/features/tracking/security/TrackingSecurityTest.java`
**TDD Phase:** 🔴 RED

**Test Steps:**
1. GET `/api/v1/tracking/raw-telemetry` with PARENT JWT (FX-TRK-005)
2. Assert: HTTP 403, error code TRK-007

**Expected Result (PASS):** 403 Forbidden.
**Expected Result (FAIL):** 200 with raw data.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-SEC-003 — Parent không truy cập raw GPS/LBS

**Severity:** `CRITICAL`
**Legal:** `Luật 91/2025 — Bảo vệ dữ liệu vị trí trẻ em`
**Feature Under Test:** `TrackingVisibilityService.canViewRawTelemetry()`
**Test File:** `src/test/java/com/ventourkids/features/tracking/security/TrackingSecurityTest.java`
**TDD Phase:** 🔴 RED

**Test Steps:**
1. Call `canViewRawTelemetry(parentAccountId)` where role = PARENT
2. Assert: returns false

**Expected Result (PASS):** false.
**Expected Result (FAIL):** true — raw GPS exposed to parent.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-SEC-004 — Selected tracker denied without consent

**Severity:** `CRITICAL`
**Legal:** `Luật 91/2025, ADR-010`
**Feature Under Test:** `TrackingVisibilityService.canViewSelectedTracker()`
**Test File:** `src/test/java/com/ventourkids/features/tracking/security/TrackingSecurityTest.java`
**TDD Phase:** 🔴 RED

**Test Steps:**
1. Arrange: FX-TRK-011 (selectedTrackerAllowed = false)
2. Act: `canViewSelectedTracker(parentAccountId, assignmentId)`
3. Assert: returns false

**Expected Result (PASS):** false — visibility denied.
**Expected Result (FAIL):** true — location exposed without consent.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-SEC-005 — TrackAsia API key không hardcode

**Severity:** `HIGH`
**Feature Under Test:** Configuration
**Test File:** `src/test/java/com/ventourkids/features/tracking/security/TrackingSecurityTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-032`
**Oracle Source:** `ADR-006, EDS §19 C5`

**Test Steps:**
1. Grep source code for hardcoded API key patterns
2. Assert: No occurrences of TrackAsia API key in source files

**Expected Result (PASS):** No hardcoded keys.
**Expected Result (FAIL):** Key found in source.

**Current Status:** 🔴 Not written
**Implementation Note:** Có thể dùng static analysis hoặc grep-based test.

---

#### TRK-PROD-TC-SEC-006 — No token/device secret in logs

**Severity:** `CRITICAL`
**Legal:** `Luật 91/2025, Project Context §6`
**Feature Under Test:** Logging configuration
**Test File:** `src/test/java/com/ventourkids/features/tracking/security/TrackingSecurityTest.java`
**TDD Phase:** 🔴 RED

**Test Steps:**
1. Ingest telemetry (both valid and invalid secret)
2. Capture log output
3. Assert: Logs do NOT contain deviceSecret value, JWT token, or API key

**Expected Result (PASS):** No sensitive data in logs.
**Expected Result (FAIL):** Secret/token found in log output.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-SEC-007 — Invalid device secret (MQTT path)

**Severity:** `CRITICAL`
**Feature Under Test:** MQTT ingestion security
**Test File:** `src/test/java/com/ventourkids/features/tracking/security/TrackingSecurityTest.java`
**TDD Phase:** 🔴 RED

**Test Steps:**
1. Send MQTT payload with invalid secret
2. Assert: No telemetry event persisted

**Expected Result (PASS):** Rejected silently.
**Expected Result (FAIL):** Event saved.

**Current Status:** 🔴 Not written

---

### 4.4 Mobile Tests / Manual QA

---

#### TRK-PROD-TC-MOB-001 — TrackAsia map loads thành công

**Severity:** `HIGH`
**Feature Under Test:** `trackasia_gl` widget initialization
**Test File:** `test/features/tracking/presentation/tracking_map_screen_test.dart`
**TDD Phase:** 🔴 RED

**Test Steps:**
1. Render tracking map screen with valid mock data
2. Assert: Map widget renders without crash

**Expected Result (PASS):** Map visible.
**Expected Result (FAIL):** Crash or blank screen.

**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-MOB-002 — Marker hiển thị theo tọa độ backend

**Severity:** `HIGH`
**Test Steps:** Mock API returns TrackerLocationDto → marker at correct position
**Expected Result (PASS):** Marker rendered at (lat, lng).
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-MOB-003 — Marker cập nhật khi location thay đổi

**Severity:** `HIGH`
**Test Steps:** API re-fetch returns new coordinates → marker moves
**Expected Result (PASS):** Marker position updated.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-MOB-004 — Trạng thái ACTIVE hiển thị

**Severity:** `MEDIUM`
**Test Steps:** Backend returns state=ACTIVE → green indicator
**Expected Result (PASS):** Active state badge visible.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-MOB-005 — Trạng thái LOW_BATTERY hiển thị

**Severity:** `MEDIUM`
**Test Steps:** Backend returns state=LOW_BATTERY → orange/warning indicator
**Expected Result (PASS):** Low battery indicator visible.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-MOB-006 — Trạng thái OFFLINE/STALE hiển thị

**Severity:** `MEDIUM`
**Test Steps:** Backend returns state=OFFLINE → grey/red indicator + "Last Known"
**Expected Result (PASS):** Offline state + last known time visible.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-MOB-007 — Lỗi 401 hiển thị rõ ràng

**Severity:** `HIGH`
**Test Steps:** API returns 401 → show login prompt
**Expected Result (PASS):** User prompted to login.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-MOB-008 — Lỗi 403 hiển thị rõ ràng

**Severity:** `HIGH`
**Test Steps:** API returns 403 → show access denied message
**Expected Result (PASS):** Access denied message visible.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-MOB-009 — Không render marker khi backend deny visibility

**Severity:** `CRITICAL`
**Test Steps:** API returns empty array → no markers on map
**Expected Result (PASS):** Empty state message, no markers.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-MOB-010 — Xử lý lỗi thiếu cấu hình TrackAsia

**Severity:** `MEDIUM`
**Test Steps:** Missing TrackAsia style URL → fallback message
**Expected Result (PASS):** Error message, no crash.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-MOB-011 — Mobile hiển thị route polyline

**Severity:** `MEDIUM`
**Test Steps:** Backend returns routeSummary with polyline → decode and render
**Expected Result (PASS):** Polyline drawn on map.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-MOB-012 — Mobile hiển thị ETA

**Severity:** `MEDIUM`
**Test Steps:** Backend returns routeSummary.estimatedArrival → ETA displayed
**Expected Result (PASS):** ETA text visible.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-MOB-013 — Mobile hiển thị geofence status

**Severity:** `MEDIUM`
**Test Steps:** Backend returns geofenceStatus → status badge/indicator
**Expected Result (PASS):** Geofence status visible.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-MOB-014 — Phone-as-tracker gửi GPS qua REST

**Severity:** `HIGH`
**Test Steps:** Enable phone-as-tracker → POST telemetry with phone GPS
**Expected Result (PASS):** Telemetry accepted by backend.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-MOB-015 — Phone-as-tracker dừng gửi khi tắt

**Severity:** `HIGH`
**Test Steps:** Disable phone-as-tracker → no more POST requests
**Expected Result (PASS):** No location sending after disable.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-MOB-016 — Không log token/device secret

**Severity:** `CRITICAL`
**Test Steps:** Check mobile app logs during tracking → no sensitive data
**Expected Result (PASS):** No secrets in logs.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-MOB-017 — Không sử dụng dữ liệu thật

**Severity:** `CRITICAL`
**Test Steps:** All test fixtures use synthetic data only
**Expected Result (PASS):** No real child/school/GPS data.
**Current Status:** 🔴 Not written

---

### 4.5 Web Tests / Manual QA

---

#### TRK-PROD-TC-WEB-001 — Web Tracking Dashboard load thành công

**Severity:** `HIGH`
**Feature Under Test:** Tracking dashboard page
**Test File:** `src/features/tracking/__tests__/TrackingDashboard.test.jsx` (hoặc manual QA)
**TDD Phase:** 🔴 RED

**Test Steps:**
1. Navigate to tracking dashboard with valid session
2. Assert: Page renders without error, map visible

**Expected Result (PASS):** Dashboard loaded.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-002 — Web gọi backend location snapshot API đúng contract

**Severity:** `HIGH`
**Test Steps:** Monitor network → GET /api/v1/tracking/locations with correct params
**Expected Result (PASS):** API called with operationPlanId, Authorization header.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-003 — Web hiển thị marker theo tọa độ backend

**Severity:** `HIGH`
**Test Steps:** Backend returns location → marker on map
**Expected Result (PASS):** Marker at correct position.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-004 — Web cập nhật marker khi location thay đổi

**Severity:** `HIGH`
**Test Steps:** Re-fetch returns new coords → marker moves
**Expected Result (PASS):** Marker position updated.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-005 — Web hiển thị group/vehicle tracker

**Severity:** `HIGH`
**Test Steps:** Backend returns VEHICLE target → vehicle marker displayed
**Expected Result (PASS):** Vehicle marker visible with plate info.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-006 — Web chỉ hiển thị selected tracker khi backend cho phép

**Severity:** `CRITICAL`
**Test Steps:** Backend returns SELECTED_STUDENT only when visibility=true → marker shown; when not returned → no marker
**Expected Result (PASS):** Follows backend visibility.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-007 — Web hiển thị trạng thái ACTIVE

**Severity:** `MEDIUM`
**Expected Result (PASS):** Green badge for ACTIVE.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-008 — Web hiển thị trạng thái LOW_BATTERY

**Severity:** `MEDIUM`
**Expected Result (PASS):** Orange/warning badge.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-009 — Web hiển thị trạng thái OFFLINE/STALE

**Severity:** `MEDIUM`
**Expected Result (PASS):** Grey/red badge + "Last Known" label.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-010 — Web hiển thị route polyline

**Severity:** `MEDIUM`
**Test Steps:** Backend returns routeSummary → polyline drawn
**Expected Result (PASS):** Route line visible on map.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-011 — Web hiển thị ETA

**Severity:** `MEDIUM`
**Expected Result (PASS):** ETA text/badge displayed.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-012 — Web hiển thị geofence status

**Severity:** `MEDIUM`
**Expected Result (PASS):** Geofence zone/status visible.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-013 — Web hiển thị lỗi 401 rõ ràng

**Severity:** `HIGH`
**Test Steps:** Session expired → API 401 → redirect login
**Expected Result (PASS):** User redirected to login.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-014 — Web hiển thị lỗi 403 rõ ràng

**Severity:** `HIGH`
**Test Steps:** Insufficient role → API 403 → access denied banner
**Expected Result (PASS):** Banner displayed.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-015 — Web không render marker khi backend deny visibility

**Severity:** `CRITICAL`
**Test Steps:** API returns empty → no markers
**Expected Result (PASS):** Empty state displayed.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-016 — Web xử lý lỗi thiếu cấu hình TrackAsia map

**Severity:** `MEDIUM`
**Test Steps:** Missing map style URL → error message
**Expected Result (PASS):** Error handled, no crash.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-017 — Web không log access token

**Severity:** `CRITICAL`
**Test Steps:** Check browser console during tracking → no token logged
**Expected Result (PASS):** No token in console.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-018 — Web không log device secret

**Severity:** `CRITICAL`
**Expected Result (PASS):** No device secret in console/network tab.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-019 — Web không hiển thị raw GPS/LBS cho role không có quyền

**Severity:** `CRITICAL`
**Test Steps:** Login as Parent → no raw telemetry endpoint accessible
**Expected Result (PASS):** No raw data visible.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-020 — Web không dùng dữ liệu thật

**Severity:** `CRITICAL`
**Expected Result (PASS):** All test data is synthetic.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-021 — Web không subscribe trực tiếp Mosquitto

**Severity:** `CRITICAL`
**Test Steps:** Inspect web code → no MQTT client connection
**Expected Result (PASS):** No MQTT subscribe in web code.
**Current Status:** 🔴 Not written

---

#### TRK-PROD-TC-WEB-022 — Web không gọi trực tiếp TrackAsia APIs

**Severity:** `HIGH`
**Test Steps:** Inspect network tab → no direct TrackAsia API calls
**Expected Result (PASS):** All map data comes from backend API.
**Current Status:** 🔴 Not written

---

## 5. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN (commit) | 🔵 REFACTOR note |
|-------|-----------|-----------------|-------------------|------------------|
| `TRK-PROD-TC-001` | `TelemetryServiceTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-002` | `TelemetryControllerTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-003` | `TelemetryServiceTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-004` | `TelemetryControllerTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-005` | `MqttTelemetryListenerTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-006` | `MqttTelemetryListenerTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-007` | `TelemetryServiceTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-008` | `TelemetryServiceTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-012` | `TrackerStateServiceTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-013` | `TrackerStateServiceTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-018` | `TrackAsiaAdapterTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-019` | `TrackAsiaAdapterTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-021` | `TrackAsiaAdapterTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-023` | `TelemetryServiceTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-025` | `GeofenceServiceTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-026` | `GeofenceServiceTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-027` | `GeofenceServiceTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-028` | `GeofenceServiceTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-029` | `TelemetryServiceTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-INT-001` | `TelemetryIntegrationTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-INT-002` | `LocationSnapshotIntegrationTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-SEC-001` | `TrackingSecurityTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-SEC-002` | `TrackingSecurityTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-SEC-003` | `TrackingSecurityTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-SEC-004` | `TrackingSecurityTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-SEC-005` | `TrackingSecurityTest.java` | `[ ]` | `___` | |
| `TRK-PROD-TC-SEC-006` | `TrackingSecurityTest.java` | `[ ]` | `___` | |

### 5.1 Red Gate Protocol (CASE 2.0 — GATE-2)

> Trước khi implement, chạy toàn bộ test suite với empty/throw stub.
> Mọi test PHẢI FAIL. Nếu test PASS ngay → **AP-AI-002 detected** → reject và rewrite.

**Stub cho Red Phase:**

```java
// Red Phase — implementation stub (PHẢI throw)
public class TelemetryService implements TelemetryIngestionService {
    @Override
    public void ingestFromRest(RestTelemetryRequest dto) {
        throw new UnsupportedOperationException("Not implemented — Red Phase stub");
    }

    @Override
    public void ingestFromMqtt(MqttTelemetryPayload payload) {
        throw new UnsupportedOperationException("Not implemented — Red Phase stub");
    }
}

public class TrackerStateService {
    public TrackerState calculateState(GpsDevice device, TelemetryEvent event) {
        throw new UnsupportedOperationException("Not implemented — Red Phase stub");
    }
}

public class GeofenceService {
    public GeofenceCheckResult checkGeofence(BigDecimal lat, BigDecimal lng, List<GeofenceZone> zones) {
        throw new UnsupportedOperationException("Not implemented — Red Phase stub");
    }
}

public class TrackAsiaAdapter {
    public GeocodingResult reverseGeocode(BigDecimal lat, BigDecimal lng) {
        throw new UnsupportedOperationException("Not implemented — Red Phase stub");
    }
}
```

**Red Gate Verification:**

| TC ID | Stub Result | Expected | Actual | Root Cause (nếu PASS) |
|-------|-------------|----------|--------|------------------------|
| `TRK-PROD-TC-001` | `throw('Not implemented')` | 🔴 FAIL | ☐ FAIL ☐ PASS | ☐ Tautology ☐ Shared state ☐ Hallucinated import |
| `TRK-PROD-TC-003` | `throw('Not implemented')` | 🔴 FAIL | ☐ FAIL ☐ PASS | |
| `TRK-PROD-TC-005` | `throw('Not implemented')` | 🔴 FAIL | ☐ FAIL ☐ PASS | |
| `TRK-PROD-TC-012` | `throw('Not implemented')` | 🔴 FAIL | ☐ FAIL ☐ PASS | |
| `TRK-PROD-TC-025` | `throw('Not implemented')` | 🔴 FAIL | ☐ FAIL ☐ PASS | |
| *(tất cả TC khác)* | `throw('Not implemented')` | 🔴 FAIL | ☐ FAIL ☐ PASS | |

**Red Gate Evidence:**

- Stub commit hash: `___`
- Tất cả FAIL? ☐ Yes → **GATE-2 PASS** (T2→T3) → tiếp tục implement
- Nếu bất kỳ test PASS: Dừng lại. Xác định root cause. Rewrite test.

---

## 6. Entry / Exit Criteria

### Entry Criteria (Điều kiện bắt đầu)

- [ ] EDS `VTK-TRK-PROD-IMP-001` đã tồn tại và được review
- [ ] Logic Issues (Section 2) đã được ghi nhận
- [ ] Test fixtures (Section 3 TDS-05) đã được chuẩn bị
- [ ] Flyway migration cho feature này đã được approved
- [ ] External services mock strategy đã rõ:
  - TrackAsia: Mock HTTP responses trong unit test, integration test dùng WireMock hoặc mock server
  - Mosquitto: Mock message listener trong unit test, integration test có thể dùng embedded MQTT broker hoặc Testcontainers
- [ ] Web test environment strategy đã rõ: Vitest/RTL cho component test, manual QA cho E2E
- [ ] Mobile test environment strategy đã rõ: flutter_test cho widget/viewmodel, manual QA cho device testing

### Exit Criteria (Điều kiện kết thúc — DoD)

- [ ] Tất cả backend unit tests pass (JUnit 5)
- [ ] Tất cả backend integration tests pass
- [ ] Tất cả security tests pass
- [ ] Web manual QA checklist pass (TRK-PROD-TC-WEB-*)
- [ ] Mobile manual QA checklist pass (TRK-PROD-TC-MOB-*)
- [ ] Không skip test
- [ ] Không log PII, token, device secret
- [ ] Coverage target: ≥ 80% lines cho backend tracking module mới
- [ ] Red Gate (§5.1) — tất cả tests FAIL với empty/throw stub trước khi implement

**Exit Criteria bổ sung — CASE 2.0:**

- [ ] **Red Gate (§5.1)** — tất cả tests FAIL với empty/throw stub
- [ ] **Contract Existence** — mọi import trong test files đều resolve
- [ ] **Props Isolation** — không có shared mutable state giữa tests
- [ ] **Oracle Source** — mọi expected value có ghi rõ nguồn (BR/ADR/FR)

### Suspension Criteria

- Mosquitto broker không khả dụng trong test environment
- TrackAsia API contract thay đổi
- Migration conflict với branch khác
- CI pipeline broken

---

## 7. Rollback Plan

```bash
# Revert migration (dev only)
# Flyway: flyway repair + re-run from previous version
# Hoặc: tạo DOWN migration cho geofence_zones, geofence_events, caches

# Revert implementation files
git checkout -- src/main/java/com/ventourkids/features/tracking/
git checkout -- src/test/java/com/ventourkids/features/tracking/

# Disable MQTT listener nếu cần
# spring.mqtt.tracking.enabled=false

# Disable TrackAsia adapter nếu external service lỗi
# trackasia.enabled=false → fallback to location-only response

# Disable web map feature flag nếu map config lỗi
# VITE_TRACKING_MAP_ENABLED=false

# Disable mobile phone-as-tracker mode nếu phát sinh lỗi privacy/location permission
# Feature flag: phone_as_tracker_enabled=false

# Fallback to location-only response nếu route/ETA/geocoding lỗi
# TrackAsiaAdapter returns GeocodingResult(null) / RouteResult(null) → pipeline continues
```

---

## 8. CASE 2.0 Anti-Pattern Detection (AI-Assisted TCs)

| AP-ID | Anti-Pattern | Dấu hiệu trong TDD spec | Check | Gate chặn |
|-------|-------------|--------------------------|-------|-----------|
| AP-AI-001 | Unconstrained Generation | TC không reference ADR/TDS constraint nào | ☐ | G-0 |
| AP-AI-002 | Green-from-Birth | Test PASS với empty/throw stub (§5.1) | ☐ | G-2 ★ |
| AP-AI-003 | Implicit Decision | Test assume architecture decision không có ADR | ☐ | G-1 |
| AP-AI-004 | Layer Violation | Test verify controller có business logic | ☐ | G-4 |
| AP-AI-005 | Hallucinated Contract | Test import service/type không tồn tại trong codebase | ☐ | G-3 |

**Kết quả review:**

- [ ] Không phát hiện anti-pattern nào → TDD spec approved
- [ ] Phát hiện AP → ghi vào bảng dưới → fix trước khi implement

| AP detected | TC ID | Mô tả | Fix action | Fixed? |
|------------|-------|-------|------------|--------|
| — | — | — | — | ☐ |

---

*TDD Template v2.0 — Tracking Product Integration*
*Document ID: VTK-TRK-PROD-TDD-001*
*Sections đánh dấu ⭐ là bổ sung từ CASE 2.0 methodology.*
