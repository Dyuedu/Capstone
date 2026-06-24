# BKG-002: School Representative booking confirmation

Status: BLOCKED-FOR-DEV

## Story Metadata

| Field | Value |
|---|---|
| Story ID | BKG-002 |
| Epic | EPIC-BKG-01 |
| Title | School Representative booking confirmation |
| User role | School Representative |
| Business value | Locks the official school confirmation actor and prevents Sales or Parent from confirming on behalf of the school. |
| Related PRD section | FR-8, FR-28 |
| Related BR | BR-BOOK-001, BR-BOOK-003 |
| Related UC | UC-BOOK-003 |
| Related EDS section | BOOKING_CONTRACT_EDS.md sections 13, 18, 19, 21, 29.2, 29.3, 29.5, 29.6 |
| Architecture dependency | Booking state machine; transaction guard; audit dependency. |

## User Story

As a School Representative, I want to confirm the school-led booking so that the tour can proceed to roster and operational planning readiness.

## Acceptance Criteria

1. School Representative in booking school scope can confirm a PROPOSAL_SENT booking to SCHOOL_CONFIRMED.
2. Sales Staff, Teacher, Parent, Tour Guide, or unrelated School Representative receive 403 for confirmation.
3. Repeated confirmation by same School Representative returns current detail idempotently and emits no duplicate event.
4. Cancellation/confirmation race allows only one state transition.
5. Successful confirmation emits booking.confirmed audit event.

## Impact Analysis

| Area | Impact |
|---|---|
| API impact | POST /api/v1/bookings/{bookingId}/confirm-school. Does not include handoff-ready endpoint. |
| DB impact | booking_request.status, confirmed_by, confirmed_at, version. |
| UI impact | School Representative confirmation action may consume later. |
| Security impact | School Representative remains official confirmation actor; Sales cannot bypass confirmation. |
| Data sensitivity note | No roster PII returned. |
| Audit logging requirement | booking.confirmed emitted exactly once for idempotent repeated confirmation. |

## Test and Gate Requirements

| Field | Value |
|---|---|
| Required Test Spec file path | 04-Implement/booking/BOOKING_CONTRACT_TEST_SPEC.md |
| Required test types | unit, integration, security, audit, migration |
| Red Gate required | Yes |
| Dev allowed | No until Test Spec + Red Gate evidence exists |

## Dependencies

- BKG-001
- AUTH-002
- AUD-001

## Definition of Done

- State transition table tested
- Duplicate confirmation tested
- handoff-ready excluded

