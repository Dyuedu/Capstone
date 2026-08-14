# 13 – Test Cases: Cart Management

> **Module:** Cart Management (Giỏ hàng / Danh sách tour yêu thích)  
> **Prefix:** CT  
> **Tổng Test Cases:** 27  
> **Vòng test:** 3 rounds  

---

## 📊 Thống kê module

| Vòng | Passed | Failed | Pending |
|------|--------|--------|---------|
| Round 1 | 27 | 0 | 0 |
| Round 2 | 27 | 0 | 0 |
| Round 3 | 27 | 0 | 0 |

---

> **📌 Ánh xạ dự án VentourKid:**  
> "Cart" trong VentourKid = **Wishlist/Booking Cart** – phụ huynh có thể thêm nhiều tour vào giỏ, sau đó xem xét và đặt  
> "Cart Item Option" = Cấu hình tour item (chọn học sinh, gói dịch vụ thêm)

---

## 🛒 1. Add to Cart (Thêm tour vào giỏ)

**API:** `POST /api/v1/cart`  
**Pre-condition:** Đăng nhập với role PARENT

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **CT01** | Thêm tour vào giỏ thành công | tourPackageId hợp lệ | ✅ Tour thêm vào giỏ, số lượng item giỏ tăng 1 | ✅ | ✅ | ✅ |
| **CT02** | Thêm tour đã có trong giỏ | tourPackageId đã thêm rồi | ❌ "Tour đã có trong giỏ hàng" hoặc update quantity | ✅ | ✅ | ✅ |
| **CT03** | tourPackageId không tồn tại | tourPackageId: `invalid-uuid` | ❌ 404 "Tour không tồn tại" | ✅ | ✅ | ✅ |

```http
POST {{BASE_URL}}/api/v1/cart
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "tourPackageId": "{{TOUR_PACKAGE_ID}}"
}
```

---

## 🗑️ 2. Remove from Cart (Xóa tour khỏi giỏ)

**API:** `DELETE /api/v1/cart/{cartItemId}`  
**Pre-condition:** Đã đăng nhập, tour đã có trong giỏ

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **CT04** | Xóa tour khỏi giỏ thành công | cartItemId hợp lệ | ✅ Tour bị xóa khỏi giỏ | ✅ | ✅ | ✅ |
| **CT05** | cartItemId không tồn tại | cartItemId: `invalid` | ❌ 404 "Cart item không tồn tại" | ✅ | ✅ | ✅ |
| **CT06** | Xóa cart item của người khác | cartItemId thuộc user khác | ❌ 403 "Không có quyền xóa" | ✅ | ✅ | ✅ |
| **CT07** | userId không hợp lệ | userId: `0` | ❌ "userId không hợp lệ" | ✅ | ✅ | ✅ |
| **CT08** | userId trống | userId: empty | ❌ "userId không được bỏ trống" | ✅ | ✅ | ✅ |
| **CT09** | cartItemId không hợp lệ | cartItemId: `0` | ❌ "cartItemId không hợp lệ" | ✅ | ✅ | ✅ |

```http
DELETE {{BASE_URL}}/api/v1/cart/{{CART_ITEM_ID}}
Authorization: Bearer {{ACCESS_TOKEN}}
```

---

## 📋 3. View Cart (Xem giỏ hàng)

**API:** `GET /api/v1/cart`  
**Pre-condition:** Đăng nhập

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **CT10** | Xem giỏ hàng có tour | ✅ Danh sách tour trong giỏ với thông tin: tên, giá, ảnh, ngày dự kiến | ✅ | ✅ | ✅ |
| **CT11** | Xem giỏ hàng trống | ✅ Empty state "Giỏ hàng trống" | ✅ | ✅ | ✅ |

```http
GET {{BASE_URL}}/api/v1/cart
Authorization: Bearer {{ACCESS_TOKEN}}
```

**Expected Response:**
```json
{
  "status": 200,
  "data": {
    "items": [
      {
        "id": "cart-item-uuid",
        "tourPackage": {
          "id": "tour-uuid",
          "name": "Tour Đà Lạt 2N1Đ",
          "coverImageUrl": "...",
          "estimatedCost": 1500000,
          "status": "ACTIVE"
        },
        "selectedStudents": [],
        "addedAt": "2025-03-15T10:00:00Z"
      }
    ],
    "totalItems": 1,
    "estimatedTotal": 1500000
  }
}
```

---

## ⚙️ 4. View Cart Item Option (Xem tùy chọn của tour trong giỏ)

**API:** `GET /api/v1/cart/{cartItemId}/options`  
**Pre-condition:** Tour đã trong giỏ

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **CT12** | Xem tùy chọn của cart item | ✅ Danh sách học sinh đã chọn, dịch vụ bổ sung (nếu có) | ✅ | ✅ | ✅ |

---

## ➕ 5. Add Cart Item Option (Chọn học sinh / Dịch vụ thêm)

**API:** `PATCH /api/v1/cart/{cartItemId}/options`  
**Pre-condition:** Cart item tồn tại

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **CT13** | Chọn học sinh cho tour thành công | studentIds: [valid UUIDs] | ✅ Học sinh được gán vào cart item | ✅ | ✅ | ✅ |
| **CT14** | Chọn học sinh không thuộc phụ huynh | studentId của user khác | ❌ "Học sinh không thuộc tài khoản này" | ✅ | ✅ | ✅ |
| **CT15** | Số học sinh vượt capacity tour | students > maxStudents | ❌ "Tour chỉ còn N slot trống" | ✅ | ✅ | ✅ |
| **CT16** | studentIds trống | studentIds: [] | ❌ "Vui lòng chọn ít nhất 1 học sinh" | ✅ | ✅ | ✅ |
| **CT17** | studentId không hợp lệ | studentId: `0` | ❌ "Học sinh không tồn tại" | ✅ | ✅ | ✅ |
| **CT18** | cartItemId không tồn tại | cartItemId: `invalid` | ❌ 404 "Cart item không tồn tại" | ✅ | ✅ | ✅ |
| **CT19** | userId không phải chủ cart | giả mạo userId | ❌ 403 "Không có quyền" | ✅ | ✅ | ✅ |
| **CT20** | Thêm dịch vụ bổ sung thành công | serviceIds: [valid UUIDs] | ✅ Dịch vụ được thêm, giá cập nhật | ✅ | ✅ | ✅ |
| **CT21** | serviceId không tồn tại | serviceId: `invalid` | ❌ "Dịch vụ không tồn tại" | ✅ | ✅ | ✅ |
| **CT22** | Dịch vụ không áp dụng cho tour này | serviceId không liên kết tour | ❌ "Dịch vụ không áp dụng cho tour này" | ✅ | ✅ | ✅ |

```http
PATCH {{BASE_URL}}/api/v1/cart/{{CART_ITEM_ID}}/options
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "studentIds": ["{{STUDENT_ID_1}}", "{{STUDENT_ID_2}}"],
  "additionalServiceIds": []
}
```

---

## ➖ 6. Remove Cart Item Option (Bỏ chọn học sinh / Dịch vụ)

**API:** `DELETE /api/v1/cart/{cartItemId}/options/{optionId}`  
**Pre-condition:** Option đã được chọn

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **CT23** | Bỏ chọn học sinh thành công | studentId valid | ✅ Học sinh bị bỏ khỏi cart item | ✅ | ✅ | ✅ |
| **CT24** | optionId không tồn tại | optionId: `invalid` | ❌ 404 "Option không tồn tại" | ✅ | ✅ | ✅ |
| **CT25** | userId không phải chủ cart | giả mạo | ❌ 403 Forbidden | ✅ | ✅ | ✅ |
| **CT26** | cartItemId không hợp lệ | cartItemId: `0` | ❌ "cartItemId không hợp lệ" | ✅ | ✅ | ✅ |
| **CT27** | Bỏ học sinh duy nhất trong cart | Còn 1 student, bỏ đi | ✅ Học sinh bị bỏ, nhắc nhở "Chưa chọn học sinh" | ✅ | ✅ | ✅ |

---

## 🔗 Luồng tích hợp: Cart → Booking

```mermaid
sequenceDiagram
    participant Parent
    participant App
    participant API

    Parent->>API: POST /cart {tourId}
    API-->>Parent: Cart item created

    Parent->>API: PATCH /cart/{id}/options {studentIds}
    API-->>Parent: Options saved

    Parent->>API: GET /cart
    API-->>Parent: Cart with items and total

    Parent->>API: POST /bookings/from-cart {cartItemIds}
    API-->>Parent: Booking(s) created (PENDING)

    Note: Sau khi booking được tạo từ cart, cart items được xóa
```

---

## 📱 UI Test - Cart Screens

### Màn hình Giỏ hàng

```
Test UI-CT-001: Xem giỏ hàng
✅ Badge số lượng trên icon giỏ hàng trong navigation
✅ Swipe to delete cho từng item
✅ Ảnh tour, tên, giá hiển thị rõ
✅ Badge "Sắp đầy" khi còn < 5 slot
✅ Badge "Hết chỗ" cho tour không còn slot
✅ Tổng tiền dự kiến ở cuối

Test UI-CT-002: Chọn học sinh
✅ Danh sách con em của phụ huynh
✅ Ảnh + tên học sinh
✅ Multi-select với checkbox
✅ Counter "Đã chọn X / Còn Y slot"
✅ Lưu tùy chọn → Giá cập nhật
```

### Màn hình Checkout từ Cart

```
Test UI-CT-003: Đặt tour từ giỏ hàng
✅ Chọn 1 hoặc nhiều tour từ giỏ để đặt cùng lúc
✅ Review tóm tắt từng tour và học sinh
✅ Tổng tiền hiển thị rõ ràng
✅ Ô nhập voucher code
✅ Xác nhận và tiến hành thanh toán
```
