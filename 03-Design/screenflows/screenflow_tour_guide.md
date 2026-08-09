# Screen Flow — Tour Guide

**Project:** VentourKids (KTBMS) | **Group:** SEP490-G70
**Platform:** Mobile — ventourkid-mobile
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
| Actor | Tour Guide (`TOUR_GUIDE`) |
| Platform | Mobile — ventourkid-mobile |
| Mục tiêu chính | Attendance, livestream, incident, tracking, closing |

---
## Screen Inventory

| ID | Screen | Route | Mô tả | Use Cases |
|---|---|---|---|---|
| TG-01 | Guide Dashboard | `/guide/dashboard` | Field home | UC-36 |
| TG-02 | Itinerary | `/guide/itinerary` | Day plan | UC-100–UC-101 |
| TG-03 | Face Attendance | `/face-attendance` | Attendance | UC-47–UC-50 |
| TG-04 | Offline Attendance | `/attendance/offline` | Offline sync | UC-77 |
| TG-05 | Live Setup | `/livestream/setup` | Prepare stream | UC-61 |
| TG-06 | Active Stream | `/livestream/active` | Broadcast | UC-61–UC-63 |
| TG-07 | Stream Summary | `/livestream/summary` | End stream | UC-63 |
| TG-08 | Media Timeline | `/media/timeline` | Upload media | UC-59 |
| TG-10 | Incident List | `/incident/list` | Incidents | UC-64 |
| TG-11 | Create Incident | `/incident/create` | Report | UC-64 |
| TG-12 | Missing Student | `/incident/missing` | Missing | UC-65 |
| TG-13 | Incident Detail | `/incident/:id` | Detail | UC-66 |
| TG-15 | Tracking | `/tracking` | GPS / SOS | UC-55, UC-80 |
| TG-16 | Closing | `/closing` | Closing checklist | UC-70, UC-78 |
## Screen Flow Diagram

![Screen Flow](png/screenflow_tour_guide.png)

<details>
<summary>PlantUML source</summary>

```plantuml
@startuml
title Tour Guide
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

rectangle "Auth / Invite" as AUTH #FFF2CC
rectangle "TG-01 Dashboard\n/guide/dashboard" as TG01 #B6D7A8
rectangle "TG-02 Itinerary\n/guide/itinerary" as TG02 #B6D7A8
rectangle "TG-03 Face Attendance\n/face-attendance" as TG03 #D0E0E3
rectangle "TG-04 Offline\n/attendance/offline" as TG04 #F8CBAD
rectangle "TG-05 Live Setup\n/livestream/setup" as TG05 #A2C4C9
rectangle "TG-06 Active\n/livestream/active" as TG06 #A2C4C9
rectangle "TG-07 Summary\n/livestream/summary" as TG07 #A2C4C9
rectangle "TG-08 Media\n/media/timeline" as TG08 #CFE2F3
rectangle "TG-10 Incidents\n/incident/list" as TG10 #F8CBAD
rectangle "TG-11 Create\n/incident/create" as TG11 #F8CBAD
rectangle "TG-12 Missing\n/incident/missing" as TG12 #F8CBAD
rectangle "TG-13 Detail\n/incident/:id" as TG13 #F8CBAD
rectangle "TG-15 Tracking\n/tracking" as TG15 #A2C4C9
rectangle "TG-16 Closing\n/closing" as TG16 #C6EFCE

AUTH --> TG01
TG01 --> TG02
TG01 --> TG03
TG03 --> TG04 : Offline
TG01 --> TG05
TG05 --> TG06
TG06 --> TG07
TG01 --> TG08
TG01 --> TG10
TG10 --> TG11
TG10 --> TG12
TG11 --> TG13
TG12 --> TG13
TG01 --> TG15
TG01 --> TG16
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

### WF3–WF5 field day
1. Dashboard → itinerary/attendance → media/live → incidents/tracking → closing.
## Navigation Rules

| Từ | Đến | Điều kiện / ghi chú |
|---|---|---|
| TG-01 | TG-03 | Checkpoint |
| TG-05 | TG-06 → TG-07 | Broadcast |
| TG-01 | TG-16 | End of tour |
