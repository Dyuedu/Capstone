# Screen Flow — Tour Guide (Hướng dẫn viên Tour)

**Project:** VentourKids (KTBMS) | **Group:** SEP490-G70
**Platform:** Mobile (Flutter)
**Last Updated:** 2026-06-30

---

## Actor Overview

| Thuộc tính | Nội dung |
|---|---|
| Actor | Tour Guide |
| Platform | Mobile |
| Authentication | Bắt buộc |
| Phạm vi | Chỉ học sinh trong xe/nhóm được phân công (BR-33) |
| Mục tiêu chính | Điểm danh tại checkpoint, báo cáo sự cố, cập nhật trạng thái, thay thiết bị tracker |
| Offline Support | Có – BR-67 |

---

## Screen Inventory

| ID | Tên màn hình | Mô tả | Use Cases |
|---|---|---|---|
| GUI-01 | Home / Tour Overview | Tour được phân công hôm nay | UC-GUI-01 |
| GUI-02 | Checkpoint List | Danh sách checkpoints theo lịch trình | UC-GUI-04 |
| GUI-03 | Checkpoint Detail | Chi tiết checkpoint + attendance session | UC-GUI-04 |
| GUI-04 | Start Attendance | Khởi động phiên điểm danh tại checkpoint | UC-ATT-01 |
| GUI-05 | Face Attendance Camera | Camera capture khuôn mặt | UC-ATT-02 |
| GUI-06 | Face Results Review | Xem kết quả face recognition + confidence score | UC-ATT-03 |
| GUI-07 | Manual Attendance | Điểm danh thủ công / override | UC-GUI-02, UC-ATT-04 |
| GUI-08 | Close Attendance | Xác nhận đóng phiên điểm danh | UC-ATT-05 |
| GUI-09 | Report Incident | Form báo cáo sự cố | UC-GUI-03, UC-INC-01 |
| GUI-10 | Attach Evidence | Đính kèm ảnh/video bằng chứng | UC-INC-02 |
| GUI-11 | Student List | Danh sách học sinh trong xe/nhóm | – |
| GUI-12 | Replace Tracker | Scan QR để thay thiết bị tracker | UC-GUI-06 |
| GUI-13 | Notifications | Alerts sự cố, lệnh escalation | UC-NOT-01 |
| GUI-14 | Offline Mode | Banner offline + queue sync | UC-FLD-01 |

---

## Screen Flow Diagram

```mermaid
flowchart TD
    LOGIN([Login Mobile]) --> GUI01[GUI-01: Home / Tour Overview]

    GUI01 --> GUI02[GUI-02: Checkpoint List]
    GUI01 --> GUI11[GUI-11: Student List]
    GUI01 --> GUI09[GUI-09: Report Incident]
    GUI01 --> GUI12[GUI-12: Replace Tracker]
    GUI01 --> GUI13[GUI-13: Notifications]

    GUI02 --> GUI03[GUI-03: Checkpoint Detail]
    GUI03 --> GUI04[GUI-04: Start Attendance]

    GUI04 -->|Face auth available| GUI05[GUI-05: Face Camera]
    GUI04 -->|Manual only| GUI07[GUI-07: Manual Attendance]

    GUI05 --> GUI06[GUI-06: Face Results Review]
    GUI06 -->|Confirm suggestions| GUI07
    GUI06 -->|All confirmed| GUI08[GUI-08: Close Attendance]

    GUI07 -->|Override| GUI07
    GUI07 -->|All done| GUI08
    GUI08 --> GUI02

    GUI09 --> GUI10[GUI-10: Attach Evidence]
    GUI10 --> GUI09
    GUI09 -->|Submit| GUI13

    GUI12 -->|Scan QR old device| GUI12B[GUI-12: Confirm Replacement]
    GUI12B -->|Scan QR new device| GUI12C[GUI-12: Replacement Done]

    GUI01 --> GUI14[GUI-14: Offline Mode]
    GUI14 -->|Sync khi có mạng| GUI01
```

---

## Detailed Screen Flows

### Luồng 1: Điểm danh tại Checkpoint
1. **GUI-01**: Chọn checkpoint từ lịch trình
2. **GUI-03**: Xem thông tin checkpoint (giờ đến, hoạt động)
3. **GUI-04**: "Bắt đầu điểm danh" → AttendanceSession `OPEN` (BR-38: phải link với checkpoint hợp lệ)

**Nhánh A – Face Attendance** (BR-40: phải có authorization + enrollment):
4. **GUI-05**: Camera capture lần lượt hoặc batch
5. **GUI-06**: Xem kết quả:
   - Danh sách HS với confidence score
   - Màu xanh (≥ threshold) / Vàng (cần review) / Đỏ (không nhận ra)
   - Guide review và confirm/reject từng gợi ý (BR-39: face chỉ là gợi ý)
6. **GUI-07**: Override các trường hợp cần thiết (BR-41: bắt buộc nhập lý do)
7. **GUI-08**: Đóng phiên (BR-42: phải đóng trước khi finalize)

**Nhánh B – Manual Only:**
4. **GUI-07**: Tick từng học sinh → PRESENT / ABSENT / LATE / EXCUSED
5. Override: nhập lý do bắt buộc
6. **GUI-08**: Đóng phiên

### Luồng 2: Báo cáo Sự cố
1. **GUI-09**: Form sự cố (BR-44):
   - Loại: MEDICAL / MISSING / ACCIDENT / BEHAVIORAL / ...
   - Mức độ: LOW / MEDIUM / HIGH / CRITICAL
   - Giờ xảy ra, vị trí, mô tả
   - Học sinh liên quan
2. **GUI-10**: Đính kèm ảnh/video (tùy chọn)
3. Submit → TourManager và tất cả Guides nhận notification

**Special: Missing Student**
- Chọn loại MISSING_STUDENT → **EMG escalation tự động** (BR-43)
- TourManager nhận CRITICAL alert ngay lập tức
- Auto-escalate severity sau timer nếu chưa resolve

### Luồng 3: Thay thế Tracker (Offline OK)
1. **GUI-12**: Scan QR code thiết bị cũ (bị hỏng/hết pin)
2. Confirm: "Thiết bị [ID] đang gán cho [xe/HS]"
3. Scan QR code thiết bị mới từ kho dự phòng
4. Confirm replacement → ghi log (BR-48): old device, new device, actor, timestamp, reason
5. Nếu offline → queue vào OfflineOperation, sync khi có mạng (BR-67)

### Luồng 4: Offline Mode
1. **GUI-14** hiện banner "Đang offline – dữ liệu sẽ đồng bộ khi có mạng"
2. Guide vẫn làm được:
   - Điểm danh thủ công (lưu local)
   - Báo cáo sự cố (lưu local)
   - Cập nhật checkpoint status (lưu local)
   - Thay tracker qua QR (lưu local)
3. Khi có mạng → auto sync OfflineOperation queue

---

## Business Rules Applied

| BR-ID | Màn hình | Mô tả |
|---|---|---|
| BR-38 | GUI-04 | Session phải gắn với checkpoint hợp lệ |
| BR-39 | GUI-06 | Face chỉ là gợi ý, cần confirm thủ công |
| BR-40 | GUI-05 | Face chỉ cho HS có authorization + enrollment |
| BR-41 | GUI-07 | Override bắt buộc lý do + audit |
| BR-42 | GUI-08 | Phải đóng session trước khi finalize |
| BR-43 | GUI-09 | Missing → CRITICAL alert ngay |
| BR-44 | GUI-09 | Sự cố đủ: type, severity, time, location, actor |
| BR-48 | GUI-12 | Tracker replacement qua QR, ghi log đầy đủ |
| BR-67 | GUI-14 | Offline support: attendance, incident, checkpoint, tracker |
