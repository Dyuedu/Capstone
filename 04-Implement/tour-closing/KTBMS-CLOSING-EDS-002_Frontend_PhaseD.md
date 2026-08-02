# KTBMS-CLOSING-EDS-002 — Tour Closing Phase D Frontend (Web + Mobile)

| Field | Value |
|-------|-------|
| **Document ID** | `KTBMS-CLOSING-EDS-002` |
| **Version** | `1.2` |
| **Date** | `2026-08-03` |
| **Status** | `Draft` |
| **Parent** | `KTBMS-CLOSING-EDS-001` (Backend Phase A–C) |
| **Scope** | MVP FE: Web Operator closing tab + Mobile Guide closing screen + DROPOFF auto-prompt |

## CHANGELOG

| Ngày | Người | Nội dung |
|------|-------|----------|
| 2026-07-30 | Composer | Phase D FE MVP web + mobile |
| 2026-08-02 | Composer | Dialog sau DROPOFF; UI gộp “Bàn giao học sinh”; auto sync theo xe |
| 2026-08-03 | Composer | Thu hồi GPS: progress x/y + quét QR + nhập mã thủ công (ADR-006) |
| 2026-08-03 | Composer | Web: bỏ fallback Operator; chỉ Complete tour trên checklist |
| 2026-08-03 | Composer | Auto-complete khi gates xanh; báo cáo giàu thông tin + tải Word |

---

## 1. Tổng quan

| App | Deliverable |
|-----|-------------|
| **Web** (`ventourkid-web`) | Tab **Đóng tour**; gate UX gộp bàn giao HS; fallback manual; complete qua `POST .../closing/complete` |
| **Mobile** (`ventourkid-mobile`) | Route `/closing?tourId=`; sau complete DROPOFF → confirm nhẹ sang checklist |

## 2. Web

### Files
- `features/operation-plan/api/tourClosingApi.js`
- `features/operation-plan/components/ClosingTab.jsx`
- `opPlanUi.js` — `includeClosing` → tab Đóng tour
- `OperationPlanWorkspacePage.jsx` — tab panel + header CTA

### UX
- Plan `IN_PROGRESS`/`COMPLETED`: hiện tab Đóng tour
- Hiển thị 3 dòng gate UX: **Bàn giao học sinh** (finalAttendance∩handover), **Thu hồi GPS**, **Sự cố đã chốt**
- Bàn giao xanh khi mọi xe `handover.confirmed` **và** `finalAttendance.ok` (thường do auto DROPOFF)
- Thu hồi GPS subtitle: `x/y thiết bị đã thu hồi` từ `devices.byDevice`
- Operator trên Web: xem checklist; tour **tự Complete** khi Ready; xem báo cáo vận hành + **Tải Word**
- Sau COMPLETED: hiển thị report snapshot (auto); tải `.doc`; xem feedbacks (nếu có)

## 3. Mobile

### Files
- `lib/features/tour_closing/...` (+ `closing_device_scanner_page.dart`)
- `guide_itinerary_page.dart` — sau `completeCheckpoint` nếu `promptTourClosing` → dialog
- `guide_dashboard_page.dart` — card Đóng tour
- `offline_attendance_data_source.dart` — parse `promptTourClosing` / `completedCheckpointKind`

### UX
1. Guide điểm danh bắt buộc tại mốc **Trả HS (DROPOFF)** rồi **Hoàn thành mốc**.
2. Backend auto `syncHandoverAfterDropoff` cho xe Guide.
3. Dialog: *“Đã trả HS tại trường. Sang checklist đóng tour?”* → `/closing?tourId=`.
4. Checklist: **Bàn giao học sinh** xanh khi mọi xe trong tour đã DROPOFF; hiện `x/y xe`.
5. **Thu hồi GPS:** hiện `x/y thiết bị đã thu hồi thành công`; nút **Quét QR thiết bị** (primary); option **Nhập mã thủ công** khi không quét được. Mỗi lần return đúng device → tự tích; đủ thiết bị → gate xanh.
6. Refresh sự cố; Complete/report trên Web Operator.

## 4. Out of scope Phase D MVP
- Parent/SchoolRep feedback form UI (API sẵn)
- TM Review page closing tab
- Push notification khi ready

## 5. Verify
1. Web: plan IN_PROGRESS → tab Đóng tour → thấy progress xe bàn giao + GPS x/y
2. Mobile: complete DROPOFF → dialog → closing; khi đủ xe → bàn giao xanh
3. Multi-guide: Guide A xong xe 1 → chưa xanh; Guide B xong xe 2 → xanh
4. Mobile: quét QR GPS đúng tour → tích thiết bị; đủ y → Thu hồi GPS xanh; QR lạ → lỗi CLS-016
5. Mobile: nhập mã thủ công khi không quét được → cùng kết quả return
