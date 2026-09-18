# Screen Flow — Tour Operator Staff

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
| Actor | Tour Operator Staff (`TOUR_OPERATOR_STAFF`) |
| Platform | Web — ventourkid-web |
| Mục tiêu chính | Xây operation plan, gán tài nguyên/GPS, giám sát live |

---
## Screen Inventory

| ID | Screen | Route | Mô tả | Use Cases |
|---|---|---|---|---|
| TO-01 | Operator Dashboard | `/dashboard` | Ops home | UC-73 |
| TO-02 | Plan Queue | `/operator/operation-plans` | Queue | UC-32 |
| TO-03 | Plan Workspace | `/operator/operation-plans/:id` | Build plan | UC-33–UC-41 |
| TO-04 | Roster | `/students` | Confirm roster | UC-28 |
| TO-05 | GPS Assign | `/operations/gps-assignments` | Assign trackers | UC-53, UC-86 |
| TO-06 | GPS Replace | `/operations/gps-replacements` | Replace | UC-58 |
| TO-07 | Face Ops | `/face-ops` | Face console | UC-52 |
| TO-08 | Tracking | `/tracking` | Realtime map | UC-55 |
| TO-09 | Live Ops | `/operations/live` | Livestream ops | UC-61–UC-63 |
| TO-10 | Resources | `/resources/…` | Guides/vehicles/trackers | UC-84–UC-87 |
## Screen Flow Diagram

![Screen Flow](png/screenflow_tour_operator.png)

<details>
<summary>PlantUML source</summary>

```plantuml
@startuml
title Tour Operator Staff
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
rectangle "TO-01 Dashboard\n/dashboard" as TO01 #A2C4C9
rectangle "TO-02 Plan Queue\n/operator/operation-plans" as TO02 #A2C4C9
rectangle "TO-03 Workspace\n/operation-plans/:id" as TO03 #A2C4C9
rectangle "TO-04 Roster\n/students" as TO04 #D0E0E3
rectangle "TO-05 GPS Assign\n/gps-assignments" as TO05 #F8CBAD
rectangle "TO-06 GPS Replace\n/gps-replacements" as TO06 #F8CBAD
rectangle "TO-07 Face Ops\n/face-ops" as TO07 #D0E0E3
rectangle "TO-08 Tracking\n/tracking" as TO08 #A2C4C9
rectangle "TO-09 Live Ops\n/operations/live" as TO09 #A2C4C9
rectangle "TO-10 Resources\nguides/vehicles/trackers" as TO10 #CFE2F3
rectangle "Tour Manager\nPlan review" as TM #FCE5CD
rectangle "READY\nField start" as READY #C6EFCE

LOGIN --> TO01
TO01 --> TO02
TO01 --> TO08
TO01 --> TO07
TO02 --> TO03 : Claim
TO03 --> TO04
TO03 --> TO10
TO03 --> TO05
TO03 --> TM : Submit review
TM --> READY : Approve + lock
TO05 --> TO06
TO08 --> TO09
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

### WF2 workspace
1. Queue → workspace (roster, vehicles, guides, GPS) → submit TM → lock READY.
## Navigation Rules

| Từ | Đến | Điều kiện / ghi chú |
|---|---|---|
| TO-02 | TO-03 | Open plan |
| TO-03 | TM | Submit |
| TO-08 | TO-09 | Live monitor |
