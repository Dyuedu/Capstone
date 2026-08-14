# Screen Flow — Teacher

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
| Actor | Teacher (`TEACHER`) |
| Platform | Mobile — ventourkid-mobile |
| Mục tiêu chính | Inspection, attendance, incident, feedback |

---
## Screen Inventory

| ID | Screen | Route | Mô tả | Use Cases |
|---|---|---|---|---|
| TE-01 | Teacher Dashboard | `/teacher/dashboard` | Home | UC-36 |
| TE-02 | Vehicle Inspection | `/teacher/vehicle-inspection` | Pre-trip check | UC-51 |
| TE-03 | Face Attendance | `/face-attendance` | Attendance | UC-47–UC-50 |
| TE-04 | Offline Attendance | `/attendance/offline` | Offline | UC-77 |
| TE-05 | Incidents | `/incident/*` | Report/missing | UC-64–UC-66 |
| TE-06 | Media | `/media/timeline` | Upload/view | UC-59 |
| TE-07 | Watch Live | `/livestream/watch` | Watch only | UC-62 |
| TE-08 | Tracking | `/tracking` | Follow | UC-55 |
| TE-09 | Closing | `/closing` | Closing | UC-70 |
| TE-10 | Feedback | `/teacher/feedback` | Post-tour | UC-99 |
## Screen Flow Diagram

![Screen Flow](png/screenflow_teacher.png)

<details>
<summary>PlantUML source</summary>

```plantuml
@startuml
title Teacher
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
rectangle "TE-01 Dashboard\n/teacher/dashboard" as TE01 #A4C2F4
rectangle "TE-02 Vehicle Inspection\n/vehicle-inspection" as TE02 #D0E0E3
rectangle "TE-03 Face Attendance\n/face-attendance" as TE03 #D0E0E3
rectangle "TE-04 Offline\n/attendance/offline" as TE04 #F8CBAD
rectangle "TE-05 Incidents\n/incident/*" as TE05 #F8CBAD
rectangle "TE-06 Media\n/media/timeline" as TE06 #CFE2F3
rectangle "TE-07 Watch Live\n/livestream/watch" as TE07 #A2C4C9
rectangle "TE-08 Tracking\n/tracking" as TE08 #A2C4C9
rectangle "TE-09 Closing\n/closing" as TE09 #C6EFCE
rectangle "TE-10 Feedback\n/teacher/feedback" as TE10 #C6EFCE

AUTH --> TE01
TE01 --> TE02
TE01 --> TE03
TE03 --> TE04
TE01 --> TE05
TE01 --> TE06
TE01 --> TE07
TE01 --> TE08
TE01 --> TE09
TE01 --> TE10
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

### Shared field tools
1. Dashboard dùng chung tool hiện trường với Guide; thêm vehicle inspection và feedback.
2. Không đi flow livestream setup của Guide.
## Navigation Rules

| Từ | Đến | Điều kiện / ghi chú |
|---|---|---|
| TE-01 | TE-02 | Pre-trip |
| TE-01 | TE-03 | Attendance |
| TE-01 | TE-10 | Post-tour |
