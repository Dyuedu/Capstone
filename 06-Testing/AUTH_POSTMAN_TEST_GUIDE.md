# Auth Postman Test Guide

## 1. Muc Tieu

Tai lieu nay huong dan test auth workflow tren Postman:

- Register OTP
- Register account
- Local login
- Google login
- Request protected API
- Refresh token
- Logout
- Negative cases

API base:

```text
http://localhost:8080/api
```

## 2. Tao Postman Environment

Tao environment moi ten:

```text
VentourKids Local Auth
```

Them variables:

| Variable | Initial value |
|---|---|
| `baseUrl` | `http://localhost:8080/api` |
| `email` | `qa.auth.parent.001@example.test` |
| `phone` | `+84901234001` |
| `password` | `StrongPass123!` |
| `fullName` | `QA Parent 001` |
| `deviceId` | `postman-device-001` |
| `otpCode` | empty, dien sau khi lay OTP |
| `accessToken` | empty |
| `refreshToken` | empty |
| `newAccessToken` | empty |
| `newRefreshToken` | empty |
| `googleAccessToken` | empty |

## 3. Collection Structure

Tao collection:

```text
VentourKids Auth E2E
```

Tao cac folder/request theo thu tu:

```text
01 Register
  01 Send Register OTP
  02 Register Account
  03 Register Duplicate Email
  04 Register Weak Password

02 Login
  01 Local Login
  02 Wrong Password
  03 Google Login

03 Request API
  01 Get Session
  02 Get Me Profile
  03 Admin Accounts Forbidden

04 Refresh
  01 Refresh Token
  02 Reuse Old Refresh Token

05 Logout
  01 Logout
  02 Session After Logout
  03 Refresh After Logout
```

## 4. Collection Authorization

Set default Authorization cho collection:

```text
Type: Bearer Token
Token: {{accessToken}}
```

Voi cac request public nhu register/login/refresh/logout, co the de `Inherit auth from parent`; backend van chap nhan public endpoint. Neu muon ro rang hon, set `Authorization: No Auth` cho register/login.

## 5. Register Requests

### 5.1 Send Register OTP

Method:

```text
POST {{baseUrl}}/v1/auth/register/otp/send
```

Headers:

```text
Content-Type: application/json
```

Body:

```json
{
  "identifier": "{{email}}"
}
```

Expected:

- Status `200`.
- Message `OTP sent successfully`.
- OTP duoc gui qua email/SMS hoac luu Redis trong moi truong dev.

Tests tab:

```javascript
pm.test("OTP send returns 200", function () {
  pm.response.to.have.status(200);
});

pm.test("Response has success message", function () {
  const body = pm.response.json();
  pm.expect(body.message).to.include("OTP");
});
```

Lay OTP:

- Neu email/SMS da cau hinh: lay tu inbox/SMS.
- Neu test local/dev: doc Redis/log theo cach team dang dung.

Sau khi co OTP, set environment variable:

```text
otpCode=<otp vua nhan>
```

### 5.2 Register Account

Method:

```text
POST {{baseUrl}}/v1/auth/register
```

Body:

```json
{
  "identifier": "{{email}}",
  "fullName": "{{fullName}}",
  "password": "{{password}}",
  "otpCode": "{{otpCode}}",
  "termsAccepted": true
}
```

Expected:

- Status `201`.
- Account has:
  - `email={{email}}`
  - `role=PARENT`
  - `status=ACTIVE`
- Password is not returned.

Tests tab:

```javascript
pm.test("Register returns 201", function () {
  pm.response.to.have.status(201);
});

pm.test("Registered account is active parent", function () {
  const data = pm.response.json().data;
  pm.expect(data.email.toLowerCase()).to.eql(pm.environment.get("email").toLowerCase());
  pm.expect(data.role).to.eql("PARENT");
  pm.expect(data.status).to.eql("ACTIVE");
  pm.expect(data.password).to.be.undefined;
  pm.expect(data.passwordHash).to.be.undefined;
});
```

DB checks:

```sql
SELECT email, password_hash, auth_provider, role, status
FROM accounts
WHERE lower(email) = lower('qa.auth.parent.001@example.test');
```

Expected:

- `password_hash` is BCrypt hash, not plaintext.
- `auth_provider = LOCAL`.
- `role = PARENT`.
- `status = ACTIVE`.

## 6. Login Requests

### 6.1 Local Login

Method:

```text
POST {{baseUrl}}/v1/auth/login
```

Body:

```json
{
  "identifier": "{{email}}",
  "password": "{{password}}",
  "deviceId": "{{deviceId}}"
}
```

Expected:

- Status `200`.
- Body returns `accessToken` and `refreshToken`.
- Response has `Set-Cookie` for `accessToken` and `refreshToken`.
- Redis stores refresh session.

Tests tab:

```javascript
pm.test("Login returns 200", function () {
  pm.response.to.have.status(200);
});

pm.test("Login returns tokens", function () {
  const data = pm.response.json().data;
  pm.expect(data.accessToken).to.be.a("string").and.not.empty;
  pm.expect(data.refreshToken).to.be.a("string").and.not.empty;
  pm.expect(data.tokenType).to.eql("Bearer");

  pm.environment.set("accessToken", data.accessToken);
  pm.environment.set("refreshToken", data.refreshToken);
});

pm.test("Login sets cookies", function () {
  const setCookie = pm.response.headers.get("Set-Cookie") || "";
  pm.expect(setCookie).to.include("accessToken=");
  pm.expect(setCookie).to.include("refreshToken=");
});
```

Redis check:

```bash
docker exec ventourkid-redis-local redis-cli KEYS "auth:refresh:token:*"
docker exec ventourkid-redis-local redis-cli KEYS "auth:refresh:account:*"
```

### 6.2 Wrong Password

Method:

```text
POST {{baseUrl}}/v1/auth/login
```

Body:

```json
{
  "identifier": "{{email}}",
  "password": "WrongPass123!",
  "deviceId": "{{deviceId}}"
}
```

Expected:

- Status `401`.
- Error code `AUTH_BAD_CREDENTIALS`.

Tests tab:

```javascript
pm.test("Wrong password returns 401", function () {
  pm.response.to.have.status(401);
});

pm.test("Error code is AUTH_BAD_CREDENTIALS", function () {
  const body = pm.response.json();
  pm.expect(body.code).to.eql("AUTH_BAD_CREDENTIALS");
});
```

## 7. Google Login In Postman

Backend endpoint expects a Google **access token**:

```text
POST {{baseUrl}}/v1/auth/google-login
```

### 7.1 Get Google Access Token With Postman OAuth Helper

In Postman request, open tab:

```text
Authorization
```

Set:

```text
Type: OAuth 2.0
Grant Type: Authorization Code
Callback URL: https://oauth.pstmn.io/v1/callback
Auth URL: https://accounts.google.com/o/oauth2/v2/auth
Access Token URL: https://oauth2.googleapis.com/token
Client ID: <GOOGLE_CLIENT_ID from root .env>
Client Secret: <client secret if this OAuth client requires it>
Scope: openid email profile https://www.googleapis.com/auth/userinfo.email https://www.googleapis.com/auth/userinfo.profile
Client Authentication: Send as Basic Auth header
```

Google Cloud Console must include this redirect URI:

```text
https://oauth.pstmn.io/v1/callback
```

Sau khi bam `Get New Access Token`, copy access token vao environment:

```text
googleAccessToken=<token>
```

### 7.2 Google Login Request

Method:

```text
POST {{baseUrl}}/v1/auth/google-login
```

Body:

```json
{
  "googleToken": "{{googleAccessToken}}",
  "deviceId": "{{deviceId}}"
}
```

Expected:

- Status `200`.
- Returns app `accessToken` and `refreshToken`.
- New Google account has:
  - `auth_provider=GOOGLE`
  - `password_hash IS NULL`
  - `role=PARENT`
  - `status=ACTIVE`

Tests tab:

```javascript
pm.test("Google login returns 200", function () {
  pm.response.to.have.status(200);
});

pm.test("Google login returns app tokens", function () {
  const data = pm.response.json().data;
  pm.expect(data.accessToken).to.be.a("string").and.not.empty;
  pm.expect(data.refreshToken).to.be.a("string").and.not.empty;
  pm.environment.set("accessToken", data.accessToken);
  pm.environment.set("refreshToken", data.refreshToken);
});
```

Common Google login errors:

| Error | Fix |
|---|---|
| `origin_mismatch` in browser | Add `http://localhost:5173` to Authorized JavaScript origins |
| Postman OAuth redirect error | Add `https://oauth.pstmn.io/v1/callback` to Authorized redirect URIs |
| `invalid_client` | Wrong client ID or deleted OAuth client |
| Backend `500` | Check API log; common cause is Redis not running on `localhost:6379` |

## 8. Request API Tests

### 8.1 Get Session

Method:

```text
GET {{baseUrl}}/v1/auth/session
```

Authorization:

```text
Bearer Token: {{accessToken}}
```

Expected:

- Status `200`.
- Response contains:
  - `accountId`
  - `email` or `phoneNumber`
  - `role`
  - `permissions`

Tests tab:

```javascript
pm.test("Session returns 200", function () {
  pm.response.to.have.status(200);
});

pm.test("Session has role and permissions", function () {
  const data = pm.response.json().data;
  pm.expect(data.accountId).to.be.a("string").and.not.empty;
  pm.expect(data.role).to.be.a("string").and.not.empty;
  pm.expect(data.permissions).to.be.an("array");
});
```

### 8.2 Get Me Profile

Method:

```text
GET {{baseUrl}}/v1/me/profile
```

Expected:

- Status `200` if token has `PROFILE_READ`.
- Status `403` if authenticated but missing `PROFILE_READ`.
- Status `401` if no token.

### 8.3 Admin Accounts Forbidden

Method:

```text
GET {{baseUrl}}/v1/admin/accounts
```

Expected for normal parent:

- Status `403`.

Tests tab:

```javascript
pm.test("Normal user cannot access admin accounts", function () {
  pm.response.to.have.status(403);
});
```

## 9. Refresh Tests

### 9.1 Refresh Token

Method:

```text
POST {{baseUrl}}/v1/auth/refresh
```

Headers:

```text
Authorization: Bearer {{accessToken}}
Content-Type: application/json
```

Body:

```json
{
  "refreshToken": "{{refreshToken}}"
}
```

Expected:

- Status `200`.
- New access token returned.
- New refresh token returned.
- New refresh token is different from old refresh token.
- Old access token gets blacklisted if supplied.
- Old refresh token is rotated/revoked in Redis.

Tests tab:

```javascript
pm.test("Refresh returns 200", function () {
  pm.response.to.have.status(200);
});

pm.test("Refresh rotates token", function () {
  const oldRefreshToken = pm.environment.get("refreshToken");
  const data = pm.response.json().data;

  pm.expect(data.accessToken).to.be.a("string").and.not.empty;
  pm.expect(data.refreshToken).to.be.a("string").and.not.empty;
  pm.expect(data.refreshToken).to.not.eql(oldRefreshToken);

  pm.environment.set("oldRefreshToken", oldRefreshToken);
  pm.environment.set("oldAccessToken", pm.environment.get("accessToken"));
  pm.environment.set("accessToken", data.accessToken);
  pm.environment.set("refreshToken", data.refreshToken);
  pm.environment.set("newAccessToken", data.accessToken);
  pm.environment.set("newRefreshToken", data.refreshToken);
});
```

Redis checks:

```bash
docker exec ventourkid-redis-local redis-cli KEYS "auth:refresh:token:*"
docker exec ventourkid-redis-local redis-cli KEYS "auth:jwt:blacklist:*"
```

### 9.2 Reuse Old Refresh Token

Method:

```text
POST {{baseUrl}}/v1/auth/refresh
```

Body:

```json
{
  "refreshToken": "{{oldRefreshToken}}"
}
```

Expected:

- Status `401`.
- Error code `AUTH_REFRESH_REUSE_DETECTED` or `AUTH_REFRESH_INVALID`, depending on Redis state.

Tests tab:

```javascript
pm.test("Old refresh token cannot be reused", function () {
  pm.expect([401, 403]).to.include(pm.response.code);
});
```

## 10. Logout Tests

### 10.1 Logout

Method:

```text
POST {{baseUrl}}/v1/auth/logout
```

Headers:

```text
Authorization: Bearer {{accessToken}}
Content-Type: application/json
```

Body:

```json
{
  "refreshToken": "{{refreshToken}}"
}
```

Expected:

- Status `200`.
- Access token JTI is blacklisted in Redis.
- Refresh token session is deleted in Redis.
- Cookies are cleared.

Tests tab:

```javascript
pm.test("Logout returns 200", function () {
  pm.response.to.have.status(200);
});

pm.test("Logout clears cookies", function () {
  const setCookie = pm.response.headers.get("Set-Cookie") || "";
  pm.expect(setCookie).to.include("accessToken=");
  pm.expect(setCookie).to.include("refreshToken=");
  pm.expect(setCookie).to.include("Max-Age=0");
});
```

### 10.2 Session After Logout

Method:

```text
GET {{baseUrl}}/v1/auth/session
```

Authorization:

```text
Bearer Token: {{accessToken}}
```

Expected:

- Status `401`.

Tests tab:

```javascript
pm.test("Old access token rejected after logout", function () {
  pm.response.to.have.status(401);
});
```

### 10.3 Refresh After Logout

Method:

```text
POST {{baseUrl}}/v1/auth/refresh
```

Body:

```json
{
  "refreshToken": "{{refreshToken}}"
}
```

Expected:

- Status `401`.
- Error code `AUTH_REFRESH_INVALID`.

## 11. Resource Ownership Test Pattern

Use this pattern for business APIs with owner fields:

1. Login as user A and save `accessTokenA`.
2. Login as user B and save `accessTokenB`.
3. Create or identify a resource owned by user A.
4. Request resource as user A.
5. Request same resource as user B.
6. Request same resource as admin/operator account.

Expected:

| Actor | Expected |
|---|---|
| Owner A | `200` or allowed mutation |
| Non-owner B | `403` or `404` |
| Admin/operator with permission | allowed only when business rule permits |
| No token | `401` |

Important:

- Ownership must be based on token subject, not request body.
- Client must not be able to override owner by sending `accountId`, `parentId`, `schoolId`, etc.

## 12. Quick Run Order

Run in this order:

1. `01 Register / Send Register OTP`
2. Set `otpCode`
3. `01 Register / Register Account`
4. `02 Login / Local Login`
5. `03 Request API / Get Session`
6. `03 Request API / Get Me Profile`
7. `04 Refresh / Refresh Token`
8. `04 Refresh / Reuse Old Refresh Token`
9. `05 Logout / Logout`
10. `05 Logout / Session After Logout`
11. `05 Logout / Refresh After Logout`

## 13. Troubleshooting

| Symptom | Meaning | Fix |
|---|---|---|
| `GET /auth/session` returns `401` before login | No token yet | Expected |
| `POST /auth/google-login` returns `500` | Backend error | Check API log; verify Redis |
| `Unable to connect to Redis` | Redis not exposed to local API | Run Redis on `localhost:6379` |
| `AUTH_BAD_CREDENTIALS` | Wrong password or provider mismatch | Check password and `auth_provider` |
| `403` on protected API | Token valid but permission missing | Check role-permission seed |
| Cookies not set on localhost | Secure cookie config | Set `AUTH_COOKIE_SECURE=false` |
