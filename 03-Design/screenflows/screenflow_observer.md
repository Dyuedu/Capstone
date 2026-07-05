# Screen Flow — Observer (Người quan sát)

**Project:** VentourKids (KTBMS) | **Group:** SEP490-G70
**Platform:** Mobile (Flutter)
**Last Updated:** 2026-06-30

---

## Actor Overview

| Thuộc tính | Nội dung |
|---|---|
| Actor | Observer (Người quan sát đọc-chỉ) |
| Platform | Mobile |
| Authentication | Bắt buộc |
| Phạm vi | Chỉ đọc (read-only) – không có thao tác ghi |
| Mục tiêu chính | Theo dõi tiến trình tour, xem sự cố, xem livestream, xem media, xem điểm danh |

---

## Screen Inventory

| ID | Tên màn hình | Mô tả | Use Cases |
|---|---|---|---|
| OBS-01 | Home | Tổng quan tour đang follow | UC-OBS-01 |
| OBS-02 | Tour Progress | Tiến trình tour theo checkpoint | UC-OBS-01 |
| OBS-03 | Incident Updates | Cập nhật sự cố (không critical detail) | UC-OBS-02 |
| OBS-04 | Livestream View | Xem livestream đang active | UC-OBS-03 |
| OBS-05 | Media Gallery | Xem ảnh/video đã approved | UC-OBS-04 |
| OBS-06 | Attendance Summary | Tổng quan điểm danh (anonymized) | UC-OBS-05 |
| OBS-07 | Notifications | Thông báo updates | UC-NOT-01 |

---

## Screen Flow Diagram

```mermaid
flowchart TD
    LOGIN([Login]) --> OBS01[OBS-01: Home]

    OBS01 --> OBS02[OBS-02: Tour Progress]
    OBS01 --> OBS03[OBS-03: Incident Updates]
    OBS01 --> OBS04[OBS-04: Livestream View]
    OBS01 --> OBS05[OBS-05: Media Gallery]
    OBS01 --> OBS06[OBS-06: Attendance Summary]
    OBS01 --> OBS07[OBS-07: Notifications]

    OBS02 --> OBS03
    OBS02 --> OBS06
```

---

## Detailed Screen Flows

### Luồng 1: Xem Tour Progress
1. **OBS-01**: Danh sách tour đang follow (nếu nhiều)
2. **OBS-02**: Timeline checkpoint:
   - Checkpoint đã qua (completed, giờ thực tế)
   - Checkpoint hiện tại
   - Checkpoint sắp đến
   - Không hiển thị raw GPS data

### Luồng 2: Xem Sự cố
1. **OBS-03**: Danh sách incidents (BR-01):
   - Type, severity level, timestamp
   - Mô tả giới hạn (không hiện thông tin cá nhân học sinh)
   - Status: PENDING / ACKNOWLEDGED / RESOLVED

### Luồng 3: Xem Livestream
**Điều kiện:** Student liên kết có `LIVESTREAM_ACCESS` auth + tour đang LIVE (BR-27)
1. **OBS-04**: Danh sách livestream đang active
2. Click → xem stream
3. Chỉ xem, không thể start stream

### Luồng 4: Xem Media Gallery
**Điều kiện:** Student có `MEDIA_VISIBILITY` auth (BR-26)
1. **OBS-05**: Ảnh/video đã được approved (BR-58)
   - Grid view, thumbnail
   - Filter theo checkpoint/thời gian
   - Download nếu được phép

### Luồng 5: Xem Điểm danh
1. **OBS-06**: Tổng hợp theo checkpoint (BR-01, BR-03):
   - X/Y học sinh đã điểm danh
   - Tỷ lệ phần trăm
   - Không hiện chi tiết từng HS (privacy)

---

## Business Rules Applied

| BR-ID | Màn hình | Mô tả |
|---|---|---|
| BR-01, BR-03 | Tất cả | RBAC: chỉ xem, không ghi |
| BR-26 | OBS-05 | Media cần MEDIA_VISIBILITY auth |
| BR-27 | OBS-04 | Livestream cần LIVESTREAM_ACCESS auth + tour LIVE |
| BR-58 | OBS-05 | Chỉ xem media đã approved |
| BR-60 | OBS-04 | Recording theo retention policy |
