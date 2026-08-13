# Báo Cáo Kiểm Thử Phi Chức Năng VentourKids

Thời điểm tạo: 2026-08-11 15:12 ICT

## Phạm Vi

Đây là lượt chạy kiểm thử phi chức năng nhanh trên môi trường local, sử dụng các service Docker local và PostgreSQL trên Supabase. Không khởi động container Postgres Docker.

- API base cho k6: `http://ventourkid-api:8080` trong Docker network `su26-sep490_g70_default`
- Web base: `http://localhost:18080`
- Tài khoản dùng cho các bài test có thể thực thi: `admin@test.vn / 123456`, `guide@test.vn / 123456`
- Bộ chạy k6: Docker image `grafana/k6` vì máy local chưa cài `k6`
- Các script load/soak/stress được chạy với stage k6 rút gọn: `10s:2`, `20s:5`, `10s:0`
- Đây không phải bài soak đủ thời lượng hoặc bài load theo năng lực production

## Trạng Thái Môi Trường

Các Docker service đang chạy tại thời điểm lập báo cáo:

- `ventourkid-api`: healthy
- `ventourkid-web`: healthy
- `redis`: healthy
- `kafka`: healthy
- `elasticsearch`: healthy
- `mqtt`: healthy
- `nginx`: đang chạy tại `localhost:18080`
- `prometheus`: đang chạy tại `localhost:9090`
- `grafana`: đang chạy tại `localhost:3000`

Prometheus scrape target API `ventourkid-api` thành công trong quá trình chạy test.

## Tóm Tắt Điều Hành

Kết quả tổng thể: **Fail / Chưa sẵn sàng sign off**.

Stack có thể khởi động và auth smoke theo luồng happy-path hoạt động, nhưng khi mở rộng phạm vi kiểm thử phi chức năng thì phát hiện nhiều vấn đề:

- Nhiều suite k6 vượt ngưỡng failure-rate, chủ yếu vì các luồng login lặp lại bị rate limit hoặc kỳ vọng endpoint/role chưa khớp với tài khoản test.
- Auth smoke pass về mặt chức năng, nhưng latency vượt ngưỡng p95 đã cấu hình.
- Web performance fail ở ngưỡng transfer-size và có lỗi theo route ở `/blog` và `/ai`.
- Mobile automation fail ở bước analyze và biên dịch test; lệnh build trong guide cũng fail vì `--analyze-size` không hợp lệ với debug build trên phiên bản Flutter đang cài.
- Security baseline cho JWT thiếu/sai định dạng hoạt động đúng, và rate limiting cho bad login đang bật.

## Kết Quả API k6

| Suite | Requests | Failed Rate | p95 ms | Checks |
|---|---:|---:|---:|---:|
| auth-smoke | 30 | 0.00% | 2709.63 | 50 pass / 0 fail |
| booking-smoke | 34 | 100.00% | 134.57 | 0 pass / 68 fail |
| auth-load | 311 | 96.78% | 61.59 | 20 pass / 602 fail |
| booking-load | 175 | 94.29% | 331.08 | 20 pass / 330 fail |
| catalog-load | 78 | 39.74% | 4197.10 | 52 pass / 62 fail |
| operations-load | 168 | 88.10% | 358.45 | 40 pass / 296 fail |
| tracking-load | 263 | 92.40% | 289.61 | 40 pass / 486 fail |
| attendance-load | 194 | 79.38% | 383.00 | 80 pass / 308 fail |
| media-load | 169 | 88.17% | 363.17 | 40 pass / 298 fail |
| notification-load | 191 | 84.29% | 356.81 | 60 pass / 322 fail |
| ai-load | 126 | 50.00% | 386.73 | 126 pass / 0 fail |
| full-app-load | 124 | 16.94% | 4318.87 | 173 pass / 42 fail |
| soak-quick | 104 | 25.96% | 4080.42 | 154 pass / 54 fail |
| spike-quick | 678 | 97.05% | 58.65 | 40 pass / 1316 fail |
| db-pool-stress-quick | 1388 | 50.00% | 82.70 | 0 pass / 1388 fail |
| kafka-burst-quick | 2240 | 100.00% | 35.70 | 2240 pass / 0 fail |
| auth-stress-quick | 614 | 98.37% | 53.43 | 20 pass / 1208 fail |

Artifact thô:

- `parsed-k6-summary.json`
- `*-summary.json`
- `*.log`

## Security Baseline

Kết quả security baseline: **Pass cho các hạng mục đã kiểm tra**.

- Thiếu JWT khi gọi `/api/v1/auth/session`: `401`
- JWT sai định dạng khi gọi `/api/v1/auth/session`: `401`
- 25 lần thử đăng nhập sai: tất cả trả về `429`

Kết quả này xác nhận cơ chế từ chối JWT đang hoạt động và rate limiting cho bad login đang bật. ZAP baseline chưa được chạy trong lượt quick pass này.

## Web Performance

Kết quả web performance: **Fail**.

Đo bằng Playwright với Chrome đã cài trên máy, vì Playwright Chromium headless shell mặc định không cài hoàn tất trong thời gian timeout.

| Route | Status | Body | FCP ms | Load ms | Transfer bytes | Kết quả |
|---|---:|---|---:|---:|---:|---|
| `/` | 200 | không rỗng | 1936 | 1758.90 | 5,073,773 | Fail transfer > 5 MB |
| `/login` | 200 | không rỗng | 0 | 4645.20 | 5,063,951 | Fail transfer > 5 MB |
| `/tour-packages` | 200 | không rỗng | 0 | 3001.50 | 5,063,951 | Fail transfer > 5 MB |
| `/blog` | 0 | trang lỗi không rỗng | 0 | 0 | 0 | Fail do connection refused khi navigation |
| `/ai` | 200 | rỗng | 0 | 2806.70 | 5,063,951 | Fail blank body và transfer > 5 MB |

Screenshot và JSON được lưu tại:

- `web-performance.json`
- `web-performance--*.png`
- `web-performance-chrome.log`

## Mobile Automation

Kết quả mobile: **Fail**.

Các lệnh đã chạy:

- `flutter analyze --no-fatal-infos`: exit `1`
- `flutter test --coverage`: exit `1`
- `flutter build apk --debug --analyze-size`: exit `1`

Phát hiện chính:

- `flutter analyze` phát hiện 59 issue, trong đó có 10 error.
- Các test fake không còn đồng bộ với interface hiện tại:
  - `AttendanceRemoteDataSource` thiếu các method về kiểm tra xe và checklist.
  - `AttendanceLocalDataSource` thiếu các method về command queue.
  - Fake của `AuthRepository` thiếu `getAccountId`.
  - Chữ ký fake của `ParentDashboardRepository.getDashboard` thiếu `selectedTourId`.
- Một số functional test fail:
  - `AuthRepositoryImpl` kỳ vọng token được lưu, nhưng kết quả thực tế là false.
  - Tracking location parser tạo ra view model trùng lặp trong khi test kỳ vọng chỉ có một.
  - Parser tọa độ thiếu không còn throw `FormatException`.
  - Test media URL kỳ vọng local API origin nhưng cấu hình thực tế dùng Cloudflare URL.
- `flutter build apk --debug --analyze-size` không hợp lệ với phiên bản Flutter hiện tại vì `--analyze-size` chỉ dùng cho release build.

Đã thử fallback bằng `flutter build apk --debug`, nhưng terminal timeout trong lúc Gradle chạy sau khi cài SDK Platform 34 và in các ghi chú biên dịch Java. Không xác nhận được artifact APK mới từ lượt fallback này.

## Ghi Chú Observability

- Prometheus healthy.
- Grafana `/api/health` trả về database `ok`.
- Một số Prometheus target đã cấu hình đang down vì các optional exporter không chạy trong profile hiện tại, bao gồm `cadvisor`, `node-exporter`, `redis-exporter`, và `elasticsearch-exporter`.
- Các target `kafka-exporter`, `prometheus`, và `ventourkid-api` đang up.
- **Chưa có Recording Rules để tối ưu hiệu năng**: Các chỉ số tính toán phức tạp như `histogram_quantile(0.95, ...)` hay `rate(...[5m])` đang được tính toán trực tiếp mỗi khi Dashboard load hoặc Alert evaluator chạy. Chuẩn doanh nghiệp cần sử dụng Prometheus Recording Rules (`record: job:http_requests_p95:rate5m`) để tính toán trước các chỉ số này, giúp Grafana load tức thì và giảm tải CPU cho Prometheus.
- **Thiếu 2 trụ cột Observability còn lại (Logs & Traces)**: Hệ thống mới chỉ đáp ứng 1/3 trụ cột Observability là Metrics. Chuẩn doanh nghiệp cần đủ "Bộ ba Observability" tích hợp thẳng vào Grafana:
  - **Logs**: Grafana Loki + Promtail/Fluentbit (để click từ metric bị lỗi 5xx trên Grafana xem ngay log tương ứng).
  - **Distributed Tracing**: OpenTelemetry (OTel) + Tempo/Jaeger (truy vết 1 request từ App Mobile/Web → API Gateway → Spring Boot → Supabase/Kafka/AI Service).

## Rủi Ro Chính

1. Các script auth/load nhanh chóng va vào rate limiting khi đăng nhập lặp lại bằng cùng một tài khoản.
2. Dữ liệu test trong guide dùng `loadtest@ventourkids.local`, nhưng tài khoản này không hợp lệ trong dữ liệu Supabase hiện tại. Tài khoản seed `admin@test.vn / 123456` hoạt động.
3. Nginx hiện chỉ proxy `/api/`; các check trong guide như `http://localhost:18080/actuator/health` bị route sang web app thay vì API health.
4. Transfer payload của web hơi vượt ngưỡng mặc định 5 MB ngay cả ở các route cơ bản.
5. Mobile test suite chưa đồng bộ với các repository interface hiện tại.
6. Chưa hoàn tất soak/stress đủ thời lượng; lượt chạy này dùng stage local rút gọn.
7. Chưa tối ưu hóa truy vấn Prometheus bằng Recording Rules và thiếu giám sát tập trung Logs/Traces.

## Khuyến Nghị

1. Seed hoặc tạo các user non-functional chính thức: `loadtest@ventourkids.local`, `admin@ventourkids.local`, và `guide@ventourkids.local`, hoặc cập nhật guide để dùng các seed account đã có trong repo.
2. Cập nhật k6 script để tái sử dụng token hoặc dùng nhiều user seed, tránh nhầm rate limiting của auth với lỗi ổn định endpoint nói chung.
3. Thêm rule proxy nginx cho `/actuator/health` và `/actuator/prometheus`, hoặc cập nhật guide để check API health trực tiếp.
4. Giảm initial web bundle/media transfer xuống dưới 5 MB, đặc biệt cho `/`, `/login`, và `/tour-packages`.
5. Sửa các mobile test fake để khớp interface hiện tại trước khi chạy lại mobile automation.
6. Thay `flutter build apk --debug --analyze-size` bằng `flutter build apk --debug` hoặc `flutter build apk --release --analyze-size`.
7. Sau khi sửa, chạy lại load và soak suite đủ thời lượng, không dùng quick stage rút gọn.
8. **Bổ sung Recording Rules**: Cấu hình Prometheus Recording Rules cho các chỉ số p95/p99 latency và HTTP status rates để tối ưu hiệu năng Dashboard & Alert evaluation.
9. **Mở rộng Observability (Logs & Traces)**: Tích hợp Grafana Loki (Logs) và OpenTelemetry/Tempo (Distributed Tracing) để đạt chuẩn bộ ba Observability của doanh nghiệp.
