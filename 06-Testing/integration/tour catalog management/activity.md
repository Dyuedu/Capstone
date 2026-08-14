# Activity API — CAT-04 / CAT-05 / CAT-06

Base (Docker): `http://localhost:18080`
Local Spring Boot: `http://localhost:8080`
Auth: `Authorization: Bearer <ACCESS_TOKEN>`
Token: login TM → `data.accessToken` (xem `login.ps1` / `login.postman_collection.json`)

| TC         | Scope                                 | Method    | Full URL                                                                   | Permission          |
| ---------- | ------------------------------------- | --------- | -------------------------------------------------------------------------- | ------------------- |
| CAT-04     | Create Activity linked to Destination | `POST`  | `http://localhost:18080/api/v1/activities`                               | `ACTIVITY_MANAGE` |
| CAT-05     | Update Activity                       | `PATCH` | `http://localhost:18080/api/v1/activities/{activityId}`                  | `ACTIVITY_MANAGE` |
| CAT-06     | List by Destination                   | `GET`   | `http://localhost:18080/api/v1/destinations/{destinationId}/activities`  | `ACTIVITY_VIEW`   |
| CAT-06 alt | Filter list                           | `GET`   | `http://localhost:18080/api/v1/activities?destinationId={destinationId}` | `ACTIVITY_VIEW`   |
| detail     | Get one                               | `GET`   | `http://localhost:18080/api/v1/activities/{activityId}`                  | `ACTIVITY_VIEW`   |

Schema (`scripts/public_structure_only.sql`):

- API Activity → table `activity_templates` (`destination_id` FK, `status` ACTIVE/INACTIVE, `kind` default NORMAL)
- Parent → table `destinations` (`status` phải **ACTIVE** khi create/update activity)

Staff login: `tm.seed@seed.vn` / `123456` (cần `ACTIVITY_MANAGE` — TOUR_MANAGER / ADMIN).
Accounts SQL: [`seed_accounts_roles.sql`](./seed_accounts_roles.sql)

---

## Fixed IDs (dùng trong SQL + JSON)

| Key                                               | UUID                                     |
| ------------------------------------------------- | ---------------------------------------- |
| `DESTINATION_ID`                                | `c4444444-4444-4444-8444-444444444401` |
| `ACTIVITY_ID` (optional pre-seed cho CAT-05/06) | `c4444444-4444-4444-8444-444444444402` |

---

## Pre-condition SQL — ACTIVE Destination (bắt buộc cho CAT-04+)

Chạy trước khi test Activity (nếu chưa có destination từ CAT-01):

```sql
-- CAT-04/05/06 precondition: ACTIVE destination
INSERT INTO public.destinations (
  id,
  destination_name,
  contact_full_name,
  phone,
  email,
  address,
  last_updated_price,
  latitude,
  longitude,
  status,
  created_at,
  updated_at
) VALUES (
  'c4444444-4444-4444-8444-444444444401',
  'CAT Activity Dest Da Nang Beach',
  'Le Van C',
  '0902002002',
  'cat.activity.dest@seed.vn',
  'My Khe Beach, Da Nang',
  900000.00,
  16.0544,
  108.2022,
  'ACTIVE',
  NOW(),
  NOW()
)
ON CONFLICT (id) DO UPDATE SET
  destination_name = EXCLUDED.destination_name,
  status = 'ACTIVE',
  updated_at = NOW();

-- Verify
SELECT id, destination_name, status
FROM public.destinations
WHERE id = 'c4444444-4444-4444-8444-444444444401';
```

### Optional SQL — pre-seed Activity (chỉ khi muốn bỏ qua CAT-04 create)

```sql
INSERT INTO public.activity_templates (
  id,
  name,
  detail,
  destination_id,
  status,
  kind,
  created_at,
  updated_at
) VALUES (
  'c4444444-4444-4444-8444-444444444402',
  'CAT04 Activity Team Building Sand Castle',
  'Kids build sand castles in teams; 45 minutes; ages 6-12.',
  'c4444444-4444-4444-8444-444444444401',
  'ACTIVE',
  'NORMAL',
  NOW(),
  NOW()
)
ON CONFLICT (id) DO UPDATE SET
  name = EXCLUDED.name,
  detail = EXCLUDED.detail,
  destination_id = EXCLUDED.destination_id,
  status = 'ACTIVE',
  updated_at = NOW();

SELECT id, name, destination_id, status
FROM public.activity_templates
WHERE id = 'c4444444-4444-4444-8444-444444444402';
```

**Khuyến nghị:** CAT-04 tạo qua API; chỉ dùng SQL activity khi debug CAT-05/06.

---

## 0. Login (pre)

```http
POST http://localhost:18080/api/v1/auth/login
Content-Type: application/json
```

```json
{
  "identifier": "tm.seed@seed.vn",
  "password": "123456",
  "deviceId": "integration-test-cat-activity"
}
```

Expected: `success=true`, lấy `data.accessToken` → `ACCESS_TOKEN`.

---

## CAT-04 — Create Activity linked to Destination

**Pre:** Destination ACTIVE (`c4444444-4444-4444-8444-444444444401`) + token TM/Admin.

```http
POST http://localhost:18080/api/v1/activities
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json
```

### Request JSON

```json
{
  "name": "CAT04 Activity Team Building Sand Castle",
  "detail": "Kids build sand castles in teams; 45 minutes; ages 6-12.",
  "destinationId": "c4444444-4444-4444-8444-444444444401"
}
```

### Expected `201`

```json
{
  "success": true,
  "message": "Activity created successfully",
  "data": {
    "id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
    "name": "CAT04 Activity Team Building Sand Castle",
    "detail": "Kids build sand castles in teams; 45 minutes; ages 6-12.",
    "destinationId": "c4444444-4444-4444-8444-444444444401",
    "destinationName": "CAT Activity Dest Da Nang Beach",
    "status": "ACTIVE",
    "createdAt": "2026-08-07T00:00:00Z",
    "updatedAt": "2026-08-07T00:00:00Z"
  },
  "timestamp": "2026-08-07T00:00:00Z"
}
```

Assert:

- `data.status` = `ACTIVE`
- `data.destinationId` = parent id
- `data.destinationName` khớp destination

Lưu `data.id` → `ACTIVITY_ID` (env / Postman).

### Detail check

```http
GET http://localhost:18080/api/v1/activities/{{ACTIVITY_ID}}
Authorization: Bearer {{ACCESS_TOKEN}}
```

---

## CAT-05 — Update Activity

**Pre:** Activity từ CAT-04 (`ACTIVITY_ID`). Giữ nguyên `destinationId`.

```http
PATCH http://localhost:18080/api/v1/activities/{{ACTIVITY_ID}}
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json
```

### Request JSON

```json
{
  "name": "CAT04 Activity Team Building Sand Castle (Updated)",
  "detail": "Updated: 60 minutes; includes prize ceremony.",
  "destinationId": "c4444444-4444-4444-8444-444444444401"
}
```

### Expected `200`

```json
{
  "success": true,
  "message": "Activity updated successfully",
  "data": {
    "id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
    "name": "CAT04 Activity Team Building Sand Castle (Updated)",
    "detail": "Updated: 60 minutes; includes prize ceremony.",
    "destinationId": "c4444444-4444-4444-8444-444444444401",
    "destinationName": "CAT Activity Dest Da Nang Beach",
    "status": "ACTIVE",
    "createdAt": "2026-08-07T00:00:00Z",
    "updatedAt": "2026-08-07T00:00:01Z"
  },
  "timestamp": "2026-08-07T00:00:00Z"
}
```

Assert: name/detail đổi; `destinationId` không đổi; status vẫn `ACTIVE`.

Reopen detail:

```http
GET http://localhost:18080/api/v1/activities/{{ACTIVITY_ID}}
Authorization: Bearer {{ACCESS_TOKEN}}
```

---

## CAT-06 — List Activities by Destination (verify linkage)

**Pre:** Activity đã link destination ACTIVE (sau CAT-04/05).

### 1) List theo path destination

```http
GET http://localhost:18080/api/v1/destinations/c4444444-4444-4444-8444-444444444401/activities
Authorization: Bearer {{ACCESS_TOKEN}}
```

### 2) Filter query

```http
GET http://localhost:18080/api/v1/activities?destinationId=c4444444-4444-4444-8444-444444444401
Authorization: Bearer {{ACCESS_TOKEN}}
```

Optional status filter:

```http
GET http://localhost:18080/api/v1/activities?destinationId=c4444444-4444-4444-8444-444444444401&status=ACTIVE
Authorization: Bearer {{ACCESS_TOKEN}}
```

### Expected `200` (shape)

```json
{
  "success": true,
  "message": "Activities retrieved successfully",
  "data": [
    {
      "id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "name": "CAT04 Activity Team Building Sand Castle (Updated)",
      "detail": "Updated: 60 minutes; includes prize ceremony.",
      "destinationId": "c4444444-4444-4444-8444-444444444401",
      "destinationName": "CAT Activity Dest Da Nang Beach",
      "status": "ACTIVE",
      "createdAt": "2026-08-07T00:00:00Z",
      "updatedAt": "2026-08-07T00:00:01Z"
    }
  ],
  "timestamp": "2026-08-07T00:00:00Z"
}
```

Assert:

- Activity CAT-04/05 có trong list
- Mọi phần tử có `destinationId` = `c4444444-4444-4444-8444-444444444401`
- Không có orphan / sai destination

---

## Master JSON (copy / Postman body)

```json
{
  "baseUrl": "http://localhost:18080",
  "auth": {
    "loginUrl": "http://localhost:18080/api/v1/auth/login",
    "identifier": "tm.seed@seed.vn",
    "password": "123456",
    "deviceId": "integration-test-cat-activity"
  },
  "ids": {
    "DESTINATION_ID": "c4444444-4444-4444-8444-444444444401",
    "ACTIVITY_ID": "c4444444-4444-4444-8444-444444444402"
  },
  "endpoints": {
    "create": "http://localhost:18080/api/v1/activities",
    "update": "http://localhost:18080/api/v1/activities/{activityId}",
    "detail": "http://localhost:18080/api/v1/activities/{activityId}",
    "listByDestination": "http://localhost:18080/api/v1/destinations/{destinationId}/activities",
    "listFilter": "http://localhost:18080/api/v1/activities?destinationId={destinationId}",
    "listFilterActive": "http://localhost:18080/api/v1/activities?destinationId={destinationId}&status=ACTIVE"
  },
  "cat04_create": {
    "name": "CAT04 Activity Team Building Sand Castle",
    "detail": "Kids build sand castles in teams; 45 minutes; ages 6-12.",
    "destinationId": "c4444444-4444-4444-8444-444444444401"
  },
  "cat05_update": {
    "name": "CAT04 Activity Team Building Sand Castle (Updated)",
    "detail": "Updated: 60 minutes; includes prize ceremony.",
    "destinationId": "c4444444-4444-4444-8444-444444444401"
  }
}
```

File JSON tách riêng: [`activity.json`](./activity.json)

---

## Run order

1. (Nếu chưa) `seed_accounts_roles.sql` + boot API
2. SQL **ACTIVE destination** ở trên
3. `.\login.ps1` → `ACCESS_TOKEN`
4. **CAT-04** POST create → save `ACTIVITY_ID`
5. **CAT-05** PATCH update
6. **CAT-06** GET list by destination + filter

---

## Negative (optional)

| Case                 | Call                                                         | Expected                              |
| -------------------- | ------------------------------------------------------------ | ------------------------------------- |
| No token             | `POST http://localhost:18080/api/v1/activities`            | `401`                               |
| Sale create          | login`sale.seed@seed.vn` rồi create                       | `403` (chỉ VIEW)                   |
| Random destinationId | UUID không tồn tại                                        | `404` / business error              |
| Destination INACTIVE | `UPDATE destinations SET status='INACTIVE'...` rồi create | rejected (destination must be ACTIVE) |
