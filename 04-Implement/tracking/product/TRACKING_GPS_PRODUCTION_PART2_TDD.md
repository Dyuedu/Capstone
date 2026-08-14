# TEST-DRIVEN DEVELOPMENT SPECIFICATION

# Đặc tả Kiểm thử — GPS Tracking Production Readiness Part 2

| Field | Value |
| --- | --- |
| **Document ID** | `VTK-TRK-GPS-PROD-P2-TDD-001` |
| **Version** | `1.0` |
| **Date** | `2026-07-07` |
| **Status** | `Draft` |
| **Companion EDS** | `TRACKING_GPS_PRODUCTION_PART2_EDS.md` |
| **Parallel Workstream** | `Part 2 — authorization, selected-student trail, last-known location, mobile/web UX, incident support, QA` |
| **Classification** | `Internal — Confidential` |

---

## 1. Test Strategy

Part 2 validates read-side tracking behavior, visibility, incident trace, mobile/web rendering, and privacy/audit. All tests use synthetic data.

Test layers:

- Unit: visibility rules, DTO sanitization, trail downsampling.
- Integration: location/trail APIs with role/scope fixtures.
- Security: forbidden role combinations, missing audit reason, no raw metadata.
- Mobile widget/data source: response mapping, multiple markers, error states.
- Manual QA: incident trail, stale/offline display, TrackAsia fallback.

## 2. Fixtures

| Fixture | Value |
| --- | --- |
| `FX-P2-PLAN-A` | Operation plan with active tour context. |
| `FX-P2-VEHICLE-ASSIGNMENT` | `targetType=VEHICLE`, active assignment, 5 telemetry points. |
| `FX-P2-STUDENT-ASSIGNMENT` | `targetType=SELECTED_STUDENT`, target is synthetic student, active assignment, school authorization confirmed, valid reason. |
| `FX-P2-STUDENT-NO-AUTH` | Selected student without school-confirmed authorization. |
| `FX-P2-PARENT-LINKED` | Parent linked to student in plan. |
| `FX-P2-PARENT-UNLINKED` | Parent not linked to student/plan. |
| `FX-P2-TEACHER` | Teacher assigned to school/class/tour. |
| `FX-P2-GUIDE` | Tour guide assigned to operation plan. |
| `FX-P2-MANAGER` | Tour manager scoped to operation plan. |
| `FX-P2-ADMIN` | Admin. |
| `FX-P2-SALES` | Sales staff. |

## 3. Backend Visibility Tests

### TRK-P2-AUTH-001 — unauthenticated location request returns 401

Given no JWT  
When calling `GET /api/v1/tracking/locations`  
Then API returns 401.

### TRK-P2-AUTH-002 — parent sees linked vehicle summary

Given parent linked to a child on the operation plan  
When calling locations API  
Then response includes authorized vehicle location summary and hides raw device metadata.

### TRK-P2-AUTH-003 — parent cannot see unrelated tour

Given parent not linked to the operation plan  
When calling locations API  
Then API returns forbidden or empty scoped response according to product policy.

### TRK-P2-AUTH-004 — sales staff cannot see selected child GPS

Given selected-student tracker exists  
When sales staff calls latest or trail API  
Then API returns forbidden.

### TRK-P2-AUTH-005 — tour guide sees assigned tour trackers

Given guide assigned to operation plan  
When calling locations API  
Then vehicle and allowed selected-student trackers are returned.

### TRK-P2-AUTH-006 — teacher scope enforced

Given teacher is not assigned to the tour/class  
When calling selected-student latest location  
Then API returns forbidden.

### TRK-P2-AUTH-007 — admin can view with audit reason

Given admin provides `X-Audit-Reason`  
When calling selected-student trail  
Then API returns trail and writes audit entry.

### TRK-P2-AUTH-008 — missing audit reason rejected

Given manager/admin calls selected-student trail without `X-Audit-Reason`  
Then API returns bad request.

## 4. DTO Sanitization Tests

### TRK-P2-DTO-001 — internal role sees device metadata

Given tour manager requests locations  
When DTO is mapped  
Then `deviceId` is present and `rawDeviceMetadataVisible=true`.

### TRK-P2-DTO-002 — parent response hides device metadata

Given parent requests linked vehicle location  
When DTO is mapped  
Then `deviceId` is null and `rawDeviceMetadataVisible=false`.

### TRK-P2-DTO-003 — response uses production field names

Given location response  
When serialized  
Then fields include `latitude`, `longitude`, `trackerState`, `deviceId`, `recordedAt` and do not rely on `lat`, `lng`, `state`, `trackerId`, `lastKnownAt`.

### TRK-P2-DTO-004 — no secrets in response

Given any tracking API response  
Then response never contains `credentialRef`, device secret, signature, nonce, or raw payload.

## 5. Last-Known Location Tests

### TRK-P2-LAST-001 — last known by assignment

Given assignment has multiple telemetry events  
When calling `GET /api/v1/tracking/locations/{assignmentId}`  
Then latest event by `recordedAt` is returned.

### TRK-P2-LAST-002 — selected student last known by student

Given selected student assignment has telemetry  
When calling `GET /api/v1/tracking/students/{studentId}/last-known-location?operationPlanId=`  
Then latest selected-student location is returned if authorized.

### TRK-P2-LAST-003 — no telemetry returns null/empty state

Given assignment has no telemetry  
When latest location is requested  
Then API returns success with null data or explicit empty state.

### TRK-P2-LAST-004 — stale age is calculated

Given latest telemetry is 7 minutes old  
When latest location is returned  
Then `lastSeenAgeSeconds` reflects age and state is stale/offline according to policy.

## 6. Trail API Tests

### TRK-P2-TRAIL-001 — assignment trail ordered ascending

Given assignment has telemetry over time  
When calling trail API with valid window  
Then points are ordered by `recordedAt ASC`.

### TRK-P2-TRAIL-002 — trail window required or defaulted

Given trail request omits `from`/`to`  
When called  
Then API uses default safe window or rejects with validation error according to implementation decision.

### TRK-P2-TRAIL-003 — excessive window rejected

Given request window exceeds configured maximum  
When called  
Then API returns validation error.

### TRK-P2-TRAIL-004 — selected-student trail requires authorization

Given selected-student assignment lacks school confirmation  
When trail API is called  
Then API returns forbidden.

### TRK-P2-TRAIL-005 — selected-student trail audit recorded

Given authorized manager calls selected-student trail with reason  
When response succeeds  
Then audit row records actor, role, operation plan, target, assignment, action, reason, result.

### TRK-P2-TRAIL-006 — downsampling preserves first and last point

Given trail has more points than configured max  
When API returns downsampled trail  
Then first and last points remain and order is preserved.

### TRK-P2-TRAIL-007 — noisy accuracy filtered or flagged

Given telemetry has very poor accuracy  
When trail is returned  
Then point is filtered or marked according to configured policy.

## 7. Raw Telemetry Access Tests

### TRK-P2-RAW-001 — raw telemetry requires internal role

Given parent/teacher/sales user  
When calling `/api/v1/tracking/raw-telemetry`  
Then API returns forbidden.

### TRK-P2-RAW-002 — raw telemetry requires audit reason

Given admin without `X-Audit-Reason`  
When calling raw telemetry API  
Then API returns bad request.

### TRK-P2-RAW-003 — raw telemetry access audited

Given admin with reason  
When raw telemetry API succeeds  
Then audit row is written.

## 8. Incident Trace Tests

### TRK-P2-INC-001 — incident trace attaches latest selected tracker location

Given missing-student incident for selected tracked student  
When incident trace is requested  
Then response includes last-known location and tracker state.

### TRK-P2-INC-002 — incident trace attaches trail when allowed

Given authorized actor and audit reason  
When incident trace is requested with time window  
Then response includes trail points.

### TRK-P2-INC-003 — fallback without selected tracker

Given student has no selected tracker  
When incident trace is requested  
Then response provides vehicle latest location and checkpoint/headcount context placeholder.

## 9. Mobile Data Source Tests

### TRK-P2-MOB-001 — mobile parses backend DTO field names

Given backend response with `latitude`, `longitude`, `trackerState`, `deviceId`, `recordedAt`  
When data source parses response  
Then map model contains correct coordinates and state.

### TRK-P2-MOB-002 — mobile renders multiple markers

Given locations API returns three locations  
When tracking screen is displayed  
Then three markers are rendered.

### TRK-P2-MOB-003 — mobile does not crash on empty data

Given locations API returns empty list  
When screen is displayed  
Then empty state is shown.

### TRK-P2-MOB-004 — mobile shows stale/offline/low battery

Given response contains states `STALE`, `OFFLINE`, `LOW_BATTERY`  
When markers are displayed  
Then state indicators are distinguishable.

### TRK-P2-MOB-005 — polling refreshes without layout reset

Given screen is open  
When polling returns updated coordinates  
Then marker updates without losing error/loading state correctness.

### TRK-P2-MOB-006 — TrackAsia tile error fallback

Given tile URL/API fails  
When map loads  
Then screen shows fallback/error state and app does not crash.

### TRK-P2-MOB-007 — no MQTT dependency in mobile

Given mobile app codebase  
When dependency and source search is run  
Then tracking screen does not subscribe directly to MQTT.

## 10. Web/Admin QA Tests

### TRK-P2-WEB-001 — dashboard shows all authorized trackers

Given manager has operation plan with vehicle and selected tracker  
When dashboard opens  
Then both are shown.

### TRK-P2-WEB-002 — dashboard filters by state

Given active, stale, offline devices  
When state filter is applied  
Then only matching trackers are shown.

### TRK-P2-WEB-003 — selected-student trail warning

Given user opens selected-student trail  
When access is allowed  
Then UI shows sensitive-location warning and requires reason.

## 11. Security Regression Tests

### TRK-P2-SEC-001 — no direct MQTT from client

Given web/mobile client code  
When static scan runs  
Then no direct MQTT broker credentials or subscriptions exist.

### TRK-P2-SEC-002 — post-tour parent realtime disabled

Given tour is closed  
When parent requests realtime location  
Then API returns unavailable/empty according to retention policy.

### TRK-P2-SEC-003 — audit log immutable via normal API

Given audit row exists  
When normal user attempts update/delete  
Then operation is unavailable or forbidden.

## 12. Manual QA Checklist

- [ ] Tour Manager opens operation plan dashboard and sees vehicle tracker.
- [ ] Tour Guide sees assigned tour tracker state.
- [ ] Parent sees only linked tour summary.
- [ ] Sales staff cannot see selected child GPS.
- [ ] Selected-student trail shows last known and polyline for authorized role.
- [ ] No selected tracker fallback shows vehicle/checkpoint context.
- [ ] Mobile marker colors match tracker states.
- [ ] Mobile empty/loading/error states are readable.
- [ ] Raw telemetry access prompts audit reason.

## 13. Exit Criteria

- All automated tests pass.
- Manual QA checklist is completed.
- Selected-student trail and raw telemetry access are audited.
- Mobile tracking screen renders production DTOs and multiple markers.
- Parent/sales/unauthorized roles cannot access precise child GPS trail.
- No client direct MQTT subscription exists.

## 14. Antigravity Test Implementation Plan

This section maps every Part 2 requirement to concrete test files and assertions.

### 14.1 Backend Test Files to Create or Extend

Create if missing:

```text
05-Development/ventourkid-api/src/test/java/com/ventourkids/features/tracking/service/TrackingScopeServiceTest.java
05-Development/ventourkid-api/src/test/java/com/ventourkids/features/tracking/service/TrackingTrailServiceTest.java
05-Development/ventourkid-api/src/test/java/com/ventourkids/features/tracking/service/LastKnownLocationServiceTest.java
05-Development/ventourkid-api/src/test/java/com/ventourkids/features/tracking/service/IncidentTraceServiceTest.java
05-Development/ventourkid-api/src/test/java/com/ventourkids/features/tracking/service/TrackingAuditPersistenceServiceTest.java
05-Development/ventourkid-api/src/test/java/com/ventourkids/features/tracking/controller/TrackingTrailControllerTest.java
05-Development/ventourkid-api/src/test/java/com/ventourkids/features/tracking/controller/LocationSnapshotControllerTest.java
```

Extend:

```text
TrackingVisibilityServiceTest.java
TrackingSecurityTest.java
TelemetryTestFactory.java
```

### 14.2 Mobile Test Files to Create or Extend

Create if missing:

```text
05-Development/ventourkid-mobile/test/features/tracking/data/tracker_location_view_model_test.dart
05-Development/ventourkid-mobile/test/features/tracking/data/tracking_remote_data_source_test.dart
```

Extend:

```text
05-Development/ventourkid-mobile/test/features/tracking/presentation/tracking_map_screen_test.dart
```

### 14.3 Backend Test Factory Additions

Extend backend test utilities with:

```java
static TelemetryEvent telemetry(UUID assignmentId, BigDecimal lat, BigDecimal lng, Instant recordedAt)
static List<TelemetryEvent> telemetryTrail(UUID assignmentId, Instant start, int count)
static TrackerAssignment vehicleAssignment(UUID operationPlanId)
static TrackerAssignment selectedStudentAssignment(UUID operationPlanId, UUID studentId, boolean authorized, String reason)
static Authentication authWithRole(String role)
static Authentication parentAuth(UUID accountId)
static Authentication managerAuth(UUID accountId)
```

### 14.4 Mobile Test Fixtures

Use this JSON in mobile tests:

```json
{
  "success": true,
  "message": "Tracking locations",
  "data": [
    {
      "assignmentId": "cccccccc-2000-4000-8000-000000000001",
      "targetType": "VEHICLE",
      "targetId": null,
      "deviceId": null,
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
    },
    {
      "assignmentId": "cccccccc-2000-4000-8000-000000000002",
      "targetType": "SELECTED_STUDENT",
      "targetId": null,
      "deviceId": null,
      "latitude": 21.037074,
      "longitude": 105.833819,
      "accuracyMeters": 8.0,
      "trackerState": "LOW_BATTERY",
      "batteryLevel": 12,
      "signalQuality": 74,
      "sourceType": "GPS",
      "recordedAt": "2026-07-07T03:00:10Z",
      "lastSeenAgeSeconds": 2,
      "rawDeviceMetadataVisible": false
    }
  ]
}
```

### 14.5 Red-Green Task Order

1. Add DTO serialization tests for production field names.
2. Add repository/service tests for latest location by assignment.
3. Add trail service ASC ordering tests.
4. Add max-window validation tests.
5. Add role/scope tests in `TrackingScopeServiceTest`.
6. Add audit reason tests for selected-student trail.
7. Add controller tests for last-known/trail endpoints.
8. Add raw telemetry audit tests.
9. Add mobile model parsing tests.
10. Update mobile data source and map widget tests.
11. Add static no-MQTT client regression check.
12. Run backend and mobile focused suites.

### 14.6 Concrete Backend Assertions

For `LocationSnapshotControllerTest`:

```text
- unauthenticated request returns 401.
- authenticated request with valid scope returns ApiResponse.success.
- response data uses latitude/longitude/trackerState field names.
- parent response has deviceId null.
- manager response has deviceId non-null when raw metadata visible.
```

For `TrackingTrailServiceTest`:

```text
- returns points sorted ASC.
- rejects from > to.
- rejects future-only windows.
- rejects windows larger than configured maximum.
- returns empty list when assignment has no events.
- downsampling preserves first and last point.
```

For `TrackingAuditPersistenceServiceTest`:

```text
- writes ALLOWED event after successful selected-student trail access.
- writes DENIED event after forbidden selected-student trail access if service can observe denial.
- reason is required for VIEW_SELECTED_STUDENT_TRAIL and VIEW_RAW_TELEMETRY.
- audit record cannot be updated through repository/service API exposed to controllers.
```

### 14.7 Concrete Mobile Assertions

For `tracker_location_view_model_test.dart`:

```text
- parses latitude/longitude from numeric JSON.
- parses trackerState from backend field.
- parses recordedAt as DateTime.
- handles null deviceId.
- throws or returns validation error when latitude/longitude missing.
```

For `tracking_map_screen_test.dart`:

```text
- shows empty state when API returns [].
- renders marker/panel for each returned location.
- displays ACTIVE and LOW_BATTERY states.
- displays battery percentage.
- refresh button triggers reload.
- background polling updates list without duplicating markers.
```

### 14.8 Static Regression Tests

Add a lightweight test or CI script note:

```bash
rg -n "mqtt|Mqtt|Mosquitto" 05-Development/ventourkid-mobile/lib && exit 1 || exit 0
```

For field-name regression:

```bash
rg -n "\\['lat'\\]|\\['lng'\\]|\\['state'\\]|trackerId|lastKnownAt" 05-Development/ventourkid-mobile/lib/features/tracking && exit 1 || exit 0
```

The second command may fail if legacy labels exist in unrelated display text; in that case replace with proper tests instead of keeping legacy map parsing.

### 14.9 Manual QA Script

Use synthetic operation plan and devices only.

1. Login as Tour Manager.
2. Open tracking dashboard for operation plan.
3. Confirm multiple markers visible.
4. Open selected-student last-known view with reason.
5. Confirm audit record exists.
6. Login as Parent linked to plan.
7. Confirm parent does not see raw device ID or selected-student trail.
8. Login as Sales Staff.
9. Confirm selected-student GPS endpoints return forbidden.
10. Simulate TrackAsia tile failure.
11. Confirm mobile screen remains usable with fallback.

### 14.10 Done Means

Do not mark Part 2 done until:

- Backend focused tests pass.
- Mobile focused tests pass or skipped with documented environment reason.
- API examples in EDS work against local dev data.
- Audit behavior is verified.
- No mobile direct MQTT usage exists.
- No mobile map code relies on legacy `lat/lng/state/trackerId/lastKnownAt` input fields.
