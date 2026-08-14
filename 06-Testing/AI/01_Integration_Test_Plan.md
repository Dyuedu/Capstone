# 01 – Kế hoạch Integration Test

> **Dự án:** VentourKid (SEP490 – G70)  
> **Tài liệu:** Kế hoạch Integration Test v1.2  
> **Ngày:** 2026-08-06

---

## 1. Mục tiêu

Integration Test nhằm xác minh rằng các thành phần phần mềm hoạt động đúng khi kết hợp với nhau, bao gồm:

- Các API endpoint hoạt động đúng theo đặc tả
- Luồng dữ liệu giữa frontend (Mobile/Web) và backend (Spring Boot API) chính xác
- Tích hợp với các dịch vụ bên thứ ba (Google Maps, Supabase, AWS S3, LiveKit) hoạt động bình thường
- Phân quyền (Authorization) đúng theo role

---

## 2. Phạm vi kiểm thử

### 2.1 Trong phạm vi (In Scope)

| STT | Module | Mô tả |
|-----|--------|-------|
| 1 | **Account Management** | Đăng ký, đăng nhập, OTP, quản lý hồ sơ |
| 2 | **Blog Management** | CRUD blog, bình luận, phản hồi |
| 3 | **Product Management** | Quản lý sản phẩm cửa hàng |
| 4 | **Common Feature** | Banner, danh mục, tìm kiếm, bản đồ |
| 5 | **Feedback Management** | Báo cáo, phản hồi đánh giá |
| 6 | **Order Management** | Đặt hàng, thanh toán, giao hàng |
| 7 | **Discount Management** | Quản lý giảm giá |
| 8 | **Voucher Management** | Quản lý voucher |
| 9 | **Shop Management** | Quản lý cửa hàng, doanh thu |
| 10 | **Cart Management** | Giỏ hàng, tùy chọn sản phẩm |
| 11 | **Operator Feature** | Tính năng quản trị viên |

### 2.2 Ngoài phạm vi (Out of Scope)

- Unit Test từng class/method (đã thực hiện riêng)
- Performance/Load Testing
- Security Penetration Testing
- UAT (User Acceptance Testing)

---

## 3. Chiến lược kiểm thử

### 3.1 Phương pháp

**Bottom-Up Integration Testing** – Kiểm tra từ các module cơ bản trước, sau đó kết hợp lên:

```
Cấp 1: Authentication (Account Management)
    ↓
Cấp 2: Profile, OTP, Password
    ↓  
Cấp 3: Product, Blog, Shop
    ↓
Cấp 4: Cart, Discount, Voucher
    ↓
Cấp 5: Order, Payment, Feedback
    ↓
Cấp 6: Operator Dashboard, Analytics
```

### 3.2 Loại test

| Loại | Công cụ | Mục đích |
|------|---------|----------|
| API Test | Postman, cURL | Kiểm tra endpoint trực tiếp |
| UI Test | Manual (Mobile App + Web) | Kiểm tra luồng người dùng |
| Integration Test | Postman Collection | Kiểm tra luồng end-to-end |
| Regression Test | Postman Runner | Đảm bảo không phá vỡ tính năng cũ |

---

## 4. Môi trường kiểm thử

### 4.1 Cấu hình môi trường

```yaml
# Môi trường Local Development
API_BASE_URL: http://localhost:8080
DATABASE: PostgreSQL (Supabase Local)
CACHE: Redis (Docker)
STORAGE: MinIO (thay thế S3)

# Môi trường Staging  
API_BASE_URL: https://api-staging.ventourkid.vn
DATABASE: PostgreSQL (Supabase Cloud)
STORAGE: AWS S3
```

### 4.2 Yêu cầu cài đặt

| Công cụ | Phiên bản | Link tải |
|---------|----------|---------|
| Postman | v10+ | https://postman.com |
| Docker Desktop | v4+ | https://docker.com |
| JDK | 17+ | https://adoptium.net |
| Node.js | 18+ | https://nodejs.org |
| Git | 2.40+ | https://git-scm.com |

### 4.3 Tài khoản test

| Role | Email/Phone | Mật khẩu |
|------|-------------|---------|
| Customer | `test.customer@ventourkid.vn` | `Test@123456` |
| Shop Owner | `test.shop@ventourkid.vn` | `Test@123456` |
| Shipper | `test.shipper@ventourkid.vn` | `Test@123456` |
| Operator | `admin@ventourkid.vn` | `Admin@123456` |

> ⚠️ **Lưu ý:** Chỉ sử dụng tài khoản test trên môi trường staging/local. Không sử dụng dữ liệu thật.

---

## 5. Quy trình kiểm thử

### 5.1 Chu trình test (Testing Round)

| Vòng | Thời gian | Mục tiêu | Tiêu chí Pass |
|------|-----------|----------|--------------|
| **Round 1** | Iteration 1 (Sprint 1-2) | Test lần đầu, phát hiện bug cơ bản | ≥ 70% Pass |
| **Round 2** | Iteration 2 (Sprint 3-4) | Retest bug từ Round 1 + test tính năng mới | ≥ 85% Pass |
| **Round 3** | Iteration 3 (Sprint 5-6) | Kiểm tra final, regression test | ≥ 95% Pass |

### 5.2 Quy trình xử lý bug

```
Phát hiện bug → Tạo issue trên GitLab → Developer fix → 
Tester retest → Verify fix → Close issue → Cập nhật test report
```

### 5.3 Định nghĩa trạng thái TC

| Trạng thái | Ký hiệu | Mô tả |
|-----------|---------|-------|
| **Passed** | ✅ | Test case đạt, hệ thống hoạt động đúng kỳ vọng |
| **Failed** | ❌ | Test case thất bại, hệ thống không hoạt động đúng |
| **Pending** | ⏳ | Chưa test (chưa đến lịch hoặc dependency chưa xong) |
| **N/A** | ➖ | Không áp dụng trong phiên bản này |

---

## 6. Tiêu chí chấp nhận (Entry/Exit Criteria)

### 6.1 Entry Criteria (Điều kiện bắt đầu test)

- [ ] Source code đã được build thành công
- [ ] Môi trường test đã được cấu hình
- [ ] Database đã được seed dữ liệu test
- [ ] API documentation đã được cập nhật
- [ ] Tài khoản test đã được tạo

### 6.2 Exit Criteria (Điều kiện kết thúc test)

- [ ] Tất cả test case đã được thực thi
- [ ] Tỷ lệ Pass ≥ 95%
- [ ] Không còn bug ở mức độ Critical/High chưa được fix
- [ ] Test report đã được hoàn thiện và phê duyệt

---

## 7. Lịch kiểm thử

| Iteration | Tính năng test | Thời gian | Người test |
|-----------|---------------|-----------|-----------|
| Iteration 1 | Account, Blog, Product cơ bản | 10/02 – 16/02/2025 | DangHH |
| Iteration 2 | Order, Cart, Feedback, Shop | 04/03 – 16/03/2025 | DangHH |
| Iteration 3 | Operator, Discount, Voucher, Full regression | 20/03 – 12/04/2025 | DangHH |

---

## 8. Rủi ro và biện pháp

| Rủi ro | Mức độ | Biện pháp |
|--------|--------|----------|
| API thay đổi giao diện đột ngột | Cao | Theo dõi changelog, cập nhật test case kịp thời |
| Môi trường test không ổn định | Trung bình | Sử dụng mock server khi cần |
| Thiếu dữ liệu test | Trung bình | Chuẩn bị script seed data trước |
| Bug phát hiện trễ | Cao | Tăng tần suất test, thực hiện CI/CD |

---

## 9. Tài liệu tham chiếu

- API Swagger Documentation: `http://localhost:8080/swagger-ui.html`
- Requirement Specification: `02-Requirement/`
- Design Document: `DESIGN.md`
- Database Schema: `05-Development/ventourkid-api/database/`
