# WF1 — Booking, Proposal & Contract Upload

| Field | Value |
|-------|-------|
| **Document ID** | `KTBMS-WORKFLOW-DIAGRAMS-001` |
| **Main Workflow** | WF1 — Booking, Proposal & Contract Upload |
| **Package** | `com.ventourkids.features.booking` |
| **Frontend** | `ventourkid-web/src/features/booking` |

---

## WF1.1 — Tạo Booking Request (School / Sales)

**Actors:** School Representative, Sales Staff  
**Trạng thái:** ✅ Đã triển khai

### Class Diagram

```plantuml
@startuml
title WF1.1 - Create Booking Request

package "Controller" {
  class BookingController {
    +create(request): BookingResponse
    +list(): List~BookingResponse~
    +get(id): BookingResponse
  }
  class BookingActorResolver
  class BookingActor {
    +accountId: UUID
    +roles: Set~String~
    +profileId: UUID
  }
}

package "Service" {
  interface BookingService
  class BookingServiceImpl
  class BookingStateMachineImpl
}

package "Entity" {
  class Booking {
    +id: UUID
    +status: BookingStatus
    +channel: BookingChannel
    +schoolId: UUID
    +assignedSalesId: UUID
  }
  enum BookingStatus
  enum BookingChannel {
    ONLINE
    OFFLINE
  }
  class BookingStatusHistory
}

package "DTO" {
  class CreateBookingRequest
  class BookingResponse
}

BookingController --> BookingServiceImpl
BookingController --> BookingActorResolver
BookingActorResolver ..> BookingActor
BookingServiceImpl --> BookingRepository
BookingServiceImpl --> BookingStateMachineImpl
BookingServiceImpl ..> Booking
Booking ..> BookingStatus
Booking ..> BookingChannel
@enduml
```

### State Chart

```plantuml
@startuml
title WF1.1 - Booking Status (creation phase)

[*] --> DRAFT : create (internal)
DRAFT --> PENDING : SUBMIT
PENDING --> IN_CONSULTATION : CLAIM (Sales)
PENDING --> CANCELLED : CANCEL

note right of PENDING
  School: POST /api/v1/bookings
  Sales OFFLINE: POST /api/v1/bookings
  channel=ONLINE | OFFLINE
end note
@enduml
```

### Sequence Diagram

```plantuml
@startuml
title WF1.1 - Create Booking Request

actor "School Rep" as School
actor "Sales Staff" as Sales
participant "BookingController" as C
participant "BookingServiceImpl" as S
participant "BookingStateMachineImpl" as SM
database "bookings" as DB

alt School creates (ONLINE)
  School -> C : POST /api/v1/bookings
  C -> S : create(request, actor)
  S -> DB : save Booking (DRAFT)
  S -> SM : transition(SUBMIT)
  SM -> DB : status = PENDING
  C --> School : BookingResponse
else Sales creates (OFFLINE)
  Sales -> C : POST /api/v1/bookings\n(channel=OFFLINE, managedSchool)
  C -> S : create(request, actor)
  S -> DB : save Booking
  S -> SM : transition(SUBMIT)
  C --> Sales : BookingResponse (PENDING)
end
@enduml
```

---

## WF1.2 — Sales Claim & Tư vấn

**Actors:** Sales Staff  
**Trạng thái:** ✅ Đã triển khai

### Class Diagram

```plantuml
@startuml
title WF1.2 - Sales Claim Booking

class BookingController {
  +claim(id): BookingResponse
  +decline(id): BookingResponse
}

class BookingServiceImpl {
  +claim(id, actor)
  +decline(id, actor)
}

class BookingStateMachineImpl {
  +transition(booking, event)
}

enum BookingTransitionEvent {
  CLAIM
  CANCEL
}

BookingController --> BookingServiceImpl
BookingServiceImpl --> BookingStateMachineImpl
@enduml
```

### State Chart

```plantuml
@startuml
title WF1.2 - Claim transition

PENDING --> IN_CONSULTATION : CLAIM
PENDING --> PENDING : DECLINE\n(round-robin reassign)
IN_CONSULTATION --> CANCELLED : CANCEL
@enduml
```

### Sequence Diagram

```plantuml
@startuml
title WF1.2 - Sales Claim Booking

actor "Sales Staff" as Sales
participant "BookingController" as C
participant "BookingServiceImpl" as S
participant "BookingStateMachineImpl" as SM
database "bookings" as DB

Sales -> C : PATCH /api/v1/bookings/{id}/claim
C -> S : claim(id, actor)
S -> SM : transition(CLAIM)
SM -> DB : status = IN_CONSULTATION\nassignedSalesId = actor
C --> Sales : BookingResponse

opt Decline
  Sales -> C : PATCH /api/v1/bookings/{id}/decline
  S -> DB : reassign to next Sales
  C --> Sales : BookingResponse (PENDING)
end
@enduml
```

---

## WF1.3 — Tạo & Gửi Proposal

**Actors:** Sales Staff  
**Trạng thái:** ✅ Đã triển khai

### Class Diagram

```plantuml
@startuml
title WF1.3 - Create & Send Proposal

class BookingVersionController {
  +createProposal(bookingId, request)
  +getActive(bookingId)
  +getProposalTemplate(bookingId)
}

class BookingVersionServiceImpl {
  +createProposal()
  +findActive()
}

class BookingVersion {
  +id: UUID
  +bookingId: UUID
  +versionNo: int
  +status: BookingVersionStatus
  +itineraryItems: JSONB
  +vehicles: JSONB
}

enum BookingVersionStatus {
  SENT
  ACCEPTED
  VOID
}

class CreateProposalRequest
class BookingVersionResponse

BookingVersionController --> BookingVersionServiceImpl
BookingVersionServiceImpl --> BookingVersionRepository
BookingVersionServiceImpl --> BookingStateMachineImpl
BookingVersion ..> BookingVersionStatus
@enduml
```

### State Chart

```plantuml
@startuml
title WF1.3 - Proposal version status

state "Booking" as B {
  IN_CONSULTATION --> PROPOSAL_SENT : PROPOSAL_CREATED
}

state "BookingVersion" as V {
  [*] --> SENT : createProposal
  SENT --> VOID : new version created
}
@enduml
```

### Sequence Diagram

```plantuml
@startuml
title WF1.3 - Create & Send Proposal

actor "Sales Staff" as Sales
participant "BookingVersionController" as C
participant "BookingVersionServiceImpl" as S
participant "BookingStateMachineImpl" as SM
database "booking_versions" as DB

Sales -> C : GET /bookings/{id}/proposal-template
C --> Sales : ProposalTemplateResponse

Sales -> C : POST /bookings/{id}/versions
C -> S : createProposal(bookingId, request)
S -> DB : save BookingVersion (SENT, versionNo++)
S -> SM : transition(PROPOSAL_CREATED)
SM -> DB : booking.status = PROPOSAL_SENT
C --> Sales : BookingVersionResponse
@enduml
```

---

## WF1.4 — School Duyệt / Yêu cầu sửa Proposal

**Actors:** School Representative, Sales Staff  
**Trạng thái:** ✅ Đã triển khai

### Class Diagram

```plantuml
@startuml
title WF1.4 - Proposal Review & Revision

class BookingVersionController {
  +accept(versionId)
  +reject(versionId)
}

class BookingVersionServiceImpl {
  +accept(versionId, actor)
  +reject(versionId, actor)
}

enum ProposalDecisionSource {
  SCHOOL_ONLINE
  SALES_RECORDED
  CONTRACT_SIGNED
}

BookingVersionController --> BookingVersionServiceImpl
@enduml
```

### State Chart

```plantuml
@startuml
title WF1.4 - Proposal decision loop

state "BookingVersion" as V {
  SENT --> ACCEPTED : accept
  SENT --> VOID : reject → new version
}

state "Booking" as B {
  PROPOSAL_SENT --> ACCEPTED : PROPOSAL_ACCEPTED
  PROPOSAL_SENT --> IN_CONSULTATION : PROPOSAL_REJECTED
  IN_CONSULTATION --> PROPOSAL_SENT : PROPOSAL_CREATED (revision)
}
@enduml
```

### Sequence Diagram

```plantuml
@startuml
title WF1.4 - Proposal Review & Revision Loop

actor "School Rep" as School
actor "Sales Staff" as Sales
participant "BookingVersionController" as C
participant "BookingVersionServiceImpl" as S

alt Approve
  School -> C : PATCH /booking-versions/{id}/accept
  C -> S : accept(id, actor)
  S --> School : BookingVersionResponse (ACCEPTED)
  note right: booking.status = ACCEPTED
else Reject → Revise
  School -> C : PATCH /booking-versions/{id}/reject
  C -> S : reject(id, actor)
  S --> School : OK
  note right: booking.status = IN_CONSULTATION
  Sales -> C : POST /bookings/{id}/versions
  C -> S : createProposal (new version)
  S --> Sales : BookingVersionResponse (SENT)
end
@enduml
```

---

## WF1.5 — Contract Draft & TM Pre-sign Review

**Actors:** Sales Staff, Tour Manager  
**Trạng thái:** ✅ Đã triển khai (mở rộng so với design gốc — ADR-ALT-02)

### Class Diagram

```plantuml
@startuml
title WF1.5 - Contract Draft & Pre-sign Review

class ContractController {
  +createDraft(bookingVersionId)
  +updateClauses(contractId)
  +submitReview(contractId)
  +approve(contractId)
  +reject(contractId)
}

class ContractServiceImpl {
  +createDraft()
  +updateClauses()
  +submitReview()
  +approve()
  +reject()
}

class ContractTemplateService
class ContractExportService

class Contract {
  +id: UUID
  +bookingVersionId: UUID
  +status: ContractStatus
  +clauseSnapshots: JSONB
  +signedFileUrl: String
}

class ContractTemplate
class ContractClauseSnapshot

enum ContractStatus {
  DRAFT
  PENDING_REVIEW
  APPROVED_FOR_SIGNING
  SIGNED
  REJECTED
}

ContractController --> ContractServiceImpl
ContractServiceImpl --> ContractTemplateService
ContractServiceImpl --> ContractExportService
ContractServiceImpl --> AwsS3ContractStorageService
Contract ..> ContractStatus
@enduml
```

### State Chart

```plantuml
@startuml
title WF1.5 - Contract lifecycle (pre-sign review)

[*] --> DRAFT : createDraft from template
DRAFT --> PENDING_REVIEW : submitReview
DRAFT --> APPROVED_FOR_SIGNING : submitReview\n(auto-approve if matches template)
PENDING_REVIEW --> APPROVED_FOR_SIGNING : approve (TM)
PENDING_REVIEW --> DRAFT : reject (TM)
APPROVED_FOR_SIGNING --> SIGNED : attachSignedFile
@enduml
```

### Sequence Diagram

```plantuml
@startuml
title WF1.5 - Contract Draft & TM Review

actor "Sales Staff" as Sales
actor "Tour Manager" as TM
participant "ContractController" as C
participant "ContractServiceImpl" as S
database "contracts" as DB

Sales -> C : POST /booking-versions/{id}/contracts
C -> S : createDraft()
S -> DB : Contract (DRAFT + clause snapshots)
C --> Sales : ContractResponse

Sales -> C : PATCH /contracts/{id}/clauses
C -> S : updateClauses()

Sales -> C : PATCH /contracts/{id}/submit-review
C -> S : submitReview()

alt Needs TM review
  S -> DB : status = PENDING_REVIEW
  TM -> C : PATCH /contracts/{id}/approve
  C -> S : approve()
  S -> DB : status = APPROVED_FOR_SIGNING
else Auto-approve
  S -> DB : status = APPROVED_FOR_SIGNING
end

opt TM rejects
  TM -> C : PATCH /contracts/{id}/reject
  S -> DB : status = DRAFT + rejectionReason
end
@enduml
```

---

## WF1.6 — Upload PDF đã ký & Finalize (Confirmed)

**Actors:** Sales Staff, KTBMS System, Operations Staff  
**Trạng thái:** ✅ Đã triển khai

### Class Diagram

```plantuml
@startuml
title WF1.6 - Upload Signed PDF & Finalize

class ContractController {
  +attachSignedFile(contractId, file)
  +finalize(contractId)
}

class ContractServiceImpl {
  +attachSignedFile()
  +finalizeSignedContract()
}

class AwsS3ContractStorageService {
  +store(pdf): url
}

class OperationPlanService {
  +ensureForConfirmedBooking(bookingId)
}

class BookingStateMachineImpl

ContractController --> ContractServiceImpl
ContractServiceImpl --> AwsS3ContractStorageService
ContractServiceImpl --> OperationPlanService
ContractServiceImpl --> BookingStateMachineImpl
@enduml
```

### State Chart

```plantuml
@startuml
title WF1.6 - Finalize booking

state "Contract" as C {
  APPROVED_FOR_SIGNING --> SIGNED : attachSignedFile (PDF ≤10MB)
}

state "Booking" as B {
  ACCEPTED --> CONFIRMED : TOUR_CONFIRMED (finalize)
  note right of CONFIRMED
    OperationPlan stub created
    (PENDING_PLANNING)
  end note
}
@enduml
```

### Sequence Diagram

```plantuml
@startuml
title WF1.6 - Upload Signed PDF & Finalize

actor "Sales Staff" as Sales
participant "ContractController" as C
participant "ContractServiceImpl" as CS
participant "AwsS3ContractStorageService" as S3
participant "OperationPlanService" as OP
participant "BookingStateMachineImpl" as SM
database "contracts" as DB

Sales -> C : PATCH /contracts/{id}/signed-file\n(multipart PDF)
C -> CS : attachSignedFile()
CS -> S3 : store PDF
S3 --> CS : signedFileUrl
CS -> DB : contract.status = SIGNED
C --> Sales : ContractResponse

Sales -> C : PATCH /contracts/{id}/finalize
C -> CS : finalizeSignedContract()
CS -> SM : transition(TOUR_CONFIRMED)
SM -> DB : booking.status = CONFIRMED
CS -> OP : ensureForConfirmedBooking(bookingId)
OP --> CS : OperationPlan (PENDING_PLANNING)
C --> Sales : ContractResponse

note over OP
  Operations Staff nhận tour
  để bắt đầu WF2
end note
@enduml
```
