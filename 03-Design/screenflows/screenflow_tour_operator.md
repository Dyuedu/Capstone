# Screen Flow — Tour Operator Staff (Nhân viên Vận hành Tour)

**Project:** VentourKids (KTBMS) | **Group:** SEP490-G70
**Platform:** Web Portal
**Last Updated:** 2026-06-30

---

## Actor Overview

| Thuộc tính | Nội dung |
|---|---|
| Actor | Tour Operator Staff |
| Platform | Web |
| Authentication | Bắt buộc |
| Mục tiêu chính | Lập kế hoạch vận hành, phân công xe/guide, quản lý tracker, giám sát tour, quản lý media, tạo báo cáo |

---

## Screen Inventory

| ID | Tên màn hình | Mô tả | Use Cases |
|---|---|---|---|
| OPS-01 | Dashboard | Tour được assign, tasks đang pending | UC-OPS-11 |
| OPS-02 | Assigned Tour List | Danh sách tour được phân công | UC-OPS-01 |
| OPS-03 | Tour Detail | Thông tin tour, booking, danh sách HS | UC-OPS-01 |
| OPS-04 | Create Operation Plan | Khởi tạo kế hoạch vận hành | UC-OPS-02 |
| OPS-05 | Prepare Itinerary | Lập lịch trình theo checkpoint | UC-OPS-03 |
| OPS-06 | Assign Vehicle | Phân công xe và tài xế | UC-OPS-04 |
| OPS-07 | Assign Tour Guide | Phân công hướng dẫn viên | UC-OPS-05 |
| OPS-08 | Assign Vehicle Tracker | Gán tracker GPS cho xe | UC-OPS-06 |
| OPS-09 | Individual Tracker Plan | Lập danh sách HS cần tracker riêng | UC-OPS-07 |
| OPS-10 | Prepare Attendance List | Chuẩn bị danh sách điểm danh | UC-OPS-08 |
| OPS-11 | Submit Plan | Submit kế hoạch để TM duyệt | UC-OPS-09 |
| OPS-12 | Update Plan | Cập nhật kế hoạch (sau khi bị trả lại) | UC-OPS-10 |
| OPS-13 | Lock Plan | Khóa kế hoạch trước khi tour | UC-OPS-16 |
| OPS-14 | Tour Live Dashboard | Giám sát tour đang chạy | UC-OPS-11 |
| OPS-15 | Media Review Queue | Duyệt media trước khi phụ huynh xem | UC-MED-01, UC-MED-02 |
| OPS-16 | Operation Report Draft | Chuẩn bị bản thảo báo cáo | UC-OPS-12 |
| OPS-17 | Generate Report | Xuất báo cáo vận hành chính thức | UC-OPS-13 |
| OPS-18 | Tour Package Management | CRUD gói tour (nếu được phân quyền) | UC-OPS-15 |
| OPS-19 | Tracker Device Registry | Danh sách thiết bị tracker | UC-TRK-01, UC-TRK-06 |
| OPS-20 | Register Tracker | Đăng ký thiết bị tracker mới | UC-TRK-01 |

---

## Screen Flow Diagram

```mermaid
flowchart TD
    LOGIN([Login]) --> OPS01[OPS-01: Dashboard]

    OPS01 --> OPS02[OPS-02: Assigned Tour List]
    OPS01 --> OPS18[OPS-18: Tour Package Management]
    OPS01 --> OPS19[OPS-19: Tracker Device Registry]
    OPS01 --> OPS15[OPS-15: Media Review Queue]

    OPS02 --> OPS03[OPS-03: Tour Detail]
    OPS03 --> OPS04[OPS-04: Create Operation Plan]

    OPS04 --> OPS05[OPS-05: Prepare Itinerary]
    OPS04 --> OPS06[OPS-06: Assign Vehicle]
    OPS04 --> OPS07[OPS-07: Assign Tour Guide]
    OPS04 --> OPS08[OPS-08: Assign Vehicle Tracker]
    OPS04 --> OPS09[OPS-09: Individual Tracker Plan]
    OPS04 --> OPS10[OPS-10: Prepare Attendance List]

    OPS05 --> OPS04
    OPS06 --> OPS04
    OPS07 --> OPS04
    OPS08 --> OPS04
    OPS09 --> OPS04
    OPS10 --> OPS04

    OPS04 -->|All complete| OPS11[OPS-11: Submit Plan]
    OPS11 -->|Submitted| WAIT([Chờ TM duyệt])
    WAIT -->|Approved| OPS13[OPS-13: Lock Plan]
    WAIT -->|Returned| OPS12[OPS-12: Update Plan]
    OPS12 --> OPS11

    OPS13 -->|Locked| OPS14[OPS-14: Tour Live Dashboard]
    OPS14 --> OPS15
    OPS14 -->|Tour COMPLETED| OPS16[OPS-16: Operation Report Draft]
    OPS16 --> OPS17[OPS-17: Generate Report]

    OPS19 --> OPS20[OPS-20: Register Tracker]
    OPS20 --> OPS19
```

---

## Detailed Screen Flows

### Luồng 1: Lập kế hoạch Vận hành
**Điều kiện:** Tour status = `CONFIRMED` (BR-30)
1. **OPS-02 → OPS-03**: Xem tour details
2. **OPS-04**: Tạo OperationPlan (status `DRAFT`)
   - Hệ thống auto-link với TourInstance
3. Hoàn thiện các thành phần (BR-31):

**OPS-05 Itinerary:**
- Thêm checkpoints theo thứ tự thời gian (BR-100)
- Mỗi checkpoint: loại (DEPARTURE/ACTIVITY/MEAL/...), giờ đến, giờ đi, điểm đến
- Drag-drop để sắp xếp thứ tự

**OPS-06 Vehicle Assignment:**
- Chọn xe từ danh sách available (BR-32: capacity ≥ student count)
- Chọn tài xế từ nhà cung cấp
- Gán nhóm học sinh

**OPS-07 Tour Guide Assignment:**
- Kiểm tra guide available vào ngày tour (BR-33)
- Không có conflict assignment
- Link guide với xe/nhóm cụ thể

**OPS-08 Vehicle Tracker:**
- Chọn tracker device AVAILABLE
- Scan QR hoặc nhập device code
- Gán cho xe (BR-34, BR-35: 1 thiết bị/1 mục tiêu)

**OPS-09 Individual Tracker Plan:**
- Chọn HS cần tracker riêng (yêu cầu giám sát cao)
- Kiểm tra authorization record (BR-28)
- Chờ TM approve

**OPS-10 Attendance List:**
- Tự động lấy từ roster đã upload
- Review và confirm danh sách

4. **OPS-11**: Submit plan → status `SUBMITTED` → TM nhận notification (BR-37)

### Luồng 2: Lock Plan trước Tour
**Điều kiện:** Plan = `APPROVED` + SchoolRep đã confirm student count (BR-55)
1. **OPS-13**: Kiểm tra lại toàn bộ plan
   - Xác nhận tất cả checklist completed
   - Warning nếu có thay đổi sau lock sẽ cần TM approve (BR-36)
2. Lock → Plan status = `LOCKED`
3. Tour status = `READY` → `LIVE` khi bắt đầu

### Luồng 3: Giám sát Tour Live
1. **OPS-14**: Dashboard real-time:
   - Map vị trí xe
   - Status từng checkpoint
   - Attendance summary theo checkpoint
   - Alerts và incidents
2. Nhận media upload từ Guide/Teacher → **OPS-15**
3. **OPS-15**: Review media queue:
   - Approve → visible cho phụ huynh (BR-58)
   - Reject + ghi lý do → media không hiển thị

### Luồng 4: Tạo Báo cáo
**Điều kiện:** Tour status = `COMPLETED` + tất cả attendance sessions đóng (BR-105)
1. **OPS-16**: Draft report với:
   - Điểm danh tổng hợp per checkpoint
   - Log sự cố
   - Tracker summary
   - Kết quả checklist
2. **OPS-17**: Generate chính thức → export PDF → lưu URL

---

## Business Rules Applied

| BR-ID | Màn hình | Mô tả |
|---|---|---|
| BR-30 | OPS-04 | Chỉ tạo plan cho CONFIRMED tour |
| BR-31 | OPS-11 | Plan phải đủ: itinerary, vehicle, guide, attendance, emergency contacts |
| BR-32 | OPS-06 | Vehicle capacity ≥ student count |
| BR-33 | OPS-07 | Guide availability check |
| BR-34, BR-35 | OPS-08, OPS-09 | Tracker unique per target |
| BR-36 | OPS-12, OPS-13 | Thay đổi sau lock cần TM approve |
| BR-37 | OPS-11 | TM must approve plan |
| BR-55 | OPS-13 | SchoolRep confirm count trước khi lock |
| BR-58 | OPS-15 | Media phải qua moderation |
| BR-73, BR-105 | OPS-16, OPS-17 | Report sau COMPLETED, đủ nội dung |
