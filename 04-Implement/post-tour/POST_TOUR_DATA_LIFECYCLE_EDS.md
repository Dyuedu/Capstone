# Post-Tour Data Lifecycle EDS

**Document ID:** `VTK-EDS-POST-001`
**Owner/Reviewer:** BMAD Architect / Technical Writer
**Status:** Ready for Test Spec
**Changelog:**
- 2026-06-25: Initial Draft

## 1. Module Overview
Tour closure, data retention, archive, and policy enforcement.

## 2. Scope / Out of Scope
- **In Scope:** Core backend business logic and persistence for Post-Tour Data Lifecycle.
- **Out of Scope:** UI/UX frontend implementation, QR attendance (explicitly excluded), parent direct booking (excluded), payment gateways.

## 3. Source of Truth
- **Related PRD sections:** FR-34
- **Related BR:** BR-ARC-01
- **Related UC:** UJ-9
- **Related ADR:** ADR-001 (Monolith), ADR-007 (RBAC)

## 4. Traceability Matrix & NFR/SLA
- **Traceability:** Mapped to Epics and Story requirements.
- **NFR/SLA:** 99.9% API availability. Max 500ms latency. Zero PII leakage in logs.

## 5. Diagrams
- **Static model PlantUML:** (Placeholder - To be detailed in code)
- **Sequence diagram PlantUML:** (Placeholder - Standard Request/Response pattern)

## 6. Domain Events & API Specification
- **Domain events:** TOUR_ARCHIVED, DATA_PURGED
- **API Specification:** `POST /api/v1/admin/tours/{tourId}/archive`

## 7. Technical Contract Definitions
- **DTO contract:** `ArchiveRequest(tourId, reason)`
- **Service contract:** `ArchiveService.archiveTour(tourId)`
- **Repository/data access contract:** `ArchiveJobRepository`
- **Database table/entity impact:** `ArchiveJob(tourId, status, archivedAt)` mapped via JPA + Flyway migrations.
- **Error codes:** `TOUR_ACTIVE, ARCHIVE_IN_PROGRESS`, plus global 401/403/500 `ApiResponse` standards.

## 8. Security & Compliance
- **Authorization Matrix:** Required Roles: ADMIN
- **Sensitive data handling:** Anonymization and purge processes.
- **Audit logging rule:** All mutations emit audit log events via `AuditEventService`.

## 9. Operation & Resilience
- **Offline behavior:** N/A
- **Implementation steps:** 1. Test Spec 2. Red Gate 3. DTO/Entity 4. Service 5. Controller 6. Verify.
- **Rollback/incident runbook:** Revert Flyway schema, rollback deployment.

## 10. QA & Verification
- **Test scenarios with stable IDs:**
  - ARC-TC-001: Admin archives tour; ARC-TC-002: PII purged after retention period
- **Red Gate Evidence Requirement:** Yes, tests must fail against `UnsupportedOperationException` stub before GREEN phase.
- **Verification method:** JUnit 5 + Mockito + MockMvc + Spring Security Test.
- **API verification samples:** `ApiResponse.success(...)` vs `ApiResponse.error(...)`.

## 11. AI Constraints & Readiness
- **AI Prompt Constraints:** Do not hallucinate endpoints. Do not leak PII in mock data. Strictly adhere to RBAC. Spring Boot conventions.
- **Open questions:** InsightFace licensing finalization (if applicable).
- **EDS readiness summary:** READY FOR TEST SPEC

## 12. Added Contracts (Wave 2C Patch)

### Clause ID: ARC-C-01
* **Section number and heading:** 7. Technical Contract Definitions - Post-Tour Summary Contract
* **Related story IDs:** ARC-002, ARC-003, ARC-004
* **API contract if applicable:** `GET /api/v1/summary/child/{childId}`, `GET /api/v1/summary/school/{tourId}`
* **DTO contract if applicable:** `SummaryResponse`
* **Service rule:** Generate and retrieve post-tour summaries with proper scoping.
* **DB/entity impact:** Reads multiple tables, writes/reads `Summary`.
* **Authorization rule:** PARENT linked child check, SCHOOL scope check.
* **Audit event rule:** `SUMMARY_GENERATED`, `SUMMARY_VIEWED`
* **Error codes:** `401 UNAUTHORIZED`, `403 FORBIDDEN`
* **Test scenario IDs:** ARC-TC-003, ARC-TC-004
* **Data sensitivity:** Medium.
* **Open questions:** None.

### Clause ID: ARC-C-02
* **Section number and heading:** 7. Technical Contract Definitions - Retention/Lifecycle Contract
* **Related story IDs:** ARC-005
* **API contract if applicable:** N/A (Scheduled Job)
* **DTO contract if applicable:** N/A
* **Service rule:** Delete or anonymize PII based on retention periods.
* **DB/entity impact:** Deletes/Anonymizes PII across tables.
* **Authorization rule:** Internal Job.
* **Audit event rule:** `DATA_PURGED`
* **Error codes:** N/A
* **Test scenario IDs:** ARC-TC-005
* **Data sensitivity:** High (PII).
* **Open questions:** None.

### Clause ID: ARC-C-03
* **Section number and heading:** 7. Technical Contract Definitions - Export/Report Access Control Contract
* **Related story IDs:** ARC-006
* **API contract if applicable:** `GET /api/v1/summary/*`
* **DTO contract if applicable:** N/A
* **Service rule:** Strict RBAC enforcement for any bulk export or summary access.
* **DB/entity impact:** N/A
* **Authorization rule:** Strict RBAC.
* **Audit event rule:** `UNAUTHORIZED_ARCHIVE_ACCESS`
* **Error codes:** `403 FORBIDDEN`
* **Test scenario IDs:** ARC-TC-006
* **Data sensitivity:** High.
* **Open questions:** None.

### Clause ID: ARC-C-04
* **Section number and heading:** 7. Technical Contract Definitions - Archive Audit Contract
* **Related story IDs:** ARC-007
* **API contract if applicable:** N/A
* **DTO contract if applicable:** N/A
* **Service rule:** Write all archive and purge events to audit log.
* **DB/entity impact:** Writes to `AuditLog`.
* **Authorization rule:** Internal Audit.
* **Audit event rule:** `PURGE_AUDIT_LOGGED`
* **Error codes:** N/A
* **Test scenario IDs:** ARC-TC-007
* **Data sensitivity:** Medium.
* **Open questions:** None.
