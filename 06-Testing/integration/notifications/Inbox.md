# Notifications Inbox API — NOT-01 → NOT-05

> File nằm theo yêu cầu tại `tour catalog management/`. Domain thực tế: **Notifications / Inbox**.

Base (Docker): `http://localhost:18080`
Local Spring Boot: `http://localhost:8080`
Auth: `Authorization: Bearer <ACCESS_TOKEN>`
Token: `response.data.accessToken` (ApiResponse wrapper)

| TC     | Scope                        | Actor                    | Note                                                  |
| ------ | ---------------------------- | ------------------------ | ----------------------------------------------------- |
| NOT-01 | List + unread count          | Any authenticated        | `GET /notifications`, `GET /unread-count`         |
| NOT-02 | Mark read one / all          | Owner of recipient rows  | `PATCH /{recipientId}/read`, `PATCH /read-all`    |
| NOT-03 | SSE realtime                 | Authenticated SSE client | `GET /notifications/stream` (`text/event-stream`) |
| NOT-04 | Mobile FCM device token sync | Mobile user              | `POST /device-tokens`                               |
| NOT-05 | No cross-parent leak         | Parent A vs Parent B     | Inbox scoped by`account_id`                         |

Schema (`scripts/public_structure_only.sql`):

- `notifications` — type, priority, category, title, body, payload, …
- `notification_recipients` — `account_id`, `read_at`, `notification_id` (**recipientId** = PK dùng khi mark read)
- `device_tokens` — FCM token per `account_id` + `platform` + `device_id`

Accounts: [`seed_accounts_roles.sql`](./seed_accounts_roles.sql) · Login: [`login.ps1`](./login.ps1)

| Role                 | Email                   | Account ID                               |
| -------------------- | ----------------------- | ---------------------------------------- |
| Parent A (tester)    | `parent.me@seed.vn`   | `3ad1820c-b61f-5078-acda-d83a8fc673a6` |
| Parent B (demo)      | `parent.demo@seed.vn` | `77c6a4d3-f714-5411-93d0-c14e937f6837` |
| Admin (demo fan-out) | `admin.demo@seed.vn`  | `dd000000-0000-4000-8000-0000000000ad` |
| TM                   | `tm.seed@seed.vn`     | `584580c1-c732-5c25-9b71-2811062d9916` |

Password tất cả: `123456`

---

## Fixed IDs (SQL seed)

| Key                      | UUID                                     |
| ------------------------ | ---------------------------------------- |
| `NOTIF_PARENT_A`       | `f7777777-7777-4777-8777-777777777701` |
| `NOTIF_PARENT_A_2`     | `f7777777-7777-4777-8777-777777777703` |
| `RECIPIENT_PARENT_A_1` | `f7777777-7777-4777-8777-777777777711` |
| `RECIPIENT_PARENT_A_2` | `f7777777-7777-4777-8777-777777777712` |
| `NOTIF_PARENT_B_ONLY`  | `f7777777-7777-4777-8777-777777777702` |
| `RECIPIENT_PARENT_B`   | `f7777777-7777-4777-8777-777777777721` |

---

## Pre-condition SQL — unread events (NOT-01 / 02 / 05)

**Bắt buộc:** account đã tồn tại trong `accounts` (email dưới đây).
Nếu lỗi FK `account_id` → chạy trước
`06-Testing/integration/tour catalog management/seed_accounts_roles.sql`
(hoặc `06-Testing/seed_data_example/seed_accounts_roles.sql`).

Constraint: `uk_notification_recipient UNIQUE (notification_id, account_id)` → mỗi unread của cùng account = **một** `notifications` row riêng.

SQL dưới **resolve `account_id` theo email** (không hard-code UUID account).

```sql
-- ========== NOT Inbox seed (account_id by email) ==========
DO $$
DECLARE
  parent_a uuid;
  parent_b uuid;
BEGIN
  SELECT id INTO parent_a FROM public.accounts WHERE lower(email) = lower('parent.me@seed.vn');
  SELECT id INTO parent_b FROM public.accounts WHERE lower(email) = lower('parent.demo@seed.vn');

  IF parent_a IS NULL THEN
    RAISE EXCEPTION
      'Missing account parent.me@seed.vn. Run seed_accounts_roles.sql first, then re-run this script.';
  END IF;
  IF parent_b IS NULL THEN
    RAISE EXCEPTION
      'Missing account parent.demo@seed.vn. Run seed_accounts_roles.sql first, then re-run this script.';
  END IF;

  RAISE NOTICE 'Parent A id = %', parent_a;
  RAISE NOTICE 'Parent B id = %', parent_b;
END $$;

-- Parent A unread #1
INSERT INTO public.notifications (
  id, type, priority, category, title, body, reference_id, reference_type, payload, source_event, created_at
) VALUES (
  'f7777777-7777-4777-8777-777777777701',
  'SYSTEM',
  'NORMAL',
  'ACTIVITY',
  'NOT-01 Inbox seed for Parent A',
  'Ban co thong bao moi (Parent A).',
  NULL,
  NULL,
  '{"actionPath":"/notifications","seed":"NOT-01"}'::jsonb,
  'SEED_INBOX',
  NOW()
)
ON CONFLICT (id) DO NOTHING;

-- Parent A unread #2
INSERT INTO public.notifications (
  id, type, priority, category, title, body, reference_id, reference_type, payload, source_event, created_at
) VALUES (
  'f7777777-7777-4777-8777-777777777703',
  'SYSTEM',
  'NORMAL',
  'ACTIVITY',
  'NOT-01 Second unread Parent A',
  'Thong bao thu 2 Parent A.',
  NULL,
  NULL,
  '{"actionPath":"/notifications","seed":"NOT-01-b"}'::jsonb,
  'SEED_INBOX',
  NOW()
)
ON CONFLICT (id) DO NOTHING;

-- Parent B only (NOT-05)
INSERT INTO public.notifications (
  id, type, priority, category, title, body, reference_id, reference_type, payload, source_event, created_at
) VALUES (
  'f7777777-7777-4777-8777-777777777702',
  'INCIDENT_ALERT',
  'HIGH',
  'SAFETY',
  'NOT-05 Incident for Parent B child only',
  'Su co cua con Parent B — Parent A khong duoc thay.',
  NULL,
  'INCIDENT',
  '{"actionPath":"/incidents","seed":"NOT-05","childOwner":"parent.demo"}'::jsonb,
  'SEED_CROSS_PARENT',
  NOW()
)
ON CONFLICT (id) DO NOTHING;

-- Recipients: join accounts by email
INSERT INTO public.notification_recipients (
  id, notification_id, account_id, delivery_status, read_at, delivered_at, created_at
)
SELECT
  'f7777777-7777-4777-8777-777777777711'::uuid,
  'f7777777-7777-4777-8777-777777777701'::uuid,
  a.id,
  'DELIVERED',
  NULL,
  NOW(),
  NOW()
FROM public.accounts a
WHERE lower(a.email) = lower('parent.me@seed.vn')
ON CONFLICT (id) DO UPDATE SET
  account_id = EXCLUDED.account_id,
  notification_id = EXCLUDED.notification_id,
  read_at = NULL,
  delivery_status = 'DELIVERED';

INSERT INTO public.notification_recipients (
  id, notification_id, account_id, delivery_status, read_at, delivered_at, created_at
)
SELECT
  'f7777777-7777-4777-8777-777777777712'::uuid,
  'f7777777-7777-4777-8777-777777777703'::uuid,
  a.id,
  'DELIVERED',
  NULL,
  NOW(),
  NOW() - INTERVAL '1 minute'
FROM public.accounts a
WHERE lower(a.email) = lower('parent.me@seed.vn')
ON CONFLICT (id) DO UPDATE SET
  account_id = EXCLUDED.account_id,
  notification_id = EXCLUDED.notification_id,
  read_at = NULL,
  delivery_status = 'DELIVERED';

INSERT INTO public.notification_recipients (
  id, notification_id, account_id, delivery_status, read_at, delivered_at, created_at
)
SELECT
  'f7777777-7777-4777-8777-777777777721'::uuid,
  'f7777777-7777-4777-8777-777777777702'::uuid,
  a.id,
  'DELIVERED',
  NULL,
  NOW(),
  NOW()
FROM public.accounts a
WHERE lower(a.email) = lower('parent.demo@seed.vn')
ON CONFLICT (id) DO UPDATE SET
  account_id = EXCLUDED.account_id,
  notification_id = EXCLUDED.notification_id,
  read_at = NULL,
  delivery_status = 'DELIVERED';

-- Verify
SELECT nr.id AS recipient_id, n.title, a.email, a.id AS account_id, nr.read_at
FROM public.notification_recipients nr
JOIN public.notifications n ON n.id = nr.notification_id
JOIN public.accounts a ON a.id = nr.account_id
WHERE nr.id::text LIKE 'f7777777-7777-4777-8777-%'
ORDER BY a.email, nr.created_at;
```

### Check accounts trước khi seed

```sql
SELECT id, email, status
FROM public.accounts
WHERE lower(email) IN (
  lower('parent.me@seed.vn'),
  lower('parent.demo@seed.vn')
);
-- Phải trả 2 rows. Nếu 0 rows → chạy seed_accounts_roles.sql
```

---

## Endpoints (full URL)

| TC                | Method     | Full URL                                                                    |
| ----------------- | ---------- | --------------------------------------------------------------------------- |
| NOT-01 list       | `GET`    | `http://localhost:18080/api/v1/notifications?filter=ALL&page=0&size=20`   |
| NOT-01 unread     | `GET`    | `http://localhost:18080/api/v1/notifications/unread-count`                |
| NOT-02 one        | `PATCH`  | `http://localhost:18080/api/v1/notifications/{recipientId}/read`          |
| NOT-02 all        | `PATCH`  | `http://localhost:18080/api/v1/notifications/read-all`                    |
| NOT-03 SSE        | `GET`    | `http://localhost:18080/api/v1/notifications/stream`                      |
| Demo trigger      | `POST`   | `http://localhost:18080/api/v1/notifications/demo`                        |
| NOT-04 register   | `POST`   | `http://localhost:18080/api/v1/notifications/device-tokens`               |
| NOT-04 unregister | `DELETE` | `http://localhost:18080/api/v1/notifications/device-tokens?token={token}` |

`filter`: `ALL` \| `UNREAD` \| `ACTIVITY` \| `SAFETY`

---

## 0. Login Parent A

```http
POST http://localhost:18080/api/v1/auth/login
Content-Type: application/json
```

```json
{
  "identifier": "parent.me@seed.vn",
  "password": "123456",
  "deviceId": "integration-test-not-inbox"
}
```

Save `data.accessToken` → `PARENT_A_TOKEN`.

---

## NOT-01 — List notifications and unread count

**Pre:** SQL seed (Parent A có unread).

```http
GET http://localhost:18080/api/v1/notifications?filter=ALL&page=0&size=20
Authorization: Bearer {{PARENT_A_TOKEN}}
```

```http
GET http://localhost:18080/api/v1/notifications/unread-count
Authorization: Bearer {{PARENT_A_TOKEN}}
```

### Expected list shape

```json
{
  "success": true,
  "message": "Notifications loaded",
  "data": {
    "items": [
      {
        "recipientId": "f7777777-7777-4777-8777-777777777711",
        "notificationId": "f7777777-7777-4777-8777-777777777701",
        "type": "SYSTEM",
        "priority": "NORMAL",
        "category": "ACTIVITY",
        "title": "NOT-01 Inbox seed for Parent A",
        "body": "Ban co thong bao moi (Parent A).",
        "referenceId": null,
        "referenceType": null,
        "payload": {
          "actionPath": "/notifications",
          "seed": "NOT-01"
        },
        "sourceEvent": "SEED_INBOX",
        "read": false,
        "readAt": null,
        "createdAt": "2026-08-07T00:00:00Z"
      }
    ],
    "totalElements": 2,
    "totalPages": 1,
    "page": 0,
    "size": 20,
    "unreadCount": 2
  },
  "timestamp": "2026-08-07T00:00:00Z"
}
```

### Expected unread-count

```json
{
  "success": true,
  "message": "Unread count loaded",
  "data": {
    "unreadCount": 2
  },
  "timestamp": "2026-08-07T00:00:00Z"
}
```

Assert: `data.unreadCount` khớp số item `read=false`; **không** có title `NOT-05 Incident for Parent B`.

---

## NOT-02 — Mark read one / all

**Pre:** Unread > 0 (NOT-01).

### Mark one

```http
PATCH http://localhost:18080/api/v1/notifications/f7777777-7777-4777-8777-777777777711/read
Authorization: Bearer {{PARENT_A_TOKEN}}
```

Expected `200` — `data.read` = `true`, `data.readAt` not null.

```http
GET http://localhost:18080/api/v1/notifications/unread-count
Authorization: Bearer {{PARENT_A_TOKEN}}
```

Assert: unread giảm 1.

### Mark all

```http
PATCH http://localhost:18080/api/v1/notifications/read-all
Authorization: Bearer {{PARENT_A_TOKEN}}
```

Expected:

```json
{
  "success": true,
  "message": "All notifications marked as read",
  "data": {
    "updatedCount": 1
  },
  "timestamp": "2026-08-07T00:00:00Z"
}
```

Unread → `0`.

---

## NOT-03 — SSE receives realtime notification

**Pre:** Authenticated SSE client; `notification.sse.enabled=true` (default).

### 1) Open SSE (giữ connection)

```http
GET http://localhost:18080/api/v1/notifications/stream
Authorization: Bearer {{PARENT_A_TOKEN}}
Accept: text/event-stream
```

Event đầu: `type=CONNECTED` + `unreadCount`.

Event name: `notification` (server: `NotificationRealtimePublisher.EVENT_NAME`).

### 2) Trigger event (cửa sổ/terminal khác)

Self-demo (Parent A gửi cho chính mình — không cần Admin):

```http
POST http://localhost:18080/api/v1/notifications/demo
Authorization: Bearer {{PARENT_A_TOKEN}}
Content-Type: application/json
```

```json
{
  "title": "NOT-03 SSE realtime ping",
  "body": "Demo notification for SSE test",
  "priority": "NORMAL",
  "category": "ACTIVITY",
  "actionPath": "/notifications"
}
```

**Yêu cầu:** `notification.demo.enabled=true` trên server. Nếu tắt → `403 NOT_DEMO_DISABLED` — dùng SQL insert + không có SSE push; hoặc Admin fan-out:

```json
{
  "title": "NOT-03 Admin fan-out",
  "body": "Admin demo to Parent A",
  "priority": "HIGH",
  "category": "SYSTEM",
  "actionPath": "/notifications",
  "accountIds": ["3ad1820c-b61f-5078-acda-d83a8fc673a6"]
}
```

(Login `admin.demo@seed.vn` — chỉ ADMIN được set `accountIds`.)

### Assert SSE

Nhận event gần realtime:

```json
{
  "type": "NOTIFICATION_CREATED",
  "notification": {
    "recipientId": "...",
    "title": "NOT-03 SSE realtime ping",
    "read": false
  },
  "unreadCount": 1
}
```

curl ví dụ:

```bash
curl -N -H "Authorization: Bearer $PARENT_A_TOKEN" \
  -H "Accept: text/event-stream" \
  "http://localhost:18080/api/v1/notifications/stream"
```

---

## NOT-04 — Mobile FCM device token sync

**Pre:** Login mobile account (Parent A hoặc Guide). Firebase optional cho push smoke.

```http
POST http://localhost:18080/api/v1/notifications/device-tokens
Authorization: Bearer {{PARENT_A_TOKEN}}
Content-Type: application/json
```

```json
{
  "token": "fcm-test-token-NOT04-parent-me-001",
  "platform": "ANDROID",
  "deviceId": "integration-android-emulator-01"
}
```

Expected:

```json
{
  "success": true,
  "message": "Device token registered",
  "data": {
    "id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
    "platform": "ANDROID"
  },
  "timestamp": "2026-08-07T00:00:00Z"
}
```

### Verify SQL

```sql
SELECT id, account_id, platform, device_id, left(token, 40) AS token_prefix, updated_at
FROM public.device_tokens
WHERE account_id = '3ad1820c-b61f-5078-acda-d83a8fc673a6'
ORDER BY updated_at DESC;
```

### Unregister

```http
DELETE http://localhost:18080/api/v1/notifications/device-tokens?token=fcm-test-token-NOT04-parent-me-001
Authorization: Bearer {{PARENT_A_TOKEN}}
```

Push smoke: chỉ khi Firebase/FCM đã cấu hình trên BE — gọi flow tạo notification thật và kiểm tra device nhận push (ngoài scope API assert token stored).

---

## NOT-05 — No cross-parent notification leak

**Pre:** SQL `NOTIF_PARENT_B_ONLY` chỉ gắn Parent B.

### Parent A inbox

```http
GET http://localhost:18080/api/v1/notifications?filter=ALL&page=0&size=50
Authorization: Bearer {{PARENT_A_TOKEN}}
```

Assert: **không** có `notificationId` = `f7777777-7777-4777-8777-777777777702` / title chứa `Parent B`.

### Parent B inbox (control)

```http
POST http://localhost:18080/api/v1/auth/login
Content-Type: application/json
```

```json
{
  "identifier": "parent.demo@seed.vn",
  "password": "123456",
  "deviceId": "integration-test-not-parent-b"
}
```

```http
GET http://localhost:18080/api/v1/notifications?filter=ALL&page=0&size=50
Authorization: Bearer {{PARENT_B_TOKEN}}
```

Assert: **có** notification `...702`.

### Mark-read leak check

```http
PATCH http://localhost:18080/api/v1/notifications/f7777777-7777-4777-8777-777777777721/read
Authorization: Bearer {{PARENT_A_TOKEN}}
```

Expected `404` `NOT_RECIPIENT_NOT_FOUND` (recipient thuộc Parent B).

---

## Master JSON

Xem [`Inbox.json`](./Inbox.json).

```json
{
  "baseUrl": "http://localhost:18080",
  "ids": {
    "PARENT_A_ACCOUNT_ID": "3ad1820c-b61f-5078-acda-d83a8fc673a6",
    "PARENT_B_ACCOUNT_ID": "77c6a4d3-f714-5411-93d0-c14e937f6837",
    "RECIPIENT_PARENT_A_1": "f7777777-7777-4777-8777-777777777711",
    "NOTIF_PARENT_B_ONLY": "f7777777-7777-4777-8777-777777777702"
  },
  "endpoints": {
    "list": "http://localhost:18080/api/v1/notifications?filter=ALL&page=0&size=20",
    "unreadCount": "http://localhost:18080/api/v1/notifications/unread-count",
    "markRead": "http://localhost:18080/api/v1/notifications/{recipientId}/read",
    "markAllRead": "http://localhost:18080/api/v1/notifications/read-all",
    "stream": "http://localhost:18080/api/v1/notifications/stream",
    "demo": "http://localhost:18080/api/v1/notifications/demo",
    "registerDeviceToken": "http://localhost:18080/api/v1/notifications/device-tokens"
  }
}
```

---

## Run order

1. `seed_accounts_roles.sql` + boot API (`notification.demo.enabled` nếu test demo/SSE)
2. SQL seed Inbox
3. Login Parent A → **NOT-01** list + unread
4. **NOT-02** mark one → mark all
5. Re-seed unread nếu cần → **NOT-03** SSE + POST demo
6. **NOT-04** POST device-tokens
7. **NOT-05** Parent A không thấy Parent B; mark-read B → 404

---

## Negative (optional)

| Case                                | Expected                   |
| ----------------------------------- | -------------------------- |
| No token list                       | `401`                    |
| Mark read recipient của user khác | `404`                    |
| Non-admin demo với`accountIds`   | `403 NOT_DEMO_FORBIDDEN` |
| Demo khi disabled                   | `403 NOT_DEMO_DISABLED`  |
