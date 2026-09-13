# WF4 — Closing

**Source of truth:** `05-Development/ventourkid-api` (`TourClosingService`, `ClosingGates`, `TourSettlementService`, `OperationPlanServiceImpl.completeFromClosingChecklist` / `completeManually`, `IncidentServiceImpl.archiveIncidentsForCompletedPlan`) and the Ops / School / Parent closing screens.

**Happy path:** After every vehicle finishes dropoff (WF3), handover and final attendance are already OK → open incidents are none or already resolved → the system completes the tour, writes the report snapshot, staff approve the report, families send feedback, and operations confirm settlement.

**Plan status (this workflow):**
`IN_PROGRESS` → `COMPLETE` → `COMPLETED`

**Closing checklist status:**
`IN_PROGRESS` → `READY_TO_COMPLETE` (hard gates OK) → `COMPLETED`

**Booking status (this workflow):** `ONGOING` → `TOUR_COMPLETED` → `COMPLETED`.

**Hard gates that must all pass before complete:** final attendance OK, handover OK on every vehicle, no blocking incidents (`OPEN` / `ACKNOWLEDGED` / `ESCALATED`). The report gate is **not** a hard gate — report approve / feedback / settlement happen after the plan is completed.

**Out of this workflow:** starting the tour, checkpoint attendance, GPS, and live incidents (WF3). Cancelling a plan is refused once the tour is `IN_PROGRESS` or `COMPLETED`.

```plantuml
@startuml
title WF4 — Closing (usual order)
skinparam shadowing false
skinparam activity {
  BackgroundColor #FFF8E7
  BorderColor #555555
}

|#D6EAF8|School Representative|
|#F9E79F|Tour Operator Staff|
|#D5F5E3|Tour Manager|
|#FADBD8|Parent|
|#E8E8E8|System|

|System|
start
:1. Open (or refresh) the closing checklist\nnow that the tour is in progress;
:2. Mark handover done for every vehicle\n(from dropoff in the field);
:3. Treat final attendance as OK\n(tour-wide dropoff counts);
:4. Confirm there are no open incidents;

if (5. All closing checks passed?) then (Yes)
  :6. Complete the tour:\nplan completed, booking completed,\nincidents archived, report snapshot written;
  |Tour Operator Staff|
  :7. Review and approve the tour report;
  |School Representative|
  :8. Send rating and comment\n(parent and teacher may also send);
  |Tour Operator Staff|
  :9. Confirm settlement against contract\nand actual headcount;\nexport the contract appendix if amounts change;
  |System|
  :10. Keep the completed tour on file;
  stop
else (No)
  |Tour Manager|
  :5a. Finish remaining handover,\nattendance, or incident resolution;
  stop
endif
@enduml
```

### Alternate paths (same workflow, not extra main WFs)

```plantuml
@startuml
title WF4 — Other paths that exist in the product
skinparam shadowing false

|#F9E79F|Tour Operator Staff|
|#D5F5E3|Tour Manager|
|#E8E8E8|System|

|Tour Operator Staff|
start
split
  :A1. Confirm final attendance by hand\nfrom a closed session\n(if auto-from-dropoff did not run);
split again
  |System|
  :B1. Refresh the checklist and backfill handover\nfrom dropoff stops that already finished\n(if an earlier sync missed);
split again
  |Tour Operator Staff|
  :C1. Press complete on the closing screen\n(same gates as auto-complete);
split again
  |Tour Manager|
  :D1. Complete the plan from operations\nwith a written override\nwhile required attendance items are still open;
  note right
    Closing auto-complete never allows this override
  end note
split again
  |Tour Operator Staff|
  :E1. Reject the report with a reason\nand generate it again;
split again
  |Tour Operator Staff|
  :F1. Confirm settlement only if billed counts\nmatch the contract, or actual headcount exists;\nnote required when money differs;
end split
stop
@enduml
```

---

| Step No | Step Name                  | Detailed Description                                                                                                                                                                                                                                                                                                                                                                         | Role                  |
| ------: | -------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------- |
|       1 | Open the closing checklist | Checklist is created/loaded only while the plan is`IN_PROGRESS` or `COMPLETED`. Vehicles are seeded on the handover gate. Refreshing also backfills handover from completed dropoffs if an earlier sync failed.                                                                                                                                                                          | System                |
|       2 | Handover from dropoff      | WF3`completeCheckpoint` on `DROPOFF` already sets each vehicle `confirmedSource=DROPOFF`. Handover is OK when **every** plan vehicle has an accepted confirmation (`DROPOFF` or `MANUAL`).                                                                                                                                                                                   | System                |
|       3 | Final attendance           | When handover is OK, the system marks final attendance OK from**tour-wide** closed dropoff sessions (all ACTIVE roster students, not one bus). Counts include present / absent / pending / late.                                                                                                                                                                                       | System                |
|       4 | Incidents gate             | Refresh lists incidents on this plan. Blocking statuses:`OPEN`, `ACKNOWLEDGED`, `ESCALATED`. `RESOLVED` does not block.                                                                                                                                                                                                                                                              | System                |
|       5 | Ready to complete          | If all three hard gates pass, checklist status becomes`READY_TO_COMPLETE`. Report approve is tracked but does **not** block this.                                                                                                                                                                                                                                                    | System                |
|       6 | Auto-complete the tour     | After the current transaction commits,`tryAutoCompleteIfReady` runs: `COMPLETE` → plan `COMPLETED`, booking `TOUR_COMPLETED`, unresolved incidents moved to `CLOSED`, checklist `COMPLETED`, report snapshot written (tour facts, checkpoints, incidents, attendance, handover). Required attendance items must already be complete — auto-complete has **no** override. | System                |
|       7 | Approve the report         | After the plan is`COMPLETED` and all attendance sessions are `CLOSED`, staff may generate/export the Word snapshot and approve it. Approve sets the report gate OK.                                                                                                                                                                                                                      | Tour Operator Staff   |
|       8 | Collect feedback           | School Representative, Parent, or Teacher / Homeroom Teacher submits rating 1–5 and optional comment. One row per account+role (re-submit replaces). Does not change plan status.                                                                                                                                                                                                           | School Representative |
|       9 | Confirm settlement         | Operations preview contracted vs actual headcount (if the guide submitted counts in WF3). They may adjust billed students / teachers / parents, then confirm (`DRAFT` → `CONFIRMED`). If billed total differs from the contract, a note of at least 10 characters is required. Appendix Word can be exported.                                                                           | Tour Operator Staff   |
|      10 | Keep the completed tour    | Plan, booking, archived incidents, report snapshot, feedback, and confirmed settlement remain on file. Media retention / purge is a later platform job, not this happy path.                                                                                                                                                                                                                 | System                |

| Step No | Step Name                         | Detailed Description                                                                                                                                                                                                                                                | Role                |
| ------: | --------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------- |
|      A1 | Manual final attendance           | Guide or ops can confirm final attendance from a**closed** session on this plan. Refused if the session is still open, records are pending, or accounted ≠ expected.                                                                                         | Tour Operator Staff |
|      B1 | Backfill handover                 | Opening/refreshing the checklist replays completed`DROPOFF` departures onto vehicles that were not yet confirmed. The gate also still treats legacy `MANUAL` rows as accepted; the implemented field path is dropoff auto-sync, not a separate tap.             | System              |
|      C1 | Complete from the closing API     | Lead/manager`completeTour` uses the same hard gates and then `completeFromClosingChecklist`. Prefer auto-complete; this remains for compatibility.                                                                                                              | Tour Operator Staff |
|      D1 | Operations complete with override | `completeManually` allows Tour Manager / Admin to finish while required attendance items are incomplete **only** with `overrideRequiredItems` and a non-blank reason. Closing auto-complete / `completeFromClosingChecklist` never allow that override. | Tour Manager        |
|      E1 | Reject and regenerate report      | Reject keeps the snapshot and stores a reason; generate again overwrites the snapshot and clears approve. Export fails until a snapshot exists.                                                                                                                     | Tour Operator Staff |
|      F1 | Settlement constraints            | Confirm is refused if there is**no** actual headcount **and** billed counts differ from the contract. Once `CONFIRMED`, the row is not overwritten — a new adjustment would need a new record.                                                       | Tour Operator Staff |
|      5a | Blocked complete                  | If handover, final attendance, or incidents fail, checklist stays`IN_PROGRESS`. Staff finish WF3 leftover work (dropoff, resolve incidents) and refresh.                                                                                                          | Tour Manager        |
