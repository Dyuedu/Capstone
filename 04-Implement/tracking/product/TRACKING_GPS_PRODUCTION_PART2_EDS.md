# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0

# Đặc tả Kỹ thuật — GPS Tracking Production Readiness Part 2

> **✅ Đối chiếu code (2026-07-29):** realtime/vận hành (SSE `GET /stream` + `realtime-tickets`, alerts ack/resolve, incidents/SOS, vehicle journeys departure/arrival, snapshot/trail/ETA) khớp `features.tracking` (12 controller). API surface đầy đủ: xem banner `TRACKING_PRODUCT_INTEGRATION_EDS` v1.1.

| Field | Value |
| --- | --- |
| **Document ID** | `VTK-TRK-GPS-PROD-P2-EDS-001` |
| **Version** | `1.0` |
| **Date** | `2026-07-07` |
| **Status** | `Draft` |
| **Document Owner** | `DuyHV — Tech Lead` |
| **Author** | `Codex — Engineering Spec Generator` |
| **Related Checklist** | `04-Implement/tracking_GPS_production_readiness_checklist.md` |
| **Parallel Workstream** | `Part 2 — authorization, selected-student trail, last-known location, mobile/web UX, incident support, QA` |
| **Companion TDD** | `TRACKING_GPS_PRODUCTION_PART2_TDD.md` |
| **Data Classification** | `Sensitive-PII / child location data` |
| **DPO Sign-off** | `[ ] Pending` |

---

## 1. Scope

Part 2 completes the user-facing and incident-facing GPS tracking capabilities:

- Role/scope-based visibility for tracking locations.
- Selected-student trail and last-known location for child safety incidents.
- Sanitized DTOs for parent/teacher/tour guide/tour manager/admin.
- Mobile tracking map response mapping and multi-marker rendering.
- Optional trail polyline rendering for authorized roles.
- Raw telemetry access audit.
- UX states, TrackAsia fallback, and realtime/polling behavior.
- Production QA for role-based access and field scenarios.

Part 2 depends on Part 1 data model and accepted telemetry but should avoid editing ingestion internals unless required for DTO read models.

## 2. Requirement Traceability

| Source | Requirement |
| --- | --- |
| `BR-24` | School/delegated teacher manages tracker authorization status; parent may view authorization status in MVP. |
| `BR-28` | Individual tracker assignment requires school authorization, operational reason, device availability, and Tour Manager approval. |
| `BR-47` | Vehicle-based tracking is default; individual trackers only for selected higher-supervision students. |
| `BR-50` | Teacher, Tour Manager, Tour Operator Staff can view real-time vehicle tracking; parents get authorized summaries, not raw GPS. |
| `BR-51` | Selected individual tracker location is restricted to authorized operational roles; parents get summary only when authorized. |
| `BR-65` | Sensitive record actions must be audit logged. |
| `BR-68` | Retention controls post-tour visibility. |
| `BR-72` | Parent post-tour history is limited to retention; realtime location unavailable after tour closure. |
| `UC-TRK-04` | View tracker battery and signal status. |
| `UC-TRK-05` | View last-known location. |
| `UC-TM-05` | Monitor live operations dashboard. |
| `UC-PAR-08` | View trip information. |
| `FR-22` | Missing student workflow uses latest tracker data if available. |

## 3. Architecture Decisions

### ADR-P2-001 — Backend Visibility Is the Only Source of Truth

Clients receive only sanitized tracking DTOs. No client-side filtering of hidden trackers or raw device identifiers is allowed.

### ADR-P2-002 — Child Trail Uses `telemetry_events`

Trail and last-known location are read from `telemetry_events` via `assignment_id`. `location_history` must not be reintroduced.

### ADR-P2-003 — Selected-Student Trail Is Incident-Sensitive

Selected-student trail requires explicit role/scope checks and audit reason for precise historical trail access. Normal parent trip views must not expose raw child trail unless product/DPO approves a dedicated summary.

### ADR-P2-004 — Mobile Does Not Talk to MQTT or TrackAsia Routing Directly

Mobile consumes backend tracking APIs and map tile configuration only. Route/ETA and raw visibility decisions remain backend-controlled.

### ADR-P2-005 — Realtime Is Backend-Mediated

Initial production can use polling with a fixed interval. Any WebSocket/SSE/Supabase realtime must publish only sanitized backend DTOs.

## 4. Read Model and DTO Contract

### 4.1 Location Snapshot DTO

Backend response fields:

```json
{
  "assignmentId": "uuid",
  "targetType": "VEHICLE",
  "targetId": "uuid-or-null-if-hidden",
  "deviceId": "uuid-or-null-if-hidden",
  "latitude": 21.028511,
  "longitude": 105.852598,
  "accuracyMeters": 5.0,
  "trackerState": "ACTIVE",
  "batteryLevel": 85,
  "signalQuality": 90,
  "sourceType": "GPS",
  "recordedAt": "2026-07-07T03:00:00Z",
  "lastSeenAgeSeconds": 12,
  "rawDeviceMetadataVisible": false
}
```

Mobile must map `latitude`, `longitude`, `trackerState`, `deviceId`, and `recordedAt` directly. Do not expect legacy aliases `lat`, `lng`, `state`, `trackerId`, or `lastKnownAt`.

### 4.2 Trail Point DTO

```json
{
  "latitude": 21.028511,
  "longitude": 105.852598,
  "accuracyMeters": 5.0,
  "sourceType": "GPS",
  "batteryLevel": 85,
  "recordedAt": "2026-07-07T03:00:00Z"
}
```

Trail APIs must apply time-window limits and downsample when needed.

### 4.3 Last Known Location DTO

```json
{
  "assignmentId": "uuid",
  "targetType": "SELECTED_STUDENT",
  "targetId": "uuid-or-null-if-hidden",
  "latitude": 21.028511,
  "longitude": 105.852598,
  "recordedAt": "2026-07-07T03:00:00Z",
  "trackerState": "STALE",
  "lastSeenAgeSeconds": 420,
  "batteryLevel": 41,
  "sourceType": "GPS"
}
```

## 5. API Specification

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/v1/tracking/locations?operationPlanId={id}` | Sanitized live locations for operation plan. |
| `GET` | `/api/v1/tracking/locations/{assignmentId}` | Sanitized latest location for assignment. |
| `GET` | `/api/v1/tracking/assignments/{assignmentId}/trail?from=&to=` | Authorized historical trail. |
| `GET` | `/api/v1/tracking/students/{studentId}/last-known-location?operationPlanId=` | Authorized selected-student last known location. |
| `GET` | `/api/v1/tracking/students/{studentId}/trail?operationPlanId=&from=&to=` | Authorized selected-student trail. |
| `GET` | `/api/v1/tracking/raw-telemetry` | Admin/Tour Manager raw support view with audit reason. |

Trail APIs require:

- Authenticated user.
- Role and operation-plan scope.
- `X-Audit-Reason` for selected-student precise trail or raw telemetry.
- Maximum time window, default 2 hours, configurable.
- Ordered ASC by `recordedAt`.

## 6. Authorization Matrix

| Role | Vehicle Location | Selected Student Latest | Selected Student Trail | Raw Device Metadata | Raw Telemetry |
| --- | --- | --- | --- | --- | --- |
| `PARENT` | Linked child tour summary only | Status summary only when authorized | No raw trail by default | No | No |
| `TEACHER` | Assigned class/tour | Assigned scope only if school authorization exists | Incident/assigned scope with reason | No | No |
| `TOUR_GUIDE` | Assigned tour | Assigned tour and need-to-know | Incident/assigned scope with reason | Limited | No |
| `TOUR_MANAGER` | Managed tours | Managed tours | Managed tours with reason | Yes | Yes, with reason |
| `TOUR_OPERATOR_STAFF` | Managed operations | Managed operations | Managed operations with reason | Limited | No by default |
| `ADMIN` | All | All | All with reason | Yes | Yes, with reason |
| `SALES_STAFF` | No precise selected-student GPS | No | No | No | No |

## 7. Incident Trace Flow

When a child safety incident occurs:

1. Actor opens incident or missing-student flow.
2. Backend checks role, operation plan scope, selected-student assignment, school-confirmed authorization, and audit reason.
3. Backend returns last-known location and optional trail for the allowed time window.
4. Access is audit logged.
5. UI shows trail polyline, last seen time, battery, tracker state, and accuracy.
6. If no selected tracker exists, UI falls back to vehicle latest location, checkpoint attendance, group/guide context.

## 8. Mobile Requirements

- Fix response mapping to use backend DTO fields.
- Render all returned locations, not only the first.
- Use marker color/state for `ACTIVE`, `STALE`, `OFFLINE`, `LOW_BATTERY`, `REPLACED`, `UNASSIGNED`, `LAST_KNOWN`.
- Show last updated time and battery.
- Show empty/loading/error states.
- Poll every 10 seconds initially unless realtime transport is approved.
- Never subscribe directly to MQTT.
- Never receive device secret.
- Trail view is role-gated and hidden unless backend allows endpoint result.
- TrackAsia tile/API failure must not crash screen.

Phone-as-tracker remains deferred unless product/DPO approves. If approved later, it must be a separate workstream and not mixed into Part 2 map display tasks.

## 9. Web/Admin Requirements

- Dashboard shows all authorized trackers in operation plan.
- Filters by target type, state, battery, and stale/offline.
- Raw telemetry action requires `X-Audit-Reason`.
- Selected-student trail requires audit reason and visible warning that this is sensitive child location data.
- Export is disabled unless separate approval exists.

## 10. Audit Requirements

Create durable audit records for:

- Opening raw telemetry.
- Opening selected-student latest precise location.
- Opening selected-student trail.
- Opening incident trace.
- Assigning/replacing/retiring tracker device.

Audit fields:

```text
actor_account_id
actor_role
operation_plan_id
target_type
target_id
assignment_id
action
reason
result
created_at
request_id
```

## 11. Realtime and UX Decision

Initial production mode:

- Polling through backend REST.
- Default interval 10 seconds.
- Backend returns sanitized DTO only.

Future mode:

- SSE/WebSocket/Supabase realtime can be added only if events are backend-filtered by viewer scope.

## 12. Implementation Boundaries for Parallel Work

Part 2 may edit:

- Location snapshot/trail controllers and services.
- Tracking visibility/scope services.
- Tracking audit persistence.
- Mobile tracking data source and map widgets.
- Web/admin tracking dashboard if present.
- Tests for authorization, trail, mobile rendering, and UX contracts.

Part 2 should avoid:

- HMAC ingestion internals.
- MQTT runtime connection code.
- Device credential rotation internals.
- Retention job internals.
- DB indexes owned by Part 1 except read queries that rely on them.

## 13. Acceptance Criteria

- Vehicle and selected-student locations are returned only to authorized scopes.
- Selected-student last-known and trail APIs work from `telemetry_events`.
- Every selected-student precise/trail/raw access is audit logged.
- Mobile map renders backend DTO fields correctly.
- Mobile displays multiple trackers and stale/offline/low-battery states.
- Parent/teacher/tour guide/tour manager/admin/sales differences are tested.
- No client subscribes to MQTT directly.
- Trail APIs enforce time-window limits and downsampling.

## 14. Antigravity Implementation Blueprint

This section is intentionally implementation-ready. Follow it as a checklist.

### 14.1 Existing Files to Inspect First

```text
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/controller/LocationSnapshotController.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/controller/TrackingAdminController.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/service/LocationSnapshotService.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/service/TrackingVisibilityService.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/service/PreciseTelemetryAccessService.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/service/MissingStudentEscalationService.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/dto/TrackerLocationDto.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/dto/PreciseTelemetryDto.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/repository/TelemetryEventRepository.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/repository/TrackerAssignmentRepository.java
05-Development/ventourkid-mobile/lib/features/tracking/data/datasources/tracking_remote_data_source.dart
05-Development/ventourkid-mobile/lib/features/tracking/presentation/views/tracking_screen.dart
05-Development/ventourkid-mobile/lib/features/tracking/presentation/widgets/trackasia_map_panel.dart
05-Development/ventourkid-mobile/test/features/tracking/presentation/tracking_map_screen_test.dart
```

### 14.2 Backend Files to Create

Create these files if equivalent classes do not exist:

```text
features/tracking/dto/TrailPointDto.java
features/tracking/dto/LastKnownLocationDto.java
features/tracking/dto/IncidentTraceDto.java
features/tracking/dto/TrackingAuditEventDto.java
features/tracking/entity/TrackingAuditEvent.java
features/tracking/entity/TrackingAuditAction.java
features/tracking/repository/TrackingAuditEventRepository.java
features/tracking/service/TrackingScopeService.java
features/tracking/service/TrackingTrailService.java
features/tracking/service/LastKnownLocationService.java
features/tracking/service/IncidentTraceService.java
features/tracking/service/TrackingAuditPersistenceService.java
features/tracking/controller/TrackingTrailController.java
```

### 14.3 Backend Files to Modify

Modify narrowly:

```text
LocationSnapshotController.java
TrackingAdminController.java
LocationSnapshotService.java
TrackingVisibilityService.java
PreciseTelemetryAccessService.java
TelemetryEventRepository.java
TrackerAssignmentRepository.java
SecurityConfig.java
```

Expected changes:

- Add operation-plan scope checks before returning locations.
- Add selected-student scope checks before returning latest/trail.
- Add audit reason requirement for selected-student precise trail and raw telemetry.
- Add repository methods for trail time window.
- Add DTO fields required by mobile: `latitude`, `longitude`, `trackerState`, `recordedAt`, `lastSeenAgeSeconds`.
- Preserve `ApiResponse` response convention.

### 14.4 Tracking Audit Migration

If Part 1 does not create it, Part 2 owns this migration table:

```sql
CREATE TABLE IF NOT EXISTS tracking_audit_events (
  id UUID PRIMARY KEY,
  actor_account_id UUID,
  actor_role VARCHAR(100),
  operation_plan_id UUID,
  target_type VARCHAR(30),
  target_id UUID,
  assignment_id UUID,
  action VARCHAR(80) NOT NULL,
  reason VARCHAR(500),
  result VARCHAR(30) NOT NULL,
  request_id VARCHAR(120),
  created_at TIMESTAMPTZ NOT NULL,
  CONSTRAINT ck_tracking_audit_action CHECK (action IN (
    'VIEW_LOCATION',
    'VIEW_SELECTED_STUDENT_LAST_KNOWN',
    'VIEW_SELECTED_STUDENT_TRAIL',
    'VIEW_RAW_TELEMETRY',
    'VIEW_INCIDENT_TRACE'
  )),
  CONSTRAINT ck_tracking_audit_result CHECK (result IN ('ALLOWED', 'DENIED'))
);

CREATE INDEX IF NOT EXISTS idx_tracking_audit_actor_time
  ON tracking_audit_events(actor_account_id, created_at DESC);

CREATE INDEX IF NOT EXISTS idx_tracking_audit_assignment_time
  ON tracking_audit_events(assignment_id, created_at DESC);
```

Do not make audit records mutable through normal API.

### 14.5 Repository Method Contract

Add to `TelemetryEventRepository`:

```java
List<TelemetryEvent> findByAssignmentIdAndRecordedAtBetweenOrderByRecordedAtAsc(
        UUID assignmentId,
        Instant from,
        Instant to);
```

Add to `TrackerAssignmentRepository`:

```java
Optional<TrackerAssignment> findByTargetTypeAndTargetIdAndOperationPlanIdAndActiveTrue(
        AssignmentTargetType targetType,
        UUID targetId,
        UUID operationPlanId);
```

If Spring Data method name becomes too long or ambiguous, use `@Query`.

### 14.6 API Details

#### Assignment trail

```http
GET /api/v1/tracking/assignments/{assignmentId}/trail?from=2026-07-07T01:00:00Z&to=2026-07-07T03:00:00Z
Authorization: Bearer <JWT>
X-Audit-Reason: incident-follow-up
```

Response:

```json
{
  "success": true,
  "message": "Tracking trail",
  "data": [
    {
      "latitude": 21.028511,
      "longitude": 105.852598,
      "accuracyMeters": 5.0,
      "sourceType": "GPS",
      "batteryLevel": 85,
      "recordedAt": "2026-07-07T01:00:05Z"
    }
  ]
}
```

Rules:

- `from` and `to` default to safe window only if product agrees; otherwise require both.
- Max window default 2 hours.
- Return ordered ASC.
- Reject future-only windows.
- Audit selected-student precise trail.

#### Student last known

```http
GET /api/v1/tracking/students/{studentId}/last-known-location?operationPlanId={operationPlanId}
Authorization: Bearer <JWT>
X-Audit-Reason: missing-student-check
```

Rules:

- Resolve active `SELECTED_STUDENT` assignment.
- Validate school authorization and reason.
- Validate actor role/scope.
- Return latest telemetry or null.
- Audit allowed and denied attempts for sensitive selected-student access.

#### Student trail

```http
GET /api/v1/tracking/students/{studentId}/trail?operationPlanId={operationPlanId}&from=&to=
```

Same rules as assignment trail, but assignment is resolved from student.

### 14.7 Scope Service Details

`TrackingScopeService` should expose explicit methods:

```java
boolean canViewOperationPlanLocations(Authentication authentication, UUID operationPlanId);
boolean canViewVehicleLocation(Authentication authentication, UUID operationPlanId, UUID assignmentId);
boolean canViewSelectedStudentLatest(Authentication authentication, UUID operationPlanId, UUID studentId);
boolean canViewSelectedStudentTrail(Authentication authentication, UUID operationPlanId, UUID studentId, boolean reasonPresent);
boolean canViewRawTelemetry(Authentication authentication, UUID operationPlanId, boolean reasonPresent);
```

Do not bury role logic in controllers. Controllers should call services.

Temporary implementation is allowed to use role-only checks if operation ownership services are missing, but the TODO must be explicit:

```java
// TODO(PROD): replace role-only fallback with booking/operation-plan membership check.
```

### 14.8 Mobile Implementation Details

Create a small model layer if none exists:

```text
lib/features/tracking/domain/models/tracker_location_view_model.dart
lib/features/tracking/domain/models/trail_point_view_model.dart
```

Expected mapping:

```dart
TrackerLocationViewModel.fromJson(Map<String, dynamic> json)
  latitude = (json['latitude'] as num).toDouble()
  longitude = (json['longitude'] as num).toDouble()
  trackerState = json['trackerState'] as String
  deviceId = json['deviceId'] as String?
  recordedAt = DateTime.parse(json['recordedAt'] as String)
```

Modify:

```text
tracking_remote_data_source.dart
tracking_screen.dart
trackasia_map_panel.dart
```

Required mobile behavior:

- `TrackingScreen` stores a typed list, not raw `List<dynamic>`.
- `TrackAsiaMapPanel` accepts `List<TrackerLocationViewModel>`.
- Render one marker per location.
- Center map on first active marker; if none active, latest recorded marker.
- Popup uses `trackerState`, `batteryLevel`, `sourceType`, `recordedAt`.
- Empty state remains visible when list is empty.
- Loading indicator does not cover marker popup permanently.

### 14.9 Trail Downsampling

Implement server-side downsampling only after correctness tests pass. Simple acceptable algorithm:

1. If points <= max, return all.
2. Always keep first and last.
3. For remaining points, take evenly spaced samples by index.
4. Preserve ASC order.

Default `maxTrailPoints=500`.

### 14.10 Parallel Handoff Contract from Part 1

Part 2 expects Part 1 to provide:

- `telemetry_events.assignment_id` populated for assigned devices.
- Index on `(assignment_id, recorded_at DESC)`.
- Repository method or equivalent query for latest by assignment.
- No dependency on `location_history`.
- `gps_devices.tracker_state` kept reasonably current.

If Part 1 is not complete, Part 2 should still implement read services against current repositories and document missing indexes as performance blockers.

### 14.11 Verification Commands

Backend focused:

```bash
cd 05-Development/ventourkid-api
mvn test -Dtest=TrackingVisibilityServiceTest,TrackingSecurityTest
```

Mobile focused:

```bash
cd 05-Development/ventourkid-mobile
flutter test test/features/tracking/presentation/tracking_map_screen_test.dart
```

Static checks:

```bash
rg -n "mqtt|Mqtt|Mosquitto" 05-Development/ventourkid-mobile/lib
rg -n "lat\\]|lng\\]|trackerId|lastKnownAt|\\['state'\\]" 05-Development/ventourkid-mobile/lib/features/tracking
```
