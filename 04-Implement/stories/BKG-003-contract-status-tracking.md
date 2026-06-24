# BKG-003: Proposal, contract metadata, and internal billing status tracking

Status: BLOCKED-FOR-DEV

## Story Metadata

| Field | Value |
|---|---|
| Story ID | BKG-003 |
| Epic | EPIC-BKG-01 |
| Title | Proposal, contract metadata, and internal billing status tracking |
| User role | Sales Staff / Admin |
| Business value | Supports internal commercial operations while preserving MVP boundaries. |
| Related PRD section | FR-28, FR-29 |
| Related BR | BR-BOOK-004 |
| Related UC | UC-BOOK-002, UC-BOOK-004 |
| Related EDS section | BOOKING_CONTRACT_EDS.md sections 13, 14, 17, 18, 19, 20, 21, 29.4, 29.5, 29.6 |
| Architecture dependency | Booking/contract module; proposal, contract_record, billing_status tables. |

## User Story

As Sales Staff, I want to record proposal, contract reference, and internal billing status so that the booking has commercial tracking without implementing a payment gateway.

## Acceptance Criteria

1. Sales Staff/Admin can save proposal metadata/reference through POST /api/v1/bookings/{bookingId}/proposal.
2. Sales Staff/Admin can update commercial status through PATCH /api/v1/bookings/{bookingId}/commercial-status using EDS enums.
3. Parent, Teacher, Tour Guide, and Tour Operator Staff receive 403 for mutation.
4. Confidential commercial fields are hidden from non-commercial roles unless EDS allows visibility.
5. Proposal or billing status changes emit audit events.

## Impact Analysis

| Area | Impact |
|---|---|
| API impact | POST /api/v1/bookings/{bookingId}/proposal; PATCH /api/v1/bookings/{bookingId}/commercial-status. |
| DB impact | proposal, contract_record, billing_status; references only, no payment transaction table. |
| UI impact | Sales/Admin web forms may consume later. |
| Security impact | Commercial mutation limited to Sales Staff/Admin; no payment gateway. |
| Data sensitivity note | Commercial documents stored by reference; no inline binaries in DB. |
| Audit logging requirement | proposal update and billing status change audit required. |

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

- Enums tested
- 403 tests for non-commercial roles
- No payment gateway introduced

