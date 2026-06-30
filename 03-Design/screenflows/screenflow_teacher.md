# Screen Flow — Teacher (Giáo viên)

**Project:** VentourKids (KTBMS) | **Group:** SEP490-G70
**Platform:** Mobile (Flutter)
**Last Updated:** 2026-06-30

---

## Actor Overview

| Thuộc tính | Nội dung |
|---|---|
| Actor | Teacher (Giáo viên / Giám sát trường) |
| Platform | Mobile |
| Authentication | Bắt buộc – tài khoản do SchoolRep tạo (BR-14) |
| Phạm vi | Chỉ học sinh trong lớp/nhóm được phân công (BR-57) |
| Mục tiêu chính | Xem HS, nhập y tế, đăng ký khuôn mặt, xem điểm danh, tracking, media, livestream |
| Offline Support | Có – BR-67 |

---

## Screen Inventory

| ID | Tên màn hình | Mô tả | Use Cases |
|---|---|---|---|
| TEA-01 | Home / Tour Overview | Tổng quan tour hôm nay của lớp | – |
| TEA-02 | Student List | Danh sách học sinh lớp mình phụ trách | UC-TEA-01 |
| TEA-03 | Student Detail | Thông tin học sinh (tên, lớp, phụ huynh) | UC-TEA-01 |
| TEA-04 | Medical Information | Xem/nhập thông tin y tế học sinh | UC-TEA-02 |
| TEA-05 | Face Enrollment | Đăng ký khuôn mặt từng học sinh | UC-TEA-03 |
| TEA-06 | Face Capture | Camera chụp ảnh mẫu khuôn mặt | UC-TEA-03 |
| TEA-07 | Face Enrollment Result | Kết quả đăng ký (quality check) | UC-TEA-03 |
| TEA-08 | Vehicle Tracking | Bản đồ vị trí xe của lớp | UC-TEA-04 |
| TEA-09 | Class Attendance Status | Tổng quan điểm danh lớp theo checkpoint | UC-TEA-05 |
| TEA-10 | Start Livestream | Khởi động livestream từ điện thoại | UC-TEA-06 |
| TEA-11 | Livestream Active | Màn hình phát livestream | UC-TEA-06 |
| TEA-12 | Upload Media | Upload ảnh/video tour | UC-TEA-07 |
| TEA-13 | Notifications | Alerts quan trọng | UC-NOT-01 |
| TEA-14 | Offline Mode | Banner offline + sync queue | UC-FLD-01 |

---

## Screen Flow Diagram

```mermaid
flowchart TD
    LOGIN([Login Mobile]) --> TEA01[TEA-01: Home / Tour Overview]

    TEA01 --> TEA02[TEA-02: Student List]
    TEA01 --> TEA08[TEA-08: Vehicle Tracking]
    TEA01 --> TEA09[TEA-09: Class Attendance Status]
    TEA01 --> TEA10[TEA-10: Start Livestream]
    TEA01 --> TEA12[TEA-12: Upload Media]
    TEA01 --> TEA13[TEA-13: Notifications]

    TEA02 --> TEA03[TEA-03: Student Detail]
    TEA03 --> TEA04[TEA-04: Medical Information]
    TEA03 --> TEA05[TEA-05: Face Enrollment]

    TEA04 -->|View only / Edit if authorized| TEA03
    
    TEA05 --> TEA06[TEA-06: Face Capture]
    TEA06 -->|Images captured| TEA07[TEA-07: Enrollment Result]
    TEA07 -->|Quality fail| TEA06
    TEA07 -->|Quality pass| TEA05

    TEA10 -->|Check authorization| TEA11[TEA-11: Livestream Active]
    TEA11 -->|Stop| TEA01

    TEA12 -->|Upload done| TEA12B[Pending Moderation Notice]
    TEA12B --> TEA01
```

---

## Detailed Screen Flows

### Luồng 1: Xem Danh sách Học sinh
1. **TEA-02**: Danh sách HS lớp mình (BR-57: chỉ lớp/nhóm được assign)
   - Ảnh đại diện, tên, trạng thái face enrollment
   - Badge màu: có medical notes, chưa enroll face
2. **TEA-03**: Chi tiết học sinh:
   - Thông tin cơ bản (tên, lớp, mã HS)
   - Liên hệ phụ huynh
   - Trạng thái authorization (face, media, livestream, tracker)
   - Face enrollment status

### Luồng 2: Nhập thông tin Y tế
**Điều kiện:** Teacher được ủy quyền bởi trường (BR-21)
1. **TEA-03** → "Thông tin y tế" → **TEA-04**
2. **TEA-04**: Xem/nhập (BR-20: chỉ authorized staff, chỉ trong tour window):
   - Dị ứng, nhóm máu, điều kiện sức khỏe
   - Hướng dẫn khẩn cấp
   - Ghi chú thuốc
3. Lưu → audit log (BR-65)
4. **Post-tour:** Dữ liệu y tế theo chính sách retention (BR-84)

### Luồng 3: Đăng ký Khuôn mặt Học sinh
**Điều kiện:** Student có `FACE_ATTENDANCE` authorization = true (BR-25)
1. **TEA-05**: Danh sách HS chưa enroll / đã enroll
2. Click HS → **TEA-06**: Camera mode
   - Hướng dẫn chụp: nhìn thẳng, nghiêng trái, nghiêng phải
   - Chụp tối thiểu 3-5 ảnh mẫu
3. **TEA-07**: Quality check (BR-62):
   - Pass (face detected, resolution OK, lighting OK) → gửi lên server embed
   - Fail → hiển thị lý do cụ thể → chụp lại
4. Enrollment success → Student face status = `ENROLLED`

### Luồng 4: Theo dõi Vị trí Xe
1. **TEA-08**: Bản đồ với tracker xe của lớp (BR-50)
   - Không xem GPS raw của HS khác
   - Xem vị trí xe hiện tại, lịch sử di chuyển hôm nay
   - ETA đến checkpoint tiếp theo

### Luồng 5: Xem Điểm danh Lớp
1. **TEA-09**: Grid học sinh theo checkpoint
   - PRESENT (xanh) / ABSENT (đỏ) / LATE (vàng) / UNVERIFIED (xám)
   - Tổng hợp: X/Y học sinh đã điểm danh
   - Link sang chi tiết AttendanceRecord nếu cần

### Luồng 6: Livestream
**Điều kiện:** Tour đang LIVE + Teacher có authorization (BR-59)
1. **TEA-10**: Kiểm tra điều kiện (network, policy, schedule)
2. Confirm bắt đầu → **TEA-11**: Livestream active
   - Hiển thị số người đang xem
   - Camera front/back switch
   - Nút Stop
3. Stop → session kết thúc, recording lưu theo retention policy (BR-60)

### Luồng 7: Upload Media
1. **TEA-12**: Chọn ảnh/video từ gallery hoặc camera
2. Hệ thống gắn tour_instance_id, uploader_role = TEACHER
3. Status = `PENDING_REVIEW` → TourOperator/Guide/TourManager duyệt (BR-58)
4. Phụ huynh chỉ thấy sau khi approved

---

## Business Rules Applied

| BR-ID | Màn hình | Mô tả |
|---|---|---|
| BR-14 | – | Account do SchoolRep tạo |
| BR-20, BR-21 | TEA-04 | Medical data chỉ view trong tour window, cần authorization |
| BR-25 | TEA-05 | Face enroll chỉ khi có FACE_ATTENDANCE auth |
| BR-57 | TEA-02 | Chỉ xem HS trong lớp/nhóm |
| BR-58 | TEA-12 | Media pending review trước khi phụ huynh xem |
| BR-59 | TEA-10 | Livestream chỉ khi authorized + tour LIVE |
| BR-60 | TEA-11 | Recording theo retention policy |
| BR-62 | TEA-07 | Face image phải pass quality threshold |
| BR-65 | TEA-04 | Audit log khi nhập y tế |
