# WF3 – Tour Operation & Student Attendance

> Packages: `management.operationplan`, `features.attendance`, `features.facevector`, `features.incident`

```plantuml
@startuml
title WF3 - Sub-flow Decomposition
left to right direction
rectangle "SF3.1\nStart Tour" as S31 #90EE90
rectangle "SF3.2\nHandover" as S32 #FFF2CC
rectangle "SF3.3\nFace Attendance" as S33 #90EE90
rectangle "SF3.4\nManual Override" as S34 #90EE90
rectangle "SF3.5\nMissing Student" as S35 #90EE90
S31 --> S32
S32 --> S33
S33 --> S34
S34 --> S35
legend right
  |<#90EE90> Implemented |
  |<#FFF2CC> Designed (not implemented) |
endlegend
@enduml
```

---

<a id="sf31"></a>

# SF3.1 – Start Tour (READY → IN_PROGRESS)

**Status:** ✅ Implemented (`feature/tourprep_management`)
**API:** `PATCH /api/v1/operation-plans/{id}/start`

## Class Diagram

```plantuml
@startuml SF31_Class
skinparam classAttributeIconSize 0

class OperationPlanController {
  + start(planId)
}
class OperationPlanService {
  + startManually(planId)
}
class OperationPlanStateMachine
class OperationPlanRepository
class BookingStateMachine
class OperationPlan {
  + status: OperationPlanStatus
}

enum OperationPlanStatus {
  READY
  IN_PROGRESS
}

OperationPlanController --> OperationPlanService
OperationPlanService --> OperationPlanStateMachine
OperationPlanService --> OperationPlanRepository
OperationPlanStateMachine ..> BookingStateMachine : sync ONGOING
OperationPlan --> OperationPlanStatus
@enduml
```

## State Chart

```plantuml
@startuml SF31_State
READY --> IN_PROGRESS : START
note right of IN_PROGRESS
  Booking → ONGOING
end note
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF31_Seq
actor "Ops Staff / Guide" as Actor
boundary "VentourKids Web / Mobile" as App
control "OperationPlanController" as Controller
control "OperationPlanService" as Service
control "OperationPlanStateMachine" as SM
control "OperationPlanRepository" as Repo
database "Database" as DB

Actor -> App : 1. confirmStartTour(planId)
activate App
App -> Controller : 2. PATCH /operation-plans/{id}/start
activate Controller
Controller -> Service : 3. startManually(planId)
activate Service

alt plan status READY
  Service -> SM : 4. transition(START)
  activate SM
  SM -> SM : 5. READY → IN_PROGRESS
  SM -> SM : 6. syncBooking(ONGOING)
  SM --> Service : 7. :TransitionResult [status=IN_PROGRESS]
  deactivate SM
  Service -> Repo : 8. save(OperationPlan)
  activate Repo
  Repo -> DB : 9. update(operation_plan)
  activate DB
  DB --> Repo : 10. :OperationPlan
  deactivate DB
  Repo --> Service : 11. :OperationPlan
  deactivate Repo
  Service --> Controller : 12. :PlanResult [status=IN_PROGRESS]
  deactivate Service
  Controller --> App : 13. :ResponseDTO [status=IN_PROGRESS]
  deactivate Controller
  App --> Actor : 14. displayTourStarted()
  deactivate App
else invalid status
  Service --> Controller : 4. :ValidationException
  deactivate Service
  Controller --> App : 5. :ResponseDTO [errors=invalidStatus]
  deactivate Controller
  App --> Actor : 6. displayValidationErrors()
  deactivate App
end
@enduml
```

---

<a id="sf32"></a>

# SF3.2 – Student Handover Teacher → Tour Guide

**Status:** 🟡 Designed (not implemented)
**API đề xuất:** `POST /api/v1/operation-plans/{planId}/handover-sessions`, `GET /api/v1/handover-sessions/{id}`, `PUT /api/v1/handover-sessions/{id}/students/{rosterStudentId}`, `POST /api/v1/handover-sessions/{id}/teacher-submit`, `POST /api/v1/handover-sessions/{id}/confirm`

## Mục tiêu

SF3.2 ghi nhận thời điểm nhà trường/teacher bàn giao học sinh cho tour guide trước khi bắt đầu các phiên điểm danh trong tour. Luồng này tạo bằng chứng vận hành: teacher xác nhận danh sách học sinh có mặt tại điểm tập kết, tour guide xác nhận tiếp nhận, hệ thống khóa snapshot bàn giao để SF3.3 dùng làm danh sách attendance ban đầu.

## Quy tắc nghiệp vụ

| Rule   | Mô tả                                                                                                                                                                  |
| ------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| HD-001 | Chỉ áp dụng cho`operation_plans.status = IN_PROGRESS` hoặc vừa được start từ SF3.1.                                                                           |
| HD-002 | Handover phải gắn với`operation_plan_id`; nếu có phân xe/nhóm thì gắn thêm `operation_vehicle_id`.                                                         |
| HD-003 | Teacher chỉ có thể đánh dấu học sinh trong roster active của plan.                                                                                               |
| HD-004 | Tour guide phải confirm sau khi teacher submit; thiếu confirm thì chưa được close handover.                                                                       |
| HD-005 | Nếu có học sinh`MISSING`, `NOT_HANDED_OVER`, hoặc số lượng teacher/guide lệch nhau thì session chuyển `DISPUTED` và có thể mở SF3.5 Missing Student. |
| HD-006 | Handover record sau khi guide confirm chỉ sửa bằng correction có lý do và audit log.                                                                               |
| HD-007 | Khi session`CONFIRMED`, SF3.3 attendance session khởi tạo từ danh sách học sinh `HANDED_OVER`.                                                                  |

## Class Diagram

```plantuml
@startuml SF32_Class
skinparam classAttributeIconSize 0

class HandoverSessionController {
  + createSession(planId, vehicleId)
  + updateStudentStatus(sessionId, rosterStudentId)
  + confirmSession(sessionId)
}

class HandoverSessionService {
  + createSession(planId, vehicleId, teacherId)
  + markStudent(sessionId, rosterStudentId, status, note)
  + submitTeacherCount(sessionId)
  + confirmByGuide(sessionId, guideId)
  + escalateMismatch(sessionId)
}

class OperationPlanRepository
class BookingRosterStudentRepository
class OperationVehicleRepository
class HandoverSessionRepository
class HandoverRecordRepository
class AuditLogRepository
class IncidentService

class HandoverSession {
  + id: UUID
  + operationPlanId: UUID
  + operationVehicleId: UUID
  + status: HandoverSessionStatus
  + teacherSubmittedAt: Instant
  + guideConfirmedAt: Instant
}

class HandoverRecord {
  + id: UUID
  + sessionId: UUID
  + rosterStudentId: UUID
  + status: HandoverStudentStatus
  + note: String
}

enum HandoverSessionStatus {
  DRAFT
  TEACHER_SUBMITTED
  GUIDE_REVIEW
  CONFIRMED
  DISPUTED
  CANCELLED
}

enum HandoverStudentStatus {
  PENDING
  HANDED_OVER
  ABSENT
  NOT_HANDED_OVER
  MISSING
}

HandoverSessionController --> HandoverSessionService
HandoverSessionService --> OperationPlanRepository
HandoverSessionService --> BookingRosterStudentRepository
HandoverSessionService --> OperationVehicleRepository
HandoverSessionService --> HandoverSessionRepository
HandoverSessionService --> HandoverRecordRepository
HandoverSessionService --> AuditLogRepository
HandoverSessionService ..> IncidentService : create missing/mismatch incident
HandoverSession --> HandoverSessionStatus
HandoverRecord --> HandoverStudentStatus
HandoverSession "1" o-- "*" HandoverRecord
@enduml
```

## State Chart

## Sequence Diagram



## Output cho SF3.3

| Output                                | Consumer                                                       |
| ------------------------------------- | -------------------------------------------------------------- |
| `handoverSessionId`                 | Attendance session metadata / audit trail                      |
| `operationPlanId`                   | `AttendanceSessionService.startSession`                      |
| `operationVehicleId`                | Vehicle-scoped attendance roster, nếu plan có phân xe       |
| `HANDED_OVER rosterStudentIds`      | Danh sách seed`attendance_records` trạng thái `PENDING` |
| `DISPUTED/MISSING rosterStudentIds` | SF3.5 incident escalation                                      |

---

<a id="sf33"></a>

# SF3.3 – Face Attendance Session

**Status:** ✅ Implemented
**API:** `POST /attendance/sessions/start`, `POST /face/attendance/captures`, `POST /attendance/sessions/{id}/close`

## Class Diagram

```plantuml
@startuml SF33_Class
skinparam classAttributeIconSize 0

class AttendanceSessionController
class AttendanceSessionService {
  + startSession(...)
  + closeSession(...)
}
class FaceVectorController
class FaceVectorService {
  + captureAttendance(...)
}
class TripFieldGrantService

AttendanceSessionController --> AttendanceSessionService
FaceVectorController --> FaceVectorService
FaceVectorService ..> AttendanceSessionService
AttendanceSessionService ..> TripFieldGrantService
@enduml
```

## State Chart

```plantuml
@startuml SF33_State
[*] --> OPEN : startSession
OPEN --> CLOSED : closeSession\n[no PENDING]
PENDING --> PRESENT : FACE match
PENDING --> PRESENT : override
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF33_Seq
actor "Tour Guide" as Actor
boundary "VentourKids Mobile" as App
control "AttendanceSessionController" as AttCtrl
control "FaceVectorController" as FaceCtrl
control "AttendanceSessionService" as AttSvc
control "FaceVectorService" as FaceSvc
control "AttendanceDataAccess" as AttRepo
database "Database" as DB

Actor -> App : 1. startAttendance(checkpointId, vehicleId)
activate App
App -> AttCtrl : 2. POST /attendance/sessions/start
activate AttCtrl
AttCtrl -> AttSvc : 3. startSession(request)
activate AttSvc

alt start success
  AttSvc -> AttRepo : 4. save(session OPEN, records PENDING)
  activate AttRepo
  AttRepo -> DB : 5. insert(session, records)
  activate DB
  DB --> AttRepo : 6. :AttendanceSession
  deactivate DB
  AttRepo --> AttSvc : 7. :AttendanceSession
  deactivate AttRepo
  AttSvc --> AttCtrl : 8. :SessionResult [sessionId, status=OPEN]
  deactivate AttSvc
  AttCtrl --> App : 9. :ResponseDTO [sessionId]
  deactivate AttCtrl
  App --> Actor : 10. displayAttendanceRoster()
  deactivate App

  loop each student face scan
    Actor -> App : 11. captureFace(studentImage)
    activate App
    App -> FaceCtrl : 12. POST /face/attendance/captures
    activate FaceCtrl
    FaceCtrl -> FaceSvc : 13. captureAttendance(sessionId, image)
    activate FaceSvc
    alt face matched
      FaceSvc -> AttRepo : 14. update(record PRESENT)
      activate AttRepo
      AttRepo -> DB : 15. update(attendance_record)
      activate DB
      DB --> AttRepo : 16. :updated
      deactivate DB
      AttRepo --> FaceSvc : 17. :updated
      deactivate AttRepo
      FaceSvc --> FaceCtrl : 18. :CaptureResult [status=PRESENT]
      deactivate FaceSvc
      FaceCtrl --> App : 19. :ResponseDTO [matched=true]
      deactivate FaceCtrl
      App --> Actor : 20. displayStudentPresent()
      deactivate App
    else low confidence
      FaceSvc --> FaceCtrl : 14. :CaptureResult [MANUAL_REQUIRED]
      deactivate FaceSvc
      FaceCtrl --> App : 15. :ResponseDTO [manualRequired=true]
      deactivate FaceCtrl
      App --> Actor : 16. displayManualRequired()
      deactivate App
    end
  end

  Actor -> App : 21. closeAttendance(sessionId)
  activate App
  App -> AttCtrl : 22. POST /attendance/sessions/{id}/close
  activate AttCtrl
  AttCtrl -> AttSvc : 23. closeSession(sessionId)
  activate AttSvc
  AttSvc -> AttSvc : 24. assertNoPendingRecords()
  AttSvc -> AttRepo : 25. save(session CLOSED)
  activate AttRepo
  AttRepo -> DB : 26. update(session)
  activate DB
  DB --> AttRepo : 27. :AttendanceSession
  deactivate DB
  AttRepo --> AttSvc : 28. :AttendanceSession
  deactivate AttRepo
  AttSvc --> AttCtrl : 29. :CloseResult [summary]
  deactivate AttSvc
  AttCtrl --> App : 30. :ResponseDTO [status=CLOSED]
  deactivate AttCtrl
  App --> Actor : 31. displayAttendanceSummary()
  deactivate App
else validation failure
  AttSvc --> AttCtrl : 4. :ValidationException
  deactivate AttSvc
  AttCtrl --> App : 5. :ResponseDTO [errors=validationErrors]
  deactivate AttCtrl
  App --> Actor : 6. displayValidationErrors()
  deactivate App
end
@enduml
```

---

<a id="sf34"></a>

# SF3.4 – Manual Override / Headcount

**Status:** ✅ Implemented
**API:** `PUT /api/v1/attendance/sessions/{sessionId}/records/{id}/override`

## Class Diagram

```plantuml
@startuml SF34_Class
skinparam classAttributeIconSize 0

class AttendanceSessionController
class AttendanceSessionService {
  + overrideRecord(sessionId, recordId, status, note)
}

AttendanceSessionController --> AttendanceSessionService
@enduml
```

## State Chart

```plantuml
@startuml SF34_State
PENDING --> PRESENT : override
PENDING --> ABSENT : override
PRESENT --> ABSENT : correction
ABSENT --> PRESENT : correction
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF34_Seq
actor "Tour Guide" as Actor
boundary "VentourKids Mobile" as App
control "AttendanceSessionController" as Controller
control "AttendanceSessionService" as Service
control "AttendanceDataAccess" as Repo
database "Database" as DB

Actor -> App : 1. overrideAttendance(recordId, status, note)
activate App
App -> Controller : 2. PUT /sessions/{id}/records/{rid}/override
activate Controller
Controller -> Service : 3. overrideRecord(sessionId, recordId, status, note)
activate Service

alt override success
  Service -> Repo : 4. updateRecord(recordId, status, note)
  activate Repo
  Repo -> DB : 5. update(attendance_record)
  activate DB
  DB --> Repo : 6. :AttendanceRecord
  deactivate DB
  Repo --> Service : 7. :AttendanceRecord
  deactivate Repo
  Service --> Controller : 8. :OverrideResult [finalStatus]
  deactivate Service
  Controller --> App : 9. :ResponseDTO [finalStatus]
  deactivate Controller
  App --> Actor : 10. displayRecordUpdated()
  deactivate App
else validation failure
  Service --> Controller : 4. :ValidationException
  deactivate Service
  Controller --> App : 5. :ResponseDTO [errors=validationErrors]
  deactivate Controller
  App --> Actor : 6. displayValidationErrors()
  deactivate App
end
@enduml
```

---

<a id="sf35"></a>

# SF3.5 – Missing Student Escalation

**Status:** ✅ Implemented
**API:** `POST /api/v1/incidents/missing-student`

## Class Diagram

```plantuml
@startuml SF35_Class
skinparam classAttributeIconSize 0

class IncidentReport {
  + incidentType: IncidentType
  + severity: IncidentSeverity
  + status: IncidentStatus
  + affectedStudentIds: String
}

enum IncidentType {
  LOST_STUDENT
}
enum IncidentSeverity {
  CRITICAL
}
enum IncidentStatus {
  OPEN
  ACKNOWLEDGED
  ESCALATED
  RESOLVED
  CLOSED
}

class IncidentController
class IncidentService
class IncidentReportRepository
class IncidentManagementController
class IncidentReviewService

IncidentReport --> IncidentType
IncidentReport --> IncidentSeverity
IncidentReport --> IncidentStatus
IncidentController --> IncidentService
IncidentService --> IncidentReportRepository
IncidentManagementController --> IncidentReviewService
@enduml
```

## State Chart

```plantuml
@startuml SF35_State
[*] --> OPEN : missing-student
OPEN --> ACKNOWLEDGED : TM ack
OPEN --> ESCALATED : auto-escalate
ACKNOWLEDGED --> RESOLVED : resolve
ESCALATED --> RESOLVED : resolve
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF35_Seq
actor "Tour Guide" as Actor
actor "Tour Manager" as TM
boundary "VentourKids Mobile" as App
boundary "VentourKids Web" as Web
control "IncidentController" as Controller
control "IncidentManagementController" as MgmtCtrl
control "IncidentService" as Service
control "IncidentReviewService" as ReviewSvc
control "IncidentReportRepository" as Repo
database "Database" as DB

Actor -> App : 1. reportMissingStudent(studentId, lastSeen)
activate App
App -> Controller : 2. POST /incidents/missing-student
activate Controller
Controller -> Service : 3. handleMissingStudent(request)
activate Service

alt report success
  Service -> Service : 4. buildIncident(LOST_STUDENT, CRITICAL, OPEN)
  Service -> Repo : 5. save(IncidentReport)
  activate Repo
  Repo -> DB : 6. insert(incident_reports)
  activate DB
  DB --> Repo : 7. :IncidentReport
  deactivate DB
  Repo --> Service : 8. :IncidentReport
  deactivate Repo
  Service -> Service : 9. publish(MissingStudentEscalatedEvent)
  Service --> Controller : 10. :IncidentResult [status=OPEN, severity=CRITICAL]
  deactivate Service
  Controller --> App : 11. :ResponseDTO [incidentId]
  deactivate Controller
  App --> Actor : 12. displayCriticalAlertCreated()
  deactivate App

  TM -> Web : 13. acknowledgeIncident(incidentId)
  activate Web
  Web -> MgmtCtrl : 14. PATCH /incidents/{id}/acknowledge
  activate MgmtCtrl
  MgmtCtrl -> ReviewSvc : 15. acknowledge(incidentId)
  activate ReviewSvc
  ReviewSvc -> Repo : 16. save(ACKNOWLEDGED)
  activate Repo
  Repo -> DB : 17. update(incident)
  activate DB
  DB --> Repo : 18. :IncidentReport
  deactivate DB
  Repo --> ReviewSvc : 19. :IncidentReport
  deactivate Repo
  ReviewSvc --> MgmtCtrl : 20. :IncidentResult [status=ACKNOWLEDGED]
  deactivate ReviewSvc
  MgmtCtrl --> Web : 21. :ResponseDTO [status=ACKNOWLEDGED]
  deactivate MgmtCtrl
  Web --> TM : 22. displayIncidentAcknowledged()
  deactivate Web
else validation failure
  Service --> Controller : 4. :ValidationException
  deactivate Service
  Controller --> App : 5. :ResponseDTO [errors=validationErrors]
  deactivate Controller
  App --> Actor : 6. displayValidationErrors()
  deactivate App
end
@enduml
```

```plantuml
@startuml SF32_Seq
actor "Teacher" as Teacher
actor "Tour Guide" as Guide
actor "Tour Manager" as TM
boundary "VentourKids Mobile" as App
control "HandoverSessionController" as Controller
control "HandoverSessionService" as Service
control "RosterDataAccess" as RosterRepo
control "HandoverDataAccess" as HandoverRepo
control "IncidentService" as IncidentSvc
database "Database" as DB

Teacher -> App : 1. openHandover(planId, vehicleId)
activate App
App -> Controller : 2. POST /operation-plans/{planId}/handover-sessions
activate Controller
Controller -> Service : 3. createSession(planId, vehicleId, teacherId)
activate Service
Service -> RosterRepo : 4. loadActiveRoster(planId, vehicleId)
activate RosterRepo
RosterRepo -> DB : 5. select booking_roster_students
activate DB
DB --> RosterRepo : 6. :RosterStudent[]
deactivate DB
RosterRepo --> Service : 7. :RosterStudent[]
deactivate RosterRepo
Service -> HandoverRepo : 8. save(session DRAFT, records PENDING)
activate HandoverRepo
HandoverRepo -> DB : 9. insert handover_session + handover_records
activate DB
DB --> HandoverRepo : 10. :HandoverSession
deactivate DB
HandoverRepo --> Service : 11. :HandoverSession
deactivate HandoverRepo
Service --> Controller : 12. :HandoverSessionDTO
deactivate Service
Controller --> App : 13. :ResponseDTO [sessionId, roster]
deactivate Controller
App --> Teacher : 14. displayHandoverRoster()
deactivate App

loop each student
  Teacher -> App : 15. markStudent(rosterStudentId, status, note)
  activate App
  App -> Controller : 16. PUT /handover-sessions/{id}/students/{rosterStudentId}
  activate Controller
  Controller -> Service : 17. markStudent(sessionId, rosterStudentId, status, note)
  activate Service
  Service -> HandoverRepo : 18. update handover_record
  activate HandoverRepo
  HandoverRepo -> DB : 19. update status/note/audit
  activate DB
  DB --> HandoverRepo : 20. :HandoverRecord
  deactivate DB
  HandoverRepo --> Service : 21. :HandoverRecord
  deactivate HandoverRepo
  Service --> Controller : 22. :RecordDTO
  deactivate Service
  Controller --> App : 23. :ResponseDTO [recordStatus]
  deactivate Controller
  App --> Teacher : 24. updateRosterCounter()
  deactivate App
end

Teacher -> App : 25. submitTeacherCount()
activate App
App -> Controller : 26. POST /handover-sessions/{id}/teacher-submit
activate Controller
Controller -> Service : 27. submitTeacherCount(sessionId)
activate Service
Service -> HandoverRepo : 28. save(status=TEACHER_SUBMITTED)
activate HandoverRepo
HandoverRepo -> DB : 29. update handover_session
activate DB
DB --> HandoverRepo : 30. :HandoverSession
deactivate DB
HandoverRepo --> Service : 31. :HandoverSession
deactivate HandoverRepo
Service --> Controller : 32. :HandoverSummary
deactivate Service
Controller --> App : 33. :ResponseDTO [teacherCount]
deactivate Controller
App --> Teacher : 34. displaySubmitted()
deactivate App

Guide -> App : 35. reviewHandover(sessionId)
activate App
App -> Controller : 36. GET /handover-sessions/{id}
activate Controller
Controller -> Service : 37. loadSessionForGuide(sessionId)
activate Service
Service --> Controller : 38. :HandoverSessionDTO
deactivate Service
Controller --> App : 39. :ResponseDTO [records, teacherCount]
deactivate Controller
App --> Guide : 40. displayGuideReview()
deactivate App

Guide -> App : 41. confirmHandover()
activate App
App -> Controller : 42. POST /handover-sessions/{id}/confirm
activate Controller
Controller -> Service : 43. confirmByGuide(sessionId, guideId)
activate Service

alt all handed-over records resolved
  Service -> HandoverRepo : 44. save(status=CONFIRMED)
  activate HandoverRepo
  HandoverRepo -> DB : 45. update session, write audit
  activate DB
  DB --> HandoverRepo : 46. :HandoverSession
  deactivate DB
  HandoverRepo --> Service : 47. :HandoverSession
  deactivate HandoverRepo
  Service --> Controller : 48. :HandoverSummary [CONFIRMED]
  deactivate Service
  Controller --> App : 49. :ResponseDTO [status=CONFIRMED]
  deactivate Controller
  App --> Guide : 50. displayReadyForAttendance()
  deactivate App
else missing or mismatch
  Service -> HandoverRepo : 44. save(status=DISPUTED)
  activate HandoverRepo
  HandoverRepo -> DB : 45. update session, write audit
  activate DB
  DB --> HandoverRepo : 46. :HandoverSession
  deactivate DB
  HandoverRepo --> Service : 47. :HandoverSession
  deactivate HandoverRepo
  Service -> IncidentSvc : 48. createMissingStudentOrMismatchIncident()
  activate IncidentSvc
  IncidentSvc --> Service : 49. :IncidentRef
  deactivate IncidentSvc
  Service --> Controller : 50. :HandoverSummary [DISPUTED, incidentId]
  deactivate Service
  Controller --> App : 51. :ResponseDTO [requiresResolution]
  deactivate Controller
  App --> Guide : 52. displayMismatchAlert()
  deactivate App
  App --> TM : 53. notifyTourManager()
end
@enduml
```

```plantuml
@startuml SF32_State
[*] --> DRAFT : create handover session
DRAFT --> TEACHER_SUBMITTED : teacher submit roster count
TEACHER_SUBMITTED --> GUIDE_REVIEW : guide opens session
GUIDE_REVIEW --> CONFIRMED : guide confirms\n[all records resolved]
GUIDE_REVIEW --> DISPUTED : mismatch / missing student
DRAFT --> CANCELLED : cancel before submit
TEACHER_SUBMITTED --> CANCELLED : cancel with reason
DISPUTED --> GUIDE_REVIEW : issue resolved
DISPUTED --> CONFIRMED : manager override\n[reason required]
CONFIRMED --> [*]
CANCELLED --> [*]

state "Student Record" as StudentRecord {
  [*] --> PENDING
  PENDING --> HANDED_OVER : teacher marks present
  PENDING --> ABSENT : teacher marks absent
  HANDED_OVER --> NOT_HANDED_OVER : guide rejects
  HANDED_OVER --> MISSING : guide cannot locate
  NOT_HANDED_OVER --> HANDED_OVER : correction
  MISSING --> HANDED_OVER : found before confirm
}
@enduml
```
