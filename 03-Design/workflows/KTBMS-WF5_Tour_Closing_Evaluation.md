# WF5 – Tour Closing & Post-tour Evaluation

> Một số luồng đã có implementation trong `features.tourclosing`; các luồng chưa thiết kế chi tiết vẫn để trống.

```plantuml
@startuml
title WF5 - Sub-flow Decomposition
left to right direction
rectangle "SF5.1\nFinal Attendance" as S51 #FFCCCC
rectangle "SF5.2\nHandover Confirm" as S52 #90EE90
rectangle "SF5.3\nEnd Tour &\nGPS Return" as S53 #FFCCCC
rectangle "SF5.4\nTour Report" as S54 #FFCCCC
rectangle "SF5.5\nFeedback" as S55 #FFCCCC
S51 --> S52 --> S53 --> S54 --> S55
legend right
  |<#90EE90> Implemented |
  |<#FFCCCC> Incomplete (empty) |
endlegend
@enduml
```

---

<a id="sf51"></a>
# SF5.1 – Final Attendance Check

**Status:** ❌ Chưa hoàn thành

## Class Diagram

*(bỏ trống)*

## State Chart

*(bỏ trống)*

## Sequence Diagram

*(bỏ trống)*

---

<a id="sf52"></a>
# SF5.2 – Student Handover Confirmation

**Status:** ✅ Implemented (`features.tourclosing`)
**API:** `GET /api/v1/operation-plans/{operationPlanId}/closing`, `POST /api/v1/operation-plans/{operationPlanId}/closing/handover`

## Class Diagram

```plantuml
@startuml SF52_Class
skinparam classAttributeIconSize 0

class TourClosingController {
  + getChecklist(operationPlanId)
  + confirmHandover(operationPlanId, request)
}

class TourClosingService {
  + getOrCreate(operationPlanId)
  + confirmHandover(operationPlanId, actorId, request)
  + syncHandoverAfterDropoff(operationPlanId, vehicleId, actorId, checkpointId)
  - ensureHandoverVehiclesSeeded(operationPlanId, handover)
  - refreshReadyStatus(checklist)
}

class ConfirmHandoverRequest {
  + operationVehicleId: UUID
}

class TourClosingChecklistRepository
class OperationVehicleRepository
class CheckpointProgressService

class TourClosingChecklist {
  + id: UUID
  + operationPlanId: UUID
  + status: TourClosingStatus
  + gates: ClosingGates
  + updatedAt: Instant
}

class ClosingGates {
  + handover: HandoverGate
  + hardGatesOk(): boolean
}

class HandoverGate {
  + ok: boolean
  + byVehicle: List<HandoverVehicleEntry>
  + recomputeOk()
}

class HandoverVehicleEntry {
  + operationVehicleId: UUID
  + label: String
  + plateNumber: String
  + confirmed: boolean
  + confirmedSource: String
  + confirmedAt: Instant
  + confirmedBy: UUID
  + isAcceptedConfirmation(): boolean
}

class OperationVehicle

enum TourClosingStatus {
  IN_PROGRESS
  READY_TO_COMPLETE
  COMPLETED
  REJECTED
}

enum HandoverConfirmSource {
  MANUAL
  DROPOFF
}

note right of HandoverConfirmSource
  Stored as confirmedSource String
  in gates JSONB.
end note

TourClosingController --> TourClosingService
TourClosingController ..> ConfirmHandoverRequest
TourClosingService --> TourClosingChecklistRepository
TourClosingService --> OperationVehicleRepository
CheckpointProgressService ..> TourClosingService : auto sync after DROPOFF
TourClosingChecklist --> TourClosingStatus
TourClosingChecklist *-- ClosingGates
ClosingGates *-- HandoverGate
HandoverGate o-- HandoverVehicleEntry
HandoverVehicleEntry --> OperationVehicle
HandoverVehicleEntry --> HandoverConfirmSource
@enduml
```

## State Chart

```plantuml
@startuml SF52_State
[*] --> HANDOVER_PENDING : checklist created
HANDOVER_PENDING --> VEHICLE_CONFIRMED : manual confirm\nsource=MANUAL
HANDOVER_PENDING --> VEHICLE_CONFIRMED : dropoff checkpoint done\nsource=DROPOFF
VEHICLE_CONFIRMED --> HANDOVER_PENDING : still has unconfirmed vehicle
VEHICLE_CONFIRMED --> HANDOVER_OK : all vehicles accepted
HANDOVER_OK --> READY_TO_COMPLETE : all hard gates ok
READY_TO_COMPLETE --> COMPLETED : complete tour
HANDOVER_PENDING --> LOCKED : checklist completed/rejected
HANDOVER_OK --> LOCKED : checklist completed/rejected
READY_TO_COMPLETE --> LOCKED : checklist completed/rejected
COMPLETED --> [*]
LOCKED --> [*]
@enduml
```

## Sequence Diagram

```plantuml
@startuml SF52_Seq
actor "Teacher / Tour Guide" as Actor
boundary "VentourKids Web / Mobile" as App
control "TourClosingController" as Controller
control "TourClosingService" as Service
control "TourClosing / Vehicle Repositories" as Repo
database "Database" as DB

Actor -> App : 1. confirmVehicleHandover(vehicleId)
activate App
App -> Controller : 2. POST /operation-plans/{planId}/closing/handover
activate Controller
Controller -> Service : 3. confirmHandover(planId, actorId, request)
activate Service
Service -> Repo : 4. loadOrCreate(planId)
activate Repo
Repo -> DB : 5. select/insert tour_closing_checklists
activate DB
DB --> Repo : 6. :TourClosingChecklist
deactivate DB
Repo --> Service : 7. :TourClosingChecklist
deactivate Repo
Service -> Repo : 8. load operation vehicles
activate Repo
Repo -> DB : 9. select operation_vehicles
activate DB
DB --> Repo : 10. :OperationVehicle[]
deactivate DB
Repo --> Service : 11. :OperationVehicle[]
deactivate Repo

alt valid vehicle and checklist mutable
  Service -> Repo : 12. save gates.handover vehicle confirmed
  activate Repo
  Repo -> DB : 13. update gates JSONB, status
  activate DB
  DB --> Repo : 14. :TourClosingChecklist
  deactivate DB
  Repo --> Service : 15. :TourClosingChecklist
  deactivate Repo
  Service --> Controller : 16. :TourClosingChecklistResponse
  deactivate Service
  Controller --> App : 17. :ResponseDTO [handover.ok]
  deactivate Controller
  App --> Actor : 18. displayHandoverStatus()
  deactivate App
else invalid vehicle or locked checklist
  Service --> Controller : 12. :ValidationException
  deactivate Service
  Controller --> App : 13. :ResponseDTO [errors]
  deactivate Controller
  App --> Actor : 14. displayValidationErrors()
  deactivate App
end
@enduml
```

---

<a id="sf53"></a>
# SF5.3 – End Tour & GPS Device Return

**Status:** ❌ Chưa hoàn thành

## Class Diagram

*(bỏ trống)*

## State Chart

*(bỏ trống)*

## Sequence Diagram

*(bỏ trống)*

---

<a id="sf54"></a>
# SF5.4 – Generate Tour Report

**Status:** ❌ Chưa hoàn thành

## Class Diagram

*(bỏ trống)*

## State Chart

*(bỏ trống)*

## Sequence Diagram

*(bỏ trống)*

---

<a id="sf55"></a>
# SF5.5 – School / Parent Feedback & Rating

**Status:** ❌ Chưa hoàn thành

## Class Diagram

*(bỏ trống)*

## State Chart

*(bỏ trống)*

## Sequence Diagram

*(bỏ trống)*
