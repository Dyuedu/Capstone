# WF4 – Safety Monitoring & Incident Management

> Packages: `features.tracking`, `features.incident`, `management.incidentreview`, `features.media`, `features.parent`

```plantuml
@startuml
title WF4 - Sub-flow Decomposition
left to right direction
rectangle "SF4.1\nGPS Tracking" as S41 #90EE90
rectangle "SF4.2\nCheckpoint" as S42 #90EE90
rectangle "SF4.3\nIncident" as S43 #90EE90
rectangle "SF4.4\nParent Monitor" as S44 #90EE90
rectangle "SF4.5\nMedia Upload" as S45 #90EE90
rectangle "SF4.6\nConsent Media" as S46 #FFCCCC
S41 --> S44
S42 --> S44
S43 --> S44
S45 --> S46
legend right
  |<#90EE90> Implemented |
  |<#FFCCCC> Incomplete (empty) |
endlegend
@enduml
```

---

<a id="sf41"></a>
# SF4.1 – GPS Real-time Tracking

**Status:** ✅ Implemented

## Class Diagram

```plantuml
@startuml SF41_Class
skinparam classAttributeIconSize 0

class GpsDevice
class TrackerAssignment {
  + deviceCode: String
  + status: active|replaced
  + lastLocation: JSON?
}
class TelemetryController
class TelemetryIngestService
class MqttTelemetryListener
class TrackingSnapshotService
class TrackingSseService
class TrackerAssignmentRepository

TelemetryController --> TelemetryIngestService
MqttTelemetryListener --> TelemetryIngestService
TelemetryIngestService --> TrackerAssignmentRepository
TrackingSnapshotService --> TrackerAssignmentRepository
TrackerAssignment --> GpsDevice
@enduml
```

## State Chart

```plantuml
@startuml SF41_State
UNASSIGNED --> ACTIVE : assign
ACTIVE --> UNASSIGNED : unassign
active --> replaced : replaceTracker
[*] --> Receiving : telemetry ingest
Receiving --> Receiving : update lastLocation
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF41_Seq
actor "GPS Device" as Device
actor "Ops / Parent" as Client
boundary "MQTT / REST Gateway" as Gateway
boundary "VentourKids Web / Mobile" as App
control "TelemetryController" as Controller
control "TrackingRealtimeController" as RealtimeCtrl
control "TelemetryIngestService" as Service
control "TrackerAssignmentRepository" as Repo
control "TrackingSseService" as Sse
database "Database" as DB

Device -> Gateway : 1. sendTelemetry(deviceCode, lat, lng, ts)
activate Gateway
Gateway -> Controller : 2. POST /telemetry(payload)
activate Controller
Controller -> Service : 3. ingest(payload)
activate Service

alt valid device & assignment
  Service -> Repo : 4. updateLastLocation(assignment)
  activate Repo
  Repo -> DB : 5. update(tracker_assignment)
  activate DB
  DB --> Repo : 6. :TrackerAssignment
  deactivate DB
  Repo --> Service : 7. :TrackerAssignment
  deactivate Repo
  Service -> Sse : 8. pushLocationEvent(assignment)
  activate Sse
  Sse --> Service : 9. :published
  deactivate Sse
  Service --> Controller : 10. :IngestResult [success=true]
  deactivate Service
  Controller --> Gateway : 11. :ResponseDTO [accepted]
  deactivate Controller
  deactivate Gateway

  Client -> App : 12. openLiveMap(planId)
  activate App
  App -> RealtimeCtrl : 13. GET /tracking/realtime/subscribe(planId)
  activate RealtimeCtrl
  RealtimeCtrl -> Sse : 14. subscribeSSE(planId)
  activate Sse
  Sse --> RealtimeCtrl : 15. :LocationEvent [lat, lng]
  deactivate Sse
  RealtimeCtrl --> App : 16. :ResponseDTO / SSE stream
  deactivate RealtimeCtrl
  App --> Client : 17. displayRealtimeLocation()
  deactivate App
else invalid secret / device
  Service --> Controller : 4. :ValidationException
  deactivate Service
  Controller --> Gateway : 5. :ResponseDTO [errors=unauthorized]
  deactivate Controller
  deactivate Gateway
end
@enduml
```

---

<a id="sf42"></a>
# SF4.2 – Checkpoint Progress Update

**Status:** ✅ Implemented

## Class Diagram

```plantuml
@startuml SF42_Class
skinparam classAttributeIconSize 0

class VehicleJourney {
  + status: String
}
class OperationCheckpointEvent {
  + eventType: ARRIVAL | DEPARTURE
}
class VehicleJourneyController
class VehicleJourneyService
class VehicleJourneyRepository

VehicleJourneyController --> VehicleJourneyService
VehicleJourneyService --> VehicleJourneyRepository
VehicleJourneyService --> OperationCheckpointEvent
@enduml
```

## State Chart

```plantuml
@startuml SF42_State
READY --> BOARDING
BOARDING --> IN_TRANSIT : departure
IN_TRANSIT --> AT_CHECKPOINT : arrival
AT_CHECKPOINT --> IN_TRANSIT : next departure
IN_TRANSIT --> ARRIVED
ARRIVED --> COMPLETED
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF42_Seq
actor "Tour Guide" as Actor
boundary "VentourKids Mobile" as App
control "VehicleJourneyController" as Controller
control "VehicleJourneyService" as Service
control "VehicleJourneyRepository" as Repo
database "Database" as DB

Actor -> App : 1. confirmDeparture(checkpointId, vehicleId)
activate App
App -> Controller : 2. POST departure(checkpointId, vehicleId)
activate Controller
Controller -> Service : 3. recordDeparture(request)
activate Service

alt departure success
  Service -> Repo : 4. save(event DEPARTURE, journey IN_TRANSIT)
  activate Repo
  Repo -> DB : 5. insert(checkpoint_event) / update(journey)
  activate DB
  DB --> Repo : 6. :saved
  deactivate DB
  Repo --> Service : 7. :saved
  deactivate Repo
  Service --> Controller : 8. :CheckpointResult [status=IN_TRANSIT]
  deactivate Service
  Controller --> App : 9. :ResponseDTO [status=IN_TRANSIT]
  deactivate Controller
  App --> Actor : 10. displayDeparted()
  deactivate App

  Actor -> App : 11. confirmArrival(checkpointId)
  activate App
  App -> Controller : 12. POST arrival(checkpointId)
  activate Controller
  Controller -> Service : 13. recordArrival(request)
  activate Service
  Service -> Repo : 14. save(event ARRIVAL, journey AT_CHECKPOINT)
  activate Repo
  Repo -> DB : 15. insert / update
  activate DB
  DB --> Repo : 16. :saved
  deactivate DB
  Repo --> Service : 17. :saved
  deactivate Repo
  Service --> Controller : 18. :CheckpointResult [status=AT_CHECKPOINT]
  deactivate Service
  Controller --> App : 19. :ResponseDTO [status=AT_CHECKPOINT]
  deactivate Controller
  App --> Actor : 20. displayArrived()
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

<a id="sf43"></a>
# SF4.3 – Incident Create & Manager Review

**Status:** ✅ Implemented

## Class Diagram

```plantuml
@startuml SF43_Class
skinparam classAttributeIconSize 0

class IncidentReport {
  + incidentType: IncidentType
  + severity: IncidentSeverity
  + status: IncidentStatus
  + title: String
}
class IncidentEvidence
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

IncidentReport "1" *-- "*" IncidentEvidence
IncidentReport --> IncidentStatus
IncidentController --> IncidentService
IncidentService --> IncidentReportRepository
IncidentManagementController --> IncidentReviewService
@enduml
```

## State Chart

```plantuml
@startuml SF43_State
[*] --> OPEN : create
OPEN --> ACKNOWLEDGED : ack
OPEN --> ESCALATED : auto-escalate
ACKNOWLEDGED --> ESCALATED : escalate
ACKNOWLEDGED --> RESOLVED : resolve
ESCALATED --> RESOLVED : resolve
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF43_Seq
actor "Tour Guide" as Guide
actor "Tour Manager" as TM
boundary "VentourKids Mobile" as App
boundary "VentourKids Web" as Web
control "IncidentController" as Controller
control "IncidentManagementController" as MgmtCtrl
control "IncidentService" as Service
control "IncidentReviewService" as ReviewSvc
control "IncidentReportRepository" as Repo
database "Database" as DB

Guide -> App : 1. fillIncidentForm(incidentInfo, evidence)
activate App
App -> Controller : 2. POST /incidents(incidentInfo)
activate Controller
Controller -> Service : 3. createIncident(incidentInfo)
activate Service

alt create success
  Service -> Repo : 4. save(IncidentReport OPEN)
  activate Repo
  Repo -> DB : 5. insert(incident_reports)
  activate DB
  DB --> Repo : 6. :IncidentReport
  deactivate DB
  Repo --> Service : 7. :IncidentReport
  deactivate Repo
  Service -> Service : 8. publish(IncidentCreatedEvent)
  Service --> Controller : 9. :IncidentResult [status=OPEN]
  deactivate Service
  Controller --> App : 10. :ResponseDTO [incidentId]
  deactivate Controller
  App --> Guide : 11. displayIncidentCreated()
  deactivate App

  TM -> Web : 12. reviewIncident(incidentId)
  activate Web
  Web -> MgmtCtrl : 13. PATCH /incidents/{id}/acknowledge
  activate MgmtCtrl
  MgmtCtrl -> ReviewSvc : 14. acknowledge(incidentId)
  activate ReviewSvc
  ReviewSvc -> Repo : 15. save(ACKNOWLEDGED)
  activate Repo
  Repo -> DB : 16. update(incident)
  activate DB
  DB --> Repo : 17. :IncidentReport
  deactivate DB
  Repo --> ReviewSvc : 18. :IncidentReport
  deactivate Repo
  ReviewSvc --> MgmtCtrl : 19. :IncidentResult [status=ACKNOWLEDGED]
  deactivate ReviewSvc
  MgmtCtrl --> Web : 20. :ResponseDTO [status=ACKNOWLEDGED]
  deactivate MgmtCtrl

  alt serious incident
    Web -> MgmtCtrl : 21. PATCH /incidents/{id}/escalate
    activate MgmtCtrl
    MgmtCtrl -> ReviewSvc : 22. escalate(incidentId)
    activate ReviewSvc
    ReviewSvc -> Repo : 23. save(ESCALATED)
    activate Repo
    Repo -> DB : 24. update(incident)
    activate DB
    DB --> Repo : 25. :IncidentReport
    deactivate DB
    Repo --> ReviewSvc : 26. :IncidentReport
    deactivate Repo
    ReviewSvc --> MgmtCtrl : 27. :IncidentResult [status=ESCALATED]
    deactivate ReviewSvc
    MgmtCtrl --> Web : 28. :ResponseDTO [status=ESCALATED]
    deactivate MgmtCtrl
  else on-site handling
    Web --> TM : 21. displayOnSiteInstructions()
  end

  Web -> MgmtCtrl : 29. PATCH /incidents/{id}/resolve
  activate MgmtCtrl
  MgmtCtrl -> ReviewSvc : 30. resolve(incidentId, resolutionNote)
  activate ReviewSvc
  ReviewSvc -> Repo : 31. save(RESOLVED)
  activate Repo
  Repo -> DB : 32. update(incident)
  activate DB
  DB --> Repo : 33. :IncidentReport
  deactivate DB
  Repo --> ReviewSvc : 34. :IncidentReport
  deactivate Repo
  ReviewSvc --> MgmtCtrl : 35. :IncidentResult [status=RESOLVED]
  deactivate ReviewSvc
  MgmtCtrl --> Web : 36. :ResponseDTO [status=RESOLVED]
  deactivate MgmtCtrl
  Web --> TM : 37. displayIncidentResolved()
  deactivate Web
else validation failure
  Service --> Controller : 4. :ValidationException
  deactivate Service
  Controller --> App : 5. :ResponseDTO [errors=validationErrors]
  deactivate Controller
  App --> Guide : 6. displayValidationErrors()
  deactivate App
end
@enduml
```

---

<a id="sf44"></a>
# SF4.4 – Parent Tour Monitoring

**Status:** ✅ Implemented (MVP)

## Class Diagram

```plantuml
@startuml SF44_Class
skinparam classAttributeIconSize 0

class ParentChildController
class ParentTripLinkService
class ParentTripLink
class TrackingSnapshotService
class TourMediaService

ParentChildController --> ParentTripLinkService
ParentChildController ..> TrackingSnapshotService
ParentChildController ..> TourMediaService
ParentTripLinkService --> ParentTripLink
@enduml
```

## State Chart

```plantuml
@startuml SF44_State
ACTIVE --> ACTIVE : view location / media
ACTIVE --> EXPIRED : plan completed
ACTIVE --> REVOKED : revoke
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF44_Seq
actor "Parent" as Actor
boundary "VentourKids Mobile" as App
control "ParentChildController" as Controller
control "TrackingOperationController" as TrackCtrl
control "ParentTripLinkService" as LinkSvc
control "TrackingSnapshotService" as TrackSvc
control "ParentTripLinkRepository" as Repo
control "TrackerAssignmentRepository" as TrackRepo
database "Database" as DB

Actor -> App : 1. openCurrentTour()
activate App
App -> Controller : 2. GET /parents/.../tours/current
activate Controller
Controller -> LinkSvc : 3. getCurrentTour(parentId)
activate LinkSvc

alt active trip link exists
  LinkSvc -> Repo : 4. findActiveLink(parentId)
  activate Repo
  Repo -> DB : 5. select(parent_trip_links)
  activate DB
  DB --> Repo : 6. :ParentTripLink [ACTIVE]
  deactivate DB
  Repo --> LinkSvc : 7. :ParentTripLink
  deactivate Repo
  LinkSvc --> Controller : 8. :TourSummary
  deactivate LinkSvc
  Controller --> App : 9. :ResponseDTO [tourSummary]
  deactivate Controller

  App -> TrackCtrl : 10. GET /tracking/snapshot(planId, vehicleId)
  activate TrackCtrl
  TrackCtrl -> TrackSvc : 11. getSnapshot(planId, vehicleId)
  activate TrackSvc
  TrackSvc -> TrackRepo : 12. findLastLocation(assignment)
  activate TrackRepo
  TrackRepo -> DB : 13. select(lastLocation)
  activate DB
  DB --> TrackRepo : 14. :LocationSnapshot
  deactivate DB
  TrackRepo --> TrackSvc : 15. :LocationSnapshot
  deactivate TrackRepo
  TrackSvc --> TrackCtrl : 16. :LocationSnapshot
  deactivate TrackSvc
  TrackCtrl --> App : 17. :ResponseDTO [lat, lng, checkpoint]
  deactivate TrackCtrl
  App --> Actor : 18. displayTourProgressMap()
  deactivate App
else no active link
  LinkSvc --> Controller : 4. :NotFoundException
  deactivate LinkSvc
  Controller --> App : 5. :ResponseDTO [errors=noActiveTour]
  deactivate Controller
  App --> Actor : 6. displayNoActiveTour()
  deactivate App
end
@enduml
```

---

<a id="sf45"></a>
# SF4.5 – Tour Media Upload & Moderation

**Status:** ✅ Implemented

## Class Diagram

```plantuml
@startuml SF45_Class
skinparam classAttributeIconSize 0

class TourMedia {
  + status: MediaStatus
  + faceProcessingStatus: FaceProcessingStatus
}
enum MediaStatus {
  PENDING_REVIEW
  APPROVED
  REJECTED
  HIDDEN
  DELETED
}
class TourMediaController
class TourMediaService
class TourMediaRepository
class MediaAccessPolicyService

TourMedia --> MediaStatus
TourMediaController --> TourMediaService
TourMediaService --> TourMediaRepository
TourMediaService --> MediaAccessPolicyService
@enduml
```

## State Chart

```plantuml
@startuml SF45_State
[*] --> PENDING_REVIEW : upload
PENDING_REVIEW --> APPROVED : approve
PENDING_REVIEW --> REJECTED : reject
APPROVED --> HIDDEN : hide
APPROVED --> DELETED : delete
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF45_Seq
actor "Tour Guide" as Guide
actor "Moderator" as Mod
actor "Parent" as Parent
boundary "VentourKids Mobile" as App
boundary "VentourKids Web" as Web
control "TourMediaController" as Controller
control "TourMediaService" as Service
control "TourMediaRepository" as Repo
database "Database" as DB

Guide -> App : 1. uploadTourPhoto(file, planId)
activate App
App -> Controller : 2. POST /media/upload
activate Controller
Controller -> Service : 3. upload(file, planId, uploader)
activate Service

alt upload success
  Service -> Service : 4. checkAccessPolicy(uploader)
  Service -> Repo : 5. save(TourMedia PENDING_REVIEW)
  activate Repo
  Repo -> DB : 6. insert(tour_media) + store file
  activate DB
  DB --> Repo : 7. :TourMedia
  deactivate DB
  Repo --> Service : 8. :TourMedia
  deactivate Repo
  Service --> Controller : 9. :MediaResult [status=PENDING_REVIEW]
  deactivate Service
  Controller --> App : 10. :ResponseDTO [mediaId]
  deactivate Controller
  App --> Guide : 11. displayUploadSuccess()
  deactivate App

  Mod -> Web : 12. moderateMedia(mediaId, APPROVED)
  activate Web
  Web -> Controller : 13. PATCH /media/{id}/moderate
  activate Controller
  Controller -> Service : 14. moderate(mediaId, APPROVED)
  activate Service
  Service -> Repo : 15. save(APPROVED)
  activate Repo
  Repo -> DB : 16. update(tour_media)
  activate DB
  DB --> Repo : 17. :TourMedia
  deactivate DB
  Repo --> Service : 18. :TourMedia
  deactivate Repo
  Service --> Controller : 19. :MediaResult [status=APPROVED]
  deactivate Service
  Controller --> Web : 20. :ResponseDTO [status=APPROVED]
  deactivate Controller
  Web --> Mod : 21. displayModerationDone()
  deactivate Web

  Parent -> App : 22. viewApprovedMedia(planId)
  activate App
  App -> Controller : 23. GET /media/timeline
  activate Controller
  Controller -> Service : 24. listApproved(planId, parentId)
  activate Service
  Service -> Repo : 25. findApproved(planId)
  activate Repo
  Repo -> DB : 26. select(tour_media APPROVED)
  activate DB
  DB --> Repo : 27. :List<TourMedia>
  deactivate DB
  Repo --> Service : 28. :List<TourMedia>
  deactivate Repo
  Service --> Controller : 29. :MediaListResult
  deactivate Service
  Controller --> App : 30. :ResponseDTO [mediaList]
  deactivate Controller
  App --> Parent : 31. displayAuthorizedMedia()
  deactivate App
else validation failure
  Service --> Controller : 4. :ValidationException
  deactivate Service
  Controller --> App : 5. :ResponseDTO [errors=validationErrors]
  deactivate Controller
  App --> Guide : 6. displayValidationErrors()
  deactivate App
end
@enduml
```

---

<a id="sf46"></a>
# SF4.6 – Consent-gated Media Authorization

**Status:** ❌ Chưa hoàn thành

## Class Diagram

*(bỏ trống)*

## State Chart

*(bỏ trống)*

## Sequence Diagram

*(bỏ trống)*
