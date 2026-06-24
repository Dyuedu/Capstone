# Notification Test Spec

**Document ID:** `VTK-TS-NOT-001`
**Owner/Reviewer:** BMAD QA Architect
**Status:** COMPLETE

## 1. Metadata & Test Basis
- **Related Stories:** NOT-001: System Sends Booking Notification, NOT-002: System Sends Operation Assignment Notification, NOT-003: System Sends Consent Notification, NOT-004: System Sends Emergency Notification With Fallback, NOT-005: System Sends Tracking Alert Notification, NOT-006: System Retries Failed Notification Delivery, NOT-007: Notification Minimizes Sensitive Data, NOT-008: Notification Actions Are Audited
- **Related EDS Sections:** `NOTIFICATION_EDS`
- **Test Basis:** Verify functional bounds, RBAC guards, privacy limits, and error cases.

## 2. Test Conditions
- Must enforce strict role-based access control.
- Must limit data visibility to authorized scope and consent boundaries.
- Database must roll back properly on failed mutations.
## 3. Test Case Specification & Acceptance Criteria Mapping

| Story ID | AC ID | AC Text | Test Case ID | Test Type | Oracle Source | Coverage Status | Notes |
|---|---|---|---|---|---|---|---|
| NOT-001 | 1 | System sends notification on booking confirmation/status change. | NOTIF-TC-001 | integration | `NOTIFICATION_EDS` | COVERED | Valid |
| NOT-001 | 2 | Delivery strictly based on role scope (School Admin). | NOTIF-TC-002 | integration | `NOTIFICATION_EDS` | COVERED | Valid |
| NOT-002 | 1 | Guide receives notification when assigned to a tour. | NOTIF-TC-003 | integration | `NOTIFICATION_EDS` | COVERED | Valid |
| NOT-003 | 1 | System alerts parents regarding missing consent before tour start. | NOTIF-TC-004 | integration | `NOTIFICATION_EDS` | COVERED | Valid |
| NOT-004 | 1 | Emergency incidents trigger immediate high-priority push. | NOTIF-TC-005 | integration | `NOTIFICATION_EDS` | COVERED | Valid |
| NOT-004 | 2 | Fallback policy applied if push fails (e.g. SMS/Email if defined, else BLOCKED BY CONTRACT CLARIFICATION). | NOTIF-TC-006 | integration | `NOTIFICATION_EDS` | BLOCKED BY EDS CONTRACT GAP | Pending EDS update |
| NOT-005 | 1 | Generates alert for low battery/stale/offline/timeout conditions from trackers. | NOTIF-TC-007 | integration | `NOTIFICATION_EDS` | COVERED | Valid |
| NOT-006 | 1 | System records delivery status. | NOTIF-TC-008 | integration | `NOTIFICATION_EDS` | COVERED | Valid |
| NOT-006 | 2 | Failed notification is retried according to policy or marked failed. | NOTIF-TC-009 | integration | `NOTIFICATION_EDS` | COVERED | Valid |
| NOT-007 | 1 | Notification content must not include full names or ID numbers in plain push payload. | NOTIF-TC-010 | integration | `NOTIFICATION_EDS` | COVERED | Valid |
| NOT-008 | 1 | All critical notifications sent are audited. | NOTIF-TC-011 | integration | `NOTIFICATION_EDS` | COVERED | Valid |

## 4. Required Functional Test Coverage
- [x] booking/status notification where supported
- [x] operation assignment notification
- [x] consent-related notification
- [x] emergency priority notification
- [x] fallback notification only where defined by EDS
- [x] tracking alert notification where supported
- [x] delivery status recording
- [x] retry/failure handling
- [x] recipient scope enforcement
- [x] sensitive content minimization
- [x] audit logging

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
- **Red Gate Evidence Path:** `04-Implement/testing/notification/red-gate/NOTIFICATION_RED_GATE_EVIDENCE.md`

## 7. Readiness & Warnings
`Implementation is not authorized by this Test Spec. This document is for planning and review only. Implementation remains blocked until Test Spec Review PASS and future Red Gate Evidence PASS for the selected module.`
