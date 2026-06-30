# Screen Flow — Tour Manager (Quản lý Tour)

**Project:** VentourKids (KTBMS) | **Group:** SEP490-G70
**Platform:** Web Portal
**Last Updated:** 2026-06-30

---

## Actor Overview

| Thuộc tính | Nội dung |
|---|---|
| Actor | Tour Manager |
| Platform | Web |
| Authentication | Bắt buộc |
| Mục tiêu chính | Xác nhận tour, duyệt hợp đồng, duyệt kế hoạch vận hành, giám sát live, quản lý sự cố, xem báo cáo |

---

## Screen Inventory

| ID | Tên màn hình | Mô tả | Use Cases |
|---|---|---|---|
| TM-01 | Dashboard | Tổng quan toàn hệ thống: tour active, incidents pending | – |
| TM-02 | Pending Contracts | Danh sách hợp đồng chờ duyệt | UC-TM-07 |
| TM-03 | Contract Review | Xem và duyệt/từ chối hợp đồng | UC-TM-07 |
| TM-04 | Confirm Tour Instance | Xác nhận tour chính thức | UC-TM-07 |
| TM-05 | Transport Provider List | Danh sách nhà cung cấp vận chuyển | UC-TM-01 |
| TM-06 | Transport Provider Detail | Thêm/sửa nhà cung cấp | UC-TM-01 |
| TM-07 | Destination Partner List | Danh sách đối tác điểm đến | UC-TM-02 |
| TM-08 | Destination Partner Detail | Thêm/sửa đối tác điểm đến | UC-TM-02 |
| TM-09 | Assign Operator Staff | Phân công Tour Operator Staff cho tour | UC-TM-03 |
| TM-10 | Operation Plan Review | Xem kế hoạch vận hành chờ duyệt | UC-TM-04 |
| TM-11 | Approve/Return Plan | Duyệt hoặc trả lại kế hoạch kèm ghi chú | UC-TM-04 |
| TM-12 | Live Operations Dashboard | Giám sát real-time: vị trí xe, điểm danh, sự cố | UC-TM-05 |
| TM-13 | Incident Management | Danh sách sự cố + escalation | UC-TM-06 |
| TM-14 | Incident Detail | Xem, acknowledge, escalate, resolve sự cố | UC-TM-06 |
| TM-15 | Operation Report | Xem báo cáo vận hành sau tour | UC-TM-08 |
| TM-16 | Notification Center | Thông báo CRITICAL ưu tiên cao nhất | UC-NOT-01 |

---

## Screen Flow Diagram

```mermaid
flowchart TD
    LOGIN([Login]) --> TM01[TM-01: Dashboard]

    TM01 --> TM02[TM-02: Pending Contracts]
    TM01 --> TM05[TM-05: Transport Provider List]
    TM01 --> TM07[TM-07: Destination Partner List]
    TM01 --> TM10[TM-10: Operation Plan Review]
    TM01 --> TM12[TM-12: Live Operations Dashboard]
    TM01 --> TM13[TM-13: Incident Management]
    TM01 --> TM16[TM-16: Notifications]

    TM02 --> TM03[TM-03: Contract Review]
    TM03 -->|Approve| TM04[TM-04: Confirm Tour Instance]
    TM03 -->|Reject| TM02
    TM04 -->|Confirmed| TM09[TM-09: Assign Operator Staff]
    TM09 --> TM01

    TM05 --> TM06[TM-06: Transport Provider Detail]
    TM06 --> TM05
    TM07 --> TM08[TM-08: Destination Partner Detail]
    TM08 --> TM07

    TM10 --> TM11[TM-11: Approve/Return Plan]
    TM11 -->|Approved| TM12
    TM11 -->|Returned| TM10

    TM12 -->|Alert: Incident| TM13
    TM12 -->|Select vehicle| TM12
    TM13 --> TM14[TM-14: Incident Detail]
    TM14 -->|Resolved| TM13

    TM01 --> TM15[TM-15: Operation Report]
```

---

## Detailed Screen Flows

### Luồng 1: Duyệt Hợp đồng & Xác nhận Tour
1. **TM-01 Dashboard** → badge "Hợp đồng chờ duyệt" → **TM-02**
2. **TM-02**: Danh sách contracts có status `CONTRACT_UPLOADED`
3. **TM-03**: Xem file hợp đồng (PDF viewer), kiểm tra đề xuất đã accepted
4. Quyết định:
   - **Duyệt (Approve)** → Contract `APPROVED` → Booking `CONTRACT_APPROVED`
   - **Từ chối (Reject)** → Ghi lý do → Trả về cho Sales Staff
5. Sau khi approve → **TM-04**: Xác nhận TourInstance chính thức (BR-13)
   - Kiểm tra: proposal accepted ✓, contract approved ✓, prerequisites ✓
   - Xác nhận → TourInstance status = `CONFIRMED`
6. **TM-09**: Phân công Tour Operator Staff (BR-03)

### Luồng 2: Duyệt Kế hoạch Vận hành
**Điều kiện:** TourOperator đã submit OperationPlan
1. **TM-10**: Danh sách plans chờ duyệt (status = `SUBMITTED`)
2. Xem chi tiết: lịch trình, xe, guide, danh sách HS, tracker, checklist
3. **TM-11**: Quyết định:
   - **Approve** → Plan status = `APPROVED` (BR-37)
   - **Return for Revision** → Ghi ghi chú → Plan `REVISION_REQUESTED`

### Luồng 3: Giám sát Live Operations
1. **TM-12 Live Dashboard**:
   - Bản đồ với vị trí real-time của xe (GPS tracker) (BR-50)
   - Panel điểm danh theo checkpoint
   - Feed sự cố và cảnh báo
   - Danh sách học sinh vắng/mất tích (BR-51)
2. Nhận notification CRITICAL → pop-up cảnh báo
3. Click vào sự cố → **TM-13 → TM-14**

### Luồng 4: Quản lý Sự cố
1. **TM-13**: Danh sách incidents theo priority (CRITICAL → HIGH → MEDIUM → LOW)
2. **TM-14**: Xem chi tiết:
   - Loại sự cố, mức độ, thời gian, vị trí, mô tả
   - Bằng chứng (ảnh/video/log)
   - Acknowledge (BR-45)
   - Escalate nếu cần (BR-43)
   - Resolve với summary (BR-46)
3. Missing Student → hiển thị MissingStudentEscalation panel
   - Auto-escalate severity sau timer (BR-43)

---

## Business Rules Applied

| BR-ID | Màn hình | Mô tả |
|---|---|---|
| BR-12 | TM-03 | Chỉ TourManager duyệt hợp đồng |
| BR-13 | TM-04 | Tour confirmed sau: proposal accepted + contract approved |
| BR-37 | TM-11 | TM phải approve trước khi lock plan |
| BR-43 | TM-14 | Missing student → auto escalate severity |
| BR-45 | TM-14 | TM acknowledge incidents |
| BR-46 | TM-14 | Resolved chỉ khi có resolution summary |
| BR-50 | TM-12 | TM xem real-time tracking |
| BR-51 | TM-12 | TM xem individual tracker |
| BR-73 | TM-15 | Report đầy đủ: attendance, incidents, tracker, media |
| BR-105 | TM-15 | Report chỉ generate sau COMPLETED |
