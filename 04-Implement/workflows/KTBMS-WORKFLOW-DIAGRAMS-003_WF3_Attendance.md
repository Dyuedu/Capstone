# WF3 — Tour Operation & Student Attendance

| Field | Value |
|-------|-------|
| **Document ID** | `KTBMS-WORKFLOW-DIAGRAMS-003` |
| **Main Workflow** | WF3 — Tour Operation & Student Attendance |
| **Packages** | `features.attendance`, `features.facevector`, `features.tracking`, `features.incident` |

---

## WF3.1 — Giáo viên bàn giao học sinh cho HDV

**Actors:** Teacher, Tour Guide  
**Trạng thái:** ❌ Chưa triển khai — không có entity/API bàn giao trong codebase

### Class Diagram

*(Chưa triển khai)*

### State Chart

*(Chưa triển khai)*

### Sequence Diagram

*(Chưa triển khai)*

---

## WF3.2 — Bắt đầu tour (READY → IN_PROGRESS)

**Actors:** Tour Guide, KTBMS System  
**Trạng thái:** ❌ Chưa triển khai — `OperationPlanTransitionEvent.START` có trong state machine nhưng không có REST endpoint gọi transition

### Class Diagram

*(Chưa triển khai)*

### State Chart

*(Chưa triển khai)*

### Sequence Diagram

*(Chưa triển khai)*

> **Ghi chú codebase:** `VehicleJourneyController` có `POST /tracking/journeys/start` và departure/arrival cho từng xe, nhưng không đồng bộ `OperationPlan.status` sang `IN_PROGRESS` hay `Booking.status` sang `ONGOING`.

---

## WF3.3 — Điểm danh khuôn mặt + xác nhận thủ công

**Actors:** Tour Guide, KTBMS System  
**Trạng thái:** ✅ Đã triển khai

### Class Diagram

```plantuml
@startuml
title WF3.3 - Face Attendance & Manual Override

class AttendanceSessionController {
  +listActiveTours()
  +listStudents(tourId)
  +startSession(request)
  +getResults(sessionId)
  +overrideRecord(sessionId, studentId, status)
  +closeSession(sessionId)
  +syncOffline(request)
}

class AttendanceSessionService {
  +startSession()
  +overrideRecord()
  +closeSession()
}

class FaceVectorController {
  +captureAttendance(capture)
  +captureAttendanceImage(image)
}

class FaceVectorService {
  +updateAttendanceRecordFromCapture()
}

class AttendanceSession {
  +tourId: UUID
  +checkpointId: UUID
  +status: String
}

class AttendanceRecord {
  +rosterStudentId: UUID
  +status: AttendanceRecordStatus
  +method: AttendanceMethod
}

enum AttendanceRecordStatus {
  PENDING
  PRESENT
  ABSENT
  LATE
}

enum AttendanceMethod {
  MANUAL_REQUIRED
  FACE_RECOGNITION
  LOW_CONFIDENCE
  MANUAL_OVERRIDE
}

AttendanceSessionController --> AttendanceSessionService
FaceVectorController --> FaceVectorService
FaceVectorService --> AttendanceSessionService
AttendanceSession "1" *-- "many" AttendanceRecord
@enduml
```

### State Chart

```plantuml
@startuml
title WF3.3 - Attendance record status

[*] --> PENDING : session start\n(MANUAL_REQUIRED)
PENDING --> PRESENT : face match\n(FACE_RECOGNITION)
PENDING --> PRESENT : manual override\n(MANUAL_OVERRIDE)
PENDING --> ABSENT : manual override
PENDING --> LATE : manual override
PRESENT --> [*]
ABSENT --> [*]
LATE --> [*]

note right of PENDING
  closeSession requires
  zero PENDING records
end note
@enduml
```

### Sequence Diagram

```plantuml
@startuml
title WF3.3 - Attendance Session Flow

actor "Tour Guide" as Guide
participant "AttendanceSessionController" as ASC
participant "FaceVectorController" as FVC
participant "AttendanceSessionService" as ASS
participant "FaceVectorService" as FVS
database "attendance_records" as DB

Guide -> ASC : GET /attendance/active-tours
ASC --> Guide : active OperationPlans

Guide -> ASC : POST /attendance/sessions/start\n(tourId, checkpointId)
ASC -> ASS : startSession()
ASS -> DB : create AttendanceRecord per student (PENDING)
ASC --> Guide : sessionId

loop each student
  Guide -> FVC : POST /face/attendance/captures
  FVC -> FVS : match + update record
  FVS -> DB : status=PRESENT, method=FACE_RECOGNITION
  alt Low confidence
    FVS -> DB : method=LOW_CONFIDENCE
    Guide -> ASC : PUT /records/{id}/override
    ASS -> DB : MANUAL_OVERRIDE
  end
end

Guide -> ASC : POST /sessions/{id}/close
ASS -> ASS : verify no PENDING
ASS --> Guide : summary counts
@enduml
```

---

## WF3.4 — So sánh điểm danh & cảnh báo lệch

**Actors:** Tour Guide, KTBMS System, Operations Staff  
**Trạng thái:** ❌ Chưa triển khai — không có service so sánh face-count vs manual headcount; không tự động phát `ATTENDANCE_ALERT`

### Class Diagram

*(Chưa triển khai)*

### State Chart

*(Chưa triển khai)*

### Sequence Diagram

*(Chưa triển khai)*

---

## WF3.5 — Leo thang học sinh mất tích

**Actors:** Tour Guide, Operations Staff, KTBMS System  
**Trạng thái:** ⚠️ Partial — API tạo incident có; thiếu auto-escalation từ attendance, notification listener, live tracker snapshot

### Class Diagram

```plantuml
@startuml
title WF3.5 - Missing Student Escalation (partial)

class IncidentController {
  +reportMissingStudent(request)
  +create(request)
  +listByTour(tourId)
}

class IncidentServiceImpl {
  +reportMissingStudent()
  +create()
}

class IncidentReport {
  +tourId: UUID
  +type: IncidentType
  +severity: IncidentSeverity
  +status: IncidentStatus
  +studentId: UUID
}

enum IncidentType {
  LOST_STUDENT
  ...
}

enum IncidentSeverity {
  CRITICAL
  ...
}

class MissingStudentEscalatedEvent

class IncidentManagementController {
  +acknowledge(id)
  +escalate(id)
  +resolve(id)
}

IncidentController --> IncidentServiceImpl
IncidentServiceImpl ..> MissingStudentEscalatedEvent : publish
note right of MissingStudentEscalatedEvent
  No @EventListener wired
  to NotificationService
end note
IncidentManagementController --> IncidentReviewServiceImpl
@enduml
```

### State Chart

```plantuml
@startuml
title WF3.5 - Incident status (LOST_STUDENT)

[*] --> OPEN : POST /incidents/missing-student
OPEN --> ACKNOWLEDGED : acknowledge (Ops)
ACKNOWLEDGED --> ESCALATED : escalate
OPEN --> RESOLVED : direct resolve (low severity)
ESCALATED --> RESOLVED : resolve
RESOLVED --> CLOSED : post-tour archival\n(not automated)
@enduml
```

### Sequence Diagram

```plantuml
@startuml
title WF3.5 - Missing Student Escalation (as implemented)

actor "Tour Guide" as Guide
actor "Ops Staff" as Ops
participant "IncidentController" as IC
participant "IncidentServiceImpl" as IS
participant "IncidentManagementController" as IMC

Guide -> IC : POST /api/v1/incidents/missing-student\n(tourId, studentId, description)
IC -> IS : reportMissingStudent()
IS --> IC : IncidentReport\n(LOST_STUDENT, CRITICAL, OPEN)
note right of IS
  TODO Phase 4:
  live tracker/checkpoint snapshot
  is placeholder JSON
end note
IC --> Guide : incidentId

Ops -> IMC : PATCH /management/incidents/{id}/acknowledge
Ops -> IMC : PATCH /management/incidents/{id}/escalate
Ops -> IMC : PATCH /management/incidents/{id}/resolve

note over Guide, Ops
  Auto-trigger from attendance mismatch
  and push notification — NOT implemented
end note
@enduml
```
