# KTBMS-CLOSING-TDD-002 — Tour Closing Phase D FE Test Spec

**Document ID:** `KTBMS-CLOSING-TDD-002`  
**Version:** `1.2`  
**Date:** `2026-08-03`  
**Spec gốc:** `KTBMS-CLOSING-EDS-002`  
**Backend:** `KTBMS-CLOSING-EDS-001` (ADR-CLOSING-005/006)

## CHANGELOG

| Ngày | Người | Nội dung |
|------|-------|----------|
| 2026-07-30 | Composer | Khởi tạo TDD Phase D FE |
| 2026-08-02 | Composer | Cases DROPOFF prompt + auto bàn giao theo xe |
| 2026-08-03 | Composer | Cases quét QR / nhập mã thu hồi GPS |

## Manual / smoke cases

| TC | App | Steps | Expected |
|----|-----|-------|----------|
| FE-TC-001 | Web | Plan IN_PROGRESS → thấy tab Đóng tour | Tab hiện |
| FE-TC-002 | Web | Click header Đóng tour | Chuyển tab Đóng tour |
| FE-TC-003 | Web | Load checklist | 3 gate UX (bàn giao HS / GPS x/y / sự cố) |
| FE-TC-004 | Web | Complete khi chưa ready | Toast lỗi + failedGates |
| FE-TC-005 | Web | Plan COMPLETED → Generate report | Snapshot hiện |
| FE-TC-006 | Mobile | Guide dashboard → Đóng tour | Mở `/closing?tourId=` |
| FE-TC-007 | Mobile | Complete DROPOFF sau điểm danh | Dialog “Sang checklist đóng tour?” |
| FE-TC-008 | Mobile | Đồng ý dialog | Mở `/closing?tourId=` |
| FE-TC-009 | API/Mobile | Guide A DROPOFF xe 1 (tour 2 xe) | Handover xe 1 confirmed; gate bàn giao chưa xanh |
| FE-TC-010 | API/Mobile | Guide B DROPOFF xe 2 | Handover ok + finalAttendance ok → bàn giao xanh |
| FE-TC-011 | Backend | `syncHandoverAfterDropoff` unit | CLS test xanh cả 2 gate khi 1 xe |
| FE-TC-012 | Mobile | Teacher login | Home = guide dashboard |
| FE-TC-013 | Mobile | Quét QR GPS đúng tour | Thiết bị tích; progress tăng |
| FE-TC-014 | Mobile | Quét đủ mọi GPS | Thu hồi GPS xanh |
| FE-TC-015 | Mobile | Nhập mã thủ công | Cùng effect return như QR |
| FE-TC-016 | Mobile | Quét QR không thuộc tour | Snackbar lỗi / CLS-016 |

## Out of scope
Automated Playwright/Flutter integration trong sprint này.
