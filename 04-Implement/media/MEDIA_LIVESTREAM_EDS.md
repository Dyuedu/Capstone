# Media & Livestream EDS

**Document ID:** `VTK-EDS-MEDIA-001`
**Owner/Reviewer:** BMAD Architect / Technical Writer
**Status:** Ready for Test Spec
**Changelog:**
- 2026-06-25: Initial Draft

## 1. Module Overview
Photo/video albums, livestream metadata. Hidden by default.

## 2. Scope / Out of Scope
- **In Scope:** Core backend business logic and persistence for Media & Livestream.
- **Out of Scope:** UI/UX frontend implementation, QR attendance (explicitly excluded), parent direct booking (excluded), payment gateways.

## 3. Source of Truth
- **Related PRD sections:** FR-26, FR-27
- **Related BR:** BR-MED-01
- **Related UC:** UJ-6, UJ-7
- **Related ADR:** ADR-001 (Monolith), ADR-007 (RBAC)

## 4. Traceability Matrix & NFR/SLA
- **Traceability:** Mapped to Epics and Story requirements.
- **NFR/SLA:** 99.9% API availability. Max 500ms latency. Zero PII leakage in logs.

## 5. Diagrams
- **Static model PlantUML:** (Placeholder - To be detailed in code)
- **Sequence diagram PlantUML:** (Placeholder - Standard Request/Response pattern)

## 6. Domain Events & API Specification
- **Domain events:** MEDIA_UPLOADED, MEDIA_REMOVED
- **API Specification:** `POST /api/v1/media/upload`

## 7. Technical Contract Definitions
- **DTO contract:** `MediaUploadRequest(tourId, fileKey, type)`
- **Service contract:** `MediaService.processMedia(request)`
- **Repository/data access contract:** `TourMediaRepository`
- **Database table/entity impact:** `TourMedia(tourId, fileKey, type, status, uploadedBy)` mapped via JPA + Flyway migrations.
- **Error codes:** `MEDIA_NO_CONSENT, UPLOAD_FAILED`, plus global 401/403/500 `ApiResponse` standards.

## 8. Security & Compliance
- **Authorization Matrix:** Required Roles: GUIDE, PARENT, STAFF
- **Sensitive data handling:** Strictly governed by Consent. Hidden by default until processed/approved.
- **Audit logging rule:** All mutations emit audit log events via `AuditEventService`.

## 9. Operation & Resilience
- **Offline behavior:** Uploads deferred until Wi-Fi/strong connection.
- **Implementation steps:** 1. Test Spec 2. Red Gate 3. DTO/Entity 4. Service 5. Controller 6. Verify.
- **Rollback/incident runbook:** Revert Flyway schema, rollback deployment.

## 10. QA & Verification
- **Test scenarios with stable IDs:**
  - MED-TC-001: Media uploaded; MED-TC-002: Parent without consent cannot view
- **Red Gate Evidence Requirement:** Yes, tests must fail against `UnsupportedOperationException` stub before GREEN phase.
- **Verification method:** JUnit 5 + Mockito + MockMvc + Spring Security Test.
- **API verification samples:** `ApiResponse.success(...)` vs `ApiResponse.error(...)`.

## 11. AI Constraints & Readiness
- **AI Prompt Constraints:** Do not hallucinate endpoints. Do not leak PII in mock data. Strictly adhere to RBAC. Spring Boot conventions.
- **Open questions:** InsightFace licensing finalization (if applicable).
- **EDS readiness summary:** READY FOR TEST SPEC

## 12. Added Contracts (Wave 2C Patch)

### Clause ID: MED-C-01
* **Section number and heading:** 7. Technical Contract Definitions - Media Visibility Contract
* **Related story IDs:** MED-001, MED-005
* **API contract if applicable:** `GET /api/v1/media`, `GET /api/v1/media/{mediaId}`
* **DTO contract if applicable:** `MediaListResponse`, `MediaDetailResponse`
* **Service rule:** Only return media tagged for the linked child or general tour.
* **DB/entity impact:** Reads `TourMedia` and `Consent` flags.
* **Authorization rule:** Requires PARENT role, linked child check.
* **Audit event rule:** `MEDIA_VIEWED`
* **Error codes:** `401 UNAUTHORIZED`, `403 FORBIDDEN`
* **Test scenario IDs:** MED-TC-003, MED-TC-004
* **Data sensitivity:** High (Photos). Must respect consent.
* **Open questions:** None.

### Clause ID: MED-C-02
* **Section number and heading:** 7. Technical Contract Definitions - Media Consent Validation Contract
* **Related story IDs:** MED-003
* **API contract if applicable:** N/A (Internal filter)
* **DTO contract if applicable:** N/A
* **Service rule:** Media without valid consent must be hidden/filtered.
* **DB/entity impact:** Reads `Consent` flags.
* **Authorization rule:** Consent enforcement.
* **Audit event rule:** `CONSENT_CHECK_FAILED`
* **Error codes:** `MEDIA_NO_CONSENT`
* **Test scenario IDs:** MED-TC-005
* **Data sensitivity:** High.
* **Open questions:** None.

### Clause ID: MED-C-03
* **Section number and heading:** 7. Technical Contract Definitions - Livestream Session Metadata Contract
* **Related story IDs:** MED-004
* **API contract if applicable:** `POST /api/v1/livestream`
* **DTO contract if applicable:** `LivestreamStartRequest`
* **Service rule:** Start livestream session, enforce host control.
* **DB/entity impact:** Writes to `LivestreamMetadata`.
* **Authorization rule:** Requires GUIDE role.
* **Audit event rule:** `LIVESTREAM_STARTED`
* **Error codes:** `LIVESTREAM_FAILED`
* **Test scenario IDs:** MED-TC-006
* **Data sensitivity:** High.
* **Open questions:** None.

### Clause ID: MED-C-04
* **Section number and heading:** 7. Technical Contract Definitions - Media/Livestream Audit Contract
* **Related story IDs:** MED-006
* **API contract if applicable:** N/A
* **DTO contract if applicable:** N/A
* **Service rule:** Write all media and livestream events to audit log.
* **DB/entity impact:** Writes to `AuditLog`.
* **Authorization rule:** Internal Audit.
* **Audit event rule:** `MEDIA_AUDIT_LOGGED`
* **Error codes:** N/A
* **Test scenario IDs:** MED-TC-007
* **Data sensitivity:** Medium.
* **Open questions:** None.
