# WF2 — Pre-tour Preparation

| Field | Value |
|-------|-------|
| **Document ID** | `KTBMS-WORKFLOW-DIAGRAMS-002` |
| **Main Workflow** | WF2 — Pre-tour Preparation |
| **Packages** | `features.roster`, `features.parent`, `features.facevector`, `management.operationplan`, `management.gpsdevice`, `features.tracking` |

---

## WF2.1 — Import danh sách học sinh (Roster)

**Actors:** School, KTBMS System  
**Trạng thái:** ✅ Đã triển khai

### Class Diagram

```plantuml
@startuml
title WF2.1 - Student Roster Import

class RosterController {
  +importRoster(bookingId, file)
  +getImportStatus(bookingId, batchId)
  +listStudents(bookingId)
  +listAccompanying(bookingId)
}

class RosterImportService {
  +importAsync()
  +validate()
}

class RosterFileParser
class RosterRowValidator
class RosterDuplicateDetector

class BookingRosterStudent {
  +id: UUID
  +bookingId: UUID
  +fullName: String
  +className: String
  +status: RosterStatus
}

class RosterImportBatch {
  +status: RosterImportStatus
}

enum RosterImportStatus {
  STARTED
  SUCCESS
  PARTIAL_SUCCESS
  FAILED
  REJECTED
}

RosterController --> RosterImportService
RosterImportService --> RosterFileParser
RosterImportService --> RosterRowValidator
RosterImportService --> BookingRosterStudent
RosterImportService --> RosterImportBatch
@enduml
```

### State Chart

```plantuml
@startuml
title WF2.1 - Roster import batch status

[*] --> STARTED : POST import
STARTED --> SUCCESS : all rows valid
STARTED --> PARTIAL_SUCCESS : some errors
STARTED --> FAILED : fatal error
STARTED --> REJECTED : validation failed
@enduml
```

### Sequence Diagram

```plantuml
@startuml
title WF2.1 - Student Roster Import

actor "School" as School
participant "RosterController" as C
participant "RosterImportService" as S
participant "OperationPlanService" as OP
database "booking_roster_students" as DB

School -> C : POST /bookings/{id}/rosters/import\n(Excel file)
C -> S : importAsync(bookingId, file)
S -> S : parse + validate rows
alt Valid
  S -> DB : create BookingRosterStudent records
  S -> OP : ensureForConfirmedBooking()
  C --> School : batchId (STARTED → SUCCESS)
else Invalid
  S --> C : validation errors
  School -> C : re-upload corrected file
end

School -> C : GET /rosters/imports/{batchId}
C --> School : RosterImportStatusResponse
@enduml
```

---

## WF2.2 — Mời & Liên kết tài khoản Phụ huynh

**Actors:** Operations Staff, Parent, KTBMS System  
**Trạng thái:** ✅ Đã triển khai

### Class Diagram

```plantuml
@startuml
title WF2.2 - Parent Invitation & Account Linking

class ParentInvitationController {
  +sendInvitations(operationPlanId)
  +resend(operationPlanId)
  +list(operationPlanId)
}

class ParentInvitationService
class InvitationActivationController {
  +acceptInvitation()
  +setPassword()
}

class ParentChildController {
  +linkChild()
  +linkChildByFace()
  +searchStudents()
}

class ParentChildService
class ParentChildLink {
  +parentAccountId: UUID
  +rosterStudentId: UUID
}

class AccompanyingFieldInvitationController
class TripFieldGrant

ParentInvitationController --> ParentInvitationService
ParentChildController --> ParentChildService
ParentChildService --> ParentChildLink
@enduml
```

### State Chart

```plantuml
@startuml
title WF2.2 - Parent link lifecycle

state "Invitation" as I {
  [*] --> SENT : SMS invite
  SENT --> ACTIVATED : accept + set password
}

state "ParentChildLink" as L {
  [*] --> PENDING : link request
  PENDING --> ACTIVE : OTP verified / face match
}
@enduml
```

### Sequence Diagram

```plantuml
@startuml
title WF2.2 - Parent Invitation & Linking

actor "Ops Staff" as Ops
actor "Parent" as Parent
participant "ParentInvitationController" as PIC
participant "InvitationActivationController" as IAC
participant "ParentChildController" as PCC

Ops -> PIC : POST /operation-plans/{id}/parent-invitations
PIC --> Ops : invitations sent (SMS)

Parent -> IAC : POST /auth/invitations/accept
Parent -> IAC : POST /auth/invitations/set-password
IAC --> Parent : account activated

alt Track A - Link by search/OTP
  Parent -> PCC : POST /parents/link-child
  PCC --> Parent : ParentChildLink (ACTIVE)
else Track A - Link by face
  Parent -> PCC : POST /parents/link-child/face
  PCC --> Parent : ParentChildLink (ACTIVE)
end

Parent -> PCC : GET /parents/trip-links/activities/{planId}/tour-package
PCC --> Parent : itinerary preview
@enduml
```

---

## WF2.3 — Đăng ký dữ liệu khuôn mặt

**Actors:** Teacher, Parent, KTBMS System  
**Trạng thái:** ✅ Đã triển khai

### Class Diagram

```plantuml
@startuml
title WF2.3 - Facial Data Enrollment

class FaceVectorController {
  +getStatus(studentId)
  +enrollMultiAngle(studentId, images)
  +updateMultiAngle(studentId, images)
}

class FaceVectorService {
  +enroll()
  +validateEmbedding()
}

class InsightFaceClient {
  +extractEmbedding(image)
}

class StudentImageSearchService {
  +indexStudentFace()
}

FaceVectorController --> FaceVectorService
FaceVectorService --> InsightFaceClient
FaceVectorService --> StudentImageSearchService
@enduml
```

### State Chart

```plantuml
@startuml
title WF2.3 - Face enrollment status

[*] --> NOT_ENROLLED
NOT_ENROLLED --> ENROLLED : multi-angle enroll\n(1-5 angles, threshold ≥0.72)
ENROLLED --> ENROLLED : updateMultiAngle
NOT_ENROLLED --> NOT_ENROLLED : quality rejected\n(re-capture)
@enduml
```

### Sequence Diagram

```plantuml
@startuml
title WF2.3 - Facial Data Enrollment

actor "Teacher/Parent" as User
participant "FaceVectorController" as C
participant "FaceVectorService" as S
participant "InsightFaceClient" as ML
participant "StudentImageSearchService" as ES

User -> C : POST /face/enrollments/multi-angle\n(1-5 images)
C -> S : enroll(studentId, angles)
loop each angle
  S -> ML : extractEmbedding(image)
  ML --> S : vector[512]
  S -> S : validate quality & confidence
end
alt Acceptable
  S -> ES : indexStudentFace()
  C --> User : enrollment success
else Rejected
  C --> User : 400 quality error\n(re-capture required)
end
@enduml
```

---

## WF2.4 — Vòng đời Operation Plan

**Actors:** Operations Staff, KTBMS System  
**Trạng thái:** ✅ Đã triển khai

### Class Diagram

```plantuml
@startuml
title WF2.4 - Operation Plan Lifecycle

class OperationPlanController {
  +claim(id)
  +assign(id, leadOperatorId)
  +submit(id)
  +review(id, decision)
  +lock(id)
  +readyCheck(id)
  +updateCheckpoint(id, checkpointId)
}

class OperationPlanServiceImpl
class OperationPlanStateMachineImpl
class OperationPlanReadyValidator

class OperationPlan {
  +id: UUID
  +bookingId: UUID
  +status: OperationPlanStatus
  +leadOperatorId: UUID
}

class OperationCheckpoint {
  +kind: CheckpointKind
  +latitude: Double
  +longitude: Double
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

OperationPlanController --> OperationPlanServiceImpl
OperationPlanServiceImpl --> OperationPlanStateMachineImpl
OperationPlanServiceImpl --> OperationPlanReadyValidator
OperationPlan ..> OperationPlanStatus
@enduml
```

### State Chart

```plantuml
@startuml
title WF2.4 - OperationPlan status

[*] --> PENDING_PLANNING : ensureForConfirmedBooking
PENDING_PLANNING --> PLANNING : CLAIM
PLANNING --> IN_REVIEW : SUBMIT
IN_REVIEW --> PLANNING : RETURN
IN_REVIEW --> APPROVED : APPROVE
APPROVED --> READY : LOCK\n(all ready gates pass)
READY --> IN_PROGRESS : START (not wired to API)
IN_PROGRESS --> COMPLETED : COMPLETE (not wired to API)
PENDING_PLANNING --> CANCELLED : CANCEL
@enduml
```

### Sequence Diagram

```plantuml
@startuml
title WF2.4 - Operation Plan Lifecycle

actor "Ops Staff" as Ops
participant "OperationPlanController" as C
participant "OperationPlanServiceImpl" as S
participant "OperationPlanStateMachineImpl" as SM

Ops -> C : PATCH /operation-plans/{id}/claim
C -> S : claim()
S -> SM : transition(CLAIM)
note right: PENDING_PLANNING → PLANNING

Ops -> C : PATCH /operation-plans/{id}/assign
Ops -> C : PATCH /checkpoints/{checkpointId}
Ops -> C : PATCH /operation-plans/{id}/submit
S -> SM : transition(SUBMIT)
note right: PLANNING → IN_REVIEW

Ops -> C : PATCH /operation-plans/{id}/review (APPROVE)
S -> SM : transition(APPROVE)
note right: IN_REVIEW → APPROVED

Ops -> C : GET /operation-plans/{id}/ready-check
C --> Ops : gate results

Ops -> C : PATCH /operation-plans/{id}/lock
S -> SM : transition(LOCK)
note right: APPROVED → READY
@enduml
```

---

## WF2.5 — Phân công xe / HDV / GPS

**Actors:** Operations Staff  
**Trạng thái:** ✅ Đã triển khai

### Class Diagram

```plantuml
@startuml
title WF2.5 - Vehicle / Guide / Tracker Assignment

class OperationVehicleController {
  +listVehicles(planId)
  +addVehicle(planId)
  +linkRegistryVehicle(vehicleRowId)
  +assignGuide(vehicleRowId, guideId)
  +assignTracker(vehicleRowId, trackerCode)
  +assignStudentToVehicle(planId, studentId)
}

class OperationVehicleServiceImpl
class OperationVehicle
class OperationVehicleRoster

class TrackingAdminController {
  +assignTracker(request)
  +listAssignments(operationPlanId)
  +replaceTracker(request)
}

class TrackerAssignmentService
class TrackerController {
  +register(device)
  +list()
}

class TrackerAssignment {
  +operationPlanId: UUID
  +vehicleId: UUID
  +deviceCode: String
  +active: boolean
}

OperationVehicleController --> OperationVehicleServiceImpl
TrackingAdminController --> TrackerAssignmentService
TrackerController --> TrackerService
@enduml
```

### State Chart

```plantuml
@startuml
title WF2.5 - Tracker assignment

state "OperationVehicle" as V {
  [*] --> UNASSIGNED
  UNASSIGNED --> GUIDE_ASSIGNED : assignGuide
  GUIDE_ASSIGNED --> FULLY_ASSIGNED : assignTracker + link vehicle
}

state "TrackerAssignment" as T {
  [*] --> ACTIVE : assign
  ACTIVE --> REPLACED : replace (QR flow)
  ACTIVE --> INACTIVE : unassign
}
@enduml
```

### Sequence Diagram

```plantuml
@startuml
title WF2.5 - Vehicle / Guide / Tracker Assignment

actor "Ops Staff" as Ops
participant "OperationVehicleController" as OVC
participant "TrackingAdminController" as TAC
database "operation_vehicles" as OV
database "tracker_assignments" as TA

Ops -> OVC : POST /operation-plans/{id}/vehicles
OVC -> OV : create OperationVehicle row

Ops -> OVC : PATCH /vehicles/{rowId}/link
Ops -> OVC : PATCH /vehicles/{rowId}/guide
Ops -> OVC : PATCH /vehicles/{rowId}/tracker

Ops -> OVC : POST /operation-plans/{id}/students/{studentId}/vehicle
note right: assign roster student to vehicle

Ops -> TAC : POST /tracking/assignments
TAC -> TA : TrackerAssignment (ACTIVE)
TAC --> Ops : assignment response

opt Replace device
  Ops -> TAC : POST /tracking/assignments/replace
  TAC -> TA : old=INACTIVE, new=ACTIVE
end
@enduml
```

---

## WF2.6 — Ready Check & Khóa tour (LOCK → READY)

**Actors:** Operations Staff, KTBMS System  
**Trạng thái:** ⚠️ Partial — gate `G11-roster` tồn tại nhưng chưa có API khóa roster (`roster_locked_at`)

### Class Diagram

```plantuml
@startuml
title WF2.6 - Tour Readiness Gates

class OperationPlanReadyValidator {
  +validate(plan): ReadyCheckResult
}

class ReadyCheckResult {
  +gates: List~GateResult~
  +allPassed: boolean
}

note right of OperationPlanReadyValidator
  Gates:
  G11-roster (roster locked)
  G11-group (students → vehicles)
  G11-vehicle (capacity)
  G11-guide (guide per vehicle)
  G-COORD (checkpoint coordinates)
  G16-insurance (optional)
  G17-meal (allergies)
  G-PREP (prep tasks done)
end note

class OperationPrepTaskController
class OperationPrepTask {
  +status: OperationPrepTaskStatus
  +category: OperationPrepTaskCategory
}

enum OperationPrepTaskStatus {
  TODO
  IN_PROGRESS
  DONE
  NOT_APPLICABLE
}

OperationPlanReadyValidator ..> OperationPrepTask
@enduml
```

### State Chart

```plantuml
@startuml
title WF2.6 - Ready gate evaluation

state "ReadyCheck" as RC {
  [*] --> EVALUATING
  EVALUATING --> PASSED : all gates pass
  EVALUATING --> BLOCKED : any gate fails
  BLOCKED --> EVALUATING : fix issues + re-check
  PASSED --> LOCKED : PATCH /lock
}

state "OperationPlan" as OP {
  APPROVED --> READY : LOCK event
}
@enduml
```

### Sequence Diagram

```plantuml
@startuml
title WF2.6 - Ready Check & Lock

actor "Ops Staff" as Ops
participant "OperationPlanController" as C
participant "OperationPlanReadyValidator" as V
participant "OperationPlanStateMachineImpl" as SM

Ops -> C : GET /operation-plans/{id}/ready-check
C -> V : validate(plan)
V --> C : ReadyCheckResult\n(gates with pass/fail)
C --> Ops : gate details

alt All gates pass
  Ops -> C : PATCH /operation-plans/{id}/lock
  C -> SM : transition(LOCK)
  note right: APPROVED → READY\nTour ready for WF3
else Gate fails (e.g. G11-roster)
  C --> Ops : 409 cannot lock
  note over Ops
    roster_locked_at setter
  chưa có API — cần bổ sung
  end note
end
@enduml
```
