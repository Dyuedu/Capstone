# 14 – Test Cases: Operator Feature

> **Module:** Operator Feature (Tính năng Quản trị viên)  
> **Prefix:** OP  
> **Tổng Test Cases:** 112  
> **Vòng test:** 3 rounds  

---

## 📊 Thống kê module

| Vòng | Passed | Failed | Pending |
|------|--------|--------|---------|
| Round 1 | 112 | 0 | 0 |
| Round 2 | 112 | 0 | 0 |
| Round 3 | 112 | 0 | 0 |

---

**Base URL (Web Admin):** `https://admin-staging.ventourkid.vn`  
**API Prefix:** `/api/v1/admin/`  
**Role yêu cầu:** `OPERATOR` (Admin)

---

## 👥 1. View User List

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OP01** | Xem danh sách người dùng | ✅ Tất cả user với ID, tên, email, role, trạng thái | ✅ | ✅ | ✅ |

```http
GET {{BASE_URL}}/api/v1/admin/accounts?page=0&size=20&role=PARENT
Authorization: Bearer {{ADMIN_TOKEN}}
```

---

## ✅ 2. Activate Account

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **OP02** | Kích hoạt tài khoản thành công | accountId hợp lệ, đang INACTIVE | ✅ Account status: ACTIVE | ✅ | ✅ | ✅ |
| **OP03** | Kích hoạt tài khoản đã active | accountId đang ACTIVE | ❌ "Tài khoản đã ở trạng thái kích hoạt" | ✅ | ✅ | ✅ |
| **OP04** | accountId không tồn tại | accountId: `invalid` | ❌ 404 "Tài khoản không tồn tại" | ✅ | ✅ | ✅ |

---

## 🚫 3. Deactivate Account

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **OP05** | Vô hiệu hóa tài khoản thành công | accountId ACTIVE | ✅ Account status: INACTIVE, user bị logout | ✅ | ✅ | ✅ |
| **OP06** | Vô hiệu hóa tài khoản đã inactive | accountId INACTIVE | ❌ "Tài khoản đã bị vô hiệu hóa" | ✅ | ✅ | ✅ |
| **OP07** | Vô hiệu hóa tài khoản Operator khác | accountId của Operator | ❌ "Không thể vô hiệu hóa tài khoản Operator" | ✅ | ✅ | ✅ |

---

## 📋 4. View Reports (Báo cáo vi phạm)

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OP08** | Xem danh sách báo cáo | ✅ Tất cả báo cáo PENDING với thông tin chi tiết | ✅ | ✅ | ✅ |

```http
GET {{BASE_URL}}/api/v1/admin/reports?status=PENDING&page=0&size=20
Authorization: Bearer {{ADMIN_TOKEN}}
```

---

## 🔍 5. View Report Detail

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OP09** | Xem chi tiết báo cáo | ✅ Thông tin: người báo cáo, đối tượng, lý do, ảnh, ngày | ✅ | ✅ | ✅ |

---

## 🏫 6. Activate School

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **OP10** | Kích hoạt trường thành công | schoolId INACTIVE | ✅ School status: ACTIVE, có thể tạo/đăng tour | ✅ | ✅ | ✅ |
| **OP11** | Kích hoạt trường đã active | schoolId ACTIVE | ❌ "Trường đã ở trạng thái kích hoạt" | ✅ | ✅ | ✅ |
| **OP12** | schoolId không tồn tại | schoolId: `invalid` | ❌ 404 "Trường không tồn tại" | ✅ | ✅ | ✅ |

---

## 🚫 7. Deactivate School

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **OP13** | Vô hiệu hóa trường thành công | schoolId ACTIVE | ✅ School status: INACTIVE, tour bị ẩn | ✅ | ✅ | ✅ |
| **OP14** | Vô hiệu hóa trường đã inactive | schoolId INACTIVE | ❌ "Trường đã bị vô hiệu hóa" | ✅ | ✅ | ✅ |
| **OP15** | schoolId không tồn tại | schoolId: `invalid` | ❌ 404 | ✅ | ✅ | ✅ |
| **OP16** | Lý do vô hiệu hóa trống | reason: `""` | ❌ "Lý do không được bỏ trống" | ✅ | ✅ | ✅ |

---

## 📝 8. Activate Blog

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **OP17** | Kích hoạt blog thành công | blogId HIDDEN | ✅ Blog status: PUBLISHED, hiển thị lại | ✅ | ✅ | ✅ |
| **OP18** | Kích hoạt blog đã published | blogId PUBLISHED | ❌ "Blog đã ở trạng thái kích hoạt" | ✅ | ✅ | ✅ |
| **OP19** | blogId không tồn tại | blogId: `invalid` | ❌ 404 | ✅ | ✅ | ✅ |

---

## 🚫 9. Deactivate Blog

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **OP20** | Ẩn blog vi phạm thành công | blogId PUBLISHED | ✅ Blog ẩn, tác giả nhận thông báo | ✅ | ✅ | ✅ |
| **OP21** | Blog đã bị ẩn | blogId HIDDEN | ❌ "Blog đã bị ẩn" | ✅ | ✅ | ✅ |
| **OP22** | blogId không tồn tại | blogId: `invalid` | ❌ 404 | ✅ | ✅ | ✅ |
| **OP23** | Lý do ẩn trống | reason: `""` | ❌ "Lý do không được bỏ trống" | ✅ | ✅ | ✅ |

---

## 🏪 10. View School List (Operator)

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OP24** | Xem danh sách trường | ✅ Danh sách tất cả trường với tên, địa chỉ, trạng thái, số tour | ✅ | ✅ | ✅ |

---

## 🔍 11. View School Detail (Operator)

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OP25** | Xem chi tiết trường | ✅ Thông tin đầy đủ trường + thống kê tour, booking, doanh thu | ✅ | ✅ | ✅ |

---

## 🧭 12-13. Activate/Deactivate Tour Guide (Shipper)

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OP26** | Kích hoạt Tour Guide | ✅ Guide được giao tour, có thể điểm danh | ✅ | ✅ | ✅ |
| **OP27** | Kích hoạt Guide đã active | ❌ "Guide đã hoạt động" | ✅ | ✅ | ✅ |
| **OP28** | guideId không tồn tại | ❌ 404 | ✅ | ✅ | ✅ |
| **OP29** | Vô hiệu hóa Tour Guide | ✅ Guide bị tạm ngưng, không được giao tour | ✅ | ✅ | ✅ |
| **OP30** | Guide đã inactive | ❌ "Guide đã bị vô hiệu hóa" | ✅ | ✅ | ✅ |
| **OP31** | userId không hợp lệ | ❌ "userId không hợp lệ" | ✅ | ✅ | ✅ |
| **OP32** | Lý do vô hiệu hóa trống | ❌ "Lý do không được bỏ trống" | ✅ | ✅ | ✅ |

---

## ✅ 14. Approve Tour Guide Registration

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OP33** | Duyệt đăng ký Tour Guide | ✅ User được cấp role TOUR_GUIDE, thông báo email | ✅ | ✅ | ✅ |
| **OP34** | Trạng thái đăng ký không hợp lệ | ❌ "Trạng thái không hợp lệ" | ✅ | ✅ | ✅ |
| **OP35** | Duyệt guide đã active | ❌ "Guide đã được kích hoạt" | ✅ | ✅ | ✅ |
| **OP36** | userId không hợp lệ | ❌ "userId không hợp lệ" | ✅ | ✅ | ✅ |

---

## ❌ 15. Reject Tour Guide Registration

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OP37** | Từ chối đăng ký Tour Guide | ✅ Đơn bị từ chối, user nhận email với lý do | ✅ | ✅ | ✅ |
| **OP38** | Trạng thái không hợp lệ | ❌ | ✅ | ✅ | ✅ |
| **OP39** | userId không hợp lệ | ❌ | ✅ | ✅ | ✅ |
| **OP40** | Lý do từ chối trống | ❌ "Lý do không được bỏ trống" | ✅ | ✅ | ✅ |

---

## 🏫 16-17. Approve/Reject School Registration

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OP41** | Duyệt đăng ký trường | ✅ School được ACTIVE, đại diện nhận email xác nhận | ✅ | ✅ | ✅ |
| **OP42** | Trạng thái không hợp lệ | ❌ | ✅ | ✅ | ✅ |
| **OP43** | userId không hợp lệ | ❌ | ✅ | ✅ | ✅ |
| **OP44** | Từ chối đăng ký trường | ✅ Đơn bị từ chối với lý do | ✅ | ✅ | ✅ |
| **OP45** | Trạng thái không hợp lệ | ❌ | ✅ | ✅ | ✅ |
| **OP46** | userId không hợp lệ | ❌ | ✅ | ✅ | ✅ |
| **OP47** | Lý do từ chối trống | ❌ | ✅ | ✅ | ✅ |

---

## 📂 18-20. Category Management (Quản lý Danh mục Tour)

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OP48** | Xem danh sách danh mục | ✅ Danh sách với tên, ảnh, số tour | ✅ | ✅ | ✅ |
| **OP49** | Tìm kiếm danh mục | ✅ Lọc theo từ khóa | ✅ | ✅ | ✅ |
| **OP50** | Phân trang danh mục | ✅ Phân trang hoạt động | ✅ | ✅ | ✅ |
| **OP51** | Thêm danh mục thành công | ✅ Danh mục được tạo | ✅ | ✅ | ✅ |
| **OP52** | Tên danh mục trống | ❌ "Tên danh mục không được bỏ trống" | ✅ | ✅ | ✅ |
| **OP53** | Tên danh mục không hợp lệ | ❌ "Tên danh mục chứa ký tự không hợp lệ" | ✅ | ✅ | ✅ |
| **OP54** | Ảnh danh mục trống | ❌ "Ảnh không được bỏ trống" | ✅ | ✅ | ✅ |
| **OP55** | Mô tả danh mục trống | ❌ "Mô tả không được bỏ trống" | ✅ | ✅ | ✅ |
| **OP56** | Tên danh mục bị trùng | ❌ "Tên danh mục đã tồn tại" | ✅ | ✅ | ✅ |
| **OP57** | Cập nhật danh mục thành công | ✅ | ✅ | ✅ | ✅ |
| **OP58-62** | Validation cập nhật | Tương tự tạo mới | ✅ | ✅ | ✅ |
| **OP63** | Xóa danh mục thành công | ✅ Danh mục bị xóa (soft delete) | ✅ | ✅ | ✅ |

---

## 🖼️ 21-23. Banner Management (Quản lý Banner App)

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OP64** | Xem danh sách banner | ✅ Danh sách banner với ảnh, link, trạng thái | ✅ | ✅ | ✅ |
| **OP65** | Tìm kiếm banner | ✅ | ✅ | ✅ | ✅ |
| **OP66** | Phân trang banner | ✅ | ✅ | ✅ | ✅ |
| **OP67** | Cập nhật trạng thái banner | ✅ Banner ACTIVE/INACTIVE | ✅ | ✅ | ✅ |
| **OP68** | Xóa banner | ✅ Banner bị xóa | ✅ | ✅ | ✅ |

---

## 💳 24-26. Payment Method Management

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OP69** | Xem danh sách phương thức thanh toán | ✅ | ✅ | ✅ | ✅ |
| **OP70** | Phân trang | ✅ | ✅ | ✅ | ✅ |
| **OP71** | Thêm phương thức thanh toán | ✅ VietQR, MoMo, ZaloPay... | ✅ | ✅ | ✅ |
| **OP72** | Tên trống | ❌ | ✅ | ✅ | ✅ |
| **OP73** | Tên trùng | ❌ | ✅ | ✅ | ✅ |
| **OP74** | Mô tả trống | ❌ | ✅ | ✅ | ✅ |
| **OP75** | Cập nhật phương thức | ✅ | ✅ | ✅ | ✅ |
| **OP76-78** | Validation cập nhật | ❌ Tương tự | ✅ | ✅ | ✅ |
| **OP79** | Xóa phương thức | ✅ | ✅ | ✅ | ✅ |

---

## 🚌 27-29. Transport Method Management (Phương tiện vận chuyển)

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OP80** | Xem danh sách phương tiện | ✅ Xe bus, xe khách, tàu... | ✅ | ✅ | ✅ |
| **OP81** | Phân trang | ✅ | ✅ | ✅ | ✅ |
| **OP82** | Thêm phương tiện | ✅ | ✅ | ✅ | ✅ |
| **OP83** | Tên phương tiện trống | ❌ | ✅ | ✅ | ✅ |
| **OP84** | Tên trùng | ❌ | ✅ | ✅ | ✅ |
| **OP85** | Mô tả trống | ❌ | ✅ | ✅ | ✅ |
| **OP86** | Phí không hợp lệ | ❌ | ✅ | ✅ | ✅ |
| **OP87** | Phí trống | ❌ | ✅ | ✅ | ✅ |
| **OP88-93** | Cập nhật phương tiện + Validation | ✅/❌ | ✅ | ✅ | ✅ |
| **OP94** | Xóa phương tiện | ✅ | ✅ | ✅ | ✅ |

---

## 📊 30-38. Dashboard Analytics (Thống kê)

```http
GET {{BASE_URL}}/api/v1/admin/analytics/summary
Authorization: Bearer {{ADMIN_TOKEN}}
```

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **OP95** | Tổng số user | ✅ Con số đúng với DB | ✅ | ✅ | ✅ |
| **OP96** | Tổng số trường (school) | ✅ | ✅ | ✅ | ✅ |
| **OP97** | Tổng số Tour Guide | ✅ | ✅ | ✅ | ✅ |
| **OP98** | Tổng số booking | ✅ | ✅ | ✅ | ✅ |
| **OP99** | Tổng báo cáo chờ xử lý | ✅ | ✅ | ✅ | ✅ |
| **OP100** | Thống kê user theo trạng thái | ✅ ACTIVE/INACTIVE/PENDING | ✅ | ✅ | ✅ |
| **OP101** | Thống kê user theo thời gian | ✅ Biểu đồ tăng trưởng user | ✅ | ✅ | ✅ |
| **OP102** | Thống kê booking theo trạng thái | ✅ | ✅ | ✅ | ✅ |
| **OP103** | Thống kê booking theo thời gian | ✅ | ✅ | ✅ | ✅ |
| **OP104** | Thống kê trường theo trạng thái | ✅ | ✅ | ✅ | ✅ |
| **OP105** | Thống kê trường theo thời gian | ✅ | ✅ | ✅ | ✅ |
| **OP106** | Top tour được đặt nhiều nhất | ✅ Top 10 tour | ✅ | ✅ | ✅ |
| **OP107** | Thống kê blog theo trạng thái | ✅ | ✅ | ✅ | ✅ |
| **OP108** | Thống kê blog theo thời gian | ✅ | ✅ | ✅ | ✅ |
| **OP109** | Thống kê tour theo trạng thái | ✅ | ✅ | ✅ | ✅ |
| **OP110** | Thống kê tour theo thời gian | ✅ | ✅ | ✅ | ✅ |
| **OP111** | Thống kê theo trạng thái (repeat) | ✅ | ✅ | ✅ | ✅ |
| **OP112** | Thống kê theo thời gian (repeat) | ✅ | ✅ | ✅ | ✅ |

---

## 📱 UI Test - Operator Web Admin

### Dashboard

```
Test UI-OP-001: Trang chủ Admin
✅ KPI cards: Tổng User, Trường, Tour Guide, Booking
✅ Line chart: Tăng trưởng user trong 30 ngày
✅ Bar chart: Booking theo trạng thái
✅ Pie chart: Phân bố role
✅ Table: Báo cáo vi phạm cần xử lý (Top 5)
✅ Table: Đăng ký chờ duyệt (Top 5)
```

### Quản lý Duyệt đăng ký

```
Test UI-OP-002: Duyệt Tour Guide
✅ Xem PDF/ảnh tài liệu trong modal
✅ Zoom ảnh CMND, bằng lái
✅ Nút Chấp nhận / Từ chối hiển thị rõ
✅ Form nhập lý do từ chối
✅ Email preview trước khi gửi
✅ Bulk action: Duyệt nhiều đơn cùng lúc
```

### Analytics

```
Test UI-OP-003: Báo cáo thống kê
✅ Date range picker cho tất cả biểu đồ
✅ Charts responsive và đẹp
✅ Export báo cáo dạng PDF/Excel
✅ Compare mode: So sánh 2 kỳ
✅ Drill-down: Click vào điểm trên chart để xem chi tiết
```
