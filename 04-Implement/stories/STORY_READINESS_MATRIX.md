# VentourKids Wave 1 Story Readiness Matrix

Status: Planning artifacts only. No story is dev-ready until Test Spec + Red Gate evidence exists.

## Story Matrix

| Story ID | Epic | Title | Module | Status | Required Test Spec | Red Gate | Dev allowed |
|---|---|---|---|---|---|---:|---:|
| AUTH-001 | EPIC-AUTH-01 | Login and session lifecycle foundation | Auth/RBAC | BLOCKED-FOR-DEV | 04-Implement/auth/AUTHENTICATION_RBAC_TEST_SPEC.md | Yes | No |
| AUTH-002 | EPIC-AUTH-01 | RBAC guard foundation | Auth/RBAC | BLOCKED-FOR-DEV | 04-Implement/auth/AUTHENTICATION_RBAC_TEST_SPEC.md | Yes | No |
| AUTH-003 | EPIC-AUTH-01 | Account lock and unlock control | Auth/RBAC | BLOCKED-FOR-DEV | 04-Implement/auth/AUTHENTICATION_RBAC_TEST_SPEC.md | Yes | No |
| AUD-001 | EPIC-AUD-01 | Immutable audit event foundation | Audit/Compliance | BLOCKED-FOR-DEV | 04-Implement/audit/AUDIT_COMPLIANCE_TEST_SPEC.md | Yes | No |
| BKG-001 | EPIC-BKG-01 | School-led booking request | Booking/Contract | BLOCKED-FOR-DEV | 04-Implement/booking/BOOKING_CONTRACT_TEST_SPEC.md | Yes | No |
| BKG-002 | EPIC-BKG-01 | School Representative booking confirmation | Booking/Contract | BLOCKED-FOR-DEV | 04-Implement/booking/BOOKING_CONTRACT_TEST_SPEC.md | Yes | No |
| BKG-003 | EPIC-BKG-01 | Proposal, contract metadata, and internal billing status tracking | Booking/Contract | BLOCKED-FOR-DEV | 04-Implement/booking/BOOKING_CONTRACT_TEST_SPEC.md | Yes | No |
| ROS-001 | EPIC-ROS-01 | Roster import with upload-init file reference | Roster/Documentation | BLOCKED-FOR-DEV | 04-Implement/roster/ROSTER_DOCUMENTATION_TEST_SPEC.md | Yes | No |
| ROS-002 | EPIC-ROS-01 | Roster validation report and repair | Roster/Documentation | BLOCKED-FOR-DEV | 04-Implement/roster/ROSTER_DOCUMENTATION_TEST_SPEC.md | Yes | No |
| ROS-003 | EPIC-ROS-01 | Parent document metadata submission boundary | Roster/Documentation + missing Parent Linking/Consent EDS | BLOCKED-BY-MISSING-EDS | 04-Implement/roster/ROSTER_DOCUMENTATION_TEST_SPEC.md plus future Parent Linking/Consent Test Specs | Yes | No |
| ROS-004 | EPIC-ROS-01 | Supporting document review | Roster/Documentation | BLOCKED-FOR-DEV | 04-Implement/roster/ROSTER_DOCUMENTATION_TEST_SPEC.md | Yes | No |
| ROS-005 | EPIC-ROS-01 | Teacher assigned-student view boundary | Roster/Documentation + missing Operation Planning EDS | BLOCKED-BY-MISSING-EDS | 04-Implement/roster/ROSTER_DOCUMENTATION_TEST_SPEC.md plus future Operation Planning Test Spec | Yes | No |

## Test Spec Plan

Recommended Test Spec order:

1. AUTHENTICATION_RBAC_TEST_SPEC.md
2. AUDIT_COMPLIANCE_TEST_SPEC.md
3. BOOKING_CONTRACT_TEST_SPEC.md
4. ROSTER_DOCUMENTATION_TEST_SPEC.md

Recommended first story for TDD/Red Gate:

- AUTH-001 Login and session lifecycle foundation

Rationale: AUTH-001 establishes session behavior, route prefix, current error codes, and JWT/cookie rules used by every protected story.

## Stories Requiring Security Tests

- AUTH-001: invalid credentials, missing/expired token, refresh reuse.
- AUTH-002: 403 for forbidden roles and unauthorized authorities.
- AUTH-003: locked account cannot login or use protected session.
- AUD-001: parent/teacher/school rep/tour guide denied audit explorer.
- BKG-001: parent cannot create booking.
- BKG-002: teacher/sales/tour guide cannot confirm school booking.
- BKG-003: non-sales/non-admin cannot mutate commercial/billing status.
- ROS-001: parent/tour guide cannot upload roster.
- ROS-002: unauthorized actor cannot repair roster import.
- ROS-003: parent submission blocked until Parent Linking/Consent EDS exists.
- ROS-004: unauthorized actor cannot review or access document.
- ROS-005: teacher assigned-student view blocked until Operation Planning EDS exists.

## Stories Requiring Audit Tests

- AUTH-001
- AUTH-003
- AUD-001
- BKG-001
- BKG-002
- BKG-003
- ROS-001
- ROS-002
- ROS-004

## Stories Requiring Integration Tests

- AUTH-001
- AUTH-002
- AUTH-003
- AUD-001
- BKG-001
- BKG-002
- BKG-003
- ROS-001
- ROS-002
- ROS-004

## Stories Requiring Migration Tests

- AUTH-001: refresh_session compatibility and token hash uniqueness.
- AUTH-003: account status/version fields if migration is needed.
- AUD-001: audit_event and audit_event_index tables, indexes, archive/tamper fields.
- BKG-001: booking_request and optional idempotency table.
- BKG-002: booking status/version transition support.
- BKG-003: proposal, contract_record, billing_status tables.
- ROS-001: roster_import_batch, roster_import_error, student, student_tour_participation.
- ROS-002: roster import error uniqueness/version behavior.
- ROS-004: document_record and document_review.

## Blocked-by-Missing-EDS Stories

- ROS-003 Parent document metadata submission boundary: blocked until Parent Linking EDS and Consent EDS define parent-child scope and consent evidence.
- ROS-005 Teacher assigned-student view boundary: blocked until Operation Planning EDS defines assignment source and tour/group scope.

## Global Story Rules

- Proposed endpoints must not be implemented unless explicitly approved.
- Parent must not book seats.
- School Representative remains official booking confirmation actor.
- QR attendance remains out of scope.
- Sensitive data masking and audit logging are mandatory in affected stories.
- No Dev Agent implementation is allowed before Test Spec + Red Gate evidence exists.

