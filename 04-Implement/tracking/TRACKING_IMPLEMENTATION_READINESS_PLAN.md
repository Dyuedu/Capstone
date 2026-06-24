# Tracking GPS/LBS Implementation Readiness Plan

**Document ID:** `VTK-PLAN-TRK-001`
**Module:** Tracking GPS/LBS
**Role:** BMAD Tech Lead + QA Architect
**Date:** 2026-06-25

## 1. Tracking Scope
- Core backend business logic and persistence for Tracking GPS/LBS.
- Telemetry ingestion, validation, and storage.
- Tracker state calculation and location history processing.
- Alert generation based on tracker state (low battery, stale, offline).
- Role-based visibility and audit logging for location access.

## 2. Out-of-Scope Modules
The following modules must **NOT** be implemented or modified during this phase. Minimal interfaces or mocks should be used if required.
- **Authentication & RBAC**
- **Consent**
- **Operation Planning**
- **Notification**
- **Media & Livestream**
- **Emergency**
- UI/UX frontend implementation
- QR attendance
- Parent direct booking
- Payment gateways

## 3. Stories Covered
- **TRK-001:** GPS/LBS Device ingests telemetry
- **TRK-002:** System processes GPS, LBS, and Last Known Location
- **TRK-003:** System calculates tracker state
- **TRK-004:** Tour Manager views tracking dashboard
- **TRK-005:** Group/vehicle/guide tracker is the default tracking layer
- **TRK-006:** Selected individual tracker is visible only when assigned with valid reason and consent
- **TRK-007:** Tracking alert is created for low battery, stale/offline, or timeout
- **TRK-008:** Sensitive location visibility is role/scope limited
- **TRK-009:** Tracking data access is audited

## 4. Test Case IDs Covered
- **TRK-TC-001:** Telemetry Ingestion
- **TRK-TC-002:** Role/Scope-Based Location Visibility
- **TRK-TC-003:** GPS/LBS Processing
- **TRK-TC-004:** Tracker State Calculation
- **TRK-TC-005:** Alert Creation
- **TRK-TC-006:** Vehicle Tracker Default Rule
- **TRK-TC-007:** Tracking Access Audit

## 5. Required Entities/Tables
- `RawTelemetry`: Stores raw data from devices (deviceCode, payload, receivedAt).
- `LocationHistory`: Processed location points (targetId, targetType, lat, lng, accuracy, recordedAt).
- `Tracker`: Master record of a physical tracker (state, lastKnownLat, lastKnownLng).
- `SystemAlert`: Alert records generated from tracker state changes (type, relatedEntityId, severity, message, createdAt).

## 6. Required DTOs
- `TelemetryPayload`: `(deviceCode, hardwareId, secret, lat, lng, battery, signal, timestamp)`

## 7. Required Services
- `TelemetryProcessor`: Internal Job to convert RawTelemetry to LocationHistory.
- `TrackerStateCalculator`: Internal Job (runs every 1 min) to evaluate heartbeat and battery for state changes.
- `Alert Creation Service`: Internal Job/Listener triggered by tracker state changes to generate system alerts.

## 8. Required Repositories
- `RawTelemetryRepository`
- `LocationHistoryRepository`
- `TrackerRepository`
- `SystemAlertRepository`

## 9. Required API Endpoints
- `POST /api/v1/tracking/location`: For telemetry ingestion from devices.
- `GET /api/v1/tracking/tours/{tourId}/...` (e.g., `vehicle`): For tracking dashboard and vehicle tracker visibility.

## 10. Required Authorization Assumptions
- **Telemetry Ingestion:** `DEVICE` = 200 OK. `OTHERS` = 401 Unauthorized.
- **Parent Visibility (Group/Vehicle):** `PARENT` can only view Group/Vehicle location for active tours their child is linked to.
- **Parent Visibility (Selected Tracker):** `PARENT` can only view Selected Tracker location if their child is the specific target and it is authorized.
- **Other Users:** Non-assigned teachers/guides (`OTHERS`) = 403 Forbidden.

## 11. Required Audit Events
- `TRACKER_STATE_CHANGED`: Emitted when transitioning to Stale, Offline, or LowBattery.
- `ALERT_GENERATED`: Emitted when an alert is created.
- `TRACKING_ACCESSED`: Emitted on every successful access to `GET /api/v1/tracking/tours/{tourId}/...`.
- *Note:* No audit event for raw telemetry ingestion to avoid log spam.

## 12. Required Tracker States
- **Active:** Heartbeat < 5 mins
- **Stale:** Heartbeat >= 5 mins
- **Offline:** Heartbeat >= 15 mins
- **Low Battery:** Battery < 20%
- **Replaced:** Assignment transferred
- **Unassigned:** No active assignment
- **Last Known:** Reference point maintained per tracker

## 13. Required Alert Behavior
- **Low Battery:** Trigger alert when battery drops below 20%.
- **Stale:** Trigger alert based on state calculation (>= 5 mins).
- **Offline:** Trigger alert based on state calculation (>= 15 mins).
- **Timeout:** Handled as part of Offline/Stale policy.

## 14. Device Identity/Secret Validation Rule
- The system must validate the `deviceCode` against the provided `secret` during ingestion. If invalid, the system must return HTTP 401 `INVALID_SECRET`.

## 15. GPS/LBS/Last Known Processing Rule
- The system must convert `RawTelemetry` into `LocationHistory`. If the source confidence (e.g., LBS cellular triangulation) is low, it must be marked as degraded. The system must maintain a `LastKnownLocation` reference per tracker.

## 16. Selected Individual Tracker Rule
- Only visible when assigned.
- Valid operational reason required.
- Consent required from parents.

## 17. Dependencies to Mock/Treat as External
- **Auth/RBAC:** Use Spring Security test mocks or stub services.
- **Consent:** Stub the consent checking logic.
- **Operation Planning:** Stub tour/assignment lookups.
- **Notification:** Stub the actual push/delivery of alerts.
- **Audit Service:** Mock the logging/event emission if the central audit service is not implemented.

## 18. Red Gate Strategy
- Generate stubs/skeletons for DTOs, controllers, and services without implementing the core business logic.
- All service methods must initially throw `UnsupportedOperationException`.
- Write the Test Spec tests. Run the test suite against the stubs to ensure they fail predictably as per the RED gate protocol.
- Document Red Gate evidence to authorize implementation.

## 19. Green Implementation Order
1. Ensure Test Spec is finalized.
2. Execute Red Gate and document evidence.
3. Implement DTOs and Database Entities.
4. Implement Repositories and Services.
5. Implement Controllers.
6. Verify against Test Suite (GREEN phase).

## 20. Risks and Blockers
- **Dependencies:** Extensive reliance on out-of-scope modules (Auth, Consent, Operation Planning). If mocked incorrectly, test results may be invalidated.
- **Performance:** Ensure the `TelemetryProcessor` and `TrackerStateCalculator` jobs do not block or scale poorly.

---

## Final Output
- **Ready for Tracking Red Gate:** Yes
- **Blocking issues:** None
- **Recommended next prompt:**
  > "As BMAD Tech Lead, execute the Red Gate phase for the Tracking GPS/LBS module by creating stubs that throw UnsupportedOperationException, writing the JUnit tests based on TRACKING_GPS_LBS_TEST_SPEC.md, and running them to verify failure. Document the evidence in TRACKING_GPS_LBS_RED_GATE_EVIDENCE.md."
