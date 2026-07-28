# KTBMS – Main Workflows → Sub-flows (PlantUML)

Branch: `feature/tourprep_management`

Chia **5 luồng chính** thành các **luồng nhỏ**, đối chiếu codebase, vẽ **Class Diagram**, **State Chart**, **Sequence Diagram** (PlantUML).

- Sequence theo form: `actor` → `boundary` (Web/App) → `control` (Controller / Service / Repository) → `database`, đánh số message, `alt` success/failure.
- Luồng **đã implement**: đủ 3 loại diagram.
- Luồng **chưa hoàn thành**: để trống.

---

## Overall Linear Workflow

```plantuml
@startuml
title KTBMS - End-to-End Main Workflow
left to right direction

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

---

## Index — Sub-flows

| WF | Sub-flow | File | Status |
|----|----------|------|--------|
| WF1 | SF1.1 Create Booking (ONLINE / OFFLINE) | [WF1](./KTBMS-WF1_Booking_Proposal_Contract.md#sf11) | ✅ |
| WF1 | SF1.2 Claim & Create Proposal | [WF1](./KTBMS-WF1_Booking_Proposal_Contract.md#sf12) | ✅ |
| WF1 | SF1.3 Review / Accept / Reject Proposal | [WF1](./KTBMS-WF1_Booking_Proposal_Contract.md#sf13) | ✅ |
| WF1 | SF1.4 Contract Draft, Review & Signed PDF | [WF1](./KTBMS-WF1_Booking_Proposal_Contract.md#sf14) | ✅ |
| WF1 | SF1.5 Finalize → CONFIRMED + OperationPlan | [WF1](./KTBMS-WF1_Booking_Proposal_Contract.md#sf15) | ✅ |
| WF1 | SF1.6 Proposal Expiry / Invoice-Payment | [WF1](./KTBMS-WF1_Booking_Proposal_Contract.md#sf16) | ❌ Empty |
| WF2 | SF2.1 Student Roster Import | [WF2](./KTBMS-WF2_PreTour_Preparation.md#sf21) | ✅ |
| WF2 | SF2.2 Parent Invite & Account Linking | [WF2](./KTBMS-WF2_PreTour_Preparation.md#sf22) | ✅ |
| WF2 | SF2.3 Facial Data Enrollment | [WF2](./KTBMS-WF2_PreTour_Preparation.md#sf23) | ✅ |
| WF2 | SF2.4 Media / Consent Authorization | [WF2](./KTBMS-WF2_PreTour_Preparation.md#sf24) | ❌ Empty |
| WF2 | SF2.5 Operation Plan Resource Assignment | [WF2](./KTBMS-WF2_PreTour_Preparation.md#sf25) | ✅ |
| WF2 | SF2.6 Lock Roster, Ready Check & Lock READY | [WF2](./KTBMS-WF2_PreTour_Preparation.md#sf26) | ✅ |
| WF2 | SF2.7 Assign Teachers to Groups | [WF2](./KTBMS-WF2_PreTour_Preparation.md#sf27) | ❌ Empty |
| WF3 | SF3.1 Start Tour (READY → IN_PROGRESS) | [WF3](./KTBMS-WF3_Tour_Operation_Attendance.md#sf31) | ✅ |
| WF3 | SF3.2 Student Handover Teacher → Guide | [WF3](./KTBMS-WF3_Tour_Operation_Attendance.md#sf32) | 🟡 Designed |
| WF3 | SF3.3 Face Attendance Session | [WF3](./KTBMS-WF3_Tour_Operation_Attendance.md#sf33) | ✅ |
| WF3 | SF3.4 Manual Override / Headcount | [WF3](./KTBMS-WF3_Tour_Operation_Attendance.md#sf34) | ✅ |
| WF3 | SF3.5 Missing Student Escalation | [WF3](./KTBMS-WF3_Tour_Operation_Attendance.md#sf35) | ✅ |
| WF4 | SF4.1 GPS Real-time Tracking | [WF4](./KTBMS-WF4_Safety_Monitoring_Incident.md#sf41) | ✅ |
| WF4 | SF4.2 Checkpoint Progress Update | [WF4](./KTBMS-WF4_Safety_Monitoring_Incident.md#sf42) | ✅ |
| WF4 | SF4.3 Incident Create & Manager Review | [WF4](./KTBMS-WF4_Safety_Monitoring_Incident.md#sf43) | ✅ |
| WF4 | SF4.4 Parent Tour Monitoring | [WF4](./KTBMS-WF4_Safety_Monitoring_Incident.md#sf44) | ✅ |
| WF4 | SF4.5 Tour Media Upload & Moderation | [WF4](./KTBMS-WF4_Safety_Monitoring_Incident.md#sf45) | ✅ |
| WF4 | SF4.6 Consent-gated Media Authorization | [WF4](./KTBMS-WF4_Safety_Monitoring_Incident.md#sf46) | ❌ Empty |
| WF5 | SF5.1 Final Attendance Check | [WF5](./KTBMS-WF5_Tour_Closing_Evaluation.md#sf51) | ❌ Empty |
| WF5 | SF5.2 Student Handover Confirmation | [WF5](./KTBMS-WF5_Tour_Closing_Evaluation.md#sf52) | ❌ Empty |
| WF5 | SF5.3 End Tour & GPS Device Return | [WF5](./KTBMS-WF5_Tour_Closing_Evaluation.md#sf53) | ❌ Empty |
| WF5 | SF5.4 Generate Tour Report | [WF5](./KTBMS-WF5_Tour_Closing_Evaluation.md#sf54) | ❌ Empty |
| WF5 | SF5.5 School / Parent Feedback | [WF5](./KTBMS-WF5_Tour_Closing_Evaluation.md#sf55) | ❌ Empty |

---

## Sequence diagram convention (theo ảnh mẫu)

**Bắt buộc — đúng 6 lifeline:**
1. `actor` (người dùng)
2. `boundary` **VentourKids Web Portal** (frontend)
3. `control` XxxController
4. `control` XxxService
5. `control` XxxRepository
6. `database` Database

Luồng: `Actor → Portal → Controller → Service → Repository → Database` (và return ngược lại).  
Không `Actor → Controller`, không `Portal → Service`, không `Service → Service` self-call.

```plantuml
@startuml
actor "Actor" as Actor
boundary "VentourKids Web Portal" as Portal
control "XxxController" as Controller
control "XxxService" as Service
control "XxxRepository" as Repo
database "Database" as DB

Actor -> Portal : 1. submitForm(data)
activate Portal
Portal -> Controller : 2. apiCall(data)
activate Controller
Controller -> Service : 3. validateAndProcess(data)
activate Service

alt validation success
  Service -> Repo : 4. save(entity)
  activate Repo
  Repo -> DB : 5. insert(entity)
  activate DB
  DB --> Repo : 6. :Entity
  deactivate DB
  Repo --> Service : 7. :Entity
  deactivate Repo
  Service --> Controller : 8. :ResultDTO [status=...]
  deactivate Service
  Controller --> Portal : 9. :ResponseDTO [status=...]
  deactivate Controller
  Portal --> Actor : 10. displaySuccess()
  deactivate Portal
else validation failure
  Service --> Controller : 4. :ValidationException
  deactivate Service
  Controller --> Portal : 5. :ResponseDTO [errors=...]
  deactivate Controller
  Portal --> Actor : 6. displayValidationErrors()
  deactivate Portal
end
@enduml
```

---

## Package mapping

| Domain | Backend package |
|--------|-----------------|
| Booking / Proposal / Contract | `com.ventourkids.features.booking` |
| Roster | `com.ventourkids.features.roster` |
| Parent / invite | `com.ventourkids.features.parent` |
| Face | `com.ventourkids.features.facevector` |
| Operation plan | `com.ventourkids.management.operationplan` |
| Attendance | `com.ventourkids.features.attendance` |
| Tracking / GPS | `com.ventourkids.features.tracking` |
| Incident | `com.ventourkids.features.incident` + `management.incidentreview` |
| Media | `com.ventourkids.features.media` |
