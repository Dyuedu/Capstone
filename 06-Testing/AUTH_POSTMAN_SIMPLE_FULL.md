# Auth Postman Simple Full Test Document

## 1. Muc tieu

Tai lieu nay dung de test nhanh va day du phan Auth tren Postman:

- Dang ky bang OTP.
- Dang nhap local bang email/phone + password.
- Dang nhap Google.
- Lay session hien tai.
- Refresh token va kiem tra token rotation.
- Logout va kiem tra token bi huy.
- Negative cases co ban.

## 2. Chuan bi

Chay he thong local:

```powershell
docker compose up -d --build
```

Base URL co 2 cach:

| Cach chay | `baseUrl` |
|---|---|
| Qua docker/nginx | `http://localhost:18080` |
| Chay backend truc tiep | `http://localhost:8080` |

Auth endpoint that trong backend la:

```text
{{baseUrl}}/api/v1/auth
```

Neu dung Docker, test nhanh API route:

```powershell
docker compose ps
```

## 3. Postman Environment

Tao environment ten `VentourKids Local Auth`.

| Variable | Initial value | Ghi chu |
|---|---|---|
| `baseUrl` | `http://localhost:18080` | Doi thanh `http://localhost:8080` neu chay backend truc tiep |
| `email` | email test that | Can nhan duoc OTP neu gui qua email |
| `phone` | `+84901234001` | Dung khi test OTP qua phone |
| `password` | `StrongPass123!` | Mat khau hop le |
| `weakPassword` | `123456` | Dung cho negative case |
| `fullName` | `QA Parent 001` | Ten account test |
| `deviceId` | `postman-device-001` | Bat buoc cho login/google login |
| `otpCode` | empty | Dien sau khi nhan OTP |
| `accessToken` | empty | Postman tu set sau login |
| `refreshToken` | empty | Postman tu set sau login |
| `oldRefreshToken` | empty | Postman tu set sau refresh |
| `googleToken` | empty | Google access token lay tu OAuth |
| `parentAccessToken` | empty | Token cua account PARENT dung test deny |
| `adminEmail` | email admin test | Account da duoc gan role ADMIN trong DB |
| `adminPassword` | `StrongPass123!` | Mat khau admin test |
| `adminAccessToken` | empty | Token cua account ADMIN dung test allow |
| `targetAccountId` | empty | Account id bi lock/unlock hoac user can test |
| `anonymizationRequestId` | empty | Request id tao ra tu anonymization request |

Luu y:

- Backend khong tra OTP trong response.
- Lay OTP tu email/SMS that, log provider, hoac kenh dev team dang cau hinh.
- OTP trong Redis la hash, khong doc nguoc duoc code.

## 4. Collection Setup

Tao collection `VentourKids Auth Postman`.

Authorization mac dinh cua collection:

```text
Type: Bearer Token
Token: {{accessToken}}
```

Voi request public nhu register, login, refresh, logout co the set `Authorization: No Auth` hoac de inherit cung duoc vi backend permit public cho cac endpoint nay.

Thu tu folder/request nen tao:

```text
01 Register
  REG-001 Send Register OTP
  REG-002 Register Account
  REG-003 Duplicate Register
  REG-004 Weak Password
  REG-005 Invalid OTP

02 Login
  LOG-001 Local Login
  LOG-002 Wrong Password
  LOG-003 Google Login

03 Session
  SES-001 Get Session
  SES-002 Get Profile
  SES-003 No Token

04 Refresh
  REF-001 Refresh Token
  REF-002 Reuse Old Refresh Token

05 Logout
  OUT-001 Logout
  OUT-002 Session After Logout
  OUT-003 Refresh After Logout

06 Authorization
  AUTHZ-000 Prepare Admin Token
  AUTHZ-001 Permission Claims
  AUTHZ-002 Parent Cannot Lock Account
  AUTHZ-003 Admin Can Lock Account
  AUTHZ-004 Admin Can Unlock Account
  AUTHZ-005 Parent Can Request Anonymization
  AUTHZ-006 Parent Cannot Approve Anonymization
  AUTHZ-007 Admin Can Approve Anonymization
  AUTHZ-008 No Token Cannot Access Protected API
```

## 5. Common Response

Success response:

```json
{
  "success": true,
  "message": "message",
  "data": {},
  "timestamp": "2026-06-27T00:00:00Z"
}
```

Error response:

```json
{
  "success": false,
  "code": "AUTH_BAD_CREDENTIALS",
  "message": "message",
  "status": 401,
  "timestamp": "2026-06-27T00:00:00Z"
}
```

Luu y sau update custom error:

- Cac loi goc `401`, `403`, `500` tra HTTP `200`.
- Status loi goc nam trong field `status`.
- Cac loi validation/business khac nhu `400`, `409`, `429` van giu HTTP status that.

## 6. Test Cases

### REG-001 Send Register OTP

Request:

```text
POST {{baseUrl}}/api/v1/auth/register/otp/send
Content-Type: application/json
```

Body:

```json
{
  "identifier": "{{email}}"
}
```

Expected:

- HTTP `200`.
- `success = true`.
- Message co noi dung gui OTP thanh cong.
- Nhan duoc OTP qua email/SMS.

Tests:

```javascript
pm.test("Status is 200", function () {
  pm.response.to.have.status(200);
});

pm.test("OTP send success", function () {
  const body = pm.response.json();
  pm.expect(body.success).to.eql(true);
  pm.expect(body.message).to.include("OTP");
});
```

Sau khi nhan OTP, set environment:

```text
otpCode=<ma OTP vua nhan>
```

### REG-002 Register Account

Request:

```text
POST {{baseUrl}}/api/v1/auth/register
Content-Type: application/json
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

- HTTP `201`.
- `success = true`.
- Co data account.
- Response khong tra password/passwordHash.

Tests:

```javascript
pm.test("Status is 201", function () {
  pm.response.to.have.status(201);
});

pm.test("Account registered", function () {
  const body = pm.response.json();
  pm.expect(body.success).to.eql(true);
  pm.expect(body.data).to.be.an("object");
  pm.expect(body.data.password).to.be.undefined;
  pm.expect(body.data.passwordHash).to.be.undefined;
});
```

### REG-003 Duplicate Register

Chay lai `REG-002 Register Account` voi cung `email`.

Expected:

- HTTP `400` hoac `409` tuy rule service.
- `success = false`.
- Co `code` loi.

Tests:

```javascript
pm.test("Duplicate register is rejected", function () {
  pm.expect([400, 409]).to.include(pm.response.code);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(false);
  pm.expect(body.code).to.be.a("string");
});
```

### REG-004 Weak Password

Request:

```text
POST {{baseUrl}}/api/v1/auth/register
Content-Type: application/json
```

Body:

```json
{
  "identifier": "{{email}}",
  "fullName": "{{fullName}}",
  "password": "{{weakPassword}}",
  "otpCode": "{{otpCode}}",
  "termsAccepted": true
}
```

Expected:

- HTTP `400`.
- `success = false`.

Tests:

```javascript
pm.test("Weak password is rejected", function () {
  pm.response.to.have.status(400);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(false);
});
```

### REG-005 Invalid OTP

Request giong `REG-002`, nhung body dung OTP sai:

```json
{
  "identifier": "{{email}}",
  "fullName": "{{fullName}}",
  "password": "{{password}}",
  "otpCode": "000000",
  "termsAccepted": true
}
```

Expected:

- HTTP `400`.
- `code = AUTH_OTP_INVALID` hoac `AUTH_OTP_EXPIRED`.

Tests:

```javascript
pm.test("Invalid OTP is rejected", function () {
  pm.expect([400, 429]).to.include(pm.response.code);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(false);
  pm.expect(body.code).to.be.oneOf(["AUTH_OTP_INVALID", "AUTH_OTP_EXPIRED", "AUTH_OTP_LOCKED"]);
});
```

### LOG-001 Local Login

Request:

```text
POST {{baseUrl}}/api/v1/auth/login
Content-Type: application/json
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

- HTTP `200`.
- Tra `accessToken`, `refreshToken`, `tokenType`, `expiresIn`.
- Co cookie `accessToken` va `refreshToken`.

Tests:

```javascript
pm.test("Login success", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(true);
  pm.expect(body.data.accessToken).to.be.a("string").and.not.empty;
  pm.expect(body.data.refreshToken).to.be.a("string").and.not.empty;
  pm.expect(body.data.tokenType).to.eql("Bearer");

  pm.environment.set("accessToken", body.data.accessToken);
  pm.environment.set("refreshToken", body.data.refreshToken);
  pm.environment.set("parentAccessToken", body.data.accessToken);
});

pm.test("Cookies are set", function () {
  const setCookie = pm.response.headers.get("Set-Cookie") || "";
  pm.expect(setCookie).to.include("accessToken=");
  pm.expect(setCookie).to.include("refreshToken=");
});
```

### LOG-002 Wrong Password

Request giong `LOG-001`, nhung password sai:

```json
{
  "identifier": "{{email}}",
  "password": "WrongPass123!",
  "deviceId": "{{deviceId}}"
}
```

Expected:

- HTTP `200`.
- Body `status = 401`.
- `code = AUTH_BAD_CREDENTIALS`.

Tests:

```javascript
pm.test("Wrong password rejected", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(false);
  pm.expect(body.status).to.eql(401);
  pm.expect(body.code).to.eql("AUTH_BAD_CREDENTIALS");
});
```

### LOG-003 Google Login

Request:

```text
POST {{baseUrl}}/api/v1/auth/google-login
Content-Type: application/json
```

Body:

```json
{
  "googleToken": "{{googleToken}}",
  "deviceId": "{{deviceId}}"
}
```

Expected:

- HTTP `200` neu `googleToken` hop le.
- Tra app `accessToken` va `refreshToken`.
- Account Google khong can password local.

Tests:

```javascript
pm.test("Google login success", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(true);
  pm.expect(body.data.accessToken).to.be.a("string").and.not.empty;
  pm.expect(body.data.refreshToken).to.be.a("string").and.not.empty;

  pm.environment.set("accessToken", body.data.accessToken);
  pm.environment.set("refreshToken", body.data.refreshToken);
});
```

Lay `googleToken` bang Postman OAuth 2.0:

```text
Auth URL: https://accounts.google.com/o/oauth2/v2/auth
Access Token URL: https://oauth2.googleapis.com/token
Callback URL: https://oauth.pstmn.io/v1/callback
Scope: openid email profile
```

Trong Google Cloud OAuth client, them redirect URI:

```text
https://oauth.pstmn.io/v1/callback
```

### SES-001 Get Session

Request:

```text
GET {{baseUrl}}/api/v1/auth/session
Authorization: Bearer {{accessToken}}
```

Expected:

- HTTP `200`.
- Co `accountId`, `fullName`, `roles`, `permissions`.

Tests:

```javascript
pm.test("Session returned", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(true);
  pm.expect(body.data.accountId).to.be.a("string");
  pm.expect(body.data.roles).to.be.an("array");
  pm.expect(body.data.permissions).to.be.an("array");

  pm.environment.set("targetAccountId", body.data.accountId);
});
```

### SES-002 Get Profile

Request:

```text
GET {{baseUrl}}/api/v1/me/profile
Authorization: Bearer {{accessToken}}
```

Expected:

- HTTP `200` neu account co permission `PROFILE_READ`.
- HTTP `200` voi body `status = 403` neu thieu permission.

Tests:

```javascript
pm.test("Profile allowed or forbidden by permission", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  if (body.success === false) {
    pm.expect(body.status).to.eql(403);
  }
});
```

### SES-003 No Token

Request:

```text
GET {{baseUrl}}/api/v1/auth/session
Authorization: No Auth
```

Expected:

- HTTP `200`.
- Body `status = 401` hoac `403`.

Tests:

```javascript
pm.test("No token is rejected", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(false);
  pm.expect([401, 403]).to.include(body.status);
});
```

### REF-001 Refresh Token

Request:

```text
POST {{baseUrl}}/api/v1/auth/refresh
Content-Type: application/json
Authorization: Bearer {{accessToken}}
```

Body:

```json
{
  "refreshToken": "{{refreshToken}}"
}
```

Expected:

- HTTP `200`.
- Tra access token moi.
- Tra refresh token moi.
- Refresh token moi khac refresh token cu.

Tests:

```javascript
pm.test("Refresh success and rotates token", function () {
  pm.response.to.have.status(200);
  const oldRefreshToken = pm.environment.get("refreshToken");
  const body = pm.response.json();

  pm.expect(body.success).to.eql(true);
  pm.expect(body.data.accessToken).to.be.a("string").and.not.empty;
  pm.expect(body.data.refreshToken).to.be.a("string").and.not.empty;
  pm.expect(body.data.refreshToken).to.not.eql(oldRefreshToken);

  pm.environment.set("oldRefreshToken", oldRefreshToken);
  pm.environment.set("accessToken", body.data.accessToken);
  pm.environment.set("refreshToken", body.data.refreshToken);
});
```

### REF-002 Reuse Old Refresh Token

Request:

```text
POST {{baseUrl}}/api/v1/auth/refresh
Content-Type: application/json
```

Body:

```json
{
  "refreshToken": "{{oldRefreshToken}}"
}
```

Expected:

- HTTP `200` neu loi goc la `401`, hoac HTTP `409` neu service tra conflict.
- `code = AUTH_REFRESH_REUSE_DETECTED` hoac `AUTH_REFRESH_INVALID`.

Tests:

```javascript
pm.test("Old refresh token cannot be reused", function () {
  pm.expect([200, 409]).to.include(pm.response.code);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(false);
  pm.expect([401, 409]).to.include(body.status);
  pm.expect(body.code).to.be.oneOf(["AUTH_REFRESH_REUSE_DETECTED", "AUTH_REFRESH_INVALID"]);
});
```

### OUT-001 Logout

Request:

```text
POST {{baseUrl}}/api/v1/auth/logout
Content-Type: application/json
Authorization: Bearer {{accessToken}}
```

Body:

```json
{
  "refreshToken": "{{refreshToken}}"
}
```

Expected:

- HTTP `200`.
- Clear cookie `accessToken`, `refreshToken`.
- Refresh token hien tai khong dung lai duoc.

Tests:

```javascript
pm.test("Logout success", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(true);
});

pm.test("Cookies are cleared", function () {
  const setCookie = pm.response.headers.get("Set-Cookie") || "";
  pm.expect(setCookie).to.include("accessToken=");
  pm.expect(setCookie).to.include("refreshToken=");
});
```

### OUT-002 Session After Logout

Request:

```text
GET {{baseUrl}}/api/v1/auth/session
Authorization: Bearer {{accessToken}}
```

Expected:

- HTTP `200`.
- Body `status = 401` hoac `403`.

Tests:

```javascript
pm.test("Session after logout is rejected", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(false);
  pm.expect([401, 403]).to.include(body.status);
});
```

### OUT-003 Refresh After Logout

Request:

```text
POST {{baseUrl}}/api/v1/auth/refresh
Content-Type: application/json
```

Body:

```json
{
  "refreshToken": "{{refreshToken}}"
}
```

Expected:

- HTTP `200`.
- Body `status = 401`.
- `code = AUTH_REFRESH_INVALID`.

Tests:

```javascript
pm.test("Refresh after logout is rejected", function () {
  pm.expect([200, 400]).to.include(pm.response.code);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(false);
  if (pm.response.code === 200) {
    pm.expect(body.status).to.eql(401);
  }
});
```

## 7. Authorization / Permission Tests

### Permission Matrix

| API | Permission can co | PARENT | ADMIN |
|---|---|---|---|
| `GET /api/v1/me/profile` | `PROFILE_READ` | Allow | Allow |
| `PATCH /api/v1/me/profile` | `PROFILE_UPDATE` | Allow | Allow |
| `POST /api/v1/privacy/anonymization-requests` | `DATA_ANONYMIZATION_REQUEST` | Allow | Allow |
| `POST /api/v1/privacy/anonymization-requests/{requestId}/approve` | `DATA_ANONYMIZATION_APPROVE` | Deny | Allow |
| `POST /api/v1/admin/accounts/{accountId}/lock` | `ACCOUNT_MANAGE` | Deny | Allow |
| `POST /api/v1/admin/accounts/{accountId}/unlock` | `ACCOUNT_MANAGE` | Deny | Allow |

Luu y:

- Cac loi `401`, `403`, `500` tra HTTP `200`, body co `success=false` va `status` goc.
- Cac request phan quyen ben duoi can chay sau `LOG-001` va `SES-001` de co `parentAccessToken`, `targetAccountId`.
- De test allow cho ADMIN, can co account admin va login lai sau khi gan role.

### AUTHZ-000 Prepare Admin Token

Neu chua co account admin, tao account qua flow register/login nhu PARENT truoc, sau do gan role ADMIN trong DB.

SQL mau:

```sql
UPDATE accounts
SET role = 'ADMIN'
WHERE lower(email) = lower('<admin email>');

INSERT INTO account_roles (account_id, role_id, assigned_at)
SELECT a.id, r.id, NOW()
FROM accounts a
JOIN roles r ON r.code = 'ADMIN'
WHERE lower(a.email) = lower('<admin email>')
ON CONFLICT (account_id, role_id) DO NOTHING;
```

Sau khi gan role, login admin bang request:

```text
POST {{baseUrl}}/api/v1/auth/login
Content-Type: application/json
```

Body:

```json
{
  "identifier": "{{adminEmail}}",
  "password": "{{adminPassword}}",
  "deviceId": "postman-admin-device"
}
```

Tests:

```javascript
pm.test("Admin login success", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(true);
  pm.expect(body.data.accessToken).to.be.a("string").and.not.empty;
  pm.environment.set("adminAccessToken", body.data.accessToken);
});
```

### AUTHZ-001 Permission Claims

Parent request:

```text
GET {{baseUrl}}/api/v1/auth/session
Authorization: Bearer {{parentAccessToken}}
```

Expected:

- HTTP `200`.
- `permissions` co `PROFILE_READ`, `PROFILE_UPDATE`, `DATA_ANONYMIZATION_REQUEST`.
- `permissions` khong co `ACCOUNT_MANAGE`, `DATA_ANONYMIZATION_APPROVE`.

Tests:

```javascript
pm.test("Parent has expected permissions only", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  const permissions = body.data.permissions || [];

  pm.expect(body.success).to.eql(true);
  pm.expect(permissions).to.include("PROFILE_READ");
  pm.expect(permissions).to.include("PROFILE_UPDATE");
  pm.expect(permissions).to.include("DATA_ANONYMIZATION_REQUEST");
  pm.expect(permissions).to.not.include("ACCOUNT_MANAGE");
  pm.expect(permissions).to.not.include("DATA_ANONYMIZATION_APPROVE");
});
```

Admin request:

```text
GET {{baseUrl}}/api/v1/auth/session
Authorization: Bearer {{adminAccessToken}}
```

Expected:

- HTTP `200`.
- `roles` co `ADMIN`.
- `permissions` co `ACCOUNT_MANAGE`, `DATA_ANONYMIZATION_APPROVE`.

Tests:

```javascript
pm.test("Admin has admin permissions", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  const roles = body.data.roles || [];
  const permissions = body.data.permissions || [];

  pm.expect(body.success).to.eql(true);
  pm.expect(roles).to.include("ADMIN");
  pm.expect(permissions).to.include("ACCOUNT_MANAGE");
  pm.expect(permissions).to.include("DATA_ANONYMIZATION_APPROVE");
});
```

### AUTHZ-002 Parent Cannot Lock Account

Request:

```text
POST {{baseUrl}}/api/v1/admin/accounts/{{targetAccountId}}/lock
Authorization: Bearer {{parentAccessToken}}
Content-Type: application/json
```

Body:

```json
{
  "reason": "Permission test: parent must not lock accounts"
}
```

Expected:

- HTTP `200`.
- `success = false`.
- `status = 403`.
- `code = ACCESS_DENIED`.

Tests:

```javascript
pm.test("Parent cannot lock account", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(false);
  pm.expect(body.status).to.eql(403);
  pm.expect(body.code).to.eql("ACCESS_DENIED");
});
```

### AUTHZ-003 Admin Can Lock Account

Request:

```text
POST {{baseUrl}}/api/v1/admin/accounts/{{targetAccountId}}/lock
Authorization: Bearer {{adminAccessToken}}
Content-Type: application/json
```

Body:

```json
{
  "reason": "Permission test: admin lock account"
}
```

Expected:

- HTTP `200`.
- `success = true`.
- Account status thanh `LOCKED`.

Tests:

```javascript
pm.test("Admin can lock account", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(true);
  pm.expect(body.data.status).to.eql("LOCKED");
});
```

### AUTHZ-004 Admin Can Unlock Account

Request:

```text
POST {{baseUrl}}/api/v1/admin/accounts/{{targetAccountId}}/unlock
Authorization: Bearer {{adminAccessToken}}
Content-Type: application/json
```

Body:

```json
{
  "reason": "Permission test: admin unlock account"
}
```

Expected:

- HTTP `200`.
- `success = true`.
- Account status thanh `ACTIVE`.

Tests:

```javascript
pm.test("Admin can unlock account", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(true);
  pm.expect(body.data.status).to.eql("ACTIVE");
});
```

### AUTHZ-005 Parent Can Request Anonymization

Request:

```text
POST {{baseUrl}}/api/v1/privacy/anonymization-requests
Authorization: Bearer {{parentAccessToken}}
Content-Type: application/json
```

Body:

```json
{
  "reason": "Permission test: parent request anonymization"
}
```

Expected:

- HTTP `200`.
- `success = true`.
- Co request id de admin approve.

Tests:

```javascript
pm.test("Parent can request anonymization", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(true);
  pm.expect(body.data.requestId).to.be.a("string").and.not.empty;
  pm.environment.set("anonymizationRequestId", body.data.requestId);
});
```

### AUTHZ-006 Parent Cannot Approve Anonymization

Request:

```text
POST {{baseUrl}}/api/v1/privacy/anonymization-requests/{{anonymizationRequestId}}/approve
Authorization: Bearer {{parentAccessToken}}
```

Expected:

- HTTP `200`.
- `success = false`.
- `status = 403`.
- `code = ACCESS_DENIED`.

Tests:

```javascript
pm.test("Parent cannot approve anonymization", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(false);
  pm.expect(body.status).to.eql(403);
  pm.expect(body.code).to.eql("ACCESS_DENIED");
});
```

### AUTHZ-007 Admin Can Approve Anonymization

Request:

```text
POST {{baseUrl}}/api/v1/privacy/anonymization-requests/{{anonymizationRequestId}}/approve
Authorization: Bearer {{adminAccessToken}}
```

Expected:

- HTTP `200`.
- `success = true`.
- Request status thanh `COMPLETED`.
- Account cua user duoc anonymized, nen nen chay case nay cuoi cung.

Tests:

```javascript
pm.test("Admin can approve anonymization", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(true);
  pm.expect(body.data.status).to.eql("COMPLETED");
});
```

### AUTHZ-008 No Token Cannot Access Protected API

Request:

```text
GET {{baseUrl}}/api/v1/me/profile
Authorization: No Auth
```

Expected:

- HTTP `200`.
- `success = false`.
- `status = 401` hoac `403`.

Tests:

```javascript
pm.test("Protected API rejects missing token", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(false);
  pm.expect([401, 403]).to.include(body.status);
});
```

## 8. Test Set Summary

| Nhom | Case | Ket qua mong doi |
|---|---|---|
| Baseline | OTP -> Register -> Login -> Session -> Refresh -> Logout | Toan bo flow pass |
| Variation | Login bang email, phone, Google | Cac provider dung rule rieng |
| Edge | OTP sai/het han, weak password, missing field | Bi reject voi `success=false` |
| Advanced | Refresh token rotation, reuse old refresh token, session sau logout | Token cu bi chan |
| Security | No token, wrong password, cookie clear | HTTP `200` voi `success=false`, `status` giu ma loi goc |
| Authorization | PARENT deny admin APIs, ADMIN allow admin APIs, anonymization approve | Dung permission tu JWT claims |

## 9. Evaluation Checklist

| Tieu chi | Dat khi |
|---|---|
| Accuracy | URL dung `/api/v1/auth`, method/body/status dung backend |
| Completeness | Co register, login, Google, session, refresh, logout, negative cases, permission cases |
| Relevance | Chi test Auth/IAM va API lien quan truc tiep |
| Clarity | QA co the tao collection va chay theo thu tu |
| Safety | Khong in password hash, khong reuse token cu, logout clear cookie |

## 10. Quick Run Order

Chay theo thu tu nay de demo nhanh:

1. `REG-001 Send Register OTP`.
2. Dien `otpCode` vao environment.
3. `REG-002 Register Account`.
4. `LOG-001 Local Login`.
5. `SES-001 Get Session`.
6. `SES-002 Get Profile`.
7. `REF-001 Refresh Token`.
8. `REF-002 Reuse Old Refresh Token`.
9. `OUT-001 Logout`.
10. `OUT-002 Session After Logout`.
11. `OUT-003 Refresh After Logout`.
12. Login lai parent de co `parentAccessToken` moi.
13. `AUTHZ-000 Prepare Admin Token`.
14. `AUTHZ-001 Permission Claims`.
15. `AUTHZ-002 Parent Cannot Lock Account`.
16. `AUTHZ-003 Admin Can Lock Account`.
17. `AUTHZ-004 Admin Can Unlock Account`.
18. `AUTHZ-005 Parent Can Request Anonymization`.
19. `AUTHZ-006 Parent Cannot Approve Anonymization`.
20. `AUTHZ-007 Admin Can Approve Anonymization`.
21. `AUTHZ-008 No Token Cannot Access Protected API`.

## 11. Troubleshooting

| Loi | Nguyen nhan thuong gap | Cach xu ly |
|---|---|---|
| `404` | Sai base URL | Dung `{{baseUrl}}/api/v1/auth/...` |
| `AUTH_OTP_RESEND_TOO_SOON` | Gui OTP qua nhanh | Doi het cooldown roi gui lai |
| `AUTH_OTP_EXPIRED` | OTP het han | Gui OTP moi |
| `AUTH_BAD_CREDENTIALS` | Sai password hoac login sai provider | Kiem tra account local/google |
| `AUTH_REFRESH_INVALID` | Refresh token het han/da logout/da rotate | Login lai |
| `ACCESS_DENIED` | Token khong co permission can thiet | Kiem tra `permissions` trong `/auth/session` |
| Admin van bi `ACCESS_DENIED` | Gan role sau khi login hoac thieu `account_roles` | Gan role trong DB roi login lai de JWT co permission moi |
| Cookie khong set tren local | Cookie secure config | Dat `AUTH_COOKIE_SECURE=false` trong `.env` |
| Google redirect error | Chua them Postman callback URI | Them `https://oauth.pstmn.io/v1/callback` vao Google OAuth client |
