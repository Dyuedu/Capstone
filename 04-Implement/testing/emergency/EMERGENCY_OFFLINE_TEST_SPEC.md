# Emergency & Offline Test Spec

**Document ID:** `VTK-TS-EMG-001`
**Owner/Reviewer:** BMAD QA Architect
**Status:** DRAFT

## 1. Metadata & Test Basis
- **Related Stories:** EMG-001 Tour Guide replaces/swaps tracker in field, EMG-002 Tour Manager receives tracker replacement alert, EMG-003 Tour Manager resolves offline sync conflict, EMG-004 Teacher/Tour Guide saves offline field operation, EMG-005 System syncs offline field operation when connection returns, EMG-006 Teacher/Tour Guide handles missing student escalation, EMG-007 System attaches last known status to emergency escalation, EMG-008 Critical notification priority and fallback is applied, EMG-009 Offline records are timestamped, idempotent, and auditable, EMG-010 Emergency escalation has configured timer/severity rules
- **Related EDS Sections:** `EMERGENCY_OFFLINE_EDS`
- **Related PRD/BR/UC/NFR:** FR-24, FR-25
- **Test Basis:** Verify functional bounds, RBAC guards, and error cases for Emergency & Offline.
- **Implementation Warning:** Implementation is not authorized by this Test Spec. This document is for planning and review only. Implementation remains blocked until Test Spec Review PASS and future Red Gate Evidence PASS for the selected module.

## 2. Test Conditions
- Must enforce strict role-based access.
- Must throw explicitly expected errors for invalid or unauthorized input.
- Database must roll back properly on failed mutations.

## 3. Test Case Specification

### EMG-TC-001: Create Missing Student Incident
- **Related Story:** EMG-006, EMG-007
- **Related AC:** AC-EMG-006-04, AC-EMG-007-04
- **Related AC text:** Actor: Teacher | Precondition: Authorized | Action: Escalates missing student
- **Related EDS clause:** EMG-CTR-04
- **Objective:** Verify incident creation automatically attaches relevant context.
- **Preconditions:** Active tour, Last checkpoint exists, vehicle tracker exists.
- **Test data classification:** Synthetic Data Only
- **Oracle source:** Story EMG-006 AC AC-EMG-006-04; EDS EMG-CTR-04
- **Test type:** Integration
- **Security/audit relevance:** Yes, highly sensitive data.
- **Red Gate expectation:** Stub throws `UnsupportedOperationException`.
- **Steps:** 
  1. User lacking role attempts POST. Verify 401 unauthenticated access or 403 unauthorized role/scope rejections.
  2. POST to `/api/v1/incidents` with type `MISSING_STUDENT`.
  3. Verify missing student escalation evidence package contains last checkpoint, headcount, and tracker states.
  4. Verify no real PII in test data is used for missing student.

### EMG-TC-002: Offline Sync, Idempotency & Conflict Resolution
- **Related Story:** EMG-003, EMG-004, EMG-005, EMG-009
- **Related AC:** AC-EMG-003-01, AC-EMG-004-02, AC-EMG-005-02
- **Related AC text:** System syncs offline records
- **Related EDS clause:** EMG-CTR-02
- **Objective:** Verify batch sync handles idempotency and conflicts.
- **Preconditions:** Server has existing state.
- **Test data classification:** Synthetic Data Only
- **Oracle source:** Story EMG-003 AC AC-EMG-003-02; EDS EMG-CTR-02
- **Test type:** Integration
- **Security/audit relevance:** Yes, audit required.
- **Red Gate expectation:** Stub throws `UnsupportedOperationException`.
- **Steps:** 
  1. Trigger offline operation local save.
  2. Verify offline record includes localId, actorId, deviceId, tourId, actionType, payload, createdAtClient, syncStatus.
  3. Trigger sync when connection returns.
  4. Send POST batch with identical `localId` twice. Verify duplicate sync request does not create duplicate business action (idempotency key behavior).
  5. Post conflicting data. Verify conflict resolution behavior logs conflict or applies Last-Write-Wins only if supported by EDS.

### EMG-TC-003: Request Tracker Replacement
- **Related Story:** EMG-001
- **Related AC:** AC-EMG-001-03
- **Related AC text:** Actor: Tour Guide | Precondition: Authorized | Action: Replaces tracker
- **Related EDS clause:** EMG-CTR-03
- **Objective:** Verify guide can request tracker replacement.
- **Preconditions:** Active assignment.
- **Test data classification:** Synthetic Data Only
- **Oracle source:** Story EMG-001 AC AC-EMG-001-03; EDS EMG-CTR-03
- **Test type:** Integration
- **Security/audit relevance:** Yes.
- **Red Gate expectation:** Stub throws `UnsupportedOperationException`.
- **Steps:** 
  1. Guide performs tracker replacement request.
  2. Verify 200 OK and assignment state updated to pending.

### EMG-TC-004: Manager Receives Tracker Replacement Alert
- **Related Story:** EMG-002
- **Related AC:** AC-EMG-002-03
- **Related AC text:** Tracker replacement generates alert
- **Related EDS clause:** EMG-CTR-03
- **Objective:** Verify alert is generated upon replacement request.
- **Preconditions:** Request created.
- **Test data classification:** Synthetic Data Only
- **Oracle source:** Story EMG-002 AC AC-EMG-002-03; EDS EMG-CTR-03
- **Test type:** Unit
- **Security/audit relevance:** No.
- **Red Gate expectation:** Stub throws `UnsupportedOperationException`.
- **Steps:** 
  1. Trigger replacement request. Verify SystemAlert created.

### EMG-TC-005: Emergency Severity/Timer Escalation
- **Related Story:** EMG-010
- **Related AC:** AC-EMG-010-05
- **Related AC text:** System applies notification policy
- **Related EDS clause:** EMG-CTR-05
- **Objective:** Verify unacknowledged high severity incidents escalate.
- **Preconditions:** High severity incident unacknowledged for 5 mins.
- **Test data classification:** Synthetic Data Only
- **Oracle source:** Story EMG-010 AC AC-EMG-010-05; EDS EMG-CTR-05
- **Test type:** Unit
- **Security/audit relevance:** No.
- **Red Gate expectation:** Stub throws `UnsupportedOperationException`.
- **Steps:** 
  1. Check emergency severity/timer policy triggering escalation monitor.
  2. Verify incident escalated.

### EMG-TC-006: Critical Notification Fallback
- **Related Story:** EMG-008
- **Related AC:** AC-EMG-008-05
- **Related AC text:** Fallback channel triggered
- **Related EDS clause:** EMG-CTR-06
- **Objective:** Verify SMS/Email fallback for critical notifications.
- **Preconditions:** Push notification fails.
- **Test data classification:** Synthetic Data Only
- **Oracle source:** Story EMG-008 AC AC-EMG-008-05; EDS EMG-CTR-06
- **Test type:** Unit
- **Security/audit relevance:** No.
- **Red Gate expectation:** Stub throws `UnsupportedOperationException`.
- **Steps:** 
  1. Trigger critical notification fallback after mock Push failure.
  2. Verify emergency/offline audit event verification confirms fallback.

## 4. Execution Plans
### Acceptance Criteria to Test Case Mapping

| Story ID | AC ID | AC text | Test Case ID(s) | Test type | Oracle source | Coverage status | Notes |
|---|---|---|---|---|---|---|---|
| EMG-001 | AC-EMG-001-01 | **Actor:** System | **Precondition:** Offline acti... | EMG-TC-002 | Integration | Story EMG-001 AC AC-EMG-001-01; EDS EMERGENCY_OFFLINE_EDS.md §7.1 | COVERED | None |
| EMG-001 | AC-EMG-001-02 | **Actor:** System | **Precondition:** Connection r... | EMG-TC-002 | Integration | Story EMG-001 AC AC-EMG-001-02; EDS EMERGENCY_OFFLINE_EDS.md §7.2 | COVERED | None |
| EMG-001 | AC-EMG-001-03 | **Actor:** Tour Guide | **Precondition:** Authoriz... | EMG-TC-003 | Integration | Story EMG-001 AC AC-EMG-001-03; EDS EMERGENCY_OFFLINE_EDS.md §7.3 | COVERED | None |
| EMG-001 | AC-EMG-001-04 | **Actor:** Teacher | **Precondition:** Authorized ... | EMG-TC-001 | Integration | Story EMG-001 AC AC-EMG-001-04; EDS EMERGENCY_OFFLINE_EDS.md §7.4 | COVERED | None |
| EMG-001 | AC-EMG-001-05 | **Actor:** System | **Precondition:** Emergency es... | EMG-TC-005 | Unit | Story EMG-001 AC AC-EMG-001-05; EDS EMERGENCY_OFFLINE_EDS.md §7.5 | COVERED | None |
| EMG-002 | AC-EMG-002-01 | **Actor:** System | **Precondition:** Offline acti... | EMG-TC-002 | Integration | Story EMG-002 AC AC-EMG-002-01; EDS EMERGENCY_OFFLINE_EDS.md §7.1 | COVERED | None |
| EMG-002 | AC-EMG-002-02 | **Actor:** System | **Precondition:** Connection r... | EMG-TC-002 | Integration | Story EMG-002 AC AC-EMG-002-02; EDS EMERGENCY_OFFLINE_EDS.md §7.2 | COVERED | None |
| EMG-002 | AC-EMG-002-03 | **Actor:** Tour Guide | **Precondition:** Authoriz... | EMG-TC-003 | Integration | Story EMG-002 AC AC-EMG-002-03; EDS EMERGENCY_OFFLINE_EDS.md §7.3 | COVERED | None |
| EMG-002 | AC-EMG-002-04 | **Actor:** Teacher | **Precondition:** Authorized ... | EMG-TC-001 | Integration | Story EMG-002 AC AC-EMG-002-04; EDS EMERGENCY_OFFLINE_EDS.md §7.4 | COVERED | None |
| EMG-002 | AC-EMG-002-05 | **Actor:** System | **Precondition:** Emergency es... | EMG-TC-005 | Unit | Story EMG-002 AC AC-EMG-002-05; EDS EMERGENCY_OFFLINE_EDS.md §7.5 | COVERED | None |
| EMG-003 | AC-EMG-003-01 | **Actor:** System | **Precondition:** Offline acti... | EMG-TC-002 | Integration | Story EMG-003 AC AC-EMG-003-01; EDS EMERGENCY_OFFLINE_EDS.md §7.1 | COVERED | None |
| EMG-003 | AC-EMG-003-02 | **Actor:** System | **Precondition:** Connection r... | EMG-TC-002 | Integration | Story EMG-003 AC AC-EMG-003-02; EDS EMERGENCY_OFFLINE_EDS.md §7.2 | COVERED | None |
| EMG-003 | AC-EMG-003-03 | **Actor:** Tour Guide | **Precondition:** Authoriz... | EMG-TC-003 | Integration | Story EMG-003 AC AC-EMG-003-03; EDS EMERGENCY_OFFLINE_EDS.md §7.3 | COVERED | None |
| EMG-003 | AC-EMG-003-04 | **Actor:** Teacher | **Precondition:** Authorized ... | EMG-TC-001 | Integration | Story EMG-003 AC AC-EMG-003-04; EDS EMERGENCY_OFFLINE_EDS.md §7.4 | COVERED | None |
| EMG-003 | AC-EMG-003-05 | **Actor:** System | **Precondition:** Emergency es... | EMG-TC-005 | Unit | Story EMG-003 AC AC-EMG-003-05; EDS EMERGENCY_OFFLINE_EDS.md §7.5 | COVERED | None |
| EMG-004 | AC-EMG-004-01 | **Actor:** System | **Precondition:** Offline acti... | EMG-TC-002 | Integration | Story EMG-004 AC AC-EMG-004-01; EDS EMERGENCY_OFFLINE_EDS.md §7.1 | COVERED | None |
| EMG-004 | AC-EMG-004-02 | **Actor:** System | **Precondition:** Connection r... | EMG-TC-002 | Integration | Story EMG-004 AC AC-EMG-004-02; EDS EMERGENCY_OFFLINE_EDS.md §7.2 | COVERED | None |
| EMG-004 | AC-EMG-004-03 | **Actor:** Tour Guide | **Precondition:** Authoriz... | EMG-TC-003 | Integration | Story EMG-004 AC AC-EMG-004-03; EDS EMERGENCY_OFFLINE_EDS.md §7.3 | COVERED | None |
| EMG-004 | AC-EMG-004-04 | **Actor:** Teacher | **Precondition:** Authorized ... | EMG-TC-001 | Integration | Story EMG-004 AC AC-EMG-004-04; EDS EMERGENCY_OFFLINE_EDS.md §7.4 | COVERED | None |
| EMG-004 | AC-EMG-004-05 | **Actor:** System | **Precondition:** Emergency es... | EMG-TC-005 | Unit | Story EMG-004 AC AC-EMG-004-05; EDS EMERGENCY_OFFLINE_EDS.md §7.5 | COVERED | None |
| EMG-005 | AC-EMG-005-01 | **Actor:** System | **Precondition:** Offline acti... | EMG-TC-002 | Integration | Story EMG-005 AC AC-EMG-005-01; EDS EMERGENCY_OFFLINE_EDS.md §7.1 | COVERED | None |
| EMG-005 | AC-EMG-005-02 | **Actor:** System | **Precondition:** Connection r... | EMG-TC-002 | Integration | Story EMG-005 AC AC-EMG-005-02; EDS EMERGENCY_OFFLINE_EDS.md §7.2 | COVERED | None |
| EMG-005 | AC-EMG-005-03 | **Actor:** Tour Guide | **Precondition:** Authoriz... | EMG-TC-003 | Integration | Story EMG-005 AC AC-EMG-005-03; EDS EMERGENCY_OFFLINE_EDS.md §7.3 | COVERED | None |
| EMG-005 | AC-EMG-005-04 | **Actor:** Teacher | **Precondition:** Authorized ... | EMG-TC-001 | Integration | Story EMG-005 AC AC-EMG-005-04; EDS EMERGENCY_OFFLINE_EDS.md §7.4 | COVERED | None |
| EMG-005 | AC-EMG-005-05 | **Actor:** System | **Precondition:** Emergency es... | EMG-TC-005 | Unit | Story EMG-005 AC AC-EMG-005-05; EDS EMERGENCY_OFFLINE_EDS.md §7.5 | COVERED | None |
| EMG-006 | AC-EMG-006-01 | **Actor:** System | **Precondition:** Offline acti... | EMG-TC-002 | Integration | Story EMG-006 AC AC-EMG-006-01; EDS EMERGENCY_OFFLINE_EDS.md §7.1 | COVERED | None |
| EMG-006 | AC-EMG-006-02 | **Actor:** System | **Precondition:** Connection r... | EMG-TC-002 | Integration | Story EMG-006 AC AC-EMG-006-02; EDS EMERGENCY_OFFLINE_EDS.md §7.2 | COVERED | None |
| EMG-006 | AC-EMG-006-03 | **Actor:** Tour Guide | **Precondition:** Authoriz... | EMG-TC-003 | Integration | Story EMG-006 AC AC-EMG-006-03; EDS EMERGENCY_OFFLINE_EDS.md §7.3 | COVERED | None |
| EMG-006 | AC-EMG-006-04 | **Actor:** Teacher | **Precondition:** Authorized ... | EMG-TC-001 | Integration | Story EMG-006 AC AC-EMG-006-04; EDS EMERGENCY_OFFLINE_EDS.md §7.4 | COVERED | None |
| EMG-006 | AC-EMG-006-05 | **Actor:** System | **Precondition:** Emergency es... | EMG-TC-005 | Unit | Story EMG-006 AC AC-EMG-006-05; EDS EMERGENCY_OFFLINE_EDS.md §7.5 | COVERED | None |
| EMG-007 | AC-EMG-007-01 | **Actor:** System | **Precondition:** Offline acti... | EMG-TC-002 | Integration | Story EMG-007 AC AC-EMG-007-01; EDS EMERGENCY_OFFLINE_EDS.md §7.1 | COVERED | None |
| EMG-007 | AC-EMG-007-02 | **Actor:** System | **Precondition:** Connection r... | EMG-TC-002 | Integration | Story EMG-007 AC AC-EMG-007-02; EDS EMERGENCY_OFFLINE_EDS.md §7.2 | COVERED | None |
| EMG-007 | AC-EMG-007-03 | **Actor:** Tour Guide | **Precondition:** Authoriz... | EMG-TC-003 | Integration | Story EMG-007 AC AC-EMG-007-03; EDS EMERGENCY_OFFLINE_EDS.md §7.3 | COVERED | None |
| EMG-007 | AC-EMG-007-04 | **Actor:** Teacher | **Precondition:** Authorized ... | EMG-TC-001 | Integration | Story EMG-007 AC AC-EMG-007-04; EDS EMERGENCY_OFFLINE_EDS.md §7.4 | COVERED | None |
| EMG-007 | AC-EMG-007-05 | **Actor:** System | **Precondition:** Emergency es... | EMG-TC-005 | Unit | Story EMG-007 AC AC-EMG-007-05; EDS EMERGENCY_OFFLINE_EDS.md §7.5 | COVERED | None |
| EMG-008 | AC-EMG-008-01 | **Actor:** System | **Precondition:** Offline acti... | EMG-TC-002 | Integration | Story EMG-008 AC AC-EMG-008-01; EDS EMERGENCY_OFFLINE_EDS.md §7.1 | COVERED | None |
| EMG-008 | AC-EMG-008-02 | **Actor:** System | **Precondition:** Connection r... | EMG-TC-002 | Integration | Story EMG-008 AC AC-EMG-008-02; EDS EMERGENCY_OFFLINE_EDS.md §7.2 | COVERED | None |
| EMG-008 | AC-EMG-008-03 | **Actor:** Tour Guide | **Precondition:** Authoriz... | EMG-TC-003 | Integration | Story EMG-008 AC AC-EMG-008-03; EDS EMERGENCY_OFFLINE_EDS.md §7.3 | COVERED | None |
| EMG-008 | AC-EMG-008-04 | **Actor:** Teacher | **Precondition:** Authorized ... | EMG-TC-001 | Integration | Story EMG-008 AC AC-EMG-008-04; EDS EMERGENCY_OFFLINE_EDS.md §7.4 | COVERED | None |
| EMG-008 | AC-EMG-008-05 | **Actor:** System | **Precondition:** Emergency es... | EMG-TC-005 | Unit | Story EMG-008 AC AC-EMG-008-05; EDS EMERGENCY_OFFLINE_EDS.md §7.5 | COVERED | None |
| EMG-009 | AC-EMG-009-01 | **Actor:** System | **Precondition:** Offline acti... | EMG-TC-002 | Integration | Story EMG-009 AC AC-EMG-009-01; EDS EMERGENCY_OFFLINE_EDS.md §7.1 | COVERED | None |
| EMG-009 | AC-EMG-009-02 | **Actor:** System | **Precondition:** Connection r... | EMG-TC-002 | Integration | Story EMG-009 AC AC-EMG-009-02; EDS EMERGENCY_OFFLINE_EDS.md §7.2 | COVERED | None |
| EMG-009 | AC-EMG-009-03 | **Actor:** Tour Guide | **Precondition:** Authoriz... | EMG-TC-003 | Integration | Story EMG-009 AC AC-EMG-009-03; EDS EMERGENCY_OFFLINE_EDS.md §7.3 | COVERED | None |
| EMG-009 | AC-EMG-009-04 | **Actor:** Teacher | **Precondition:** Authorized ... | EMG-TC-001 | Integration | Story EMG-009 AC AC-EMG-009-04; EDS EMERGENCY_OFFLINE_EDS.md §7.4 | COVERED | None |
| EMG-009 | AC-EMG-009-05 | **Actor:** System | **Precondition:** Emergency es... | EMG-TC-005 | Unit | Story EMG-009 AC AC-EMG-009-05; EDS EMERGENCY_OFFLINE_EDS.md §7.5 | COVERED | None |
| EMG-010 | AC-EMG-010-01 | **Actor:** System | **Precondition:** Offline acti... | EMG-TC-002 | Integration | Story EMG-010 AC AC-EMG-010-01; EDS EMERGENCY_OFFLINE_EDS.md §7.1 | COVERED | None |
| EMG-010 | AC-EMG-010-02 | **Actor:** System | **Precondition:** Connection r... | EMG-TC-002 | Integration | Story EMG-010 AC AC-EMG-010-02; EDS EMERGENCY_OFFLINE_EDS.md §7.2 | COVERED | None |
| EMG-010 | AC-EMG-010-03 | **Actor:** Tour Guide | **Precondition:** Authoriz... | EMG-TC-003 | Integration | Story EMG-010 AC AC-EMG-010-03; EDS EMERGENCY_OFFLINE_EDS.md §7.3 | COVERED | None |
| EMG-010 | AC-EMG-010-04 | **Actor:** Teacher | **Precondition:** Authorized ... | EMG-TC-001 | Integration | Story EMG-010 AC AC-EMG-010-04; EDS EMERGENCY_OFFLINE_EDS.md §7.4 | COVERED | None |
| EMG-010 | AC-EMG-010-05 | **Actor:** System | **Precondition:** Emergency es... | EMG-TC-005 | Unit | Story EMG-010 AC AC-EMG-010-05; EDS EMERGENCY_OFFLINE_EDS.md §7.5 | COVERED | None |


## 5. Protocol & Tracker
- **Red Gate Protocol:** Red Gate means tests fail as expected against stub/incomplete implementation. Red Gate does not authorize production implementation. Passing tests against a stub means Red Gate is invalid or feature already exists. No production logic may be implemented during Red Phase. No real PII may be used. Evidence must include command, failing test IDs, failure summary, and PII confirmation.
- **Red Gate Evidence Location:** `04-Implement/testing/emergency/red-gate/EMERGENCY_OFFLINE_RED_GATE_EVIDENCE.md`
- **Red-Green-Refactor Tracker:** Pending -> Red Phase -> Green Phase -> Refactored.

## 6. Execution Rules
- **Oracle Source:** The mapped EDS contract.
- **Test Data Classification:** SYNTHETIC DATA ONLY.
- **No real PII rule:** Strict enforcement. Real CCCDs/IDs are strictly prohibited in tests.

## 7. Entry/Exit Criteria & Rollback
- **Entry Criteria:** EDS approved. Red Gate stubbed.
- **Exit Criteria:** All tests passing. No Red Phase stubs remaining.

## 8. Readiness
- **Final Readiness Summary:** Implementation is not authorized by this Test Spec. This document is for planning and review only. Implementation remains blocked until Test Spec Review PASS and future Red Gate Evidence PASS for the selected module.
