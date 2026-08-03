# KTBMS-CLOSING-TDD-002 — Tour Closing Phase D FE Test Spec

**Document ID:** `KTBMS-CLOSING-TDD-002`  
**Version:** `1.4`  
**Date:** `2026-08-03`  
**Spec gốc:** `KTBMS-CLOSING-EDS-002`  
**Backend:** `KTBMS-CLOSING-EDS-001` (ADR-CLOSING-005/006/007)

## CHANGELOG

| Ngày | Người | Nội dung |
|------|-------|----------|
| 2026-07-30 | Composer | Khởi tạo TDD Phase D FE |
| 2026-08-02 | Composer | Cases DROPOFF prompt + auto bàn giao theo xe |
| 2026-08-03 | Composer | Cases quét QR / nhập mã thu hồi GPS |
| 2026-08-03 | Composer | SchoolRep feedback + TM Báo cáo sau tour |
| 2026-08-03 | Composer | Mobile Parent đánh giá sau tour |

## Manual / smoke cases

| TC | App | Steps | Expected |
|----|-----|-------|----------|
| FE-TC-001 | Web Ops | Plan IN_PROGRESS → thấy tab Báo cáo sau tour | Tab hiện |
| FE-TC-002 | Web Ops | Click header Báo cáo sau tour | Chuyển tab |
| FE-TC-003 | Web Ops | Load checklist | 3 gate UX (bàn giao HS / GPS x/y / sự cố) |
| FE-TC-004 | Web Ops | Complete khi chưa ready | Toast lỗi + failedGates |
| FE-TC-005 | Web Ops | Plan COMPLETED → report snapshot | Snapshot hiện; Feedback section luôn hiện |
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
| FE-TC-017 | Web SchoolRep | Booking COMPLETED → tab Đánh giá sau tour | Form rating + comment |
| FE-TC-018 | Web SchoolRep | Gửi feedback 5★ | Toast OK; Ops/TM thấy entry |
| FE-TC-019 | Web SchoolRep | Gửi lại | Cập nhật cùng entry (không nhân đôi) |
| FE-TC-020 | Web TM | Nav Báo cáo sau tour | List plan COMPLETED |
| FE-TC-021 | Web TM | Click row | Report + feedback + Tải Word |
| FE-TC-022 | Mobile Parent | Sau tour → Đánh giá chuyến đi | Mở `/parent/feedback?tourId=` |
| FE-TC-023 | Mobile Parent | Gửi 4★ + comment | Toast OK; Ops/TM thấy actorRole=PARENT |
| FE-TC-024 | Mobile Parent | Tour chưa COMPLETED | Báo lỗi CLS-011 / không gửi được |

## Out of scope
Automated Playwright/Flutter integration; push notification.
