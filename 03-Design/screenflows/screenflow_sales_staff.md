# Screen Flow — Sales Staff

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
| Actor | Sales Staff (`SALES_STAFF`) |
| Platform | Web — ventourkid-web |
| Mục tiêu chính | Claim booking, proposal, upload/OCR contract |

---
## Screen Inventory

| ID | Screen | Route | Mô tả | Use Cases |
|---|---|---|---|---|
| SS-01 | Sales Dashboard | `/dashboard` | Overview | UC-73 |
| SS-02 | Booking Queue | `/sales/bookings` | Claim queue | UC-14, UC-15 |
| SS-03 | Offline Booking | `/sales/bookings/new` | Tạo offline | UC-13, UC-91 |
| SS-04 | Booking Detail | `/sales/bookings/:id` | Detail | UC-14–UC-16 |
| SS-05 | Create Proposal | `/sales/bookings/:id/proposal/new` | Proposal | UC-17 |
| SS-06 | Upload Contract | `/sales/bookings/:id/contract/upload` | Upload+OCR | UC-21, UC-22 |
| SS-07 | Submit Approval | `/sales/contracts/:id/submit` | TM review | UC-23, UC-92 |
| SS-08 | Contract Revenue | `/sales/contract-revenue` | Revenue | UC-73 |
| SS-09 | Sales Analytics | `/sales/analytics` | Analytics | UC-73 |
| SS-10 | Catalogs | `/destinations…` | Catalog CRUD | UC-74–UC-75 |
## Screen Flow Diagram

![Screen Flow](png/screenflow_sales_staff.png)

<details>
<summary>PlantUML source</summary>

```plantuml
@startuml
title Sales Staff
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
rectangle "SS-01 Dashboard\n/dashboard" as SS01 #FFE699
rectangle "SS-02 Booking Queue\n/sales/bookings" as SS02 #FFE699
rectangle "SS-03 Offline Booking\n/bookings/new" as SS03 #FFE699
rectangle "SS-04 Booking Detail\n/bookings/:id" as SS04 #FFE699
rectangle "SS-05 Proposal\n/proposal/new" as SS05 #FFF2CC
rectangle "SS-06 Upload Contract\n/contract/upload" as SS06 #D0E0E3
rectangle "SS-07 Submit Approval\n/contracts/:id/submit" as SS07 #FFF2CC
rectangle "SS-08 Revenue\n/contract-revenue" as SS08 #FFE699
rectangle "SS-09 Analytics\n/sales/analytics" as SS09 #FFE699
rectangle "SS-10 Catalogs\ndestinations/packages" as SS10 #CFE2F3
rectangle "Tour Manager\nContract review" as TM #FCE5CD
rectangle "CONFIRMED\nSeed OperationPlan" as WF2 #C6EFCE

LOGIN --> SS01
SS01 --> SS02
SS01 --> SS09
SS01 --> SS08
SS01 --> SS10
SS02 --> SS03
SS02 --> SS04 : Claim
SS03 --> SS04
SS04 --> SS05
SS05 --> SS06 : School accept
SS06 --> SS07 : OCR confirm
SS07 --> TM
SS07 --> WF2 : Finalized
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

### WF1 chain
1. Queue → claim → proposal → upload contract (OCR) → submit TM → finalize CONFIRMED.
2. Offline booking dùng cùng chuỗi sau khi tạo.
## Navigation Rules

| Từ | Đến | Điều kiện / ghi chú |
|---|---|---|
| SS-02 | SS-04 | Claim |
| SS-04 | SS-05 | Create proposal |
| SS-06 | SS-07 | Submit review |
