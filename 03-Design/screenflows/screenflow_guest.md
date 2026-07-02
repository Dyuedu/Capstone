# Screen Flow — Guest (Unauthenticated User)

**Project:** VentourKids (KTBMS) | **Group:** SEP490-G70
**Platform:** Web (Public Website)
**Last Updated:** 2026-06-30

---

## Actor Overview

| Thuộc tính | Nội dung |
|---|---|
| Actor | Guest / Public Visitor |
| Platform | Web |
| Authentication | Không bắt buộc (BR-69) |
| Mục tiêu chính | Khám phá tour, tìm kiếm thông tin, liên hệ, đăng ký tài khoản |

---

## Screen Inventory

| ID | Tên màn hình | Mô tả | Use Cases |
|---|---|---|---|
| G-01 | Homepage | Trang chủ công khai với banner, tour nổi bật, news | UC-PUB-01 |
| G-02 | Tour Package List | Danh sách tour đã publish với filter/sort | UC-PUB-02, UC-PUB-03 |
| G-03 | Tour Package Detail | Chi tiết tour: lịch trình, giá, điểm đến | UC-PUB-04 |
| G-04 | Search Results | Kết quả tìm kiếm tour theo từ khóa/bộ lọc | UC-PUB-03 |
| G-05 | News & Announcements | Trang tin tức và thông báo | UC-PUB-05 |
| G-06 | Contact Page | Thông tin liên hệ, form gửi yêu cầu | UC-PUB-06 |
| G-07 | AI Chatbot Widget | Hỏi đáp tự động về tour và chính sách | UC-AI-01, UC-AI-03 |
| G-08 | Login Page | Đăng nhập theo role | UC-AUTH-02 |
| G-09 | Register Page | Đăng ký tài khoản (Parent tự đăng ký) | UC-AUTH-01 |
| G-10 | Forgot Password | Reset mật khẩu qua OTP | UC-AUTH-03 |

---

## Screen Flow Diagram

```mermaid
flowchart TD
    START([Truy cập Website]) --> G01[G-01: Homepage]

    G01 --> G02[G-02: Tour Package List]
    G01 --> G05[G-05: News & Announcements]
    G01 --> G06[G-06: Contact Page]
    G01 --> G08[G-08: Login]
    G01 --> G07[G-07: AI Chatbot Widget]

    G02 --> G03[G-03: Tour Package Detail]
    G02 --> G04[G-04: Search Results]
    G04 --> G03

    G03 --> G08
    G03 --> G07

    G07 -->|Cần đăng nhập?| G08
    G07 -->|Redirect human| G06

    G08 --> G09[G-09: Register]
    G08 --> G10[G-10: Forgot Password]
    G08 -->|Login thành công| DASHBOARD([Dashboard theo Role])

    G09 -->|Đăng ký xong| G08
    G10 -->|Reset xong| G08
```

---

## Detailed Screen Flows

### G-01 → G-02: Browse Tour Packages
1. Guest vào Homepage → click "Xem tất cả tour" hoặc menu Tour
2. Hệ thống hiển thị danh sách TourPackage có `status = PUBLISHED` (BR-04, BR-54)
3. Guest có thể sort (giá, thời gian) và filter (khối lớp, số ngày, điểm đến)
4. Click vào card tour → G-03

### G-02 → G-03: Tour Detail
1. Xem thông tin đầy đủ: tên, mô tả, lịch trình, điểm đến, giá cơ bản, sức chứa
2. Xem gallery ảnh điểm đến
3. CTA "Liên hệ đặt tour" → redirect G-08 (phải đăng nhập là SchoolRep để tạo booking)
4. AI Chatbot luôn available ở góc phải màn hình

### G-07: AI Chatbot
1. Guest gõ câu hỏi về tour, chính sách, giá
2. AI chỉ trả lời từ public content + FAQ (BR-63)
3. Nếu không đủ tin cậy → hiển thị gợi ý "Liên hệ nhân viên kinh doanh" (BR-64)
4. AI không yêu cầu đăng nhập

### G-08 → G-09: Register (Parent)
1. Chọn role "Phụ huynh" → điền thông tin
2. Xác thực email/phone → tài khoản active
3. Redirect về Login → đăng nhập → Parent Dashboard

---

## Navigation Rules

| Từ | Đến | Điều kiện |
|---|---|---|
| G-01 | G-02 | Không điều kiện |
| G-02 | G-03 | Click vào tour |
| G-03 | G-08 | Click "Đặt tour" |
| G-08 | Dashboard | Đăng nhập thành công |
| G-08 | G-09 | Click "Đăng ký" |
| Mọi màn hình | G-07 | AI Chatbot widget persistent |
| Mọi màn hình | G-08 | Click Login button |
