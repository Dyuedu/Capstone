# VentourKids EDS Wave 1 Fix Summary

Date: 2026-06-24

Scope: Apply required fixes from 04-Implement/EDS_READINESS_REVIEW.md to Wave 1 EDS only. No production code, Test Spec, epics, or stories were created.

## 1. Files Changed

- 04-Implement/auth/AUTHENTICATION_RBAC_EDS.md
- 04-Implement/audit/AUDIT_COMPLIANCE_EDS.md
- 04-Implement/booking/BOOKING_CONTRACT_EDS.md
- 04-Implement/roster/ROSTER_DOCUMENTATION_EDS.md
- 04-Implement/EDS_WAVE1_FIX_SUMMARY.md

## 2. Review Findings Addressed

| Finding from readiness review | Fix applied |
|---|---|
| Missing Red Gate requirement in each EDS | Added explicit Red Gate Evidence Requirement section to all four EDS files. |
| Auth route mismatch with current backend | Auth EDS now uses /api/v1/auth/*, /api/v1/auth/session, and /api/v1/me/profile. |
| Unconfirmed GET /me and GET /me/permissions | GET /me is quarantined as shorthand; GET /api/v1/me/permissions is marked PROPOSED - DO NOT INCLUDE IN MVP STORY UNLESS APPROVED. |
| Error-code mismatch in Auth | Auth EDS now uses current backend-aligned codes including AUTH_BAD_CREDENTIALS, AUTH_REFRESH_INVALID, AUTH_REFRESH_REUSE_DETECTED, AUTH_REFRESH_MISSING, and AUTH_ACCOUNT_NOT_FOUND. |
| DTO contracts too skeletal | Added field-level DTO tables with Java type, required/optional, validation/enum, masking behavior, and examples. |
| DB impact not migration-grade | Added table/column/constraint/index/unique-key/transaction/rollback details. |
| Authorization scope predicates missing | Added exact scope predicate sections covering own account, admin global, school scope, assigned tour scope, own linked child, Tour Manager scoped audit, and staff-only sensitive access as applicable. |
| Audit immutability/retention/tamper control weak | Added append-only rule, retention source, archive transition, tamper hash-chain mechanism, indexes, and scoped audit predicates. |
| Booking state machine underdefined | Added booking lifecycle statuses, proposal/contract/billing enums, transition table, duplicate confirmation behavior, and concurrency guard. |
| Roster upload flow mixed multipart and file-reference | Chose upload-init + file-reference as the MVP contract and excluded multipart from Wave 1 unless separately approved. |
| Missing named test IDs | Added AUTH-TC, AUD-TC, BKG-TC, and ROS-TC stable IDs across unit, integration, security, audit/compliance, and migration checks. |
| Status remained Draft | Updated all four reviewed Wave 1 EDS files to Ready for Test Spec, with implementation still blocked until Test Spec + Red Gate evidence exists. |

## 3. Remaining Blockers

No blockers remain for creating Wave 1 Test Spec documents.

Implementation remains blocked for all four modules until:

- module Test Spec exists
- Red Gate evidence exists
- Dev Agent receives the EDS + Test Spec + Red Gate evidence

Module-specific residual constraints:

- Auth: GET /api/v1/me/permissions remains proposed until approved.
- Audit: export endpoint remains out of MVP until approved.
- Booking: handoff-ready endpoint remains out of MVP until approved; readiness should be derived unless approved.
- Roster/Documentation: parent child-summary and parent document browsing stories remain blocked until Parent Linking EDS and Consent EDS exist.

## 4. Endpoint Decisions

| Module | Decision |
|---|---|
| Auth/RBAC | Confirmed MVP endpoints use real backend prefix /api/v1/auth/* plus /api/v1/auth/session and /api/v1/me/profile. |
| Auth/RBAC | GET /api/v1/me/permissions is proposed and excluded from MVP stories unless approved. |
| Audit/Compliance | Confirmed MVP endpoints are GET /api/v1/audit-events and GET /api/v1/audit-events/{eventId}. |
| Audit/Compliance | POST /api/v1/audit-events/export-requests is proposed and excluded from MVP unless approved. |
| Booking/Contract | Confirmed MVP endpoints use /api/v1/bookings, /api/v1/bookings/{bookingId}, confirm-school, commercial-status, and proposal. |
| Booking/Contract | POST /api/v1/bookings/{bookingId}/handoff-ready is proposed and excluded unless approved. |
| Roster/Documentation | Confirmed MVP endpoints use /api/v1/bookings/{bookingId}/roster-imports, /api/v1/roster-imports/{importId}, /api/v1/students/{studentId}, and /api/v1/documents/*. |
| Roster/Documentation | GET /api/v1/students/{studentId}/documents is proposed and excluded unless approved. |

## 5. Error-Code Decisions

| Module | Decision |
|---|---|
| Auth/RBAC | Aligned to current backend naming for existing auth errors: AUTH_BAD_CREDENTIALS, AUTH_REFRESH_INVALID, AUTH_REFRESH_REUSE_DETECTED, AUTH_REFRESH_MISSING, AUTH_ACCOUNT_NOT_FOUND. |
| Auth/RBAC | Removed older conflicting EDS names such as AUTH_INVALID_CREDENTIALS and AUTH_REFRESH_TOKEN_INVALID from the active error list. |
| Audit/Compliance | Kept bounded audit codes: AUDIT_ACCESS_DENIED, AUDIT_EVENT_NOT_FOUND, AUDIT_QUERY_INVALID, AUDIT_EXPORT_NOT_ALLOWED. |
| Booking/Contract | Kept booking module codes and added representative ApiResponse/ErrorResponse examples. |
| Roster/Documentation | Kept roster/student/document codes and added representative ApiResponse/ErrorResponse examples. |

## 6. DTO / DB Contract Improvements

| Module | Improvements |
|---|---|
| Auth/RBAC | Added detailed SendOtpRequest, RegisterRequest, LoginRequest, RefreshRequest, ProfileUpdateRequest, AuthTokensResponse, AuthSessionResponse, and PermissionResponse contract. Added account, account_role, refresh_session mapping and refresh rotation transaction guards. |
| Audit/Compliance | Added AuditSearchQuery, AuditRecordCommand, and AuditEventResponse contract. Added audit_event and audit_event_index table details, indexes, tamper hash fields, archive fields, and append-only rule. |
| Booking/Contract | Added CreateBookingRequest, ProposalRequest, UpdateCommercialStatusRequest, ConfirmSchoolBookingRequest, BookingSummaryResponse, and BookingDetailResponse details. Added booking_request, proposal, contract_record, billing_status, and idempotency table guidance. |
| Roster/Documentation | Added roster import file schema, row-level validation output, RosterImportRequest, RosterRepairRequest, DocumentUploadInitRequest, DocumentCreateRequest, DocumentReviewRequest, Student responses, and DocumentResponse. Added roster/document table constraints, indexes, idempotency, and retention linkage. |

## 7. Red Gate Sections Added

All four EDS files now include:

- required failing test categories before implementation
- expected command: cd 05-Development/ventourkid-api && mvn test
- minimum failing cases for security-sensitive and audit-sensitive behavior
- evidence file/location expectation
- explicit rule: Dev Agent must not implement before Red Gate evidence exists

Evidence paths:

- 04-Implement/auth/evidence/red-gate/AUTH_RED_GATE.md
- 04-Implement/audit/evidence/red-gate/AUDIT_RED_GATE.md
- 04-Implement/booking/evidence/red-gate/BOOKING_RED_GATE.md
- 04-Implement/roster/evidence/red-gate/ROSTER_RED_GATE.md

## 8. Modules Now Ready for Test Spec

- Authentication / RBAC
- Audit / Compliance
- Booking / Contract
- Roster / Documentation

## 9. Modules Still Draft

No reviewed Wave 1 EDS remains Draft.

Not yet covered by EDS fixes in this task:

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

## 10. Recommended Next Prompt

~~~text
Act as BMAD QA Architect + Technical Writer for VentourKids.

Inputs:
- EDS Readiness Review: 04-Implement/EDS_READINESS_REVIEW.md
- EDS Wave 1 Fix Summary: 04-Implement/EDS_WAVE1_FIX_SUMMARY.md
- EDS files:
  - 04-Implement/auth/AUTHENTICATION_RBAC_EDS.md
  - 04-Implement/audit/AUDIT_COMPLIANCE_EDS.md
  - 04-Implement/booking/BOOKING_CONTRACT_EDS.md
  - 04-Implement/roster/ROSTER_DOCUMENTATION_EDS.md
- Test Spec template: 00-Policy/PHASE-4_Test-Spec.md
- Project Context: _bmad-output/project-context.md

Create Wave 1 Test Spec documents only. Do not create production code. Do not create epics/stories yet.

Output files:
- 04-Implement/auth/AUTHENTICATION_RBAC_TEST_SPEC.md
- 04-Implement/audit/AUDIT_COMPLIANCE_TEST_SPEC.md
- 04-Implement/booking/BOOKING_CONTRACT_TEST_SPEC.md
- 04-Implement/roster/ROSTER_DOCUMENTATION_TEST_SPEC.md

Each Test Spec must map test cases to EDS IDs, include Red Gate protocol, security 403 tests, audit-event tests, migration checks, PII masking checks, and clear Entry/Exit Criteria.
~~~

