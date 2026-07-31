# KTBMS-CLOSING-EDS-002 — Tour Closing Phase D Frontend (Web + Mobile)

| Field | Value |
|-------|-------|
| **Document ID** | `KTBMS-CLOSING-EDS-002` |
| **Version** | `1.0` |
| **Date** | `2026-07-30` |
| **Status** | `Draft` |
| **Parent** | `KTBMS-CLOSING-EDS-001` (Backend Phase A–C) |
| **Scope** | MVP FE: Web Operator closing tab + Mobile Guide/Teacher closing screen |

## CHANGELOG

| Ngày | Người | Nội dung |
|------|-------|----------|
| 2026-07-30 | Composer | Phase D FE MVP web + mobile |

---

## 1. Tổng quan

| App | Deliverable |
|-----|-------------|
| **Web** (`ventourkid-web`) | Tab **Đóng tour** trên Op Plan Workspace; API `tourClosingApi.js`; complete qua `POST .../closing/complete` |
| **Mobile** (`ventourkid-mobile`) | Route `/closing?tourId=`; Guide dashboard card; TEACHER home → guide dashboard |

## 2. Web

### Files
- `features/operation-plan/api/tourClosingApi.js`
- `features/operation-plan/components/ClosingTab.jsx`
- `opPlanUi.js` — `includeClosing` → tab Đóng tour
- `OperationPlanWorkspacePage.jsx` — tab panel + header CTA
- `ReadyCheckTab.jsx` — complete dùng `completeTourClosing`

### UX
- Plan `IN_PROGRESS`/`COMPLETED`: hiện tab Đóng tour
- Ops: chốt điểm danh / handover / GPS / refresh incidents / complete
- Sau COMPLETED: generate / approve / reject report; xem feedbacks

## 3. Mobile

### Files
- `lib/features/tour_closing/data/datasources/tour_closing_remote_data_source.dart`
- `lib/features/tour_closing/presentation/views/tour_closing_page.dart`
- `lib/app/providers.dart` — `tourClosingRemoteDataSourceProvider`
- `lib/app/router.dart` — `/closing`, TEACHER → `/guide/dashboard`
- `guide_dashboard_page.dart` — card Đóng tour

### UX
- Guide/Teacher: gates status, final attendance, handover, return/inspect GPS, refresh incidents
- Complete/report ở Web Operator (MVP)

## 4. Out of scope Phase D MVP
- Parent/SchoolRep feedback form UI (API sẵn — form sau)
- TM Review page closing tab
- Push notification khi ready

## 5. Verify
1. Web: mở plan IN_PROGRESS → tab Đóng tour → load checklist
2. Mobile Guide: card Đóng tour → `/closing?tourId=`
