# KTBMS – Detailed Sub-flow Diagrams (PlantUML)

> Tài liệu này phân rã **5 luồng chính** của hệ thống KTBMS thành **các luồng nhỏ** và cung cấp cho mỗi luồng nhỏ ba loại sơ đồ: **Class Diagram**, **State Chart**, và **Sequence Diagram**.
>
> Những luồng chưa hoàn thiện trong codebase sẽ được đánh dấu `[TODO]` và để trống phần sơ đồ tương ứng.

---

## Tổng quan phân rã luồng

| WF chính | Luồng nhỏ | Mã luồng | Trạng thái |
|-----------|-----------|----------|-----------|
| WF1 – Booking, Proposal & Contract | WF1.1 – Tạo Booking | SF-1.1 | ✅ Hoàn thành |
| WF1 – Booking, Proposal & Contract | WF1.2 – Quản lý Proposal | SF-1.2 | ✅ Hoàn thành |
| WF1 – Booking, Proposal & Contract | WF1.3 – Upload & Phê duyệt Contract | SF-1.3 | ✅ Hoàn thành |
| WF2 – Pre-tour Preparation | WF2.1 – Import Student Roster | SF-2.1 | ✅ Hoàn thành |
| WF2 – Pre-tour Preparation | WF2.2 – Parent Account Linking & Consent | SF-2.2 | ✅ Hoàn thành |
| WF2 – Pre-tour Preparation | WF2.3 – Facial Data Enrollment | SF-2.3 | ✅ Hoàn thành |
| WF2 – Pre-tour Preparation | WF2.4 – Operation Plan & Resource Assignment | SF-2.4 | ✅ Hoàn thành |
| WF3 – Tour Operation & Attendance | WF3.1 – Student Handover & Tour Start | SF-3.1 | ✅ Hoàn thành |
| WF3 – Tour Operation & Attendance | WF3.2 – Face Attendance & Headcount | SF-3.2 | ✅ Hoàn thành |
| WF3 – Tour Operation & Attendance | WF3.3 – Missing Student Escalation | SF-3.3 | ✅ Hoàn thành |
| WF4 – Safety Monitoring & Incident | WF4.1 – GPS Tracking & Location Monitoring | SF-4.1 | ✅ Hoàn thành |
| WF4 – Safety Monitoring & Incident | WF4.2 – Incident Management | SF-4.2 | ✅ Hoàn thành |
| WF4 – Safety Monitoring & Incident | WF4.3 – Media Upload & Authorization | SF-4.3 | ✅ Hoàn thành |
| WF5 – Tour Closing & Evaluation | WF5.1 – Final Attendance & Student Handover | SF-5.1 | ✅ Hoàn thành |
| WF5 – Tour Closing & Evaluation | WF5.2 – Tour Closing & Report Generation | SF-5.2 | ✅ Hoàn thành |
| WF5 – Tour Closing & Evaluation | WF5.3 – Feedback Collection | SF-5.3 | 📝 Planned |
---

# WORKFLOW 1 – Booking, Proposal & Contract Upload

---

## SF-1.1 – Tạo Booking (Create Booking)

### Class Diagram

```plantuml
@startuml SF-1.1-ClassDiagram
title SF-1.1 – Tạo Booking: Class Diagram

package "booking" {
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

  class Booking {
    - id : UUID
    - schoolId : UUID
    - schoolRepresentativeProfileId : UUID
    - salesStaffProfileId : UUID
    - tourPackageId : UUID
    - tourRequestId : UUID
    - academicYear : String
    - status : BookingStatus
    - channel : BookingChannel
    - expectedStudentCount : int
    - targetGrade : String
    - desiredTourDate : LocalDate
    - specialRequirements : String
    - confirmedByProfileId : UUID
    - confirmedAt : Instant
    - createdAt : Instant
    - updatedAt : Instant
    + getId() : UUID
    + getStatus() : BookingStatus
    + setStatus(BookingStatus) : void
  }

  class BookingStatusHistory {
    - id : UUID
    - bookingId : UUID
    - fromStatus : BookingStatus
    - toStatus : BookingStatus
    - changedByProfileId : UUID
    - note : String
    - changedAt : Instant
  }

  class CreateBookingRequest {
    + schoolId : UUID
    + tourPackageId : UUID
    + expectedStudentCount : int
    + desiredTourDate : LocalDate
    + specialRequirements : String
    + channel : BookingChannel
  }

  interface BookingService {
    + createBooking(request, actorId) : BookingResponse
    + getBooking(bookingId) : BookingResponse
    + cancelBooking(bookingId) : void
  }

  interface BookingRepository {
    + save(booking) : Booking
    + findById(id) : Optional<Booking>
    + findBySchoolId(schoolId) : List<Booking>
  }

  class BookingStateMachine {
    + transition(booking, event) : void
    + canTransition(booking, event) : boolean
  }

  enum BookingTransitionEvent {
    SUBMIT
    ACCEPT_CONSULTATION
    SEND_PROPOSAL
    ACCEPT_PROPOSAL
    UPLOAD_CONTRACT
    APPROVE_CONTRACT
    CONFIRM
    CANCEL
    START_TOUR
    COMPLETE_TOUR
  }

  Booking "1" *-- "many" BookingStatusHistory : tracks
  Booking --> BookingStatus
  Booking --> BookingChannel
  BookingService ..> Booking : manages
  BookingService ..> BookingRepository : uses
  BookingStateMachine --> Booking : transitions
  BookingStateMachine --> BookingTransitionEvent
}
@enduml
```

### State Chart

```plantuml
@startuml SF-1.1-StateChart
title SF-1.1 – Booking Lifecycle State Chart

[*] --> DRAFT : createBooking()

DRAFT --> PENDING : School submits / Staff creates on behalf
DRAFT --> CANCELLED : cancelled before submit

PENDING --> IN_CONSULTATION : Sales Staff accepts and reviews
PENDING --> CANCELLED : rejected or expired

IN_CONSULTATION --> PROPOSAL_SENT : Staff prepares and sends proposal
IN_CONSULTATION --> CANCELLED : cancelled during consultation

PROPOSAL_SENT --> ACCEPTED : School approves proposal
PROPOSAL_SENT --> IN_CONSULTATION : School requests revision

ACCEPTED --> CONTRACT_UPLOADED : Sales Staff uploads scanned contract PDF
ACCEPTED --> CANCELLED : cancelled before contract

CONTRACT_UPLOADED --> CONTRACT_APPROVED : Tour Manager reviews and approves contract
CONTRACT_UPLOADED --> ACCEPTED : contract rejected, re-upload needed

CONTRACT_APPROVED --> CONFIRMED : Sales Staff confirms booking
CONFIRMED --> ONGOING : Tour starts (set by Tour Operations module)
ONGOING --> COMPLETED : Tour ends (set by Tour Operations module)

CANCELLED --> [*]
COMPLETED --> [*]
@enduml
```

### Sequence Diagram

```plantuml
@startuml SF-1.1-SequenceDiagram
title SF-1.1 – Tạo Booking: Sequence Diagram

actor School
actor "Sales Staff" as SS
participant "BookingController" as BC
participant "BookingService" as BS
participant "BookingStateMachine" as SM
database "BookingRepository" as BR
participant "NotificationService" as NS

alt School tự tạo booking
  School -> BC : POST /bookings (CreateBookingRequest)
  BC -> BS : createBooking(request, schoolRepId)
  BS -> BR : save(new Booking[status=DRAFT])
  BS -> SM : transition(booking, SUBMIT)
  SM -> BR : save(booking[status=PENDING])
  BS -> NS : notify(SalesStaff, "New booking received")
  BC --> School : 201 BookingResponse
else Sales Staff tạo thay mặt trường
  SS -> BC : POST /bookings (CreateBookingRequest + channel=OFFLINE)
  BC -> BS : createBooking(request, staffId)
  BS -> BR : save(new Booking[status=PENDING])
  BS -> NS : notify(School, "Booking created on your behalf")
  BC --> SS : 201 BookingResponse
end

SS -> BC : PUT /bookings/{id}/status (IN_CONSULTATION)
BC -> BS : transitionStatus(bookingId, ACCEPT_CONSULTATION)
BS -> SM : transition(booking, ACCEPT_CONSULTATION)
SM -> BR : save(booking[status=IN_CONSULTATION])
BC --> SS : 200 OK
@enduml
```

---

## SF-1.2 – Quản lý Proposal / Booking Version

### Class Diagram

```plantuml
@startuml SF-1.2-ClassDiagram
title SF-1.2 – Proposal Management: Class Diagram

package "booking" {
  enum BookingVersionStatus {
    SENT
    ACCEPTED
    REJECTED
    SUPERSEDED
  }

  enum ProposalDecisionSource {
    SCHOOL
    SALES_STAFF
    AUTO_EXPIRED
  }

  class BookingVersion {
    - id : UUID
    - booking : Booking
    - versionNo : int
    - numberOfStudents : int
    - numberOfTourGuides : int
    - numberOfTrackers : int
    - numberOfVehicles : int
    - pricePerStudent : BigDecimal
    - depositPercent : BigDecimal
    - depositAmount : BigDecimal
    - otherInfo : String
    - status : BookingVersionStatus
    - decisionSource : ProposalDecisionSource
    - decisionNote : String
    - decidedAt : Instant
    - createdAt : Instant
    - updatedAt : Instant
    - itineraryItems : List<BookingItineraryItem>
    - additionalItems : List<BookingAdditionalItem>
    - vehicles : List<BookingVersionVehicle>
  }

  class BookingItineraryItem {
    + day : int
    + description : String
    + locationName : String
    + startTime : String
    + endTime : String
  }

  class BookingVersionVehicle {
    + vehicleType : String
    + quantity : int
    + seatingCapacity : int
  }

  class CreateProposalRequest {
    + bookingId : UUID
    + numberOfStudents : int
    + pricePerStudent : BigDecimal
    + depositPercent : BigDecimal
    + otherInfo : String
    + itineraryItems : List
    + vehicles : List
  }

  interface BookingVersionService {
    + createProposal(request, staffId) : BookingVersionResponse
    + acceptProposal(versionId, source) : void
    + rejectProposal(versionId, note) : void
    + getVersionsForBooking(bookingId) : List<BookingVersionResponse>
  }

  interface BookingVersionRepository {
    + save(version) : BookingVersion
    + findByBookingId(bookingId) : List<BookingVersion>
    + findLatestByBookingId(bookingId) : Optional<BookingVersion>
  }

  BookingVersion --> BookingVersionStatus
  BookingVersion --> ProposalDecisionSource
  BookingVersion "1" *-- "many" BookingItineraryItem
  BookingVersion "1" *-- "many" BookingVersionVehicle
  BookingVersionService ..> BookingVersion : manages
  BookingVersionService ..> BookingVersionRepository : uses
}
@enduml
```

### State Chart

```plantuml
@startuml SF-1.2-StateChart
title SF-1.2 – BookingVersion (Proposal) Lifecycle

[*] --> SENT : createProposal() — Sales Staff creates and sends

SENT --> ACCEPTED : School approves (decisionSource = SCHOOL)
SENT --> REJECTED : School rejects, requests revision
SENT --> SUPERSEDED : Sales Staff creates new version

REJECTED --> [*] : version archived (never deleted)
SUPERSEDED --> [*] : version archived (never deleted)
ACCEPTED --> [*] : immutable — Booking advances to ACCEPTED

note right of ACCEPTED
  Once ACCEPTED, the BookingVersion row
  is immutable (BR-112). Any change
  requires a new BookingVersion (new versionNo).
end note
@enduml
```

### Sequence Diagram

```plantuml
@startuml SF-1.2-SequenceDiagram
title SF-1.2 – Proposal Management: Sequence Diagram

actor "Sales Staff" as SS
actor School
participant "BookingVersionController" as BVC
participant "BookingVersionService" as BVS
participant "BookingStateMachine" as SM
database "BookingVersionRepository" as BVR
database "BookingRepository" as BR
participant "NotificationService" as NS

SS -> BVC : POST /booking-versions (CreateProposalRequest)
BVC -> BVS : createProposal(request, staffId)
BVS -> BVR : save(new BookingVersion[status=SENT, versionNo=N])
BVS -> SM : transition(booking, SEND_PROPOSAL)
SM -> BR : save(booking[status=PROPOSAL_SENT])
BVS -> NS : notify(School, "New proposal available")
BVC --> SS : 201 BookingVersionResponse

School -> BVC : POST /booking-versions/{id}/decision (ACCEPT)
BVC -> BVS : acceptProposal(versionId, SCHOOL)
BVS -> BVR : update(version[status=ACCEPTED, decidedAt=now])
BVS -> SM : transition(booking, ACCEPT_PROPOSAL)
SM -> BR : save(booking[status=ACCEPTED])
BVS -> NS : notify(SalesStaff, "Proposal accepted")
BVC --> School : 200 OK

alt School rejects and requests revision
  School -> BVC : POST /booking-versions/{id}/decision (REJECT)
  BVC -> BVS : rejectProposal(versionId, note)
  BVS -> BVR : update(version[status=REJECTED])
  SM -> BR : save(booking[status=IN_CONSULTATION])
  BVS -> NS : notify(SalesStaff, "Proposal rejected, revision needed")
  BVC --> School : 200 OK

  SS -> BVC : POST /booking-versions (CreateProposalRequest v2)
  note right: Previous version SUPERSEDED automatically
  BVS -> BVR : update(old version[status=SUPERSEDED])
  BVS -> BVR : save(new BookingVersion[status=SENT, versionNo=N+1])
end
@enduml
```

---

## SF-1.3 – Upload & Phê duyệt Contract

### Class Diagram

```plantuml
@startuml SF-1.3-ClassDiagram
title SF-1.3 – Contract Upload and Approval: Class Diagram

package "booking" {
  enum ContractStatus {
    DRAFT
    SUBMITTED
    APPROVED
    REJECTED
  }

  class Contract {
    - id : UUID
    - bookingVersion : BookingVersion
    - contractTemplate : ContractTemplate
    - templateVersion : Integer
    - clauses : List<ContractClauseSnapshot>
    - variables : Map<String, String>
    - content : String
    - signedDocumentId : UUID
    - status : ContractStatus
    - rejectionReason : String
    - submittedAt : Instant
    - reviewedByTourManagerProfileId : UUID
    - reviewedAt : Instant
    - createdAt : Instant
    - updatedAt : Instant
  }

  class ContractTemplate {
    - id : UUID
    - name : String
    - version : Integer
    - status : ContractTemplateStatus
    - clauses : List<ContractTemplateClause>
  }

  class ContractClauseSnapshot {
    + clauseKey : String
    + title : String
    + body : String
    + ordinal : int
  }

  interface ContractService {
    + uploadSignedContract(bookingVersionId, documentId, staffId) : ContractResponse
    + approveContract(contractId, managerId) : void
    + rejectContract(contractId, reason, managerId) : void
    + getContract(contractId) : ContractResponse
  }

  interface ContractStorageService {
    + storeSignedPdf(file) : UUID
    + getPresignedUrl(documentId) : String
  }

  class AwsS3ContractStorageService {
    - s3Client : AmazonS3
    + storeSignedPdf(file) : UUID
    + getPresignedUrl(documentId) : String
  }

  interface ContractRepository {
    + save(contract) : Contract
    + findByBookingVersionId(versionId) : List<Contract>
  }

  Contract --> ContractStatus
  Contract --> ContractTemplate
  Contract "1" *-- "many" ContractClauseSnapshot
  ContractService ..> Contract : manages
  ContractService ..> ContractStorageService : uses
  ContractService ..> ContractRepository : uses
  AwsS3ContractStorageService ..|> ContractStorageService
}
@enduml
```

### State Chart

```plantuml
@startuml SF-1.3-StateChart
title SF-1.3 – Contract Lifecycle State Chart

[*] --> DRAFT : Contract generated from template

DRAFT --> SUBMITTED : Sales Staff uploads signed scanned PDF\n(signedDocumentId assigned, submittedAt set)

SUBMITTED --> APPROVED : Tour Manager reviews and approves\nBooking advances to CONTRACT_APPROVED
SUBMITTED --> REJECTED : Tour Manager rejects (rejectionReason required)

REJECTED --> SUBMITTED : Sales Staff re-uploads new signed PDF\n(NEW Contract row created, previous kept)

APPROVED --> [*] : Booking confirmed

note right of REJECTED
  A rejected Contract is never updated.
  Re-upload creates a NEW Contract row
  for the same bookingVersionId (ADR-04).
end note
@enduml
```

### Sequence Diagram

```plantuml
@startuml SF-1.3-SequenceDiagram
title SF-1.3 – Contract Upload and Approval: Sequence Diagram

actor "Sales Staff" as SS
actor "Tour Manager" as TM
participant "ContractController" as CC
participant "ContractService" as CS
participant "ContractStorageService (S3)" as CSS
database "ContractRepository" as CR
participant "BookingStateMachine" as SM
database "BookingRepository" as BR
participant "NotificationService" as NS

note over SS: Contract signed externally (outside KTBMS)

SS -> CC : POST /contracts/upload (bookingVersionId, signedPdfFile)
CC -> CSS : storeSignedPdf(file)
CSS --> CC : documentId (UUID)
CC -> CS : uploadSignedContract(bookingVersionId, documentId, staffId)
CS -> CR : save(new Contract[status=SUBMITTED, signedDocumentId=documentId])
CS -> SM : transition(booking, UPLOAD_CONTRACT)
SM -> BR : save(booking[status=CONTRACT_UPLOADED])
CS -> NS : notify(TourManager, "Contract ready for review")
CC --> SS : 201 ContractResponse

TM -> CC : POST /contracts/{id}/review (decision=APPROVE)
CC -> CS : approveContract(contractId, managerId)
CS -> CR : update(contract[status=APPROVED, reviewedAt=now])
CS -> SM : transition(booking, APPROVE_CONTRACT)
SM -> BR : save(booking[status=CONTRACT_APPROVED])
CS -> NS : notify(SalesStaff, "Contract approved")
CC --> TM : 200 OK

SS -> CC : POST /bookings/{id}/confirm
SM -> BR : save(booking[status=CONFIRMED])
NS -> NS : notify(OperationsStaff, "Booking confirmed, prepare tour")
CC --> SS : 200 OK

alt Contract rejected
  TM -> CC : POST /contracts/{id}/review (decision=REJECT, reason=...)
  CC -> CS : rejectContract(contractId, reason, managerId)
  CS -> CR : update(contract[status=REJECTED, rejectionReason=...])
  CS -> NS : notify(SalesStaff, "Contract rejected, re-upload required")
  CC --> TM : 200 OK
end
@enduml
```


---

# WORKFLOW 2 – Pre-tour Preparation

---

## SF-2.1 – Import Student Roster

### Class Diagram

```plantuml
@startuml SF-2.1-ClassDiagram
title SF-2.1 – Student Roster Import: Class Diagram

package "roster" {
  enum RosterStatus {
    ACTIVE
    DELETED
    ANONYMIZED
  }

  enum RosterImportStatus {
    PENDING
    PROCESSING
    COMPLETED
    FAILED
  }

  class RosterImportBatch {
    - id : UUID
    - operationPlanId : UUID
    - schoolId : UUID
    - importedByProfileId : UUID
    - status : RosterImportStatus
    - totalRows : int
    - successRows : int
    - failedRows : int
    - createdAt : Instant
    - updatedAt : Instant
  }

  class BookingRosterStudent {
    - id : UUID
    - operationPlanId : UUID
    - schoolId : UUID
    - importBatch : RosterImportBatch
    - rowNumber : int
    - fullNameEncrypted : String
    - fullNameMasked : String
    - dateOfBirthEncrypted : String
    - gender : String
    - studentCodeHash : String
    - rosterIdentityHash : String
    - className : String
    - parentNameEncrypted : String
    - parentPhoneEncrypted : String
    - parentPhoneMasked : String
    - rosterStatus : RosterStatus
    - retentionExpiresAt : Instant
    - consents : List<Map>
    - faceSamples : List<Map>
    + anonymize(at) : void
    + markDeleted(at) : void
  }

  class ParentChildLink {
    - id : UUID
    - parentProfileId : UUID
    - rosterStudentId : UUID
    - bookingId : UUID
    - linkedAt : Instant
  }

  class RosterImportRequest {
    + operationPlanId : UUID
    + file : MultipartFile
    + reimportMode : RosterReImportMode
  }

  class RosterImportResponse {
    + batchId : UUID
    + totalRows : int
    + successRows : int
    + failedRows : int
    + errors : List<RosterRowError>
  }

  interface RosterImportService {
    + importRoster(request, staffId) : RosterImportResponse
    + getImportBatch(batchId) : RosterImportBatch
  }

  interface BookingRosterStudentRepository {
    + save(student) : BookingRosterStudent
    + findByOperationPlanId(planId) : List<BookingRosterStudent>
  }

  RosterImportBatch "1" --> "many" BookingRosterStudent : contains
  BookingRosterStudent --> RosterStatus
  BookingRosterStudent "1" --> "0..1" ParentChildLink
  RosterImportService ..> RosterImportBatch : creates
  RosterImportService ..> BookingRosterStudent : creates
  RosterImportService ..> BookingRosterStudentRepository : uses
}
@enduml
```

### State Chart

```plantuml
@startuml SF-2.1-StateChart
title SF-2.1 – Roster Import and Student Record Lifecycle

state "Import Batch" as Batch {
  [*] --> PENDING : File uploaded by School/Staff
  PENDING --> PROCESSING : Validation and parsing started
  PROCESSING --> COMPLETED : All rows processed successfully
  PROCESSING --> FAILED : Critical validation error
  FAILED --> [*]
  COMPLETED --> [*]
}

state "BookingRosterStudent" as Student {
  [*] --> ACTIVE : Successfully imported from batch
  ACTIVE --> DELETED : Manually removed by School/Staff
  ACTIVE --> ANONYMIZED : Retention period expired (RosterRetentionService)
  DELETED --> [*]
  ANONYMIZED --> [*]
}
@enduml
```

### Sequence Diagram

```plantuml
@startuml SF-2.1-SequenceDiagram
title SF-2.1 – Student Roster Import: Sequence Diagram

actor School
actor "Operations Staff" as OS
participant "RosterController" as RC
participant "RosterImportService" as RIS
participant "RosterFileParser" as RFP
participant "RosterRowValidator" as RRV
participant "RosterDuplicateDetector" as RDD
database "RosterImportBatchRepository" as RIBR
database "BookingRosterStudentRepository" as BRSR
participant "NotificationService" as NS

School -> RC : POST /rosters/import (operationPlanId, file.xlsx)
RC -> RIS : importRoster(request, schoolId)
RIS -> RIBR : save(batch[status=PENDING])
RIS -> RFP : parse(file)
RFP --> RIS : List<RosterRow>
RIS -> RIBR : update(batch[status=PROCESSING])

loop for each RosterRow
  RIS -> RRV : validate(row)
  alt Row invalid
    RRV --> RIS : List<RosterRowError>
  else Row valid
    RIS -> RDD : checkDuplicate(row, operationPlanId)
    alt No duplicate
      RIS -> BRSR : save(new BookingRosterStudent)
    end
  end
end

RIS -> RIBR : update(batch[status=COMPLETED, successRows=N, failedRows=M])
RIS -> NS : notify(OS, "Roster import completed")
RC --> School : 200 RosterImportResponse

alt Roster has errors
  School -> RC : GET /rosters/import/{batchId}/errors
  RC --> School : 200 List<RosterRowError>
  School -> RC : POST /rosters/import (corrected file)
end
@enduml
```

---

## SF-2.2 – Parent Account Linking & Consent

### Class Diagram

```plantuml
@startuml SF-2.2-ClassDiagram
title SF-2.2 – Parent Linking and Consent: Class Diagram

package "roster and consent" {
  class ParentChildLink {
    - id : UUID
    - parentProfileId : UUID
    - rosterStudentId : UUID
    - bookingId : UUID
    - linkedAt : Instant
    - linkedByProfileId : UUID
  }

  enum ConsentDecision {
    GRANTED
    DENIED
    PENDING
  }

  class ConsentRecord {
    - id : UUID
    - rosterStudentId : UUID
    - bookingId : UUID
    - parentProfileId : UUID
    - consentType : String
    - decision : ConsentDecision
    - decidedAt : Instant
  }

  enum AccompanyingRosterStatus {
    PENDING_INVITE
    INVITED
    LINKED
    UNLINKED
  }

  class BookingRosterAccompanying {
    - id : UUID
    - operationPlanId : UUID
    - rosterStudentId : UUID
    - parentProfileId : UUID
    - status : AccompanyingRosterStatus
    - invitedAt : Instant
    - linkedAt : Instant
  }

  interface ParentChildLinkRepository {
    + save(link) : ParentChildLink
    + findByParentProfileId(parentId) : List<ParentChildLink>
    + findByRosterStudentId(studentId) : Optional<ParentChildLink>
  }

  interface BookingRosterAccompanyingService {
    + sendParentInvitations(operationPlanId) : void
    + linkParentToStudent(parentId, rosterStudentId) : void
  }

  ParentChildLink --> BookingRosterStudent
  ConsentRecord --> BookingRosterStudent
  ConsentRecord --> ConsentDecision
  BookingRosterAccompanying --> AccompanyingRosterStatus
}
@enduml
```

### State Chart

```plantuml
@startuml SF-2.2-StateChart
title SF-2.2 – Parent Account Linking and Consent State Chart

state "ParentChildLink" as Link {
  [*] --> PENDING_INVITE : System sends invitation to parent
  PENDING_INVITE --> INVITED : Invitation delivered
  INVITED --> LINKED : Parent signs in and links account to student
  LINKED --> UNLINKED : Parent or Admin unlinks
  INVITED --> EXPIRED : Invitation expires without response
  EXPIRED --> [*]
  UNLINKED --> [*]
}

state "ConsentRecord (Media Authorization)" as Consent {
  [*] --> PENDING : Created when student roster imported
  PENDING --> GRANTED : Parent submits consent = GRANTED
  PENDING --> DENIED : Parent submits consent = DENIED
  GRANTED --> DENIED : Parent changes decision
  DENIED --> GRANTED : Parent changes decision
}
@enduml
```

### Sequence Diagram

```plantuml
@startuml SF-2.2-SequenceDiagram
title SF-2.2 – Parent Account Linking and Consent: Sequence Diagram

actor "Operations Staff" as OS
actor Parent
participant "RosterController" as RC
participant "BookingRosterAccompanyingService" as BRAS
participant "NotificationService" as NS
participant "ConsentService" as CS
database "ParentChildLinkRepository" as PCLR
database "ConsentRepository" as CR

OS -> RC : POST /rosters/{operationPlanId}/send-invitations
RC -> BRAS : sendParentInvitations(operationPlanId)
BRAS -> NS : sendInvitation(parent phones from roster)
NS --> Parent : SMS/Push notification with deep link
RC --> OS : 200 OK

Parent -> RC : POST /parent/link-child (rosterStudentId, bookingId)
RC -> BRAS : linkParentToStudent(parentId, rosterStudentId)
BRAS -> PCLR : save(new ParentChildLink)
BRAS -> NS : notify(OS, "Parent linked to student")
RC --> Parent : 200 OK

Parent -> RC : GET /tours/{bookingId}/itinerary
RC --> Parent : 200 ItineraryDetails (checkpoints, schedule)

Parent -> RC : POST /consent (consentType=MEDIA, decision=GRANTED)
RC -> CS : submitConsent(parentId, studentId, bookingId, GRANTED)
CS -> CR : save(ConsentRecord[decision=GRANTED])
RC --> Parent : 200 OK
@enduml
```

---

## SF-2.3 – Facial Data Enrollment

### Class Diagram

```plantuml
@startuml SF-2.3-ClassDiagram
title SF-2.3 – Facial Data Enrollment: Class Diagram

package "facevector" {
  class FaceEnrollmentRequest {
    + rosterStudentId : UUID
    + operationPlanId : UUID
    + imageFile : MultipartFile
    + enrolledByRole : String
  }

  class FaceEnrollmentResponse {
    + rosterStudentId : UUID
    + faceVectorId : String
    + quality : float
    + enrolledAt : Instant
    + status : String
  }

  class FaceAttendanceMatchLog {
    - id : UUID
    - rosterStudentId : UUID
    - sessionId : UUID
    - capturedImageUrl : String
    - matchScore : float
    - matched : boolean
    - capturedAt : Instant
  }

  class FaceStatusResponse {
    + rosterStudentId : UUID
    + enrolled : boolean
    + enrolledAt : Instant
    + qualityScore : float
    + angleCount : int
  }

  interface FaceVectorService {
    + enrollFace(request) : FaceEnrollmentResponse
    + enrollMultiAngle(studentId, images) : MultiAngleFaceEnrollmentResponse
    + getFaceStatus(studentId) : FaceStatusResponse
    + deleteFaceVector(studentId) : void
  }

  interface InsightFaceClient {
    + extractEmbedding(imageFile) : InsightFaceEmbeddingResponse
    + searchFace(embedding) : InsightFaceRecognitionResponse
  }

  class HttpInsightFaceClient {
    - httpClient : RestTemplate
    - insightFaceUrl : String
    + extractEmbedding(imageFile) : InsightFaceEmbeddingResponse
    + searchFace(embedding) : InsightFaceRecognitionResponse
  }

  FaceVectorService ..> InsightFaceClient : uses
  FaceVectorService ..> FaceAttendanceMatchLog : records
  HttpInsightFaceClient ..|> InsightFaceClient
}
@enduml
```

### State Chart

```plantuml
@startuml SF-2.3-StateChart
title SF-2.3 – Student Face Enrollment State Chart

state "FaceSample (per student)" as Face {
  [*] --> NOT_ENROLLED : Student record created from roster

  NOT_ENROLLED --> ENROLLING : Teacher/Parent uploads face image

  ENROLLING --> ENROLLED : InsightFace validates quality (qualityScore >= threshold)
  ENROLLING --> REJECTED : Quality too low (blurry / bad angle / multiple faces)

  REJECTED --> ENROLLING : Re-upload / recapture

  ENROLLED --> RE_ENROLLING : New face data submitted
  RE_ENROLLING --> ENROLLED : New data validated OK
}

note bottom of ENROLLED
  Once enrolled, the face vector is available
  for attendance matching during the tour (SF-3.2)
end note
@enduml
```

### Sequence Diagram

```plantuml
@startuml SF-2.3-SequenceDiagram
title SF-2.3 – Facial Data Enrollment: Sequence Diagram

actor Teacher
actor Parent
participant "FaceVectorController" as FVC
participant "FaceVectorService" as FVS
participant "InsightFaceClient (insightface-service)" as IFC
database "BookingRosterStudentRepository" as BRSR

group Teacher captures face image
  Teacher -> FVC : POST /face-vectors/enroll (rosterStudentId, imageFile)
  FVC -> FVS : enrollFace(request)
  FVS -> IFC : extractEmbedding(imageFile)
  IFC --> FVS : InsightFaceEmbeddingResponse (embedding, quality, faceCount)

  alt Quality acceptable (faceCount=1, quality >= threshold)
    FVS -> BRSR : update(student.faceSamples += {vector, quality, enrolledAt})
    FVS --> FVC : FaceEnrollmentResponse[status=ENROLLED]
    FVC --> Teacher : 200 OK
  else Quality rejected
    FVS --> FVC : FaceEnrollmentResponse[status=REJECTED, reason=...]
    FVC --> Teacher : 422 Unprocessable Entity
    Teacher -> FVC : Recapture and re-upload
  end
end

group Parent provides replacement face data
  Parent -> FVC : POST /face-vectors/enroll (rosterStudentId, imageFile)
  FVC -> FVS : enrollFace(request)
  FVS -> IFC : extractEmbedding(imageFile)
  IFC --> FVS : InsightFaceEmbeddingResponse
  FVS -> BRSR : update(student.faceSamples - replace old)
  FVC --> Parent : 200 OK
end
@enduml
```

---

## SF-2.4 – Operation Plan & Resource Assignment

### Class Diagram

```plantuml
@startuml SF-2.4-ClassDiagram
title SF-2.4 – Operation Plan and Resource Assignment: Class Diagram

package "management.operationplan" {
  enum OperationPlanStatus {
    DRAFT
    IN_REVIEW
    READY
    ONGOING
    COMPLETED
    CANCELLED
  }

  class OperationPlan {
    - id : UUID
    - bookingId : UUID
    - status : OperationPlanStatus
    - tourDate : LocalDate
    - departureTime : LocalTime
    - returnTime : LocalTime
    - meetingPoint : String
    - notes : String
    - createdByProfileId : UUID
    - createdAt : Instant
    - updatedAt : Instant
  }

  class OperationCheckpoint {
    - id : UUID
    - operationPlan : OperationPlan
    - name : String
    - latitude : Double
    - longitude : Double
    - sequenceOrder : int
    - expectedArrivalTime : LocalTime
    - radiusMeters : int
    - isCompleted : boolean
    - completedAt : Instant
  }

  class OperationVehicle {
    - id : UUID
    - operationPlan : OperationPlan
    - vehicle : Vehicle
    - driverProfileId : UUID
    - tourGuideProfileId : UUID
    - seatingCapacity : int
  }

  class OperationPrepTaskItem {
    - id : UUID
    - operationPlan : OperationPlan
    - category : OperationPrepTaskCategory
    - title : String
    - assignedToProfileId : UUID
    - status : OperationPrepTaskStatus
    - dueDate : LocalDate
  }

  class GpsDevice {
    - id : UUID
    - deviceCode : String
    - trackerState : String
    - provisioningStatus : String
    - batteryLevel : Integer
    - lastSeenAt : Instant
  }

  class TrackerAssignment {
    - id : UUID
    - deviceId : UUID
    - operationPlanId : UUID
    - operationVehicleId : UUID
    - rosterStudentId : UUID
    - targetType : String
    - active : boolean
    - assignedAt : Instant
  }

  interface OperationPlanService {
    + createPlan(bookingId, staffId) : OperationPlanDetailResponse
    + assignVehicle(planId, request) : OperationVehicleResponse
    + assignTourGuide(vehicleId, request) : void
    + assignTracker(request) : void
    + finalizeCheckpoints(planId) : void
    + markReady(planId) : OperationPlanDetailResponse
  }

  interface TrackerAssignmentService {
    + assignToVehicle(deviceId, vehicleId, planId) : TrackerAssignment
    + assignToStudent(deviceId, studentId, planId) : TrackerAssignment
    + unassign(assignmentId) : void
  }

  OperationPlan --> OperationPlanStatus
  OperationPlan "1" *-- "many" OperationCheckpoint
  OperationPlan "1" *-- "many" OperationVehicle
  OperationPlan "1" *-- "many" OperationPrepTaskItem
  TrackerAssignment --> GpsDevice
  TrackerAssignment --> OperationVehicle
  OperationPlanService ..> OperationPlan : manages
  TrackerAssignmentService ..> TrackerAssignment : manages
}
@enduml
```

### State Chart

```plantuml
@startuml SF-2.4-StateChart
title SF-2.4 – Operation Plan Lifecycle

[*] --> DRAFT : createPlan() from confirmed booking

DRAFT --> IN_REVIEW : Operations Staff submits for review
DRAFT --> CANCELLED : cancelled before submission

IN_REVIEW --> READY : All readiness gates pass\n(roster, GPS, guides, vehicles all assigned)
IN_REVIEW --> DRAFT : Readiness check fails, back to draft

READY --> ONGOING : Tour start confirmed (WF3)
READY --> CANCELLED : cancelled before tour

ONGOING --> COMPLETED : Tour closed (WF5)

CANCELLED --> [*]
COMPLETED --> [*]
@enduml
```

### Sequence Diagram

```plantuml
@startuml SF-2.4-SequenceDiagram
title SF-2.4 – Operation Plan and Resource Assignment: Sequence Diagram

actor "Operations Staff" as OS
participant "OperationPlanController" as OPC
participant "OperationPlanService" as OPS
participant "OperationVehicleService" as OVS
participant "TrackerAssignmentService" as TAS
participant "OperationPlanReadyValidator" as OPRV
database "OperationPlanRepository" as OPR
database "TrackerAssignmentRepository" as TAR

OS -> OPC : POST /operation-plans (bookingId)
OPC -> OPS : createPlan(bookingId, staffId)
OPS -> OPR : save(new OperationPlan[status=DRAFT])
OPC --> OS : 201 OperationPlanDetailResponse

OS -> OPC : POST /operation-plans/{id}/vehicles (vehicleId)
OPC -> OVS : createVehicle(planId, request)
OVS -> OPR : save(OperationVehicle)
OPC --> OS : 201 OperationVehicleResponse

OS -> OPC : PUT /operation-vehicles/{id}/guide (tourGuideProfileId)
OPC -> OVS : assignGuide(vehicleId, guideId)
OVS -> OPR : update(vehicle.tourGuideProfileId)
OPC --> OS : 200 OK

OS -> OPC : POST /operation-vehicles/{id}/tracker (deviceId)
OPC -> TAS : assignToVehicle(deviceId, vehicleId, planId)
TAS -> TAR : save(new TrackerAssignment[targetType=VEHICLE, active=true])
OPC --> OS : 200 OK

OS -> OPC : POST /operation-plans/{id}/checkpoints
OPC -> OPS : finalizeCheckpoints(planId)
OPS -> OPR : save(checkpoints with sequence and geofence)
OPC --> OS : 200 OK

OS -> OPC : POST /operation-plans/{id}/ready-check
OPC -> OPRV : validate(plan)
OPRV -> OPRV : checkRosterComplete()\ncheckGpsAssigned()\ncheckGuidesAssigned()\ncheckVehiclesAssigned()

alt All checks pass
  OPRV --> OPC : ReadyCheckResponse[ready=true]
  OPS -> OPR : update(plan[status=READY])
  OPC --> OS : 200 ReadyCheckResponse[ready=true]
else Some checks fail
  OPRV --> OPC : ReadyCheckResponse[ready=false, failures=[...]]
  OPC --> OS : 200 ReadyCheckResponse[ready=false]
end
@enduml
```


---

# WORKFLOW 3 – Tour Operation & Student Attendance

---

## SF-3.1 – Student Handover & Tour Start

### Class Diagram

```plantuml
@startuml SF-3.1-ClassDiagram
title SF-3.1 – Student Handover and Tour Start: Class Diagram

package "management.operationplan and tracking" {
  class OperationPlan {
    - id : UUID
    - status : OperationPlanStatus
    - departureTime : LocalTime
    - tourDate : LocalDate
  }

  class VehicleJourney {
    - id : UUID
    - operationPlanId : UUID
    - operationVehicleId : UUID
    - vehicleId : UUID
    - driverProfileId : UUID
    - status : String
    - startedAt : Instant
    - endedAt : Instant
    - startCheckpointId : UUID
    - totalDistanceKm : Double
  }

  class AttendanceSession {
    - id : UUID
    - operationPlanId : UUID
    - vehicleId : UUID
    - sessionType : String
    - status : String
    - startedAt : Instant
    - closedAt : Instant
    - startedByProfileId : UUID
  }

  interface OperationPlanService {
    + startTour(planId, staffId) : void
  }

  interface VehicleJourneyService {
    + startJourney(operationVehicleId, planId) : VehicleJourney
    + closeJourney(journeyId) : void
  }

  VehicleJourney --> OperationPlan
  AttendanceSession --> OperationPlan
  OperationPlanService ..> OperationPlan
  VehicleJourneyService ..> VehicleJourney
}
@enduml
```

### State Chart

```plantuml
@startuml SF-3.1-StateChart
title SF-3.1 – Tour Start and Student Handover State

state "OperationPlan" as Plan {
  READY --> ONGOING : Tour Guide confirms handover and tour is started
}

state "VehicleJourney" as Journey {
  [*] --> ACTIVE : startJourney() called
  ACTIVE --> COMPLETED : Tour ends, closeJourney() called
  COMPLETED --> [*]
}

state "GPS Tracking" as GPS {
  [*] --> MONITORING : GPS devices active once tour starts
  MONITORING --> STOPPED : Tour closed, tracking halted
  STOPPED --> [*]
}

Plan --> Journey : triggers creation
Plan --> GPS : enables tracking
@enduml
```

### Sequence Diagram

```plantuml
@startuml SF-3.1-SequenceDiagram
title SF-3.1 – Student Handover and Tour Start: Sequence Diagram

actor Teacher
actor "Tour Guide" as TG
participant "OperationPlanController" as OPC
participant "OperationPlanService" as OPS
participant "VehicleJourneyService" as VJS
participant "TelemetryIngestService" as TIS
database "OperationPlanRepository" as OPR
database "VehicleJourneyRepository" as VJR
participant "NotificationService" as NS

Teacher -> Teacher : Gathers students, performs initial manual check
Teacher -> TG : Hands over students with student list

TG -> TG : Verify student list, check assigned GPS devices

TG -> OPC : POST /operation-plans/{id}/start-tour
OPC -> OPS : startTour(planId, tourGuideId)
OPS -> OPR : update(plan[status=ONGOING])
OPS -> VJS : startJourney(vehicleId, planId)
VJS -> VJR : save(new VehicleJourney[status=ACTIVE, startedAt=now])
OPS -> TIS : activateTracking(planId)
OPS -> NS : notify(Parents, "Tour has started")
OPS -> NS : notify(OperationsStaff, "Tour ONGOING")
OPC --> TG : 200 OK

TG -> TG : GPS devices begin transmitting telemetry via MQTT
@enduml
```

---

## SF-3.2 – Face Attendance & Headcount

### Class Diagram

```plantuml
@startuml SF-3.2-ClassDiagram
title SF-3.2 – Face Attendance and Headcount: Class Diagram

package "attendance" {
  enum AttendanceSessionType {
    DEPARTURE
    CHECKPOINT
    RETURN
  }

  enum AttendanceSessionStatus {
    ACTIVE
    CLOSED
    DISCREPANCY_FLAGGED
  }

  class AttendanceSession {
    - id : UUID
    - operationPlanId : UUID
    - vehicleId : UUID
    - sessionType : AttendanceSessionType
    - status : AttendanceSessionStatus
    - startedAt : Instant
    - closedAt : Instant
    - totalStudents : int
    - presentByFace : int
    - presentByManual : int
    - startedByProfileId : UUID
    - closedByProfileId : UUID
  }

  enum AttendanceMethod {
    FACE_RECOGNITION
    MANUAL
    OVERRIDE
  }

  enum AttendanceRecordStatus {
    PRESENT
    ABSENT
    UNRESOLVED
  }

  class AttendanceRecord {
    - id : UUID
    - sessionId : UUID
    - rosterStudentId : UUID
    - method : AttendanceMethod
    - status : AttendanceRecordStatus
    - capturedAt : Instant
    - faceMatchScore : float
    - overriddenByProfileId : UUID
    - overrideReason : String
  }

  class StartAttendanceSessionRequest {
    + operationPlanId : UUID
    + vehicleId : UUID
    + sessionType : AttendanceSessionType
    + totalStudents : int
  }

  class FaceAttendanceCaptureRequest {
    + sessionId : UUID
    + imageFile : MultipartFile
    + capturedAt : Instant
  }

  interface AttendanceSessionService {
    + startSession(request, guideId) : StartAttendanceSessionResponse
    + captureAndMatchFace(request) : AttendanceRecordResponse
    + recordManualHeadcount(sessionId, count) : void
    + closeSession(sessionId) : CloseAttendanceSessionResponse
    + overrideRecord(recordId, request) : void
  }

  AttendanceSession --> AttendanceSessionType
  AttendanceSession --> AttendanceSessionStatus
  AttendanceSession "1" *-- "many" AttendanceRecord
  AttendanceRecord --> AttendanceMethod
  AttendanceRecord --> AttendanceRecordStatus
  AttendanceSessionService ..> AttendanceSession : manages
  AttendanceSessionService ..> AttendanceRecord : creates
}
@enduml
```

### State Chart

```plantuml
@startuml SF-3.2-StateChart
title SF-3.2 – Attendance Session Lifecycle

state "AttendanceSession" as Session {
  [*] --> ACTIVE : startSession() by Tour Guide

  ACTIVE --> CLOSED : Face and manual counts match, closeSession() called
  ACTIVE --> DISCREPANCY_FLAGGED : Face count != manual count, triggers Missing Student alert

  DISCREPANCY_FLAGGED --> ACTIVE : After investigation, guide confirms re-attendance
  DISCREPANCY_FLAGGED --> CLOSED : Discrepancy resolved (override applied)

  CLOSED --> [*]
}

state "AttendanceRecord (per student)" as Record {
  [*] --> UNRESOLVED : Student in roster, no match yet

  UNRESOLVED --> PRESENT : Face matched or manual mark as present
  UNRESOLVED --> ABSENT : Session closed without match

  ABSENT --> PRESENT : Override by Tour Guide / Ops Staff (override reason required)
}
@enduml
```

### Sequence Diagram

```plantuml
@startuml SF-3.2-SequenceDiagram
title SF-3.2 – Face Attendance and Headcount: Sequence Diagram

actor "Tour Guide" as TG
participant "AttendanceSessionController" as ASC
participant "AttendanceSessionService" as ASS
participant "FaceVectorService" as FVS
participant "InsightFaceClient" as IFC
database "AttendanceSessionRepository" as ASR
database "AttendanceRecordRepository" as ARR
participant "IncidentService" as IS

TG -> ASC : POST /attendance-sessions (operationPlanId, vehicleId, type=DEPARTURE)
ASC -> ASS : startSession(request, guideId)
ASS -> ASR : save(new AttendanceSession[status=ACTIVE])
ASC --> TG : 200 StartAttendanceSessionResponse

loop For each student
  TG -> ASC : POST /attendance-sessions/{id}/capture (imageFile)
  ASC -> ASS : captureAndMatchFace(request)
  ASS -> IFC : extractEmbedding(imageFile)
  IFC --> ASS : embedding[]
  ASS -> FVS : searchFace(embedding, operationPlanId)
  FVS --> ASS : matched studentId + score

  alt Match score >= threshold
    ASS -> ARR : save(AttendanceRecord[status=PRESENT, method=FACE_RECOGNITION])
    ASC --> TG : 200 matched=true
  else No match
    ASS -> ARR : save(AttendanceRecord[status=UNRESOLVED, method=FACE_RECOGNITION])
    ASC --> TG : 200 matched=false
  end
end

TG -> ASC : PUT /attendance-sessions/{id}/headcount (manualCount=30)
ASC -> ASS : recordManualHeadcount(sessionId, 30)
ASS -> ASR : update(session.presentByManual=30)

TG -> ASC : POST /attendance-sessions/{id}/close
ASC -> ASS : closeSession(sessionId)

alt Face count == Manual count
  ASS -> ASR : update(session[status=CLOSED])
  ASC --> TG : 200 allPresent=true
else Counts mismatch
  ASS -> ASR : update(session[status=DISCREPANCY_FLAGGED])
  ASS -> IS : triggerMissingStudentAlert(sessionId, operationPlanId)
  ASC --> TG : 200 discrepancy=true, missingCount=N
end
@enduml
```

---

## SF-3.3 – Missing Student Escalation

### Class Diagram

```plantuml
@startuml SF-3.3-ClassDiagram
title SF-3.3 – Missing Student Escalation: Class Diagram

package "incident and tracking" {
  enum IncidentType {
    INJURY
    ILLNESS
    LOST_STUDENT
    PROPERTY_DAMAGE
    WEATHER
    VEHICLE
    OTHER
  }

  enum IncidentSeverity {
    LOW
    MEDIUM
    HIGH
    CRITICAL
  }

  enum IncidentStatus {
    OPEN
    ACKNOWLEDGED
    ESCALATED
    RESOLVED
    CLOSED
  }

  enum ReporterRole {
    TOUR_GUIDE
    TEACHER
    OPERATIONS_STAFF
  }

  class IncidentReport {
    - id : UUID
    - tourId : UUID
    - tourInstanceId : UUID
    - reporterId : UUID
    - reporterRole : ReporterRole
    - incidentType : IncidentType
    - severity : IncidentSeverity
    - status : IncidentStatus
    - title : String
    - description : String
    - incidentTime : Instant
    - locationText : String
    - latitude : Double
    - longitude : Double
    - affectedStudentIds : String
    - lastCheckpointId : UUID
    - lastTrackerSnapshot : String
    - acknowledgedBy : UUID
    - acknowledgedAt : Instant
    - resolvedBy : UUID
    - resolvedAt : Instant
    - resolutionNote : String
    - offlineCreated : boolean
  }

  class MissingStudentRequest {
    + tourId : UUID
    + affectedStudentIds : List<UUID>
    + lastKnownLocationText : String
    + latitude : Double
    + longitude : Double
    + lastCheckpointId : UUID
  }

  class TrackingAlert {
    - id : UUID
    - operationPlanId : UUID
    - alertType : String
    - severity : String
    - studentId : UUID
    - triggeredAt : Instant
    - resolvedAt : Instant
    - active : boolean
  }

  interface IncidentService {
    + createMissingStudentIncident(request, guideId) : IncidentReportResponse
    + acknowledgeIncident(id, staffId) : void
    + escalateIncident(id, staffId) : void
    + resolveIncident(id, note, staffId) : void
  }

  interface TrackingAlertService {
    + createAlert(planId, studentId, type) : TrackingAlert
    + resolveAlert(alertId) : void
  }

  IncidentReport --> IncidentType
  IncidentReport --> IncidentSeverity
  IncidentReport --> IncidentStatus
  IncidentReport --> ReporterRole
  IncidentService ..> IncidentReport : manages
  TrackingAlertService ..> TrackingAlert : manages
}
@enduml
```

### State Chart

```plantuml
@startuml SF-3.3-StateChart
title SF-3.3 – Missing Student Incident Lifecycle

[*] --> OPEN : Tour Guide creates missing student incident\n(incidentType=LOST_STUDENT, severity=CRITICAL)

OPEN --> ACKNOWLEDGED : Operations Staff acknowledges the report

ACKNOWLEDGED --> ESCALATED : Severity upgrade by Ops Staff\nor auto-escalation timer (BR-102)

ESCALATED --> RESOLVED : Student found and verified,\nTour Guide resolves with resolution note

ACKNOWLEDGED --> RESOLVED : Low severity path - direct resolve if found quickly

RESOLVED --> CLOSED : Post-tour archival (FR-23, never deleted)

CLOSED --> [*]

note right of ESCALATED
  When ESCALATED and student not found:
  - Emergency response activated
  - School and Parents notified
  - Authorities may be contacted
end note
@enduml
```

### Sequence Diagram

```plantuml
@startuml SF-3.3-SequenceDiagram
title SF-3.3 – Missing Student Escalation: Sequence Diagram

actor "Tour Guide" as TG
actor "Operations Staff" as OS
actor Parent
participant "IncidentController" as IC
participant "IncidentService" as IS
participant "TrackingAlertService" as TAS
participant "TrackingSnapshotService" as TSS
database "IncidentReportRepository" as IRR
database "TrackingAlertRepository" as TAR
participant "NotificationService" as NS

note over TG: Attendance discrepancy detected (SF-3.2)

TG -> IC : POST /incidents/missing-student (MissingStudentRequest)
IC -> IS : createMissingStudentIncident(request, guideId)
IS -> TSS : getLastSnapshot(studentId)
TSS --> IS : TrackerSnapshot (lat/lng, checkpoint)
IS -> IRR : save(new IncidentReport[\ntype=LOST_STUDENT, severity=CRITICAL,\nstatus=OPEN, lastTrackerSnapshot=snapshot])
IS -> TAS : createAlert(planId, studentId, "MISSING_STUDENT")
TAS -> TAR : save(new TrackingAlert[active=true])
IS -> NS : notifyCritical(OperationsStaff, "MISSING STUDENT ALERT")
IC --> TG : 201 IncidentReportResponse

OS -> IC : POST /incidents/{id}/acknowledge
IC -> IS : acknowledgeIncident(id, staffId)
IS -> IRR : update(incident[status=ACKNOWLEDGED, acknowledgedBy=staffId])
IC --> OS : 200 OK

TG -> TG : Search for missing student

alt Student found
  TG -> IC : POST /incidents/{id}/resolve (note="Student found at checkpoint 3")
  IC -> IS : resolveIncident(id, note, guideId)
  IS -> IRR : update(incident[status=RESOLVED, resolvedBy=guideId, resolvedAt=now])
  IS -> TAS : resolveAlert(alertId)
  IS -> NS : notify(Parents, "Student found and safe")
  IC --> TG : 200 OK
  TG -> TG : Repeat attendance check, allow group to continue

else Student NOT found - Emergency escalation
  OS -> IC : POST /incidents/{id}/escalate
  IC -> IS : escalateIncident(id, staffId)
  IS -> IRR : update(incident[status=ESCALATED])
  IS -> NS : notifyEmergency(School, Parents, "EMERGENCY - student still missing")
  IC --> OS : 200 OK
  OS -> OS : Activate emergency response procedure
end
@enduml
```


---

# WORKFLOW 4 – Safety Monitoring & Incident Management

---

## SF-4.1 – GPS Tracking & Location Monitoring

### Class Diagram

```plantuml
@startuml SF-4.1-ClassDiagram
title SF-4.1 – GPS Tracking and Location Monitoring: Class Diagram

package "tracking" {
  class TelemetryEvent {
    - id : UUID
    - deviceId : UUID
    - assignmentId : UUID
    - ingestionSource : String
    - sourceType : String
    - eventType : String
    - latitude : BigDecimal
    - longitude : BigDecimal
    - filteredLatitude : BigDecimal
    - filteredLongitude : BigDecimal
    - accuracyMeters : BigDecimal
    - speedKph : BigDecimal
    - headingDegrees : BigDecimal
    - batteryLevel : Integer
    - signalQuality : Integer
    - qualityStatus : String
    - recordedAt : Instant
    - receivedAt : Instant
    - processedAt : Instant
  }

  class TrackerAssignment {
    - id : UUID
    - deviceId : UUID
    - operationPlanId : UUID
    - operationVehicleId : UUID
    - rosterStudentId : UUID
    - targetType : String
    - active : boolean
    - lastLocation : String
    - geofenceStates : String
    - etaByCheckpoint : String
  }

  class GpsDevice {
    - id : UUID
    - deviceCode : String
    - trackerState : String
    - batteryLevel : Integer
    - lastSeenAt : Instant
    - lastPositionRecordedAt : Instant
  }

  class OperationCheckpointEvent {
    - id : UUID
    - operationPlanId : UUID
    - checkpointId : UUID
    - deviceId : UUID
    - triggerType : String
    - triggeredAt : Instant
    - latitude : BigDecimal
    - longitude : BigDecimal
  }

  class TrackingAlert {
    - id : UUID
    - operationPlanId : UUID
    - alertType : String
    - severity : String
    - studentId : UUID
    - triggeredAt : Instant
    - resolvedAt : Instant
    - active : boolean
  }

  class VehicleJourney {
    - id : UUID
    - operationPlanId : UUID
    - operationVehicleId : UUID
    - status : String
    - startedAt : Instant
    - endedAt : Instant
    - totalDistanceKm : Double
  }

  interface TelemetryIngestService {
    + ingestTelemetry(deviceCode, telemetry) : void
    + processBatch(events) : void
  }

  interface TrackingOperationQueryService {
    + getLatestLocations(operationPlanId) : List<LocationSnapshot>
    + getStudentLocation(studentId) : LocationSnapshot
    + getCheckpointProgress(planId) : List<OperationCheckpointEvent>
  }

  class MqttTelemetryListener {
    + onMessage(topic, payload) : void
  }

  GpsDevice --> TrackerAssignment
  TrackerAssignment --> TelemetryEvent
  TrackerAssignment --> OperationCheckpointEvent
  TelemetryIngestService ..> TelemetryEvent : stores
  TelemetryIngestService ..> TrackerAssignment : updates
  MqttTelemetryListener --> TelemetryIngestService : triggers
  TrackingOperationQueryService ..> TelemetryEvent : reads
}
@enduml
```

### State Chart

```plantuml
@startuml SF-4.1-StateChart
title SF-4.1 – GPS Tracking Session State Chart

state "GpsDevice" as Device {
  [*] --> UNASSIGNED : Device registered in system
  UNASSIGNED --> ASSIGNED : Assigned to vehicle/student (SF-2.4)
  ASSIGNED --> ACTIVE_TRACKING : Tour started, MQTT stream begins
  ACTIVE_TRACKING --> ASSIGNED : Tour ended, tracking stopped
  ASSIGNED --> UNASSIGNED : Returned and unassigned
}

state "TelemetryEvent Flow" as Flow {
  [*] --> RECEIVED : GPS device sends MQTT message
  RECEIVED --> UNPROCESSED : Event stored in DB
  UNPROCESSED --> ACCEPTED : Quality validation passes (accuracy OK, sequence OK)
  UNPROCESSED --> DEGRADED : Partial quality issues (low accuracy, signal)
  UNPROCESSED --> OUTLIER : Position spike detected (Kalman filter rejects)
  ACCEPTED --> [*] : Propagated to SSE/frontend
  DEGRADED --> [*] : Stored but flagged
  OUTLIER --> [*] : Stored but not shown on map
}

state "Checkpoint Monitoring" as Checkpoint {
  [*] --> PENDING : Checkpoint defined in operation plan
  PENDING --> TRIGGERED : Geofence entered (vehicle within radius)
  TRIGGERED --> COMPLETED : Confirmed by Tour Guide
  COMPLETED --> [*]
}
@enduml
```

### Sequence Diagram

```plantuml
@startuml SF-4.1-SequenceDiagram
title SF-4.1 – GPS Tracking and Location Monitoring: Sequence Diagram

actor Parent
participant "GPS Device (MQTT)" as GPS
participant "MqttTelemetryListener" as MTL
participant "TelemetryIngestService" as TIS
participant "TelemetrySyncProcessor" as TSP
participant "TelemetrySignatureVerifier" as TSV
database "TelemetryEventRepository" as TER
database "TrackerAssignmentRepository" as TAR
participant "TrackingAlertService" as TAS
participant "TrackingSseService" as SSE
participant "TrackingOperationController" as TOC

GPS -> MTL : MQTT publish (topic: telemetry/{deviceCode}, payload: {lat, lng, speed, battery})
MTL -> TIS : ingestTelemetry(deviceCode, payload)
TIS -> TSV : verifySignature(payload)
TSV --> TIS : verified
TIS -> TER : save(new TelemetryEvent[status=UNPROCESSED])

TIS -> TSP : processEvent(event)
TSP -> TSP : validateQuality(event)\napplyKalmanFilter(event)\ndetectOutlier(event)

alt Event quality ACCEPTED
  TSP -> TER : update(event[qualityStatus=ACCEPTED])
  TSP -> TAR : update(assignment.lastLocation = {lat, lng})
  TSP -> TAS : checkGeofenceAlerts(assignment, lat, lng)
  TSP -> SSE : broadcastLocation(planId, {studentId, lat, lng})
else Quality DEGRADED or OUTLIER
  TSP -> TER : update(event[qualityStatus=DEGRADED or OUTLIER])
end

Parent -> TOC : GET /tracking/{planId}/live (SSE connection)
TOC -> SSE : subscribeToStream(planId, parentId)
SSE --> Parent : Server-Sent Events stream (real-time location updates)

Parent -> TOC : GET /tracking/student/{studentId}/location
TOC --> Parent : 200 LocationSnapshot (lat, lng, checkpoint, batteryLevel)
@enduml
```

---

## SF-4.2 – Incident Management

### Class Diagram

```plantuml
@startuml SF-4.2-ClassDiagram
title SF-4.2 – Incident Management: Class Diagram

package "incident" {
  enum EvidenceType {
    PHOTO
    VIDEO
    DOCUMENT
    OTHER
  }

  class IncidentReport {
    - id : UUID
    - tourId : UUID
    - reporterId : UUID
    - reporterRole : ReporterRole
    - incidentType : IncidentType
    - severity : IncidentSeverity
    - status : IncidentStatus
    - title : String
    - description : String
    - incidentTime : Instant
    - locationText : String
    - latitude : Double
    - longitude : Double
    - affectedStudentIds : String
    - acknowledgedBy : UUID
    - acknowledgedAt : Instant
    - resolvedBy : UUID
    - resolvedAt : Instant
    - resolutionNote : String
  }

  class IncidentEvidence {
    - id : UUID
    - incidentReport : IncidentReport
    - evidenceType : EvidenceType
    - mediaUrl : String
    - description : String
    - uploadedAt : Instant
    - uploadedByProfileId : UUID
  }

  class CreateIncidentRequest {
    + tourId : UUID
    + incidentType : IncidentType
    + severity : IncidentSeverity
    + title : String
    + description : String
    + incidentTime : Instant
    + locationText : String
    + affectedStudentIds : List<UUID>
  }

  class AttachEvidenceRequest {
    + incidentId : UUID
    + evidenceType : EvidenceType
    + mediaFile : MultipartFile
    + description : String
  }

  interface IncidentService {
    + createIncident(request, reporterId) : IncidentReportResponse
    + attachEvidence(request) : IncidentEvidenceResponse
    + acknowledgeIncident(id, staffId) : void
    + escalateIncident(id, note) : void
    + resolveIncident(id, note, staffId) : void
    + listByTour(tourId) : List<IncidentSummaryResponse>
  }

  class IncidentCreatedEvent {
    + incidentId : UUID
    + tourId : UUID
    + severity : IncidentSeverity
    + incidentType : IncidentType
  }

  IncidentReport "1" *-- "many" IncidentEvidence
  IncidentEvidence --> EvidenceType
  IncidentService ..> IncidentReport : manages
  IncidentService ..> IncidentCreatedEvent : publishes
}
@enduml
```

### State Chart

```plantuml
@startuml SF-4.2-StateChart
title SF-4.2 – Incident Report Lifecycle

[*] --> OPEN : Tour Guide creates incident report

OPEN --> ACKNOWLEDGED : Operations Staff acknowledges (acknowledgedBy, acknowledgedAt set)

ACKNOWLEDGED --> ESCALATED : Ops Staff escalates or auto-escalation timer fires (BR-102)

ESCALATED --> RESOLVED : Tour Guide / Ops Staff resolves (resolutionNote required)
ACKNOWLEDGED --> RESOLVED : Direct resolve for LOW severity incidents

RESOLVED --> CLOSED : Post-tour archival process (FR-23)

CLOSED --> [*]

note right of OPEN
  Records are NEVER deleted (BR-58)
  only status-transitioned.
end note
@enduml
```

### Sequence Diagram

```plantuml
@startuml SF-4.2-SequenceDiagram
title SF-4.2 – Incident Management: Sequence Diagram

actor "Tour Guide" as TG
actor "Operations Staff" as OS
actor Parent
participant "IncidentController" as IC
participant "IncidentService" as IS
participant "IncidentReviewService" as IRS
database "IncidentReportRepository" as IRR
database "IncidentEvidenceRepository" as IER
participant "NotificationService" as NS

TG -> IC : POST /incidents (CreateIncidentRequest type=INJURY, severity=MEDIUM)
IC -> IS : createIncident(request, guideId)
IS -> IRR : save(new IncidentReport[status=OPEN])
IS -> NS : notify(OperationsStaff, "New incident: INJURY MEDIUM")
IC --> TG : 201 IncidentReportResponse

TG -> IC : POST /incidents/{id}/evidence (photo file)
IC -> IS : attachEvidence(request)
IS -> IER : save(new IncidentEvidence[type=PHOTO, mediaUrl=...])
IC --> TG : 201 IncidentEvidenceResponse

OS -> IC : POST /incidents/{id}/acknowledge
IC -> IRS : acknowledgeIncident(id, staffId)
IRS -> IRR : update(incident[status=ACKNOWLEDGED])
IC --> OS : 200 OK

alt Incident is serious - escalate
  OS -> IC : POST /incidents/{id}/escalate
  IC -> IRS : escalateIncident(id, staffId)
  IRS -> IRR : update(incident[status=ESCALATED])
  IRS -> NS : notify(School, Parents, "SERIOUS incident - emergency response")
  IC --> OS : 200 OK

  OS -> IC : POST /incidents/{id}/resolve (note="Student transported to hospital")
  IC -> IRS : resolveIncident(id, note, staffId)
  IRS -> IRR : update(incident[status=RESOLVED, resolvedAt=now])
  IRS -> NS : notify(Parents, "Incident resolved")
  IC --> OS : 200 OK

else Low severity - handle on-site
  TG -> IC : POST /incidents/{id}/resolve (note="Student fine, minor scrape treated")
  IC -> IS : resolveIncident(id, note, guideId)
  IS -> IRR : update(incident[status=RESOLVED])
  IC --> TG : 200 OK
end

Parent -> IC : GET /incidents?tourId={id}
IC --> Parent : 200 List<IncidentSummaryResponse>
@enduml
```

---

## SF-4.3 – Media Upload & Authorization

### Class Diagram

```plantuml
@startuml SF-4.3-ClassDiagram
title SF-4.3 – Media Upload and Authorization: Class Diagram

package "media" {
  enum MediaType {
    PHOTO
    VIDEO
    LIVESTREAM_CLIP
  }

  enum MediaStatus {
    PENDING
    PROCESSING
    PUBLISHED
    RESTRICTED
    DELETED
  }

  enum FaceProcessingStatus {
    PENDING
    PROCESSING
    COMPLETED
    FAILED
  }

  enum FaceMatchStatus {
    MATCHED
    UNMATCHED
    PARTIAL
    SKIPPED
  }

  class TourMedia {
    - id : UUID
    - tourId : UUID
    - operationPlanId : UUID
    - uploadedByProfileId : UUID
    - mediaType : MediaType
    - status : MediaStatus
    - storageKey : String
    - fileName : String
    - fileSizeBytes : Long
    - faceProcessingStatus : FaceProcessingStatus
    - publishedAt : Instant
    - createdAt : Instant
    - faceMatches : List<MediaFaceMatch>
  }

  class MediaFaceMatch {
    - id : UUID
    - tourMedia : TourMedia
    - rosterStudentId : UUID
    - matchScore : float
    - matchStatus : FaceMatchStatus
    - hasMediaAuthorization : boolean
    - processedAt : Instant
  }

  interface TourMediaService {
    + uploadMedia(tourId, file, type, uploaderId) : MediaUploadResponse
    + processMediaFaceMatches(mediaId) : void
    + applyAuthorizationPolicy(mediaId) : void
    + getAuthorizedMediaForParent(parentId, tourId) : List<MediaItemResponse>
    + moderateMedia(mediaId, request) : void
  }

  interface MediaStorageService {
    + store(file) : String
    + getSignedUrl(storageKey) : String
    + delete(storageKey) : void
  }

  interface MediaAccessPolicyService {
    + hasAuthorization(rosterStudentId, bookingId) : boolean
    + applyPolicy(media) : void
  }

  class MediaFaceProcessingConsumer {
    + consume(event) : void
  }

  TourMedia --> MediaType
  TourMedia --> MediaStatus
  TourMedia --> FaceProcessingStatus
  TourMedia "1" *-- "many" MediaFaceMatch
  MediaFaceMatch --> FaceMatchStatus
  TourMediaService ..> TourMedia : manages
  TourMediaService ..> MediaStorageService : uses
  TourMediaService ..> MediaAccessPolicyService : uses
  MediaFaceProcessingConsumer --> TourMediaService : updates
}
@enduml
```

### State Chart

```plantuml
@startuml SF-4.3-StateChart
title SF-4.3 – Tour Media Lifecycle

state "TourMedia" as Media {
  [*] --> PENDING : Tour Guide uploads photo/video

  PENDING --> PROCESSING : Face recognition job triggered (async background)

  PROCESSING --> PUBLISHED : Face matching complete\nand all matched students have authorization
  PROCESSING --> RESTRICTED : At least one matched student lacks media authorization

  PUBLISHED --> RESTRICTED : Admin applies restriction or consent revoked
  RESTRICTED --> PUBLISHED : Admin lifts restriction or consent granted

  PUBLISHED --> DELETED : Media retention policy applied (post-tour archival)
  RESTRICTED --> DELETED : Retention policy applied

  DELETED --> [*]
}

note right of RESTRICTED
  Media is stored but only visible to:
  - Authorized parents (consent=GRANTED)
  - Operations Staff and Tour Manager
  Parents of students with DENIED consent
  cannot view media featuring their child.
end note
@enduml
```

### Sequence Diagram

```plantuml
@startuml SF-4.3-SequenceDiagram
title SF-4.3 – Media Upload and Authorization: Sequence Diagram

actor "Tour Guide" as TG
actor Parent
participant "TourMediaController" as TMC
participant "TourMediaService" as TMS
participant "MediaStorageService (S3)" as MSS
database "TourMediaRepository" as TMR
participant "MediaFaceProcessingConsumer" as MFPC
participant "InsightFaceClient" as IFC
participant "MediaAccessPolicyService" as MAPS
database "ConsentRepository" as CR
participant "NotificationService" as NS

TG -> TMC : POST /media/upload (tourId, file, type=PHOTO)
TMC -> TMS : uploadMedia(tourId, file, PHOTO, guideId)
TMS -> MSS : store(file)
MSS --> TMS : storageKey
TMS -> TMR : save(new TourMedia[status=PENDING, faceProcessingStatus=PENDING])
TMS -> NS : publishEvent(MediaEventPayload[mediaId])
TMC --> TG : 201 MediaUploadResponse

note over MFPC: Async background job

MFPC -> TMR : update(media[faceProcessingStatus=PROCESSING])
MFPC -> MSS : getSignedUrl(storageKey)
MFPC -> IFC : searchFaces(imageUrl)
IFC --> MFPC : List<{studentId, score}>

loop For each matched student
  MFPC -> CR : findConsent(rosterStudentId, bookingId)
  CR --> MFPC : ConsentDecision
  MFPC -> TMR : save(MediaFaceMatch[studentId, score, hasMediaAuthorization=consent.GRANTED])
end

MFPC -> MAPS : applyPolicy(media)
MAPS -> TMR : update(media[status=PUBLISHED or RESTRICTED, faceProcessingStatus=COMPLETED])

alt Media PUBLISHED
  NS -> NS : notify(authorizedParents, "New tour photos available")
end

Parent -> TMC : GET /media/tour/{tourId}
TMC -> TMS : getAuthorizedMediaForParent(parentId, tourId)
TMS -> MAPS : hasAuthorization(parentId, tourId)
TMS -> TMR : findByTourId(tourId, parentFilter)
TMC --> Parent : 200 List<MediaItemResponse>
@enduml
```


---

# WORKFLOW 5 – Tour Closing & Post-tour Evaluation

---

## SF-5.1 – Final Attendance & Student Handover

### Class Diagram

```plantuml
@startuml SF-5.1-ClassDiagram
title SF-5.1 – Final Attendance and Student Handover: Class Diagram

package "attendance and tracking" {
  enum AttendanceSessionType {
    DEPARTURE
    CHECKPOINT
    RETURN
  }

  class AttendanceSession {
    - id : UUID
    - operationPlanId : UUID
    - sessionType : AttendanceSessionType
    - status : AttendanceSessionStatus
    - totalStudents : int
    - presentByFace : int
    - presentByManual : int
    - startedAt : Instant
    - closedAt : Instant
  }

  class VehicleJourney {
    - id : UUID
    - operationPlanId : UUID
    - status : String
    - startedAt : Instant
    - endedAt : Instant
    - totalDistanceKm : Double
  }

  class OperationCheckpoint {
    - id : UUID
    - operationPlan : OperationPlan
    - name : String
    - sequenceOrder : int
    - isCompleted : boolean
    - completedAt : Instant
  }

  interface AttendanceSessionService {
    + startFinalAttendance(operationPlanId, guideId) : StartAttendanceSessionResponse
    + captureAndMatchFace(request) : AttendanceRecordResponse
    + closeSession(sessionId) : CloseAttendanceSessionResponse
  }

  interface VehicleJourneyService {
    + closeJourney(journeyId) : void
    + getJourney(journeyId) : VehicleJourney
  }

  AttendanceSession --> AttendanceSessionType
  AttendanceSessionService ..> AttendanceSession
  VehicleJourneyService ..> VehicleJourney
}
@enduml
```

### State Chart

```plantuml
@startuml SF-5.1-StateChart
title SF-5.1 – Final Attendance and Student Handover State

state "Final Attendance Session (type=RETURN)" as FA {
  [*] --> ACTIVE : Tour Guide starts final attendance check

  ACTIVE --> CLOSED : All students accounted for (face count == manual count)
  ACTIVE --> DISCREPANCY_FLAGGED : Counts mismatch, resolve before handover

  DISCREPANCY_FLAGGED --> ACTIVE : Guide resolves discrepancy
  DISCREPANCY_FLAGGED --> CLOSED : Override applied with reason

  CLOSED --> [*]
}

state "Student Handover" as Handover {
  [*] --> PENDING : Final attendance CLOSED
  PENDING --> COMPLETED : Teacher confirms receipt of all students
  COMPLETED --> [*]
}

state "VehicleJourney" as Journey {
  ACTIVE --> COMPLETED : Tour Guide confirms End Tour
  COMPLETED --> [*]
}
@enduml
```

### Sequence Diagram

```plantuml
@startuml SF-5.1-SequenceDiagram
title SF-5.1 – Final Attendance and Student Handover: Sequence Diagram

actor "Tour Guide" as TG
actor Teacher
participant "AttendanceSessionController" as ASC
participant "AttendanceSessionService" as ASS
participant "OperationPlanController" as OPC
participant "OperationPlanService" as OPS
participant "VehicleJourneyService" as VJS
database "OperationPlanRepository" as OPR
database "VehicleJourneyRepository" as VJR
participant "NotificationService" as NS

TG -> ASC : POST /attendance-sessions (type=RETURN, operationPlanId)
ASC -> ASS : startFinalAttendance(planId, guideId)
ASS --> TG : 200 StartAttendanceSessionResponse

TG -> ASC : POST /attendance-sessions/{id}/capture (face images)
note right: Face attendance process (same as SF-3.2)
TG -> ASC : PUT /attendance-sessions/{id}/headcount (manualCount=N)
TG -> ASC : POST /attendance-sessions/{id}/close

alt All students present
  ASS --> TG : 200 allPresent=true

  TG -> Teacher : Physically hand over all students
  Teacher -> OPC : POST /operation-plans/{id}/confirm-handover
  OPC -> OPS : confirmStudentHandover(planId, teacherId)
  OPS -> OPR : update(plan.handoverConfirmedAt = now)
  OPC --> Teacher : 200 OK

  TG -> OPC : POST /operation-plans/{id}/end-tour
  OPC -> OPS : endTour(planId, guideId)
  OPS -> VJS : closeJourney(journeyId)
  VJS -> VJR : update(journey[status=COMPLETED, endedAt=now])
  OPS -> OPR : update(plan[status=COMPLETED])
  OPS -> NS : notify(Parents, "Tour completed - students handed back to school")
  OPS -> NS : notify(OperationsStaff, "Tour completed")
  OPC --> TG : 200 OK

else Attendance discrepancy
  ASS --> TG : 200 discrepancy=true
  note right: Resolve discrepancy first (similar to SF-3.3)
end
@enduml
```

---

## SF-5.2 – Tour Closing & Report Generation

### Class Diagram

```plantuml
@startuml SF-5.2-ClassDiagram
title SF-5.2 – Tour Closing and Report Generation: Class Diagram

package "management.operationplan and tracking" {
  class OperationPlan {
    - id : UUID
    - bookingId : UUID
    - status : OperationPlanStatus
    - tourDate : LocalDate
    - completedAt : Instant
  }

  class GpsDevice {
    - id : UUID
    - deviceCode : String
    - trackerState : String
    - lastSeenAt : Instant
  }

  class TrackerAssignment {
    - id : UUID
    - deviceId : UUID
    - operationPlanId : UUID
    - active : boolean
    - replacedAt : Instant
  }

  class VehicleJourney {
    - id : UUID
    - operationPlanId : UUID
    - status : String
    - totalDistanceKm : Double
    - endedAt : Instant
  }

  class TourReport {
    + bookingId : UUID
    + planId : UUID
    + tourDate : LocalDate
    + totalStudents : int
    + attendanceSummary : Map
    + checkpointProgress : List
    + incidentCount : int
    + incidents : List
    + gpsTrail : List
    + mediaCount : int
    + generatedAt : Instant
    + generatedByProfileId : UUID
  }

  interface OperationPlanService {
    + completeTour(planId, staffId) : void
    + generateTourReport(planId) : TourReport
  }

  interface TrackerAssignmentService {
    + deactivateAllForPlan(planId) : void
    + confirmDeviceReturn(assignmentId, staffId) : void
  }

  interface TrackingOperationQueryService {
    + aggregateTourData(planId) : Map
    + stopTracking(planId) : void
  }

  OperationPlan --> TrackerAssignment
  OperationPlan --> VehicleJourney
  OperationPlanService ..> TourReport : generates
  TrackerAssignmentService ..> TrackerAssignment
}
@enduml
```

### State Chart

```plantuml
@startuml SF-5.2-StateChart
title SF-5.2 – Tour Closing and Report Generation State

state "OperationPlan" as Plan {
  ONGOING --> COMPLETED : endTour() confirmed (handover done, all students safe)
}

state "GPS Tracking" as GPS {
  MONITORING --> STOPPED : deactivateAllForPlan(), MQTT stream halted
  STOPPED --> [*]
}

state "TrackerAssignment" as Assignment {
  ACTIVE --> INACTIVE : deactivateAllForPlan()
  INACTIVE --> RETURNED : Operations Staff confirms device return
  RETURNED --> [*]
}

state "TourReport" as Report {
  [*] --> GENERATING : generateTourReport() triggered (async data aggregation)
  GENERATING --> AVAILABLE : All data collected and compiled
  AVAILABLE --> ARCHIVED : After retention period
  ARCHIVED --> [*]
}
@enduml
```

### Sequence Diagram

```plantuml
@startuml SF-5.2-SequenceDiagram
title SF-5.2 – Tour Closing and Report Generation: Sequence Diagram

actor "Tour Guide" as TG
actor "Operations Staff" as OS
participant "OperationPlanController" as OPC
participant "OperationPlanService" as OPS
participant "TrackingOperationController" as TOC
participant "TrackerAssignmentService" as TAS
participant "TrackingOperationQueryService" as TOQS
database "OperationPlanRepository" as OPR
database "TrackerAssignmentRepository" as TAR
database "TelemetryEventRepository" as TER
participant "NotificationService" as NS

TG -> OPC : POST /operation-plans/{id}/end-tour
OPC -> OPS : completeTour(planId, guideId)

OPS -> TOQS : stopTracking(planId)
TOQS -> TAS : deactivateAllForPlan(planId)
TAS -> TAR : update(all assignments where planId, active=false)

OPS -> OPR : update(plan[status=COMPLETED, completedAt=now])
OPS -> NS : notify(Parents, "Tour completed")
OPC --> TG : 200 OK

TG -> OS : Return GPS devices physically
OS -> TOC : POST /tracking/devices/{id}/return (operationPlanId)
TOC -> TAS : confirmDeviceReturn(assignmentId, staffId)
TAS -> TAR : update(assignment[returned=true, returnedAt=now])
TOC --> OS : 200 OK

OS -> OPC : POST /operation-plans/{id}/report
OPC -> OPS : generateTourReport(planId)
OPS -> TOQS : aggregateTourData(planId)
TOQS -> TER : query GPS trail data for planId
TOQS --> OPS : aggregatedData (trail, checkpoints, distances)
OPS -> OPS : compile attendance summary, collect incident list, count media items
OPS --> OPC : TourReport
OPC --> OS : 200 TourReport

OS -> OPC : PUT /operation-plans/{id}/media-retention
OPC -> OPS : applyMediaRetentionPolicy(planId)
OPS -> OPS : Mark expired media for deletion based on SystemPolicy.retentionDays
OPC --> OS : 200 OK
@enduml
```

---

## SF-5.3 – Feedback Collection

> **[📝 PLANNED]** Module Feedback chưa được triển khai trong codebase hiện tại. Các sơ đồ dưới đây dựa trên đặc tả workflow WF5 và thiết kế dự kiến.

### Class Diagram

```plantuml
@startuml SF-5.3-ClassDiagram
title SF-5.3 – Feedback Collection: Class Diagram [PLANNED]

package "feedback [PLANNED - not yet implemented]" {
  note "Feedback module is planned but not yet\nimplemented in the current codebase.\nStructures below are based on WF5 workflow specification." as N1

  enum SubmitterRole {
    SCHOOL
    PARENT
  }

  class TourFeedback {
    - id : UUID
    - bookingId : UUID
    - operationPlanId : UUID
    - submittedByProfileId : UUID
    - submitterRole : SubmitterRole
    - overallRating : int
    - safetyRating : int
    - guideRating : int
    - comment : String
    - submittedAt : Instant
  }

  class FeedbackSummary {
    + bookingId : UUID
    + totalResponses : int
    + averageOverallRating : double
    + averageSafetyRating : double
    + averageGuideRating : double
    + generatedAt : Instant
  }

  interface FeedbackService {
    + submitFeedback(request, userId) : void
    + getSummary(bookingId) : FeedbackSummary
    + listFeedback(bookingId) : List<TourFeedback>
  }

  TourFeedback --> SubmitterRole
  FeedbackService ..> TourFeedback : manages
  FeedbackService ..> FeedbackSummary : generates
}
@enduml
```

### State Chart

```plantuml
@startuml SF-5.3-StateChart
title SF-5.3 – Feedback Collection [PLANNED]

state "TourFeedback" as FB {
  [*] --> PENDING_INVITE : Tour marked COMPLETED, system sends invitations
  PENDING_INVITE --> SUBMITTED : School / Parent submits rating and comment
  PENDING_INVITE --> EXPIRED : Invitation expires (no response within window)
  SUBMITTED --> [*]
  EXPIRED --> [*]
}

state "FeedbackSummary" as Summary {
  [*] --> AGGREGATING : System collects all submissions
  AGGREGATING --> AVAILABLE : Summary computed and stored
  AVAILABLE --> [*]
}
@enduml
```

### Sequence Diagram

```plantuml
@startuml SF-5.3-SequenceDiagram
title SF-5.3 – Feedback Collection [PLANNED]

actor "Operations Staff" as OS
actor School
actor Parent
participant "FeedbackController [PLANNED]" as FC
participant "FeedbackService [PLANNED]" as FS
database "FeedbackRepository [PLANNED]" as FR
participant "NotificationService" as NS

OS -> NS : Trigger feedback invitation (after tour COMPLETED)
NS -> School : Send feedback request notification
NS -> Parent : Send feedback request notification

School -> FC : POST /feedback (rating=5, comment="Excellent tour")
FC -> FS : submitFeedback(request, schoolRepId, role=SCHOOL)
FS -> FR : save(new TourFeedback[role=SCHOOL, rating=5])
FC --> School : 200 OK

Parent -> FC : POST /feedback (rating=4, safetyRating=5)
FC -> FS : submitFeedback(request, parentId, role=PARENT)
FS -> FR : save(new TourFeedback[role=PARENT, rating=4])
FC --> Parent : 200 OK

OS -> FC : GET /feedback/{bookingId}/summary
FC -> FS : getSummary(bookingId)
FS -> FR : aggregateFeedback(bookingId)
FR --> FS : FeedbackSummary
FC --> OS : 200 FeedbackSummary

OS -> FC : POST /tour/{bookingId}/complete-lifecycle
FC -> FS : completeTourLifecycle(bookingId)
FS -> FR : markLifecycleComplete(bookingId)
FC --> OS : 200 OK
@enduml
```

---

# Tổng kết

## Sơ đồ phụ thuộc giữa các Sub-flow

```plantuml
@startuml DependencyOverview
title KTBMS – Sub-flow Dependency Overview

skinparam rectangle {
  BackgroundColor #EAF2F8
  BorderColor #2E86C1
}

rectangle "WF1 – Booking and Contract" {
  rectangle "SF-1.1\nCreate Booking" as SF11
  rectangle "SF-1.2\nManage Proposal" as SF12
  rectangle "SF-1.3\nContract Upload" as SF13
}

rectangle "WF2 – Pre-tour Preparation" {
  rectangle "SF-2.1\nRoster Import" as SF21
  rectangle "SF-2.2\nParent Linking" as SF22
  rectangle "SF-2.3\nFace Enrollment" as SF23
  rectangle "SF-2.4\nOperation Plan" as SF24
}

rectangle "WF3 – Tour Operation" {
  rectangle "SF-3.1\nTour Start" as SF31
  rectangle "SF-3.2\nFace Attendance" as SF32
  rectangle "SF-3.3\nMissing Student" as SF33
}

rectangle "WF4 – Safety Monitoring" {
  rectangle "SF-4.1\nGPS Tracking" as SF41
  rectangle "SF-4.2\nIncident Mgmt" as SF42
  rectangle "SF-4.3\nMedia Auth" as SF43
}

rectangle "WF5 – Tour Closing" {
  rectangle "SF-5.1\nFinal Attendance" as SF51
  rectangle "SF-5.2\nTour Report" as SF52
  rectangle "SF-5.3\nFeedback [PLANNED]" as SF53
}

SF11 --> SF12
SF12 --> SF13
SF13 --> SF21

SF21 --> SF22
SF21 --> SF23
SF22 --> SF24
SF23 --> SF24

SF24 --> SF31
SF31 --> SF32
SF32 --> SF33

SF31 --> SF41
SF41 --> SF42
SF41 --> SF43

SF32 --> SF51
SF51 --> SF52
SF52 --> SF53
@enduml
```

## Trạng thái triển khai

| Sub-flow | Class Diagram | State Chart | Sequence Diagram |
|----------|:---:|:---:|:---:|
| SF-1.1 Create Booking | ✅ | ✅ | ✅ |
| SF-1.2 Manage Proposal | ✅ | ✅ | ✅ |
| SF-1.3 Contract Upload | ✅ | ✅ | ✅ |
| SF-2.1 Roster Import | ✅ | ✅ | ✅ |
| SF-2.2 Parent Linking | ✅ | ✅ | ✅ |
| SF-2.3 Face Enrollment | ✅ | ✅ | ✅ |
| SF-2.4 Operation Plan | ✅ | ✅ | ✅ |
| SF-3.1 Tour Start | ✅ | ✅ | ✅ |
| SF-3.2 Face Attendance | ✅ | ✅ | ✅ |
| SF-3.3 Missing Student | ✅ | ✅ | ✅ |
| SF-4.1 GPS Tracking | ✅ | ✅ | ✅ |
| SF-4.2 Incident Mgmt | ✅ | ✅ | ✅ |
| SF-4.3 Media Auth | ✅ | ✅ | ✅ |
| SF-5.1 Final Attendance | ✅ | ✅ | ✅ |
| SF-5.2 Tour Report | ✅ | ✅ | ✅ |
| SF-5.3 Feedback | 📝 Planned | 📝 Planned | 📝 Planned |
