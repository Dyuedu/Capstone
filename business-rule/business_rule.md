# Business Rules — VentourKids (KTBMS)

**Project:** VentourKids – Kids' Tour Booking and Monitoring System  
**Project Code:** KTBMS | **Group:** SEP490-G70  
**Version:** 2.0 | **Date:** 10/09/2026

**ID scheme:** keep the original sequential IDs (`BR-01` … `BR-118`) from the 26/06/2026 catalogue so existing ADRs, tests, and class diagrams still resolve. Wording is **reconciled with `05-Development`** (api / web / mobile). New product rules that never had an old ID are appended as `BR-119` … `BR-128`.

**Sources (old):** `02-Requirement/business_rule.md` @ `caa0a063` (MF01–MF08, 83 rules), `03-Design/class_diagram.md`, `03-Design/businessflow.md`, ADR-03 / ADR-04.  
**Sources (code):** `ventourkid-api` state machines, services, `application.yml`; web/mobile call sites.

---

## How to read Status

| Status | Meaning |
|--------|---------|
| **Active** | Rule is enforced in code essentially as originally written. |
| **Amended** | Same BR-ID; text below is the **implemented** rule (differs from the 26/06 SRS wording). |
| **Partial** | Core intent is in code; one or more original clauses are not. |
| **Retired** | Not implemented. Do not test or cite as current product behaviour. |

**Code** column names the primary class/config. Error codes are `AppException` codes.

---

## Table of Contents

1. [MF01 — Identity & Access Management](#mf01--identity--access-management)
2. [MF02 — Sales, Booking & Contract Management](#mf02--sales-booking--contract-management)
3. [MF03 — Student, Parent & School Management](#mf03--student-parent--school-management)
4. [MF04 — Document & Authorization Record Management](#mf04--document--authorization-record-management)
5. [MF05 — Tour Operations & Resource Management](#mf05--tour-operations--resource-management)
6. [MF06 — Attendance & Safety Management](#mf06--attendance--safety-management)
7. [MF07 — Tracking, Communication & Parent Visibility](#mf07--tracking-communication--parent-visibility)
8. [MF08 — Reporting, Governance & Platform Services](#mf08--reporting-governance--platform-services)
9. [Amendments added from code (BR-119+)](#amendments-added-from-code-br-119)
10. [State machines (normative)](#state-machines-normative)

---

## MF01 — Identity & Access Management

| BR-ID | Status | Business Rule (as implemented) | Code | Priority |
|-------|--------|--------------------------------|------|----------|
| BR-01 | **Amended** | Access is **permission-based**. Eight account roles exist: `ADMIN`, `SALES_STAFF`, `SCHOOL_REPRESENTATIVE`, `TOUR_MANAGER`, `TOUR_OPERATOR_STAFF`, `TEACHER`, `TOUR_GUIDE`, `PARENT`. No `OBSERVER`. Admin may change role–permission mappings. `HOMEROOM_TEACHER` is an accompanying-roster role, not an `AccountRole`. | `AccountRole`, `PermissionCatalog`, `RbacBootstrapRunner` | High |
| BR-02 | **Active** | A booking may be created only by an authenticated School Representative or Sales Staff. Guests cannot create bookings. | `BookingServiceImpl.create` → `BKG_ACCESS_DENIED` | High |
| BR-03 | **Amended** | Each actor sees records in their scope: School Rep by `schoolId` (profile fallback); Sales sees unclaimed `PENDING` queue **plus** owned bookings; TM/Admin/Operator see all bookings. | `BookingServiceImpl.findAll` | High |
| BR-04 | **Active** | Only tour packages with status `PUBLISHED` appear on public listing/detail and may be attached to a new booking. | `PublicTourPackageController`; `BookingServiceImpl.validateTourPackage` → `PKG_TOURPACKAGE_NOT_FOUND` | High |
| BR-05 | **Amended** | Roster import uses the approved spreadsheet. Required student identity fields are validated per row; invalid rows are rejected with row-level errors. Valid rows are kept even if student identifiers repeat. | `RosterImportService`, `FileUploadSecurityValidator` | High |
| BR-06 | **Active** | Same as BR-05 (template + field-level reject). | `RosterImportService` | High |
| BR-07 | **Amended** | Duplicate student identifiers in one file are **not** hard-blocked. Uploader may replace the active roster with a new file. Import is forbidden when booking is `CANCELLED` or `COMPLETED`. | `RosterImportService` | Medium |
| BR-14 | **Amended** | Accompanying teachers are invited/created in the tour roster (school or sales), not as a standalone “school supervisor account request” workflow. Parent accounts register themselves (OTP) or via invitation. | `ParentInvitationService`, roster accompanying APIs | High |
| BR-15 | **Partial** | A Teacher used on a tour must appear on that plan’s accompanying roster. There is no separate “must belong to one class before any assignment” gate at account create. | accompanying roster | Medium |
| BR-49 | **Amended** | Sales may view/update bookings they **own**. Unowned `PENDING` bookings are in a claim queue. ONLINE school-created bookings are **auto-assigned** (least-loaded active Sales, excluding decliners) then claimed to `IN_CONSULTATION`. If the pool is empty, the booking stays unclaimed `PENDING` for `PATCH .../claim`. Offline bookings are owned by the creating Sales (no queue). | `BookingAssignmentService`, `BookingServiceImpl.claim` → `BKG_ALREADY_CLAIMED` | High |
| BR-54 | **Active** | Public search/filter returns only published, usable packages. | `PublicTourPackageController.search` | High |
| BR-57 | **Partial** | Field Teacher/Guide access is scoped to the assigned operation plan / vehicle (trip field grant). Not a global “class-only” ACL on every medical field. | `tripFieldGrantService`, roster/attendance APIs | High |
| BR-65 | **Active** | Sensitive mutations write `AuditLog` with actor, timestamp, from/to status, reason, payload. Booking status changes **only** through `BookingStateMachineImpl`. | `AuditLog`, `BookingStateMachineImpl` | High |
| BR-69 | **Active** | Public homepage, published packages, blog, legal pages, public AI chat, school self-registration, and public consent token do not require a session. Protected APIs require JWT. | `SecurityConfig` `/api/v1/public/**`, `/api/v1/auth/**` | High |
| BR-109 | **Amended** | Access is a JWT; refresh cookie/session is rotated on refresh and revoked on logout. Idle/expiry is token TTL, not a separate “idle timeout” product setting. | `JwtTokenProvider`, `AuthService.refresh/logout` | High |

**Auth extras (no old ID):** login email or phone + password, account must be `ACTIVE`; inactive → `AUTH_ACCOUNT_INACTIVE`; bad credentials → `AUTH_INVALID_CREDENTIALS`; OTP 6 digits, TTL 300s, cooldown 60s, max 5 verifies (`OtpService`).

---

## MF02 — Sales, Booking & Contract Management

| BR-ID | Status | Business Rule (as implemented) | Code | Priority |
|-------|--------|--------------------------------|------|----------|
| BR-08 | **Active** | A proposal can be created only when booking is `PENDING` or `IN_CONSULTATION`. Creating from `PENDING` auto-CLAIMS then sends. | `BookingVersionServiceImpl.createProposal` | High |
| BR-09 | **Amended** | A proposal must include: student (and optional teacher/parent) counts, `pricePerStudent` > 0, `depositPercent` (0 < x ≤ 100), optional notes, itinerary with `startDatetime` on every slot. Deposit **amount** is computed server-side from expected total × percent. Vehicles/guides/trackers are **not** stored on the proposal. With a tour package, NORMAL stops are keep/add/omit against the package; PICKUP/DROPOFF school slots are injected. | `CreateProposalRequest`, `BookingVersionServiceImpl` | High |
| BR-10 | **Active** | At most one `SENT` booking version per booking. A later version is allowed only after the previous is `VOID` or `ACCEPTED` (accepted versions are immutable — BR-112). | `BKG_PROPOSAL_ALREADY_ACTIVE` | High |
| BR-11 | **Amended** | Contract **draft** (HTML snapshot of the ACTIVE template) may be created without a file. A signed **PDF ≤ 10 MB** must be attached (`SIGNED`) and amounts confirmed before **finalize** confirms the tour. | `ContractServiceImpl.createDraft` / `attachSignedFile` / `finalizeSignedContract`; S3 | High |
| BR-12 | **Amended** | Content review is **conditional**: `submitReview` on `DRAFT` → `PENDING_REVIEW` if channel is `OFFLINE` **or** proposal total > `booking.contract.review-threshold` (default **100,000,000 VND**); otherwise auto `APPROVED_FOR_SIGNING`. Signed PDF may still be attached from `DRAFT` / `PENDING_REVIEW` / `APPROVED_FOR_SIGNING`. Tour confirm (`finalize`) is performed by Sales (`CONTRACT_MANAGE`), not TM. | `ContractServiceImpl.submitReview` | High |
| BR-13 | **Amended** | Booking becomes `CONFIRMED` when Sales **finalizes** a `SIGNED` contract with confirmed amounts — not by a TM “confirm tour instance” click. OFFLINE + still `PROPOSAL_SENT`: signed contract **is** school acceptance (`decisionSource=CONTRACT_SIGNED`) then `TOUR_CONFIRMED`. Finalize seeds Operation Plan `PENDING_PLANNING` (idempotent). | `finalizeSignedContract`, `OperationPlanServiceImpl.ensureForConfirmedBooking` | High |
| BR-110 | **Active** | School reject (ONLINE) or Sales `record-rejection` (OFFLINE, reason required) sets version `VOID` and booking back to `IN_CONSULTATION`. | `BookingVersionServiceImpl.reject`; `BookingServiceImpl.recordRejection` | High |
| BR-112 | **Active** | An `ACCEPTED` version is immutable. Further commercial change requires a new version (only possible after VOID / before accept). | `accept()` comment BR-112 | High |
| BR-117 | **Amended** | Booking status progresses only through `BookingStateMachineImpl`. Happy path: `DRAFT` → `PENDING` → `IN_CONSULTATION` → `PROPOSAL_SENT` → `ACCEPTED` → `CONFIRMED` → `ONGOING` → `COMPLETED`. There are **no** booking statuses `CONTRACT_UPLOADED` / `CONTRACT_APPROVED` (those live on `contracts.status`). Early `CANCEL` from `DRAFT`/`PENDING`/`IN_CONSULTATION`; late cancel `TOUR_CANCELLED` from `ACCEPTED`/`CONFIRMED` (TM/Admin only). `ONGOING`/`COMPLETED` are SYSTEM cascades from the operation plan. Out-of-table transitions → `BKG_INVALID_STATUS_TRANSITION`. | `BookingStateMachineImpl.RULES` | High |
| BR-118 | **Active** | Every booking status change writes `AuditLog` (`BOOKING` / `STATUS_CHANGE`, from, to, actor, reason, payload) and publishes `BookingStatusChangedEvent`. Operation-plan transitions write `operation_plan_status_history`. | `BookingStateMachineImpl`, `OperationPlanStateMachineImpl` | Medium |
| BR-74 | **Retired** | No Invoice entity/API. Commercial money is proposal prices + Sales-confirmed contract amounts + recognized revenue list. | `Transaction` leftover comment; `listRecognizedRevenue` | — |
| BR-75 | **Partial** | Refund **suggestion** is computed on tour cancellation (policy bands). Actual refund is recorded on execute (override note if ≠ suggested). No general payment-method ledger. | `TourCancellationPolicyCalculator`, `TourCancellationService.execute` | Medium |

---

## MF03 — Student, Parent & School Management

| BR-ID | Status | Business Rule (as implemented) | Code | Priority |
|-------|--------|--------------------------------|------|----------|
| BR-16 | **Amended** | Parent–child link uses verified roster identifiers and/or trip OTP / face-link (threshold default 0.80, ambiguous gap 0.03). | `ParentChildService` | High |
| BR-17 | **Amended** | A parent may link multiple children. A student may have at most **4** active parent/guardian links (`MAX_ACTIVE_PARENTS_PER_STUDENT`), not 2. | `ParentChildService`, `ParentInvitationService` → `PAR-004` | High |
| BR-18 | **Active** | Link must match an existing roster student; unmatched attempts are rejected. | `ParentChildService` | High |
| BR-19 | **Amended** | In a tour context the student belongs to one booking/plan roster (school snapshot on the booking). Class is a roster field, not a separate global enrolment service. | `BookingRosterStudent` | High |
| BR-20 | **Partial** | Medical/allergy notes on roster students are visible to authorized ops/field roles on the plan. Post-tour access follows retention/anonymize. | roster + `MealAllergyReadyGate` | High |
| BR-21 | **Partial** | Medical notes may be updated on roster students **before roster lock**. Parent medical upsert exists on parent APIs. | `BR-RS-02` equivalent in roster services | High |
| BR-22 | **Active** | Health data is treated as sensitive; permission + plan scope apply. | roster / field grants | High |

---

## MF04 — Document & Authorization Record Management

| BR-ID | Status | Business Rule (as implemented) | Code | Priority |
|-------|--------|--------------------------------|------|----------|
| BR-23 | **Amended** | Participation / GPS / media / livestream **mandatory tour terms** plus optional **FACE_ATTENDANCE** are collected in-app (logged-in parent) or via a **public consent token** (no account required, submit-once). Paper school packs are outside the system. | `ParentConsentInvitationService`, `ParentConsentController` | High |
| BR-24 | **Amended** | Face-attendance consent is decided by the **parent/guardian** (grant/decline, editable/revocable in-app; token submit-once). School/ops **dispatch** the consent package after roster lock and set a deadline. | `FaceConsentDeadlineService`; consent APIs | High |
| BR-25 | **Amended** | Face **enrolment** (server InsightFace, multi-angle) and face **attendance** (on-device ONNX → vector match) require FACE consent granted (or policy after deadline — see BR-125). | `FaceVectorService`, `ConsentGateService` | High |
| BR-26 | **Partial** | Media is not parent-visible until **moderation** (`PENDING_REVIEW` → approved). Moderator needs `MEDIA_MODERATE`. Per-student media authorization is expressed via mandatory tour terms + moderation, not a separate school checkbox entity. | `TourMediaService.moderate` → `MED-011`/`MED-012` | High |
| BR-27 | **Partial** | Livestream is not a standalone LiveKit watch UC in the current catalogue. Plan items may store `livestream_config`; attendance/livestream actions are locked to the vehicle’s **current** checkpoint. | `OperationPlanItem.livestreamConfig`, `CheckpointProgressService` | Medium |
| BR-28 | **Retired** | No individual student GPS-tracker registry or TM-approval assignment of a wearable to a child. Location is the **tour guide’s phone** on the vehicle (BR-126). | USE-CASE-LIST; `OperationVehicle` comment | — |
| BR-29 | **Partial** | Consent/authorization events are stored with actor/time. In-app FACE consent can be edited/revoked; public token is submit-once. | consent services | Medium |
| BR-61 | **Amended** | Uploaded files (signed contracts, media, incident evidence, insurance, face samples) go to **Amazon S3** via document/media storage services — not as BLOBs in PostgreSQL. (Cloudinary is not the current store.) | `AwsS3ContractStorageService`, `MediaStorageService`, insurance S3 | High |
| BR-62 | **Active** | Face enrolment images must pass detection/quality (InsightFace enrol path). Low quality is rejected. | `FaceVectorService` / InsightFace enrol | High |

---

## MF05 — Tour Operations & Resource Management

| BR-ID | Status | Business Rule (as implemented) | Code | Priority |
|-------|--------|--------------------------------|------|----------|
| BR-30 | **Active** | Operation Plan is created only for a `CONFIRMED` booking (`ensureForConfirmedBooking`, idempotent). Status starts `PENDING_PLANNING`. Checkpoints, empty vehicles, boarding attendance, prep tasks are seeded from the accepted proposal itinerary. | `OperationPlanServiceImpl.ensureForConfirmedBooking` | High |
| BR-31 | **Amended** | Submit for TM review (`PLANNING` → `IN_REVIEW`) requires ready-check **for review**: roster confirmed **and** locked (`G11-roster`), students seated (`G11-group`), vehicles + capacity (`G11-vehicle`), required prep tasks (`G-PREP`), guide coverage (`G11-guide`), coordinates (`G-COORD` if enabled), insurance **uploaded** (`G16` submit), meals (`G17` if enabled), execution items, consent gate (`G-CONSENT`). Optional prep tasks **warn only**. Insurance **verified** is required at LOCK/READY, not at submit. | `OperationPlanReadyValidator`, `submitForReview` → `OPPLAN_REVIEW_PRECONDITION_FAILED` | High |
| BR-32 | **Amended** | Vehicle `seat_capacity` must cover assigned **students + accompanying adults**. Checked at ready-check, not at vehicle row create. | `OperationPlanReadyValidator` G11-vehicle | High |
| BR-33 | **Active** | Guide must be `ACTIVE`; not already on another vehicle of this plan; availability search flags `AVAILABLE` / `ASSIGNED` / `TIME_OVERLAP` / `IN_PROGRESS`. Resource service validates overlap with other plans. | `OperationVehicleServiceImpl.assignGuide` / `placeGuide`; `TourGuideAvailabilityService` | High |
| BR-34 | **Retired** | No standalone GPS device registry / QR device master data. | — | — |
| BR-35 | **Retired** | Replaced by one **guide phone** per vehicle as the location source (BR-126). | — | — |
| BR-36 | **Partial** | Plan content is editable in `PLANNING`. After `READY`, lead/operator edits are blocked unless TM/Admin override. There is no generic “temporary unlock” API documented as a first-class UC. | `requireNotLocked` on vehicle/checkpoint services | High |
| BR-37 | **Active** | TM (`OPERATIONPLAN_APPROVE`) reviews `IN_REVIEW`: approve → `APPROVED` (resources re-validated; pending insurance → `VERIFIED`); return → `PLANNING` with note. | `OperationPlanServiceImpl.review` | High |
| BR-55 | **Amended** | **ONLINE:** School Representative must `confirm-roster` before Ops can lock. **OFFLINE / unmanaged:** Ops lock with `schoolConfirmedViaPhone=true` (phone proxy). Cannot lock an empty student roster. | `confirmRoster`, `lockRoster` → `OPPLAN_ROSTER_NOT_CONFIRMED_BY_SCHOOL` / `OPPLAN_ROSTER_PHONE_ATTESTATION_REQUIRED` / `OPPLAN_ROSTER_EMPTY` | High |
| BR-100 | **Amended** | Checkpoints are seeded in itinerary order (`sort_order`). Staff verify times/coordinates; there is no separate “itinerary lock”. | seed + `CreateCheckpointRequest` | Medium |
| BR-105 | **Amended** | Closing report generate/export is allowed on the closing checklist after tour complete gates. Not a separate “all sessions CLOSED” SQL predicate as the only rule — closing service owns the gates. | `TourClosingService.generateReport` | High |
| BR-107 | **Amended** | Post-tour feedback (rating 1–5, comment ≤ 2000) may be submitted by `SCHOOL_REPRESENTATIVE`, `PARENT`, `TEACHER` after plan `COMPLETED`. Same role updates the existing entry. Role is taken from JWT. | `TourClosingController.submitFeedback` | Medium |

**Lead assignment:** Operator **self-claim** moves `PENDING_PLANNING` → `PLANNING`. TM `assignLead` changes lead **without** changing status. COMPLETED/CANCELLED freeze lead. (`OperationPlanServiceImpl.claim` / `assignLead`)

---

## MF06 — Attendance & Safety Management

| BR-ID | Status | Business Rule (as implemented) | Code | Priority |
|-------|--------|--------------------------------|------|----------|
| BR-38 | **Active** | Attendance sessions are scoped to the operation plan / vehicle / checkpoint. Actions on a completed stop are blocked. | `AttendanceSessionService`, `CheckpointProgressService` | High |
| BR-39 | **Amended** | Face attendance computes the embedding **on-device** (bundled ONNX). Backend matches vectors (`/v1/face/attendance/captures`). Staff still confirm/override. InsightFace **service** is enrol-only (UC-050). | mobile model + `FaceVectorController` | High |
| BR-40 | **Active** | Face attendance requires FACE consent (gate) and an enrolled vector. | `ConsentGateService` | High |
| BR-41 | **Active** | Manual / override marks require authorized field role and a reason; audited. | attendance mark APIs | High |
| BR-42 | **Active** | Sessions are opened then closed; closed sessions do not accept new captures without reopen policy (not in default product). | `AttendanceSessionService` | High |
| BR-43 | **Amended** | Missing-student (`LOST_STUDENT` / dedicated missing API) notifies TM/ops; snapshot may attach last **guide-phone** / vehicle context, not a student wearable. Auto-escalate uses incident severity timer (BR-102). | `IncidentServiceImpl`, `MissingStudentEscalatedEvent` | High |
| BR-44 | **Amended** | Incident create requires type (`MEDICAL`, `BEHAVIORAL`, `INJURY`, `LOST_STUDENT`, `DELAY`, `PROPERTY_DAMAGE`, `OTHER`), severity (`LOW`/`MEDIUM`/`HIGH`/`CRITICAL`), time/location/description, reporter. Evidence is optional (S3). `LOST_STUDENT` is the emergency type. Type validation is enforced in `IncidentServiceImpl`. | `IncidentType`, `CreateIncidentRequest` | High |
| BR-45 | **Amended** | Lifecycle: `OPEN` → `ACKNOWLEDGED` → `ESCALATED` → `RESOLVED` → `CLOSED` (low severity may resolve directly). TM/Ops acknowledge; unacknowledged CRITICAL/lost paths re-notify. | `IncidentStatus` | High |
| BR-46 | **Active** | `RESOLVED` requires TM/authorized ops resolution note; records are not deleted. | `IncidentService` resolve | High |
| BR-84 | **Partial** | Allergy/medical visibility for field roles during the tour; retention job anonymizes roster after configured days. | `MealAllergyReadyGate`, `RosterRetentionService` | High |
| BR-101 | **Active** | `CRITICAL` severity is reserved for `LOST_STUDENT` and auto-escalated incidents. | `IncidentSeverity` javadoc | High |
| BR-102 | **Active** | Severity may increase over the lifecycle; decrease only if TM revises with a documented reason. Unacknowledged incidents can auto-escalate. | `IncidentSeverity`, escalation job/listener | High |

---

## MF07 — Tracking, Communication & Parent Visibility

| BR-ID | Status | Business Rule (as implemented) | Code | Priority |
|-------|--------|--------------------------------|------|----------|
| BR-47 | **Amended** | Default (and only) live location layer is the **tour guide phone** assigned to the vehicle. Individual student trackers are out of scope. | `TelemetryIngestRequest`, tracking staff APIs | High |
| BR-48 | **Retired** | No QR spare-device replacement entity. Field “replacement” of location source is re-assigning the guide on the vehicle. | — | — |
| BR-50 | **Amended** | Real-time map is for Tour Operator Staff / Tour Manager (Map4D). Parents do not receive raw GPS. | tracking web pages; Map4D | High |
| BR-51 | **Retired** | Individual tracker visibility — no such entity. | — | — |
| BR-52 | **Amended** | Guide telemetry ingest includes plan id, lat/lng, accuracy, battery, `recordedAt`, event type. HMAC device-payload validation from the old SRS is **not** implemented on `TelemetryIngestRequest`. | `TelemetryIngestRequest` | High |
| BR-53 | **Partial** | In-app notifications + SSE; mobile FCM best-effort. CRITICAL incidents notify TM/stakeholders. No guaranteed SMS fallback in code. | `FcmPushService`, notification listeners | High |
| BR-58 | **Amended** | Media starts `PENDING_REVIEW`; parents see it only after `MEDIA_MODERATE`. Moderator is staff with that permission (typically Admin/ops — not “any guide”). | `TourMediaService` | High |
| BR-59 | **Partial** | No parent-started LiveKit session UC. Checkpoint rules can block stop-level livestream/attendance after the stop is completed. | `CheckpointProgressService` | Medium |
| BR-60 | **Partial** | Retention policies exist for roster/media categories; livestream replay as a productized LiveKit recording store is not a current UC. | `retention.*` in `application.yml` | Medium |

---

## MF08 — Reporting, Governance & Platform Services

| BR-ID | Status | Business Rule (as implemented) | Code | Priority |
|-------|--------|--------------------------------|------|----------|
| BR-63 | **Active** | AI answers use role-isolated tools and knowledge chunks; must not leak other roles’ data. | `AiChatRoleService`, `AiChatIntentService` | High |
| BR-64 | **Partial** | Assistant is instructed to stay in-domain and defer when it cannot answer; not a separate “confidence score” API field. | AI prompts | Medium |
| BR-66 | **Active** | Audit log rows are append-only in normal operations. | `AuditLog` | High |
| BR-67 | **Amended** | Mobile supports offline attendance capture and sync (`/offline/sync` envelope, idempotency keys). Incident create / checkpoint complete may be included in the offline command set. Tracker QR replacement is retired (BR-48). | offline sync + attendance | High |
| BR-68 | **Amended** | Admin configures retention. Roster default **30 days**, cleanup mode `ANONYMIZE`. Scheduler retention job exists in code but is **excluded from the UCD**. | `application.yml` `retention.*`, `RosterRetentionService` | High |
| BR-70 | **Partial** | Account anonymization request + admin approval exists on identity APIs. Roster anonymize is retention-driven, not parent-erasure-driven. | identity anonymization; roster retention | High |
| BR-71 | **Amended** | System policies (JSON, e.g. `TOUR_CANCELLATION`) and RBAC are Admin-scoped. TM publishes contract templates (`CONTRACT_APPROVE`) but does not own all policy codes. | `SystemPolicyJsonService`, `ContractTemplateService` | High |
| BR-72 | **Partial** | After complete, live tracking/attendance stop; parent sees media/history within retention. | closing + media ACL | Medium |
| BR-73 | **Amended** | Closing checklist consolidates attendance, incidents, feedback, settlement/report export. Tracker-assignment summary is not applicable. | `TourClosingService` | High |

---

## Amendments added from code (BR-119+)

These had no stable ID in the 26/06 catalogue.

| BR-ID | Status | Business Rule | Code | Priority |
|-------|--------|---------------|------|----------|
| BR-119 | **Active** | Booking `channel` is `ONLINE` (school portal) or `OFFLINE` (Sales creates on behalf of a managed school contact). OFFLINE: school cannot accept/reject/cancel/confirm-roster on the portal. | `BookingChannel`, `BookingServiceImpl.create` | High |
| BR-120 | **Active** | ONLINE school submit: auto-assign least-loaded `ACTIVE` Sales (exclude `declinedBySalesIds`), then CLAIM. Sales decline reassigns to the next eligible. TM may `reassign` with a mandatory reason. | `BookingAssignmentService` | High |
| BR-121 | **Active** | After signed PDF, Sales must `confirm-amounts` (`confirmedTotalAmount`, deposit, currency). Amounts cannot change after `revenueRecognizedAt`. Finalize requires this confirmation. | `confirmAmounts` → `BKG_CONTRACT_AMOUNTS_REQUIRED` | High |
| BR-122 | **Active** | Contract content auto-approve vs TM `PENDING_REVIEW` uses threshold default 100,000,000 VND **or** OFFLINE channel. | `booking.contract.review-threshold` | High |
| BR-123 | **Active** | Late cancel: request (`ACCEPTED`/`CONFIRMED`) → TM reject **or** execute. Cannot execute if plan is `IN_PROGRESS`/`COMPLETED`. One open `REQUESTED` per booking. Policy bands: `FULL_REFUND` (operator fault / force majeure); else by days-until-tour `GTE14` / `D7_13` / `D3_6` / `LT3`. Refund is quoted, not auto-paid. | `TourCancellationService` | High |
| BR-124 | **Active** | Public consent token: open + optional OTP send; submit requires `acceptedMandatoryTerms=true`. Current submit path does **not** re-verify OTP (`CNS-PUB-03` asymmetry). | `ParentConsentController` | High |
| BR-125 | **Active** | Unanswered FACE consent auto-declines after the dispatched deadline. | `FaceConsentDeadlineService` | High |
| BR-126 | **Active** | Vehicle location = GPS from the assigned tour guide’s phone. Search-missing map is a reference map (checkpoints, reporter, last guide fix), not student GPS. | tracking ingest; UC-066 note | High |
| BR-127 | **Active** | Only **claim** moves a plan `PENDING_PLANNING` → `PLANNING`. TM assigning a lead does not change status. | `OperationPlanServiceImpl.claim` / `assignLead` | High |
| BR-128 | **Active** | Revenue is recognized at contract finalize (`revenueRecognizedAt`). Sales list is portfolio-filtered. Cancelled-after-confirm rows stay closed-won with refund/retained display. | `listRecognizedRevenue` | Medium |

---

## State machines (normative)

### Booking (`BookingStateMachineImpl`)

| From | Event | To | Roles |
|------|-------|----|-------|
| DRAFT | SUBMIT | PENDING | SCHOOL_REPRESENTATIVE, SALES_STAFF |
| PENDING | CLAIM | IN_CONSULTATION | SALES_STAFF, TOUR_MANAGER, ADMIN, SYSTEM |
| IN_CONSULTATION | PROPOSAL_CREATED | PROPOSAL_SENT | SALES_STAFF |
| PROPOSAL_SENT | PROPOSAL_ACCEPTED | ACCEPTED | SCHOOL_REPRESENTATIVE, SALES_STAFF |
| PROPOSAL_SENT | PROPOSAL_REJECTED | IN_CONSULTATION | SCHOOL_REPRESENTATIVE, SALES_STAFF |
| PROPOSAL_SENT | PROPOSAL_EXPIRED | IN_CONSULTATION | SYSTEM |
| ACCEPTED | TOUR_CONFIRMED | CONFIRMED | SALES_STAFF |
| CONFIRMED | TOUR_STARTED | ONGOING | SYSTEM |
| ONGOING | TOUR_COMPLETED | COMPLETED | SYSTEM |
| DRAFT / PENDING / IN_CONSULTATION | CANCEL | CANCELLED | SCHOOL_REPRESENTATIVE, SALES_STAFF, TOUR_MANAGER |
| ACCEPTED / CONFIRMED | TOUR_CANCELLED | CANCELLED | TOUR_MANAGER, ADMIN |

`contracts.status` (separate): `DRAFT` → `PENDING_REVIEW` \| `APPROVED_FOR_SIGNING` → `SIGNED` → (finalize booking + revenue). `TERMINATED` after executed cancellation.

### Operation plan (`OperationPlanStateMachineImpl`)

| From | Event | To |
|------|-------|----|
| PENDING_PLANNING | CLAIM | PLANNING |
| PLANNING | SUBMIT | IN_REVIEW |
| IN_REVIEW | RETURN | PLANNING |
| IN_REVIEW | APPROVE | APPROVED |
| APPROVED | LOCK | READY |
| READY | START | IN_PROGRESS |
| IN_PROGRESS | COMPLETE | COMPLETED |
| PENDING_PLANNING … READY | CANCEL | CANCELLED |

No `CANCEL` from `IN_PROGRESS` or `COMPLETED`. Booking `ONGOING`/`COMPLETED` are SYSTEM side-effects of START/COMPLETE.

---

## Config defaults (`application.yml`)

| Key | Default |
|-----|---------|
| `booking.contract.review-threshold` | 100000000 (VND) |
| `OTP_TTL_SECONDS` | 300 |
| `ROSTER_RETENTION_DAYS` | 30 |
| `ROSTER_RETENTION_CLEANUP_MODE` | ANONYMIZE |
| Face parent-link threshold | 0.80 |
| Max active parents per student | 4 |
| Signed contract file | PDF, ≤ 10 MB |

---

## Summary

| Module | Active | Amended | Partial | Retired | New (119+) |
|--------|:------:|:-------:|:-------:|:-------:|:----------:|
| MF01 Identity | 4 | 8 | 2 | 0 | — |
| MF02 Booking/Contract | 5 | 6 | 1 | 1 | — |
| MF03 Student/Parent | 2 | 4 | 2 | 0 | — |
| MF04 Consent/Docs | 2 | 5 | 3 | 1 | — |
| MF05 Operations | 4 | 6 | 1 | 2 | — |
| MF06 Attendance/Safety | 8 | 3 | 1 | 0 | — |
| MF07 Tracking/Media | 1 | 5 | 3 | 2 | — |
| MF08 Governance | 3 | 4 | 4 | 0 | — |
| BR-119 … BR-128 | 10 | — | — | — | 10 |

Old catalogue had **83** IDs (plus later citations BR-101/102). This file **keeps those IDs**, marks retired/amended against code, and adds **10** implementation rules that the old SRS never numbered.

---

*Generated 10/09/2026 from old `business_rule.md` (26/06/2026) + `05-Development` (api/web/mobile). When business logic changes, update this file in the same change.*
