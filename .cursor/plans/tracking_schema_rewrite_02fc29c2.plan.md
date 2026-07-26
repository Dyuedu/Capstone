---
name: Tracking schema rewrite
overview: Xóa và viết lại module tracking backend (và chỉnh client khi cần) để khớp đúng schema denormalized trong `scripts/public_backup.sql` — không dùng bảng normalized từ `scripts/tracking-refactor/`, không deprecate.
todos:
  - id: wipe-tracking-module
    content: Xóa features/tracking (+ tests) và stub package mới theo whitelist bảng public_backup
    status: completed
  - id: entities-repos
    content: "Viết lại entities/repos: gps_devices(+ingestion), credentials, assignments(+JSON), telemetry, alerts, vehicles/rosters/journeys/checkpoints/events, incident_reports(+JSON)"
    status: completed
  - id: device-broker-assign
    content: "Services: device registry, credentials/crypto/QR, Mosquitto provisioning, tracker assignments/replace"
    status: completed
  - id: telemetry-pipeline
    content: Ingest REST+MQTT + sync processor (location/geofence/ETA/alerts) không outbox table
    status: completed
  - id: ops-alerts-incidents
    content: Ops vehicles/staff/policy/journeys + alerts + incidents trên JSON columns
    status: completed
  - id: realtime-apis-tests
    content: SSE/tickets, snapshot/trail APIs, unit+controller tests trên schema backup
    status: completed
  - id: clients-and-scripts
    content: Chỉnh web/mobile tối thiểu; đánh dấu scripts/tracking-refactor superseded
    status: completed
isProject: false
---

# Rewrite tracking theo `public_backup.sql`

## Quyết định đã chốt

- **Nguồn schema:** [`scripts/public_backup.sql`](scripts/public_backup.sql) — không chạy / không phụ thuộc [`scripts/tracking-refactor/`](scripts/tracking-refactor/).
- **Cách làm:** xóa sạch module tracking hiện tại rồi viết lại (không giữ layer deprecated).
- **AI ngoài:** không thêm LLM/embedding vào tracking; ETA/map giữ Map4D như hiện có; trong phiên làm việc hạn chế gọi model ngoài (không spawn design/AI subagents).

## Lệch hiện tại (lý do phải rewrite)

Code HEAD map nhiều bảng **không tồn tại** trong backup (`latest_tracker_locations`, `tracking_geofence_states`, `tracking_eta_snapshots`, `tracking_processing_outbox`, `device_ingestion_state`, `operation_tracking_policies`, `operation_staff_assignments`, `notification_deliveries`, `incident_affected_students`, `incident_tracking_snapshots`, `tracking_audit_events`, `telemetry_ingestion_logs`, `device_replacement_logs`).

Backup dùng **JSON / cột denorm** thay thế:

| Concern | Đích trên backup |
|---|---|
| Latest location | `tracker_assignments.last_location` jsonb |
| Geofence debounce | `tracker_assignments.geofence_states` jsonb |
| ETA per checkpoint | `tracker_assignments.eta_by_checkpoint` jsonb |
| Policy | `operation_plans.tracking_policy` jsonb |
| Staff | `operation_plans.staff` jsonb |
| Ingestion cursor | `gps_devices.ingestion_*` |
| Incident snapshots | `incident_reports.tracking_snapshots` + `last_tracker_snapshot` |
| Affected students | `incident_reports.affected_roster_student_ids` / `affected_student_ids` |

## Bảng được phép dùng (entity mới chỉ map các bảng này)

`gps_devices`, `gps_device_credentials`, `tracker_assignments`, `telemetry_events`, `tracking_alerts`, `operation_vehicles`, `operation_vehicle_rosters`, `operation_checkpoints`, `operation_checkpoint_events`, `vehicle_journeys`, `incident_reports` (+ đọc/ghi `operation_plans.tracking_policy` / `staff`).

## Kiến trúc đích (gọn hơn HEAD)

```mermaid
flowchart LR
  Device["GPS device REST/MQTT"] --> Ingest["TelemetryIngestService"]
  Ingest --> Events["telemetry_events"]
  Ingest --> DeviceCols["gps_devices.ingestion_* + state"]
  Ingest --> Process["TelemetryProcessor sync"]
  Process --> AssignJson["assignment last_location / geofence_states / eta"]
  Process --> Alerts["tracking_alerts"]
  Process --> Realtime["SSE + Redis ticket"]
  OpsAPI["/api/v1/tracking/*"] --> AssignJson
  OpsAPI --> Vehicles["operation_vehicles + rosters + journeys"]
  OpsAPI --> Checkpoints["operation_checkpoints + events"]
  OpsAPI --> Incidents["incident_reports JSON snapshots"]
```

**Thay outbox table:** xử lý vị trí/geofence/alert **đồng bộ sau khi persist** telemetry (transaction + `@TransactionalEventListener` / self-invocation nếu cần tách). Không tạo `tracking_processing_outbox`.

**Giữ:** MQTT Mosquitto + credential provisioning, HMAC protocol v1/v2, SSE ticket realtime, Map4D ETA (có cache/throttle để hạn chế call ngoài), RBAC theo role hiện có.

## Phạm vi file

### Backend (chính)
- **Xóa toàn bộ** rồi viết lại: [`05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/`](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/) và tests tương ứng dưới `src/test/.../features/tracking/`.
- Wire lại `SecurityConfig` / RBAC bootstrap nếu path/permission đổi tên (ưu tiên **giữ** prefix `/api/v1/tracking`).
- **Không đụng** `management/gpsdevice` (`/api/v1/trackers`) trừ khi compile break — đó là registry ADR-RESOURCE riêng; backup cũng không có bảng `trackers`.

### Clients (chỉnh tối thiểu để khớp contract mới)
- Web: [`05-Development/ventourkid-web/src/features/tracking/`](05-Development/ventourkid-web/src/features/tracking/) + admin GPS pages nếu DTO đổi.
- Mobile: [`05-Development/ventourkid-mobile/lib/features/tracking/`](05-Development/ventourkid-mobile/lib/features/tracking/).
- Ưu tiên giữ response shape snapshot/locations/SSE; chỉ sửa khi field đổi vì denorm.

### SQL / scripts
- **Không** apply `scripts/tracking-refactor/*`.
- Đánh dấu obsolete: thêm note ngắn vào README của folder đó (hoặc xóa nếu bạn muốn gọn repo trong cùng PR) — mặc định: **đổi README thành “superseded by public_backup; do not run”**, không xóa SQL để tránh mất lịch sử.

## Các slice viết lại (thứ tự)

1. **Persistence layer** — entities/repos chỉ cho 11 bảng trên; map JSON bằng `@JdbcTypeCode(SqlTypes.JSON)` / `JsonNode` hoặc value types nhỏ (`LastLocation`, `GeofenceStateMap`, `TrackingPolicy`).
2. **Device + credentials + broker** — register/rotate/revoke/QR; sync Mosquitto; cập nhật `provisioning_status` / MQTT fields trên `gps_device_credentials`.
3. **Assignments** — VEHICLE / SELECTED_STUDENT / GROUP theo CHECK constraint; dùng `operation_vehicle_id` / `roster_student_id`; giữ `target_id` nếu còn cột (nullable legacy) nhưng logic mới dựa concrete FKs.
4. **Telemetry ingest** — REST single/batch + MQTT; validate signature/nonce/sequence; ghi `telemetry_events`; cập nhật `gps_devices.ingestion_*` + `tracker_state` / battery / last_seen.
5. **Processor** — quality gate → cập nhật `last_location` → geofence debounce trong `geofence_states` → ETA snapshot trong `eta_by_checkpoint` (Map4D có cache) → mở/đóng `tracking_alerts` → publish SSE.
6. **Ops** — vehicles/rosters/journeys/checkpoints/events; policy CRUD qua `operation_plans.tracking_policy`; staff claim/list qua `operation_plans.staff`.
7. **Alerts + incidents** — ack/resolve alerts; incidents ghi `tracking_snapshots` jsonb / `last_tracker_snapshot`, không bảng con.
8. **Realtime + trails + snapshot APIs** — đọc từ `last_location` + `telemetry_events` history.
9. **Tests** — unit cho ingest/processor/assignment rules; slice/controller tests với schema khớp backup (Testcontainers hoặc `@DataJpaTest` với DDL từ entity mới).
10. **Client smoke** — cập nhật API client types nếu DTO đổi; đảm bảo tracking screen vẫn poll/SSE được.

## API surface (giữ đường dẫn, đơn giản hóa nội bộ)

Giữ các nhóm controller:
- Telemetry, Devices/Assignments admin, Operations/Staff, Locations/Trail, Realtime, Alerts, Incidents, Vehicles/Journeys, Policy.

Bỏ / gộp endpoint phụ thuộc bảng không còn (vd. raw admin vẫn đọc `telemetry_events`; không còn outbox admin).

## Rủi ro cần kiểm soát

- `operation_checkpoints` trên backup là shape **legacy** (`sort_order`, `kind` NORMAL|PICKUP|DROPOFF|MEAL, lat/lon double) — entity/service mới phải theo shape này, không theo model geofence radius của tracking-refactor.
- `TrackerAssignment.targetId` hiện entity bắt buộc NOT NULL; trên backup cột nullable — entity mới: nullable, derive từ vehicle/roster khi cần.
- Dual registry `management.gpsdevice` vs `gps_devices`: assignments chỉ FK `gps_devices`; UI resource tracker riêng không block rewrite tracking.

## Tiêu chí xong

- App boot + JPA validate thành công trên DB restore từ `public_backup.sql` (không cần chạy tracking-refactor).
- Ingest REST/MQTT → cập nhật `last_location` + tạo alert SOS/geofence cơ bản.
- Snapshot/locations/SSE hoạt động cho operation đang chạy.
- Không còn reference Java tới bảng ngoài whitelist.
- Không có client LLM mới trong package tracking.