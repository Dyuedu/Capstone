# Consent & Biometrics EDS

**Document ID:** `VTK-EDS-CONSENT-001`
**Owner/Reviewer:** BMAD Architect / Technical Writer
**Status:** Ready for Test Spec
**Changelog:**
- 2026-06-25: Initial Draft

## 1. Module Overview
Manages parental consent for tour participation, face attendance, media, and selected trackers.

## 2. Scope / Out of Scope
- **In Scope:** Core backend business logic and persistence for Consent & Biometrics.
- **Out of Scope:** UI/UX frontend implementation, QR attendance (explicitly excluded), parent direct booking (excluded), payment gateways.

## 3. Source of Truth
- **Related PRD sections:** FR-12, FR-13
- **Related BR:** BR-CONSENT-01
- **Related UC:** UJ-1, UJ-3
- **Related ADR:** ADR-001 (Monolith), ADR-007 (RBAC)

## 4. Traceability Matrix & NFR/SLA
- **Traceability:** Mapped to Epics and Story requirements.
- **NFR/SLA:** 99.9% API availability. Max 500ms latency. Zero PII leakage in logs.

## 5. Diagrams
- **Static model PlantUML:** (Placeholder - To be detailed in code)
- **Sequence diagram PlantUML:** (Placeholder - Standard Request/Response pattern)

## 6. Domain Events & API Specification
- **Domain events:** CONSENT_UPDATED, CONSENT_REVOKED
- **API Specification:** `POST /api/v1/parents/students/{studentId}/consent`

## 7. Technical Contract Definitions
- **DTO contract:** `ConsentRequest(tourId, faceConsent, mediaConsent, trackerConsent)`
- **Service contract:** `ConsentService.updateConsent(parentId, studentId, request)`
- **Repository/data access contract:** `ConsentRecordRepository`
- **Database table/entity impact:** `ConsentRecord(studentId, tourId, faceConsent, mediaConsent, trackerConsent, parentId, updatedAt)` mapped via JPA + Flyway migrations.
- **Error codes:** `CONSENT_UNAUTHORIZED, CONSENT_EXPIRED`, plus global 401/403/500 `ApiResponse` standards.

## 8. Security & Compliance
- **Authorization Matrix:** Required Roles: PARENT
- **Sensitive data handling:** Consent flags act as boundary for PII visibility. Biometric hints are highly sensitive.
- **Audit logging rule:** All mutations emit audit log events via `AuditEventService`.

## 9. Operation & Resilience
- **Offline behavior:** Not applicable
- **Implementation steps:** 1. Test Spec 2. Red Gate 3. DTO/Entity 4. Service 5. Controller 6. Verify.
- **Rollback/incident runbook:** Revert Flyway schema, rollback deployment.

## 10. QA & Verification
- **Test scenarios with stable IDs:**
  - CON-TC-001: Parent grants consent; CON-TC-002: Unauthorized parent denied
- **Red Gate Evidence Requirement:** Yes, tests must fail against `UnsupportedOperationException` stub before GREEN phase.
- **Verification method:** JUnit 5 + Mockito + MockMvc + Spring Security Test.
- **API verification samples:** `ApiResponse.success(...)` vs `ApiResponse.error(...)`.

## 11. AI Constraints & Readiness
- **AI Prompt Constraints:** Do not hallucinate endpoints. Do not leak PII in mock data. Strictly adhere to RBAC. Spring Boot conventions.
- **Open questions:** InsightFace licensing finalization (if applicable).
- **EDS readiness summary:** READY FOR TEST SPEC
