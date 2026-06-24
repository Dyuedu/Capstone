# Notification EDS

**Document ID:** `VTK-EDS-NOTIF-001`
**Owner/Reviewer:** BMAD Architect / Technical Writer
**Status:** Ready for Test Spec
**Changelog:**
- 2026-06-25: Initial Draft

## 1. Module Overview
Fanout messaging for tour events, incidents, system alerts.

## 2. Scope / Out of Scope
- **In Scope:** Core backend business logic and persistence for Notification.
- **Out of Scope:** UI/UX frontend implementation, QR attendance (explicitly excluded), parent direct booking (excluded), payment gateways.

## 3. Source of Truth
- **Related PRD sections:** FR-30
- **Related BR:** BR-NOT-01
- **Related UC:** All
- **Related ADR:** ADR-001 (Monolith), ADR-007 (RBAC)

## 4. Traceability Matrix & NFR/SLA
- **Traceability:** Mapped to Epics and Story requirements.
- **NFR/SLA:** 99.9% API availability. Max 500ms latency. Zero PII leakage in logs.

## 5. Diagrams
- **Static model PlantUML:** (Placeholder - To be detailed in code)
- **Sequence diagram PlantUML:** (Placeholder - Standard Request/Response pattern)

## 6. Domain Events & API Specification
- **Domain events:** NOTIFICATION_SENT
- **API Specification:** `GET /api/v1/notifications`

## 7. Technical Contract Definitions
- **DTO contract:** `NotificationResponse(id, type, message, isRead, createdAt)`
- **Service contract:** `NotificationService.sendFanout(request)`
- **Repository/data access contract:** `NotificationRepository`
- **Database table/entity impact:** `Notification(accountId, type, message, isRead, createdAt)` mapped via JPA + Flyway migrations.
- **Error codes:** `NOTIF_NOT_FOUND`, plus global 401/403/500 `ApiResponse` standards.

## 8. Security & Compliance
- **Authorization Matrix:** Required Roles: ALL
- **Sensitive data handling:** No sensitive PII in push notification payload.
- **Audit logging rule:** All mutations emit audit log events via `AuditEventService`.

## 9. Operation & Resilience
- **Offline behavior:** Push notifications, local queuing.
- **Implementation steps:** 1. Test Spec 2. Red Gate 3. DTO/Entity 4. Service 5. Controller 6. Verify.
- **Rollback/incident runbook:** Revert Flyway schema, rollback deployment.

## 10. QA & Verification
- **Test scenarios with stable IDs:**
  - NOT-TC-001: Fetch notifications; NOT-TC-002: Incident triggers push to Admin
- **Red Gate Evidence Requirement:** Yes, tests must fail against `UnsupportedOperationException` stub before GREEN phase.
- **Verification method:** JUnit 5 + Mockito + MockMvc + Spring Security Test.
- **API verification samples:** `ApiResponse.success(...)` vs `ApiResponse.error(...)`.

## 11. AI Constraints & Readiness
- **AI Prompt Constraints:** Do not hallucinate endpoints. Do not leak PII in mock data. Strictly adhere to RBAC. Spring Boot conventions.
- **Open questions:** InsightFace licensing finalization (if applicable).
- **EDS readiness summary:** READY FOR TEST SPEC

## 12. Added Contracts (Wave 2C Patch)

### Clause ID: NOT-C-01
* **Section number and heading:** 7. Technical Contract Definitions - Emergency Priority Contract
* **Related story IDs:** NOT-004
* **API contract if applicable:** N/A
* **DTO contract if applicable:** `EmergencyNotificationEvent`
* **Service rule:** Handle emergency notifications with highest priority, bypassing normal queues.
* **DB/entity impact:** Writes to `Notification`.
* **Authorization rule:** Requires ADMIN/GUIDE role.
* **Audit event rule:** `EMERGENCY_NOTIF_SENT`
* **Error codes:** N/A
* **Test scenario IDs:** NOT-TC-003
* **Data sensitivity:** Medium.
* **Open questions:** None.

### Clause ID: NOT-C-02
* **Section number and heading:** 7. Technical Contract Definitions - Retry/Failure Contract
* **Related story IDs:** NOT-006
* **API contract if applicable:** N/A
* **DTO contract if applicable:** N/A
* **Service rule:** Retry failed notification deliveries up to defined limit.
* **DB/entity impact:** Updates `Notification` status.
* **Authorization rule:** Internal.
* **Audit event rule:** `NOTIF_RETRY`
* **Error codes:** N/A
* **Test scenario IDs:** NOT-TC-004
* **Data sensitivity:** Low.
* **Open questions:** None.

### Clause ID: NOT-C-03
* **Section number and heading:** 7. Technical Contract Definitions - Sensitive Content Minimization Contract
* **Related story IDs:** NOT-007
* **API contract if applicable:** N/A
* **DTO contract if applicable:** N/A
* **Service rule:** Exclude PII from push notification payload.
* **DB/entity impact:** N/A
* **Authorization rule:** PII protection.
* **Audit event rule:** N/A
* **Error codes:** N/A
* **Test scenario IDs:** NOT-TC-005
* **Data sensitivity:** High (PII).
* **Open questions:** None.

### Clause ID: NOT-C-04
* **Section number and heading:** 7. Technical Contract Definitions - Notification Audit Contract
* **Related story IDs:** NOT-008
* **API contract if applicable:** N/A
* **DTO contract if applicable:** N/A
* **Service rule:** Write all notification sent/failed events to audit log.
* **DB/entity impact:** Writes to `AuditLog`.
* **Authorization rule:** Internal Audit.
* **Audit event rule:** `NOTIF_AUDIT_LOGGED`
* **Error codes:** N/A
* **Test scenario IDs:** NOT-TC-006
* **Data sensitivity:** Medium.
* **Open questions:** None.
