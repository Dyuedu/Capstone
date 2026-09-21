# Hướng Dẫn Chạy Toàn Bộ Non-Functional Test

Tài liệu này dùng để chạy trọn bộ non-functional testing cho VentourKids trên local hoặc staging. Dự án dùng Supabase cho Postgres, không khởi động Postgres Docker trong bộ test này.

**Kịch bản test case (NFT-ENV … NFT-UX):** [`NFT-TEST-SCENARIOS.md`](./NFT-TEST-SCENARIOS.md)  
**Excel điền Round 1:** `06-Testing/Report6_Non_Functional_Test_Cases.xlsx`

Health API: `http://localhost:8080/actuator/health` (nginx không proxy `/actuator`). Tài khoản mặc định: `admin.demo@seed.vn` / `123456`.

## 1. Điều Kiện Trước Khi Chạy

### Tool bắt buộc

- Docker Desktop
- Node.js và npm
- Flutter SDK
- k6
- Playwright Chromium
- curl

Kiểm tra tool trên Windows:

```powershell
.\06-Testing\non-functional\tools\install-nft-tools.ps1
```

Cài k6 và Playwright Chromium nếu thiếu:

```powershell
.\06-Testing\non-functional\tools\install-nft-tools.ps1 -Install
```

Kiểm tra tool trên Linux/macOS:

```bash
./06-Testing/non-functional/tools/install-nft-tools.sh
```

Cài k6 và Playwright Chromium nếu thiếu:

```bash
INSTALL=true ./06-Testing/non-functional/tools/install-nft-tools.sh
```

### Biến môi trường khuyến nghị

Windows PowerShell:

```powershell
$env:BASE_URL="http://localhost:18080"
$env:WEB_URL="http://localhost:5173"
$env:TEST_USER_IDENTIFIER="admin.demo@seed.vn"
$env:TEST_USER_EMAIL="admin.demo@seed.vn"
$env:TEST_USER_PASSWORD="123456"
$env:ADMIN_USER_IDENTIFIER="admin.demo@seed.vn"
$env:ADMIN_USER_PASSWORD="123456"
$env:GUIDE_USER_IDENTIFIER="guide1.seed@seed.vn"
$env:GUIDE_USER_PASSWORD="123456"
$env:HEALTH_URL="http://localhost:8080"
```

Linux/macOS:

```bash
export BASE_URL=http://localhost:18080
export WEB_URL=http://localhost:5173
export TEST_USER_IDENTIFIER=admin.demo@seed.vn
export TEST_USER_EMAIL=admin.demo@seed.vn
export TEST_USER_PASSWORD=123456
export ADMIN_USER_IDENTIFIER=admin.demo@seed.vn
export ADMIN_USER_PASSWORD=123456
export GUIDE_USER_IDENTIFIER=guide1.seed@seed.vn
export GUIDE_USER_PASSWORD=123456
export HEALTH_URL=http://localhost:8080
```

Biến tùy chọn để tăng coverage khi có seed data:

```powershell
$env:OPERATION_PLAN_ID="<uuid>"
$env:ATTENDANCE_TOUR_ID="<uuid>"
$env:MEDIA_TOUR_ID="<uuid>"
$env:MEDIA_ID="<uuid>"
$env:TRACKING_DEVICE_CODE="K6-BURST-001"
$env:TRACKING_DEVICE_SECRET="<secret-if-required>"
```

## 2. Khởi Động Môi Trường

### API, web, và infrastructure local

Chạy từ root project:

```powershell
docker compose up -d redis kafka elasticsearch mqtt ventourkid-api ventourkid-web nginx
```

Thêm monitoring:

```powershell
docker compose --profile monitoring up -d prometheus grafana
```

Nếu cần chạy web dev server riêng cho Playwright:

```powershell
cd 05-Development\ventourkid-web
npm ci
npm run dev -- --host 0.0.0.0 --port 5173
```

### Health check

```powershell
curl http://localhost:8080/actuator/health
curl http://localhost:8080/actuator/prometheus
curl http://localhost:9090/-/healthy
curl -i http://localhost:18080/api/v1/auth/session
```

Pass khi API health **trên cổng 8080** trả về `UP`, Prometheus scrape được metrics, và Grafana mở được tại `http://localhost:3000`.

## 3. Thứ Tự Chạy Toàn Bộ Test

Khuyến nghị chạy theo thứ tự này để tránh tạo tải lớn trước khi xác nhận hệ thống sẵn sàng.

### Bước 1: Smoke API

```powershell
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite smoke -BaseUrl http://localhost:18080
```

Mục tiêu:

- API health OK.
- Login OK.
- Auth session OK.
- Booking read endpoint OK.

Dừng lại nếu bước này fail.

### Bước 2: Security baseline

Nếu có Git Bash/WSL:

```bash
BASE_URL=http://localhost:18080 ./06-Testing/non-functional/security/jwt-security-test.sh
BASE_URL=http://localhost:18080 ATTEMPTS=25 ./06-Testing/non-functional/security/rate-limit-test.sh
TARGET=http://host.docker.internal:18080 ./06-Testing/non-functional/security/zap-scan.sh
```

Nếu chỉ dùng PowerShell, chạy các lệnh tương đương:

```powershell
curl -i http://localhost:18080/api/v1/auth/session
curl -i -H "Authorization: Bearer not.a.valid.jwt" http://localhost:18080/api/v1/auth/session
```

Mục tiêu:

- Missing/malformed JWT bị từ chối bằng 401 hoặc 403.
- Repeated bad login eventually bị rate-limit nếu cấu hình threshold đã bật.
- ZAP baseline không có High/Critical issue chưa được chấp nhận.

### Bước 3: Load API theo domain

```powershell
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite load -BaseUrl http://localhost:18080
```

Suite này bao phủ:

- auth
- booking
- catalog/blog
- operations
- tracking
- attendance
- media/search
- notification
- AI public endpoint

Mục tiêu:

- `http_req_failed < 1%` với các endpoint sẵn sàng dữ liệu.
- p95 phần lớn endpoint read <= 500 ms.
- p99 không vượt ngưỡng SLA nếu staging có cấu hình gần production.

### Bước 4: Full mixed load và soak

```powershell
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite full -BaseUrl http://localhost:18080
```

Suite này chạy:

- full-app mixed load
- soak test

Mục tiêu:

- Không tăng heap liên tục sau khi load dừng.
- Hikari pending threads < 5.
- Không có 5xx sustained spike.

### Bước 5: Scalability và stress riêng

```powershell
k6 run 06-Testing/non-functional/scalability/db-pool-stress.test.js
k6 run 06-Testing/non-functional/scalability/kafka-burst.test.js
k6 run 06-Testing/non-functional/reliability/spike.test.js
k6 run 06-Testing/non-functional/k6/auth/stress.test.js
```

Theo dõi Grafana/Prometheus bằng queries trong:

```text
06-Testing/non-functional/scalability/grafana-queries.md
```

### Bước 6: Web performance

Đảm bảo web đang chạy tại `WEB_URL`, sau đó:

```powershell
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite web -WebUrl http://localhost:5173
```

Mục tiêu:

- Route không blank body.
- HTTP status < 400.
- FCP <= 2500 ms mặc định.
- Load event <= 5000 ms mặc định.
- Transfer size <= 5 MB mặc định.

Có thể override ngưỡng:

```powershell
$env:WEB_PERF_FCP_MS="3000"
$env:WEB_PERF_LOAD_MS="7000"
$env:WEB_PERF_TRANSFER_BYTES="8000000"
```

### Bước 7.5: WebRTC LiveKit SFU Benchmark

```powershell
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite webrtc
```

Hoặc chạy trực tiếp Node.js script:

```powershell
node 06-Testing/non-functional/webrtc/livekit-load-test.mjs --publishers 5 --subscribers 50
```

Mục tiêu:

- Tỷ lệ kết nối Room & RTC Signal thành công >= 95%.
- p95 Join Latency <= 2000 ms.
- Đo băng thông SFU truyền tải trực tiếp dựa trên quy mô Publishers và Subscribers.

### Bước 8: Observability và alert verification

Đọc và chạy theo:

```text
06-Testing/non-functional/observability/metrics-verification.md
06-Testing/non-functional/observability/alert-test-playbook.md
```

Import dashboard:

```text
06-Testing/non-functional/observability/grafana-dashboard.json
```

### Bước 9: Reliability / chaos

Chỉ chạy sau khi smoke/load pass.

Đọc playbook:

```text
06-Testing/non-functional/reliability/chaos-playbook.md
06-Testing/non-functional/reliability/recovery-checklist.md
```

Không stop/start Postgres container. Database là Supabase.

## 4. Lệnh Chạy Một Phát

Khi local đã sẵn sàng đầy đủ:

```powershell
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite all -BaseUrl http://localhost:18080 -WebUrl http://localhost:5173
```

Lệnh `all` chạy:

- auth smoke
- full-app mixed load
- web performance
- mobile automation

Sau đó chạy thêm security, scalability, stress, chaos theo các bước riêng ở trên vì các bước này có khả năng làm hệ thống bị tải hoặc cần can thiệp hạ tầng.

## 5. Report Và Nơi Lưu

Mỗi lần chạy local tạo thư mục:

```text
07-Reports/non-functional/<yyyyMMdd-HHmmss>/
```

File quan trọng:

- `summary.md`: tổng hợp kết quả.
- `*-summary.json`: k6 machine-readable summary.
- `*.log`: console output.
- `web-performance.json`: chi tiết web performance.
- `web-performance-*.png`: screenshot từng route.
- `mobile-analyze.log`: Flutter analyze.
- `mobile-test.log`: Flutter test.
- `mobile-build.log`: Flutter build và size analysis.

## 6. Cách Đọc Kết Quả

### Pass có điều kiện

Chấp nhận nếu:

- Smoke pass 100%.
- Load test error rate <= 1%.
- Không có endpoint core nào p95 vượt SLA liên tục.
- Web routes không blank và không có HTTP 4xx/5xx.
- Mobile analyze/test/build pass.
- Prometheus target `ventourkid-api` up.
- Không có alert critical chưa giải thích được.

### Fail cần xử lý ngay

Xử lý ngay nếu:

- Login fail trong smoke.
- `/actuator/health` không `UP`.
- HTTP 5xx xuất hiện liên tục.
- Hikari pending >= 5 trong load/stress.
- JVM heap tăng liên tục sau soak.
- Web blank screen.
- Flutter build fail.
- ZAP báo High/Critical issue.

## 7. GitLab CI

CI đã có stage `non-functional`:

- `validate-nft-tooling`: check syntax JS/MJS của bộ NFT.
- `nft-web-performance`: build web, preview local, chạy Playwright web performance.
- `nft-mobile-automation`: chạy Flutter analyze/test/build.
- `nft-k6-environment-smoke`: manual job chạy k6 against `NFT_BASE_URL`.

Để chạy k6 trong CI, đặt biến:

```text
NFT_BASE_URL=https://<staging-domain>
TEST_USER_IDENTIFIER=<staging-test-user>
TEST_USER_PASSWORD=<password>
```

Sau đó trigger manual job `nft-k6-environment-smoke`.

## 8. Checklist Trước Khi Gửi Báo Cáo

- [ ] Smoke API pass.
- [ ] Security baseline đã chạy và lưu output.
- [ ] Load domain đã chạy.
- [ ] Full mixed load hoặc soak đã chạy.
- [ ] Web performance report có screenshot.
- [ ] Mobile automation có log và coverage.
- [ ] Prometheus/Grafana có bằng chứng metrics.
- [ ] Các lỗi fail có note root cause hoặc ticket theo dõi.
- [ ] `summary.md` đã được đưa vào báo cáo test.

## 9. Sự Cố Thường Gặp

### k6 not found

Chạy:

```powershell
.\06-Testing\non-functional\tools\install-nft-tools.ps1 -Install
```

Mở terminal mới sau khi cài.

### Login fail

Kiểm tra:

- Account test là seed (`admin.demo@seed.vn` / `123456`), không phải `loadtest@ventourkids.local`.
- Password đúng.
- Role/permission đủ để đọc endpoint.
- API dùng `identifier`, không dùng `email` trong payload login.

### Bash script không chạy trên Windows

Dùng Git Bash/WSL, hoặc chạy các lệnh curl PowerShell tương đương trong phần Security baseline.

### Web performance fail vì app chưa chạy

Khởi động web:

```powershell
cd 05-Development\ventourkid-web
npm run dev -- --host 0.0.0.0 --port 5173
```

### Mobile build fail vì Android SDK

Chạy:

```powershell
flutter doctor
```

Sửa Android SDK/license theo hướng dẫn Flutter.
