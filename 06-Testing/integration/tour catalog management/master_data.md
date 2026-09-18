# Tour Catalog Management — Destination & Activity API (CAT-01 → CAT-06)

## Quick start (token)

| Cách       | File                                                     | Việc cần làm                                                                                                                      |
| ----------- | -------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| Postman     | `login.postman_collection.json` + `environment.json` | Import cả 2 → chọn env**VenTourKids Local — Tour Catalog** → Send **Login (TM)** → token tự lưu `ACCESS_TOKEN` |
| PowerShell  | `login.ps1`                                            | `.\login.ps1` → ghi token vào `environment.json` + `http-client.env.json` + `$env:ACCESS_TOKEN`                            |
| REST Client | `catalog.http`                                         | Chạy`login.ps1` trước, chọn env `local`, rồi Send các request                                                              |

Default base (Docker): `http://localhost:18080`
Local Spring Boot: `.\login.ps1 -BaseUrl "http://localhost:8080"` hoặc sửa `BASE_URL` trong `environment.json`.

Auth header: `Authorization: Bearer <ACCESS_TOKEN>`
Token nằm trong **`response.data.accessToken`** (wrapper `ApiResponse`).

Payload JSON hợp lệ (không dùng `{{...}}` trong file JSON): [`master_data.json`](./master_data.json)

| TC     | Scope                                 | Permission             |
| ------ | ------------------------------------- | ---------------------- |
| CAT-01 | Create Destination                    | `DESTINATION_MANAGE` |
| CAT-02 | Update Destination                    | `DESTINATION_MANAGE` |
| CAT-03 | List Destinations                     | `DESTINATION_VIEW`   |
| CAT-04 | Create Activity linked to Destination | `ACTIVITY_MANAGE`    |
| CAT-05 | Update Activity                       | `ACTIVITY_MANAGE`    |
| CAT-06 | List Activities by Destination        | `ACTIVITY_VIEW`      |

Schema: `destinations` ← `activity_templates.destination_id`

---

## 0. Login

### Full URL

```http
POST http://localhost:18080/api/v1/auth/login
Content-Type: application/json
```

### Request body

```json
{
  "identifier": "tm.seed@seed.vn",
  "password": "123456",
  "deviceId": "integration-test-cat"
}
```

### Expected response

```json
{
  "success": true,
  "message": "Login successfully",
  "data": {
    "accessToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refreshToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "tokenType": "Bearer",
    "expiresIn": 900
  },
  "timestamp": "2026-08-07T00:00:00Z"
}
```

Lưu `data.accessToken` → env `ACCESS_TOKEN` (Postman Tests / `login.ps1` đã làm sẵn).

Accounts (password `123456`): `tm.seed@seed.vn` (TM), `admin.demo@seed.vn` (ADMIN), `sale.seed@seed.vn` (VIEW only).

Import SQL (accounts + roles + profiles): [`seed_accounts_roles.sql`](./seed_accounts_roles.sql)
Prerequisite: API đã boot 1 lần để `RbacBootstrapRunner` tạo `roles`.

### Verify session

```http
GET http://localhost:18080/api/v1/auth/session
Authorization: Bearer {{ACCESS_TOKEN}}
```

---

## Destination endpoints (full URL)

| TC       | Method    | Full URL                                                                    |
| -------- | --------- | --------------------------------------------------------------------------- |
| CAT-01   | `POST`  | `http://localhost:18080/api/v1/destinations`                              |
| CAT-02   | `PATCH` | `http://localhost:18080/api/v1/destinations/{destinationId}`              |
| CAT-03   | `GET`   | `http://localhost:18080/api/v1/destinations?page=0&size=20&status=ACTIVE` |
| detail   | `GET`   | `http://localhost:18080/api/v1/destinations/{destinationId}`              |
| optional | `PATCH` | `http://localhost:18080/api/v1/destinations/{destinationId}/deactivate`   |
| optional | `PATCH` | `http://localhost:18080/api/v1/destinations/{destinationId}/activate`     |

### CAT-01 — Create Destination

```http
POST http://localhost:18080/api/v1/destinations
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json
```

Body (`master_data.json` → `destination.cat01_create`):

```json
{
  "name": "CAT01 Destination Vinpearl Nha Trang",
  "contactFullName": "Nguyen Van A",
  "phone": "0901001001",
  "email": "cat01.destination@seed.vn",
  "address": "Hon Tre Island, Nha Trang, Khanh Hoa",
  "lastUpdatedPrice": 1500000,
  "latitude": 12.2167,
  "longitude": 109.2167
}
```

Expected `201` / success wrapper:

```json
{
  "success": true,
  "message": "...",
  "data": {
    "id": "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee",
    "name": "CAT01 Destination Vinpearl Nha Trang",
    "contactFullName": "Nguyen Van A",
    "phone": "0901001001",
    "email": "cat01.destination@seed.vn",
    "address": "Hon Tre Island, Nha Trang, Khanh Hoa",
    "lastUpdatedPrice": 1500000,
    "latitude": 12.2167,
    "longitude": 109.2167,
    "status": "ACTIVE",
    "createdAt": "2026-08-01T00:00:00Z",
    "updatedAt": "2026-08-01T00:00:00Z"
  },
  "timestamp": "2026-08-01T00:00:00Z"
}
```

Save `data.id` → env `DESTINATION_ID`.

### CAT-02 — Update Destination

```http
PATCH http://localhost:18080/api/v1/destinations/{{DESTINATION_ID}}
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json
```

```json
{
  "name": "CAT01 Destination Vinpearl Nha Trang (Updated)",
  "contactFullName": "Tran Thi B",
  "phone": "0901001002",
  "email": "cat01.destination.updated@seed.vn",
  "address": "Hon Tre Island Gate 2, Nha Trang",
  "lastUpdatedPrice": 1750000,
  "latitude": 12.22,
  "longitude": 109.22
}
```

### CAT-03 — List Destinations

```http
GET http://localhost:18080/api/v1/destinations?page=0&size=20&status=ACTIVE
Authorization: Bearer {{ACCESS_TOKEN}}
```

Assert list contains updated destination id/name.

---

## Activity endpoints (full URL)

| TC       | Method    | Full URL                                                                                  |
| -------- | --------- | ----------------------------------------------------------------------------------------- |
| CAT-04   | `POST`  | `http://localhost:18080/api/v1/activities`                                              |
| CAT-05   | `PATCH` | `http://localhost:18080/api/v1/activities/{activityId}`                                 |
| CAT-06   | `GET`   | `http://localhost:18080/api/v1/destinations/{destinationId}/activities?page=0&size=20`  |
| alt list | `GET`   | `http://localhost:18080/api/v1/activities?page=0&size=20&destinationId={destinationId}` |
| detail   | `GET`   | `http://localhost:18080/api/v1/activities/{activityId}`                                 |

### CAT-04 — Create Activity linked to Destination

Pre: ACTIVE `DESTINATION_ID` từ CAT-01.

```http
POST http://localhost:18080/api/v1/activities
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json
```

Thay `destinationId` bằng UUID thật (không để placeholder trong file JSON import):

```json
{
  "name": "CAT04 Activity Team Building Sand Castle",
  "detail": "Kids build sand castles in teams; 45 minutes; ages 6-12.",
  "destinationId": "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee"
}
```

Expected: `data.destinationId` khớp parent; `data.status` = `ACTIVE`. Save `data.id` → `ACTIVITY_ID`.

### CAT-05 — Update Activity

```http
PATCH http://localhost:18080/api/v1/activities/{{ACTIVITY_ID}}
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json
```

```json
{
  "name": "CAT04 Activity Team Building Sand Castle (Updated)",
  "detail": "Updated: 60 minutes; includes prize ceremony.",
  "destinationId": "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee"
}
```

### CAT-06 — List Activities by Destination

```http
GET http://localhost:18080/api/v1/destinations/{{DESTINATION_ID}}/activities?page=0&size=20
Authorization: Bearer {{ACCESS_TOKEN}}
```

```http
GET http://localhost:18080/api/v1/activities?page=0&size=20&destinationId={{DESTINATION_ID}}
Authorization: Bearer {{ACCESS_TOKEN}}
```

---

## Files in this folder

| File                              | Mục đích                                                    |
| --------------------------------- | -------------------------------------------------------------- |
| `environment.json`              | Postman environment (`BASE_URL`, `ACCESS_TOKEN`, ids)      |
| `login.postman_collection.json` | Click Login → auto`pm.environment.set("ACCESS_TOKEN", ...)` |
| `login.ps1`                     | CLI login → ghi token vào env files                          |
| `http-client.env.json`          | Tạo sau khi chạy`login.ps1` (REST Client)                  |
| `catalog.http`                  | Request CAT-01…06 full URL                                    |
| `master_data.json`              | Payload JSON hợp lệ (parse được)                          |
| `master_data.md`                | Tài liệu này                                                |

### Postman import

1. Import `environment.json` → chọn làm active environment
2. Import `login.postman_collection.json`
3. Send **Login (TM) — save token to environment**
4. Các request catalog dùng header `Authorization: Bearer {{ACCESS_TOKEN}}`

### PowerShell

```powershell
cd "D:\FPT\Summer 2026\SEP_490\su26-sep490_g70\06-Testing\integration\tour catalog management"
.\login.ps1
# optional:
.\login.ps1 -BaseUrl "http://localhost:8080"
.\login.ps1 -Identifier "admin.demo@seed.vn"
```

---

## Run order

1. Login → `ACCESS_TOKEN`
2. CAT-01 Create → `DESTINATION_ID` = `data.id`
3. CAT-02 Update
4. CAT-03 List
5. CAT-04 Create Activity → `ACTIVITY_ID` = `data.id` (body dùng UUID destination thật)
6. CAT-05 Update Activity
7. CAT-06 List by destination

---

## Negative (optional)

| Case                 | Call                                                | Expected                 |
| -------------------- | --------------------------------------------------- | ------------------------ |
| No token             | `POST http://localhost:18080/api/v1/destinations` | `401`                  |
| SALES create         | login`sales.seed@seed.vn` rồi create             | `403`                  |
| Bad destinationId    | create activity UUID random                         | `404` / business error |
| INACTIVE destination | deactivate rồi create activity                     | rejected                 |
