# Tour Package API — CAT-07 → CAT-14

Base (Docker): `http://localhost:18080`
Local Spring Boot: `http://localhost:8080`
Auth staff: `Authorization: Bearer <ACCESS_TOKEN>`
Public browse (CAT-11…13): **không cần token**

| TC     | Scope                                        | Actor            | Permission / note                            |
| ------ | -------------------------------------------- | ---------------- | -------------------------------------------- |
| CAT-07 | Create package + itinerary + tags (+ images) | TM / Admin       | `TOURPACKAGE_MANAGE`                       |
| CAT-08 | Publish Tour Package                         | TM / Admin       | `TOURPACKAGE_MANAGE`                       |
| CAT-09 | Deactivate Tour Package                      | TM / Admin       | `TOURPACKAGE_MANAGE`                       |
| CAT-10 | Archive Tour Package                         | TM / Admin       | `TOURPACKAGE_MANAGE`                       |
| CAT-11 | Public list shows published only             | Guest            | no auth (`/api/v1/public/**`)              |
| CAT-12 | Public detail of published package           | Guest            | no auth                                      |
| CAT-13 | Public detail of draft/archived → 404       | Guest            | no auth                                      |
| CAT-14 | Booking uses published package               | Sale / SchoolRep | `BOOKING_MANAGE` / `TOUR_REQUEST_CREATE` |

Schema (`scripts/public_structure_only.sql`):

- `tour_packages` — status: `DRAFT` \| `PUBLISHED` \| `DEACTIVATED` \| `ARCHIVED`
- `tour_package_itinerary_item` — kind `PICKUP`/`DROPOFF` (no activity) \| `NORMAL` (cần `activity_id`)
- `tour_package_images` — FK `document_metadata` (upload qua multipart API)
- `tags` trên package = cột `tour_packages.tags` (text[])

Login helpers: [`login.ps1`](./login.ps1) · Accounts: [`seed_accounts_roles.sql`](./seed_accounts_roles.sql)

---

## Fixed IDs

| Key                      | UUID                                     | Dùng cho                                 |
| ------------------------ | ---------------------------------------- | ----------------------------------------- |
| `DESTINATION_ID`       | `d5555555-5555-4555-8555-555555555501` | Precondition                              |
| `ACTIVITY_ID`          | `d5555555-5555-4555-8555-555555555502` | Itinerary NORMAL                          |
| `PACKAGE_ID`           | `d5555555-5555-4555-8555-555555555503` | Optional SQL draft / lifecycle CAT-07–08 |
| `PACKAGE_PUBLISHED_ID` | `d5555555-5555-4555-8555-555555555504` | CAT-11/12/14 (giữ PUBLISHED)             |
| `PACKAGE_DRAFT_ID`     | `d5555555-5555-4555-8555-555555555505` | CAT-11/13 (ẩn trên public)              |
| TM profile               | `6f07d4d6-0f8b-5744-9a10-a26f5943fca9` | `created_by_staff_profile_id`           |
| SchoolRep profile        | `765cee19-d98b-5163-9aba-1e0365ee2b79` | Booking OFFLINE contact                   |
| Sale profile             | `779eb566-5b81-59d9-b0e1-6a725eb0b951` | (tham chiếu)                             |

---

## Pre-condition SQL

Chạy sau [`seed_accounts_roles.sql`](./seed_accounts_roles.sql) (cần TM profile + school).

```sql
-- ========== CAT-07..14 precondition ==========
-- Destination ACTIVE
INSERT INTO public.destinations (
  id, destination_name, contact_full_name, phone, email, address,
  last_updated_price, latitude, longitude, status, created_at, updated_at
) VALUES (
  'd5555555-5555-4555-8555-555555555501',
  'CAT Package Dest Bao Tang Dan Toc',
  'Nguyen Van Dest',
  '0903003003',
  'cat.package.dest@seed.vn',
  '1 Nguyen Van Huyen, Cau Giay, Ha Noi',
  850000.00,
  21.0409,
  105.7988,
  'ACTIVE',
  NOW(),
  NOW()
)
ON CONFLICT (id) DO UPDATE SET status = 'ACTIVE', updated_at = NOW();

-- Activity ACTIVE linked to destination
INSERT INTO public.activity_templates (
  id, name, detail, destination_id, status, kind, created_at, updated_at
) VALUES (
  'd5555555-5555-4555-8555-555555555502',
  'CAT Package Activity Tham quan bao tang',
  'Tham quan khu trung bay dan toc hoc.',
  'd5555555-5555-4555-8555-555555555501',
  'ACTIVE',
  'NORMAL',
  NOW(),
  NOW()
)
ON CONFLICT (id) DO UPDATE SET
  destination_id = EXCLUDED.destination_id,
  status = 'ACTIVE',
  updated_at = NOW();

-- Optional: DRAFT package for staff create-path skip / lifecycle (CAT-07/08)
-- Prefer creating via API for CAT-07; use this if you only need a row.
INSERT INTO public.tour_packages (
  id, name, target_grade, description, duration_days, min_capacity, max_capacity,
  base_price, status, tags, created_by_staff_profile_id, created_at, updated_at
) VALUES (
  'd5555555-5555-4555-8555-555555555503',
  'CAT07 Package Museum Day Draft',
  'Khoi 4',
  'Goi 1 ngay — draft for lifecycle tests',
  1, 20, 90, 850000.00,
  'DRAFT',
  ARRAY['museum', 'daytrip'],
  '6f07d4d6-0f8b-5744-9a10-a26f5943fca9',
  NOW(), NOW()
)
ON CONFLICT (id) DO UPDATE SET status = 'DRAFT', updated_at = NOW();

INSERT INTO public.tour_package_itinerary_item (
  id, tour_package_id, kind, title, description, activity_id,
  sort_order, day_no, time_of_day, created_at, updated_at
) VALUES
  ('d5555555-5555-4555-8555-5555555555a1', 'd5555555-5555-4555-8555-555555555503',
   'PICKUP', 'Don hoc sinh tai truong', NULL, NULL,
   0, 1, '07:00:00', NOW(), NOW()),
  ('d5555555-5555-4555-8555-5555555555a2', 'd5555555-5555-4555-8555-555555555503',
   'NORMAL', 'Tham quan Bao tang', NULL, 'd5555555-5555-4555-8555-555555555502',
   1, 1, '08:30:00', NOW(), NOW()),
  ('d5555555-5555-4555-8555-5555555555a3', 'd5555555-5555-4555-8555-555555555503',
   'DROPOFF', 'Tra hoc sinh ve truong', NULL, NULL,
   2, 1, '16:00:00', NOW(), NOW())
ON CONFLICT (id) DO NOTHING;

-- Stable PUBLISHED package for CAT-11/12/14 (do NOT archive this one)
INSERT INTO public.tour_packages (
  id, name, target_grade, description, duration_days, min_capacity, max_capacity,
  base_price, status, tags, created_by_staff_profile_id, created_at, updated_at
) VALUES (
  'd5555555-5555-4555-8555-555555555504',
  'CAT14 Package Museum Day Published',
  'Khoi 4',
  'Published package for public browse + booking',
  1, 20, 90, 850000.00,
  'PUBLISHED',
  ARRAY['museum', 'published'],
  '6f07d4d6-0f8b-5744-9a10-a26f5943fca9',
  NOW(), NOW()
)
ON CONFLICT (id) DO UPDATE SET status = 'PUBLISHED', updated_at = NOW();

INSERT INTO public.tour_package_itinerary_item (
  id, tour_package_id, kind, title, description, activity_id,
  sort_order, day_no, time_of_day, created_at, updated_at
) VALUES
  ('d5555555-5555-4555-8555-5555555555b1', 'd5555555-5555-4555-8555-555555555504',
   'PICKUP', 'Don hoc sinh', NULL, NULL, 0, 1, '07:00:00', NOW(), NOW()),
  ('d5555555-5555-4555-8555-5555555555b2', 'd5555555-5555-4555-8555-555555555504',
   'NORMAL', 'Tham quan', NULL, 'd5555555-5555-4555-8555-555555555502', 1, 1, '08:30:00', NOW(), NOW()),
  ('d5555555-5555-4555-8555-5555555555b3', 'd5555555-5555-4555-8555-555555555504',
   'DROPOFF', 'Tra ve truong', NULL, NULL, 2, 1, '16:00:00', NOW(), NOW())
ON CONFLICT (id) DO NOTHING;

-- DRAFT package — must NOT appear on public list (CAT-11/13)
INSERT INTO public.tour_packages (
  id, name, target_grade, description, duration_days, min_capacity, max_capacity,
  base_price, status, tags, created_by_staff_profile_id, created_at, updated_at
) VALUES (
  'd5555555-5555-4555-8555-555555555505',
  'CAT09 Package Hidden Draft',
  'Khoi 4',
  'Draft — hidden from public',
  1, 20, 90, 700000.00,
  'DRAFT',
  ARRAY['draft'],
  '6f07d4d6-0f8b-5744-9a10-a26f5943fca9',
  NOW(), NOW()
)
ON CONFLICT (id) DO UPDATE SET status = 'DRAFT', updated_at = NOW();

-- Verify
SELECT id, name, status, tags FROM public.tour_packages
WHERE id IN (
  'd5555555-5555-4555-8555-555555555503',
  'd5555555-5555-4555-8555-555555555504',
  'd5555555-5555-4555-8555-555555555505'
)
ORDER BY name;
```

Images: nên upload qua API multipart (không seed SQL `document_metadata` trừ khi có file S3 thật).

---

## Endpoints (full URL)

| Step            | Method             | Full URL                                                             |
| --------------- | ------------------ | -------------------------------------------------------------------- |
| Create (JSON)   | `POST`           | `http://localhost:18080/api/v1/tour-packages`                      |
| Create + images | `POST` multipart | `http://localhost:18080/api/v1/tour-packages/with-images`          |
| Detail staff    | `GET`            | `http://localhost:18080/api/v1/tour-packages/{id}`                 |
| List staff      | `GET`            | `http://localhost:18080/api/v1/tour-packages?status=DRAFT`         |
| Add itinerary   | `POST`           | `http://localhost:18080/api/v1/tour-packages/{id}/itinerary-items` |
| List itinerary  | `GET`            | `http://localhost:18080/api/v1/tour-packages/{id}/itinerary-items` |
| Attach tag      | `POST`           | `http://localhost:18080/api/v1/tour-packages/{id}/tags/{tag}`      |
| Upload image    | `POST` multipart | `http://localhost:18080/api/v1/tour-packages/{id}/images`          |
| Publish         | `PATCH`          | `http://localhost:18080/api/v1/tour-packages/{id}/publish`         |
| Deactivate      | `PATCH`          | `http://localhost:18080/api/v1/tour-packages/{id}/deactivate`      |
| Reactivate      | `PATCH`          | `http://localhost:18080/api/v1/tour-packages/{id}/reactivate`      |
| Archive         | `PATCH`          | `http://localhost:18080/api/v1/tour-packages/{id}/archive`         |
| Public list     | `GET`            | `http://localhost:18080/api/v1/public/tour-packages`               |
| Public detail   | `GET`            | `http://localhost:18080/api/v1/public/tour-packages/{id}`          |
| Create booking  | `POST`           | `http://localhost:18080/api/v1/bookings`                           |

---

## CAT-07 — Create Tour Package with itinerary / images / tags

**Pre:** Destination + Activity ACTIVE (SQL trên). Login `tm.seed@seed.vn`.

### 1) Create package + itinerary (1 request)

```http
POST http://localhost:18080/api/v1/tour-packages
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json
```

```json
{
  "name": "CAT07 Package Museum Day",
  "targetGrade": "Khoi 4",
  "description": "Goi tham quan bao tang 1 ngay — itinerary + tags via follow-up",
  "durationDays": 1,
  "minCapacity": 20,
  "maxCapacity": 90,
  "basePrice": 850000,
  "itinerary": [
    {
      "kind": "PICKUP",
      "dayNo": 1,
      "timeOfDay": "07:00:00",
      "title": "Don hoc sinh tai truong",
      "sortOrder": 0
    },
    {
      "kind": "NORMAL",
      "dayNo": 1,
      "timeOfDay": "08:30:00",
      "title": "Tham quan Bao tang",
      "activityId": "d5555555-5555-4555-8555-555555555502",
      "sortOrder": 1
    },
    {
      "kind": "DROPOFF",
      "dayNo": 1,
      "timeOfDay": "16:00:00",
      "title": "Tra hoc sinh ve truong",
      "sortOrder": 2
    }
  ]
}
```

Expected `201` — `data.status` = `DRAFT`, `data.itineraryItemCount` ≥ 3. Save `data.id` → `PACKAGE_ID`.

### 2) Attach tags

```http
POST http://localhost:18080/api/v1/tour-packages/{{PACKAGE_ID}}/tags/museum
Authorization: Bearer {{ACCESS_TOKEN}}
```

```http
POST http://localhost:18080/api/v1/tour-packages/{{PACKAGE_ID}}/tags/daytrip
Authorization: Bearer {{ACCESS_TOKEN}}
```

### 3) Images (optional — multipart)

```http
POST http://localhost:18080/api/v1/tour-packages/{{PACKAGE_ID}}/images
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: multipart/form-data
```

Form fields: `files` (image file), optional `caption`, `isCover=true`.

Hoặc create-with-images:

```http
POST http://localhost:18080/api/v1/tour-packages/with-images
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: multipart/form-data
```

- part `package`: JSON CreateTourPackageRequest (same body as step 1)
- part `images`: file(s)
- query/form `coverIndex`: `0`

### 4) Verify components

```http
GET http://localhost:18080/api/v1/tour-packages/{{PACKAGE_ID}}
Authorization: Bearer {{ACCESS_TOKEN}}
```

```http
GET http://localhost:18080/api/v1/tour-packages/{{PACKAGE_ID}}/itinerary-items
Authorization: Bearer {{ACCESS_TOKEN}}
```

```http
GET http://localhost:18080/api/v1/tour-packages/{{PACKAGE_ID}}/images
Authorization: Bearer {{ACCESS_TOKEN}}
```

Assert: itinerary + tags (+ images nếu đã upload) lưu đúng.

---

## CAT-08 — Publish Tour Package

**Pre:** Package DRAFT (`PACKAGE_ID` từ CAT-07 hoặc SQL `...503`).

```http
PATCH http://localhost:18080/api/v1/tour-packages/{{PACKAGE_ID}}/publish
Authorization: Bearer {{ACCESS_TOKEN}}
```

Expected `200` — `data.status` = `PUBLISHED`.

```http
GET http://localhost:18080/api/v1/public/tour-packages/{{PACKAGE_ID}}
```

---

## CAT-09 — Deactivate Tour Package

**Pre:** Package PUBLISHED từ CAT-08 (lifecycle package — không dùng `...504`).

```http
PATCH http://localhost:18080/api/v1/tour-packages/{{PACKAGE_ID}}/deactivate
Authorization: Bearer {{ACCESS_TOKEN}}
```

Expected `200` — `data.status` = `DEACTIVATED`.

Public detail → `404`. Booking với id này → `404` `PKG_TOURPACKAGE_NOT_FOUND`.

---

## CAT-10 — Archive Tour Package

**Pre:** Package DRAFT / PUBLISHED / DEACTIVATED (lifecycle). **Không archive** `PACKAGE_PUBLISHED_ID` (...504).

```http
PATCH http://localhost:18080/api/v1/tour-packages/{{PACKAGE_ID}}/archive
Authorization: Bearer {{ACCESS_TOKEN}}
```

Expected `200` — `data.status` = `ARCHIVED` (terminal; không publish lại được).

---

## CAT-11 — Public list shows published packages only

**Pre:** Mix PUBLISHED (`...504`) + DRAFT (`...505`). **Không cần login.**

```http
GET http://localhost:18080/api/v1/public/tour-packages
```

```http
GET http://localhost:18080/api/v1/public/tour-packages?tag=published&keyword=Museum
```

Assert: có `...504`; **không** có `...505`.

---

## CAT-12 — Public detail of published package

```http
GET http://localhost:18080/api/v1/public/tour-packages/d5555555-5555-4555-8555-555555555504
```

Expected `200` + itinerary/content.

---

## CAT-13 — Public detail of draft/archived returns 404

```http
GET http://localhost:18080/api/v1/public/tour-packages/d5555555-5555-4555-8555-555555555505
```

Expected `404` (không leak draft). Optionally retry với ARCHIVED id sau CAT-10.

---

## CAT-14 — Booking uses published package

**Pre:** Package `PUBLISHED` (`...504`). Login **Sale** hoặc **SchoolRep** (TM không tạo booking được).

### Login Sale

```http
POST http://localhost:18080/api/v1/auth/login
Content-Type: application/json
```

```json
{
  "identifier": "sale.seed@seed.vn",
  "password": "123456",
  "deviceId": "integration-test-cat-package"
}
```

### Create booking (OFFLINE — sale tạo hộ)

```http
POST http://localhost:18080/api/v1/bookings
Authorization: Bearer {{SALE_ACCESS_TOKEN}}
Content-Type: application/json
```

```json
{
  "channel": "OFFLINE",
  "tourPackageId": "d5555555-5555-4555-8555-555555555504",
  "expectedStudentCount": 40,
  "targetGrade": "Khoi 4",
  "desiredTourDate": "2027-03-15",
  "specialRequirements": "CAT-14 booking with published package",
  "schoolRepresentativeProfileId": "765cee19-d98b-5163-9aba-1e0365ee2b79"
}
```

`desiredTourDate` phải **tương lai** (`@Future`).

Expected `201` — `data.tourPackageId` = `d5555555-5555-4555-8555-555555555504`.

### Negative: booking DEACTIVATED / DRAFT package

Dùng id package không PUBLISHED → `404` `PKG_TOURPACKAGE_NOT_FOUND`.

### Alt: SchoolRep ONLINE

Login `schoolrep.seed@seed.vn`, body:

```json
{
  "channel": "ONLINE",
  "tourPackageId": "d5555555-5555-4555-8555-555555555504",
  "expectedStudentCount": 40,
  "targetGrade": "Khoi 4",
  "desiredTourDate": "2027-03-15",
  "specialRequirements": "CAT-14 school online booking"
}
```

---

## Master JSON

Xem [`tour_package.json`](./tour_package.json).

```json
{
  "baseUrl": "http://localhost:18080",
  "ids": {
    "DESTINATION_ID": "d5555555-5555-4555-8555-555555555501",
    "ACTIVITY_ID": "d5555555-5555-4555-8555-555555555502",
    "PACKAGE_ID": "d5555555-5555-4555-8555-555555555503",
    "PACKAGE_PUBLISHED_ID": "d5555555-5555-4555-8555-555555555504",
    "PACKAGE_DRAFT_ID": "d5555555-5555-4555-8555-555555555505",
    "SCHOOL_REP_PROFILE_ID": "765cee19-d98b-5163-9aba-1e0365ee2b79"
  },
  "cat07_create": {
    "name": "CAT07 Package Museum Day",
    "targetGrade": "Khoi 4",
    "description": "Goi tham quan bao tang 1 ngay — itinerary + tags via follow-up",
    "durationDays": 1,
    "minCapacity": 20,
    "maxCapacity": 90,
    "basePrice": 850000,
    "itinerary": [
      {
        "kind": "PICKUP",
        "dayNo": 1,
        "timeOfDay": "07:00:00",
        "title": "Don hoc sinh tai truong",
        "sortOrder": 0
      },
      {
        "kind": "NORMAL",
        "dayNo": 1,
        "timeOfDay": "08:30:00",
        "title": "Tham quan Bao tang",
        "activityId": "d5555555-5555-4555-8555-555555555502",
        "sortOrder": 1
      },
      {
        "kind": "DROPOFF",
        "dayNo": 1,
        "timeOfDay": "16:00:00",
        "title": "Tra hoc sinh ve truong",
        "sortOrder": 2
      }
    ]
  },
  "cat14_booking_offline": {
    "channel": "OFFLINE",
    "tourPackageId": "d5555555-5555-4555-8555-555555555504",
    "expectedStudentCount": 40,
    "targetGrade": "Khoi 4",
    "desiredTourDate": "2027-03-15",
    "specialRequirements": "CAT-14 booking with published package",
    "schoolRepresentativeProfileId": "765cee19-d98b-5163-9aba-1e0365ee2b79"
  }
}
```

---

## Run order

1. `seed_accounts_roles.sql` + boot API
2. SQL precondition trong file này
3. Login TM → **CAT-07** create (+ tags + images)
4. **CAT-08** publish → **CAT-09** deactivate → **CAT-10** archive (lifecycle package, không đụng `...504`)
5. **CAT-11** public list → **CAT-12** public detail published → **CAT-13** draft 404
6. Login Sale → **CAT-14** create booking với `...504`

---

## Negative (optional)

| Case                        | Expected                          |
| --------------------------- | --------------------------------- |
| Public GET draft id         | `404`                           |
| Booking DEACTIVATED package | `404` PKG_TOURPACKAGE_NOT_FOUND |
| TM create booking           | `403` BKG_ACCESS_DENIED         |
| Archive rồi publish lại   | fail (ARCHIVED terminal)          |
