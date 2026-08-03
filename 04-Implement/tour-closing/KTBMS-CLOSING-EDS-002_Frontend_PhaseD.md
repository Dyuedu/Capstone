# KTBMS-CLOSING-EDS-002 — Tour Closing Phase D Frontend (Web + Mobile)

| Field | Value |
|-------|-------|
| **Document ID** | `KTBMS-CLOSING-EDS-002` |
| **Version** | `1.4` |
| **Date** | `2026-08-03` |
| **Status** | `Draft` |
| **Parent** | `KTBMS-CLOSING-EDS-001` (Backend Phase A–C) |
| **Scope** | Web Operator closing + SchoolRep feedback + TM post-tour reports + Mobile Guide closing |

## CHANGELOG

| Ngày | Người | Nội dung |
|------|-------|----------|
| 2026-07-30 | Composer | Phase D FE MVP web + mobile |
| 2026-08-02 | Composer | Dialog sau DROPOFF; UI gộp “Bàn giao học sinh”; auto sync theo xe |
| 2026-08-03 | Composer | Thu hồi GPS: progress x/y + quét QR + nhập mã thủ công (ADR-006) |
| 2026-08-03 | Composer | Web: bỏ fallback Operator; chỉ Complete tour trên checklist |
| 2026-08-03 | Composer | Auto-complete khi gates xanh; báo cáo giàu thông tin + tải Word |
| 2026-08-03 | Composer | SchoolRep form feedback; TM list/detail Báo cáo sau tour + feedback |
| 2026-08-03 | Composer | Mobile Parent: đánh giá sau tour (BR-107) |

---

## 1. Tổng quan

| App | Deliverable |
|-----|-------------|
| **Web Operator** | Tab **Báo cáo sau tour**; checklist; auto-complete; report + Word; xem feedback |
| **Web SchoolRep** | Booking detail → tab **Đánh giá sau tour** (rating 1–5 + comment) khi COMPLETED |
| **Web Tour Manager** | Nav **Báo cáo sau tour** → list plan COMPLETED → chi tiết report + feedback |
| **Mobile Parent** | Dashboard → **Sau tour** → **Đánh giá chuyến đi** (`/parent/feedback?tourId=`) |
| **Mobile Guide** | Route `/closing?tourId=`; sau DROPOFF → dialog checklist |

## 2. Web Operator

### Files
- `features/operation-plan/api/tourClosingApi.js`
- `features/operation-plan/components/ClosingTab.jsx` (`ClosingReportView` export)
- `opPlanUi.js` — `includeClosing` → tab Báo cáo sau tour
- `OperationPlanWorkspacePage.jsx`

### UX
- Plan `IN_PROGRESS`/`COMPLETED`: tab **Báo cáo sau tour**
- Gate UX: Bàn giao HS, Thu hồi GPS, Sự cố
- Auto Complete khi Ready; report + Tải Word
- Mục **Feedback đã nhận** luôn hiện (rỗng → placeholder)

## 3. Web SchoolRep (BR-107)

### Files
- `booking/pages/schoolRep/BookingDetailPage.jsx` — tab **Đánh giá sau tour**
- `booking/pages/schoolRep/PostTourFeedbackPanel.jsx`
- Load `getOperationPlanByBooking` khi booking `CONFIRMED|ONGOING|COMPLETED`

### UX
1. Booking COMPLETED → tab Đánh giá sau tour
2. Form sao 1–5 + comment → `POST .../closing/feedback`
3. Re-submit cập nhật feedback của chính SchoolRep

## 4. Web Tour Manager

### Routes
| Path | Page |
|------|------|
| `/tour-manager/post-tour-reports` | List plan `COMPLETED` |
| `/tour-manager/operation-plans/:id/post-tour-report` | Report snapshot + feedback + Tải Word |

### Files
- `CompletedTourReportsPage.jsx`
- `CompletedTourReportDetailPage.jsx`
- Nav: `DashboardLayout` — **Báo cáo sau tour** (`OPERATIONPLAN_VIEW`)

### UX
1. TM mở **Báo cáo sau tour** → bảng tour đã hoàn tất
2. Click row → xem báo cáo vận hành + feedback SchoolRep/Parent
3. Có thể tải Word

## 5. Mobile Parent (BR-107)

### Files
- `parent_dashboard_remote_data_source*.dart` — `GET .../tours/history`
- `parent_dashboard_repository_impl.dart` — map history + grace fallback từ `operationPlanId`
- `tour_closing_remote_data_source.dart` — `submitFeedback`
- `parent_post_tour_feedback_page.dart` — form sao 1–5 + comment
- `router.dart` — `/parent/feedback?tourId=&tourName=`
- `parent_dashboard_page.dart` — panel **Lịch sử sau tour** → CTA **Đánh giá chuyến đi**

### UX
1. Parent mở quick action **Sau tour** (lịch sử sau tour)
2. Mỗi tour đã đóng: nút **Đánh giá chuyến đi**
3. Form rating + nhận xét → `POST .../closing/feedback` (role JWT PARENT)
4. Re-submit cập nhật entry của Parent; Ops/TM/School thấy trên web

## 6. Mobile Guide

### Files
- `lib/features/tour_closing/...` (+ `closing_device_scanner_page.dart`)
- `guide_itinerary_page.dart` — dialog sau DROPOFF

### UX
(giữ như trước — Guide checklist; không form feedback Parent trên `/closing`)

## 7. Out of scope
- Push notification khi ready / khi có feedback mới

## 8. Verify
1. Operator: COMPLETED → tab Báo cáo sau tour → feedback section
2. SchoolRep: booking COMPLETED → Đánh giá sau tour → gửi rating
3. TM: nav Báo cáo sau tour → list → detail + Word
4. **Parent mobile:** Sau tour → Đánh giá → gửi → hiện trên Ops/TM
5. Mobile Guide: DROPOFF → closing (không đổi)
6. Feedback role spoof: body `actorRole` bị bỏ qua — dùng JWT
