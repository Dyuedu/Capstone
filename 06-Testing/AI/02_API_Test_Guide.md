# 02 – Hướng dẫn Test API (API Test Guide)

> **Công cụ:** Postman v10+ / cURL  
> **Base URL:** `http://localhost:8080` (Local) hoặc `https://api-staging.ventourkid.vn` (Staging)

---

## 📌 Cài đặt môi trường Postman

### Bước 1: Tạo Environment trong Postman

```json
{
  "environment": "VentourKid - Local",
  "variables": [
    { "key": "BASE_URL", "value": "http://localhost:8080" },
    { "key": "ACCESS_TOKEN", "value": "" },
    { "key": "REFRESH_TOKEN", "value": "" },
    { "key": "ACCOUNT_ID", "value": "" },
    { "key": "TEST_EMAIL", "value": "test.customer@ventourkid.vn" },
    { "key": "TEST_PHONE", "value": "0901000101" },
    { "key": "TEST_PASSWORD", "value": "Test@123456" }
  ]
}
```

### Bước 2: Pre-request Script (tự động lấy token)

```javascript
// Đặt trong Pre-request Script của Collection
if (!pm.environment.get('ACCESS_TOKEN')) {
    pm.sendRequest({
        url: pm.environment.get('BASE_URL') + '/api/v1/auth/login',
        method: 'POST',
        header: { 'Content-Type': 'application/json' },
        body: {
            mode: 'raw',
            raw: JSON.stringify({
                identifier: pm.environment.get('TEST_PHONE'),
                password: pm.environment.get('TEST_PASSWORD'),
                deviceId: 'postman-test-device'
            })
        }
    }, function(err, res) {
        const token = res.json().data.accessToken;
        pm.environment.set('ACCESS_TOKEN', token);
    });
}
```

---

## 🔐 Module 1: Authentication API

### 1.1 Gửi OTP Đăng ký

```http
POST {{BASE_URL}}/api/v1/auth/register/otp/send
Content-Type: application/json

{
  "identifier": "newuser@ventourkid.vn"
}
```

**Expected Response (200 OK):**
```json
{
  "status": 200,
  "message": "OTP sent successfully",
  "data": null
}
```

**Test Script:**
```javascript
pm.test("Status code is 200", () => pm.response.to.have.status(200));
pm.test("OTP sent message", () => {
    const body = pm.response.json();
    pm.expect(body.message).to.equal("OTP sent successfully");
});
```

---

### 1.2 Đăng ký tài khoản

```http
POST {{BASE_URL}}/api/v1/auth/register
Content-Type: application/json

{
  "identifier": "newuser@ventourkid.vn",
  "otp": "123456",
  "password": "NewPass@123",
  "fullName": "Nguyễn Văn Test",
  "deviceId": "device-test-001"
}
```

**Expected Response (201 Created):**
```json
{
  "status": 201,
  "message": "Account registered successfully",
  "data": {
    "id": "uuid-string",
    "email": "newuser@ventourkid.vn",
    "fullName": "Nguyễn Văn Test",
    "roles": ["PARENT"]
  }
}
```

---

### 1.3 Đăng nhập

```http
POST {{BASE_URL}}/api/v1/auth/login
Content-Type: application/json

{
  "identifier": "0901000101",
  "password": "Test@123456",
  "deviceId": "postman-test-001"
}
```

**Expected Response (200 OK):**
```json
{
  "status": 200,
  "message": "Login successfully",
  "data": {
    "accessToken": "eyJhbGci...",
    "refreshToken": "eyJhbGci...",
    "expiresIn": 3600,
    "tokenType": "Bearer"
  }
}
```

**Test Script:**
```javascript
pm.test("Login successful", () => pm.response.to.have.status(200));
pm.test("Access token received", () => {
    const body = pm.response.json();
    pm.expect(body.data.accessToken).to.be.a('string');
    // Lưu token vào environment
    pm.environment.set('ACCESS_TOKEN', body.data.accessToken);
    pm.environment.set('REFRESH_TOKEN', body.data.refreshToken);
});
```

**Test Cases đăng nhập thất bại:**

| Test Case | Input | Expected |
|-----------|-------|----------|
| AM02 | phone: `""`, pass: `""` | 400/401 – "Bad credentials" |
| AM03 | phone: `"090100010"` (9 số) | 400/401 – "Bad credentials" |
| AM05 | phone: `"aaaaa"` | 400/401 – "Bad credentials" |
| AM07 | phone: valid, pass: `"1"` | 400/401 – "Bad credentials" |

---

### 1.4 Lấy Session hiện tại

```http
GET {{BASE_URL}}/api/v1/auth/session
Authorization: Bearer {{ACCESS_TOKEN}}
```

**Expected Response (200 OK):**
```json
{
  "status": 200,
  "message": "Session retrieved successfully",
  "data": {
    "accountId": "uuid",
    "email": "user@ventourkid.vn",
    "roles": ["PARENT"],
    "permissions": ["BOOKING_VIEW", "TOUR_REQUEST_CREATE"]
  }
}
```

---

### 1.5 Refresh Token

```http
POST {{BASE_URL}}/api/v1/auth/refresh
Content-Type: application/json

{
  "refreshToken": "{{REFRESH_TOKEN}}"
}
```

---

### 1.6 Đăng xuất

```http
POST {{BASE_URL}}/api/v1/auth/logout
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "refreshToken": "{{REFRESH_TOKEN}}"
}
```

**Expected Response (200 OK):**
```json
{
  "status": 200,
  "message": "Logged out successfully",
  "data": null
}
```

---

## 👤 Module 2: Profile API

### 2.1 Xem thông tin cá nhân

```http
GET {{BASE_URL}}/api/v1/me/profile
Authorization: Bearer {{ACCESS_TOKEN}}
```

**Expected Response (200 OK):**
```json
{
  "status": 200,
  "message": "Profile loaded successfully",
  "data": {
    "id": "uuid",
    "fullName": "Nguyễn Văn A",
    "email": "user@ventourkid.vn",
    "phoneNumber": "0901000101",
    "dateOfBirth": "1990-01-01",
    "gender": "MALE"
  }
}
```

### 2.2 Cập nhật thông tin cá nhân

```http
PATCH {{BASE_URL}}/api/v1/me/profile
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "fullName": "Nguyễn Văn B",
  "phoneNumber": "0901000102",
  "dateOfBirth": "1990-06-15",
  "gender": "MALE",
  "address": "123 Đường ABC, TP.HCM"
}
```

---

## 🎒 Module 3: Booking API

### 3.1 Tạo Booking (Tour Request)

```http
POST {{BASE_URL}}/api/v1/bookings
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "tourPackageId": "{{TOUR_PACKAGE_ID}}",
  "studentIds": ["{{STUDENT_ID_1}}", "{{STUDENT_ID_2}}"],
  "note": "Ghi chú đặt tour"
}
```

**Expected Response (201 Created):**
```json
{
  "status": 201,
  "message": "Booking created successfully",
  "data": {
    "id": "uuid",
    "status": "PENDING",
    "tourPackage": { "id": "...", "name": "Tour Đà Lạt 2 ngày" },
    "students": [...],
    "createdAt": "2025-03-15T10:00:00Z"
  }
}
```

### 3.2 Xem danh sách Booking

```http
GET {{BASE_URL}}/api/v1/bookings
Authorization: Bearer {{ACCESS_TOKEN}}
```

### 3.3 Xem chi tiết Booking

```http
GET {{BASE_URL}}/api/v1/bookings/{{BOOKING_ID}}
Authorization: Bearer {{ACCESS_TOKEN}}
```

### 3.4 Hủy Booking

```http
PATCH {{BASE_URL}}/api/v1/bookings/{{BOOKING_ID}}/cancel
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "reason": "Thay đổi kế hoạch gia đình"
}
```

### 3.5 Xem lịch sử trạng thái Booking

```http
GET {{BASE_URL}}/api/v1/bookings/{{BOOKING_ID}}/history
Authorization: Bearer {{ACCESS_TOKEN}}
```

---

## 🗺️ Module 4: Tour Package API

### 4.1 Xem danh sách Tour (Public)

```http
GET {{BASE_URL}}/api/v1/public/tour-packages
```

**Query Parameters:**
| Parameter | Type | Mô tả |
|-----------|------|-------|
| `page` | int | Trang hiện tại (default: 0) |
| `size` | int | Số phần tử/trang (default: 10) |
| `keyword` | string | Từ khóa tìm kiếm |
| `destinationId` | UUID | Lọc theo điểm đến |
| `status` | string | ACTIVE / DRAFT / CLOSED |

**Example:**
```http
GET {{BASE_URL}}/api/v1/public/tour-packages?page=0&size=10&keyword=Đà Lạt
```

### 4.2 Xem chi tiết Tour (Public)

```http
GET {{BASE_URL}}/api/v1/public/tour-packages/{{TOUR_PACKAGE_ID}}
```

### 4.3 Tạo Tour Package (School/Operator)

```http
POST {{BASE_URL}}/api/v1/tour-packages
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "name": "Tour Đà Lạt 2 ngày 1 đêm",
  "description": "Hành trình khám phá Đà Lạt",
  "destinationId": "{{DESTINATION_ID}}",
  "maxStudents": 50,
  "minStudents": 20,
  "durationDays": 2,
  "estimatedCost": 1500000,
  "status": "DRAFT"
}
```

---

## 📍 Module 5: Tracking API

### 5.1 Gửi vị trí GPS (Tour Guide)

```http
POST {{BASE_URL}}/api/v1/telemetry
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "operationId": "{{OPERATION_ID}}",
  "latitude": 11.9464,
  "longitude": 108.4419,
  "altitude": 1500.0,
  "speed": 45.0,
  "heading": 180.0,
  "accuracy": 5.0,
  "timestamp": "2025-03-15T10:00:00Z"
}
```

### 5.2 Xem vị trí thực time (Parent)

```http
GET {{BASE_URL}}/api/v1/tracking/operations/{{OPERATION_ID}}/realtime
Authorization: Bearer {{ACCESS_TOKEN}}
```

### 5.3 Xem lịch sử hành trình

```http
GET {{BASE_URL}}/api/v1/tracking/trails/{{OPERATION_ID}}
Authorization: Bearer {{ACCESS_TOKEN}}
```

---

## 📸 Module 6: Attendance API

### 6.1 Tạo phiên điểm danh

```http
POST {{BASE_URL}}/api/v1/attendance/sessions
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "operationId": "{{OPERATION_ID}}",
  "type": "DEPARTURE"
}
```

### 6.2 Điểm danh học sinh (Face Recognition)

```http
POST {{BASE_URL}}/api/v1/attendance/sessions/{{SESSION_ID}}/records
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: multipart/form-data

file: [ảnh học sinh]
studentId: {{STUDENT_ID}}
```

---

## 💬 Module 7: Blog API

### 7.1 Xem danh sách Blog

```http
GET {{BASE_URL}}/api/v1/public/blogs
```

**Query Parameters:**
| Parameter | Mô tả |
|-----------|-------|
| `page` | Trang |
| `size` | Số phần tử |
| `keyword` | Từ khóa |
| `status` | PUBLISHED / DRAFT |

### 7.2 Xem chi tiết Blog

```http
GET {{BASE_URL}}/api/v1/public/blogs/{{BLOG_ID}}
```

### 7.3 Tạo Blog Post

```http
POST {{BASE_URL}}/api/v1/blogs
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "title": "Kinh nghiệm tổ chức tour cho học sinh",
  "content": "Nội dung bài viết...",
  "summary": "Tóm tắt bài viết",
  "status": "PUBLISHED"
}
```

### 7.4 Bình luận Blog

```http
POST {{BASE_URL}}/api/v1/blogs/{{BLOG_ID}}/interactions
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "type": "COMMENT",
  "content": "Bài viết rất hữu ích!",
  "parentInteractionId": null
}
```

---

## 🔔 Module 8: Notification API

### 8.1 Xem danh sách thông báo

```http
GET {{BASE_URL}}/api/v1/notifications
Authorization: Bearer {{ACCESS_TOKEN}}
```

### 8.2 Đánh dấu đã đọc

```http
PATCH {{BASE_URL}}/api/v1/notifications/{{NOTIFICATION_ID}}/read
Authorization: Bearer {{ACCESS_TOKEN}}
```

---

## 🤖 Module 9: AI Chatbot API

### 9.1 Gửi câu hỏi tới AI

```http
POST {{BASE_URL}}/api/v1/ai/chat
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "conversationId": null,
  "message": "Tour Đà Lạt có những điểm tham quan nào?"
}
```

**Expected Response:**
```json
{
  "status": 200,
  "data": {
    "conversationId": "uuid",
    "response": "Tour Đà Lạt bao gồm các điểm tham quan...",
    "suggestions": ["Hồ Xuân Hương", "Thác Pongour", "Vườn hoa Đà Lạt"]
  }
}
```

---

## 📊 Mã lỗi API thường gặp

| HTTP Code | Error Code | Mô tả | Xử lý |
|-----------|-----------|-------|-------|
| 400 | VALIDATION_ERROR | Request body không hợp lệ | Kiểm tra lại format dữ liệu |
| 401 | AUTH_INVALID_TOKEN | Token không hợp lệ/hết hạn | Refresh token hoặc login lại |
| 403 | AUTH_FORBIDDEN | Không có quyền truy cập | Kiểm tra role của tài khoản |
| 404 | RESOURCE_NOT_FOUND | Không tìm thấy tài nguyên | Kiểm tra lại ID |
| 409 | CONFLICT | Dữ liệu bị trùng (email, phone) | Dùng dữ liệu khác |
| 422 | BUSINESS_ERROR | Lỗi nghiệp vụ | Xem message để biết chi tiết |
| 429 | RATE_LIMIT | Quá nhiều request | Chờ và thử lại |
| 500 | INTERNAL_ERROR | Lỗi server | Báo cho Backend team |

---

## 🔧 Postman Collection Runner

### Chạy toàn bộ test suite

1. Import file `VentourKid_Integration_Test.postman_collection.json`
2. Chọn Environment `VentourKid - Local`
3. Click **Run Collection**
4. Chọn **Save responses** để lưu kết quả

### Automation với Newman (CLI)

```bash
# Cài đặt Newman
npm install -g newman newman-reporter-htmlextra

# Chạy test và xuất báo cáo HTML
newman run VentourKid_Integration_Test.postman_collection.json \
  --environment VentourKid_Local.postman_environment.json \
  --reporters htmlextra \
  --reporter-htmlextra-export ./test-report.html

# Chạy test với retry
newman run VentourKid_Integration_Test.postman_collection.json \
  --environment VentourKid_Local.postman_environment.json \
  --iteration-count 3 \
  --delay-request 500
```

---

## 📝 Template Test Script Postman

```javascript
// ===== Tests Tab Template =====

// 1. Kiểm tra status code
pm.test("Status code is 200", function () {
    pm.response.to.have.status(200);
});

// 2. Kiểm tra response time
pm.test("Response time < 2000ms", function () {
    pm.expect(pm.response.responseTime).to.be.below(2000);
});

// 3. Kiểm tra structure
pm.test("Response has correct structure", function () {
    const body = pm.response.json();
    pm.expect(body).to.have.property('status');
    pm.expect(body).to.have.property('message');
    pm.expect(body).to.have.property('data');
});

// 4. Kiểm tra business data
pm.test("Data is valid", function () {
    const data = pm.response.json().data;
    pm.expect(data).to.not.be.null;
    pm.expect(data.id).to.be.a('string');
});

// 5. Lưu biến để dùng cho test tiếp theo
const responseData = pm.response.json().data;
if (responseData && responseData.id) {
    pm.environment.set('LAST_CREATED_ID', responseData.id);
}
```

---

## 🚀 Luồng Test End-to-End

### Luồng 1: Phụ huynh đặt tour

```
1. POST /auth/register/otp/send    → Gửi OTP đăng ký
2. POST /auth/register             → Đăng ký tài khoản phụ huynh
3. POST /auth/login                → Đăng nhập, lấy token
4. GET  /public/tour-packages      → Xem danh sách tour
5. GET  /public/tour-packages/{id} → Xem chi tiết tour
6. POST /bookings                  → Đặt tour cho con
7. GET  /bookings                  → Xem danh sách booking
8. GET  /bookings/{id}             → Xem chi tiết booking
9. GET  /tracking/operations/{id}/realtime  → Theo dõi con realtime
10. POST /auth/logout              → Đăng xuất
```

### Luồng 2: Tour Guide điểm danh

```
1. POST /auth/login                         → Đăng nhập (Tour Guide)
2. GET  /bookings                           → Xem danh sách booking được assign
3. POST /attendance/sessions                → Tạo phiên điểm danh
4. POST /attendance/sessions/{id}/records   → Điểm danh từng học sinh
5. GET  /attendance/sessions/{id}           → Xem kết quả điểm danh
6. POST /telemetry                          → Gửi vị trí GPS
7. POST /incidents                          → Báo cáo sự cố (nếu có)
```

### Luồng 3: Operator quản lý hệ thống

```
1. POST /auth/login                         → Đăng nhập (Operator)
2. GET  /admin/accounts                     → Xem danh sách tài khoản
3. PATCH /admin/accounts/{id}/activate      → Kích hoạt tài khoản
4. GET  /admin/bookings                     → Xem tất cả booking
5. GET  /analytics/dashboard                → Xem thống kê tổng quan
```
