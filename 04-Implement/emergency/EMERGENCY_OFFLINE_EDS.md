# Emergency & Offline EDS

**Document ID:** `VTK-EDS-EMERG-001`
**Owner/Reviewer:** BMAD Architect / Technical Writer
**Status:** Ready for Test Spec
**Changelog:**
- 2026-06-25: Initial Draft

## 1. Module Overview
Incident reporting, missing student flows, offline evidence collection.

## 2. Scope / Out of Scope
- **In Scope:** Core backend business logic and persistence for Emergency & Offline.
- **Out of Scope:** UI/UX frontend implementation, QR attendance (explicitly excluded), parent direct booking (excluded), payment gateways.

## 3. Source of Truth
- **Related PRD sections:** FR-24, FR-25
- **Related BR:** BR-INC-01
- **Related UC:** UJ-4
- **Related ADR:** ADR-001 (Monolith), ADR-007 (RBAC)

## 4. Traceability Matrix & NFR/SLA
- **Traceability:** Mapped to Epics and Story requirements.
- **NFR/SLA:** 99.9% API availability. Max 500ms latency. Zero PII leakage in logs.

## 5. Diagrams
- **Static model PlantUML:** (Placeholder - To be detailed in code)
- **Sequence diagram PlantUML:** (Placeholder - Standard Request/Response pattern)

## 6. Domain Events & API Specification
- **Domain events:** INCIDENT_REPORTED, INCIDENT_RESOLVED
- **API Specification:** `POST /api/v1/incidents`

## 7. Technical Contract Definitions
### 7.1 Offline Operation Record Contract
- **Clause ID:** EMG-CTR-01
- **Related Stories:** EMG-004, EMG-009
- **API contract:** None directly (Client-side mechanism). Payloads sent later via sync endpoints.
- **Service rule:** Every offline record MUST contain a `localUUID` and `deviceTimestamp`.
- **DB/entity impact:** Sync tables include `localId`, `deviceTimestamp`, `syncedAt`.
- **Data sensitivity:** Internal operational data.

### 7.2 Offline Sync, Idempotency & Conflict Resolution Contract
- **Clause ID:** EMG-CTR-02
- **Related Stories:** EMG-003, EMG-005, EMG-009
- **API contract:** `POST /api/v1/sync/batch`
- **DTO contract:** `SyncBatchRequest(List<OfflinePayload>)`
- **Service rule:** Idempotency is enforced using `localUUID`. Conflict resolution strategy is Last-Write-Wins based on `deviceTimestamp` for field updates (Attendance, Checkpoints). Incidents with same correlation key are merged. Tour Manager manual resolution is required for tracker replacement conflicts.
- **DB/entity impact:** Updates respective entities and logs `SyncConflict` if manual resolution needed.
- **Test scenario IDs:** EMG-TC-002

### 7.3 Tracker Replacement Contract
- **Clause ID:** EMG-CTR-03
- **Related Stories:** EMG-001, EMG-002
- **API contract:** `POST /api/v1/tracking/replace`
- **DTO contract:** `TrackerReplacementRequest(tourId, oldDeviceCode, newDeviceCode, reason, localUUID)`
- **Service rule:** If online, assignment becomes `Pending Manager Confirmation`. Old tracker marked `Replaced`, new tracker marked `Active` only after confirmation. Tour Manager receives an alert.
- **DB/entity impact:** `TrackerAssignment`, `SystemAlert`
- **Test scenario IDs:** EMG-TC-003, EMG-TC-004

### 7.4 Missing Student Escalation Evidence Package
- **Clause ID:** EMG-CTR-04
- **Related Stories:** EMG-006, EMG-007
- **API contract:** `POST /api/v1/incidents`
- **Service rule:** When type is `MISSING_STUDENT`, system automatically queries and attaches Last Checkpoint, Headcount Status, Vehicle Tracker State, and Selected Tracker State to the incident payload context.
- **DB/entity impact:** `IncidentContext` JSONB column.
- **Test scenario IDs:** EMG-TC-001

### 7.5 Emergency Severity/Timer Policy Contract
- **Clause ID:** EMG-CTR-05
- **Related Stories:** EMG-010
- **API contract:** Internal Job `IncidentEscalationMonitor`
- **Service rule:** High severity incidents (e.g., missing student) that are not acknowledged by a Tour Manager within configured time (e.g., 5 mins) are automatically escalated to Admin.
- **DB/entity impact:** Update `Incident(status, escalationLevel)`
- **Test scenario IDs:** EMG-TC-005

### 7.6 Critical Notification Fallback Contract
- **Clause ID:** EMG-CTR-06
- **Related Stories:** EMG-008
- **API contract:** Internal `NotificationDispatcher`
- **Service rule:** High severity notifications first attempt Push Notification. If undelivered/unacknowledged within 1 minute, fallback to SMS/Email.
- **DB/entity impact:** `NotificationLog(deliveryStatus, fallbackTriggered)`
- **Test scenario IDs:** EMG-TC-006

## 8. Security & Compliance
- **Authorization Matrix:** Required Roles: GUIDE, STAFF, ADMIN
- **401/403 Role/Scope Rules:**
  - 401 UNAUTHORIZED if token missing/invalid.
  - 403 FORBIDDEN if PARENT attempts to access incident endpoints.
  - 403 FORBIDDEN if GUIDE attempts to manage/resolve incidents outside their tour.
- **Emergency/Offline Audit Contract:**
  - **Clause ID:** EMG-CTR-07
  - **Related Stories:** EMG-009
  - **Rule:** All synced mutations and incident state changes MUST emit audit logs.
- **Sensitive data handling:** Incident details and evidence are highly sensitive. No emergency-service replacement.

## 9. Operation & Resilience
- **Offline behavior:** Critical priority sync queue for incidents.
- **Implementation steps:** 1. Test Spec 2. Red Gate 3. DTO/Entity 4. Service 5. Controller 6. Verify.
- **Rollback/incident runbook:** Revert Flyway schema, rollback deployment.

## 10. QA & Verification
- **Test scenarios with stable IDs:**
  - INC-TC-001: Guide reports missing student; INC-TC-002: Notification fired to Admin
- **Red Gate Evidence Requirement:** Yes, tests must fail against `UnsupportedOperationException` stub before GREEN phase.
- **Verification method:** JUnit 5 + Mockito + MockMvc + Spring Security Test.
- **API verification samples:** `ApiResponse.success(...)` vs `ApiResponse.error(...)`.

## 11. AI Constraints & Readiness
- **AI Prompt Constraints:** Do not hallucinate endpoints. Do not leak PII in mock data. Strictly adhere to RBAC. Spring Boot conventions.
- **Open questions:** InsightFace licensing finalization (if applicable).
- **EDS readiness summary:** READY FOR TEST SPEC
