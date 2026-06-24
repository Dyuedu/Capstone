# Parent Linking EDS

**Document ID:** `VTK-EDS-LINK-001`
**Owner/Reviewer:** BMAD Architect / Technical Writer
**Status:** Ready for Test Spec
**Changelog:**
- 2026-06-25: Initial Draft

## 1. Module Overview
Links parent accounts to students via CCCD/fallback identifiers.

## 2. Scope / Out of Scope
- **In Scope:** Core backend business logic and persistence for Parent Linking.
- **Out of Scope:** UI/UX frontend implementation, QR attendance (explicitly excluded), parent direct booking (excluded), payment gateways.

## 3. Source of Truth
- **Related PRD sections:** FR-21
- **Related BR:** BR-LINK-01
- **Related UC:** UJ-3
- **Related ADR:** ADR-001 (Monolith), ADR-007 (RBAC)

## 4. Traceability Matrix & NFR/SLA
- **Traceability:** Mapped to Epics and Story requirements.
- **NFR/SLA:** 99.9% API availability. Max 500ms latency. Zero PII leakage in logs.

## 5. Diagrams
- **Static model PlantUML:** (Placeholder - To be detailed in code)
- **Sequence diagram PlantUML:** (Placeholder - Standard Request/Response pattern)

## 6. Domain Events & API Specification
- **Domain events:** PARENT_STUDENT_LINKED, LINK_REJECTED
- **API Specification:** `POST /api/v1/parents/link-student`

## 7. Technical Contract Definitions
- **DTO contract:** `StudentLinkRequest(studentId, fallbackIdentifier)`
- **Service contract:** `ParentLinkingService.linkStudent(parentId, studentId, identifier)`
- **Repository/data access contract:** `ParentStudentLinkRepository`
- **Database table/entity impact:** `ParentStudentLink(parentId, studentId, status, verifiedBy, verifiedAt)` mapped via JPA + Flyway migrations.
- **Error codes:** `AUTH_NOT_FOUND, LINK_INVALID_IDENTIFIER`, plus global 401/403/500 `ApiResponse` standards.

## 8. Security & Compliance
- **Authorization Matrix:** Required Roles: PARENT, STAFF, ADMIN
- **Sensitive data handling:** CCCD, fallback identifiers must be encrypted/masked.
- **Audit logging rule:** All mutations emit audit log events via `AuditEventService`.

## 9. Operation & Resilience
- **Offline behavior:** Not applicable
- **Implementation steps:** 1. Test Spec 2. Red Gate 3. DTO/Entity 4. Service 5. Controller 6. Verify.
- **Rollback/incident runbook:** Revert Flyway schema, rollback deployment.

## 10. QA & Verification
- **Test scenarios with stable IDs:**
  - LINK-TC-001: Success link; LINK-TC-002: Invalid CCCD fails
- **Red Gate Evidence Requirement:** Yes, tests must fail against `UnsupportedOperationException` stub before GREEN phase.
- **Verification method:** JUnit 5 + Mockito + MockMvc + Spring Security Test.
- **API verification samples:** `ApiResponse.success(...)` vs `ApiResponse.error(...)`.

## 11. AI Constraints & Readiness
- **AI Prompt Constraints:** Do not hallucinate endpoints. Do not leak PII in mock data. Strictly adhere to RBAC. Spring Boot conventions.
- **Open questions:** InsightFace licensing finalization (if applicable).
- **EDS readiness summary:** READY FOR TEST SPEC
