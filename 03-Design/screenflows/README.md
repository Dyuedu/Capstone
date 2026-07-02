# Screen Flows & Mockups — VentourKids (KTBMS)

**Project:** VentourKids – Kids' Tour Booking and Monitoring System
**Group:** SEP490-G70 | **Version:** 1.0 | **Date:** 2026-06-30

---

## Actors & Platforms

| Actor | Platform | Screen Flow | Số màn hình |
|---|---|---|---|
| Guest (Public) | Web | [screenflow_guest.md](screenflow_guest.md) | 10 |
| School Representative | Web | [screenflow_school_representative.md](screenflow_school_representative.md) | 16 |
| Sales Staff | Web | [screenflow_sales_staff.md](screenflow_sales_staff.md) | 11 |
| Tour Manager | Web | [screenflow_tour_manager.md](screenflow_tour_manager.md) | 16 |
| Tour Operator Staff | Web | [screenflow_tour_operator.md](screenflow_tour_operator.md) | 20 |
| Admin | Web | [screenflow_admin.md](screenflow_admin.md) | 10 |
| Tour Guide | Mobile | [screenflow_tour_guide.md](screenflow_tour_guide.md) | 14 |
| Teacher | Mobile | [screenflow_teacher.md](screenflow_teacher.md) | 14 |
| Parent | Mobile | [screenflow_parent.md](screenflow_parent.md) | 19 |
| Observer | Mobile | [screenflow_observer.md](screenflow_observer.md) | 7 |

---

## Mockups

| File | Nội dung |
|---|---|
| [../mockups/mockup_web_public.md](../mockups/mockup_web_public.md) | Homepage, Tour List, Tour Detail, Login, AI Chatbot |
| [../mockups/mockup_web_sales_booking.md](../mockups/mockup_web_sales_booking.md) | Create Booking, Booking Detail, Proposal Review, Roster Validation |
| [../mockups/mockup_web_operations.md](../mockups/mockup_web_operations.md) | Live Dashboard, Plan Builder, Plan Review, Incident Detail, Media Queue |
| [../mockups/mockup_mobile_parent.md](../mockups/mockup_mobile_parent.md) | Parent Home, Link Child, Authorization Status, Trip Info, Notifications |
| [../mockups/mockup_mobile_tour_guide.md](../mockups/mockup_mobile_tour_guide.md) | Guide Home, Face Attendance, Incident Report, Tracker Replacement, Teacher Screens |

---

## Workflows

| File | Nội dung |
|---|---|
| [../workflows/workflow_booking.md](../workflows/workflow_booking.md) | Booking Request → Proposal → Contract → Tour Confirmation |
| [../workflows/workflow_operation_planning.md](../workflows/workflow_operation_planning.md) | Operation Plan: Create → Submit → Approve → Lock |
| [../workflows/workflow_field_execution.md](../workflows/workflow_field_execution.md) | Tour LIVE: Attendance, GPS Tracking, Offline Ops, Tracker Replacement |
| [../workflows/workflow_incident_media.md](../workflows/workflow_incident_media.md) | Incident Lifecycle, Missing Student Escalation, Media Moderation, Livestream |
| [../workflows/workflow_consent_authorization.md](../workflows/workflow_consent_authorization.md) | Parent-Child Linking, Authorization Records, Face Enrollment |

---

## Cross-Reference: Actor → Key Workflows

| Actor | Booking | Op Planning | Field Exec | Incident | Media | Authorization |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| Guest | – | – | – | – | – | – |
| School Rep | ✅ Create/Accept | ✅ View/Confirm | – | – | – | ✅ Set auth |
| Sales Staff | ✅ Process | – | – | – | – | – |
| Tour Manager | ✅ Approve/Confirm | ✅ Approve | ✅ Monitor | ✅ Manage | ✅ Review | – |
| Tour Operator | – | ✅ Create/Submit | ✅ Dashboard | ✅ Coordinate | ✅ Moderate | – |
| Tour Guide | – | – | ✅ Attendance | ✅ Report | ✅ Upload | – |
| Teacher | – | – | ✅ Attendance | – | ✅ Upload | ✅ Enroll face |
| Parent | – | – | ✅ View trip | ✅ View | ✅ Upload/View | ✅ View status |
| Observer | – | – | ✅ View | ✅ View | ✅ View | – |
| Admin | – | – | – | – | – | ✅ Manage policies |
