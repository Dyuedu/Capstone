# Screen Flow — School Representative (Đại diện Nhà trường)

**Project:** VentourKids (KTBMS) | **Group:** SEP490-G70
**Platform:** Web Portal
**Last Updated:** 2026-06-30

---

## Actor Overview

| Thuộc tính | Nội dung |
|---|---|
| Actor | School Representative (SchoolRep) |
| Platform | Web |
| Authentication | Bắt buộc (BR-01, BR-02) |
| Mục tiêu chính | Đặt tour, upload danh sách học sinh, xác nhận đề xuất/hợp đồng, xem kế hoạch vận hành, phản hồi sau tour |

---

## Screen Inventory

| ID | Tên màn hình | Mô tả | Use Cases |
|---|---|---|---|
| SCH-01 | Dashboard | Tổng quan booking hiện tại, thông báo | – |
| SCH-02 | Browse Tour Packages | Xem danh sách tour published | UC-PUB-02, UC-PUB-03 |
| SCH-03 | Tour Package Detail | Xem chi tiết tour trước khi đặt | UC-PUB-04 |
| SCH-04 | Create Booking Request | Form tạo yêu cầu đặt tour | UC-SCH-01 |
| SCH-05 | Booking List | Danh sách tất cả booking của trường | UC-SCH-02 |
| SCH-06 | Booking Detail | Chi tiết booking + lịch sử trạng thái | UC-SCH-02 |
| SCH-07 | Upload Student Roster | Upload file danh sách học sinh | UC-SCH-03 |
| SCH-08 | Roster Validation Result | Kết quả kiểm tra file upload (lỗi/thành công) | UC-SCH-03 |
| SCH-09 | Proposal Review | Xem đề xuất/báo giá từ Sales Staff | UC-SCH-04 |
| SCH-10 | Accept/Reject Proposal | Chấp nhận hoặc từ chối đề xuất | UC-SCH-04 |
| SCH-11 | Request Teacher Accounts | Tạo yêu cầu cấp tài khoản giáo viên | UC-SCH-05 |
| SCH-12 | Review Operation Plan | Xem kế hoạch vận hành từ Tour Operator | UC-SCH-06 |
| SCH-13 | Confirm Student Count | Xác nhận số lượng học sinh cuối cùng | UC-SCH-07 |
| SCH-14 | Submit Tour Feedback | Gửi phản hồi sau tour | UC-SCH-08 |
| SCH-15 | Notification Center | Danh sách thông báo | UC-NOT-01 |
| SCH-16 | Profile | Thông tin tài khoản | UC-ACC-01, UC-ACC-02 |

---

## Screen Flow Diagram

```mermaid
flowchart TD
    LOGIN([Login]) --> SCH01[SCH-01: Dashboard]

    SCH01 --> SCH02[SCH-02: Browse Tour Packages]
    SCH01 --> SCH05[SCH-05: Booking List]
    SCH01 --> SCH15[SCH-15: Notifications]
    SCH01 --> SCH16[SCH-16: Profile]

    SCH02 --> SCH03[SCH-03: Tour Package Detail]
    SCH03 --> SCH04[SCH-04: Create Booking Request]
    SCH04 -->|Submit| SCH05
    SCH04 -->|Save Draft| SCH05

    SCH05 --> SCH06[SCH-06: Booking Detail]

    SCH06 -->|Status: PENDING/IN_CONSULTATION| SCH05
    SCH06 -->|Upload Roster needed| SCH07[SCH-07: Upload Student Roster]
    SCH06 -->|Proposal available| SCH09[SCH-09: Proposal Review]
    SCH06 -->|Plan available| SCH12[SCH-12: Review Operation Plan]
    SCH06 -->|Tour COMPLETED| SCH14[SCH-14: Submit Tour Feedback]

    SCH07 --> SCH08[SCH-08: Roster Validation Result]
    SCH08 -->|Errors| SCH07
    SCH08 -->|Success| SCH06

    SCH09 --> SCH10[SCH-10: Accept/Reject Proposal]
    SCH10 -->|Accepted| SCH06
    SCH10 -->|Rejected| SCH06

    SCH12 --> SCH13[SCH-13: Confirm Student Count]
    SCH13 --> SCH06

    SCH01 --> SCH11[SCH-11: Request Teacher Accounts]
```

---

## Detailed Screen Flows

### Luồng 1: Tạo Booking Request
1. **SCH-01 Dashboard** → click "Đặt tour mới" hoặc vào Browse Tour
2. **SCH-02** → chọn tour phù hợp → **SCH-03**
3. **SCH-03** → click "Gửi yêu cầu đặt tour" → **SCH-04**
4. **SCH-04**: Điền thông tin:
   - Số học sinh dự kiến
   - Ngày tour dự kiến
   - Khối lớp mục tiêu
   - Yêu cầu đặc biệt
5. Submit → Booking `DRAFT → PENDING` (BR-117)
6. Redirect về **SCH-05** → **SCH-06**

### Luồng 2: Upload Student Roster
**Điều kiện:** Booking đã được Sales Staff nhận (status `IN_CONSULTATION` trở lên)
1. **SCH-06 Booking Detail** → tab "Danh sách học sinh" → click "Upload"
2. **SCH-07**: Tải template, upload file Excel/CSV
3. **SCH-08**: Hệ thống validate (BR-05, BR-06, BR-07):
   - Hiển thị danh sách lỗi nếu có (thiếu trường, trùng mã, sai format)
   - Nếu pass → xác nhận upload thành công
4. Quay về **SCH-06**

### Luồng 3: Review & Accept Proposal
**Điều kiện:** Booking status = `PROPOSAL_SENT`
1. **SCH-06** → Notification báo có đề xuất → **SCH-09**
2. **SCH-09**: Xem chi tiết báo giá (giá, đặt cọc, hạn thanh toán, thời hạn hiệu lực)
3. **SCH-10**: Chọn "Chấp nhận" hoặc "Từ chối" (kèm lý do)
4. Nếu Chấp nhận → Booking `ACCEPTED` (BR-112: proposal bị khóa, không thể sửa)
5. Nếu Từ chối → Proposal bị void, Sales Staff nhận notification (BR-110)

### Luồng 4: Confirm Student Count & Review Plan
**Điều kiện:** Booking status = `CONTRACT_APPROVED` → `CONFIRMED`, có Operation Plan
1. **SCH-12**: Xem kế hoạch vận hành (lịch trình, xe, hướng dẫn viên)
2. **SCH-13**: Xác nhận số học sinh cuối cùng (BR-55)
3. → TourOperator nhận tín hiệu để lock plan

### Luồng 5: Post-tour Feedback
**Điều kiện:** Tour status = `COMPLETED` (BR-107)
1. **SCH-14**: Đánh giá tổng thể, xe, an toàn, guide, điểm đến
2. Submit → Feedback lưu vào `TourFeedback`

---

## Business Rules Applied

| BR-ID | Áp dụng tại màn hình | Mô tả |
|---|---|---|
| BR-02 | SCH-04 | Chỉ SchoolRep đã xác thực mới tạo được booking |
| BR-04 | SCH-02, SCH-03 | Chỉ hiển thị tour PUBLISHED |
| BR-05, BR-06, BR-07 | SCH-07, SCH-08 | Validate template, format, no duplicate |
| BR-110 | SCH-10 | Proposal bị void khi từ chối |
| BR-112 | SCH-09 | Proposal accepted → immutable |
| BR-117 | SCH-04, SCH-06 | Trạng thái booking tuần tự |
| BR-55 | SCH-13 | Phải xác nhận số HS trước khi plan lock |
| BR-107 | SCH-14 | Feedback chỉ gửi sau COMPLETED |
