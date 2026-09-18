# GPS Tracking Production Readiness Checklist

> **✅ Đối chiếu code (2026-07-29):** module `features.tracking` đã triển khai đầy đủ (telemetry MQTT/REST, SSE realtime, device provisioning Mosquitto, assignments/replacement, alerts/incidents/SOS, vehicle journeys, ETA). Endpoint mới `GET /api/v1/tracking/devices/available`. Surface đầy đủ: xem `TRACKING_PRODUCT_INTEGRATION_EDS` v1.1.

Checklist nay duoc lap dua tren schema moi trong
`05-Development/ventourkid-api/src/main/resources/db/supabase_backup.sql`
va code tracking hien tai cua API/mobile.

## 1. Database Model

- [ ] Them FK `tracker_assignments.operation_plan_id -> operation_plans.id`.
- [ ] Xac dinh rang buoc cho `tracker_assignments.target_id` theo `target_type`.
- [ ] Them partial unique constraint de tranh mot device co nhieu assignment active:
  `tracker_assignments(device_id) WHERE active = true`.
- [ ] Them index `tracker_assignments(operation_plan_id, active)`.
- [ ] Them index `telemetry_events(assignment_id, recorded_at DESC)`.
- [ ] Them index `telemetry_events(device_id, recorded_at DESC)`.
- [ ] Them unique/index chong replay: `telemetry_events(device_id, nonce_hash)`.
- [ ] Them unique/index chong duplicate event: `telemetry_events(device_id, event_id)`.
- [ ] Them unique/index chong duplicate sequence:
  `telemetry_events(device_id, recorded_at, sequence_no)`.
- [ ] Quyet dinh vai tro cua cac bang legacy `tracker`, `location_history`,
  `raw_telemetry`; giu, migrate, hoac loai bo.
- [ ] Thiet ke partition hoac retention strategy cho `telemetry_events`.
- [ ] Ap dung retention job that cho policy `LOCATION_TELEMETRY`.
- [ ] Tao audit table that cho truy cap vi tri nhay cam.

## 2. Device Provisioning

- [ ] Co quy trinh tao `gps_devices` production voi `device_code`,
  `credential_ref`, `credential_status`, `tracker_state`.
- [ ] Dam bao secret khong luu truc tiep trong database; `credential_ref` phai
  tro den secret manager hoac config bao mat.
- [ ] Ho tro rotate/revoke/expire credential theo cac trang thai
  `ACTIVE`, `ROTATED`, `REVOKED`, `EXPIRED`.
- [ ] Co API/admin UI de cap thiet bi, thu hoi thiet bi, thay thiet bi, va xem
  lich su thiet bi.
- [ ] Hoan thien luong replacement va ghi `device_replacement_logs`.
- [ ] Co quy trinh gan device vao `operation_plan` that.

## 3. Telemetry Ingestion

- [ ] Chuan hoa payload dung chung cho phone va IoT: `deviceCode`, `eventId`,
  `sequenceNo`, `nonce`, `signature`, `latitude`, `longitude`, `recordedAt`,
  `batteryLevel`, `signalQuality`.
- [ ] Bat buoc HMAC signature dung canonical payload.
- [ ] Moi request phai co `nonce` khong lap.
- [ ] `sequenceNo` phai tang dan theo tung device.
- [ ] Validate toa do, accuracy, timestamp drift, battery, va signal quality.
- [ ] Them rate limit theo `deviceCode` va IP cho endpoint public
  `/api/v1/tracking/device-telemetry`.
- [ ] Luu rejected telemetry/raw debug payload o muc vua du, khong log secret.
- [ ] Co retry/idempotency policy cho thiet bi khi mat mang.
- [ ] Co gioi han kich thuoc payload.

## 4. REST and MQTT

- [ ] REST ingestion dung duoc cho phone va IoT.
- [ ] Xac nhan runtime co MQTT client/subscription that, khong chi co listener
  class.
- [ ] Cau hinh broker production: URL, TLS, username/password hoac cert.
- [ ] Cau hinh topic ACL cho tung device.
- [ ] Topic production thong nhat:
  `ventourkids/tracking/devices/{deviceCode}/telemetry`.
- [ ] MQTT payload van phai dung HMAC signature nhu REST.
- [ ] Co dead-letter/error logging cho MQTT message invalid.
- [ ] Co monitoring ket noi broker va reconnect policy.

## 5. Tracker State

- [ ] Dung `TrackerStateService` trong luong doc hoac scheduled job.
- [ ] Cap nhat trang thai `ACTIVE`, `STALE`, `OFFLINE`, `LOW_BATTERY`,
  `REPLACED`, `UNASSIGNED`, `LAST_KNOWN` mot cach nhat quan.
- [ ] Khong chi set `ACTIVE` hoac `LOW_BATTERY` khi ingest.
- [ ] Lay threshold stale/offline tu `system_policies`, vi du
  `TRACKING_STALE_MINUTES`.
- [ ] Co canh bao khi tracker offline qua nguong.
- [ ] Co dashboard pin, song, va tinh trang ket noi.

## 6. Authorization and Privacy

- [ ] `GET /api/v1/tracking/locations` phai check scope theo tour/booking,
  khong chi authenticated.
- [ ] Phu huynh chi xem duoc tour/con lien quan.
- [ ] Teacher/school role chi xem duoc scope duoc phep.
- [ ] Sales staff khong duoc xem selected child precise GPS.
- [ ] Raw telemetry chi cho role noi bo duoc phep va phai co audit reason.
- [ ] Khong tra `deviceId` hoac metadata thiet bi cho role khong can biet.
- [ ] Ghi audit khi xem vi tri chinh xac.
- [ ] Dam bao response khong lo secret, signature, nonce raw.

## 7. Mobile App

- [ ] Sua mapping response tracking: backend tra `latitude`, `longitude`,
  `trackerState`, `deviceId`, `recordedAt`; mobile hien dang doc `lat`, `lng`,
  `state`, `trackerId`, `lastKnownAt`.
- [ ] Hien thi nhieu tracker tren cung operation plan, khong chi lay location
  dau tien.
- [ ] Them luong dien thoai phat GPS neu phone la nguon tracking.
- [ ] Them permission location Android/iOS.
- [ ] Them background location neu can gui khi app chay nen.
- [ ] Tao HMAC signature tren mobile hoac dung provisioning token an toan hon.
- [ ] Gui telemetry dinh ky hoac theo movement threshold.
- [ ] Queue offline telemetry va sync lai khi co mang.
- [ ] Hien thi trang thai stale/offline/low battery va `last updated at`.
- [ ] Co fallback khi TrackAsia tile/API loi.

## 8. IoT Hardware

- [ ] Firmware luu `deviceCode` va secret an toan.
- [ ] Dong bo thoi gian du chinh xac cho `recordedAt`.
- [ ] Gui GPS fix quality, battery, signal quality.
- [ ] Queue telemetry khi mat mang.
- [ ] Retry voi backoff.
- [ ] Ho tro OTA/update path.
- [ ] Co cach revoke thiet bi bi mat.
- [ ] Test REST va MQTT tuy transport production duoc chon.

## 9. Realtime and UX

- [ ] Quyet dinh polling, WebSocket, SSE, hoac Supabase realtime cho live map.
- [ ] Neu tiep tuc polling, xac dinh interval production va cache policy.
- [ ] Marker map can cap nhat mem va khong giat man hinh.
- [ ] Co ETA/route cache hop ly neu dung `route_cache`.
- [ ] Co empty/loading/error states ro rang.
- [ ] Co hien thi lich su duong di neu yeu cau nghiep vu can.

## 10. Observability and Operations

- [ ] Metrics: telemetry accepted/rejected, invalid signature, replay detected,
  duplicate, out-of-order, latency.
- [ ] Metrics: device offline, low battery, stale count theo operation plan.
- [ ] Structured logs cho ingestion.
- [ ] Alert khi invalid signature/replay tang bat thuong.
- [ ] Dashboard theo device va operation plan.
- [ ] Load test endpoint ingestion.
- [ ] Backup/restore test cho `telemetry_events`.
- [ ] Verify retention job khong xoa nham du lieu dang can audit.

## 11. Testing Before Production

- [ ] Unit test canonical payload va HMAC signature.
- [ ] Unit test replay/duplicate/out-of-order.
- [ ] Integration test `POST /device-telemetry -> telemetry_events -> GET /locations`.
- [ ] Integration test role/scope: parent, teacher, tour guide, tour manager,
  admin, sales staff.
- [ ] Integration test MQTT ingestion.
- [ ] Mobile test map voi response backend that.
- [ ] Mobile test offline sync.
- [ ] IoT test mat mang, reconnect, duplicate prevention.
- [ ] Test tracker state chuyen `ACTIVE -> STALE -> OFFLINE`.

## Current Main Gaps

- [ ] `tracker_assignments.operation_plan_id` chua co FK den `operation_plans`.
- [ ] `target_id` chua duoc rang buoc theo `target_type`.
- [ ] Chua thay index/unique constraint can thiet cho truy van latest telemetry
  va replay protection.
- [ ] Mobile tracking hien moi xem vi tri, chua phat GPS.
- [ ] Mobile map dang doc key response khac voi DTO backend.
- [ ] MQTT can xac nhan wiring runtime that.
- [ ] Tracker state chua duoc cap nhat day du theo stale/offline trong luong
  ingestion hien tai.
- [ ] Scope authorization theo tour/booking can duoc lam chat truoc production.
