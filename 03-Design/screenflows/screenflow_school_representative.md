# Screen Flow — School Representative

**Project:** VentourKids (KTBMS) | **Group:** SEP490-G70
**Platform:** Web — ventourkid-web
**Last Updated:** 2026-08-09

**Sources**
- Report4 SDS web/mobile packages (`03-Design/Report4_Software_Design_Specification.md`)
- `05-Development/ventourkid-web/src/app/router.jsx`
- `05-Development/ventourkid-mobile/lib/app/router.dart`
- SRS actors EP01–EP15 / UC-01…UC-114

**Diagram style:** PlantUML rectangles, **orthogonal** connectors (`linetype ortho`), colored by screen type.

---

## Actor Overview

| Thuộc tính | Nội dung |
|---|---|
| Actor | School Representative (`SCHOOL_REPRESENTATIVE`) |
| Platform | Web — ventourkid-web |
| Mục tiêu chính | Booking, proposal, roster, xem plan & live |

---
## Screen Inventory

| ID | Screen | Route | Mô tả | Use Cases |
|---|---|---|---|---|
| SR-01 | School Dashboard | `/dashboard` | Tổng quan | UC-73 |
| SR-02 | Booking List | `/school-rep/bookings` | Danh sách booking | UC-13 |
| SR-03 | Create Booking | `/school-rep/bookings/new` | Tạo booking | UC-13 |
| SR-04 | Book from Package | `/school-rep/tours/:packageId/book` | Book từ catalog | UC-13, UC-76 |
| SR-05 | Booking Detail | `/school-rep/bookings/:id` | Chi tiết | UC-16 |
| SR-06 | Proposal Review | `/school-rep/bookings/:id/proposal` | Accept/reject | UC-18, UC-19 |
| SR-07 | Review Op Plan | `/school-rep/bookings/:id/plan` | Xem plan | UC-28, UC-34 |
| SR-08 | Student Roster | `/students` | Import/edit roster | UC-24–UC-27 |
| SR-09 | Tracking | `/tracking` | Live map | UC-55 |
| SR-10 | Live Operations | `/operations/live` | Livestream ops | UC-62 |
| SR-11 | Livestream | `/tours/:tourId/livestream` | Xem live | UC-62 |
| SR-P1 | Placeholders | `/schedule…` | Deferred | — |
## Screen Flow Diagram

![Screen Flow](png/screenflow_school_representative.png)

<details>
<summary>PlantUML source</summary>

```plantuml
@startuml
title School Representative
skinparam shadowing false
skinparam linetype ortho
skinparam nodesep 55
skinparam ranksep 70
skinparam defaultFontName Arial
skinparam defaultFontSize 12
skinparam ArrowColor #333333
skinparam ArrowThickness 1.4
skinparam rectangle {
  BorderColor #333333
  FontColor #111111
  RoundCorner 8
}

rectangle "Login" as LOGIN #FFF2CC
rectangle "SR-01 Dashboard\n/dashboard" as SR01 #BDD7EE
rectangle "SR-02 Bookings\n/school-rep/bookings" as SR02 #BDD7EE
rectangle "SR-03 New Booking\n/bookings/new" as SR03 #BDD7EE
rectangle "SR-04 Book Package\n/tours/:id/book" as SR04 #CFE2F3
rectangle "SR-05 Booking Detail\n/bookings/:id" as SR05 #BDD7EE
rectangle "SR-06 Proposal\n/proposal" as SR06 #FFF2CC
rectangle "SR-07 Op Plan\n/plan" as SR07 #A2C4C9
rectangle "SR-08 Roster\n/students" as SR08 #D0E0E3
rectangle "SR-09 Tracking\n/tracking" as SR09 #A2C4C9
rectangle "SR-10 Live Ops\n/operations/live" as SR10 #A2C4C9
rectangle "SR-11 Livestream\n/livestream" as SR11 #A2C4C9
rectangle "Sales WF1\nProposal/Contract" as SALES #FCE5CD
rectangle "Plan READY\n(WF2→WF3)" as READY #C6EFCE
rectangle "Placeholders\n/schedule…" as SRP #EEEEEE

LOGIN --> SR01
SR01 --> SR02
SR01 --> SR08
SR01 --> SR09
SR01 --> SR04 : Catalog
SR01 --> SRP
SR02 --> SR03
SR02 --> SR05
SR03 --> SR05
SR04 --> SR05
SR05 --> SR06
SR05 --> SR07
SR05 --> SR08
SR06 --> SALES : Accepted
SR07 --> READY
SR09 --> SR10
SR10 --> SR11
@enduml
```

</details>

### Color legend

| Color | Meaning |
|---|---|
| Green | Start / end / success handoff |
| Light blue | Public / school browse |
| Yellow | Auth / review |
| Teal / mint | Ops / guide field |
| Purple | Parent |
| Pink | Admin |
| Orange | Cross-role handoff |
| Gray | Placeholder / deferred |

---
## Detailed Screen Flows

### WF1 booking
1. Tạo booking → detail → duyệt proposal.
2. Sau accept, Sales xử lý contract (handoff).

### WF2 roster/plan
1. `/students` import roster; `/plan` xem operation plan.
2. Placeholder `/schedule|/documents|/teachers|/messages` không thuộc UC bắt buộc.
## Navigation Rules

| Từ | Đến | Điều kiện / ghi chú |
|---|---|---|
| SR-02 | SR-05 | Open booking |
| SR-05 | SR-06 | Có proposal |
| SR-06 | Sales | Accept |
