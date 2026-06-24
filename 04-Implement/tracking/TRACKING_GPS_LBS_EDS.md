# Tracking GPS/LBS EDS

**Document ID:** `VTK-EDS-TRACK-001`
**Owner/Reviewer:** BMAD Architect / Technical Writer
**Status:** Ready for Test Spec
**Changelog:**
- 2026-06-25: Initial Draft

## 1. Module Overview
Group/Vehicle GPS by default. Selected tracker for specific children only.

## 2. Scope / Out of Scope
- **In Scope:** Core backend business logic and persistence for Tracking GPS/LBS.
- **Out of Scope:** UI/UX frontend implementation, QR attendance (explicitly excluded), parent direct booking (excluded), payment gateways.

## 3. Source of Truth
- **Related PRD sections:** FR-17, FR-18, FR-19, FR-20
- **Related BR:** BR-TRACK-01
- **Related UC:** UJ-3, UJ-5, UJ-9
- **Related ADR:** ADR-001 (Monolith), ADR-007 (RBAC)

## 4. Traceability Matrix & NFR/SLA
- **Traceability:** Mapped to Epics and Story requirements.
- **NFR/SLA:** 99.9% API availability. Max 500ms latency. Zero PII leakage in logs.

## 5. Diagrams
- **Static model PlantUML:** (Placeholder - To be detailed in code)
- **Sequence diagram PlantUML:** (Placeholder - Standard Request/Response pattern)

## 6. Domain Events & API Specification
- **Domain events:** TRACKER_ASSIGNED, TRACKER_UNASSIGNED
- **API Specification:** `POST /api/v1/tracking/location`

## 7. Technical Contract Definitions
### 7.1 Telemetry Ingestion Contract
- **Clause ID:** TRK-CTR-01
- **Related Stories:** TRK-001
- **API contract:** `POST /api/v1/tracking/location`
- **DTO contract:** `TelemetryPayload(deviceCode, hardwareId, secret, lat, lng, battery, signal, timestamp)`
- **Service rule:** Ingest payload, validate secret, and queue for processing.
- **DB/entity impact:** `RawTelemetry(deviceCode, payload, receivedAt)`
- **Authorization rule:** DEVICE = 200, OTHERS = 401
- **Audit event rule:** None for raw ingestion to avoid log spam.
- **Error codes:** 401 `INVALID_SECRET`
- **Test scenario IDs:** TRK-TC-001
- **Data sensitivity:** Internal operational data.

### 7.2 GPS/LBS/Last Known Location Processing Contract
- **Clause ID:** TRK-CTR-02
- **Related Stories:** TRK-002
- **API contract:** Internal Job `TelemetryProcessor`
- **Service rule:** Convert RawTelemetry to `LocationHistory`. If source confidence is low, mark as degraded. Maintain `LastKnownLocation` reference per tracker.
- **DB/entity impact:** `LocationHistory(targetId, targetType, lat, lng, accuracy, recordedAt)`
- **Authorization rule:** Internal SYSTEM
- **Audit event rule:** None.
- **Test scenario IDs:** TRK-TC-003
- **Data sensitivity:** HIGH.

### 7.3 Tracker State Calculation Contract
- **Clause ID:** TRK-CTR-03
- **Related Stories:** TRK-003
- **API contract:** Internal Job `TrackerStateCalculator` (runs every 1 min)
- **Service rule:** 
  - `Active`: Heartbeat < 5 mins
  - `Stale`: Heartbeat >= 5 mins
  - `Offline`: Heartbeat >= 15 mins
  - `Low Battery`: Battery < 20%
  - `Replaced`: Assignment transferred
  - `Unassigned`: No active assignment
- **DB/entity impact:** Update `Tracker(state, lastKnownLat, lastKnownLng)`
- **Authorization rule:** Internal SYSTEM
- **Audit event rule:** Emit `TRACKER_STATE_CHANGED` if transitioning to Stale/Offline/LowBattery
- **Test scenario IDs:** TRK-TC-004
- **Data sensitivity:** Internal.

### 7.4 Alert Creation Contract
- **Clause ID:** TRK-CTR-04
- **Related Stories:** TRK-007
- **API contract:** Internal Job triggered by State Change.
- **Service rule:** Generate alerts for Tour Manager when a tracker assigned to an active tour goes Stale, Offline, or Low Battery.
- **DB/entity impact:** `SystemAlert(type, relatedEntityId, severity, message, createdAt)`
- **Authorization rule:** Internal SYSTEM
- **Audit event rule:** Emit `ALERT_GENERATED`
- **Test scenario IDs:** TRK-TC-005
- **Data sensitivity:** Internal.

### 7.5 Group/Vehicle Tracker Default Rule
- **Clause ID:** TRK-CTR-05
- **Related Stories:** TRK-004, TRK-005
- **API contract:** `GET /api/v1/tracking/tours/{tourId}/vehicle`
- **Service rule:** The default tracking layer for a tour group is the vehicle/guide tracker.
- **Test scenario IDs:** TRK-TC-006

### 7.6 Selected Individual Tracker Visibility Rule
- **Clause ID:** TRK-CTR-06
- **Related Stories:** TRK-006
- **Service rule:** Selected tracker is only visible if the child has `selected_tracker_authorized = true` and there is a valid operational reason recorded.

## 8. Security & Compliance
- **Authorization Matrix:** Required Roles: GUIDE, PARENT, STAFF
- **Role/Scope-based Location Visibility Rule:**
  - **Clause ID:** TRK-CTR-07
  - PARENT can only view Vehicle/Group location for active tours their child is linked to.
  - PARENT can only view Selected Tracker location if their child is the specific target and it is authorized.
  - OTHERS (Non-assigned teachers/guides) = 403 FORBIDDEN.
- **Tracking Access Audit Contract:** 
  - **Clause ID:** TRK-CTR-08
  - **Related Stories:** TRK-009
  - **Rule:** Every access to `GET /api/v1/tracking/tours/{tourId}/...` MUST emit an audit log `TRACKING_ACCESSED`.
- **No Raw Telemetry Exposure:** Raw GPS coordinates without masking or aggregation must never be exposed directly to PARENT role.

## 9. Operation & Resilience
- **Offline behavior:** Queue location points offline, batch upload.
- **Implementation steps:** 1. Test Spec 2. Red Gate 3. DTO/Entity 4. Service 5. Controller 6. Verify.
- **Rollback/incident runbook:** Revert Flyway schema, rollback deployment.

## 10. QA & Verification
- **Test scenarios with stable IDs:**
  - TRK-TC-001: Guide vehicle location updates; TRK-TC-002: Parent views active tour only
- **Red Gate Evidence Requirement:** Yes, tests must fail against `UnsupportedOperationException` stub before GREEN phase.
- **Verification method:** JUnit 5 + Mockito + MockMvc + Spring Security Test.
- **API verification samples:** `ApiResponse.success(...)` vs `ApiResponse.error(...)`.

## 11. AI Constraints & Readiness
- **AI Prompt Constraints:** Do not hallucinate endpoints. Do not leak PII in mock data. Strictly adhere to RBAC. Spring Boot conventions.
- **Open questions:** InsightFace licensing finalization (if applicable).
- **EDS readiness summary:** READY FOR TEST SPEC
