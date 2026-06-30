# Screen Flow — Parent (Phụ huynh)

**Project:** VentourKids (KTBMS) | **Group:** SEP490-G70
**Platform:** Mobile (Flutter)
**Last Updated:** 2026-06-30

---

## Actor Overview

| Thuộc tính | Nội dung |
|---|---|
| Actor | Parent (Phụ huynh) |
| Platform | Mobile |
| Authentication | Bắt buộc – tự đăng ký |
| Phạm vi | Chỉ thấy thông tin của con mình (BR-17, BR-22) |
| Mục tiêu chính | Theo dõi tour của con, xem authorization status, nhận thông báo, upload media (nếu đi cùng), xem lịch sử |

---

## Screen Inventory

| ID | Tên màn hình | Mô tả | Use Cases |
|---|---|---|---|
| PAR-01 | Onboarding / Welcome | Hướng dẫn lần đầu + link con | – |
| PAR-02 | Link Child | Form liên kết với học sinh | UC-PAR-01 |
| PAR-03 | Link Child Result | Kết quả xác thực liên kết | UC-PAR-01 |
| PAR-04 | Home Dashboard | Tổng quan: con đang ở đâu, thông báo mới | – |
| PAR-05 | Child Profile | Thông tin học sinh đã link | UC-PAR-02 |
| PAR-06 | Participation Documents | Xem trạng thái hồ sơ tham gia | UC-PAR-03 |
| PAR-07 | Authorization Status | Xem trạng thái 4 loại ủy quyền | UC-PAR-04 through PAR-07 |
| PAR-08 | Face Auth Detail | Chi tiết trạng thái ủy quyền face | UC-PAR-05, PAR-12 |
| PAR-09 | Media Auth Detail | Chi tiết ủy quyền media/livestream | UC-PAR-06 |
| PAR-10 | Tracker Auth Detail | Chi tiết ủy quyền tracker | UC-PAR-07 |
| PAR-11 | Trip Information | Thông tin chuyến đi đang active | UC-PAR-08 |
| PAR-12 | Child Incident Reports | Sự cố liên quan đến con | UC-PAR-09 |
| PAR-13 | Upload Media | Upload ảnh/video (chỉ nếu đi cùng) | UC-PAR-10 |
| PAR-14 | Start Livestream | Bắt đầu livestream (đi cùng) | UC-PAR-11 |
| PAR-15 | Livestream Active | Phát livestream | UC-PAR-11 |
| PAR-16 | Post-tour History | Xem lịch sử chuyến đi sau tour | UC-PAR-13 |
| PAR-17 | Notifications | Thông báo theo priority | UC-NOT-01 |
| PAR-18 | Profile & Settings | Thông tin tài khoản, thông báo | UC-ACC-01 |
| PAR-19 | Data Erasure Request | Yêu cầu xóa dữ liệu cá nhân | UC-ACC-03 |

---

## Screen Flow Diagram

```mermaid
flowchart TD
    REGISTER([Register / Login]) --> PAR01[PAR-01: Onboarding]

    PAR01 -->|Chưa link con| PAR02[PAR-02: Link Child]
    PAR01 -->|Đã link| PAR04[PAR-04: Home Dashboard]
    PAR02 --> PAR03[PAR-03: Link Result]
    PAR03 -->|Success| PAR04
    PAR03 -->|Failed| PAR02

    PAR04 --> PAR05[PAR-05: Child Profile]
    PAR04 --> PAR11[PAR-11: Trip Information]
    PAR04 --> PAR12[PAR-12: Child Incident Reports]
    PAR04 --> PAR17[PAR-17: Notifications]
    PAR04 --> PAR18[PAR-18: Profile & Settings]

    PAR05 --> PAR06[PAR-06: Participation Documents]
    PAR05 --> PAR07[PAR-07: Authorization Status]
    PAR07 --> PAR08[PAR-08: Face Auth Detail]
    PAR07 --> PAR09[PAR-09: Media Auth Detail]
    PAR07 --> PAR10[PAR-10: Tracker Auth Detail]

    PAR11 -->|Đang LIVE tour| LIVE_FEATURES
    LIVE_FEATURES --> PAR13[PAR-13: Upload Media]
    LIVE_FEATURES --> PAR14[PAR-14: Start Livestream]
    PAR14 --> PAR15[PAR-15: Livestream Active]
    PAR15 -->|Stop| PAR11

    PAR04 --> PAR16[PAR-16: Post-tour History]

    PAR18 --> PAR19[PAR-19: Data Erasure Request]
```

---

## Detailed Screen Flows

### Luồng 1: Đăng ký & Liên kết Con
**Lần đầu sử dụng:**
1. **PAR-01**: Onboarding screens giải thích chức năng
2. **PAR-02**: Form liên kết con (BR-16):
   - **Cách 1:** Nhập số CCCD/định danh cá nhân của con
   - **Cách 2:** Nhập mã HS nội bộ trường + ngày sinh + số điện thoại đăng ký
3. **PAR-03**: Kết quả:
   - **Thành công:** Hiện thông tin con để xác nhận
   - **Thất bại:** Không khớp roster → thông báo cụ thể lý do (BR-18)
4. Một phụ huynh có thể link tối đa 2 con, 1 con tối đa 2 phụ huynh (BR-17)

### Luồng 2: Xem Trạng thái Ủy quyền
1. **PAR-07**: Trang tổng quan 4 loại authorization:
   - Face Attendance: ✓ Authorized / ✗ Not Authorized
   - Media Visibility: ✓ / ✗
   - Livestream Access: ✓ / ✗
   - Individual Tracker: ✓ / ✗
2. **Quan trọng (BR-24):** Phụ huynh chỉ **XEM** trạng thái, KHÔNG thể thay đổi
   - Authorization được set bởi nhà trường qua paper-based process
3. **PAR-08**: Face detail – trạng thái enrollment (ENROLLED / NOT_ENROLLED)

### Luồng 3: Theo dõi Chuyến đi (Tour đang LIVE)
1. **PAR-11 Trip Information** (BR-50, BR-72):
   - Tóm tắt vị trí xe (không phải GPS raw – BR-50)
   - Checkpoint hiện tại và tiếp theo
   - Trạng thái điểm danh của con (PRESENT/ABSENT)
   - Nếu có individual tracker authorized → xem tracker status summary (BR-51)
   - Album media đã approved (BR-58)
   - Livestream đang active (nếu con có LIVESTREAM_ACCESS auth – BR-27)

### Luồng 4: Xem Sự cố
1. **PAR-12**: Danh sách incidents liên quan đến con (nếu có)
   - Type, severity, thời gian, mô tả
   - Status (PENDING/ACKNOWLEDGED/RESOLVED)
   - Giới hạn thông tin theo cấu hình bảo mật (BR-20)

### Luồng 5: Upload Media (Accompanying Parent)
**Điều kiện:** Phụ huynh đang đi cùng đoàn + student có MEDIA_VISIBILITY auth (BR-26)
1. **PAR-13**: Chọn ảnh/video
2. Upload → status `PENDING_REVIEW` → chờ moderation (BR-58)
3. Notification khi approved

### Luồng 6: Livestream (Accompanying Parent)
**Điều kiện:** Student có LIVESTREAM_ACCESS auth + tour đang LIVE (BR-27, BR-59)
1. **PAR-14**: Kiểm tra điều kiện, confirm bắt đầu
2. **PAR-15**: Phát livestream, Observer/Parent khác có auth xem được
3. Stop → session `ENDED`, recording lưu (BR-60)

### Luồng 7: Xem Lịch sử Sau Tour
1. **PAR-16**: Chỉ xem trong retention window (BR-72)
   - Điểm danh, sự cố, media đã approved
   - Real-time data (GPS, live attendance) không khả dụng sau khi tour đóng
   - Livestream recording nếu còn trong retention (BR-60)

---

## Business Rules Applied

| BR-ID | Màn hình | Mô tả |
|---|---|---|
| BR-16 | PAR-02 | Link qua CCCD hoặc code+DOB+phone |
| BR-17 | PAR-02 | Max 2 phụ huynh/con, phụ huynh có thể link nhiều con |
| BR-18 | PAR-03 | Phải khớp với roster |
| BR-20, BR-22 | PAR-12 | Medical data giới hạn |
| BR-24 | PAR-07 | Parent chỉ xem authorization status |
| BR-26 | PAR-13 | Upload media cần MEDIA_VISIBILITY auth |
| BR-27 | PAR-14, PAR-11 | Livestream cần LIVESTREAM_ACCESS auth |
| BR-50, BR-51 | PAR-11 | Tracking limited: tóm tắt vị trí, không raw GPS |
| BR-58 | PAR-11, PAR-13 | Media phải qua moderation |
| BR-60 | PAR-16 | Recording theo retention policy |
| BR-70 | PAR-19 | Parent có thể request data erasure |
| BR-72 | PAR-11, PAR-16 | Post-tour access giới hạn theo retention |
