# Main Workflow (SRS §2.6) — WF1–WF5 Swimlanes

Source: `03-Design/KTBMS_SDD_Main_Workflows_WF1-WF5.md`.

Diagram conventions:
- PlantUML **activity swimlanes** (not sequence)
- **Actor header row** on top of each lane
- Outer **top and bottom borders** around the swimlane frame
- Steps are **numbered** in the diagram
- A step description table follows each diagram
## Overview

```plantuml
@startuml
title KTBMS - End-to-End Main Workflow
left to right direction
skinparam shadowing false
skinparam rectangle {
  BackgroundColor #E8E8E8
  BorderColor #000000
  BorderThickness 1.5
}
rectangle "WF1\nBooking, Proposal\n& Contract Upload" as WF1
rectangle "WF2\nPre-tour Preparation" as WF2
rectangle "WF3\nTour Operation\n& Attendance" as WF3
rectangle "WF4\nSafety Monitoring\n& Incident Management" as WF4
rectangle "WF5\nTour Closing\n& Evaluation" as WF5
WF1 --> WF2
WF2 --> WF3
WF3 --> WF4
WF4 --> WF5
@enduml
```

### Handoff markers

| From → To | Trigger | Related BR / UC |
|---|---|---|
| WF1 → WF2 | Contract finalized → Booking **CONFIRMED** → OperationPlan **PENDING_PLANNING** | BR-CT-03, BR-WF-01; UC-23 |
| WF2 → WF3 | OperationPlan **lockToReady** → **READY** | BR-OP-01, BR-WF-02; UC-35 |
| WF3 → WF4 | Tour **IN_PROGRESS**; telemetry/incidents concurrent | BR-WF-03; UC-36, UC-54+ |
| WF4 → WF5 | Closing checklist / completeTour → **COMPLETED** | BR-CL-01, BR-WF-04; UC-70 |

---

## WF1 — Booking, Proposal & Contract Upload

**Epics:** EP03.  
**Scope (SDD):** School booking ONLINE/OFFLINE → Sales claim & proposal → School accept/reject → Contract upload/OCR/TM review → finalize CONFIRMED → seed OperationPlan.

```plantuml
@startuml
title WF1 - Booking, Proposal & Contract Upload (Detailed)
skinparam shadowing false
skinparam defaultFontName Arial
skinparam activity {
  BackgroundColor #FFFFFF
  BorderColor #222222
  FontSize 11
  FontName Arial
}
skinparam arrow {
  Color #222222
  Thickness 1.25
}
skinparam swimlane {
  BorderThickness 2.5
  BorderColor #000000
  TitleFontStyle bold
  TitleFontSize 12
}
skinparam ActivityDiamondBackgroundColor #FFFFFF
skinparam ActivityDiamondBorderColor #222222
|#BDD7EE|School Rep|
start
:1. Create booking request\n(ONLINE);
note right
  Offline path: Sales creates
  booking on behalf of school
end note
|#FFE699|Sales Staff|
:2. Claim booking from queue;
label proposal_loop
:3. Create / revise proposal version;
:4. Send proposal to school;
|#BDD7EE|School Rep|
:5. Review proposal details;
if (6. Accept proposal?) then (no)
  :7. Reject / request changes;
  |#FFE699|Sales Staff|
  goto proposal_loop
else (yes)
  |#FFE699|Sales Staff|
  :8. Create contract draft;
  :9. Upload signed & sealed PDF;
  :10. Extract amounts (OCR);
  :11. Confirm contract amounts;
  :12. Submit contract for review;
  |#FFF2CC|Tour Manager|
  if (13. Contract approved?) then (no)
    :14. Return contract for correction;
    |#FFE699|Sales Staff|
    :9. Upload signed & sealed PDF;
    :10. Extract amounts (OCR);
    :11. Confirm contract amounts;
    :12. Submit contract for review;
    |#FFF2CC|Tour Manager|
  else (yes)
  endif
  |#FFE699|Sales Staff|
  :15. Finalize contract;
  |#F8CBAD|System|
  :16. Set booking CONFIRMED;
  :17. Seed OperationPlan\n(PENDING_PLANNING);
  stop
endif
@enduml
```

| Step No | Step Name | Detailed Description | Role | Note |
|---|---|---|---|---|
| 1 | Create booking request | School creates ONLINE booking (package, dates, capacity, requirements). Sales may create OFFLINE booking for the school. | School Rep / Sales | UC-13; channel ONLINE/OFFLINE |
| 2 | Claim booking from queue | Sales claims the pending booking before preparing a proposal. | Sales Staff | UC-14 |
| 3 | Create / revise proposal version | Sales builds or revises a booking version/quotation. | Sales Staff | UC-17; loop after reject |
| 4 | Send proposal to school | Proposal version is sent for school review. | Sales Staff | UC-17 status PROPOSAL_SENT |
| 5 | Review proposal details | School reviews itinerary, cost, capacity and conditions. | School Rep | UC-18/UC-02.19 |
| 6 | Accept proposal? | Decision gate: accept or reject/request changes. | School Rep | Branch |
| 7 | Reject / request changes | School rejects version or records rejection reason; returns to proposal revision. | School Rep | UC-19, UC-93 |
| 8 | Create contract draft | Sales creates contract linked to accepted booking version. | Sales Staff | UC-20 |
| 9 | Upload signed & sealed PDF | Sales uploads signed contract document. | Sales Staff | UC-21 |
| 10 | Extract amounts (OCR) | System/OCR extracts total/deposit amounts from the signed file. | Sales Staff / System | UC-22 VietOCR |
| 11 | Confirm contract amounts | Sales confirms or corrects OCR amounts. | Sales Staff | UC-91 |
| 12 | Submit contract for review | Contract is submitted to Tour Manager review queue. | Sales Staff | UC-92 |
| 13 | Contract approved? | Tour Manager approves for finalize or returns for correction. | Tour Manager | Branch |
| 14 | Return contract for correction | TM rejects/returns; sales re-uploads and resubmits. | Tour Manager | Correction loop |
| 15 | Finalize contract | Sales finalizes approved signed contract. | Sales Staff | UC-23 |
| 16 | Set booking CONFIRMED | System confirms booking after finalize. | System | BR-CT-03, BR-WF-01 |
| 17 | Seed OperationPlan | System creates OperationPlan in PENDING_PLANNING (handoff WF1→WF2). | System | BR-WF-01 |

---

## WF2 — Pre-tour Preparation

**Epics:** EP04, EP05, EP06.  
**Scope (SDD):** Roster, consent/invitation, resource assignment, insurance/prep, review, lock READY.

```plantuml
@startuml
title WF2 - Pre-tour Preparation (Detailed)
skinparam shadowing false
skinparam defaultFontName Arial
skinparam activity {
  BackgroundColor #FFFFFF
  BorderColor #222222
  FontSize 11
  FontName Arial
}
skinparam arrow {
  Color #222222
  Thickness 1.25
}
skinparam swimlane {
  BorderThickness 2.5
  BorderColor #000000
  TitleFontStyle bold
  TitleFontSize 12
}
skinparam ActivityDiamondBackgroundColor #FFFFFF
skinparam ActivityDiamondBorderColor #222222
|#C6EFCE|Tour Operator|
start
:1. Claim / assign operation plan;
:2. Import roster spreadsheet;
:3. Add/update students & medical notes;
:4. Manage accompanying staff;
:5. Confirm / lock roster;
:6. Assign students to vehicles;
:7. Assign tour guides to vehicles;
:8. Assign tracking devices;
:9. Upload insurance documents;
:10. Verify insurance;
:11. Manage prep tasks;
:12. Dispatch parent consent package;
:13. Dispatch parent invitations;
:14. Dispatch accompanying field invitations;
|#DDEBF7|Parent|
:15. Accept parent invitation;
:16. Link parent to child;
:17. Verify parent trip link (OTP);
:18. Submit public / trip consents;
:19. Parent enroll linked student face;
|#E2EFDA|Teacher|
:20. Teacher enroll student face (fallback);
|#F8CBAD|System|
:21. Face consent deadline auto-decline;
:22. Invitation expiry job;
:23. Face enrollment reminder job;
|#C6EFCE|Tour Operator|
:24. Submit operation plan for review;
|#FFF2CC|Tour Manager|
:25. Review operation plan;
if (Approved?) then (no)
  :26. Return plan for rework;
  |#C6EFCE|Tour Operator|
  :24. Submit operation plan for review;
  |#FFF2CC|Tour Manager|
else (yes)
endif
|#C6EFCE|Tour Operator|
:27. Run ready-check;
:28. Lock plan to READY;
stop
@enduml
```

| Step No | Step Name | Detailed Description | Role | Note |
|---|---|---|---|---|
| 1 | Claim / assign operation plan | Operator claims/is assigned the seeded plan and opens workspace. | Tour Operator | UC-32, UC-114 |
| 2 | Import roster spreadsheet | Import students from approved Excel template with validation errors. | Tour Operator | UC-24 |
| 3 | Add/update students & medical notes | Maintain roster rows and medical/safety notes before lock. | Tour Operator | UC-25, UC-26 |
| 4 | Manage accompanying staff | Maintain accompanying adults/staff on roster. | Tour Operator | UC-27 |
| 5 | Confirm / lock roster | Confirm participating set; lock roster when ready. | Tour Operator | UC-28, UC-85 |
| 6 | Assign students to vehicles | Allocate students into vehicles/groups. | Tour Operator | UC-38 |
| 7 | Assign tour guides to vehicles | Assign guides to vehicle groups. | Tour Operator | UC-39 |
| 8 | Assign tracking devices | Assign GPS trackers to operation/vehicles. | Tour Operator | UC-53 |
| 9 | Upload insurance documents | Upload group insurance files for the plan. | Tour Operator | UC-40 |
| 10 | Verify insurance | Verify insurance completeness/validity for ready-check. | Tour Operator / TM | UC-84 |
| 11 | Manage prep tasks | Track operational preparation checklist tasks. | Tour Operator | UC-41 |
| 12 | Dispatch parent consent package | Send consent package for FACE/media/tracker authorizations. | Tour Operator | UC-29 |
| 13 | Dispatch parent invitations | Invite parents to activate/link for the trip. | Tour Operator | UC-42 |
| 14 | Dispatch accompanying field invitations | Invite accompanying field adults when applicable. | Tour Operator | UC-46 |
| 15 | Accept parent invitation | Parent accepts invitation token/link. | Parent | UC-43 |
| 16 | Link parent to child | Parent links to roster student using verified identifiers. | Parent | UC-44 |
| 17 | Verify parent trip link (OTP) | OTP/trip-link verification for authorized access. | Parent | UC-45 |
| 18 | Submit public / trip consents | Submit public consent token and/or trip consents. | Parent | UC-30, UC-95 |
| 19 | Parent enroll linked student face | Parent enrolls face samples for an already-linked child when required for attendance. | Parent | UC-96 |
| 20 | Teacher enroll student face (fallback) | Teacher enrolls faces for students needing enrollment within tour grant scope. | Teacher | UC-52 |
| 21 | Face consent deadline auto-decline | Unanswered face consent auto-declines after deadline. | System | UC-31 |
| 22 | Invitation expiry job | Expire unused parent invitations after TTL. | System | UC-109 |
| 23 | Face enrollment reminder job | Remind parents about pending face enrollment. | System | UC-110 |
| 24 | Submit operation plan for review | Operator submits plan to Tour Manager. | Tour Operator | UC-33 |
| 25 | Review operation plan | TM reviews itinerary, resources, readiness evidence. | Tour Manager | UC-34 |
| 26 | Return plan for rework | If rejected, operator reworks and resubmits. | Tour Manager | Rework loop |
| 27 | Run ready-check | Validate vehicles/guides/trackers/insurance/prep gates. | Tour Operator | Ready-check before lock |
| 28 | Lock plan to READY | Lock plan READY (handoff WF2→WF3). | Tour Operator | UC-35; BR-WF-02 |

---

## WF3 — Tour Operation & Attendance

**Epics:** EP07, EP08, EP10, EP11.  
**Scope (SDD):** Start tour, pre-trip/vehicle checks, attendance sessions, checkpoints, media/live, offline sync, journeys.

```plantuml
@startuml
title WF3 - Tour Operation & Attendance (Detailed)
skinparam shadowing false
skinparam defaultFontName Arial
skinparam activity {
  BackgroundColor #FFFFFF
  BorderColor #222222
  FontSize 11
  FontName Arial
}
skinparam arrow {
  Color #222222
  Thickness 1.25
}
skinparam swimlane {
  BorderThickness 2.5
  BorderColor #000000
  TitleFontStyle bold
  TitleFontSize 12
}
skinparam ActivityDiamondBackgroundColor #FFFFFF
skinparam ActivityDiamondBorderColor #222222
|#FFF2CC|Tour Manager|
start
:1. Start operation plan\n(IN_PROGRESS);
|#DDEBF7|Guide / Teacher|
:2. Update pre-trip checklist;
:3. Confirm vehicle inspection;
|#F8CBAD|System|
:4. Validate start gates\n(roster/ready/locks);
|#DDEBF7|Guide / Teacher|
partition "Per checkpoint / vehicle" {
  :5. Start attendance session;
  :6. Capture face attendance;
  :7. Override attendance record\n(if needed);
  :8. Complete attendance checkpoint;
  :9. Close attendance session;
}
:10. Upload tour media;
:11. Moderate media queue\n(ops/admin path);
:12. Start livestream;
:13. Watch livestream (authorized);
:14. Stop livestream;
|#F8CBAD|System|
:15. Accept offline sync envelope\nwhen reconnected;
|#DDEBF7|Guide / Teacher|
:16. Record vehicle departure;
:17. Record vehicle arrival;
:18. Like / interact with media\n(optional);
stop
@enduml
```

| Step No | Step Name | Detailed Description | Role | Note |
|---|---|---|---|---|
| 1 | Start operation plan | TM/Ops starts READY plan; status IN_PROGRESS. | Tour Manager | UC-36; BR-WF-03 |
| 2 | Update pre-trip checklist | Field staff complete pre-trip checklist items. | Guide / Teacher | UC-101 |
| 3 | Confirm vehicle inspection | Confirm vehicle inspection/OTP gate before departure. | Guide / Teacher | UC-51 |
| 4 | Validate start gates | System validates roster lock/ready conditions for start. | System | Ready/lock gates |
| 5 | Start attendance session | Open session for checkpoint/vehicle context. | Guide / Teacher | UC-47 |
| 6 | Capture face attendance | Capture and match face vectors for present students. | Guide / Teacher | UC-48 |
| 7 | Override attendance record | Authorized override with reason when face match fails/exception. | Guide / Teacher | UC-49 |
| 8 | Complete attendance checkpoint | Mark checkpoint complete in itinerary progress. | Guide / Teacher | UC-100 |
| 9 | Close attendance session | Close session after headcount finished. | Guide / Teacher | UC-50 |
| 10 | Upload tour media | Upload images/videos linked to tour/activity. | Guide / Teacher | UC-59 |
| 11 | Moderate media queue | Review/approve/hide media before parent visibility. | Ops / Admin | UC-60 |
| 12 | Start livestream | Start LiveKit session for approved activity window. | Guide / Teacher | UC-61 |
| 13 | Watch livestream | Authorized parents/staff watch live session. | Parent / Staff | UC-62 |
| 14 | Stop livestream | Stop session and prepare recording/replay metadata. | Guide / Teacher | UC-63 |
| 15 | Offline sync envelope | Sync offline attendance/incident/checkpoint/replace commands. | System | UC-77 |
| 16 | Record vehicle departure | Record departure journey event. | Guide / Teacher | UC-56 |
| 17 | Record vehicle arrival | Record arrival journey event. | Guide / Teacher | UC-57 |
| 18 | Like / interact with media | Optional engagement on approved media. | Parent / Staff | UC-102 |

---

## WF4 — Safety Monitoring & Incident Management

**Epics:** EP08, EP09, EP10, EP13.  
**Scope (SDD):** Telemetry/live map, tracker replace, alerts/SOS, incidents/missing student, parent visibility, notifications.

```plantuml
@startuml
title WF4 - Safety Monitoring & Incident Management (Detailed)
skinparam shadowing false
skinparam defaultFontName Arial
skinparam activity {
  BackgroundColor #FFFFFF
  BorderColor #222222
  FontSize 11
  FontName Arial
}
skinparam arrow {
  Color #222222
  Thickness 1.25
}
skinparam swimlane {
  BorderThickness 2.5
  BorderColor #000000
  TitleFontStyle bold
  TitleFontSize 12
}
skinparam ActivityDiamondBackgroundColor #FFFFFF
skinparam ActivityDiamondBorderColor #222222
|#F8CBAD|GPS Device / System|
start
:1. Register / provision GPS device;
:2. Ingest telemetry with HMAC;
:3. Update location snapshot;
:4. Stream realtime tracking (SSE);
:5. Provide trail / policy views;
|#DDEBF7|Guide / Teacher|
:6. Replace tracker by QR scan;
:7. Acknowledge tracking alert;
:8. Send field SOS;
:9. Report general incident + evidence;
:10. Report missing student\n(+ tracker snapshot);
|#FFF2CC|Tour Manager|
:11. Acknowledge incident;
:12. Escalate incident;
:13. Resolve incident;
:14. View incident statistics;
|#E2EFDA|Parent|
:15. Open current tour dashboard;
:16. View approved media / livestream replay;
|#F8CBAD|GPS Device / System|
:17. Register notification device token;
:18. List / mark notifications read;
stop
@enduml
```

| Step No | Step Name | Detailed Description | Role | Note |
|---|---|---|---|---|
| 1 | Register / provision GPS device | Admin/ops registers device credentials/QR identity. | GPS Device / System | UC-86 |
| 2 | Ingest telemetry with HMAC | Device posts signed telemetry; invalid signatures rejected. | GPS Device / System | UC-54 |
| 3 | Update location snapshot | Backend stores latest location/battery/signal metadata. | GPS Device / System | Tracking store |
| 4 | Stream realtime tracking | Authorized clients subscribe to realtime stream. | GPS Device / System | UC-55 |
| 5 | Provide trail / policy views | Show trail snapshot and enforce tracking policy/retention. | GPS Device / System | UC-112, UC-113 |
| 6 | Replace tracker by QR scan | Field replaces failed tracker; assignment updated. | Guide / Teacher | UC-58 |
| 7 | Acknowledge tracking alert | Ack battery/signal/geofence alerts. | Guide / Teacher | UC-79 |
| 8 | Send field SOS | Trigger high-priority SOS for the operation. | Guide / Teacher | UC-80 |
| 9 | Report general incident + evidence | Create incident and attach evidence photos/notes. | Guide / Teacher | UC-64 |
| 10 | Report missing student | Create missing-student incident with latest tracker snapshot. | Guide / Teacher | UC-65 |
| 11 | Acknowledge incident | TM/ops acknowledges incoming incident. | Tour Manager | Incident ack |
| 12 | Escalate incident | Escalate by severity/SLA to higher roles. | Tour Manager | UC-66 |
| 13 | Resolve incident | Resolve with outcome notes and close loop. | Tour Manager | UC-66 |
| 14 | View incident statistics | Review incident stats for governance. | Tour Manager | Incident stats |
| 15 | Open current tour dashboard | Parent views authorized trip status/contacts. | Parent | UC-83 |
| 16 | View approved media / replay | Parent views moderated media and livestream replay. | Parent | UC-62, UC-102, UC-103 |
| 17 | Register notification device token | Mobile registers FCM token for push. | GPS Device / System | UC-105 |
| 18 | List / mark notifications read | Users consume in-app notification inbox. | GPS Device / System | UC-67, UC-68 |

---

## WF5 — Tour Closing & Evaluation

**Epics:** EP12.  
**Scope (SDD):** Handover, device return, closing report generate/approve, feedback, complete tour, retention.

```plantuml
@startuml
title WF5 - Tour Closing & Evaluation (Detailed)
skinparam shadowing false
skinparam defaultFontName Arial
skinparam activity {
  BackgroundColor #FFFFFF
  BorderColor #222222
  FontSize 11
  FontName Arial
}
skinparam arrow {
  Color #222222
  Thickness 1.25
}
skinparam swimlane {
  BorderThickness 2.5
  BorderColor #000000
  TitleFontStyle bold
  TitleFontSize 12
}
skinparam ActivityDiamondBackgroundColor #FFFFFF
skinparam ActivityDiamondBorderColor #222222
|#DDEBF7|Guide / Teacher|
start
:1. Confirm final attendance gate;
:2. Confirm handover checklist;
:3. Return GPS devices;
:4. Inspect returned devices;
|#C6EFCE|Tour Operator|
:5. Refresh unresolved incidents check;
:6. Generate closing report;
:7. Export closing report package;
|#FFF2CC|Tour Manager|
if (8. Approve report?) then (no)
  :9. Reject report with reason;
  |#C6EFCE|Tour Operator|
  :6. Generate closing report;
  |#FFF2CC|Tour Manager|
else (yes)
  :10. Approve closing report;
endif
|#E2EFDA|School / Parent|
:11. Submit tour feedback;
|#F8CBAD|System|
:12. Complete tour closing\n(OperationPlan COMPLETED);
:13. Disable live monitoring access;
:14. Run post-tour retention job;
stop
@enduml
```

| Step No | Step Name | Detailed Description | Role | Note |
|---|---|---|---|---|
| 1 | Confirm final attendance gate | Ensure final attendance/closing attendance prerequisites are satisfied. | Guide / Teacher | Closing gate / UC-70 |
| 2 | Confirm handover checklist | Confirm student/group handover items. | Guide / Teacher | UC-78 |
| 3 | Return GPS devices | Return assigned GPS devices via checklist/QR flow. | Guide / Teacher | UC-97 |
| 4 | Inspect returned devices | Inspect device condition/completeness on return. | Guide / Teacher | UC-97 |
| 5 | Refresh unresolved incidents check | Block/warn complete if critical incidents remain open. | Tour Operator | Incident gate |
| 6 | Generate closing report | Generate post-tour closing report content. | Tour Operator | UC-98 |
| 7 | Export closing report package | Export report package for TM review/archive. | Tour Operator | UC-98 export |
| 8 | Approve report? | TM decision gate for closing report. | Tour Manager | Branch |
| 9 | Reject report with reason | Return report for rework if insufficient. | Tour Manager | Reject loop |
| 10 | Approve closing report | Approve report to allow tour completion. | Tour Manager | Approval |
| 11 | Submit tour feedback | School/parent submit evaluation/feedback. | School / Parent | UC-99 |
| 12 | Complete tour closing | Mark OperationPlan COMPLETED (handoff end of WF5). | System | UC-70; BR-WF-04 |
| 13 | Disable live monitoring access | Disable realtime location/live access after closure. | System | Post-tour policy |
| 14 | Run post-tour retention job | Apply retention/anonymization windows. | System | UC-111 |
