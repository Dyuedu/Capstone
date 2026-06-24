# BOOKING_CONTRACT_EDS

## Document Control

- **Document ID:** `VENTOURKIDS-BOOKING-IMP-003`
- **Owner:** Architecture / Backend Lead
- **Reviewer:** Product Owner, Business Reviewer, QA Lead
- **Status:** Ready for Test Spec

### Changelog

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0 | 2026-06-24 | BMAD Architect + Technical Writer | Initial MVP EDS for school-led booking and contract status |

## 1. Module Overview

Booking/Contract module defines the school-led booking lifecycle:

- booking request creation
- proposal and commercial status
- school-side confirmation
- internal billing status tracking
- handoff readiness into roster and operation planning

This module is business-critical because it anchors school-led scope and prevents parent self-booking.

## 2. Scope / Out of Scope

### In Scope

- create booking request
- view/update booking detail
- proposal metadata
- school confirmation
- internal billing status tracking
- handoff state to roster/operation planning

### Out of Scope

- external payment gateway
- parent self-service seat booking
- public checkout flow
- contract-signature platform integration beyond metadata/reference

## 3. Source of Truth

- PRD: FR-8, FR-28, FR-29, UJ-1
- Architecture:
  - booking/contract module
  - API boundary
- Project Context

## 4. Related PRD Sections

- `§4.3 School Booking, Roster & Operation Planning`
- `§4.10 Sales & Internal Billing Tracking`
- `§7 MVP Release Boundary`

## 5. Related BR

- `BR-BOOK-001`: Booking is school-led; parent is not a seat-booking actor.
- `BR-BOOK-002`: Only School Representative or Sales can create booking request.
- `BR-BOOK-003`: Only School Representative confirms booking on behalf of school.
- `BR-BOOK-004`: Internal billing status is informational/operational; not a payment gateway transaction.

## 6. Related UC

- `UC-BOOK-001` Create booking request
- `UC-BOOK-002` Build/review proposal
- `UC-BOOK-003` Confirm booking by school
- `UC-BOOK-004` Update internal billing status

## 7. Related ADR

- `ADR-001` Modular monolith
- `ADR-009` Outbox/domain events

## 8. Traceability Matrix

| EDS Item | PRD / BR / UC / ADR / NFR |
|---|---|
| Booking create/update contract | FR-8, BR-BOOK-001..003 |
| Internal billing status | FR-29, BR-BOOK-004 |
| Handoff readiness state | FR-10, UJ-1 |
| Audit events on confirm/change | FR-33, Audit EDS |

## 9. NFR / SLA

- Booking list/detail p95 <= 500ms
- No duplicate booking confirmation race that results in conflicting state
- Handoff state transitions must be transactional

## 10. Static Model

```plantuml
@startuml
class BookingRequest
class Proposal
class ContractRecord
class BillingStatus
class BookingService
class BookingController

BookingController --> BookingService
BookingService --> BookingRequest
BookingService --> Proposal
BookingService --> ContractRecord
BookingService --> BillingStatus
@enduml
```

## 11. Sequence Diagram

```plantuml
@startuml
actor "School Representative" as SR
participant "BookingController" as C
participant "BookingService" as S
database DB

SR -> C: POST /bookings/{id}/confirm-school
C -> S: confirmSchool(bookingId, actor)
S -> DB: validate state + persist confirmation
S -> DB: append booking change audit
S --> C: confirmed booking detail
C --> SR: ApiResponse.success(...)
@enduml
```

## 12. Domain Events

- `booking.created`
- `booking.updated`
- `booking.proposal.updated`
- `booking.confirmed`
- `booking.billing_status.changed`
- `booking.handoff_ready`

## 13. API Specification

### Confirmed MVP Contract

- `GET /api/v1/bookings`
- `POST /api/v1/bookings`
- `GET /api/v1/bookings/{bookingId}`
- `POST /api/v1/bookings/{bookingId}/confirm-school`
- `PATCH /api/v1/bookings/{bookingId}/commercial-status`
- `POST /api/v1/bookings/{bookingId}/proposal`

### Proposed Contract (needs review)

- `POST /api/v1/bookings/{bookingId}/handoff-ready` - PROPOSED - DO NOT INCLUDE IN MVP STORY UNLESS APPROVED.
- MVP stories should use derived handoff readiness unless PO + Architect approve an explicit transition endpoint.

## 14. DTO Contract

### Request DTOs

- `CreateBookingRequest`
  - schoolId
  - requestedTourPackageId
  - expectedStudentCount
  - preferredDate
  - notes
- `UpdateCommercialStatusRequest`
  - proposalStatus
  - contractStatus
  - billingStatus
- `ConfirmSchoolBookingRequest`
  - confirmationNote optional

### Response DTOs

- `BookingSummaryResponse`
- `BookingDetailResponse`
- `ProposalResponse`
- `CommercialStatusResponse`

## 15. Service Contract

```java
public interface BookingApplicationService {
    BookingDetailResponse create(CreateBookingRequest request, ActorContext actor);
    BookingDetailResponse get(UUID bookingId, ActorContext actor);
    Page<BookingSummaryResponse> list(BookingSearchQuery query, ActorContext actor);
    BookingDetailResponse updateCommercialStatus(UUID bookingId, UpdateCommercialStatusRequest request, ActorContext actor);
    BookingDetailResponse confirmSchool(UUID bookingId, ConfirmSchoolBookingRequest request, ActorContext actor);
    ProposalResponse saveProposal(UUID bookingId, ProposalRequest request, ActorContext actor);
}
```

## 16. Repository / Data Access Contract

- `BookingRepository`
- `ProposalRepository`
- `ContractRecordRepository`
- `BillingStatusRepository`

Rules:

- repository does not decide authorization
- commercial status changes and school confirmation are service-level business transitions

## 17. Database Table / Entity Impact

Expected entities/tables:

- `booking_request`
- `proposal`
- `contract_record`
- `billing_status`

Migration notes:

- if booking status enum expands, add migration and backward-compatible defaults
- avoid schema coupling to parent self-booking concepts

Rollback note:

- if commercial-status migration fails, preserve existing booking rows and block transition endpoints

## 18. Error Codes

- `BOOKING_NOT_FOUND`
- `BOOKING_ACCESS_DENIED`
- `BOOKING_INVALID_STATE`
- `BOOKING_SCHOOL_CONFIRMATION_FORBIDDEN`
- `BOOKING_VALIDATION_FAILED`
- `BOOKING_COMMERCIAL_STATUS_INVALID`

## 19. Authorization Matrix

| Action | Parent | Teacher | School Rep | Sales Staff | Tour Operator | Tour Guide | Tour Manager | Admin |
|---|---|---|---|---|---|---|---|---|
| Create booking | No | No | Yes | Yes | No | No | No | Yes |
| View school booking | No | Limited via assigned tour later | Yes (school scope) | Yes | Yes | No | Yes | Yes |
| Update proposal/commercial status | No | No | Limited review | Yes | No | No | No | Yes |
| Confirm school booking | No | No | Yes | No | No | No | No | Yes |
| Update internal billing status | No | No | No | Yes | No | No | No | Yes |

## 20. Sensitive Data Handling

- Booking core data is not the highest PII class, but may reference school and student-count information.
- Do not include roster-level PII in booking summary responses.
- Proposal/contract references may include confidential commercial docs; store references, not inline binaries.

## 21. Audit Logging Rule

Emit audit events for:

- booking creation
- booking update
- proposal save/update
- school confirmation
- billing status change

## 22. Offline Behavior

- No offline mutate path for booking/contract.
- Web and mobile should treat booking contract operations as online-only.

## 23. Implementation Steps

1. Define booking status state machine.
2. Define commercial status DTOs.
3. Implement school confirmation guard.
4. Add proposal persistence and billing status transitions.
5. Add audit events.
6. Add readiness output needed by roster/operation planning.

## 24. Rollback / Incident Runbook

- If booking confirmation bug allows wrong actor:
  - disable confirmation endpoint
  - review affected audit events
  - revert state using admin repair procedure if required

## 25. Test Scenarios

### Unit

- valid school-led booking create
- invalid actor confirmation
- invalid state transition

### Integration

- create -> proposal -> school confirm lifecycle
- billing status update persistence

### Security

- parent create booking -> 403
- teacher confirm booking -> 403
- school rep confirm own school booking -> success

### Audit

- confirmation emits audit event
- billing status change emits audit event

## 26. Verification Method

- JUnit 5 + Mockito
- MockMvc endpoint tests
- Testcontainers PostgreSQL for state transitions if DB logic is non-trivial

## 27. API Verification Samples

```http
POST /api/v1/bookings
Authorization: Bearer <school-representative-token>
Content-Type: application/json

{
  "schoolId": "school-uuid-001",
  "requestedTourPackageId": "pkg-uuid-001",
  "expectedStudentCount": 120,
  "preferredDate": "2026-09-12",
  "notes": "Grade 5 field trip"
}
```

```http
POST /api/v1/bookings/booking-uuid-001/confirm-school
Authorization: Bearer <parent-token>
```

Expected:

- `403`

## 28. AI Prompt Constraints

- Do not add parent checkout or seat booking behavior.
- Do not introduce payment gateway entities into MVP.
- Do not let Sales bypass school confirmation semantics.
- Do not couple booking create flow with roster persistence in one endpoint unless EDS is explicitly revised.

## 29. Wave 1 Readiness Fix Addendum

This addendum supersedes shorthand endpoint, DTO, DB, state, and test language above when a conflict exists.

### 29.1 Red Gate Evidence Requirement

Dev Agent must not implement or modify production code for Booking/Contract before Red Gate evidence exists.

Required failing test categories before implementation:

| Category | Minimum failing cases | Expected command | Evidence location |
|---|---|---|---|
| Unit | BKG-TC-001 create validation, BKG-TC-002 state transition validation, BKG-TC-003 commercial status validation | `cd 05-Development/ventourkid-api && mvn test` | `04-Implement/booking/evidence/red-gate/BOOKING_RED_GATE.md` |
| Integration | BKG-TC-004 create -> proposal -> confirm lifecycle, BKG-TC-005 billing status persistence | `cd 05-Development/ventourkid-api && mvn test` | `04-Implement/booking/evidence/red-gate/BOOKING_RED_GATE.md` |
| Security | BKG-TC-006 parent create booking -> 403, BKG-TC-007 teacher confirm -> 403, BKG-TC-008 Sales confirm -> 403 | `cd 05-Development/ventourkid-api && mvn test` | `04-Implement/booking/evidence/red-gate/BOOKING_RED_GATE.md` |
| Audit | BKG-TC-009 confirmation audit, BKG-TC-010 billing status audit | `cd 05-Development/ventourkid-api && mvn test` | `04-Implement/booking/evidence/red-gate/BOOKING_RED_GATE.md` |
| Migration | BKG-TC-011 booking unique/idempotency and optimistic version migration | `cd 05-Development/ventourkid-api && mvn test` | `04-Implement/booking/evidence/red-gate/BOOKING_RED_GATE.md` |

Red Gate evidence must include failing output, test names, command used, and confirmation that no implementation code was added before red evidence capture.

### 29.2 Booking Lifecycle State Machine

Booking status enum:

- DRAFT
- REQUESTED
- PROPOSAL_SENT
- SCHOOL_CONFIRMED
- OPERATION_PLANNING_READY
- CANCELLED
- ARCHIVED

Proposal status enum:

- NOT_CREATED
- DRAFT
- SENT
- REVISION_REQUESTED
- ACCEPTED
- EXPIRED

Contract status enum:

- NOT_REQUIRED_FOR_MVP
- PENDING_REFERENCE
- REFERENCE_RECORDED
- CONFIRMED_BY_SCHOOL

Billing status enum:

- NOT_STARTED
- INTERNAL_PENDING
- PARTIAL_RECORDED
- COMPLETED_RECORDED
- CANCELLED

Allowed transition table:

| Current | Command | Actor | Next | Guard |
|---|---|---|---|---|
| DRAFT | create booking | School Representative, Sales Staff, Admin | REQUESTED | Valid schoolId, tour package, expected count, preferred date |
| REQUESTED | save proposal | Sales Staff, Admin | PROPOSAL_SENT | Proposal metadata valid |
| PROPOSAL_SENT | request revision | School Representative | PROPOSAL_SENT | Revision note recorded; no state downgrade |
| PROPOSAL_SENT | confirm school | School Representative, Admin | SCHOOL_CONFIRMED | Actor has school scope; not already confirmed/cancelled |
| SCHOOL_CONFIRMED | derive handoff readiness | System/service | OPERATION_PLANNING_READY | Roster/operation prerequisites satisfied; no public handoff endpoint in MVP |
| REQUESTED/PROPOSAL_SENT | cancel | Sales Staff, School Representative, Admin | CANCELLED | No locked operation plan |
| SCHOOL_CONFIRMED/OPERATION_PLANNING_READY | archive after tour closure | Report/Archive module | ARCHIVED | Tour closure accepted |

Duplicate confirmation behavior:

- If the same School Representative repeats confirm on an already SCHOOL_CONFIRMED booking, return the current BookingDetailResponse idempotently and emit no duplicate confirmation event.
- If a different actor attempts confirmation after SCHOOL_CONFIRMED, return BOOKING_INVALID_STATE unless Admin repair flow is explicitly approved.
- If confirmation races with cancellation, the service must use row lock or optimistic version check; only one transition succeeds.

### 29.3 Exact Authorization Scope Predicates

| Action | Predicate |
|---|---|
| Create booking as School Representative | Actor has School Representative authority and membership in request.schoolId. |
| Create booking as Sales Staff | Actor has Sales Staff authority; schoolId must be an existing school. |
| View booking | Actor is Admin, Sales Staff assigned to account, School Representative in booking.schoolId, Tour Manager assigned after operation planning, or Tour Operator Staff assigned operational scope. |
| Confirm school booking | Actor is School Representative in booking.schoolId, or Admin repair authority. Sales Staff cannot confirm. |
| Update proposal/commercial status | Actor is Sales Staff or Admin. School Representative can review but cannot mutate commercial status except revision/request note if implemented. |
| Update billing status | Actor is Sales Staff or Admin. This is internal tracking only, not payment gateway action. |

### 29.4 Expanded DTO Contract

| DTO | Field | Java type | Required | Validation / enum | Masking behavior | Example |
|---|---|---|---:|---|---|---|
| CreateBookingRequest | schoolId | UUID | Yes | Existing school | No student PII returned | `11111111-1111-1111-1111-111111111111` |
| CreateBookingRequest | requestedTourPackageId | UUID | Yes | Existing package | N/A | `22222222-2222-2222-2222-222222222222` |
| CreateBookingRequest | expectedStudentCount | Integer | Yes | 1..500 | Aggregate only, not roster PII | `120` |
| CreateBookingRequest | preferredDate | LocalDate | Yes | Future or policy-allowed date | N/A | `2026-09-12` |
| CreateBookingRequest | notes | String | Optional | Max 1000 chars; no raw PII expected | Internal only | `Grade 5 field trip` |
| ProposalRequest | proposalStatus | String | Yes | NOT_CREATED, DRAFT, SENT, REVISION_REQUESTED, ACCEPTED, EXPIRED | Commercial only | `SENT` |
| ProposalRequest | proposalRef | String | Optional | Object/reference key, no inline binary | Not public to Parent | `proposal/booking-001.pdf` |
| ProposalRequest | note | String | Optional | Max 1000 chars | Internal/school scope only | `Sent for review` |
| UpdateCommercialStatusRequest | proposalStatus | String | Optional | Proposal enum | No public exposure | `ACCEPTED` |
| UpdateCommercialStatusRequest | contractStatus | String | Optional | Contract enum | No public exposure | `REFERENCE_RECORDED` |
| UpdateCommercialStatusRequest | billingStatus | String | Optional | Billing enum | Admin/Sales only | `INTERNAL_PENDING` |
| ConfirmSchoolBookingRequest | confirmationNote | String | Optional | Max 1000 chars | School/Admin scope only | `Confirmed by school representative` |
| BookingSummaryResponse | bookingId | UUID | Yes | Existing booking | N/A | `33333333-3333-3333-3333-333333333333` |
| BookingSummaryResponse | schoolName | String | Yes | Existing school | No student list | `Ventour Primary School` |
| BookingSummaryResponse | status | String | Yes | Booking status enum | N/A | `SCHOOL_CONFIRMED` |
| BookingDetailResponse | expectedStudentCount | Integer | Yes | Aggregate only | Do not include roster PII | `120` |
| BookingDetailResponse | commercialStatus | Object | Conditional | Visible to Sales/Admin/approved school rep | Hidden from Parent/Teacher/Tour Guide | `{ "billingStatus": "INTERNAL_PENDING" }` |

Example create request:

~~~json
{
  "schoolId": "11111111-1111-1111-1111-111111111111",
  "requestedTourPackageId": "22222222-2222-2222-2222-222222222222",
  "expectedStudentCount": 120,
  "preferredDate": "2026-09-12",
  "notes": "Grade 5 field trip"
}
~~~

Example error response:

~~~json
{
  "success": false,
  "data": null,
  "error": {
    "code": "BOOKING_SCHOOL_CONFIRMATION_FORBIDDEN",
    "message": "Only the school representative can confirm this booking"
  }
}
~~~

### 29.5 DB / Migration-Grade Contract

| Table | Columns / types | Constraints and indexes | Notes |
|---|---|---|---|
| booking_request | id UUID PK, school_id UUID not null, requested_tour_package_id UUID not null, expected_student_count int not null, preferred_date date not null, status varchar not null, notes varchar(1000), confirmed_by UUID null, confirmed_at timestamp null, created_by UUID not null, created_at timestamp not null, updated_at timestamp not null, version bigint not null | index(school_id,status), index(preferred_date), index(created_by), check(expected_student_count > 0), optimistic version | Parent booking columns are forbidden. |
| proposal | id UUID PK, booking_id UUID not null FK, proposal_status varchar not null, proposal_ref varchar null, note varchar(1000), created_at timestamp, updated_at timestamp, version bigint | unique(booking_id), index(proposal_status) | Store document/reference only, no inline binary. |
| contract_record | id UUID PK, booking_id UUID not null FK, contract_status varchar not null, contract_ref varchar null, recorded_by UUID null, recorded_at timestamp null | unique(booking_id), index(contract_status) | Metadata/reference only. |
| billing_status | id UUID PK, booking_id UUID not null FK, billing_status varchar not null, updated_by UUID not null, updated_at timestamp not null, version bigint | unique(booking_id), index(billing_status) | Internal status only, not payment transaction. |
| booking_idempotency | id UUID PK, idempotency_key varchar not null, booking_id UUID not null, actor_id UUID not null, created_at timestamp not null | unique(idempotency_key, actor_id) | Required if create endpoint accepts idempotency header. |

Transactional guards:

- School confirmation must lock booking row or use optimistic `version` to prevent double state transitions.
- Proposal/commercial status updates must be transactional with audit event or outbox event.
- Handoff readiness is derived in service/read model until proposed endpoint is approved.

Rollback-safe behavior:

- Enum migration must preserve existing rows with backward-compatible default.
- If commercial status migration fails, block commercial endpoints and keep booking read/detail operational.

### 29.6 Named Test Scenario IDs

| ID | Type | Scenario |
|---|---|---|
| BKG-TC-001 | Unit | CreateBookingRequest validation rejects invalid count/date. |
| BKG-TC-002 | Unit | Booking state transition table rejects invalid transition. |
| BKG-TC-003 | Unit | Commercial status enum rejects invalid billing/proposal/contract state. |
| BKG-TC-004 | Integration | Create -> save proposal -> school confirm lifecycle persists expected state. |
| BKG-TC-005 | Integration | Billing status update persists and returns masked scoped response. |
| BKG-TC-006 | Security | Parent create booking returns 403. |
| BKG-TC-007 | Security | Teacher confirm booking returns 403. |
| BKG-TC-008 | Security | Sales Staff confirm school booking returns 403. |
| BKG-TC-009 | Audit | School confirmation emits audit event once. |
| BKG-TC-010 | Audit | Billing status change emits audit event. |
| BKG-TC-011 | Migration | Booking version/index/enum migration succeeds and supports duplicate confirmation guard. |

### 29.7 Open Questions

- Confirm whether create booking requires an Idempotency-Key header in MVP.
- Confirm exact Admin repair semantics for already-confirmed bookings, if any.
- Confirm whether contract reference metadata is needed in first booking story or delayed to commercial-status story.

### 29.8 EDS Readiness Summary

| Item | Status |
|---|---|
| Status | Ready for Test Spec |
| Remaining blockers | None for Test Spec; handoff-ready endpoint remains proposed and excluded. |
| Required Test Spec file | `04-Implement/booking/BOOKING_CONTRACT_TEST_SPEC.md` |
| Red Gate required | Yes |
| Dev Agent allowed | No until Test Spec + Red Gate evidence exists. |
