# Media & Livestream Test Spec

**Document ID:** `VTK-TS-MED-001`
**Owner/Reviewer:** BMAD QA Architect
**Status:** COMPLETE

## 1. Metadata & Test Basis
- **Related Stories:** MED-001: Parent Views Media for Linked Child, MED-002: Teacher Uploads Media for Assigned Tour, MED-003: System Blocks Media Visibility Without Consent, MED-004: Guide Creates Livestream Metadata, MED-005: Unauthorized Access to Media Returns 403, MED-006: Media Actions Emit Audit Logs
- **Related EDS Sections:** `MEDIA_LIVESTREAM_EDS`
- **Test Basis:** Verify functional bounds, RBAC guards, privacy limits, and error cases.

## 2. Test Conditions
- Must enforce strict role-based access control.
- Must limit data visibility to authorized scope and consent boundaries.
- Database must roll back properly on failed mutations.
## 3. Test Case Specification & Acceptance Criteria Mapping

| Story ID | AC ID | AC Text | Test Case ID | Test Type | Oracle Source | Coverage Status | Notes |
|---|---|---|---|---|---|---|---|
| MED-001 | 1 | Parent can only access media tagged for their linked child or general tour. | MED-TC-001 | integration | `MEDIA_LIVESTREAM_EDS` | COVERED | Valid |
| MED-001 | 2 | Media must have valid consent flags. | MED-TC-002 | integration | `MEDIA_LIVESTREAM_EDS` | COVERED | Valid |
| MED-001 | 3 | Media without consent is hidden. | MED-TC-003 | integration | `MEDIA_LIVESTREAM_EDS` | COVERED | Valid |
| MED-002 | 1 | Guide can upload media only to currently assigned active tour. | MED-TC-004 | integration | `MEDIA_LIVESTREAM_EDS` | COVERED | Valid |
| MED-002 | 2 | System stores uploader, tour context, and timestamp. | MED-TC-005 | integration | `MEDIA_LIVESTREAM_EDS` | COVERED | Valid |
| MED-002 | 3 | Media defaults to hidden until processed. | MED-TC-006 | integration | `MEDIA_LIVESTREAM_EDS` | COVERED | Valid |
| MED-003 | 1 | Media uploaded without valid consent remains hidden. | MED-TC-007 | integration | `MEDIA_LIVESTREAM_EDS` | COVERED | Valid |
| MED-003 | 2 | Consent check must evaluate current consent status. | MED-TC-008 | integration | `MEDIA_LIVESTREAM_EDS` | COVERED | Valid |
| MED-004 | 1 | Guide can create livestream metadata only for approved tour. | MED-TC-009 | integration | `MEDIA_LIVESTREAM_EDS` | COVERED | Valid |
| MED-004 | 2 | Livestream requires explicit livestream consent. | MED-TC-010 | integration | `MEDIA_LIVESTREAM_EDS` | COVERED | Valid |
| MED-005 | 1 | Any access to media without correct role/scope returns 403 Forbidden. | MED-TC-011 | integration | `MEDIA_LIVESTREAM_EDS` | COVERED | Valid |
| MED-006 | 1 | Upload, view, and delete actions emit audit logs. | MED-TC-012 | integration | `MEDIA_LIVESTREAM_EDS` | COVERED | Valid |
| MED-006 | 2 | Logs contain actor ID, action, and timestamp, but no PII payload. | MED-TC-013 | integration | `MEDIA_LIVESTREAM_EDS` | COVERED | Valid |

## 4. Required Functional Test Coverage
- [x] parent upload media only within linked child/tour scope where allowed by EDS
- [x] Teacher/Tour Guide upload media only for assigned tour/checkpoint
- [x] media metadata includes uploader, tour, checkpoint/activity, timestamp, visibility, consent scope
- [x] media visibility respects parent-child linking
- [x] media visibility respects school/tour scope
- [x] media/livestream consent is required
- [x] media without consent is hidden or blocked according to EDS
- [x] livestream session metadata creation
- [x] livestream role/scope access
- [x] unauthorized access returns 401/403 as appropriate
- [x] media/livestream access and upload audit events
- [x] sensitive child data is minimized in metadata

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
- **Red Gate Evidence Path:** `04-Implement/testing/media/red-gate/MEDIA_LIVESTREAM_RED_GATE_EVIDENCE.md`

## 7. Readiness & Warnings
`Implementation is not authorized by this Test Spec. This document is for planning and review only. Implementation remains blocked until Test Spec Review PASS and future Red Gate Evidence PASS for the selected module.`
