# Non-Functional Testing — VentourKids

Tài liệu này mô tả chiến lược và hướng dẫn thực thi **Non-Functional Testing (NFT)** toàn diện cho hệ thống VentourKids, bao gồm:

| Thư mục          | Loại kiểm thử             | Tool                |
| ------------------ | ---------------------------- | ------------------- |
| `k6/`            | Performance & Load Testing   | k6                  |
| `security/`      | Security Testing             | OWASP ZAP, curl     |
| `reliability/`   | Reliability & Stress Testing | k6, Docker          |
| `scalability/`   | Scalability Testing          | k6, Prometheus      |
| `observability/` | Observability Verification   | Prometheus, Grafana |
| `usability/`     | Usability Testing            | Manual checklist    |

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
# API health
curl http://localhost:18080/actuator/health

# Prometheus metrics
curl http://localhost:18080/actuator/prometheus | head -50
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

Tạo tài khoản test trong DB trước khi chạy load tests:

```bash
# Đăng ký tài khoản test qua API
curl -X POST http://localhost:18080/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "loadtest@ventourkids.local",
    "password": "LoadTest@123",
    "fullName": "Load Test User",
    "otpToken": "<otp-token-from-send-otp>"
  }'
```

Hoặc set biến môi trường để scripts tự dùng:

```bash
# .env hoặc set trong terminal
set TEST_USER_EMAIL=loadtest@ventourkids.local
set TEST_USER_PASSWORD=LoadTest@123
```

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

```
1. Smoke tests (5 phút)     → kiểm tra cơ bản
2. Security tests           → trước khi load test
3. Load tests (20 phút)     → performance baseline
4. Scalability tests        → quan sát metrics
5. Stress tests             → tìm điểm gãy
6. Soak tests (30 phút)     → memory leak
7. Chaos/Reliability        → resilience
8. Observability verify     → alert & dashboard
```
