# VentourKids MVP Epics - Wave 1 EDS PASS Scope

Status: Planning stories created; dev blocked until Test Spec + Red Gate evidence.

Source inputs:

- PRD: _bmad-output/planning-artifacts/prds/prd-VentourKids-2026-06-24/prd.md
- Architecture: _bmad-output/planning-artifacts/architecture/
- Project Context: _bmad-output/project-context.md
- EDS Roadmap: 04-Implement/VENTOURKIDS_EDS_ROADMAP.md
- EDS Readiness Review: 04-Implement/EDS_READINESS_REVIEW.md
- Wave 1 EDS: Auth/RBAC, Audit/Compliance, Booking/Contract, Roster/Documentation

## Scope Boundary

This file creates MVP planning epics only for modules with PASS EDS:

- Authentication & RBAC
- Audit & Compliance
- Booking & Contract
- Roster & Documentation

Excluded from implementation stories until their EDS exists:

- Parent Linking
- Consent
- Operation Planning
- Policy / Configuration
- Face Attendance
- Field Operation / Offline Sync
- Tracking / Tracker Device
- Incident
- Notification
- Media
- Livestream Metadata
- Report / Archive

## Epic 1: Secure Account Access & RBAC Foundation

Epic ID: EPIC-AUTH-01

Business goal: Users can authenticate, keep a secure session, manage basic profile context, and be blocked from actions outside their role/scope.

Related PRD sections: FR-4, FR-5, FR-6, FR-7, FR-32; Role Permission Matrix; Sensitive Data Governance.

Related UC: UC-AUTH-001, UC-AUTH-002, UC-AUTH-003, UC-AUTH-004, UC-AUTH-005.

Related BR: BR-AUTH-001 through BR-AUTH-005.

Related EDS: 04-Implement/auth/AUTHENTICATION_RBAC_EDS.md.

MVP boundary: Confirmed endpoints only: /api/v1/auth/register/otp/send, /api/v1/auth/register, /api/v1/auth/login, /api/v1/auth/google-login, /api/v1/auth/session, /api/v1/auth/refresh, /api/v1/auth/logout, /api/v1/me/profile.

Out of scope: GET /api/v1/me/permissions unless approved; organization SSO; social login beyond Google; dynamic policy UI.

Dependencies: Current Spring Security/JWT/AuthController/ProfileController; audit hooks from Epic 2 for final implementation.

Risks: Existing RolePermissionService grants limited non-admin authorities today; Red Gate must expose missing role guards before implementation.

Done criteria:

- Auth/session endpoints have Test Spec coverage.
- RBAC guard behavior has 401/403 tests.
- Sensitive auth data is never logged.
- Dev remains blocked until Test Spec and Red Gate evidence exist.

Stories:

- AUTH-001: Login and session lifecycle foundation
- AUTH-002: RBAC guard foundation
- AUTH-003: Account lock and unlock control

## Epic 2: Audit & Compliance Evidence Trail

Epic ID: EPIC-AUD-01

Business goal: Sensitive and safety-relevant actions produce immutable, scoped audit evidence that Admin and approved operational roles can inspect.

Related PRD sections: FR-33, FR-34; Sensitive Data Governance; Cross-Cutting NFRs.

Related UC: UC-AUDIT-001, UC-AUDIT-002, UC-AUDIT-003, UC-AUDIT-004.

Related BR: BR-AUDIT-001 through BR-AUDIT-004.

Related EDS: 04-Implement/audit/AUDIT_COMPLIANCE_EDS.md.

MVP boundary: Confirmed endpoints only: GET /api/v1/audit-events and GET /api/v1/audit-events/{eventId}; internal AuditService record contract.

Out of scope: POST /api/v1/audit-events/export-requests unless approved; SIEM/GRC integrations.

Dependencies: Auth/RBAC actor context; DB migration for audit_event and audit_event_index.

Risks: Audit retention duration depends on future Policy/Configuration EDS; Wave 1 tests must verify configurability and no hardcoding.

Done criteria:

- Audit write/search/detail contracts have Test Spec coverage.
- Append-only and tamper-control behavior is testable.
- Audit access itself is audited.
- Dev remains blocked until Test Spec and Red Gate evidence exist.

Stories:

- AUD-001: Immutable audit event foundation

## Epic 3: School-Led Booking & Contract Control

Epic ID: EPIC-BKG-01

Business goal: Sales Staff and School Representatives can manage school-led booking requests and confirmation without allowing parent seat booking.

Related PRD sections: FR-8, FR-28, FR-29; MVP Release Boundary; Scope Discipline.

Related UC: UC-BOOK-001, UC-BOOK-002, UC-BOOK-003, UC-BOOK-004.

Related BR: BR-BOOK-001 through BR-BOOK-004.

Related EDS: 04-Implement/booking/BOOKING_CONTRACT_EDS.md.

MVP boundary: Confirmed endpoints only: /api/v1/bookings, /api/v1/bookings/{bookingId}, confirm-school, commercial-status, proposal.

Out of scope: Parent checkout, parent seat booking, external payment gateway, handoff-ready endpoint unless approved.

Dependencies: Auth/RBAC, Audit, booking_request/proposal/contract_record/billing_status DB contracts.

Risks: Duplicate confirmation/concurrent transition must be guarded by row lock or optimistic version.

Done criteria:

- School-led booking flow has Test Spec coverage.
- Parent booking attempts are forbidden.
- School Representative remains official confirmation actor.
- Commercial status is internal tracking only.
- Dev remains blocked until Test Spec and Red Gate evidence exist.

Stories:

- BKG-001: School-led booking request
- BKG-002: School Representative booking confirmation
- BKG-003: Proposal, contract metadata, and internal billing status tracking

## Epic 4: Roster & Documentation Governance

Epic ID: EPIC-ROS-01

Business goal: School/staff users can import roster data, inspect row-level validation, and manage document metadata/review under masking and audit rules.

Related PRD sections: FR-9, FR-12, limited FR-21 dependency boundary; Sensitive Data Governance.

Related UC: UC-ROSTER-001, UC-ROSTER-002, UC-ROSTER-003, UC-DOC-001, UC-DOC-002.

Related BR: BR-ROSTER-001 through BR-ROSTER-005.

Related EDS: 04-Implement/roster/ROSTER_DOCUMENTATION_EDS.md.

MVP boundary: Confirmed endpoints only: roster imports, roster repair, booking student list, student detail, document upload-init, document create, document detail, document review.

Out of scope: GET /api/v1/students/{studentId}/documents unless approved; parent child-summary/document browsing until Parent Linking + Consent EDS exist; OCR automation.

Dependencies: Auth/RBAC, Audit, confirmed Booking, object-storage adapter contract.

Risks: Parent document submission and teacher assigned-student view require missing EDS dependencies; those stories are planning placeholders and blocked for dev.

Done criteria:

- Roster upload-init + fileRef flow has Test Spec coverage.
- Row-level validation report is testable.
- Sensitive identifiers are masked and never logged raw.
- Document review is audited.
- Dev remains blocked until Test Spec and Red Gate evidence exist.

Stories:

- ROS-001: Roster import with upload-init file reference
- ROS-002: Roster validation report and repair
- ROS-003: Parent document metadata submission boundary
- ROS-004: Supporting document review
- ROS-005: Teacher assigned-student view boundary

