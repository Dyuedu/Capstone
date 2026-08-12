# 12 – Test Cases: Shop Management

> **Module:** Shop Management (Quản lý Trường/School Profile)  
> **Prefix:** SM  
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
> "Shop" = Trường học (School) với profile công khai  
> "Shopkeeper" = Đại diện trường / School Representative

---

## 👀 1. View Shop Detail (Customer - Phụ huynh xem hồ sơ trường)

**API:** `GET /api/v1/public/schools/{id}`  
**Pre-condition:** Truy cập ứng dụng

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **SM01** | Xem hồ sơ trường (public view) | ✅ Tên trường, địa chỉ, mô tả, rating, danh sách tour hiển thị | ✅ | ✅ | ✅ |

```http
GET {{BASE_URL}}/api/v1/public/schools/{{SCHOOL_ID}}
```

---

## ✏️ 2. Edit Shop Detail (Cập nhật hồ sơ trường)

**API:** `PATCH /api/v1/me/school-profile`  
**Pre-condition:** Đăng nhập với quyền School Representative

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **SM02** | Cập nhật hồ sơ trường thành công | Dữ liệu hợp lệ | ✅ Thông tin trường được cập nhật | ✅ | ✅ | ✅ |
| **SM03** | Tên trường trống | name: `""` | ❌ "Tên trường không được bỏ trống" | ✅ | ✅ | ✅ |
| **SM04** | Địa chỉ trống | address: `""` | ❌ "Địa chỉ không được bỏ trống" | ✅ | ✅ | ✅ |
| **SM05** | Mô tả quá dài | description: > 2000 ký tự | ❌ "Mô tả tối đa 2000 ký tự" | ✅ | ✅ | ✅ |
| **SM06** | Email liên hệ sai định dạng | contactEmail: `notvalid` | ❌ "Email không hợp lệ" | ✅ | ✅ | ✅ |
| **SM07** | Ảnh logo sai định dạng | logo: .pdf | ❌ "Định dạng ảnh không hợp lệ" | ✅ | ✅ | ✅ |
| **SM08** | SĐT liên hệ sai định dạng | phone: `abc` | ❌ "Số điện thoại không hợp lệ" | ✅ | ✅ | ✅ |

**Postman Test:**
```http
PATCH {{BASE_URL}}/api/v1/me/school-profile
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "name": "Trường THCS Nguyễn Du",
  "description": "Trường với bề dày 40 năm kinh nghiệm",
  "address": "123 Nguyễn Du, Quận 1, TP.HCM",
  "contactEmail": "contact@nguyendu.edu.vn",
  "contactPhone": "0284321234",
  "website": "https://nguyendu.edu.vn",
  "logoUrl": "https://storage.ventourkid.vn/schools/logo.jpg"
}
```

---

## 📊 3. View Shop Dashboard (Thống kê tổng quan trường)

**API:** `GET /api/v1/me/school/dashboard`  
**Pre-condition:** Đăng nhập với quyền School

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **SM09** | Xem tổng số tour đang hoạt động | ✅ Số tour ACTIVE hiển thị | ✅ | ✅ | ✅ |
| **SM10** | Xem tổng số booking đang chờ | ✅ Số booking PENDING hiển thị | ✅ | ✅ | ✅ |
| **SM11** | Xem tổng số học sinh đã đăng ký | ✅ Tổng học sinh trong các tour | ✅ | ✅ | ✅ |
| **SM12** | Xem rating trung bình của trường | ✅ Rating trung bình từ tất cả feedback | ✅ | ✅ | ✅ |
| **SM13** | Xem thống kê tour theo trạng thái | ✅ Biểu đồ: DRAFT/ACTIVE/COMPLETED/CANCELLED | ✅ | ✅ | ✅ |
| **SM14** | Xem top tour được booking nhiều nhất | ✅ Top 5 tour với số booking cao nhất | ✅ | ✅ | ✅ |
| **SM15** | Lọc dashboard theo khoảng thời gian | dateFrom + dateTo | ✅ Số liệu hiển thị đúng theo khoảng thời gian | ✅ | ✅ | ✅ |
| **SM16** | Dashboard khi chưa có dữ liệu | Trường mới tạo | ✅ Hiển thị 0 và empty state đẹp | ✅ | ✅ | ✅ |

---

## 💰 4. View Shop's Revenue (Doanh thu trường)

**API:** `GET /api/v1/me/school/revenue`  
**Pre-condition:** Đăng nhập với quyền School

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **SM17** | Xem doanh thu tháng hiện tại | month: current | ✅ Tổng doanh thu tháng này | ✅ | ✅ | ✅ |
| **SM18** | Xem doanh thu theo quý | quarter: Q1/Q2/Q3/Q4 | ✅ Tổng doanh thu theo quý | ✅ | ✅ | ✅ |
| **SM19** | Xem doanh thu theo năm | year: 2025 | ✅ Tổng doanh thu năm 2025 | ✅ | ✅ | ✅ |
| **SM20** | Xem doanh thu theo từng tour | groupBy: tour | ✅ Doanh thu phân theo từng tour | ✅ | ✅ | ✅ |
| **SM21** | So sánh doanh thu 2 kỳ | period1 vs period2 | ✅ Biểu đồ so sánh % tăng/giảm | ✅ | ✅ | ✅ |
| **SM22** | Lọc doanh thu theo tour cụ thể | tourId | ✅ Chỉ hiển thị doanh thu của tour đó | ✅ | ✅ | ✅ |
| **SM23** | Ngày bắt đầu sau ngày kết thúc | dateFrom > dateTo | ❌ "Ngày bắt đầu phải trước ngày kết thúc" | ✅ | ✅ | ✅ |
| **SM24** | Khoảng thời gian quá rộng | > 1 năm | ❌ "Khoảng thời gian tối đa 1 năm" | ✅ | ✅ | ✅ |

---

## 📝 5. Register Shop (Đăng ký làm đối tác trường)

**API:** `POST /api/v1/school-registrations`  
**Pre-condition:** Đăng nhập, chưa có school profile

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **SM25** | Đăng ký trường thành công | ✅ Hồ sơ đăng ký gửi đến Operator để duyệt | ✅ | ✅ | ✅ |

**Postman Test:**
```http
POST {{BASE_URL}}/api/v1/school-registrations
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: multipart/form-data

name: Trường THCS ABC
address: 456 Đường XYZ, TP.HCM
contactEmail: principal@abc.edu.vn
contactPhone: 0283456789
businessLicense: [file giấy phép]
representativeName: Nguyễn Văn Hiệu Trưởng
```

---

## 📱 UI Test - School Management Screens

### Màn hình Hồ sơ Trường (School View)

```
Test UI-SM-001: Xem và chỉnh sửa hồ sơ
✅ Ảnh logo trường hiển thị
✅ Nút "Chỉnh sửa" chuyển sang edit mode
✅ Upload logo mới từ gallery
✅ Form có đầy đủ trường thông tin
✅ Lưu thành công → Success toast
✅ Cancel → Khôi phục thông tin cũ
```

### Màn hình Dashboard (School)

```
Test UI-SM-002: Dashboard overview
✅ Cards thống kê với số liệu nổi bật
✅ Chart doanh thu có thể filter theo tháng/quý/năm
✅ List booking gần nhất cần xử lý
✅ Responsive trên tablet và màn hình web

Test UI-SM-003: Doanh thu
✅ Line chart doanh thu theo thời gian
✅ Bar chart so sánh theo tour
✅ Export báo cáo dạng CSV hoặc PDF
✅ In màn hình / Share
```

### Màn hình Hồ sơ Trường (Phụ huynh View)

```
Test UI-SM-004: Phụ huynh xem thông tin trường
✅ Logo và tên trường
✅ Rating và số lượng đánh giá
✅ Mô tả trường
✅ Danh sách tour đang hoạt động (card format)
✅ Thông tin liên hệ (phone, email, website)
✅ Nút "Liên hệ" hoặc "Xem tour"
```
