# WF2 – Pre-tour Preparation

> Packages: `features.roster`, `features.parent`, `features.facevector`, `management.operationplan`
> Branch focus: unified roster, lock-roster, insurance, meal gate, plan guides

```plantuml
@startuml
title WF2 - Sub-flow Decomposition
left to right direction
rectangle "SF2.1\nRoster Import" as S21 #90EE90
rectangle "SF2.2\nParent Invite\n& Link" as S22 #90EE90
rectangle "SF2.3\nFace Enrollment" as S23 #90EE90
rectangle "SF2.4\nMedia Consent" as S24 #FFCCCC
rectangle "SF2.5\nResource\nAssignment" as S25 #90EE90
rectangle "SF2.6\nReady &\nLock READY" as S26 #90EE90
rectangle "SF2.7\nAssign Teachers" as S27 #FFCCCC
S21 --> S22
S21 --> S23
S21 --> S25
S22 ..> S24
S25 --> S26
S25 ..> S27
legend right
  |<#90EE90> Implemented |
  |<#FFCCCC> Incomplete (empty) |
endlegend
@enduml
```

---

<a id="sf21"></a>

# SF2.1 – Student Roster Import

**Status:** ✅ Implemented
**API:** `POST /api/v1/bookings/{bookingId}/rosters/import` (async 202)

## Class Diagram

```plantuml
@startuml SF21_Class
skinparam classAttributeIconSize 0

class BookingRosterStudent {
  + id: UUID
  + bookingId: UUID
  + fullName: String
  + status: RosterStatus
  + consents: List
}

class BookingRosterAccompanying
class RosterImportBatch {
  + id: UUID
  + bookingId: UUID
  + status: RosterImportStatus
  + totalRows: int
  + successCount: int
  + errorCount: int
}

enum RosterImportStatus {
  STARTED
  SUCCESS
  PARTIAL_SUCCESS
  FAILED
  REJECTED
  ANONYMIZED
}

enum RosterStatus {
  ACTIVE
  ANONYMIZED
  DELETED
}

class RosterController
class RosterImportService
class RosterImportBatchRepository
class BookingRosterStudentRepository
class RosterFileParser
class RosterRowValidator

RosterImportBatch --> RosterImportStatus
BookingRosterStudent --> RosterStatus
RosterController --> RosterImportService
RosterImportService --> RosterFileParser
RosterImportService --> RosterRowValidator
RosterImportService --> RosterImportBatchRepository
RosterImportService --> BookingRosterStudentRepository
@enduml
```

## State Chart

```plantuml
@startuml SF21_State
[*] --> STARTED : POST import
STARTED --> SUCCESS : all rows OK
STARTED --> PARTIAL_SUCCESS : some errors
STARTED --> FAILED : system error
STARTED --> REJECTED : booking not CONFIRMED
ACTIVE --> DELETED : soft remove
ACTIVE --> ANONYMIZED : retention
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF21_Seq
actor "School Representative" as Actor
boundary "VentourKids Web Portal" as Portal
control "RosterController" as Controller
control "RosterImportService" as Service
control "RosterImportBatchRepository" as Repo
database "Database" as DB

Actor -> Portal : 1. uploadRosterFile(excelFile)
activate Portal
Portal -> Controller : 2. importRoster(bookingId, excelFile)
activate Controller
Controller -> Service : 3. validateAndStartImport(bookingId, excelFile)
activate Service

alt validation success
  Service -> Repo : 4. saveBatch(STARTED)
  activate Repo
  Repo -> DB : 5. insert(roster_import_batch)
  activate DB
  DB --> Repo : 6. :RosterImportBatch
  deactivate DB
  Repo --> Service : 7. :RosterImportBatch
  deactivate Repo
  Service -> Repo : 8. saveStudentsAndAccompanying(rows)
  activate Repo
  Repo -> DB : 9. upsert(roster_students, accompanying)
  activate DB
  DB --> Repo : 10. :saved
  deactivate DB
  Repo --> Service : 11. :saved
  deactivate Repo
  Service -> Repo : 12. updateBatchStatus(SUCCESS)
  activate Repo
  Repo -> DB : 13. update(batch)
  activate DB
  DB --> Repo : 14. :RosterImportBatch
  deactivate DB
  Repo --> Service : 15. :RosterImportBatch
  deactivate Repo
  Service --> Controller : 16. :ImportResult [batchId, status=SUCCESS]
  deactivate Service
  Controller --> Portal : 17. :ResponseDTO [batchId, status=SUCCESS]
  deactivate Controller
  Portal --> Actor : 18. displayImportResult()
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

<a id="sf22"></a>

# SF2.2 – Parent Invite & Account Linking

**Status:** ✅ Implemented
**API:** parent-invitations, invitation accept/set-password, link-child / trip-link OTP

## Class Diagram

```plantuml
@startuml SF22_Class
skinparam classAttributeIconSize 0

class ParentInvitation {
  + id: UUID
  + operationPlanId: UUID
  + email: String
  + status: String
  + kind: GUARDIAN | FIELD_ADULT
  + expiresAt: Instant
}

class ParentTripLink {
  + id: UUID
  + parentProfileId: UUID
  + rosterStudentId: UUID
  + operationPlanId: UUID
  + status: ParentTripLinkStatus
}

enum ParentTripLinkStatus {
  ACTIVE
  EXPIRED
  REVOKED
}

class ParentInvitationController
class InvitationActivationController
class ParentChildController
class ParentInvitationService
class InvitationActivationService
class ParentChildService
class ParentInvitationRepository
class ParentTripLinkRepository

ParentTripLink --> ParentTripLinkStatus
ParentInvitationController --> ParentInvitationService
InvitationActivationController --> InvitationActivationService
ParentChildController --> ParentChildService
ParentInvitationService --> ParentInvitationRepository
ParentChildService --> ParentTripLinkRepository
@enduml
```

## State Chart

```plantuml
@startuml SF22_State
[*] --> PENDING : create invitation
PENDING --> ACCEPTED : accept + set password
PENDING --> EXPIRED : timeout
PENDING --> REVOKED : revoke
[*] --> ACTIVE : link-child
ACTIVE --> REVOKED : revoke
ACTIVE --> EXPIRED : plan completed
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF22_Seq
actor "Ops Staff" as Actor
boundary "VentourKids Web Portal" as Portal
control "ParentInvitationController" as Controller
control "ParentInvitationService" as Service
control "ParentInvitationRepository" as Repo
database "Database" as DB

Actor -> Portal : 1. fillParentInviteForm(planId, email, studentId)
activate Portal
Portal -> Controller : 2. createParentInvitation(request)
activate Controller
Controller -> Service : 3. validateAndCreateInvitation(request)
activate Service

alt validation success
  Service -> Repo : 4. saveInvitation(PENDING)
  activate Repo
  Repo -> DB : 5. insert(parent_invitation)
  activate DB
  DB --> Repo : 6. :ParentInvitation
  deactivate DB
  Repo --> Service : 7. :ParentInvitation
  deactivate Repo
  Service --> Controller : 8. :InviteResult [inviteLink, status=PENDING]
  deactivate Service
  Controller --> Portal : 9. :ResponseDTO [inviteLink]
  deactivate Controller
  Portal --> Actor : 10. displayInviteSent()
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

> Parent accept invite + link-child: cùng form lifeline (`Parent` → `Web Portal` → `InvitationActivationController` / `ParentChildController` → Service → Repository → Database).

---

<a id="sf23"></a>

# SF2.3 – Facial Data Enrollment

**Status:** ✅ Implemented
**API:** `POST /api/v1/face/enrollments/multi-angle`, `GET /api/v1/face/students/{id}/status`

## Class Diagram

```plantuml
@startuml SF23_Class
skinparam classAttributeIconSize 0

class FaceVectorController
class FaceVectorService {
  + enrollMultiAngle(...)
  + getStudentStatus(studentId)
}
class ParentChildService
class BookingRosterStudent {
  + faceStatus: String
}

FaceVectorController --> FaceVectorService
ParentChildService ..> FaceVectorService
FaceVectorService --> BookingRosterStudent
@enduml
```

## State Chart

```plantuml
@startuml SF23_State
[*] --> NOT_ENROLLED
NOT_ENROLLED --> ENROLLING : multi-angle enroll
ENROLLING --> ACTIVE : quality OK
ENROLLING --> NEEDS_RECAPTURE : quality fail
NEEDS_RECAPTURE --> ENROLLING : recapture
ACTIVE --> ENROLLING : update
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF23_Seq
actor "Teacher / Parent" as Actor
boundary "VentourKids Web Portal" as Portal
control "FaceVectorController" as Controller
control "FaceVectorService" as Service
control "BookingRosterStudentRepository" as Repo
database "Database" as DB

Actor -> Portal : 1. captureFaceAngles(studentId, images)
activate Portal
Portal -> Controller : 2. enrollMultiAngle(studentId, images)
activate Controller
Controller -> Service : 3. validateAndEnroll(studentId, images)
activate Service

alt quality acceptable
  Service -> Repo : 4. saveVectorsAndStatus(ACTIVE)
  activate Repo
  Repo -> DB : 5. upsert(face_vectors, faceStatus)
  activate DB
  DB --> Repo : 6. :saved
  deactivate DB
  Repo --> Service : 7. :saved
  deactivate Repo
  Service --> Controller : 8. :EnrollResult [status=ACTIVE]
  deactivate Service
  Controller --> Portal : 9. :ResponseDTO [status=ACTIVE]
  deactivate Controller
  Portal --> Actor : 10. displayEnrollmentSuccess()
  deactivate Portal
else quality failure
  Service -> Repo : 4. saveStatus(NEEDS_RECAPTURE)
  activate Repo
  Repo -> DB : 5. update(faceStatus)
  activate DB
  DB --> Repo : 6. :saved
  deactivate DB
  Repo --> Service : 7. :saved
  deactivate Repo
  Service --> Controller : 8. :EnrollResult [status=NEEDS_RECAPTURE]
  deactivate Service
  Controller --> Portal : 9. :ResponseDTO [errors=qualityErrors]
  deactivate Controller
  Portal --> Actor : 10. displayRecaptureRequired()
  deactivate Portal
end
@enduml
```

---

<a id="sf24"></a>

# SF2.4 – Media / Consent Authorization (4 scopes)

**Status:** ✅ Documented
**API:** authorization records by operation plan, parent read-only status, shared consent gate

## Class Diagram

```plantuml
@startuml SF24_Class
skinparam classAttributeIconSize 0

class OperationPlan {
  + id: UUID
  + status: OperationPlanStatus
}

class BookingRosterStudent {
  + id: UUID
  + operationPlanId: UUID
  + rosterStatus: String
}

class ParentLink {
  + id: UUID
  + status: String
}

class AuthorizationRecord {
  + id: UUID
  + operationPlanId: UUID
  + rosterStudentId: UUID
  + scope: AuthorizationScope
  + authorized: Boolean
  + confirmationChannel: String
  + evidenceDocumentId: UUID?
  + confirmedBy: UUID
  + confirmedAt: Instant
  + supersededAt: Instant?
}

enum AuthorizationScope {
  FACE_ATTENDANCE
  MEDIA_VISIBILITY
  LIVESTREAM_ACCESS
  INDIVIDUAL_TRACKER
}

class DocumentMetadata
class AuthorizationRecordController
class AuthorizationRecordService
class AuthorizationRecordRepository
class ConsentGateService

OperationPlan "1" *-- "*" BookingRosterStudent
ParentLink "*" --> "1" BookingRosterStudent
AuthorizationRecord "*" --> "1" OperationPlan
AuthorizationRecord "*" --> "1" BookingRosterStudent
AuthorizationRecord "*" --> "1" AuthorizationScope
AuthorizationRecord "*" --> "0..1" DocumentMetadata : evidence
AuthorizationRecordController --> AuthorizationRecordService
AuthorizationRecordService --> AuthorizationRecordRepository
ConsentGateService --> AuthorizationRecordRepository
@enduml
```

## State Chart

```plantuml
@startuml SF24_State
[*] --> NOT_RECORDED
NOT_RECORDED --> AUTHORIZED : record authorized=true
NOT_RECORDED --> DENIED : record authorized=false
AUTHORIZED --> SUPERSEDED : new decision
DENIED --> SUPERSEDED : new decision
SUPERSEDED --> AUTHORIZED : latest authorized=true
SUPERSEDED --> DENIED : latest authorized=false
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF24_Seq
actor "School Representative / Teacher" as Actor
boundary "VentourKids Web Portal" as Portal
control "AuthorizationRecordController" as Controller
control "AuthorizationRecordService" as Service
control "ConsentGateService" as Gate
database "AuthorizationRecordRepository" as Repo
database "Database" as DB

Actor -> Portal : 1. selectStudentAndScopes(planId, studentId)
Portal -> Controller : 2. recordAuthorizations(planId, request)
Controller -> Service : 3. validatePlanAndStudent(planId, studentId)

loop each scope
  Service -> Repo : 4. supersedeActive(planId, studentId, scope)
  Repo -> DB : 5. update superseded_at
  DB --> Repo : 6. updated
  Service -> Repo : 7. save(AuthorizationRecord)
  Repo -> DB : 8. insert authorization_record
  DB --> Repo : 9. saved
end

Service --> Controller : 10. AuthorizationRecordResponse[]
Controller --> Portal : 11. saved
Portal --> Actor : 12. displayAuthorizationStatus()

group Later feature gate
  Portal -> Gate : 13. isAuthorized(planId, studentId, scope)
  Gate -> Repo : 14. isAuthorized(planId, studentId, scope)
  Repo --> Gate : 15. true / false
  Gate --> Portal : 16. allow / deny
end
@enduml
```

---

<a id="sf25"></a>

# SF2.5 – Operation Plan Resource Assignment

**Status:** ✅ Implemented
**API:** claim/assign, vehicles, guide, tracker, student/adult→vehicle, checkpoints, prep-tasks, insurance docs, plan guides

## Class Diagram

```plantuml
@startuml SF25_Class
skinparam classAttributeIconSize 0

class OperationPlan {
  + id: UUID
  + bookingId: UUID
  + status: OperationPlanStatus
  + plannedDate: LocalDate
  + rosterLockedAt: Instant?
  + leadOperatorStaffProfileId: UUID?
}

class OperationVehicle {
  + id: UUID
  + plateNumber: String?
  + driverName: String?
  + tourGuideProfileId: UUID?
  + trackerDeviceCode: String?
}

class OperationCheckpoint
class OperationVehicleRoster
class OperationPrepTaskItem
class InsuranceDocument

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

class OperationPlanController
class OperationVehicleController
class OperationPlanInsuranceController
class OperationPlanService
class OperationVehicleService
class OperationPlanRepository
class OperationVehicleRepository

OperationPlan --> OperationPlanStatus
OperationPlan "1" *-- "*" OperationVehicle
OperationPlan "1" *-- "*" OperationCheckpoint
OperationPlan "1" *-- "*" OperationPrepTaskItem
OperationVehicle "1" *-- "*" OperationVehicleRoster
OperationPlanController --> OperationPlanService
OperationVehicleController --> OperationVehicleService
OperationPlanService --> OperationPlanRepository
OperationVehicleService --> OperationVehicleRepository
@enduml
```

## State Chart

```plantuml
@startuml SF25_State
[*] --> PENDING_PLANNING
PENDING_PLANNING --> PLANNING : CLAIM
PLANNING --> IN_REVIEW : SUBMIT
IN_REVIEW --> PLANNING : RETURN
IN_REVIEW --> APPROVED : APPROVE
PLANNING --> CANCELLED
IN_REVIEW --> CANCELLED
APPROVED --> CANCELLED
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF25_Seq
actor "Ops Staff" as Actor
boundary "VentourKids Web Portal" as Portal
control "OperationPlanController" as Controller
control "OperationPlanService" as Service
control "OperationPlanRepository" as Repo
database "Database" as DB

Actor -> Portal : 1. openOperationWorkspace(planId)
activate Portal
Portal -> Controller : 2. claimPlan(planId)
activate Controller
Controller -> Service : 3. validateAndClaim(planId)
activate Service

alt validation success
  Service -> Repo : 4. updatePlanStatus(PLANNING)
  activate Repo
  Repo -> DB : 5. update(operation_plan)
  activate DB
  DB --> Repo : 6. :OperationPlan
  deactivate DB
  Repo --> Service : 7. :OperationPlan
  deactivate Repo
  Service --> Controller : 8. :PlanResult [status=PLANNING]
  deactivate Service
  Controller --> Portal : 9. :ResponseDTO [showResourceAssignment=true]
  deactivate Controller
  Portal --> Actor : 10. displayResourceAssignmentForm()
  deactivate Portal

  Actor -> Portal : 11. assignVehicleGuideTracker(planId, resourceInfo)
  activate Portal
  Portal -> Controller : 12. assignResources(planId, resourceInfo)
  activate Controller
  Controller -> Service : 13. saveVehiclesGuideTracker(planId, resourceInfo)
  activate Service
  Service -> Repo : 14. saveVehiclesAndAssignments(resources)
  activate Repo
  Repo -> DB : 15. insert/update(operation_vehicles)
  activate DB
  DB --> Repo : 16. :saved
  deactivate DB
  Repo --> Service : 17. :saved
  deactivate Repo
  Service --> Controller : 18. :AssignResult [success=true]
  deactivate Service
  Controller --> Portal : 19. :ResponseDTO [resourcesAssigned=true]
  deactivate Controller
  Portal --> Actor : 20. displayResourcesAssigned()
  deactivate Portal

  Actor -> Portal : 21. submitForReview(planId)
  activate Portal
  Portal -> Controller : 22. submitPlan(planId)
  activate Controller
  Controller -> Service : 23. validateAndSubmit(planId)
  activate Service
  Service -> Repo : 24. updatePlanStatus(IN_REVIEW)
  activate Repo
  Repo -> DB : 25. update(operation_plan)
  activate DB
  DB --> Repo : 26. :OperationPlan
  deactivate DB
  Repo --> Service : 27. :OperationPlan
  deactivate Repo
  Service --> Controller : 28. :PlanResult [status=IN_REVIEW]
  deactivate Service
  Controller --> Portal : 29. :ResponseDTO [status=IN_REVIEW]
  deactivate Controller
  Portal --> Actor : 30. displaySubmittedForReview()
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

<a id="sf26"></a>

# SF2.6 – Lock Roster, Ready Check & Lock READY

**Status:** ✅ Implemented
**API:** `PATCH .../lock-roster`, `GET .../ready-check`, `PATCH .../lock`
(+ insurance upload, meal-allergy checkpoint confirm)

## Class Diagram

```plantuml
@startuml SF26_Class
skinparam classAttributeIconSize 0

class OperationPlanController
class OperationPlanService {
  + lockRoster(id)
  + readyCheck(id)
  + lockToReady(id)
}
class OperationPlanReadyValidator
class OperationPlanInsuranceReadyGateImpl
class MealAllergyReadyGateImpl
class OperationPlanStateMachine
class OperationPlanRepository

OperationPlanController --> OperationPlanService
OperationPlanService --> OperationPlanReadyValidator
OperationPlanReadyValidator --> OperationPlanInsuranceReadyGateImpl
OperationPlanReadyValidator --> MealAllergyReadyGateImpl
OperationPlanService --> OperationPlanStateMachine
OperationPlanService --> OperationPlanRepository
@enduml
```

## State Chart

```plantuml
@startuml SF26_State
APPROVED --> READY : LOCK\n[ready-check pass]
note right of READY
  Preconditions:
  - rosterLockedAt set (lock-roster)
  - vehicles/guides/groups/prep OK
  - meal gate (default ON)
  - insurance gate (flag, default OFF)
end note
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF26_Seq
actor "Ops Staff / TM" as Actor
boundary "VentourKids Web Portal" as Portal
control "OperationPlanController" as Controller
control "OperationPlanService" as Service
control "OperationPlanRepository" as Repo
database "Database" as DB

Actor -> Portal : 1. lockRoster(planId)
activate Portal
Portal -> Controller : 2. lockRoster(planId)
activate Controller
Controller -> Service : 3. validateAndLockRoster(planId)
activate Service
Service -> Repo : 4. saveRosterLockedAt(now)
activate Repo
Repo -> DB : 5. update(operation_plan)
activate DB
DB --> Repo : 6. :OperationPlan
deactivate DB
Repo --> Service : 7. :OperationPlan
deactivate Repo
Service --> Controller : 8. :PlanResult [rosterLocked=true]
deactivate Service
Controller --> Portal : 9. :ResponseDTO [rosterLocked=true]
deactivate Controller
Portal --> Actor : 10. displayRosterLocked()
deactivate Portal

Actor -> Portal : 11. runReadyCheck(planId)
activate Portal
Portal -> Controller : 12. readyCheck(planId)
activate Controller
Controller -> Service : 13. validateReadyGates(planId)
activate Service
Service -> Repo : 14. loadPlanForReadyCheck(planId)
activate Repo
Repo -> DB : 15. select(operation_plan)
activate DB
DB --> Repo : 16. :OperationPlan
deactivate DB
Repo --> Service : 17. :OperationPlan
deactivate Repo
Service --> Controller : 18. :ReadyCheckResult [gates]
deactivate Service
Controller --> Portal : 19. :ResponseDTO [gates]
deactivate Controller
Portal --> Actor : 20. displayReadyCheckResult()
deactivate Portal

Actor -> Portal : 21. lockPlanToReady(planId)
activate Portal
Portal -> Controller : 22. lockToReady(planId)
activate Controller
Controller -> Service : 23. validateAndLockReady(planId)
activate Service

alt all required gates pass
  Service -> Repo : 24. updatePlanStatus(READY)
  activate Repo
  Repo -> DB : 25. update(operation_plan)
  activate DB
  DB --> Repo : 26. :OperationPlan
  deactivate DB
  Repo --> Service : 27. :OperationPlan
  deactivate Repo
  Service --> Controller : 28. :PlanResult [status=READY]
  deactivate Service
  Controller --> Portal : 29. :ResponseDTO [status=READY]
  deactivate Controller
  Portal --> Actor : 30. displayTourReady()
  deactivate Portal
else gate failure
  Service --> Controller : 24. :ValidationException [failedGates]
  deactivate Service
  Controller --> Portal : 25. :ResponseDTO [errors=failedGates]
  deactivate Controller
  Portal --> Actor : 26. displayReadyCheckErrors()
  deactivate Portal
end
@enduml
```

---

<a id="sf27"></a>

# SF2.7 – Assign Teachers to Groups

**Status:** ❌ Chưa hoàn thành

## Class Diagram

*(bỏ trống)*

## State Chart

*(bỏ trống)*

## Sequence Diagram

*(bỏ trống)*
