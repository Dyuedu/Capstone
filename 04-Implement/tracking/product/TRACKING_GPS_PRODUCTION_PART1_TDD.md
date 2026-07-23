# TEST-DRIVEN DEVELOPMENT SPECIFICATION

# Đặc tả Kiểm thử — GPS Tracking Production Readiness Part 1

| Field | Value |
| --- | --- |
| **Document ID** | `VTK-TRK-GPS-PROD-P1-TDD-001` |
| **Version** | `1.0` |
| **Date** | `2026-07-07` |
| **Status** | `Draft` |
| **Companion EDS** | `TRACKING_GPS_PRODUCTION_PART1_EDS.md` |
| **Parallel Workstream** | `Part 1 — backend data foundation, ingestion, MQTT, device lifecycle, state, retention, observability` |
| **Classification** | `Internal — Confidential` |

---

## 1. Test Strategy

Part 1 tests must be written before production code changes. Use synthetic data only.

Test layers:

- Unit: HMAC, payload validation, state calculation, target validation.
- Repository/migration: constraints, indexes, retention queries.
- Integration: REST ingestion, MQTT handler/runtime, device lifecycle APIs.
- Security: invalid credential, replay, duplicate, rate limit, no secret logging.
- Operations: metrics and scheduled jobs.

## 2. Fixtures

| Fixture | Value |
| --- | --- |
| `FX-P1-DEVICE-REST` | `deviceCode=VTK-GPS-REST-001`, `credentialRef=cred-rest-001`, secret from test config. |
| `FX-P1-DEVICE-MQTT` | `deviceCode=VTK-GPS-MQTT-001`, `credentialRef=cred-mqtt-001`, secret from test config. |
| `FX-P1-PLAN` | Approved/locked `operation_plan_id`. |
| `FX-P1-ASSIGNMENT-VEHICLE` | Active vehicle assignment for REST device. |
| `FX-P1-ASSIGNMENT-STUDENT` | Active selected-student assignment with school authorization. |
| `FX-P1-ADMIN` | JWT role `ADMIN`. |
| `FX-P1-TOUR-MANAGER` | JWT role `TOUR_MANAGER`. |
| `FX-P1-GUIDE` | JWT role `TOUR_GUIDE`. |

## 3. Migration and Schema Tests

### TRK-P1-DB-001 — operation plan FK exists

Given migration is applied  
When inserting `tracker_assignments.operation_plan_id` that does not exist  
Then insert fails with FK violation.

### TRK-P1-DB-002 — one active assignment per device

Given one active assignment exists for a device  
When creating a second active assignment for the same device  
Then insert/update fails.

### TRK-P1-DB-003 — inactive historical assignment allowed

Given an inactive assignment exists for a device  
When creating one active assignment for the same device  
Then insert succeeds.

### TRK-P1-DB-004 — duplicate nonce rejected

Given telemetry event exists with `(device_id, nonce_hash)`  
When inserting another event with same pair  
Then insert fails.

### TRK-P1-DB-005 — duplicate event ID rejected

Given telemetry event exists with `(device_id, event_id)`  
When inserting another event with same pair  
Then insert fails.

### TRK-P1-DB-006 — duplicate recordedAt sequence rejected

Given telemetry event exists with `(device_id, recorded_at, sequence_no)`  
When inserting another event with same tuple  
Then insert fails.

### TRK-P1-DB-007 — latest telemetry index is used

Given telemetry table has many rows  
When querying latest telemetry by assignment  
Then query plan uses `idx_telemetry_assignment_recorded_at` or equivalent indexed path.

### TRK-P1-DB-008 — legacy tables are absent

Given production schema is loaded  
When querying catalog for `tracker` and `location_history`  
Then no public tables with those names exist.

## 4. Device Lifecycle Tests

### TRK-P1-DEV-001 — register device

Given admin request with unique `deviceCode` and `credentialRef`  
When calling `POST /api/v1/tracking/devices`  
Then `gps_devices` row is created with `credential_status=ACTIVE` and `tracker_state=UNASSIGNED`.

### TRK-P1-DEV-002 — duplicate device code rejected

Given a device code already exists  
When registering another device with same code  
Then API returns conflict.

### TRK-P1-DEV-003 — rotate credential

Given active device  
When admin rotates credential  
Then old credential is not accepted and new credential is accepted.

### TRK-P1-DEV-004 — revoked credential rejects telemetry

Given device credential status is `REVOKED`  
When telemetry is submitted with valid old HMAC  
Then API returns unauthorized and writes rejected ingestion log.

### TRK-P1-DEV-005 — retire device

Given device is active and unassigned  
When admin retires device  
Then device cannot be assigned or ingest telemetry.

### TRK-P1-DEV-006 — assign selected student validates target exists

Given no student exists for `target_id`  
When creating `SELECTED_STUDENT` assignment  
Then API returns validation error.

### TRK-P1-DEV-007 — GROUP target rejected in MVP

Given assignment request `targetType=GROUP`  
When creating assignment  
Then API rejects unless feature flag explicitly enables group tracking.

## 5. REST Ingestion Tests

### TRK-P1-REST-001 — valid REST telemetry accepted

Given active device and active assignment  
When valid signed REST payload is submitted  
Then response is success, `telemetry_events` row is inserted, assignment id is linked, and device last seen is updated.

### TRK-P1-REST-002 — invalid HMAC rejected

Given active device  
When payload signature does not match canonical payload  
Then API returns unauthorized and no telemetry event is inserted.

### TRK-P1-REST-003 — replay nonce rejected

Given nonce has already been used by the device  
When same nonce is submitted again  
Then API returns conflict.

### TRK-P1-REST-004 — duplicate event rejected

Given event ID has already been used by the device  
When same event ID is submitted again  
Then API returns conflict.

### TRK-P1-REST-005 — out-of-order sequence rejected

Given latest accepted sequence is 10  
When sequence 9 or 10 is submitted  
Then API returns conflict.

### TRK-P1-REST-006 — invalid coordinate rejected

Given latitude is outside -90..90 or longitude outside -180..180  
When submitted  
Then API returns validation error.

### TRK-P1-REST-007 — timestamp drift rejected

Given `recordedAt` is outside configured drift tolerance  
When submitted  
Then API returns validation error.

### TRK-P1-REST-008 — oversized payload rejected

Given request body exceeds configured payload limit  
When submitted  
Then API returns payload too large or validation error.

### TRK-P1-REST-009 — low battery sets low battery state

Given valid telemetry with `batteryLevel=12`  
When accepted  
Then `gps_devices.tracker_state=LOW_BATTERY`.

## 6. MQTT Tests

### TRK-P1-MQTT-001 — valid MQTT telemetry accepted

Given MQTT message on `ventourkids/tracking/devices/VTK-GPS-MQTT-001/telemetry`  
When payload is valid and signed  
Then telemetry is accepted with `ingestion_source=MQTT`.

### TRK-P1-MQTT-002 — topic device code used when payload code missing

Given MQTT payload has empty `deviceCode`  
When topic has valid device code  
Then topic device code is used.

### TRK-P1-MQTT-003 — mismatched device code rejected

Given topic device code differs from payload device code  
When message is handled  
Then message is rejected or logged according to security policy.

### TRK-P1-MQTT-004 — invalid JSON logged

Given MQTT payload is invalid JSON  
When handled  
Then no telemetry event is inserted and rejected ingestion log is written.

### TRK-P1-MQTT-005 — runtime subscription enabled

Given `spring.mqtt.tracking.enabled=true`  
When app starts  
Then MQTT client subscribes to configured topic and exposes connection metric.

## 7. Tracker State Tests

### TRK-P1-STATE-001 — no last seen means unassigned

Given device has no `last_seen_at` and no active assignment  
When state job runs  
Then state is `UNASSIGNED`.

### TRK-P1-STATE-002 — active device remains active

Given last telemetry is newer than stale threshold and battery >= 20  
When state job runs  
Then state is `ACTIVE`.

### TRK-P1-STATE-003 — stale threshold

Given last telemetry age exceeds stale threshold but not offline threshold  
When state job runs  
Then state is `STALE`.

### TRK-P1-STATE-004 — offline threshold

Given last telemetry age exceeds offline threshold  
When state job runs  
Then state is `OFFLINE`.

### TRK-P1-STATE-005 — replaced assignment sets replaced

Given assignment is replaced  
When state job runs  
Then old device state is `REPLACED`.

### TRK-P1-STATE-006 — policy threshold loaded from system policies

Given `TRACKING_STALE_MINUTES` is changed  
When state job runs  
Then stale transition uses updated policy value.

## 8. Retention and Trace Tests

### TRK-P1-RET-001 — old telemetry deleted by policy

Given telemetry older than `LOCATION_TELEMETRY.retention_days`  
When retention job runs  
Then old telemetry is deleted in batches.

### TRK-P1-RET-002 — recent telemetry preserved

Given telemetry inside retention window  
When retention job runs  
Then row remains.

### TRK-P1-TRACE-001 — accepted telemetry trace linked

Given telemetry is accepted  
When ingestion log is written  
Then log has `validation_status=ACCEPTED` and `telemetry_event_id`.

### TRK-P1-TRACE-002 — rejected telemetry trace has failure code

Given telemetry fails validation  
When ingestion log is written  
Then log has `validation_status=REJECTED`, failure code, payload hash, and no secret.

### TRK-P1-TRACE-003 — no secret in logs

Given valid and invalid telemetry submissions  
When application logs are inspected  
Then no credential secret, raw Authorization header, or raw device secret appears.

## 9. Observability Tests

### TRK-P1-OBS-001 — accepted metric increments

Given valid telemetry  
When accepted  
Then accepted counter increments.

### TRK-P1-OBS-002 — invalid signature metric increments

Given invalid signature  
When rejected  
Then invalid signature counter increments.

### TRK-P1-OBS-003 — MQTT connection metric exposed

Given MQTT is enabled  
When app starts and connects/disconnects  
Then connection state metric changes.

## 10. Exit Criteria

- All tests in this file pass.
- Migration can run on clean DB and updated Supabase backup schema.
- No code references public tables `tracker` or `location_history`.
- REST and MQTT ingestion share signature/replay validation.
- Scheduled tracker state and retention jobs are tested.
- Logs and metrics prove operational readiness without leaking secrets.

## 11. Antigravity Test Implementation Plan

This section converts the test list into concrete files and classes.

### 11.1 Test Files to Create or Extend

Create these new tests if they do not already exist:

```text
05-Development/ventourkid-api/src/test/java/com/ventourkids/features/tracking/repository/TrackingSchemaMigrationTest.java
05-Development/ventourkid-api/src/test/java/com/ventourkids/features/tracking/service/DeviceRegistryServiceTest.java
05-Development/ventourkid-api/src/test/java/com/ventourkids/features/tracking/service/DeviceCredentialRotationServiceTest.java
05-Development/ventourkid-api/src/test/java/com/ventourkids/features/tracking/service/TrackingRetentionServiceTest.java
05-Development/ventourkid-api/src/test/java/com/ventourkids/features/tracking/service/TrackerStateRefreshServiceTest.java
05-Development/ventourkid-api/src/test/java/com/ventourkids/features/tracking/service/TelemetryIngestionLogServiceTest.java
05-Development/ventourkid-api/src/test/java/com/ventourkids/features/tracking/controller/TrackingDeviceAdminControllerTest.java
```

Extend existing tests:

```text
TelemetryServiceTest.java
TelemetryControllerTest.java
MqttTelemetryListenerTest.java
TrackerAssignmentServiceTest.java
TrackerStateServiceTest.java
TrackingSecurityTest.java
TelemetryTestFactory.java
```

### 11.2 Test Factory Requirements

Extend `TelemetryTestFactory` with:

```java
static RestTelemetryRequest signedRequest(String deviceCode, String secret, long sequenceNo, Instant recordedAt)
static RestTelemetryRequest signedRequestWithNonce(String deviceCode, String secret, String nonce)
static RestTelemetryRequest requestWithInvalidSignature()
static RestTelemetryRequest requestWithTimestamp(Instant recordedAt)
static String hmacBase64(String secret, RestTelemetryRequest request)
static String canonicalPayload(RestTelemetryRequest request)
static GpsDevice activeDevice(String deviceCode, String credentialRef)
static TrackerAssignment vehicleAssignment(GpsDevice device, UUID operationPlanId)
static TrackerAssignment selectedStudentAssignment(GpsDevice device, UUID operationPlanId, UUID studentId)
```

The test factory must mirror production canonical payload. If canonical logic changes, tests must fail until both production and factory are updated intentionally.

### 11.3 Mocking Rules

- Mock repositories for pure service tests.
- Use `@WebMvcTest` or project-standard controller test style for controller tests.
- Use `@SpringBootTest` only for integration/security tests that need filters/config.
- Do not require external MQTT broker in unit tests; mock runtime client if introduced.
- Do not require Supabase network.
- Do not use real secrets from `.env`.

### 11.4 Red-Green Task Order

Implement in this order:

1. `TrackingSchemaMigrationTest` catalog assertions fail.
2. Add Flyway migration, make DB assertions pass.
3. Extend `TelemetryTestFactory` with signed request helpers.
4. Add replay/duplicate/out-of-order tests in `TelemetryServiceTest`.
5. Implement service changes until tests pass.
6. Add controller validation tests for timestamp drift/payload validation.
7. Add ingestion log service tests and implementation.
8. Add MQTT mismatch/invalid JSON tests and implementation.
9. Add device registry tests and implementation.
10. Add credential rotation/revoke tests and implementation.
11. Add tracker state refresh tests and scheduled service.
12. Add retention service tests and implementation.
13. Add metrics/log-sanitization regression tests.

### 11.5 Concrete Assertions for Existing Tests

Add these assertions to `TelemetryServiceTest`:

```text
- saved TelemetryEvent.assignmentId equals active assignment id.
- saved TelemetryEvent.ingestionSource equals REST or MQTT.
- saved TelemetryEvent.nonceHash is not raw nonce.
- saved TelemetryEvent.signatureHash is not raw signature.
- gpsDevice.lastAuthenticatedAt is updated to now-ish.
- gpsDevice.lastSeenAt equals request.recordedAt.
- gpsDevice.trackerState is LOW_BATTERY when battery < 20.
- repository save is never called when signature invalid.
```

Add these assertions to `MqttTelemetryListenerTest`:

```text
- invalid topic does not call TelemetryService.
- topic with nested slash in deviceCode is rejected.
- empty payload deviceCode uses topic code.
- mismatched payload/topic code is rejected according to final policy.
```

### 11.6 Catalog Query Snippets for Migration Test

Use JDBC or repository-native query:

```sql
SELECT COUNT(*) FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public'
  AND c.relname IN ('tracker', 'location_history');
```

Expected: `0`.

```sql
SELECT COUNT(*) FROM pg_indexes
WHERE schemaname = 'public'
  AND indexname IN (
    'uq_tracker_assignments_active_device',
    'uq_telemetry_device_nonce',
    'uq_telemetry_device_event',
    'uq_telemetry_device_recorded_sequence',
    'idx_tracker_assignments_plan_active',
    'idx_tracker_assignments_target_plan_active',
    'idx_telemetry_assignment_recorded_at',
    'idx_telemetry_device_recorded_at'
  );
```

Expected: `8`.

### 11.7 Test Data SQL for Integration Tests

Use synthetic UUIDs:

```sql
INSERT INTO operation_plans (id, booking_id, status, created_at, updated_at)
VALUES ('aaaaaaaa-1000-4000-8000-000000000001', gen_random_uuid(), 'APPROVED', NOW(), NOW());

INSERT INTO gps_devices (id, device_code, credential_ref, credential_status, tracker_state, created_at, updated_at)
VALUES ('bbbbbbbb-1000-4000-8000-000000000001', 'VTK-GPS-REST-001', 'cred-rest-001', 'ACTIVE', 'UNASSIGNED', NOW(), NOW());

INSERT INTO tracker_assignments (
  id, device_id, target_type, target_id, operation_plan_id, active, replaced,
  school_confirmed_authorization, assigned_at, created_at, updated_at
) VALUES (
  'cccccccc-1000-4000-8000-000000000001',
  'bbbbbbbb-1000-4000-8000-000000000001',
  'VEHICLE',
  'dddddddd-1000-4000-8000-000000000001',
  'aaaaaaaa-1000-4000-8000-000000000001',
  true, false, true, NOW(), NOW(), NOW()
);
```

### 11.8 Done Means

For Part 1, do not mark done until:

- `mvn test -Dtest=TelemetryServiceTest,TelemetryControllerTest,MqttTelemetryListenerTest,TrackerAssignmentServiceTest,TrackerStateServiceTest` passes.
- Newly added service/controller tests pass.
- Static search confirms no legacy table references.
- No test depends on `.env`.
- The implementation notes mention any skipped test and why.
