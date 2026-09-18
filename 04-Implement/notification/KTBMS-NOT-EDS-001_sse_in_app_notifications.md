# KTBMS-NOT-EDS-001 — In-App Notification Center (Basic + SSE)

| Field | Value |
|-------|-------|
| **Document ID** | `KTBMS-NOT-IMP-001` |
| **Version** | `2.2` — đối chiếu code 2026-07-29 |
| **Date** | `2026-07-29` |
| **Status** | `Reconciled to code` |

> ## ✅ ĐỐI CHIẾU CODE (2026-07-29)
> Tài liệu KHỚP `features.notification`. Xác nhận + bổ sung:
> - **API (`NotificationController` @ `/api/v1/notifications`, tự-scope theo accountId, không `@PreAuthorize`):** `GET /` (list, `filter=ALL|UNREAD|ACTIVITY|SAFETY`, page/size) · `GET /unread-count` · `GET /stream` (SSE) · `PATCH /{recipientId}/read` · `PATCH /read-all` · `POST /demo`.
> - **Enum khớp:** `NotificationType{BOOKING_UPDATE, ATTENDANCE_ALERT, INCIDENT_ALERT, MISSING_STUDENT, TRACKER_ALERT, MEDIA_APPROVED, PAYMENT_UPDATE, SYSTEM}`; `NotificationCategory{ACTIVITY, SAFETY, SYSTEM}`; `NotificationPriority{CRITICAL, HIGH, NORMAL, LOW}`; `NotificationFilter{ALL, UNREAD, ACTIVITY, SAFETY}`.
> - **Bổ sung (tài liệu chưa mô tả đầy đủ):** vòng đời gửi **`DeliveryStatus{PENDING, DELIVERED, FAILED, RETRYING, ESCALATED}`** (trên `NotificationRecipient`); **tích hợp domain event → notification** qua `@EventListener` — vd `IncidentNotificationListener` (incident/missing-student → notification, xem `EDS-INCIDENT-001` BR-103). `ParentNotificationRecipientResolver` resolve người nhận là phụ huynh. Realtime qua `NotificationRealtimePublisher` (`SseEmitter`).
> - `ddl-auto: none`. Payload không lưu PII học sinh trong body.
| **Document Owner** | `Notification Module Team` |
| **Author** | `Cursor Agent — Technical Assistant` |
| **Reviewed by** | `[ ] Tech Lead — Pending` |
| **DPO Sign-off** | `[ ] N/A — payload Internal; không lưu PII học sinh trong body` |
| **Approved by** | `[ ] Principal Architect — Pending` |
| **Last Review** | `2026-07-26` |
| **Based on EDS** | `v2.1` (`00-Policy/PHASE-3_EDS.md`) |
| **Applies to** | `05-Development/ventourkid-api`, `05-Development/ventourkid-web` |
| **Package** | `com.ventourkids.features.notification` |

> Bản **v2.1** thay **WebSocket (STOMP/SockJS)** bằng **Server-Sent Events (SSE)** cho realtime in-app. Phạm vi: **inbox + SSE badge push + skeleton/API demo**. Domain publishers (booking, attendance, incident) **không** thuộc EDS này — module khác gọi `NotificationService` sau.

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-07-26 | Cursor Agent | **v2.1** — ADR-NOT-002: SSE thay WebSocket/STOMP; endpoint `GET /stream`; cập nhật FE EventSource |
| 2026-07-26 | Cursor Agent | v2.0 — WebSocket basic, skeleton + API demo; loại Kafka/email/push |
| 2026-07-22 | Cursor Agent | v1.x — (deprecated) in-app + policy + email/Kafka/push |

---

## MỤC LỤC

1. [Tổng quan Module](#1-tổng-quan-module)
2. [Ma trận Truy vết](#2-ma-trận-truy-vết-traceability-matrix)
3. [Architecture Decision Records](#3-architecture-decision-records-adr)
4. [Non-Functional Requirements & SLA](#4-non-functional-requirements--sla)
5. [Static Modeling](#5-static-modeling-mô-hình-tĩnh)
6. [Dynamic Modeling](#6-dynamic-modeling-mô-hình-động)
7. [Domain Event Catalog](#7-domain-event-catalog)
8. [Interface Specification](#8-interface-specification)
9. [API Specification](#9-api-specification)
10. [Bảng mã lỗi](#10-bảng-mã-lỗi-error-codes)
11. [Quy trình Triển khai](#11-quy-trình-triển-khai-step-by-step)
12. [Rollback & Incident Runbook](#12-rollback--incident-runbook)
13. [Kịch bản Kiểm thử](#13-kịch-bản-kiểm-thử-chi-tiết)
14. [Phương pháp Xác minh](#14-phương-pháp-xác-minh)
15. [Mẫu thử API](#15-mẫu-thử-thực-tế-api-verification-samples)
16. [Authorization Matrix](#16-bảng-tổng-hợp-phân-quyền-authorization-matrix)
17. [AI Prompt Constraints](#17-ai-prompt-constraints-case-20)

---

## 1. Tổng quan Module

Module **Notification Center (Basic)** cung cấp hộp thư in-app theo từng account (ADR-01 §5.7), cập nhật badge realtime qua **SSE (`text/event-stream`)**, và API demo để seed thông báo khi chưa có domain publisher.

| Field | Value |
|-------|-------|
| **Module Name** | `Notification Center — Basic + SSE` |
| **Bounded Context** | `Notification & Audit` (ADR-01 §4.9) |
| **Data Classification** | `Internal` |
| **Compliance Scope** | `BR-01` (scoped inbox); `BR-53` *(partial — priority hiển thị only)* |
| **Upstream Dependencies** | `Identity` (JWT account), Spring Security, PostgreSQL |
| **Downstream Consumers** | `ventourkid-web` (NotificationsPage, header badge) |

### 1.1 In-scope (v2.1 Basic)

- Bảng `notifications` + `notification_recipients` (per-recipient `read_at`)
- REST: list (filter/page), unread count, mark one read, mark all read
- **SSE**: `GET /api/v1/notifications/stream` — push `NOTIFICATION_CREATED`, `UNREAD_COUNT`, `CONNECTED`
- **API demo**: `POST /api/v1/notifications/demo`
- Web UI: `/notifications`, badge unread realtime (không poll)
- Priority enum `LOW | NORMAL | HIGH | CRITICAL` trên entity (hiển thị UI)

### 1.2 Out-of-scope (explicit)

- WebSocket / STOMP / SockJS cho notification *(superseded by SSE in v2.1)*
- Kafka delivery worker, topic `notification.events`
- Email / SMS / FCM push / `device_tokens`
- Admin Notification Policies UI (UC-NOT-04)
- Fallback chain / retry / escalation / DLT (UC-NOT-03 đầy đủ, BR-53 CRITICAL)
- Domain event hooks (booking lifecycle publishers)

### 1.3 Supersession note (v2.0 → v2.1)

| Was (v2.0) | Now (v2.1) |
|------------|------------|
| `/ws` SockJS + STOMP | `GET /api/v1/notifications/stream` SSE |
| `SimpMessagingTemplate` → `/user/queue/notifications` | In-memory `SseEmitter` registry per `accountId` |
| `notification.websocket.enabled` | `notification.sse.enabled` |
| `@stomp/stompjs` + `sockjs-client` | Native `EventSource` (`withCredentials: true`) |
| `spring-boot-starter-websocket` | Không cần (dùng `spring-web` `SseEmitter`) |

---

## 2. Ma trận Truy vết (Traceability Matrix)

**Sources:** `02-Requirement/Report3_Software_Requirement_Specification.docx.md` — Epic 04, UC-NOT-01..04; `02-Requirement/business_rule.md` — BR-01, BR-53, BR-71

| ID | Type | Requirement | Implementation | BR | ADR |
|----|------|-------------|----------------|----|-----|
| UC-NOT-01 | UC | Xem danh sách thông báo theo role/account | `NotificationController.list`, `NotificationsPage` | BR-01 | ADR-NOT-001 |
| UC-NOT-02 | UC | Đánh dấu đã đọc / đọc tất cả | `NotificationService.markRead`, `markAllRead` | BR-01 | ADR-NOT-001 |
| UC-NOT-03 | UC | Priority + kênh delivery | Priority + **SSE push** *(partial)* | BR-53 partial | ADR-NOT-002 |
| UC-NOT-04 | UC | Admin cấu hình policy | — *(out of scope)* | BR-71 | — |
| BR-01 | BR | Scoped inbox theo account | JWT `accountId` trên mọi query | BR-01 | ADR-NOT-001 |
| BR-53 | BR | Priority CRITICAL/HIGH/NORMAL/LOW | Enum + UI badge color | Partial | ADR-NOT-003 |

---

## 3. Architecture Decision Records (ADR)

### ADR-NOT-001 — Per-recipient inbox + mark by `recipientId`

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Date** | `2026-07-26` |

Chọn schema `notifications` 1–N `notification_recipients`. API mark-read dùng `recipientId` + `accountId` từ JWT.

---

### ADR-NOT-002 — SSE thay polling / WebSocket / Kafka worker

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Date** | `2026-07-26` |
| **Supersedes** | ADR-NOT-002 v2.0 (WebSocket STOMP/SockJS) |

#### Bối cảnh
Cần badge realtime trên web. Notification flow là **server → client** (mark-read vẫn REST). Project đã có pattern SSE (`AiStreamService` / `SseEmitter`). LiveKit WS chỉ livestream — không dùng chung.

#### Các phương án

| Phương án | Mô tả | Ưu | Nhược |
|-----------|-------|-----|-------|
| A | Poll REST mỗi 30–60s | Đơn giản | Latency cao |
| B | Spring STOMP + SockJS | Realtime 2 chiều | Auth handshake phức tạp; overkill 1 chiều |
| C | **SSE (`SseEmitter`)** | HTTP + cookie JWT sẵn; FE `EventSource`; khớp AI stream | Chỉ 1 chiều; multi-instance cần fan-out sau |
| D | Kafka + worker push | Scale worker | Overkill basic |

#### Quyết định
Chọn **C**. Persist DB → `NotificationRealtimePublisher` fan-out tới mọi `SseEmitter` của `accountId`. Client mở `EventSource('/api/v1/notifications/stream', { withCredentials: true })`, listen event name `notification`.

#### Hệ quả
- (+) Auth = Spring Security HTTP filter (cookie `accessToken`); không cần STOMP CONNECT interceptor
- (+) Không phụ thuộc `spring-boot-starter-websocket` / SockJS polyfill
- (−) Horizontal scale: in-memory registry chỉ 1 instance — Phase sau Redis pub/sub fan-out (**không** implement v2.1)
- (−) Không thay thế FCM/email/SMS cho CRITICAL offline (BR-53 deferred)

---

### ADR-NOT-003 — BR-53 deferred; priority display only

v2.1 lưu và hiển thị `priority`. **Không** FCM / email / SMS. UC-NOT-03 / BR-53 = **Partial**.

---

### ADR-NOT-004 — Skeleton + Demo API, không domain publisher

`NotificationService.createInApp(...)` + `POST /demo`. Domain khác gọi service nội bộ khi sẵn sàng.

---

## 4. Non-Functional Requirements & SLA

### 4.1 Performance & Availability

| Category | Requirement | Target | Measurement |
|----------|-------------|--------|-------------|
| Latency | `GET /notifications` p99 | `< 500ms` | Manual / future k6 |
| Latency | `GET /unread-count` p99 | `< 200ms` | Manual |
| Realtime | SSE push after create | `< 1s` khi client online | Manual stopwatch |
| Availability | Module phụ thuộc API | Theo API uptime | — |

### 4.2 Data Integrity

| Category | Requirement | Target |
|----------|-------------|--------|
| Idempotency recipients | Dedupe `accountId` trong 1 create | `LinkedHashSet` |
| Uniqueness | `(notification_id, account_id)` | DB UNIQUE |
| Consistency | Push sau persist | Gọi SSE sau `save` thành công |

### 4.3 Security

| Category | Requirement | Target |
|----------|-------------|--------|
| REST + SSE | JWT bắt buộc (`anyRequest().authenticated`) | Spring Security |
| Inbox scope | Chỉ `accountId` từ token | Never trust client accountId filter |
| SSE stream | Chỉ nhận event của account đã authenticate | Registry keyed by JWT accountId |
| Demo API | Title/body validation; ADMIN only for foreign `accountIds` | Validation |

### 4.4 Scalability

- Single API instance: in-memory `ConcurrentHashMap<accountId, List<SseEmitter>>` đủ (nhiều tab / layout + page).
- Multi-instance (sau): Redis pub/sub → mỗi instance push local emitters — **không** implement ở v2.1.
- Heartbeat comment `ping` mỗi ~20s để giữ proxy/connection sống.
- Emitter timeout mặc định 30 phút; client reconnect + hydrate REST.

---

## 5. Static Modeling (Mô hình Tĩnh)

### 5.1 ER Diagram

```
notifications (1) ──< notification_recipients (N) >── accounts (1)
```

### 5.2 Class Diagram (PlantUML)

```plantuml
@startuml NOT_Basic_SSE_ClassDiagram
skinparam classAttributeIconSize 0

class Notification {
  + id: UUID
  + type: NotificationType
  + priority: NotificationPriority
  + category: NotificationCategory
  + title: String
  + body: String
  + referenceId: UUID?
  + referenceType: String?
  + payload: Map
  + sourceEvent: String?
  + createdAt: Instant
}

class NotificationRecipient {
  + id: UUID
  + accountId: UUID
  + deliveryStatus: DeliveryStatus
  + readAt: Instant?
  + deliveredAt: Instant?
  + createdAt: Instant
}

class NotificationService {
  + createInApp(...): UUID
  + listInbox(accountId, filter, page, size)
  + unreadCount(accountId)
  + markRead(accountId, recipientId)
  + markAllRead(accountId)
  + createDemo(...)
}

class NotificationRealtimePublisher {
  + subscribe(accountId, unreadCount): SseEmitter
  + publishCreated(accountId, NotificationResponse, unreadCount)
  + publishUnreadCount(accountId, unreadCount)
}

class NotificationController {
  + list()
  + unreadCount()
  + stream(): SseEmitter
  + markRead()
  + markAllRead()
  + createDemo()
}

Notification "1" -- "N" NotificationRecipient
NotificationService ..> Notification
NotificationService ..> NotificationRealtimePublisher
NotificationController ..> NotificationService
NotificationController ..> NotificationRealtimePublisher
@enduml
```

### 5.3 Enums

| Enum | Values |
|------|--------|
| `NotificationType` | `SYSTEM`, `BOOKING_UPDATE`, `ATTENDANCE_ALERT`, `INCIDENT_ALERT`, `TRACKER_ALERT`, `MEDIA_APPROVED`, `PAYMENT_UPDATE`, `MISSING_STUDENT` *(demo dùng `SYSTEM`)* |
| `NotificationPriority` | `LOW`, `NORMAL`, `HIGH`, `CRITICAL` |
| `NotificationCategory` | `ACTIVITY`, `SAFETY` |
| `DeliveryStatus` | `DELIVERED` |
| `NotificationFilter` | `ALL`, `UNREAD`, `ACTIVITY`, `SAFETY` |

### 5.4 SQL Reference (manual apply)

File: `database/sql-reference/V54__notification_core.sql` — không đổi so với v2.0 (2 bảng + indexes). Không seed policies / device_tokens.

### 5.5 Configuration

| Property | Env | Default | Mô tả |
|----------|-----|---------|-------|
| `notification.sse.enabled` | `NOTIFICATION_SSE_ENABLED` | `true` | Bật đăng ký/push SSE |
| `notification.demo.enabled` | `NOTIFICATION_DEMO_ENABLED` | `true` (local) / `false` (prod) | Bật `POST .../demo` |

Endpoint SSE: `GET /api/v1/notifications/stream` (`Accept: text/event-stream`).

---

## 6. Dynamic Modeling (Mô hình Động)

### 6.1 Sequence — Demo create → REST inbox + SSE

```plantuml
@startuml NOT_DemoCreate_SSE_Sequence
actor "User" as U
participant "NotificationController" as C
participant "NotificationService" as S
participant "NotificationRealtimePublisher" as P
database "PostgreSQL" as DB
participant "Web EventSource" as FE

FE -> C : GET /api/v1/notifications/stream
C -> P : subscribe(accountId, unread)
P --> FE : event:notification\n{type:CONNECTED, unreadCount}

U -> C : POST /api/v1/notifications/demo
C -> S : createDemo(...)
S -> DB : INSERT notifications + recipients
S -> P : publishCreated(accountId, dto, unread)
P --> FE : event:notification\n{type:NOTIFICATION_CREATED,...}
U -> C : GET /api/v1/notifications
C --> U : page + unreadCount
@enduml
```

### 6.2 Sequence — Mark read + unread push

```plantuml
@startuml NOT_MarkRead_SSE_Sequence
actor "User" as U
participant "NotificationController" as C
participant "NotificationService" as S
participant "NotificationRealtimePublisher" as P
database "PostgreSQL" as DB

U -> C : PATCH /api/v1/notifications/{recipientId}/read
C -> S : markRead(accountId, recipientId)
S -> DB : UPDATE read_at
S -> P : publishUnreadCount(accountId, N)
P --> U : event:notification\n{type:UNREAD_COUNT, unreadCount:N}
@enduml
```

### 6.3 Client reconnect

1. SSE disconnect / timeout → UI giữ state tạm.
2. `EventSource` reconnect (backoff trong `notificationStream.js`).
3. Server gửi lại `CONNECTED` + `unreadCount`; optional `GET /unread-count` + refresh list — **source of truth là REST/DB**, SSE chỉ delta.

---

## 7. Domain Event Catalog

### 7.1 Internal (SSE envelope `type`)

| Event | When | Payload |
|-------|------|---------|
| `CONNECTED` | Khi mở stream | `{ unreadCount }` |
| `NOTIFICATION_CREATED` | Sau persist | `{ notification: NotificationResponse, unreadCount }` |
| `UNREAD_COUNT` | Sau create / mark read | `{ unreadCount }` |

### 7.2 Consumed from other domains

| Event | Phase |
|-------|-------|
| Booking / Attendance / Incident lifecycle | **Out of scope** |

### 7.3 Not published (v2.1)

| Event | Note |
|-------|------|
| Kafka `NOTIFICATION_CREATED` | Removed |
| STOMP `/user/queue/notifications` | Superseded by SSE |

---

## 8. Interface Specification

### 8.1 Web — NotificationsPage

- Route: `/notifications`
- Filter chips: ALL / UNREAD / ACTIVITY / SAFETY
- Click unread → mark read → navigate `payload.actionPath` nếu có
- Action: Mark all read; nút demo (dev)

### 8.2 Web — Header badge

- `connectNotificationStream` trong `DashboardLayout`
- On `CONNECTED` / `NOTIFICATION_CREATED` / `UNREAD_COUNT` → cập nhật badge
- Fallback: `GET /unread-count` khi mount

### 8.3 SSE contract

| Field | Value |
|-------|-------|
| URL | `GET /api/v1/notifications/stream` |
| Content-Type | `text/event-stream` |
| Auth | Cookie JWT (same as REST) via `EventSource(..., { withCredentials: true })` |
| Event name | `notification` |
| Heartbeat | SSE comment `: ping` ~20s |

Envelope (JSON trong `data:`):

```json
{
  "type": "NOTIFICATION_CREATED",
  "notification": { "...NotificationResponse" },
  "unreadCount": 3
}
```

```json
{
  "type": "UNREAD_COUNT",
  "unreadCount": 2
}
```

```json
{
  "type": "CONNECTED",
  "unreadCount": 2
}
```

---

## 9. API Specification

Base: `/api/v1/notifications`  
Auth: JWT (cookie hoặc Bearer) — mọi endpoint kể cả stream

| Method | Path | Mô tả | Response |
|--------|------|-------|----------|
| `GET` | `/` | Inbox page | `NotificationPageResponse` |
| `GET` | `/unread-count` | Unread | `{ unreadCount }` |
| `GET` | `/stream` | **SSE** long-lived | `text/event-stream` |
| `PATCH` | `/{recipientId}/read` | Mark one | `NotificationResponse` |
| `PATCH` | `/read-all` | Mark all | `{ updatedCount }` |
| `POST` | `/demo` | Demo SYSTEM notification | `NotificationResponse` |

### 9.1 Query params — list

| Param | Type | Default | Notes |
|-------|------|---------|-------|
| `filter` | enum | `ALL` | `ALL\|UNREAD\|ACTIVITY\|SAFETY` |
| `page` | int | `0` | |
| `size` | int | `20` | max 50 |

### 9.2 Demo request body

```json
{
  "title": "Demo thông báo",
  "body": "Skeleton SSE notification",
  "priority": "NORMAL",
  "category": "ACTIVITY",
  "actionPath": "/notifications",
  "accountIds": []
}
```

- `accountIds` empty → gửi cho account hiện tại.
- Non-empty → chỉ ADMIN (403 nếu không).

### 9.3 NotificationResponse (shape)

```json
{
  "recipientId": "uuid",
  "notificationId": "uuid",
  "type": "SYSTEM",
  "priority": "NORMAL",
  "category": "ACTIVITY",
  "title": "...",
  "body": "...",
  "referenceId": null,
  "referenceType": null,
  "payload": { "actionPath": "/notifications" },
  "sourceEvent": "DEMO",
  "read": false,
  "readAt": null,
  "createdAt": "2026-07-26T08:00:00Z"
}
```

---

## 10. Bảng mã lỗi (Error Codes)

| Code | HTTP | Khi nào |
|------|------|---------|
| `NOT_RECIPIENT_NOT_FOUND` | 404 | Mark read sai `recipientId` / không thuộc account |
| `NOT_DEMO_DISABLED` | 403 | `notification.demo.enabled=false` |
| `NOT_DEMO_FORBIDDEN` | 403 | Non-admin gửi `accountIds` không rỗng |
| `NOT_VALIDATION` | 400 | Title/body blank hoặc quá dài |
| `AUTH_UNAUTHORIZED` | 401 | Thiếu/invalid JWT (REST hoặc mở SSE) |

---

## 11. Quy trình Triển khai (Step-by-Step)

### Chặng 1 — Database

1. Apply `V54__notification_core.sql` trên Supabase.
2. Verify 2 bảng tồn tại.

### Chặng 2 — Backend

1. Entities + repositories + `NotificationService`.
2. `NotificationController` REST + `GET /stream`.
3. `NotificationRealtimePublisher` (`SseEmitter` registry + heartbeat).
4. Config `notification.sse.enabled` / `notification.demo.enabled`.
5. Unit tests theo TDD-001.

### Chặng 3 — Frontend

1. `notificationApi.js` + `notificationStream.js` (`EventSource`).
2. `NotificationsPage` + badge `DashboardLayout`.
3. Vite proxy `/api` (không cần `/ws`).

### Chặng 4 — Verify

1. Login → demo → badge tăng qua SSE.
2. `/notifications` → mark read → badge giảm.
3. Disconnect → reconnect → `CONNECTED` + unread khớp REST.

---

## 12. Rollback & Incident Runbook

### 12.1 Rollback code

- Revert deploy API/web. Domain không phụ thuộc notification hooks ở v2.1.

### 12.2 Rollback schema *(dev only)*

```sql
DROP TABLE IF EXISTS notification_recipients;
DROP TABLE IF EXISTS notifications;
```

### 12.3 Incident checklist

| Triệu chứng | Kiểm tra | Khắc phục |
|-------------|----------|-----------|
| SSE 401 | Cookie `accessToken`, proxy `/api` | Login lại; `withCredentials: true` |
| Badge không tăng | Create có save? Có emitter đăng ký? `sse.enabled`? | Log publisher; mở DevTools EventStream |
| Inbox trống | V54? accountId JWT? | Apply SQL / đúng user |
| Cross-user leak | Mark/list filter accountId | NOT-TC-SEC-001 |
| Proxy cắt stream | Timeout proxy/nginx | Heartbeat ping; tăng proxy read timeout |

---

## 13. Kịch bản Kiểm thử Chi tiết

Xem `KTBMS-NOT-TDD-001_sse_in_app_notifications.md`.

| ID | Mục tiêu |
|----|----------|
| NOT-TC-001..006 | Service create / list / mark read |
| NOT-TC-007 | SSE publisher after create / subscribe |
| NOT-TC-008 | Demo API validation / auth |
| NOT-TC-SEC-001 | Không mark notification account khác |
| NOT-UI-001 | Inbox + badge SSE |
| NOT-SMOKE-001 | E2E demo → SSE → mark read |

---

## 14. Phương pháp Xác minh

| Layer | Method | Artifact |
|-------|--------|----------|
| Unit | JUnit 5 + Mockito | `NotificationServiceTest`, `NotificationRealtimePublisherTest` |
| API | Manual / future `@WebMvcTest` | Demo + list + stream |
| SSE | Browser DevTools → EventStream | Badge update |
| FE | Manual UI | NOT-UI-001 |

---

## 15. Mẫu thử thực tế (API Verification Samples)

```http
### Demo create
POST {{baseUrl}}/api/v1/notifications/demo
Authorization: Bearer {{token}}
Content-Type: application/json

{
  "title": "Demo thông báo",
  "body": "Kiểm tra SSE badge",
  "priority": "HIGH",
  "category": "ACTIVITY",
  "actionPath": "/notifications"
}

### List
GET {{baseUrl}}/api/v1/notifications?filter=UNREAD&page=0&size=20
Authorization: Bearer {{token}}

### Unread
GET {{baseUrl}}/api/v1/notifications/unread-count
Authorization: Bearer {{token}}

### Mark one
PATCH {{baseUrl}}/api/v1/notifications/{{recipientId}}/read
Authorization: Bearer {{token}}

### Mark all
PATCH {{baseUrl}}/api/v1/notifications/read-all
Authorization: Bearer {{token}}

### SSE stream (cookie session hoặc Bearer tùy client)
GET {{baseUrl}}/api/v1/notifications/stream
Accept: text/event-stream
Authorization: Bearer {{token}}
```

SSE conceptual output:

```
event:notification
data:{"type":"CONNECTED","unreadCount":0}

:ping

event:notification
data:{"type":"NOTIFICATION_CREATED","notification":{...},"unreadCount":1}
```

---

## 16. Bảng tổng hợp phân quyền (Authorization Matrix)

| Action | Authenticated user | ADMIN | Anonymous |
|--------|--------------------|-------|-----------|
| List own inbox | ✅ | ✅ | ❌ |
| Mark own read | ✅ | ✅ | ❌ |
| Open own SSE stream | ✅ | ✅ | ❌ |
| Demo → self | ✅ (nếu demo enabled) | ✅ | ❌ |
| Demo → other accounts | ❌ | ✅ | ❌ |
| Configure policies | — (out of scope) | — | — |

---

## 17. AI Prompt Constraints (CASE 2.0)

Khi AI implement từ EDS này, **bắt buộc**:

1. Tuân ADR-NOT-001: mark read theo `recipientId` + `accountId` từ JWT.
2. **Không** thêm Kafka/email/SMS/FCM/device_tokens trong PR basic.
3. **Không** hardcode booking hooks trong package notification.
4. **Không** tái thêm WebSocket/STOMP cho notification trừ khi ADR mới supersede SSE.
5. Persist DB trước khi gửi SSE; không chỉ push memory.
6. Demo API tắt được bằng config; prod default `demo.enabled=false`.
7. Title ≤ 200 chars; body không chứa raw PII học sinh.
8. Test RED trước GREEN theo TDD-001.
9. Security: không nhận `accountId` từ query để list inbox người khác (trừ demo ADMIN path).

---

## References

- `00-Policy/PHASE-3_EDS.md`
- `00-Policy/PHASE-4_Test-Spec.md`
- `02-Requirement/Report3_Software_Requirement_Specification.docx.md` — UC-NOT-01..04, Epic 04
- `02-Requirement/business_rule.md` — BR-01, BR-53
- `03-Design/ADR/ADR-01.md` §5.7
- `04-Implement/notification/KTBMS-NOT-TDD-001_sse_in_app_notifications.md`

---

## 🔗 NOTE THÊM MỚI (2026-07-30) — INTEGRATION: Notification cho vận hành tour

> **Mục đích:** trong lúc vận hành, các sự kiện quan trọng (tour bắt đầu/kết thúc, livestream phát, mất học sinh) phải đẩy notification kịp thời cho đúng người. Notification là **consumer** của domain event từ các module. Hub: Operation Plan (`KTBMS-OPPLAN-EDS-002` §NOTE).

### Việc phải làm Ở PHÍA NOTIFICATION (module này)
1. **Thêm listener cho các event mới** (nhân bản pattern `IncidentNotificationListener` đã có ✅):
   - `OperationPlanStartedEvent` → báo phụ huynh/ops "tour đã bắt đầu" (`NotificationType.SYSTEM`/mới).
   - `OperationPlanCompletedEvent` → báo "tour đã kết thúc".
   - `LivestreamStartedEvent` → báo phụ huynh **theo audience** (recipient = `LivestreamAccessService.resolveNotificationRecipientAccountIds(session)`, đã có). `NotificationType.MEDIA_APPROVED`? → cân nhắc thêm `LIVESTREAM_STARTED` vào enum.
   - `AttendanceMismatchEvent` (nếu Incident không nuốt trọn) → báo ops.
2. **Người nhận đúng phạm vi:** dùng `ParentNotificationRecipientResolver` (đã có) + audience scope của livestream để không gửi nhầm phụ huynh khác đoàn.
3. **Giữ nguyên (đã đúng):** SSE inbox (`/stream`), `DeliveryStatus{PENDING,DELIVERED,FAILED,RETRYING,ESCALATED}`, filter ALL/UNREAD/ACTIVITY/SAFETY.

### ⚠️ 3 BƯỚC BẮT BUỘC trước khi code phần integration này
1. **Đọc lại code notification hiện tại của bạn trên nhánh** và **so sánh với note này** — liệt kê: đã có listener nào (ngoài incident), enum `NotificationType` có giá trị cho livestream/plan chưa.
2. **So sánh với kế hoạch develop của bạn** — các listener mới khớp/xung đột/bổ sung gì với backlog?
3. **Phân tích kỹ note integration** và **cho ý kiến đánh giá**: cơ chế nghe event (Spring `@EventListener` vs Kafka), tránh spam notification, mapping event→NotificationType/Category/Priority, ước lượng công sức. Gửi đánh giá rồi mới code.
