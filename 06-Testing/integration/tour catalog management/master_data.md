# Tour Catalog Management — Master Data & API (CAT-01, CAT-02)

Base URL (local): `http://localhost:8080`  
Auth header: `Authorization: Bearer <accessToken>`

| TC | Scope | Role / permission |
|----|--------|-------------------|
| CAT-01 | CRUD Destination | `TOUR_MANAGER` or `ADMIN` — `DESTINATION_MANAGE` / `DESTINATION_VIEW` |
| CAT-02 | CRUD Activity linked to Destination | `TOUR_MANAGER` or `ADMIN` — `ACTIVITY_MANAGE` / `ACTIVITY_VIEW` |

Schema map:
- Destination → table `destinations` (`destination_name`, `status` ACTIVE/INACTIVE)
- Activity (API) → table `activity_templates` (`destination_id` FK, `status` ACTIVE/INACTIVE)

---

## 0. Pre-condition: Login (Staff / Tour Manager)

Seed account (see `06-Testing/seed_data_example/ACCOUNTS.md`):

```http
POST /api/v1/auth/login
Content-Type: application/json
```

```json
{
  "identifier": "tm.seed@seed.vn",
  "password": "123456",
  "deviceId": "integration-test-cat"
}
```

**Expected:** `200` + `accessToken`. Save:

```json
{
  "accessToken": "{{ACCESS_TOKEN}}",
  "refreshToken": "{{REFRESH_TOKEN}}"
}
```

Alternative staff (same password `123456`):
- `admin.seed@seed.vn` — ADMIN
- `sales.seed@seed.vn` — SALES (VIEW only; **cannot** create/update — use for negative permission checks only)

---

## CAT-01 — [Both] CRUD Destination

### Endpoints

| Step | Method | Path | Permission |
|------|--------|------|------------|
| Create | `POST` | `/api/v1/destinations` | `DESTINATION_MANAGE` |
| List | `GET` | `/api/v1/destinations?page=0&size=20&status=ACTIVE` | `DESTINATION_VIEW` |
| Detail | `GET` | `/api/v1/destinations/{id}` | `DESTINATION_VIEW` |
| Update | `PATCH` | `/api/v1/destinations/{id}` | `DESTINATION_MANAGE` |
| Deactivate (optional) | `PATCH` | `/api/v1/destinations/{id}/deactivate` | `DESTINATION_MANAGE` |
| Activate (optional) | `PATCH` | `/api/v1/destinations/{id}/activate` | `DESTINATION_MANAGE` |

### Pre-conditions

- Staff logged in with catalog manage permission (`TOUR_MANAGER` / `ADMIN`).
- **No destination required** for Create; Update/List use destination created in step 1 (or seed below).

### 1. Create destination

```http
POST /api/v1/destinations
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json
```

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

**Expected:** `201 Created` — data persisted; status `ACTIVE`.

Example response shape:

```json
{
  "id": "{{DESTINATION_ID}}",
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
}
```

Save `id` → `{{DESTINATION_ID}}` for Update / CAT-02.

### 2. Update destination

```http
PATCH /api/v1/destinations/{{DESTINATION_ID}}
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
  "latitude": 12.2200,
  "longitude": 109.2200
}
```

**Expected:** `200 OK` — fields updated; `id` unchanged; status still `ACTIVE` unless deactivated separately.

### 3. List destinations

```http
GET /api/v1/destinations?page=0&size=20&status=ACTIVE
Authorization: Bearer {{ACCESS_TOKEN}}
```

**Expected:** `200 OK` — page contains created/updated destination (`id` = `{{DESTINATION_ID}}`, name after update).

Optional detail check:

```http
GET /api/v1/destinations/{{DESTINATION_ID}}
Authorization: Bearer {{ACCESS_TOKEN}}
```

---

## CAT-02 — [Both] CRUD Activity linked to Destination

### Endpoints

| Step | Method | Path | Permission |
|------|--------|------|------------|
| Create | `POST` | `/api/v1/activities` | `ACTIVITY_MANAGE` |
| List by destination | `GET` | `/api/v1/destinations/{destinationId}/activities?page=0&size=20` | `ACTIVITY_VIEW` |
| List all | `GET` | `/api/v1/activities?page=0&size=20&destinationId={{DESTINATION_ID}}` | `ACTIVITY_VIEW` |
| Detail | `GET` | `/api/v1/activities/{id}` | `ACTIVITY_VIEW` |
| Update | `PATCH` | `/api/v1/activities/{id}` | `ACTIVITY_MANAGE` |
| Deactivate (optional) | `PATCH` | `/api/v1/activities/{id}/deactivate` | `ACTIVITY_MANAGE` |
| Activate (optional) | `PATCH` | `/api/v1/activities/{id}/activate` | `ACTIVITY_MANAGE` |

### Pre-conditions

1. Staff with `ACTIVITY_MANAGE` (same TM/Admin token as CAT-01).
2. **Destination must exist and be `ACTIVE`.**

Use either:
- Destination from CAT-01 (`{{DESTINATION_ID}}`), or
- Seed destination below (`master.destination.cat02`).

### Master destination for CAT-02 (create via API if CAT-01 not run)

```http
POST /api/v1/destinations
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json
```

```json
{
  "name": "CAT02 Master Destination Da Nang Beach",
  "contactFullName": "Le Van C",
  "phone": "0902002002",
  "email": "cat02.destination@seed.vn",
  "address": "My Khe Beach, Da Nang",
  "lastUpdatedPrice": 900000,
  "latitude": 16.0544,
  "longitude": 108.2022
}
```

Save response `id` → `{{DESTINATION_ID}}`.

### 1. Create activity under destination

```http
POST /api/v1/activities
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json
```

```json
{
  "name": "CAT02 Activity Team Building Sand Castle",
  "detail": "Kids build sand castles in teams; 45 minutes; ages 6-12.",
  "destinationId": "{{DESTINATION_ID}}"
}
```

**Expected:** `201 Created` — `destinationId` matches parent; `destinationName` denormalized; status `ACTIVE`.

```json
{
  "id": "{{ACTIVITY_ID}}",
  "name": "CAT02 Activity Team Building Sand Castle",
  "detail": "Kids build sand castles in teams; 45 minutes; ages 6-12.",
  "destinationId": "{{DESTINATION_ID}}",
  "destinationName": "CAT02 Master Destination Da Nang Beach",
  "status": "ACTIVE",
  "createdAt": "2026-08-01T00:00:00Z",
  "updatedAt": "2026-08-01T00:00:00Z"
}
```

### 2. Verify linkage

```http
GET /api/v1/destinations/{{DESTINATION_ID}}/activities?page=0&size=20
Authorization: Bearer {{ACCESS_TOKEN}}
```

**Expected:** `200 OK` — activity appears with `destinationId` = `{{DESTINATION_ID}}`.

Detail:

```http
GET /api/v1/activities/{{ACTIVITY_ID}}
Authorization: Bearer {{ACCESS_TOKEN}}
```

### Optional Update (CRUD completeness)

```http
PATCH /api/v1/activities/{{ACTIVITY_ID}}
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json
```

```json
{
  "name": "CAT02 Activity Team Building Sand Castle (Updated)",
  "detail": "Updated: 60 minutes; includes prize ceremony.",
  "destinationId": "{{DESTINATION_ID}}"
}
```

---

## Master data JSON (copy for Postman / scripts)

File-ready variables:

```json
{
  "baseUrl": "http://localhost:8080",
  "auth": {
    "loginPath": "/api/v1/auth/login",
    "identifier": "tm.seed@seed.vn",
    "password": "123456",
    "deviceId": "integration-test-cat"
  },
  "cat01": {
    "createDestination": {
      "name": "CAT01 Destination Vinpearl Nha Trang",
      "contactFullName": "Nguyen Van A",
      "phone": "0901001001",
      "email": "cat01.destination@seed.vn",
      "address": "Hon Tre Island, Nha Trang, Khanh Hoa",
      "lastUpdatedPrice": 1500000,
      "latitude": 12.2167,
      "longitude": 109.2167
    },
    "updateDestination": {
      "name": "CAT01 Destination Vinpearl Nha Trang (Updated)",
      "contactFullName": "Tran Thi B",
      "phone": "0901001002",
      "email": "cat01.destination.updated@seed.vn",
      "address": "Hon Tre Island Gate 2, Nha Trang",
      "lastUpdatedPrice": 1750000,
      "latitude": 12.2200,
      "longitude": 109.2200
    }
  },
  "cat02": {
    "preconditionDestination": {
      "name": "CAT02 Master Destination Da Nang Beach",
      "contactFullName": "Le Van C",
      "phone": "0902002002",
      "email": "cat02.destination@seed.vn",
      "address": "My Khe Beach, Da Nang",
      "lastUpdatedPrice": 900000,
      "latitude": 16.0544,
      "longitude": 108.2022
    },
    "createActivity": {
      "name": "CAT02 Activity Team Building Sand Castle",
      "detail": "Kids build sand castles in teams; 45 minutes; ages 6-12.",
      "destinationId": "{{DESTINATION_ID}}"
    },
    "updateActivity": {
      "name": "CAT02 Activity Team Building Sand Castle (Updated)",
      "detail": "Updated: 60 minutes; includes prize ceremony.",
      "destinationId": "{{DESTINATION_ID}}"
    }
  }
}
```

---

## Optional SQL seed (DB direct — only if API create unavailable)

UUIDs fixed for repeatable runs. Replace `created_by` / audit columns if your DB requires them differently. Aligns with `scripts/public_structure_only.sql`.

```sql
-- CAT-02 precondition destination (ACTIVE)
INSERT INTO destinations (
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
  'a1111111-1111-4111-8111-111111111101',
  'CAT02 Master Destination Da Nang Beach',
  'Le Van C',
  '0902002002',
  'cat02.destination@seed.vn',
  'My Khe Beach, Da Nang',
  900000,
  16.0544,
  108.2022,
  'ACTIVE',
  NOW(),
  NOW()
)
ON CONFLICT (id) DO NOTHING;

-- Optional sample activity (only if you also want pre-seeded CAT-02 row)
INSERT INTO activity_templates (
  id,
  name,
  detail,
  destination_id,
  status,
  created_at,
  updated_at
) VALUES (
  'b2222222-2222-4222-8222-222222222201',
  'CAT02 Activity Team Building Sand Castle',
  'Kids build sand castles in teams; 45 minutes; ages 6-12.',
  'a1111111-1111-4111-8111-111111111101',
  'ACTIVE',
  NOW(),
  NOW()
)
ON CONFLICT (id) DO NOTHING;
```

After SQL seed, use:

```json
{
  "DESTINATION_ID": "a1111111-1111-4111-8111-111111111101",
  "ACTIVITY_ID": "b2222222-2222-4222-8222-222222222201"
}
```

**Prefer API create** over SQL so validation, status rules, and audit fields stay consistent with app code.

---

## Suggested run order

1. Login → save `ACCESS_TOKEN`
2. **CAT-01:** Create → Update → List (assert persisted fields)
3. Keep `DESTINATION_ID` (or create CAT-02 master destination)
4. **CAT-02:** Create activity with `destinationId` → List by destination → assert linkage
5. (Optional) Update activity / deactivate destination and confirm activity create fails if destination INACTIVE

---

## Negative checks (optional)

| Case | Call | Expected |
|------|------|----------|
| No token | `POST /api/v1/destinations` | `401` |
| SALES create | Login as `sales.seed@seed.vn` then create | `403` |
| Activity without destination | `destinationId` random UUID | `404` / business error |
| Activity on INACTIVE destination | Deactivate destination then create activity | Rejected (destination must be ACTIVE) |
