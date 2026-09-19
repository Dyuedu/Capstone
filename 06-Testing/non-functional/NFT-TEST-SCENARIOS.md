# Kịch bản kiểm thử phi chức năng — VentourKids

| Field | Giá trị |
| --- | --- |
| Document | `KTBMS_Report6_Non-Functional Test` |
| Version | `v2.0.0` |
| Ngày | `2026-09-19` |
| Phạm vi | Toàn hệ thống: API, Web, Mobile, LiveKit, observability |
| Công cụ | k6, Playwright, curl, OWASP ZAP, Flutter, Prometheus/Grafana |
| Evidence | `07-Reports/non-functional/<yyyyMMdd-HHmmss>/` |

Tài liệu này là **kịch bản chính** (test case catalog). Cách bật stack và lệnh runner nằm ở `FULL-RUN-GUIDE.md`.

---

## 1. Mục tiêu

Xác nhận hệ thống đáp ứng NFR khi chạy **toàn stack**, không kiểm tra nghiệp vụ (đã cover ở integration):

- Performance / load / soak / stress / spike
- Security baseline (JWT, rate limit, header, ZAP)
- Reliability (phục hồi sau Redis / Kafka / restart API)
- Scalability (Hikari pool, Kafka burst)
- Web performance và Mobile size/stability
- WebRTC LiveKit
- Observability (metrics + alert)

## 2. Phạm vi

### Trong phạm vi

| Nhóm | ID prefix | Đối tượng |
| --- | --- | --- |
| Môi trường & smoke | `NFT-ENV` | Health, login 1 lần, session, booking read |
| Bảo mật | `NFT-SEC` | JWT, rate-limit, RBAC admin, header, ZAP |
| Hiệu năng theo domain | `NFT-PERF` | Auth session, booking, catalog, ops, tracking, attendance, media, notification, AI |
| Tải hỗn hợp & soak | `NFT-LOAD` | Mixed API + soak 30 phút |
| Scalability | `NFT-SCALE` | DB pool, Kafka burst, stress, spike |
| Reliability | `NFT-REL` | Redis down, Kafka down, restart API |
| Web | `NFT-WEB` | FCP, load, transfer, blank page |
| Mobile | `NFT-MOB` | analyze, test, APK size, UX thiết bị |
| WebRTC | `NFT-RTC` | Join LiveKit |
| Observability | `NFT-OBS` | Prometheus, Grafana, alert |
| Usability | `NFT-UX` | Checklist Flutter field ops |

### Ngoài phạm vi

- Unit / integration / UAT
- Payment gateway (không có trong product)
- Chaos trên **Postgres/Supabase** — không stop DB
- Soak/stress production-capacity trên máy local yếu (dùng profile **Report** bên dưới)

## 3. Môi trường và tài khoản

Nginx **chỉ proxy `/api/`**. Actuator **không** đi qua `localhost:18080`.

| Thành phần | URL đúng | Ghi chú |
| --- | --- | --- |
| API (nginx) | `http://localhost:18080/api/v1` | Dùng cho k6 `BASE_URL=http://localhost:18080` |
| API (direct) | `http://localhost:8080` | Health + Prometheus scrape |
| Health | `http://localhost:8080/actuator/health` | Phải `UP` |
| Metrics | `http://localhost:8080/actuator/prometheus` | |
| Web | `http://localhost:5173` hoặc `http://localhost:18080` | Suite web dùng `WEB_URL` |
| Prometheus | `http://localhost:9090` | Profile `monitoring` |
| Grafana | `http://localhost:3000` | `admin` / `ventourkids` |

**Tài khoản seed** (`06-Testing/seed_data_example/ACCOUNTS.md`), password `123456`:

| Biến | Giá trị mặc định | Dùng cho |
| --- | --- | --- |
| `TEST_USER_IDENTIFIER` | `admin.demo@seed.vn` | Hầu hết read API |
| `ADMIN_USER_IDENTIFIER` | `admin.demo@seed.vn` | Admin endpoints |
| `GUIDE_USER_IDENTIFIER` | `guide1.seed@seed.vn` | Attendance / tracking |

Fallback nếu seed khác: `admin@test.vn` / `123456`. **Không** dùng `loadtest@ventourkids.local` trừ khi đã tạo user đó.

Login payload dùng `identifier` + `password` + `deviceId`. **Không** login lại mỗi VU — login **một lần trong `setup()`**, VU chỉ gọi API có token. Login lặp = dính `429`, **không** phải fail performance.

## 4. SLA

| Metric | Target | Áp dụng |
| --- | --- | --- |
| p95 read | ≤ 500 ms | Booking, catalog, session, notification, tracking list |
| p95 auth | ≤ 400 ms | `/auth/session` (không tính login) |
| p95 booking | ≤ 700 ms | `/bookings` |
| p95 tracking | ≤ 300 ms | `/tracking/operations` |
| p99 write/heavy | ≤ 1500 ms | AI query, search, soak |
| HTTP failed | < 1% | Không tính 429 của **bài rate-limit** |
| Login throughput | ≥ 100 req/s | Chỉ khi **tắt** rate-limit hoặc dùng nhiều user; mặc định **không** đo bằng login storm |
| Read throughput | ≥ 200 req/s | Booking list, 50 VU |
| Hikari pending | < 5 | Load / stress / soak |
| JVM heap | < 85% và không tăng sau khi dừng soak | Soak |
| Web FCP | ≤ 2500 ms | Route public |
| Web load | ≤ 5000 ms | |
| Web transfer | ≤ 5 MB | Có thể nới `WEB_PERF_TRANSFER_BYTES` nếu asset cố định |
| WebRTC join p95 | ≤ 2000 ms | Tỷ lệ join ≥ 95% |

`4xx` do thiếu quyền/role (403) trên endpoint không thuộc role tài khoản đang dùng **không** tính fail SLA nếu kịch bản đã ghi nhận. Fail khi **5xx sustained** hoặc core read (session, public catalog, health) lỗi.

## 5. Hai profile thời lượng

| Profile | Khi nào | Load stages | Soak |
| --- | --- | --- | --- |
| **Report** (khuyến nghị local / nộp bài) | Máy dev, chứng minh tool + SLA ngắn | `30s:10, 1m:20, 30s:0` | `1m:10, 5m:10, 30s:0` |
| **Full** | Staging gần production | `2m:10, 5m:50, 8m:50, 2m:0` | `2m:30, 30m:30, 2m:0` |

Thứ tự bắt buộc: **ENV smoke → SEC → PERF/LOAD → SCALE → WEB/MOB/RTC → OBS → REL**. Smoke fail thì dừng.

---

## 6. Điều kiện tiên quyết (chung)

1. Docker Desktop đang chạy. Có `.env` từ `.env.example` (Supabase, JWT, LiveKit).
2. Stack: `docker compose up -d redis kafka elasticsearch mqtt ventourkid-api ventourkid-web nginx`
3. Monitoring: `docker compose --profile monitoring up -d prometheus grafana`
4. Tool: `.\06-Testing\non-functional\tools\install-nft-tools.ps1 -Install`
5. Seed account đăng nhập được.
6. PowerShell:

```powershell
$env:BASE_URL="http://localhost:18080"
$env:HEALTH_URL="http://localhost:8080"
$env:WEB_URL="http://localhost:5173"
$env:TEST_USER_IDENTIFIER="admin.demo@seed.vn"
$env:TEST_USER_PASSWORD="123456"
$env:ADMIN_USER_IDENTIFIER="admin.demo@seed.vn"
$env:ADMIN_USER_PASSWORD="123456"
$env:GUIDE_USER_IDENTIFIER="guide1.seed@seed.vn"
$env:GUIDE_USER_PASSWORD="123456"
```

Tuỳ chọn coverage sâu: `OPERATION_PLAN_ID`, `ATTENDANCE_TOUR_ID`, `MEDIA_TOUR_ID`, `MEDIA_ID`.

---

## 7. Kịch bản chi tiết

Cột **Round 1** để trống trên Excel; điền Passed / Failed / Pending / N/A khi chạy.

### 7.1 Môi trường và smoke — `NFT-ENV`

| ID | Mô tả | Thủ tục | Kết quả mong đợi | Pre-condition | Tool / lệnh |
| --- | --- | --- | --- | --- | --- |
| NFT-ENV-01 | API health UP (direct) | 1. `curl http://localhost:8080/actuator/health` | Body chứa `"status":"UP"` hoặc `UP`. HTTP 200. | API container healthy | curl |
| NFT-ENV-02 | Prometheus scrape API | 1. `curl http://localhost:8080/actuator/prometheus` 2. `curl http://localhost:9090/-/healthy` | Metrics có `http_server_requests`, `hikaricp`, `jvm_memory`. Prometheus healthy. Target `ventourkid-api` `up==1`. | Profile monitoring | curl |
| NFT-ENV-03 | Nginx chỉ proxy API path | 1. `curl -i http://localhost:18080/api/v1/auth/session` 2. `curl -i http://localhost:18080/actuator/health` | `/api/` tới backend (401/403 JSON). `/actuator/health` qua nginx **có thể** ra HTML web — **không** dùng URL này làm health. | nginx up | curl |
| NFT-ENV-04 | Login seed 1 lần | POST `/api/v1/auth/login` với `identifier=admin.demo@seed.vn`, `password=123456`, `deviceId=nft-smoke` | HTTP 200, có `data.accessToken`. | Seed account | curl / k6 |
| NFT-ENV-05 | Auth smoke 5 VU × 1 phút | `.\06-Testing\non-functional\tools\run-nft.ps1 -Suite smoke` | Health (nếu script trỏ `:8080`) UP; login OK; session 200. `http_req_failed < 1%`. | ENV-01, ENV-04 | k6 `auth/smoke`, `booking/smoke` |
| NFT-ENV-06 | Booking smoke read | Cùng suite smoke, GET `/api/v1/bookings` với token | HTTP 200, body có `data`. Role không có booking thì 200 + list rỗng **vẫn pass**. 403 vì sai role → đổi `TEST_USER_IDENTIFIER`. | Token staff | k6 `booking/smoke` |

**Gate:** ENV-01 và ENV-04 must pass trước mọi bài load.

### 7.2 Bảo mật — `NFT-SEC`

| ID | Mô tả | Thủ tục | Kết quả mong đợi | Pre-condition | Tool / lệnh |
| --- | --- | --- | --- | --- | --- |
| NFT-SEC-01 | Thiếu JWT bị từ chối | `GET http://localhost:18080/api/v1/auth/session` không header | HTTP 401 hoặc 403. Không stack trace. | API up | `jwt-security-test.sh` |
| NFT-SEC-02 | JWT sai định dạng bị từ chối | `Authorization: Bearer not.a.valid.jwt` gọi session | HTTP 401/403. Body không lộ secret. | API up | `jwt-security-test.sh` |
| NFT-SEC-03 | JWT hợp lệ đọc session | Login lấy token, GET session | HTTP 200, có `data`. | ENV-04 | curl |
| NFT-SEC-04 | Rate-limit login sai | 25 lần POST login password sai cùng identifier | Xuất hiện **ít nhất một** HTTP 429. | `AUTH_RATE_LIMIT_LOGIN` bật | `rate-limit-test.sh` |
| NFT-SEC-05 | Admin API chặn user thường | Login `parent.demo@seed.vn`, GET `/api/v1/admin/roles` | HTTP 401/403. | Parent seed | curl |
| NFT-SEC-06 | Public API không lộ PII | GET `/api/v1/public/tour-packages?page=0&size=12` | 200/204. Body không có email/phone phụ huynh, token, secret. | Catalog public | curl |
| NFT-SEC-07 | Security header nginx | `curl -I http://localhost:18080/` | Có `X-Content-Type-Options` và/hoặc `X-Frame-Options` / `Referrer-Policy` nếu đã cấu hình. Thiếu header → Failed + note, không chặn các case khác. | nginx | curl |
| NFT-SEC-08 | ZAP baseline (tuỳ chọn) | `TARGET=http://host.docker.internal:18080 ./06-Testing/non-functional/security/zap-scan.sh` | Không High/Critical chưa chấp nhận. Medium ghi note. N/A nếu chưa pull image. | Docker ZAP | OWASP ZAP |

Chạy SEC-04 **sau** smoke và **trước** load. Không chạy load ngay sau 25 login sai trên **cùng** user — đợi hết window hoặc dùng user khác.

### 7.3 Hiệu năng theo domain — `NFT-PERF`

Mỗi case: login **một lần** `setup()`, 50 VU giữ tải (profile Full) hoặc 20 VU (Report). Threshold chung: failed < 1%, p95 theo SLA §4.

| ID | Mô tả | Endpoint chính | Thủ tục | Pass | Pre-condition |
| --- | --- | --- | --- | --- | --- |
| NFT-PERF-01 | Auth session load | `GET /auth/session` | k6 `k6/auth/load.test.js`. **Cấm** login mỗi iteration. | p95 ≤ 400 ms; failed < 1% | Token setup() |
| NFT-PERF-02 | Booking list load | `GET /bookings` | `k6/booking/load.test.js` | p95 ≤ 700 ms; throughput đọc ≥ 200 req/s khi Full | Staff token |
| NFT-PERF-03 | Catalog public + staff | `GET /public/tour-packages`, `/public/blog-posts`, `/tour-packages`, `/destinations`, `/activities` | `k6/catalog/load.test.js` | Public 200/204; staff 200; p95 ≤ 500 ms | Token staff |
| NFT-PERF-04 | Operation plans | `GET /operation-plans`, `/tracking/operations` (+ ready-check nếu có `OPERATION_PLAN_ID`) | `k6/operations/load.test.js` | 200; p95 ≤ 500 ms | TM/Admin token |
| NFT-PERF-05 | Tracking operations | `GET /tracking/operations` | `k6/tracking/load.test.js` | p95 ≤ 300 ms | Role tracking |
| NFT-PERF-06 | Attendance list | `GET /attendance/active-tours`, `upcoming-tours`, `tour-history` | `k6/attendance/load.test.js` với guide token | 200; p95 ≤ 500 ms | `guide1.seed` |
| NFT-PERF-07 | Media + search | `GET /media/review-queue`, `/search/media`, `/search/students/images` | `k6/media/load.test.js` | 200 hoặc 403 đúng role (ghi note); không 5xx | Token có quyền media |
| NFT-PERF-08 | Notification | `GET /notifications`, `/notifications/unread-count` | `k6/notification/load.test.js` | 200; p95 ≤ 500 ms | Token |
| NFT-PERF-09 | AI public | `GET /ai/config`, `POST /ai/query` | `k6/ai/load.test.js` | config 200/204; query 200/202/400/429/503 **chấp nhận**; không 5xx kéo dài | AI bật hoặc 503 có kiểm soát |
| NFT-PERF-10 | Admin dashboard | `GET /admin/dashboard`, `/admin/roles`, `/admin/schools` | `k6/admin/load.test.js` — **phải** login 1 lần setup, không login trong VU | 200 với admin; p95 ≤ 700 ms | Admin token |

Lệnh gói domain:

```powershell
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite load -BaseUrl http://localhost:18080
```

**Lưu ý script cũ:** `auth/load.test.js` và `admin/load.test.js` từng login mỗi VU → 429 hàng loạt. Khi chạy chính thức: sửa script dùng `authenticateSetup()` hoặc coi 429 là **lỗi kịch bản**, không kết luận hệ thống yếu.

### 7.4 Tải hỗn hợp và soak — `NFT-LOAD`

| ID | Mô tả | Thủ tục | Kết quả mong đợi | Pre-condition |
| --- | --- | --- | --- | --- |
| NFT-LOAD-01 | Mixed surface (public + authenticated) | `run-nft.ps1 -Suite full` phần `full-app/load.test.js` | Public 200/204/429/503; authenticated 200; failed < 1% trên nhóm authenticated; p95 đọc ≤ 500 ms | PERF smoke đã pass |
| NFT-LOAD-02 | Soak ổn định | `k6/soak.test.js`. Full: 30 VU × 30 phút. Report: 10 VU × 5 phút. Theo dõi heap + Hikari trên Grafana | failed < 1%; p95 ≤ 750 ms; heap không tăng sau khi dừng; Hikari pending < 5; không 5xx sustained | Metrics scrape được **qua :8080** |
| NFT-LOAD-03 | Không scrape actuator qua nginx | Trong soak/stress, metrics lấy `http://localhost:8080/actuator/prometheus` | Không fail soak vì nginx trả HTML | NFT-ENV-03 |

### 7.5 Scalability — `NFT-SCALE`

| ID | Mô tả | Thủ tục | Kết quả mong đợi | Pre-condition |
| --- | --- | --- | --- | --- |
| NFT-SCALE-01 | Hikari pool stress | `k6 run 06-Testing/non-functional/scalability/db-pool-stress.test.js` Login 1 lần, tăng VU 25→150 | failed < 5%; p95 < 2500 ms; `hikaricp_connections_pending < 5` phần lớn thời gian. Pending ≥ 5 là **Fail** capacity | Grafana Hikari panel |
| NFT-SCALE-02 | Kafka / telemetry burst | `k6 run .../scalability/kafka-burst.test.js` | API không 5xx hàng loạt; Kafka up; producer/telemetry hồi sau burst | Kafka healthy |
| NFT-SCALE-03 | Stress tìm điểm gãy | `k6 run .../k6/auth/stress.test.js` trên **session**, không login storm | Ghi VU khi p95 > 2000 ms hoặc failed > 1%. Đó là breaking point, không phải fail sản phẩm nếu dưới 150 VU local | Token reuse |
| NFT-SCALE-04 | Spike 5→500→5 VU | `k6 run .../reliability/spike.test.js` | Trong spike: p95 < 3000 ms chấp nhận. Sau hạ tải: failed < 1%, health UP, không cần restart tay | Smoke pass |

### 7.6 Reliability — `NFT-REL`

Chỉ chạy **sau** LOAD pass. **Cấm** `docker compose stop postgres`. DB là Supabase.

| ID | Mô tả | Thủ tục | Kết quả mong đợi | Pre-condition |
| --- | --- | --- | --- | --- |
| NFT-REL-01 | Redis gián đoạn 60s | 1. Chạy session load. 2. `docker compose stop redis` 60s. 3. `docker compose up -d redis` | Login/session phục hồi không restart API. Rate-limit có thể reset — ghi nhận. Health UP sau 2 phút | Redis dùng cho session/limit |
| NFT-REL-02 | Kafka gián đoạn | 1. Tracking load. 2. `docker compose stop kafka`. 3. Quan sát API + alert. 4. `up -d kafka` | API HTTP không chết hẳn; tracking/async hồi. Alert broker down nếu có rule | Kafka + tracking |
| NFT-REL-03 | Restart API lúc spike | 1. Spike test. 2. `docker compose restart ventourkid-api`. 3. Chờ health | Health UP; nginx `/api/` 200 trở lại; không 5xx sau 5 phút | REL playbook |
| NFT-REL-04 | Recovery checklist | Đi hết `reliability/recovery-checklist.md` | Tất cả mục checked hoặc N/A có lý do | REL-01..03 |

### 7.7 Web performance — `NFT-WEB`

Web phải chạy (`npm run dev -- --port 5173` hoặc container web). Route mặc định: `/`, `/login`, `/packages` (hoặc `/tour-packages` nếu app dùng slug đó), `/blog`, `/ai`.

| ID | Mô tả | Thủ tục | Kết quả mong đợi | Pre-condition |
| --- | --- | --- | --- | --- |
| NFT-WEB-01 | Route public render | `run-nft.ps1 -Suite web -WebUrl http://localhost:5173` | HTTP < 400; body không rỗng; screenshot từng route | Web up |
| NFT-WEB-02 | FCP / load | Cùng script Playwright | FCP ≤ 2500 ms; load ≤ 5000 ms | WEB-01 |
| NFT-WEB-03 | Transfer size | Cùng script | Transfer ≤ 5 MB. Vượt ngưỡng → Failed performance, ghi KB thực tế; không block security | WEB-01 |
| NFT-WEB-04 | Không blank `/blog` `/ai` | Kiểm `web-performance.json` | Không `HTTP 0`, không blank body. Sai path (`/tour-packages` vs `/packages`) thì sửa `WEB_PERF_ROUTES` rồi chạy lại | Route đúng app |

```powershell
$env:WEB_PERF_ROUTES="/,/login,/packages,/blog,/ai"
# nếu 404: "/,/login,/tour-packages,/blog,/ai"
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite web -WebUrl http://localhost:5173
```

### 7.8 Mobile — `NFT-MOB`

| ID | Mô tả | Thủ tục | Kết quả mong đợi | Pre-condition |
| --- | --- | --- | --- | --- |
| NFT-MOB-01 | Flutter analyze | `cd 05-Development/ventourkid-mobile; flutter analyze --no-fatal-infos` | Exit 0. Error = Fail. Info/warning ghi note | Flutter SDK |
| NFT-MOB-02 | Unit/widget + coverage | `flutter test --coverage` | Exit 0. Coverage artifact lưu report | MOB-01 gần sạch |
| NFT-MOB-03 | APK size | `flutter build apk --release --analyze-size` (**không** `--debug --analyze-size`) | Build OK; size không nhảy bất thường so baseline | Android SDK |
| NFT-MOB-04 | Thi bị thật / emulator | Checklist `mobile/mobile-nft-checklist.md`: phone, tablet, low-memory; offline tracking/attendance; push | Screenshot + ghi model/OS | APK cài được |

`run-nft.ps1 -Suite mobile` nếu vẫn gọi `--debug --analyze-size` thì **chạy tay** lệnh MOB-03.

### 7.9 WebRTC — `NFT-RTC`

| ID | Mô tả | Thủ tục | Kết quả mong đợi | Pre-condition |
| --- | --- | --- | --- | --- |
| NFT-RTC-01 | LiveKit join load | `run-nft.ps1 -Suite webrtc` hoặc `node .../livekit-load-test.mjs --publishers 5 --subscribers 50` | Join success ≥ 95%; p95 join ≤ 2000 ms | `LIVEKIT_*` trong `.env` |

### 7.10 Observability — `NFT-OBS`

| ID | Mô tả | Thủ tục | Kết quả mong đợi | Pre-condition |
| --- | --- | --- | --- | --- |
| NFT-OBS-01 | Metric families | Làm theo `observability/metrics-verification.md` trên `:8080` | Có `http_server_requests_seconds_*`, `jvm_memory_*`, `hikaricp_connections_*`, `process_cpu_usage` | ENV-02 |
| NFT-OBS-02 | Grafana dashboard | Import `observability/grafana-dashboard.json` | Panel rate / latency / error / heap / Hikari có data lúc load | Grafana up |
| NFT-OBS-03 | Alert 4xx | `ATTEMPTS=60` rate-limit script; query `rate(...status=~"4.."[5m])` | Series tăng; rule pending/firing nếu đủ thời gian. N/A nếu chưa có rule | SEC-04 |
| NFT-OBS-04 | Alert target down | `docker compose stop ventourkid-api` → `up{job="ventourkid-api"}==0` → start lại | Alert down; sau start `up==1` | Monitoring |
| NFT-OBS-05 | Loki/Tempo | Kiểm stack | **N/A có giải thích**: hiện metrics-only (1/3 observabilty). Không Fail sản phẩm NFT v2. | — |

### 7.11 Usability — `NFT-UX`

| ID | Mô tả | Thủ tục | Kết quả mong đợi | Pre-condition |
| --- | --- | --- | --- | --- |
| NFT-UX-01 | Flutter UX field | `usability/flutter-ux-checklist.md` | Navigation, loading/empty, form, a11y 48dp, SOS ≤ 2 taps, offline mark | Device + role Guide/Parent |
| NFT-UX-02 | Evidence UX | Screenshot phone + tablet; ghi role | File trong thư mục report | UX-01 |

---

## 8. Bảng traceability NFR → case

| NFR | Case |
| --- | --- |
| Latency p95/p99 API | NFT-PERF-*, NFT-LOAD-01/02 |
| Availability / recovery | NFT-ENV-01, NFT-REL-* |
| Throughput read | NFT-PERF-02 |
| Auth security | NFT-SEC-01..05 |
| Rate limit | NFT-SEC-04, NFT-OBS-03 |
| Pool / capacity | NFT-SCALE-01 |
| Async telemetry | NFT-SCALE-02, NFT-REL-02 |
| Web UX performance | NFT-WEB-* |
| Mobile reliability/size | NFT-MOB-* |
| Live stream | NFT-RTC-01 |
| Monitoring | NFT-OBS-* |
| Field usability | NFT-UX-* |

## 9. Pass / Fail tổng thể

**Sign-off được** khi:

- Tất cả `NFT-ENV-01`, `NFT-ENV-04`, `NFT-SEC-01`, `NFT-SEC-02` Passed
- Load domain core (PERF-01, 02, 03, 08) error < 1% và p95 không vượt SLA liên tục
- WEB-01 không blank / không HTTP 4xx–5xx
- OBS-01 target API up
- Mọi Failed có note nguyên nhân (script, data, NFR thật)

**Không sign-off** khi:

- Health không UP
- Login seed fail
- 5xx sustained
- Hikari pending ≥ 5 trong load
- Heap tăng sau soak
- ZAP High/Critical chưa chấp nhận (nếu đã chạy SEC-08)

## 10. Evidence mỗi lượt chạy

```text
07-Reports/non-functional/<yyyyMMdd-HHmmss>/
  summary.md
  *-summary.json
  *.log
  web-performance.json
  web-performance-*.png
  webrtc-summary.json
  mobile-analyze.log / mobile-test.log / mobile-build.log
```

Điền Round 1 trên `06-Testing/Report6_Non_Functional_Test_Cases.xlsx`. Copy `summary.md` vào báo cáo.

## 11. Lỗi kịch bản cũ (không lặp)

| Hiện tượng lần chạy 2026-08-11 | Cách kịch bản v2 xử lý |
| --- | --- |
| `loadtest@ventourkids.local` không tồn tại | Dùng `admin.demo@seed.vn` / `guide1.seed@seed.vn` |
| Auth load 96% fail vì 429 | PERF-01 chỉ đo `/auth/session`; rate-limit tách SEC-04 |
| `localhost:18080/actuator/health` ra web | ENV-01 bắt buộc `:8080` |
| `/blog` HTTP 0, `/packages` vs `/tour-packages` | WEB-04 cho phép sửa `WEB_PERF_ROUTES` |
| `flutter build apk --debug --analyze-size` invalid | MOB-03 dùng `--release --analyze-size` |
| Soak/stress rút 10s rồi kết luận SLA | Phân profile Report vs Full; không sign-off capacity từ quick stage |

## 12. Lệnh chạy theo kịch bản

```powershell
# 1) Smoke = ENV-05/06
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite smoke -BaseUrl http://localhost:18080

# 2) Security = SEC-01..04 (Git Bash)
$env:BASE_URL="http://localhost:18080"
bash ./06-Testing/non-functional/security/jwt-security-test.sh
bash ./06-Testing/non-functional/security/rate-limit-test.sh

# 3) Domain load = PERF-*
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite load -BaseUrl http://localhost:18080

# 4) Mixed + soak = LOAD-*
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite full -BaseUrl http://localhost:18080

# 5) Web / mobile / webrtc
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite web -WebUrl http://localhost:5173
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite mobile
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite webrtc
```

Scale / chaos chạy **từng case** SCALE-* và REL-*, không gói vào `-Suite all`.
