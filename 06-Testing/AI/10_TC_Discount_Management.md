# 10 – Test Cases: Discount Management

> **Module:** Discount Management (Giảm giá/Khuyến mãi)  
> **Prefix:** DM  
> **Tổng Test Cases:** 6  
> **Vòng test:** 3 rounds  

---

## 📊 Thống kê module

| Vòng | Passed | Failed | Pending |
|------|--------|--------|---------|
| Round 1 | 6 | 0 | 0 |
| Round 2 | 6 | 0 | 0 |
| Round 3 | 6 | 0 | 0 |

---

> **📌 Ánh xạ dự án VentourKid:**  
> Discount = Chương trình giảm giá áp dụng trực tiếp lên Tour Package (ví dụ: Giảm 20% cho tour cuối tuần, Giảm 500.000đ cho booking từ 3 học sinh trở lên)

---

## 📋 1. View Discount List

**API:** `GET /api/v1/discounts`  
**Pre-condition:** Đăng nhập với quyền School hoặc Operator

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **DM01** | Xem danh sách discount | ✅ Danh sách discount với thông tin: tên, giá trị, điều kiện, hạn, trạng thái | ✅ | ✅ | ✅ |

```http
GET {{BASE_URL}}/api/v1/discounts?page=0&size=10&status=ACTIVE
Authorization: Bearer {{ACCESS_TOKEN}}
```

**Expected Response:**
```json
{
  "status": 200,
  "data": {
    "content": [
      {
        "id": "uuid",
        "name": "Giảm giá cuối tuần",
        "type": "PERCENTAGE",
        "value": 20,
        "minStudents": 10,
        "validFrom": "2025-03-01T00:00:00Z",
        "validTo": "2025-06-30T23:59:59Z",
        "status": "ACTIVE"
      }
    ]
  }
}
```

---

## ➕ 2. Create Discount

**API:** `POST /api/v1/discounts`  
**Pre-condition:** Đăng nhập với quyền School hoặc Operator

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **DM02** | Tạo discount thành công | Dữ liệu hợp lệ | ✅ Discount được tạo với ID mới | ✅ | ✅ | ✅ |
| **DM03** | Giá trị discount không hợp lệ | value: `-10` hoặc `150%` | ❌ "Giá trị discount không hợp lệ" | ✅ | ✅ | ✅ |
| **DM04** | Ngày kết thúc trước ngày bắt đầu | validTo < validFrom | ❌ "Ngày kết thúc phải sau ngày bắt đầu" | ✅ | ✅ | ✅ |

**Postman Test:**
```http
POST {{BASE_URL}}/api/v1/discounts
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "name": "Giảm 20% Hè 2025",
  "description": "Áp dụng cho tất cả tour mùa hè",
  "type": "PERCENTAGE",
  "value": 20,
  "minStudents": 15,
  "validFrom": "2025-06-01T00:00:00Z",
  "validTo": "2025-08-31T23:59:59Z",
  "applicableTourIds": ["{{TOUR_ID_1}}", "{{TOUR_ID_2}}"]
}
```

---

## 🎯 3. Apply Discount for Tour

**API:** `PATCH /api/v1/tour-packages/{id}/discount`  
**Pre-condition:** Discount tồn tại và đang ACTIVE

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **DM05** | Áp dụng discount cho tour | ✅ Giá tour cập nhật với discount, hiển thị giá gốc và giá sau giảm | ✅ | ✅ | ✅ |

```http
PATCH {{BASE_URL}}/api/v1/tour-packages/{{TOUR_ID}}/discount
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "discountId": "{{DISCOUNT_ID}}"
}
```

---

## 🚫 4. Disable Discount

**API:** `PATCH /api/v1/discounts/{id}/disable`  
**Pre-condition:** Discount đang ACTIVE

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **DM06** | Vô hiệu hóa discount | ✅ Discount status: INACTIVE, không áp dụng được nữa | ✅ | ✅ | ✅ |

```http
PATCH {{BASE_URL}}/api/v1/discounts/{{DISCOUNT_ID}}/disable
Authorization: Bearer {{ACCESS_TOKEN}}
```

---

## 📱 UI Test - Discount Screens

### Màn hình Quản lý Discount (School Admin)

```
Test UI-DM-001: Tạo discount
✅ Form có các trường: Tên, Loại (% hoặc số tiền cố định), Giá trị
✅ Datepicker cho ngày bắt đầu và kết thúc
✅ Multi-select chọn tour áp dụng
✅ Preview xem giá tour sau khi áp discount
✅ Tạo thành công → Discount xuất hiện trong danh sách

Test UI-DM-002: Danh sách discount
✅ Filter theo: Đang hoạt động / Hết hạn / Vô hiệu
✅ Hiển thị badge "Sắp hết hạn" (< 7 ngày)
✅ Nút Disable hoạt động với confirm dialog
```

### Hiển thị Discount trên Tour (Phụ huynh)

```
Test UI-DM-003: Xem tour có discount
✅ Giá gốc bị gạch ngang (strike-through)
✅ Giá sau giảm hiển thị màu nổi bật (đỏ/cam)
✅ Badge "Giảm 20%" hiển thị rõ ràng
✅ Điều kiện áp dụng hiển thị (VD: "Từ 15 học sinh")
```
