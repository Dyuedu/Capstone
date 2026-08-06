# 11 – Test Cases: Voucher Management

> **Module:** Voucher Management  
> **Prefix:** VM  
> **Tổng Test Cases:** 9  
> **Vòng test:** 3 rounds  

---

## 📊 Thống kê module

| Vòng | Passed | Failed | Pending |
|------|--------|--------|---------|
| Round 1 | 9 | 0 | 0 |
| Round 2 | 9 | 0 | 0 |
| Round 3 | 9 | 0 | 0 |

---

> **📌 Ánh xạ dự án VentourKid:**  
> Voucher = Mã giảm giá (coupon code) dùng một lần khi đặt tour. Phụ huynh nhập mã để được hưởng ưu đãi.

---

## 📋 1. View Voucher List

**API:** `GET /api/v1/vouchers`  
**Pre-condition:** Đăng nhập với quyền School hoặc Operator

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **VM01** | Xem danh sách voucher | ✅ Danh sách voucher với mã, giá trị, số lần dùng, hạn, trạng thái | ✅ | ✅ | ✅ |

```http
GET {{BASE_URL}}/api/v1/vouchers?status=ACTIVE&page=0&size=10
Authorization: Bearer {{ACCESS_TOKEN}}
```

---

## ➕ 2. Create Voucher

**API:** `POST /api/v1/vouchers`  
**Pre-condition:** Đăng nhập với quyền School hoặc Operator

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **VM02** | Tạo voucher thành công | code, type, value, limit hợp lệ | ✅ Voucher được tạo với mã duy nhất | ✅ | ✅ | ✅ |
| **VM03** | Mã voucher đã tồn tại | code: `SUMMER2025` (đã có) | ❌ "Mã voucher đã được sử dụng" | ✅ | ✅ | ✅ |
| **VM04** | Giá trị voucher không hợp lệ | value: `0` hoặc âm | ❌ "Giá trị voucher phải > 0" | ✅ | ✅ | ✅ |
| **VM05** | Ngày hết hạn đã qua | validTo: ngày trong quá khứ | ❌ "Ngày hết hạn phải ở tương lai" | ✅ | ✅ | ✅ |
| **VM06** | Giới hạn số lần dùng không hợp lệ | usageLimit: `0` | ❌ "Giới hạn sử dụng phải ≥ 1" | ✅ | ✅ | ✅ |
| **VM07** | Số lượng tối thiểu đặt không hợp lệ | minOrderValue: âm | ❌ "Giá trị đơn tối thiểu phải ≥ 0" | ✅ | ✅ | ✅ |

**Postman Test:**
```http
POST {{BASE_URL}}/api/v1/vouchers
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "code": "SUMMER2025",
  "name": "Ưu đãi hè 2025",
  "type": "FIXED_AMOUNT",
  "value": 200000,
  "usageLimit": 100,
  "usageLimitPerUser": 1,
  "minOrderValue": 1000000,
  "validFrom": "2025-06-01T00:00:00Z",
  "validTo": "2025-08-31T23:59:59Z",
  "applicableToAllTours": true
}
```

---

## 🎟️ 3. Apply Voucher (Phụ huynh áp dụng voucher)

**API:** `POST /api/v1/vouchers/validate`  
**Pre-condition:** Đăng nhập, đang trong quá trình checkout

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **VM08** | Áp dụng voucher hợp lệ | code: `SUMMER2025`, bookingId | ✅ Giảm giá được áp dụng, hiển thị giá mới | ✅ | ✅ | ✅ |

```http
POST {{BASE_URL}}/api/v1/vouchers/validate
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "code": "SUMMER2025",
  "tourPackageId": "{{TOUR_ID}}",
  "orderValue": 1500000
}
```

**Expected Response:**
```json
{
  "status": 200,
  "data": {
    "voucherId": "uuid",
    "code": "SUMMER2025",
    "discountAmount": 200000,
    "originalAmount": 1500000,
    "finalAmount": 1300000,
    "valid": true
  }
}
```

**Các trường hợp lỗi khi apply voucher:**

| Tình huống | HTTP | Message |
|-----------|------|---------|
| Mã không tồn tại | 404 | "Mã voucher không tồn tại" |
| Voucher hết hạn | 422 | "Voucher đã hết hạn" |
| Voucher đã hết lượt | 422 | "Voucher đã hết lượt sử dụng" |
| User đã dùng voucher này | 422 | "Bạn đã sử dụng voucher này rồi" |
| Đơn hàng < giá trị tối thiểu | 422 | "Đơn tối thiểu 1.000.000đ để dùng voucher" |
| Voucher không áp dụng cho tour này | 422 | "Voucher không áp dụng cho tour này" |

---

## 🚫 4. Disable Voucher

**API:** `PATCH /api/v1/vouchers/{id}/disable`  
**Pre-condition:** Voucher đang ACTIVE

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **VM09** | Vô hiệu hóa voucher | ✅ Voucher status: INACTIVE, không dùng được nữa | ✅ | ✅ | ✅ |

```http
PATCH {{BASE_URL}}/api/v1/vouchers/{{VOUCHER_ID}}/disable
Authorization: Bearer {{ACCESS_TOKEN}}
```

---

## 📱 UI Test - Voucher Screens

### Màn hình Nhập Voucher (Phụ huynh - Checkout)

```
Test UI-VM-001: Áp dụng voucher
✅ Ô nhập mã voucher có placeholder "Nhập mã giảm giá"
✅ Nút "Áp dụng" hoạt động
✅ Loading indicator khi đang kiểm tra
✅ Success: Hiển thị số tiền được giảm màu xanh
✅ Error: Hiển thị message lỗi màu đỏ bên dưới
✅ Nút "Xóa" để bỏ voucher đã áp dụng
✅ Tổng tiền cập nhật real-time
```

### Màn hình Quản lý Voucher (School Admin)

```
Test UI-VM-002: Tạo voucher
✅ Có thể chọn loại: % hoặc số tiền cố định
✅ Auto-generate mã hoặc nhập thủ công
✅ Cài đặt giới hạn: Tổng lượt dùng, lượt/user
✅ Chọn tour áp dụng (all hoặc specific)
✅ Tạo thành công → Copy mã để chia sẻ

Test UI-VM-003: Thống kê voucher
✅ Hiển thị: Tổng lượt đã dùng / Tổng lượt còn lại
✅ Hiển thị tổng tiền đã giảm
✅ Lịch sử sử dụng theo thời gian
```
