# Kế hoạch xóa dead code (sau pull `dev`)

**Đã kéo:** `git pull origin dev` — HEAD `e220eb3d` (fast-forward từ `d8932eb0`). Commit gần đây đã gồm `chore: remove MQTT configuration`. **Không còn** package Java livestream / `GpsDevice` / `features/tracking/mqtt` / trang Tracker-GPS-fleet trên web.

## Không làm lại (đã gone trên `dev`)

- API livestream, webhook LiveKit, web/mobile `features/livestream/`
- `MqttTelemetryListener`, `TrackingDeviceAdminController`, `TrackingAdminController`, `management/gpsdevice`
- `GpsDeviceManagementPage`, `TrackerListPage`, `VehicleListPage`, `TransportProvider*`
- Pre-trip checklist DTO/UI (commit vừa pull)

**Giữ:** `TelemetryController`, map + SSE, Sales `claim`/`assign`, GET authorization records, trip-link OTP, `VehicleJourneyService` (CheckpointProgress gọi `startJourney` nội bộ).

---

## Wave A — leftover GPS/MQTT / LiveKit (không còn runtime)

- Xóa `firmware/gps_mqtt_tracker/` (README DEPRECATED) và `firmware/tdm2421_lbs_test/` nếu chỉ test kit phần cứng.
- Xóa `05-Development/ventourkid-api/docs/GPS_MQTT_SECURITY_GUIDE.md`.
- Gỡ `LIVEKIT_*` khỏi `docker-compose.yml`, `docker-compose.prod.yml`, `.env.example` — prod đang **bắt buộc** 3 biến dù API không còn bind `livekit.*`.
- Script DB livestream dưới `scripts/` giữ đến khi chạy purge prod; không xóa `database/sql-reference/V54*`.
- Không xóa SDS/puml `03-Design/` trừ khi muốn gọn docs.

## Wave B — UI không gắn / không tới được

- Routes `/schedule` `/documents` `/teachers` `/messages` trong `ventourkid-web/src/app/router.jsx` (`ModulePlaceholderPage`).
- `ventourkid-web/src/management/approvals/` (Admin school approval — không BE, không router).
- `LinkChildModal.jsx` (không import).
- `ParentDashboardPage.jsx` + `/parent/tours/:tourId/history` — PARENT bị `ProtectedRoute` đẩy `/mobile-app`.
- `confirmClosingHandover` trong `tourClosingApi.js` và `confirmHandover` mobile datasource (không caller UI).

Giữ `ModulePlaceholderPage` nếu dashboard fallback staff còn dùng.

## Wave C — API LEGACY

- Xóa `AnonymizationController` POST (không FE). Giữ job retention.
- Xóa POST paper FACE trên `AuthorizationRecordController` (`AUTHZ_PAPER_DISABLED`). Giữ GET list.
- Xóa `POST /link-child`, `/link-child/{id}`, `/link-child/face`, `POST /trip-links` (throw). Giữ GET search/prerequisites + OTP verify.
- Xóa `POST .../closing/handover`. Giữ checklist GET + handover DROPOFF.

Optional: `OperationTrackingPolicyController` (+ service) — không FE. `VehicleJourneyController` REST — không FE; **giữ** `VehicleJourneyService`.

Không xóa `/v1/ai/query` (web + mobile còn gọi).

## Kiểm tra

1. Compose up không fail vì thiếu `LIVEKIT_*`.
2. Web: school không còn 4 placeholder; PARENT → `/mobile-app`.
3. Tracking HDV + `/tracking`.
4. Consent FACE GET, trip OTP, closing checklist.
5. Grep: `LIVEKIT_`, `gps_mqtt`, `AdminSchoolRegistration`, `confirmHandover`, `AUTHZ_PAPER`, `PAR_CHILD_LINK_DEPRECATED`, `anonymization-requests`.

SQL `scripts/supabase_remove_livestream.sql` chỉ chạy khi yêu cầu, không gộp mặc định vào PR xóa code.
