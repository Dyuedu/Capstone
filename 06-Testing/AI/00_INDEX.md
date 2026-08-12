# 📋 VentourKid – Tài liệu Integration Test

> **Phiên bản:** v1.3 | **Ngày cập nhật:** 2026-08-07 | **Người tạo:** SEP490-G70

---

## 🗂️ Mục lục tài liệu

| # | Tài liệu | Mô tả |
|---|----------|-------|
| 00 | [Tổng quan & Hướng dẫn](./00_INDEX.md) | File này – tổng quan và mục lục |
| 01 | [Kế hoạch Integration Test](./01_Integration_Test_Plan.md) | Phạm vi, chiến lược, môi trường test |
| 02 | [Hướng dẫn Test API](./02_API_Test_Guide.md) | Hướng dẫn test API với Postman/curl |
| 03 | [Hướng dẫn Test Màn hình](./03_UI_Test_Guide.md) | Hướng dẫn test UI/UX Mobile & Web |
| 04 | [Account Management](./04_TC_Account_Management.md) | Test cases quản lý tài khoản |
| 05 | [Blog Management](./05_TC_Blog_Management.md) | Test cases quản lý blog |
| 06 | [Product Management](./06_TC_Product_Management.md) | Test cases quản lý sản phẩm |
| 07 | [Common Feature](./07_TC_Common_Feature.md) | Test cases tính năng chung |
| 08 | [Feedback Management](./08_TC_Feedback_Management.md) | Test cases quản lý phản hồi/báo cáo |
| 09 | [Order Management](./09_TC_Order_Management.md) | Test cases quản lý đơn hàng |
| 10 | [Discount Management](./10_TC_Discount_Management.md) | Test cases quản lý giảm giá |
| 11 | [Voucher Management](./11_TC_Voucher_Management.md) | Test cases quản lý voucher |
| 12 | [Shop Management](./12_TC_Shop_Management.md) | Test cases quản lý cửa hàng |
| 13 | [Cart Management](./13_TC_Cart_Management.md) | Test cases quản lý giỏ hàng |
| 14 | [Operator Feature](./14_TC_Operator_Feature.md) | Test cases tính năng quản trị viên |
| 15 | [Test Statistics](./15_Test_Statistics.md) | Thống kê kết quả test |
| 16 | [Docker Build & Login Test Guide](./16_Docker_And_Login_Test_Guide.md) | Hướng dẫn build Docker + test login toàn bộ roles với seed accounts |

---

## 📊 Tổng quan kết quả

| Module | Tổng TC | Passed | Failed | Pending |
|--------|---------|--------|--------|---------|
| Account Management | 69 | ~62 | ~7 | 0 |
| Blog Management | 12 | 12 | 0 | 0 |
| Product Management | 25 | 25 | 0 | 0 |
| Common Feature | 34 | 34 | 0 | 0 |
| Feedback Management | 26 | 26 | 0 | 0 |
| Order Management | 37 | 37 | 0 | 0 |
| Discount Management | 6 | 6 | 0 | 0 |
| Voucher Management | 9 | 9 | 0 | 0 |
| Shop Management | 25 | 25 | 0 | 0 |
| Cart Management | 27 | 27 | 0 | 0 |
| Operator Feature | 112 | 112 | 0 | 0 |
| **Tổng cộng** | **382** | **~375** | **~7** | **0** |

---

## 🏗️ Kiến trúc hệ thống VentourKid

```
┌─────────────────────────────────────────────────────────┐
│                    CLIENT LAYER                          │
│  ┌──────────────────┐    ┌──────────────────────────┐   │
│  │  Mobile App      │    │  Web Admin (Operator)     │  │
│  │  (React Native)  │    │  (Next.js/React)          │  │
│  └────────┬─────────┘    └────────────┬─────────────┘   │
└───────────┼──────────────────────────┼─────────────────-┘
            │              │
            ▼              ▼
┌─────────────────────────────────────────────────────────┐
│               API GATEWAY / NGINX                        │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              SPRING BOOT API (Port 8080)                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │   Identity   │  │   Booking    │  │   Tracking   │  │
│  │   (Auth)     │  │   Service    │  │   Service    │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │    Blog      │  │ Tour Catalog │  │  Operation   │  │
│  │   Service    │  │   Service    │  │    Plan      │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└──────────────────────────────┬──────────────────────────┘
                               │
            ┌──────────────────┼──────────────────┐
            ▼                  ▼                  ▼
    ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
    │  PostgreSQL  │  │    Redis     │  │   AWS S3     │
    │  (Supabase)  │  │   Cache      │  │   Storage    │
    └──────────────┘  └──────────────┘  └──────────────┘
```

---

## 👥 Roles trong hệ thống

| Role | Mô tả | Quyền chính |
|------|-------|-------------|
| **PARENT** | Phụ huynh | Xem tour, booking, tracking con |
| **SCHOOL** | Trường học | Quản lý tour, học sinh, giáo viên |
| **TOUR_GUIDE** | Hướng dẫn viên | Điểm danh, tracking, ghi nhận sự cố |
| **OPERATOR** | Quản trị viên | Toàn quyền quản lý hệ thống |

---

## 🔑 Authentication Flow

```
1. POST /api/v1/auth/register/otp/send  → Gửi OTP xác thực
2. POST /api/v1/auth/register           → Đăng ký tài khoản
3. POST /api/v1/auth/login              → Đăng nhập, nhận JWT
4. Header: Authorization: Bearer {accessToken}
5. POST /api/v1/auth/refresh            → Làm mới token
6. POST /api/v1/auth/logout             → Đăng xuất
```

---

## ⚙️ Môi trường test

| Môi trường | URL | Ghi chú |
|------------|-----|---------|
| Local Dev (nginx) | `http://localhost:18080` | Docker Compose full stack |
| Local Dev (API trực tiếp) | `http://localhost:8080` | API port |
| Staging | `https://api-staging.ventourkid.vn` | Môi trường test |
| Production | `https://api.ventourkid.vn` | Không test trực tiếp |

---

## 🐳 Docker Quick Start

```powershell
# 1. Copy và điền .env
cp .env.example .env

# 2. Nạp seed data
# Paste 06-Testing/seed_data_example/seed_data.sql vào Supabase SQL Editor

# 3. Build và chạy
docker compose build --no-cache
docker compose up -d

# 4. Kiểm tra health
docker compose ps
# Chờ ventourkid-api → (healthy)

# 5. Test login ngay
curl -X POST http://localhost:18080/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"identifier":"sale.seed@seed.vn","password":"123456","deviceId":"test"}'
```

> 📖 Xem hướng dẫn chi tiết tại [16_Docker_And_Login_Test_Guide.md](./16_Docker_And_Login_Test_Guide.md)

