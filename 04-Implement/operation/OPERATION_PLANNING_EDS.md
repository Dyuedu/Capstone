# Operation Planning EDS

**Document ID:** `VTK-EDS-OPPLAN-001`
**Owner/Reviewer:** BMAD Architect / Technical Writer
**Status:** Ready for Test Spec
**Changelog:**
- 2026-06-25: Initial Draft

## 1. Module Overview
Pre-tour readiness, vehicle, group, and guide assignment.

## 2. Scope / Out of Scope
- **In Scope:** Core backend business logic and persistence for Operation Planning.
- **Out of Scope:** UI/UX frontend implementation, QR attendance (explicitly excluded), parent direct booking (excluded), payment gateways.

## 3. Source of Truth
- **Related PRD sections:** FR-10, FR-11
- **Related BR:** BR-OP-01
- **Related UC:** UJ-2
- **Related ADR:** ADR-001 (Monolith), ADR-007 (RBAC)

## 4. Traceability Matrix & NFR/SLA
- **Traceability:** Mapped to Epics and Story requirements.
- **NFR/SLA:** 99.9% API availability. Max 500ms latency. Zero PII leakage in logs.

## 5. Diagrams
- **Static model PlantUML:** (Placeholder - To be detailed in code)
- **Sequence diagram PlantUML:** (Placeholder - Standard Request/Response pattern)

## 6. Domain Events & API Specification
- **Domain events:** TOUR_ASSIGNMENT_UPDATED, TOUR_LOCKED
- **API Specification:** `POST /api/v1/tours/{tourId}/assignments`

## 7. Technical Contract Definitions
- **DTO contract:** `AssignmentRequest(vehicleId, guideId, studentIds)`
- **Service contract:** `OperationPlanningService.assignGroup(tourId, request)`
- **Repository/data access contract:** `TourAssignmentRepository`
- **Database table/entity impact:** `TourAssignment(tourId, vehicleId, guideId, studentId)` mapped via JPA + Flyway migrations.
- **Error codes:** `TOUR_LOCKED, ASSIGNMENT_CONFLICT`, plus global 401/403/500 `ApiResponse` standards.

## 8. Security & Compliance
- **Authorization Matrix:** Required Roles: STAFF, ADMIN
- **Sensitive data handling:** Roster mapping is operationally sensitive.
- **Audit logging rule:** All mutations emit audit log events via `AuditEventService`.

## 9. Operation & Resilience
- **Offline behavior:** Read-only offline cache pre-tour.
- **Implementation steps:** 1. Test Spec 2. Red Gate 3. DTO/Entity 4. Service 5. Controller 6. Verify.
- **Rollback/incident runbook:** Revert Flyway schema, rollback deployment.

## 10. QA & Verification
- **Test scenarios with stable IDs:**
  - OPP-TC-001: Staff assigns students; OPP-TC-002: Lock tour prevents changes
- **Red Gate Evidence Requirement:** Yes, tests must fail against `UnsupportedOperationException` stub before GREEN phase.
- **Verification method:** JUnit 5 + Mockito + MockMvc + Spring Security Test.
- **API verification samples:** `ApiResponse.success(...)` vs `ApiResponse.error(...)`.

## 11. AI Constraints & Readiness
- **AI Prompt Constraints:** Do not hallucinate endpoints. Do not leak PII in mock data. Strictly adhere to RBAC. Spring Boot conventions.
- **Open questions:** InsightFace licensing finalization (if applicable).
- **EDS readiness summary:** READY FOR TEST SPEC
