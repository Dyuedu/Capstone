# Post-Tour Data Lifecycle Test Spec

**Document ID:** `VTK-TS-ARC-001`
**Owner/Reviewer:** BMAD QA Architect
**Status:** COMPLETE

## 1. Metadata & Test Basis
- **Related Stories:** ARC-001: Tour Manager Closes Tour, ARC-002: System Generates Post-Tour Summary, ARC-003: Parent Views Post-Tour Summary, ARC-004: School Rep Views School-Level Summary, ARC-005: System Applies Sensitive Data Retention Policy, ARC-006: Unauthorized Post-Tour Data Access Returns 403, ARC-007: Archive and Purge Actions Are Audited
- **Related EDS Sections:** `POST_TOUR_DATA_LIFECYCLE_EDS`
- **Test Basis:** Verify functional bounds, RBAC guards, privacy limits, and error cases.

## 2. Test Conditions
- Must enforce strict role-based access control.
- Must limit data visibility to authorized scope and consent boundaries.
- Database must roll back properly on failed mutations.
## 3. Test Case Specification & Acceptance Criteria Mapping

| Story ID | AC ID | AC Text | Test Case ID | Test Type | Oracle Source | Coverage Status | Notes |
|---|---|---|---|---|---|---|---|
| ARC-001 | 1 | Tour Manager can transition a COMPLETED tour to CLOSED/ARCHIVED. | PTDL-TC-001 | integration | `POST_TOUR_DATA_LIFECYCLE_EDS` | COVERED | Valid |
| ARC-001 | 2 | Closing triggers summary generation and retention timers. | PTDL-TC-002 | integration | `POST_TOUR_DATA_LIFECYCLE_EDS` | COVERED | Valid |
| ARC-002 | 1 | System aggregates attendance, incidents, and media into a summary report. | PTDL-TC-003 | integration | `POST_TOUR_DATA_LIFECYCLE_EDS` | COVERED | Valid |
| ARC-003 | 1 | Parent can view summary strictly filtered for their linked child. | PTDL-TC-004 | integration | `POST_TOUR_DATA_LIFECYCLE_EDS` | COVERED | Valid |
| ARC-004 | 1 | School Rep can view aggregated summary for their school's tour. | PTDL-TC-005 | integration | `POST_TOUR_DATA_LIFECYCLE_EDS` | COVERED | Valid |
| ARC-005 | 1 | Face data, consent, GPS/LBS, media, and incidents are purged/anonymized after the defined retention period. | PTDL-TC-006 | integration | `POST_TOUR_DATA_LIFECYCLE_EDS` | COVERED | Valid |
| ARC-005 | 2 | Retention policy is applied automatically by a scheduled job. | PTDL-TC-007 | integration | `POST_TOUR_DATA_LIFECYCLE_EDS` | COVERED | Valid |
| ARC-006 | 1 | Any access to post-tour data or exports without correct role/scope returns 403 Forbidden. | PTDL-TC-008 | integration | `POST_TOUR_DATA_LIFECYCLE_EDS` | COVERED | Valid |
| ARC-007 | 1 | Archiving a tour and purging data emit audit logs. | PTDL-TC-009 | integration | `POST_TOUR_DATA_LIFECYCLE_EDS` | COVERED | Valid |

## 4. Required Functional Test Coverage
- [x] Tour Manager closes tour
- [x] system generates post-tour summary
- [x] parent views linked-child post-tour summary only
- [x] School Representative views school-level summary only
- [x] media/report archive follows retention/lifecycle policy
- [x] sensitive data lifecycle handling for face data, consent, GPS/LBS, media, incident, audit records where supported
- [x] export/report access control
- [x] archive/delete/anonymize audit
- [x] unauthorized access returns 401/403

## 5. Security & Privacy Tests
- [x] 401 unauthenticated cases
- [x] 403 unauthorized role cases
- [x] scope violation cases
- [x] consent violation cases where applicable
- [x] masking/minimization checks
- [x] no real PII test data
- [x] no raw sensitive data in responses/logs

## 6. Execution Rules & Red Gate Protocol
- **Oracle Source:** Mapped EDS contract
- **Test Data Classification:** SYNTHETIC DATA ONLY. No real PII rule enforced.
- **Red Gate Protocol:**
  - Red Gate means tests fail as expected against stub/incomplete implementation
  - Red Gate does not authorize production implementation
  - Passing tests against a stub means Red Gate is invalid or feature already exists
  - No production logic may be implemented during Red Phase
  - No real PII may be used
- **Red Gate Evidence Path:** `04-Implement/testing/post-tour/red-gate/POST_TOUR_DATA_LIFECYCLE_RED_GATE_EVIDENCE.md`

## 7. Readiness & Warnings
`Implementation is not authorized by this Test Spec. This document is for planning and review only. Implementation remains blocked until Test Spec Review PASS and future Red Gate Evidence PASS for the selected module.`
