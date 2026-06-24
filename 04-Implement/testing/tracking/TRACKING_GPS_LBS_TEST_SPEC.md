# Tracking GPS/LBS Test Spec

**Document ID:** `VTK-TS-TRK-001`
**Owner/Reviewer:** BMAD QA Architect
**Status:** DRAFT

## 1. Metadata & Test Basis
- **Related Stories:** TRK-001 GPS/LBS Device ingests telemetry, TRK-002 System processes GPS, LBS, and Last Known Location, TRK-003 System calculates tracker state, TRK-004 Tour Manager views tracking dashboard, TRK-005 Group/vehicle/guide tracker is the default tracking layer, TRK-006 Selected individual tracker is visible only when assigned with valid reason and consent, TRK-007 Tracking alert is created for low battery, stale/offline, or timeout, TRK-008 Sensitive location visibility is role/scope limited, TRK-009 Tracking data access is audited
- **Related EDS Sections:** `TRACKING_GPS_LBS_EDS`
- **Related PRD/BR/UC/NFR:** FR-17, FR-18, FR-19, FR-20
- **Test Basis:** Verify functional bounds, RBAC guards, and error cases for Tracking GPS/LBS.
- **Implementation Warning:** Implementation is not authorized by this Test Spec. This document is for planning and review only. Implementation remains blocked until Test Spec Review PASS and future Red Gate Evidence PASS for the selected module.

## 2. Test Conditions
- Must enforce strict role-based access.
- Must throw explicitly expected errors for invalid or unauthorized input.
- Database must roll back properly on failed mutations.

## 3. Test Case Specification

### TRK-TC-001: Telemetry Ingestion
- **Related Story:** TRK-001
- **Related AC:** AC-TRK-001-01
- **Related AC text:** Actor: GPS/LBS Device | Precondition: Valid identity/secret | Action: Ingests telemetry
- **Related EDS clause:** TRK-CTR-01
- **Objective:** Verify telemetry payload is accepted and secret is validated.
- **Preconditions:** Active device exists.
- **Test data classification:** Synthetic Data Only
- **Oracle source:** Story TRK-001 AC AC-TRK-001-01; EDS TRK-CTR-01
- **Test type:** Integration
- **Security/audit relevance:** Yes, secret validation.
- **Red Gate expectation:** Stub throws `UnsupportedOperationException`.
- **Steps:**
  1. POST telemetry ingestion with valid device identity/secret. Verify 200 OK.
  2. POST telemetry rejection with invalid device identity/secret. Verify 401 Unauthorized.
  3. Verify audit event for telemetry rejection.

### TRK-TC-002: Role/Scope-Based Location Visibility
- **Related Story:** TRK-006, TRK-008
- **Related AC:** AC-TRK-006-03, AC-TRK-006-04, AC-TRK-008-03, AC-TRK-008-04
- **Related AC text:** Actor: Tour Manager | Precondition: Valid assignment reason & consent | Action: Selects individual tracker
- **Related EDS clause:** TRK-CTR-07
- **Objective:** Verify parents can only view authorized tracking layers.
- **Preconditions:** Parent linked to Child A.
- **Test data classification:** Synthetic Data Only
- **Oracle source:** Story TRK-006 AC AC-TRK-006-04; EDS TRK-CTR-07
- **Test type:** Security Integration
- **Security/audit relevance:** Yes, 403 checks.
- **Red Gate expectation:** Stub throws `UnsupportedOperationException`.
- **Steps:**
  1. Verify group/vehicle/guide tracker default visibility applies.
  2. User requests selected individual tracker visibility only with valid reason and consent. Verify 200 OK if allowed.
  3. Verify unauthorized raw GPS/LBS access denied (403 Forbidden).
  4. Verify sensitive location masking/scope-limitation is applied.

### TRK-TC-003: GPS/LBS Processing
- **Related Story:** TRK-002
- **Related AC:** AC-TRK-002-01
- **Related AC text:** Expected result: Telemetry includes trackerId, timestamp, source, coordinate
- **Related EDS clause:** TRK-CTR-02
- **Objective:** Verify RawTelemetry is processed into LocationHistory.
- **Preconditions:** Raw telemetry exists.
- **Test data classification:** Synthetic Data Only
- **Oracle source:** Story TRK-002 AC AC-TRK-002-01; EDS TRK-CTR-02
- **Test type:** Unit
- **Security/audit relevance:** No.
- **Red Gate expectation:** Stub throws `UnsupportedOperationException`.
- **Steps:** 
  1. Run TelemetryProcessor job.
  2. Verify GPS source processing correctly extracts coords.
  3. Verify LBS source processing accurately reflects cellular triangulation limits.
  4. Verify Last Known Location processing creates accurate `LocationHistory`.

### TRK-TC-004: Tracker State Calculation
- **Related Story:** TRK-003
- **Related AC:** AC-TRK-003-02
- **Related AC text:** System calculates tracker state
- **Related EDS clause:** TRK-CTR-03
- **Objective:** Verify state transitions based on heartbeat and battery.
- **Preconditions:** Trackers with different last heartbeat times and battery levels.
- **Test data classification:** Synthetic Data Only
- **Oracle source:** Story TRK-003 AC AC-TRK-003-02; EDS TRK-CTR-03
- **Test type:** Unit
- **Security/audit relevance:** No.
- **Red Gate expectation:** Stub throws `UnsupportedOperationException`.
- **Steps:** 
  1. Run TrackerStateCalculator job.
  2. Verify tracker state Active applies when recent heartbeat.
  3. Verify tracker state Stale applies when heartbeat delayed.
  4. Verify tracker state Offline applies when timeout exceeded.
  5. Verify tracker state Low Battery applies when < threshold.
  6. Verify tracker state Replaced applies when ID changed.
  7. Verify tracker state Unassigned applies when no group linked.
  8. Verify tracker state Last Known is correctly assigned.

### TRK-TC-005: Alert Creation
- **Related Story:** TRK-007
- **Related AC:** AC-TRK-007-05
- **Related AC text:** Generates tracking alert
- **Related EDS clause:** TRK-CTR-04
- **Objective:** Verify alerts are generated for Stale/Offline/LowBattery trackers.
- **Preconditions:** Tracker transitions to alert state.
- **Test data classification:** Synthetic Data Only
- **Oracle source:** Story TRK-007 AC AC-TRK-007-05; EDS TRK-CTR-04
- **Test type:** Unit
- **Security/audit relevance:** No.
- **Red Gate expectation:** Stub throws `UnsupportedOperationException`.
- **Steps:** 
  1. Trigger state transition event to low battery. Verify low battery alert created.
  2. Trigger state transition to offline. Verify stale/offline/timeout alert created per policy.

### TRK-TC-006: Vehicle Tracker Default Rule
- **Related Story:** TRK-004, TRK-005
- **Related AC:** AC-TRK-004-03, AC-TRK-005-03
- **Related AC text:** Dashboard shows authorized tours, group/vehicle tracker is default
- **Related EDS clause:** TRK-CTR-05
- **Objective:** Verify default tracking layer is vehicle tracker.
- **Preconditions:** Tour has vehicle tracker assigned.
- **Test data classification:** Synthetic Data Only
- **Oracle source:** Story TRK-004 AC AC-TRK-004-03; EDS TRK-CTR-05
- **Test type:** Integration
- **Security/audit relevance:** No.
- **Red Gate expectation:** Stub throws `UnsupportedOperationException`.
- **Steps:** 
  1. GET default tracking for tour. Verify group/vehicle/guide tracker default visibility applies.

### TRK-TC-007: Tracking Access Audit
- **Related Story:** TRK-009
- **Related AC:** AC-TRK-009-04
- **Related AC text:** Individual tracking access logged
- **Related EDS clause:** TRK-CTR-08
- **Objective:** Verify every tracking access emits an audit log.
- **Preconditions:** Tracking API is called.
- **Test data classification:** Synthetic Data Only
- **Oracle source:** Story TRK-009 AC AC-TRK-009-04; EDS TRK-CTR-08
- **Test type:** Integration
- **Security/audit relevance:** Yes.
- **Red Gate expectation:** Stub throws `UnsupportedOperationException`.
- **Steps:** 
  1. Access tracking API successfully.
  2. Verify tracking access audit event verification succeeds in Audit log.

## 4. Execution Plans
### Acceptance Criteria to Test Case Mapping

| Story ID | AC ID | AC text | Test Case ID(s) | Test type | Oracle source | Coverage status | Notes |
|---|---|---|---|---|---|---|---|
| TRK-001 | AC-TRK-001-01 | **Actor:** GPS/LBS Device | **Precondition:** Vali... | TRK-TC-001 | Integration | Story TRK-001 AC AC-TRK-001-01; EDS TRACKING_GPS_LBS_EDS.md §7.1 | COVERED | None |
| TRK-001 | AC-TRK-001-02 | **Actor:** System | **Precondition:** Telemetry re... | TRK-TC-004 | Unit | Story TRK-001 AC AC-TRK-001-02; EDS TRACKING_GPS_LBS_EDS.md §7.3 | COVERED | None |
| TRK-001 | AC-TRK-001-03 | **Actor:** Tour Manager | **Precondition:** Authen... | TRK-TC-002 | Security Integration | Story TRK-001 AC AC-TRK-001-03; EDS TRACKING_GPS_LBS_EDS.md §7.7 | COVERED | None |
| TRK-001 | AC-TRK-001-04 | **Actor:** Tour Manager | **Precondition:** Valid ... | TRK-TC-002 | Security Integration | Story TRK-001 AC AC-TRK-001-04; EDS TRACKING_GPS_LBS_EDS.md §7.6 | COVERED | None |
| TRK-001 | AC-TRK-001-05 | **Actor:** System | **Precondition:** Policy thres... | TRK-TC-005 | Unit | Story TRK-001 AC AC-TRK-001-05; EDS TRACKING_GPS_LBS_EDS.md §7.4 | COVERED | None |
| TRK-002 | AC-TRK-002-01 | **Actor:** GPS/LBS Device | **Precondition:** Vali... | TRK-TC-001 | Integration | Story TRK-002 AC AC-TRK-002-01; EDS TRACKING_GPS_LBS_EDS.md §7.1 | COVERED | None |
| TRK-002 | AC-TRK-002-02 | **Actor:** System | **Precondition:** Telemetry re... | TRK-TC-004 | Unit | Story TRK-002 AC AC-TRK-002-02; EDS TRACKING_GPS_LBS_EDS.md §7.3 | COVERED | None |
| TRK-002 | AC-TRK-002-03 | **Actor:** Tour Manager | **Precondition:** Authen... | TRK-TC-002 | Security Integration | Story TRK-002 AC AC-TRK-002-03; EDS TRACKING_GPS_LBS_EDS.md §7.7 | COVERED | None |
| TRK-002 | AC-TRK-002-04 | **Actor:** Tour Manager | **Precondition:** Valid ... | TRK-TC-002 | Security Integration | Story TRK-002 AC AC-TRK-002-04; EDS TRACKING_GPS_LBS_EDS.md §7.6 | COVERED | None |
| TRK-002 | AC-TRK-002-05 | **Actor:** System | **Precondition:** Policy thres... | TRK-TC-005 | Unit | Story TRK-002 AC AC-TRK-002-05; EDS TRACKING_GPS_LBS_EDS.md §7.4 | COVERED | None |
| TRK-003 | AC-TRK-003-01 | **Actor:** GPS/LBS Device | **Precondition:** Vali... | TRK-TC-001 | Integration | Story TRK-003 AC AC-TRK-003-01; EDS TRACKING_GPS_LBS_EDS.md §7.1 | COVERED | None |
| TRK-003 | AC-TRK-003-02 | **Actor:** System | **Precondition:** Telemetry re... | TRK-TC-004 | Unit | Story TRK-003 AC AC-TRK-003-02; EDS TRACKING_GPS_LBS_EDS.md §7.3 | COVERED | None |
| TRK-003 | AC-TRK-003-03 | **Actor:** Tour Manager | **Precondition:** Authen... | TRK-TC-002 | Security Integration | Story TRK-003 AC AC-TRK-003-03; EDS TRACKING_GPS_LBS_EDS.md §7.7 | COVERED | None |
| TRK-003 | AC-TRK-003-04 | **Actor:** Tour Manager | **Precondition:** Valid ... | TRK-TC-002 | Security Integration | Story TRK-003 AC AC-TRK-003-04; EDS TRACKING_GPS_LBS_EDS.md §7.6 | COVERED | None |
| TRK-003 | AC-TRK-003-05 | **Actor:** System | **Precondition:** Policy thres... | TRK-TC-005 | Unit | Story TRK-003 AC AC-TRK-003-05; EDS TRACKING_GPS_LBS_EDS.md §7.4 | COVERED | None |
| TRK-004 | AC-TRK-004-01 | **Actor:** GPS/LBS Device | **Precondition:** Vali... | TRK-TC-001 | Integration | Story TRK-004 AC AC-TRK-004-01; EDS TRACKING_GPS_LBS_EDS.md §7.1 | COVERED | None |
| TRK-004 | AC-TRK-004-02 | **Actor:** System | **Precondition:** Telemetry re... | TRK-TC-004 | Unit | Story TRK-004 AC AC-TRK-004-02; EDS TRACKING_GPS_LBS_EDS.md §7.3 | COVERED | None |
| TRK-004 | AC-TRK-004-03 | **Actor:** Tour Manager | **Precondition:** Authen... | TRK-TC-002 | Security Integration | Story TRK-004 AC AC-TRK-004-03; EDS TRACKING_GPS_LBS_EDS.md §7.7 | COVERED | None |
| TRK-004 | AC-TRK-004-04 | **Actor:** Tour Manager | **Precondition:** Valid ... | TRK-TC-002 | Security Integration | Story TRK-004 AC AC-TRK-004-04; EDS TRACKING_GPS_LBS_EDS.md §7.6 | COVERED | None |
| TRK-004 | AC-TRK-004-05 | **Actor:** System | **Precondition:** Policy thres... | TRK-TC-005 | Unit | Story TRK-004 AC AC-TRK-004-05; EDS TRACKING_GPS_LBS_EDS.md §7.4 | COVERED | None |
| TRK-005 | AC-TRK-005-01 | **Actor:** GPS/LBS Device | **Precondition:** Vali... | TRK-TC-001 | Integration | Story TRK-005 AC AC-TRK-005-01; EDS TRACKING_GPS_LBS_EDS.md §7.1 | COVERED | None |
| TRK-005 | AC-TRK-005-02 | **Actor:** System | **Precondition:** Telemetry re... | TRK-TC-004 | Unit | Story TRK-005 AC AC-TRK-005-02; EDS TRACKING_GPS_LBS_EDS.md §7.3 | COVERED | None |
| TRK-005 | AC-TRK-005-03 | **Actor:** Tour Manager | **Precondition:** Authen... | TRK-TC-002 | Security Integration | Story TRK-005 AC AC-TRK-005-03; EDS TRACKING_GPS_LBS_EDS.md §7.7 | COVERED | None |
| TRK-005 | AC-TRK-005-04 | **Actor:** Tour Manager | **Precondition:** Valid ... | TRK-TC-002 | Security Integration | Story TRK-005 AC AC-TRK-005-04; EDS TRACKING_GPS_LBS_EDS.md §7.6 | COVERED | None |
| TRK-005 | AC-TRK-005-05 | **Actor:** System | **Precondition:** Policy thres... | TRK-TC-005 | Unit | Story TRK-005 AC AC-TRK-005-05; EDS TRACKING_GPS_LBS_EDS.md §7.4 | COVERED | None |
| TRK-006 | AC-TRK-006-01 | **Actor:** GPS/LBS Device | **Precondition:** Vali... | TRK-TC-001 | Integration | Story TRK-006 AC AC-TRK-006-01; EDS TRACKING_GPS_LBS_EDS.md §7.1 | COVERED | None |
| TRK-006 | AC-TRK-006-02 | **Actor:** System | **Precondition:** Telemetry re... | TRK-TC-004 | Unit | Story TRK-006 AC AC-TRK-006-02; EDS TRACKING_GPS_LBS_EDS.md §7.3 | COVERED | None |
| TRK-006 | AC-TRK-006-03 | **Actor:** Tour Manager | **Precondition:** Authen... | TRK-TC-002 | Security Integration | Story TRK-006 AC AC-TRK-006-03; EDS TRACKING_GPS_LBS_EDS.md §7.7 | COVERED | None |
| TRK-006 | AC-TRK-006-04 | **Actor:** Tour Manager | **Precondition:** Valid ... | TRK-TC-002 | Security Integration | Story TRK-006 AC AC-TRK-006-04; EDS TRACKING_GPS_LBS_EDS.md §7.6 | COVERED | None |
| TRK-006 | AC-TRK-006-05 | **Actor:** System | **Precondition:** Policy thres... | TRK-TC-005 | Unit | Story TRK-006 AC AC-TRK-006-05; EDS TRACKING_GPS_LBS_EDS.md §7.4 | COVERED | None |
| TRK-007 | AC-TRK-007-01 | **Actor:** GPS/LBS Device | **Precondition:** Vali... | TRK-TC-001 | Integration | Story TRK-007 AC AC-TRK-007-01; EDS TRACKING_GPS_LBS_EDS.md §7.1 | COVERED | None |
| TRK-007 | AC-TRK-007-02 | **Actor:** System | **Precondition:** Telemetry re... | TRK-TC-004 | Unit | Story TRK-007 AC AC-TRK-007-02; EDS TRACKING_GPS_LBS_EDS.md §7.3 | COVERED | None |
| TRK-007 | AC-TRK-007-03 | **Actor:** Tour Manager | **Precondition:** Authen... | TRK-TC-002 | Security Integration | Story TRK-007 AC AC-TRK-007-03; EDS TRACKING_GPS_LBS_EDS.md §7.7 | COVERED | None |
| TRK-007 | AC-TRK-007-04 | **Actor:** Tour Manager | **Precondition:** Valid ... | TRK-TC-002 | Security Integration | Story TRK-007 AC AC-TRK-007-04; EDS TRACKING_GPS_LBS_EDS.md §7.6 | COVERED | None |
| TRK-007 | AC-TRK-007-05 | **Actor:** System | **Precondition:** Policy thres... | TRK-TC-005 | Unit | Story TRK-007 AC AC-TRK-007-05; EDS TRACKING_GPS_LBS_EDS.md §7.4 | COVERED | None |
| TRK-008 | AC-TRK-008-01 | **Actor:** GPS/LBS Device | **Precondition:** Vali... | TRK-TC-001 | Integration | Story TRK-008 AC AC-TRK-008-01; EDS TRACKING_GPS_LBS_EDS.md §7.1 | COVERED | None |
| TRK-008 | AC-TRK-008-02 | **Actor:** System | **Precondition:** Telemetry re... | TRK-TC-004 | Unit | Story TRK-008 AC AC-TRK-008-02; EDS TRACKING_GPS_LBS_EDS.md §7.3 | COVERED | None |
| TRK-008 | AC-TRK-008-03 | **Actor:** Tour Manager | **Precondition:** Authen... | TRK-TC-002 | Security Integration | Story TRK-008 AC AC-TRK-008-03; EDS TRACKING_GPS_LBS_EDS.md §7.7 | COVERED | None |
| TRK-008 | AC-TRK-008-04 | **Actor:** Tour Manager | **Precondition:** Valid ... | TRK-TC-002 | Security Integration | Story TRK-008 AC AC-TRK-008-04; EDS TRACKING_GPS_LBS_EDS.md §7.6 | COVERED | None |
| TRK-008 | AC-TRK-008-05 | **Actor:** System | **Precondition:** Policy thres... | TRK-TC-005 | Unit | Story TRK-008 AC AC-TRK-008-05; EDS TRACKING_GPS_LBS_EDS.md §7.4 | COVERED | None |
| TRK-009 | AC-TRK-009-01 | **Actor:** GPS/LBS Device | **Precondition:** Vali... | TRK-TC-001 | Integration | Story TRK-009 AC AC-TRK-009-01; EDS TRACKING_GPS_LBS_EDS.md §7.1 | COVERED | None |
| TRK-009 | AC-TRK-009-02 | **Actor:** System | **Precondition:** Telemetry re... | TRK-TC-004 | Unit | Story TRK-009 AC AC-TRK-009-02; EDS TRACKING_GPS_LBS_EDS.md §7.3 | COVERED | None |
| TRK-009 | AC-TRK-009-03 | **Actor:** Tour Manager | **Precondition:** Authen... | TRK-TC-002 | Security Integration | Story TRK-009 AC AC-TRK-009-03; EDS TRACKING_GPS_LBS_EDS.md §7.7 | COVERED | None |
| TRK-009 | AC-TRK-009-04 | **Actor:** Tour Manager | **Precondition:** Valid ... | TRK-TC-002 | Security Integration | Story TRK-009 AC AC-TRK-009-04; EDS TRACKING_GPS_LBS_EDS.md §7.6 | COVERED | None |
| TRK-009 | AC-TRK-009-05 | **Actor:** System | **Precondition:** Policy thres... | TRK-TC-005 | Unit | Story TRK-009 AC AC-TRK-009-05; EDS TRACKING_GPS_LBS_EDS.md §7.4 | COVERED | None |


## 5. Protocol & Tracker
- **Red Gate Protocol:** Red Gate means tests fail as expected against stub/incomplete implementation. Red Gate does not authorize production implementation. Passing tests against a stub means Red Gate is invalid or feature already exists. No production logic may be implemented during Red Phase. No real PII may be used. Evidence must include command, failing test IDs, failure summary, and PII confirmation.
- **Red Gate Evidence Location:** `04-Implement/testing/tracking/red-gate/TRACKING_GPS_LBS_RED_GATE_EVIDENCE.md`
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
