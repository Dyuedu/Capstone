# Docker Build & Login Test Guide (All Roles)

> **Test Case:** `[Both] Login successfully with valid credentials (all roles)`
> **Loại test:** Integration – Authentication
> **Seed accounts:** [ACCOUNTS.md](../seed_data_example/ACCOUNTS.md)
> **Password cho mọi tài khoản:** `123456`

---

## ⚙️ Phần 1 — Build & Khởi động Docker Stack

### 1.1 Điều kiện tiên quyết

| Yêu cầu      | Phiên bản tối thiểu             |
| -------------- | ----------------------------------- |
| Docker Desktop | 4.x+                                |
| Docker Compose | v2.x (tích hợp sẵn)              |
| RAM khả dụng | ≥ 6 GB (8 GB khuyến nghị)        |
| `.env`       | Đã tạo từ`.env.example`       |
| Seed data      | Đã chạy`seed_data.sql` vào DB |

### 1.2 Chuẩn bị `.env`

```powershell
# Bước 1: Copy file cấu hình mẫu
cp .env.example .env
```

Mở `.env` và điền các giá trị bắt buộc:

```dotenv
# Database — dùng Supabase pooler
POSTGRES_URL=jdbc:postgresql://aws-1-ap-southeast-1.pooler.supabase.com:6543/postgres?prepareThreshold=0
POSTGRES_USER=<supabase_user>
POSTGRES_PASSWORD=<supabase_password>

# JWT (bắt buộc — dùng bất kỳ chuỗi ngẫu nhiên nào >= 32 ký tự)
JWT_ACCESS_SECRET=local-dev-access-secret-change-me-32chars
JWT_REFRESH_SECRET=local-dev-refresh-secret-change-me-32ch

# Thời gian sống token (giây)
JWT_ACCESS_TTL_SECONDS=900
JWT_REFRESH_TTL_SECONDS=2592000

# Auth limits
AUTH_RATE_LIMIT_WINDOW_SECONDS=60
AUTH_RATE_LIMIT_REGISTER=5
AUTH_RATE_LIMIT_LOGIN=10
AUTH_RATE_LIMIT_REFRESH=30
AUTH_COOKIE_SECURE=false

# CORS (cho test local)
CORS_ALLOWED_ORIGINS=http://localhost:5173,http://localhost:18080
CORS_ALLOWED_ORIGIN_PATTERNS=http://localhost:*,http://127.0.0.1:*

# OTP
OTP_TTL_SECONDS=300
OTP_RESEND_COOLDOWN_SECONDS=60
OTP_MAX_ATTEMPTS=5
OTP_LENGTH=6
SWAGGER_ENABLED=true

# LiveKit (bắt buộc — dùng key test nếu chưa có real key)
LIVEKIT_SERVER_URL=wss://ventour-kid-vgvjrzcb.livekit.cloud
LIVEKIT_API_KEY=devkey
LIVEKIT_API_SECRET=dev-local-livekit-secret-1234567890ab

# AWS S3 (bắt buộc trong compose — dùng placeholder nếu không test upload)
AWS_ACCESS_KEY=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
AWS_REGION=ap-southeast-1
AWS_BUCKET_NAME=ventourkid-dev
```

> **Lưu ý:** Các service không bắt buộc (insightface, vietocr, monitoring) để trống — chúng dùng `profile` riêng nên không ảnh hưởng boot mặc định.

---

### 1.3 Nạp Seed Data vào Database

```powershell
# Cách 1: psql CLI (nếu có PostgreSQL client)
psql "jdbc_string_or_postgres_url" -f 06-Testing/seed_data_example/seed_data.sql

# Cách 2: Dùng Supabase SQL Editor
# Mở https://supabase.com → Project → SQL Editor
# Paste nội dung file seed_data.sql → Run
```

Kiểm tra seed thành công:

```sql
SELECT email, status FROM accounts WHERE email LIKE '%seed%' OR email LIKE '%seed.vn%';
-- Kỳ vọng: 9 dòng, tất cả status = 'ACTIVE'
```

---

### 1.4 Build và khởi động Docker

```powershell
# Bước 1: Build toàn bộ images
docker compose build --no-cache

# Bước 2: Khởi động stack cơ bản (không cần face/ocr/monitoring)
docker compose up -d

# Bước 3: Theo dõi logs tổng hợp
docker compose logs -f --tail=50

# Hoặc theo dõi từng service
docker compose logs -f ventourkid-api
docker compose logs -f ventourkid-web
```

#### Chỉ build lại API (thay đổi code backend):

```powershell
docker compose build ventourkid-api --no-cache
docker compose up -d ventourkid-api
```

#### Chỉ build lại Web (thay đổi code frontend):

```powershell
docker compose build ventourkid-web --no-cache
docker compose up -d ventourkid-web
```

#### Build với profile face (khi cần test nhận diện khuôn mặt):

```powershell
docker compose --profile face build
docker compose --profile face up -d
```

---

### 1.5 Kiểm tra tất cả services đã healthy

```powershell
docker compose ps
```

Kết quả mong đợi:

```
NAME                       SERVICE            STATUS      PORTS
ventourkid-api             ventourkid-api     running (healthy)    ...→:8080
ventourkid-web (nginx)     nginx              running              ...→:18080
ventourkid-mqtt            mqtt               running (healthy)    ...→:8883
ventourkid-kafka           kafka              running (healthy)    ...→:29092
ventourkid-elasticsearch   elasticsearch      running (healthy)    ...→:9200
redis                      redis              running (healthy)    ...→:6379
```

> **Lưu ý:** API khởi động chậm (~45-60s). Chờ đến khi `ventourkid-api` chuyển sang `(healthy)` trước khi test.

```powershell
# Kiểm tra API health
Invoke-WebRequest -Uri http://localhost:18080/api/actuator/health -UseBasicParsing | Select-Object -ExpandProperty Content
# Kỳ vọng: {"status":"UP",...}

# Kiểm tra Swagger
Start-Process "http://localhost:18080/api/swagger-ui/index.html"
```

---

### 1.6 Dừng / Xóa stack

```powershell
# Dừng (giữ volumes)
docker compose down

# Dừng + xóa volumes (reset toàn bộ)
docker compose down -v

# Xóa images đã build
docker compose down --rmi local
```

---

## 🔐 Phần 2 — Test Login Flow (All Roles)

### Thông tin Seed Accounts

| # | Role                      | Email                      | Phone            | Password   | App Target |
| - | ------------------------- | -------------------------- | ---------------- | ---------- | ---------- |
| 1 | `SALES_STAFF`           | `sale.seed@seed.vn`      | `+84931000001` | `123456` | Web Admin  |
| 2 | `TOUR_MANAGER`          | `tm.seed@seed.vn`        | `+84931000002` | `123456` | Web Admin  |
| 3 | `TOUR_OPERATOR_STAFF`   | `ops.seed@seed.vn`       | `+84931000003` | `123456` | Web Admin  |
| 4 | `SCHOOL_REPRESENTATIVE` | `schoolrep.seed@seed.vn` | `+84931000004` | `123456` | Web Admin  |
| 5 | `TOUR_GUIDE`            | `guide1.seed@seed.vn`    | `+84931000005` | `123456` | Mobile App |
| 6 | `TOUR_GUIDE` (Guide 2)  | `guide2.seed@seed.vn`    | `+84931000006` | `123456` | Mobile App |
| 7 | `TEACHER`               | `teacher.seed@seed.vn`   | `+84931000007` | `123456` | Mobile App |
| 8 | `PARENT` (Tester)       | `parent.me@seed.vn`      | `+84931000008` | `123456` | Mobile App |
| 9 | `PARENT` (Demo)         | `parent.demo@seed.vn`    | `+84931000009` | `123456` | Mobile App |

---

### 2.1 Test Login qua API (Postman / cURL)

#### Endpoint

```
POST http://localhost:18080/api/v1/auth/login
Content-Type: application/json
```

#### Request body

```json
{
  "identifier": "<email_hoặc_phone>",
  "password": "123456",
  "deviceId": "postman-test-device-001"
}
```

#### Script Postman — Chạy lần lượt tất cả roles

Tạo Collection với 9 requests theo bảng sau:

| Request Name      | `identifier`             | Expected`roles` trong response |
| ----------------- | -------------------------- | -------------------------------- |
| Login Sale        | `sale.seed@seed.vn`      | `["SALES_STAFF"]`              |
| Login TM          | `tm.seed@seed.vn`        | `["TOUR_MANAGER"]`             |
| Login Ops         | `ops.seed@seed.vn`       | `["TOUR_OPERATOR_STAFF"]`      |
| Login School      | `schoolrep.seed@seed.vn` | `["SCHOOL_REPRESENTATIVE"]`    |
| Login Guide1      | `guide1.seed@seed.vn`    | `["TOUR_GUIDE"]`               |
| Login Guide2      | `guide2.seed@seed.vn`    | `["TOUR_GUIDE"]`               |
| Login Teacher     | `teacher.seed@seed.vn`   | `["TEACHER"]`                  |
| Login Parent Me   | `parent.me@seed.vn`      | `["PARENT"]`                   |
| Login Parent Demo | `parent.demo@seed.vn`    | `["PARENT"]`                   |

#### Test script Postman (thêm vào tab "Tests"):

```javascript
pm.test("Status 200", () => pm.response.to.have.status(200));

const body = pm.response.json();
pm.test("accessToken tồn tại", () => {
    pm.expect(body.data).to.have.property("accessToken");
    pm.expect(body.data.accessToken).to.be.a("string").and.not.empty;
});
pm.test("refreshToken tồn tại", () => {
    pm.expect(body.data).to.have.property("refreshToken");
});
pm.test("Roles không rỗng", () => {
    pm.expect(body.data.roles).to.be.an("array").and.not.empty;
});

// Lưu token để dùng cho các request tiếp theo
pm.environment.set("ACCESS_TOKEN", body.data.accessToken);
pm.environment.set("REFRESH_TOKEN", body.data.refreshToken);
pm.environment.set("CURRENT_ROLE", body.data.roles[0]);

console.log("✅ Logged in as:", body.data.roles, "| Token:", body.data.accessToken.substring(0, 30) + "...");
```

#### Expected Response (HTTP 200):

```json
{
  "status": 200,
  "message": "Login successful",
  "data": {
    "accessToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refreshToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "tokenType": "Bearer",
    "expiresIn": 900,
    "roles": ["SALES_STAFF"],
    "accountId": "ed4f2ee2-d84f-55ad-8c68-93ab3b1e29b2"
  }
}
```

#### Verify session sau khi login:

```http
GET http://localhost:18080/api/v1/auth/session
Authorization: Bearer {{ACCESS_TOKEN}}
```

Expected response:

```json
{
  "status": 200,
  "data": {
    "accountId": "...",
    "email": "sale.seed@seed.vn",
    "roles": ["SALES_STAFF"],
    "status": "ACTIVE",
    "authenticated": true
  }
}
```

---

### 2.2 Test Login qua cURL (Quick Smoke Test)

Copy-paste từng lệnh vào terminal để kiểm tra nhanh:

```bash
# ① SALES_STAFF
curl -s -X POST http://localhost:18080/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"identifier":"sale.seed@seed.vn","password":"123456","deviceId":"curl-test"}' \
  | python -m json.tool

# ② TOUR_MANAGER
curl -s -X POST http://localhost:18080/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"identifier":"tm.seed@seed.vn","password":"123456","deviceId":"curl-test"}' \
  | python -m json.tool

# ③ TOUR_OPERATOR_STAFF
curl -s -X POST http://localhost:18080/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"identifier":"ops.seed@seed.vn","password":"123456","deviceId":"curl-test"}' \
  | python -m json.tool

# ④ SCHOOL_REPRESENTATIVE
curl -s -X POST http://localhost:18080/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"identifier":"schoolrep.seed@seed.vn","password":"123456","deviceId":"curl-test"}' \
  | python -m json.tool

# ⑤ TOUR_GUIDE (Guide 1)
curl -s -X POST http://localhost:18080/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"identifier":"guide1.seed@seed.vn","password":"123456","deviceId":"curl-test"}' \
  | python -m json.tool

# ⑥ TOUR_GUIDE (Guide 2)
curl -s -X POST http://localhost:18080/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"identifier":"guide2.seed@seed.vn","password":"123456","deviceId":"curl-test"}' \
  | python -m json.tool

# ⑦ TEACHER
curl -s -X POST http://localhost:18080/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"identifier":"teacher.seed@seed.vn","password":"123456","deviceId":"curl-test"}' \
  | python -m json.tool

# ⑧ PARENT (Tester — bạn)
curl -s -X POST http://localhost:18080/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"identifier":"parent.me@seed.vn","password":"123456","deviceId":"curl-test"}' \
  | python -m json.tool

# ⑨ PARENT (Demo)
curl -s -X POST http://localhost:18080/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"identifier":"parent.demo@seed.vn","password":"123456","deviceId":"curl-test"}' \
  | python -m json.tool
```

> **Windows PowerShell (nếu không có curl):**
>
> ```powershell
> $body = '{"identifier":"sale.seed@seed.vn","password":"123456","deviceId":"ps-test"}'
> Invoke-WebRequest -Uri "http://localhost:18080/api/v1/auth/login" `
>   -Method POST -ContentType "application/json" -Body $body `
>   | Select-Object -ExpandProperty Content | ConvertFrom-Json
> ```

---

### 2.3 Test Login qua Web UI

**URL:** `http://localhost:18080` (hoặc `http://localhost:5173` nếu chạy Vite dev server)

#### Các bước thực hiện cho mỗi role:

```
1. Mở trình duyệt → Truy cập http://localhost:18080
2. Nhấn "Đăng nhập"
3. Nhập email (cột Email trong bảng trên)
4. Nhập password: 123456
5. Nhấn "Đăng nhập" / Submit
```

#### Kết quả kỳ vọng theo role:

| Role                      | Sau khi đăng nhập được redirect đến         |
| ------------------------- | --------------------------------------------------- |
| `SALES_STAFF`           | Dashboard bán hàng — quản lý booking           |
| `TOUR_MANAGER`          | Dashboard quản lý tour và operation              |
| `TOUR_OPERATOR_STAFF`   | Dashboard operation — plans, vehicles              |
| `SCHOOL_REPRESENTATIVE` | Dashboard trường — xem tour, xác nhận roster   |
| `TOUR_GUIDE`            | Màn hình hướng dẫn viên — tours được giao |
| `TEACHER`               | Màn hình giáo viên — lớp học, chuyến đi    |
| `PARENT`                | Màn hình phụ huynh — thông tin con, tour       |

#### UI Checklist cho mỗi account:

```
✅ Không bị báo lỗi "Bad credentials"
✅ Loading indicator hiển thị khi đang xử lý
✅ Redirect đúng trang sau khi đăng nhập
✅ Avatar / tên hiển thị đúng tên seed account
✅ Menu/sidebar hiển thị đúng theo role
✅ Token được lưu trong cookie / localStorage
✅ Refresh trang vẫn giữ session (không bị logout)
```

---

### 2.4 Test Login qua Mobile App

**Pre-condition:** App đang trỏ đến `http://10.0.2.2:18080/api` (Android Emulator) hoặc `http://localhost:18080/api` (iOS Simulator).

```
Với từng account:
1. Mở app VentourKid
2. Màn hình Login → Nhập email
3. Nhập password: 123456
4. Nhấn "Đăng nhập"

Kết quả kỳ vọng:
✅ Loading spinner hiển thị
✅ Chuyển đến màn hình Home đúng theo role
✅ Tên người dùng hiển thị trên header
```

**Kiểm tra token trong React Native Debugger:**

```javascript
// Trong console của Flipper / Metro
AsyncStorage.getItem('accessToken').then(console.log)
// Hoặc xem Network tab để verify Authorization header
```

---

### 2.5 Newman Automation (Chạy tất cả 9 login test tự động)

Tạo file `06-Testing/Integration-Test/login_test_all_roles.json`:

```json
{
  "info": {
    "name": "VentourKid — Login All Roles",
    "_postman_id": "login-all-roles-v1",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Login SALES_STAFF",
      "event": [{"listen":"test","script":{"exec":["pm.test('Status 200',()=>pm.response.to.have.status(200));","const b=pm.response.json();","pm.test('Has accessToken',()=>pm.expect(b.data.accessToken).to.be.a('string'));","pm.test('Role=SALES_STAFF',()=>pm.expect(b.data.roles).to.include('SALES_STAFF'));"]}}],
      "request": {"method":"POST","header":[{"key":"Content-Type","value":"application/json"}],"url":"{{BASE_URL}}/api/v1/auth/login","body":{"mode":"raw","raw":"{\"identifier\":\"sale.seed@seed.vn\",\"password\":\"123456\",\"deviceId\":\"newman\"}"}}
    },
    {
      "name": "Login TOUR_MANAGER",
      "event": [{"listen":"test","script":{"exec":["pm.test('Status 200',()=>pm.response.to.have.status(200));","const b=pm.response.json();","pm.test('Role=TOUR_MANAGER',()=>pm.expect(b.data.roles).to.include('TOUR_MANAGER'));"]}}],
      "request": {"method":"POST","header":[{"key":"Content-Type","value":"application/json"}],"url":"{{BASE_URL}}/api/v1/auth/login","body":{"mode":"raw","raw":"{\"identifier\":\"tm.seed@seed.vn\",\"password\":\"123456\",\"deviceId\":\"newman\"}"}}
    },
    {
      "name": "Login TOUR_OPERATOR_STAFF",
      "event": [{"listen":"test","script":{"exec":["pm.test('Status 200',()=>pm.response.to.have.status(200));","const b=pm.response.json();","pm.test('Role=TOUR_OPERATOR_STAFF',()=>pm.expect(b.data.roles).to.include('TOUR_OPERATOR_STAFF'));"]}}],
      "request": {"method":"POST","header":[{"key":"Content-Type","value":"application/json"}],"url":"{{BASE_URL}}/api/v1/auth/login","body":{"mode":"raw","raw":"{\"identifier\":\"ops.seed@seed.vn\",\"password\":\"123456\",\"deviceId\":\"newman\"}"}}
    },
    {
      "name": "Login SCHOOL_REPRESENTATIVE",
      "event": [{"listen":"test","script":{"exec":["pm.test('Status 200',()=>pm.response.to.have.status(200));","const b=pm.response.json();","pm.test('Role=SCHOOL_REPRESENTATIVE',()=>pm.expect(b.data.roles).to.include('SCHOOL_REPRESENTATIVE'));"]}}],
      "request": {"method":"POST","header":[{"key":"Content-Type","value":"application/json"}],"url":"{{BASE_URL}}/api/v1/auth/login","body":{"mode":"raw","raw":"{\"identifier\":\"schoolrep.seed@seed.vn\",\"password\":\"123456\",\"deviceId\":\"newman\"}"}}
    },
    {
      "name": "Login TOUR_GUIDE (guide1)",
      "event": [{"listen":"test","script":{"exec":["pm.test('Status 200',()=>pm.response.to.have.status(200));","const b=pm.response.json();","pm.test('Role=TOUR_GUIDE',()=>pm.expect(b.data.roles).to.include('TOUR_GUIDE'));"]}}],
      "request": {"method":"POST","header":[{"key":"Content-Type","value":"application/json"}],"url":"{{BASE_URL}}/api/v1/auth/login","body":{"mode":"raw","raw":"{\"identifier\":\"guide1.seed@seed.vn\",\"password\":\"123456\",\"deviceId\":\"newman\"}"}}
    },
    {
      "name": "Login TOUR_GUIDE (guide2)",
      "event": [{"listen":"test","script":{"exec":["pm.test('Status 200',()=>pm.response.to.have.status(200));","const b=pm.response.json();","pm.test('Role=TOUR_GUIDE',()=>pm.expect(b.data.roles).to.include('TOUR_GUIDE'));"]}}],
      "request": {"method":"POST","header":[{"key":"Content-Type","value":"application/json"}],"url":"{{BASE_URL}}/api/v1/auth/login","body":{"mode":"raw","raw":"{\"identifier\":\"guide2.seed@seed.vn\",\"password\":\"123456\",\"deviceId\":\"newman\"}"}}
    },
    {
      "name": "Login TEACHER",
      "event": [{"listen":"test","script":{"exec":["pm.test('Status 200',()=>pm.response.to.have.status(200));","const b=pm.response.json();","pm.test('Role=TEACHER',()=>pm.expect(b.data.roles).to.include('TEACHER'));"]}}],
      "request": {"method":"POST","header":[{"key":"Content-Type","value":"application/json"}],"url":"{{BASE_URL}}/api/v1/auth/login","body":{"mode":"raw","raw":"{\"identifier\":\"teacher.seed@seed.vn\",\"password\":\"123456\",\"deviceId\":\"newman\"}"}}
    },
    {
      "name": "Login PARENT (parent.me)",
      "event": [{"listen":"test","script":{"exec":["pm.test('Status 200',()=>pm.response.to.have.status(200));","const b=pm.response.json();","pm.test('Role=PARENT',()=>pm.expect(b.data.roles).to.include('PARENT'));"]}}],
      "request": {"method":"POST","header":[{"key":"Content-Type","value":"application/json"}],"url":"{{BASE_URL}}/api/v1/auth/login","body":{"mode":"raw","raw":"{\"identifier\":\"parent.me@seed.vn\",\"password\":\"123456\",\"deviceId\":\"newman\"}"}}
    },
    {
      "name": "Login PARENT (parent.demo)",
      "event": [{"listen":"test","script":{"exec":["pm.test('Status 200',()=>pm.response.to.have.status(200));","const b=pm.response.json();","pm.test('Role=PARENT',()=>pm.expect(b.data.roles).to.include('PARENT'));"]}}],
      "request": {"method":"POST","header":[{"key":"Content-Type","value":"application/json"}],"url":"{{BASE_URL}}/api/v1/auth/login","body":{"mode":"raw","raw":"{\"identifier\":\"parent.demo@seed.vn\",\"password\":\"123456\",\"deviceId\":\"newman\"}"}}
    }
  ]
}
```

Chạy với Newman:

```powershell
# Cài Newman nếu chưa có
npm install -g newman

# Chạy toàn bộ 9 test cases
newman run 06-Testing/Integration-Test/login_test_all_roles.json `
  --env-var "BASE_URL=http://localhost:18080" `
  --reporters cli,json `
  --reporter-json-export 06-Testing/Integration-Test/reports/login-report.json
```

---

## 🐛 Phần 3 — Xử lý sự cố thường gặp

### Lỗi: API không khởi động được

```powershell
# Xem log chi tiết
docker compose logs ventourkid-api --tail=100

# Nguyên nhân thường gặp:
# 1. Thiếu biến env bắt buộc → Kiểm tra .env
# 2. Không connect được DB → Kiểm tra POSTGRES_URL, USER, PASSWORD
# 3. Port 8080 đã bị chiếm → Thay HTTP_PORT trong .env
```

### Lỗi: Login trả về 401 "Bad credentials"

```
Nguyên nhân:
① Seed data chưa được nạp vào DB → Chạy lại seed_data.sql
② Password hash không đúng → BCrypt hash của "123456" phải là $2a$10$d4Z5d...
③ Account status = INACTIVE → Update: UPDATE accounts SET status='ACTIVE' WHERE email='...';
④ Rate limit bị trigger → Chờ 60 giây (AUTH_RATE_LIMIT_WINDOW_SECONDS)
```

### Lỗi: CORS khi test từ browser

```dotenv
# Thêm vào .env
CORS_ALLOWED_ORIGINS=http://localhost:5173,http://localhost:18080,http://127.0.0.1:5173
AUTH_COOKIE_SECURE=false
```

### Lỗi: Kafka/Elasticsearch không healthy

```powershell
# Chạy riêng các dependency trước
docker compose up -d redis kafka elasticsearch
# Chờ ~60s
docker compose ps  # Kiểm tra tất cả healthy

# Sau đó mới khởi động API
docker compose up -d ventourkid-api ventourkid-web nginx
```

### Reset toàn bộ (khi cần clean slate):

```powershell
docker compose down -v --remove-orphans
docker compose build --no-cache
docker compose up -d
# Nạp lại seed data vào DB
```

---

## ✅ Checklist Test Login (All Roles)

Sau khi hoàn thành test, đánh dấu mỗi dòng:

| # | Email                      | API ✓ | Web UI ✓ | Mobile ✓ | Role đúng ✓ | Session OK ✓ |
| - | -------------------------- | ------ | --------- | --------- | -------------- | ------------- |
| 1 | `sale.seed@seed.vn`      | ☐     | ☐        | —        | ☐             | ☐            |
| 2 | `tm.seed@seed.vn`        | ☐     | ☐        | —        | ☐             | ☐            |
| 3 | `ops.seed@seed.vn`       | ☐     | ☐        | —        | ☐             | ☐            |
| 4 | `schoolrep.seed@seed.vn` | ☐     | ☐        | —        | ☐             | ☐            |
| 5 | `guide1.seed@seed.vn`    | ☐     | —        | ☐        | ☐             | ☐            |
| 6 | `guide2.seed@seed.vn`    | ☐     | —        | ☐        | ☐             | ☐            |
| 7 | `teacher.seed@seed.vn`   | ☐     | —        | ☐        | ☐             | ☐            |
| 8 | `parent.me@seed.vn`      | ☐     | —        | ☐        | ☐             | ☐            |
| 9 | `parent.demo@seed.vn`    | ☐     | —        | ☐        | ☐             | ☐            |

**Test case PASS khi:** Tất cả 9 accounts đăng nhập thành công + session xác nhận đúng role.
