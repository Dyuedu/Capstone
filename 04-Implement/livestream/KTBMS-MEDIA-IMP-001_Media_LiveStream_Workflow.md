# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0

# Quy chuẩn Tài liệu Kỹ thuật và Đặc tả Hiện thực hóa

| Field                    | Value                     |
| ------------------------ | ------------------------- |
| **Document ID**    | `KTBMS-MEDIA-IMP-001`   |
| **Version**        | `1.1`                   |
| **Date**           | `2026-07-29`            |
| **Status**         | `Reconciled to code`    |
| **Document Owner** | `Backend Team`          |
| **Author**         | `Antigravity`           |
| **Reviewed by**    | `[Chien]`               |
| **DPO Sign-off**   | `[ ] Pending`           |
| **Approved by**    | `[Principal Architect]` |
| **Last Review**    | `2026-07-29`            |
| **Based on EDS**   | `v2.0`                  |

> ## ⚠ HIỆN TRẠNG CODE (2026-07-29)
> Package `com.ventourkids.features.livestream` (LiveKit + Egress → S3). Điểm cần lưu ý so với tài liệu:
> - **Consent gate cho phụ huynh XEM đã BỎ** (commit `f99f132` "simplify livestream parent access"): `LivestreamAccessService.canWatchSession` KHÔNG còn gọi `ConsentGateService`/`AuthorizationScope.LIVESTREAM_ACCESS`. Quyền xem nay = **staff override (`LIVESTREAM_MANAGE`) HOẶC parent-link ACTIVE + audience scope khớp** (`TripFieldGrantService` cho grant field). ⇒ `LIV-002` không còn nghĩa "thiếu consent"; màn `NoConsentPlaceholder`/CTA "Đến Trung tâm Đồng ý" (UI-001) đã lỗi thời.
> - **Audience scope đa xe:** `LivestreamSession.audienceScope` = `VEHICLE | SELECTED_VEHICLES | TOUR` (xem `KTBMS-MEDIA-OPPLAN-001`). 1 tour có thể có nhiều session LIVE (mỗi xe 1 luồng) → API `watch`/`session` nhận `?sessionId`.
> - **Status enum:** `LivestreamStatus = PENDING, LIVE, ENDED, ERROR`.
> - **VOD replay đã implement** (xem `KTBMS-MEDIA-IMP-003`): `/{tourId}/replays`, `/replays/recent`, `/sessions/{id}/replay-url` (presigned 2h).
> - **Phân quyền KHÔNG dùng `@PreAuthorize`** trên controller — kiểm tra ở `LivestreamAccessService` (Principal = JWT subject) + SecurityConfig. Guide start/stop; parent/staff watch.
> - Error codes thực tế: `LIV-002..LIV-010` (xem §Error codes + service).

---

## CHANGELOG

> **Policy 4.4 — Immutable History:** Không bao giờ xóa thông tin cũ. Mọi thay đổi phải ghi vào bảng này.

| Ngày      | Người thực hiện | Nội dung thay đổi                                    |
| ---------- | ------------------- | ------------------------------------------------------- |
| 2026-06-24 | Antigravity         | Tạo tài liệu thiết kế hệ thống luồng Livestream |

---

## MỤC LỤC

1. [Tổng quan Module](#1-tổng-quan-module)
2. [Ma trận Truy vết (Traceability Matrix)](#2-ma-trận-truy-vết-traceability-matrix)
3. [Architecture Decision Records (ADR)](#3-architecture-decision-records-adr)
4. [Non-Functional Requirements &amp; SLA](#4-non-functional-requirements--sla)
5. [Static Modeling (Mô hình Tĩnh)](#5-static-modeling-mô-hình-tĩnh)
6. [Dynamic Modeling (Mô hình Động)](#6-dynamic-modeling-mô-hình-động)
7. [Domain Event Catalog](#7-domain-event-catalog)
8. [Interface Specification (Đặc tả Giao diện)](#8-interface-specification-đặc-tả-giao-diện)
9. [API Specification](#9-api-specification)
10. [Bảng mã lỗi (Error Codes)](#10-bảng-mã-lỗi-error-codes)
11. [Quy trình Triển khai (Step-by-Step)](#11-quy-trình-triển-khai-step-by-step)
12. [Rollback &amp; Incident Runbook](#12-rollback--incident-runbook)
13. [Kịch bản Kiểm thử Chi tiết](#13-kịch-bản-kiểm-thử-chi-tiết)
14. [Phương pháp Xác minh](#14-phương-pháp-xác-minh)
15. [Mẫu thử thực tế (API Verification Samples)](#15-mẫu-thử-thực-tế-api-verification-samples)
16. [Bảng tổng hợp phân quyền (Authorization Matrix)](#16-bảng-tổng-hợp-phân-quyền-authorization-matrix)
17. [AI Prompt Constraints (CASE 2.0)](#17-ai-prompt-constraints-case-20)

---

## 1. Tổng quan Module

> Module Quản lý Livestream cho phép Tour Guide phát sóng trực tiếp quá trình diễn ra Tour bằng thiết bị di động (Mobile App). Các tài khoản có quyền (Admin, Tour Manager, Parent, Teacher, Observer) có thể xem livestream thông qua Web và Mobile. Đồng thời, hệ thống hỗ trợ tương tác theo thời gian thực (real-time interactions), hiển thị số lượng người xem. Sau khi kết thúc, video được ghi lại tự động và lưu trữ trên Amazon S3 thông qua cấu hình môi trường (.env).

| Field                           | Value                                                                              |
| ------------------------------- | ---------------------------------------------------------------------------------- |
| **Module Name**           | `Media Livestream Management`                                                    |
| **Bounded Context**       | `Media & Broadcasting`                                                           |
| **Data Classification**   | `Confidential` / `PII` (có chứa hình ảnh trẻ em)                          |
| **Compliance Scope**      | `GDPR` / `PDPA` (Chính sách quyền riêng tư và Consent)                   |
| **Upstream Dependencies** | `Tour Operation`, `Identity & Access Management (IAM)`, `Consent Management` |
| **Downstream Consumers**  | `Notification Service`, `Amazon S3`, `LiveKit Egress Service`                |

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Requirement ID | Loại (BR/ADR/US) | Mô tả yêu cầu                                        | Thành phần Code                           | Compliance Target   | ADR liên quan |
| -------------- | ----------------- | -------------------------------------------------------- | ------------------------------------------- | ------------------- | -------------- |
| UC-LIV-01      | Business Rule     | Dừng Livestream session (có tạo trước đó)         | `LivestreamService.stopLivestream()`      | PDPA                | ADR-LIV-001    |
| UC-LIV-02      | Business Rule     | Quản lý ghi hình (Recording) và thời gian lưu trữ | `WebhookController.handleLiveKitEgress()` | GDPR Data Retention | ADR-LIV-002    |
| UC-LIV-03      | Business Rule     | Xem lại bản ghi Livestream (Recording)                 | `LivestreamController.GET /recordings`    | Consent Policy      | —             |
| UC-OBS-03      | User Story        | Observer xem Livestream theo thời gian thực            | `LivestreamController.GET /watch`         | PDPA Access         | ADR-LIV-001    |
| ADR-LIV-001    | Decision          | Sử dụng LiveKit làm RTC provider                      | `LiveKitClient`                           | NFR-Performance     | —             |
| ADR-LIV-002    | Decision          | Tự động ghi vào Amazon S3 qua LiveKit Egress         | `LiveKitEgressService`                    | GDPR Art. 5.1(f)    | —             |

---

## 3. Architecture Decision Records (ADR)

### ADR-LIV-001 — Lựa chọn LiveKit cho Real-Time Communication (RTC)

| Field                | Value                              |
| -------------------- | ---------------------------------- |
| **Status**     | `Accepted`                       |
| **Deciders**   | `Tech Lead, Principal Architect` |
| **Date**       | `2026-06-24`                     |
| **Supersedes** | `N/A`                            |

#### Bối cảnh (Context)

Yêu cầu hệ thống hỗ trợ phát livestream từ điện thoại của Tour Guide với độ trễ thấp (low latency), và cho phép nhiều viewers theo dõi, tương tác (chat, thả tim). Hệ thống cũng cần tính năng tự động record video và lưu vào cloud (Amazon S3).

#### Các phương án đã xem xét (Options Considered)

| Phương án                      | Mô tả                                         | Ưu điểm                                                                                                       | Nhược điểm                                                |
| --------------------------------- | ----------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------- |
| A. HLS Streaming (FFmpeg + Nginx) | Setup Nginx RTMP module và HLS                 | + Dễ tự host, rẻ                                                                                              | - Độ trễ cao (10-30s), khó quản lý scale.               |
| B. LiveKit (WebRTC)               | Dùng nền tảng LiveKit (Cloud hoặc tự host) | + Độ trễ cực thấp (<200ms), API tốt, SDK mobile/web đa dạng, hỗ trợ Egress ghi hình ra S3 tự động. | - Chi phí vận hành infrastructure LiveKit phức tạp hơn. |

#### Quyết định (Decision)

Chọn **Phương án B (LiveKit)** do có sẵn module LiveKit Egress xuất file MP4 trực tiếp sang Amazon S3 với cấu hình Access Key rất dễ dàng thông qua `.env`.

#### Hệ quả (Consequences)

**Tích cực:** Tích hợp client SDK cho iOS/Android (Tour Guide) và Web (Viewer) nhanh chóng, độ trễ thấp nâng cao trải nghiệm.
**Tiêu cực:** Cần đảm bảo cụm LiveKit Server đủ tài nguyên.

---

### ADR-LIV-002 — Cơ chế lưu trữ Video bằng Amazon S3

#### Bối cảnh (Context)

Cần lưu trữ file ghi hình tự động sau khi livestream kết thúc. Khóa S3 (AWS_ACCESS_KEY, AWS_SECRET_KEY, BUCKET_NAME) đã được config trong `.env`.

#### Quyết định (Decision)

Khi tạo phòng (Room) trên LiveKit, gọi ngay API Egress để bắt đầu ghi hình (Record). Target Egress là bucket S3 của dự án. Khi Tour Guide kết thúc livestream (Room Closed), LiveKit Egress tự động upload file cuối cùng lên S3 và gửi Webhook về Backend. Backend cập nhật `s3Url` vào cơ sở dữ liệu.

---

## 4. Non-Functional Requirements & SLA

### 4.1. Performance & Availability

| Category     | Requirement                     | Target SLA       | Measurement Method     | Compliance Basis |
| ------------ | ------------------------------- | ---------------- | ---------------------- | ---------------- |
| Latency      | End-to-end Livestream Latency   | `< 500ms`      | WebRTC stats           | —               |
| Availability | Stream availability during tour | `99.9%`        | Uptime monitor         | —               |
| Concurrency  | Concurrent viewers per stream   | `1000 viewers` | k6 + LiveKit Load Test | —               |

### 4.2. Data Integrity & Retention

| Category    | Requirement                 | Target      | Verification Method       | Compliance Basis |
| ----------- | --------------------------- | ----------- | ------------------------- | ---------------- |
| Durability  | S3 Video retention          | Tùy policy | Lifecycle Policy trên S3 | GDPR Art. 5.1(e) |
| Consistency | DB S3 URL ↔ S3 Object sync | 100%        | Reconciliation job        | GDPR Art. 7.1    |

### 4.3. Security

| Category       | Requirement                             | Target      | Verification Method      | Compliance Basis |
| -------------- | --------------------------------------- | ----------- | ------------------------ | ---------------- |
| Access control | Chỉ Viewer có quyền Consent mới xem | Token-based | LiveKit Room Token       | GDPR Art. 25     |
| Encryption     | Media in transit                        | DTLS / SRTP | Wireshark / WebRTC check | GDPR Art. 32     |

---

## 5. Static Modeling (Mô hình Tĩnh)

### 5.1. Class Diagram (PlantUML)

```plantuml
@startuml Livestream_ClassDiagram
skinparam classAttributeIconSize 0

class LivestreamSession {
  + id: UUID
  + tourId: UUID
  + guideId: UUID
  + livekitRoomId: String
  + status: Enum (PENDING, LIVE, ENDED)
  + s3Url: String?
  + startedAt: DateTime
  + endedAt: DateTime?
}

class LivestreamInteraction {
  + id: UUID
  + sessionId: UUID
  + userId: UUID
  + type: Enum (CHAT, REACTION)
  + payload: String
  + createdAt: DateTime
}

interface ILivestreamService {
  + startLivestream(guideId, tourId): Promise<Token>
  + getViewerToken(userId, tourId): Promise<Token>
  + stopLivestream(guideId, tourId): Promise<void>
  + handleLiveKitWebhook(event): Promise<void>
}

LivestreamSession "1" *-- "many" LivestreamInteraction : contains
@enduml
```

### 5.2. Data Structure (Prisma Schema)

```prisma
// === LIVESTREAM SCHEMA ===

model LivestreamSession {
  id              String    @id @default(uuid()) @db.Uuid
  tourId          String    @db.Uuid // ID của Tour
  guideId         String    @db.Uuid // ID của Tour Guide
  livekitRoomId   String    @unique // Room name trên LiveKit
  status          String    @default("PENDING") // PENDING, LIVE, ENDED
  s3Url           String?   // Đường dẫn S3 sau khi record xong
  startedAt       DateTime?
  endedAt         DateTime?
  createdAt       DateTime  @default(now())
  updatedAt       DateTime  @updatedAt

  interactions    LivestreamInteraction[]

  @@index([tourId, status])
  @@map("livestream_sessions")
}

model LivestreamInteraction {
  id              String    @id @default(uuid()) @db.Uuid
  sessionId       String    @db.Uuid
  userId          String    @db.Uuid // Viewer ID
  type            String    // CHAT, REACTION
  payload         String    // Nội dung chat hoặc ID của reaction
  createdAt       DateTime  @default(now())

  session         LivestreamSession @relation(fields: [sessionId], references: [id])

  @@index([sessionId, createdAt])
  @@map("livestream_interactions")
}
```

---

## 6. Dynamic Modeling (Mô hình Động)

### 6.1. Sequence Diagram — Start & View Livestream

```plantuml
@startuml Livestream_SequenceDiagram_HappyPath
actor "Tour Guide" as Guide
actor "Viewer (Parent/Admin)" as Viewer
participant "API Gateway" as API
participant "Livestream Service" as LS
participant "LiveKit Server" as LK
database "DB" as DB

== Khởi tạo Livestream ==
Guide -> API : POST /livestreams/start { tourId }
API -> LS : Validate quyền Guide
LS -> LK : Create Room (roomName=tourId)
LS -> LK : Start Room Egress (Output = Amazon S3)
LS -> DB : Create LivestreamSession (status=LIVE)
LS --> Guide : Return Publish Token
Guide -> LK : Connect & Publish Media

== Xem Livestream ==
Viewer -> API : GET /livestreams/watch { tourId }
API -> LS : Validate quyền Viewer (Consent, Role)
LS -> LK : Generate Subscribe Token
LS --> Viewer : Return Subscribe Token
Viewer -> LK : Connect & Subscribe Media
@enduml
```

### 6.2. Sequence Diagram — End & Save Recording

```plantuml
@startuml Livestream_SequenceDiagram_End
actor "Tour Guide" as Guide
participant "API Gateway" as API
participant "Livestream Service" as LS
participant "LiveKit Server" as LK
database "DB" as DB

Guide -> API : POST /livestreams/stop { tourId }
API -> LS : Validate quyền
LS -> LK : Delete Room
LS -> DB : Update Session (status=ENDED)
LK --> Guide : Disconnect Stream

... Thời gian sau khi Egress xử lý video ...
LK -> API : POST /webhooks/livekit (Egress Complete Event)
API -> LS : Verify Webhook Signature
LS -> DB : Update Session s3Url = event.s3_url
@enduml
```

---

## 7. Domain Event Catalog

### 7.1. Events Published (Phát ra)

| Event Name             | Trigger                 | Publisher             | Subscriber(s)           | Payload Schema                | Async? |
| ---------------------- | ----------------------- | --------------------- | ----------------------- | ----------------------------- | ------ |
| `LivestreamStarted`  | Room tạo thành công  | `LivestreamService` | `NotificationService` | `tourId, guideId, roomName` | Yes    |
| `LivestreamEnded`    | Room bị xóa           | `LivestreamService` | `AnalyticsService`    | `tourId, guideId, duration` | Yes    |
| `RecordingAvailable` | Nhận webhook egress OK | `WebhookController` | `NotificationService` | `tourId, s3Url`             | Yes    |

---

## 8. Interface Specification (Đặc tả Giao diện)

### 8.1. Service Interface

```typescript
// ILivestreamService.ts
// @version 1.0

export interface StartLivestreamInput {
  tourId: string;
  guideId: string;
}

export interface WatchLivestreamInput {
  tourId: string;
  userId: string;
  role: string;
}

export interface ILivestreamService {
  /**
   * Tạo phòng LiveKit và bắt đầu record S3 Egress
   */
  startLivestream(input: StartLivestreamInput): Promise<{ token: string }>;

  /**
   * Sinh token cho Viewer sau khi check quyền
   */
  getViewerToken(input: WatchLivestreamInput): Promise<{ token: string }>;

  /**
   * Đóng phòng LiveKit
   */
  stopLivestream(tourId: string, guideId: string): Promise<void>;

  /**
   * Lắng nghe Webhook cập nhật S3 URL
   */
  handleLiveKitWebhook(payload: any, signature: string): Promise<void>;
}
```

---

## 9. API Specification

### 9.1. Endpoints Table

| Method   | Path                                         | Auth Level  | Required Roles                       | Rate Limit | Idempotent? |
| -------- | -------------------------------------------- | ----------- | ------------------------------------ | ---------- | ----------- |
| `POST` | `/api/v1/livestreams/start`                | JWT Bearer  | `TOUR_GUIDE`                       | 10/min     | No          |
| `POST` | `/api/v1/livestreams/stop`                 | JWT Bearer  | `TOUR_GUIDE`                       | 10/min     | Yes         |
| `GET`  | `/api/v1/livestreams/:tourId/watch`        | JWT Bearer  | `ADMIN, PARENT, TEACHER, OBSERVER` | 60/min     | Yes         |
| `GET`  | `/api/v1/livestreams/:tourId/interactions` | JWT Bearer  | `ALL`                              | 300/min    | Yes         |
| `POST` | `/api/v1/livestreams/interactions`         | JWT Bearer  | `ALL`                              | 300/min    | No          |
| `POST` | `/api/v1/webhooks/livekit`                 | Webhook Sig | `System`                           | -          | Yes         |

---

## 10. Bảng mã lỗi (Error Codes)

| Code        | HTTP Status | Message (EN)               | Message (VI)               | Trigger Condition                                       |
| ----------- | ----------- | -------------------------- | -------------------------- | ------------------------------------------------------- |
| `LIV-001` | 400         | Tour is not active         | Tour chưa diễn ra        | Guide cố gắng start stream lúc tour chưa bắt đầu |
| `LIV-002` | 403         | Insufficient permissions | Bạn không có quyền xem | Viewer không thoả điều kiện xem: **không có parent-link ACTIVE + audience scope khớp** (VEHICLE/SELECTED_VEHICLES/TOUR) và không phải staff (`LIVESTREAM_MANAGE`). *(Consent gate `LIVESTREAM_ACCESS` đã BỎ 2026-07-29 — không còn là "thiếu consent".)* |
| `LIV-003` | 409         | Livestream already running | Stream đang phát         | Guide tạo stream khi đang có 1 stream active         |
| `LIV-004` | 404         | Livestream not found       | Không tìm thấy luồng   | Truy cập luồng đã end hoặc không tồn tại        |

---

## 11. Quy trình Triển khai (Step-by-Step)

### 11.1. Prerequisites

- Đã cấu hình `.env` cho LiveKit Server (URL, API Key, Secret).
- Đã cấu hình `.env` cho Amazon S3 (Access Key, Secret Key, Region, Bucket).

### 11.2. Docker Compose (LiveKit Server)

```yaml
# docker-compose.yml
version: '3.9'
services:
  livekit:
    image: livekit/livekit-server:latest
    command: --config /etc/livekit.yaml
    ports:
      - "7880:7880"
      - "7881:7881"
      - "7882:7882/udp"
    environment:
      - LIVEKIT_KEYS=devkey:secret
    volumes:
      - ./livekit.yaml:/etc/livekit.yaml
  redis:
    image: redis:6-alpine
    ports:
      - "6379:6379"
```

### 11.3. Implementation Steps

```bash
# 1. Khởi động LiveKit và các service liên quan thông qua Docker
docker-compose up -d

# 2. Chạy Prisma migration cho Livestream models
npx prisma migrate dev --name init_livestream_tables

# 3. Cấu hình biến môi trường production AWS S3 để LiveKit Egress có quyền Push file
# AWS_ACCESS_KEY_ID=...
# AWS_SECRET_ACCESS_KEY=...
```

---

## 12. Rollback & Incident Runbook

### 12.1. Điều kiện kích hoạt Rollback (Trigger Conditions)

- Người dùng không thể vào phòng livestream do lỗi token hoặc livekit server down.
- File không được upload lên S3 sau khi tour kết thúc (> 5 lỗi liên tục).

### 12.2. Rollback Procedure

```bash
# Xóa bỏ các session pending bị lỗi
UPDATE livestream_sessions SET status = 'ENDED' WHERE status = 'LIVE';
```

---

## 13. Kịch bản Kiểm thử Chi tiết

(Xem chi tiết tại tài liệu `PHASE-4_Test-Spec.md` - `KTBMS-MEDIA-TDD-001_Media_LiveStream_Test_Plan.md`)

---

## 14. Phương pháp Xác minh

### 14.1. Database Inspection

```sql
SELECT id, status, s3_url FROM livestream_sessions WHERE tour_id = '[uuid]';
-- Expected s3_url to be populated after webhook received.
```

---

## 15. Mẫu thử thực tế (API Verification Samples)

```bash
# Khởi tạo Livestream (Tour Guide)
curl -X POST https://api.ventourkids.com/api/v1/livestreams/start \
  -H "Authorization: Bearer [GUIDE_JWT]" \
  -H "Content-Type: application/json" \
  -d '{"tourId": "uuid-v4"}'
```

---

## 16. Bảng tổng hợp phân quyền (Authorization Matrix)

| Endpoint                    | `GUEST` | `PARENT`   | `GUIDE` | `ADMIN` | `SYSTEM` |
| --------------------------- | --------- | ------------ | --------- | --------- | ---------- |
| `POST /livestreams/start` | ❌        | ❌           | ✅        | ❌        | ❌         |
| `GET /livestreams/watch`  | ❌        | ✅ (Consent) | ❌        | ✅ All    | ❌         |
| `POST /webhooks/livekit`  | ❌        | ❌           | ❌        | ❌        | ✅ Sig     |

---

## 17. AI Prompt Constraints (CASE 2.0)

| #  | Constraint                                                                                     | Source (ADR/BR) | Last Verified  |
| -- | ---------------------------------------------------------------------------------------------- | --------------- | -------------- |
| C1 | `Luôn sinh token LiveKit phân tách quyền PUBLISH (Guide) và SUBSCRIBE (Viewers)`        | `ADR-LIV-001` | `2026-06-24` |
| C2 | `Cấu hình Egress S3 phải bao gồm config AWS lấy từ dotenv`                             | `ADR-LIV-002` | `2026-06-24` |
| C3 | `Cập nhật s3Url PHẢI được xử lý bất đồng bộ qua Webhook, verify chữ ký SHA256` | `Security`    | `2026-06-24` |

---

## 🔗 NOTE THÊM MỚI (2026-07-30) — INTEGRATION: Livestream trong vòng đời tour

> **Mục đích:** livestream đã scope theo HDV rất tốt; phần còn thiếu là **gắn vòng đời tour** (tự dừng khi kết thúc) và **thông báo phụ huynh khi bắt đầu phát**. Hub: Operation Plan (`KTBMS-OPPLAN-EDS-002` §NOTE).

### Việc phải làm Ở PHÍA LIVESTREAM (module này)
1. **Auto-end khi plan COMPLETE (mục tiêu 6):** nghe `OperationPlanCompletedEvent(planId)` → **end mọi `LivestreamSession` status LIVE** thuộc tour (đóng phòng LiveKit, kích Egress hoàn tất → S3). Hiện `assertCanStartGuide` đã chặn start khi tour chưa IN_PROGRESS ✅, nhưng **không có listener auto-end** khi tour kết thúc.
2. **Notify-on-START (mục tiêu 5):** `LivestreamStartedEvent` **đã được publish** nhưng **chưa có listener** → notification. Cần nối: khi start, `resolveNotificationRecipientAccountIds(session)` (đã có, theo `audienceScope` VEHICLE/SELECTED_VEHICLES/TOUR) → gửi in-app notification (`NotificationType` phù hợp) cho phụ huynh audience. Phối hợp `KTBMS-NOT-EDS-001` §NOTE.
3. **Giữ nguyên (đã đúng — mẫu chuẩn cho các module khác):** `LivestreamAccessService.assertCanStartGuide` scope HDV↔xe (`guideProfile.id == vehicle.tourGuideProfileId`), parent watch theo parent-link + audience scope. **KHÔNG nới lỏng.**
4. **Gắn plan-item:** `livestream_sessions.operation_plan_item_id` đã có (pull `358e091`) — dùng để hiện "livestream theo checkpoint/chặng" trên UI HDV.

### ⚠️ 3 BƯỚC BẮT BUỘC trước khi code phần integration này
1. **Đọc lại code livestream hiện tại của bạn trên nhánh** và **so sánh với note này** — liệt kê: có listener plan-complete chưa, `LivestreamStartedEvent` có ai nghe chưa, scope start/watch đã đúng chưa.
2. **So sánh với kế hoạch develop của bạn** — auto-end + notify khớp/xung đột/bổ sung gì với backlog livestream?
3. **Phân tích kỹ note integration** và **cho ý kiến đánh giá**: rủi ro session LIVE bị treo khi tour kết thúc, cơ chế nghe event, phối hợp Notification, ước lượng công sức. Gửi đánh giá rồi mới code.
