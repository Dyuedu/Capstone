# Public browse extras API — CAT-15 / CAT-16 / CAT-17

Base (Docker): `http://localhost:18080`
Local Spring Boot: `http://localhost:8080`

| TC     | Scope                                                          | Actor      | Auth                                                        |
| ------ | -------------------------------------------------------------- | ---------- | ----------------------------------------------------------- |
| CAT-15 | Public tour package detail deep content                        | Guest      | **none**                                              |
| CAT-16 | Deactivated package hidden from public immediately             | Guest + TM | Guest none; deactivate cần`TOURPACKAGE_MANAGE`           |
| CAT-17 | Sales analytics package filter still sees own inactive history | Sale       | `BOOKING_VIEW` / `CONTRACT_MANAGE` + `audience=sales` |

Schema:

- Public detail: `tour_packages` (PUBLISHED only) + itinerary + tags + images
- Deactivate: `tour_packages.status` → `DEACTIVATED`
- Analytics: aggregate từ `bookings` theo `tour_package_id` (kể cả khi package đã DEACTIVATED — tên lấy từ `tour_packages` mọi status)

Helpers: [`login.ps1`](./login.ps1) · [`seed_accounts_roles.sql`](./seed_accounts_roles.sql) · [`tour_package.md`](./tour_package.md)

---

## Fixed IDs

| Key                       | UUID                                     | Dùng cho                           |
| ------------------------- | ---------------------------------------- | ----------------------------------- |
| `DESTINATION_ID`        | `e6666666-6666-4666-8666-666666666601` | Precondition                        |
| `ACTIVITY_ID`           | `e6666666-6666-4666-8666-666666666602` | Itinerary NORMAL                    |
| `PACKAGE_PUBLISHED_ID`  | `e6666666-6666-4666-8666-666666666603` | CAT-15 deep detail (giữ PUBLISHED) |
| `PACKAGE_DEACTIVATE_ID` | `e6666666-6666-4666-8666-666666666604` | CAT-16 (publish rồi deactivate)    |
| `PACKAGE_ANALYTICS_ID`  | `e6666666-6666-4666-8666-666666666605` | CAT-17 (booking rồi deactivate)    |
| `BOOKING_ANALYTICS_ID`  | `e6666666-6666-4666-8666-666666666606` | Sale booking history                |
| TM profile                | `6f07d4d6-0f8b-5744-9a10-a26f5943fca9` | package`created_by`               |
| Sale profile              | `779eb566-5b81-59d9-b0e1-6a725eb0b951` | booking owner                       |
| SchoolRep profile         | `765cee19-d98b-5163-9aba-1e0365ee2b79` | booking school party                |
| School                    | `57fa2c8a-be20-5ae9-85ec-e2203d87ef47` | từ seed accounts                   |

---

## Pre-condition SQL

Chạy sau `seed_accounts_roles.sql`. Images thật nên upload multipart (CAT-15); SQL dưới seed itinerary + tags + booking — **không** bắt buộc `tour_package_images`.

```sql
-- ========== CAT-15 / 16 / 17 precondition ==========
INSERT INTO public.destinations (
  id, destination_name, contact_full_name, phone, email, address,
  last_updated_price, latitude, longitude, status, created_at, updated_at
) VALUES (
  'e6666666-6666-4666-8666-666666666601',
  'CAT Public Dest Vinpearl Nha Trang',
  'Tran Van Public',
  '0904004004',
  'cat.public.dest@seed.vn',
  'Hon Tre, Nha Trang',
  1200000.00,
  12.2167,
  109.2167,
  'ACTIVE',
  NOW(),
  NOW()
)
ON CONFLICT (id) DO UPDATE SET status = 'ACTIVE', updated_at = NOW();

INSERT INTO public.activity_templates (
  id, name, detail, destination_id, status, kind, created_at, updated_at
) VALUES (
  'e6666666-6666-4666-8666-666666666602',
  'CAT Public Activity Sand Castle',
  'Team building sand castle — 45 minutes',
  'e6666666-6666-4666-8666-666666666601',
  'ACTIVE',
  'NORMAL',
  NOW(),
  NOW()
)
ON CONFLICT (id) DO UPDATE SET status = 'ACTIVE', destination_id = EXCLUDED.destination_id, updated_at = NOW();

-- CAT-15: PUBLISHED package with itinerary + tags (upload images via API)
INSERT INTO public.tour_packages (
  id, name, target_grade, description, duration_days, min_capacity, max_capacity,
  base_price, status, tags, created_by_staff_profile_id, created_at, updated_at
) VALUES (
  'e6666666-6666-4666-8666-666666666603',
  'CAT15 Public Deep Content Package',
  'Khoi 4',
  'Published package for public deep content checks (itinerary/tags/images)',
  1, 20, 90, 1200000.00,
  'PUBLISHED',
  ARRAY['beach', 'teambuilding', 'published'],
  '6f07d4d6-0f8b-5744-9a10-a26f5943fca9',
  NOW(), NOW()
)
ON CONFLICT (id) DO UPDATE SET
  status = 'PUBLISHED',
  tags = ARRAY['beach', 'teambuilding', 'published'],
  updated_at = NOW();

INSERT INTO public.tour_package_itinerary_item (
  id, tour_package_id, kind, title, description, activity_id,
  sort_order, day_no, time_of_day, created_at, updated_at
) VALUES
  ('e6666666-6666-4666-8666-6666666666a1', 'e6666666-6666-4666-8666-666666666603',
   'PICKUP', 'Don tai truong', NULL, NULL, 0, 1, '07:00:00', NOW(), NOW()),
  ('e6666666-6666-4666-8666-6666666666a2', 'e6666666-6666-4666-8666-666666666603',
   'NORMAL', 'Sand Castle', NULL, 'e6666666-6666-4666-8666-666666666602', 1, 1, '09:00:00', NOW(), NOW()),
  ('e6666666-6666-4666-8666-6666666666a3', 'e6666666-6666-4666-8666-666666666603',
   'DROPOFF', 'Tra ve truong', NULL, NULL, 2, 1, '16:00:00', NOW(), NOW())
ON CONFLICT (id) DO NOTHING;

-- CAT-16: start PUBLISHED (deactivate via API in test)
INSERT INTO public.tour_packages (
  id, name, target_grade, description, duration_days, min_capacity, max_capacity,
  base_price, status, tags, created_by_staff_profile_id, created_at, updated_at
) VALUES (
  'e6666666-6666-4666-8666-666666666604',
  'CAT16 Package To Deactivate',
  'Khoi 4',
  'Will be deactivated then must disappear from public',
  1, 20, 90, 900000.00,
  'PUBLISHED',
  ARRAY['temp', 'deactivate-me'],
  '6f07d4d6-0f8b-5744-9a10-a26f5943fca9',
  NOW(), NOW()
)
ON CONFLICT (id) DO UPDATE SET status = 'PUBLISHED', updated_at = NOW();

INSERT INTO public.tour_package_itinerary_item (
  id, tour_package_id, kind, title, description, activity_id,
  sort_order, day_no, time_of_day, created_at, updated_at
) VALUES
  ('e6666666-6666-4666-8666-6666666666b1', 'e6666666-6666-4666-8666-666666666604',
   'PICKUP', 'Don', NULL, NULL, 0, 1, '07:00:00', NOW(), NOW()),
  ('e6666666-6666-4666-8666-6666666666b2', 'e6666666-6666-4666-8666-666666666604',
   'NORMAL', 'Activity', NULL, 'e6666666-6666-4666-8666-666666666602', 1, 1, '09:00:00', NOW(), NOW()),
  ('e6666666-6666-4666-8666-6666666666b3', 'e6666666-6666-4666-8666-666666666604',
   'DROPOFF', 'Tra', NULL, NULL, 2, 1, '16:00:00', NOW(), NOW())
ON CONFLICT (id) DO NOTHING;

-- CAT-17: package + sale booking (then deactivate package via API)
INSERT INTO public.tour_packages (
  id, name, target_grade, description, duration_days, min_capacity, max_capacity,
  base_price, status, tags, created_by_staff_profile_id, created_at, updated_at
) VALUES (
  'e6666666-6666-4666-8666-666666666605',
  'CAT17 Analytics Inactive History Package',
  'Khoi 4',
  'Has sales booking history; deactivate after seed',
  1, 20, 90, 1100000.00,
  'PUBLISHED',
  ARRAY['analytics', 'sales-history'],
  '6f07d4d6-0f8b-5744-9a10-a26f5943fca9',
  NOW(), NOW()
)
ON CONFLICT (id) DO UPDATE SET status = 'PUBLISHED', updated_at = NOW();

INSERT INTO public.tour_package_itinerary_item (
  id, tour_package_id, kind, title, description, activity_id,
  sort_order, day_no, time_of_day, created_at, updated_at
) VALUES
  ('e6666666-6666-4666-8666-6666666666c1', 'e6666666-6666-4666-8666-666666666605',
   'PICKUP', 'Don', NULL, NULL, 0, 1, '07:00:00', NOW(), NOW()),
  ('e6666666-6666-4666-8666-6666666666c2', 'e6666666-6666-4666-8666-666666666605',
   'NORMAL', 'Activity', NULL, 'e6666666-6666-4666-8666-666666666602', 1, 1, '09:00:00', NOW(), NOW()),
  ('e6666666-6666-4666-8666-6666666666c3', 'e6666666-6666-4666-8666-666666666605',
   'DROPOFF', 'Tra', NULL, NULL, 2, 1, '16:00:00', NOW(), NOW())
ON CONFLICT (id) DO NOTHING;

-- Sale-owned booking in date range (desired_tour_date used by analytics range)
INSERT INTO public.bookings (
  id, status, created_at, updated_at, desired_tour_date, expected_student_count,
  sales_staff_profile_id, school_representative_profile_id, tour_package_id,
  version, academic_year, school_id, channel, target_grade, special_requirements, confirmed_at
) VALUES (
  'e6666666-6666-4666-8666-666666666606',
  'CONFIRMED',
  '2026-07-01 01:00:00+00',
  '2026-07-01 01:00:00+00',
  '2026-07-15',
  40,
  '779eb566-5b81-59d9-b0e1-6a725eb0b951',
  '765cee19-d98b-5163-9aba-1e0365ee2b79',
  'e6666666-6666-4666-8666-666666666605',
  0,
  '2025-2026',
  '57fa2c8a-be20-5ae9-85ec-e2203d87ef47',
  'OFFLINE',
  'Khoi 4',
  'CAT-17 analytics history booking',
  '2026-07-01 02:00:00+00'
)
ON CONFLICT (id) DO UPDATE SET
  status = 'CONFIRMED',
  tour_package_id = EXCLUDED.tour_package_id,
  sales_staff_profile_id = EXCLUDED.sales_staff_profile_id,
  desired_tour_date = EXCLUDED.desired_tour_date,
  updated_at = NOW();

-- Verify
SELECT id, name, status, tags FROM public.tour_packages
WHERE id::text LIKE 'e6666666-6666-4666-8666-%'
ORDER BY name;

SELECT id, status, tour_package_id, sales_staff_profile_id, desired_tour_date
FROM public.bookings
WHERE id = 'e6666666-6666-4666-8666-666666666606';
```

Optional CAT-15 images (sau khi package PUBLISHED):

```http
POST http://localhost:18080/api/v1/tour-packages/e6666666-6666-4666-8666-666666666603/images
Authorization: Bearer {{TM_ACCESS_TOKEN}}
Content-Type: multipart/form-data
```

---

## Endpoints (full URL)

| TC                   | Method    | Full URL                                                                                                        |
| -------------------- | --------- | --------------------------------------------------------------------------------------------------------------- |
| CAT-15               | `GET`   | `http://localhost:18080/api/v1/public/tour-packages/{packageId}`                                              |
| CAT-15 list          | `GET`   | `http://localhost:18080/api/v1/public/tour-packages`                                                          |
| CAT-16 deactivate    | `PATCH` | `http://localhost:18080/api/v1/tour-packages/{packageId}/deactivate`                                          |
| CAT-16 public list   | `GET`   | `http://localhost:18080/api/v1/public/tour-packages`                                                          |
| CAT-16 public detail | `GET`   | `http://localhost:18080/api/v1/public/tour-packages/{packageId}`                                              |
| CAT-17 analytics     | `GET`   | `http://localhost:18080/api/v1/analytics/tour-packages?audience=sales&from=2026-01-01&to=2026-12-31&limit=20` |

---

## CAT-15 — Public tour package detail deep content

**Pre:** Package PUBLISHED `...603` (+ images nếu đã upload). **Không login.**

```http
GET http://localhost:18080/api/v1/public/tour-packages/e6666666-6666-4666-8666-666666666603
```

### Expected `200` (shape)

```json
{
  "success": true,
  "message": "Tour package retrieved successfully",
  "data": {
    "id": "e6666666-6666-4666-8666-666666666603",
    "name": "CAT15 Public Deep Content Package",
    "targetGrade": "Khoi 4",
    "description": "Published package for public deep content checks (itinerary/tags/images)",
    "durationDays": 1,
    "minCapacity": 20,
    "maxCapacity": 90,
    "basePrice": 1200000,
    "images": [],
    "destinationNames": ["CAT Public Dest Vinpearl Nha Trang"],
    "tagNames": ["beach", "teambuilding", "published"],
    "itineraryItems": [
      {
        "dayNo": 1,
        "timeOfDay": "07:00",
        "activityName": null,
        "destinationName": null
      },
      {
        "dayNo": 1,
        "timeOfDay": "09:00",
        "activityName": "CAT Public Activity Sand Castle",
        "destinationName": "CAT Public Dest Vinpearl Nha Trang"
      },
      {
        "dayNo": 1,
        "timeOfDay": "16:00",
        "activityName": null,
        "destinationName": null
      }
    ]
  },
  "timestamp": "2026-08-07T00:00:00Z"
}
```

Assert:

- `tagNames` chứa tags seed
- `itineraryItems` có NORMAL với `activityName` + `destinationName`
- `images` khớp media đã upload (nếu có)

Staff cross-check (có token TM):

```http
GET http://localhost:18080/api/v1/tour-packages/e6666666-6666-4666-8666-666666666603
Authorization: Bearer {{TM_ACCESS_TOKEN}}
```

```http
GET http://localhost:18080/api/v1/tour-packages/e6666666-6666-4666-8666-666666666603/itinerary-items
Authorization: Bearer {{TM_ACCESS_TOKEN}}
```

```http
GET http://localhost:18080/api/v1/tour-packages/e6666666-6666-4666-8666-666666666603/images
Authorization: Bearer {{TM_ACCESS_TOKEN}}
```

---

## CAT-16 — Deactivated package hidden from public immediately

**Pre:** Package `...604` đang PUBLISHED (SQL). Login TM để deactivate.

### 0) Baseline — public còn thấy

```http
GET http://localhost:18080/api/v1/public/tour-packages/e6666666-6666-4666-8666-666666666604
```

Expected `200`.

### 1) Deactivate

```http
PATCH http://localhost:18080/api/v1/tour-packages/e6666666-6666-4666-8666-666666666604/deactivate
Authorization: Bearer {{TM_ACCESS_TOKEN}}
```

Expected `200` — `data.status` = `DEACTIVATED`.

### 2) Refresh public

```http
GET http://localhost:18080/api/v1/public/tour-packages
```

Assert: id `...604` **không** còn trong list.

```http
GET http://localhost:18080/api/v1/public/tour-packages/e6666666-6666-4666-8666-666666666604
```

Expected `404`.

Reset để chạy lại (optional):

```http
PATCH http://localhost:18080/api/v1/tour-packages/e6666666-6666-4666-8666-666666666604/reactivate
Authorization: Bearer {{TM_ACCESS_TOKEN}}
```

---

## CAT-17 — Sales analytics still sees own inactive package history

**Pre:** SQL booking `...606` gắn package `...605`, owned by Sale. Deactivate package rồi gọi analytics.

### 1) Deactivate analytics package

```http
PATCH http://localhost:18080/api/v1/tour-packages/e6666666-6666-4666-8666-666666666605/deactivate
Authorization: Bearer {{TM_ACCESS_TOKEN}}
```

### 2) Login Sale

```http
POST http://localhost:18080/api/v1/auth/login
Content-Type: application/json
```

```json
{
  "identifier": "sale.seed@seed.vn",
  "password": "123456",
  "deviceId": "integration-test-cat-public-extras"
}
```

### 3) Tour package analytics (Sales scope)

```http
GET http://localhost:18080/api/v1/analytics/tour-packages?audience=sales&from=2026-01-01&to=2026-12-31&limit=20
Authorization: Bearer {{SALE_ACCESS_TOKEN}}
```

### Expected `200` (shape)

```json
{
  "success": true,
  "message": "Tour package stats",
  "data": {
    "packages": [
      {
        "tourPackageId": "e6666666-6666-4666-8666-666666666605",
        "packageName": "CAT17 Analytics Inactive History Package",
        "bookingCount": 1,
        "confirmedCount": 1,
        "revenue": 0,
        "averageRating": null,
        "ratingCount": 0
      }
    ]
  },
  "timestamp": "2026-08-07T00:00:00Z"
}
```

Assert:

- Package `...605` **vẫn** xuất hiện dù status DEACTIVATED
- `bookingCount` ≥ 1 (booking của chính Sale)
- Public list **không** còn package này

```http
GET http://localhost:18080/api/v1/public/tour-packages/e6666666-6666-4666-8666-666666666605
```

Expected `404`.

---

## Master JSON

File: [`public_browser_extras.json`](./public_browser_extras.json)

```json
{
  "baseUrl": "http://localhost:18080",
  "ids": {
    "PACKAGE_PUBLISHED_ID": "e6666666-6666-4666-8666-666666666603",
    "PACKAGE_DEACTIVATE_ID": "e6666666-6666-4666-8666-666666666604",
    "PACKAGE_ANALYTICS_ID": "e6666666-6666-4666-8666-666666666605",
    "BOOKING_ANALYTICS_ID": "e6666666-6666-4666-8666-666666666606"
  },
  "endpoints": {
    "publicDetail": "http://localhost:18080/api/v1/public/tour-packages/{packageId}",
    "publicList": "http://localhost:18080/api/v1/public/tour-packages",
    "deactivate": "http://localhost:18080/api/v1/tour-packages/{packageId}/deactivate",
    "reactivate": "http://localhost:18080/api/v1/tour-packages/{packageId}/reactivate",
    "salesTourPackageAnalytics": "http://localhost:18080/api/v1/analytics/tour-packages?audience=sales&from=2026-01-01&to=2026-12-31&limit=20"
  }
}
```

---

## Run order

1. `seed_accounts_roles.sql` + boot API
2. SQL precondition trong file này
3. (Optional) TM upload images cho `...603`
4. **CAT-15** guest GET public detail `...603`
5. **CAT-16** TM deactivate `...604` → guest list/detail 404
6. **CAT-17** TM deactivate `...605` → Sale GET analytics → vẫn thấy package + bookingCount

---

## Negative (optional)

| Case                                | Expected                       |
| ----------------------------------- | ------------------------------ |
| Guest GET DEACTIVATED detail        | `404`                        |
| TM gọi analytics`audience=sales` | `403` (Sales analytics only) |
| Sale gọi`audience=tour_manager`  | `403`                        |
