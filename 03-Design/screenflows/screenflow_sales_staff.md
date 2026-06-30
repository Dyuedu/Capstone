# Screen Flow — Sales Staff (Nhân viên Kinh doanh)

**Project:** VentourKids (KTBMS) | **Group:** SEP490-G70
**Platform:** Web Portal
**Last Updated:** 2026-06-30

---

## Actor Overview

| Thuộc tính | Nội dung |
|---|---|
| Actor | Sales Staff |
| Platform | Web |
| Authentication | Bắt buộc |
| Phạm vi truy cập | Chỉ booking được assign cho mình (BR-03, BR-49) |
| Mục tiêu chính | Xử lý booking request, tạo đề xuất/báo giá, upload hợp đồng, theo dõi hiệu suất |

---

## Screen Inventory

| ID | Tên màn hình | Mô tả | Use Cases |
|---|---|---|---|
| SAL-01 | Dashboard | Tổng quan: booking đang xử lý, KPIs | – |
| SAL-02 | Booking Queue | Danh sách booking được assign | UC-SAL-02 |
| SAL-03 | Booking Detail | Chi tiết booking + lịch sử | UC-SAL-02 |
| SAL-04 | Update Booking | Cập nhật thông tin booking, đổi trạng thái | UC-SAL-03 |
| SAL-05 | Create Proposal | Form tạo đề xuất/báo giá | UC-SAL-04 |
| SAL-06 | Proposal Detail | Xem đề xuất đã tạo | UC-SAL-04 |
| SAL-07 | Upload Contract | Upload file hợp đồng | UC-SAL-05 |
| SAL-08 | Submit for Approval | Gửi hợp đồng để TourManager duyệt | UC-SAL-06 |
| SAL-09 | Sales Performance | Dashboard theo dõi doanh số | UC-SAL-07 |
| SAL-10 | Notification Center | Danh sách thông báo | UC-NOT-01 |
| SAL-11 | Profile | Thông tin tài khoản | UC-ACC-01 |

---

## Screen Flow Diagram

```mermaid
flowchart TD
    LOGIN([Login]) --> SAL01[SAL-01: Dashboard]

    SAL01 --> SAL02[SAL-02: Booking Queue]
    SAL01 --> SAL09[SAL-09: Sales Performance]
    SAL01 --> SAL10[SAL-10: Notifications]

    SAL02 --> SAL03[SAL-03: Booking Detail]

    SAL03 -->|Update info| SAL04[SAL-04: Update Booking]
    SAL03 -->|Create proposal| SAL05[SAL-05: Create Proposal]
    SAL03 -->|View existing proposal| SAL06[SAL-06: Proposal Detail]
    SAL03 -->|Upload contract| SAL07[SAL-07: Upload Contract]

    SAL04 --> SAL03
    SAL05 -->|Proposal created| SAL06
    SAL06 -->|Proposal VOID/EXPIRED| SAL05
    SAL06 --> SAL03

    SAL07 -->|File uploaded| SAL08[SAL-08: Submit for Approval]
    SAL08 --> SAL03

    SAL03 -->|Status: CONFIRMED| END([Tour Confirmed - Handoff to TourManager])
```

---

## Detailed Screen Flows

### Luồng 1: Nhận và Xử lý Booking Request
1. **SAL-01 Dashboard** hiển thị badge số booking PENDING chưa xử lý
2. **SAL-02**: Danh sách booking được assign (chỉ thấy booking của mình – BR-49)
   - Filter theo trạng thái, ngày, trường
   - Sort theo thời gian tạo
3. Click vào booking → **SAL-03**
4. **SAL-03**: Xem chi tiết:
   - Thông tin trường, số HS dự kiến, ngày tour, gói tour
   - Lịch sử trạng thái (BR-118)
   - Tabs: Info | Proposal | Contract | Roster

### Luồng 2: Cập nhật Booking & Chuyển trạng thái
1. **SAL-03** → click "Cập nhật" → **SAL-04**
2. **SAL-04**: Đổi status `PENDING → IN_CONSULTATION`
   - Ghi chú tư vấn, xác nhận thông tin với trường
   - Lưu → Audit log ghi nhận (BR-65)
3. Quay về **SAL-03**

### Luồng 3: Tạo Đề xuất/Báo giá
**Điều kiện:** Booking status = `PENDING` hoặc `IN_CONSULTATION` (BR-08)
1. **SAL-03** → "Tạo đề xuất" → **SAL-05**
2. **SAL-05**: Điền thông tin (BR-09):
   - Tham chiếu gói tour
   - Giá ước tính, đặt cọc
   - Hạn thanh toán, điều khoản thanh toán
   - Thời hạn hiệu lực đề xuất
3. Submit → Proposal `SENT` → Booking `PROPOSAL_SENT`
4. SchoolRep nhận notification
5. → **SAL-06**: Xem đề xuất đã tạo

**Lưu ý:** Chỉ 1 proposal active tại 1 thời điểm (BR-10). Nếu cần tạo mới phải void cái cũ.

### Luồng 4: Upload Hợp đồng
**Điều kiện:** Proposal status = `ACCEPTED` (SchoolRep đã chấp nhận)
1. **SAL-03** → tab "Hợp đồng" → "Upload" → **SAL-07**
2. **SAL-07**: Upload file PDF hợp đồng (BR-11, BR-61)
   - File được lưu lên Cloudinary/S3
3. **SAL-08**: Gửi đến TourManager để duyệt
   - Sales Staff không thể tự duyệt (BR-12)
4. Booking `CONTRACT_UPLOADED → CONTRACT_APPROVED` (chờ TM duyệt)

### Luồng 5: Theo dõi Hiệu suất
1. **SAL-09**: Xem dashboard:
   - Số booking theo trạng thái
   - Tỷ lệ chốt hợp đồng
   - Doanh thu theo tháng
   - Chỉ xem dữ liệu của mình (BR-49)

---

## Business Rules Applied

| BR-ID | Màn hình | Mô tả |
|---|---|---|
| BR-08 | SAL-05 | Proposal chỉ tạo khi PENDING/IN_CONSULTATION |
| BR-09 | SAL-05 | Proposal phải đủ các trường bắt buộc |
| BR-10 | SAL-05 | Chỉ 1 active proposal/booking |
| BR-11 | SAL-07, SAL-08 | Contract phải upload trước khi submit approval |
| BR-12 | SAL-08 | Sales Staff không thể tự approve |
| BR-49 | SAL-02 | Chỉ xem booking của mình |
| BR-65 | SAL-04 | Mọi thay đổi phải được audit log |
| BR-117 | SAL-04 | Status transition tuần tự |
| BR-118 | SAL-03 | Lịch sử trạng thái luôn hiển thị |
