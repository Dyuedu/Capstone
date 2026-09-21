# NFT execution report — 2026-09-19

Profile: **Report** (local). Kịch bản: `06-Testing/non-functional/NFT-TEST-SCENARIOS.md` v2.  
Evidence: `07-Reports/non-functional/20260919-221846/`  
k6: Docker `grafana/k6:v2.2.0` on network `su26-sep490_g70_default`  
API: `http://localhost:8080` (không có nginx 18080 trong compose local)  
Web: `http://localhost:5173`  
Account: `admin@test.vn` / `123456` (`admin.demo@seed.vn` không có trên DB này)

Kết luận điều hành: **chưa sign-off**. Gate ENV + JWT/rate-limit pass. Latency p95 mọi suite k6 **dưới 200 ms**. Fail còn lại chủ yếu là **403/400 trên endpoint**, **throughput Report 20 VU**, **header/web redirect**, không phải timeout.

## Kết quả theo kịch bản

| ID | Kết quả | Ghi chú |
|---|---|---|
| NFT-ENV-01 | Passed | `GET :8080/actuator/health` → `{"status":"UP"}` |
| NFT-ENV-02 | Passed | Prometheus scrape 200; `hikaricp`, `http_server_requests`, `jvm_memory`; `/-/healthy` OK; `up{job=ventourkid-api}=1` |
| NFT-ENV-03 | N/A | Không có listener `:18080`. Compose map API 8080, web 5173. Session no-token trên 8080 = 401 |
| NFT-ENV-04 | Passed | `admin.demo@seed.vn` 401; fallback `admin@test.vn` 200 + accessToken |
| NFT-ENV-05 | Passed | Auth smoke 5 VU × 1 phút: failed 0%, checks 100%, p95 **14 ms** |
| NFT-ENV-06 | Passed | Booking smoke: failed 0%, checks 100%, p95 **170 ms** |
| NFT-SEC-01 | Passed | Missing JWT → 401 |
| NFT-SEC-02 | Passed | Malformed JWT → 401 |
| NFT-SEC-03 | Passed | Valid JWT session → 200 |
| NFT-SEC-04 | Passed | 25 bad login `ratelimit.nft@test.vn`: 10×401 rồi 15×429 |
| NFT-SEC-05 | N/A | `parent.demo@seed.vn` không có trên DB |
| NFT-SEC-06 | Passed | Public tour-packages 200, không lộ PII |
| NFT-SEC-07 | Failed | `GET /` không có X-Content-Type-Options / X-Frame-Options / Referrer-Policy |
| NFT-SEC-08 | N/A | Không pull OWASP ZAP run này |
| NFT-PERF-01 | Passed | Session load 20 VU: failed 0%, p95 **6.6 ms** |
| NFT-PERF-02 | Failed* | Booking list: failed 0%, p95 **37 ms**, nhưng `rate>=200` chỉ đạt **23.5 req/s** (profile Report 20 VU, không phải Full 50 VU) |
| NFT-PERF-03 | Failed | Public catalog OK; `GET /destinations` và `/activities` **403** → failed ~40% |
| NFT-PERF-04 | Failed | `/operation-plans` **403** với admin@test.vn → failed ~50% |
| NFT-PERF-05 | Passed | Tracking list failed 0%, p95 **5.6 ms** |
| NFT-PERF-06 | Passed | Attendance failed 0%, p95 **5.5 ms** |
| NFT-PERF-07 | Failed | `review-queue` 200; `/search/media` và `/search/students/images` **400** → failed ~67% |
| NFT-PERF-08 | Passed | Notification failed 0%, p95 **6 ms** |
| NFT-PERF-09 | Failed | `/ai/config` 200; `POST /ai/query` **400** (kịch bản chấp nhận 400, nhưng k6 đếm 4xx là `http_req_failed` 50%) |
| NFT-PERF-10 | Passed | Admin load failed 0%, p95 **86 ms** |
| NFT-LOAD-01 | Failed | Mixed failed **9.09%** (cùng 403/400 public+staff) |
| NFT-LOAD-02 | Passed | Soak Report 10 VU × 5 phút: failed 0%, p95 **34 ms** |
| NFT-LOAD-03 | Passed | Soak scrape `HEALTH_URL=:8080` |
| NFT-SCALE-01 | Passed | DB pool Report: failed 0% |
| NFT-SCALE-02 | Failed | Kafka telemetry **401** 100% (không có `TRACKING_DEVICE_SECRET`); check “auth rejected predictably” 100% |
| NFT-SCALE-03 | Passed | Auth stress session: failed 0% |
| NFT-SCALE-04 | Passed | Spike Report: failed 0%, p95 **5 ms** |
| NFT-REL-01 | Failed / recovered | Stop Redis 60s: health **timeout**; sau `docker compose start redis` health UP + login OK trong 5s |
| NFT-REL-02..04 | N/A | Không chaos Kafka/restart API run này (tránh hạ stack sau REL-01) |
| NFT-WEB-01 | Failed | `/login`, `/tour-packages` 200 + body; `/` và `/ai-assistant` blank innerText (SPA); `/blog` HTTP 0 |
| NFT-WEB-02 | Passed* | load event 482–763 ms (≤ 5000). FCP metric = 0 (Playwright/Edge paint) |
| NFT-WEB-03 | Passed | Transfer ~4.2 MB ≤ 5 MB |
| NFT-WEB-04 | Failed | `/blog` nginx 301 `Location: http://localhost/blog/` **mất port 5173** → Playwright connection refused |
| NFT-MOB-01 | Failed | `flutter analyze --no-fatal-infos` exit 1, 50 issues (log: info/deprecation) |
| NFT-MOB-02..04 | N/A | Không chạy test/APK/device run này |
| NFT-RTC-01 | N/A | Không chạy LiveKit |
| NFT-OBS-01 | Passed | Metric families + target API up=1 |
| NFT-OBS-02 | Passed | Grafana `/api/health` database ok |
| NFT-OBS-03 | Passed | 4xx tăng trong SEC-04 (429) |
| NFT-OBS-04 | N/A | Không stop API |
| NFT-OBS-05 | N/A | Loki/Tempo không có (metrics-only) |
| NFT-UX-* | N/A | Manual device |

\*Failed throughput PERF-02 là **ngưỡng script Full**, không phải SLA latency.

## k6 latency (từ log, không phải summary v2 JSON)

| Suite | Requests | Failed | p95 | Exit |
|---|---:|---:|---:|---|
| auth-smoke | 595 | 0% | 14 ms | 0 |
| booking-smoke | 292 | 0% | 170 ms | 0 |
| auth-load | 4415 | 0% | 7 ms | 0 |
| booking-load | 2830 | 0% | 37 ms | 99 (throughput) |
| catalog-load | 10731 | 40% | 13 ms | 99 |
| operations-load | 4437 | 50% | 6 ms | 99 |
| tracking-load | 3772 | 0% | 6 ms | 0 |
| attendance-load | 7831 | 0% | 6 ms | 0 |
| media-load | 6535 | 67% | 5 ms | 99 |
| notification-load | 5305 | 0% | 6 ms | 0 |
| ai-load | 2148 | 50% | 5 ms | 99 |
| admin-load | 7786 | 0% | 86 ms | 0 |
| full-app-load | 21198 | 9% | 30 ms | 99 |
| soak | 10505 | 0% | 34 ms | 0 |
| spike | 10954 | 0% | 5 ms | 0 |
| db-pool-stress | 19107 | 0% | (pass) | 0 |
| kafka-burst | 50248 | 100% | 1 ms | 99 (401 telemetry) |
| auth-stress | 20415 | 0% | (pass) | 0 |

## Việc cần sửa trước sign-off

1. Seed/account: tạo `admin.demo` / `guide1.seed` trên DB đang dùng, hoặc ghi chính thức `admin@test.vn`.
2. Catalog staff: `/destinations`, `/activities` 403 — sai path hoặc thiếu permission trên JWT admin.
3. Operations list 403 — cùng nhóm RBAC/path.
4. Search media 400 — query bắt buộc thiếu trong k6; sửa script hoặc document N/A.
5. AI query 400: nới `http_req_failed` cho status 400/429/503 như kịch bản.
6. Booking `rate>=200` chỉ bật ở profile Full 50 VU.
7. Nginx web: redirect `/blog` → `http://localhost/blog/` phải giữ `Host: localhost:5173`.
8. Security headers trên nginx web.
9. Redis down làm health timeout — session store blocking (REL).
10. Chạy Full soak 30 phút + ZAP + WebRTC + Flutter test/APK trên staging khi local đã xanh.

Không stop Postgres/Supabase. Postgres Docker local đang Up (orphan/profile) nhưng API dùng JDBC trong `.env` (Supabase).
