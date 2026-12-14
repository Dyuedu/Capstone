# VentourKids

**Hệ thống đặt tour trải nghiệm và giám sát chuyến đi cho học sinh** · Đồ án tốt nghiệp SEP490-G70

![Trang chủ VentourKids dành cho các trường tổ chức chuyến đi trải nghiệm](docs/screenshots/home.png)

VentourKids kết nối nhà trường, đơn vị tổ chức tour và phụ huynh trong suốt chuyến đi. Nhà trường đặt tour và gửi danh sách học sinh trên web. Khi đoàn di chuyển, hướng dẫn viên và giáo viên dùng ứng dụng di động để điểm danh, báo sự cố và cập nhật tình hình cho phụ huynh.

> Hệ thống theo dõi vị trí **xe** bằng GPS. Trạng thái của từng học sinh được ghi nhận khi điểm danh tại các điểm kiểm tra trên hành trình.

## Giao diện VentourKids

| Tìm tour theo khối lớp, thời lượng và điểm đến | Xem chi tiết tour và gửi yêu cầu đặt chỗ |
| :---: | :---: |
| ![Kết quả tìm kiếm các gói tour](docs/screenshots/tour-search.png) | ![Gói tham quan Hoàng Thành Thăng Long](docs/screenshots/tour-details.png) |

| Bảng điều khiển quản trị | Giới thiệu ứng dụng di động |
| :---: | :---: |
| ![Thống kê tài khoản, trường học và phiên đăng nhập](docs/screenshots/admin-dashboard.png) | ![Các tính năng dành cho phụ huynh, giáo viên và hướng dẫn viên](docs/screenshots/mobile-overview.png) |

## Quy trình một chuyến đi

| Giai đoạn | Người dùng và thao tác |
| --- | --- |
| Đặt tour | Đại diện trường tìm gói tour, gửi yêu cầu và làm việc với nhân viên kinh doanh để chốt hợp đồng. |
| Chuẩn bị | Nhà trường nhập danh sách từ Excel và mời phụ huynh xác nhận. Nhân viên điều hành lập lịch trình, phân xe và hướng dẫn viên. |
| Di chuyển | Hướng dẫn viên điểm danh tại từng điểm dừng, có thể dùng nhận diện khuôn mặt. Giáo viên báo sự cố và phụ huynh nhận thông báo. |
| Tổng kết | Đơn vị tổ chức đối chiếu số lượng thực tế, tổng hợp sự cố, chia sẻ ảnh và quyết toán chuyến đi. |

## Kiến trúc

```mermaid
flowchart TD
    Web["Web · React"] --> API["API · Spring Boot"]
    Mobile["Mobile · Flutter"] --> API
    API --> DB["PostgreSQL + pgvector"]
    API --> Redis["Redis · Cache và OTP"]
    API --> Kafka["Kafka · Sự kiện nghiệp vụ"]
    API --> Search["Elasticsearch · Tìm kiếm tour"]
    API --> Face["FastAPI · InsightFace"]
    API --> Services["Amazon S3 · Firebase · SMTP"]
```

| Mã nguồn | Vai trò | Công nghệ chính |
| --- | --- | --- |
| [ventourkid-api](ventourkid-api/) | Xử lý nghiệp vụ, phân quyền, đồng bộ dữ liệu và gửi thông báo | Java 17, Spring Boot, Spring Security, JPA |
| [ventourkid-web](ventourkid-web/) | Cổng đặt tour, điều hành và quản trị | React, Vite, MUI, TanStack Query |
| [ventourkid-mobile](ventourkid-mobile/) | Ứng dụng cho hướng dẫn viên, giáo viên và phụ huynh | Flutter, Riverpod, Dio, Map4D |
| [insightface-service](insightface-service/) | Trích xuất và so khớp đặc trưng khuôn mặt | Python 3.11, FastAPI, InsightFace, ONNX Runtime |

## Chạy trên máy cá nhân

```sh
git clone https://github.com/Dyuedu/Capstone.git
cd Capstone
```

Các lệnh dưới đây bắt đầu từ thư mục gốc của repo. Mở một terminal riêng cho mỗi thành phần.

### 1. Chuẩn bị dữ liệu và cấu hình API

Bản mã nguồn này không kèm Docker Compose hoặc bản sao lưu cơ sở dữ liệu. Chuẩn bị PostgreSQL có pgvector, Redis, Kafka và Elasticsearch. API đặt `ddl-auto: none`, nên cần có sẵn schema tương thích. Đối chiếu phiên bản trước khi áp dụng các [script SQL](ventourkid-api/database/) và [script tham chiếu](ventourkid-api/database/sql-reference/).

Thiết lập biến môi trường theo [application.yml](ventourkid-api/src/main/resources/application.yml). Nếu dùng file `ventourkid-api/.env`, giữ file này trên máy và kiểm tra trước khi commit.

| Nhóm | Biến cần cấu hình |
| --- | --- |
| PostgreSQL | `POSTGRES_URL` (JDBC), `POSTGRES_USER`, `POSTGRES_PASSWORD` |
| Redis | `REDIS_HOST`, `REDIS_PORT`, `REDIS_PASSWORD` |
| Kafka và tìm kiếm | `KAFKA_BOOTSTRAP_SERVERS`, `SPRING_ELASTICSEARCH_URIS` |
| Xác thực và mã hóa | `JWT_ACCESS_SECRET`, `JWT_REFRESH_SECRET`, `APP_ENCRYPTION_KEY`, `VENTOURKIDS_ROSTER_ENCRYPTION_KEY` |
| Lưu trữ tệp | `AWS_ACCESS_KEY`, `AWS_SECRET_KEY`, `AWS_REGION`, `AWS_BUCKET_NAME` |

Dùng dữ liệu giả lập khi phát triển. Không đưa thông tin học sinh, ảnh khuôn mặt thật hoặc khóa dịch vụ vào Git.

### 2. Backend

Với JDK 17 và Maven 3.9 trở lên, chạy:

```sh
cd ventourkid-api
mvn spring-boot:run
```

API mặc định tại `http://localhost:8080/api`. Xem [Swagger UI](http://localhost:8080/swagger-ui.html) để tra cứu endpoint.

### 3. Web

Dùng Node.js 22.12 trở lên và npm:

```sh
cd ventourkid-web
npm ci
npm run dev
```

Mở [localhost:5173](http://localhost:5173). Nếu API dùng địa chỉ khác, đặt `API_PROXY_TARGETS` trước khi khởi động Vite.

### 4. Mobile

Cài Flutter theo yêu cầu trong [pubspec.yaml](ventourkid-mobile/pubspec.yaml), mở Android Emulator rồi chạy:

```sh
cd ventourkid-mobile
flutter pub get
flutter run --dart-define=APP_ENV=local --dart-define=API_BASE_URL=http://10.0.2.2:8080/api
```

**Luôn truyền `API_BASE_URL` khi thử nghiệm.** [Cấu hình mặc định](ventourkid-mobile/lib/core/config/app_config.dart) trỏ tới API production. Với điện thoại thật, thay `10.0.2.2` bằng địa chỉ LAN của máy chạy API.

### 5. Nhận diện khuôn mặt (tùy chọn)

Đặt `INSIGHTFACE_API_KEY` trong môi trường của terminal và dùng cùng giá trị cho API. Lệnh sau chạy dịch vụ bằng Docker với tính năng tìm kiếm trực tiếp trong cơ sở dữ liệu được tắt:

```sh
cd insightface-service
docker build -t ventourkids-face .
docker run --rm -p 127.0.0.1:8088:8088 -e INSIGHTFACE_API_KEY -e INSIGHTFACE_DB_SEARCH_ENABLED=false ventourkids-face
```

Kiểm tra [trạng thái dịch vụ](http://localhost:8088/health). Đặt `INSIGHTFACE_ENABLED=true` và `INSIGHTFACE_BASE_URL=http://localhost:8088` rồi khởi động lại API.

## Kiểm thử

Chạy từng lệnh trong thư mục tương ứng sau khi cài các phụ thuộc.

| Thư mục | Lệnh |
| --- | --- |
| `ventourkid-api` | `mvn test` |
| `ventourkid-web` | `npm run lint` và `npm run test:run` |
| `ventourkid-mobile` | `flutter analyze` và `flutter test` |

## Nhóm SEP490-G70

Trần Xuân Chiến (nhóm trưởng), Hoàng Văn Duy, Đào Trung Hoàng, Cao Phan Tuấn Anh và Phan Quang Giáp.

Giảng viên hướng dẫn: Nguyễn Cường Mạnh và Nguyễn Bá Hải.
