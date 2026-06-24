# Booking & Contract Test Spec

**Document ID:** `VTK-TS-BKG-001`
**Owner/Reviewer:** BMAD QA Architect
**Status:** Ready for Test Spec Review

## 1. Metadata & Test Basis
- **Related Stories:** BKG-001, BKG-002, BKG-003
- **Related EDS Sections:** `BOOKING_CONTRACT_EDS`
- **Related PRD/BR/UC/NFR:** FR-8, FR-28, FR-29
- **Test Basis:** Verify school-led booking limits, confirmation scopes, and commercial metadata isolation.

## 2. Acceptance Criteria to Test Case Mapping

| Story ID | AC ID | Acceptance Criterion text | Test Case ID(s) | Test type | Oracle source | Coverage | Notes |
|----------|-------|---------------------------|-----------------|-----------|---------------|----------|-------|
| BKG-001 | 1 | School Representative in school scope can create REQUESTED booking. | BKG-TC-001 | integration | EDS | Covered | |
| BKG-001 | 2 | Sales Staff can create REQUESTED booking for existing school. | BKG-TC-002 | integration | EDS | Covered | |
| BKG-001 | 3 | Parent creating booking receives 403. | BKG-TC-003 | security | EDS | Covered | |
| BKG-001 | 4 | Invalid expectedStudentCount or preferredDate fails validation with BOOKING_VALIDATION_FAILED. | BKG-TC-004 | unit | EDS | Covered | |
| BKG-001 | 5 | Successful booking create accepts/returns no roster-level PII and emits audit event. | BKG-TC-005 | audit | EDS | Covered | |
| BKG-002 | 1 | School Representative in booking school scope can confirm a PROPOSAL_SENT booking to SCHOOL_CONFIRMED. | BKG-TC-006 | integration | EDS | Covered | |
| BKG-002 | 2 | Sales Staff, Teacher, Parent, Tour Guide, or unrelated School Representative receive 403 for confirmation. | BKG-TC-007 | security | EDS | Covered | |
| BKG-002 | 3 | Repeated confirmation by same School Representative returns current detail idempotently and emits no duplicate event. | BKG-TC-008 | unit | EDS | Covered | |
| BKG-002 | 4 | Cancellation/confirmation race allows only one state transition. | BKG-TC-009 | integration | EDS | Covered | |
| BKG-002 | 5 | Successful confirmation emits booking.confirmed audit event. | BKG-TC-010 | audit | EDS | Covered | |
| BKG-003 | 1 | Sales Staff/Admin can save proposal metadata/reference through POST /api/v1/bookings/{bookingId}/proposal. | BKG-TC-011 | integration | EDS | Covered | |
| BKG-003 | 2 | Sales Staff/Admin can update commercial status through PATCH /api/v1/bookings/{bookingId}/commercial-status using EDS enums. | BKG-TC-012 | integration | EDS | Covered | |
| BKG-003 | 3 | Parent, Teacher, Tour Guide, and Tour Operator Staff receive 403 for mutation. | BKG-TC-013 | security | EDS | Covered | |
| BKG-003 | 4 | Confidential commercial fields are hidden from non-commercial roles unless EDS allows visibility. | BKG-TC-014 | security | EDS | Covered | |
| BKG-003 | 5 | Proposal or billing status changes emit audit events. | BKG-TC-015 | audit | EDS | Covered | |

## 3. Execution Plans
- **Unit test plan:** JUnit 5 for validations and state transitions.
- **Integration test plan:** MockMvc tests verifying End-to-End endpoints.
- **Security test plan:** @WithMockUser tests ensuring 401/403 coverage.
- **Audit test plan:** Verify `booking.created` and `booking.confirmed` events.
- **Migration test plan:** Verify Flyway migration creates `booking_request` and related tables.

## 4. Red Gate Evidence Location
- **Path:** `04-Implement/testing/booking/red-gate/BOOKING_CONTRACT_RED_GATE_EVIDENCE.md`

## 5. Protocol & Execution Rules
- **Red Gate Protocol:** 
  - Red Gate means tests fail as expected against stub/incomplete implementation.
  - Red Gate does not authorize production implementation.
  - Tests passing unexpectedly means Red Gate invalid or feature already implemented.
  - Evidence must include command, failing test IDs, failure summary, and confirmation no real PII was used.
- **Oracle Source:** The mapped EDS contract.
- **Test Data Classification:** SYNTHETIC DATA ONLY. No real PII rule applies.

## 6. Entry/Exit Criteria & Rollback
- **Entry Criteria:** EDS approved. Red Gate stubbed.
- **Exit Criteria:** All tests passing. No Red Phase stubs remaining.
- **Rollback Plan:** Revert Git commit. Drop schema.

This Test Spec is documentation-only. It does not authorize implementation. Implementation remains blocked until Test Spec Review PASS and Red Gate Evidence PASS for the selected story/module.

## 7. Readiness
- **Ready for Test Spec Review:** yes
- **Ready for Red Gate later:** yes
- **Implementation allowed:** no
- **Remaining concerns:** None.
