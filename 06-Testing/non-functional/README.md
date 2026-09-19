# Non-Functional Testing — VentourKids

**Kịch bản test (catalog):** [`NFT-TEST-SCENARIOS.md`](./NFT-TEST-SCENARIOS.md)  
**Excel Report 6:** `06-Testing/Report6_Non_Functional_Test_Cases.xlsx`  
**Cách chạy stack/tool:** [`FULL-RUN-GUIDE.md`](./FULL-RUN-GUIDE.md)

Bộ NFT đo toàn hệ thống VentourKids (API, Web, Mobile, LiveKit, observability). Không thay integration/unit.

| Thư mục          | Loại kiểm thử             | Tool                | Case prefix |
| ------------------ | ---------------------------- | ------------------- | --- |
| `k6/`            | Performance & Load Testing   | k6                  | `NFT-PERF`, `NFT-LOAD` |
| `security/`      | Security Testing             | OWASP ZAP, curl     | `NFT-SEC` |
| `reliability/`   | Reliability & Stress Testing | k6, Docker          | `NFT-REL`, `NFT-SCALE` |
| `scalability/`   | Scalability Testing          | k6, Prometheus      | `NFT-SCALE` |
| `observability/` | Observability Verification   | Prometheus, Grafana | `NFT-OBS` |
| `usability/`     | Usability Testing            | Manual checklist    | `NFT-UX` |
| `web/` / `mobile/` / `webrtc/` | Client NFT | Playwright, Flutter, Node | `NFT-WEB`, `NFT-MOB`, `NFT-RTC` |

---

## 🚀 Yêu cầu cài đặt

### 1. k6 (Load Testing)

```powershell
# Windows — winget
winget install k6

# Hoặc Chocolatey
choco install k6

# Kiểm tra
k6 version
```

### 2. Docker (đã có sẵn)

Stack VentourKids chạy hoàn toàn bằng Docker Compose.

### 3. OWASP ZAP (Security)

```bash
# Pull image
docker pull owasp/zap2docker-stable
```

---

## 🐳 Khởi động môi trường test

### Stack cơ bản (bắt buộc)

```bash
# Từ root của project
docker compose up -d redis kafka elasticsearch mqtt ventourkid-api ventourkid-web nginx
```

### Thêm Monitoring (cho Observability tests)

```bash
docker compose --profile monitoring up -d prometheus grafana
```

### Kiểm tra sức khoẻ

```bash
# API health (direct — nginx does not proxy /actuator)
curl http://localhost:8080/actuator/health

# Prometheus metrics
curl http://localhost:8080/actuator/prometheus | head -50
```

---

## 🌐 URLs môi trường local

| Service         | URL                                    | Ghi chú                           |
| --------------- | -------------------------------------- | ---------------------------------- |
| API (qua nginx) | http://localhost:18080/api             | **Dùng cho tất cả tests** |
| API (direct)    | http://localhost:8080                  | Không qua nginx                   |
| Prometheus      | http://localhost:9090                  | Profile: monitoring                |
| Grafana         | http://localhost:3000                  | admin / ventourkids                |
| Swagger UI      | http://localhost:18080/swagger-ui.html | Nếu SWAGGER_ENABLED=true          |

---

## 🔑 Tài khoản test

Dùng **seed** (`06-Testing/seed_data_example/ACCOUNTS.md`), password `123456`. Login field là `identifier`, không phải `email`.

```powershell
$env:TEST_USER_IDENTIFIER="admin.demo@seed.vn"
$env:TEST_USER_PASSWORD="123456"
$env:GUIDE_USER_IDENTIFIER="guide1.seed@seed.vn"
$env:GUIDE_USER_PASSWORD="123456"
```

Fallback: `admin@test.vn` / `123456`. Không dùng `loadtest@ventourkids.local` trừ khi user đó đã được tạo.

Health check **bắt buộc** `http://localhost:8080/actuator/health`. Nginx chỉ proxy `/api/` nên `http://localhost:18080/actuator/health` không phải API health.

Load test: login **một lần** trong `setup()`, VU chỉ gọi API có token. Login lặp sẽ dính 429 (NFT-SEC-04), không phải fail performance.

---

## 📊 Ngưỡng chấp nhận (SLA)

| Metric             | Target       | Ghi chú                  |
| ------------------ | ------------ | ------------------------- |
| p95 response time  | ≤ 500ms     | Cho read endpoints        |
| p99 response time  | ≤ 1500ms    | Cho write endpoints       |
| HTTP error rate    | ≤ 1%        | 4xx/5xx tổng             |
| Throughput (login) | ≥ 100 req/s | Concurrent 50 VU          |
| Throughput (read)  | ≥ 200 req/s | Concurrent 50 VU          |
| HikariCP pending   | < 5 threads  | Pool size mặc định = 5 |
| JVM heap           | < 85%        | Cảnh báo memory leak    |

---

## 📁 Cấu trúc thư mục

```
non-functional/
├── README.md                        ← File này
├── k6/
│   ├── config.js                    # Cấu hình chung, helpers, thresholds
│   ├── auth/
│   │   ├── smoke.test.js            # 5 VU × 1 phút
│   │   ├── load.test.js             # 10→50 VU × 15 phút
│   │   └── stress.test.js           # Tăng dần đến điểm gãy
│   ├── booking/
│   │   ├── smoke.test.js
│   │   └── load.test.js
│   ├── tracking/
│   │   └── load.test.js
│   └── soak.test.js                 # 30 VU × 30 phút
├── security/
│   ├── security-checklist.md        # Checklist chi tiết
│   ├── jwt-security-test.sh         # Scripts test JWT
│   ├── rate-limit-test.sh           # Scripts test rate limiting
│   └── zap-scan.sh                  # OWASP ZAP automated scan
├── reliability/
│   ├── chaos-playbook.md            # Hướng dẫn chaos engineering
│   ├── spike.test.js                # k6 spike scenario
│   └── recovery-checklist.md       # Verification sau recovery
├── scalability/
│   ├── db-pool-stress.test.js       # HikariCP pool exhaustion test
│   ├── kafka-burst.test.js          # Kafka producer burst
│   └── grafana-queries.md          # PromQL queries cần monitor
├── observability/
│   ├── metrics-verification.md      # Danh sách metrics + queries
│   ├── alert-test-playbook.md       # Trigger từng alert để verify
│   └── grafana-dashboard.json       # Dashboard import sẵn
└── usability/
    └── flutter-ux-checklist.md      # Flutter mobile UX checklist
```

---

## ▶️ Thứ tự chạy test khuyến nghị

Theo kịch bản v2 (`NFT-ENV` → `NFT-SEC` → `NFT-PERF`/`NFT-LOAD` → `NFT-SCALE` → client → `NFT-OBS` → `NFT-REL`):

```
1. Smoke tests (NFT-ENV)    → health :8080 + seed login
2. Security tests (NFT-SEC) → JWT, rate-limit; đợi window trước load
3. Load tests (NFT-PERF)    → performance baseline theo domain
4. Mixed + soak (NFT-LOAD)  → full-app; soak Report 5 phút hoặc Full 30 phút
5. Scalability (NFT-SCALE)  → Hikari, Kafka burst, stress, spike
6. Web / Mobile / WebRTC
7. Observability (NFT-OBS)  → metrics + Grafana
8. Chaos/Reliability        → Redis/Kafka/API restart; không stop Postgres
```
