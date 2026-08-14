# 03 – Hướng dẫn Test Màn hình (UI Test Guide)

> **Ứng dụng:** VentourKid Mobile App (React Native) + Web Admin (Next.js)  
> **Thiết bị test:** Android 10+, iOS 14+, Chrome/Firefox/Safari

---

## 📱 Cài đặt ứng dụng Mobile

### Cài đặt trên Android (APK)

```bash
# Bước 1: Kết nối thiết bị với USB Debugging
adb devices

# Bước 2: Cài đặt APK
adb install -r ventourkid-staging.apk

# Bước 3: Khởi động app
adb shell am start -n com.ventourkid/.MainActivity
```

### Cài đặt trên iOS (TestFlight)

1. Cài đặt **TestFlight** trên iPhone từ App Store
2. Nhận email mời từ team và click link
3. Cài đặt build staging mới nhất

### Chạy trên máy ảo (Emulator)

```bash
# Android Emulator
cd 05-Development/ventourkid-mobile
npx react-native run-android --variant=stagingDebug

# iOS Simulator
npx react-native run-ios --configuration Staging
```

---

## 🌐 Truy cập Web Admin

| Môi trường | URL |
|-----------|-----|
| Local | `http://localhost:3000` |
| Staging | `https://admin-staging.ventourkid.vn` |

---

## 🧭 Luồng UI Test theo Role

---

## ROLE: PARENT (Phụ huynh)

### 🔐 Luồng 1: Đăng ký & Đăng nhập

#### Màn hình: Chào mừng (Welcome Screen)
```
Kiểm tra:
✅ Logo VentourKid hiển thị đúng
✅ Nút "Đăng nhập" và "Đăng ký" hiển thị
✅ Ngôn ngữ hiển thị tiếng Việt/tiếng Anh
```

#### Màn hình: Đăng ký (Register Screen)

**Test Case UI-AM-001: Đăng ký thành công**
```
Bước thực hiện:
1. Mở app → Nhấn "Đăng ký"
2. Nhập email: newparent@test.com
3. Nhấn "Gửi OTP"
4. Nhập OTP nhận được
5. Nhập mật khẩu: NewPass@123
6. Nhập lại mật khẩu: NewPass@123
7. Nhập Họ tên: Nguyễn Văn Test
8. Nhấn "Hoàn tất"

Kết quả kỳ vọng:
✅ Form validation hiển thị real-time
✅ Nút "Gửi OTP" disable sau khi nhấn (đếm ngược 60s)
✅ OTP input tự focus khi nhập
✅ Mật khẩu có icon hiện/ẩn
✅ Chuyển đến màn hình đăng nhập thành công
```

**Test Case UI-AM-002: Validation lỗi đăng ký**
```
Test các trường hợp:
❌ Email trống → Hiển thị "Email không được bỏ trống"
❌ Email sai format → "Email không hợp lệ"
❌ OTP sai/hết hạn → "OTP không hợp lệ hoặc đã hết hạn"
❌ Mật khẩu < 8 ký tự → "Mật khẩu tối thiểu 8 ký tự"
❌ Mật khẩu không khớp → "Mật khẩu xác nhận không khớp"
```

#### Màn hình: Đăng nhập (Login Screen)

**Test Case UI-AM-003: Đăng nhập thành công**
```
Bước thực hiện:
1. Mở app → Nhấn "Đăng nhập"
2. Nhập số điện thoại: 0901000101
3. Nhập mật khẩu: Test@123456
4. Nhấn "Đăng nhập"

Kết quả kỳ vọng:
✅ Loading indicator hiển thị khi đang xử lý
✅ Chuyển đến màn hình chính (Home Screen)
✅ Thông tin profile hiển thị đúng
```

**Test Case UI-AM-004: Quên mật khẩu**
```
Bước thực hiện:
1. Màn hình đăng nhập → Nhấn "Quên mật khẩu"
2. Nhập số điện thoại đã đăng ký
3. Nhận OTP → Nhập OTP
4. Nhập mật khẩu mới
5. Xác nhận mật khẩu

Kết quả kỳ vọng:
✅ OTP được gửi đến SĐT đã đăng ký
✅ Form đặt lại mật khẩu hiển thị sau OTP
✅ Đăng nhập được với mật khẩu mới
```

---

### 🏠 Màn hình Chính (Home Screen)

**Test Case UI-CF-001: Hiển thị trang chủ**
```
Kiểm tra các thành phần:
✅ Banner slideshow hiển thị và tự chạy
✅ Danh mục tour hiển thị dạng grid/list
✅ Tour nổi bật hiển thị đúng thông tin
✅ Navigation bar dưới cùng hoạt động
✅ Notification badge hiển thị số chưa đọc
```

---

### 🎒 Màn hình Tour

**Test Case UI-TOUR-001: Xem danh sách Tour**
```
Kiểm tra:
✅ Danh sách tour load đúng
✅ Filter theo danh mục hoạt động
✅ Tìm kiếm theo tên tour hoạt động
✅ Infinite scroll hoặc phân trang hoạt động
✅ Ảnh tour hiển thị (lazy loading)
✅ Giá và thông tin cơ bản hiển thị
```

**Test Case UI-TOUR-002: Xem chi tiết Tour**
```
Kiểm tra:
✅ Ảnh tour hiển thị (carousel nếu nhiều ảnh)
✅ Tên, mô tả, giá hiển thị đầy đủ
✅ Thông tin điểm đến, số ngày hiển thị
✅ Nút "Đặt Tour" active nếu còn slot
✅ Nút "Đặt Tour" disable/grey nếu hết slot
```

**Test Case UI-TOUR-003: Đặt Tour**
```
Bước thực hiện:
1. Chọn tour → Nhấn "Đặt Tour"
2. Chọn học sinh (con em)
3. Nhập ghi chú (nếu có)
4. Xem lại thông tin
5. Nhấn "Xác nhận đặt"

Kiểm tra:
✅ Form chọn học sinh hiển thị danh sách con đã liên kết
✅ Xác nhận booking hiển thị tóm tắt đúng
✅ Toast thông báo đặt thành công
✅ Chuyển đến màn hình chi tiết booking
```

---

### 📱 Màn hình Theo dõi (Tracking)

**Test Case UI-TRACK-001: Theo dõi realtime**
```
Kiểm tra:
✅ Bản đồ hiển thị vị trí con em
✅ Icon học sinh di chuyển theo GPS thực
✅ Thông tin khoảng cách từ nhà đến vị trí hiện tại
✅ Thông báo khi vào/ra zone an toàn
✅ Không lag, cập nhật mỗi 3-5 giây
```

**Test Case UI-TRACK-002: Xem lịch sử hành trình**
```
Kiểm tra:
✅ Timeline hành trình hiển thị đúng thứ tự
✅ Điểm check-in/check-out rõ ràng
✅ Ảnh điểm danh hiển thị (nếu có)
```

---

### 📸 Màn hình Điểm danh (Attendance)

**Test Case UI-ATT-001: Phụ huynh xem điểm danh**
```
Kiểm tra:
✅ Danh sách phiên điểm danh hiển thị đúng
✅ Trạng thái học sinh (Có mặt / Vắng mặt) hiển thị
✅ Ảnh nhận diện khuôn mặt hiển thị (nếu có)
✅ Thời gian điểm danh chính xác
```

---

## ROLE: SCHOOL (Trường học / Giáo viên)

### 📋 Quản lý Tour

**Test Case UI-SCHOOL-001: Tạo Tour Package**
```
Bước thực hiện:
1. Đăng nhập với tài khoản School
2. Menu → "Quản lý Tour" → "Tạo Tour mới"
3. Nhập thông tin tour:
   - Tên: Tour Đà Lạt 2N1Đ
   - Mô tả chi tiết
   - Điểm đến: Đà Lạt
   - Số học sinh: 30-50
   - Thời gian: 2 ngày 1 đêm
   - Giá dự kiến: 1.500.000đ
4. Upload ảnh thumbnail
5. Nhấn "Lưu nháp"

Kiểm tra:
✅ Form validation hoạt động
✅ Upload ảnh hiển thị preview
✅ Lưu thành công → Chuyển đến danh sách tour
✅ Tour hiển thị với status DRAFT
```

**Test Case UI-SCHOOL-002: Duyệt Booking từ Phụ huynh**
```
Kiểm tra:
✅ Danh sách booking pending hiển thị đúng
✅ Thông tin phụ huynh và học sinh hiển thị đầy đủ
✅ Nút Chấp nhận / Từ chối hoạt động
✅ Lý do từ chối có thể nhập
✅ Phụ huynh nhận thông báo real-time
```

---

## ROLE: TOUR GUIDE (Hướng dẫn viên)

### 🗺️ Màn hình Tour Guide

**Test Case UI-TG-001: Xem danh sách tour được giao**
```
Kiểm tra:
✅ Danh sách operation plan hiển thị đúng
✅ Trạng thái tour (Sắp tới / Đang diễn ra) rõ ràng
✅ Danh sách học sinh trong tour hiển thị đầy đủ
```

**Test Case UI-TG-002: Thực hiện điểm danh**
```
Bước thực hiện:
1. Mở màn hình điểm danh
2. Chọn phiên "Khởi hành"
3. Nhấn "Mở Camera"
4. Đưa camera về phía học sinh
5. Hệ thống nhận diện và check

Kiểm tra:
✅ Camera mở và ổn định
✅ Nhận diện khuôn mặt < 3 giây
✅ Học sinh được check-in hiển thị màu xanh
✅ Học sinh chưa check-in hiển thị màu đỏ
✅ Số lượng đã/chưa điểm danh cập nhật real-time
✅ Ảnh chụp lưu thành công
```

**Test Case UI-TG-003: Báo cáo sự cố**
```
Bước thực hiện:
1. Menu → "Báo cáo sự cố"
2. Chọn loại sự cố (Y tế / An ninh / Phương tiện / Khác)
3. Mô tả sự cố
4. Chụp ảnh minh chứng
5. Chọn học sinh liên quan (nếu có)
6. Nhấn "Gửi báo cáo"

Kiểm tra:
✅ Form submit thành công
✅ Operator nhận thông báo ngay lập tức
✅ Phụ huynh học sinh liên quan nhận thông báo
✅ Sự cố xuất hiện trong dashboard Operator
```

---

## ROLE: OPERATOR (Quản trị viên)

### 🖥️ Web Admin Dashboard

**Test Case UI-OP-001: Dashboard tổng quan**
```
URL: https://admin-staging.ventourkid.vn/dashboard

Kiểm tra:
✅ Số liệu tổng quan (Tổng user, Tour, Booking, Doanh thu)
✅ Biểu đồ tour theo thời gian
✅ Biểu đồ user theo role
✅ Danh sách sự cố cần xử lý
✅ Pending bookings cần duyệt
```

**Test Case UI-OP-002: Quản lý tài khoản**
```
URL: https://admin-staging.ventourkid.vn/accounts

Kiểm tra:
✅ Danh sách tài khoản load đúng
✅ Filter theo role (Parent/School/Tour Guide) hoạt động
✅ Tìm kiếm theo tên/email/phone hoạt động
✅ Phân trang hoạt động
✅ Nút Kích hoạt/Vô hiệu hóa hoạt động
✅ Xem chi tiết tài khoản hiển thị đầy đủ thông tin
```

**Test Case UI-OP-003: Duyệt đăng ký Tour Guide**
```
URL: https://admin-staging.ventourkid.vn/registrations/tour-guides

Kiểm tra:
✅ Danh sách đăng ký chờ duyệt hiển thị
✅ Tài liệu (CMND, Bằng lái) hiển thị để review
✅ Nút "Chấp nhận" / "Từ chối" hoạt động
✅ Nhập lý do từ chối bắt buộc khi reject
✅ Email thông báo được gửi đến Tour Guide
```

**Test Case UI-OP-004: Quản lý báo cáo vi phạm**
```
URL: https://admin-staging.ventourkid.vn/reports

Kiểm tra:
✅ Danh sách báo cáo hiển thị theo mức độ nghiêm trọng
✅ Filter theo loại báo cáo
✅ Xem chi tiết báo cáo
✅ Xử lý báo cáo (Cảnh cáo / Tạm khóa / Khóa vĩnh viễn)
✅ Ghi chú xử lý lưu đúng
```

---

## 📱 Test Checklist chung cho Mobile App

### Performance Checklist

```
✅ App khởi động < 3 giây
✅ Màn hình chính load < 2 giây (3G connection)
✅ Ảnh lazy load không block UI
✅ Scroll list smooth (60fps)
✅ Animation transitions smooth
✅ Background tracking không drain battery quá 5%/giờ
```

### UX/Accessibility Checklist

```
✅ Font size đủ lớn (≥ 14sp)
✅ Contrast ratio đạt WCAG AA
✅ Nút touch target ≥ 44x44dp
✅ Loading states cho mọi async action
✅ Empty state khi không có dữ liệu
✅ Error state với message rõ ràng và hành động retry
✅ Pull-to-refresh hoạt động trên list screens
```

### Network Handling Checklist

```
✅ Offline mode: Hiển thị thông báo mất mạng
✅ Reconnect: Tự động tải lại khi có mạng
✅ Slow network: Timeout sau 30 giây với nút retry
✅ API Error: Hiển thị message lỗi thân thiện
✅ Token hết hạn: Tự động refresh và không logout
```

### Push Notification Checklist

```
✅ Thông báo booking được xác nhận
✅ Thông báo con đã lên/xuống xe
✅ Thông báo sự cố khẩn cấp (ưu tiên cao)
✅ Thông báo tour sắp tới (nhắc nhở)
✅ Click notification → mở đúng màn hình
```

---

## 🧪 Các công cụ test UI

| Công cụ | Platform | Mục đích |
|---------|----------|---------|
| **Android Studio Emulator** | Android | Test trên thiết bị ảo Android |
| **Xcode Simulator** | iOS | Test trên thiết bị ảo iOS |
| **Detox** | React Native | E2E automation test |
| **Flipper** | React Native | Debug network, state |
| **Chrome DevTools** | Web | Debug Web Admin |
| **Playwright** | Web | E2E automation test cho web |

---

## 📸 Template báo cáo bug UI

```markdown
## Bug Report: [Tên bug]

**ID:** UI-BUG-001
**Module:** [Tên module]
**Severity:** Critical / High / Medium / Low
**Priority:** P1 / P2 / P3

### Môi trường
- OS: Android 13 / iOS 17
- Device: Samsung Galaxy S23 / iPhone 15
- App version: 1.2.0-staging
- Network: WiFi / 4G

### Mô tả bug
[Mô tả ngắn gọn]

### Bước tái hiện
1. Mở màn hình X
2. Nhấn nút Y
3. Quan sát kết quả

### Kết quả thực tế
[Điều gì xảy ra]

### Kết quả kỳ vọng
[Điều gì nên xảy ra]

### Screenshot/Video
[Đính kèm ảnh/video]

### Log
[Đính kèm log nếu có]
```

---

## 📊 Mức độ ưu tiên test

| Màn hình | Tầm quan trọng | Tần suất test |
|---------|---------------|--------------|
| Login/Register | Critical | Mỗi build |
| Booking flow | Critical | Mỗi build |
| Tracking realtime | Critical | Mỗi sprint |
| Attendance | High | Mỗi sprint |
| Blog | Medium | Mỗi 2 sprint |
| Admin Dashboard | High | Mỗi sprint |
| Notification | High | Mỗi sprint |
| Settings | Low | Mỗi 2 sprint |
