# WF4 — Safety Monitoring & Incident Management

| Field | Value |
|-------|-------|
| **Document ID** | `KTBMS-WORKFLOW-DIAGRAMS-004` |
| **Main Workflow** | WF4 — Safety Monitoring & Incident Management |
| **Packages** | `features.tracking`, `features.incident`, `features.media`, `features.notification` |

---

## WF4.1 — GPS realtime & theo dõi vị trí

**Actors:** Tour Guide, Parent, Operations Staff, KTBMS System  
**Trạng thái:** ✅ Đã triển khai

### Class Diagram

```plantuml
@startuml
title WF4.1 - GPS Real-time Tracking

class TelemetryController {
  +ingest(event)
  +ingestBatch(events)
}

class TelemetryIngestService {
  +process(event)
}

class TrackingRealtimeController {
  +createTicket()
  +stream(ticket)
}

class TrackingSseService {
  +broadcast(location)
}

class TrackingSnapshotService {
  +getSnapshot(operationPlanId)
}

class TrackingOperationController {
  +getSnapshot(operationPlanId)
}

class VehicleJourneyController {
  +startJourney()
  +departure()
  +arrival()
}

class TrackerAssignment {
  +operationPlanId: UUID
  +deviceCode: String
  +active: boolean
}

class TelemetryEvent {
  +latitude: Double
  +longitude: Double
  +timestamp: Instant
}

class GpsDevice

TelemetryController --> TelemetryIngestService
TrackingRealtimeController --> TrackingSseService
TrackingOperationController --> TrackingSnapshotService
TelemetryIngestService --> TrackerAssignment
@enduml
```

### State Chart

```plantuml
@startuml
title WF4.1 - Vehicle journey status

[*] --> READY
READY --> BOARDING
BOARDING --> IN_TRANSIT : departure
IN_TRANSIT --> AT_CHECKPOINT : arrival at checkpoint
AT_CHECKPOINT --> IN_TRANSIT : departure
IN_TRANSIT --> ARRIVED
ARRIVED --> COMPLETED
@enduml
```

### Sequence Diagram

```plantuml
@startuml
title WF4.1 - GPS Real-time Tracking

participant "GPS Device" as Device
participant "TelemetryController" as TC
participant "TelemetryIngestService" as TI
participant "TrackingSseService" as SSE
actor "Parent" as Parent
actor "Ops Staff" as Ops

Device -> TC : POST /tracking/telemetry\n(signed payload)
TC -> TI : process(event)
TI -> TI : update location snapshot

Parent -> SSE : GET /tracking/stream\n(SSE ticket)
SSE --> Parent : real-time location events

Ops -> Ops : GET /tracking/operations/{id}/snapshot
note right: locations, ETAs, checkpoints, alerts

participant "VehicleJourneyController" as VJC
actor "Tour Guide" as Guide
Guide -> VJC : POST /journeys/departure
Guide -> VJC : POST /journeys/arrival
@enduml
```

---

## WF4.2 — Cập nhật tiến độ checkpoint trong tour

**Actors:** Tour Guide, KTBMS System  
**Trạng thái:** ❌ Chưa triển khai — chỉ có chỉnh sửa tọa độ checkpoint lúc planning; không có runtime progress status hay `OperationCheckpointEvent` writer

### Class Diagram

*(Chưa triển khai)*

### State Chart

*(Chưa triển khai)*

### Sequence Diagram

*(Chưa triển khai)*

---

## WF4.3 — Tạo & quản lý sự cố (Incident)

**Actors:** Tour Guide, Operations Staff, Parent  
**Trạng thái:** ✅ Đã triển khai

### Class Diagram

```plantuml
@startuml
title WF4.3 - Incident Create & Management

class IncidentController {
  +create(request)
  +addEvidence(id, file)
  +get(id)
  +listByTour(tourId)
  +listMy()
  +listByStudent(studentId)
}

class IncidentManagementController {
  +list(filters)
  +acknowledge(id)
  +escalate(id)
  +resolve(id)
  +statistics()
}

class IncidentServiceImpl {
  +create()
  +addEvidence()
}

class IncidentReviewServiceImpl {
  +acknowledge()
  +escalate()
  +resolve()
  +autoEscalateScheduled()
}

class IncidentReport {
  +tourId: UUID
  +type: IncidentType
  +severity: IncidentSeverity
  +status: IncidentStatus
  +reporterRole: ReporterRole
  +healthStatus: String
}

class IncidentEvidence {
  +type: EvidenceType
  +url: String
}

enum IncidentStatus {
  OPEN
  ACKNOWLEDGED
  ESCALATED
  RESOLVED
  CLOSED
}

IncidentController --> IncidentServiceImpl
IncidentManagementController --> IncidentReviewServiceImpl
IncidentReport "1" *-- "many" IncidentEvidence
@enduml
```

### State Chart

```plantuml
@startuml
title WF4.3 - Incident lifecycle

[*] --> OPEN : create / report
OPEN --> ACKNOWLEDGED : acknowledge
ACKNOWLEDGED --> ESCALATED : escalate\n(or auto-timer 30min)
OPEN --> RESOLVED : direct resolve\n(low severity)
ESCALATED --> RESOLVED : resolve with note
RESOLVED --> CLOSED : post-tour archival
@enduml
```

### Sequence Diagram

```plantuml
@startuml
title WF4.3 - Incident Create & Management

actor "Tour Guide" as Guide
actor "Ops Staff" as Ops
actor "Parent" as Parent
participant "IncidentController" as IC
participant "IncidentManagementController" as IMC
participant "IncidentServiceImpl" as IS
participant "IncidentReviewServiceImpl" as IRS

Guide -> IC : POST /api/v1/incidents\n(type, severity, description)
IC -> IS : create()
IS --> IC : IncidentReport (OPEN)
IC --> Guide : incidentId

Guide -> IC : POST /incidents/{id}/evidence\n(images)
IC -> IS : addEvidence()

Ops -> IMC : GET /management/incidents
Ops -> IMC : PATCH /{id}/acknowledge
IMC -> IRS : acknowledge()

alt Serious incident
  Ops -> IMC : PATCH /{id}/escalate
  note right: notify school & parent\n(not auto-wired)
else Minor
  Ops -> IMC : PATCH /{id}/resolve
end

Parent -> IC : GET /incidents/by-student/{studentId}
IC --> Parent : incident list
@enduml
```

---

## WF4.4 — Thông báo sự cố tự động

**Actors:** KTBMS System, Operations Staff, Parent  
**Trạng thái:** ❌ Chưa triển khai — `IncidentCreatedEvent`, `MissingStudentEscalatedEvent` được publish nhưng không có listener gọi `NotificationService`

### Class Diagram

*(Chưa triển khai)*

### State Chart

*(Chưa triển khai)*

### Sequence Diagram

*(Chưa triển khai)*

> **Ghi chú codebase:** `NotificationType.INCIDENT_ALERT`, `MISSING_STUDENT` đã định nghĩa; `NotificationController` + SSE stream hoạt động cho inbox thủ công.

---

## WF4.5 — Upload media & kiểm soát truy cập

**Actors:** Tour Guide, Parent, Operations Staff, KTBMS System  
**Trạng thái:** ⚠️ Partial — upload + moderation + face-match có; chưa enforce `BookingRosterStudent.consents` (BR-26 media authorization)

### Class Diagram

```plantuml
@startuml
title WF4.5 - Tour Media Upload & Access (partial)

class TourMediaController {
  +upload(file)
  +listByTour(tourId, filter)
  +moderate(id, decision)
  +retryFaceProcessing(id)
  +hide(id)
  +deleteByPolicy(id)
}

class TourMediaService {
  +upload()
  +moderate()
  +processFaces()
}

class MediaAccessPolicyService {
  +canUpload(actor)
  +canView(actor)
  +canModerate(actor)
}

class MediaFaceProcessingConsumer
class InsightFaceClient

class TourMedia {
  +tourId: UUID
  +status: MediaStatus
  +faceProcessingStatus: FaceProcessingStatus
}

class MediaFaceMatch {
  +rosterStudentId: UUID
  +confidence: Double
}

enum MediaStatus {
  PENDING_REVIEW
  APPROVED
  REJECTED
  HIDDEN
  DELETED
}

class ParentChildController {
  +getApprovedMedia(studentId)
}

class LivestreamController
class LivestreamAccessService

TourMediaController --> TourMediaService
TourMediaService --> MediaAccessPolicyService
TourMediaService --> MediaFaceProcessingConsumer
ParentChildController --> ParentChildService
@enduml
```

### State Chart

```plantuml
@startuml
title WF4.5 - Tour media status

[*] --> PENDING_REVIEW : upload
PENDING_REVIEW --> APPROVED : moderate approve\n+ face processing done
PENDING_REVIEW --> REJECTED : moderate reject
APPROVED --> HIDDEN : hide
APPROVED --> DELETED : delete-by-policy

note right of APPROVED
  Parent visibility via
  MediaFaceMatch + approved status
  (NOT roster consent check)
end note
@enduml
```

### Sequence Diagram

```plantuml
@startuml
title WF4.5 - Media Upload & Parent View

actor "Accompanying Parent" as Uploader
actor "Ops Staff" as Ops
actor "Parent" as Parent
participant "TourMediaController" as TMC
participant "TourMediaService" as TMS
participant "MediaFaceProcessingConsumer" as FPC
participant "ParentChildController" as PCC

Uploader -> TMC : POST /api/v1/media/uploads
TMC -> TMS : upload(tourId, file)
TMS --> TMC : TourMedia (PENDING_REVIEW)

TMC -> FPC : async face processing
FPC -> FPC : InsightFace → MediaFaceMatch

Ops -> TMC : POST /media/{id}/moderation (APPROVED)
TMC -> TMS : moderate()

Parent -> PCC : GET /parents/children/{studentId}/media
PCC --> Parent : approved media\nmatched to child via face

note over Parent
  WF4 design: check student
  media authorization consent
  — NOT enforced in code
end note
@enduml
```
