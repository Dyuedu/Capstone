# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0

# Quy chuẩn Tài liệu Kỹ thuật và Đặc tả Hiện thực hóa

| Field                 | Value                   |
| --------------------- | ----------------------- |
| **Document ID** | `KTBMS-MEDIA-IMP-003` |
| **Version**     | `1.5`                 |
| **Date**        | `2026-08-05`          |
| **Status**      | `Reconciled to code`  |

> **✅ Đối chiếu code (2026-07-29):** VOD replay đã implement trong `LivestreamController` + `LivestreamService`: `GET /{tourId}/replays` (session ENDED có `s3Url`), `GET /replays/recent?limit=` (toàn platform, max 50), `GET /sessions/{sessionId}/replay-url` (presigned S3 **2 giờ**). Egress → S3 qua `LivestreamWebhookController` (LiveKit webhook). Error: `LIV-007` (replay session not found), `LIV-008` (recording chưa sẵn sàng / no vehicles). **Lưu ý:** consent gate `LIVESTREAM_ACCESS` cho phụ huynh đã BỎ (commit f99f132) — `LIV-002` không còn nghĩa "thiếu consent" (xem `KTBMS-MEDIA-IMP-001` banner).
> | **Document Owner** | `Backend Team`                     |
> | **Author**         | `Antigravity — AI Engineer`       |
> | **Reviewed by**    | `[Tech Lead] — Pending`           |
> | **DPO Sign-off**   | `[ ] Pending`                      |
> | **Approved by**    | `[Principal Architect] — Pending` |
> | **Last Review**    | `2026-08-05`                       |
> | **Based on EDS**   | `v2.0`                             |

---

## CHANGELOG

> **Policy 4.4 — Immutable History:** Không bao giờ xóa thông tin cũ. Mọi thay đổi phải ghi vào bảng này.

| Ngày      | Người thực hiện | Nội dung thay đổi                                                                                               |
| ---------- | ------------------- | ------------------------------------------------------------------------------------------------------------------ |
| 2026-07-20 | Chien               | Tạo tài liệu — EDS cho tính năng VOD Replay (xem lại video sau livestream)                                  |
| 2026-08-05 | Chien               | Rewrite §6 sequence diagrams in English to match code (ACL filter, accountId, egress webhook/poll, presigned URL) |
| 2026-08-05 | Chien               | Align §5 class diagram with canonical livestream package in IMP-001 (same English Mermaid diagram + SQL)          |
| 2026-08-05 | Chien               | Replace fat class diagram with VOD PlantUML + pointer to IMP-001 Domain/Live diagrams                              |
| 2026-08-05 | Chien               | Convert §6 VOD sequence diagrams + state machine to PlantUML (English)                                            |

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

> Tính năng **VOD Replay** (Video On Demand — Xem lại sau Livestream) cho phép người dùng có quyền truy cập xem lại bản ghi video của các phiên livestream đã kết thúc. Sau khi Tour Guide kết thúc phát sóng, LiveKit Egress tự động upload file MP4 lên Amazon S3 và cập nhật `s3Url` vào database qua Webhook. Frontend cung cấp trang danh sách phiên (`ReplayHistoryPage`) và trang xem video (`ReplayPlayerPage`) với custom HTML5 player.

| Field                           | Value                                                                                |
| ------------------------------- | ------------------------------------------------------------------------------------ |
| **Module Name**           | `Livestream VOD Replay`                                                            |
| **Bounded Context**       | `Media & Broadcasting`                                                             |
| **Data Classification**   | `Confidential` (chứa hình ảnh trẻ em trong video)                              |
| **Compliance Scope**      | `GDPR` / `PDPA` (Consent Policy — quyền xem video trẻ em)                     |
| **Upstream Dependencies** | `Livestream Core (KTBMS-MEDIA-IMP-001)`, `LiveKit Egress Webhook`, `Amazon S3` |
| **Downstream Consumers**  | `Frontend Web (ventourkid-web)`, `Media Management`                              |

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Requirement ID | Loại (BR/ADR/US) | Mô tả yêu cầu                                           | Thành phần Code                                             | Compliance Target | ADR liên quan |
| -------------- | ----------------- | ----------------------------------------------------------- | ------------------------------------------------------------- | ----------------- | -------------- |
| UC-LIV-03      | Business Rule     | Xem lại bản ghi Livestream sau khi kết thúc             | `LivestreamService.getReplaySessions()`                     | Consent Policy    | ADR-LIV-002    |
| UC-LIV-04      | Business Rule     | Sinh presigned URL an toàn từ S3 key                      | `LivestreamService.getReplayPresignedUrl()`                 | GDPR Art. 32      | ADR-VOD-001    |
| US-VOD-001     | User Story        | Parent xem lại video tour của con (có consent)           | `GET /{tourId}/replays` + `GET /sessions/{id}/replay-url` | PDPA              | ADR-LIV-001    |
| US-VOD-002     | User Story        | Admin/Tour Manager xem lại video bất kỳ                  | `LivestreamController.getReplaySessions()`                  | —                | —             |
| BR-VOD-001     | Business Rule     | URL presigned có thời hạn 2 giờ — không expose S3 key | `S3Presigner`                                               | GDPR Art. 32      | ADR-VOD-001    |
| BR-VOD-002     | Business Rule     | Danh sách replay chỉ gồm session ENDED có`s3Url`      | `findAllByTourIdAndStatusOrderByEndedAtDesc()`              | —                | —             |
| ADR-LIV-002    | Decision          | Tự động ghi vào Amazon S3 qua LiveKit Egress            | `LivestreamWebhookController.handleEgressEnded()`           | GDPR Art. 5.1(f)  | —             |
| ADR-VOD-001    | Decision          | Dùng AWS S3Presigner thay vì expose public S3 URL         | `S3Presigner` (AWS SDK v2)                                  | GDPR Art. 32      | —             |

---

## 3. Architecture Decision Records (ADR)

### ADR-VOD-001 — Sinh Presigned URL qua AWS S3Presigner thay vì Public URL

| Field                | Value                       |
| -------------------- | --------------------------- |
| **Status**     | `Accepted`                |
| **Deciders**   | `Tech Lead, Backend Team` |
| **Date**       | `2026-07-20`              |
| **Supersedes** | `N/A`                     |

#### Bối cảnh (Context)

Video ghi hình chứa hình ảnh trẻ em (Sensitive-PII). Cần cơ chế kiểm soát truy cập ở tầng lưu trữ — không phải chỉ ở tầng API. Nếu S3 bucket là public hoặc URL không có thời hạn, bất kỳ ai có link đều có thể xem video mà không qua authentication.

#### Các phương án đã xem xét (Options Considered)

| Phương án                        | Mô tả                                     | Ưu điểm                               | Nhược điểm                                             |
| ----------------------------------- | ------------------------------------------- | ---------------------------------------- | ---------------------------------------------------------- |
| A. Public S3 URL                    | Upload S3 public, trả URL thẳng           | + Đơn giản                            | - Không kiểm soát được ai xem, vi phạm GDPR Art. 32 |
| B. S3 Presigned URL (Được chọn) | Sinh URL có chữ ký, hết hạn sau 2 giờ | + Kiểm soát truy cập, tuân thủ GDPR | - URL hết hạn cần refresh, phức tạp hơn một chút   |
| C. CloudFront Signed URL            | Dùng CloudFront + signed cookie            | + Cache tốt hơn                        | - Chi phí cao hơn, cần setup CloudFront distribution    |

#### Quyết định (Decision)

> Chọn **Phương án B — AWS S3Presigner** vì cân bằng tốt nhất giữa bảo mật và chi phí triển khai. URL 2 giờ đủ dài cho 1 phiên xem (tour thường ≤ 4 giờ nhưng video highlight ngắn hơn). Frontend sử dụng `staleTime = 90 phút` để tự refresh trước khi hết hạn.

#### Hệ quả (Consequences)

**Tích cực:**

- S3 bucket vẫn private, không có URL công khai nào tồn tại lâu dài
- Mỗi lần xem phải thông qua backend API (có JWT validation) → có thể audit được
- Tuân thủ GDPR Art. 32 (Security of processing)

**Tiêu cực / Trade-offs:**

- Frontend phải xử lý refresh URL khi hết hạn — giải pháp: `staleTime = 90 phút` trong `useReplayPlayer.js`
- Backend tạo S3Presigner mới mỗi request (stateless, không cache) — chấp nhận được vì tần suất thấp

**Compliance Impact:**

- GDPR Art. 32: Presigned URL đảm bảo "appropriate technical measures" cho dữ liệu video chứa ảnh trẻ em
- PDPA: Cùng yêu cầu kiểm soát truy cập với nội dung liên quan đến trẻ em

---

### ADR-VOD-002 — S3 Key Format từ LiveKit Webhook

| Field                | Value            |
| -------------------- | ---------------- |
| **Status**     | `Accepted`     |
| **Deciders**   | `Backend Team` |
| **Date**       | `2026-07-20`   |
| **Supersedes** | `N/A`          |

#### Bối cảnh (Context)

`LivestreamWebhookController.handleEgressEnded()` lấy URL từ `r.getFilename()` — đây là **S3 key** (`recordings/tourId/timestamp.mp4`), không phải full HTTPS URL. Cần xác định cách dùng giá trị này để sinh presigned URL.

#### Quyết định (Decision)

> Trường `s3Url` trong `LivestreamSession` được dùng trực tiếp làm **S3 object key** (không phải full URL). Method `getReplayPresignedUrl()` truyền giá trị này vào `GetObjectRequest.builder().key(s3Key)` cùng với `awsBucketName` lấy từ `@Value`.

#### Hệ quả (Consequences)

**Tích cực:** Đơn giản, không cần parse URL phức tạp.

**Tiêu cực / Trade-offs:**

- Nếu LiveKit thay đổi format trả về (toàn bộ S3 URI `s3://bucket/key`), cần cập nhật webhook handler để chỉ lưu phần `key`.
- Hiện tại không có validation format key trong webhook handler — cần thêm log cảnh báo nếu `s3Key` bắt đầu bằng `s3://`.

---

## 4. Non-Functional Requirements & SLA

### 4.1. Performance & Availability

| Category           | Requirement                             | Target SLA                 | Measurement Method | Compliance Basis |
| ------------------ | --------------------------------------- | -------------------------- | ------------------ | ---------------- |
| Latency — List    | `GET /{tourId}/replays` (p99)         | `< 200ms`                | Actuator metrics   | —               |
| Latency — Presign | `GET /sessions/{id}/replay-url` (p99) | `< 500ms` (gọi AWS SDK) | Actuator metrics   | —               |
| Availability       | Uptime API replay                       | `99.9%`                  | Uptime monitor     | —               |
| S3 Presigner       | URL generation per request              | Stateless, không cache    | —                 | GDPR Art. 32     |

### 4.2. Data Integrity & Retention

| Category          | Requirement                      | Target                                                        | Verification Method | Compliance Basis |
| ----------------- | -------------------------------- | ------------------------------------------------------------- | ------------------- | ---------------- |
| Video retention   | File MP4 trên S3                | Theo policy Data Retention (xem`DataRetentionPoliciesPage`) | S3 lifecycle rules  | GDPR Art. 5.1(e) |
| s3Url integrity   | Không null sau Egress completed | `hasRecording = true` chỉ khi s3Url != null                | DB query            | —               |
| Presigned URL TTL | Hết hạn đúng 2 giờ          | AWS SLA                                                       | Test manual         | GDPR Art. 32     |

### 4.3. Security

| Category      | Requirement                         | Target                              | Verification Method          | Compliance Basis |
| ------------- | ----------------------------------- | ----------------------------------- | ---------------------------- | ---------------- |
| S3 bucket     | Không public                       | Private bucket policy               | AWS Console check            | GDPR Art. 32     |
| Presigned URL | Có chữ ký AWS Sig V4             | Time-limited                        | cURL với expired URL → 403 | GDPR Art. 32     |
| API auth      | JWT Bearer bắt buộc               | Spring Security                     | Test không có token → 401 | PDPA             |
| Video URL     | Không expose S3 key trong response | `presignedUrl` chỉ là HTTPS URL | Response inspection          | GDPR Art. 32     |

### 4.4. Scalability & Capacity Planning

> Tải dự kiến: 50 tours/ngày, mỗi tour tối đa 3 phiên replay/tháng. `GET /replays` rất nhẹ (query DB đơn giản). `GET /replay-url` gọi AWS SDK — latency phụ thuộc vào vùng AWS (ap-southeast-1). Không cần scale đặc biệt.

---

## 5. Static Modeling (Mô hình Tĩnh)

### 5.1. Class Diagrams (PlantUML) — shared with IMP-001

> Full set (Domain / Live / VOD): `KTBMS-MEDIA-IMP-001` §5.1.
> Below is the **VOD-focused** diagram only (English PlantUML).

```plantuml
@startuml Livestream_Class_VOD
skinparam classAttributeIconSize 0
skinparam backgroundColor #FAFAFA
skinparam ClassBorderColor #2E75B6
skinparam ClassHeaderBackgroundColor #D5E8F0

class LivestreamController {
  + getReplaySessions(...)
  + getRecentReplays(...)
  + getReplayPresignedUrl(...)
}

class LivestreamWebhookController {
  + handleLiveKitWebhook(...)
}

class LivestreamService {
  + getReplaySessions(...)
  + getRecentReplays(...)
  + getReplayPresignedUrl(...)
  + handleEgressEndedWebhook(...)
}

class LivestreamAccessService {
  + canWatchSession(...)
  + assertCanWatch(...)
}

interface LivestreamSessionRepository <<JpaRepository>> {
  + findAllByTourIdAndStatusOrderByEndedAtDesc(...)
  + findByEgressId(...)
  + findRecentEndedWithRecording(...)
}

class LivestreamSession {
  + status : ENDED
  + s3Url : String
  + recordingReadyAt : Instant
  + recordingRetentionExpiresAt : Instant
}

class ReplaySessionResponse <<record>> {
  + id : UUID
  + hasRecording : boolean
  + durationSeconds : long
}

class ReplayUrlResponse <<record>> {
  + sessionId : UUID
  + presignedUrl : String
  + expiresAt : Instant
}

class S3Presigner <<AWS SDK v2>> {
  + presignGetObject(...)
}

LivestreamController --> LivestreamService
LivestreamWebhookController --> LivestreamService : egress_ended
LivestreamService --> LivestreamAccessService : ACL filter
LivestreamService --> LivestreamSessionRepository
LivestreamService ..> S3Presigner : per replay-url
LivestreamService ..> ReplaySessionResponse : produces
LivestreamService ..> ReplayUrlResponse : produces
LivestreamSessionRepository ..> LivestreamSession

note bottom of LivestreamSession
  Playable when status=ENDED
  AND s3Url is set
end note

@enduml
```

> **VOD focus:** list/filter via `canWatchSession` → play via `getReplayPresignedUrl` + `S3Presigner` → `s3Url` set by webhook/poll `handleEgressEndedWebhook`.

### 5.2. Data Structure — Entity `LivestreamSession` (+ audience)

```sql
CREATE TABLE livestream_sessions (
    id                              UUID PRIMARY KEY,
    tour_id                         UUID NOT NULL,
    operation_vehicle_id            UUID,
    checkpoint_id                   UUID,
    operation_plan_item_id          UUID,
    audience_scope                  VARCHAR(32) NOT NULL DEFAULT 'VEHICLE',
    guide_id                        UUID NOT NULL,
    livekit_room_id                 VARCHAR(255) NOT NULL UNIQUE,
    title                           VARCHAR(255),
    description                     TEXT,
    egress_id                       VARCHAR(255),
    thumbnail_url                   TEXT,
    status                          VARCHAR(32) NOT NULL DEFAULT 'PENDING',
    s3_url                          TEXT,              -- set when egress completes
    recording_ready_at              TIMESTAMPTZ,
    recording_retention_expires_at  TIMESTAMPTZ,
    recording_retention_days        INTEGER,
    recording_retention_policy      VARCHAR(64),
    viewer_count                    INTEGER NOT NULL DEFAULT 0,
    interactions                    JSONB NOT NULL DEFAULT '[]',
    started_at                      TIMESTAMPTZ,
    ended_at                        TIMESTAMPTZ,
    created_at                      TIMESTAMPTZ NOT NULL,
    updated_at                      TIMESTAMPTZ NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_livestream_sessions_tour_status
    ON livestream_sessions (tour_id, status, ended_at DESC);

CREATE TABLE livestream_session_audiences (
    id                   UUID PRIMARY KEY,
    session_id           UUID NOT NULL,
    operation_vehicle_id UUID NOT NULL,
    created_at           TIMESTAMPTZ NOT NULL
);
```

---

## 6. Dynamic Modeling (Mô hình Động)

> Sequences below are reconciled to `LivestreamController` / `LivestreamService` / `LivestreamAccessService` / `LivestreamWebhookController` (2026-08-05).
> Labels are in **English**. Format: **PlantUML**.

### 6.1. Sequence Diagram — List Replay Sessions (Happy Path)

```plantuml
@startuml VOD_List_Replays
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA
autonumber

actor       "Viewer (Parent / Staff)" as Viewer
participant "LivestreamController"    as API
participant "LivestreamService"       as Svc
participant "LivestreamAccessService" as Access
database    "PostgreSQL"              as DB

Viewer -> API : GET /api/v1/livestreams/{tourId}/replays\nAuthorization: Bearer {JWT}
API -> Svc : getReplaySessions(tourId, accountId)
Svc -> DB : findAllByTourIdAndStatusOrderByEndedAtDesc(tourId, ENDED)
DB --> Svc : List LivestreamSession

loop Each session
  Svc -> Access : canWatchSession(accountId, session)
  alt Allowed
    Svc -> Svc : map → ReplaySessionResponse\n(durationSeconds, hasRecording = s3Url != null)
  else Denied
    Svc -> Svc : skip session
  end
end

Svc --> API : List ReplaySessionResponse (ACL-filtered)
API --> Viewer : 200 OK {"data": [...]}

@enduml
```

### 6.2. Sequence Diagram — Get Presigned Replay URL (Happy Path)

```plantuml
@startuml VOD_Get_Presigned_URL
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA
autonumber

actor       "Viewer"                  as Viewer
participant "LivestreamController"    as API
participant "LivestreamService"       as Svc
participant "LivestreamAccessService" as Access
database    "PostgreSQL"              as DB
participant "S3Presigner (AWS SDK)"   as S3

Viewer -> API : GET /api/v1/livestreams/sessions/{sessionId}/replay-url\nAuthorization: Bearer {JWT}
API -> Svc : getReplayPresignedUrl(sessionId, accountId)
Svc -> DB : findById(sessionId)
DB --> Svc : LivestreamSession
Svc -> Access : assertCanWatch(accountId, session)

alt s3Url is null
  Svc --> API : AppException LIV-008
  API --> Viewer : 404 Recording is not ready yet
else Recording ready
  Svc -> S3 : presignGetObject(bucket, key from s3Url, TTL ≈ 2h)
  S3 --> Svc : HTTPS presigned URL (SigV4)
  Svc -> DB : audit REPLAY_URL_ISSUED
  Svc --> API : ReplayUrlResponse { url, expiresAt, ... }
  API --> Viewer : 200 OK
  Viewer -> S3 : GET MP4 via presigned URL (player)
end

@enduml
```

### 6.3. Sequence Diagram — Error Path: Recording Not Ready

```plantuml
@startuml VOD_Error_Recording_Not_Ready
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA
autonumber

actor       "Viewer"               as Viewer
participant "LivestreamController" as API
participant "LivestreamService"    as Svc
database    "PostgreSQL"           as DB

Viewer -> API : GET /api/v1/livestreams/sessions/{sessionId}/replay-url
API -> Svc : getReplayPresignedUrl(sessionId, accountId)
Svc -> DB : findById(sessionId) → session.s3Url = null
Svc --> API : AppException("LIV-008", 404)
API --> Viewer : 404 {"error":{"code":"LIV-008",\n"message":"Recording is not ready yet."}}

@enduml
```

### 6.4. Sequence Diagram — Egress Ended → Recording Ready (Webhook + Poll Fallback)

```plantuml
@startuml VOD_Egress_Ended_Recording_Ready
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA
autonumber

participant "LiveKit Egress"              as LiveKit
participant "Amazon S3"                   as S3
participant "LivestreamWebhookController" as WH
participant "LivestreamService"           as Svc
participant "LiveKitAdminClient"          as LK
database    "PostgreSQL"                  as DB

note over LiveKit, DB
  After stopLivestream: stopEgress + status=ENDED
end note

LiveKit -> S3 : Upload composite MP4

par Preferred — LiveKit webhook
  LiveKit -> WH : POST /api/v1/webhooks/livekit\nevent=egress_ended + signature
  WH -> WH : WebhookReceiver.verify(signature)
  WH -> Svc : handleEgressEndedWebhook(egressId, s3Key/url)
  Svc -> DB : UPDATE s3Url, recordingReadyAt, retentionExpiresAt
else Fallback — async poll after stop
  loop Until COMPLETE or timeout
    Svc -> LK : fetchCompletedEgressS3Key(egressId)
    LK -> LiveKit : listEgress
    alt COMPLETE with file
      Svc -> Svc : handleEgressEndedWebhook(egressId, filename)
      Svc -> DB : UPDATE s3Url + retention metadata
    end
  end
end

note over DB
  hasRecording becomes true
  → replay-url can be issued
end note

@enduml
```

### 6.5. State Machine — Session Status and VOD Availability

```plantuml
@startuml VOD_Session_StateMachine
skinparam backgroundColor #FAFAFA
skinparam StateBackgroundColor #D5E8F0
skinparam StateBorderColor #2E75B6

[*] --> PENDING : Guide creates / plans session
PENDING --> LIVE : Guide starts publish
LIVE --> ENDED : stopLivestream()\nstopEgress + deleteRoom\n[endedAt set]
ENDED --> ENDED_WITH_RECORDING : egress_ended webhook or poll\n[s3Url set → hasRecording=true]
LIVE --> ERROR : LiveKit / egress failure

state ENDED_WITH_RECORDING : Logical UI state only\n(status=ENDED AND s3Url IS NOT NULL)

note right of ENDED
  Replay list may show session
  with hasRecording=false
  → UI: "Processing..."
end note

note right of ENDED_WITH_RECORDING
  Presigned URL can be issued
end note

@enduml
```

> **Invariant:**
>
> - `s3Url` is set only via `handleEgressEndedWebhook()` (webhook or poll) — not from other public APIs
> - Session rows are append-only (no hard delete of replay history)
> - `ENDED_WITH_RECORDING` is **not** a DB enum — it is a UI/logical state (`status=ENDED AND s3Url IS NOT NULL`)

---

## 7. Domain Event Catalog

### 7.1. Events Published (Phát ra)

| Event Name                    | Trigger                                         | Publisher                       | Subscriber(s)                     | Payload Schema | Async?              |
| ----------------------------- | ----------------------------------------------- | ------------------------------- | --------------------------------- | -------------- | ------------------- |
| `LivestreamEgressCompleted` | `handleEgressEndedWebhook()` cập nhật s3Url | `LivestreamWebhookController` | `MediaManagement` (tương lai) | Xem §7.3      | No (sync DB update) |

### 7.2. Events Consumed (Tiêu thụ)

| Event Name       | Source                   | Handler                                             | Action thực hiện                                                                |
| ---------------- | ------------------------ | --------------------------------------------------- | --------------------------------------------------------------------------------- |
| `egress_ended` | LiveKit Server (Webhook) | `LivestreamWebhookController.handleEgressEnded()` | Set`s3Url` vào `LivestreamSession`, cập nhật `status = ENDED` nếu chưa |

### 7.3. Payload Schema

```typescript
// LivestreamEgressCompleted (internal state change — không phải message broker)
interface EgressCompletedPayload {
  sessionId: string;      // UUID
  egressId: string;       // LiveKit Egress Job ID
  s3Key: string;          // S3 object key, vd: "recordings/tourId/timestamp.mp4"
  endedAt: string;        // ISO 8601
}

// ReplaySessionResponse (API response)
interface ReplaySessionResponse {
  id: string;             // UUID
  tourId: string;         // UUID
  guideId: string;        // UUID
  title: string | null;
  description: string | null;
  thumbnailUrl: string | null; // base64 JPEG
  startedAt: string;      // ISO 8601
  endedAt: string;        // ISO 8601
  durationSeconds: number; // -1 nếu không tính được
  hasRecording: boolean;  // true khi s3Url != null
}

// ReplayUrlResponse (API response)
interface ReplayUrlResponse {
  sessionId: string;      // UUID
  presignedUrl: string;   // HTTPS URL với AWS Sig V4
  expiresAt: string;      // ISO 8601 — 2 giờ sau khi tạo
  title: string | null;
  startedAt: string;
  endedAt: string;
  durationSeconds: number;
}
```

---

## 8. Interface Specification (Đặc tả Giao diện)

### 8.1. Service Interface

```java
// LivestreamService — VOD Replay methods
// @version 1.0
// @since 2026-07-20

/**
 * Lấy danh sách phiên livestream đã kết thúc của một tour.
 *
 * @param tourId UUID của tour
 * @return List<ReplaySessionResponse> sắp xếp mới nhất trước
 */
public List<ReplaySessionResponse> getReplaySessions(UUID tourId);

/**
 * Sinh presigned S3 URL để phát video replay.
 *
 * @param sessionId UUID của phiên
 * @return ReplayUrlResponse chứa presignedUrl + expiresAt
 * @throws AppException LIV-007 (404) nếu session không tồn tại
 * @throws AppException LIV-008 (404) nếu s3Url chưa có (recording chưa xong)
 */
public ReplayUrlResponse getReplayPresignedUrl(UUID sessionId);
```

### 8.2. Repository Interface

```java
// LivestreamSessionRepository — method mới
// @version 1.1 (thêm method vào v1.0 hiện có)

/**
 * Lấy danh sách phiên ENDED theo tourId, mới nhất trước.
 */
List<LivestreamSession> findAllByTourIdAndStatusOrderByEndedAtDesc(
    UUID tourId, LivestreamStatus status);
```

### 8.3. Frontend Hook Interface

```typescript
// useReplaySessions.js
// @version 1.0
function useReplaySessions(tourId: string): UseQueryResult<ReplaySessionResponse[]>

// useReplayPlayer.js
// @version 1.0
// staleTime: 90 phút (URL hết hạn sau 2h, refresh trước 30 phút)
function useReplayPlayer(sessionId: string): UseQueryResult<ReplayUrlResponse>
```

---

## 9. API Specification

### 9.1. Endpoints Table

| Method  | Path                                                    | Auth Level | Required Roles                            | Rate Limit | Idempotent? |
| ------- | ------------------------------------------------------- | ---------- | ----------------------------------------- | ---------- | ----------- |
| `GET` | `/api/v1/livestreams/{tourId}/replays`                | JWT Bearer | All authenticated                         | 300/min    | Yes         |
| `GET` | `/api/v1/livestreams/sessions/{sessionId}/replay-url` | JWT Bearer | All authenticated (backend check consent) | 60/min     | Yes         |

### 9.2. Request / Response Schemas

#### `GET /api/v1/livestreams/{tourId}/replays` — Danh sách replay

**Path Parameters:**

- `tourId` (UUID, required) — UUID của tour cần lấy danh sách replay

**Response — 200 OK (Happy Path):**

```json
{
  "status": 200,
  "message": "Replay sessions retrieved",
  "data": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "tourId": "tour-uuid-here",
      "guideId": "guide-uuid-here",
      "title": "Buổi tham quan Bảo tàng Lịch sử",
      "description": null,
      "thumbnailUrl": "/9j/4AAQSkZJRgAB...",
      "startedAt": "2026-07-20T07:00:00.000Z",
      "endedAt": "2026-07-20T09:30:00.000Z",
      "durationSeconds": 9000,
      "hasRecording": true
    }
  ]
}
```

**Response — 200 OK (Không có phiên nào):**

```json
{
  "status": 200,
  "message": "Replay sessions retrieved",
  "data": []
}
```

---

#### `GET /api/v1/livestreams/sessions/{sessionId}/replay-url` — Presigned URL

**Path Parameters:**

- `sessionId` (UUID, required) — UUID của phiên cần lấy URL

**Response — 200 OK (Happy Path):**

```json
{
  "status": 200,
  "message": "Replay URL generated",
  "data": {
    "sessionId": "550e8400-e29b-41d4-a716-446655440000",
    "presignedUrl": "https://your-bucket.s3.ap-southeast-1.amazonaws.com/recordings/tour-uuid/1753049376.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=...&X-Amz-Expires=7200&...",
    "expiresAt": "2026-07-20T11:00:00.000Z",
    "title": "Buổi tham quan Bảo tàng Lịch sử",
    "startedAt": "2026-07-20T07:00:00.000Z",
    "endedAt": "2026-07-20T09:30:00.000Z",
    "durationSeconds": 9000
  }
}
```

**Response — 404 Not Found (Session không tồn tại):**

```json
{
  "status": 404,
  "error": {
    "code": "LIV-007",
    "message": "Replay session not found"
  }
}
```

**Response — 404 Not Found (Recording chưa sẵn sàng):**

```json
{
  "status": 404,
  "error": {
    "code": "LIV-008",
    "message": "Recording is not ready yet. Please try again later."
  }
}
```

---

## 10. Bảng mã lỗi (Error Codes)

| Code        | HTTP Status | Message (EN)               | Message (VI)                          | Trigger Condition                                                                                                                          |
| ----------- | ----------- | -------------------------- | ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| `LIV-007` | 404         | Replay session not found   | Không tìm thấy phiên xem lại     | `sessionId` không tồn tại trong DB                                                                                                    |
| `LIV-008` | 404         | Recording is not ready yet | Video chưa sẵn sàng, thử lại sau | Session tồn tại nhưng`s3Url = null` (Egress chưa hoàn thành)                                                                       |
| `LIV-001` | 401         | Unauthorized               | Chưa đăng nhập                    | Không có JWT hoặc JWT hết hạn                                                                                                         |
| `LIV-002` | 403         | Insufficient permissions   | Không đủ quyền                    | Viewer không thoả parent-link ACTIVE + audience scope (không phải staff).*(Consent gate `LIVESTREAM_ACCESS` đã BỎ 2026-07-29.)* |

> **Lưu ý:** Các mã `LIV-001` đến `LIV-006` đã được định nghĩa trong `KTBMS-MEDIA-IMP-001`. Tính năng VOD Replay thêm `LIV-007` và `LIV-008`.

---

## 11. Quy trình Triển khai (Step-by-Step)

### 11.1. Prerequisites

- [X] ADR-VOD-001 đã được Accepted
- [X] ADR-LIV-002 (LiveKit Egress → S3) đã hoạt động
- [X] AWS SDK S3 v2 (`software.amazon.awssdk:s3:2.25.11`) đã có trong `pom.xml`
- [X] Biến môi trường `aws.access-key`, `aws.secret-key`, `aws.region`, `aws.bucket-name` đã cấu hình
- [ ] DPO xem xét vì video chứa hình ảnh trẻ em (PII)

### 11.2. Pre-Migration Checklist

> **Không cần migration DB** — tính năng replay tái sử dụng bảng `livestream_sessions` hiện có. Chỉ thêm index nếu chưa có.

- [ ] Kiểm tra index `idx_livestream_sessions_tour_status` đã tồn tại:

```sql
SELECT indexname FROM pg_indexes
WHERE tablename = 'livestream_sessions'
  AND indexdef LIKE '%tour_id%status%';
```

- [ ] Nếu chưa có, thêm index:

```sql
CREATE INDEX idx_livestream_sessions_tour_status
    ON livestream_sessions (tour_id, status, ended_at DESC);
```

### 11.3. Implementation Steps

#### Chặng 1 — Backend: Repository + DTOs + Service

Files đã implement:

- `LivestreamSessionRepository.java` — thêm `findAllByTourIdAndStatusOrderByEndedAtDesc()`
- `ReplaySessionResponse.java` — DTO mới
- `ReplayUrlResponse.java` — DTO mới
- `LivestreamService.java` — thêm `getReplaySessions()`, `getReplayPresignedUrl()`, `mapReplaySession()`

#### Chặng 2 — Backend: Controller Endpoints

```java
// Hai endpoint đã thêm vào LivestreamController.java:
// GET /{tourId}/replays
// GET /sessions/{sessionId}/replay-url
```

#### Chặng 3 — Frontend: API + Hooks

Files đã implement:

- `livestreamApi.js` — thêm `getReplaySessions()`, `getReplayPresignedUrl()`
- `useReplaySessions.js` — React Query hook, staleTime 1 phút
- `useReplayPlayer.js` — React Query hook, staleTime 90 phút

#### Chặng 4 — Frontend: Pages + Router

Files đã implement:

- `ReplayHistoryPage.jsx` — danh sách replay card
- `ReplayPlayerPage.jsx` — custom HTML5 video player
- `VideoPlayer.jsx` — thêm prop `onViewReplay` + nút "📼 Xem lại video"
- `LivestreamViewerPage.jsx` — truyền `onViewReplay`
- `router.jsx` — 2 route mới

#### Chặng 5 — Verification sau deploy

```bash
# Kiểm tra endpoint replays
curl -X GET https://[host]/api/v1/livestreams/{tourId}/replays \
  -H "Authorization: Bearer [JWT_TOKEN]"
# Expected: 200 OK, data: []

# Kiểm tra presigned URL (cần sessionId có s3Url)
curl -X GET https://[host]/api/v1/livestreams/sessions/{sessionId}/replay-url \
  -H "Authorization: Bearer [JWT_TOKEN]"
# Expected: 200 OK, data.presignedUrl chứa X-Amz-Algorithm

# Kiểm tra URL có chơi được không
# Mở presignedUrl trong browser → video phát
```

### 11.4. Deployment Checklist

- [ ] Build backend thành công (`mvn package`)
- [ ] 2 endpoint mới trả 200 (không có recording) hoặc 404 với mã lỗi đúng
- [ ] Frontend build thành công (`npm run build`)
- [ ] Route `/tours/:tourId/livestream/history` render không lỗi
- [ ] Route `/tours/:tourId/livestream/sessions/:sessionId/replay` render không lỗi
- [ ] Khi stream ENDED: nút "📼 Xem lại video" hiển thị trong VideoPlayer

---

## 12. Rollback & Incident Runbook

### 12.1. Điều kiện kích hoạt Rollback

| Điều kiện                                       | Ngưỡng                | Người quyết định |
| -------------------------------------------------- | ----------------------- | --------------------- |
| Error rate`GET /replays`                         | > 5% trong 5 phút      | On-call Engineer      |
| Presigned URL không hợp lệ (video không phát) | Bất kỳ case báo cáo | Backend Lead          |
| S3 credentials lộ trong log                       | Bất kỳ                | Tech Lead + DPO       |
| Frontend crash tại`/history` hoặc `/replay`  | Bất kỳ                | Frontend Lead         |

### 12.2. Rollback Procedure

```bash
# Bước 1: Revert backend — xóa 2 endpoint mới (không cần rollback DB)
git revert [commit-hash-backend]
mvn package && kubectl rollout restart deployment/ventourkid-api

# Bước 2: Revert frontend
git revert [commit-hash-frontend]
npm run build && kubectl rollout restart deployment/ventourkid-web

# Bước 3: Verify
curl https://[host]/api/v1/livestreams/{tourId}/replays
# Expected: 404 Not Found (endpoint không còn tồn tại)

# Bước 4: Remove index nếu đã thêm (optional, không breaking)
-- DROP INDEX IF EXISTS idx_livestream_sessions_tour_status;
```

### 12.3. Notification Protocol

| Thời điểm         | Người nhận | Kênh              | Template                                                         |
| -------------------- | ------------- | ------------------ | ---------------------------------------------------------------- |
| Ngay khi phát hiện | On-call team  | Slack`#incident` | "🚨 VOD Replay incident: [mô tả]"                              |
| Trong 30 phút       | DPO           | Email              | Bắt buộc nếu presigned URL bị lộ (liên quan video trẻ em) |

### 12.4. Post-Incident Review

- **Timeline:** Khi nào phát hiện, ai phát hiện, hành động từng bước
- **Root Cause:** Lỗi logic, lỗi config AWS, hay lỗi LiveKit webhook?
- **Impact:** Số user không xem được video, thời gian downtime
- **Prevention:** Thêm integration test, add monitoring cho `GET /replay-url` latency

---

## 13. Kịch bản Kiểm thử Chi tiết

> **Policy (EDS v2.0):** Test data phân loại `SYNTHETIC` — không dùng PII thật.

### 13.1. Unit Tests

#### TC-UNIT-VOD-001 — `getReplaySessions` trả về danh sách đúng format

```gherkin
Feature: VOD Replay Session List
  Background:
    Given test data classification: SYNTHETIC
    And DB có 3 session với tourId = "tour-001":
      - session-1: status=ENDED, s3Url="recordings/tour-001/1.mp4", endedAt=T-1h
      - session-2: status=ENDED, s3Url=null, endedAt=T-2h
      - session-3: status=LIVE, s3Url=null
    And 1 session với tourId = "tour-002": status=ENDED

  Scenario: Chỉ lấy session ENDED của đúng tourId, sắp xếp mới nhất trước
    Given tourId = "tour-001"
    When getReplaySessions("tour-001") được gọi
    Then trả về 2 phần tử
    And phần tử đầu tiên có id = "session-1" (mới hơn)
    And phần tử thứ nhất có hasRecording = true
    And phần tử thứ hai có hasRecording = false
    And không chứa session của "tour-002"
    And không chứa session LIVE
```

**Hàm được test:** `LivestreamService.getReplaySessions(UUID tourId)`
**Invariant kiểm tra:** Chỉ `status=ENDED`, đúng `tourId`, sắp xếp `endedAt DESC`

---

#### TC-UNIT-VOD-002 — `getReplayPresignedUrl` trả về URL hợp lệ

```gherkin
Feature: VOD Replay Presigned URL Generation
  Background:
    Given test data classification: SYNTHETIC

  Scenario: Session có s3Url → trả về presigned URL
    Given session "session-with-recording":
      - status = ENDED
      - s3Url = "recordings/tour-001/1753049376.mp4"
    When getReplayPresignedUrl("session-with-recording") được gọi
    Then trả về ReplayUrlResponse
    And presignedUrl bắt đầu bằng "https://"
    And presignedUrl chứa "X-Amz-Expires=7200"
    And expiresAt = now + 2 giờ (±10 giây)
    And durationSeconds = endedAt - startedAt

  Scenario: Session không có s3Url → LIV-008
    Given session "session-no-recording":
      - status = ENDED
      - s3Url = null
    When getReplayPresignedUrl("session-no-recording") được gọi
    Then throw AppException với code "LIV-008"
    And HTTP status = 404

  Scenario: Session không tồn tại → LIV-007
    Given sessionId = "non-existent-uuid"
    When getReplayPresignedUrl("non-existent-uuid") được gọi
    Then throw AppException với code "LIV-007"
    And HTTP status = 404
```

### 13.2. Integration Tests

#### TC-INT-VOD-001 — Luồng hoàn chỉnh: Webhook → Replay

```gherkin
  Scenario: Egress webhook cập nhật s3Url → replay available
    Given test data classification: SYNTHETIC
    And database có session "session-A": status=ENDED, s3Url=null
    When POST /api/v1/webhooks/livekit với egress_ended event
      { egressId: "session-A.egressId", filename: "recordings/tour-001/test.mp4" }
    Then database.session-A.s3Url = "recordings/tour-001/test.mp4"
    And GET /api/v1/livestreams/{tourId}/replays trả về session-A với hasRecording=true
```

### 13.3. E2E / Security Tests

#### TC-E2E-VOD-001 — Viewer xem danh sách replay

```gherkin
  Scenario: Authenticated user xem danh sách replay
    Given test data classification: SYNTHETIC
    And user "parent-001" đã đăng nhập, có JWT hợp lệ
    When GET /api/v1/livestreams/{tourId}/replays được gọi với:
      | Header        | Value              |
      | Authorization | Bearer {token}     |
    Then response status là 200
    And response body là array (có thể rỗng)

  Scenario: Unauthenticated access → 401
    Given không có Authorization header
    When GET /api/v1/livestreams/{tourId}/replays được gọi
    Then response status là 401

  Scenario: Presigned URL hết hạn → video không phát được
    Given presigned URL đã được tạo với X-Amz-Expires=7200
    When URL được dùng sau 2 giờ
    Then S3 trả về 403 Forbidden với RequestExpired error
    And frontend hiển thị nút "Thử lại" để fetch URL mới
```

---

## 14. Phương pháp Xác minh

### 14.1. Database Inspection

```sql
-- Verify session có s3Url sau khi Egress hoàn thành
SELECT id, status, s3_url, ended_at
FROM livestream_sessions
WHERE tour_id = 'your-tour-uuid'
  AND status = 'ENDED'
ORDER BY ended_at DESC;

-- Kiểm tra index đã tạo
SELECT indexname, indexdef
FROM pg_indexes
WHERE tablename = 'livestream_sessions'
  AND indexname LIKE '%tour_status%';

-- Verify không có session LIVE lẫn trong kết quả
SELECT COUNT(*) FROM livestream_sessions
WHERE tour_id = 'your-tour-uuid'
  AND status != 'ENDED';
-- Expected: có thể > 0 nhưng không được xuất hiện trong GET /replays
```

### 14.2. AWS Presigned URL Verification

```bash
# Verify presigned URL hợp lệ (chơi được)
PRESIGNED_URL=$(curl -s -H "Authorization: Bearer $JWT" \
  https://[host]/api/v1/livestreams/sessions/$SESSION_ID/replay-url \
  | jq -r '.data.presignedUrl')

# Test download headers (không download toàn bộ)
curl -I "$PRESIGNED_URL"
# Expected: HTTP/2 200, Content-Type: video/mp4

# Verify URL hết hạn sau 2h
EXPIRES=$(echo "$PRESIGNED_URL" | grep -oP 'X-Amz-Expires=\K[0-9]+')
echo "Expires in: $EXPIRES seconds"
# Expected: 7200

# Verify S3 key không bị expose trong response
curl -s -H "Authorization: Bearer $JWT" \
  https://[host]/api/v1/livestreams/sessions/$SESSION_ID/replay-url \
  | jq '.data.presignedUrl' | grep -v "^https://"
# Expected: no output (URL phải bắt đầu bằng https://)
```

### 14.3. Frontend Verification

```bash
# Verify 2 route mới có trong bundle
grep -r "ReplayHistoryPage\|ReplayPlayerPage" \
  ventourkid-web/src/app/router.jsx
# Expected: 2 matches

# Verify staleTime đúng
grep -A5 "staleTime" \
  ventourkid-web/src/features/livestream/hooks/useReplayPlayer.js
# Expected: 5_400_000 (90 phút)
```

---

## 15. Mẫu thử thực tế (API Verification Samples)

### 15.1. Happy Path

```bash
# Lấy JWT trước
JWT=$(curl -s -X POST https://[host]/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"test@example.com","password":"testpassword"}' \
  | jq -r '.data.accessToken')

TOUR_ID="your-tour-uuid"
SESSION_ID="your-session-uuid"

# [1] Lấy danh sách replay
curl -X GET "https://[host]/api/v1/livestreams/$TOUR_ID/replays" \
  -H "Authorization: Bearer $JWT" | jq .

# [2] Lấy presigned URL
curl -X GET "https://[host]/api/v1/livestreams/sessions/$SESSION_ID/replay-url" \
  -H "Authorization: Bearer $JWT" | jq .

# [3] Verify video phát được (kiểm tra header)
PRESIGNED_URL=$(curl -s "https://[host]/api/v1/livestreams/sessions/$SESSION_ID/replay-url" \
  -H "Authorization: Bearer $JWT" | jq -r '.data.presignedUrl')
curl -I "$PRESIGNED_URL"
```

**Expected Response `GET /replays` (200):**

```json
{
  "status": 200,
  "message": "Replay sessions retrieved",
  "data": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "tourId": "tour-uuid",
      "hasRecording": true,
      "durationSeconds": 9000,
      "startedAt": "2026-07-20T07:00:00.000Z",
      "endedAt": "2026-07-20T09:30:00.000Z"
    }
  ]
}
```

### 15.2. Error Paths

```bash
# [E1] Session không có recording (LIV-008)
SESSION_NO_RECORDING="session-without-s3url-uuid"
curl -X GET "https://[host]/api/v1/livestreams/sessions/$SESSION_NO_RECORDING/replay-url" \
  -H "Authorization: Bearer $JWT"
# Expected: 404, code: "LIV-008"

# [E2] Session không tồn tại (LIV-007)
curl -X GET "https://[host]/api/v1/livestreams/sessions/non-existent-uuid/replay-url" \
  -H "Authorization: Bearer $JWT"
# Expected: 404, code: "LIV-007"

# [E3] Không có JWT (401)
curl -X GET "https://[host]/api/v1/livestreams/$TOUR_ID/replays"
# Expected: 401

# [E4] Presigned URL hết hạn → 403 từ S3
EXPIRED_URL="https://bucket.s3.amazonaws.com/...?X-Amz-Expires=7200&..."
sleep 7201  # đợi URL hết hạn
curl -I "$EXPIRED_URL"
# Expected: HTTP/1.1 403 Forbidden, RequestExpired
```

---

## 16. Bảng tổng hợp phân quyền (Authorization Matrix)

> Nguyên tắc **Least Privilege**: Backend chỉ kiểm tra JWT (authenticated), không có role-lock cứng tại frontend. Kiểm tra consent (nếu cần) được thực hiện ở tầng backend.

| Endpoint                          | `GUEST` | `PARENT` | `TEACHER` | `SCHOOL_REP` | `TOUR_GUIDE` | `TOUR_MANAGER` | `ADMIN` |
| --------------------------------- | --------- | ---------- | ----------- | -------------- | -------------- | ---------------- | --------- |
| `GET /{tourId}/replays`         | ❌        | ✅*        | ✅          | ✅             | ✅ Own         | ✅ All           | ✅ All    |
| `GET /sessions/{id}/replay-url` | ❌        | ✅*        | ✅          | ✅             | ✅ Own         | ✅ All           | ✅ All    |

**Chú thích:**

- ✅ = Được phép
- ❌ = Bị từ chối (401 nếu chưa đăng nhập)
- `*` = Parent: Backend có thể thêm consent check trong tương lai (hiện tại chưa implement, tương tự luồng LIVE)
- `Own` = Tour Guide chỉ xem được session của tour mình được giao

---

## 17. AI Prompt Constraints (CASE 2.0)

### 17.1 Constraint Summary Table

| #  | Constraint                                                                                                                                                         | Source (ADR/BR)  | Last Verified  |
| -- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------- | -------------- |
| C1 | `s3Url` trong DB là **S3 object key** (không phải full HTTPS URL). Truyền vào `GetObjectRequest.builder().key(s3Url)` cùng với `awsBucketName`. | `ADR-VOD-002`  | `2026-07-20` |
| C2 | Presigned URL phải có`signatureDuration = 2 giờ`. Frontend dùng `staleTime = 90 phút` để tự refresh.                                                   | `ADR-VOD-001`  | `2026-07-20` |
| C3 | `getReplaySessions` chỉ lấy session có `status = LivestreamStatus.ENDED`. Không lấy `LIVE`, `PENDING`, `ERROR`.                                     | `BR-VOD-002`   | `2026-07-20` |
| C4 | Khi`s3Url = null`, ném `AppException("LIV-008", 404)` với message "Recording is not ready yet." — KHÔNG silent return null.                                | `BR-VOD-001`   | `2026-07-20` |
| C5 | `S3Presigner` phải được tạo trong `try-with-resources` để đảm bảo close sau mỗi request (stateless, không inject làm Spring Bean).                | `ADR-VOD-001`  | `2026-07-20` |
| C6 | `durationSeconds` được tính là `Duration.between(startedAt, endedAt).getSeconds()`. Trả về `-1` nếu một trong hai là null.                         | `UC-LIV-03`    | `2026-07-20` |
| C7 | AWS credentials (`awsAccessKey`, `awsSecretKey`, `awsRegion`, `awsBucketName`) lấy từ `@Value` Spring — không hardcode.                              | `GDPR Art. 32` | `2026-07-20` |

### 17.2 Constraint Injection Block (Copy-Paste vào AI Prompt)

```
[CONSTRAINT BLOCK — Module: Livestream VOD Replay]
Theo KTBMS-MEDIA-IMP-003 và các ADR liên quan:

1. s3Url trong DB là S3 key (không phải HTTPS URL). Dùng GetObjectRequest.key(s3Url) + awsBucketName.
2. Presigned URL TTL = 2 giờ (7200 giây). Frontend staleTime = 90 phút.
3. getReplaySessions() chỉ query status = ENDED — không lấy LIVE, PENDING, ERROR.
4. s3Url null → AppException("LIV-008", 404) — không silent fail.
5. S3Presigner phải dùng try-with-resources — không inject làm Bean.
6. durationSeconds = endedAt - startedAt (seconds). -1 nếu null.
7. AWS credentials từ @Value — không hardcode.

[CONTEXT BLOCK]
- Bounded Context: Media & Broadcasting
- Data Classification: Confidential (video chứa ảnh trẻ em)
- Compliance: GDPR Art. 32, PDPA
- Entity: LivestreamSession (bảng livestream_sessions, trường s3_url)
- Error codes: LIV-007 (session not found), LIV-008 (recording not ready)
- Auth matrix: §16 — JWT Bearer required, no role-lock ở frontend

[TASK BLOCK]
Implement VOD Replay feature thỏa mãn constraints trên.
Output phải tuân thủ §8 Interface Specification.
Tests phải cover §13 Test Scenarios.
```

### 17.3 Constraint Quality Checklist

- [X] Mỗi constraint traceable về ADR hoặc BR cụ thể
- [X] Không có constraint generic
- [X] Mỗi constraint có `Last Verified` date ≤ 2 sprints
- [X] Constraint block có ≥ 3 constraints cụ thể (có 7)
- [X] Constraint block reference §8 Interface
- [X] Constraint block reference §16 Auth Matrix

---

## PHỤ LỤC

### A. Glossary

| Thuật ngữ   | Định nghĩa                                                                    |
| ------------- | -------------------------------------------------------------------------------- |
| VOD           | Video On Demand — video có sẵn để xem theo yêu cầu, trái với livestream |
| Presigned URL | HTTPS URL được ký bởi AWS Signature V4, có thời hạn cố định           |
| S3 Key        | Đường dẫn object trong S3 bucket, vd:`recordings/tour-uuid/timestamp.mp4`  |
| Egress        | LiveKit service tự động ghi hình phòng và upload lên S3                   |
| hasRecording  | Field logic trong DTO:`true` khi `s3Url != null && !s3Url.isBlank()`         |
| staleTime     | Thời gian React Query coi data là "tươi" trước khi refetch                 |

### B. Tài liệu tham chiếu

| Document             | Link / Path                                                                           |
| -------------------- | ------------------------------------------------------------------------------------- |
| Livestream Core EDS  | `04-Implement/KTBMS-MEDIA-IMP-001_Media_LiveStream_Workflow.md`                     |
| Livestream TDD       | `04-Implement/KTBMS-MEDIA-TDD-001_Media_LiveStream_Test_Plan.md`                    |
| Livestream UI Design | `04-Implement/KTBMS-MEDIA-UI-001_Media_LiveStream_UI_Design_Plan.md`                |
| GDPR Art. 32         | Security of processing                                                                |
| PDPA                 | Thailand Personal Data Protection Act                                                 |
| AWS S3Presigner Docs | https://docs.aws.amazon.com/sdk-for-java/latest/developer-guide/s3-presigned-url.html |
| LiveKit Egress Docs  | https://docs.livekit.io/egress/overview/                                              |

---

*EDS v2.0 — KTBMS-MEDIA-IMP-003 — Livestream VOD Replay*
*Tài liệu này bổ sung cho KTBMS-MEDIA-IMP-001 — không thay thế.*
