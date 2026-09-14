# WF1 — Booking, Proposal & Contract

**Source of truth:** `05-Development/ventourkid-api` (`BookingServiceImpl`, `BookingAssignmentService`, `BookingStateMachineImpl`, `BookingVersionServiceImpl`, `ContractServiceImpl`, `OperationPlanService.ensureForConfirmedBooking`) and the Sales / School web booking screens.

**Happy path (ONLINE):** School submits a booking → Sales sends a proposal → School accepts → Sales attaches the signed PDF, confirms amounts, and finalizes → Booking `CONFIRMED` and an `OperationPlan` is seeded (`PENDING_PLANNING`).

**Booking status (this workflow):**  
`PENDING` → `IN_CONSULTATION` → `PROPOSAL_SENT` → `ACCEPTED` → `CONFIRMED`

**Contract status (this workflow):**  
`DRAFT` → `SIGNED` → finalize (revenue recognized).  
`submitReview` (optional / legacy) may set `PENDING_REVIEW` or `APPROVED_FOR_SIGNING`; the signed PDF may still be attached from `DRAFT` / `PENDING_REVIEW` / `APPROVED_FOR_SIGNING`.

**Out of this workflow:** tour start (`ONGOING`), tour complete, late cancellation after confirm (Tour Manager execute).

```plantuml
@startuml
title WF1 — Booking, Proposal & Contract (school portal happy path)
skinparam shadowing false
skinparam activity {
  BackgroundColor #FFF8E7
  BorderColor #555555
}

|#D6EAF8|School Representative|
|#FCF3CF|Sales Staff|
|#E8E8E8|System|

|School Representative|
start
:1. Submit a tour booking request\n(published package optional,\nheadcount, grade, desired date);

|System|
:2. Save the request, remember the school,\nand assign the least-busy available Sales Staff\nso they already own the booking;

|Sales Staff|
:3. Prepare and send a proposal\n(prices, deposit, itinerary);

|School Representative|
if (4. Does the school accept the proposal?) then (Yes)
  |System|
  :5. Lock the accepted proposal\nand mark the booking as accepted;
  |Sales Staff|
  :6. Create the contract from the\ncurrent published contract template;
  :7. Attach the signed paper scan\n(PDF, up to 10 MB);
  :8. Confirm the contract total\nand deposit;
  :9. Complete the contract;
  |System|
  :10. Confirm the tour, record revenue,\nkeep the cancellation policy with the contract,\nand open an operation plan for preparation;
  note right
    **Handoff to pre-tour preparation**
  end note
  stop
else (No)
  |System|
  :4a. Void this proposal\nand return the booking to consultation;
  |Sales Staff|
  :4b. Prepare and send a new proposal;
  stop
endif
@enduml
```

### Alternate paths (same workflow, not extra main WFs)

```plantuml
@startuml
title WF1 — Other paths that exist in the product
skinparam shadowing false

|#D6EAF8|School Representative|
|#FCF3CF|Sales Staff|
|#D5F5E3|Tour Manager|
|#E8E8E8|System|

|School Representative|
start
split
  :A1. School submits a request\nbut no Sales Staff is free;
  |Sales Staff|
  :A2. Pick the request up from the queue;
split again
  |Sales Staff|
  :B1. Create a booking on behalf of\na school contact (not on the portal);
  :B2. Send a proposal;
  note right
    The school cannot accept or reject
    on the website
  end note
  :B3. Attach the signed scan,\nconfirm amounts, and complete the contract;
  |System|
  :B4. Treat the signed contract as acceptance,\nconfirm the tour, and open the operation plan;
split again
  |Sales Staff|
  :C1. Decline the assigned booking\n(must give a reason);
  |System|
  :C2. Hand it to the next free Sales Staff,\nor leave it for the manager if nobody is left;
split again
  |Tour Manager|
  :D1. Move the booking to a named Sales Staff\n(must give a reason);
split again
  |School Representative|
  :E1. Cancel before a proposal is accepted;
  |System|
  :E2. Close the booking as cancelled;
split again
  |Sales Staff|
  :F1. Optionally send the contract wording for review;
  |System|
  if (Created off-portal, or value above\nabout 100 million VND?) then (yes)
    :F2. Hold the wording for manager review;
    |Tour Manager|
    :F3. Review the wording.\nThe signed scan can still be attached\nwithout waiting for this review;
  else (no)
    :F4. Allow signing without manager review;
  endif
end split
stop
@enduml
```

---

| Step No | Step Name | Detailed Description | Role |
|--------:|-----------|----------------------|------|
| 1 | Submit tour booking request | School Representative opens the school booking form and submits expected student / teacher / parent counts, target grade, desired tour date, optional published tour package, and special requirements. The system creates the booking and immediately runs `SUBMIT` (`DRAFT` → `PENDING`). Only School Representative or Sales Staff may create a booking. | School Representative |
| 2 | Auto-assign Sales and claim | For an ONLINE booking created by the school, the system snapshots `schoolId` from the representative profile, picks the least-loaded **ACTIVE** Sales (excluding people who already declined this booking), assigns them, and `CLAIM` → `IN_CONSULTATION`. If the pool is empty, the booking stays `PENDING` with no owner (see A1–A2). | System |
| 3 | Create and send proposal | The assigned Sales Staff enters headcount, unit prices, deposit percent, other info, and itinerary. The system writes a booking version `SENT` (only one `SENT` version at a time). If the booking is still `PENDING`, creating the proposal also `CLAIM`s it. Then `PROPOSAL_CREATED` → booking `PROPOSAL_SENT`. | Sales Staff |
| 4 | Decide on the sent proposal | On an **ONLINE** booking the School Representative accepts or rejects the active `SENT` version on the portal. **OFFLINE** bookings cannot be accepted or rejected on the school portal (see B1–B4). | School Representative |
| 5 | Record proposal accepted | On accept: version becomes `ACCEPTED` (immutable), decision source `SCHOOL_ONLINE`, booking `PROPOSAL_ACCEPTED` → `ACCEPTED`. On reject: version `VOID`, booking back to `IN_CONSULTATION`; Sales sends a new proposal (4a–4b). | System |
| 6 | Create contract from template | Sales Staff creates the contract for the accepted (or current) booking version. The normal path snapshots the **ACTIVE** contract template and stored HTML → contract `DRAFT`. | Sales Staff |
| 7 | Attach signed PDF | Sales Staff (School Representative may also upload) attaches a signed PDF ≤ 10 MB. Allowed from `DRAFT`, `PENDING_REVIEW`, or `APPROVED_FOR_SIGNING`. Status becomes `SIGNED`; previous amount confirmation is cleared. | Sales Staff |
| 8 | Confirm contract amounts | After the signed file exists, Sales Staff confirms `confirmedTotalAmount`, optional deposit, and currency. Amounts cannot change after revenue is recognized. Finalize is refused until this step is done. | Sales Staff |
| 9 | Finalize signed contract | Sales Staff finalizes. ONLINE: booking must be `ACCEPTED`, then `TOUR_CONFIRMED` → `CONFIRMED`. OFFLINE still on `PROPOSAL_SENT`: signed contract **is** school acceptance (`CONTRACT_SIGNED`) then `CONFIRMED`. | Sales Staff |
| 10 | Seed operation plan (gate to WF2) | In the same finalize transaction the system recognizes revenue, snapshots tour-cancellation policy onto the contract, and `ensureForConfirmedBooking` creates/seeds `OperationPlan` `PENDING_PLANNING` (checkpoints, vehicles, boarding attendance). | System |

| Step No | Step Name | Detailed Description | Role |
|--------:|-----------|----------------------|------|
| A1 | ONLINE create with empty Sales pool | Auto-assign finds no eligible ACTIVE Sales (all declined or none). Booking remains `PENDING` with no `salesStaffProfileId`. | System |
| A2 | Claim from queue | Sales Staff with `BOOKING_MANAGE` claims an unassigned `PENDING` row → `IN_CONSULTATION`. Tour Manager / Admin may also claim. | Sales Staff |
| B1 | Create OFFLINE booking | Only Sales Staff. Requires a managed school-representative contact. Creator is the owner; no school-queue auto-assign. Status `PENDING`. School cannot accept / reject / cancel / confirm-roster on the portal. | Sales Staff |
| B2 | Send OFFLINE proposal | Same as step 3. School still cannot accept on the web. | Sales Staff |
| B3–B4 | Contract-as-acceptance | Signed PDF + confirm amounts + finalize marks the proposal `ACCEPTED` (`CONTRACT_SIGNED`) then booking `CONFIRMED` and seeds the plan. | Sales Staff / System |
| C1–C2 | Sales declines | Assigned Sales declines with a mandatory reason. System records the decliner and auto-assigns the next eligible Sales, or leaves the booking unassigned for the manager. | Sales Staff / System |
| D1 | Manager reassign | Tour Manager / Admin reassigns to a named active Sales with a mandatory reason. History and notifications are written. Does not by itself change booking status. | Tour Manager |
| E1–E2 | Early cancel | School Representative, Sales Staff, or Tour Manager may cancel while `DRAFT` / `PENDING` / `IN_CONSULTATION` → `CANCELLED`. After `ACCEPTED` / `CONFIRMED`, cancellation is the separate tour-cancellation flow (Tour Manager / Admin), not this happy path. | School Representative |
| F1–F4 | Optional content review | Sales may `submitReview` on a `DRAFT`. If channel is OFFLINE **or** expected total &gt; configured threshold (default 100,000,000 VND) → `PENDING_REVIEW`; else auto `APPROVED_FOR_SIGNING`. The implemented upload path can attach the signed PDF without waiting for Tour Manager approval. | Sales Staff / System |
