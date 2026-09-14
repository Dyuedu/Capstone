# WF2 — Pre-tour preparation

**Source of truth:** `05-Development/ventourkid-api` (`OperationPlanServiceImpl`, `OperationPlanStateMachineImpl`, `OperationPlanReadyValidator`, roster / consent / parent / insurance / vehicle / prep-task services) and the Ops / School / Parent screens.

**Happy path:** Tour Operator Staff claims the unassigned plan → school builds the roster and parents complete consent → staff assign vehicles, guides, stops, meals, prep tasks, and insurance → school confirms headcount and staff lock the roster → staff submit → Tour Manager approves → staff lock the plan ready.

**Plan status (this workflow):**  
`PENDING_PLANNING` → `CLAIM` → `PLANNING` → `SUBMIT` → `IN_REVIEW` → `APPROVE` → `APPROVED` → `LOCK` → `READY`  
(`RETURN` from review sends the plan back to `PLANNING`.)

**Out of this workflow:** starting the tour (`START` → `IN_PROGRESS`), completing the tour, field attendance / tracking / media. Cancelling a plan before the tour (`CANCEL` → `CANCELLED`) is an exit, not the happy path.

Roster import, parent linking, consent, vehicles, guides, insurance, and prep tasks can overlap in time. The numbered happy path is the usual business order, not a hard single thread.

```plantuml
@startuml
title WF2 — Pre-tour preparation (usual order)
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
:1. Keep the new operation plan\nin the unassigned queue\n(created when the contract was completed);

|Tour Operator Staff|
:2. Take the plan from the queue\nand become the lead operator;

|School Representative|
:3. Import or edit the student list,\naccompanying adults, and health notes;

|Tour Operator Staff|
:4. Invite parents to the tour;

|Parent|
:5. Accept the invitation and link the child;

|Tour Operator Staff|
:6. Send the consent package\n(with a response deadline);

|Parent|
:7. Agree or decline face attendance.\nOptionally upload the child's face photos;

|Tour Operator Staff|
:8. Assign vehicles and a tour guide per vehicle,\nseat students, set stop locations,\nfinish important prep tasks,\nconfirm meals if there are food allergies,\nand upload the group insurance scan;

|School Representative|
:9. Confirm the final student count\non the school portal;

|Tour Operator Staff|
:10. Lock the student list;
:11. Submit the plan for manager review;

|Tour Manager|
if (12. Approve the plan?) then (Yes)
  :13. Approve the plan\n(pending insurance scans are marked verified);
  |Tour Operator Staff|
  :14. Lock the plan as ready to run;
  |System|
  :15. Mark the plan ready for the tour day;
  note right
    **Handoff to field execution**
  end note
  stop
else (No)
  :12a. Return the plan with a note;
  |Tour Operator Staff|
  :12b. Fix the plan and submit again;
  stop
endif
@enduml
```

### Alternate paths (same workflow, not extra main WFs)

```plantuml
@startuml
title WF2 — Other paths that exist in the product
skinparam shadowing false

|#D6EAF8|School Representative|
|#F9E79F|Tour Operator Staff|
|#D5F5E3|Tour Manager|
|#E8E8E8|System|

|Tour Manager|
start
split
  :A1. Assign or change the lead operator\n(a reason is required when changing);
  note right
    This does not take the plan
    out of the unassigned-queue status by itself
  end note
split again
  |Tour Operator Staff|
  :B1. Booking was created off-portal;\nschool cannot confirm the list on the website;
  :B2. When locking the list, record that\nthe school confirmed by phone;
split again
  |System|
  :C1. Parent does not answer consent\nbefore the deadline;
  :C2. Treat face attendance as declined\nso preparation is not blocked;
split again
  |Tour Manager|
  :D1. Cancel the plan before the tour starts\n(with the related tour-cancellation process);
end split
stop
@enduml
```

---

| Step No | Step Name | Detailed Description | Role |
|--------:|-----------|----------------------|------|
| 1 | Open the unassigned operation plan | After WF1 finalize, `ensureForConfirmedBooking` already seeded `OperationPlan` `PENDING_PLANNING` (checkpoints, vehicles, boarding attendance items copied from the accepted proposal). The plan sits in the self-claim queue with no lead. | System |
| 2 | Take the plan | Tour Operator Staff with `OPERATIONPLAN_MANAGE` claims an unassigned plan: becomes lead and `CLAIM` → `PLANNING`. Only claiming changes status; a later manager assign-lead does not. | Tour Operator Staff |
| 3 | Build the student list | School Representative (or staff with roster rights) imports a spreadsheet or edits students one by one, adds accompanying adults, and records health / food-allergy notes. An empty ACTIVE roster cannot be locked later. | School Representative |
| 4 | Invite parents | Staff send parent invitations for students on this tour so parents can join the app. | Tour Operator Staff |
| 5 | Link the child | Parent accepts the invitation (or uses the in-app trip-link flow) and connects to their child on this tour (`TRIP` link). | Parent |
| 6 | Send the consent package | Lead operator or manager dispatches the trip / `FACE_ATTENDANCE` consent package and sets `deadlineAt`. Resending supersedes prior timeout declines, so unanswered links fail the consent gate again until parents reply or the new deadline passes. | Tour Operator Staff |
| 7 | Answer consent (and optional face) | Parent agrees or declines face attendance. Face photos may be uploaded after agreement. Missing face enrollment is a **soft** signal only — it does **not** block `READY`. No reply by the deadline is treated as declined (see C1–C2). | Parent |
| 8 | Staff the tour | Lead operator assigns vehicles and one tour guide per vehicle, seats every ACTIVE student (and accompanying adults within capacity), fills map coordinates on checkpoints, completes **important** prep tasks (`DONE` or `NOT_APPLICABLE`), confirms meal stops when critical food allergies require it, and uploads the group insurance scan (`PENDING`). Non-important unfinished prep tasks only warn. Execution / attendance items must have a checkpoint and planned time. | Tour Operator Staff |
| 9 | Confirm final student count | On an **ONLINE** booking, School Representative confirms the final headcount (`schoolRosterConfirmedAt`). The list cannot be locked without this. OFFLINE / unmanaged-contact bookings cannot confirm on the portal (see B1–B2). | School Representative |
| 10 | Lock the student list | Lead operator (or manager) locks the roster. Requires at least one ACTIVE student and school confirmation (portal or phone attestation). After lock, `rosterLockedAt` is set; this does not change plan status. | Tour Operator Staff |
| 11 | Submit for review | Lead operator (or manager) submits. `checkForReviewSubmission` requires: roster confirmed **and** locked, every ACTIVE student on a vehicle, vehicle capacity (students + accompanying), a guide on each vehicle, checkpoint coordinates (gate on by default), important prep tasks done, meal-allergy confirmation (gate on by default), execution items, consent answered or deadline passed, and insurance **uploaded**. Insurance does **not** need `VERIFIED` yet. Then `SUBMIT` → `IN_REVIEW`. | Tour Operator Staff |
| 12 | Review the plan | Tour Manager approves or returns with a note. Approve also checks that assigned guides / vehicles are not double-booked (`validatePlanResources`). | Tour Manager |
| 13 | Approve (insurance verified) | On `APPROVE` → `APPROVED`, every insurance scan still `PENDING` is auto-marked `VERIFIED` (existing verified scans keep their original verifier). Tour Manager may also verify a scan earlier through the insurance screen. At least one `VERIFIED` scan is required to lock ready when the insurance gate is on. | Tour Manager |
| 14 | Lock the plan ready | Lead operator or manager locks. Full `check()` runs again (now requiring **verified** insurance, not only an upload) plus resource availability. `LOCK` → `READY`. | Tour Operator Staff |
| 15 | Handoff to field execution | The plan is ready for the tour day. Starting the tour (`START` → `IN_PROGRESS`) belongs to the next workflow. | System |

| Step No | Step Name | Detailed Description | Role |
|--------:|-----------|----------------------|------|
| A1 | Assign lead without claiming | Tour Manager / Admin can name or change the lead (`assignLead`). Changing lead requires a reason. This does **not** run `CLAIM` and does not move `PENDING_PLANNING` → `PLANNING` by itself. | Tour Manager |
| B1–B2 | Off-portal roster confirmation | For an OFFLINE booking (or unmanaged school contact), the school cannot `confirm-roster` on the website. When locking, operations must set `schoolConfirmedViaPhone=true`; the system then records confirmation channel as phone proxy. | Tour Operator Staff |
| C1–C2 | Consent deadline | If a parent does not answer `FACE_ATTENDANCE` before the package deadline, a scheduled job materializes a decline so the consent gate is not stuck. | System |
| D1 | Cancel before the tour | Tour Manager / Admin may `CANCEL` while `PENDING_PLANNING` … `READY` → `CANCELLED` (with the related tour-cancellation / contract handling). Field start is out of scope. | Tour Manager |
| 12a–12b | Return for rework | `RETURN` → `PLANNING`. The lead fixes gaps and submits again (`SUBMIT` → `IN_REVIEW`). | Tour Manager / Tour Operator Staff |
