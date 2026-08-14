# Auth Basic Implement - Register, Login, Refresh

| Field            | Value                                                |
| ---------------- | ---------------------------------------------------- |
| Document ID      | `KTBMS-AUTH-BASIC-IMP-001`                           |
| Version          | `1.5`                                                |
| Date             | `2026-07-29`                                         |
| Status           | `Reconciled to code`                                 |
| Scope            | API, Web va Mobile auth session lifecycle            |
| Runtime          | `Java 17`, `Spring Boot 3.5.15`, `Spring Security 6` |
| Storage          | `PostgreSQL`, `Redis 7`                              |
| SMS Provider     | `HTTP SMS Gateway via Termux + Cloudflare Tunnel`    |

> **✅ Đối chiếu code (2026-07-29):** register/login/refresh/logout mô tả ở đây khớp code (Redis TTL/blacklist, BCrypt, opaque refresh rotation, refresh session lưu **Redis**). Bổ sung so với tài liệu: đã có **quên/đặt lại mật khẩu** (`POST /api/v1/auth/password-reset/otp/send` → `POST /api/v1/auth/password-reset`, error `AUTH_PASSWORD_RESET_INVALID`/`AUTH_PASSWORD_CONFIRM_MISMATCH`) và **Google login** (`/google-login`). Chi tiết đầy đủ + error code: `KTBMS-IAM-EDS-004` v1.1. `ddl-auto: none`.

## 1. Scope

Tai lieu nay mo ta implementation auth basic cho `ventourkid-api`, chi gom:

- Gui OTP dang ky qua SMS bang `phoneNumber`.
- Register bang `phoneNumber`, `fullName`, `email` optional, `password`, `otpCode`.
- Login bang `phoneNumber/email + password`.
- Logout va vô hiệu hóa (blacklist) token.
- Refresh access token bang opaque refresh token.
- Swagger/OpenAPI cho nhom API auth.
- JWT access token, refresh token rotation.
- Redis cho OTP TTL, resend cooldown, OTP attempts, rate-limit, JWT blacklist **và refresh session** (`RefreshTokenService` dùng `StringRedisTemplate`).
- PostgreSQL cho account/RBAC. *(Entity `RefreshSession` còn tồn tại nhưng runtime refresh session dùng Redis — xem EDS-004 §5.2.)*

Ngoai pham vi:

- Login bang OTP.
- Forgot/reset password.
- OAuth Google/Facebook.
- Profile.
- Lock/unlock account.
- Full RBAC management, except public register mac dinh role `PARENT`.

## 2. Business Rules

Register:

- Request gui OTP dang ky chi nhan `phoneNumber`.
- Public register chi nhan `phoneNumber`, `fullName`, `email` optional, `password`, `otpCode`.
- Client khong duoc gui role. Neu request co `role`, backend reject `AUTH_ROLE_NOT_ALLOWED`.
- Public register mac dinh gan role `PARENT`.
- Backend tu sinh OTP 6 chu so bang `SecureRandom`.
- Backend gui OTP qua SMS provider da cau hinh.
- Chi tao account sau khi OTP hop le.
- `phoneNumber` duoc normalize ve E.164 truoc khi luu, vi du `0901234567`, `84901234567`, `+84901234567` deu ve `+84901234567`.
- `email` la optional. Neu client gui email thi backend validate format, normalize ve lowercase va yeu cau unique.
- OTP het han sau `OTP_TTL_SECONDS`, mac dinh 300 giay.
- Mot so dien thoai chi duoc gui lai OTP sau `OTP_RESEND_COOLDOWN_SECONDS`, mac dinh 60 giay.
- Nhap sai OTP toi da `OTP_MAX_ATTEMPTS`, mac dinh 5 lan; qua nguong thi xoa OTP va bat buoc gui lai OTP.
- Verify thanh cong thi xoa OTP va pending register data trong Redis.

Login:

- Login chi can `identifier + password`, trong do `identifier` co the la so dien thoai hoac email.
- Login khong gui OTP de tranh tang chi phi SMS va lam UX phien.
- Login thanh cong tra access token va refresh token.
- Access token mac dinh het han sau 900 giay. Client phai refresh va retry request dung mot lan khi nhan `401`.
- Nhieu request `401` dong thoi phai dung chung mot refresh request de tranh rotate cung refresh token nhieu lan.
- Client khong duoc chi dua vao user cache hoac su ton tai cua token; session phai duoc API xac nhan.
- Permission duoc doc dong tu `account_roles -> role_permissions -> permissions`, khong hardcode theo role o client.

SMS:

- Backend giu token/secret cua SMS provider, khong expose ra frontend/mobile.
- Provider chinh hien tai la HTTP SMS Gateway chay tren dien thoai Android bang Termux + Termux:API, public qua Cloudflare Tunnel.
- Gateway endpoint production/dev hien tai: `https://sms.ventourkidsms.io.vn/sms/send`.
- Chi backend duoc goi gateway bang bearer token `SMS_GATEWAY_TOKEN`.

## 3. API Contract

### 3.1 Send Register OTP

`POST /api/v1/auth/register/otp/send`

Request:

```json
{
  "phoneNumber": "+84901234567"
}
```

Response `200 OK`:

```json
{
  "success": true,
  "message": "OTP sent successfully"
}
```

Rules:

- Check rate limit theo key `rate:auth:register:{ip}:{phoneNumber}`.
- Check resend cooldown `auth:otp:cooldown:{phoneNumber}`.
- Validate `phoneNumber` truoc khi gui SMS.
- Neu phone da ton tai trong `accounts`, tra `AUTH_PHONE_EXISTS`.
- Tao OTP 6 chu so bang `SecureRandom`.
- Hash OTP, khong luu plain OTP.
- Luu pending registration marker trong Redis voi TTL bang `OTP_TTL_SECONDS`.
- Gui SMS qua `SmsClient`.
- Neu SMS provider reject/fail, xoa OTP va pending marker.

### 3.2 Register

`POST /api/v1/auth/register`

Request:

```json
{
  "phoneNumber": "+84901234567",
  "fullName": "Nguyen Van A",
  "email": "parent@example.com",
  "password": "P@ssw0rd123",
  "otpCode": "123456"
}
```

Response `201 Created`:

```json
{
  "success": true,
  "message": "Account registered successfully",
  "data": {
    "accountId": "uuid",
    "phoneNumber": "+84901234567",
    "email": "parent@example.com",
    "fullName": "Nguyen Van A",
    "role": "PARENT",
    "status": "ACTIVE"
  }
}
```

Validation:

- `phoneNumber` bat buoc, duoc normalize ve E.164, unique.
- `fullName` bat buoc, trim, toi da 120 ky tu.
- `email` khong bat buoc. Neu co, email phai dung format, toi da 254 ky tu, normalize lowercase va unique.
- `password` bat buoc, toi thieu 8 ky tu, co it nhat mot chu cai (ho tro tieng Viet), mot chu so va mot ky tu dac biet.
- `otpCode` bat buoc va phai khop OTP hash trong Redis.
- `role` khong duoc nhan tu client trong public register.
- OTP het han tra `AUTH_OTP_EXPIRED`.
- OTP sai qua `OTP_MAX_ATTEMPTS` tra `AUTH_OTP_LOCKED`.

Register role rules:

- Public register mac dinh gan role `PARENT`.
- Client khong duoc tu chon role `ADMIN`, `SALES_STAFF`, `TOUR_MANAGER`, `TOUR_OPERATOR_STAFF`, `TEACHER`, `TOUR_GUIDE` hoac role noi bo khac.
- Cac role noi bo chi duoc tao hoac gan qua Admin/Invite/Role-Permission Management flow rieng, nam ngoai scope auth basic.
- JWT `roles` claim sau login lay tu database/server-side role assignment, khong lay tu payload register.

### 3.3 Login

`POST /api/v1/auth/login`

Request:

```json
{
  "identifier": "+84901234567",
  "password": "P@ssw0rd123",
  "deviceId": "mobile-android-01"
}
```

Client co the gui email trong `identifier`:

```json
{
  "identifier": "parent@example.com",
  "password": "P@ssw0rd123",
  "deviceId": "mobile-android-01"
}
```

Response `200 OK`:

```json
{
  "success": true,
  "message": "Login successfully",
  "data": {
    "accessToken": "<jwt>",
    "refreshToken": "<opaque-refresh-token>",
    "tokenType": "Bearer",
    "expiresIn": 900
  }
}
```

Response Headers:
```http
Set-Cookie: accessToken=<jwt>; HttpOnly; Secure; SameSite=Strict; Max-Age=900; Path=/
Set-Cookie: refreshToken=<opaque-refresh-token>; HttpOnly; Secure; SameSite=Strict; Max-Age=2592000; Path=/
```

Rules:

- Check rate limit theo key `rate:auth:login:{ip}:{identifier}` sau khi normalize identifier.
- Neu identifier la so dien thoai, backend normalize ve E.164 roi lookup theo `phone_number`.
- Neu identifier la email, backend normalize lowercase roi lookup theo `email`.
- Sai credential tra cung message chung `Incorrect phone/email or password`.
- Account khong `ACTIVE` bi reject.
- Khong gui OTP khi login.
- Refresh token chi tra plaintext mot lan cho client qua JSON body (cho Mobile) hoac HttpOnly Cookie (cho Web); database chi luu hash.
- Login thanh cong tao `RefreshSession` moi voi `deviceId`, `ipAddress`, `userAgent`, `expiresAt`.
- JWT gom `sub`, `jti`, `phoneNumber`, `roles`, `permissions`, `iat`, `exp`.
- Mobile sinh mot installation ID ngau nhien va luu ben vung; khong dung chung mot `deviceId` cho moi may.

### 3.4 Refresh

`POST /api/v1/auth/refresh`

Request (Mobile gui body, Web gui HttpOnly Cookie):

```json
{
  "refreshToken": "<opaque-refresh-token>"
}
```

Response `200 OK`:

```json
{
  "success": true,
  "message": "Token refreshed successfully",
  "data": {
    "accessToken": "<new-jwt>",
    "refreshToken": "<new-opaque-refresh-token>",
    "tokenType": "Bearer",
    "expiresIn": 900
  }
}
```

Response Headers:
```http
Set-Cookie: accessToken=<new-jwt>; HttpOnly; Secure; SameSite=Strict; Max-Age=900; Path=/
Set-Cookie: refreshToken=<new-opaque-refresh-token>; HttpOnly; Secure; SameSite=Strict; Max-Age=2592000; Path=/
```

Rules:

- Hash refresh token request roi tim session con hieu luc.
- Rotate refresh token: tao token moi, luu hash moi, revoke hash cu.
- Neu token cu bi reuse sau rotate, revoke toan bo session cua account va tra `AUTH_REFRESH_REUSE_DETECTED`.
- Neu request co access token cu trong header hoac cookie, blacklist JWT ID cu trong Redis den het TTL con lai.

### 3.5 Logout

`POST /api/v1/auth/logout`

Request (Mobile gui body + Authorization Header, Web gui HttpOnly Cookie):

```json
{
  "refreshToken": "<opaque-refresh-token>"
}
```

Response `200 OK`:

```json
{
  "success": true,
  "message": "Logged out successfully"
}
```

Response Headers (Clear Cookies cho Web):
```http
Set-Cookie: accessToken=; HttpOnly; Secure; SameSite=Strict; Max-Age=0; Path=/
Set-Cookie: refreshToken=; HttpOnly; Secure; SameSite=Strict; Max-Age=0; Path=/
```

Rules:
- Truy xuat `accessToken` va `refreshToken` tu JSON body/Header hoac HttpOnly Cookies.
- Extract JWT ID (`jti`) tu `accessToken` va luu vao Redis Blacklist den het TTL.
- Revoke (thu hoi) `refreshToken` trong PostgreSQL bang cach set `revoked_at`.
- Clear HttpOnly cookies tren trinh duyet bang cach set `Max-Age=0`.

### 3.6 Current Session

`GET /api/v1/auth/session`

Request:

- Web gui HttpOnly `accessToken` cookie.
- Mobile gui `Authorization: Bearer <accessToken>`.

Response `200 OK`:

```json
{
  "success": true,
  "message": "Session retrieved successfully",
  "data": {
    "accountId": "uuid",
    "phoneNumber": "+84901234567",
    "email": "parent@example.com",
    "fullName": "Nguyen Van A",
    "role": "PARENT",
    "permissions": ["TOUR_VIEW"]
  }
}
```

Rules:

- Endpoint duoc bao ve boi JWT filter, do do server kiem tra chu ky, `exp` va Redis blacklist.
- Account phai con ton tai va co status `ACTIVE`.
- Permission duoc query lai tu PostgreSQL de bootstrap client bang du lieu hien tai.
- Web khong decode JWT de tu gan role/permission.

### 3.7 Client Session Lifecycle

Web:

1. Login gui `identifier`, `password`, installation `deviceId`; browser nhan HttpOnly cookies.
2. Web goi `/auth/session` va chi luu user presentation data trong `localStorage` hoac `sessionStorage`.
3. Khi khoi dong, web goi `/auth/session`; user cache khong duoc xem la bang chung xac thuc.
4. Khi request tra `401`, Axios chi tao mot `/auth/refresh`, sau do retry request cu mot lan.
5. Sau refresh, web doc lai session de dong bo permission moi.
6. Logout goi `/auth/logout`, sau do moi xoa user cache trong moi truong hop.

Mobile:

1. Repository lay installation `deviceId` tu `PersistentDeviceIdProvider` va login qua data source.
2. Access/refresh token duoc luu bang `flutter_secure_storage` voi key `ventourkid.accessToken` va `ventourkid.refreshToken`.
3. Route guard goi `/auth/session`; server xac nhan token thay vi chi kiem tra chuoi token co ton tai.
4. Khi request tra `401`, Dio dung mot refresh request chung, luu cap token rotated va retry request cu mot lan.
5. Logout gui Bearer access token va refresh token den server, sau do luon xoa secure storage ke ca khi mat mang.

## 4. Register Flow

```text
Mobile/Web
  -> POST /api/v1/auth/register/otp/send
Backend
  -> validate phone
  -> check duplicate phone
  -> check Redis rate-limit/cooldown
  -> generate OTP
  -> save OTP hash + pending register data in Redis
  -> POST SMS gateway /sms/send
User
  -> receives SMS OTP
Mobile/Web
  -> POST /api/v1/auth/register
Backend
  -> validate phone/fullName/email/password
  -> verify OTP hash
  -> create account role PARENT, status ACTIVE
  -> delete OTP/pending data
```

SMS content:

```text
VK 123456
```

Khong log OTP plain text, password, refresh token, JWT full value, SMS gateway token.

## 5. Package Structure

Implementation nam trong cau truc cua `ventourkid-api`:

```text
src/main/java/com/ventourkids/
├── features/identity/
│   ├── controller/
│   ├── service/
│   ├── repository/
│   ├── entity/
│   └── dto/
├── security/
│   └── jwt/
├── common/
│   ├── api/
│   ├── exception/
│   ├── validation/
│   └── util/
├── config/
│   ├── security/
│   └── openapi/
└── integration/
    └── sms/
```

Quy uoc module:

- `features.identity.controller.AuthController`: REST endpoints.
- `features.identity.service.AuthService`: register, login, refresh orchestration.
- `features.identity.service.OtpService`: tao OTP, hash OTP, verify OTP, quan ly TTL trong Redis.
- `features.identity.service.RateLimitService`: rate limit bang Redis counter TTL.
- `features.identity.service.RefreshTokenService`: tao, hash, luu, rotate refresh token.
- `features.identity.repository.AccountPermissionRepository`: resolve permission dong cua account.
- `features.identity.entity.Account`: user/account dang nhap bang phone hoac email.
- `features.identity.entity.RefreshSession`: refresh token session luu hash de audit va revoke.
- `security.jwt.JwtTokenProvider`: generate/validate access JWT.
- `security.jwt.JwtBlacklistService`: blacklist JWT ID trong Redis den het TTL.
- `security.jwt.JwtAuthenticationFilter`: verify bearer token va check blacklist.
- `common.validation.PhoneNumberValidator`: normalize va validate phone number E.164.
- `integration.sms.SmsClient`: interface gui OTP SMS.
- `integration.sms.GatewaySmsClient`: HTTP SMS Gateway implementation.
- `integration.sms.SmsProperties`: `@ConfigurationProperties(prefix = "sms")`.
- `config.openapi.OpenApiConfig`: Swagger/OpenAPI config.

## 6. Environment Variables

Tat ca bien moi truong dat trong file `.env` o thu muc goc repo. File `.env` khong commit vi `.gitignore` da ignore.

```env
# PostgreSQL
POSTGRES_URL=jdbc:postgresql://localhost:5432/ventourkid
POSTGRES_USER=ventourkid
POSTGRES_PASSWORD=change_me

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=

# JWT
JWT_ACCESS_SECRET=change_me_at_least_32_chars
JWT_REFRESH_SECRET=change_me_at_least_32_chars
JWT_ACCESS_TTL_SECONDS=900
JWT_REFRESH_TTL_SECONDS=2592000

# OTP
OTP_TTL_SECONDS=300
OTP_RESEND_COOLDOWN_SECONDS=60
OTP_MAX_ATTEMPTS=5
OTP_LENGTH=6

# Rate limit
AUTH_RATE_LIMIT_REGISTER=5
AUTH_RATE_LIMIT_LOGIN=10
AUTH_RATE_LIMIT_REFRESH=30
AUTH_RATE_LIMIT_WINDOW_SECONDS=60

# SMS provider
SMS_GATEWAY_URL=https://sms.ventourkidsms.io.vn
SMS_GATEWAY_TOKEN=change_me
SMS_GATEWAY_TIMEOUT_SECONDS=30
SMS_OTP_TEMPLATE=VK %s

# Swagger
SWAGGER_ENABLED=true
```

`application.yml` doc cac bien tren va khong hard-code secret:

```yaml
sms:
  otp-template: ${SMS_OTP_TEMPLATE:VK %s}
  gateway:
    url: ${SMS_GATEWAY_URL:}
    token: ${SMS_GATEWAY_TOKEN:}
    timeout-seconds: ${SMS_GATEWAY_TIMEOUT_SECONDS:30}
```

Provider SMS duy nhat trong phase hien tai la Termux/Cloudflare SMS gateway.

## 7. HTTP SMS Gateway Implementation

Gateway public URL:

```text
https://sms.ventourkidsms.io.vn
```

Gateway endpoint:

```http
POST /sms/send
Authorization: Bearer <SMS_GATEWAY_TOKEN>
Content-Type: application/json

{
  "to": "+84901234567",
  "message": "VK 123456"
}
```

Success response:

```json
{
  "success": true,
  "message": "SMS sent"
}
```

Backend implementation:

- `GatewaySmsClient` implement `SmsClient`.
- Dung `RestClient` cua Spring Boot 3.x.
- Goi `POST {SMS_GATEWAY_URL}/sms/send`.
- Gui header `Authorization: Bearer ${SMS_GATEWAY_TOKEN}`.
- Neu response non-2xx, null body, hoac `success=false`, throw `AUTH_OTP_SEND_FAILED`.
- Neu gui SMS fail, `AuthService` xoa OTP va pending register data.

Gateway setup chi tiet duoc ghi trong file root:

```text
SMS-Gateway-Termux-Cloudflare-Setup.md
```

## 8. Redis Key Design

| Purpose             | Key                                     | Value                | TTL                              |
| ------------------- | --------------------------------------- | -------------------- | -------------------------------- |
| OTP hash            | `auth:otp:{phoneNumber}`                | hash                 | `OTP_TTL_SECONDS`                |
| OTP attempts        | `auth:otp:attempt:{phoneNumber}`        | integer              | `OTP_TTL_SECONDS`                |
| OTP resend cooldown | `auth:otp:cooldown:{phoneNumber}`       | `locked`             | `OTP_RESEND_COOLDOWN_SECONDS`    |
| Pending register    | `auth:register:pending:{phoneNumber}`   | pending marker       | `OTP_TTL_SECONDS`                |
| Register rate limit | `rate:auth:register:{ip}:{phoneNumber}` | counter              | `AUTH_RATE_LIMIT_WINDOW_SECONDS` |
| Login rate limit    | `rate:auth:login:{ip}:{identifier}`     | counter              | `AUTH_RATE_LIMIT_WINDOW_SECONDS` |
| Refresh rate limit  | `rate:auth:refresh:{sessionId}`         | counter              | `AUTH_RATE_LIMIT_WINDOW_SECONDS` |
| JWT blacklist       | `auth:jwt:blacklist:{jti}`              | `revoked`            | remaining access-token TTL       |

OTP va JWT blacklist khong duoc luu vinh vien. Moi key phai set TTL ngay khi ghi.

## 9. Database Model

Bang toi thieu cho auth basic:

```text
accounts
- id uuid pk
- phone_number varchar unique not null
- email varchar unique null
- full_name varchar not null
- password_hash varchar not null
- role varchar not null default 'PARENT'
- status varchar not null default 'ACTIVE'
- created_at timestamptz not null
- updated_at timestamptz not null

refresh_sessions
- id uuid pk
- account_id uuid fk accounts(id)
- refresh_token_hash varchar unique not null
- device_id varchar
- ip_address varchar
- user_agent varchar
- revoked_at timestamptz
- expires_at timestamptz not null
- created_at timestamptz not null
- rotated_from_session_id uuid null

roles / permissions / account_roles / role_permissions
- luu role va permission dong
- `account_roles` lien ket account-role
- `role_permissions` lien ket role-permission
- migration V6 seed permission ban dau; thay doi grant trong database khong can sua client
```

Khong luu plaintext OTP, password, refresh token.

## 10. Swagger/OpenAPI

Swagger:

- UI: `/swagger-ui.html`
- JSON: `/v3/api-docs`
- Tag: `Authentication`
- Bearer security scheme: `bearerAuth`

Public endpoints:

- `POST /api/v1/auth/register/otp/send`
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `POST /api/v1/auth/logout` (permit public de van revoke refresh token khi access token vua het han)

Protected session endpoint:

- `GET /api/v1/auth/session`

Spring Security permit:

```text
/swagger-ui.html
/swagger-ui/**
/v3/api-docs
/v3/api-docs/**
/api/v1/auth/register/otp/send
/api/v1/auth/register
/api/v1/auth/login
/api/v1/auth/refresh
/api/v1/auth/logout
```

## 11. Security Rules

- Ho tro da nen tang: Web dung **HttpOnly Cookie** de chong XSS (token tu dong duoc attach, frontend khong luu tru jwt/refresh token). Mobile dung **JSON Body & Authorization Header**. API ho tro song song ca 2 loai (lay tu Cookie neu Header khong co).
- Password hash bang BCrypt.
- OTP sinh bang `SecureRandom`.
- OTP hash bang SHA-256 cua `phoneNumber + ":" + otpCode`.
- JWT access token co `sub`, `jti`, `phoneNumber`, `roles`, `permissions`, `iat`, `exp`.
- Access token TTL ngan: default 900 seconds.
- Refresh token la opaque random 256-bit, khong phai JWT.
- Refresh token TTL dai: default 30 ngay.
- Redis blacklist chi dung cho access token bi revoke/rotate/logout sau nay.
- Rate limit phai ap dung truoc khi xu ly password/OTP de giam brute force.
- Logs khong in OTP, password, refresh token, JWT full value, SMS gateway token.
- Web khong luu access/refresh token trong Web Storage; JavaScript chi luu user presentation data.
- Mobile luu token trong secure storage va khong luu token trong SharedPreferences.
- `deviceId` la installation identifier ngau nhien, khong phai hardware identifier va khong phai secret.

## 12. Error Codes

| Code                          | HTTP | Meaning                                  |
| ----------------------------- | ---- | ---------------------------------------- |
| `AUTH_PHONE_INVALID`          | 400  | Phone number is not valid E.164          |
| `AUTH_PHONE_EXISTS`           | 409  | Phone number already registered          |
| `AUTH_EMAIL_EXISTS`           | 409  | Email already registered                 |
| `AUTH_ROLE_NOT_ALLOWED`       | 400  | Public register cannot assign role       |
| `AUTH_OTP_REQUIRED`           | 400  | OTP is required                          |
| `AUTH_OTP_INVALID`            | 400  | OTP is incorrect                         |
| `AUTH_OTP_EXPIRED`            | 400  | OTP expired                              |
| `AUTH_OTP_LOCKED`             | 429  | Too many OTP attempts                    |
| `AUTH_OTP_RESEND_TOO_SOON`    | 429  | OTP resend cooldown is active            |
| `AUTH_OTP_SEND_FAILED`        | 502  | SMS provider request failed              |
| `AUTH_BAD_CREDENTIALS`        | 401  | Incorrect phone/email or password        |
| `AUTH_ACCOUNT_INACTIVE`       | 403  | Account is not active                    |
| `AUTH_SESSION_INVALID`        | 401  | Session account no longer exists         |
| `AUTH_ROLE_CONFIG_MISSING`    | 500  | Required system role is not configured   |
| `AUTH_REFRESH_INVALID`        | 401  | Refresh token invalid or expired         |
| `AUTH_REFRESH_REUSE_DETECTED` | 401  | Refresh token reuse detected             |
| `AUTH_RATE_LIMITED`           | 429  | Too many requests                        |

## 13. Test Scenarios

Unit tests:

- Phone validator normalizes Vietnamese local formats to E.164 and rejects invalid formats.
- OTP service stores hash with TTL and never stores plaintext OTP.
- OTP resend cooldown blocks second send within 60 seconds.
- OTP verify succeeds once and fails for wrong/expired OTP.
- OTP wrong attempts delete OTP after configured threshold.
- Rate limiter increments counter and returns blocked after configured threshold.
- GatewaySmsClient sends `to` and `message` to `/sms/send` with bearer token.
- JWT provider generates token with `jti` and validates expiry.
- JWT provider embeds permissions resolved from PostgreSQL.
- Refresh service rotates token and rejects reused token.

Integration tests:

- `POST /api/v1/auth/register/otp/send` sends OTP and stores Redis OTP hash.
- `POST /api/v1/auth/register/otp/send` returns `AUTH_PHONE_EXISTS` for duplicate phone.
- `POST /api/v1/auth/register/otp/send` returns `AUTH_OTP_RESEND_TOO_SOON` within cooldown.
- `POST /api/v1/auth/register` creates account after valid OTP.
- `POST /api/v1/auth/register` accepts missing email and rejects duplicate/invalid email when provided.
- `POST /api/v1/auth/register` rejects any client-supplied role and assigns default `PARENT`.
- Login success returns access token and refresh token.
- Login accepts either phone number or email in `identifier`.
- Login bad password returns `AUTH_BAD_CREDENTIALS`.
- Login does not send SMS.
- Refresh success rotates token.
- Reusing an old refresh token returns `AUTH_REFRESH_REUSE_DETECTED`.
- Logout success revokes refresh token and blacklists access token, returns cleared Set-Cookie headers.
- Session endpoint rejects expired, malformed or blacklisted access tokens.
- Web/mobile coalesces concurrent `401` responses into one refresh rotation and retries once.
- Web bootstrap validates cookie with `/auth/session` instead of trusting cached user.
- Mobile route guard validates the server session instead of checking token presence only.
- Mobile logout calls server before clearing secure storage and uses a stable per-installation device ID.
- Blacklisted JWT ID is rejected by auth filter.
- Swagger docs expose the Auth tag and 5 public auth endpoints.

Manual gateway check:

```bash
curl -X POST https://sms.ventourkidsms.io.vn/sms/send \
  -H "Authorization: Bearer <SMS_GATEWAY_TOKEN>" \
  -H "Content-Type: application/json" \
  -d "{\"to\":\"+84901234567\",\"message\":\"Test SMS from VentourKids\"}"
```

## 14. Implementation Order

1. Add PostgreSQL, Redis, JWT and springdoc dependencies.
2. Update `application.yml` to read `.env`, including `sms.gateway`.
3. Add Docker compose and confirm `postgres` + `redis` healthchecks.
4. Add manual SQL references for `accounts` and `refresh_sessions`.
5. Implement `SmsClient`, `SmsProperties`, `GatewaySmsClient`.
6. Implement `OtpService` with Redis TTL, cooldown, and attempt tracking.
7. Implement `RateLimitService` using Redis counters and TTL.
8. Implement `JwtTokenProvider`, `JwtBlacklistService`, and security filter.
9. Implement `RefreshTokenService` with PostgreSQL hash storage and rotation.
10. Implement dynamic role-permission lookup and JWT permission claims.
11. Implement `AuthService`, `AuthController` and current-session endpoint.
12. Implement Web/Mobile refresh, retry, bootstrap and server logout.
13. Add Swagger/OpenAPI annotations and config.
14. Add unit and integration tests.

## 15. References

- Project gateway setup: `SMS-Gateway-Termux-Cloudflare-Setup.md`
- Termux:API: https://wiki.termux.com/wiki/Termux:API
- Cloudflare Tunnel docs: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/
