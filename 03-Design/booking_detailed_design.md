# Booking Feature (MF02) — Detailed Design

| Field                                    | Value                                                                                                                                                                                                                                                                                               |
| ---------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Document ID**                    | `KTBMS-BOOKING-DD-001`                                                                                                                                                                                                                                                                            |
| **Module**                         | Booking, Proposal & Contract (MF02)                                                                                                                                                                                                                                                                 |
| **Primary data source (SSOT)**     | Source code`05-Development/ventourkid-api/src/main/java/com/ventourkids/features/booking/**` (read directly on 2026-07-20)                                                                                                                                                                        |
| **Additional reference documents** | `04-Implement/booking/KTBMS-BOOKING-EDS-000/001*.md`, `03-Design/ADR/ADR-02/03/04.md`, `03-Design/ADR/ADR-ALT-*.md`, `03-Design/ADR/ADR-BOOKING-*.md` — **some content in these documents is outdated compared to the current code**, see §6 "Differences from Reference Documents" |
| **Diagram convention**             | PlantUML (UML 2.5.1), following the format of`03-Design/Report4_SDD_Section3_DetailedDesign.md` §3.2 (Class Diagram → Class Specifications → Sequence Diagram)                                                                                                                                 |
| **Date created**                   | 2026-07-20                                                                                                                                                                                                                                                                                          |
| **Author**                         | Claude (AI-assisted), compiled directly from the source code                                                                                                                                                                                                                                        |

> **Important methodology note:** This document was rebuilt **from the actual code**, not from the original specification — because branch `feature/tourprep_management` has had many changes (booking↔operation plan mapping, contract pre-sign review, contract template versioned clauses...) that are not yet fully reflected in `04-Implement/booking/*`. Every class, method, transition, and error code below is extracted directly from `05-Development`; references to `04-Implement`/ADR are used only to explain *design intent*, not to infer actual behavior.

---

## 0. Table of Contents

1. Overview & Bounded Context
2. Detailed Design
   - 2.1 Booking & Proposal (Negotiation Pipeline)
     - 2.1.1 Class Diagram
     - 2.1.2 Class Specifications
     - 2.1.3 Booking Status State Machine
     - 2.1.4 Sequence Diagrams (SD-BKG-01 → 05, 09)
   - 2.2 Contract & Template (Signing Pipeline)
     - 2.2.1 Class Diagram
     - 2.2.2 Class Specifications
     - 2.2.3 Sequence Diagrams (SD-BKG-06 → 08)
3. Enumerations
4. API Specification
5. Error Codes
6. Differences from Reference Documents (04-Implement, ADR)
7. Reference Documents

---

## 1. Overview & Bounded Context

Root package: `com.ventourkids.features.booking` (`controller/`, `service/`, `entity/`, `repository/`, `dto/`). Error code prefix: `BKG_`.

**Business lifecycle (actual, in code):**

```
Booking Request (created by School Rep / Sales)
  → Sales claims it (or is auto-assigned via round-robin)
  → Sales drafts a Proposal (BookingVersion)
  → School Rep accepts/rejects (ONLINE) OR Sales records the decision (OFFLINE)
  → Sales creates a Contract (from a template or self-authored content)
  → Submit for review → (auto-approve OR Tour Manager reviews the content)
  → Attach the signed file (SIGNED)
  → Finalize → Booking = CONFIRMED → seed the Operation Plan (checkpoints + vehicles)
```

There are **two channels (`BookingChannel`)**:

- **ONLINE**: the School Representative operates directly through the system (creates the booking, accepts/rejects the proposal).
- **OFFLINE**: the school does not use the system — Sales Staff acts entirely on its behalf; **signing the contract replaces the proposal-acceptance step** (`ProposalDecisionSource.CONTRACT_SIGNED`, see SD-BKG-08). This is the realization of `ADR-ALT-01` + `ADR-ALT-02` (even though both ADRs still show status `Proposed` — the code already implements them).

**Actor & role** (`BookingActor`/`BookingActorResolver`, `controller/BookingActor.java`, `controller/BookingActorResolver.java`):

- `SCHOOL_REPRESENTATIVE` — profile via `SchoolRepresentativeProfileRepository`
- `SALES_STAFF` — profile via `SalesStaffProfileRepository`
- `TOUR_MANAGER` — profile via `TourManagerProfileRepository`
- The actor/profile is **always resolved from `Authentication` (JWT SecurityContext)**, never from the request body — if a role is present in the JWT but has no matching profile in the DB → `BKG_PROFILE_NOT_FOUND` (409), avoiding an NPE propagating downstream.

**Note on the document's structure:** Section 2 (Detailed Design) is split into **2 groups** along a boundary that already exists in the code, not an arbitrary split just to shrink the class diagram:

- **2.1 Booking & Proposal** — `Booking` + `BookingVersion` share **one** state machine (`BookingStateMachine`). `BookingVersion` is NOT broken out into its own group because it is a cascaded child aggregate of `Booking` (`cascade=ALL, orphanRemoval=true`), and `BookingVersionServiceImpl` itself is where `BookingStateMachine` is called directly to transition the parent `Booking`'s status — it has no independent lifecycle.
- **2.2 Contract & Template** — `Contract` has a state machine that is **fully independent** of `Booking.status` (`ADR-ALT-02`: `DRAFT → PENDING_REVIEW → APPROVED_FOR_SIGNING → SIGNED`), its own controller (`ContractController`), and pulls in its own template/clause subsystem (`ContractTemplate`, `ContractTemplateClause`). This is a boundary that genuinely exists in the code.

The two groups are connected only by a single foreign key (`Contract.bookingVersion`) and a single downstream call (`ContractServiceImpl` → `OperationPlanService` on finalize) — drawn as a dashed cross-reference between the two class diagrams instead of being merged into one picture.

---

## 2. Detailed Design

> **Relationship notation legend** (cross-checked directly against the JPA annotations in `05-Development`, not guessed):
>
> - `◁┄┄` (`<|..`, hollow triangle + dashed line) = **Realization** — an Impl class implements an interface (e.g. `BookingService <|.. BookingServiceImpl`).
> - `◆──` (`*--`, filled diamond) = **Composition** — used only where the parent entity has `@OneToMany(cascade=ALL, orphanRemoval=true)`: the child has no independent lifecycle and is deleted along with the parent (e.g. `Booking *-- BookingVersion`).
> - `───▶` (`-->`, plain arrow) = **One-directional association** — only a `@ManyToOne` from the child pointing back to the parent exists; the parent has NO corresponding collection field, so no diamond is used (e.g. `Transaction --> Contract`).
> - **Aggregation** (`o--`, hollow diamond) is not used anywhere in the two diagrams below — every one-to-many relationship in the `booking` package is either a composition (has cascade) or a plain one-directional association (no collection field on the parent side); there is no case of "shared ownership, child can exist independently" that genuinely qualifies as aggregation.

### 2.1 Booking & Proposal (Negotiation Pipeline)

#### 2.1.1 Class Diagram

**Figure 1: Class Diagram — Booking & Proposal (Negotiation Pipeline)**

```plantuml
@startuml MF02_Booking_ClassDiagram
skinparam classAttributeIconSize 0
skinparam classFontSize 11
skinparam classBackgroundColor #EBF5EB
skinparam classBorderColor #27AE60
skinparam arrowColor #27AE60
skinparam linetype ortho
skinparam nodesep 25
skinparam ranksep 45
hide empty members

top to bottom direction

title Booking Feature (MF02) — 2.1 Booking & Proposal (Negotiation Pipeline)

package "controller" {
  class BookingActor <<record>> {
    + accountId: UUID
    + roles: Set<String>
    + profileId: UUID
    + primaryBookingRole(): String
  }
  class BookingActorResolver <<Component>> {
    + resolve(auth: Authentication): BookingActor
  }
  class BookingController <<Controller>> {
    + create(req: CreateBookingRequest): BookingResponse
    + findAll(): List<BookingResponse>
    + findById(id: UUID): BookingResponse
    + findHistory(id: UUID): List<BookingStatusHistoryResponse>
    + claim(id: UUID): BookingResponse
    + decline(id: UUID): BookingResponse
    + recordRejection(id: UUID, req: RecordRejectionRequest): BookingResponse
    + cancel(id: UUID, req: CancelRequest): BookingResponse
  }
  class BookingVersionController <<Controller>> {
    + findActiveOrLatest(bookingId: UUID): BookingVersionResponse
    + findAllVersions(bookingId: UUID): List<BookingVersionResponse>
    + getProposalTemplate(bookingId: UUID): ProposalTemplateResponse
    + createProposal(bookingId: UUID, req: CreateProposalRequest): BookingVersionResponse
    + accept(id: UUID): BookingVersionResponse
    + reject(id: UUID, req: RejectRequest): BookingVersionResponse
  }
}

package "service" {
  interface BookingService
  class BookingServiceImpl <<Service>> {
    - bookingRepository: BookingRepository
    - bookingVersionRepository: BookingVersionRepository
    - bookingStatusHistoryRepository: BookingStatusHistoryRepository
    - bookingItineraryItemRepository: BookingItineraryItemRepository
    - bookingStateMachine: BookingStateMachine
    - tourPackageRepository: "TourPackageRepository <<external>>"
    - schoolRepresentativeProfileRepository: "SchoolRepresentativeProfileRepository <<external>>"
    - salesStaffProfileRepository: "SalesStaffProfileRepository <<external>>"
  }
  BookingService <|.. BookingServiceImpl

  interface BookingStateMachine {
    + transition(booking, event, actorRoles, actorAccountId, reason): void
  }
  class BookingStateMachineImpl <<Service>> {
    - bookingStatusHistoryRepository: BookingStatusHistoryRepository
    - RULES: List<TransitionRule>
  }
  BookingStateMachine <|.. BookingStateMachineImpl

  enum BookingTransitionEvent {
    SUBMIT
    CLAIM
    PROPOSAL_CREATED
    PROPOSAL_ACCEPTED
    PROPOSAL_REJECTED
    PROPOSAL_EXPIRED
    CONTRACT_UPLOADED
    CONTRACT_APPROVED
    CONTRACT_REJECTED
    TOUR_CONFIRMED
    TOUR_STARTED
    TOUR_COMPLETED
    CANCEL
  }

  interface BookingVersionService
  class BookingVersionServiceImpl <<Service>> {
    - bookingRepository: BookingRepository
    - bookingVersionRepository: BookingVersionRepository
    - bookingVersionVehicleRepository: BookingVersionVehicleRepository
    - bookingItineraryItemRepository: BookingItineraryItemRepository
    - bookingStateMachine: BookingStateMachine
    - tourPackageRepository: "TourPackageRepository <<external>>"
    - tourPackageItineraryItemRepository: "TourPackageItineraryItemRepository <<external>>"
    - activityRepository: "ActivityRepository <<external>>"
    - schoolRepresentativeProfileRepository: "SchoolRepresentativeProfileRepository <<external>>"
  }
  BookingVersionService <|.. BookingVersionServiceImpl

  class SchoolTourRequestSummaryService <<Service>> {
    + summarizeForAccount(accountId): Optional<SchoolTourRequestSummary>
  }
}

package "repository" {
  interface BookingRepository
  interface BookingVersionRepository
  interface BookingItineraryItemRepository
  interface BookingStatusHistoryRepository
  interface BookingVersionVehicleRepository
}

package "entity" {
  class Booking <<Entity>> {
    - id: UUID
    - schoolRepresentativeProfileId: UUID
    - schoolId: UUID
    - academicYear: String
    - tourRequestId: UUID
    - tourPackageId: UUID
    - salesStaffProfileId: UUID
    - status: BookingStatus
    - channel: BookingChannel
    - expectedStudentCount: int
    - targetGrade: String
    - desiredTourDate: LocalDate
    - specialRequirements: String
    - confirmedByProfileId: UUID
    - confirmedAt: Instant
    - version: long
    - createdAt: Instant
    - updatedAt: Instant
  }
  enum BookingStatus {
    DRAFT
    PENDING
    IN_CONSULTATION
    PROPOSAL_SENT
    ACCEPTED
    CONTRACT_UPLOADED
    CONTRACT_APPROVED
    CONFIRMED
    ONGOING
    CANCELLED
    COMPLETED
  }
  enum BookingChannel {
    ONLINE
    OFFLINE
  }
  class BookingVersion <<Entity>> {
    - id: UUID
    - versionNo: int
    - representativeFullName: String
    - representativeGender: String
    - positionTitle: String
    - numberOfStudents: int
    - numberOfTourGuides: int
    - numberOfTrackers: int
    - numberOfVehicles: int @Deprecated
    - vehicleType: String @Deprecated
    - pricePerStudent: BigDecimal
    - depositPercent: BigDecimal
    - depositAmount: BigDecimal
    - otherInfo: String
    - status: BookingVersionStatus
    - decisionSource: ProposalDecisionSource
    - decisionNote: String
    - decidedAt: Instant
  }
  enum BookingVersionStatus {
    SENT
    ACCEPTED
    VOID
  }
  enum ProposalDecisionSource {
    SCHOOL_ONLINE
    SALES_RECORDED
    CONTRACT_SIGNED
  }
  class BookingItineraryItem <<Entity>> {
    - id: UUID
    - startDatetime: Instant
    - kind: ActivityKind
    - activityId: UUID
    - title: String
    - description: String
    - sortOrder: int
  }
  class BookingAdditionalItem <<Entity>> {
    - id: UUID
    - name: String
    - quantity: int
    - unitPrice: BigDecimal
  }
  class BookingVersionVehicle <<Entity>> {
    - id: UUID
    - vehicleType: String
    - quantity: int
    - note: String
    - sortOrder: int
  }
  class BookingStatusHistory <<Entity>> {
    - id: UUID
    - fromStatus: BookingStatus
    - toStatus: BookingStatus
    - actorAccountId: UUID
    - reason: String
    - occurredAt: Instant
  }
}

class Contract <<Entity>> #line.dashed {
  (see 2.2.1 Contract & Template)
}

' --- Layout hint (forces vertical stacking, not a business relationship) ---
controller -[hidden]d- service
service -[hidden]d- repository
repository -[hidden]d- entity

BookingController --> BookingActorResolver
BookingVersionController --> BookingActorResolver
BookingController --> BookingService
BookingVersionController --> BookingVersionService

BookingServiceImpl --> BookingStateMachine
BookingVersionServiceImpl --> BookingStateMachine
BookingServiceImpl --> BookingRepository
BookingServiceImpl --> BookingStatusHistoryRepository
BookingServiceImpl --> BookingItineraryItemRepository
BookingVersionServiceImpl --> BookingVersionRepository
BookingVersionServiceImpl --> BookingItineraryItemRepository
BookingVersionServiceImpl --> BookingVersionVehicleRepository
SchoolTourRequestSummaryService --> BookingRepository

BookingServiceImpl ..> "TourPackageRepository <<external>>" : validateTourPackage()\n(tourpackage module)
BookingServiceImpl ..> "SchoolRepresentativeProfileRepository <<external>>" : (identity module)
BookingServiceImpl ..> "SalesStaffProfileRepository <<external>>" : nextSalesStaffRoundRobin()/\nnextSalesStaffAfter()\n(identity module)
BookingVersionServiceImpl ..> "TourPackageRepository <<external>>" : (tourpackage module)
BookingVersionServiceImpl ..> "TourPackageItineraryItemRepository <<external>>" : getProposalTemplate()\n(tourpackage module)
BookingVersionServiceImpl ..> "ActivityRepository <<external>>" : validateActivity()\n(tourpackage module)
BookingVersionServiceImpl ..> "SchoolRepresentativeProfileRepository <<external>>" : (identity module)

Booking "1" *-- "*" BookingVersion : versions\n(cascade=ALL, orphanRemoval — composition)
BookingVersion "1" *-- "*" BookingItineraryItem : itineraryItems\n(cascade=ALL, orphanRemoval — composition)
BookingVersion "1" *-- "*" BookingAdditionalItem : additionalItems\n(cascade=ALL, orphanRemoval — composition)
BookingVersion "1" *-- "*" BookingVersionVehicle : vehicles\n(cascade=ALL, orphanRemoval — composition)
Booking "1" --> "*" BookingStatusHistory : history\n(FK only, one-directional from History,\nBooking has NO @OneToMany — plain association)
BookingVersion "1" *-- "*" Contract : contracts\n(cascade=ALL, orphanRemoval — composition,\nsee details in 2.2.1)

Booking .. BookingStatus
Booking .. BookingChannel
BookingVersion .. BookingVersionStatus
BookingVersion .. ProposalDecisionSource

note right of Booking
  BR-49: Sales may only act on a booking assigned
  to them — there is NO shared "unclaimed" queue
  (findAll() for SALES_STAFF only returns bookings
  already owned by that Sales Staff).
  salesStaffProfileId is assigned round-robin at
  creation time when a School Rep creates a booking
  themselves (ONLINE); a Sales Staff who creates a
  booking (either channel) becomes the owner directly.
end note

note right of BookingVersion
  BR-112: status=ACCEPTED is immutable.
  BR-10: at most 1 version with status=SENT per Booking.
  PICKUP/DROPOFF are always injected into
  itineraryItems (school anchor, ADR-BOOKING
  student-pickup-dropoff-and-school-anchor).
end note

@enduml
```

#### 2.1.2 Class Specifications

| Class                               | Responsibility                                                                                                                                                                                                                                                  |
| ----------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `BookingActorResolver`            | Resolves a`BookingActor` (accountId, roles, profileId) from the JWT `SecurityContext`; throws `BKG_PROFILE_NOT_FOUND` if the role/profile is out of sync (inconsistent identity data). Shared by both 2.1 and 2.2 (`ContractController` also calls it). |
| `BookingServiceImpl`              | CRUD for Booking, round-robin Sales assignment, claim/decline, recording a rejection (OFFLINE), cancel, ownership checks (BR-49). Every status change is delegated to`BookingStateMachine`.                                                                   |
| `BookingStateMachineImpl`         | The single source of truth for`Booking.status` — a fixed `RULES` table (from, event, to, allowedRoles); every transition writes a `BookingStatusHistory` record (BR-118).                                                                                |
| `BookingVersionServiceImpl`       | Creates/drafts a Proposal (`BookingVersion`) — snapshots the representative's info, injects PICKUP/DROPOFF, validates activities, computes the deposit; School Rep accept/reject.                                                                            |
| `SchoolTourRequestSummaryService` | Aggregates booking counts per`BookingStatus` for a school (School Rep dashboard).                                                                                                                                                                             |

#### 2.1.3 Booking Status State Machine

Source: `BookingStateMachineImpl.RULES` (`05-Development/.../service/BookingStateMachineImpl.java`) — full table, in declaration order:

| From                              | Event             | To                | Allowed Roles                                                                          |
| --------------------------------- | ----------------- | ----------------- | -------------------------------------------------------------------------------------- |
| DRAFT                             | SUBMIT            | PENDING           | SCHOOL_REPRESENTATIVE, SALES_STAFF                                                     |
| PENDING                           | CLAIM             | IN_CONSULTATION   | SALES_STAFF                                                                            |
| IN_CONSULTATION                   | PROPOSAL_CREATED  | PROPOSAL_SENT     | SALES_STAFF                                                                            |
| PROPOSAL_SENT                     | PROPOSAL_ACCEPTED | ACCEPTED          | SCHOOL_REPRESENTATIVE, SALES_STAFF                                                     |
| PROPOSAL_SENT                     | PROPOSAL_REJECTED | IN_CONSULTATION   | SCHOOL_REPRESENTATIVE, SALES_STAFF                                                     |
| PROPOSAL_SENT                     | PROPOSAL_EXPIRED  | IN_CONSULTATION   | SYSTEM                                                                                 |
| ACCEPTED                          | CONTRACT_UPLOADED | CONTRACT_UPLOADED | SALES_STAFF*(rule exists, no call site — §6)*                                        |
| CONTRACT_UPLOADED                 | CONTRACT_APPROVED | CONTRACT_APPROVED | TOUR_MANAGER*(rule exists, no call site — §6)*                                       |
| CONTRACT_UPLOADED                 | CONTRACT_REJECTED | ACCEPTED          | TOUR_MANAGER*(rule exists, no call site — §6)*                                       |
| CONTRACT_APPROVED                 | TOUR_CONFIRMED    | CONFIRMED         | TOUR_MANAGER*(rule exists, no call site — §6)*                                       |
| ACCEPTED                          | TOUR_CONFIRMED    | CONFIRMED         | SALES_STAFF*(the path actually used —`ContractServiceImpl.finalizeSignedContract`)* |
| CONFIRMED                         | TOUR_STARTED      | ONGOING           | SYSTEM*(synced from Operation Plan READY→IN_PROGRESS)*                                |
| ONGOING                           | TOUR_COMPLETED    | COMPLETED         | SYSTEM*(synced from Operation Plan IN_PROGRESS→COMPLETED)*                            |
| DRAFT / PENDING / IN_CONSULTATION | CANCEL            | CANCELLED         | SCHOOL_REPRESENTATIVE, SALES_STAFF, TOUR_MANAGER                                       |

**Figure 3: Booking Status State Machine (actual execution path in the code)**

```plantuml
@startuml Booking_StateMachine_Actual
skinparam backgroundColor #FAFAFA
skinparam StateBackgroundColor #D5E8F0
skinparam StateBorderColor #2E75B6

title MF02 - Booking Status State Machine (actual execution path in the code)

[*] --> DRAFT : SchoolRep/Sales creates it (create())
DRAFT --> PENDING : SUBMIT (immediately inside create(), same transaction)
PENDING --> IN_CONSULTATION : CLAIM (Sales claim() or\nimplicitly when a Proposal is created from PENDING)
IN_CONSULTATION --> PROPOSAL_SENT : PROPOSAL_CREATED (createProposal())
PROPOSAL_SENT --> ACCEPTED : PROPOSAL_ACCEPTED\n(ONLINE: accept() | OFFLINE: finalizeSignedContract())
PROPOSAL_SENT --> IN_CONSULTATION : PROPOSAL_REJECTED\n(ONLINE: reject() | OFFLINE: recordRejection())
ACCEPTED --> CONFIRMED : TOUR_CONFIRMED (finalizeSignedContract(), actor SALES_STAFF)
CONFIRMED --> ONGOING : TOUR_STARTED (SYSTEM, from Operation Plan)
ONGOING --> COMPLETED : TOUR_COMPLETED (SYSTEM, from Operation Plan)

DRAFT --> CANCELLED : CANCEL
PENDING --> CANCELLED : CANCEL
IN_CONSULTATION --> CANCELLED : CANCEL

note right of ACCEPTED
  There is NO CANCEL transition from ACCEPTED
  onward in the current RULES — once a proposal
  has been accepted, the booking cannot be
  cancelled via BookingService.cancel(). This
  should be confirmed with the BA as intended
  behavior.
end note

note right of CONFIRMED
  BR-30: operationPlanService
  .ensureForConfirmedBooking() runs IMMEDIATELY
  inside finalizeSignedContract(), before
  CONFIRMED is committed externally.
end note

note left of PROPOSAL_SENT
  BR-10: at most 1 BookingVersion.status=SENT
  at a time per Booking.
  BR-112: an ACCEPTED version is immutable.
end note

@enduml
```

> **CONTRACT_UPLOADED / CONTRACT_APPROVED** (2 statuses in `BookingStatus` plus 3 corresponding events in `BookingTransitionEvent`) still exist in the enum and in `RULES`, but **no code anywhere in `ContractServiceImpl`/`BookingServiceImpl` calls `transition(..., CONTRACT_UPLOADED/CONTRACT_APPROVED/CONTRACT_REJECTED, ...)`** — confirmed by grepping the entire `booking` package. The actual contract flow runs entirely on `Contract.status` (independent, see 2.2.3 SD-BKG-06/07/08), and the Booking jumps directly `ACCEPTED → CONFIRMED` once `finalizeSignedContract()` succeeds. This is a dead state, see also §6.

#### 2.1.4 Sequence Diagrams

##### SD-BKG-01 — Create Booking Request (ONLINE channel)

**Figure 4**

```plantuml
@startuml SD_BKG_01_CreateBooking
autonumber
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

title SD-BKG-01: Create Booking Request (School Representative, ONLINE)

actor "School\nRepresentative" as SchoolRep
boundary "Web Portal" as Web
control "BookingController" as C
control "BookingActorResolver" as AR
control "BookingServiceImpl" as S
entity "TourPackageRepository" as PKG
entity "SalesStaffProfileRepository" as SSP
entity "BookingRepository" as R
control "BookingStateMachineImpl" as SM
entity "BookingStatusHistoryRepository" as H
database "PostgreSQL" as DB

SchoolRep -> Web : Fill out the booking creation form
activate Web
Web -> C : POST /api/v1/bookings\n{channel, tourPackageId?, expectedStudentCount, targetGrade,\ndesiredTourDate, specialRequirements, schoolRepresentativeProfileId?}
activate C
C -> AR : resolve(authentication)
activate AR
AR --> C : BookingActor{profileId, roles=[SCHOOL_REPRESENTATIVE]}
deactivate AR
C -> S : create(req, profileId, "SCHOOL_REPRESENTATIVE", accountId)
activate S

alt tourPackageId != null
  S -> PKG : findByIdAndStatus(tourPackageId, PUBLISHED)
  activate PKG
  PKG --> S : TourPackage{minCapacity, maxCapacity}\n(or empty -> PKG_TOURPACKAGE_NOT_FOUND)
  deactivate PKG
  S -> S : validate expectedStudentCount within [min,max]\n(if invalid -> BKG_PACKAGE_CAPACITY_MISMATCH)
end

S -> SSP : findAllByOrderByCreatedAtAscIdAsc()
activate SSP
SSP --> S : List<SalesStaffProfile>\n(empty -> booking stays unassigned)
deactivate SSP
S -> R : countBySalesStaffProfileIdNotNull()
activate R
R --> S : count
deactivate R
S -> S : nextSalesStaffRoundRobin()\n(count % staffCount) -> salesStaffProfileId
S -> R : save(Booking{status=DRAFT, channel=ONLINE, salesStaffProfileId, ...})
activate R
R -> DB : INSERT INTO bookings
activate DB
DB --> R : ok
deactivate DB
deactivate R
S -> SM : transition(booking, SUBMIT, ["SCHOOL_REPRESENTATIVE"], accountId, null)
activate SM
SM -> SM : look up TransitionRule(DRAFT, SUBMIT) -> PENDING\ncheck that the role is allowed
SM -> R : booking.status = PENDING (dirty checking)
activate R
deactivate R
SM -> H : save(BookingStatusHistory{DRAFT->PENDING, accountId})
activate H
H -> DB : INSERT INTO booking_status_history
activate DB
DB --> H : ok
deactivate DB
deactivate H
deactivate SM
S --> C : BookingResponse{status=PENDING, salesStaffProfileId,...}
deactivate S
C --> Web : HTTP 201 Created
deactivate C
Web --> SchoolRep : Show confirmation
deactivate Web

note over S
  Branch is keyed on actorRole, NOT on channel:
  - actorRole == SALES_STAFF (any channel) -> the creating
    Sales becomes the owner directly, round-robin is skipped
  - channel == OFFLINE additionally requires actor role
    SALES_STAFF (BKG_ACCESS_DENIED otherwise) and a
    schoolRepresentativeProfileId in the request
    (BKG_CONTACT_REQUIRED if missing)
end note

@enduml
```

##### SD-BKG-02 — Sales Staff Views Their Bookings & Decline (`claim()` is API-only, not wired to any UI)

**Figure 5**

```plantuml
@startuml SD_BKG_02_ClaimDecline
autonumber
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

title SD-BKG-02: Sales Staff Views Their Own Bookings & Decline

actor "Sales Staff" as Sales
boundary "Web Portal" as Web
control "BookingController" as C
control "BookingServiceImpl" as S
entity "BookingRepository" as R
control "BookingStateMachineImpl" as SM

Sales -> Web : Open "My Bookings"
activate Web
Web -> C : GET /api/v1/bookings
activate C
C -> S : findAll(profileId, ["SALES_STAFF"])
activate S
S -> R : findBySalesStaffProfileId(profileId)
activate R
note right
  Only bookings already round-robin assigned to ME.
  There is NO shared "unclaimed" pool query anymore —
  every ONLINE booking already has an owner from
  creation time (BR-49, see 2.1.1 note on Booking).
end note
R --> S : List<Booking>
deactivate R
S --> C : List<BookingResponse>
deactivate S
C --> Web : display the list
deactivate C
deactivate Web

note over Sales, SM
  PATCH /api/v1/bookings/{id}/claim (BookingServiceImpl.claim())
  still EXISTS on the backend and is exported as claimBooking()
  in ventourkid-web's bookingApi.js — but grep confirms it is
  NEVER imported/called from any page. There is NO "Claim"
  button anywhere in the current frontend.
  .
  BookingDetailPage.jsx (Sales) has this explicit code comment:
  "Tạo đề xuất từ PENDING = tự nhận booking (bỏ nút 'Nhận xử lý')"
  -> "Creating a proposal from PENDING already self-claims the
  booking (the Claim button was removed)" — i.e. the implicit
  CLAIM transition inside createProposal() (see SD-BKG-03) is
  now the ONLY real way a booking moves PENDING -> IN_CONSULTATION.
  .
  If claim() were ever called directly (script, future UI, etc.),
  note it has NO ownership guard (unlike decline()/recordRejection()):
  it unconditionally overwrites salesStaffProfileId with the
  caller's id before firing the transition.
end note

== Decline (the only booking-ownership action actually exposed in the UI) ==
Sales -> Web : Click "Decline"
activate Web
Web -> C : PATCH /api/v1/bookings/{id}/decline
activate C
C -> S : decline(id, salesProfileId, accountId)
activate S
S -> R : findById(id)
activate R
R --> S : Booking
deactivate R
S -> S : check salesProfileId == booking.salesStaffProfileId\n(else BKG_ACCESS_DENIED)
S -> S : check status == PENDING\n(otherwise -> BKG_INVALID_STATUS_TRANSITION)
S -> S : nextSalesStaffAfter(salesProfileId)\n(BKG_NO_OTHER_SALES if no one else is left)
S -> R : save(booking{salesStaffProfileId = nextSalesId})
activate R
note right: Booking STAYS at PENDING —\nthe state machine is NOT called, only the owner changes.
R --> S : ok
deactivate R
S --> C : BookingResponse{salesStaffProfileId=next}
deactivate S
C --> Web : HTTP 200
deactivate C
deactivate Web

@enduml
```

##### SD-BKG-03 — Sales Staff Drafts a Proposal (BookingVersion)

**Figure 6**

```plantuml
@startuml SD_BKG_03_CreateProposal
autonumber
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

title SD-BKG-03: Create Proposal / Quote (BookingVersion)

actor "Sales Staff" as Sales
boundary "Web Portal" as Web
control "BookingVersionController" as C
control "BookingVersionServiceImpl" as S
entity "TourPackageRepository" as PKG
entity "TourPackageItineraryItemRepository" as TPI
entity "ActivityRepository" as ACT
entity "SchoolRepresentativeProfileRepository" as PROF
entity "BookingVersionRepository" as R
control "BookingStateMachineImpl" as SM

Sales -> Web : Open the proposal drafting screen
activate Web
Web -> C : GET /bookings/{id}/proposal-template
activate C
C -> S : getProposalTemplate(bookingId, salesProfileId)
activate S
S -> S : check actor = assigned sales (BKG_ACCESS_DENIED otherwise)
S -> PKG : findById(tourPackageId)
activate PKG
PKG --> S : TourPackage{pricePerStudent}
deactivate PKG
S -> TPI : findByTourPackage_IdOrderBySortOrderAscStartTimeAsc(tourPackageId)
activate TPI
TPI --> S : default itinerary items
deactivate TPI
S --> C : ProposalTemplateResponse
deactivate S
C --> Web : pre-fill the form
deactivate C
deactivate Web

Sales -> Web : Edit price, deposit, vehicles, itinerary & Submit
activate Web
Web -> C : POST /bookings/{id}/versions\n{pricePerStudent, depositPercent, otherInfo, vehicles[], itineraryItems[]...}
activate C
C -> S : createProposal(bookingId, req, salesProfileId, accountId)
activate S
S -> S : assert actor = sales assigned (BKG_ACCESS_DENIED)
S -> S : assert booking.status ∈ {PENDING, IN_CONSULTATION}\n(BR-08, else BKG_INVALID_STATUS_TRANSITION)
S -> R : findByBooking_IdAndStatus(SENT)
activate R
R --> S : Optional<BookingVersion>
deactivate R
S -> S : assert NO version with status SENT exists (BR-10,\nelse BKG_PROPOSAL_ALREADY_ACTIVE)

alt booking.status == PENDING
  S -> SM : transition(CLAIM) PENDING -> IN_CONSULTATION\n(creating a proposal implicitly means the booking was "claimed")
  activate SM
  SM --> S : ok
  deactivate SM
end

S -> PROF : findById(schoolRepresentativeProfileId)
activate PROF
PROF --> S : profile{fullName, gender, positionTitle}
deactivate PROF
S -> S : snapshot representativeFullName/representativeGender/\npositionTitle (seat+snapshot, frozen at creation time)
S -> S : applyVehicles(req.vehicles or the legacy vehicleType/numberOfVehicles)
S -> S : set pricePerStudent, depositPercent, otherInfo, status=SENT\ncomputeDepositAmount =\npricePerStudent * numberOfStudents * depositPercent/100\n(HALF_UP, 2 decimal places)

loop for each itineraryItem
  alt kind == NORMAL && activityId == null
    S -> S : BKG_PROPOSAL_MISSING_FIELDS
  else kind == NORMAL && activityId present
    S -> ACT : findById(activityId)
    activate ACT
    ACT --> S : Activity{status, destination}
    deactivate ACT
    S -> S : validate ACTIVE + destination ACTIVE\n(PKG_ACTIVITY_NOT_FOUND / PKG_ACTIVITY_NOT_USABLE)
  else PICKUP / DROPOFF / other
    S -> S : no activityId needed
  end
end
S -> S : injectSchoolSlots()\n(add PICKUP 06:30 & DROPOFF 18:00 if not already present — idempotent)

S -> R : save(BookingVersion{versionNo=max+1, status=SENT})
activate R
R --> S : ok
deactivate R
S -> SM : transition(PROPOSAL_CREATED) IN_CONSULTATION -> PROPOSAL_SENT
activate SM
SM --> S : ok
deactivate SM
S --> C : BookingVersionResponse
deactivate S
C --> Web : HTTP 201
deactivate C
Web --> Sales : Proposal sent
deactivate Web

@enduml
```

##### SD-BKG-04 — School Representative Accept / Reject Proposal (ONLINE channel)

**Figure 7**

```plantuml
@startuml SD_BKG_04_AcceptRejectProposal
autonumber
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

title SD-BKG-04: School Rep Accept / Reject Proposal (ONLINE only)

actor "School\nRepresentative" as SchoolRep
boundary "Web Portal" as Web
control "BookingVersionController" as C
control "BookingVersionServiceImpl" as S
entity "BookingVersionRepository" as R
control "BookingStateMachineImpl" as SM

SchoolRep -> Web : View the proposal (PROPOSAL_SENT)
activate Web

alt Accept
  Web -> C : PATCH /booking-versions/{id}/accept
  activate C
  C -> S : accept(versionId, schoolRepProfileId, accountId)
  activate S
  S -> R : findById(versionId)
  activate R
  R --> S : BookingVersion
  deactivate R
  S -> S : assertCanView(booking, profileId, {"SCHOOL_REPRESENTATIVE"})\n(same school or the owner; role set is HARDCODED here,\nso TM/Admin can never reach this check anyway — the\ncontroller already gates both endpoints to SCHOOL_REPRESENTATIVE;\notherwise -> BKG_ACCESS_DENIED, NO mutation happens beforehand)
  S -> S : assertMutable: status == SENT\n(else BKG_PROPOSAL_NOT_MUTABLE, BR-112)
  S -> R : version.status = ACCEPTED\ndecisionSource = SCHOOL_ONLINE, decidedAt = now()
  activate R
  deactivate R
  S -> SM : transition(PROPOSAL_ACCEPTED) PROPOSAL_SENT -> ACCEPTED
  activate SM
  SM --> S : ok
  deactivate SM
  S --> C : BookingVersionResponse{status=ACCEPTED}
  deactivate S
  C --> Web : HTTP 200
  deactivate C
else Reject
  Web -> C : PATCH /booking-versions/{id}/reject {reason}
  activate C
  C -> S : reject(versionId, reason, schoolRepProfileId, accountId)
  activate S
  S -> R : findById(versionId)
  activate R
  R --> S : BookingVersion
  deactivate R
  S -> S : assertCanView + assertMutable (as above)
  S -> R : version.status = VOID\ndecisionSource = SCHOOL_ONLINE, decisionNote = reason
  activate R
  deactivate R
  S -> SM : transition(PROPOSAL_REJECTED) PROPOSAL_SENT -> IN_CONSULTATION
  activate SM
  SM --> S : ok
  deactivate SM
  S --> C : BookingVersionResponse{status=VOID}
  deactivate S
  C --> Web : HTTP 200
  deactivate C
  note right: Booking returns to IN_CONSULTATION —\nSales drafts a new version (versionNo+1).
end
deactivate Web

@enduml
```

##### SD-BKG-05 — OFFLINE Channel: Sales Records the School's Decision

**Figure 8**

```plantuml
@startuml SD_BKG_05_RecordRejection
autonumber
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

title SD-BKG-05: OFFLINE — Sales Records School's Rejection

actor "Sales Staff" as Sales
boundary "Web Portal" as Web
control "BookingController" as C
control "BookingServiceImpl" as S
entity "BookingVersionRepository" as VR
control "BookingStateMachineImpl" as SM

note over Sales, SM
  The OFFLINE channel has no School Rep using the system, so
  PATCH /booking-versions/{id}/accept|reject CANNOT be called
  (both endpoints require role SCHOOL_REPRESENTATIVE).
  - OFFLINE "acceptance" = signing the contract, see SD-BKG-08.
  - OFFLINE "rejection" = Sales records it manually here.
end note

Sales -> Web : The school rejects by phone/email\nSales records the reason
activate Web
Web -> C : PATCH /api/v1/bookings/{id}/record-rejection {reason}
activate C
C -> S : recordRejection(id, reason, salesProfileId, accountId)
activate S
S -> S : reason is required (BKG_REASON_REQUIRED if blank)
S -> S : booking.channel == OFFLINE\n(else BKG_CHANNEL_INVALID)
S -> S : actor = assigned sales (BKG_ACCESS_DENIED otherwise)
S -> VR : findByBooking_IdAndStatus(SENT)
activate VR
VR --> S : BookingVersion (BKG_VERSION_NOT_FOUND if none exists)
deactivate VR
S -> VR : version.status = VOID\ndecisionSource = SALES_RECORDED, decisionNote = reason
activate VR
deactivate VR
S -> SM : transition(PROPOSAL_REJECTED) PROPOSAL_SENT -> IN_CONSULTATION
activate SM
SM --> S : ok
deactivate SM
S --> C : BookingResponse
deactivate S
C --> Web : HTTP 200
deactivate C
deactivate Web

@enduml
```

##### SD-BKG-09 — Cancel Booking

**Figure 9**

```plantuml
@startuml SD_BKG_09_CancelBooking
autonumber
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

title SD-BKG-09: Cancel Booking

actor "SchoolRep / Sales / TourManager" as Actor
boundary "Web Portal" as Web
control "BookingController" as C
control "BookingServiceImpl" as S
control "BookingStateMachineImpl" as SM

Actor -> Web : Click "Cancel Booking" + reason (optional)
activate Web
Web -> C : PATCH /api/v1/bookings/{id}/cancel {reason?}
activate C
C -> S : cancel(id, reason, actorRoles, accountId)
activate S
S -> S : getOrThrow(id) (BKG_BOOKING_NOT_FOUND)
S -> SM : transition(booking, CANCEL, actorRoles, accountId, reason)
activate SM
SM -> SM : look up TransitionRule(current, CANCEL)\nonly exists for DRAFT/PENDING/IN_CONSULTATION
alt current ∈ {DRAFT, PENDING, IN_CONSULTATION}
  SM -> SM : status = CANCELLED + write BookingStatusHistory
  SM --> S : ok
  deactivate SM
  S --> C : BookingResponse{status=CANCELLED}
  deactivate S
  C --> Web : HTTP 200
  deactivate C
else current ∈ {ACCEPTED, CONFIRMED, ONGOING, ...}
  SM --> S : throw BKG_INVALID_STATUS_TRANSITION (409)
  deactivate SM
  S --> C : error
  deactivate S
  C --> Web : HTTP 409
  deactivate C
  note right: There is NO way to cancel a booking\nonce the proposal has been ACCEPTED — see §6.
end
deactivate Web

@enduml
```

---

### 2.2 Contract & Template (Signing Pipeline)

#### 2.2.1 Class Diagram

**Figure 2: Class Diagram — Contract & Template (Signing Pipeline)**

```plantuml
@startuml MF02_Contract_ClassDiagram
skinparam classAttributeIconSize 0
skinparam classFontSize 11
skinparam classBackgroundColor #EAF1FB
skinparam classBorderColor #2E75B6
skinparam arrowColor #2E75B6
skinparam linetype ortho
skinparam nodesep 25
skinparam ranksep 45
hide empty members

top to bottom direction

title Booking Feature (MF02) — 2.2 Contract & Template (Signing Pipeline)

package "controller" {
  class ContractController <<Controller>> {
    + createDraft(bookingVersionId: UUID, req: CreateContractRequest): ContractResponse
    + attachSignedFile(id: UUID, file: MultipartFile): ContractResponse
    + submitReview(id: UUID): ContractResponse
    + finalizeSignedContract(id: UUID): ContractResponse
    + updateClauses(id: UUID, req: UpdateContractClausesRequest): ContractResponse
    + approve(id: UUID): ContractResponse
    + reject(id: UUID, req: RejectRequest): ContractResponse
    + findByStatus(status: ContractStatus): List<ContractResponse>
    + export(id: UUID): byte[]
    + findById(id: UUID): ContractResponse
    + findActiveByBookingVersion(bookingVersionId: UUID): ContractResponse
  }
}

package "service" {
  interface ContractService
  class ContractServiceImpl <<Service>> {
    - contractRepository: ContractRepository
    - contractTemplateRepository: ContractTemplateRepository
    - bookingRepository: BookingRepository
    - bookingVersionRepository: BookingVersionRepository
    - bookingStateMachine: BookingStateMachine
    - contractTemplateService: ContractTemplateService
    - contractExportService: ContractExportService
    - contractStorageService: ContractStorageService
    - operationPlanService: "OperationPlanService <<external>>"
    - schoolRepresentativeProfileRepository: "SchoolRepresentativeProfileRepository <<external>>"
    - reviewThreshold: BigDecimal = 100000000
    - ACTIVE_STATUSES: List<ContractStatus>
  }
  ContractService <|.. ContractServiceImpl

  class ContractTemplateService <<Service>> {
    - contractTemplateRepository: ContractTemplateRepository
    - contractTemplateClauseRepository: ContractTemplateClauseRepository
    - bookingItineraryItemRepository: BookingItineraryItemRepository
    - bookingVersionVehicleRepository: BookingVersionVehicleRepository
    - activityRepository: "ActivityRepository <<external>>"
    - schoolRepresentativeProfileRepository: "SchoolRepresentativeProfileRepository <<external>>"
    + getActiveTemplateOrThrow(): ContractTemplate
    + getClauses(templateId: UUID): List<ContractTemplateClause>
    + snapshotClauses(template): List<ContractClauseSnapshot>
    + resolveVariables(version): Map<String,String>
    + renderPlainText(clauses, variables): String
    + resolvePlaceholders(text, variables): String {static}
    + assertPlaceholdersKnown(clauses): void
  }
  class ContractTemplateSeeder <<ApplicationRunner>>
  class ContractExportService <<Service>> {
    + renderDoc(contract): byte[]
  }
  interface ContractStorageService {
    + uploadSignedContract(file): DocumentMetadata
    + generatePresignedGetUrl(documentId): String
  }
  class AwsS3ContractStorageService <<Service>>
  ContractStorageService <|.. AwsS3ContractStorageService
}

package "repository" {
  interface ContractRepository
  interface ContractTemplateRepository
  interface ContractTemplateClauseRepository
}

package "entity" {
  class Contract <<Entity>> {
    - id: UUID
    - templateVersion: Integer
    - clauses: "List<ContractClauseSnapshot> (jsonb)"
    - variables: "Map<String,String> (jsonb)"
    - content: String
    - signedDocumentId: UUID
    - status: ContractStatus
    - rejectionReason: String
    - submittedAt: Instant
    - reviewedByTourManagerProfileId: UUID
    - reviewedAt: Instant
  }
  enum ContractStatus {
    DRAFT
    PENDING_REVIEW
    APPROVED_FOR_SIGNING
    SIGNED
    REJECTED
    SUBMITTED
    APPROVED
  }
  class ContractClauseSnapshot <<ValueObject>> {
    - sortOrder: int
    - heading: String
    - body: String
    - editable: boolean
    - required: boolean
  }
  class ContractTemplate <<Entity>> {
    - id: UUID
    - name: String
    - content: String
    - version: int
    - status: ContractTemplateStatus
  }
  enum ContractTemplateStatus {
    DRAFT
    ACTIVE
    RETIRED
  }
  class ContractTemplateClause <<Entity>> {
    - id: UUID
    - sortOrder: int
    - heading: String
    - body: String
    - editable: boolean
    - required: boolean
  }
  class Transaction <<Entity>> {
    - id: UUID
    - amount: BigDecimal
    - type: TransactionType
    - createdAt: Instant
  }
  enum TransactionType {
    DEPOSIT
    BALANCE
    REFUND
  }
}

class BookingVersion <<Entity>> #line.dashed {
  (see 2.1.1 Booking & Proposal)
}
class BookingActorResolver <<Component>> #line.dashed {
  (shared, see 2.1.1)
}
class BookingRepository <<Interface>> #line.dashed {
  (see 2.1.1 Booking & Proposal)
}
class BookingStateMachine <<Interface>> #line.dashed {
  (shared, see 2.1.1 Booking & Proposal)
}
class BookingItineraryItemRepository <<Interface>> #line.dashed {
  (see 2.1.1 Booking & Proposal)
}
class BookingVersionVehicleRepository <<Interface>> #line.dashed {
  (see 2.1.1 Booking & Proposal)
}

' --- Layout hint (forces vertical stacking, not a business relationship) ---
controller -[hidden]d- service
service -[hidden]d- repository
repository -[hidden]d- entity

ContractController --> BookingActorResolver
ContractController --> ContractService
ContractServiceImpl --> ContractRepository
ContractServiceImpl --> ContractTemplateRepository
ContractServiceImpl --> BookingRepository
ContractServiceImpl --> BookingStateMachine
ContractServiceImpl --> ContractTemplateService
ContractServiceImpl --> ContractExportService
ContractServiceImpl --> ContractStorageService
ContractServiceImpl ..> "SchoolRepresentativeProfileRepository <<external>>" : (identity module)
ContractTemplateService --> ContractTemplateRepository
ContractTemplateService --> ContractTemplateClauseRepository
ContractTemplateService --> BookingItineraryItemRepository
ContractTemplateService --> BookingVersionVehicleRepository
ContractTemplateService ..> "ActivityRepository <<external>>" : (tourpackage module)
ContractTemplateService ..> "SchoolRepresentativeProfileRepository <<external>>" : (identity module)
ContractServiceImpl ..> "management.operationplan.OperationPlanService" : ensureForConfirmedBooking()\n(called on finalize — outside the scope of the booking module,\nsee 2.2.3 SD-BKG-08)

BookingVersion "1" *-- "*" Contract : contracts\n(cascade=ALL, orphanRemoval — composition)
Transaction "*" --> "1" Contract : FK only, one-directional from Transaction,\nContract has NO @OneToMany — plain association
Contract "*" --> "0..1" ContractTemplate : @ManyToOne — plain association
ContractTemplateClause "*" --> "1" ContractTemplate : FK only, one-directional from Clause,\nTemplate has NO @OneToMany — plain association
Contract "1" *-- "*" ContractClauseSnapshot : clauses\n(embedded jsonb, no independent identity — composition)

Contract .. ContractStatus
ContractTemplate .. ContractTemplateStatus
Transaction .. TransactionType

note right of Contract
  Lifecycle INDEPENDENT of Booking.status
  (ADR-ALT-02): DRAFT -> PENDING_REVIEW
  -> APPROVED_FOR_SIGNING -> SIGNED.
  SUBMITTED/APPROVED: legacy, no longer used.
end note

note bottom of Transaction
  Nearly empty entity — no
  repository/service/controller operates on it yet
  (marked "Preliminary" in the code).
end note

@enduml
```

#### 2.2.2 Class Specifications

| Class                           | Responsibility                                                                                                                                                                                                                                                                                        |
| ------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ContractServiceImpl`         | The independent Contract lifecycle (draft → review → approve → sign → finalize); conditional review routing (BR-ALT-06); on finalize → calls out to`OperationPlanService` (module `management.operationplan`, outside the scope of booking) to create/initialize the Operation Plan (BR-30). |
| `ContractTemplateService`     | Manages the placeholder catalog (16 fixed tokens), snapshots clauses from`ContractTemplate` into `Contract.clauses` (jsonb), resolves variables, and renders the Vietnamese contract text.                                                                                                        |
| `ContractTemplateSeeder`      | An`ApplicationRunner` that seeds one default ACTIVE template (6 clauses) at startup if no ACTIVE template exists yet — **there is currently NO template CRUD API for Admin/Manager** (see §6).                                                                                              |
| `ContractExportService`       | Renders the Contract as a`.doc` file (HTML that opens in Word), falling back to the raw `content` if no `clauses` snapshot exists (self-authored/legacy contracts).                                                                                                                             |
| `AwsS3ContractStorageService` | Uploads the signed contract file to S3, generates a 15-minute presigned GET URL (no static URL is stored, per BR-61).                                                                                                                                                                                 |

#### 2.2.3 Sequence Diagrams

##### SD-BKG-06 — Create Contract Draft & Submit for Review

**Figure 10**

```plantuml
@startuml SD_BKG_06_CreateContractSubmit
autonumber
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

title SD-BKG-06: Create Contract Draft & Submit for Review

actor "Sales Staff" as Sales
boundary "Web Portal" as Web
control "ContractController" as C
control "ContractServiceImpl" as S
control "ContractTemplateService" as TS
entity "ContractTemplateRepository" as TR
entity "ContractRepository" as R

== Create Contract (DRAFT) ==
Sales -> Web : Click "Create Contract" for an ACCEPTED BookingVersion
activate Web
Web -> C : POST /booking-versions/{id}/contracts {contractTemplateId?, content?}
activate C
C -> S : createDraft(bookingVersionId, templateId, content, salesProfileId, accountId)
activate S
S -> R : existsByBookingVersion_IdAndStatusIn(ACTIVE_STATUSES)
activate R
R --> S : boolean
deactivate R
S -> S : if an active contract already exists -> BKG_CONTRACT_ALREADY_ACTIVE

alt content is supplied (self-authored)
  S -> S : contract.content = content (NO clauses snapshot\n=> always requires TM review later)
else contractTemplateId supplied
  S -> TR : findById(contractTemplateId)
  activate TR
  TR --> S : ContractTemplate (BKG_TEMPLATE_NOT_FOUND if absent)
  deactivate TR
  note right: Goes DIRECTLY to ContractTemplateRepository here,\nbypassing ContractTemplateService — only the\n"no id supplied" branch below calls the service.
else no id supplied
  S -> TS : getActiveTemplateOrThrow()
  activate TS
  TS --> S : ContractTemplate (BKG_TEMPLATE_NOT_ACTIVE if none)
  deactivate TS
end
alt a template was resolved (either branch above)
  S -> TS : snapshotClauses(template) + resolveVariables(version)
  activate TS
  TS --> S : List<ContractClauseSnapshot>, Map<variables>
  S -> TS : renderPlainText(clauses, variables)
  TS --> S : content
  deactivate TS
end
S -> R : save(Contract{status=DRAFT, templateVersion, clauses, variables, content})
activate R
R --> S : ok
deactivate R
S --> C : ContractResponse{status=DRAFT}
deactivate S
C --> Web : HTTP 201
deactivate C
deactivate Web

== Submit for review (conditional routing, BR-ALT-06) ==
Sales -> Web : Click "Submit for review"
activate Web
Web -> C : PATCH /contracts/{id}/submit-review
activate C
C -> S : submitReview(contractId, salesProfileId, accountId)
activate S
S -> S : status must be DRAFT (else BKG_CONTRACT_NOT_DRAFT)
S -> S : computeDeviatedIndexes(contract)\n(diff each clause against the original ContractTemplateClause)
S -> S : needsReview = hasDeviatedClauses\n|| totalValue > reviewThreshold (100,000,000 VND)\n|| channel == OFFLINE
S -> S : submittedAt = now() (set unconditionally,\nregardless of which branch below runs)
alt needsReview
  S -> R : status = PENDING_REVIEW
  activate R
  deactivate R
else auto-approve
  S -> R : status = APPROVED_FOR_SIGNING
  activate R
  deactivate R
end
S --> C : ContractResponse
deactivate S
C --> Web : HTTP 200
deactivate C
deactivate Web

@enduml
```

##### SD-BKG-07 — Tour Manager Approves / Rejects Contract Content

**Figure 11**

```plantuml
@startuml SD_BKG_07_ApproveRejectContract
autonumber
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

title SD-BKG-07: Tour Manager Approve / Reject Contract (pre-sign review)

actor "Tour Manager" as TM
boundary "Web Portal" as Web
control "ContractController" as C
control "ContractServiceImpl" as S
entity "ContractRepository" as R

TM -> Web : Open the contract review queue
activate Web
Web -> C : GET /contracts?status=PENDING_REVIEW
activate C
C -> S : findByStatus(PENDING_REVIEW)
activate S
S -> R : findByStatus(PENDING_REVIEW)
activate R
R --> S : List<Contract>
deactivate R
S --> C : List<ContractResponse>
deactivate S
C --> Web : display the queue
deactivate C
deactivate Web

alt Approve
  TM -> Web : Click "Approve"
  activate Web
  Web -> C : PATCH /contracts/{id}/approve
  activate C
  C -> S : approve(contractId, tmProfileId, accountId)
  activate S
  S -> S : status must be PENDING_REVIEW\n(else BKG_CONTRACT_NOT_PENDING_REVIEW)
  S -> R : status = APPROVED_FOR_SIGNING\nreviewedByTourManagerProfileId, reviewedAt = now()
  activate R
  deactivate R
  S --> C : ContractResponse{status=APPROVED_FOR_SIGNING}
  deactivate S
  C --> Web : HTTP 200
  deactivate C
  deactivate Web
else Reject
  TM -> Web : Click "Reject" + reason
  activate Web
  Web -> C : PATCH /contracts/{id}/reject {reason}
  activate C
  C -> S : reject(contractId, reason, tmProfileId, accountId)
  activate S
  S -> S : status must be PENDING_REVIEW
  S -> R : status = DRAFT, rejectionReason = reason\nreviewedByTourManagerProfileId, reviewedAt = now()
  activate R
  deactivate R
  note right: There is NO dead-end REJECTED status —\nthe contract goes back to DRAFT for Sales to fix & resubmit.\nreviewedBy/reviewedAt are stamped the same way as on approve().
  S --> C : ContractResponse{status=DRAFT}
  deactivate S
  C --> Web : HTTP 200
  deactivate C
  deactivate Web
end

@enduml
```

##### SD-BKG-08 — Attach Signed File → Finalize → Confirm Booking → Seed Operation Plan

**Figure 12**

```plantuml
@startuml SD_BKG_08_FinalizeContract
autonumber
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

title SD-BKG-08: Attach Signed File -> Finalize -> Confirm Booking -> Seed Operation Plan

actor "Sales /\nSchool Rep" as Actor
boundary "Web Portal" as Web
control "ContractController" as C
control "ContractServiceImpl" as S
control "AwsS3ContractStorageService" as Storage
control "BookingStateMachineImpl" as SM
control "OperationPlanService" as OPS
database "S3 / PostgreSQL" as DB

== Attach the signed file ==
Actor -> Web : Upload the signed PDF scan (both parties)
activate Web
Web -> C : PATCH /contracts/{id}/signed-file (multipart)
activate C
C -> S : attachSignedFile(contractId, file, profileId, roles, accountId)
activate S
S -> S : access check\nvalidate PDF, <=10MB (else BKG_CONTRACT_INVALID_FILE_TYPE)
S -> S : status must be APPROVED_FOR_SIGNING\n(else BKG_CONTRACT_NOT_APPROVED_FOR_SIGNING)
S -> Storage : uploadSignedContract(file)
activate Storage
Storage -> DB : PUT S3 booking-contracts/{uuid}-{filename}\n+ save DocumentMetadata
activate DB
DB --> Storage : ok
deactivate DB
Storage --> S : DocumentMetadata{id}
deactivate Storage
S -> S : contract.signedDocumentId = doc.id\nstatus = SIGNED
S --> C : ContractResponse{status=SIGNED}
deactivate S
C --> Web : HTTP 200
deactivate C
deactivate Web

== Finalize ==
Actor -> Web : Click "Finalize contract"
activate Web
Web -> C : PATCH /contracts/{id}/finalize
activate C
C -> S : finalizeSignedContract(contractId, salesProfileId, accountId)
activate S
S -> S : status must be SIGNED + signedDocumentId != null\n(else BKG_CONTRACT_NOT_SIGNED)

alt channel == OFFLINE && booking.status == PROPOSAL_SENT
  note right: ADR-ALT-02: signing the contract = accepting the proposal
  S -> S : version.status = ACCEPTED\ndecisionSource = CONTRACT_SIGNED
  S -> SM : transition(PROPOSAL_ACCEPTED) PROPOSAL_SENT -> ACCEPTED
  activate SM
  SM --> S : ok
  deactivate SM
end
S -> SM : transition(TOUR_CONFIRMED) ACCEPTED -> CONFIRMED\n(actor SALES_STAFF)
activate SM
SM --> S : ok (booking.status = CONFIRMED)
deactivate SM

S -> OPS : ensureForConfirmedBooking(bookingId, bookingVersionId)
activate OPS
OPS -> OPS : findByBookingId() or createPlan()\n{status=PENDING_PLANNING, plannedDate=desiredTourDate}
OPS -> OPS : seedCheckpointsIfEmpty()\n(only when NO checkpoint exists yet — idempotent)\nreads BookingItineraryItem ordered by sortOrder\n-> creates OperationCheckpoint{kind,activityId,name,\ndescription,plannedStart,lat/long}
OPS -> OPS : seedVehiclesIfEmpty()\n(only when NO vehicle exists yet — idempotent)\nreads BookingVersionVehicle -> creates N OperationVehicle rows\n(quantity per line, only vehicleType is set)
OPS -> DB : INSERT operation_checkpoints / operation_vehicles
activate DB
DB --> OPS : ok
deactivate DB
OPS --> S : ok
deactivate OPS
S --> C : ContractResponse (booking = CONFIRMED)
deactivate S
C --> Web : HTTP 200
deactivate C
Web --> Actor : Booking confirmed, Operation Plan ready for planning
deactivate Web

@enduml
```

> **Note:** `OperationPlanService` belongs to package `com.ventourkids.management.operationplan` — outside the scope of the Booking module, listed here because it is the **only downstream integration point** (BR-30) and the reason the most recent commit, "booking to operation plan: mapping data and fixing", exists. The seeding is **idempotent per section** (checkpoints and vehicles are each checked for emptiness independently) — it never overwrites data the Operator has already edited by hand.

---

## 3. Enumerations

| Enum                       | Values (in declaration order)                                                                                                                                                                              | Notes                                                                                                                                                                                                  |
| -------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `BookingStatus`          | `DRAFT, PENDING, IN_CONSULTATION, PROPOSAL_SENT, ACCEPTED, CONTRACT_UPLOADED, CONTRACT_APPROVED, CONFIRMED, ONGOING, CANCELLED, COMPLETED`                                                               | `ONGOING`/`COMPLETED` are only set by actor `SYSTEM` (synced back from Operation Plan). `CONTRACT_UPLOADED`/`CONTRACT_APPROVED` **are no longer fired in the actual flow** — see §6. |
| `BookingChannel`         | `ONLINE, OFFLINE`                                                                                                                                                                                        |                                                                                                                                                                                                        |
| `BookingVersionStatus`   | `SENT, ACCEPTED, VOID`                                                                                                                                                                                   |                                                                                                                                                                                                        |
| `ProposalDecisionSource` | `SCHOOL_ONLINE, SALES_RECORDED, CONTRACT_SIGNED`                                                                                                                                                         | Records**who/how** decided the proposal — supports OFFLINE-channel auditing.                                                                                                                    |
| `ContractStatus`         | `DRAFT, PENDING_REVIEW, APPROVED_FOR_SIGNING, SIGNED, REJECTED, SUBMITTED (@Deprecated), APPROVED (@Deprecated)`                                                                                         | `SUBMITTED`/`APPROVED` are legacy states, kept for data-compatibility reasons; the service no longer sets these values.                                                                            |
| `ContractTemplateStatus` | `DRAFT, ACTIVE, RETIRED`                                                                                                                                                                                 |                                                                                                                                                                                                        |
| `TransactionType`        | `DEPOSIT, BALANCE, REFUND`                                                                                                                                                                               | Entity`Transaction` — the code marks it "Preliminary/low confidence"; no service/controller operates on it yet.                                                                                     |
| `BookingTransitionEvent` | `SUBMIT, CLAIM, PROPOSAL_CREATED, PROPOSAL_ACCEPTED, PROPOSAL_REJECTED, PROPOSAL_EXPIRED, CONTRACT_UPLOADED, CONTRACT_APPROVED, CONTRACT_REJECTED, TOUR_CONFIRMED, TOUR_STARTED, TOUR_COMPLETED, CANCEL` | No scheduled job in the current package fires the`PROPOSAL_EXPIRED` event (unlike the `expireProposals()` description in EDS-000 BR-110 — see §6).                                               |

---

## 4. API Specification

### 4.1 `BookingController` — base path `/api/v1/bookings`

| Method + Path                    | Request                  | Response                               | Permission                                                                                                           | Description                             |
| -------------------------------- | ------------------------ | -------------------------------------- | -------------------------------------------------------------------------------------------------------------------- | --------------------------------------- |
| `POST /`                       | `CreateBookingRequest` | `BookingResponse`                    | `SCHOOL_REPRESENTATIVE`, `SALES_STAFF`                                                                           | Create a booking                        |
| `GET /`                        | —                       | `List<BookingResponse>`              | any logged-in role (scope determined by the actor in the service)                                                    | List bookings scoped by role            |
| `GET /{id}`                    | —                       | `BookingResponse`                    | ownership check in the service                                                                                       | Booking detail                          |
| `GET /{id}/history`            | —                       | `List<BookingStatusHistoryResponse>` | ownership check                                                                                                      | Status transition history               |
| `PATCH /{id}/claim`            | —                       | `BookingResponse`                    | `SALES_STAFF`                                                                                                      | Claim a PENDING booking — **exists on the backend but is not called anywhere in the current `ventourkid-web` frontend, see §6.11** |
| `PATCH /{id}/decline`          | —                       | `BookingResponse`                    | `SALES_STAFF`                                                                                                      | Decline → reassign to the next sales   |
| `PATCH /{id}/record-rejection` | `{reason}`             | `BookingResponse`                    | `SALES_STAFF`                                                                                                      | (OFFLINE) Record the school's rejection |
| `PATCH /{id}/cancel`           | `{reason?}`            | `BookingResponse`                    | gated by the state machine (SCHOOL_REPRESENTATIVE/SALES_STAFF/TOUR_MANAGER, only when DRAFT/PENDING/IN_CONSULTATION) | Cancel booking                          |

### 4.2 `BookingVersionController`

| Method + Path                                          | Request                   | Response                         | Permission                | Description                              |
| ------------------------------------------------------ | ------------------------- | -------------------------------- | ------------------------- | ---------------------------------------- |
| `GET /api/v1/bookings/{bookingId}/versions/active`   | —                        | `BookingVersionResponse`       | ownership                 | The SENT version, or the latest one      |
| `GET /api/v1/bookings/{bookingId}/versions`          | —                        | `List<BookingVersionResponse>` | ownership                 | All versions, newest first               |
| `GET /api/v1/bookings/{bookingId}/proposal-template` | —                        | `ProposalTemplateResponse`     | `SALES_STAFF`           | Default suggestions from the TourPackage |
| `POST /api/v1/bookings/{bookingId}/versions`         | `CreateProposalRequest` | `BookingVersionResponse`       | `SALES_STAFF`           | Create a proposal                        |
| `PATCH /api/v1/booking-versions/{id}/accept`         | —                        | `BookingVersionResponse`       | `SCHOOL_REPRESENTATIVE` | Accept the proposal (ONLINE)             |
| `PATCH /api/v1/booking-versions/{id}/reject`         | `{reason}`              | `BookingVersionResponse`       | `SCHOOL_REPRESENTATIVE` | Reject the proposal (ONLINE)             |

### 4.3 `ContractController`

| Method + Path                                            | Request                          | Response                        | Permission                                 | Description                                                   |
| -------------------------------------------------------- | -------------------------------- | ------------------------------- | ------------------------------------------ | ------------------------------------------------------------- |
| `POST /api/v1/booking-versions/{id}/contracts`         | `CreateContractRequest`        | `ContractResponse`            | `SALES_STAFF`                            | Create a DRAFT Contract                                       |
| `PATCH /api/v1/contracts/{id}/signed-file` (multipart) | `file`                         | `ContractResponse`            | `SALES_STAFF`, `SCHOOL_REPRESENTATIVE` | Attach the signed scan                                        |
| `PATCH /api/v1/contracts/{id}/submit-review`           | —                               | `ContractResponse`            | `SALES_STAFF`                            | Submit for review (conditional routing)                       |
| `PATCH /api/v1/contracts/{id}/finalize`                | —                               | `ContractResponse`            | `SALES_STAFF`                            | Finalize → confirm the booking + seed the Operation Plan     |
| `PATCH /api/v1/contracts/{id}/clauses`                 | `UpdateContractClausesRequest` | `ContractResponse`            | `SALES_STAFF`                            | Edit the text of an`editable=true` clause while still DRAFT |
| `PATCH /api/v1/contracts/{id}/approve`                 | —                               | `ContractResponse`            | `TOUR_MANAGER`                           | Approve the content before signing                            |
| `PATCH /api/v1/contracts/{id}/reject`                  | `{reason}`                     | `ContractResponse`            | `TOUR_MANAGER`                           | Reject the content → back to DRAFT                           |
| `GET /api/v1/contracts?status=`                        | query`ContractStatus`          | `List<ContractResponse>`      | `TOUR_MANAGER`                           | Review queue                                                  |
| `GET /api/v1/contracts/{id}/export`                    | —                               | `byte[]` (`.doc`)           | —                                         | Export a Word file                                            |
| `GET /api/v1/contracts/{id}`                           | —                               | `ContractResponse`            | —                                         | Contract detail                                               |
| `GET /api/v1/booking-versions/{id}/contract`           | —                               | `ContractResponse` (nullable) | —                                         | The active Contract for a version                             |

---

## 5. Error Codes

Prefix `BKG_`; format `{success:false, code, message, status, timestamp}` (`GlobalExceptionHandler`/`ErrorResponse` — the convention used system-wide). The table below is extracted **directly** from `throw new AppException(...)` calls in `05-Development` (not from EDS-000 — which already differs, see §6):

| Code                                      | HTTP | Trigger                                                                                                                                                                                                                                                                                                                                                         |
| ----------------------------------------- | ---- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `BKG_PROFILE_NOT_FOUND`                 | 409  | A role is present in the JWT but has no matching profile in the DB                                                                                                                                                                                                                                                                                              |
| `BKG_ACCESS_DENIED`                     | 403  | Wrong role, or not the owner (many call sites: create OFFLINE, decline, claim scope, contract access...)                                                                                                                                                                                                                                                        |
| `BKG_CONTACT_REQUIRED`                  | 400  | Creating an OFFLINE booking without`schoolRepresentativeProfileId`                                                                                                                                                                                                                                                                                            |
| `BKG_PACKAGE_CAPACITY_MISMATCH`         | 400  | `expectedStudentCount` outside the TourPackage's `[minCapacity, maxCapacity]`                                                                                                                                                                                                                                                                               |
| `BKG_REASON_REQUIRED`                   | 400  | `record-rejection` is missing `reason`                                                                                                                                                                                                                                                                                                                      |
| `BKG_CHANNEL_INVALID`                   | 409  | `record-rejection` called on a non-OFFLINE booking                                                                                                                                                                                                                                                                                                            |
| `BKG_VERSION_NOT_FOUND`                 | 404  | No matching`BookingVersion`/proposal exists                                                                                                                                                                                                                                                                                                                   |
| `BKG_INVALID_STATUS_TRANSITION`         | 409  | No`TransitionRule` matches `(current status, event)`; or `decline()` called when not PENDING; or `createProposal()` called when the booking is not PENDING/IN_CONSULTATION                                                                                                                                                                              |
| `BKG_NO_OTHER_SALES`                    | 409  | `decline()` called but there is no other Sales Staff to reassign to                                                                                                                                                                                                                                                                                           |
| `BKG_BOOKING_NOT_FOUND`                 | 404  | `bookingId` does not exist                                                                                                                                                                                                                                                                                                                                    |
| `BKG_PROPOSAL_ALREADY_ACTIVE`           | 409  | A version with`status=SENT` already exists (BR-10)                                                                                                                                                                                                                                                                                                            |
| `BKG_PROPOSAL_MISSING_FIELDS`           | 400  | An itinerary item with`kind=NORMAL` is missing `activityId`                                                                                                                                                                                                                                                                                                 |
| `BKG_PROPOSAL_NOT_MUTABLE`              | 409  | `accept()`/mutation called on a version that is no longer `SENT` (BR-112)                                                                                                                                                                                                                                                                                   |
| `BKG_TEMPLATE_NOT_ACTIVE`               | 409  | No`ContractTemplate` has `status=ACTIVE` (missing seed data)                                                                                                                                                                                                                                                                                                |
| `BKG_TEMPLATE_NOT_FOUND`                | 404  | The supplied`contractTemplateId` does not exist                                                                                                                                                                                                                                                                                                               |
| `BKG_PLACEHOLDER_UNKNOWN`               | 400  | A clause contains a`{{placeholder}}` outside the `PLACEHOLDER_CATALOG` (16 fixed tokens) — thrown by `ContractTemplateService.assertPlaceholdersKnown()`, which has **NO call site anywhere in the codebase**; this code is currently unreachable, the same class of finding as the `CONTRACT_UPLOADED`/`CONTRACT_APPROVED` dead states in §6 |
| `BKG_CONTRACT_ALREADY_ACTIVE`           | 409  | A Contract already exists in one of the`ACTIVE_STATUSES` for this version                                                                                                                                                                                                                                                                                     |
| `BKG_CONTRACT_NOT_DRAFT`                | 409  | `submit-review`/`clauses` called when the Contract is no longer DRAFT                                                                                                                                                                                                                                                                                       |
| `BKG_CONTRACT_INVALID_FILE_TYPE`        | 400  | The attached file is not a PDF or exceeds 10MB                                                                                                                                                                                                                                                                                                                  |
| `BKG_CONTRACT_NOT_APPROVED_FOR_SIGNING` | 409  | Attaching a file when the Contract is not yet`APPROVED_FOR_SIGNING`                                                                                                                                                                                                                                                                                           |
| `BKG_CONTRACT_NOT_SIGNED`               | 409  | `finalize()` called when the Contract is not yet `SIGNED` or is missing `signedDocumentId`                                                                                                                                                                                                                                                                |
| `BKG_CONTRACT_NOT_PENDING_REVIEW`       | 409  | `approve()`/`reject()` called when the Contract is not `PENDING_REVIEW`                                                                                                                                                                                                                                                                                   |
| `BKG_CONTRACT_CLAUSE_MISMATCH`          | 400  | The number of submitted clauses does not match the Contract's current clauses                                                                                                                                                                                                                                                                                   |
| `BKG_CONTRACT_CLAUSE_NOT_EDITABLE`      | 400  | Editing the text of a clause with`editable=false`                                                                                                                                                                                                                                                                                                             |
| `BKG_CONTRACT_NOT_FOUND`                | 404  | `contractId` does not exist                                                                                                                                                                                                                                                                                                                                   |
| `PKG_TOURPACKAGE_NOT_FOUND`             | 404  | `tourPackageId` does not exist or is not yet `PUBLISHED` *(error code belongs to the Tour Package module, reused in booking)*                                                                                                                                                                                                                             |
| `PKG_ACTIVITY_NOT_FOUND`                | 404  | `activityId` in the itinerary item does not exist                                                                                                                                                                                                                                                                                                             |
| `PKG_ACTIVITY_NOT_USABLE`               | 409  | The Activity or Destination is not`ACTIVE`                                                                                                                                                                                                                                                                                                                    |

---

## 6. Differences from Reference Documents (04-Implement, ADR)

These are points where the **source code (05-Development) has moved beyond or diverged from** what `04-Implement/booking/*` and some ADRs describe — noted here so the reference documents can be updated later; these are NOT bugs that need fixing right now:

1. **The Domain Event Catalog is not implemented.** `KTBMS-BOOKING-EDS-000_Overview.md` §5 describes 11 events (`BookingCreated`, `ProposalSent`, `ContractApproved`,...) published via Spring's `ApplicationEventPublisher`. Grepping the entire `booking` package for (`ApplicationEventPublisher`, `@EventListener`, `Notification`) → **returns no results**; the `event/` directory is empty. No notification is fired when a booking/proposal/contract changes status.
2. **`CONTRACT_UPLOADED`/`CONTRACT_APPROVED` are dead states.** `BookingStatus` and `BookingTransitionEvent` still declare these values, and `BookingStateMachineImpl.RULES` still has the corresponding rules, but no code anywhere in `ContractServiceImpl`/`BookingServiceImpl` fires these events — the actual contract flow runs on the independent `Contract.status` (`DRAFT → PENDING_REVIEW → APPROVED_FOR_SIGNING → SIGNED`), and the Booking jumps directly `ACCEPTED → CONFIRMED` (see 2.1.3).
3. **There is no manual "portfolio" mechanism.** EDS-000 §2's note on BR-49 only describes round-robin/first-come-first-served; **the current code (`BookingServiceImpl.create()`) has switched to genuine round-robin** (`nextSalesStaffRoundRobin()`, based on `countBySalesStaffProfileIdNotNull() % staffCount`) for bookings a School Rep creates themselves — different from EDS-000's description of "salesStaffProfileId = null, first to claim wins". `decline()` + `nextSalesStaffAfter()` are also 2 entirely new endpoints, absent from EDS-000's Traceability Matrix §2.
4. **`ContractStatus` has 7 values, not the simple "upload → submit → approve/reject" state described in EDS-000/Report4.** `ADR-ALT-02` (pre-sign review, contract-as-acceptance for the OFFLINE channel) has actually been implemented — the two values `SUBMITTED`/`APPROVED` are kept only for backward data compatibility, marked `@Deprecated`.
5. **The Contract Template + Clause system has been implemented**, even though `ADR-ALT-03` (Contract Template Versioned Clauses) still shows `Status: Proposed`. `ContractTemplateService`, `ContractTemplateClauseRepository`, `ContractClauseSnapshot` (jsonb), the `PLACEHOLDER_CATALOG` (16 tokens), and `ContractExportService` (`.doc` export) all have full working code with tests. However, exactly as `ADR-BOOKING-contract-template-management-and-word-export.md` (`Status: Proposed`) warns: **there is still no template CRUD API for Admin/Tour Manager** — there is only a single template created by `ContractTemplateSeeder` at application startup.
6. **The OFFLINE channel (`ADR-ALT-01`, `Status: Proposed`) has been fully implemented** in `BookingChannel`, `BookingServiceImpl.create()/recordRejection()`, and `ContractServiceImpl.finalizeSignedContract()` — both related ADRs should have their status updated to `Accepted`/`Implemented`.
7. **No scheduled job fires `PROPOSAL_EXPIRED` (actor SYSTEM).** EDS-000 BR-110 describes a "scheduled job `expireProposals()`" — no `@Scheduled` method anywhere in the `booking` package calls `transition(..., PROPOSAL_EXPIRED, ...)`. The rule exists in `RULES` but there is no trigger mechanism yet.
8. **`Transaction`/`TransactionType` (Invoice & Payment, EDS-000 UC-PAY-01~04) are just empty entities** — no repository/service/controller exists, exactly as the code itself marks it "Preliminary/low confidence". This should not be treated as a completed feature when referencing the documentation.
9. **There is no CANCEL transition once the proposal has been `ACCEPTED`.** `Report4_SDD_Section3_DetailedDesign.md` Figure 3.7 (the old overview document) draws `ACCEPTED --> CANCELLED` and `CONFIRMED --> CANCELLED`, but the current `BookingStateMachineImpl.RULES` **only allows CANCEL from DRAFT/PENDING/IN_CONSULTATION**. This should be confirmed with the BA as to whether it is intentional or an oversight.
10. **`ADR-BOOKING-roster-and-operation-plan-01/02.md` and `ADR-BOOKING-service-line-items-and-contract-modeling.md` are still `Status: Proposed`** — the source code shows no sign of the "3-tier service line items" or the roster ownership model described in these ADRs; the current Operation Plan integration (SD-BKG-08) is much simpler: it just seeds checkpoints + vehicles once, idempotently.
11. **The "unclaimed booking pool" model has been removed from the code, but this document previously still described it (now fixed), and the "Claim" action has been removed from the UI entirely — not just relabeled.** `BookingRepository` only has `findBySalesStaffProfileId(UUID)` — there is no `findBySalesStaffProfileIdOrUnclaimed` anywhere in the codebase. Every ONLINE booking already has a `salesStaffProfileId` from round-robin assignment at creation time (`BookingServiceImpl.create()`), and `findAll()` for `SALES_STAFF` only returns bookings already owned by that Sales Staff — there is no shared queue to "claim" from. On the frontend (`ventourkid-web/src/features/booking`), `bookingApi.js` still exports `claimBooking()`, but it is **never imported or called from any page** — confirmed by grep across the whole frontend source. `BookingDetailPage.jsx` (Sales) has an explicit code comment documenting this as deliberate: *"Tạo đề xuất từ PENDING = tự nhận booking (bỏ nút 'Nhận xử lý')"* ("Creating a proposal from PENDING already self-claims the booking — the 'Claim' button was removed"). So in the actual product, `decline()` is the **only** booking-ownership action a Sales Staff can trigger from the UI; the PENDING → IN_CONSULTATION transition happens exclusively as a side effect of `createProposal()` (see SD-BKG-03). `claim()` (`PATCH /{id}/claim`) still exists and is still routed on the backend, but is dead from the frontend's perspective.
12. **`BookingServiceImpl.claim()` has no ownership guard.** Unlike `decline()` and `recordRejection()` (both check `!salesProfileId.equals(booking.getSalesStaffProfileId())` → `BKG_ACCESS_DENIED`), `claim()` unconditionally overwrites `booking.salesStaffProfileId` with the caller's id before firing the `CLAIM` transition. In practice this is not exploitable through the UI because `findAll()` never surfaces another Sales Staff's booking id, but the service method itself does not enforce ownership — worth hardening if the endpoint is ever called directly (e.g. from a script, or if the UI logic changes).
13. **`ContractTemplateService.assertPlaceholdersKnown()` is dead code.** It is the only place `BKG_PLACEHOLDER_UNKNOWN` (§5) is thrown, but a repo-wide grep found no call site for this method anywhere — not from `ContractServiceImpl`, not from `ContractTemplateSeeder`, not from any controller. Same class of issue as finding #2 above (`CONTRACT_UPLOADED`/`CONTRACT_APPROVED`): the rule/validation exists but nothing in the current code path actually triggers it, so a clause with an unrecognized placeholder can currently be saved without error.

---

## 7. Reference Documents

| Type                                            | Path                                                                                                                                                  |
| ----------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| Primary source code (SSOT)                      | `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/booking/**`                                                                   |
| Tests clarifying business rules                 | `05-Development/ventourkid-api/src/test/java/com/ventourkids/features/booking/service/BookingVersionServiceImplTest.java`                           |
| Downstream integration                          | `05-Development/ventourkid-api/src/main/java/com/ventourkids/management/operationplan/service/{OperationPlanService,OperationPlanServiceImpl}.java` |
| Reference EDS/TDD (partially outdated, see §6) | `04-Implement/booking/KTBMS-BOOKING-EDS-000_Overview.md`, `KTBMS-BOOKING-EDS-001_Backend.md`, `KTBMS-BOOKING-TDD-*.md`                          |
| Foundational ADRs                               | `03-Design/ADR/ADR-02.md`, `ADR-03.md`, `ADR-04.md`                                                                                             |
| ADRs for later changes (status, see §6)        | `03-Design/ADR/ADR-ALT-01/02/03_*.md`, `03-Design/ADR/ADR-BOOKING-*.md`                                                                           |
| Reference diagram format                        | `03-Design/Report4_SDD_Section3_DetailedDesign.md` §3.2, `03-Design/Report4_Software Design Document.docx` Part II.3                             |
| Original workflow                               | `03-Design/workflows/workflow_booking.md`                                                                                                           |

---

*This document should be cross-checked whenever a significant change is made to the `features/booking` package (especially `BookingStateMachineImpl.RULES` and `ContractServiceImpl`), since these are the two places where the module's business rules are concentrated.*
