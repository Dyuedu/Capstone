# Screen Flow — Guest (Public)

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
| Actor | Guest |
| Platform | Web — ventourkid-web |
| Mục tiêu chính | Khám phá catalog, blog, liên hệ, đăng ký/đăng nhập |

---
## Screen Inventory

| ID | Screen | Route | Mô tả | Use Cases |
|---|---|---|---|---|
| G-01 | Homepage | `/home` | Landing marketing | UC-74, UC-108 |
| G-02 | Tour Package List | `/tour-packages` | Catalog PUBLISHED | UC-74, UC-75 |
| G-03 | Tour Package Detail | `/tour-packages/:id` | Chi tiết package | UC-76 |
| G-04 | Blog List | `/blog` | Tin tức công khai | UC-106, UC-107 |
| G-05 | Blog Detail | `/blog/:slug` | Bài viết | UC-107 |
| G-06 | Contact | `/contact` | Form liên hệ | UC-108 |
| G-07 | AI Assistant | `/ai-assistant` | Public AI entry | UC-71 |
| G-08 | Login | `/login` | Đăng nhập | UC-01, UC-03 |
| G-09 | Register | `/register` | Đăng ký chung | UC-02 |
| G-10 | School Registration | `/register/school` | Đăng ký School Rep | UC-12 |
| G-11 | Forgot / Reset Password | `/forgot-password` | OTP reset | UC-06 |
| G-12 | Invite Landing | `/invite/:token` | Chấp nhận lời mời | UC-43 |
| G-13 | Public Consent | `/consent/:token` | Consent không login | UC-30 |
| G-14 | Legal | `/privacy-policy` | Chính sách | UC-09–UC-11 |
## Screen Flow Diagram

![Screen Flow](png/screenflow_guest.png)

<details>
<summary>PlantUML source</summary>

```plantuml
@startuml
title Guest (Public)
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

rectangle "START\nTruy cập website" as START #D9EAD3
rectangle "G-01 Homepage\n/home" as G01 #CFE2F3
rectangle "G-02 Tour Packages\n/tour-packages" as G02 #CFE2F3
rectangle "G-03 Package Detail\n/tour-packages/:id" as G03 #CFE2F3
rectangle "G-04 Blog\n/blog" as G04 #CFE2F3
rectangle "G-05 Blog Detail\n/blog/:slug" as G05 #CFE2F3
rectangle "G-06 Contact\n/contact" as G06 #CFE2F3
rectangle "G-07 AI Assistant\n/ai-assistant" as G07 #CFE2F3
rectangle "G-08 Login\n/login" as G08 #FFF2CC
rectangle "G-09 Register\n/register" as G09 #FFF2CC
rectangle "G-10 School Register\n/register/school" as G10 #FFF2CC
rectangle "G-11 Forgot/Reset\n/forgot-password" as G11 #FFF2CC
rectangle "G-12 Invite\n/invite/:token" as G12 #FFF2CC
rectangle "G-13 Public Consent\n/consent/:token" as G13 #D9D2E9
rectangle "Dashboard\n(theo role)" as ROLE #C6EFCE
rectangle "Parent Mobile\nDashboard" as PARENT #FCE5CD

START --> G01
G01 --> G02
G01 --> G04
G01 --> G06
G01 --> G07
G01 --> G08
G02 --> G03
G04 --> G05
G03 --> G08 : Book tour
G03 --> G10 : School Rep
G08 --> G09
G08 --> G10
G08 --> G11
G08 --> ROLE : Auth OK
G12 --> G08
G13 --> PARENT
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

### Browse catalog
1. Guest mở `/home` → Tour Packages → `/tour-packages` → detail.
2. CTA đặt tour → `/login` hoặc `/register/school`.

### Auth & deep links
1. `/invite/:token` và `/consent/:token` là entry công khai.
2. Login thành công → dashboard theo role.
## Navigation Rules

| Từ | Đến | Điều kiện / ghi chú |
|---|---|---|
| G-01 | G-02 | Menu Tour Packages |
| G-03 | G-08 / G-10 | CTA đặt tour |
| G-08 | Role dashboard | Login OK |
