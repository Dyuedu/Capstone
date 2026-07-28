# WF1 – Booking, Proposal & Contract Upload

> Package: `com.ventourkids.features.booking`  
> Web: `ventourkid-web/src/features/booking`

```plantuml
@startuml
title WF1 - Sub-flow Decomposition
left to right direction
rectangle "SF1.1\nCreate Booking" as S11 #90EE90
rectangle "SF1.2\nClaim &\nCreate Proposal" as S12 #90EE90
rectangle "SF1.3\nAccept / Reject\nProposal" as S13 #90EE90
rectangle "SF1.4\nContract &\nSigned PDF" as S14 #90EE90
rectangle "SF1.5\nFinalize\nCONFIRMED" as S15 #90EE90
rectangle "SF1.6\nExpiry /\nInvoice" as S16 #FFCCCC
S11 --> S12 --> S13 --> S14 --> S15
S12 ..> S16
legend right
  |<#90EE90> Implemented |
  |<#FFCCCC> Incomplete (empty) |
endlegend
@enduml
```

---

<a id="sf11"></a>
# SF1.1 – Create Booking (ONLINE / OFFLINE)

**Status:** ✅ Implemented  
**API:** `POST /api/v1/bookings`

## Class Diagram

```plantuml
@startuml SF11_Class
skinparam classAttributeIconSize 0

class Booking {
  + id: UUID
  + schoolRepresentativeProfileId: UUID
  + schoolId: UUID?
  + tourPackageId: UUID?
  + salesStaffProfileId: UUID?
  + status: BookingStatus
  + channel: BookingChannel
  + expectedStudentCount: int
  + targetGrade: String?
  + desiredTourDate: LocalDate
  + specialRequirements: String?
  + version: long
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

class BookingController
class BookingService
class BookingRepository
class BookingStateMachine
class ManagedSchoolService

Booking --> BookingStatus
Booking --> BookingChannel
BookingController --> BookingService
BookingService --> BookingRepository
BookingService --> BookingStateMachine
BookingService ..> ManagedSchoolService
@enduml
```

## State Chart

```plantuml
@startuml SF11_State
[*] --> DRAFT : create
DRAFT --> PENDING : SUBMIT
PENDING --> CANCELLED : CANCEL / decline
note right of PENDING
  ONLINE: round-robin assign Sales
  OFFLINE: Sales tạo thay trường
end note
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF11_Seq
actor "School Rep / Sales" as Actor
boundary "VentourKids Web Portal" as Portal
control "BookingController" as Controller
control "BookingService" as Service
control "BookingRepository" as Repo
database "Database" as DB

Actor -> Portal : 1. fillBookingForm(bookingInfo)
activate Portal
Portal -> Controller : 2. createBooking(bookingInfo)
activate Controller
Controller -> Service : 3. validateAndCreateBooking(bookingInfo)
activate Service

alt validation success
  Service -> Repo : 4. saveBooking(booking)
  activate Repo
  Repo -> DB : 5. insert(booking)
  activate DB
  DB --> Repo : 6. :Booking
  deactivate DB
  Repo --> Service : 7. :Booking
  deactivate Repo
  Service -> Repo : 8. updateBookingStatus(bookingId, PENDING)
  activate Repo
  Repo -> DB : 9. update(booking)
  activate DB
  DB --> Repo : 10. :updated
  deactivate DB
  Repo --> Service : 11. :updated
  deactivate Repo
  Service --> Controller : 12. :BookingResult [bookingId, status=PENDING]
  deactivate Service
  Controller --> Portal : 13. :ResponseDTO [status=PENDING]
  deactivate Controller
  Portal --> Actor : 14. displayBookingCreated()
  deactivate Portal
else validation failure
  Service --> Controller : 4. :ValidationException
  deactivate Service
  Controller --> Portal : 5. :ResponseDTO [errors=validationErrors]
  deactivate Controller
  Portal --> Actor : 6. displayValidationErrors()
  deactivate Portal
end
@enduml
```

---

<a id="sf12"></a>
# SF1.2 – Claim & Create Proposal

**Status:** ✅ Implemented  
**API:** `PATCH /api/v1/bookings/{id}/claim`, `POST /api/v1/bookings/{id}/versions`

## Class Diagram

```plantuml
@startuml SF12_Class
skinparam classAttributeIconSize 0

class Booking
class BookingVersion {
  + id: UUID
  + versionNo: int
  + numberOfStudents: int
  + pricePerStudent: BigDecimal
  + totalAmount: BigDecimal
  + status: BookingVersionStatus
  + itineraryItems: List
  + vehicles: List
}

enum BookingVersionStatus {
  SENT
  ACCEPTED
  VOID
}

class BookingVersionController
class BookingVersionService
class BookingVersionRepository
class BookingItineraryItem
class BookingVersionVehicle

Booking "1" *-- "0..*" BookingVersion
BookingVersion --> BookingVersionStatus
BookingVersion *-- BookingItineraryItem
BookingVersion *-- BookingVersionVehicle
BookingVersionController --> BookingVersionService
BookingVersionService --> BookingVersionRepository
@enduml
```

## State Chart

```plantuml
@startuml SF12_State
state Booking {
  PENDING --> IN_CONSULTATION : CLAIM
  IN_CONSULTATION --> PROPOSAL_SENT : PROPOSAL_CREATED
  PROPOSAL_SENT --> PROPOSAL_SENT : new version\n(old → VOID)
}
state Proposal {
  [*] --> SENT : createProposal
  SENT --> VOID : superseded
}
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF12_Seq
actor "Sales Staff" as Actor
boundary "VentourKids Web Portal" as Portal
control "BookingVersionController" as Controller
control "BookingVersionService" as Service
control "BookingVersionRepository" as Repo
database "Database" as DB

Actor -> Portal : 1. fillProposalForm(proposalInfo)
activate Portal
Portal -> Controller : 2. createProposal(bookingId, proposalInfo)
activate Controller
Controller -> Service : 3. validateAndCreateProposal(bookingId, proposalInfo)
activate Service

alt validation success
  Service -> Repo : 4. voidPreviousSentVersions(bookingId)
  activate Repo
  Repo -> DB : 5. update(status=VOID)
  activate DB
  DB --> Repo : 6. :updated
  deactivate DB
  Repo --> Service : 7. :updated
  deactivate Repo
  Service -> Repo : 8. saveProposal(BookingVersion)
  activate Repo
  Repo -> DB : 9. insert(booking_version)
  activate DB
  DB --> Repo : 10. :BookingVersion
  deactivate DB
  Repo --> Service : 11. :BookingVersion
  deactivate Repo
  Service -> Repo : 12. updateBookingStatus(bookingId, PROPOSAL_SENT)
  activate Repo
  Repo -> DB : 13. update(booking)
  activate DB
  DB --> Repo : 14. :updated
  deactivate DB
  Repo --> Service : 15. :updated
  deactivate Repo
  Service --> Controller : 16. :ProposalResult [versionId, status=SENT]
  deactivate Service
  Controller --> Portal : 17. :ResponseDTO [status=PROPOSAL_SENT]
  deactivate Controller
  Portal --> Actor : 18. displayProposalSent()
  deactivate Portal
else validation failure
  Service --> Controller : 4. :ValidationException
  deactivate Service
  Controller --> Portal : 5. :ResponseDTO [errors=validationErrors]
  deactivate Controller
  Portal --> Actor : 6. displayValidationErrors()
  deactivate Portal
end
@enduml
```

---

<a id="sf13"></a>
# SF1.3 – Review / Accept / Reject Proposal

**Status:** ✅ Implemented  
**API:** `PATCH /api/v1/booking-versions/{id}/accept|reject`

## Class Diagram

```plantuml
@startuml SF13_Class
skinparam classAttributeIconSize 0

class BookingVersion {
  + status: BookingVersionStatus
  + decisionSource: ProposalDecisionSource
  + decidedAt: Instant?
}

enum ProposalDecisionSource {
  SCHOOL_ONLINE
  SALES_RECORDED
  CONTRACT_SIGNED
}

class BookingVersionController
class BookingVersionService
class BookingVersionRepository
class BookingStateMachine

BookingVersion --> ProposalDecisionSource
BookingVersionController --> BookingVersionService
BookingVersionService --> BookingVersionRepository
BookingVersionService --> BookingStateMachine
@enduml
```

## State Chart

```plantuml
@startuml SF13_State
PROPOSAL_SENT --> ACCEPTED : PROPOSAL_ACCEPTED
PROPOSAL_SENT --> IN_CONSULTATION : PROPOSAL_REJECTED
SENT --> ACCEPTED : accept version
SENT --> VOID : reject version
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF13_Seq
actor "School Representative" as Actor
boundary "VentourKids Web Portal" as Portal
control "BookingVersionController" as Controller
control "BookingVersionService" as Service
control "BookingVersionRepository" as Repo
database "Database" as DB

Actor -> Portal : 1. reviewProposal(versionId, decision)
activate Portal

alt accept proposal
  Portal -> Controller : 2. acceptProposal(versionId)
  activate Controller
  Controller -> Service : 3. validateAndAccept(versionId)
  activate Service
  Service -> Repo : 4. saveVersion(ACCEPTED, SCHOOL_ONLINE)
  activate Repo
  Repo -> DB : 5. update(booking_version)
  activate DB
  DB --> Repo : 6. :BookingVersion
  deactivate DB
  Repo --> Service : 7. :BookingVersion
  deactivate Repo
  Service -> Repo : 8. updateBookingStatus(bookingId, ACCEPTED)
  activate Repo
  Repo -> DB : 9. update(booking)
  activate DB
  DB --> Repo : 10. :updated
  deactivate DB
  Repo --> Service : 11. :updated
  deactivate Repo
  Service --> Controller : 12. :DecisionResult [status=ACCEPTED]
  deactivate Service
  Controller --> Portal : 13. :ResponseDTO [status=ACCEPTED]
  deactivate Controller
  Portal --> Actor : 14. displayProposalAccepted()
  deactivate Portal
else reject proposal
  Portal -> Controller : 2. rejectProposal(versionId, reason)
  activate Controller
  Controller -> Service : 3. validateAndReject(versionId, reason)
  activate Service
  Service -> Repo : 4. saveVersion(VOID)
  activate Repo
  Repo -> DB : 5. update(booking_version)
  activate DB
  DB --> Repo : 6. :BookingVersion
  deactivate DB
  Repo --> Service : 7. :BookingVersion
  deactivate Repo
  Service -> Repo : 8. updateBookingStatus(bookingId, IN_CONSULTATION)
  activate Repo
  Repo -> DB : 9. update(booking)
  activate DB
  DB --> Repo : 10. :updated
  deactivate DB
  Repo --> Service : 11. :updated
  deactivate Repo
  Service --> Controller : 12. :DecisionResult [status=VOID]
  deactivate Service
  Controller --> Portal : 13. :ResponseDTO [needRevision=true]
  deactivate Controller
  Portal --> Actor : 14. displayProposalRejected()
  deactivate Portal
end
@enduml
```

---

<a id="sf14"></a>
# SF1.4 – Contract Draft, Content Review & Signed PDF

**Status:** ✅ Implemented  
**API:** create draft → submit-review → approve/reject → signed-file (PDF) → export Word

## Class Diagram

```plantuml
@startuml SF14_Class
skinparam classAttributeIconSize 0

class Contract {
  + id: UUID
  + bookingVersion: BookingVersion
  + contractTemplate: ContractTemplate?
  + clauses: List
  + variables: Map
  + signedDocumentId: UUID?
  + status: ContractStatus
  + rejectionReason: String?
}

enum ContractStatus {
  DRAFT
  PENDING_REVIEW
  APPROVED_FOR_SIGNING
  SIGNED
  REJECTED
}

class ContractController
class ContractService
class ContractRepository
class ContractStorageService
class AwsS3ContractStorageService
class ContractExportService

Contract --> ContractStatus
ContractController --> ContractService
ContractService --> ContractRepository
ContractService --> ContractStorageService
ContractStorageService <|-- AwsS3ContractStorageService
ContractService --> ContractExportService
@enduml
```

## State Chart

```plantuml
@startuml SF14_State
[*] --> DRAFT : createDraft
DRAFT --> PENDING_REVIEW : submit-review
DRAFT --> APPROVED_FOR_SIGNING : auto-approve
PENDING_REVIEW --> APPROVED_FOR_SIGNING : TM approve
PENDING_REVIEW --> DRAFT : TM reject
APPROVED_FOR_SIGNING --> SIGNED : attachSignedFile(PDF)
SIGNED --> [*]
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF14_Seq
actor "Sales Staff" as Actor
boundary "VentourKids Web Portal" as Portal
control "ContractController" as Controller
control "ContractService" as Service
control "ContractRepository" as Repo
database "Database" as DB

Actor -> Portal : 1. fillContractDraft(versionId)
activate Portal
Portal -> Controller : 2. createContract(versionId)
activate Controller
Controller -> Service : 3. validateAndCreateDraft(versionId)
activate Service

alt validation success
  Service -> Repo : 4. saveContract(contract)
  activate Repo
  Repo -> DB : 5. insert(contract)
  activate DB
  DB --> Repo : 6. :Contract
  deactivate DB
  Repo --> Service : 7. :Contract
  deactivate Repo
  Service --> Controller : 8. :ContractResult [contractId, status=DRAFT]
  deactivate Service
  Controller --> Portal : 9. :ResponseDTO [showUploadSigned=false]
  deactivate Controller
  Portal --> Actor : 10. displayContractEditor()
  deactivate Portal

  Actor -> Portal : 11. submitForContentReview(contractId)
  activate Portal
  Portal -> Controller : 12. submitReview(contractId)
  activate Controller
  Controller -> Service : 13. submitContentReview(contractId)
  activate Service
  Service -> Repo : 14. updateContractStatus(APPROVED_FOR_SIGNING)
  activate Repo
  Repo -> DB : 15. update(contract)
  activate DB
  DB --> Repo : 16. :Contract
  deactivate DB
  Repo --> Service : 17. :Contract
  deactivate Repo
  Service --> Controller : 18. :ContractResult [status=APPROVED_FOR_SIGNING]
  deactivate Service
  Controller --> Portal : 19. :ResponseDTO [allowSignedUpload=true]
  deactivate Controller
  Portal --> Actor : 20. displayReadyToUploadSignedPdf()
  deactivate Portal

  Actor -> Portal : 21. uploadSignedPdf(contractId, pdfFile)
  activate Portal
  Portal -> Controller : 22. attachSignedFile(contractId, pdfFile)
  activate Controller
  Controller -> Service : 23. validateAndAttachSignedPdf(contractId, pdfFile)
  activate Service
  Service -> Repo : 24. saveSignedContract(SIGNED, signedDocumentId)
  activate Repo
  Repo -> DB : 25. update(contract)
  activate DB
  DB --> Repo : 26. :Contract
  deactivate DB
  Repo --> Service : 27. :Contract
  deactivate Repo
  Service --> Controller : 28. :ContractResult [status=SIGNED]
  deactivate Service
  Controller --> Portal : 29. :ResponseDTO [status=SIGNED]
  deactivate Controller
  Portal --> Actor : 30. displaySignedContractStored()
  deactivate Portal
else validation failure
  Service --> Controller : 4. :ValidationException
  deactivate Service
  Controller --> Portal : 5. :ResponseDTO [errors=validationErrors]
  deactivate Controller
  Portal --> Actor : 6. displayValidationErrors()
  deactivate Portal
end
@enduml
```

---

<a id="sf15"></a>
# SF1.5 – Finalize → CONFIRMED + OperationPlan

**Status:** ✅ Implemented  
**API:** `PATCH /api/v1/contracts/{id}/finalize`

## Class Diagram

```plantuml
@startuml SF15_Class
skinparam classAttributeIconSize 0

class Contract
class Booking
class ContractController
class ContractService
class ContractRepository
class BookingStateMachine
class OperationPlanService
class OperationPlanRepository
class OperationPlan {
  + id: UUID
  + bookingId: UUID
  + status: OperationPlanStatus
}

ContractController --> ContractService
ContractService --> ContractRepository
ContractService --> BookingStateMachine
ContractService --> OperationPlanService
OperationPlanService --> OperationPlanRepository
@enduml
```

## State Chart

```plantuml
@startuml SF15_State
PROPOSAL_SENT --> ACCEPTED : OFFLINE via contract
ACCEPTED --> CONFIRMED : TOUR_CONFIRMED
[*] --> PENDING_PLANNING : ensureForConfirmedBooking
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF15_Seq
actor "Sales Staff" as Actor
boundary "VentourKids Web Portal" as Portal
control "ContractController" as Controller
control "ContractService" as Service
control "ContractRepository" as Repo
database "Database" as DB

Actor -> Portal : 1. finalizeContract(contractId)
activate Portal
Portal -> Controller : 2. finalize(contractId)
activate Controller
Controller -> Service : 3. validateAndFinalizeSignedContract(contractId)
activate Service

alt validation success
  Service -> Repo : 4. findSignedContract(contractId)
  activate Repo
  Repo -> DB : 5. select(contract)
  activate DB
  DB --> Repo : 6. :Contract [status=SIGNED]
  deactivate DB
  Repo --> Service : 7. :Contract
  deactivate Repo
  Service -> Repo : 8. updateBookingStatus(bookingId, CONFIRMED)
  activate Repo
  Repo -> DB : 9. update(booking)
  activate DB
  DB --> Repo : 10. :updated
  deactivate DB
  Repo --> Service : 11. :updated
  deactivate Repo
  Service -> Repo : 12. saveOperationPlan(PENDING_PLANNING)
  activate Repo
  Repo -> DB : 13. insert(operation_plan)
  activate DB
  DB --> Repo : 14. :OperationPlan
  deactivate DB
  Repo --> Service : 15. :OperationPlan
  deactivate Repo
  Service --> Controller : 16. :FinalizeResult [booking=CONFIRMED]
  deactivate Service
  Controller --> Portal : 17. :ResponseDTO [status=CONFIRMED]
  deactivate Controller
  Portal --> Actor : 18. displayTourConfirmed()
  deactivate Portal
else validation failure
  Service --> Controller : 4. :ValidationException
  deactivate Service
  Controller --> Portal : 5. :ResponseDTO [errors=validationErrors]
  deactivate Controller
  Portal --> Actor : 6. displayValidationErrors()
  deactivate Portal
end
@enduml
```

---

<a id="sf16"></a>
# SF1.6 – Proposal Auto-Expiry / Invoice & Payment

**Status:** ❌ Chưa hoàn thành

## Class Diagram

*(bỏ trống)*

## State Chart

*(bỏ trống)*

## Sequence Diagram

*(bỏ trống)*
