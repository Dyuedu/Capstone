# 04 – Test Cases: Account Management

> **Module:** Account Management  
> **Prefix:** AM  
> **Tổng Test Cases:** 69  
> **Vòng test:** 3 rounds  

---

## 📊 Thống kê module

| Vòng | Passed | Failed | Pending | N/A |
|------|--------|--------|---------|-----|
| Round 1 | 51 | 18 | 0 | 0 |
| Round 2 | 60 | 9 | 0 | 0 |
| Round 3 | 69 | 0 | 0 | 0 |

---

## 🔐 1. Login

**API:** `POST /api/v1/auth/login`  
**Pre-condition:** Truy cập ứng dụng VentourKid

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **AM01** | Đăng nhập với thông tin hợp lệ | phone: `0901000101`, pass: `Nhatcurry22@` | ✅ JWT token trả về, chuyển đến trang chủ | ✅ | ✅ | ✅ |
| **AM02** | Đăng nhập với trường trống | phone: `""`, pass: `""` | ❌ Hiển thị lỗi "Bad credentials" | ✅ | ✅ | ✅ |
| **AM03** | Số điện thoại < 10 số | phone: `090100010` (9 số) | ❌ Hiển thị lỗi "Bad credentials" | ✅ | ✅ | ✅ |
| **AM04** | Số điện thoại > 10 số | phone: `09010001011` (11 số) | ❌ Hiển thị lỗi "Bad credentials" | ✅ | ✅ | ✅ |
| **AM05** | Số điện thoại là chữ cái | phone: `aaaaa` | ❌ Hiển thị lỗi "Bad credentials" | ✅ | ✅ | ✅ |
| **AM06** | Số điện thoại không tồn tại | phone: `0964937644` | ❌ Hiển thị lỗi "Bad credentials" | ✅ | ✅ | ✅ |
| **AM07** | Mật khẩu sai | phone: `0901000101`, pass: `1` | ❌ Hiển thị lỗi "Bad credentials" | ✅ | ✅ | ✅ |
| **AM08** | Sai format SĐT (prefix +84) | phone: `1901000101` | ❌ Hiển thị lỗi "Bad credentials" | ✅ | ✅ | ✅ |

**Postman API Test:**
```http
POST {{BASE_URL}}/api/v1/auth/login
Content-Type: application/json

{
  "identifier": "0901000101",
  "password": "Nhatcurry22@",
  "deviceId": "postman-test-001"
}
```

---

## 🚪 2. Logout

**API:** `POST /api/v1/auth/logout`  
**Pre-condition:** Người dùng đã đăng nhập

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **AM09** | Đăng xuất thành công | Người dùng đang đăng nhập | ✅ Đăng xuất, xóa token, về màn hình login | ✅ | ✅ | ✅ |

**Postman API Test:**
```http
POST {{BASE_URL}}/api/v1/auth/logout
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "refreshToken": "{{REFRESH_TOKEN}}"
}
```

---

## 👤 3. Create User (Đăng ký)

**API:** `POST /api/v1/auth/register`  
**Pre-condition:** Đã gửi và xác minh OTP thành công

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **AM10** | Đăng ký với thông tin hợp lệ | email hợp lệ, OTP đúng, pass đúng format | ✅ Tài khoản tạo thành công, nhận JWT | ✅ | ✅ | ✅ |
| **AM11** | Email đã tồn tại | email: `existing@test.com` | ❌ Lỗi "Email đã được sử dụng" | ✅ | ✅ | ✅ |
| **AM12** | Email trống | email: `""` | ❌ Lỗi "Email không được bỏ trống" | ✅ | ✅ | ✅ |
| **AM13** | Email sai định dạng | email: `notanemail` | ❌ Lỗi "Email không hợp lệ" | ✅ | ✅ | ✅ |
| **AM14** | Mật khẩu mới trống | password: `""` | ❌ Lỗi "Mật khẩu không được bỏ trống" | ✅ | ✅ | ✅ |
| **AM15** | Xác nhận mật khẩu trống | confirmPassword: `""` | ❌ Lỗi "Xác nhận mật khẩu không được bỏ trống" | ✅ | ✅ | ✅ |
| **AM16** | Mật khẩu sai định dạng | password: `abc` (không có số/ký tự đặc biệt) | ❌ Lỗi "Mật khẩu không đúng định dạng" | ✅ | ✅ | ✅ |
| **AM17** | Mật khẩu không khớp | pass: `Pass@123`, confirm: `Pass@456` | ❌ Lỗi "Mật khẩu xác nhận không khớp" | ✅ | ✅ | ✅ |

---

## 📱 4. Send OTP

**API:** `POST /api/v1/auth/register/otp/send`  
**Pre-condition:** Truy cập ứng dụng

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **AM18** | Gửi OTP với SĐT hợp lệ | phone: `0901000101` | ✅ OTP được gửi đến SĐT, thông báo thành công | ✅ | ✅ | ✅ |
| **AM19** | SĐT sai định dạng | phone: `abc123` | ❌ Lỗi "Số điện thoại không hợp lệ" | ✅ | ✅ | ✅ |

```http
POST {{BASE_URL}}/api/v1/auth/register/otp/send
Content-Type: application/json

{
  "identifier": "0901000101"
}
```

---

## ✅ 5. Verify OTP

**API:** `POST /api/v1/auth/register` (OTP được verify trong quá trình đăng ký)  
**Pre-condition:** OTP đã được gửi

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **AM20** | OTP hợp lệ | OTP đúng và còn hạn | ✅ Xác thực thành công, tiếp tục đăng ký | ✅ | ✅ | ✅ |
| **AM21** | OTP sai hoặc hết hạn | OTP: `000000` (sai) | ❌ Lỗi "OTP không hợp lệ hoặc đã hết hạn" | ✅ | ✅ | ✅ |

---

## 👁️ 6. View Profile

**API:** `GET /api/v1/me/profile`  
**Pre-condition:** Đã đăng nhập

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **AM22** | Xem thông tin hồ sơ cá nhân | ✅ Hiển thị đầy đủ thông tin: tên, email, SĐT, ngày sinh, địa chỉ | ✅ | ✅ | ✅ |

```http
GET {{BASE_URL}}/api/v1/me/profile
Authorization: Bearer {{ACCESS_TOKEN}}
```

---

## ✏️ 7. Edit Profile

**API:** `PATCH /api/v1/me/profile`  
**Pre-condition:** Đã đăng nhập

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **AM23** | Cập nhật thông tin hợp lệ | fullName, phone, dob, gender hợp lệ | ✅ Thông tin được cập nhật thành công | ✅ | ✅ | ✅ |
| **AM24** | Ngày sinh không hợp lệ | dob: `32/13/2000` | ❌ Lỗi "Ngày sinh không hợp lệ" | ❌ | ❌ | ✅ |
| **AM25** | Ngày sinh lớn hơn hôm nay | dob: `2030-01-01` | ❌ Lỗi "Ngày sinh phải nhỏ hơn ngày hiện tại" | ❌ | ❌ | ✅ |
| **AM26** | SĐT bị trùng | phone: SĐT của user khác | ❌ Lỗi "Số điện thoại đã được sử dụng" | ❌ | ❌ | ✅ |
| **AM27** | SĐT sai định dạng | phone: `abc` | ❌ Lỗi "Số điện thoại không hợp lệ" | ❌ | ❌ | ✅ |
| **AM28** | SĐT trống | phone: `""` | ❌ Lỗi "Số điện thoại không được bỏ trống" | ❌ | ❌ | ✅ |
| **AM29** | Họ tên trống | fullName: `""` | ❌ Lỗi "Họ tên không được bỏ trống" | ✅ | ✅ | ✅ |
| **AM30** | Địa chỉ trống | address: `""` | ❌ Lỗi "Địa chỉ không được bỏ trống" | ✅ | ✅ | ✅ |
| **AM31** | Email trống | email: `""` | ❌ Lỗi "Email không được bỏ trống" | ✅ | ✅ | ✅ |
| **AM32** | Email sai định dạng | email: `notvalid` | ❌ Lỗi "Email không hợp lệ" | ✅ | ✅ | ✅ |
| **AM33** | Email trùng lặp | email: email của user khác | ❌ Lỗi "Email đã được sử dụng" | ❌ | ❌ | ✅ |

> **Lưu ý:** AM24-AM28, AM33: Bug phát hiện ở Round 1 và Round 2, được fix trước Round 3.

---

## 🔑 8. Change Password

**API:** `POST /api/v1/me/change-password` (hoặc endpoint tương đương)  
**Pre-condition:** Đã đăng nhập

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **AM34** | Đổi mật khẩu thành công | old: đúng, new: đúng format, confirm: khớp | ✅ Mật khẩu được cập nhật | ✅ | ✅ | ✅ |
| **AM35** | Mật khẩu cũ trống | oldPassword: `""` | ❌ "Mật khẩu cũ không được bỏ trống" | ❌ | ✅ | ✅ |
| **AM36** | Mật khẩu cũ sai | oldPassword: `WrongPass@1` | ❌ "Mật khẩu cũ không đúng" | ❌ | ✅ | ✅ |
| **AM37** | Mật khẩu mới trống | newPassword: `""` | ❌ "Mật khẩu mới không được bỏ trống" | ❌ | ✅ | ✅ |
| **AM38** | Mật khẩu mới sai định dạng | newPassword: `abc` | ❌ "Mật khẩu không đúng định dạng" | ❌ | ✅ | ✅ |
| **AM39** | Xác nhận mật khẩu trống | confirmPassword: `""` | ❌ "Xác nhận mật khẩu không được bỏ trống" | ❌ | ✅ | ✅ |
| **AM40** | Mật khẩu mới = mật khẩu cũ | old = new | ❌ "Mật khẩu mới không được trùng mật khẩu cũ" | ❌ | ❌ | ✅ |
| **AM41** | Mật khẩu mới ≠ xác nhận | new ≠ confirm | ❌ "Mật khẩu xác nhận không khớp" | ✅ | ✅ | ✅ |

---

## 🔓 9. Forgot Password

**API:** `POST /api/v1/auth/password-reset/otp/send` + `POST /api/v1/auth/password-reset`  
**Pre-condition:** Có tài khoản hợp lệ

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **AM42** | Đặt lại mật khẩu thành công | SĐT hợp lệ, OTP đúng, pass mới hợp lệ | ✅ Mật khẩu được đặt lại thành công | ✅ | ✅ | ✅ |
| **AM43** | SĐT chưa đăng ký | phone: `0999999999` | ❌ "Số điện thoại chưa được đăng ký" | ✅ | ✅ | ✅ |
| **AM44** | SĐT sai định dạng | phone: `abc` | ❌ "Số điện thoại không hợp lệ" | ✅ | ✅ | ✅ |
| **AM45** | Mật khẩu/xác nhận trống | pass: `""`, confirm: `""` | ❌ "Mật khẩu không được bỏ trống" | ❌ | ❌ | ✅ |
| **AM46** | Mật khẩu sai định dạng | pass: `abc` | ❌ "Mật khẩu không đúng định dạng" | ❌ | ❌ | ✅ |
| **AM47** | Mật khẩu không khớp xác nhận | pass ≠ confirm | ❌ "Mật khẩu xác nhận không khớp" | ✅ | ✅ | ✅ |

---

## 🚚 10. Shipper Register (Đăng ký làm Shipper)

> **Lưu ý:** Module này được điều chỉnh cho dự án VentourKid thành **Tour Guide Registration** (đăng ký làm hướng dẫn viên), với các trường CMND và Bằng lái xe tương ứng.

**API:** `POST /api/v1/me/tour-guide-registration`  
**Pre-condition:** Đã đăng nhập với tài khoản User

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **AM48** | Đăng ký Tour Guide thành công | ✅ Đơn đăng ký được gửi, chờ Operator duyệt | ✅ | ✅ | ✅ |
| **AM49** | Họ tên trống | ❌ "Họ tên không được bỏ trống" | ✅ | ✅ | ✅ |
| **AM50** | Giới tính không chọn | ❌ "Giới tính không được bỏ trống" | ✅ | ✅ | ✅ |
| **AM51** | Ngày sinh trống | ❌ "Ngày sinh không được bỏ trống" | ✅ | ✅ | ✅ |
| **AM52** | Ngày sinh không hợp lệ | ❌ "Ngày sinh không hợp lệ" | ✅ | ✅ | ✅ |
| **AM53** | Số CMND trống | ❌ "Số CMND không được bỏ trống" | ✅ | ✅ | ✅ |
| **AM54** | Số CMND sai định dạng | ❌ "Số CMND không đúng định dạng" | ✅ | ✅ | ✅ |
| **AM55** | Ngày hết hạn CMND trống | ❌ "Ngày hết hạn CMND không được bỏ trống" | ✅ | ✅ | ✅ |
| **AM56** | Ngày hết hạn CMND không hợp lệ | ❌ "Ngày hết hạn không hợp lệ" | ✅ | ✅ | ✅ |
| **AM57** | Ảnh mặt trước CMND trống | ❌ "Ảnh mặt trước CMND không được bỏ trống" | ✅ | ✅ | ✅ |
| **AM58** | Ảnh mặt sau CMND trống | ❌ "Ảnh mặt sau CMND không được bỏ trống" | ✅ | ✅ | ✅ |
| **AM59** | Ảnh mặt trước Bằng lái trống | ❌ "Ảnh mặt trước bằng lái không được bỏ trống" | ✅ | ✅ | ✅ |
| **AM60** | Ảnh mặt sau Bằng lái sai định dạng | ❌ "Định dạng ảnh không hợp lệ" | ✅ | ✅ | ✅ |
| **AM61** | Ngày hết hạn bằng lái trống | ❌ "Ngày hết hạn bằng lái không được bỏ trống" | ✅ | ✅ | ✅ |
| **AM62** | Ngày hết hạn bằng lái không hợp lệ | ❌ "Ngày hết hạn không hợp lệ" | ✅ | ✅ | ✅ |
| **AM63** | Ảnh mặt trước bằng lái trống | ❌ "Ảnh không được bỏ trống" | ✅ | ✅ | ✅ |
| **AM64** | Ảnh mặt sau bằng lái trống | ❌ "Ảnh không được bỏ trống" | ✅ | ✅ | ✅ |
| **AM65** | Hồ sơ lý lịch tư pháp trống | ❌ "Hồ sơ lý lịch tư pháp không được bỏ trống" | ✅ | ✅ | ✅ |
| **AM66** | userId không hợp lệ | ❌ "userId không hợp lệ" | ✅ | ✅ | ✅ |
| **AM67** | User đã là Tour Guide | ❌ "Người dùng đã là hướng dẫn viên" | ✅ | ✅ | ✅ |
| **AM68** | User đã có đơn đăng ký chờ duyệt | ❌ "Đơn đăng ký đang được xem xét" | ✅ | ✅ | ✅ |
| **AM69** | User đã là Shopkeeper | ❌ "Người dùng đã có vai trò khác" | ✅ | ✅ | ✅ |

---

## 🔗 Luồng tích hợp End-to-End: Account Management

```mermaid
sequenceDiagram
    participant User
    participant App
    participant API
    participant DB
    participant SMS

    User->>App: Mở màn hình đăng ký
    App->>API: POST /auth/register/otp/send {phone}
    API->>SMS: Gửi OTP đến SĐT
    SMS-->>User: Nhận OTP
    User->>App: Nhập OTP + thông tin đăng ký
    App->>API: POST /auth/register {otp, password, ...}
    API->>DB: Tạo tài khoản mới
    DB-->>API: Tài khoản đã tạo
    API-->>App: 201 Created + JWT token
    App-->>User: Đăng ký thành công
    
    User->>App: Đăng nhập
    App->>API: POST /auth/login {phone, password}
    API->>DB: Xác thực thông tin
    DB-->>API: Thông tin hợp lệ
    API-->>App: 200 OK + {accessToken, refreshToken}
    App-->>User: Đăng nhập thành công
```
