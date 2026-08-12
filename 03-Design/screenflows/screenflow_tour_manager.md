# Screen Flow — Tour Manager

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
| Actor | Tour Manager (`TOUR_MANAGER`) |
| Platform | Web — ventourkid-web |
| Mục tiêu chính | Duyệt plan, incident/media, phê duyệt closing |

---
## Screen Inventory

| ID | Screen | Route | Mô tả | Use Cases |
|---|---|---|---|---|
| TM-01 | Dashboard / Analytics | `/dashboard, /tour-manager/analytics` | Home | UC-73 |
| TM-02 | Plan Review Queue | `/tour-manager/operation-plans` | Duyệt plans | UC-34 |
| TM-03 | Plan Review Detail | `/tour-manager/operation-plans/:id/review` | Approve/reject | UC-34–UC-35 |
| TM-04 | Post-tour Reports | `/tour-manager/post-tour-reports` | Closing reports | UC-70, UC-98 |
| TM-05 | Report Detail | `/…/post-tour-report` | Approve closing | UC-70 |
| TM-06 | Incidents | `/tour-manager/incidents` | Manage incidents | UC-64–UC-66 |
| TM-07 | Incident Stats | `/tour-manager/incidents/statistics` | Stats | UC-66 |
| TM-08 | Media Review | `/management/media-review` | Moderate media | UC-60 |
| TM-09 | Tracking / Live | `/tracking, /operations/live` | Oversight | UC-55, UC-62 |
## Screen Flow Diagram

![Screen Flow](png/screenflow_tour_manager.png)

<details>
<summary>PlantUML source</summary>

```plantuml
@startuml
title Tour Manager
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
rectangle "TM-01 Analytics\n/dashboard" as TM01 #FFF2CC
rectangle "TM-02 Plan Queue\n/operation-plans" as TM02 #FFF2CC
rectangle "TM-03 Plan Review\n/:id/review" as TM03 #FFF2CC
rectangle "TM-04 Post-tour\n/post-tour-reports" as TM04 #D0E0E3
rectangle "TM-05 Report Detail\n/post-tour-report" as TM05 #D0E0E3
rectangle "TM-06 Incidents\n/incidents" as TM06 #F8CBAD
rectangle "TM-07 Incident Stats\n/statistics" as TM07 #F8CBAD
rectangle "TM-08 Media Review\n/media-review" as TM08 #CFE2F3
rectangle "TM-09 Tracking/Live\n/tracking" as TM09 #A2C4C9
rectangle "OperationPlan\nREADY" as READY #C6EFCE
rectangle "Tour\nCOMPLETED" as DONE #C6EFCE

LOGIN --> TM01
TM01 --> TM02
TM01 --> TM06
TM01 --> TM08
TM01 --> TM09
TM01 --> TM04
TM02 --> TM03
TM03 --> READY : Approve + lock
TM06 --> TM07
TM04 --> TM05
TM05 --> DONE : Approve report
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

### WF2 → WF5
1. Review queue → approve/lock READY; trong tour quản lý incident/media; sau tour duyệt closing report.
## Navigation Rules

| Từ | Đến | Điều kiện / ghi chú |
|---|---|---|
| TM-02 | TM-03 | Open review |
| TM-04 | TM-05 | Open closing report |
