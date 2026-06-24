# VentourKids Documentation Completion Plan

**Document Date:** 2026-06-25
**Scope:** Assess documentation completeness against PRD, EDS Roadmap, and Test Spec requirements prior to continuing development.

## 1. Documentation Overview

### 1.1 Documents Already Completed (READY)
- **Foundation Roadmaps & Epics:** `VENTOURKIDS_EDS_ROADMAP.md`, `VENTOURKIDS_MVP_EPICS.md`
- **Reviews & Matrices:** `EDS_READINESS_REVIEW.md`, `STORY_READINESS_MATRIX.md`, `STORY_READINESS_REVIEW.md`, `AUTH_EDS_CONTRACT_PATCH_SUMMARY.md`, `EDS_WAVE1_FIX_SUMMARY.md`
- **Wave 1 EDS:**
  - `AUTHENTICATION_RBAC_EDS.md`
  - `AUDIT_COMPLIANCE_EDS.md`
  - `BOOKING_CONTRACT_EDS.md`
  - `ROSTER_DOCUMENTATION_EDS.md`
- **Wave 1 Test Spec:**
  - `AUTHENTICATION_RBAC_TEST_SPEC.md` (and Review & Evidence logs)
- **Wave 1 Stories:** AUTH-001, AUTH-002, AUTH-003, AUD-001, BKG-001, BKG-002, BKG-003, ROS-001, ROS-002, ROS-004.

### 1.2 Documents Partially Completed (NEEDS_UPDATE)
- None currently. Wave 1 EDS files are fully approved.

### 1.3 Documents Missing (MISSING)
- **Wave 2+ EDS Files:** (See section 4)
- **Wave 1 & 2+ Test Specs:** (See section 5)
- **Wave 2+ Epics and Stories:** Pending EDS creation.

---

## 2. EDS and Test Spec Requirements

### 2.1 EDS Files Still Required (MISSING)
- `04-Implement/parent-linking/PARENT_LINKING_EDS.md`
- `04-Implement/consent/CONSENT_EDS.md`
- `04-Implement/planning/OPERATION_PLANNING_EDS.md`
- `04-Implement/attendance/FACE_ATTENDANCE_EDS.md`
- `04-Implement/field-operation/FIELD_OPERATION_OFFLINE_SYNC_EDS.md`
- `04-Implement/tracking/TRACKING_TRACKER_DEVICE_EDS.md`
- `04-Implement/incident/INCIDENT_EMERGENCY_EDS.md`
- `04-Implement/media/MEDIA_LIVESTREAM_EDS.md`
- `04-Implement/notification/NOTIFICATION_EDS.md`
- `04-Implement/policy/POLICY_CONFIGURATION_EDS.md`
- `04-Implement/archive/REPORT_ARCHIVE_EDS.md`

### 2.2 Test Spec Files Still Required (MISSING)
- `04-Implement/testing/audit/AUDIT_COMPLIANCE_TEST_SPEC.md`
- `04-Implement/testing/booking/BOOKING_CONTRACT_TEST_SPEC.md`
- `04-Implement/testing/roster/ROSTER_DOCUMENTATION_TEST_SPEC.md`
- Plus Test Specs for all remaining modules post-EDS.

---

## 3. Story Status

### 3.1 Stories Ready for Test Spec (READY)
- **AUD-001:** Immutable audit event foundation
- **BKG-001:** School-led booking request
- **BKG-002:** School Representative booking confirmation
- **BKG-003:** Proposal, contract metadata, and internal billing status tracking
- **ROS-001:** Roster import with upload-init file reference
- **ROS-002:** Roster validation report and repair
- **ROS-004:** Supporting document review

### 3.2 Stories Blocked by Missing EDS (BLOCKED)
- **ROS-003:** Parent document metadata submission boundary (Blocked by `PARENT_LINKING_EDS`, `CONSENT_EDS`)
- **ROS-005:** Teacher assigned-student view boundary (Blocked by `OPERATION_PLANNING_EDS`)

### 3.3 Stories Blocked by Missing Policy Decision (BLOCKED)
- **Livestream/Media Stories:** Blocked until explicit consent / recording retention policies are defined and InsightFace commercial license risks are mitigated in architecture.
- **Parent Linking Stories:** Blocked until school-specific fallback identifier validation matrix (e.g., OTP vs Manual Staff Check) is formally finalized.

---

## 4. Module Coverage Classification

| Module | Status | Notes |
|--------|--------|-------|
| Authentication & RBAC | **READY** | EDS and Test Spec complete. Red Gate passed. |
| Audit & Compliance | **READY** (for Test Spec) | EDS complete. Stories ready. Test Spec pending. |
| Booking & Contract | **READY** (for Test Spec) | EDS complete. Stories ready. Test Spec pending. |
| Roster & Documentation | **READY** / **BLOCKED** | EDS complete. Core stories ready. Dependent stories (ROS-003, ROS-005) blocked. |
| Parent Linking | **MISSING** | EDS required. |
| Consent & Biometrics | **MISSING** | EDS required. |
| Operation Planning | **MISSING** | EDS required. |
| Field Execution & Attendance | **MISSING** | EDS required. |
| Tracking GPS/LBS | **MISSING** | EDS required. |
| Tracker Device Management | **MISSING** | EDS required. |
| Emergency & Offline (Incident) | **MISSING** | EDS required. |
| Media & Livestream | **MISSING** | EDS required. Blocked by policy limits. |
| Notification | **MISSING** | EDS required. |
| Post-Tour Data Lifecycle (Report) | **MISSING** | EDS required. |
| Policy / Configuration | **MISSING** | EDS required. |

---

## 5. Risk Assessment

### 5.1 Traceability Gaps
- **Consent to Media Pipeline:** We must strictly map the output of the missing `CONSENT_EDS` into the input boundaries of the `MEDIA_LIVESTREAM_EDS` to prevent legal/PII exposure violations.
- **Audit Linking:** As we proceed to Booking and Roster Test Specs, ensure that test scenarios explicitly verify audit trails calling the Auth/Audit services.

### 5.2 Architecture/EDS Mismatch Risks
- **Offline Sync & Conflicts:** Architecture currently outlines offline-sync for field execution. The future EDS must meticulously document conflict-resolution logic (e.g., Last-Write-Wins vs. Server-Timestamp) to avoid implementation drift.
- **IoT Device Registration:** Hardware provisioning for Tracker Devices must be clearly bounded in the EDS to prevent leaking device secrets into the primary API contract.

### 5.3 PRD/EDS/Story Consistency Risks
- **Scope Creep Prevention:** Ensure no Parent booking flow, QR attendance features, or unapproved payment gateways sneak into the future EDS or Stories, strictly honoring the PRD explicit exclusions.

---

## 6. Recommended Document Creation Order

1. **Test Specifications (Wave 1):** Complete Test Specs for Audit, Booking, and Roster to fully exhaust the currently unblocked stories.
2. **EDS Creation (Wave 2 Core Gating):** Write `PARENT_LINKING_EDS.md`, `CONSENT_EDS.md`, and `OPERATION_PLANNING_EDS.md` to unblock ROS-003 and ROS-005.
3. **Story Generation (Wave 2):** Create stories for Parent Linking, Consent, and Operation Planning.
4. **EDS Creation (Wave 3 Safety Runtime):** Write EDS for Face Attendance, Field Operation, Tracking, and Incident.
5. **EDS Creation (Wave 4 Visibility):** Write EDS for Notification, Media/Livestream, Policy, and Report/Archive.

---

## 7. Next Steps

- **Red Gate allowed now:** NO (Only allowed for Auth which is already complete. Next Red Gates await Test Spec generation).
- **Implementation allowed now:** NO (Implementation is strictly barred until corresponding Test Specs and Red Gate Evidence are created).

### Recommended Next Prompt

To proceed in an orderly fashion without jumping to code, initiate the Test Spec for the Audit module:

```text
Act as BMAD QA Architect + Technical Writer for VentourKids.

Inputs:
- Documentation Completion Plan: 04-Implement/DOCUMENTATION_COMPLETION_PLAN.md
- Audit EDS: 04-Implement/audit/AUDIT_COMPLIANCE_EDS.md
- Story Readiness Review: 04-Implement/stories/STORY_READINESS_REVIEW.md
- Test Spec template: 00-Policy/PHASE-4_Test-Spec.md

Task:
Create the TDD/Test Spec for Audit & Compliance covering AUD-001.
Create: 04-Implement/testing/audit/AUDIT_COMPLIANCE_TEST_SPEC.md

Rules:
- Do not create production code.
- Do not run Dev Agent.
- Include Red Gate protocol requirements.
```
