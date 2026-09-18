# AUTH WORKFLOW MANUAL TEST CHECKLIST

> **✅ Đối chiếu code (2026-07-29):** các flow REGISTER/LOGIN/REFRESH/LOGOUT/REQUEST-API dưới đây khớp code hiện tại. Bổ sung cần test thêm: **PASSWORD RESET** (`/auth/password-reset/otp/send` → `/auth/password-reset`, OTP + `newPassword`/`confirmPassword`, thu hồi refresh session sau reset) và **GOOGLE LOGIN** (`/auth/google-login`). Refresh session lưu **Redis** (không phải Postgres). Chi tiết: `KTBMS-IAM-EDS-004` v1.1.

## 1. Ket luan doi chieu nhanh

| Flow | Tieu chi | Trang thai sau update |
|------|----------|-----------------------|
| REGISTER | validate, hash password, save DB, verify email/OTP, active user | Dat. Email/phone OTP duoc verify truoc khi tao account; password duoc BCrypt; account tao `ACTIVE`; local account luu `auth_provider=LOCAL`. |
| LOGIN | check user, check password/provider, get role/permission, create access token, create refresh token, save refresh token Redis, return token | Dat sau update. Local login chi chap nhan account `LOCAL`; Google login chi chap nhan account `GOOGLE`; inactive account bi chan; permission lay tu DB va dua vao access token. |
| REQUEST API | verify access token, check blacklist Redis, check role, check permission, check resource ownership, allow/deny | Dat cho IAM endpoints hien co. JWT filter verify token va blacklist; SecurityConfig check permission; `/me/profile` va anonymization request dung accountId tu JWT nen la own-resource boundary. Cac domain resource moi sau nay van phai them ownership check rieng tai service cua domain do. |
| REFRESH | verify refresh token, check Redis, rotate token, return new access token | Dat. Refresh token la opaque token, verify bang hash trong Redis; old token bi revoke de detect reuse; tra access token va refresh token moi. |
| LOGOUT | blacklist access token, delete refresh token, clear cookie | Dat. Logout blacklist access token theo JTI, xoa refresh session Redis va clear `accessToken`/`refreshToken` cookies. |

## 2. File code lien quan

| Hang muc | File |
|----------|------|
| Auth service | `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/identity/service/AuthService.java` |
| Account entity | `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/identity/entity/Account.java` |
| Auth provider enum | `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/identity/entity/AuthProvider.java` |
| DB migration | `05-Development/ventourkid-api/database/sql-reference/V10__add_account_auth_provider.sql` |
| JWT guard | `05-Development/ventourkid-api/src/main/java/com/ventourkids/security/jwt/JwtAuthenticationFilter.java` |
| JWT blacklist | `05-Development/ventourkid-api/src/main/java/com/ventourkids/security/jwt/JwtBlacklistService.java` |
| Refresh Redis service | `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/identity/service/RefreshTokenService.java` |
| Security rules | `05-Development/ventourkid-api/src/main/java/com/ventourkids/config/security/SecurityConfig.java` |

## 3. Chuan bi manual test

Chay app theo cach project dang dung. Neu dung docker compose qua nginx:

```bash
docker compose up -d --build
```

Gia su base URL:

```bash
BASE_URL=http://localhost/api/v1
```

Neu chay API truc tiep bang Spring Boot, co the dung:

```bash
BASE_URL=http://localhost:8080/api/v1
```

Dung email/phone synthetic, khong dung PII that:

```bash
EMAIL=qa.auth.parent.001@example.test
PASSWORD='P@ssw0rd123'
DEVICE_ID=manual-web-001
```

## 4. REGISTER

### 4.1 Send OTP

```bash
curl -i -X POST "$BASE_URL/auth/register/otp/send" \
  -H "Content-Type: application/json" \
  -d "{\"identifier\":\"$EMAIL\"}"
```

Expected:

| Check | Expected |
|-------|----------|
| HTTP | `200` |
| Response | message `OTP sent successfully` |
| Email/SMS | Nhan OTP tai kenh da cau hinh |
| Redis | Co key OTP/cooldown theo service OTP |

### 4.2 Register sau khi co OTP

Thay `123456` bang OTP that:

```bash
curl -i -X POST "$BASE_URL/auth/register" \
  -H "Content-Type: application/json" \
  -d "{\"identifier\":\"$EMAIL\",\"fullName\":\"QA Parent\",\"password\":\"$PASSWORD\",\"otpCode\":\"123456\",\"termsAccepted\":true}"
```

Expected:

| Check | Expected |
|-------|----------|
| HTTP | `201` |
| status | `ACTIVE` |
| role | `PARENT` |
| provider | `LOCAL` |
| password DB | Khac raw password, la BCrypt hash |

DB check:

```sql
SELECT email, phone_number, password_hash, auth_provider, role, status
FROM accounts
WHERE lower(email) = lower('qa.auth.parent.001@example.test');
```

### 4.3 Negative cases

| Case | Lenh/Thao tac | Expected |
|------|---------------|----------|
| Duplicate email | Goi lai `/auth/register/otp/send` hoac `/auth/register` voi email da ton tai | `409 AUTH_EMAIL_EXISTS` |
| Weak password | Register voi password yeu | `400 VALIDATION_FAILED` |
| Missing terms | `termsAccepted=false` | `400 VALIDATION_FAILED` |
| Wrong OTP | `otpCode` sai | `400` hoac error OTP tu service |
| Role injection | Them `"role":"ADMIN"` | `400 AUTH_ROLE_NOT_ALLOWED` |

## 5. LOGIN

### 5.1 Local login thanh cong

```bash
curl -i -X POST "$BASE_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d "{\"identifier\":\"$EMAIL\",\"password\":\"$PASSWORD\",\"deviceId\":\"$DEVICE_ID\"}"
```

Expected:

| Check | Expected |
|-------|----------|
| HTTP | `200` |
| Body | Co `accessToken`, `refreshToken`, `tokenType=Bearer`, `expiresIn` |
| Cookie | Co `accessToken` va `refreshToken` HttpOnly |
| Access token | Claim subject la accountId, co role va permissions |
| Redis | Co refresh token hash, khong co plaintext refresh token |

Luu token de test cac phan sau:

```bash
ACCESS_TOKEN=<copy accessToken>
REFRESH_TOKEN=<copy refreshToken>
```

Redis check:

```bash
docker exec -it ventourkid-redis redis-cli KEYS 'auth:refresh:*'
```

Neu Redis co password:

```bash
docker exec -it ventourkid-redis redis-cli -a "$REDIS_PASSWORD" KEYS 'auth:refresh:*'
```

### 5.2 Sai password

```bash
curl -i -X POST "$BASE_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d "{\"identifier\":\"$EMAIL\",\"password\":\"WrongP@ssw0rd123\",\"deviceId\":\"$DEVICE_ID\"}"
```

Expected: `401 AUTH_BAD_CREDENTIALS`.

### 5.3 Check provider

Google account sau khi tao bang `/auth/google-login` phai co:

```sql
SELECT email, password_hash, auth_provider
FROM accounts
WHERE auth_provider = 'GOOGLE';
```

Expected:

| Case | Expected |
|------|----------|
| Login password vao account `GOOGLE` | `401 AUTH_BAD_CREDENTIALS` |
| Google login vao email da la account `LOCAL` | `409 AUTH_PROVIDER_MISMATCH` |
| Google token co `email_verified=false` | `401 AUTH_PROVIDER_EMAIL_UNVERIFIED` |

### 5.4 Check role/permission

```bash
curl -i -X GET "$BASE_URL/auth/session" \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

Expected:

| Check | Expected |
|-------|----------|
| HTTP | `200` |
| role | Role cua account |
| permissions | Danh sach permission server resolve tu DB |

## 6. REQUEST API

### 6.1 Khong co access token

```bash
curl -i -X GET "$BASE_URL/me/profile"
```

Expected: `401`.

### 6.2 Access token hop le

```bash
curl -i -X GET "$BASE_URL/me/profile" \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

Expected:

| Check | Expected |
|-------|----------|
| HTTP | `200` |
| accountId | Chinh la accountId trong JWT subject |
| ownership | Khong co tham so target accountId nen user chi xem duoc profile cua minh |

### 6.3 Permission deny

Dung token user PARENT goi admin endpoint:

```bash
TARGET_ACCOUNT_ID=<some-account-id>

curl -i -X POST "$BASE_URL/admin/accounts/$TARGET_ACCOUNT_ID/lock" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"reason\":\"manual permission check\"}"
```

Expected: `403`, vi PARENT khong co `ACCOUNT_MANAGE`.

### 6.4 Blacklist deny sau logout

Sau khi logout o muc 8, dung lai `ACCESS_TOKEN` cu de goi:

```bash
curl -i -X GET "$BASE_URL/me/profile" \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

Expected: `401` hoac bi deny, vi token JTI da nam trong Redis blacklist.

### 6.5 Ownership notes

| Endpoint | Ownership behavior |
|----------|--------------------|
| `GET /me/profile` | Lay accountId tu JWT, khong cho chon user khac. |
| `PATCH /me/profile` | Update accountId tu JWT, field allowlist. |
| `POST /privacy/anonymization-requests` | requester va target deu la accountId tu JWT. |
| Domain resources moi | Can them check owner/organization/tour assignment trong service cua domain do. |

## 7. REFRESH

### 7.1 Refresh thanh cong

```bash
curl -i -X POST "$BASE_URL/auth/refresh" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"refreshToken\":\"$REFRESH_TOKEN\"}"
```

Expected:

| Check | Expected |
|-------|----------|
| HTTP | `200` |
| Body | Co access token moi va refresh token moi |
| Redis | Old refresh token status bi revoke; new refresh token hash duoc luu |
| Old access token | Neu gui Authorization, JTI cu duoc blacklist |

Cap nhat bien:

```bash
OLD_REFRESH_TOKEN=$REFRESH_TOKEN
OLD_ACCESS_TOKEN=$ACCESS_TOKEN
ACCESS_TOKEN=<new accessToken>
REFRESH_TOKEN=<new refreshToken>
```

### 7.2 Reuse old refresh token

```bash
curl -i -X POST "$BASE_URL/auth/refresh" \
  -H "Content-Type: application/json" \
  -d "{\"refreshToken\":\"$OLD_REFRESH_TOKEN\"}"
```

Expected:

| Check | Expected |
|-------|----------|
| HTTP | `401` |
| Error | `AUTH_REFRESH_REUSE_DETECTED` |
| Redis | Cac refresh sessions cua account bi revoke/delete theo replay detection |

## 8. LOGOUT

Dang nhap lai neu refresh token da bi revoke o buoc 7.2.

```bash
curl -i -X POST "$BASE_URL/auth/logout" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"refreshToken\":\"$REFRESH_TOKEN\"}"
```

Expected:

| Check | Expected |
|-------|----------|
| HTTP | `200` |
| Access token | JTI duoc them vao `auth:jwt:blacklist:*` trong Redis |
| Refresh token | Key `auth:refresh:token:*` cua refresh token bi xoa |
| Cookie | `Set-Cookie` clear `accessToken` va `refreshToken`, `Max-Age=0` |

Redis blacklist check:

```bash
docker exec -it ventourkid-redis redis-cli KEYS 'auth:jwt:blacklist:*'
```

## 9. Account status checks

Can co admin token co permission `ACCOUNT_MANAGE`.

### 9.1 Lock account

```bash
ADMIN_ACCESS_TOKEN=<admin access token>
TARGET_ACCOUNT_ID=<target account id>

curl -i -X POST "$BASE_URL/admin/accounts/$TARGET_ACCOUNT_ID/lock" \
  -H "Authorization: Bearer $ADMIN_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"reason\":\"manual lock test\"}"
```

Expected:

| Check | Expected |
|-------|----------|
| HTTP | `200` |
| DB | `status=LOCKED` |
| Redis | Refresh sessions cua target bi revoke/delete |
| Old access token | Goi protected API bang token cu cua target bi `403` boi AccountStatusFilter |

### 9.2 Unlock account

```bash
curl -i -X POST "$BASE_URL/admin/accounts/$TARGET_ACCOUNT_ID/unlock" \
  -H "Authorization: Bearer $ADMIN_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"reason\":\"manual unlock test\"}"
```

Expected:

| Check | Expected |
|-------|----------|
| HTTP | `200` |
| DB | `status=ACTIVE` |
| Login target | Duoc login lai neu dung provider/password |

## 10. Quick Redis key map

| Purpose | Key pattern |
|---------|-------------|
| Refresh token session | `auth:refresh:token:{sha256(refreshToken)}` |
| Account refresh index | `auth:refresh:account:{accountId}` |
| Access token blacklist | `auth:jwt:blacklist:{jti}` |
| OTP | Theo `OtpService`, thuong la `auth:otp:*` va cooldown/attempt keys |
| Rate limit | `rate:auth:*` |

## 11. Ghi chu

- Checklist nay la manual test guide, khong phai automated test suite.
- Khong can decode JWT tren client de authorize; server moi la source of truth.
- Refresh token la opaque token, nen "verify refresh token" duoc thuc hien bang hash lookup trong Redis, khong phai JWT signature.
- Neu them API domain moi nhu child, tour, document, media, livestream, service do phai tu check ownership/organization/assignment truoc khi allow.
