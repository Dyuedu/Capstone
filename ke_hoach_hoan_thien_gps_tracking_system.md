# Kế hoạch hoàn thiện hệ thống GPS Tracking

## Tổng Quan

- [x] Xây dựng luồng hoàn chỉnh: thiết bị GPS → MQTT/HTTPS → xác thực → lưu raw telemetry → xử lý vị trí → cập nhật realtime → phát hiện sự kiện → cảnh báo/escalation → audit.
- [x] Không triển khai cảnh báo lệch tuyến; tuyến Map4D chỉ dùng để hiển thị và tính ETA đến checkpoint tiếp theo.
- [x] Giữ nguyên dữ liệu hiện tại trong [public_backup.sql](/C:/Capstone2026/su26-sep490_g70/scripts/public_backup.sql); không dùng Flyway, không sửa `flyway_schema_history`, không cho ứng dụng tự đổi schema.
- [x] Admin chỉ quản lý kho thiết bị và credential; operator gán thiết bị; guide thay thiết bị; manager điều phối; school representative và parent chỉ xem đúng phạm vi được cấp.

## Hiện Trạng Đã Scan

- [x] Module tracking đã có REST/MQTT ingestion, HMAC-SHA256, nonce, sequence, AES-GCM credential, QR replacement, raw telemetry, last-known và polling 10 giây.
- [x] `TelemetryService` đang dùng timestamp thiết bị để cập nhật online state, từ chối sequence cũ nên chưa nhận được offline buffer, và rejection log có nguy cơ rollback cùng transaction.
- [x] MQTT hiện dùng shared credential, broker config cho phép anonymous trên `1883`, chưa có TLS/ACL và broker chưa nằm trong `docker-compose`.
- [x] `TrackingScopeService` còn fallback theo role; parent thiếu `TRACKING_VIEW`; API vẫn nhận operation-plan UUID tùy ý nên có nguy cơ IDOR.
- [x] Database chưa có xe thực tế, staff assignment, student-vehicle assignment hoặc checkpoint chuẩn; `tracker_assignments.target_id` đa hình và không có FK.
- [x] ETA còn tham chiếu TrackAsia trong backend trong khi Map4D client đã tồn tại; Map4D có Route, Matrix và Route ETA phù hợp cho phần này. [Map4D Service API](https://docs.map4d.vn/map4d-service/api/v1.2/)

## 1. Refactor Database Thủ Công

- [x] Tạo bộ script `00_preflight`, `01_expand`, `02_backfill`, `03_constraints`, `04_indexes`, `05_seed_policies`, `06_verify`; thêm `90_contract_legacy` chỉ chạy sau khi hệ thống mới ổn định.
- [x] `00_preflight` chỉ đọc và dừng ngay nếu có operation plan mồ côi, nhiều assignment active cùng target, target selected-student không thuộc roster hoặc thiếu extension cần thiết.
- [x] Thêm `operation_vehicles`, `operation_staff_assignments`, `operation_vehicle_rosters`, `vehicle_journeys`, `operation_checkpoints` và `operation_checkpoint_events`.
- [x] Manager claim operation plan chưa có người phụ trách, sau đó gán operator/guide; school representative được suy ra từ `bookings.school_id` và profile hiện tại.
- [x] Refactor `tracker_assignments` bằng `operation_vehicle_id` và `roster_student_id` có FK, CHECK theo `target_type`, partial unique cho active device và active target; giữ `target_id` trong một release để tương thích.
- [x] Backfill assignment VEHICLE hiện tại thành `operation_vehicles` với cùng UUID; assignment SELECTED_STUDENT phải ánh xạ sang `booking_roster_students`, trường hợp không ánh xạ được phải báo lỗi thay vì đoán.
- [x] Thêm vào telemetry: `protocol_version`, `credential_id`, `boot_id`, `event_type`, speed, heading, altitude, firmware, buffered, filtered coordinates, derived speed, quality status/flags và `processed_at`.
- [x] Thêm `device_ingestion_state`, `latest_tracker_locations`, `tracking_processing_outbox`, `tracking_geofence_states`, `operation_tracking_policies`, `tracking_alerts`, `notification_deliveries` và incident/student snapshot chuẩn hóa.
- [x] Mở rộng credential với MQTT client ID, username, encrypted broker password, broker-sync state, key version, reveal timestamp và credential grace period.
- [x] Script constraint dùng FK `NOT VALID` rồi `VALIDATE`; index lớn chạy riêng bằng `CREATE INDEX CONCURRENTLY`; `06_verify` so sánh row count, orphan, duplicate và assignment trước/sau.
- [x] Không drop cột/bảng cũ trong đợt đầu; `90_contract_legacy` chỉ được chạy sau backup, cutover thành công và hết thời gian rollback ứng dụng.

## 2. Device Protocol Và Ingestion

- [x] Định nghĩa protocol v2 gồm `deviceCode`, `credentialRef`, `bootId`, `eventId`, `sequenceNo`, nonce 128-bit, `POSITION|HEARTBEAT|SOS`, tọa độ, accuracy, speed, heading, battery, signal, firmware, `buffered` và UTC `recordedAt`.
- [x] Ký HMAC-SHA256 Base64URL trên canonical payload có thứ tự cố định và decimal chuẩn hóa; mọi thay đổi tọa độ, timestamp, event type hoặc sequence đều làm signature sai.
- [x] Replay được chặn bởi unique event ID, nonce và `(device, bootId, sequence)`; cho phép packet offline đến sai thứ tự nhưng chỉ xử lý latest-location khi `recordedAt` mới hơn.
- [x] MQTT production dùng TLS `8883`, TLS 1.2+, anonymous off, credential/client ID riêng từng thiết bị và ACL chỉ cho publish topic `ventourkids/v1/devices/{deviceCode}/telemetry`; backend dùng shared subscription QoS 1. Mosquitto Dynamic Security hỗ trợ client/role/ACL cập nhật lúc broker đang chạy. [Mosquitto Dynamic Security](https://mosquitto.org/documentation/dynamic-security/)
- [x] Listener bắt buộc kiểm tra device code trong topic, payload, credential và MQTT username trùng nhau; QoS duplicate được xử lý bằng idempotency.
- [x] HTTPS cung cấp single endpoint và batch endpoint tối đa 200 sự kiện/1 MB; endpoint v1 hiện tại được giữ một release dưới dạng adapter rồi mới deprecate.
- [x] Offline buffer chuẩn: lưu tối đa 24 giờ/10.000 event, gửi FIFO, retry exponential có jitter, 200 event mỗi HTTPS batch; buffered event không được làm thiết bị "online" bằng timestamp cũ.
- [x] Rate limit mặc định: 30 live event/phút/device với burst 60, 6 batch/phút/device, 600 request/phút/IP; broker giới hạn payload 64 KB.
- [x] Device creation chuyển qua trạng thái `PROVISIONING → READY|BROKER_SYNC_FAILED`; worker idempotent tạo broker client/ACL, admin có nút retry và chỉ lấy provisioning bundle một lần khi READY.
- [x] Bundle trả HMAC secret và MQTT password riêng biệt; QR v2 chỉ chứa device code, nonce và chữ ký QR, tuyệt đối không chứa secret.
- [x] Rotation thông thường cho phép credential cũ nhận buffered event được ghi trước thời điểm rotate trong grace window; replacement/revoke khóa credential và broker client cũ ngay lập tức.
- [x] Rejection log chạy transaction độc lập, chỉ lưu payload hash/metadata/reason/IP; không ghi secret, signature hoặc tọa độ chính xác vào application log.

## 3. Pipeline Xử Lý Vị Trí

- [x] Ingestion commit telemetry và outbox trong cùng transaction; dispatcher publish `tracking.telemetry.v1` lên Kafka theo device ID; consumer xử lý at-least-once và idempotent.
- [x] Quality gate loại khỏi latest-location khi accuracy trên 100 m, tọa độ ngoài biên hoặc vận tốc suy ra trên 160 km/h; raw event vẫn được giữ với quality flags.
- [x] Làm mượt bằng median ba điểm hợp lệ rồi EMA có alpha phụ thuộc accuracy; không ghi đè raw coordinates và không để buffered point cũ làm lùi vị trí hiện tại.
- [x] `latest_tracker_locations` được upsert có điều kiện theo `recordedAt`; API luôn trả observed time, received time, age, accuracy và quality state.
- [x] Thiết bị gửi vị trí mỗi 5 giây khi di chuyển, 30 giây khi đứng yên và heartbeat mỗi 60 giây; STALE sau 5 phút, OFFLINE sau 15 phút, cấu hình được theo operation plan.
- [x] Checkpoint dùng geofence tròn: trường 150 m, điểm đến 100 m, hysteresis 30 m; enter/exit cần hai mẫu liên tiếp hoặc dwell tối thiểu 10 giây.
- [x] Rời checkpoint chỉ là cảnh báo khi xe đang BOARDING/AT_CHECKPOINT nhưng guide chưa xác nhận departure; đang IN_TRANSIT không kiểm tra hành lang tuyến đường.
- [ ] Selected-student geofence so sánh wearable với xe được phân công, mặc định 100 m và ba mẫu/60 giây; chỉ bật khi consent `INDIVIDUAL_TRACKER=GRANTED`.
- [x] Stop anomaly: dưới 3 km/h, dịch chuyển dưới 30 m trong 15 phút, ngoài checkpoint và hành trình đang IN_TRANSIT; tự resolve khi di chuyển ổn định trở lại.
- [x] Speed anomaly: mặc định 80 km/h, cần ba mẫu liên tiếp hoặc 30 giây; impossible jump là lỗi chất lượng dữ liệu, không phải cảnh báo tài xế.
- [x] ETA dùng filtered vehicle location đến checkpoint chưa hoàn thành tiếp theo qua Map4D; tính lại tối đa mỗi 60 giây, khi xe đi thêm 250 m hoặc checkpoint đổi trạng thái; lỗi provider giữ ETA cũ tối đa 5 phút rồi báo unavailable.
- [x] Arrival/departure từ geofence chỉ tạo candidate; guide xác nhận mới thay đổi journey state, attendance checkpoint và thông báo cho parent.

## 4. RBAC, API Và Realtime

| Role | Phạm vi và quyền |
|---|---|
| Parent | Qua active `parent_trip_links`; chỉ xem xe của con, ETA/checkpoint và wearable của chính con khi có consent. |
| Tour guide | Qua active staff assignment; xem plan được gán, acknowledge alert, checkpoint, attendance, SOS, incident và QR replacement. |
| Tour operator | Qua staff assignment; quản lý xe/roster xe và gán hoặc tháo GPS, không tạo credential. |
| Tour manager | Claim/quản lý plan, phân công staff, cấu hình policy, xem raw telemetry có lý do, resolve/escalate alert và incident. |
| School representative | Qua school của booking; xem xe, checkpoint, attendance và cảnh báo thuộc trường; selected student yêu cầu consent và audit. |
| Admin | Tạo/list/rotate/revoke thiết bị, xem broker/credential/device health không có tọa độ; không xem live tracking. |

- [x] Thay ô nhập UUID bằng `GET /tracking/operations` trả danh sách operation plan đã scope và phân trang; mọi endpoint con kiểm tra lại scope ở service để chống IDOR.
- [x] API chính gồm snapshot/trail, vehicle/student assignment, QR replacement, journey departure/arrival, checkpoint confirmation, alert acknowledge/resolve, SOS và incident CRUD.
- [x] Cấp realtime ticket một lần qua `POST /tracking/realtime-tickets`, TTL 60 giây, hash lưu Redis và ràng buộc account, operation plan, role, visible targets.
- [x] SSE `GET /tracking/stream?ticket=...` phát `location.updated`, `device.state.changed`, `eta.updated`, `checkpoint.updated` và `alert.updated`; heartbeat 15 giây, stream tối đa 30 phút.
- [x] Redis Stream giữ event 15 phút để hỗ trợ `Last-Event-ID`; hết cửa sổ thì client lấy full snapshot; polling 15 giây với exponential backoff là fallback.
- [x] Audit stream-open/close thay vì từng SSE event; mọi lần xem selected student, trail, raw telemetry, incident snapshot, assignment và replacement đều lưu actor, scope, reason, result, request ID, IP và user agent.
- [x] Sửa permission seed để parent có `TRACKING_VIEW`, thêm CORS headers cho audit và reconnect, đồng thời gom hai audit service hiện tại thành một persistence service.

## 5. Cảnh Báo Và Vận Hành Tour

- [x] Alert có trạng thái `OPEN`, `ACKNOWLEDGED`, `RESOLVED`, `SUPPRESSED`; dedupe key ngăn spam và lưu first/last occurrence, severity, target, evidence và `next_escalation_at`.
- [x] Hỗ trợ OFFLINE, LOW_BATTERY, GEOFENCE_ENTER/EXIT, STUDENT_SEPARATION, STOP_TOO_LONG, SPEEDING, ETA_DELAY, SOS, ARRIVED, DEPARTED và DEVICE_REPLACED.
- [x] In-app/push gửi cho mọi cảnh báo actionable; email cho warning/critical; SMS chỉ cho SOS hoặc critical chưa được xác nhận sau 3 phút; retry 1/5/15 phút, tối đa ba lần.
- [x] Safety escalation mặc định guide → manager sau 5 phút → school representative; lỗi broker/provisioning/credential đi operator → admin và không cấp tọa độ cho admin.
- [x] Operator gán GPS vào `operation_vehicle`; guide thay bằng camera QR, xem trước thiết bị/xe, nhập lý do và xác nhận; transaction khóa hai assignment để tránh thay đồng thời.
- [x] Student-vehicle roster liên kết trực tiếp attendance; guide xác nhận boarding/check-out theo checkpoint, không tự động đánh dấu học sinh chỉ dựa vào GPS.
- [x] Guide có thao tác hold-to-confirm SOS, xác nhận departure/arrival, acknowledge alert và tạo incident cả khi offline; mobile outbox gửi bù bằng idempotency key.
- [x] Incident tự chụp snapshot 10 phút gần nhất gồm vị trí, thiết bị, alert, checkpoint và attendance; snapshot mã hóa, immutable và audit khi mở.
- [x] Web dùng Map4D cho parent/school/manager/operator; mobile guide chuyển về Map4D, thêm QR scanner, push notification, connection status và polling fallback.

## 6. Hạ Tầng, Retention Và Quan Sát

- [x] Thêm Mosquitto vào compose với TLS, persistent data, Dynamic Security, healthcheck và backend service credential; production không expose `1883`.
- [x] Redis giữ rate-limit bucket, realtime ticket, short-lived stream và distributed lock; PostgreSQL vẫn là nguồn dữ liệu chuẩn.
- [x] Tối ưu PostgreSQL bằng index `(device_id, recorded_at DESC)`, `(assignment_id, recorded_at DESC)`, BRIN theo thời gian, latest-location table và purge theo batch; chưa cần Timescale/PostGIS ở quy mô hiện tại.
- [x] Retention mặc định: telemetry 30 ngày, ingestion log 14 ngày, realtime stream 15 phút, route cache 24 giờ, audit 365 ngày; incident snapshot giữ theo policy incident hiện tại và legal hold.
- [x] Metrics gồm accepted/rejected telemetry, ingestion latency, outbox backlog, Kafka lag, MQTT connections, offline ratio, open alerts, SSE clients, Map4D errors/cache hit, notification delivery và Hikari pool.
- [x] Grafana có dashboard pipeline và safety operations; alert hạ tầng khi reject tăng đột biến, outbox quá 60 giây, broker disconnect hàng loạt, Kafka lag, DB pool trên 80% hoặc TLS certificate sắp hết hạn.
- [x] Backup PostgreSQL hằng ngày (`backup_postgres.sh`); backup Mosquitto dynamic-security/config/certificate (`backup_mosquitto.sh`); Redis/Kafka được xem là rebuildable.
- [ ] PITR nếu provider hỗ trợ; mục tiêu DR mặc định RPO 24 giờ hoặc 5 phút khi có PITR, RTO 2 giờ; thực hiện restore drill trước production và mỗi quý (DR_RUNBOOK.md đã viết, drill chưa thực hiện).

## 7. Thứ Tự Triển Khai Và Kiểm Thử

- [x] Release A: chạy preflight/expand/backfill/verify, deploy entity dual-read/dual-write, chưa bật alert; rollback ứng dụng vẫn dùng được schema cũ.
- [x] Release B: bật broker TLS, provisioning v2, REST/MQTT v2, simulator và offline batch; giữ ingestion v1 trong một release.
- [x] Release C: bật outbox/Kafka, smoothing/latest-location/geofence/ETA/anomaly ở shadow mode; đối chiếu kết quả trước khi phát cảnh báo.
- [x] Release D: bật SSE, role-scoped UI, QR replacement, journey/checkpoint/attendance và incident.
- [x] Release E: bật push/email/SMS/escalation; theo dõi false-positive, sau thời gian ổn định mới chạy script contract legacy.
- [x] Unit test HMAC golden vectors, tampering, replay, out-of-order buffer, credential rotation, topic mismatch, rate limit, smoothing, geofence hysteresis, stop/speed và ETA cache (`TelemetryLocationProcessorTest.java`, `TelemetryServiceTest.java` thêm 2 test buffer).
- [x] Integration test skeleton bằng PostgreSQL/Redis/Kafka Testcontainers: `TrackingIntegrationTest.java` — smoke context load + 4 TODO stubs (QoS duplicate, broker restart, MQTT failover, load baseline).
- [ ] Security test đầy đủ ma trận role và cross-plan IDOR; xác nhận parent không xem trẻ khác, school rep không xem trường khác, admin không nhận tọa độ và secret không xuất hiện trong log/QR.
- [ ] E2E bắt đầu từ admin provisioning → operator assignment → simulator online/offline → guide replacement/checkpoint/SOS → parent live view → manager escalation.
- [ ] Load baseline 500 thiết bị gửi mỗi 5 giây, reconnect burst gấp năm lần; mục tiêu không mất event, không tạo duplicate side effect, p95 ingestion dưới 300 ms và live update dưới 2 giây.

## Giả Định Đã Khóa

- [x] Giữ toàn bộ dữ liệu hiện tại; migration theo expand/backfill/contract và do bạn tự chạy.
- [x] Không dùng Flyway dưới bất kỳ hình thức nào.
- [x] Dùng Mosquitto per-device, SSE, manager phân công staff, admin chỉ xử lý kỹ thuật và notification theo mức độ rủi ro.
- [x] Repo chưa có firmware nên deliverable gồm protocol specification, test vectors và GPS simulator/reference client; firmware thực tế tích hợp sau theo cùng contract.
- [x] Geofence v1 là hình tròn và state-aware; không có route-deviation alert.
