# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0

# Đặc tả Kỹ thuật — GPS Tracking Production Readiness Part 1

> **✅ Đối chiếu code (2026-07-29):** kiến trúc GPS production (MQTT ingest qua `MqttTelemetryListener`, telemetry HMAC/replay, Mosquitto dynamic security provisioning, device credential crypto/QR) khớp `features.tracking`. API surface đầy đủ + endpoint mới (`GET /devices/available`): xem banner `TRACKING_PRODUCT_INTEGRATION_EDS` v1.1. `ddl-auto: none`.

| Field | Value |
| --- | --- |
| **Document ID** | `VTK-TRK-GPS-PROD-P1-EDS-001` |
| **Version** | `1.0` |
| **Date** | `2026-07-07` |
| **Status** | `Draft` |
| **Document Owner** | `DuyHV — Tech Lead` |
| **Author** | `Codex — Engineering Spec Generator` |
| **Related Checklist** | `04-Implement/tracking_GPS_production_readiness_checklist.md` |
| **Parallel Workstream** | `Part 1 — Backend data foundation, device provisioning, ingestion, MQTT, tracker state, retention, observability` |
| **Companion TDD** | `TRACKING_GPS_PRODUCTION_PART1_TDD.md` |
| **Data Classification** | `Sensitive-PII / child location data` |
| **DPO Sign-off** | `[ ] Pending` |

---

## 1. Scope

Part 1 hoàn thiện nền backend để GPS tracking đủ an toàn cho production:

- Database constraints, indexes, retention, and audit tables.
- Device registry/provisioning lifecycle.
- REST and MQTT telemetry ingestion.
- Duplicate/replay/out-of-order protection.
- Tracker state calculation and scheduled status refresh.
- Raw/rejected telemetry trace for technical forensics.
- Backend observability and operational runbooks.

Part 1 không implement mobile rendering, parent visibility UI, selected-student trail screens, or TrackAsia UX. Những phần đó thuộc Part 2.

## 2. Requirement Traceability

| Source | Requirement |
| --- | --- |
| `BR-34` | GPS/LBS devices must be registered with unique device code and QR code before assignment. |
| `BR-35` | A tracker device can only be assigned to one active target at a time. |
| `BR-48` | Tracker replacement must record old/new device, actor, timestamp, reason. |
| `BR-52` | Telemetry payloads must include device identifier, UTC timestamp, coordinate/cell data, battery level, signal quality; invalid payloads must be rejected and logged. |
| `BR-65` | Sensitive record modifications must be audit logged. |
| `BR-68` | Location/telemetry retention must be configurable and automatically enforced. |
| `UC-TRK-01` | Register tracker device. |
| `UC-TRK-02` | Pair tracker with vehicle or selected student. |
| `UC-TRK-03` | Ingest telemetry. |
| `UC-TRK-06` | Deactivate or retire tracker. |

## 3. Current Schema Baseline

The current schema keeps the new tracking model:

- `gps_devices`
- `tracker_assignments`
- `telemetry_events`
- `device_replacement_logs`
- `raw_telemetry`
- `operation_plans`

Legacy tables `tracker` and `location_history` have been dropped from the updated backup and must not be reintroduced. `telemetry_events` is the source of truth for trail history and last-known location.

## 4. Architecture Decisions

### ADR-P1-001 — `telemetry_events` Is the Canonical Telemetry Store

All accepted telemetry writes go to `telemetry_events`. Any snapshot/cache is derived and must be rebuildable.

### ADR-P1-002 — Raw Trace Is Not Source of Truth

`raw_telemetry` may be kept only as technical ingestion trace. Production should replace or evolve it into `telemetry_ingestion_logs` with JSON payload, validation status, failure code, hashes, source metadata, and link to accepted `telemetry_events`.

### ADR-P1-003 — Device Secrets Are Never Stored in Plain Database Rows

`gps_devices.credential_ref` references a secret provider/config entry. The secret value must not be stored in `gps_devices`, logs, telemetry responses, or mobile/web clients.

### ADR-P1-004 — MQTT and REST Share the Same Verification Pipeline

REST and MQTT payloads use the same canonical payload, HMAC verification, nonce replay protection, sequence validation, and telemetry persistence path.

### ADR-P1-005 — Tracker State Is Calculated Consistently

`gps_devices.tracker_state` may be updated during ingest for immediate state, but stale/offline transitions must also be handled by a scheduled refresh using policy thresholds.

## 5. Database Changes

### 5.1 Constraints

Required Flyway migration:

```sql
ALTER TABLE tracker_assignments
  ADD CONSTRAINT fk_tracker_assignments_operation_plan
  FOREIGN KEY (operation_plan_id) REFERENCES operation_plans(id);

CREATE UNIQUE INDEX IF NOT EXISTS uq_tracker_assignments_active_device
  ON tracker_assignments(device_id)
  WHERE active = true;

CREATE UNIQUE INDEX IF NOT EXISTS uq_telemetry_device_nonce
  ON telemetry_events(device_id, nonce_hash);

CREATE UNIQUE INDEX IF NOT EXISTS uq_telemetry_device_event
  ON telemetry_events(device_id, event_id)
  WHERE event_id IS NOT NULL;

CREATE UNIQUE INDEX IF NOT EXISTS uq_telemetry_device_recorded_sequence
  ON telemetry_events(device_id, recorded_at, sequence_no)
  WHERE sequence_no IS NOT NULL;
```

`tracker_assignments.target_id` cannot have a single database FK because `target_type` is polymorphic. Part 1 must enforce this in service validation:

- `VEHICLE`: target must exist in the operation vehicle model when that model is available.
- `SELECTED_STUDENT`: target must exist in `students.id`.
- `GROUP`: remains rejected for MVP unless product scope changes.

### 5.2 Indexes

```sql
CREATE INDEX IF NOT EXISTS idx_tracker_assignments_plan_active
  ON tracker_assignments(operation_plan_id, active);

CREATE INDEX IF NOT EXISTS idx_tracker_assignments_target_plan_active
  ON tracker_assignments(target_type, target_id, operation_plan_id, active);

CREATE INDEX IF NOT EXISTS idx_telemetry_assignment_recorded_at
  ON telemetry_events(assignment_id, recorded_at DESC);

CREATE INDEX IF NOT EXISTS idx_telemetry_device_recorded_at
  ON telemetry_events(device_id, recorded_at DESC);
```

### 5.3 Ingestion Trace Table

Create `telemetry_ingestion_logs` or migrate `raw_telemetry` to equivalent shape:

```sql
CREATE TABLE IF NOT EXISTS telemetry_ingestion_logs (
  id UUID PRIMARY KEY,
  device_code VARCHAR(80),
  ingestion_source VARCHAR(10) NOT NULL,
  topic VARCHAR(255),
  payload_json JSONB,
  payload_hash VARCHAR(96) NOT NULL,
  signature_hash VARCHAR(96),
  nonce_hash VARCHAR(96),
  validation_status VARCHAR(20) NOT NULL,
  failure_code VARCHAR(80),
  failure_message VARCHAR(500),
  telemetry_event_id UUID REFERENCES telemetry_events(id),
  ip_address VARCHAR(64),
  user_agent VARCHAR(512),
  received_at TIMESTAMPTZ NOT NULL,
  CONSTRAINT ck_telemetry_ingestion_logs_source CHECK (ingestion_source IN ('REST', 'MQTT')),
  CONSTRAINT ck_telemetry_ingestion_logs_status CHECK (validation_status IN ('ACCEPTED', 'REJECTED'))
);
```

Do not store raw device secrets. Do not log full Authorization headers.

### 5.4 Retention

Implement scheduled retention for `LOCATION_TELEMETRY`:

- Accepted raw telemetry events: default 90 days unless policy overrides.
- Ingestion logs: default 90 days for rejected/accepted technical trace.
- Audit logs: follow audit retention policy, not telemetry retention.
- Deletion must be batch-limited and observable.

## 6. Device Provisioning

Required backend services:

- `DeviceRegistryService`
- `DeviceCredentialRotationService`
- `DeviceAvailabilityService`
- `DeviceProvisioningAuditService`

Required APIs:

| Method | Path | Roles | Purpose |
| --- | --- | --- | --- |
| `POST` | `/api/v1/tracking/devices` | `ADMIN`, `TOUR_MANAGER` | Register GPS device. |
| `GET` | `/api/v1/tracking/devices` | `ADMIN`, `TOUR_MANAGER` | List devices with state and assignment summary. |
| `PATCH` | `/api/v1/tracking/devices/{deviceId}/credential` | `ADMIN` | Rotate/revoke credential. |
| `PATCH` | `/api/v1/tracking/devices/{deviceId}/retire` | `ADMIN`, `TOUR_MANAGER` | Retire device. |
| `POST` | `/api/v1/tracking/assignments` | `TOUR_MANAGER` | Assign device to vehicle/selected student. |
| `POST` | `/api/v1/tracking/assignments/{assignmentId}/replace` | `TOUR_GUIDE`, `TOUR_MANAGER` | QR replacement. |

## 7. Telemetry Ingestion Contract

REST endpoint remains:

```text
POST /api/v1/tracking/device-telemetry
```

Payload:

```json
{
  "deviceCode": "VTK-GPS-001",
  "eventId": "00000000-0000-0000-0000-000000000001",
  "sequenceNo": 42,
  "nonce": "unique-nonce",
  "signature": "base64-hmac",
  "latitude": 21.028511,
  "longitude": 105.852598,
  "accuracyMeters": 5.0,
  "sourceType": "GPS",
  "batteryLevel": 85,
  "signalQuality": 90,
  "recordedAt": "2026-07-07T03:00:00Z"
}
```

Canonical payload order must stay stable:

```text
deviceCode|eventId|sequenceNo|nonce|latitude|longitude|recordedAt|accuracyMeters|sourceType|batteryLevel|signalQuality
```

Validation rules:

- `deviceCode`, `nonce`, `signature`, `latitude`, `longitude`, `sourceType`, `recordedAt` are required.
- Coordinates must be in valid range.
- `sourceType` must be `GPS` or `LBS`.
- Battery and signal must be 0..100 when present.
- Timestamp drift outside configured tolerance is rejected.
- Duplicate nonce is rejected.
- Duplicate event ID is rejected.
- Non-increasing sequence is rejected.
- Payload size is limited.

## 8. MQTT Runtime

Required:

- Spring MQTT client/subscription wiring, not only message handler class.
- Topic pattern: `ventourkids/tracking/devices/{deviceCode}/telemetry`.
- TLS-enabled broker configuration.
- Broker ACL so device can publish only to its own topic.
- Reconnect policy with backoff.
- Dead-letter or structured log for invalid MQTT messages.
- Metrics for connected/disconnected/reconnect count.

## 9. Tracker State

State inputs:

- `gps_devices.last_seen_at`
- latest accepted telemetry battery
- assignment active/replaced state
- policy thresholds from `system_policies`

Scheduled job:

- Runs every minute by default.
- Recalculates active assigned devices.
- Transitions to `STALE` or `OFFLINE` when no telemetry arrives.
- Emits alert/event when state crosses alert threshold.

## 10. Observability

Required metrics:

- `tracking.telemetry.accepted.count`
- `tracking.telemetry.rejected.count`
- `tracking.telemetry.invalid_signature.count`
- `tracking.telemetry.replay.count`
- `tracking.telemetry.duplicate.count`
- `tracking.telemetry.out_of_order.count`
- `tracking.telemetry.ingest.latency`
- `tracking.device.offline.count`
- `tracking.device.low_battery.count`
- `tracking.mqtt.connection.state`

Required logs:

- Structured JSON logs.
- No raw secrets.
- No raw PII beyond necessary technical IDs.

## 11. Implementation Boundaries for Parallel Work

Part 1 may edit:

- API migrations under `src/main/resources/db/migration`.
- Tracking backend entities/repositories/services/controllers for device provisioning and ingestion.
- MQTT configuration/runtime.
- Retention/scheduled jobs.
- Backend tests for these areas.

Part 1 should avoid:

- Mobile Flutter screens/widgets.
- Web tracking dashboard UI.
- Parent/teacher route visibility UI.
- Incident trail UI.

## 12. Acceptance Criteria

- All DB constraints and indexes are present.
- Legacy tables `tracker` and `location_history` are not referenced or recreated.
- REST telemetry accepts valid HMAC payloads and rejects invalid/replayed/duplicate/out-of-order payloads.
- MQTT telemetry uses the same validation path as REST.
- Device credential rotation/revoke works.
- One active device assignment per device is enforced.
- Stale/offline state transitions happen without new telemetry.
- Retention job removes old telemetry according to policy.
- Ingestion logs support accepted and rejected technical trace without storing secrets.

## 13. Antigravity Implementation Blueprint

This section is intentionally prescriptive. An implementation agent should follow it in order and avoid broad rewrites.

### 13.1 Existing Files to Inspect First

Read these files before editing:

```text
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/entity/GpsDevice.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/entity/TrackerAssignment.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/entity/TelemetryEvent.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/entity/DeviceReplacementLog.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/repository/GpsDeviceRepository.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/repository/TrackerAssignmentRepository.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/repository/TelemetryEventRepository.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/service/TelemetryService.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/service/TelemetrySignatureVerifier.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/service/DeviceCredentialService.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/service/TrackerStateService.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/service/TrackerAssignmentService.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/mqtt/MqttTelemetryListener.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/mqtt/MqttConfig.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/config/security/SecurityConfig.java
05-Development/ventourkid-api/src/test/java/com/ventourkids/features/tracking/testutil/TelemetryTestFactory.java
```

Do not re-add `tracker` or `location_history`. Search with:

```bash
rg -n "public\.tracker|location_history|last_known_lat|last_known_lng|last_heartbeat" 05-Development/ventourkid-api
```

### 13.2 Migration File Plan

Create one Flyway migration after the current highest version:

```text
05-Development/ventourkid-api/src/main/resources/db/migration/Vxx__gps_tracking_production_foundation.sql
```

Migration must be idempotent where possible:

1. Add FK from `tracker_assignments.operation_plan_id` to `operation_plans.id`.
2. Add active-device unique partial index.
3. Add telemetry replay/duplicate unique indexes.
4. Add query indexes.
5. Add `telemetry_ingestion_logs`.
6. Add `tracking_audit_events` only if Part 2 has not already created it. If both parts run in parallel, Part 1 should create only `telemetry_ingestion_logs`; Part 2 owns `tracking_audit_events`.

Migration guardrails:

- Do not drop unrelated tables.
- Do not edit `supabase_backup.sql` manually unless the user explicitly requests refreshing the dump.
- Use `CREATE INDEX IF NOT EXISTS`.
- PostgreSQL does not support `ADD CONSTRAINT IF NOT EXISTS`; use a `DO $$ BEGIN ... END $$;` block checking `pg_constraint`.

Example constraint guard:

```sql
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM pg_constraint WHERE conname = 'fk_tracker_assignments_operation_plan'
  ) THEN
    ALTER TABLE tracker_assignments
      ADD CONSTRAINT fk_tracker_assignments_operation_plan
      FOREIGN KEY (operation_plan_id) REFERENCES operation_plans(id);
  END IF;
END $$;
```

### 13.3 Java Files to Create

Create these files only if no equivalent already exists:

```text
features/tracking/entity/TelemetryIngestionLog.java
features/tracking/entity/TelemetryValidationStatus.java
features/tracking/repository/TelemetryIngestionLogRepository.java
features/tracking/service/TelemetryIngestionLogService.java
features/tracking/service/DeviceRegistryService.java
features/tracking/service/DeviceCredentialRotationService.java
features/tracking/service/TrackingRetentionService.java
features/tracking/service/TrackerStateRefreshService.java
features/tracking/controller/TrackingDeviceAdminController.java
features/tracking/dto/RegisterGpsDeviceRequest.java
features/tracking/dto/GpsDeviceDto.java
features/tracking/dto/RotateDeviceCredentialRequest.java
features/tracking/dto/CreateTrackerAssignmentRequest.java
features/tracking/dto/TrackerAssignmentDto.java
features/tracking/config/TrackingIngestionProperties.java
features/tracking/config/TrackingPolicyProperties.java
```

Package prefix:

```text
com.ventourkids.features.tracking
```

### 13.4 Java Files to Modify

Modify these existing files narrowly:

```text
TelemetryService.java
TelemetrySignatureVerifier.java
DeviceCredentialService.java
TrackerAssignmentService.java
TrackerStateService.java
MqttTelemetryListener.java
MqttConfig.java
GpsDeviceRepository.java
TrackerAssignmentRepository.java
TelemetryEventRepository.java
SecurityConfig.java
```

Expected modifications:

- `TelemetryService`: add timestamp drift validation, payload trace logging, metrics hooks, strict assignment linking, and explicit out-of-order error handling.
- `TelemetrySignatureVerifier`: keep canonical payload backward-stable; add tests before changing behavior.
- `DeviceCredentialService`: keep config-based secret lookup for now; expose rotation/revoke integration through credential status.
- `TrackerAssignmentService`: enforce target validation and active-device uniqueness at service level before DB exception.
- `TrackerStateService`: keep pure calculation; thresholds should be parameters, not hard-coded.
- `MqttTelemetryListener`: reject invalid topic, reject payload/topic mismatch, call common telemetry path.
- `SecurityConfig`: add admin endpoints with role/permission checks. Do not make admin device APIs public.

### 13.5 API Behavior Details

#### Register device

```http
POST /api/v1/tracking/devices
Authorization: Bearer <ADMIN or TOUR_MANAGER>
Content-Type: application/json
```

Request:

```json
{
  "deviceCode": "VTK-GPS-001",
  "credentialRef": "prod/gps/VTK-GPS-001/current",
  "initialState": "UNASSIGNED"
}
```

Response:

```json
{
  "success": true,
  "message": "GPS device registered",
  "data": {
    "id": "uuid",
    "deviceCode": "VTK-GPS-001",
    "credentialStatus": "ACTIVE",
    "trackerState": "UNASSIGNED",
    "lastSeenAt": null
  }
}
```

#### Create assignment

```http
POST /api/v1/tracking/assignments
Authorization: Bearer <TOUR_MANAGER>
Content-Type: application/json
```

Request:

```json
{
  "deviceId": "uuid",
  "operationPlanId": "uuid",
  "targetType": "SELECTED_STUDENT",
  "targetId": "student-uuid",
  "selectedTrackerReason": "Medical supervision during outdoor activity",
  "schoolConfirmedAuthorization": true
}
```

Validation:

- `deviceId` must exist and credential status must be `ACTIVE`.
- Device must not have another active assignment.
- `operationPlanId` must exist.
- `SELECTED_STUDENT` target must exist in `students`.
- `SELECTED_STUDENT` requires non-blank reason and `schoolConfirmedAuthorization=true`.
- `GROUP` rejected for MVP.

### 13.6 Error Code Mapping

Add or reuse codes in `TrackingErrorCodes.java`:

```text
INVALID_DEVICE_CREDENTIAL
TELEMETRY_VALIDATION_FAILED
TELEMETRY_DUPLICATE
TELEMETRY_OUT_OF_ORDER
REPLAY_DETECTED
DEVICE_ALREADY_ASSIGNED
DEVICE_NOT_ASSIGNABLE
TRACKING_TARGET_INVALID
TRACKING_TARGET_UNAUTHORIZED
MQTT_TOPIC_INVALID
PAYLOAD_TOO_LARGE
TELEMETRY_TIMESTAMP_DRIFT
AUDIT_REASON_REQUIRED
```

HTTP mapping:

- 400: validation, invalid topic, timestamp drift, payload too large.
- 401: invalid device credential.
- 403: valid auth but not allowed admin action.
- 404: device/assignment/operation plan not found.
- 409: duplicate, replay, already assigned, out of order.

### 13.7 Scheduled Jobs

Enable scheduling if not already enabled:

```text
@EnableScheduling
```

Jobs:

- `TrackerStateRefreshService.refreshTrackerStates()` every 60 seconds.
- `TrackingRetentionService.purgeExpiredTelemetry()` daily or configurable.

Job properties:

```yaml
tracking:
  state:
    refresh-interval-ms: 60000
    stale-minutes: 5
    offline-minutes: 15
  telemetry:
    timestamp-drift-minutes: 10
    max-payload-bytes: 8192
    retention-batch-size: 1000
```

If `system_policies.TRACKING_STALE_MINUTES` exists, prefer DB value over config default.

### 13.8 Metrics Implementation

Use Micrometer if present in project dependencies. If not present, add a tiny `TrackingMetricsService` wrapper that can be implemented later and tested with mocks.

Metric tags:

```text
source=REST|MQTT
deviceCodeHash=<sha256-prefix>
result=accepted|rejected
failureCode=<code>
```

Do not tag raw `deviceCode` if metrics backend is external.

### 13.9 Parallel Handoff Contract to Part 2

Part 1 must preserve these repository/service capabilities for Part 2:

```java
Optional<TelemetryEvent> findFirstByAssignmentIdOrderByRecordedAtDesc(UUID assignmentId);
List<TelemetryEvent> findByAssignmentIdAndRecordedAtBetweenOrderByRecordedAtAsc(UUID assignmentId, Instant from, Instant to);
List<TrackerAssignment> findByOperationPlanIdAndActiveTrue(UUID operationPlanId);
Optional<TrackerAssignment> findByTargetTypeAndTargetIdAndOperationPlanIdAndActiveTrue(...);
```

If method names differ, Part 1 must document them in code comments or TDD notes.

### 13.10 Verification Commands

From repo root:

```bash
cd 05-Development/ventourkid-api
mvn test -Dtest=TelemetryServiceTest,TelemetryControllerTest,MqttTelemetryListenerTest,TrackerStateServiceTest,TrackerAssignmentServiceTest
```

If full test suite is feasible:

```bash
cd 05-Development/ventourkid-api
mvn test
```

Static checks:

```bash
rg -n "public\.tracker|location_history|last_known_lat|last_known_lng|last_heartbeat" src/main src/test
rg -n "deviceSecret|credential.*=.*\"|secret.*VTK" src/main src/test
```
