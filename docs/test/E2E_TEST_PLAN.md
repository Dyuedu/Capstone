# E2E Test Plan — GPS Tracking System
> Version: 1.0 | Created: 2026-07-20 | Env: staging / docker-compose full stack

---

## Phạm Vi

Kịch bản E2E bao phủ toàn bộ luồng hệ thống từ admin provisioning thiết bị đến
parent xem live tracking, kiểm tra đúng với roadmap §7 line 115:

> *"E2E bắt đầu từ admin provisioning → operator assignment → simulator online/offline
> → guide replacement/checkpoint/SOS → parent live view → manager escalation."*

---

## Môi Trường

### Stack khởi động

```bash
docker compose --profile e2e up -d
# Bao gồm: PostgreSQL 16, Redis 7, Kafka, Mosquitto TLS 8883, ventourkid-api
```

### Yêu cầu bổ sung

| Thành phần | Version | Mục đích |
|---|---|---|
| `pytest` + `httpx` | ≥ 0.27 | REST driver |
| `paho-mqtt` | ≥ 2.1 | MQTT driver |
| `playwright` | ≥ 1.44 | Browser UI |
| GPS simulator script | internal | Phát telemetry theo kịch bản |

### Seed data

```sql
-- Chạy trước mỗi E2E suite
\i scripts/tracking-refactor/01_expand.sql
\i scripts/tracking-refactor/02_backfill.sql
\i scripts/tracking-refactor/03_constraints.sql
\i scripts/tracking-refactor/04_indexes.sql
\i scripts/tracking-refactor/05_seed_policies.sql
\i tests/e2e/seed/e2e_fixtures.sql   -- GPS device, booking, roster, accounts
```

---

## TC-E2E-01 — Admin Provisioning Thiết Bị

**Mục tiêu:** Admin tạo device → hệ thống provision broker client/ACL → admin lấy bundle.

**Actors:** ADMIN account

**Điều kiện tiên quyết:** Mosquitto running với Dynamic Security plugin

| Bước | Hành động | Kết quả kỳ vọng |
|---|---|---|
| 1 | `POST /api/admin/gps-devices` body `{deviceCode, label}` | HTTP 201, `status=PROVISIONING` |
| 2 | Chờ tối đa 10s | `GET /api/admin/gps-devices/{id}` → `status=READY` |
| 3 | `POST /api/admin/gps-devices/{id}/provisioning-bundle` | HTTP 200, bundle chứa `hmacSecret`, `mqttPassword` |
| 4 | Gọi lại endpoint bundle lần 2 | HTTP 409 (bundle chỉ lấy một lần) |
| 5 | Kiểm tra Mosquitto: `GET /api/mosquitto-dsec/clients/{deviceCode}` | Client tồn tại, ACL topic đúng pattern |
| 6 | Admin gọi `GET /api/tracking/stream` với ticket của admin | HTTP 403 (admin không xem live tracking) |

**Verify DB:**
```sql
SELECT status, broker_sync_status FROM gps_devices WHERE device_code = :deviceCode;
-- status=READY, broker_sync_status=SYNCED
SELECT client_id FROM gps_device_credentials WHERE device_id = :deviceId AND status='ACTIVE';
```

---

## TC-E2E-02 — Operator Gán Thiết Bị Vào Xe

**Mục tiêu:** Operator gán GPS device vào operation vehicle.

**Actors:** TOUR_OPERATOR_STAFF account

| Bước | Hành động | Kết quả kỳ vọng |
|---|---|---|
| 1 | `GET /api/tracking/operations` với token operator | Danh sách plans operator được gán |
| 2 | `POST /api/tracking/operations/{planId}/vehicles/{vehicleId}/assign-device` body `{deviceId}` | HTTP 200, `tracker_assignment` created |
| 3 | Operator gán cùng device vào xe khác (double-assign) | HTTP 409 |
| 4 | Guide gọi endpoint gán device | HTTP 403 |
| 5 | `GET /api/tracking/operations/{planId}/vehicles` | Xe hiển thị `deviceCode`, `trackerState=PENDING` |

**Verify DB:**
```sql
SELECT active, target_type, operation_vehicle_id FROM tracker_assignments WHERE device_id = :deviceId AND active = true;
```

---

## TC-E2E-03 — GPS Simulator: Online / Offline / Buffered

**Mục tiêu:** Thiết bị gửi POSITION live, mất kết nối, gửi offline buffer.

**Actors:** GPS simulator (MQTT + REST), Manager/Parent viewer

**Điều kiện tiên quyết:** TC-E2E-02 hoàn thành

| Bước | Hành động | Kết quả kỳ vọng |
|---|---|---|
| 1 | Simulator publish 3 POSITION packets qua MQTT TLS 8883, interval 5s | `latest_tracker_locations` upsert; `trackerState=ACTIVE` |
| 2 | Manager mở SSE stream (`POST /tracking/realtime-tickets` → `GET /tracking/stream`) | Nhận `location.updated` event trong < 2s |
| 3 | Simulator dừng (network cut) | Sau 5 phút: `trackerState=STALE`; sau 15 phút: `trackerState=OFFLINE` |
| 4 | Alert `OFFLINE` được tạo | `GET /tracking/alerts?planId=...` → alert type `OFFLINE`, status `OPEN` |
| 5 | Simulator quay lại, gửi 5 buffered packets (isBuffered=true, timestamp cũ) | 5 events được lưu, `latest_tracker_locations` KHÔNG bị cập nhật lùi |
| 6 | Simulator gửi 1 POSITION live mới | `latest_tracker_locations` cập nhật với timestamp mới |

**Assertions:**
- Buffered packets: `select count(*) from telemetry_events where device_id=:id and buffered=true` = 5
- Latest location `recorded_at` > tất cả buffered timestamps
- Alert OFFLINE `status=OPEN` cho đến khi nhận POSITION live

---

## TC-E2E-04 — Replay / Duplicate Detection

**Mục tiêu:** Kiểm tra idempotency của ingestion pipeline.

| Bước | Hành động | Kết quả kỳ vọng |
|---|---|---|
| 1 | Gửi POSITION request với `eventId=uuid-A` | HTTP 202 |
| 2 | Gửi cùng request với `eventId=uuid-A` (duplicate) | HTTP 409, error code `TRK_DUPLICATE_EVENT` |
| 3 | Gửi request với `nonce` đã dùng (replay) | HTTP 409, error code `TRK_REPLAY_DETECTED` |
| 4 | Gửi request với `sequenceNo` < highestSequenceNo cùng boot | HTTP 409 |
| 5 | Kiểm tra DB | Chỉ 1 row `telemetry_events` với eventId=uuid-A |

---

## TC-E2E-05 — Guide: QR Replacement Thiết Bị

**Mục tiêu:** Guide thay thiết bị GPS bằng QR code, verify old device bị revoke.

**Actors:** TOUR_GUIDE account được gán vào plan

| Bước | Hành động | Kết quả kỳ vọng |
|---|---|---|
| 1 | `POST /tracking/devices/qr-validate` body QR payload thiết bị mới | HTTP 200, trả preview device info |
| 2 | `POST /tracking/vehicles/{vehicleId}/replace-device` body `{newDeviceId, reason}` | HTTP 200 |
| 3 | Thiết bị cũ gửi POSITION | HTTP 401 (credential revoked) |
| 4 | Thiết bị mới gửi POSITION | HTTP 202 (accepted) |
| 5 | `GET /tracking/audit-events?planId=...` | Log replacement với actor, reason, IP |
| 6 | Alert `DEVICE_REPLACED` được tạo và guide được notify | Alert `status=OPEN`, `TrackingAlertType.DEVICE_REPLACED` |

**Concurrent test:** Hai guide thay cùng thiết bị cùng lúc → chỉ một thành công (transaction lock).

---

## TC-E2E-06 — Guide: Journey Departure / Arrival / Checkpoint

**Mục tiêu:** Guide xác nhận hành trình, checkpoint geofence → ETA cập nhật.

**Actors:** TOUR_GUIDE, GPS Simulator, Manager viewer, Parent viewer

| Bước | Hành động | Kết quả kỳ vọng |
|---|---|---|
| 1 | `POST /tracking/journeys/{journeyId}/depart` (guide xác nhận departure) | `journey.status=IN_TRANSIT`, SSE `checkpoint.updated` |
| 2 | Simulator di chuyển đến vị trí trong geofence checkpoint 1 (2 mẫu liên tiếp) | Candidate geofence enter |
| 3 | Guide xác nhận arrival tại checkpoint 1 | `checkpoint_event.status=ARRIVED`, SSE `checkpoint.updated` |
| 4 | `GET /tracking/operations/{planId}/eta` | Có ETA đến checkpoint 2 với `providerUsed=MAP4D` |
| 5 | Simulator di chuyển 300m mà không đến checkpoint 2 trong 15 phút | Alert `STOP_TOO_LONG` được tạo |
| 6 | Guide `POST /tracking/alerts/{alertId}/acknowledge` | `status=ACKNOWLEDGED` |
| 7 | Simulator di chuyển đến checkpoint 2, guide xác nhận | Alert auto-resolve; `journey.status=AT_CHECKPOINT` |

---

## TC-E2E-07 — Guide: SOS

**Mục tiêu:** Kiểm tra luồng SOS → escalation → manager resolve.

**Actors:** TOUR_GUIDE, TOUR_MANAGER

| Bước | Hành động | Kết quả kỳ vọng |
|---|---|---|
| 1 | `POST /tracking/journeys/{journeyId}/sos` (hold-to-confirm) | Alert `SOS`, `severity=CRITICAL`, notify guide+manager |
| 2 | Chờ 5 phút không ai acknowledge | Auto-escalate → notify school rep |
| 3 | Manager `POST /tracking/alerts/{alertId}/acknowledge` | `status=ACKNOWLEDGED`, escalation stopped |
| 4 | Manager `POST /tracking/incidents` tạo incident | Snapshot 10 phút, encrypted, HTTP 201 |
| 5 | `GET /tracking/incidents/{id}` bởi manager với `reason` | HTTP 200 + audit log |
| 6 | `GET /tracking/incidents/{id}` bởi parent | HTTP 403 |
| 7 | Manager `POST /tracking/alerts/{alertId}/resolve` | `status=RESOLVED` |

---

## TC-E2E-08 — Parent Live View (Scoped)

**Mục tiêu:** Parent xem vị trí xe con, không xem được xe khác.

**Actors:** PARENT account (con trong roster), PARENT account khác (con khác plan)

| Bước | Hành động | Kết quả kỳ vọng |
|---|---|---|
| 1 | Parent A: `POST /tracking/realtime-tickets` | HTTP 200, ticket gắn với operation plan của con A |
| 2 | Parent A: `GET /tracking/stream?ticket=...` | SSE stream mở, nhận `location.updated` cho xe con |
| 3 | Parent A thử dùng ticket của Parent B | HTTP 403 |
| 4 | Parent A gọi `GET /tracking/operations/{planId_B}` (plan khác trường) | HTTP 403 |
| 5 | Parent A xem trail của xe con | HTTP 200 (coordinate có, precision limited) |
| 6 | Parent A xem raw telemetry | HTTP 403 (yêu cầu `TRACKING_VIEW_RAW`) |

---

## TC-E2E-09 — School Representative Scope

**Actors:** SCHOOL_REP account

| Bước | Hành động | Kết quả kỳ vọng |
|---|---|---|
| 1 | `GET /tracking/operations` | Chỉ hiển thị plans của trường mình |
| 2 | Xem plan của trường khác bằng cách nhập planId | HTTP 403 |
| 3 | Xem vehicles và checkpoints của plan đúng trường | HTTP 200 |
| 4 | Xem incident snapshot | HTTP 403 (thiếu reason) → thêm reason → HTTP 200 + audit log |

---

## TC-E2E-10 — Credential Rotation

**Mục tiêu:** Rotate credential → buffered từ credential cũ vẫn được nhận trong grace window.

| Bước | Hành động | Kết quả kỳ vọng |
|---|---|---|
| 1 | Device gửi POSITION với credential cũ (within grace window post-rotate) | HTTP 202 (accepted, grace active) |
| 2 | Device gửi POSITION với credential cũ (after grace window) | HTTP 401 |
| 3 | Device gửi POSITION với credential mới | HTTP 202 |
| 4 | Replacement/revoke: device gửi với credential bị revoke | HTTP 401 ngay lập tức (no grace) |

---

## TC-E2E-11 — Rate Limiting

| Bước | Hành động | Kết quả kỳ vọng |
|---|---|---|
| 1 | Gửi 31 POSITION requests trong 1 phút từ cùng device | Request 31 trả HTTP 429 |
| 2 | Gửi 7 batch requests trong 1 phút | Request 7 trả HTTP 429 |
| 3 | Gửi 601 request từ cùng IP | Request 601 trả HTTP 429 |
| 4 | Sau khi window reset (1 phút) | Request tiếp theo được chấp nhận |

---

## Checklist Không-Tọa-Độ Cho Admin

```
□ Gọi GET /api/admin/gps-devices/{id} → KHÔNG có latitude/longitude fields
□ Gọi GET /api/admin/gps-devices/{id}/credentials → KHÔNG có hmacSecret trong plain text
□ Application logs → grep "latitude\|longitude\|hmacSecret\|mqttPassword" = 0 results
□ QR code payload → scan → chỉ chứa deviceCode + nonce + signature, không có secret
```

---

## Chạy E2E Suite

```bash
# Fast suite (không MQTT)
pytest tests/e2e/ -k "not mqtt" --timeout=30

# Full suite (bao gồm MQTT, cần docker-compose full stack)
pytest tests/e2e/ --timeout=120 -v

# Chỉ security scenarios
pytest tests/e2e/ -k "scope or idor or parent or admin" -v
```

---

## Quy tắc Pass/Fail

- **PASS:** Tất cả assertions xanh, DB state đúng, không có HTTP 500 nào
- **FAIL:** Bất kỳ assertion nào sai, hoặc bất kỳ step nào trả về response body chứa `latitude`/`longitude` cho admin account
- **SKIP:** TC-E2E yêu cầu wearable hardware (selected-student geofence) — đánh dấu `@pytest.mark.skip(reason="requires wearable hardware")`
