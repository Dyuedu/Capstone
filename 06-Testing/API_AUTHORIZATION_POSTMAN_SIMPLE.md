# API Authorization Test Plan With Postman

## Mục tiêu

Test phân quyền API đơn giản nhất trên Postman theo 3 lớp:

- Không có token: phải bị chặn.
- Token user thường `PARENT`: được dùng API cá nhân, bị chặn API admin.
- Token `ADMIN`: được dùng API admin.

## Căn cứ từ source code

Các rule chính nằm trong `SecurityConfig`:

- Public auth APIs:
  - `POST /api/v1/auth/register/otp/send`
  - `POST /api/v1/auth/register`
  - `POST /api/v1/auth/login`
  - `POST /api/v1/auth/google-login`
  - `POST /api/v1/auth/refresh`
  - `POST /api/v1/auth/logout`
- Admin account APIs:
  - `/api/v1/admin/accounts/**` cần permission `ACCOUNT_MANAGE`.
- Profile APIs:
  - `GET /api/v1/me/profile` cần `PROFILE_READ`.
  - `PATCH /api/v1/me/profile` cần `PROFILE_UPDATE`.
- Privacy anonymization APIs:
  - `POST /api/v1/privacy/anonymization-requests` cần `DATA_ANONYMIZATION_REQUEST`.
  - `POST /api/v1/privacy/anonymization-requests/{requestId}/approve` cần `DATA_ANONYMIZATION_APPROVE`.
- Các request còn lại cần authenticated.

Permission mapping:

- Mọi role authenticated có:
  - `PROFILE_READ`
  - `PROFILE_UPDATE`
  - `DATA_ANONYMIZATION_REQUEST`
- Role `ADMIN` có thêm:
  - `ACCOUNT_MANAGE`
  - `DATA_ANONYMIZATION_APPROVE`

Lưu ý quan trọng: lỗi security hiện trả HTTP status `200`, nhưng body có field `status` là `401` hoặc `403`. Khi viết Postman tests, assert theo `json.status`, không chỉ nhìn HTTP status.

## Postman Environment

Tạo environment hoặc collection variables:

```text
baseUrl = http://localhost:18080
parentIdentifier = email/sdt parent
parentPassword = password
adminIdentifier = email/sdt admin
adminPassword = password
parentToken =
adminToken =
targetAccountId =
```

## Chuẩn bị account test

Cần có:

- 1 account thường, role `PARENT`.
- 1 account admin, role `ADMIN`.

Public register luôn tạo `PARENT`, không cho truyền role. Nếu chưa có admin, promote một account test bằng DB:

```sql
INSERT INTO account_roles (account_id, role_id, assigned_at)
SELECT '{{account_id}}', r.id, NOW()
FROM roles r
WHERE r.code = 'ADMIN'
ON CONFLICT DO NOTHING;
```

Sau khi promote, login lại account admin để JWT mới có permission admin.

## Request 1: Parent Login

```http
POST {{baseUrl}}/api/v1/auth/login
Content-Type: application/json
```

Body:

```json
{
  "identifier": "{{parentIdentifier}}",
  "password": "{{parentPassword}}",
  "deviceId": "postman-parent"
}
```

Tests:

```js
const json = pm.response.json();

pm.collectionVariables.set("parentToken", json.data.accessToken);
pm.expect(json.success).to.eql(true);
```

## Request 2: Parent Session

```http
GET {{baseUrl}}/api/v1/auth/session
Authorization: Bearer {{parentToken}}
```

Tests:

```js
const json = pm.response.json();

pm.collectionVariables.set("targetAccountId", json.data.accountId);

pm.expect(json.success).to.eql(true);
pm.expect(json.data.roles).to.include("PARENT");
pm.expect(json.data.permissions).to.include("PROFILE_READ");
pm.expect(json.data.permissions).to.include("PROFILE_UPDATE");
pm.expect(json.data.permissions).to.include("DATA_ANONYMIZATION_REQUEST");
pm.expect(json.data.permissions).to.not.include("ACCOUNT_MANAGE");
pm.expect(json.data.permissions).to.not.include("DATA_ANONYMIZATION_APPROVE");
```

## Request 3: No Token Must Be Unauthorized

```http
GET {{baseUrl}}/api/v1/me/profile
```

Không gửi `Authorization`.

Tests:

```js
const json = pm.response.json();

pm.expect(json.success).to.eql(false);
pm.expect(json.code).to.eql("AUTH_UNAUTHORIZED");
pm.expect(json.status).to.eql(401);
```

## Request 4: Parent Can Read Own Profile

```http
GET {{baseUrl}}/api/v1/me/profile
Authorization: Bearer {{parentToken}}
```

Tests:

```js
const json = pm.response.json();

pm.expect(json.success).to.eql(true);
pm.expect(json.data.id || json.data.accountId).to.exist;
```

## Request 5: Parent Cannot Use Admin API

```http
POST {{baseUrl}}/api/v1/admin/accounts/{{targetAccountId}}/lock
Authorization: Bearer {{parentToken}}
Content-Type: application/json
```

Body:

```json
{
  "reason": "postman permission test"
}
```

Tests:

```js
const json = pm.response.json();

pm.expect(json.success).to.eql(false);
pm.expect(json.code).to.eql("ACCESS_DENIED");
pm.expect(json.status).to.eql(403);
```

## Request 6: Admin Login

```http
POST {{baseUrl}}/api/v1/auth/login
Content-Type: application/json
```

Body:

```json
{
  "identifier": "{{adminIdentifier}}",
  "password": "{{adminPassword}}",
  "deviceId": "postman-admin"
}
```

Tests:

```js
const json = pm.response.json();

pm.collectionVariables.set("adminToken", json.data.accessToken);
pm.expect(json.success).to.eql(true);
```

## Request 7: Admin Session

```http
GET {{baseUrl}}/api/v1/auth/session
Authorization: Bearer {{adminToken}}
```

Tests:

```js
const json = pm.response.json();

pm.expect(json.success).to.eql(true);
pm.expect(json.data.roles).to.include("ADMIN");
pm.expect(json.data.permissions).to.include("ACCOUNT_MANAGE");
pm.expect(json.data.permissions).to.include("DATA_ANONYMIZATION_APPROVE");
```

## Request 8: Admin Can Lock Account

```http
POST {{baseUrl}}/api/v1/admin/accounts/{{targetAccountId}}/lock
Authorization: Bearer {{adminToken}}
Content-Type: application/json
```

Body:

```json
{
  "reason": "postman permission test"
}
```

Tests:

```js
const json = pm.response.json();

pm.expect(json.success).to.eql(true);
pm.expect(json.data.status).to.eql("LOCKED");
```

## Request 9: Admin Cleanup Unlock Account

```http
POST {{baseUrl}}/api/v1/admin/accounts/{{targetAccountId}}/unlock
Authorization: Bearer {{adminToken}}
Content-Type: application/json
```

Body:

```json
{
  "reason": "postman cleanup"
}
```

Tests:

```js
const json = pm.response.json();

pm.expect(json.success).to.eql(true);
pm.expect(json.data.status).to.eql("ACTIVE");
```

## Kết luận pass/fail

Pass khi:

- Không token gọi protected API trả body `status = 401`.
- Parent gọi profile thành công.
- Parent gọi admin API trả body `status = 403`.
- Admin session có `ACCOUNT_MANAGE`.
- Admin lock/unlock account thành công.

Fail khi:

- Parent có thể gọi admin API thành công.
- Admin không có `ACCOUNT_MANAGE` sau khi login lại.
- Postman chỉ assert HTTP status và bỏ qua `json.status`.
