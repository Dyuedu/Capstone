# Screen Flow — Admin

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
| Actor | Admin (`ADMIN`) |
| Platform | Web — ventourkid-web |
| Mục tiêu chính | RBAC, schools, policies, AI knowledge, CMS |

---
## Screen Inventory

| ID | Screen | Route | Mô tả | Use Cases |
|---|---|---|---|---|
| AD-01 | Admin Dashboard | `/dashboard` | Home | UC-73 |
| AD-02 | Schools | `/management/schools` | Managed schools | UC-90 |
| AD-03 | Users | `/management/users` | Accounts | UC-81 |
| AD-04 | Roles | `/management/roles` | RBAC | UC-82 |
| AD-05 | Sessions | `/management/sessions` | Sessions | UC-04–UC-05 |
| AD-06 | Audit Logs | `/management/audit-logs` | Audit | UC-81 |
| AD-07 | System Policies | `/management/system-policies` | Policies | UC-111 |
| AD-08 | Retention | `/management/retention-policies` | Retention | UC-111 |
| AD-09 | Contact CMS | `/management/contact-site` | Contact config | UC-108 |
| AD-10 | AI Assistant | `/management/ai-assistant` | AI config | UC-72 |
| AD-11 | AI Knowledge | `/management/ai-knowledge-chunks` | KB | UC-72 |
| AD-12 | Media | `/management/media` | Storage media | UC-59 |
| AD-13 | Media Review | `/management/media-review` | Moderation | UC-60 |
| AD-14 | GPS Devices | `/management/gps-devices` | Inventory | UC-86 |
| AD-15 | Blog CMS | `/management/blog-posts` | Publish blog | UC-106 |
| AD-16 | Catalogs/Resources | `destinations/…` | Platform CRUD | UC-74–UC-89 |
## Screen Flow Diagram

![Screen Flow](png/screenflow_admin.png)

<details>
<summary>PlantUML source</summary>

```plantuml
@startuml
title Admin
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
rectangle "AD-01 Dashboard\n/dashboard" as AD01 #EAD1DC
rectangle "AD-02 Schools\n/schools" as AD02 #EAD1DC
rectangle "AD-03 Users\n/users" as AD03 #EAD1DC
rectangle "AD-04 Roles\n/roles" as AD04 #EAD1DC
rectangle "AD-05 Sessions\n/sessions" as AD05 #FFF2CC
rectangle "AD-06 Audit\n/audit-logs" as AD06 #D0E0E3
rectangle "AD-07 Policies\n/system-policies" as AD07 #D0E0E3
rectangle "AD-08 Retention\n/retention-policies" as AD08 #D0E0E3
rectangle "AD-09 Contact CMS\n/contact-site" as AD09 #CFE2F3
rectangle "AD-10 AI Config\n/ai-assistant" as AD10 #CFE2F3
rectangle "AD-11 Knowledge\n/ai-knowledge-chunks" as AD11 #CFE2F3
rectangle "AD-12 Media\n/media" as AD12 #CFE2F3
rectangle "AD-13 Media Review\n/media-review" as AD13 #CFE2F3
rectangle "AD-14 GPS Devices\n/gps-devices" as AD14 #F8CBAD
rectangle "AD-15 Blog CMS\n/blog-posts" as AD15 #CFE2F3
rectangle "AD-16 Catalogs\n& Resources" as AD16 #CFE2F3

LOGIN --> AD01
AD01 --> AD02
AD01 --> AD03
AD03 --> AD04
AD01 --> AD05
AD01 --> AD06
AD01 --> AD07
AD01 --> AD08
AD01 --> AD09
AD01 --> AD10
AD10 --> AD11
AD01 --> AD12
AD12 --> AD13
AD01 --> AD14
AD01 --> AD15
AD01 --> AD16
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

### Platform admin
1. Users + Roles quản lý RBAC; schools/policies/retention cho vận hành nền tảng.
2. AI knowledge + blog/contact CMS phục vụ public site.
## Navigation Rules

| Từ | Đến | Điều kiện / ghi chú |
|---|---|---|
| AD-03 | AD-04 | Assign permissions |
| AD-10 | AD-11 | Maintain knowledge |
