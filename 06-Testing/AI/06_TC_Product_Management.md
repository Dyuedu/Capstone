# 06 – Test Cases: Product Management

> **Module:** Product Management (Tour Package / Sản phẩm dịch vụ)  
> **Prefix:** PM  
> **Tổng Test Cases:** 25  
> **Vòng test:** 3 rounds  

---

## 📊 Thống kê module

| Vòng | Passed | Failed | Pending |
|------|--------|--------|---------|
| Round 1 | 25 | 0 | 0 |
| Round 2 | 25 | 0 | 0 |
| Round 3 | 25 | 0 | 0 |

---

> **📌 Ánh xạ dự án VentourKid:**  
> "Product" trong context VentourKid tương ứng với **Tour Package** (gói tour) và các dịch vụ đi kèm.

---

## 🏪 1. View Shop's Product List (Shopkeeper)

**API (VentourKid):** `GET /api/v1/tour-packages` (School view)  
**Pre-condition:** Đã đăng nhập với quyền School/Admin

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **PM01** | Xem danh sách tour/gói dịch vụ của mình | ✅ Danh sách tour của school hiển thị, có phân trang | ✅ | ✅ | ✅ |

```http
GET {{BASE_URL}}/api/v1/tour-packages?page=0&size=10
Authorization: Bearer {{ACCESS_TOKEN}}
```

---

## ➕ 2. Add Product (Tạo Tour Package)

**API:** `POST /api/v1/tour-packages`  
**Pre-condition:** Đã đăng nhập với quyền School

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **PM02** | Tạo tour với dữ liệu hợp lệ | Tất cả trường bắt buộc hợp lệ | ✅ Tour được tạo, ID trả về | ✅ | ✅ | ✅ |
| **PM03** | Tên tour trống | name: `""` | ❌ "Tên tour không được bỏ trống" | ✅ | ✅ | ✅ |
| **PM04** | Mô tả trống | description: `""` | ❌ "Mô tả không được bỏ trống" | ✅ | ✅ | ✅ |
| **PM05** | Số học sinh tối đa không hợp lệ | maxStudents: `-1` | ❌ "Số học sinh phải > 0" | ✅ | ✅ | ✅ |
| **PM06** | Số học sinh tối thiểu > tối đa | min: 50, max: 30 | ❌ "Số học sinh tối thiểu phải ≤ tối đa" | ✅ | ✅ | ✅ |
| **PM07** | Giá dự kiến âm | cost: `-100000` | ❌ "Giá phải ≥ 0" | ✅ | ✅ | ✅ |
| **PM08** | Không chọn điểm đến | destinationId: `null` | ❌ "Điểm đến không được bỏ trống" | ✅ | ✅ | ✅ |
| **PM09** | Số ngày tour = 0 | durationDays: `0` | ❌ "Số ngày phải ≥ 1" | ✅ | ✅ | ✅ |
| **PM10** | Không upload ảnh | coverImage: `null` | ❌ "Ảnh bìa không được bỏ trống" | ✅ | ✅ | ✅ |
| **PM11** | Ảnh sai định dạng | coverImage: file PDF | ❌ "Định dạng ảnh không hợp lệ (chỉ JPG, PNG)" | ✅ | ✅ | ✅ |

**Postman Test:**
```http
POST {{BASE_URL}}/api/v1/tour-packages
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "name": "Tour Đà Lạt 2 ngày 1 đêm",
  "description": "Hành trình khám phá thành phố sương mù",
  "destinationId": "{{DESTINATION_ID}}",
  "maxStudents": 50,
  "minStudents": 20,
  "durationDays": 2,
  "estimatedCost": 1500000,
  "status": "DRAFT",
  "coverImageUrl": "https://storage.ventourkid.vn/tours/dalat.jpg"
}
```

---

## ✏️ 3. Edit Product (Cập nhật Tour Package)

**API:** `PATCH /api/v1/tour-packages/{id}`  
**Pre-condition:** Đã đăng nhập, là chủ tour

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **PM12** | Cập nhật tour thành công | Dữ liệu hợp lệ | ✅ Tour được cập nhật | ✅ | ✅ | ✅ |
| **PM13** | Tên tour trống | name: `""` | ❌ "Tên tour không được bỏ trống" | ✅ | ✅ | ✅ |
| **PM14** | Số học sinh không hợp lệ | maxStudents: `0` | ❌ "Số học sinh phải > 0" | ✅ | ✅ | ✅ |
| **PM15** | Giá âm | cost: `-1` | ❌ "Giá phải ≥ 0" | ✅ | ✅ | ✅ |
| **PM16** | Cập nhật tour đang diễn ra | tourId của tour ACTIVE | ❌ "Không thể chỉnh sửa tour đang diễn ra" | ✅ | ✅ | ✅ |
| **PM17** | Cập nhật tour người khác | tourId thuộc school khác | ❌ 403 Forbidden | ✅ | ✅ | ✅ |
| **PM18** | Ảnh sai định dạng | image: .PDF | ❌ "Định dạng file không hợp lệ" | ✅ | ✅ | ✅ |

---

## 🗑️ 4. Delete Product (Xóa Tour Package)

**API:** `DELETE /api/v1/tour-packages/{id}`  
**Pre-condition:** Đã đăng nhập, là chủ tour

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **PM19** | Xóa tour thành công | ✅ Tour bị xóa (soft delete, status: DELETED) | ✅ | ✅ | ✅ |

---

## 📋 5. View Product List (Public Tour List)

**API:** `GET /api/v1/public/tour-packages`  
**Pre-condition:** Không cần đăng nhập

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **PM20** | Xem danh sách tour công khai | ✅ Chỉ hiển thị tour PUBLISHED, có phân trang | ✅ | ✅ | ✅ |

---

## 🔍 6. View Product Detail (Shopkeeper View)

**API:** `GET /api/v1/tour-packages/{id}`  
**Pre-condition:** Đã đăng nhập với quyền School

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **PM21** | Xem chi tiết tour (School view) | ✅ Hiển thị đầy đủ thông tin + thống kê booking | ✅ | ✅ | ✅ |

---

## 👀 7. View Product Detail (Customer View)

**API:** `GET /api/v1/public/tour-packages/{id}`  
**Pre-condition:** Không cần đăng nhập

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **PM22** | Xem chi tiết tour (Phụ huynh view) | ✅ Thông tin tour, ảnh, điểm đến, giá, số slot còn lại | ✅ | ✅ | ✅ |

---

## ⭐ 8. Get All Tour Feedback/Reviews

**API:** `GET /api/v1/public/tour-packages/{id}/feedback`  
**Pre-condition:** Tour đã có feedback

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **PM23** | Xem feedback/đánh giá của tour | ✅ Danh sách đánh giá, rating trung bình hiển thị | ✅ | ✅ | ✅ |

---

## 🔗 9. Get Similar Tours

**API:** `GET /api/v1/public/tour-packages/{id}/similar`  
**Pre-condition:** Tour tồn tại

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **PM24** | Gợi ý tour tương tự | ✅ Danh sách 5-10 tour cùng điểm đến hoặc cùng school | ✅ | ✅ | ✅ |

---

## 🏫 10. Get All School's Tours

**API:** `GET /api/v1/public/schools/{id}/tours`  
**Pre-condition:** Không cần đăng nhập

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **PM25** | Xem tất cả tour của một trường | ✅ Danh sách tour PUBLISHED của trường đó | ✅ | ✅ | ✅ |

---

## 📱 UI Test - Tour Package Screens

### Màn hình Tạo Tour (School)

```
Test UI-PM-001: Tạo tour mới
✅ Form tạo tour có đủ các trường bắt buộc
✅ Datepicker hoạt động cho ngày bắt đầu/kết thúc
✅ Upload ảnh từ gallery (hỗ trợ JPG, PNG, ≤ 5MB)
✅ Chọn điểm đến từ dropdown (danh sách có sẵn)
✅ Preview tour trước khi publish
✅ Lưu nháp hoạt động

Test UI-PM-002: Validation form
✅ Highlight trường lỗi màu đỏ
✅ Error message rõ ràng bên dưới field
✅ Nút Submit disable khi form có lỗi
```

### Màn hình Danh sách Tour (Phụ huynh)

```
Test UI-PM-003: Xem và tìm kiếm tour
✅ Filter theo: Điểm đến, Giá, Số ngày, Rating
✅ Sắp xếp: Mới nhất, Giá tăng/giảm, Rating cao nhất
✅ Card tour hiển thị: Ảnh, Tên, Điểm đến, Giá, Rating
✅ Badge "Hot" / "Sắp hết chỗ" hiển thị đúng
✅ Tìm kiếm theo keyword hoạt động
```
