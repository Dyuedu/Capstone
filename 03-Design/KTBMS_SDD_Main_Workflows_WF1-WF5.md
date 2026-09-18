# KTBMS — Software Design Document (Main Workflows WF1–WF5)

| Field | Value |
|-------|-------|
| **Document** | Software Design Document — End-to-End Main Workflows |
| **Product** | VentourKids (KTBMS) |
| **Version** | 1.0 |
| **Date** | 2026-08-06 |
| **Codebase** | `05-Development/ventourkid-api`, `ventourkid-web`, `ventourkid-mobile` |
| **Based on** | Main workflow WF1→WF5 (Booking → Pre-tour → Attendance → Safety → Closing) |

---

## Record of Changes

| Date | A/M/D | Author | Description |
|------|-------|--------|-------------|
| 2026-08-06 | A | G70 | Create workflow-based SDD from codebase: class diagrams (attributes, methods, relationships) + sequence diagrams (Actor → Web/Mobile UI → API, with lifelines). |

---

## Table of Contents

1. [Introduction & Conventions](#1-introduction--conventions)
2. [End-to-End Main Workflow](#2-end-to-end-main-workflow)
3. [WF1 — Booking, Proposal & Contract Upload](#3-wf1--booking-proposal--contract-upload)
4. [WF2 — Pre-tour Preparation](#4-wf2--pre-tour-preparation)
5. [WF3 — Tour Operation & Attendance](#5-wf3--tour-operation--attendance)
6. [WF4 — Safety Monitoring & Incident Management](#6-wf4--safety-monitoring--incident-management)
7. [WF5 — Tour Closing & Evaluation](#7-wf5--tour-closing--evaluation)
8. [Cross-cutting Notes](#8-cross-cutting-notes)

---

## 1. Introduction & Conventions

### 1.1 Purpose

This SDD describes the **detailed design of the five main business workflows** as implemented in the VentourKids codebase. It is organized by the linear main workflow:

**WF1 → WF2 → WF3 → WF4 → WF5**

### 1.2 Sequence diagram rules (mandatory)

1. **Actor never calls Controller directly.** Flow is always:

   `Actor → Web Portal / Mobile App → Controller → Service → Repository → Database`

2. Every participant uses **lifelines** via `activate` / `deactivate`.
3. Prefer `boundary` for UI, `control` for application layer, `database` for persistence (PlantUML stereotypes).
4. Show `alt` for success / failure where meaningful.

### 1.3 Class diagram rules (mandatory)

| Symbol | Meaning |
|--------|---------|
| `<\|--` | Extends (inheritance) |
| `<\|..` | Implements (interface realization) |
| `o--` | Aggregation |
| `*--` | Composition |
| `-->` | Association / uses |
| `..>` | Dependency |

Every class shows **attributes** and **methods**. Repositories **extend** `JpaRepository`. Service interfaces show **implements** on `*Impl` where the codebase uses that pattern.

### 1.4 Primary UI by workflow

| WF | Primary UI | Secondary |
|----|------------|-----------|
| WF1 | Web (School / Sales) | — |
| WF2 | Web (Ops / School / Parent) | Mobile face enroll (optional) |
| WF3 | Mobile (Guide / Teacher) | Web (TM review) |
| WF4 | Mobile field + Web ops / parent | GPS device / Emulator (system) |
| WF5 | Web + Mobile closing | Web report / feedback |

---

## 2. End-to-End Main Workflow

```plantuml
@startuml
title KTBMS - End-to-End Main Workflow
left to right direction
skinparam rectangle {
  BackgroundColor #E8E8E8
  BorderColor #555555
}

rectangle "WF1\nBooking, Proposal\n& Contract Upload" as WF1
rectangle "WF2\nPre-tour Preparation" as WF2
rectangle "WF3\nTour Operation\n& Attendance" as WF3
rectangle "WF4\nSafety Monitoring\n& Incident Management" as WF4
rectangle "WF5\nTour Closing\n& Evaluation" as WF5

WF1 --> WF2
WF2 --> WF3
WF3 --> WF4
WF4 --> WF5
@enduml
```

**Handoff markers (code):**

| From → To | Trigger in code |
|-----------|-----------------|
| WF1 → WF2 | Contract finalized → `Booking` **CONFIRMED** → `OperationPlan` seeded (`PENDING_PLANNING`) |
| WF2 → WF3 | `OperationPlan.lockToReady` → status **READY** |
| WF3 → WF4 | Tour **IN_PROGRESS**; telemetry / incidents run concurrently with attendance |
| WF4 → WF5 | Field ops end → closing checklist / `TourClosingService.completeTour` → **COMPLETED** |

---

## 3. WF1 — Booking, Proposal & Contract Upload

### 3.1 Scope

School creates booking (ONLINE/OFFLINE) → Sales claims & proposes → School accepts → Contract draft / TM review → signed PDF → finalize **CONFIRMED** and seed `OperationPlan`.

**Actors:** School Representative, Sales Staff, Tour Manager (contract review).

### 3.2 Class Diagram

```plantuml
@startuml
title WF1 - Booking Proposal Contract Class Diagram
skinparam classAttributeIconSize 0
skinparam ClassHeaderBackgroundColor #D5E8F0
hide circle

interface "JpaRepository<T,ID>" as JpaRepository <<Spring>> {
  + save(entity: T): T
  + findById(id: ID): Optional<T>
}

enum BookingStatus {
  DRAFT
  PENDING
  IN_CONSULTATION
  PROPOSAL_SENT
  ACCEPTED
  CONFIRMED
  ONGOING
  CANCELLED
  COMPLETED
}

enum ContractStatus {
  DRAFT
  PENDING_REVIEW
  APPROVED_FOR_SIGNING
  SIGNED
  REJECTED
}

enum BookingChannel {
  ONLINE
  OFFLINE
}

class Booking <<Entity>> {
  - id: UUID
  - schoolId: UUID
  - tourPackageId: UUID
  - salesStaffProfileId: UUID
  - status: BookingStatus
  - channel: BookingChannel
  - expectedStudentCount: Integer
  - desiredTourDate: LocalDate
  - createdAt: Instant
  - updatedAt: Instant
}

class BookingVersion <<Entity>> {
  - id: UUID
  - bookingId: UUID
  - versionNo: Integer
  - status: String
  - proposedTourDate: LocalDate
  - totalAmount: BigDecimal
}

class Contract <<Entity>> {
  - id: UUID
  - bookingVersionId: UUID
  - status: ContractStatus
  - signedDocumentId: UUID
  - confirmedTotalAmount: BigDecimal
  - confirmedDepositAmount: BigDecimal
}

Booking ..> BookingStatus
Booking ..> BookingChannel
Contract ..> ContractStatus
Booking "1" o-- "1..*" BookingVersion
BookingVersion "1" o-- "0..1" Contract

interface BookingRepository {
  + findByStatus(status: BookingStatus): List<Booking>
}
interface BookingVersionRepository {
  + findByBookingId(bookingId: UUID): List<BookingVersion>
}
interface ContractRepository {
  + findByBookingVersionId(versionId: UUID): Optional<Contract>
}
JpaRepository <|-- BookingRepository
JpaRepository <|-- BookingVersionRepository
JpaRepository <|-- ContractRepository
BookingRepository ..> Booking : manages
BookingVersionRepository ..> BookingVersion : manages
ContractRepository ..> Contract : manages

interface BookingService {
  + create(request): Booking
  + claim(id: UUID, staffId: UUID): Booking
  + decline(id: UUID, reason: String): Booking
  + cancel(id: UUID, reason: String): Booking
  + findById(id: UUID): Booking
}
class BookingServiceImpl {
  - bookingRepository: BookingRepository
  - bookingStateMachine: BookingStateMachine
  --
  + create(request): Booking
  + claim(id, staffId): Booking
}
BookingService <|.. BookingServiceImpl

interface BookingStateMachine {
  + transition(booking: Booking, event: String): BookingStatus
}
class BookingStateMachineImpl {
  --
  + transition(booking, event): BookingStatus
}
BookingStateMachine <|.. BookingStateMachineImpl

interface ContractService {
  + createDraft(bookingVersionId: UUID): Contract
  + attachSignedFile(contractId: UUID, fileId: UUID): Contract
  + submitReview(contractId: UUID): Contract
  + finalizeSignedContract(contractId: UUID): Contract
}
class ContractServiceImpl {
  - contractRepository: ContractRepository
  --
  + createDraft(bookingVersionId): Contract
  + finalizeSignedContract(contractId): Contract
}
ContractService <|.. ContractServiceImpl

interface OperationPlanService {
  + ensureForConfirmedBooking(bookingId: UUID): OperationPlan
}

class BookingController <<RestController>> {
  --
  + create(request): ApiResponse
  + claim(id): ApiResponse
  + findById(id): ApiResponse
}
class ContractController <<RestController>> {
  --
  + createDraft(request): ApiResponse
  + attachSignedFile(...): ApiResponse
  + submitReview(id): ApiResponse
  + finalizeSignedContract(id): ApiResponse
}

BookingController --> BookingService
ContractController --> ContractService
BookingServiceImpl --> BookingRepository
BookingServiceImpl --> BookingStateMachine
ContractServiceImpl --> ContractRepository
ContractServiceImpl ..> OperationPlanService : after finalize
@enduml
```

### 3.3 Sequence — Create Booking (School → Web)

```plantuml
@startuml
title WF1.1 Create Booking (ONLINE/OFFLINE)
skinparam sequenceArrowThickness 2

actor "School Representative" as School
boundary "VentourKids Web Portal" as Web
control "BookingController" as Ctrl
control "BookingServiceImpl" as Svc
control "BookingStateMachineImpl" as SM
control "BookingRepository" as Repo
database "PostgreSQL" as DB

School -> Web : 1. Open booking form\n(select package, date, channel)
activate Web
Web -> Web : 2. Validate form fields
Web -> Ctrl : 3. POST /api/v1/bookings
activate Ctrl
Ctrl -> Svc : 4. create(request)
activate Svc
Svc -> SM : 5. transition(NEW → PENDING)
activate SM
SM --> Svc : 6. status = PENDING
deactivate SM
Svc -> Repo : 7. save(booking)
activate Repo
Repo -> DB : 8. INSERT bookings
activate DB
DB --> Repo : 9. row
deactivate DB
Repo --> Svc : 10. Booking
deactivate Repo
Svc --> Ctrl : 11. Booking DTO
deactivate Svc
Ctrl --> Web : 12. HTTP 200 ApiResponse
deactivate Ctrl
Web --> School : 13. Show booking PENDING
deactivate Web
@enduml
```

### 3.4 Sequence — Finalize Contract → OperationPlan

```plantuml
@startuml
title WF1.5 Finalize Signed Contract → CONFIRMED + OperationPlan
skinparam sequenceArrowThickness 2

actor "Sales Staff" as Sales
boundary "VentourKids Web Portal" as Web
control "ContractController" as Ctrl
control "ContractServiceImpl" as Svc
control "ContractRepository" as Repo
control "OperationPlanServiceImpl" as PlanSvc
control "OperationPlanRepository" as PlanRepo
database "PostgreSQL" as DB

Sales -> Web : 1. Upload signed PDF &\nconfirm finalize
activate Web
Web -> Ctrl : 2. POST .../contracts/{id}/finalize
activate Ctrl
Ctrl -> Svc : 3. finalizeSignedContract(id)
activate Svc

alt contract not APPROVED_FOR_SIGNING / missing file
  Svc --> Ctrl : AppException
  Ctrl --> Web : HTTP 4xx
  Web --> Sales : Show error
else ok
  Svc -> Repo : 4. save(contract SIGNED)
  activate Repo
  Repo -> DB : 5. UPDATE contracts
  activate DB
  DB --> Repo : ok
  deactivate DB
  Repo --> Svc : Contract
  deactivate Repo
  Svc -> PlanSvc : 6. ensureForConfirmedBooking(bookingId)
  activate PlanSvc
  PlanSvc -> PlanRepo : 7. save(OperationPlan PENDING_PLANNING)
  activate PlanRepo
  PlanRepo -> DB : 8. INSERT operation_plans
  activate DB
  DB --> PlanRepo : ok
  deactivate DB
  PlanRepo --> PlanSvc : OperationPlan
  deactivate PlanRepo
  PlanSvc --> Svc : plan
  deactivate PlanSvc
  Svc --> Ctrl : Contract + booking CONFIRMED
  deactivate Svc
  Ctrl --> Web : HTTP 200
  deactivate Ctrl
  Web --> Sales : Show CONFIRMED / plan created
  deactivate Web
end
@enduml
```

---

## 4. WF2 — Pre-Tour Preparation

### 4.1 Scope

Roster import → parent invite / FACE consent → face enrollment → operation plan resource assignment (vehicles, guides, trackers) → READY gates → `lockToReady`.

**Actors:** Tour Operator, Tour Manager, School, Parent, Teacher.

### 4.2 Class Diagram

```plantuml
@startuml
title WF2 - Pre-Tour Preparation Class Diagram
skinparam classAttributeIconSize 0
skinparam ClassHeaderBackgroundColor #D5E8F0
hide circle

interface "JpaRepository<T,ID>" as JpaRepository <<Spring>> {
  + save(entity: T): T
}

interface Persistable<ID> <<Spring Data>> {
  + getId(): ID
  + isNew(): boolean
}

enum OperationPlanStatus {
  PENDING_PLANNING
  PLANNING
  IN_REVIEW
  APPROVED
  READY
  IN_PROGRESS
  COMPLETED
  CANCELLED
}

enum AuthorizationScope {
  FACE_ATTENDANCE
}

enum RosterStatus {
  ACTIVE
  ANONYMIZED
  DELETED
}

class OperationPlan <<Entity>> {
  - id: UUID
  - bookingId: UUID
  - status: OperationPlanStatus
  - plannedDate: LocalDate
  - rosterLockedAt: Instant
  - parentConsentPackage: Map<String,Object>
  - leadOperatorStaffProfileId: UUID
}
OperationPlan ..> OperationPlanStatus

class BookingRosterStudent <<Entity>> {
  - id: UUID
  - operationPlan: OperationPlan
  - schoolId: UUID
  - className: String
  - rosterStatus: RosterStatus
  --
  + anonymize(): void
  + getId(): UUID
  + isNew(): boolean
}
Persistable <|.. BookingRosterStudent
BookingRosterStudent ..> RosterStatus
OperationPlan "1" o-- "0..*" BookingRosterStudent

class AuthorizationRecord <<Entity>> {
  - id: UUID
  - operationPlanId: UUID
  - rosterStudentId: UUID
  - scope: AuthorizationScope
  - authorized: boolean
  - confirmationChannel: String
  - confirmedAt: Instant
}
AuthorizationRecord ..> AuthorizationScope

class ParentTripLink <<Entity>> {
  - id: UUID
  - parentProfileId: UUID
  - operationPlanId: UUID
  - rosterStudentId: UUID
  - status: String
  - linkedAt: Instant
}

class OperationVehicle <<Entity>> {
  - id: UUID
  - operationPlanId: UUID
  - vehicleId: UUID
  - plateNumber: String
  - tourGuideProfileId: UUID
  - trackerDeviceCode: String
  - seatCapacity: Integer
}
OperationPlan "1" o-- "0..*" OperationVehicle

interface OperationPlanRepository {
  + findById(id: UUID): Optional<OperationPlan>
}
interface BookingRosterStudentRepository {
  + findByOperationPlanId(planId: UUID): List<BookingRosterStudent>
}
interface AuthorizationRecordRepository {
  + findActiveByPlanAndStudentAndScope(...): Optional<AuthorizationRecord>
}
interface OperationVehicleRepository {
  + findByOperationPlanId(planId: UUID): List<OperationVehicle>
}
JpaRepository <|-- OperationPlanRepository
JpaRepository <|-- BookingRosterStudentRepository
JpaRepository <|-- AuthorizationRecordRepository
JpaRepository <|-- OperationVehicleRepository

interface OperationPlanService {
  + claim(planId: UUID, staffId: UUID): OperationPlan
  + submitForReview(planId: UUID): OperationPlan
  + review(planId: UUID, approve: boolean): OperationPlan
  + lockToReady(planId: UUID): OperationPlan
  + checkReady(planId: UUID): ReadyCheckResponse
}
class OperationPlanServiceImpl {
  - operationPlanRepository: OperationPlanRepository
  - stateMachine: OperationPlanStateMachine
  - readyValidator: OperationPlanReadyValidator
  --
  + lockToReady(planId): OperationPlan
  + checkReady(planId): ReadyCheckResponse
}
OperationPlanService <|.. OperationPlanServiceImpl

interface OperationPlanStateMachine {
  + transition(plan: OperationPlan, event: String): OperationPlanStatus
}
class OperationPlanStateMachineImpl {
  --
  + transition(plan, event): OperationPlanStatus
}
OperationPlanStateMachine <|.. OperationPlanStateMachineImpl

class OperationPlanReadyValidator <<Component>> {
  --
  + check(plan: OperationPlan): ReadyCheckResponse
}

class RosterImportService <<Service>> {
  --
  + importRoster(planId: UUID, file): ImportResult
  + startAsyncImport(planId: UUID, file): UUID
}

class ParentConsentInvitationService <<Service>> {
  --
  + createAndDispatch(planId: UUID, request): DispatchResult
  + open(token: String): ConsentOpenResponse
  + sendOtp(token: String): void
  + submit(token: String, scopes): List<AuthorizationRecord>
}

class ConsentGateService <<Service>> {
  --
  + isAuthorized(planId, rosterStudentId, scope): boolean
  + isFaceAttendanceDeclined(planId, rosterStudentId): boolean
}

class FaceVectorService <<Service>> {
  - consentGateService: ConsentGateService
  --
  + enroll(request, actorId: UUID): EnrollResult
  + enrollMultiAngle(request, actorId: UUID): EnrollResult
}

interface OperationVehicleService {
  + assignGuide(vehicleId: UUID, guideProfileId: UUID): OperationVehicle
  + assignTracker(vehicleId: UUID, deviceCode: String): OperationVehicle
  + assignStudent(vehicleId: UUID, rosterStudentId: UUID): void
}
class OperationVehicleServiceImpl {
  --
  + assignTracker(vehicleId, deviceCode): OperationVehicle
}
OperationVehicleService <|.. OperationVehicleServiceImpl

class OperationPlanController <<RestController>> {
  --
  + claim(planId): ApiResponse
  + submit(planId): ApiResponse
  + review(planId, approve): ApiResponse
  + lock(planId): ApiResponse
  + readyCheck(planId): ApiResponse
}
class RosterController <<RestController>> {
  --
  + importRoster(...): ApiResponse
}
class ParentConsentController <<RestController>> {
  --
  + dispatch(planId, request): ApiResponse
  + open(token): ApiResponse
  + submit(token, request): ApiResponse
}
class FaceVectorController <<RestController>> {
  --
  + enroll(request, auth): ApiResponse
}

OperationPlanController --> OperationPlanService
RosterController --> RosterImportService
ParentConsentController --> ParentConsentInvitationService
FaceVectorController --> FaceVectorService
OperationPlanServiceImpl --> OperationPlanStateMachine
OperationPlanServiceImpl --> OperationPlanReadyValidator
OperationPlanServiceImpl --> OperationPlanRepository
FaceVectorService --> ConsentGateService
ConsentGateService --> AuthorizationRecordRepository
@enduml
```

### 4.3 Sequence — Roster Import (Ops → Web)

```plantuml
@startuml
title WF2.1 Roster Import
skinparam sequenceArrowThickness 2

actor "Tour Operator" as Ops
boundary "VentourKids Web Portal" as Web
control "RosterController" as Ctrl
control "RosterImportService" as Svc
control "BookingRosterStudentRepository" as Repo
database "PostgreSQL" as DB

Ops -> Web : 1. Upload Excel roster\nfor operation plan
activate Web
Web -> Ctrl : 2. POST /api/v1/.../roster/import
activate Ctrl
Ctrl -> Svc : 3. importRoster(planId, file)
activate Svc
Svc -> Svc : 4. Parse rows / validate
alt invalid file
  Svc --> Ctrl : ValidationException
  Ctrl --> Web : HTTP 400
  Web --> Ops : Show import errors
else ok
  Svc -> Repo : 5. saveAll(students ACTIVE)
  activate Repo
  Repo -> DB : 6. INSERT booking_roster_students
  activate DB
  DB --> Repo : ok
  deactivate DB
  Repo --> Svc : List<BookingRosterStudent>
  deactivate Repo
  Svc --> Ctrl : ImportResult
  deactivate Svc
  Ctrl --> Web : HTTP 200
  deactivate Ctrl
  Web --> Ops : Show imported count
  deactivate Web
end
@enduml
```

### 4.4 Sequence — Lock to READY (Ops → Web)

```plantuml
@startuml
title WF2.6 Ready Check & Lock READY
skinparam sequenceArrowThickness 2

actor "Tour Operator" as Ops
actor "Tour Manager" as TM
boundary "VentourKids Web Portal" as Web
control "OperationPlanController" as Ctrl
control "OperationPlanServiceImpl" as Svc
control "OperationPlanReadyValidator" as Val
control "OperationPlanStateMachineImpl" as SM
control "OperationPlanRepository" as Repo
database "PostgreSQL" as DB

TM -> Web : 1. Approve plan (IN_REVIEW → APPROVED)
activate Web
Web -> Ctrl : 2. POST .../plans/{id}/review?approve=true
activate Ctrl
Ctrl -> Svc : 3. review(planId, true)
activate Svc
Svc -> SM : 4. transition(APPROVE)
activate SM
SM --> Svc : APPROVED
deactivate SM
Svc -> Repo : 5. save(plan)
activate Repo
Repo -> DB : 6. UPDATE status
activate DB
DB --> Repo : ok
deactivate DB
Repo --> Svc : plan
deactivate Repo
Svc --> Ctrl : plan
deactivate Svc
Ctrl --> Web : 200 APPROVED
deactivate Ctrl
deactivate Web

Ops -> Web : 7. Open Ready Check / Lock READY
activate Web
Web -> Ctrl : 8. GET .../ready-check
activate Ctrl
Ctrl -> Svc : 9. checkReady(planId)
activate Svc
Svc -> Val : 10. check(plan)
activate Val
Val --> Svc : ReadyCheckResponse
deactivate Val
Svc --> Ctrl : gates result
deactivate Svc
Ctrl --> Web : 200 gates
deactivate Ctrl

alt any hard gate failed
  Web --> Ops : Show failed gates\n(G-CONSENT, G16, ...)
else all hard gates passed
  Ops -> Web : 11. Confirm Lock READY
  Web -> Ctrl : 12. POST .../lock
  activate Ctrl
  Ctrl -> Svc : 13. lockToReady(planId)
  activate Svc
  Svc -> Val : 14. check(plan) again
  activate Val
  Val --> Svc : ready=true
  deactivate Val
  Svc -> SM : 15. transition(LOCK)
  activate SM
  SM --> Svc : READY
  deactivate SM
  Svc -> Repo : 16. save(plan READY)
  activate Repo
  Repo -> DB : 17. UPDATE
  activate DB
  DB --> Repo : ok
  deactivate DB
  Repo --> Svc : plan
  deactivate Repo
  Svc --> Ctrl : plan READY
  deactivate Svc
  Ctrl --> Web : 200
  deactivate Ctrl
  Web --> Ops : Tour READY for field
end
deactivate Web
@enduml
```

### 4.5 Sequence — Parent FACE Consent (Parent → Web public)

```plantuml
@startuml
title WF2 Parent FACE Consent (link + OTP)
skinparam sequenceArrowThickness 2

actor Parent
boundary "VentourKids Web\n(Public Consent)" as Web
control "ParentConsentController" as Ctrl
control "ParentConsentInvitationService" as Svc
control "AuthorizationRecordService" as Authz
control "AuthorizationRecordRepository" as Repo
database "PostgreSQL" as DB

Parent -> Web : 1. Open consent link /token
activate Web
Web -> Ctrl : 2. GET /public/consents/{token}
activate Ctrl
Ctrl -> Svc : 3. open(token)
activate Svc
Svc --> Ctrl : package + students
deactivate Svc
Ctrl --> Web : 200
deactivate Ctrl
Web --> Parent : 4. Show FACE opt-in form

Parent -> Web : 5. Request OTP
Web -> Ctrl : 6. POST .../otp
activate Ctrl
Ctrl -> Svc : 7. sendOtp(token)
activate Svc
Svc --> Ctrl : queued
deactivate Svc
Ctrl --> Web : 200
deactivate Ctrl

Parent -> Web : 8. Submit FACE_ATTENDANCE true/false
Web -> Ctrl : 9. POST .../submit
activate Ctrl
Ctrl -> Svc : 10. submit(token, scopes)
activate Svc
Svc -> Authz : 11. recordParentFaceConsent(...)
activate Authz
Authz -> Repo : 12. save(AuthorizationRecord)
activate Repo
Repo -> DB : 13. INSERT authorization_records
activate DB
DB --> Repo : ok
deactivate DB
Repo --> Authz : record
deactivate Repo
Authz --> Svc : record
deactivate Authz
Svc --> Ctrl : records
deactivate Svc
Ctrl --> Web : 200
deactivate Ctrl
Web --> Parent : 14. Confirmation
deactivate Web
@enduml
```

---

## 5. WF3 — Tour Operation & Attendance

### 5.1 Scope

Start tour (**READY → IN_PROGRESS**) → face attendance / manual override → missing-student escalation.

**Actors:** Tour Guide, Teacher, Tour Manager.

### 5.2 Class Diagram

```plantuml
@startuml
title WF3 - Tour Operation Attendance Class Diagram
skinparam classAttributeIconSize 0
skinparam ClassHeaderBackgroundColor #D5E8F0
hide circle

enum OperationPlanStatus {
  READY
  IN_PROGRESS
  COMPLETED
}

enum AuthorizationScope {
  FACE_ATTENDANCE
}

enum AttendanceFinalStatus {
  PENDING
  PRESENT
  ABSENT
}

class OperationPlan <<Entity>> {
  - id: UUID
  - status: OperationPlanStatus
  - plannedDate: LocalDate
}
OperationPlan ..> OperationPlanStatus

class AttendanceSession <<Table JDBC>> {
  - id: UUID
  - tourId: UUID
  - operationCheckpointId: UUID
  - operationVehicleId: UUID
  - sessionType: String
  - status: String
  - startedByAccountId: UUID
  - startedAt: Instant
}

class AttendanceRecord <<Table JDBC>> {
  - id: UUID
  - sessionId: UUID
  - rosterStudentId: UUID
  - finalStatus: AttendanceFinalStatus
  - method: String
  - confidence: BigDecimal
}
AttendanceRecord ..> AttendanceFinalStatus
AttendanceSession "1" o-- "0..*" AttendanceRecord

class FaceAttendanceMatchLog <<Entity>> {
  - id: UUID
  - attendanceSessionId: UUID
  - matchedRosterStudentId: UUID
  - confidence: BigDecimal
  - result: String
}

class IncidentReport <<Entity>> {
  - id: UUID
  - tourId: UUID
  - incidentType: String
  - severity: String
  - status: String
  - title: String
  - reporterId: UUID
}

interface OperationPlanService {
  + startManually(planId: UUID): OperationPlan
  + completeManually(planId: UUID): OperationPlan
}
class OperationPlanServiceImpl {
  - stateMachine: OperationPlanStateMachine
  --
  + startManually(planId): OperationPlan
}
OperationPlanService <|.. OperationPlanServiceImpl

interface OperationPlanStateMachine {
  + transition(plan: OperationPlan, event: String): OperationPlanStatus
}
class OperationPlanStateMachineImpl {
  --
  + transition(plan, event): OperationPlanStatus
}
OperationPlanStateMachine <|.. OperationPlanStateMachineImpl

class AttendanceSessionService <<Service>> {
  - consentGateService: ConsentGateService
  - faceVectorService: FaceVectorService
  --
  + startSession(request, actorId: UUID): AttendanceSession
  + getResults(sessionId: UUID): AttendanceResultsDto
  + overrideRecord(sessionId, request, actorId): AttendanceRecord
  + closeSession(sessionId: UUID, actorId: UUID): AttendanceSession
  + syncOffline(commands, actorId: UUID): SyncResult
}

class FaceVectorService <<Service>> {
  - consentGateService: ConsentGateService
  --
  + captureAttendance(request, actorId: UUID): MatchResult
  + enroll(request, actorId: UUID): EnrollResult
}

class ConsentGateService <<Service>> {
  --
  + isAuthorized(planId, rosterStudentId, scope): boolean
}
ConsentGateService ..> AuthorizationScope

interface IncidentService {
  + createIncident(request, actorId: UUID): IncidentReport
  + handleMissingStudent(request, actorId: UUID): IncidentReport
}
class IncidentServiceImpl {
  --
  + handleMissingStudent(request, actorId): IncidentReport
}
IncidentService <|.. IncidentServiceImpl

class OperationPlanController <<RestController>> {
  --
  + start(planId): ApiResponse
}
class AttendanceSessionController <<RestController>> {
  --
  + startSession(request, auth): ApiResponse
  + getResults(sessionId): ApiResponse
  + overrideRecord(sessionId, request, auth): ApiResponse
  + closeSession(sessionId, auth): ApiResponse
}
class FaceVectorController <<RestController>> {
  --
  + captureAttendance(request, auth): ApiResponse
}
class IncidentController <<RestController>> {
  --
  + create(request, auth): ApiResponse
}

OperationPlanController --> OperationPlanService
AttendanceSessionController --> AttendanceSessionService
FaceVectorController --> FaceVectorService
IncidentController --> IncidentService
AttendanceSessionService --> ConsentGateService
AttendanceSessionService --> FaceVectorService
FaceVectorService --> ConsentGateService
OperationPlanServiceImpl --> OperationPlanStateMachine
@enduml
```

### 5.3 Sequence — Start Tour (Ops/Guide → Web or Mobile)

```plantuml
@startuml
title WF3.1 Start Tour READY → IN_PROGRESS
skinparam sequenceArrowThickness 2

actor "Tour Operator / Guide" as User
boundary "VentourKids Web / Mobile" as UI
control "OperationPlanController" as Ctrl
control "OperationPlanServiceImpl" as Svc
control "OperationPlanStateMachineImpl" as SM
control "OperationPlanRepository" as Repo
database "PostgreSQL" as DB

User -> UI : 1. Tap Start Tour\n(on READY plan)
activate UI
UI -> Ctrl : 2. POST /api/v1/operation-plans/{id}/start
activate Ctrl
Ctrl -> Svc : 3. startManually(planId)
activate Svc

alt plan not READY
  Svc --> Ctrl : AppException
  Ctrl --> UI : HTTP 409
  UI --> User : Cannot start
else ok
  Svc -> SM : 4. transition(START)
  activate SM
  SM --> Svc : IN_PROGRESS
  deactivate SM
  Svc -> Repo : 5. save(plan)
  activate Repo
  Repo -> DB : 6. UPDATE operation_plans + booking ONGOING
  activate DB
  DB --> Repo : ok
  deactivate DB
  Repo --> Svc : plan
  deactivate Repo
  Svc --> Ctrl : plan IN_PROGRESS
  deactivate Svc
  Ctrl --> UI : 200
  deactivate Ctrl
  UI --> User : Tour started
  deactivate UI
end
@enduml
```

### 5.4 Sequence — Face Attendance (Teacher/Guide → Mobile)

```plantuml
@startuml
title WF3.3 Face Attendance Session
skinparam sequenceArrowThickness 2

actor "Teacher / Guide" as Field
boundary "VentourKids Mobile" as App
control "AttendanceSessionController" as ACtrl
control "FaceVectorController" as FCtrl
control "AttendanceSessionService" as ASvc
control "FaceVectorService" as Face
control "ConsentGateService" as Gate
database "PostgreSQL / JDBC" as DB

Field -> App : 1. Start attendance session\n(select checkpoint / vehicle)
activate App
App -> ACtrl : 2. POST /api/v1/attendance/sessions
activate ACtrl
ACtrl -> ASvc : 3. startSession(request, actorId)
activate ASvc
ASvc -> DB : 4. INSERT attendance_sessions
activate DB
DB --> ASvc : session
deactivate DB
ASvc --> ACtrl : session
deactivate ASvc
ACtrl --> App : 200 sessionId
deactivate ACtrl

Field -> App : 5. Capture faces
App -> FCtrl : 6. POST .../face/capture-attendance
activate FCtrl
FCtrl -> Face : 7. captureAttendance(request, actorId)
activate Face
Face -> Gate : 8. isAuthorized(FACE_ATTENDANCE)
activate Gate
Gate --> Face : allowed / denied
deactivate Gate

alt FACE declined / not authorized
  Face --> FCtrl : AppException
  FCtrl --> App : 403
  App --> Field : Student blocked for face
else allowed
  Face -> Face : 9. Match embeddings
  Face -> DB : 10. INSERT face_attendance_match_log
  activate DB
  DB --> Face : ok
  deactivate DB
  Face --> FCtrl : MatchResult
  deactivate Face
  FCtrl --> App : suggestions
  deactivate FCtrl

  Field -> App : 11. Confirm present / override
  App -> ACtrl : 12. PATCH .../override or close
  activate ACtrl
  ACtrl -> ASvc : 13. overrideRecord / closeSession
  activate ASvc
  ASvc -> DB : 14. UPSERT attendance_records
  activate DB
  DB --> ASvc : ok
  deactivate DB
  ASvc --> ACtrl : result
  deactivate ASvc
  ACtrl --> App : 200
  deactivate ACtrl
  App --> Field : Session updated
  deactivate App
end
@enduml
```

---

## 6. WF4 — Safety Monitoring & Incident Management

### 6.1 Scope

GPS/MQTT/REST telemetry → live map (SSE) → checkpoint progress / geofence ARRIVAL → incident create & TM review → media upload/moderation → parent monitoring.

**Actors:** Tour Guide, Tour Manager, Parent, Field Operator (GPS Emulator), System (device).

### 6.2 Class Diagram

```plantuml
@startuml
title WF4 - Safety Monitoring Incident Class Diagram
skinparam classAttributeIconSize 0
skinparam ClassHeaderBackgroundColor #D5E8F0
hide circle

interface "JpaRepository<T,ID>" as JpaRepository <<Spring>> {
  + save(entity: T): T
}

enum AssignmentTargetType {
  VEHICLE
  SELECTED_STUDENT
}

enum IncidentStatus {
  OPEN
  ACKNOWLEDGED
  ESCALATED
  RESOLVED
}

enum MediaStatus {
  PENDING_REVIEW
  APPROVED
  REJECTED
  HIDDEN
}

class GpsDevice <<Entity>> {
  - id: UUID
  - deviceCode: String
  - credentialRef: String
  - signalStatus: String
  - batteryLevel: Integer
  - lastSeenAt: Instant
}

class GpsDeviceCredential <<Entity>> {
  - id: UUID
  - deviceId: UUID
  - credentialRef: String
  - encryptedSecret: String
  - mqttUsername: String
  - status: String
  - protocolVersion: Integer
}
GpsDevice "1" o-- "0..*" GpsDeviceCredential

class TrackerAssignment <<Entity>> {
  - id: UUID
  - deviceId: UUID
  - operationPlanId: UUID
  - targetType: String
  - active: boolean
  - lastLocation: String <<jsonb>>
  - geofenceStates: String <<jsonb>>
}
TrackerAssignment ..> AssignmentTargetType
GpsDevice "1" o-- "0..*" TrackerAssignment

class TelemetryEvent <<Entity>> {
  - id: UUID
  - deviceId: UUID
  - assignmentId: UUID
  - latitude: BigDecimal
  - longitude: BigDecimal
  - eventType: String
  - protocolVersion: Integer
  - recordedAt: Instant
  - qualityStatus: String
}

class OperationCheckpointEvent <<Entity>> {
  - id: UUID
  - journeyId: UUID
  - checkpointId: UUID
  - eventType: String
  - source: String
  - idempotencyKey: String
  - occurredAt: Instant
}

class IncidentReport <<Entity>> {
  - id: UUID
  - tourId: UUID
  - incidentType: String
  - severity: String
  - status: IncidentStatus
  - title: String
  - reporterId: UUID
}
IncidentReport ..> IncidentStatus

class TourMedia <<Entity>> {
  - id: UUID
  - tourId: UUID
  - uploaderAccountId: UUID
  - status: MediaStatus
  - mediaType: String
  - incidentId: UUID
}
TourMedia ..> MediaStatus

interface GpsDeviceRepository {
  + findByDeviceCode(code: String): Optional<GpsDevice>
}
interface GpsDeviceCredentialRepository {
  + findByMqttUsernameAndStatus(u: String, s: String): Optional<GpsDeviceCredential>
  + findByDeviceIdAndStatusAndCredentialRef(...): Optional<GpsDeviceCredential>
}
interface TelemetryEventRepository {
  + findByDeviceIdOrderByRecordedAtDesc(deviceId: UUID): List<TelemetryEvent>
}
interface IncidentReportRepository {
  + findByTourId(tourId: UUID): List<IncidentReport>
}
JpaRepository <|-- GpsDeviceRepository
JpaRepository <|-- GpsDeviceCredentialRepository
JpaRepository <|-- TelemetryEventRepository
JpaRepository <|-- IncidentReportRepository

class TelemetryIngestService <<Service>> {
  - signatureVerifier: TelemetrySignatureVerifier
  - telemetrySyncProcessor: TelemetrySyncProcessor
  --
  + ingestTelemetry(request: TelemetryIngestRequest): TelemetryIngestResponse
}

class TelemetrySignatureVerifier <<Component>> {
  --
  + verify(request, secret: String): boolean
  + canonicalPayload(request): String
}

class TelemetrySyncProcessor <<Service>> {
  - geofenceCheckpointService: GeofenceCheckpointService
  - trackingSseService: TrackingSseService
  - trackingAlertService: TrackingAlertService
  --
  + processTelemetry(event: TelemetryEvent, device: GpsDevice): void
}

class GeofenceCheckpointService <<Service>> {
  --
  + recordArrivalIfEligible(...): boolean
}

class TrackingSnapshotService <<Service>> {
  --
  + locationsForPlan(planId: UUID): List<TrackerLocationView>
  + snapshot(planId: UUID): TrackingSnapshotResponse
}

class TrackingSseService <<Service>> {
  --
  + open(ticket: String): SseEmitter
  + publishEvent(planId: UUID, eventName: String, data: Object): void
}

class CheckpointProgressService <<Service>> {
  --
  + completeCheckpoint(...): void
  + getProgress(planId: UUID): ProgressDto
}

interface IncidentService {
  + createIncident(request, actorId: UUID): IncidentReport
}
class IncidentServiceImpl {
  - notificationService: NotificationService
  --
  + createIncident(request, actorId): IncidentReport
}
IncidentService <|.. IncidentServiceImpl

class IncidentReviewService <<Service>> {
  --
  + acknowledge(incidentId: UUID, actorId: UUID): IncidentReport
  + escalate(incidentId: UUID, actorId: UUID): IncidentReport
  + resolve(incidentId: UUID, actorId: UUID, note: String): IncidentReport
}

class TourMediaService <<Service>> {
  --
  + upload(tourId: UUID, file, actorId: UUID): TourMedia
  + moderate(mediaId: UUID, approve: boolean, actorId: UUID): TourMedia
  + getTourTimeline(tourId: UUID, viewerId: UUID): List<TourMedia>
}

class MqttTelemetryListener <<Component>> {
  - telemetryIngestService: TelemetryIngestService
  --
  + handleMessage(topic: String, payload: String): void
}

class TelemetryController <<RestController>> {
  --
  + ingestTelemetry(request): ApiResponse
}
class TrackingRealtimeController <<RestController>> {
  --
  + createTicket(request, auth): ApiResponse
  + stream(ticket): SseEmitter
}
class LocationSnapshotController <<RestController>> {
  --
  + locations(operationPlanId: UUID): ApiResponse
}
class IncidentController <<RestController>> {
  --
  + create(request, auth): ApiResponse
}
class IncidentManagementController <<RestController>> {
  --
  + acknowledge(id, auth): ApiResponse
  + resolve(id, auth): ApiResponse
}
class TourMediaController <<RestController>> {
  --
  + upload(...): ApiResponse
  + moderate(mediaId, request): ApiResponse
}

TelemetryController --> TelemetryIngestService
MqttTelemetryListener --> TelemetryIngestService
TelemetryIngestService --> TelemetrySignatureVerifier
TelemetryIngestService --> TelemetrySyncProcessor
TelemetrySyncProcessor --> GeofenceCheckpointService
TelemetrySyncProcessor --> TrackingSseService
TrackingRealtimeController --> TrackingSseService
LocationSnapshotController --> TrackingSnapshotService
IncidentController --> IncidentService
IncidentManagementController --> IncidentReviewService
TourMediaController --> TourMediaService
@enduml
```

### 6.3 Sequence — Live Map Load (Tour Manager → Web)

```plantuml
@startuml
title WF4.1 Web Tracking Dashboard + SSE
skinparam sequenceArrowThickness 2

actor "Tour Manager" as TM
boundary "VentourKids Web\n(/tracking)" as Web
control "LocationSnapshotController" as LocCtrl
control "TrackingRealtimeController" as RtCtrl
control "TrackingSnapshotService" as Snap
control "TrackingRealtimeTicketService" as Tickets
control "TrackingSseService" as Sse
database "PostgreSQL" as DB

TM -> Web : 1. Open tracking dashboard\nselect operation plan
activate Web
Web -> LocCtrl : 2. GET /api/v1/tracking/locations?operationPlanId=
activate LocCtrl
LocCtrl -> Snap : 3. locationsForPlan(planId)
activate Snap
Snap -> DB : 4. SELECT assignments + last_location
activate DB
DB --> Snap : rows
deactivate DB
Snap --> LocCtrl : List<TrackerLocationView>
deactivate Snap
LocCtrl --> Web : 200 locations
deactivate LocCtrl
Web -> Web : 5. Render map markers

Web -> RtCtrl : 6. POST /api/v1/tracking/realtime/ticket
activate RtCtrl
RtCtrl -> Tickets : 7. create(auth, planId)
activate Tickets
Tickets --> RtCtrl : ticket + streamUrl
deactivate Tickets
RtCtrl --> Web : 200 ticket
deactivate RtCtrl

Web -> RtCtrl : 8. GET SSE stream?ticket=
activate RtCtrl
RtCtrl -> Sse : 9. open(ticket)
activate Sse
Sse --> Web : SseEmitter connected
note right of Sse
  Later: location.updated /
  alert.updated / checkpoint.updated
  push on same emitter
end note
deactivate Sse
deactivate RtCtrl
Web --> TM : 10. Live map ready
deactivate Web
@enduml
```

### 6.4 Sequence — MQTT Telemetry (Operator → GPS Emulator → Backend)

```plantuml
@startuml
title WF4 Telemetry Ingest via GPS Emulator (MQTT)
skinparam sequenceArrowThickness 2

actor "Field Operator / Dev" as Ops
boundary "GPS Emulator\n(Flutter UI)" as Emu
control "Mosquitto Broker" as Mqtt
control "MqttTelemetryListener" as L
control "TelemetryIngestService" as S
control "TelemetrySignatureVerifier" as Sig
control "TelemetrySyncProcessor" as Sync
control "TelemetryEventRepository" as Repo
database "PostgreSQL" as DB

Ops -> Emu : 1. Enter credentialRef/secret/\nmqttPassword, Connect, Send GPS
activate Emu
Emu -> Emu : 2. Build HMAC v2 +\nrecordedAt epoch ms
Emu -> Mqtt : 3. CONNECT authenticateAs\n(device_{code.lower}, password)
activate Mqtt
Mqtt --> Emu : CONNACK
Emu -> Mqtt : 4. PUBLISH .../devices/{mqttUsername}/telemetry
Mqtt -> L : 5. onMessage(topic, payload)
activate L
deactivate Mqtt

L -> S : 6. ingestTelemetry(request)
activate S
S -> Sig : 7. verify HMAC
activate Sig
Sig --> S : ok / fail
deactivate Sig

alt invalid signature / credentialRef
  S --> L : INVALID_DEVICE_CREDENTIAL
  L -> L : log + discard
else accepted
  S -> Repo : 8. save(TelemetryEvent)
  activate Repo
  Repo -> DB : 9. INSERT telemetry_events
  activate DB
  DB --> Repo : event
  deactivate DB
  Repo --> S : event
  deactivate Repo
  S -> Sync : 10. processTelemetry(event, device)
  activate Sync
  Sync --> S : SSE / geofence / alerts
  deactivate Sync
  S --> L : accepted
  deactivate S
end
deactivate L
Emu --> Ops : 11. UI shows sent / connected
deactivate Emu
@enduml
```

### 6.5 Sequence — Create Incident (Guide → Mobile)

```plantuml
@startuml
title WF4.3 Create Incident from Mobile
skinparam sequenceArrowThickness 2

actor "Tour Guide" as Guide
boundary "VentourKids Mobile" as App
control "IncidentController" as Ctrl
control "IncidentServiceImpl" as Svc
control "IncidentReportRepository" as Repo
control "NotificationService" as Notif
database "PostgreSQL" as DB

Guide -> App : 1. Fill incident form\n+ attach evidence
activate App
App -> Ctrl : 2. POST /api/v1/incidents
activate Ctrl
Ctrl -> Svc : 3. createIncident(request, actorId)
activate Svc
Svc -> Repo : 4. save(IncidentReport OPEN)
activate Repo
Repo -> DB : 5. INSERT incident_reports
activate DB
DB --> Repo : row
deactivate DB
Repo --> Svc : IncidentReport
deactivate Repo
Svc -> Notif : 6. createInApp(INCIDENT_ALERT, ...)
activate Notif
Notif -> DB : 7. INSERT notifications +\nnotification_recipients
activate DB
DB --> Notif : ok
deactivate DB
Notif --> Svc : notificationId
deactivate Notif
Svc --> Ctrl : incident
deactivate Svc
Ctrl --> App : 200 incidentId
deactivate Ctrl
App --> Guide : 8. Show created incident
deactivate App
@enduml
```

---

## 7. WF5 — Tour Closing & Evaluation

### 7.1 Scope

Final attendance → student handover → GPS device return/inspect → hard gates → `completeTour` → generate/approve report → school/parent feedback.

**Actors:** Tour Guide, Teacher, Tour Operator / Tour Manager, School / Parent.

### 7.2 Class Diagram

```plantuml
@startuml
title WF5 - Tour Closing Evaluation Class Diagram
skinparam classAttributeIconSize 0
skinparam ClassHeaderBackgroundColor #D5E8F0
hide circle

interface "JpaRepository<T,ID>" as JpaRepository <<Spring>> {
  + save(entity: T): T
}

enum TourClosingStatus {
  IN_PROGRESS
  READY_TO_COMPLETE
  COMPLETED
  REJECTED
}

enum OperationPlanStatus {
  IN_PROGRESS
  COMPLETED
}

class TourClosingChecklist <<Entity>> {
  - id: UUID
  - operationPlanId: UUID
  - status: TourClosingStatus
  - finalAttendanceConfirmedAt: Instant
  - handoverConfirmedAt: Instant
  - devicesReturnedAt: Instant
  - devicesInspectedAt: Instant
  - reportGeneratedAt: Instant
  - reportApprovedAt: Instant
  - completedAt: Instant
  - createdAt: Instant
  - updatedAt: Instant
}
TourClosingChecklist ..> TourClosingStatus

class ClosingGates <<DTO>> {
  + finalAttendance: FinalAttendanceGate
  + handover: HandoverGate
  + devices: DevicesGate
  + incidents: IncidentsGate
  + report: ReportGate
  + readyToComplete: boolean
}

class OperationPlan <<Entity>> {
  - id: UUID
  - status: OperationPlanStatus
}
OperationPlan ..> OperationPlanStatus
OperationPlan "1" o-- "0..1" TourClosingChecklist

interface TourClosingChecklistRepository {
  + findByOperationPlanId(planId: UUID): Optional<TourClosingChecklist>
}
JpaRepository <|-- TourClosingChecklistRepository
TourClosingChecklistRepository ..> TourClosingChecklist : manages

class TourClosingService <<Service>> {
  - tourClosingChecklistRepository: TourClosingChecklistRepository
  - operationPlanService: OperationPlanService
  - checkpointProgressService: CheckpointProgressService
  - closingReportExportService: ClosingReportExportService
  --
  + getOrCreate(planId: UUID): TourClosingChecklist
  + readyCheck(planId: UUID): ClosingGates
  + confirmFinalAttendance(planId: UUID, actorId: UUID): TourClosingChecklist
  + confirmHandover(planId: UUID, actorId: UUID): TourClosingChecklist
  + syncHandoverAfterDropoff(planId: UUID): void
  + returnDevices(planId: UUID, request, actorId: UUID): TourClosingChecklist
  + inspectDevices(planId: UUID, request, actorId: UUID): TourClosingChecklist
  + refreshIncidents(planId: UUID): TourClosingChecklist
  + tryAutoCompleteIfReady(planId: UUID): boolean
  + completeTour(planId: UUID, actorId: UUID): TourClosingChecklist
  + generateReport(planId: UUID, actorId: UUID): TourClosingChecklist
  + exportReportDoc(planId: UUID): byte[]
  + approveReport(planId: UUID, actorId: UUID): TourClosingChecklist
  + rejectReport(planId: UUID, actorId: UUID, reason: String): TourClosingChecklist
  + submitFeedback(planId: UUID, request, actorId: UUID): void
}

class ClosingReportExportService <<Service>> {
  --
  + exportDoc(planId: UUID): byte[]
}

class CheckpointProgressService <<Service>> {
  --
  + completeCheckpoint(...): void
}

interface OperationPlanService {
  + completeManually(planId: UUID): OperationPlan
}

class TourClosingController <<RestController>> {
  --
  + getChecklist(planId): ApiResponse
  + readyCheck(planId): ApiResponse
  + confirmFinalAttendance(planId, auth): ApiResponse
  + confirmHandover(planId, auth): ApiResponse
  + returnDevices(planId, request, auth): ApiResponse
  + inspectDevices(planId, request, auth): ApiResponse
  + completeTour(planId, auth): ApiResponse
  + generateReport(planId, auth): ApiResponse
  + approveReport(planId, auth): ApiResponse
  + rejectReport(planId, request, auth): ApiResponse
  + submitFeedback(planId, request, auth): ApiResponse
}

TourClosingController --> TourClosingService
TourClosingService --> TourClosingChecklistRepository
TourClosingService --> OperationPlanService
TourClosingService --> CheckpointProgressService
TourClosingService --> ClosingReportExportService
TourClosingService ..> ClosingGates : returns
@enduml
```

### 7.3 Sequence — Confirm Handover & Complete Tour (Guide/Ops → Web/Mobile)

```plantuml
@startuml
title WF5 Handover Gates → completeTour
skinparam sequenceArrowThickness 2

actor "Tour Guide" as Guide
actor "Tour Operator" as Ops
boundary "VentourKids Mobile" as Mobile
boundary "VentourKids Web Portal" as Web
control "TourClosingController" as Ctrl
control "TourClosingService" as Svc
control "TourClosingChecklistRepository" as Repo
control "OperationPlanServiceImpl" as PlanSvc
database "PostgreSQL" as DB

Guide -> Mobile : 1. Confirm student handover
activate Mobile
Mobile -> Ctrl : 2. POST .../closing/handover/confirm
activate Ctrl
Ctrl -> Svc : 3. confirmHandover(planId, actorId)
activate Svc
Svc -> Repo : 4. save(checklist.handoverConfirmedAt)
activate Repo
Repo -> DB : 5. UPDATE tour_closing_checklist
activate DB
DB --> Repo : ok
deactivate DB
Repo --> Svc : checklist
deactivate Repo
Svc --> Ctrl : checklist
deactivate Svc
Ctrl --> Mobile : 200
deactivate Ctrl
Mobile --> Guide : Handover confirmed
deactivate Mobile

Ops -> Web : 6. Open closing ready-check
activate Web
Web -> Ctrl : 7. GET .../closing/ready-check
activate Ctrl
Ctrl -> Svc : 8. readyCheck(planId)
activate Svc
Svc --> Ctrl : ClosingGates
deactivate Svc
Ctrl --> Web : 200 gates
deactivate Ctrl

alt gates not ready
  Web --> Ops : Show failed gates
else readyToComplete
  Ops -> Web : 9. Complete tour
  Web -> Ctrl : 10. POST .../closing/complete
  activate Ctrl
  Ctrl -> Svc : 11. completeTour(planId, actorId)
  activate Svc
  Svc -> Svc : 12. assert all hard gates
  Svc -> PlanSvc : 13. completeManually(planId)
  activate PlanSvc
  PlanSvc -> DB : 14. UPDATE operation_plans COMPLETED
  activate DB
  DB --> PlanSvc : ok
  deactivate DB
  PlanSvc --> Svc : plan
  deactivate PlanSvc
  Svc -> Repo : 15. save(status COMPLETED)
  activate Repo
  Repo -> DB : 16. UPDATE checklist
  activate DB
  DB --> Repo : ok
  deactivate DB
  Repo --> Svc : checklist
  deactivate Repo
  Svc --> Ctrl : checklist COMPLETED
  deactivate Svc
  Ctrl --> Web : 200
  deactivate Ctrl
  Web --> Ops : Tour closed
  deactivate Web
end
@enduml
```

### 7.4 Sequence — Generate & Approve Report (Ops/TM → Web)

```plantuml
@startuml
title WF5 Generate / Approve Closing Report
skinparam sequenceArrowThickness 2

actor "Tour Operator" as Ops
actor "Tour Manager" as TM
boundary "VentourKids Web Portal" as Web
control "TourClosingController" as Ctrl
control "TourClosingService" as Svc
control "ClosingReportExportService" as Export
control "TourClosingChecklistRepository" as Repo
database "PostgreSQL" as DB

Ops -> Web : 1. Generate tour report
activate Web
Web -> Ctrl : 2. POST .../closing/report/generate
activate Ctrl
Ctrl -> Svc : 3. generateReport(planId, actorId)
activate Svc
Svc -> Repo : 4. save(reportGeneratedAt)
activate Repo
Repo -> DB : 5. UPDATE checklist
activate DB
DB --> Repo : ok
deactivate DB
Repo --> Svc : checklist
deactivate Repo
Svc --> Ctrl : checklist
deactivate Svc
Ctrl --> Web : 200
deactivate Ctrl

Ops -> Web : 6. Download DOCX
Web -> Ctrl : 7. GET .../closing/report/export
activate Ctrl
Ctrl -> Svc : 8. exportReportDoc(planId)
activate Svc
Svc -> Export : 9. exportDoc(planId)
activate Export
Export --> Svc : bytes
deactivate Export
Svc --> Ctrl : file
deactivate Svc
Ctrl --> Web : 200 application/docx
deactivate Ctrl
Web --> Ops : File downloaded
deactivate Web

TM -> Web : 10. Approve report
activate Web
Web -> Ctrl : 11. POST .../closing/report/approve
activate Ctrl
Ctrl -> Svc : 12. approveReport(planId, actorId)
activate Svc
Svc -> Repo : 13. save(reportApprovedAt)
activate Repo
Repo -> DB : 14. UPDATE
activate DB
DB --> Repo : ok
deactivate DB
Repo --> Svc : checklist
deactivate Repo
Svc --> Ctrl : checklist
deactivate Svc
Ctrl --> Web : 200
deactivate Ctrl
Web --> TM : Report approved
deactivate Web
@enduml
```

---

## 8. Cross-cutting Notes

### 8.1 Notifications

`NotificationService.createInApp` persists inbox rows and optionally pushes FCM (`FcmPushService`) when `notification.fcm.enabled=true`. SSE (`NotificationRealtimePublisher`) updates open clients only.

### 8.2 Consent model

- Parental opt-in scope for field face ops: **`FACE_ATTENDANCE`** only.
- GPS / media / livestream are **mandatory tour terms** (acknowledged in consent package), not separate authorization rows for MVP visibility gates.

### 8.3 Operational identity

`operation_plans.id` is the tour identity. Legacy API fields named `tourInstanceId` alias the same UUID.

### 8.4 Related documents

| Doc | Role |
|-----|------|
| `03-Design/Report4_Software_Design_Document.md` | Capstone Report 4 (module-oriented) |
| `03-Design/workflows/KTBMS-WF-000_Overview.md` | Workflow index + PlantUML convention |
| `04-Implement/workflows/KTBMS-WORKFLOW-DIAGRAMS-00x_*.md` | Implementation diagram packs per WF |
| `04-Implement/tracking/product/TRACKING_PRODUCT_INTEGRATION_EDS.md` | Tracking EDS (detailed GPS/MQTT) |

---

# End of Document
