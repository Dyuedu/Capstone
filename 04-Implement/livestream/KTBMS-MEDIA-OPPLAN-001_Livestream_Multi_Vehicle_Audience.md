# KTBMS-MEDIA-OPPLAN-001 — Livestream theo Tour / Xe / Checkpoint + Audience Scope

| Field                    | Value                                                                 |
| ------------------------ | --------------------------------------------------------------------- |
| **Document ID**    | `KTBMS-MEDIA-OPPLAN-001`                                            |
| **Version**        | `1.1`                                                               |
| **Date**           | `2026-07-29`                                                        |
| **Status**         | `Reconciled to code`                                                |

> **✅ Đối chiếu code (2026-07-29):** KHỚP `LivestreamAudienceScope = VEHICLE | SELECTED_VEHICLES | TOUR` + `LivestreamAccessService` (canWatchSession theo scope) + bảng `livestream_session_audience` (V54). `LivestreamSession.operationVehicleId` gắn xe (F1 `tour_id = operation_plans.id`, `operation_vehicles`). **Cập nhật:** commit `f99f132` BỎ consent gate `LIVESTREAM_ACCESS` cho phụ huynh — quyền xem nay = parent-link ACTIVE + audience scope (đúng như O2 "dùng gate parent link trước"); không còn tầng consent riêng. Error `LIV-010` khi `SELECTED_VEHICLES` thiếu `audienceVehicleIds`. **Cập nhật 2026-07-30 (`358e091`):** `livestream_sessions` nay gắn **`operation_plan_item_id`** (plan-item kind LIVESTREAM); `StartLivestreamRequest` nhận `planItemId` → planned↔actual (xem `KTBMS-OPPLAN-EDS-002` §2.5).
| **Document Owner** | `Backend Team`                                                      |
| **Applies to**     | `ventourkid-api`, `ventourkid-web`, `ventourkid-mobile`              |
| **Parent docs**    | `KTBMS-MEDIA-IMP-001`, `KTBMS-MEDIA-IMP-003`, `KTBMS-OPPLAN-EDS-000` (F1) |
| **Children**       | `V54__livestream_vehicle_audience.sql`, `KTBMS-MEDIA-TDD-003` (đề xuất) |

> **Mục tiêu:** Nâng cấp module Livestream từ mô hình “1 tour = 1 luồng” sang mô hình **đa xe / đa HDV**, gắn **checkpoint**, kiểm soát **phụ huynh theo liên kết tour**, và hỗ trợ **audience scope** (xe / nhóm xe / cả đoàn) cho cả xem lẫn thông báo.

---

## CHANGELOG

| Ngày       | Người thực hiện | Nội dung thay đổi                                      |
| ----------- | ------------------- | -------------------------------------------------------- |
| 2026-07-22  | AI + Team           | Khởi tạo operation plan từ thảo luận kiến trúc livestream |

---

## MỤC LỤC

1. [Bối cảnh & vấn đề hiện tại](#1-bối-cảnh--vấn-đề-hiện-tại)
2. [Phạm vi & ngoài phạm vi](#2-phạm-vi--ngoài-phạm-vi)
3. [Quyết định kiến trúc (ADR)](#3-quyết-định-kiến-trúc-adr)
4. [Hợp đồng đóng băng (F1)](#4-hợp-đồng-đóng-băng-f1)
5. [Mô hình dữ liệu](#5-mô-hình-dữ-liệu)
6. [Business rules](#6-business-rules)
7. [Phân quyền & kiểm soát truy cập](#7-phân-quyền--kiểm-soát-truy-cập)
8. [API & sự kiện](#8-api--sự-kiện)
9. [Thông báo (Notification)](#9-thông-báo-notification)
10. [Kế hoạch triển khai theo phase](#10-kế-hoạch-triển-khai-theo-phase)
11. [Ma trận task chi tiết](#11-ma-trận-task-chi-tiết)
12. [Kịch bản kiểm thử chấp nhận](#12-kịch-bản-kiểm-thử-chấp-nhận)
13. [Rollback & tương thích ngược](#13-rollback--tương-thích-ngược)
14. [Rủi ro & phụ thuộc](#14-rủi-ro--phụ-thuộc)

---

## 1. Bối cảnh & vấn đề hiện tại

### 1.1 Nghiệp vụ

- Một **operation plan** (`tour_id`) có thể có **nhiều xe** (`operation_vehicles`), mỗi xe có **HDV riêng** (`tour_guide_profile_id`).
- Học sinh gán xe qua `operation_vehicle_rosters`.
- Phụ huynh liên kết con qua `parent_links` (`operation_plan_id` + `roster_student_id`, `status = ACTIVE`).
- Lịch trình có **checkpoint** (`operation_checkpoints`).

### 1.2 Code hiện tại (gap)

| Thành phần | Hiện trạng | Vấn đề |
|------------|-----------|--------|
| `livestream_sessions` | Chỉ có `tour_id`, `guide_id` | Không có xe, checkpoint, audience |
| `startLivestream` | Resume theo `(tourId, guideId)` | Nhiều HDV có thể live song song nhưng không gắn xe |
| `getViewerToken` | `findFirstByTourIdAndStatus` | Parent chỉ thấy **1** live đầu tiên của tour |
| Phân quyền parent | Chỉ RBAC `LIVESTREAM_VIEW` | Không kiểm `parent_links` |
| Mobile guide setup | Chỉ gửi `tourId` | Không chọn checkpoint / audience |
| Notification | Chưa có event livestream | Parent không biết khi có live cả đoàn |

### 1.3 Kết quả mong muốn

1. **Mỗi xe** tối đa **1 session LIVE** tại một thời điểm.
2. **Nhiều xe** trong cùng tour có thể live **song song**.
3. HDV chọn **ai được xem**: chỉ xe mình / chọn vài xe / cả đoàn.
4. Phụ huynh thấy **danh sách** live liên quan (0, 1, hoặc nhiều), không chỉ “live của tour”.
5. Replay & presigned URL cùng rule truy cập như live.

---

## 2. Phạm vi & ngoài phạm vi

### 2.1 Trong phạm vi (MVP — OPPLAN này)

| # | Hạng mục |
|---|----------|
| S1 | Migration DB: `checkpoint_id`, `operation_vehicle_id`, `audience_scope`, bảng audience |
| S2 | `LivestreamAccessService` — parent gate + guide vehicle validation |
| S3 | Sửa `start` / `stop` / `watch` / `replays` / `replay-url` |
| S4 | API `GET /parent/livestreams/active` |
| S5 | Domain event + Kafka payload cho push notification |
| S6 | Mobile: guide chọn xe (auto), checkpoint, audience scope |
| S7 | Web parent: list active lives + chọn luồng xem |
| S8 | Unit/integration tests + cập nhật `LivestreamServiceTest` |

### 2.2 Ngoài phạm vi (phase sau)

| # | Hạng mục | Lý do |
|---|----------|-------|
| O1 | Consumer Kafka gửi FCM thật (nếu chưa có service) | Có thể log-only phase 1 |
| O2 | Consent policy chi tiết theo từng trường | Dùng gate parent link trước |
| O3 | Livestream trên web cho Teacher/Observer theo scope | Staff vẫn dùng RBAC + tour scope |
| O4 | Tự động gợi ý checkpoint từ GPS | Cần tracking module |
| O5 | Merge nhiều camera vào 1 room LiveKit | Phức tạp; dùng audience TOUR thay thế |

---

## 3. Quyết định kiến trúc (ADR)

### ADR-LIV-003 — Đơn vị phát sóng = Operation Vehicle

| Field      | Value      |
| ---------- | ---------- |
| **Status** | `Accepted` |
| **Date**   | 2026-07-22 |

**Quyết định:** Mỗi session LIVE gắn bắt buộc `operation_vehicle_id` (xe HDV đang phát). Ràng buộc unique: `(tour_id, operation_vehicle_id) WHERE status = 'LIVE'`.

**Hệ quả:** Nhiều HDV / nhiều xe live song song; không trùng 2 camera trên cùng xe.

---

### ADR-LIV-004 — Audience scope tách khỏi broadcaster

| Field      | Value      |
| ---------- | ---------- |
| **Status** | `Accepted` |
| **Date**   | 2026-07-22 |

**Quyết định:** Thêm `audience_scope` enum:

| Giá trị | Ý nghĩa | Bảng phụ |
|---------|---------|----------|
| `VEHICLE` | Chỉ PH có con trên xe phát | — |
| `SELECTED_VEHICLES` | PH có con trên các xe được chọn | `livestream_session_audiences` |
| `TOUR` | Mọi PH đã link tour | — |

**Hệ quả:** Cả đoàn ngồi chung → 1 live `TOUR`; 2–3 xe gộp → `SELECTED_VEHICLES`.

---

### ADR-LIV-005 — Checkpoint là metadata, không giới hạn concurrency

| Field      | Value      |
| ---------- | ---------- |
| **Status** | `Accepted` |
| **Date**   | 2026-07-22 |

**Quyết định:** `checkpoint_id` bắt buộc khi start (nullable cho row legacy). Chuyển điểm trên cùng xe → **stop → start** phiên mới (không update checkpoint trên session LIVE).

---

### ADR-LIV-006 — Parent access = parent_links, không chỉ RBAC

| Field      | Value      |
| ---------- | ---------- |
| **Status** | `Accepted` |
| **Date**   | 2026-07-22 |

**Quyết định:** Role `PARENT` phải qua `LivestreamAccessService.canWatchSession(accountId, session)`. Staff roles (`ADMIN`, `TOUR_MANAGER`, `TOUR_GUIDE` trên tour) bypass hoặc theo matrix §7.

---

## 4. Hợp đồng đóng băng (F1)

Theo `KTBMS-OPPLAN-EDS-000` §2:

| Khóa | Mapping |
|------|---------|
| `tour_id` | `operation_plans.id` |
| `checkpoint_id` | `operation_checkpoints.id` |
| `operation_vehicle_id` | `operation_vehicles.id` |
| Học sinh trong tour | `booking_roster_students WHERE operation_plan_id = tour_id AND roster_status = 'ACTIVE'` |
| Xe của học sinh | `operation_vehicle_rosters WHERE roster_student_id = ? AND active = true` |
| Parent eligible | `parent_links WHERE parent_user_id = ? AND operation_plan_id = tour_id AND link_type = 'CHILD' AND status = 'ACTIVE'` |

---

## 5. Mô hình dữ liệu

### 5.1 Migration `V54__livestream_vehicle_audience.sql` (đề xuất)

```sql
-- V54: Livestream multi-vehicle + audience scope
-- File: database/sql-reference/V54__livestream_vehicle_audience.sql

ALTER TABLE livestream_sessions
    ADD COLUMN IF NOT EXISTS operation_vehicle_id uuid,
    ADD COLUMN IF NOT EXISTS checkpoint_id uuid,
    ADD COLUMN IF NOT EXISTS audience_scope varchar(32) NOT NULL DEFAULT 'VEHICLE';

ALTER TABLE livestream_sessions
    ADD CONSTRAINT fk_ls_operation_vehicle
        FOREIGN KEY (operation_vehicle_id) REFERENCES operation_vehicles(id),
    ADD CONSTRAINT fk_ls_checkpoint
        FOREIGN KEY (checkpoint_id) REFERENCES operation_checkpoints(id);

ALTER TABLE livestream_sessions
    ADD CONSTRAINT ck_ls_audience_scope
        CHECK (audience_scope IN ('VEHICLE', 'SELECTED_VEHICLES', 'TOUR'));

-- Mỗi xe chỉ 1 LIVE trong 1 tour
CREATE UNIQUE INDEX IF NOT EXISTS uq_livestream_live_per_vehicle
    ON livestream_sessions (tour_id, operation_vehicle_id)
    WHERE status = 'LIVE' AND operation_vehicle_id IS NOT NULL;

CREATE INDEX IF NOT EXISTS idx_livestream_sessions_tour_status
    ON livestream_sessions (tour_id, status, started_at DESC);

CREATE INDEX IF NOT EXISTS idx_livestream_sessions_vehicle
    ON livestream_sessions (operation_vehicle_id, status);

-- Audience khi scope = SELECTED_VEHICLES
CREATE TABLE IF NOT EXISTS livestream_session_audiences (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id uuid NOT NULL REFERENCES livestream_sessions(id) ON DELETE CASCADE,
    operation_vehicle_id uuid NOT NULL REFERENCES operation_vehicles(id),
    created_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT uq_ls_audience_vehicle UNIQUE (session_id, operation_vehicle_id)
);

CREATE INDEX IF NOT EXISTS idx_ls_audience_session
    ON livestream_session_audiences (session_id);

COMMENT ON COLUMN livestream_sessions.operation_vehicle_id IS 'Xe/HDV đang phát sóng';
COMMENT ON COLUMN livestream_sessions.checkpoint_id IS 'Checkpoint tại thời điểm bắt đầu phiên';
COMMENT ON COLUMN livestream_sessions.audience_scope IS 'VEHICLE | SELECTED_VEHICLES | TOUR';
```

### 5.2 S3 key convention (mới)

```
recordings/{tourId}/{vehicleId}/{checkpointId}/{epochSeconds}.mp4
```

Legacy rows giữ path cũ `recordings/{tourId}/{epoch}.mp4`.

### 5.3 Entity / enum mới (Java)

```
LivestreamAudienceScope: VEHICLE, SELECTED_VEHICLES, TOUR
LivestreamSessionAudience (entity)
LivestreamAccessService
```

---

## 6. Business rules

| ID | Rule | Mô tả |
|----|------|-------|
| BR-LIV-010 | 1 LIVE / xe / tour | Không start nếu đã có `LIVE` cùng `(tour_id, operation_vehicle_id)` |
| BR-LIV-011 | Guide ↔ xe | `guide_id` phải map tới `user_profiles` = `operation_vehicles.tour_guide_profile_id` của xe (hoặc TM override) |
| BR-LIV-012 | Checkpoint ∈ tour | `checkpoint.operation_plan_id = tour_id` |
| BR-LIV-013 | Audience xe mặc định | `audience_scope` default `VEHICLE`; `SELECTED_VEHICLES` phải có ≥1 xe và phải chứa `operation_vehicle_id` broadcaster |
| BR-LIV-014 | Tour status | Chỉ start khi `operation_plans.status = IN_PROGRESS` (configurable strict) |
| BR-LIV-015 | Chuyển checkpoint | Stop session hiện tại → start session mới với `checkpoint_id` mới |
| BR-LIV-016 | Parent watch | Parent chỉ watch session nếu `canWatchSession` = true |
| BR-LIV-017 | Replay | Cùng rule `canWatchSession` cho list replay + presigned URL |
| BR-LIV-018 | Legacy rows | `operation_vehicle_id IS NULL` → staff only; parent API bỏ qua |

---

## 7. Phân quyền & kiểm soát truy cập

### 7.1 Matrix

| Hành động | TOUR_GUIDE | PARENT | TOUR_MANAGER / ADMIN |
|-----------|------------|--------|----------------------|
| Start live | ✅ xe mình phụ trách | ❌ | ✅ (override) |
| Stop live | ✅ session của mình | ❌ | ✅ |
| Watch live | ✅ tour được gán | ✅ nếu `canWatchSession` | ✅ mọi session tour |
| List replays | ✅ tour được gán | ✅ filtered | ✅ full tour |
| Presigned URL | ✅ | ✅ filtered | ✅ |

### 7.2 `canWatchSession` (pseudo)

```
IF role IN (ADMIN, TOUR_MANAGER): RETURN true (same tour)

IF role = TOUR_GUIDE: RETURN guide assigned to tour

IF role = PARENT:
  REQUIRE parent_links ACTIVE on session.tour_id
  SWITCH session.audience_scope:
    TOUR → true
    VEHICLE → child's vehicle_id = session.operation_vehicle_id
    SELECTED_VEHICLES → child's vehicle_id IN audience list
```

**Resolve vehicle của con:**

```sql
SELECT ovr.operation_vehicle_id
FROM parent_links pl
JOIN operation_vehicle_rosters ovr
  ON ovr.roster_student_id = pl.roster_student_id
 AND ovr.operation_plan_id = pl.operation_plan_id
 AND ovr.active = true
WHERE pl.parent_user_id = :accountId
  AND pl.operation_plan_id = :tourId
  AND pl.status = 'ACTIVE'
LIMIT 1
```

---

## 8. API & sự kiện

### 8.1 API thay đổi

#### `POST /api/v1/livestreams/start` (breaking additive)

**Request:**

```json
{
  "tourId": "uuid",
  "operationVehicleId": "uuid",
  "checkpointId": "uuid",
  "audienceScope": "VEHICLE | SELECTED_VEHICLES | TOUR",
  "audienceVehicleIds": ["uuid"],
  "title": "string",
  "description": "string",
  "thumbnailUrl": "string"
}
```

**Validation:**

- `operationVehicleId`, `checkpointId`: required (phase 2 có thể soft-require)
- `audienceVehicleIds`: required khi `SELECTED_VEHICLES`

#### `GET /api/v1/livestreams/{tourId}/watch`

**Thay đổi:** thêm query `sessionId` (khuyến nghị) hoặc `operationVehicleId`.

```
GET /api/v1/livestreams/{tourId}/watch?sessionId={uuid}
```

- Không còn `findFirstByTourId` mù quáng.
- Gọi `assertCanWatch(accountId, sessionId)`.

#### `GET /api/v1/parent/livestreams/active` (mới)

Trả về tất cả session `LIVE` mà parent được xem (cross-tour nếu nhiều link).

```json
{
  "data": [
    {
      "sessionId": "uuid",
      "tourId": "uuid",
      "tourName": "Đà Lạt 15/7",
      "operationVehicleId": "uuid",
      "vehicleLabel": "Xe 1",
      "checkpointId": "uuid",
      "checkpointName": "Bảo tàng",
      "audienceScope": "TOUR",
      "title": "Phát sóng chung",
      "startedAt": "2026-07-22T09:00:00Z"
    }
  ]
}
```

#### `GET /api/v1/livestreams/active?tourId={uuid}` (mới — ops)

List mọi LIVE trong tour (staff).

#### Replay APIs

- `GET /{tourId}/replays` — thêm filter `operationVehicleId`, `checkpointId`; parent auto-filter theo `canWatchSession`.
- `GET /sessions/{sessionId}/replay-url` — assert access theo session, không chỉ tour.

### 8.2 Error codes mới

| Code | HTTP | Khi nào |
|------|------|---------|
| `LIV-006` | 403 | Parent không có quyền xem session |
| `LIV-007` | 403 | Guide không phụ trách xe |
| `LIV-008` | 404 | Checkpoint không thuộc tour |
| `LIV-009` | 409 | Xe đã có session LIVE |
| `LIV-010` | 400 | `audienceVehicleIds` thiếu / không hợp lệ |
| `LIV-011` | 409 | Tour chưa IN_PROGRESS |

### 8.3 Domain event

```json
{
  "eventType": "livestream.started",
  "payload": {
    "sessionId": "uuid",
    "tourId": "uuid",
    "operationVehicleId": "uuid",
    "checkpointId": "uuid",
    "audienceScope": "TOUR",
    "audienceVehicleIds": ["uuid"],
    "recipientParentAccountIds": ["uuid"],
    "title": "string",
    "checkpointName": "string"
  }
}
```

Publish qua `KafkaEventPublisher` → topic `notification.events`.

---

## 9. Thông báo (Notification)

### 9.1 Recipient resolution (khi start)

| `audience_scope` | Query recipients |
|------------------|------------------|
| `TOUR` | `DISTINCT parent_user_id FROM parent_links WHERE operation_plan_id = tourId AND status = 'ACTIVE' AND link_type = 'CHILD'` |
| `VEHICLE` | Parent có con trên `operation_vehicle_id` |
| `SELECTED_VEHICLES` | Parent có con trên bất kỳ xe trong audience list |

### 9.2 Template push (gợi ý)

| Scope | Tiêu đề | Nội dung |
|-------|---------|----------|
| `TOUR` | Chuyến đi đang phát sóng | `{tourName} — phát sóng chung tại {checkpointName}` |
| `VEHICLE` | Xe đang phát sóng | `{vehicleLabel} — {checkpointName}` |
| `SELECTED_VEHICLES` | Nhóm xe đang phát sóng | `Nhóm xe đang phát sóng tại {checkpointName}` |

Deep link: `ventourkid://livestream/{sessionId}` hoặc web `/livestream/{tourId}?sessionId=`.

### 9.3 Phase notification

| Phase | Việc làm |
|-------|----------|
| P3 | Publish Kafka event + log recipients |
| P4+ | Notification consumer → FCM (nếu service sẵn sàng) |

---

## 10. Kế hoạch triển khai theo phase

```
P0 ──► P1 ──► P2 ──► P3 ──► P4
DB     BE      API     Notify  FE
```

### Phase P0 — Database & entity (0.5–1 ngày)

- [ ] Viết & chạy `V54__livestream_vehicle_audience.sql`
- [ ] Cập nhật `LivestreamSession` entity + `LivestreamAudienceScope` enum
- [ ] Entity `LivestreamSessionAudience` + repository
- [ ] Cập nhật `scripts/public_backup.sql` (snapshot thủ công sau migrate)

**Done khi:** BE compile, migration chạy trên dev DB.

---

### Phase P1 — Access service & core logic (2–3 ngày)

- [ ] `LivestreamAccessService`
  - `assertCanStartGuide(guideAccountId, tourId, vehicleId)`
  - `assertCanWatch(accountId, sessionId)`
  - `resolveParentVehicleId(accountId, tourId)`
  - `listWatchableSessionsForParent(accountId)`
  - `resolveNotificationRecipients(session)`
- [ ] Sửa `LivestreamService.startLivestream`
  - Input mới: vehicle, checkpoint, audience
  - Unique LIVE per vehicle
  - S3 key mới
- [ ] Sửa `getViewerToken(sessionId)` + access check
- [ ] Sửa replay list + presigned URL
- [ ] Unit tests `LivestreamAccessServiceTest`, cập nhật `LivestreamServiceTest`

**Done khi:** `mvn test` pass; manual Postman start/watch với 2 xe mock.

---

### Phase P2 — API surface (1–2 ngày)

- [ ] `StartLivestreamRequest` + validation
- [ ] `ParentLivestreamController` hoặc endpoint trong `ParentChildController`
- [ ] `GET /livestreams/active?tourId=`
- [ ] `GET /parent/livestreams/active`
- [ ] DTO response: `ParentActiveLivestreamResponse`, bổ sung field vào `LivestreamSessionResponse`
- [ ] OpenAPI / Swagger annotations
- [ ] Integration test `@WebMvcTest` hoặc MockMvc cho 403 parent

**Done khi:** API contract frozen; web/mobile có thể integrate.

---

### Phase P3 — Notification hook (1 ngày)

- [ ] `LivestreamStartedEvent` record
- [ ] Publish sau `startLivestream` thành công
- [ ] Idempotency key = `sessionId`
- [ ] Log số recipient (PII-safe)

**Done khi:** Event xuất hiện trên Kafka (hoặc log NOOP publisher).

---

### Phase P4 — Frontend (2–4 ngày)

#### Mobile (Guide)

- [ ] `guide_live_setup_page.dart`: chọn checkpoint (dropdown từ tour checkpoints API)
- [ ] Auto-select `operationVehicleId` từ profile guide ↔ vehicle assignment
- [ ] Radio audience: Chỉ xe / Chọn xe / Cả đoàn
- [ ] Gửi payload mới lên `POST /start`

#### Mobile / Web (Parent)

- [ ] Gọi `GET /parent/livestreams/active` trên home / trip detail
- [ ] 0 live: ẩn badge; 1 live: nút trực tiếp; 2+: bottom sheet chọn luồng
- [ ] `watch?sessionId=` thay vì chỉ `tourId`
- [ ] Replay group theo checkpoint (optional UI)

#### Web (Ops — optional)

- [ ] `LiveOperationsPage`: hiển thị nhiều LIVE badge theo xe

**Done khi:** E2E manual — 2 guide 2 xe live song song; parent xe 1 chỉ thấy đúng scope; live TOUR → mọi parent nhận list.

---

## 11. Ma trận task chi tiết

| Task ID | Phase | Mô tả | File chính | Phụ thuộc |
|---------|-------|-------|------------|-----------|
| LIV-P0-01 | P0 | SQL migration V54 | `database/sql-reference/V54__...` | — |
| LIV-P0-02 | P0 | Entity + enum | `LivestreamSession.java`, `LivestreamAudienceScope.java` | P0-01 |
| LIV-P0-03 | P0 | Audience entity/repo | `LivestreamSessionAudience*.java` | P0-02 |
| LIV-P1-01 | P1 | Access service | `LivestreamAccessService.java` | P0-03 |
| LIV-P1-02 | P1 | Start logic | `LivestreamService.java` | P1-01 |
| LIV-P1-03 | P1 | Watch + replay ACL | `LivestreamService.java` | P1-01 |
| LIV-P1-04 | P1 | Tests | `*Test.java` | P1-02, P1-03 |
| LIV-P2-01 | P2 | DTO + validation | `StartLivestreamRequest.java` | P1-02 |
| LIV-P2-02 | P2 | Parent active API | `ParentLivestreamController.java` | P1-01 |
| LIV-P2-03 | P2 | Controller updates | `LivestreamController.java` | P1-03 |
| LIV-P3-01 | P3 | Kafka event | `LivestreamStartedEvent.java` | P1-02 |
| LIV-P4-01 | P4 | Mobile guide UI | `guide_live_setup_page.dart` | P2-01 |
| LIV-P4-02 | P4 | Parent list UI | mobile + `livestreamApi.js` | P2-02 |
| LIV-P4-03 | P4 | Web viewer sessionId | `useLivestreamViewer.js` | P2-03 |

**Ước lượng tổng:** 7–11 ngày dev (1 BE + 1 mobile/web), chưa tính QA regression full media module.

---

## 12. Kịch bản kiểm thử chấp nhận

| # | Kịch bản | Kết quả mong đợi |
|---|----------|------------------|
| AT-01 | HDV xe 1 start `VEHICLE` tại checkpoint A | Session LIVE; PH con xe 1 thấy; PH xe 2 không |
| AT-02 | HDV xe 2 start song song `VEHICLE` | 2 session LIVE; mỗi PH chỉ thấy xe con |
| AT-03 | HDV start `TOUR` | Mọi PH linked tour thấy + nhận event |
| AT-04 | HDV start `SELECTED_VEHICLES` [1,2] | PH xe 1,2 thấy; PH xe 3 không |
| AT-05 | HDV xe 1 start khi xe 1 đang LIVE | `LIV-009` 409 |
| AT-06 | Parent không link tour gọi watch | `LIV-006` 403 |
| AT-07 | Stop → start checkpoint B | 2 replay; checkpoint khác nhau |
| AT-08 | Replay presigned URL | Parent ngoài audience 403 |
| AT-09 | Legacy session (no vehicle_id) | Staff xem được; parent không list |
| AT-10 | `GET /parent/livestreams/active` 2 tour | Trả đúng 2 nhóm theo link |

---

## 13. Rollback & tương thích ngược

### 13.1 API backward compatibility

| API cũ | Chiến lược |
|--------|------------|
| `POST /start` chỉ `tourId` | Phase chuyển tiếp: nếu thiếu `operationVehicleId` → derive từ guide's vehicle; log deprecation |
| `GET /watch` không `sessionId` | Nếu tour chỉ 1 LIVE watchable → auto-select; nhiều LIVE → `400` yêu cầu `sessionId` |

### 13.2 Rollback DB

```sql
DROP TABLE IF EXISTS livestream_session_audiences;
DROP INDEX IF EXISTS uq_livestream_live_per_vehicle;
ALTER TABLE livestream_sessions
    DROP COLUMN IF EXISTS audience_scope,
    DROP COLUMN IF EXISTS checkpoint_id,
    DROP COLUMN IF EXISTS operation_vehicle_id;
```

Chỉ rollback khi chưa có data production phụ thuộc.

---

## 14. Rủi ro & phụ thuộc

| Rủi ro | Mức | Giảm thiểu |
|--------|-----|------------|
| Guide chưa gán `tour_guide_profile_id` trên xe | Cao | Validate `LIV-007`; Ops UI nhắc gán HDV trước IN_PROGRESS |
| Học sinh chưa gán `operation_vehicle_rosters` | Cao | Parent `canWatch` fallback false; hiển thị "Chưa xác định xe" |
| Nhiều LIVE → parent confused | Trung bình | UI ưu tiên `TOUR` scope; badge số luồng |
| LiveKit egress 429 | Trung bình | Retry có sẵn; stagger start giữa các xe |
| Kafka notification chưa consume | Thấp | P3 chỉ publish; app poll `GET /parent/livestreams/active` |

### Phụ thuộc module

- `operation_plans` status `IN_PROGRESS`
- `operation_vehicles` + `operation_vehicle_rosters` populated
- `parent_links` ACTIVE (feature parent trip link)
- `operation_checkpoints` seeded từ booking itinerary

---

## Phụ lục A — Sơ đồ luồng Start

```mermaid
sequenceDiagram
    participant G as Tour Guide App
    participant API as LivestreamService
    participant ACC as LivestreamAccessService
    participant LK as LiveKit Cloud
    participant K as Kafka

    G->>API: POST /start {tour, vehicle, checkpoint, audience}
    API->>ACC: assertCanStartGuide()
    ACC-->>API: OK
    API->>API: check no LIVE on same vehicle
    API->>LK: createRoom + startEgress
    API->>API: save session + audiences
    API->>ACC: resolveNotificationRecipients()
    API->>K: livestream.started
    API-->>G: publish token
```

---

## Phụ lục B — Checklist trước khi merge

- [ ] `V54` chạy trên dev/staging
- [ ] Unit + integration tests green
- [ ] Manual AT-01 → AT-06 pass
- [ ] Swagger cập nhật
- [ ] Mobile/web contract review
- [ ] Không commit secret LiveKit/AWS
- [ ] Cập nhật `KTBMS-MEDIA-IMP-001` §9 API (follow-up doc PR)

---

*Tài liệu này là operation plan triển khai; sau khi approve, tạo branch `feature/livestream-vehicle-audience` và bắt đầu từ task `LIV-P0-01`.*
