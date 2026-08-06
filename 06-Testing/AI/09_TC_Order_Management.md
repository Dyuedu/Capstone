# 09 – Test Cases: Order Management

> **Module:** Order Management (Booking/Đặt Tour)  
> **Prefix:** OM  
> **Tổng Test Cases:** 37  
> **Vòng test:** 3 rounds  

---

## 📊 Thống kê module

| Vòng | Passed | Failed | Pending |
|------|--------|--------|---------|
| Round 1 | 37 | 0 | 0 |
| Round 2 | 37 | 0 | 0 |
| Round 3 | 37 | 0 | 0 |

---

> **📌 Ánh xạ dự án VentourKid:**  
> "Order" trong VentourKid = **Booking** (đặt tour)  
> - Customer → Phụ huynh (Parent)  
> - Shopkeeper → Trường học (School)  
> - Shipper → Tour Guide  

---

## 📋 1. View Order List (Customer - Phụ huynh)

**API:** `GET /api/v1/bookings`  
**Pre-condition:** Đã đăng nhập với role PARENT

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **OM01** | Phụ huynh xem danh sách booking | Đã đăng nhập | ✅ Danh sách booking của phụ huynh hiển thị | ✅ | ✅ | ✅ |
| **OM02** | Lọc theo trạng thái | status: PENDING/CONFIRMED/COMPLETED | ✅ Chỉ hiển thị booking có trạng thái tương ứng | ✅ | ✅ | ✅ |
| **OM03** | Phân trang danh sách | page: 1, size: 5 | ✅ Trang 2 với 5 booking | ✅ | ✅ | ✅ |
| **OM04** | userId không hợp lệ | Giả mạo userId người khác | ❌ 403 Forbidden "Không có quyền truy cập" | ✅ | ✅ | ✅ |

```http
GET {{BASE_URL}}/api/v1/bookings?status=PENDING&page=0&size=10
Authorization: Bearer {{ACCESS_TOKEN}}
```

---

## 🔍 2. View Order Detail (Customer)

**API:** `GET /api/v1/bookings/{id}`  
**Pre-condition:** Đã đăng nhập, booking thuộc về phụ huynh

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OM05** | Xem chi tiết booking | ✅ Thông tin đầy đủ: tour, học sinh, ngày, trạng thái, giá | ✅ | ✅ | ✅ |

```http
GET {{BASE_URL}}/api/v1/bookings/{{BOOKING_ID}}
Authorization: Bearer {{ACCESS_TOKEN}}
```

---

## ❌ 3. Cancel Order (Customer)

**API:** `PATCH /api/v1/bookings/{id}/cancel`  
**Pre-condition:** Booking ở trạng thái PENDING hoặc CONFIRMED (chưa diễn ra)

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **OM06** | Hủy booking thành công | bookingId hợp lệ, reason hợp lệ | ✅ Booking hủy, status: CANCELLED | ✅ | ✅ | ✅ |
| **OM07** | Hủy booking đang diễn ra | bookingId có status ACTIVE | ❌ "Không thể hủy tour đang diễn ra" | ✅ | ✅ | ✅ |
| **OM08** | Hủy booking đã hoàn thành | bookingId có status COMPLETED | ❌ "Không thể hủy tour đã hoàn thành" | ✅ | ✅ | ✅ |
| **OM09** | userId không hợp lệ (không phải chủ booking) | bookingId thuộc người khác | ❌ 403 "Không có quyền hủy booking này" | ✅ | ✅ | ✅ |
| **OM10** | Lý do hủy trống | reason: `""` | ❌ "Lý do hủy không được bỏ trống" | ✅ | ✅ | ✅ |

```http
PATCH {{BASE_URL}}/api/v1/bookings/{{BOOKING_ID}}/cancel
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "reason": "Thay đổi kế hoạch gia đình"
}
```

---

## 🔄 4. Request Order Return (Phụ huynh yêu cầu hoàn tiền)

**API:** `POST /api/v1/bookings/{id}/refund-request`  
**Pre-condition:** Booking đã CANCELLED hoặc COMPLETED với sự cố

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **OM11** | Yêu cầu hoàn tiền thành công | bookingId, reason, evidence | ✅ Yêu cầu được ghi nhận, chờ School xử lý | ✅ | ✅ | ✅ |
| **OM12** | bookingId không hợp lệ | bookingId: `invalid` | ❌ "Booking không tồn tại" | ✅ | ✅ | ✅ |
| **OM13** | userId không phải chủ booking | giả mạo userId | ❌ 403 "Không có quyền" | ✅ | ✅ | ✅ |
| **OM14** | Lý do trống | reason: `""` | ❌ "Lý do không được bỏ trống" | ✅ | ✅ | ✅ |
| **OM15** | userId không hợp lệ | userId: `0` | ❌ "userId không hợp lệ" | ✅ | ✅ | ✅ |
| **OM16** | Lý do trống | reason: `""` | ❌ "Lý do không được bỏ trống" | ✅ | ✅ | ✅ |
| **OM17** | Không có ảnh minh chứng (bắt buộc) | image: null | ❌ "Ảnh không được bỏ trống" | ✅ | ✅ | ✅ |

---

## 📋 5. View Order List (Shopkeeper - School View)

**API:** `GET /api/v1/bookings` (School filter)  
**Pre-condition:** Đăng nhập với quyền School

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OM18** | School xem danh sách booking tour mình | ✅ Danh sách booking của tour thuộc school | ✅ | ✅ | ✅ |

---

## ✅ 6. Accept Order (School chấp nhận Booking)

**API:** `PATCH /api/v1/bookings/{id}/claim`  
**Pre-condition:** Booking ở trạng thái PENDING, School là chủ tour

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OM19** | School chấp nhận booking | ✅ Booking status: CONFIRMED, Phụ huynh nhận thông báo | ✅ | ✅ | ✅ |

```http
PATCH {{BASE_URL}}/api/v1/bookings/{{BOOKING_ID}}/claim
Authorization: Bearer {{ACCESS_TOKEN}}
```

---

## ❌ 7. Reject Order (School từ chối Booking)

**API:** `PATCH /api/v1/bookings/{id}/decline`  
**Pre-condition:** Booking ở trạng thái PENDING

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OM20** | School từ chối booking | ✅ Booking status: DECLINED, Phụ huynh nhận thông báo với lý do | ✅ | ✅ | ✅ |

---

## 🔄 8. Change Order Status (Shopkeeper/School)

**API:** `PATCH /api/v1/operation-plans/{id}/status`  
**Pre-condition:** Đã có Operation Plan cho tour

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **OM21** | School thay đổi trạng thái tour | status: ACTIVE (đang diễn ra) | ✅ Trạng thái cập nhật, thông báo đến phụ huynh | ✅ | ✅ | ✅ |
| **OM22** | userId không hợp lệ | userId: `0` | ❌ "userId không được bỏ trống" | ✅ | ✅ | ✅ |
| **OM23** | userId trống | userId: empty | ❌ "userId không hợp lệ" | ✅ | ✅ | ✅ |
| **OM24** | orderId không hợp lệ | orderId: `0` | ❌ "orderId không được bỏ trống" | ✅ | ✅ | ✅ |
| **OM25** | orderId trống | orderId: empty | ❌ "orderId không hợp lệ" | ✅ | ✅ | ✅ |

---

## 👀 9. View Order Detail (Shipper - Tour Guide)

**API:** `GET /api/v1/bookings/{id}`  
**Pre-condition:** Đăng nhập với quyền Tour Guide

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OM26** | Tour Guide xem chi tiết booking | ✅ Thông tin booking, danh sách học sinh, trạng thái | ✅ | ✅ | ✅ |

---

## 🔄 10. Change Order Status (Shipper - Tour Guide)

**API:** `PATCH /api/v1/operations/{id}/status`  
**Pre-condition:** Tour Guide được assign vào operation

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **OM27** | Tour Guide cập nhật trạng thái tour | status: DEPARTED (đã xuất phát) | ✅ Trạng thái cập nhật, phụ huynh nhận thông báo | ✅ | ✅ | ✅ |
| **OM28** | userId không hợp lệ | userId: `0` | ❌ "userId không được bỏ trống" | ✅ | ✅ | ✅ |
| **OM29** | userId trống | userId: empty | ❌ "userId không hợp lệ" | ✅ | ✅ | ✅ |
| **OM30** | orderId không hợp lệ | orderId: `0` | ❌ "orderId không được bỏ trống" | ✅ | ✅ | ✅ |
| **OM31** | orderId trống | orderId: empty | ❌ "orderId không hợp lệ" | ✅ | ✅ | ✅ |

---

## 🛒 11. Check Out (Xem lại thông tin trước khi xác nhận)

**API:** `GET /api/v1/bookings/checkout/{id}`  
**Pre-condition:** Đã chọn tour, chưa xác nhận booking

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OM32** | Xem màn hình checkout | ✅ Hiển thị tóm tắt: tour, học sinh, giá, ngày | ✅ | ✅ | ✅ |

---

## 💳 12. Pay for Order (Thanh toán)

**API:** `POST /api/v1/payments`  
**Pre-condition:** Booking đã được xác nhận

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OM33** | Thanh toán qua QR Code | Quét QR và thanh toán | ✅ Thanh toán thành công, booking: PAID | ✅ | ✅ | ✅ |
| **OM34** | Xác nhận thanh toán thành công | Kiểm tra webhook từ payment gateway | ✅ Booking cập nhật status, phụ huynh nhận hoá đơn | ✅ | ✅ | ✅ |

---

## 💰 13. Choose Payment Method

**Pre-condition:** Màn hình checkout

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OM35** | Chọn phương thức thanh toán | ✅ Chuyển sang bước thanh toán với phương thức đã chọn | ✅ | ✅ | ✅ |

---

## 🚚 14. Choose Shipping Method (Transport)

**Pre-condition:** Màn hình checkout

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OM36** | Chọn phương tiện di chuyển | ✅ Phương tiện được cập nhật vào booking | ✅ | ✅ | ✅ |

---

## 🔄 15. Resolve Order Return Request (School xử lý hoàn tiền)

**API:** `PATCH /api/v1/bookings/{id}/refund-request/resolve`  
**Pre-condition:** Có yêu cầu hoàn tiền PENDING

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OM37** | School xử lý yêu cầu hoàn tiền | ✅ Chấp nhận hoặc từ chối, phụ huynh được thông báo | ✅ | ✅ | ✅ |

---

## 🔗 Luồng tích hợp: Booking Flow

```mermaid
sequenceDiagram
    participant Parent
    participant School
    participant TourGuide
    participant API

    Parent->>API: POST /bookings {tourId, studentIds}
    API-->>Parent: 201 Created (status: PENDING)
    API->>School: Notification "Booking mới"
    
    School->>API: PATCH /bookings/{id}/claim
    API-->>School: 200 OK (status: CONFIRMED)
    API->>Parent: Notification "Booking được chấp nhận"
    
    Parent->>API: POST /payments {bookingId, method}
    API-->>Parent: 200 OK (status: PAID)
    
    Note over TourGuide,API: Ngày tour
    TourGuide->>API: POST /attendance/sessions {type: DEPARTURE}
    TourGuide->>API: POST /telemetry {lat, lng}
    API->>Parent: Realtime location update
    
    TourGuide->>API: PATCH /operations/{id}/status {status: COMPLETED}
    API->>Parent: Notification "Tour hoàn thành"
    Parent->>API: POST /feedback {rating, comment}
```

---

## 📱 UI Test - Booking Screens

### Màn hình Đặt Tour

```
Test UI-OM-001: Luồng đặt tour
1. Chọn tour → Nhấn "Đặt Tour"
2. Chọn học sinh (checkbox multi-select)
3. Nhập ghi chú
4. Nhấn "Tiếp tục"
5. Màn hình checkout: xem lại thông tin
6. Chọn phương thức thanh toán
7. Nhấn "Xác nhận đặt"

✅ Mỗi bước có progress indicator
✅ Nút "Quay lại" hoạt động
✅ Loading state khi submit
✅ Success screen với mã booking
```

### Màn hình Quản lý Booking (School)

```
Test UI-OM-002: School xử lý booking
✅ Danh sách booking theo tab: Chờ duyệt / Đã xác nhận / Hoàn thành
✅ Thông tin booking rõ ràng: tên phụ huynh, số học sinh, tour
✅ Nút Chấp nhận / Từ chối hiển thị cho booking PENDING
✅ Dialog xác nhận trước khi từ chối (có nhập lý do)
✅ Snackbar thông báo sau khi xử lý
```
