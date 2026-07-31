# KTBMS-CLOSING-TDD-002 — Tour Closing Phase D FE Test Spec

**Document ID:** `KTBMS-CLOSING-TDD-002`  
**Version:** `1.0`  
**Date:** `2026-07-30`  
**Spec gốc:** `KTBMS-CLOSING-EDS-002`  
**Backend:** `KTBMS-CLOSING-EDS-001`

## CHANGELOG

| Ngày | Người | Nội dung |
|------|-------|----------|
| 2026-07-30 | Composer | Khởi tạo TDD Phase D FE |

## Manual / smoke cases

| TC | App | Steps | Expected |
|----|-----|-------|----------|
| FE-TC-001 | Web | Plan IN_PROGRESS → thấy tab Đóng tour | Tab hiện |
| FE-TC-002 | Web | Click header Đóng tour | Chuyển tab Đóng tour |
| FE-TC-003 | Web | Load checklist | Hiển thị 4 hard gates |
| FE-TC-004 | Web | Complete khi chưa ready | Toast lỗi + failedGates |
| FE-TC-005 | Web | Plan COMPLETED → Generate report | Snapshot hiện |
| FE-TC-006 | Mobile | Guide dashboard → Đóng tour | Mở `/closing?tourId=` |
| FE-TC-007 | Mobile | Confirm handover xe | Gate handover cập nhật |
| FE-TC-008 | Mobile | Teacher login | Home = guide dashboard |

## Out of scope
Automated Playwright/Flutter integration trong sprint này.
