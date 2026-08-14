# Screen Flow — Parent

**Project:** VentourKids (KTBMS) | **Group:** SEP490-G70
**Platform:** Mobile (primary) — ventourkid-mobile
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
| Actor | Parent (`PARENT`) |
| Platform | Mobile (primary) — ventourkid-mobile |
| Mục tiêu chính | Consent, face enroll, theo dõi tour/live/media, feedback |

---
## Screen Inventory

| ID | Screen | Route | Mô tả | Use Cases |
|---|---|---|---|---|
| P-01 | Parent Dashboard | `/parent/dashboard` | Current tour | UC-83 |
| P-02 | Tour History | `/parent/tour-history` | Past tour | UC-83 |
| P-03 | Feedback | `/parent/feedback` | Post-tour feedback | UC-99 |
| P-04 | Face Enroll | `/face-enroll` | Enroll face | UC-52 |
| P-05 | Media Timeline | `/media/timeline` | View media | UC-59, UC-102 |
| P-06 | Newsfeed | `/newsfeed` | Feed | UC-102 |
| P-07 | Watch Live | `/livestream/watch` | Livestream | UC-62 |
| P-08 | Replay | `/livestream/replay` | VOD | UC-103 |
| P-09 | Tracking | `/tracking` | Follow bus | UC-55 |
| P-10 | Tours | `/tours` | Tour tabs | UC-83 |
| P-11 | Notifications | `/notifications` | Inbox | UC-67–UC-68 |
| P-13 | Invite / Consent | `/invite|/consent` | Onboarding | UC-30, UC-43 |
| P-14 | Auth | `/login|/register-parent` | Auth | UC-01–UC-06 |
## Screen Flow Diagram

![Screen Flow](png/screenflow_parent.png)

<details>
<summary>PlantUML source</summary>

```plantuml
@startuml
title Parent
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

rectangle "P-13 Invite/Consent\n/invite|/consent" as P13 #FFF2CC
rectangle "P-14 Auth\n/login|/register-parent" as P14 #FFF2CC
rectangle "P-01 Dashboard\n/parent/dashboard" as P01 #D9D2E9
rectangle "P-04 Face Enroll\n/face-enroll" as P04 #D0E0E3
rectangle "P-09 Tracking\n/tracking" as P09 #A2C4C9
rectangle "P-07 Watch Live\n/livestream/watch" as P07 #A2C4C9
rectangle "P-08 Replay\n/livestream/replay" as P08 #A2C4C9
rectangle "P-05 Media\n/media/timeline" as P05 #CFE2F3
rectangle "P-06 Newsfeed\n/newsfeed" as P06 #CFE2F3
rectangle "P-10 Tours\n/tours" as P10 #D9D2E9
rectangle "P-02 History\n/tour-history" as P02 #D9D2E9
rectangle "P-03 Feedback\n/feedback" as P03 #C6EFCE
rectangle "P-11 Notifications\n/notifications" as P11 #D0E0E3

P13 --> P14
P14 --> P01
P01 --> P04
P01 --> P09
P01 --> P07
P07 --> P08
P01 --> P05
P05 --> P06
P01 --> P10
P10 --> P02
P02 --> P03
P01 --> P11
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

### Onboarding → trip
1. Invite/consent → auth → dashboard → face enroll.
2. Trong tour: tracking + livestream + media; sau tour: feedback.
## Navigation Rules

| Từ | Đến | Điều kiện / ghi chú |
|---|---|---|
| P-13 | P-01 | Onboarding done |
| P-01 | P-07 / P-09 | Tour live |
| P-02 | P-03 | Post-tour |
