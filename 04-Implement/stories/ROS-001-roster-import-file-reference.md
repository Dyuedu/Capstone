# ROS-001: Roster import with upload-init file reference

Status: BLOCKED-FOR-DEV

## Story Metadata

| Field | Value |
|---|---|
| Story ID | ROS-001 |
| Epic | EPIC-ROS-01 |
| Title | Roster import with upload-init file reference |
| User role | School Representative |
| Business value | Creates roster ingestion base required for downstream parent linking, consent, attendance, and operation planning. |
| Related PRD section | FR-9, FR-12, Sensitive Data Governance |
| Related BR | BR-ROSTER-001, BR-ROSTER-002, BR-ROSTER-003, BR-ROSTER-005 |
| Related UC | UC-ROSTER-001 |
| Related EDS section | ROSTER_DOCUMENTATION_EDS.md sections 13, 14, 17, 19, 20, 21, 29.1 through 29.8 |
| Architecture dependency | Roster/student and document modules; object storage boundary; audit dependency. |

## User Story

As a School Representative, I want to import a roster file through a controlled file reference so that student records can be prepared without exposing raw sensitive identifiers.

## Acceptance Criteria

1. School Representative in booking school scope can create roster_import_batch using fileRef, sourceFileName, and idempotencyKey.
2. Parent or unauthorized actor receives 403 for roster import.
3. Same booking/actor/idempotencyKey returns existing import summary instead of duplicate batch.
4. Raw CCCD/fallback identifiers are never logged and only masked/hash forms are persisted.
5. Import success or validation failure emits audit event.

## Impact Analysis

| Area | Impact |
|---|---|
| API impact | POST /api/v1/bookings/{bookingId}/roster-imports. Upload-init + fileRef only; multipart excluded. |
| DB impact | roster_import_batch, roster_import_error, student, student_tour_participation. |
| UI impact | Roster upload screen may consume later. |
| Security impact | Parent cannot bulk update roster. |
| Data sensitivity note | Student identifiers, DOB, CCCD last4/fallback identifiers are sensitive; mask/hash required. |
| Audit logging requirement | roster import audit required. |

## Test and Gate Requirements

| Field | Value |
|---|---|
| Required Test Spec file path | 04-Implement/roster/ROSTER_DOCUMENTATION_TEST_SPEC.md |
| Required test types | unit, integration, security, audit, migration |
| Red Gate required | Yes |
| Dev allowed | No until Test Spec + Red Gate evidence exists |

## Dependencies

- Confirmed booking context
- AUTH-002
- AUD-001

## Definition of Done

- Upload-init/fileRef flow tested
- Multipart not included
- Idempotency tested
- Sensitive masking tested

