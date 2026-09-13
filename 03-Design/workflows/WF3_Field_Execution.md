# WF3 — Field execution

**Source of truth:** `05-Development/ventourkid-api` (`AttendanceSessionService`, `VehicleInspectionService`, `CheckpointProgressService`, `TelemetryIngestService`, `GpsSignalWatchService`, `IncidentServiceImpl`, `IncidentReviewServiceImpl`, `TourMediaService`, `OperationPlanStateMachineImpl`) and the Guide / Teacher mobile apps plus Ops / Parent live views.

**Happy path:** Teacher confirms the bus is safe → Guide opens pickup attendance (that starts the tour) → Guide records every student and works the itinerary with live GPS → Guide finishes dropoff attendance and leaves the last stop → handover is recorded for that vehicle.

**Plan status (this workflow):**
`READY` → `START` → `IN_PROGRESS`
(Usual trigger: first pickup attendance session on the planned calendar day. Manual start exists as a backup.)

**Booking status (this workflow):** `CONFIRMED` → `TOUR_STARTED` → `ONGOING`.

**Out of this workflow:** locking the plan ready (WF2); closing checklist, auto-complete, report, feedback, and settlement (WF4).

Attendance, GPS, incidents, and media run **at the same time** after the tour has started. The numbered happy path is the usual field order (pickup → itinerary → dropoff), not a hard single thread.

```plantuml
@startuml
title WF3 — Field execution (usual order)
skinparam shadowing false
skinparam activity {
  BackgroundColor #FFF8E7
  BorderColor #555555
}

|#D7BDE2|Teacher|
|#F5CBA7|Tour Guide|
|#D5F5E3|Tour Manager|
|#FADBD8|Parent|
|#E8E8E8|System|

|System|
start
:1. Keep the plan ready for the tour day;

|Teacher|
:2. Inspect the bus (OTP + safety checks)\nbefore pickup attendance can open;

|Tour Guide|
:3. Open the first pickup attendance session;

|System|
:4. Start the tour and begin receiving\nthe guide's phone GPS.\nOperations and parents can watch the live map;

|Tour Guide|
:5. Mark every student present or absent\n(face scan or manual with a reason)\nand close the pickup session;
:6. Work the itinerary:\narrive at each stop, take attendance when required,\ntick activities, then leave the stop;
:7. Close dropoff attendance\n(every student accounted for);
:8. Complete the dropoff stop;

|System|
:9. Record student handover for that vehicle;
note right
  **Handoff to closing**
  when every vehicle has finished dropoff
end note
stop
@enduml
```

### Alternate paths (same workflow, not extra main WFs)

```plantuml
@startuml
title WF3 — Other paths that exist in the product
skinparam shadowing false

|#D7BDE2|Teacher|
|#F5CBA7|Tour Guide|
|#F9E79F|Tour Operator Staff|
|#D5F5E3|Tour Manager|
|#FADBD8|Parent|
|#E8E8E8|System|

|Tour Operator Staff|
start
split
  :A1. Force-start the tour by hand\n(backup if auto-start did not fire);
split again
  |Teacher|
  :B1. Bus fails inspection\n(reason + photos);
  |Tour Operator Staff|
  :B2. Replace the vehicle;\nteacher inspects the new bus before pickup;
split again
  |System|
  :C1. GPS signal is missing for about 90 seconds;
  :C2. Raise a lost-signal alert;
  |Tour Guide|
  :C3. If geofence cannot confirm arrival,\nconfirm arrival by hand with a reason;
split again
  |Tour Guide|
  :D1. Report a missing student\n(emergency flow, not the normal incident form);
  |Tour Manager|
  :D2. Acknowledge, escalate if needed, then resolve;
split again
  |Tour Guide|
  :E1. Report a field incident and attach photos;
  |Tour Manager|
  :E2. Acknowledge then resolve\n(or the guide resolves in the field with a note);
split again
  |Tour Guide|
  :F1. Upload tour photos or video\n(visible immediately; later hide/remove if needed);
  |Parent|
  :F2. View approved photos of their child;
split again
  |Tour Guide|
  :G1. Work offline, then sync marks when back online;
  :G2. Submit actual headcount with a photo\n(used later for settlement);
end split
stop
@enduml
```

---

| Step No | Step Name                  | Detailed Description                                                                                                                                                                                                                                                                                                                                        | Role       |
| ------: | -------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------- |
|       1 | Wait for the tour day      | After WF2, the plan is`READY`. Attendance sessions may open only while the plan is `READY` or `IN_PROGRESS`.                                                                                                                                                                                                                                          | System     |
|       2 | Confirm vehicle inspection | Teacher requests an OTP and confirms required checks (camera, anti-forget alarm, seat belts, vehicle manager, safe capacity). Pickup attendance is refused until that vehicle’s required inspection item is confirmed.                                                                                                                                     | Teacher    |
|       3 | Open pickup attendance     | Tour Guide opens an attendance session at the`PICKUP` checkpoint for their vehicle. Roster students are seeded as pending.                                                                                                                                                                                                                                | Tour Guide |
|       4 | Start the tour and GPS     | If the checkpoint is`PICKUP`, the plan is still `READY`, and the planned date is **today** (database calendar date): `START` → `IN_PROGRESS` and booking `TOUR_STARTED` → `ONGOING`. The first boarding vehicle is enough; other buses do not need to wait. Phone GPS `POSITION` events feed the live map for operations and parents. | System     |
|       5 | Record and close pickup    | Guide marks each student present (face or mixed) or overrides absent**with a reason**. Closing is refused while any student is still pending. Session becomes `CLOSED`.                                                                                                                                                                             | Tour Guide |
|       6 | Work the itinerary         | For each later stop: geofence (or manual arrival with a reason) records arrival; required attendance must be finished before the guide can leave; catalog activities can be ticked at destination stops;`completeCheckpoint` writes a guide `DEPARTURE`. Allergy notes are shown read-only for students on the guide’s vehicles.                       | Tour Guide |
|       7 | Close dropoff attendance   | Same close rule as pickup: every student on that vehicle must be present or explicitly absent.                                                                                                                                                                                                                                                              | Tour Guide |
|       8 | Complete the dropoff stop  | Guide completes the current`DROPOFF` checkpoint (required attendance already done; arrival recorded when that gate is on).                                                                                                                                                                                                                                | Tour Guide |
|       9 | Record handover            | Completing dropoff syncs closing handover for**that vehicle** (`confirmedSource=DROPOFF`). When every vehicle is confirmed, closing treats final attendance as OK (WF4).                                                                                                                                                                            | System     |
|      10 | Handoff to closing         | Field execution for the convoy is done. Completing the plan, report, feedback, and settlement belong to WF4.                                                                                                                                                                                                                                                | System     |

| Step No | Step Name                   | Detailed Description                                                                                                                                                                                                                                                                                                                                   | Role                          |
| ------: | --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------- |
|      A1 | Manual start                | Lead operator or manager may`startManually` (`READY` → `IN_PROGRESS`) when auto-start did not run (not pickup, wrong calendar day, or other backup).                                                                                                                                                                                            | Tour Operator Staff           |
|  B1–B2 | Inspection fail and replace | Teacher fails the bus with a reason and photos (`awaitingReplacement`). Pickup attendance stays blocked until operations replace the vehicle and the teacher confirms the new bus.                                                                                                                                                                   | Teacher / Tour Operator Staff |
|  C1–C3 | Lost GPS / manual arrival   | While`IN_PROGRESS`, no `POSITION` for ~90 seconds raises `GPS_SIGNAL_LOST`. If geofence cannot confirm arrival, the guide records manual arrival with a required reason (`GUIDE_MANUAL`). Completing a stop still needs the current checkpoint and required attendance done.                                                                   | System / Tour Guide           |
|  D1–D2 | Missing student             | Lost-student reports**must** use the missing-student emergency path (`LOST_STUDENT` / `CRITICAL`), not the normal incident form. Context (last tracker, phone tree) is attached. Tour Manager acknowledges / escalates / resolves. Unacknowledged `OPEN` incidents auto-escalate severity after the configured timer (default 30 minutes). | Tour Guide / Tour Manager     |
|  E1–E2 | Field incident              | Guide or teacher creates an incident (not`LOST_STUDENT`), may attach image evidence. Field resolve requires a note (10–3000 characters) and may skip acknowledge. Manager resolve requires acknowledge first. `OPEN` / `ACKNOWLEDGED` / `ESCALATED` block WF4 complete. Records are never deleted.                                            | Tour Guide / Tour Manager     |
|  F1–F2 | Tour media                  | Uploads (guide, accompanying parent, batch) become visible immediately (`APPROVED`). Face matching may tag students. Staff can later hide, reject, or delete by policy. Parents see approved photos.                                                                                                                                                 | Tour Guide / Parent           |
|  G1–G2 | Offline sync and headcount  | Queued attendance marks sync when the device is back online. Guide or ops may submit actual student / teacher / parent counts with a photo for later settlement billing.                                                                                                                                                                               | Tour Guide                    |
