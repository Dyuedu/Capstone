# Test Phan Quyen API Theo Role Tren Postman

## 1. Muc tieu

Test nhanh role `PARENT` va `ADMIN` co dung quyen API hay khong.

Quy uoc hien tai:

- Loi `401`, `403`, `500` tra HTTP `200`.
- Xem loi that trong body field `status`.

Vi du loi permission:

```json
{
  "success": false,
  "code": "ACCESS_DENIED",
  "message": "You do not have permission to access this resource",
  "status": 403
}
```

## 2. Environment Variables

Tao/cap nhat Postman environment:

| Variable | Value |
|---|---|
| `baseUrl` | `http://localhost:18080` |
| `parentEmail` | email account PARENT |
| `parentPassword` | password account PARENT |
| `adminEmail` | email account ADMIN |
| `adminPassword` | password account ADMIN |
| `deviceId` | `postman-device-001` |
| `parentToken` | empty |
| `adminToken` | empty |
| `targetAccountId` | account id dung de lock/unlock |

Neu chay backend truc tiep, doi:

```text
baseUrl=http://localhost:8080
```

## 3. Chuan bi admin account

Neu chua co account ADMIN, register/login account binh thuong truoc, sau do gan role trong DB:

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

Sau khi gan role, phai login lai de JWT co permission moi.

## 4. Login Lay Token

### 4.1 Login Parent

```text
POST {{baseUrl}}/api/v1/auth/login
Content-Type: application/json
```

Body:

```json
{
  "identifier": "{{parentEmail}}",
  "password": "{{parentPassword}}",
  "deviceId": "{{deviceId}}"
}
```

Tests:

```javascript
pm.test("Parent login success", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(true);
  pm.environment.set("parentToken", body.data.accessToken);
});
```

### 4.2 Login Admin

```text
POST {{baseUrl}}/api/v1/auth/login
Content-Type: application/json
```

Body:

```json
{
  "identifier": "{{adminEmail}}",
  "password": "{{adminPassword}}",
  "deviceId": "{{deviceId}}"
}
```

Tests:

```javascript
pm.test("Admin login success", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(true);
  pm.environment.set("adminToken", body.data.accessToken);
});
```

## 5. Test Role PARENT

### 5.1 Parent xem profile duoc

```text
GET {{baseUrl}}/api/v1/me/profile
Authorization: Bearer {{parentToken}}
```

Expected:

- HTTP `200`.
- `success = true`.

Tests:

```javascript
pm.test("Parent can view own profile", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(true);
  pm.environment.set("targetAccountId", body.data.accountId);
});
```

### 5.2 Parent khong duoc lock account

```text
POST {{baseUrl}}/api/v1/admin/accounts/{{targetAccountId}}/lock
Authorization: Bearer {{parentToken}}
Content-Type: application/json
```

Body:

```json
{
  "reason": "Parent permission test"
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

## 6. Test Role ADMIN

### 6.1 Admin xem permission trong session

```text
GET {{baseUrl}}/api/v1/auth/session
Authorization: Bearer {{adminToken}}
```

Expected:

- HTTP `200`.
- `roles` co `ADMIN`.
- `permissions` co `ACCOUNT_MANAGE`.

Tests:

```javascript
pm.test("Admin has ACCOUNT_MANAGE", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(true);
  pm.expect(body.data.roles).to.include("ADMIN");
  pm.expect(body.data.permissions).to.include("ACCOUNT_MANAGE");
});
```

### 6.2 Admin lock account duoc

```text
POST {{baseUrl}}/api/v1/admin/accounts/{{targetAccountId}}/lock
Authorization: Bearer {{adminToken}}
Content-Type: application/json
```

Body:

```json
{
  "reason": "Admin permission test lock"
}
```

Expected:

- HTTP `200`.
- `success = true`.
- `data.status = LOCKED`.

Tests:

```javascript
pm.test("Admin can lock account", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(true);
  pm.expect(body.data.status).to.eql("LOCKED");
});
```

### 6.3 Admin unlock account duoc

```text
POST {{baseUrl}}/api/v1/admin/accounts/{{targetAccountId}}/unlock
Authorization: Bearer {{adminToken}}
Content-Type: application/json
```

Body:

```json
{
  "reason": "Admin permission test unlock"
}
```

Expected:

- HTTP `200`.
- `success = true`.
- `data.status = ACTIVE`.

Tests:

```javascript
pm.test("Admin can unlock account", function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.success).to.eql(true);
  pm.expect(body.data.status).to.eql("ACTIVE");
});
```

## 7. Thu tu chay nhanh

1. Login Parent.
2. Login Admin.
3. Parent xem profile.
4. Parent khong duoc lock account.
5. Admin xem permission trong session.
6. Admin lock account.
7. Admin unlock account.

