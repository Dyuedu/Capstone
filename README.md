# VentourKids

**Hệ thống đặt lịch và giám sát tour trải nghiệm cho học sinh** (Kids' Tour Booking and Monitoring System, mã dự án KTBMS). Đây là đồ án tốt nghiệp của nhóm SEP490-G70.

VentourKids số hóa toàn bộ quy trình tổ chức một chuyến đi của trường: từ đặt tour, ký hợp đồng và nhập danh sách học sinh, đến điểm danh, theo dõi xe, xử lý sự cố và tổng kết sau chuyến đi. Hệ thống thay thế cách làm rời rạc bằng Excel, giấy tờ và nhóm chat, giúp phụ huynh có thông tin chính thống và giúp doanh nghiệp truy vết được trách nhiệm khi có sự cố.

> Định vị theo **xe** và **điểm danh theo checkpoint**, không theo dõi GPS từng trẻ. Lựa chọn này nhằm giảm chi phí vận hành và hạn chế thu thập dữ liệu nhạy cảm của trẻ em.

## Mục lục

- [Tính năng chính](#tính-năng-chính)
- [Vai trò người dùng](#vai-trò-người-dùng)
- [Kiến trúc và công nghệ](#kiến-trúc-và-công-nghệ)
- [Cấu trúc thư mục](#cấu-trúc-thư-mục)
- [Bắt đầu nhanh với Docker](#bắt-đầu-nhanh-với-docker)
- [Chạy từng thành phần khi phát triển](#chạy-từng-thành-phần-khi-phát-triển)
- [Biến môi trường](#biến-môi-trường)
- [Cơ sở dữ liệu](#cơ-sở-dữ-liệu)
- [Kiểm thử](#kiểm-thử)
- [Giám sát hệ thống](#giám-sát-hệ-thống)
- [CI/CD và triển khai](#cicd-và-triển-khai)
- [Quy ước đóng góp](#quy-ước-đóng-góp)
- [Tài liệu dự án](#tài-liệu-dự-án)
- [Nhóm thực hiện](#nhóm-thực-hiện)

## Tính năng chính

| Nhóm | Nội dung |
| --- | --- |
| Bán tour | Danh mục gói tour, điểm đến, tìm kiếm, đăng ký trường, đề xuất và đặt tour, hợp đồng |
| Danh sách học sinh | Nhập roster từ Excel, mời phụ huynh, ghi nhận đồng ý xử lý dữ liệu, mã hóa thông tin cá nhân |
| Điều hành | Kế hoạch vận hành, phân công xe và hướng dẫn viên, quản lý hoạt động, tổng kết tour |
| Trong chuyến đi | Theo dõi GPS của xe, cảnh báo geofence, điểm danh theo checkpoint và bằng khuôn mặt, chế độ offline |
| An toàn | Báo cáo và xem xét sự cố, thông báo thời gian thực (SSE, FCM) |
| Nội dung | Blog, ảnh và video chuyến đi, nhận diện học sinh trong ảnh nhóm, trợ lý AI |
| Quản trị | Tài khoản và phân quyền, chính sách hệ thống, thống kê, lưu giữ và xóa dữ liệu theo thời hạn |

## Vai trò người dùng

| Vai trò | Kênh sử dụng |
| --- | --- |
| Khách (Guest) | Web |
| Đại diện trường (School Representative) | Web |
| Nhân viên kinh doanh (Sales Staff) | Web |
| Quản lý tour (Tour Manager) | Web |
| Nhân viên điều hành tour (Tour Operator Staff) | Web |
| Quản trị hệ thống (System Admin) | Web |
| Hướng dẫn viên (Tour Guide) | Mobile |
| Giáo viên (Teacher) | Mobile |
| Phụ huynh (Parent) | Mobile |

Danh sách đầy đủ 94 use case nằm trong [use-case-diagrams/USE-CASE-LIST.md](use-case-diagrams/USE-CASE-LIST.md).

## Kiến trúc và công nghệ

```text
  Web (React)       Mobile (Flutter)
       │                   │
       └────────┬──────────┘
                ▼
     API (Spring Boot, cổng 8080)
                │
     ├── PostgreSQL + pgvector    dữ liệu nghiệp vụ, vector khuôn mặt
     ├── Redis                    cache, OTP, giới hạn tần suất
     ├── Kafka                    sự kiện nghiệp vụ
     ├── Elasticsearch            tìm kiếm gói tour
     ├── InsightFace (FastAPI)    nhận diện khuôn mặt, bật khi cần
     └── Dịch vụ ngoài            Amazon S3, OpenAI, Map4D, SMTP, Firebase, Google OAuth
```

| Thành phần | Công nghệ |
| --- | --- |
| Backend | Java 17, Spring Boot 3.5, Spring Security, JPA, Kafka, Redis, springdoc-openapi |
| Web | React 19, Vite 8, MUI 9, Tailwind CSS 4, TanStack Query, Zustand, Vitest |
| Mobile | Flutter (Dart SDK ^3.10), Riverpod, go_router, Dio, Firebase Messaging, Map4D |
| Nhận diện khuôn mặt | Python 3.11, FastAPI, ONNX Runtime, InsightFace `buffalo_l` |
| Cơ sở dữ liệu | PostgreSQL 17 với pgvector (Supabase hoặc Docker) |
| Hạ tầng | Docker Compose, Nginx Proxy Manager, GitLab CI, Prometheus, Grafana |

## Cấu trúc thư mục

```text
.
├── 00-Policy/              Quy trình tổng thể, chính sách dữ liệu cá nhân, ADR
├── 01-Planning/            Kế hoạch dự án, biên bản họp
├── 02-Requirement/         SRS, nghiệp vụ, đối chiếu pháp lý, hướng dẫn sử dụng
├── 03-Design/              Thiết kế phần mềm, ERD, sơ đồ, UI/UX
├── 04-Implement/           Tài liệu triển khai theo từng module
├── 05-Development/
│   ├── ventourkid-api/         Backend Spring Boot
│   ├── ventourkid-web/         Web React
│   ├── ventourkid-mobile/      Ứng dụng Flutter
│   └── insightface-service/    Dịch vụ nhận diện khuôn mặt
├── 06-Testing/             Kế hoạch và kết quả kiểm thử
├── 07-Reports/             Báo cáo đồ án
├── demo/                   SQL và kịch bản demo
├── monitoring/             Cấu hình Prometheus, Grafana
├── scripts/                Cấu trúc và bản sao lưu CSDL, script khôi phục
├── use-case-diagrams/      Sơ đồ use case PlantUML
├── docker-compose.yml      Môi trường local
├── docker-compose.local-db.yml       Postgres local từ bản sao lưu
├── docker-compose.import-backup.yml  Khôi phục bản sao lưu có kiểm tra
└── docker-compose.prod.yml           Môi trường production
```

## Bắt đầu nhanh với Docker

### Yêu cầu

- Docker Desktop (có Docker Compose v2)
- JDK 17 và Maven 3.9 trở lên, vì image API đóng gói file JAR được build sẵn trên máy
- Một cơ sở dữ liệu PostgreSQL: Supabase, hoặc Postgres local theo [hướng dẫn bên dưới](#cơ-sở-dữ-liệu)

### Các bước

**1. Lấy mã nguồn và tạo file môi trường**

```bash
git clone https://github.com/Dyuedu/Capstone.git
cd Capstone
cp .env.example .env
```

**2. Điền các biến bắt buộc trong `.env`**

Xem [bảng biến môi trường](#biến-môi-trường). Docker Compose sẽ báo lỗi nếu thiếu `POSTGRES_*` hoặc `JWT_*_SECRET`.

**3. Build file JAR của API**

```bash
cd 05-Development/ventourkid-api
mvn -B -DskipTests package
cd ../..
```

**4. Khởi động hệ thống**

```bash
docker compose up -d --build
```

Lệnh này chạy `redis`, `kafka`, `elasticsearch`, `ventourkid-api` và `ventourkid-web`.

**5. Truy cập**

| Dịch vụ | Địa chỉ |
| --- | --- |
| Web | http://localhost:5173 |
| API | http://localhost:8080/api |
| Swagger UI | http://localhost:8080/swagger-ui.html |
| Trạng thái API | http://localhost:8080/actuator/health |

Có thể đổi cổng bằng `WEB_PORT`, `API_PORT` và `ES_PORT` trong `.env`.

### Các profile tùy chọn

| Profile | Lệnh | Thành phần thêm |
| --- | --- | --- |
| `face` | `docker compose --profile face up -d` | InsightFace, cần đặt `INSIGHTFACE_ENABLED=true` |
| `monitoring` | `docker compose --profile monitoring up -d` | Prometheus, Grafana |
| `infra-observability` | `docker compose --profile infra-observability up -d` | Các exporter cho hạ tầng |
| `cloud-observability` | `docker compose --profile cloud-observability up -d` | Exporter CloudWatch |
| `local-postgres` | `docker compose --profile local-postgres up -d` | Postgres trống, chưa có dữ liệu |

## Chạy từng thành phần khi phát triển

Khởi động hạ tầng trước:

```bash
docker compose up -d redis kafka elasticsearch
```

Khi API chạy trực tiếp trên máy, hãy đặt các giá trị sau trong `.env`, vì các giá trị mẫu chỉ dùng được bên trong mạng Docker:

```env
REDIS_HOST=localhost
REDIS_PORT=6379
KAFKA_BOOTSTRAP_SERVERS=localhost:29092
```

### Backend

```bash
cd 05-Development/ventourkid-api
./mvnw spring-boot:run
```

API tự đọc file `.env` ở thư mục gốc và chạy tại http://localhost:8080.

### Web

```bash
cd 05-Development/ventourkid-web
npm install
npm run dev
```

Web chạy tại http://localhost:5173 và chuyển tiếp `/api` tới `http://localhost:8080`. Đổi đích bằng biến `API_PROXY_TARGETS` nếu cần.

### Mobile

```bash
cd 05-Development/ventourkid-mobile
flutter pub get
flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8080/api --dart-define=APP_ENV=local
```

`10.0.2.2` là địa chỉ của máy host khi chạy trên Android emulator. Nếu không truyền `API_BASE_URL`, ứng dụng sẽ gọi API **production**.

Build APK release cho arm64:

```powershell
./tool/build_release_arm64.ps1
```

### InsightFace

Cách đơn giản nhất là chạy bằng Docker:

```bash
docker compose --profile face up -d insightface
```

Dịch vụ chạy ở cổng 8088. Xem thêm tại [05-Development/insightface-service/README.md](05-Development/insightface-service/README.md).

## Biến môi trường

Danh sách đầy đủ có trong [.env.example](.env.example) (local) và [.env.prod.example](.env.prod.example) (production). **Không commit file `.env`.**

| Biến | Bắt buộc | Mô tả |
| --- | --- | --- |
| `POSTGRES_URL`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | Có | Kết nối CSDL |
| `POSTGRES_DOCKER_URL` | Khi dùng Postgres local | JDBC URL mà container API dùng để kết nối CSDL |
| `JWT_ACCESS_SECRET`, `JWT_REFRESH_SECRET` | Có | Khóa ký JWT, nên dài tối thiểu 32 byte |
| `APP_ENCRYPTION_KEY`, `VENTOURKIDS_ROSTER_ENCRYPTION_KEY` | Có | Khóa AES mã hóa dữ liệu; khóa roster phải là Base64 của 16, 24 hoặc 32 byte |
| `REDIS_PASSWORD` | Không | Để trống nếu Redis local không đặt mật khẩu |
| `MAIL_HOST`, `MAIL_USERNAME`, `MAIL_PASSWORD` | Khi gửi email | SMTP cho OTP và lời mời phụ huynh |
| `AWS_ACCESS_KEY`, `AWS_SECRET_KEY`, `AWS_BUCKET_NAME` | Khi dùng media | Lưu trữ tệp trên Amazon S3 |
| `OPENAI_API_KEY` | Khi dùng trợ lý AI | Mô hình chat và embedding |
| `MAP4D_API_KEY`, `MAP4D_WEB_API_KEY` | Khi dùng bản đồ | Dịch vụ bản đồ Map4D |
| `GOOGLE_CLIENT_ID`, `VITE_GOOGLE_CLIENT_ID` | Khi đăng nhập Google | Google OAuth |
| `INSIGHTFACE_ENABLED`, `INSIGHTFACE_API_KEY` | Khi dùng nhận diện | Bật và xác thực dịch vụ InsightFace |

Tạo nhanh giá trị ngẫu nhiên cho các khóa:

```bash
openssl rand -base64 48   # JWT secret
openssl rand -base64 32   # Khóa mã hóa AES-256
```

> Giữ nguyên khóa mã hóa sau khi đã có dữ liệu. Đổi khóa sẽ khiến dữ liệu đã mã hóa không đọc được nữa.

## Cơ sở dữ liệu

Dự án **không dùng Flyway** và đặt `ddl-auto: none`, nên ứng dụng không tự tạo hoặc đổi cấu trúc bảng. Mọi thay đổi schema được áp dụng thủ công bằng các script trong [05-Development/ventourkid-api/database/sql-reference](05-Development/ventourkid-api/database/sql-reference), theo thứ tự phiên bản.

### Chạy Postgres local từ bản sao lưu

```bash
docker compose -f docker-compose.local-db.yml up -d
docker compose -f docker-compose.local-db.yml logs -f postgres
```

Lần chạy đầu sẽ khôi phục dữ liệu và có thể mất vài phút. Sau đó cập nhật `.env`:

```env
POSTGRES_URL=jdbc:postgresql://localhost:5432/ventourkids
POSTGRES_DOCKER_URL=jdbc:postgresql://host.docker.internal:5432/ventourkids
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=ventourkids
POSTGRES_PORT=5432
```

`host.docker.internal` hoạt động sẵn trên Docker Desktop. Trên Linux, bạn cần tự cấu hình thêm `extra_hosts` cho container API.

Để khôi phục lại từ đầu (**thao tác này xóa dữ liệu local**):

```bash
docker compose -f docker-compose.local-db.yml down -v
docker compose -f docker-compose.local-db.yml up -d
```

Không chạy file này cùng profile `local-postgres`, vì cả hai đều dùng cổng 5432. Xem thêm tại [scripts/local-postgres/README.md](scripts/local-postgres/README.md) và [scripts/IMPORT_BACKUP.md](scripts/IMPORT_BACKUP.md).

## Kiểm thử

```bash
# Backend
cd 05-Development/ventourkid-api && mvn --batch-mode clean verify

# Web
cd 05-Development/ventourkid-web && npm run lint && npm run test:run

# Mobile
cd 05-Development/ventourkid-mobile && flutter analyze && flutter test
```

Kế hoạch và kết quả kiểm thử nằm trong [06-Testing](06-Testing).

## Giám sát hệ thống

```bash
docker compose --profile monitoring up -d prometheus grafana
```

| Dịch vụ | Địa chỉ |
| --- | --- |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |
| Metrics của API | http://localhost:8080/actuator/prometheus |

Tài khoản Grafana lấy từ `GRAFANA_ADMIN_USER` và `GRAFANA_ADMIN_PASSWORD`. Xem thêm tại [monitoring/README.md](monitoring/README.md).

## CI/CD và triển khai

Pipeline được định nghĩa cho **GitLab CI** trong [.gitlab-ci.yml](.gitlab-ci.yml), chạy trên merge request và trên các nhánh `dev`, `main`:

| Giai đoạn | Công việc |
| --- | --- |
| `validate` | Build và test backend, web, mobile |
| `security` | Quét mã nguồn bằng Semgrep, quét dependency bằng Snyk |
| `build` | Build image backend, web, InsightFace |
| `scan` | Quét image bằng Trivy |
| `deploy` | Triển khai lên VPS qua SSH bằng `docker-compose.prod.yml` |

Production dùng Nginx Proxy Manager để xử lý HTTPS và định tuyến. Để triển khai thủ công, điền [.env.prod.example](.env.prod.example) thành file `.env` trên server rồi chạy:

```bash
docker compose -f docker-compose.prod.yml up -d
```

## Quy ước đóng góp

- `main` là nhánh production, `dev` là nhánh tích hợp. Không push trực tiếp vào hai nhánh này, mọi thay đổi đều đi qua merge request.
- Tên nhánh: `<tên-thành-viên>/<feature|bugfix|hotfix>/<mô-tả>`, ví dụ `duy/feature/login-screen`.
- Commit message: `<type>(<scope>): <mô tả>`, ví dụ `feat(backend): add JWT authentication for admin`.

Chi tiết quy trình xem tại [git-convention.md](git-convention.md).

## Tài liệu dự án

| Tài liệu | Vị trí |
| --- | --- |
| Quy trình nghiệp vụ tổng thể | [00-Policy/Main_Workflow_End_To_End.md](00-Policy/Main_Workflow_End_To_End.md) |
| Chính sách bảo vệ dữ liệu cá nhân | [00-Policy/VentourKids_Chinh_Sach_Bao_Ve_Du_Lieu_Ca_Nhan.md](00-Policy/VentourKids_Chinh_Sach_Bao_Ve_Du_Lieu_Ca_Nhan.md) |
| Hướng dẫn sử dụng theo vai trò | [02-Requirement/VentourKids_Huong_Dan_Su_Dung_Theo_Vai_Tro.md](02-Requirement/VentourKids_Huong_Dan_Su_Dung_Theo_Vai_Tro.md) |
| Thiết kế phần mềm | [03-Design/Report4_Software_Design_Specification.md](03-Design/Report4_Software_Design_Specification.md) |
| Tài liệu triển khai theo module | [04-Implement](04-Implement) |
| Cấu trúc CSDL | [scripts/public_structure_only.sql](scripts/public_structure_only.sql) |

## Nhóm thực hiện

**Nhóm SEP490-G70**

| Thành viên | Vai trò |
| --- | --- |
| Trần Xuân Chiến | Nhóm trưởng |
| Hoàng Văn Duy | Thành viên |
| Đào Trung Hoàng | Thành viên |
| Cao Phan Tuấn Anh | Thành viên |
| Phan Quang Giáp | Thành viên |

**Giảng viên hướng dẫn:** Nguyễn Cường Mạnh, Nguyễn Bá Hải
