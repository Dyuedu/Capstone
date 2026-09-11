# Use Case Specifications — UC-020 … UC-038

Derived from the implemented VentourKid source (`05-Development`: web + api + mobile). Legacy/dead paths are excluded.

Each use case uses the standard **UC Description table** (2/4-column layout).

**Scope:** booking / contract (old BKG-01…BKG-16) and the first operation-plan use cases (old OPP-01…OPP-03).

**Actors:** School Representative (SR) · Sales Staff (SS) · Tour Manager (TM) · Tour Operator Staff (TOS) · Teacher · Parent.

**Booking status (normal commercial path):** `PENDING` → `IN_CONSULTATION` → `PROPOSAL_SENT` → `ACCEPTED` → `CONFIRMED` → `ONGOING` → `COMPLETED`. Cancel and reject are alternative exits.

**Operation-plan status:** `PENDING_PLANNING` → `PLANNING` → `IN_REVIEW` → `APPROVED` → `READY` → `IN_PROGRESS` → `COMPLETED`.

---

### UC-020 Create tour booking request

| UC ID and Name | UC-020 Create tour booking request |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 10/09/2026 |
| Primary Actor | School Representative | Secondary Actors | None |
| Trigger | School Representative needs to request a tour for the school. |  |  |
| Description | Create an ONLINE booking request on WebApp: choose a published tour package (optional), enter expected headcount, target grade, desired tour date, and special requirements. The system submits the booking to `PENDING` then auto-assigns an available Sales Staff (round-robin / load-balance) and claims it to `IN_CONSULTATION`. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. School Representative is authenticated with `TOUR_REQUEST_CREATE` / school-rep booking permission.<br>PRE-3. The school account is active and the representative is linked to a school.<br>PRE-4. If a tour package is selected, it exists and is `PUBLISHED`. |  |  |
| Postconditions | POST-1. A Booking row is created with channel `ONLINE`, school snapshot, expected counts, target grade, and desired tour date.<br>POST-2. Status is `PENDING` then, when auto-assign succeeds, `IN_CONSULTATION` with a Sales owner.<br>POST-3. Status-change audit (`BR-118`) and assignment-transfer history are recorded. |  |  |
| Normal Flow | Step 1. School Representative opens **Tạo yêu cầu đặt chuyến tham quan** (`/school-rep/bookings/new` or from a public package).<br>Step 2. The system lists published tour packages and validation rules (student count ≥ 0, target grade required, desired date in the future).<br>Step 3. Actor submits: `tourPackageId` (optional), `expectedStudentCount`, `expectedTeacherCount`, `expectedParentCount`, `targetGrade`, `desiredTourDate`, `specialRequirements` (≤ 2000 chars).<br>Step 4. The system creates the booking (`POST /api/v1/bookings`), transitions `SUBMIT` → `PENDING`, snapshots `schoolId` from the representative profile, and auto-assigns the least-loaded active Sales Staff then `CLAIM` → `IN_CONSULTATION`.<br>Step 5. The system returns the booking and navigates to the school booking detail. |  |  |
| Alternative Flows | AF1. Incomplete or invalid input — system highlights field errors; no persistent state change.<br>AF2. Actor cancels or navigates away before submit — no booking is created.<br>AF3. No published package selected — booking is still created without `tourPackageId`.<br>AF4. Auto-assign pool is empty (all eligible Sales declined / none active) — booking stays `PENDING` with no Sales owner and waits for **UC-025**. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Selected tour package is missing or not `PUBLISHED` — system returns `PKG_TOURPACKAGE_NOT_FOUND`; no booking is created.<br>E3. Downstream/system failure — system reports failure and preserves prior valid state. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-BK-01, BR-117, BR-118 |  |  |
| Other Information | Group: EP03 / WF1. UI: WebApp. Channel: ONLINE. Old ID: BKG-01. API: `POST /api/v1/bookings`. |  |  |
| Assumptions | The School Representative already belongs to an approved school. Desired tour date is after today (`Asia/Ho_Chi_Minh` business date). |  |  |

---

### UC-021 Track school bookings

| UC ID and Name | UC-021 Track school bookings |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 10/09/2026 |
| Primary Actor | School Representative | Secondary Actors | None |
| Trigger | School Representative needs to see the status of the school’s tour bookings. |  |  |
| Description | List and open the school’s bookings (scoped by `schoolId`, with profile fallback for legacy rows). Actor filters by status/keyword and opens detail plus status history. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. School Representative is authenticated.<br>PRE-3. At least the actor’s school identity can be resolved. |  |  |
| Postconditions | POST-1. No persistent write. The actor sees a school-scoped booking list and may open a read-only detail/history view. |  |  |
| Normal Flow | Step 1. School Representative opens **Danh sách booking** (`/school-rep/bookings`).<br>Step 2. The system loads `GET /api/v1/bookings` filtered to the actor’s school (or representative profile when `schoolId` is missing).<br>Step 3. Actor searches by name/id/sales owner and/or filters by booking status.<br>Step 4. Actor opens a booking; the system shows commercial status, proposal (if any), contract, and `GET /api/v1/bookings/{id}/history`. |  |  |
| Alternative Flows | AF1. Empty list — system shows an empty state and a create-request action (**UC-020**).<br>AF2. Actor refreshes — list is reloaded; no state change.<br>AF3. OFFLINE booking created by Sales — school can view it (labelled “Sales quản lý”) but cannot accept/reject/cancel on the portal. |  |  |
| Exceptions | E1. Unauthorized access — system denies the request and records a security/audit event when configured.<br>E2. Booking not in school scope — system returns not-found / access-denied.<br>E3. Downstream/system failure — system reports failure and supports retry. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-BK-01 |  |  |
| Other Information | Group: EP03 / WF1. UI: WebApp. Old ID: BKG-02. APIs: `GET /api/v1/bookings`, `GET /api/v1/bookings/{id}`, `GET /api/v1/bookings/{id}/history`. |  |  |
| Assumptions | Seat+snapshot: the school is the legal party; representative profile is the current actor/seat. |  |  |

---

### UC-022 Review proposal & respond

| UC ID and Name | UC-022 Review proposal & respond |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 10/09/2026 |
| Primary Actor | School Representative | Secondary Actors | None |
| Trigger | A SENT proposal exists and the school must accept or reject it. |  |  |
| Description | On an ONLINE booking, the school reviews the latest SENT booking version (headcount, prices, deposit, itinerary) and either accepts (`ACCEPTED`, version immutable) or rejects with a mandatory reason (version `VOID`, booking returns to `IN_CONSULTATION` for a new proposal). |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Actor is School Representative of the booking’s school.<br>PRE-3. Booking channel is ONLINE and status is `PROPOSAL_SENT`.<br>PRE-4. Exactly one SENT booking version exists (`BR-10` / `BR-BK-03`). |  |  |
| Postconditions | POST-1. Accept: version `ACCEPTED` (`BR-112`), decision source `SCHOOL_ONLINE`, booking `ACCEPTED`.<br>POST-2. Reject: version `VOID` (`BR-110`) with reason, booking `IN_CONSULTATION`; Sales may create a new version (**UC-027**).<br>POST-3. Audit / status history is recorded. |  |  |
| Normal Flow | Step 1. School Representative opens **Xem đề xuất** for the booking (`ProposalReviewPage`).<br>Step 2. The system loads the active SENT version (`GET /api/v1/bookings/{bookingId}/versions/active`) with itinerary (PICKUP / NORMAL / DROPOFF), prices, and computed deposit.<br>Step 3. Actor accepts (`PATCH /api/v1/booking-versions/{id}/accept`).<br>Step 4. The system marks the version accepted and transitions `PROPOSAL_ACCEPTED` → booking `ACCEPTED`. Sales may then draft a contract (**UC-028**). |  |  |
| Alternative Flows | AF1. Actor rejects with a required reason (`PATCH .../reject`) — version VOID, booking back to `IN_CONSULTATION`.<br>AF2. Actor cancels the decision form — no change.<br>AF3. OFFLINE booking — school web accept/reject is blocked; accept is the signed contract (**UC-028** finalize); reject is Sales phone-proxy (`record-rejection`). |  |  |
| Exceptions | E1. Unauthorized access — system denies the request.<br>E2. No SENT version, or booking not `PROPOSAL_SENT` — system returns conflict / not-found.<br>E3. Channel OFFLINE — `BKG_CHANNEL_INVALID`.<br>E4. Downstream/system failure — system reports failure and preserves prior valid state. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-BK-03, BR-BK-04, BR-10, BR-110, BR-112, BR-117 |  |  |
| Other Information | Group: EP03 / WF1. UI: WebApp. Old ID: BKG-03. ONLINE-only school decision. |  |  |
| Assumptions | Sales has already sent a proposal (**UC-027**). Only the latest SENT version can be decided. |  |  |

---

### UC-023 Review operation plan (school side)

| UC ID and Name | UC-023 Review operation plan (school side) |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 10/09/2026 |
| Primary Actor | School Representative | Secondary Actors | None |
| Trigger | After the tour is confirmed, the school needs to review preparation and confirm final headcount. |  |  |
| Description | School Representative opens the operation plan of a CONFIRMED booking (read-only): itinerary/checkpoints, vehicles and seating, guides, prep-task progress. For ONLINE schools, the actor confirms final student count so Ops can lock the roster. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Actor is School Representative of the booking’s school (`ROSTER_VIEW` / `BOOKING_VIEW`).<br>PRE-3. Booking is `CONFIRMED` (or later) and an Operation Plan exists (seeded at contract finalize — **UC-028** / BR-30 / BR-WF-01).<br>PRE-4. Roster has been imported (school or Ops) before confirm/lock. |  |  |
| Postconditions | POST-1. View-only: no plan status change.<br>POST-2. If the school confirms roster: `schoolRosterConfirmedAt` is set; Ops may then lock the roster (outside this UC). |  |  |
| Normal Flow | Step 1. School Representative opens **Kế hoạch vận hành** from the booking (`ReviewOperationPlanPage`).<br>Step 2. The system loads `GET /api/v1/operation-plans/by-booking/{bookingId}` plus active students and accompanying adults.<br>Step 3. Actor reviews itinerary, vehicle seating, assigned guides, and prep-task checklist (read-only).<br>Step 4. For ONLINE + not yet confirmed, actor confirms final headcount (`POST /api/v1/operation-plans/{id}/confirm-roster`).<br>Step 5. The system records school confirmation timestamp and actor. |  |  |
| Alternative Flows | AF1. Plan not created yet — empty state: plan appears only after contract finalize.<br>AF2. Already confirmed — confirm button is hidden; view remains available.<br>AF3. OFFLINE booking — school cannot confirm on the portal; Ops attests phone confirmation when locking roster.<br>AF4. Actor navigates away without confirming — no confirmation is stored. |  |  |
| Exceptions | E1. Unauthorized (wrong school) — `OPPLAN_ROSTER_CONFIRM_FORBIDDEN`.<br>E2. OFFLINE confirm attempt — channel conflict.<br>E3. Downstream/system failure — system reports failure and preserves prior valid state. |  |  |
| Priority | High |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-OP-01, BR-RS-03, BR-55, BR-WF-01 |  |  |
| Other Information | Group: EP05 / WF2. UI: WebApp. Old ID: BKG-04. School does not edit vehicles/guides/tasks. |  |  |
| Assumptions | Roster import (**UC-046**) may already have been done by the school or by Ops. Confirm is required before Ops can lock an ONLINE roster. |  |  |

---

### UC-024 Submit post-tour feedback

| UC ID and Name | UC-024 Submit post-tour feedback |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 10/09/2026 |
| Primary Actor | School Representative / Teacher / Parent | Secondary Actors | None |
| Trigger | The tour (operation plan) is COMPLETED and the actor wants to rate the trip. |  |  |
| Description | After tour closing, each allowed role submits (or updates) a 1–5 star rating plus optional comment (≤ 2000 chars) on the closing checklist. Role is taken from the JWT, not from the client payload. |  |  |
| Preconditions | PRE-1. WebApp (School Rep) or Mobile (Teacher / Parent) is available.<br>PRE-2. Actor is authenticated as `SCHOOL_REPRESENTATIVE`, `TEACHER` / `HOMEROOM_TEACHER`, or `PARENT`.<br>PRE-3. Operation plan is `COMPLETED` and a closing checklist exists.<br>PRE-4. Actor is in scope of that plan (school / assigned teacher / linked parent). |  |  |
| Postconditions | POST-1. A feedback entry is stored on the closing checklist (`feedbacks` JSONB) with rating, comment, actor role, and timestamp.<br>POST-2. Subsequent submit by the same role updates that entry rather than duplicating it. |  |  |
| Normal Flow | Step 1. Actor opens post-tour feedback (School Rep panel on booking/plan; Parent/Teacher mobile page).<br>Step 2. The system loads `GET /api/v1/operation-plans/{id}/closing` and pre-fills the actor’s existing feedback if any.<br>Step 3. Actor sets rating 1–5 and optional comment, then submits `POST /api/v1/operation-plans/{id}/closing/feedback`.<br>Step 4. The system persists the entry under the JWT role and returns the updated checklist. |  |  |
| Alternative Flows | AF1. Invalid rating/comment — client/server validation; no write.<br>AF2. Actor updates previously submitted feedback — same role row is overwritten.<br>AF3. Actor cancels — no change. |  |  |
| Exceptions | E1. Unauthorized role or plan not COMPLETED — system denies / returns a clear error (`BR-107`).<br>E2. Validation violation — prior valid state preserved.<br>E3. Downstream/system failure — system reports failure and supports retry. |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-CL-04, BR-107 |  |  |
| Other Information | Group: EP12 / WF5. UI: WebApp (SR) + Mobile (Teacher, Parent). Old ID: BKG-05. |  |  |
| Assumptions | Tour closing has completed the plan. Feedback is evaluation-only; it does not reopen the tour. |  |  |

---

### UC-025 Claim unassigned booking from queue

| UC ID and Name | UC-025 Claim unassigned booking from queue |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 10/09/2026 |
| Primary Actor | Sales Staff | Secondary Actors | None |
| Trigger | An ONLINE booking remains `PENDING` with no Sales owner (auto-assign could not place it). |  |  |
| Description | Sales Staff claims an unassigned `PENDING` booking from the queue. Optimistic locking prevents double-claim. Success assigns the actor as owner and moves the booking to `IN_CONSULTATION`. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Actor has `BOOKING_MANAGE` (Sales Staff).<br>PRE-3. Booking exists, status is `PENDING`, and `salesStaffProfileId` is null. |  |  |
| Postconditions | POST-1. Booking owner is the claiming Sales profile.<br>POST-2. Status is `IN_CONSULTATION` (`CLAIM`).<br>POST-3. Audit / transfer history is recorded. |  |  |
| Normal Flow | Step 1. Sales Staff opens the booking queue (`BookingQueuePage`) and sees unclaimed `PENDING` rows.<br>Step 2. Actor selects **Nhận booking** (`PATCH /api/v1/bookings/{id}/claim`).<br>Step 3. The system sets the Sales owner and transitions `CLAIM` → `IN_CONSULTATION`.<br>Step 4. The queue/detail refreshes; actor can create a proposal (**UC-027**). |  |  |
| Alternative Flows | AF1. Booking already claimed by another Sales (including race) — `BKG_ALREADY_CLAIMED` (409); queue reloads.<br>AF2. Actor declines a previously assigned booking — system reassigns to the next eligible Sales (not this UC’s happy path; related assignment flow).<br>AF3. Actor navigates away without claiming — no change. |  |  |
| Exceptions | E1. Unauthorized — system denies the request.<br>E2. Status is not `PENDING` — `BKG_INVALID_STATUS_TRANSITION`.<br>E3. Downstream/system failure — system reports failure and preserves prior valid state. |  |  |
| Priority | High |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-BK-02, BR-117, BR-118 |  |  |
| Other Information | Group: EP03 / WF1. UI: WebApp. Old ID: BKG-06. Fallback path — ONLINE bookings normally auto-assign on submit (**UC-020**). |  |  |
| Assumptions | Claim is only needed when round-robin auto-assign cannot place an owner. |  |  |

---

### UC-026 Create offline booking on behalf of school

| UC ID and Name | UC-026 Create offline booking on behalf of school |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 10/09/2026 |
| Primary Actor | Sales Staff | Secondary Actors | None |
| Trigger | A school that does not use the portal requests a tour by phone/email/visit. |  |  |
| Description | Sales Staff creates a channel=`OFFLINE` booking on behalf of a managed school contact. Sales who creates the booking owns it immediately (no queue / no round-robin). School portal cannot accept/reject/cancel this booking. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Actor is Sales Staff with `BOOKING_MANAGE`.<br>PRE-3. A managed school representative profile exists or is created inline (name, contact, optional map address).<br>PRE-4. If a tour package is selected, it is `PUBLISHED`. |  |  |
| Postconditions | POST-1. Booking is created with channel `OFFLINE`, `createdBySalesProfileId` = actor, owner = actor, school contact set.<br>POST-2. Status is `PENDING` then owned (Sales-created bookings skip the public queue).<br>POST-3. Audit is recorded. |  |  |
| Normal Flow | Step 1. Sales Staff opens **Tạo booking offline**.<br>Step 2. Actor searches/selects an existing managed school contact, or creates one (duplicate check on name/phone/email; optional Map4D address lookup is UI-only).<br>Step 3. Actor enters the same commercial fields as **UC-020** plus `schoolRepresentativeProfileId` and `channel=OFFLINE`.<br>Step 4. The system creates the booking (`POST /api/v1/bookings`) owned by the creating Sales Staff.<br>Step 5. Actor proceeds to proposal (**UC-027**). |  |  |
| Alternative Flows | AF1. Incomplete contact or booking fields — validation errors; no write.<br>AF2. Duplicate school contact — system surfaces the existing record instead of creating a second school.<br>AF3. Actor cancels — no booking is created. |  |  |
| Exceptions | E1. Non-Sales actor attempts OFFLINE create — `BKG_ACCESS_DENIED`.<br>E2. Missing school contact — `BKG_CONTACT_REQUIRED`.<br>E3. Package not published — not-found; no booking created. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-BK-01, BR-117 |  |  |
| Other Information | Group: EP03 / WF1. UI: WebApp. Old ID: BKG-07. ADR-ALT-01. Map4D is used only as an address helper on the create-school form, not as a secondary actor of this UC. |  |  |
| Assumptions | The school will sign a paper contract later; acceptance on OFFLINE is the signed contract, not a web Accept button. |  |  |

---

### UC-027 Create proposal / quotation

| UC ID and Name | UC-027 Create proposal / quotation |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 10/09/2026 |
| Primary Actor | Sales Staff | Secondary Actors | None |
| Trigger | Assigned Sales needs to send a priced itinerary to the school. |  |  |
| Description | The assigned Sales Staff creates a new booking version (quotation): headcount, unit prices, deposit %, notes, and itinerary. Itinerary is seeded from the tour package when present (keep / add / omit NORMAL stops; PICKUP/DROPOFF times). Vehicles/guides are not stored on the proposal. Sending the version moves the booking to `PROPOSAL_SENT`. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Actor is the assigned Sales Staff (`BOOKING_MANAGE`).<br>PRE-3. Booking status is `PENDING` or `IN_CONSULTATION` (`BR-08`).<br>PRE-4. No SENT version already exists (`BR-10`).<br>PRE-5. Referenced activities/destinations are ACTIVE when itinerary includes them. |  |  |
| Postconditions | POST-1. A BookingVersion is saved as `SENT` with incremented `versionNo`, representative snapshot, computed `depositAmount`, and itinerary items.<br>POST-2. If booking was still `PENDING`, it is claimed then moved to `PROPOSAL_SENT`.<br>POST-3. School is notified (in-app) that a proposal is ready (**UC-022**). |  |  |
| Normal Flow | Step 1. Sales Staff opens **Tạo đề xuất** for the owned booking and loads the proposal template (`GET .../proposal-template`).<br>Step 2. Actor enters `numberOfStudents/Teachers/Parents`, `pricePerStudent` (> 0), optional teacher/parent prices, `depositPercent` (0 < x ≤ 100), `otherInfo`, and itinerary times.<br>Step 3. For a packaged booking, actor keeps/adds/omits NORMAL stops; the system injects school PICKUP/DROPOFF slots.<br>Step 4. The system saves the version (`POST /api/v1/bookings/{id}/versions`), computes deposit from expected total × percent, and transitions `PROPOSAL_CREATED` → `PROPOSAL_SENT`.<br>Step 5. Actor sees the SENT proposal; school (ONLINE) can respond (**UC-022**). |  |  |
| Alternative Flows | AF1. Invalid prices/itinerary — validation error; no version created.<br>AF2. Booking still `PENDING` — create-proposal auto-claims then sends.<br>AF3. Previous version was VOID after reject — new version number is incremented.<br>AF4. Actor cancels the form — no change. |  |  |
| Exceptions | E1. Actor is not the assigned Sales — `BKG_ACCESS_DENIED`.<br>E2. SENT version already exists — `BKG_PROPOSAL_ALREADY_ACTIVE`.<br>E3. Inactive activity/destination — `PKG_ACTIVITY_NOT_USABLE`.<br>E4. Manual NORMAL itinerary without a package — rejected (`BKG_PROPOSAL_MANUAL_ITINERARY_NOT_ALLOWED`). |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-BK-02, BR-BK-03, BR-08, BR-10, BR-117 |  |  |
| Other Information | Group: EP03 / WF1. UI: WebApp. Old ID: BKG-08. Vehicles/guides/trackers are planned later on the operation plan, not on the quotation. |  |  |
| Assumptions | Sales already owns the booking (auto-assign, claim, or offline create). |  |  |

---

### UC-028 Draft & upload contract

| UC ID and Name | UC-028 Draft & upload contract |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 10/09/2026 |
| Primary Actor | Sales Staff | Secondary Actors | Amazon S3 |
| Trigger | A proposal exists and Sales needs a contract document to print, sign, and store. |  |  |
| Description | Sales creates a contract draft from the ACTIVE template (HTML snapshot + placeholders), optionally edits/regenerates, exports DOCX for wet-ink signing, then uploads the signed PDF (≤ 10 MB) to object storage. Upload sets contract status `SIGNED` and clears any previous amount confirmation. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Actor has `CONTRACT_MANAGE` and owns the booking.<br>PRE-3. A booking version exists (normally SENT or ACCEPTED).<br>PRE-4. An ACTIVE contract template is published (**UC-031**), unless Sales pastes custom HTML (legacy).<br>PRE-5. No other active contract exists for this version (ADR-04). |  |  |
| Postconditions | POST-1. A Contract row exists with rendered HTML, template version, and variables.<br>POST-2. After upload: signed PDF stored in Amazon S3, `signedDocumentId` set, status `SIGNED`.<br>POST-3. Amount-confirmation fields are reset until Sales confirms (**UC-029**). |  |  |
| Normal Flow | Step 1. Sales Staff opens the contract workspace for the booking (`UploadContractPage`).<br>Step 2. The system creates a draft (`POST /api/v1/booking-versions/{id}/contracts`) by snapshotting the ACTIVE template and resolving placeholders (`ten_truong`, `tong_gia_tri`, …).<br>Step 3. Actor reviews HTML, may regenerate from the latest ACTIVE template, and exports DOCX (`GET /api/v1/contracts/{id}/export`) to print/sign with the school.<br>Step 4. Actor uploads the signed PDF (`PATCH /api/v1/contracts/{id}/signed-file`, multipart). The system validates PDF ≤ 10 MB (`BR-61`) and stores the file in Amazon S3.<br>Step 5. Contract becomes `SIGNED`; actor continues to confirm amounts / finalize (**UC-029**). |  |  |
| Alternative Flows | AF1. Invalid file type/size — rejected; contract stays unsigned.<br>AF2. Active contract already exists — `BKG_CONTRACT_ALREADY_ACTIVE`.<br>AF3. School Representative (ONLINE) may also attach the signed PDF when authorized.<br>AF4. Actor cancels before upload — draft may exist without a signed file. |  |  |
| Exceptions | E1. Unauthorized — system denies the request.<br>E2. Template missing / not ACTIVE — conflict.<br>E3. S3 or storage failure — system reports failure; no SIGNED status without a stored object. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-CT-01, BR-61, BR-12 |  |  |
| Other Information | Group: EP03 / WF1. UI: WebApp. Old ID: BKG-09. Secondary actor: Amazon S3. Standard product path is template snapshot + signed PDF (not OCR). |  |  |
| Assumptions | Wet-ink signing happens outside the system. OCR amount extraction is out of the current implemented path; Sales types confirmed amounts in **UC-029**. |  |  |

---

### UC-029 Submit contract for approval

| UC ID and Name | UC-029 Submit contract for approval |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 10/09/2026 |
| Primary Actor | Sales Staff | Secondary Actors | None |
| Trigger | Sales needs to finish the commercial contract: optional content review, confirm money, and confirm the tour. |  |  |
| Description | Two related Sales actions on a contract: (1) optional content `submit-review` with conditional routing; (2) after a signed PDF exists, confirm total/deposit amounts then `finalize`. Finalize confirms the booking, seeds an Operation Plan in `PENDING_PLANNING`, snapshots cancellation policy, and recognizes revenue. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Actor has `CONTRACT_MANAGE` and owns the booking.<br>PRE-3. For content review: contract status is `DRAFT`.<br>PRE-4. For finalize: contract is `SIGNED` with a stored PDF, and amounts have been confirmed. |  |  |
| Postconditions | POST-1. Content review: `PENDING_REVIEW` (needs TM) or auto `APPROVED_FOR_SIGNING`.<br>POST-2. Amounts confirmed: `confirmedTotalAmount` / deposit / currency stored.<br>POST-3. Finalize: booking `CONFIRMED`; Operation Plan ensured (`BR-30` / `BR-WF-01`); `revenueRecognizedAt` set. OFFLINE + still `PROPOSAL_SENT`: signed contract is school acceptance (`CONTRACT_SIGNED`) then confirm. |  |  |
| Normal Flow | Step 1. After signed PDF upload, Sales opens **Hoàn tất hợp đồng** (`/sales/contracts/{id}/submit`).<br>Step 2. Actor confirms total and deposit (`PATCH /api/v1/contracts/{id}/confirm-amounts`).<br>Step 3. Actor finalizes (`PATCH /api/v1/contracts/{id}/finalize`).<br>Step 4. The system transitions booking to `CONFIRMED` (OFFLINE may first accept the proposal), creates/seeds the operation plan (checkpoints, vehicles, boarding attendance, prep tasks), snapshots tour-cancellation policy, and recognizes revenue.<br>Step 5. Ops sees the plan in the unassigned queue (**UC-036**). |  |  |
| Alternative Flows | AF1. Optional content submit (`PATCH .../submit-review`): ONLINE and proposal total ≤ 100,000,000 VND → auto `APPROVED_FOR_SIGNING`; otherwise `PENDING_REVIEW` and TM is notified (**UC-030**).<br>AF2. Amounts missing — finalize blocked (`BKG_CONTRACT_AMOUNTS_REQUIRED`).<br>AF3. Idempotent finalize when booking is already `CONFIRMED` — plan ensure + revenue stamp only.<br>AF4. Actor cancels before finalize — SIGNED file remains; booking not confirmed. |  |  |
| Exceptions | E1. Unauthorized — system denies the request.<br>E2. Not SIGNED / no PDF — `BKG_CONTRACT_NOT_SIGNED`.<br>E3. Revenue already locked — amounts cannot be changed.<br>E4. Downstream/system failure — booking confirm is transactional; retry is idempotent if already `CONFIRMED`. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-CT-02, BR-CT-03, BR-CT-04, BR-30, BR-WF-01 |  |  |
| Other Information | Group: EP03 / WF1. UI: WebApp. Old ID: BKG-10. Review threshold: `booking.contract.review-threshold` default 100,000,000 VND. Standard UI path is confirm-amounts + finalize (content submit-review is legacy/API). |  |  |
| Assumptions | Signed PDF is already attached (**UC-028**). TM content review is only required on the routed `PENDING_REVIEW` path. |  |  |

---

### UC-030 Approve / reject contract

| UC ID and Name | UC-030 Approve / reject contract |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 10/09/2026 |
| Primary Actor | Tour Manager | Secondary Actors | None |
| Trigger | A contract was submitted for content review and routed to `PENDING_REVIEW`. |  |  |
| Description | Tour Manager reviews contract HTML before signing when policy requires it: OFFLINE channel, or proposal total above the review threshold. Approve allows signing (`APPROVED_FOR_SIGNING`); reject records a mandatory reason and stops that contract (Sales must draft a new one). ONLINE contracts under the threshold are auto-approved at submit and skip this UC. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Actor has `CONTRACT_APPROVE` (Tour Manager).<br>PRE-3. Contract status is `PENDING_REVIEW` (from **UC-029** submit-review).<br>PRE-4. A notification/in-app item was issued to TM when review was required. |  |  |
| Postconditions | POST-1. Approve: status `APPROVED_FOR_SIGNING`; Sales may print/sign/upload (**UC-028**).<br>POST-2. Reject: rejection reason stored; contract is no longer the active signable draft; Sales creates a new contract for the same version.<br>POST-3. Audit / notification updated. |  |  |
| Normal Flow | Step 1. Tour Manager opens a contract that is `PENDING_REVIEW` (notification or booking/contract view).<br>Step 2. The system shows the HTML snapshot, template version, channel, and proposal total.<br>Step 3. Actor approves content → `APPROVED_FOR_SIGNING`.<br>Step 4. Sales is notified and proceeds to export/sign/upload. |  |  |
| Alternative Flows | AF1. Actor rejects with a mandatory reason (`rejectContractSchema`) — contract not signable; Sales drafts again.<br>AF2. Auto-approve at submit (**UC-029** AF1) — this UC is skipped.<br>AF3. Current upload path allows attaching a signed PDF while still `DRAFT` / `PENDING_REVIEW` / `APPROVED_FOR_SIGNING` (TM click is not a hard gate on the shortened UI). |  |  |
| Exceptions | E1. Unauthorized — system denies the request.<br>E2. Contract not `PENDING_REVIEW` — conflict; no status change.<br>E3. Downstream/system failure — prior valid contract status is preserved. |  |  |
| Priority | High |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-CT-04 |  |  |
| Other Information | Group: EP03 / WF1. UI: WebApp. Old ID: BKG-11. Permission `CONTRACT_APPROVE`. Live TM screen in current WebApp is primarily **UC-031** (templates); content-review routing and TM notification remain in API (`submitReview` + `ContractReviewSubmittedEvent`). |  |  |
| Assumptions | High-value and OFFLINE contracts are the ones that need TM eyes. Signed-file attach may proceed from `PENDING_REVIEW` in the shortened upload path. |  |  |

---

### UC-031 Publish contract template (versioned)

| UC ID and Name | UC-031 Publish contract template (versioned) |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 10/09/2026 |
| Primary Actor | Tour Manager | Secondary Actors | None |
| Trigger | Tour Manager needs to publish a new legal HTML template for future contracts. |  |  |
| Description | TM edits the contract HTML (placeholders from a fixed catalog), optionally loads the canonical seeder draft, and publishes a new immutable version. The previous `ACTIVE` template is `RETIRED`. Existing contract snapshots are unchanged. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Actor has `CONTRACT_APPROVE`.<br>PRE-3. Template name and HTML content are non-empty.<br>PRE-4. All `{{placeholders}}` are in the known catalog (`ten_truong`, `tong_gia_tri`, `tom_tat_chinh_sach_huy`, …). |  |  |
| Postconditions | POST-1. A new ContractTemplate row exists with `status=ACTIVE` and incremented `version` (per name).<br>POST-2. The previously active template is `RETIRED`.<br>POST-3. Next **UC-028** draft uses this version. |  |  |
| Normal Flow | Step 1. Tour Manager opens **Mẫu hợp đồng** (`/tour-manager/contract-templates`).<br>Step 2. The system loads the ACTIVE template and version history (`GET /api/v1/contract-templates`, `/active`).<br>Step 3. Actor edits name/HTML; may load canonical draft (`GET /api/v1/contract-templates/canonical`) without overwriting ACTIVE until publish.<br>Step 4. Actor publishes (`POST /api/v1/contract-templates`). The system validates placeholders, retires the old ACTIVE row, and saves the new version. |  |  |
| Alternative Flows | AF1. Unknown placeholder — publish rejected; ACTIVE unchanged.<br>AF2. Actor reloads canonical text then discards — no DB write.<br>AF3. Empty name/content — client warning; no publish. |  |  |
| Exceptions | E1. Unauthorized — system denies the request.<br>E2. Validation failure — prior ACTIVE template remains in force.<br>E3. Downstream/system failure — no partial retire without a new ACTIVE row (same transaction). |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-CT-04 |  |  |
| Other Information | Group: EP03. UI: WebApp. Old ID: BKG-12. Templates are versioned and immutable after publish; contracts snapshot `templateVersion` at draft time. |  |  |
| Assumptions | Placeholder catalog is closed; company legal fields may still be environment-configured blanks. |  |  |

---

### UC-032 Request tour cancellation

| UC ID and Name | UC-032 Request tour cancellation |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 10/09/2026 |
| Primary Actor | School Representative / Sales Staff | Secondary Actors | None |
| Trigger | The school (or Sales on the school’s behalf) wants to cancel an accepted/confirmed tour. |  |  |
| Description | Actor requests cancellation of a booking in `ACCEPTED` or `CONFIRMED`. The system quotes policy (days-until-tour band, suggested refund) and stores a `REQUESTED` TourCancellation. Booking is **not** cancelled until TM executes (**UC-033**). Early commercial cancel (`PENDING` / `IN_CONSULTATION`) is a separate immediate `CANCEL` transition. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Actor is School Representative (ONLINE booking of that school) or Sales Staff / TM recording on behalf of the school.<br>PRE-3. Booking status is `ACCEPTED` or `CONFIRMED`.<br>PRE-4. No open `REQUESTED` or already `EXECUTED` cancellation exists. |  |  |
| Postconditions | POST-1. A TourCancellation row is `REQUESTED` with grounds, reason, policy snapshot, suggested refund, and requester metadata.<br>POST-2. Booking and operation plan statuses are unchanged until **UC-033**.<br>POST-3. TM sees the request in the open-request list. |  |  |
| Normal Flow | Step 1. Actor opens the cancellation panel on the booking and requests a quote (`GET /api/v1/bookings/{id}/tour-cancellation/quote`).<br>Step 2. The system computes days-until-tour and policy band from the snapshotted / current `TOUR_CANCELLATION` policy.<br>Step 3. Actor submits reason (and, if Sales/TM, `requestedBy` + `requestChannel`) via `POST /api/v1/bookings/{id}/tour-cancellation/request`.<br>Step 4. The system stores `REQUESTED` and notifies Tour Manager. |  |  |
| Alternative Flows | AF1. Early cancel before accept (`PATCH /api/v1/bookings/{id}/cancel` from `DRAFT`/`PENDING`/`IN_CONSULTATION`) — booking becomes `CANCELLED` immediately; no TM execute.<br>AF2. OFFLINE school representative cannot cancel on the portal — Sales/TM must record requester + channel.<br>AF3. Open request already exists — `BKG_TOUR_CANCEL_REQUEST_EXISTS`.<br>AF4. Actor cancels the form — no request row. |  |  |
| Exceptions | E1. Unauthorized or wrong channel — denied / `BKG_CHANNEL_INVALID`.<br>E2. Booking not in cancellable late status — conflict.<br>E3. Staff missing requester/channel — `BKG_CANCELLATION_REQUEST_REQUIRED`. |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-117 |  |  |
| Other Information | Group: EP03 / WF1. UI: WebApp. Old ID: BKG-13. Late cancel is request-then-approve; early cancel is immediate. |  |  |
| Assumptions | Cancellation policy was snapshotted onto the contract at finalize when available. |  |  |

---

### UC-033 Approve tour cancellation request

| UC ID and Name | UC-033 Approve tour cancellation request |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 10/09/2026 |
| Primary Actor | Tour Manager | Secondary Actors | None |
| Trigger | An open tour-cancellation request needs a TM decision, or TM cancels a confirmed tour directly. |  |  |
| Description | Tour Manager lists open requests, optionally rejects with a reason (booking stays active), or executes cancellation: booking → `CANCELLED`, operation plan cancelled if not in progress, contract `TERMINATED`, actual refund recorded (override note required if it differs from suggested). |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Actor is Tour Manager or Admin.<br>PRE-3. Booking is `ACCEPTED` or `CONFIRMED`.<br>PRE-4. Operation plan is not `IN_PROGRESS` or `COMPLETED`. |  |  |
| Postconditions | POST-1. Reject: request `REJECTED` with reason; booking unchanged.<br>POST-2. Execute: booking `CANCELLED` (`TOUR_CANCELLED`), plan cancelled when present, contract terminated, refund figures stored, revenue row remains closed-won with refund/retained display (**UC-034**). |  |  |
| Normal Flow | Step 1. Tour Manager opens **Yêu cầu hủy tour** (`TourCancellationRequestsPage`) via `GET /api/v1/tour-cancellations/requests`.<br>Step 2. Actor reviews quote, grounds, days-until-tour, and suggested refund.<br>Step 3. Actor executes (`POST /api/v1/bookings/{id}/tour-cancellation`) with reason, amounts, and optional actual refund.<br>Step 4. The system validates plan not started, writes `EXECUTED`, transitions booking, cancels the plan, and notifies stakeholders. |  |  |
| Alternative Flows | AF1. Reject (`POST .../tour-cancellation/reject`) with `rejectionReason` — request closed, booking continues.<br>AF2. Actual refund ≠ suggested — `overrideNote` is mandatory.<br>AF3. No prior school request — TM may still execute directly on an eligible booking. |  |  |
| Exceptions | E1. Unauthorized — denied.<br>E2. Plan already `IN_PROGRESS`/`COMPLETED` — `BKG_TOUR_CANCEL_PLAN_IN_PROGRESS`.<br>E3. Already executed — `BKG_TOUR_ALREADY_CANCELLED`.<br>E4. Missing reason / override note — validation error; no execute. |  |  |
| Priority | High |  |  |
| Frequency of Use | Occasional |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-117, BR-118 |  |  |
| Other Information | Group: EP03 / WF1. UI: WebApp. Old ID: BKG-14. Execute is the approve path; reject is the decline path. |  |  |
| Assumptions | TM is the only role that can move `ACCEPTED`/`CONFIRMED` to `CANCELLED`. |  |  |

---

### UC-034 View contract revenue

| UC ID and Name | UC-034 View contract revenue |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 10/09/2026 |
| Primary Actor | Sales Staff | Secondary Actors | None |
| Trigger | Sales Staff needs to see recognized contract revenue for owned tours. |  |  |
| Description | Read-only list of finalized contracts with `revenueRecognizedAt`. Sales sees only their portfolio; TM/Admin may see all. Cancelled-after-confirm rows stay `CLOSED_WON_CANCELLED` with refund/retained amounts. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Actor has `CONTRACT_MANAGE`, `CONTRACT_APPROVE`, or `BOOKING_VIEW`.<br>PRE-3. At least one contract has recognized revenue (after **UC-029** finalize). |  |  |
| Postconditions | POST-1. No write. Actor sees school name, tour date, confirmed total/deposit, currency, revenue kind, and optional refund/retained. |  |  |
| Normal Flow | Step 1. Sales Staff opens **Doanh thu hợp đồng** (`ContractRevenuePage`).<br>Step 2. The system loads `GET /api/v1/contracts/revenue` filtered to the Sales profile when the actor is Sales-only.<br>Step 3. Actor reviews TOUR vs CLOSED_WON_CANCELLED rows. |  |  |
| Alternative Flows | AF1. Empty portfolio — empty state.<br>AF2. TM/Admin opens the same API without Sales filter — full company list. |  |  |
| Exceptions | E1. Unauthorized — denied.<br>E2. Downstream/system failure — system reports failure and supports retry. |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-CT-03 |  |  |
| Other Information | Group: EP03. UI: WebApp. Old ID: BKG-15. Amounts come from Sales-confirmed figures, not OCR. |  |  |
| Assumptions | Revenue is recognized at contract finalize, not at proposal send. |  |  |

---

### UC-035 View sales workload

| UC ID and Name | UC-035 View sales workload |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 10/09/2026 |
| Primary Actor | Tour Manager | Secondary Actors | None |
| Trigger | Tour Manager needs to see each Sales Staff’s load and assignment history. |  |  |
| Description | TM views per-Sales receiving (`PENDING`), processing (`IN_CONSULTATION` / `PROPOSAL_SENT` / `ACCEPTED`), and history (`CONFIRMED` / `CANCELLED` / `COMPLETED`) counts, plus transfer history (auto-assign, decline, manager reassign). |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Actor is Tour Manager or Admin (`BOOKING_MANAGE` assign APIs).<br>PRE-3. Sales Staff profiles exist. |  |  |
| Postconditions | POST-1. No write. Actor sees workload cards, booking lists per Sales, and transfer history. |  |  |
| Normal Flow | Step 1. Tour Manager opens **Trạng thái sales** (`SalesWorkloadPage`).<br>Step 2. The system loads assignable Sales, all bookings, and `GET /api/v1/bookings/transfer-history`.<br>Step 3. Actor filters by Sales / keyword and inspects idle vs busy staff. |  |  |
| Alternative Flows | AF1. No Sales / no bookings — empty metrics.<br>AF2. Actor drills into a booking detail — navigation only; assignment/reassign is a related TM action, not required in this view UC. |  |  |
| Exceptions | E1. Non-TM calling transfer-history — `BKG_ACCESS_DENIED`.<br>E2. Downstream/system failure — system reports failure and supports retry. |  |  |
| Priority | Medium |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-02 |  |  |
| Other Information | Group: EP03. UI: WebApp. Old ID: BKG-16. Used to supervise round-robin auto-assign and declines. |  |  |
| Assumptions | “Receiving” on this screen is owned `PENDING` rows; unclaimed queue is visible on the Sales queue (**UC-025**). |  |  |

---

### UC-036 View operation plan queue

| UC ID and Name | UC-036 View operation plan queue |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 10/09/2026 |
| Primary Actor | Tour Operator Staff | Secondary Actors | None |
| Trigger | Operator needs to see plans waiting for a lead and plans already claimed by themselves. |  |  |
| Description | TOS lists operation plans: **Chưa nhận** (`unassigned=true`, typically `PENDING_PLANNING`) and **Của tôi** (`mine=true`). Claiming a plan is the start of **UC-037** (not a separate catalogue UC). |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Actor has `OPERATIONPLAN_VIEW` / `OPERATIONPLAN_MANAGE`.<br>PRE-3. Plans exist after contract finalize (**UC-029** / BR-30). |  |  |
| Postconditions | POST-1. View-only unless actor claims: then lead is set and status becomes `PLANNING` (**UC-037** start). |  |  |
| Normal Flow | Step 1. Tour Operator Staff opens the operation-plan queue (`OperationPlanQueuePage`).<br>Step 2. The system loads `GET /api/v1/operation-plans?unassigned=true` and `?mine=true`.<br>Step 3. Actor searches by school / tour / date / headcount and opens a plan workspace, or claims an unassigned plan. |  |  |
| Alternative Flows | AF1. Empty unassigned queue — empty state.<br>AF2. Claim succeeds — navigate to workspace (**UC-037**).<br>AF3. Claim race — `OPPLAN_ALREADY_CLAIMED`; list reloads.<br>AF4. TM/Admin `mine=true` without an operator profile — empty “Của tôi” list by design. |  |  |
| Exceptions | E1. Unauthorized — denied.<br>E2. Downstream/system failure — system reports failure and supports retry. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-OP-01, BR-30 |  |  |
| Other Information | Group: EP05 / WF2. UI: WebApp. Old ID: OPP-01. TM may also assign a lead without changing status (override, not this UC). |  |  |
| Assumptions | Plan is created automatically when the contract is finalized; staff do not create plans by hand. |  |  |

---

### UC-037 Prepare operation plan

| UC ID and Name | UC-037 Prepare operation plan |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 10/09/2026 |
| Primary Actor | Tour Operator Staff | Secondary Actors | None |
| Trigger | An unassigned plan exists after contract confirm, and Ops must make the trip executable. |  |  |
| Description | Complex workspace: claim the plan (`PENDING_PLANNING` → `PLANNING`), then prepare itinerary/checkpoints, seat the roster on vehicles, and complete included sub-use-cases **UC-038** (guides), **UC-039** (vehicles), **UC-040** (prep tasks), **UC-041** (insurance). Content is editable only while `PLANNING`. Submit-for-approval is **UC-042** (out of this file). |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Actor has `OPERATIONPLAN_MANAGE` and, after claim, is the lead (or TM/Admin override).<br>PRE-3. Plan exists in `PENDING_PLANNING` or already `PLANNING`.<br>PRE-4. Booking is `CONFIRMED`; itinerary/vehicles/attendance stops were seeded from the accepted proposal. |  |  |
| Postconditions | POST-1. Lead operator is set; status is `PLANNING` after claim.<br>POST-2. Checkpoints, vehicle seating, guides, prep tasks, and insurance progress are persisted.<br>POST-3. ONLINE school confirmation (**UC-023**) and roster lock remain available as gates before review/ready. |  |  |
| Normal Flow | Step 1. TOS claims the plan from the queue (`PATCH /api/v1/operation-plans/{id}/claim`) → `PLANNING`.<br>Step 2. Actor opens the workspace (`OperationPlanWorkspacePage`): progress hub, contract drawer, roster stats.<br>Step 3. Actor (or school) imports/adjusts roster; actor seats students and accompanying adults on vehicles.<br>Step 4. Actor includes **UC-038–UC-041**: assign guides per occupied vehicle, confirm/adjust vehicles, complete required prep tasks, upload insurance after roster lock.<br>Step 5. Actor checks coordinates/meals on seeded checkpoints (`ready-check`). Optional checklist items warn but do not block later submit.<br>Step 6. When school headcount is confirmed (ONLINE) or phone-attested (OFFLINE), actor may lock the roster. |  |  |
| Alternative Flows | AF1. Plan already claimed by another lead — cannot claim; TM may reassign lead without changing status.<br>AF2. Roster empty — cannot lock (`OPPLAN_ROSTER_EMPTY`).<br>AF3. ONLINE roster not school-confirmed — lock blocked (`BR-55`).<br>AF4. Actor leaves the workspace mid-edit — saved tab data remains; status stays `PLANNING`. |  |  |
| Exceptions | E1. Unauthorized / not lead — denied.<br>E2. Edit after READY without TM unlock policy — blocked (`BR-36`).<br>E3. Ready-check / resource conflict — clear gate codes; plan stays `PLANNING`. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-OP-01, BR-OP-02, BR-OP-03, BR-OP-04, BR-31, BR-32, BR-33, BR-55, BR-RS-03 |  |  |
| Other Information | Group: EP05 / WF2. UI: WebApp. Old ID: OPP-02. «include» UC-038, UC-039, UC-040, UC-041. Submit / TM approve / lock-to-READY are UC-042 / UC-043. |  |  |
| Assumptions | Checkpoints and empty vehicles are seeded at plan creation; Ops verifies rather than building the itinerary from scratch. |  |  |

---

### UC-038 Assign tour guide

| UC ID and Name | UC-038 Assign tour guide |  |  |
|---|---|---|---|
| Created By | AnhCPT | Date Created | 10/09/2026 |
| Primary Actor | Tour Operator Staff | Secondary Actors | None |
| Trigger | While preparing a plan, Ops must put an active tour guide on each vehicle that carries students. |  |  |
| Description | Included by **UC-037**. Ops searches the guide registry with busy/overlap flags (no dedicated availability screen), places a guide on a vehicle (registry guide or accompanying `TOUR_GUIDE` row), and enforces one-guide-per-vehicle-slot and no double-booking across vehicles of the same plan. On-the-road GPS later uses the guide’s phone on that vehicle. |  |  |
| Preconditions | PRE-1. The WebApp channel is available.<br>PRE-2. Actor is lead operator or TM/Admin (`OPERATIONPLAN_MANAGE` / `APPROVE`).<br>PRE-3. Plan is editable (`PLANNING`, not locked to READY unless TM override).<br>PRE-4. Vehicles exist (**UC-039**) and the guide is `ACTIVE` in the registry (or a valid accompanying tour-guide row). |  |  |
| Postconditions | POST-1. Vehicle has a primary tour-guide assignment; accompanying placement is synced.<br>POST-2. Ready-gate G11 (guide coverage) can pass when every student-carrying vehicle has a guide.<br>POST-3. If the plan is already READY, the assigned guide may be notified. |  |  |
| Normal Flow | Step 1. TOS opens the **Guide assignment** tab on the workspace.<br>Step 2. The system loads the assignment board (`GET /api/v1/operation-plans/{id}/guide-assignment-board`) and availability search (`GET .../tour-guide-availability?keyword&intent=SEARCH`) with statuses AVAILABLE / ASSIGNED / TIME_OVERLAP / IN_PROGRESS.<br>Step 3. Actor selects an ACTIVE guide and places them on a vehicle (`POST .../vehicles/{vehicleRowId}/guide-placement` or `PATCH .../guide`).<br>Step 4. The system rejects inactive guides, occupied slots, and the same guide on another vehicle of this plan; then saves the assignment. |  |  |
| Alternative Flows | AF1. Keyword filter / “available only” — search-only; no write.<br>AF2. Clear placement (`DELETE .../guide-placement`) — vehicle has no guide until reassigned.<br>AF3. Add a new registry guide from the tab — then place as in the normal flow (registry create is **UC-045**, used inline).<br>AF4. Actor cancels the picker — no assignment change. |  |  |
| Exceptions | E1. Inactive guide — `TGD_GUIDE_NOT_ACTIVE`.<br>E2. Guide already on another vehicle — conflict.<br>E3. Plan locked — edits blocked for non-TM.<br>E4. Resource-availability overlap with another in-progress/ready tour — validation error. |  |  |
| Priority | High |  |  |
| Frequency of Use | Frequent |  |  |
| Business Rules | BR-ID-01, BR-ID-02, BR-OP-04, BR-33 |  |  |
| Other Information | Group: EP05 / WF2. UI: WebApp. Old ID: OPP-03. Guide-availability search has no dedicated screen; it is this UC. Location tracking of the vehicle is **UC-061** (guide phone), not part of assignment. |  |  |
| Assumptions | At least one vehicle with students exists. Tracker devices are not assigned at proposal time; field location is the guide phone. |  |  |

---

## Traceability (code)

| UC | Primary UI | Primary API |
|----|------------|-------------|
| UC-020 | `CreateBookingRequestPage.jsx` | `POST /api/v1/bookings` |
| UC-021 | `BookingListPage.jsx` / school `BookingDetailPage.jsx` | `GET /api/v1/bookings`, `GET /api/v1/bookings/{id}` |
| UC-022 | `ProposalReviewPage.jsx` | `PATCH /api/v1/booking-versions/{id}/accept\|reject` |
| UC-023 | `ReviewOperationPlanPage.jsx` | `GET /api/v1/operation-plans/by-booking/{bookingId}`, `POST .../confirm-roster` |
| UC-024 | `PostTourFeedbackPanel.jsx`, mobile `parent_post_tour_feedback_page.dart` | `POST /api/v1/operation-plans/{id}/closing/feedback` |
| UC-025 | `BookingQueuePage.jsx` | `PATCH /api/v1/bookings/{id}/claim` |
| UC-026 | `CreateOfflineBookingPage.jsx` | `POST /api/v1/bookings` (channel `OFFLINE`) |
| UC-027 | `CreateProposalPage.jsx` | `POST /api/v1/bookings/{id}/versions` |
| UC-028 | `UploadContractPage.jsx` | `POST .../contracts`, `PATCH .../signed-file`, S3 |
| UC-029 | `SubmitApprovalPage.jsx` | `PATCH .../submit-review`, `.../confirm-amounts`, `.../finalize` |
| UC-030 | TM contract review (API + notification) | `submitReview` routing; `CONTRACT_APPROVE` |
| UC-031 | `ContractTemplatePage.jsx` | `POST /api/v1/contract-templates` |
| UC-032 | `TourCancellationPanel.jsx` | `POST /api/v1/bookings/{id}/tour-cancellation/request` |
| UC-033 | `TourCancellationRequestsPage.jsx` | `POST .../tour-cancellation`, `POST .../reject` |
| UC-034 | `ContractRevenuePage.jsx` | `GET /api/v1/contracts/revenue` |
| UC-035 | `SalesWorkloadPage.jsx` | `GET /api/v1/bookings`, `GET /api/v1/bookings/transfer-history` |
| UC-036 | `OperationPlanQueuePage.jsx` | `GET /api/v1/operation-plans` |
| UC-037 | `OperationPlanWorkspacePage.jsx` | `PATCH .../claim`, workspace sub-APIs |
| UC-038 | `GuideAssignmentTab.jsx` | `GET .../guide-assignment-board`, `GET .../tour-guide-availability`, vehicle guide APIs |
