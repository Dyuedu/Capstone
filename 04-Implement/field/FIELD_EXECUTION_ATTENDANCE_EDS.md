# Field Execution & Attendance EDS

**Document ID:** `VTK-EDS-FIELD-001`
**Owner/Reviewer:** BMAD Architect / Technical Writer
**Status:** Ready for Test Spec
**Changelog:**
- 2026-06-25: Initial Draft

## 1. Module Overview
Handles manual headcount and face-supported attendance (No QR).

## 2. Scope / Out of Scope
- **In Scope:** Core backend business logic and persistence for Field Execution & Attendance.
- **Out of Scope:** UI/UX frontend implementation, QR attendance (explicitly excluded), parent direct booking (excluded), payment gateways.

## 3. Source of Truth
- **Related PRD sections:** FR-14, FR-15, FR-16, FR-35
- **Related BR:** BR-FIELD-01
- **Related UC:** UJ-2, UJ-5
- **Related ADR:** ADR-001 (Monolith), ADR-007 (RBAC)

## 4. Traceability Matrix & NFR/SLA
- **Traceability:** Mapped to Epics and Story requirements.
- **NFR/SLA:** 99.9% API availability. Max 500ms latency. Zero PII leakage in logs.

## 5. Diagrams
- **Static model PlantUML:** (Placeholder - To be detailed in code)
- **Sequence diagram PlantUML:** (Placeholder - Standard Request/Response pattern)

## 6. Domain Events & API Specification
- **Domain events:** ATTENDANCE_LOGGED, ATTENDANCE_SYNCED
- **API Specification:** `POST /api/v1/field/attendance`

## 7. Technical Contract Definitions
### 7.1 Manual Headcount Contract
- **Clause ID:** FLD-CTR-01
- **Related Stories:** FLD-003, FLD-004
- **API contract:** `POST /api/v1/field/attendance/headcount`
- **DTO contract:** `ManualHeadcountRequest(tourId, checkpointId, headCount, confirmationNote)`
- **Service rule:** Headcount must be numeric. Checkpoint cannot be marked complete until headcount is confirmed.
- **DB/entity impact:** `AttendanceHeadcount(tourId, checkpointId, headCount, confirmedBy, confirmedAt)`
- **Authorization rule:** PARENT = 403, GUIDE/TEACHER = 200 (if assigned)
- **Audit event rule:** Emit `HEADCOUNT_CONFIRMED`
- **Error codes:** 400 `INVALID_HEADCOUNT`, 403 `NOT_ASSIGNED_TO_TOUR`
- **Test scenario IDs:** FLD-TC-001, FLD-TC-003
- **Data sensitivity:** Internal operational data.

### 7.2 Checkpoint/Activity Selection Contract
- **Clause ID:** FLD-CTR-02
- **Related Stories:** FLD-001, FLD-002
- **API contract:** `POST /api/v1/field/checkpoint/{checkpointId}/select`
- **DTO contract:** `CheckpointSelectionRequest(tourId, timestamp)`
- **Service rule:** Only active tours can have checkpoints selected. Previous checkpoint must be completed or explicitly bypassed.
- **DB/entity impact:** Update `Checkpoint(status, selectedAt, selectedBy)`
- **Authorization rule:** PARENT = 403, GUIDE = 200 (if assigned)
- **Audit event rule:** Emit `CHECKPOINT_SELECTED`
- **Error codes:** 400 `CHECKPOINT_SEQUENCE_ERROR`
- **Test scenario IDs:** FLD-TC-004
- **Data sensitivity:** Internal operational data.

### 7.3 Student Status Note Contract
- **Clause ID:** FLD-CTR-03
- **Related Stories:** FLD-005
- **API contract:** `POST /api/v1/field/student/{studentId}/note`
- **DTO contract:** `StudentStatusNoteRequest(tourId, noteContent, visibility)`
- **Service rule:** Note must be linked to a specific tour and student. Visibility controls if parent can see it.
- **DB/entity impact:** `StudentStatusNote(studentId, tourId, noteContent, visibility, createdBy, createdAt)`
- **Authorization rule:** TEACHER/GUIDE = 200 (if assigned)
- **Audit event rule:** Emit `STUDENT_NOTE_CREATED`
- **Error codes:** 404 `STUDENT_NOT_FOUND`
- **Test scenario IDs:** FLD-TC-005
- **Data sensitivity:** HIGH (Masked PII).

### 7.4 Final Handover Confirmation Contract
- **Clause ID:** FLD-CTR-04
- **Related Stories:** FLD-006
- **API contract:** `POST /api/v1/field/handover/confirm`
- **DTO contract:** `HandoverConfirmationRequest(tourId, receivingPartyDetails, signatureImage)`
- **Service rule:** All students must be accounted for or have explicit exception notes before final handover.
- **DB/entity impact:** `TourHandover(tourId, receivedBy, signatureUrl, confirmedAt)`
- **Authorization rule:** TEACHER = 200 (if assigned)
- **Audit event rule:** Emit `FINAL_HANDOVER_CONFIRMED`
- **Error codes:** 400 `STUDENTS_UNACCOUNTED_FOR`
- **Test scenario IDs:** FLD-TC-006
- **Data sensitivity:** Medium (Signatures are protected).

### 7.5 Incident Report Contract (Field View)
- **Clause ID:** FLD-CTR-05
- **Related Stories:** FLD-007
- **API contract:** See `EMERGENCY_OFFLINE_EDS.md` for `POST /api/v1/incidents`
- **Service rule:** Field app must allow jumping to incident report from any screen.
- **Test scenario IDs:** FLD-TC-007

### 7.6 Explicit Prohibition of QR Attendance
- **Clause ID:** FLD-CTR-06
- **Related Stories:** FLD-010
- **Service rule:** The system shall NOT expose any API endpoint, QR generator, or scanner for the purpose of student attendance via QR code. Face + Manual headcount are the only supported methods.
- **Test scenario IDs:** FLD-TC-008

## 8. Security & Compliance
- **Authorization Matrix:** Required Roles: GUIDE, STAFF, TEACHER (Only for assigned tours).
- **401/403 Role/Scope Rules:**
  - 401 UNAUTHORIZED if token is missing/expired.
  - 403 FORBIDDEN if user has PARENT role accessing mutation endpoints.
  - 403 FORBIDDEN if GUIDE/TEACHER tries to mutate a tour they are not assigned to.
- **Sensitive Student Data Masking/Scope Rule:** Student identity, health notes, and face images must be masked for non-authorized roles. Responses must only return data within the actor's scope.
- **Field Action Audit Contract:** 
  - **Clause ID:** FLD-CTR-07
  - **Related Stories:** FLD-008, FLD-009
  - **Rule:** Every successful mutation (attendance, headcount, note, handover) MUST call `AuditEventService.logEvent(actorId, action, targetResource)`.
  - **Test scenario IDs:** FLD-TC-009

## 9. Operation & Resilience
- **Offline field action behavior:** 
  - **Clause ID:** FLD-CTR-08
  - **Rule:** If network is unavailable, mobile app saves `AttendanceHeadcount`, `CheckpointSelectionRequest`, and `StudentStatusNoteRequest` locally. UI marks them "Pending Sync". 
  - **Sync Contract:** When connection returns, batched HTTP POST requests are sent. Server resolves conflicts using Last-Write-Wins based on client-provided `deviceTimestamp` compared to server state.
  - **Implementation steps:** 1. Test Spec 2. Red Gate 3. DTO/Entity 4. Service 5. Controller 6. Verify.
  - **Rollback/incident runbook:** Revert Flyway schema, rollback deployment.

## 10. QA & Verification
- **Test scenarios with stable IDs:**
  - ATT-TC-001: Guide logs manual attendance; ATT-TC-002: Offline sync resolution
- **Red Gate Evidence Requirement:** Yes, tests must fail against `UnsupportedOperationException` stub before GREEN phase.
- **Verification method:** JUnit 5 + Mockito + MockMvc + Spring Security Test.
- **API verification samples:** `ApiResponse.success(...)` vs `ApiResponse.error(...)`.

## 11. AI Constraints & Readiness
- **AI Prompt Constraints:** Do not hallucinate endpoints. Do not leak PII in mock data. Strictly adhere to RBAC. Spring Boot conventions.
- **Open questions:** InsightFace licensing finalization (if applicable).
- **EDS readiness summary:** READY FOR TEST SPEC
