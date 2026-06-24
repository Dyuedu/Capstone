# BKG-001: School-led booking request

Status: BLOCKED-FOR-DEV

## Story Metadata

| Field | Value |
|---|---|
| Story ID | BKG-001 |
| Epic | EPIC-BKG-01 |
| Title | School-led booking request |
| User role | School Representative / Sales Staff |
| Business value | Starts the school-led booking flow and preserves the core MVP boundary. |
| Related PRD section | FR-8, FR-28, MVP Release Boundary |
| Related BR | BR-BOOK-001, BR-BOOK-002, BR-BOOK-004 |
| Related UC | UC-BOOK-001 |
| Related EDS section | BOOKING_CONTRACT_EDS.md sections 13, 14, 17, 19, 20, 21, 29.1, 29.3, 29.4, 29.5, 29.6 |
| Architecture dependency | Booking/contract backend module; booking_request table; audit dependency. |

## User Story

As a School Representative or Sales Staff member, I want to create a school-led booking request so that the school can begin a managed tour booking without parent seat purchasing.

## Acceptance Criteria

1. School Representative in school scope can create REQUESTED booking.
2. Sales Staff can create REQUESTED booking for existing school.
3. Parent creating booking receives 403.
4. Invalid expectedStudentCount or preferredDate fails validation with BOOKING_VALIDATION_FAILED.
5. Successful booking create accepts/returns no roster-level PII and emits audit event.

## Impact Analysis

| Area | Impact |
|---|---|
| API impact | POST /api/v1/bookings; GET /api/v1/bookings for scoped listing if Test Spec covers it. |
| DB impact | booking_request; optional booking_idempotency only if idempotency header is included in Test Spec. |
| UI impact | Web booking request form may consume later. |
| Security impact | Parent must not create or book seats; Teacher/Tour roles denied create unless EDS changes. |
| Data sensitivity note | School and aggregate student count only; no student roster PII in booking summary. |
| Audit logging requirement | booking.created audit event required. |

## Test and Gate Requirements

| Field | Value |
|---|---|
| Required Test Spec file path | 04-Implement/booking/BOOKING_CONTRACT_TEST_SPEC.md |
| Required test types | unit, integration, security, audit, migration |
| Red Gate required | Yes |
| Dev allowed | No until Test Spec + Red Gate evidence exists |

## Dependencies

- AUTH-001
- AUTH-002
- AUD-001

## Definition of Done

- Parent booking forbidden
- No payment gateway or seat booking
- Red Gate includes create validation and 403 failures

