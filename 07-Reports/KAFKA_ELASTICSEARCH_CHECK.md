# BÁO CÁO RÀ SOÁT VỊ TRÍ VÀ MỤC ĐÍCH SỬ DỤNG KAFKA VÀ ELASTICSEARCH TRONG ỨNG DỤNG VENTOURKIDS

Báo cáo này tổng hợp chi tiết tất cả các vị trí, module, service và cấu hình đang sử dụng **Apache Kafka** và **Elasticsearch** trong toàn bộ hệ thống (Backend Spring Boot API, Infrastructure Docker, Monitoring Prometheus/Grafana và tài liệu kỹ thuật).

---

## 1. TỔNG QUAN VIỆC SỬ DỤNG TRONG KIẾN TRÚC

```
                              ┌─────────────────────────────────────────────────────────────┐
                              │                    Spring Boot API                          │
                              │                  (ventourkids-api)                          │
                              └──────┬───────────────────────────────────────────────┬──────┘
                                     │                                               │
               Publish Events (Async)│                                               │ Read/Write Indices
                                     ▼                                               ▼
                              ┌──────────────┐   Sync Consumer / Worker       ┌──────────────┐
                              │ Apache Kafka │ ─────────────────────────────► │Elasticsearch │
                              └──────┬───────┘                                └──────┬───────┘
                                     │                                               │
                                     ▼                                               ▼
                              ┌──────────────┐                                ┌──────────────┐
                              │Kafka Exporter│                                │ ES Exporter  │
                              └──────┬───────┘                                └──────┬───────┘
                                     │                                               │
                                     └───────────────────────┬───────────────────────┘
                                                             ▼
                                                Prometheus / Grafana Alerting
```

* **Apache Kafka (Event-Driven Architecture)**: Đóng vai trò làm Message Broker / Event Bus phi tập trung. Được sử dụng để truyền nhận sự kiện asynchronously giữa các domain (Media, Điểm danh/Face, Thông báo, Audit log, Sự cố, Đăng ký tour, Đồng bộ Elasticsearch).
* **Elasticsearch (Search Engine & Full-Text Search)**: Đóng vai trò là công cụ tìm kiếm toàn văn (Full-Text Search) tốc độ cao, hỗ trợ phân tích tiếng Việt (`vietnamese_analyzer` với `asciifolding`). Được dùng để tìm kiếm danh sách học sinh, bộ sưu tập ảnh/media theo khuôn mặt/tên học sinh và tra cứu gói tour công khai.

---

## 2. CHI TIẾT SỬ DỤNG APACHE KAFKA

### 2.1. Cấu hình Hạ tầng & Container (Docker & Monitoring)
* **`docker-compose.yml` & `docker-compose.prod.yml`**:
  * Service `kafka`: Sử dụng image `apache/kafka:3.9.0` chạy ở chế độ **KRaft** (không phụ thuộc Zookeeper), container name `ventourkid-kafka`, mở port `9092` (internal) và `29092` (host).
  * Service `kafka-exporter`: Image `danielqsj/kafka-exporter:v1.7.0` (port `9308`), dùng để cào metric topic throughput và consumer lag.
* **Monitoring & Alerting (`monitoring/`)**:
  * `prometheus/rules/ventourkids-alerts.yml`: Cấu hình 2 cảnh báo chính:
    * `VentourKidsKafkaProducerErrors`: Cảnh báo khi có lỗi phát sinh khi publish event (`kafka_producer_topic_record_error_total`).
    * `VentourKidsKafkaConsumerLag`: Cảnh báo khi độ trễ xử lý tin nhắn vượt quá 100 (`kafka_consumergroup_lag > 100`).
  * `grafana/provisioning/dashboards/ventourkids-system-health.json`: Dashboard giám sát Kafka Events rate & Consumer Lag theo thời gian thực.

### 2.2. Mã nguồn Backend (`ventourkid-api`)

#### A. Khai báo Topic & Config Beans (`com.ventourkids.integration.kafka`)
* **[KafkaTopicConfig.java](file:///d:/Ky9/su26-sep490_g70/05-Development/ventourkid-api/src/main/java/com/ventourkids/integration/kafka/KafkaTopicConfig.java)**:
  Khai báo 4 Kafka Topics chính (chỉ kích hoạt khi `ventourkids.kafka.enabled=true`):
  1. `media.events` (Partitions: 3) – Sự kiện tải ảnh, kiểm duyệt media, nhận diện khuôn mặt.
  2. `attendance.events` (Partitions: 3) – Sự kiện điểm danh khuôn mặt & điểm danh thủ công.
  3. `notification.events` (Partitions: 3) – Sự kiện phát thông báo push/email/SMS.
  4. `elasticsearch.sync.events` (Partitions: 3) – Sự kiện đồng bộ dữ liệu sang Elasticsearch.
* **[KafkaEventPublisher.java](file:///d:/Ky9/su26-sep490_g70/05-Development/ventourkid-api/src/main/java/com/ventourkids/integration/kafka/KafkaEventPublisher.java)**:
  Publisher trung tâm tích hợp sẵn Prometheus Counters (`kafka.producer.topic.record.send.total` & `error.total`) để phát các domain event.
* **[NoopKafkaEventPublisher.java](file:///d:/Ky9/su26-sep490_g70/05-Development/ventourkid-api/src/main/java/com/ventourkids/integration/kafka/NoopKafkaEventPublisher.java)**:
  Fallback dummy publisher được gọi khi `ventourkids.kafka.enabled=false` giúp hệ thống vẫn chạy bình thường mà không cần bật Kafka broker.

#### B. Các Nơi Bắn Event (Producers)
1. **Media Service ([TourMediaService.java](file:///d:/Ky9/su26-sep490_g70/05-Development/ventourkid-api/src/main/java/com/ventourkids/features/media/service/TourMediaService.java))**:
   * Phát event `MEDIA_UPLOADED`, `MEDIA_APPROVED`, `MEDIA_HIDDEN`, `MEDIA_FACE_PROCESSED` vào topic `media.events`.
   * Phát event `MEDIA_APPROVED`, `MEDIA_HIDDEN`, `MEDIA_DELETED` vào topic `elasticsearch.sync.events`.
2. **Attendance & Face Recognition ([FaceVectorService.java](file:///d:/Ky9/su26-sep490_g70/05-Development/ventourkid-api/src/main/java/com/ventourkids/features/facevector/service/FaceVectorService.java) & [AttendanceSessionService.java](file:///d:/Ky9/su26-sep490_g70/05-Development/ventourkid-api/src/main/java/com/ventourkids/features/attendance/service/AttendanceSessionService.java))**:
   * Bắn event `FACE_CHECKED`, `ATTENDANCE_SESSION_STARTED`, `RECORD_OVERRIDDEN`, `ATTENDANCE_SESSION_CLOSED` vào topic `attendance.events`.
   * Bắn event `STUDENT_FACE_UPDATED`, `STUDENT_FACE_DELETED` vào topic `elasticsearch.sync.events`.
3. **Consent & Retention ([FaceRetentionService.java](file:///d:/Ky9/su26-sep490_g70/05-Development/ventourkid-api/src/main/java/com/ventourkids/features/retention/service/FaceRetentionService.java))**:
   * Bắn event `CONSENT_FACE_REVOKED` vào topic `elasticsearch.sync.events` khi phụ huynh rút lại quyền thu thập dữ liệu khuôn mặt.
4. **Livestream Service ([LivestreamService.java](file:///d:/Ky9/su26-sep490_g70/05-Development/ventourkid-api/src/main/java/com/ventourkids/features/livestream/service/LivestreamService.java))**:
   * Bắn event `livestream.started` vào topic `notification.events` để gửi thông báo cho phụ huynh khi chuyến đi bắt đầu phát trực tiếp.

#### C. Các Nơi Lắng Nghe Event (Consumers - `@KafkaListener`)
1. **[MediaFaceProcessingConsumer.java](file:///d:/Ky9/su26-sep490_g70/05-Development/ventourkid-api/src/main/java/com/ventourkids/features/media/service/MediaFaceProcessingConsumer.java)**:
   * **Topic**: `media.events` | **Consumer Group**: `media-face-processing-worker`
   * **Mục đích**: Khi nhận event `MEDIA_UPLOADED`, tiến hành gọi AI service bất đồng bộ để phát hiện và trích xuất khuôn mặt học sinh trong ảnh (`tourMediaService.processUploadedMediaFaces(mediaId)`).
2. **[ElasticsearchSyncConsumer.java](file:///d:/Ky9/su26-sep490_g70/05-Development/ventourkid-api/src/main/java/com/ventourkids/features/search/service/ElasticsearchSyncConsumer.java)**:
   * **Topic**: `elasticsearch.sync.events` | **Consumer Group**: `es-sync-group`
   * **Mục đích**: Nhận các sự kiện thay đổi dữ liệu từ hệ thống để chuyển sang cho `ElasticsearchSyncService` cập nhật chỉ mục tìm kiếm mà không làm nghẽn luồng xử lý chính.

---

## 3. CHI TIẾT SỬ DỤNG ELASTICSEARCH

### 3.1. Cấu hình Hạ tầng & Container
* **`docker-compose.yml` & `docker-compose.prod.yml`**:
  * Service `elasticsearch`: Image `docker.elastic.co/elasticsearch/elasticsearch:8.13.0`, container name `ventourkid-elasticsearch`, port `9200`.
  * Service `elasticsearch-exporter`: Image `quay.io/prometheuscommunity/elasticsearch-exporter:v1.7.0` (port `9114`), dùng để đẩy metric vào Prometheus.
* **Monitoring (`monitoring/prometheus/prometheus.yml`)**:
  * Job `elasticsearch`: Scrape metrics từ `elasticsearch-exporter:9114`.

### 3.2. Mã nguồn Backend (`ventourkid-api`)

#### A. Cấu hình Client & Khởi tạo Chỉ mục (`com.ventourkids.features.search`)
* **[ElasticsearchConfig.java](file:///d:/Ky9/su26-sep490_g70/05-Development/ventourkid-api/src/main/java/com/ventourkids/features/search/config/ElasticsearchConfig.java)**:
  Khởi tạo bean Java Client chính chủ `co.elastic.clients.elasticsearch.ElasticsearchClient` kết nối tới `http://elasticsearch:9200` (chỉ khi `elasticsearch.enabled=true`).
* **[ElasticsearchIndexInitializer.java](file:///d:/Ky9/su26-sep490_g70/05-Development/ventourkid-api/src/main/java/com/ventourkids/features/search/service/ElasticsearchIndexInitializer.java)**:
  Tự động kiểm tra và khởi tạo 4 indices với Custom Analyzer tiếng Việt (`vietnamese_analyzer` xử lý bỏ dấu `asciifolding` và lọc từ dừng):
  1. `ventourkids-students`: Chỉ mục học sinh, lớp, trường, trạng thái khuôn mặt.
  2. `ventourkids-face-samples`: Chỉ mục các mẫu khuôn mặt đã đăng ký.
  3. `ventourkids-media`: Chỉ mục các tệp media (ảnh/video tour) cùng thông tin học sinh được tag.
  4. `ventourkids-tour-packages`: Chỉ mục các gói tour công khai (tên tour, điểm đến, thẻ tag, giá, độ tuổi).

#### B. Các Service Nghiệp Vụ Sử Dụng Elasticsearch
1. **[ElasticsearchSyncService.java](file:///d:/Ky9/su26-sep490_g70/05-Development/ventourkid-api/src/main/java/com/ventourkids/features/search/service/ElasticsearchSyncService.java)**:
   * Chịu trách nhiệm thực hiện CRUD document trực tiếp trên Elasticsearch khi nhận các sự kiện đồng bộ (`STUDENT_CREATED`, `MEDIA_APPROVED`, `CONSENT_FACE_REVOKED`, v.v.).
2. **[StudentImageSearchService.java](file:///d:/Ky9/su26-sep490_g70/05-Development/ventourkid-api/src/main/java/com/ventourkids/features/search/service/StudentImageSearchService.java)**:
   * **Tìm kiếm học sinh theo tên**: Thực hiện query Elasticsearch để tìm học sinh và ảnh đại diện khuôn mặt theo tên (có bỏ dấu/tiếng Việt).
   * **Tìm kiếm media học sinh**: Tra cứu kho ảnh tour dựa trên tên học sinh hoặc ID học sinh được tag.
   * **Reindex API**: Cung cấp hàm đồng bộ toàn bộ học sinh từ PostgreSQL sang Elasticsearch.
3. **[TourPackageSearchService.java](file:///d:/Ky9/su26-sep490_g70/05-Development/ventourkid-api/src/main/java/com/ventourkids/features/search/service/TourPackageSearchService.java)**:
   * **Tìm kiếm gói tour đa tiêu chí**: Tra cứu các tour công khai theo từ khóa, khối lớp, số ngày, điểm đến, giá cả và thẻ tag.
   * **Reindex API**: Cung cấp hàm đồng bộ toàn bộ tour công khai từ PostgreSQL sang Elasticsearch.
4. **[PublicTourPackageServiceImpl.java](file:///d:/Ky9/su26-sep490_g70/05-Development/ventourkid-api/src/main/java/com/ventourkids/management/tourcatalog/service/PublicTourPackageServiceImpl.java)**:
   * Tích hợp cơ chế **Search Hybrid**: Khi khách hàng tìm kiếm tour công khai, hệ thống sẽ ưu tiên gọi `TourPackageSearchService` để Elasticsearch lọc ID gói tour tốc độ cao. Nếu Elasticsearch bị tắt (`elasticsearch.enabled=false`) hoặc trả về trống, hệ thống sẽ tự động fallback về truy vấn PostgreSQL an toàn.

#### C. REST Controllers Khai Bác Endpoint Tìm Kiếm
* **[SearchController.java](file:///d:/Ky9/su26-sep490_g70/05-Development/ventourkid-api/src/main/java/com/ventourkids/features/search/controller/SearchController.java)**:
  * `GET /api/v1/search/students/images` – Tìm kiếm học sinh & ảnh đại diện khuôn mặt bằng tên.
  * `POST /api/v1/search/students/images/reindex` – Refresh/Reindex chỉ mục học sinh.
  * `POST /api/v1/search/tour-packages/reindex` – Refresh/Reindex chỉ mục gói tour.
  * `GET /api/v1/search/media` – Tìm kiếm bộ sưu tập ảnh/video tour theo học sinh.
* **`PublicTourPackageController.java`**:
  * `GET /api/v1/public/tour-packages` – Endpoint công khai cho khách xem danh sách gói tour (sử dụng Elasticsearch ở service layer).

---

## 4. CHI TIẾT MODEL NHẬN DIỆN KHUÔN MẶT (INSIGHTFACE & PGVECTOR)

### 4.1. Kiến Trúc & Công Nghệ Sử Dụng
* **Model AI Framework**: **InsightFace (Python ONNX Runtime)** – Chạy microservice `insightface-service` (Port `8088`).
* **Model Pack**: **`buffalo_l`** (Tích hợp **RetinaFace/SCRFD** để phát hiện khuôn mặt & **ArcFace ResNet50/100** để trích xuất đặc trưng).
* **Đầu ra Embedding**: Vector 512 chiều (`INSIGHTFACE_EMBEDDING_DIMENSION = 512`), chuẩn hóa độ dài L2.
* **Lưu trữ & Tra cứu Vector**: PostgreSQL tích hợp extension **`pgvector`** (Bảng `face_embedding`, index HNSW `vector_cosine_ops` theo khoảng cách Cosine).
* **Ngưỡng Quyết Định (Decision Thresholds)**:
  * `INSIGHTFACE_CANDIDATE_THRESHOLD` (`0.45` ~ `0.50`): Ngưỡng lọc ứng viên tối thiểu. Dưới ngưỡng này coi là `UNKNOWN`, ngăn ngừa gán nhầm học sinh lạ vào người gần nhất.
  * `INSIGHTFACE_MATCH_THRESHOLD` (`0.55` ~ `0.63`): Ngưỡng phân loại kết quả giữa `MATCHED` (Khớp độ tin cậy cao) và `LOW_CONFIDENCE` (Khớp độ tin cậy thấp).

### 4.2. Đánh Giá Ưu Điểm & Nhược Điểm Của Model Hiện Tại

#### 🌟 Ưu Điểm (Pros)
1. **Độ Chính Xác Cao & Chuẩn Quốc Tế**:
   Model ArcFace trong bộ `buffalo_l` thuộc top đầu thế giới trên các bộ dữ liệu LFW, CFP-FP với khả năng trích xuất đặc trưng khuôn mặt 512 chiều sắc nét, nhận diện tốt ngay cả khi học sinh thay đổi biểu cảm hoặc đeo kính.
2. **Kiến Trúc Event-Driven Bất Đồng Bộ (Scalable Async Pipeline)**:
   Kết hợp với Apache Kafka (`media.events`), khi upload ảnh chuyến đi, API trả response ngay (non-blocking) và đẩy công việc cho AI Worker xử lý ngầm. Lỗi AI service không làm ảnh hưởng đến luồng upload media chính.
3. **Phân Vùng Tra Cứu Theo Tour (Scoped Roster Search)**:
   Khi so khớp ảnh chuyến đi, AI Worker chỉ thực hiện cosine search trên danh sách học sinh thuộc chính chuyến đi đó (`tourId` / `rosterStudentId`). Cơ chế này giúp giảm tỷ lệ nhận diện nhầm từ $O(N_{toàn\_trường})$ xuống $O(N_{chuyến\_đi})$, tăng tốc độ tra cứu gấp 10–50 lần.
4. **Hỗ Trợ Fallback & Tái Xử Lý (Idempotent Retry)**:
   Giao diện hỗ trợ nút "Gọi lại AI" cho phép phát lại event `MEDIA_UPLOADED` để nhận diện lại khi có thêm dữ liệu khuôn mặt đăng ký mới hoặc khi tinh chỉnh ngưỡng.

#### ⚠️ Nhược Điểm & Thách Thức (Cons & Limitations)
1. **Tốn Tài Nguyên Máy Chủ Khi Chạy Batch Ảnh Lớn (CPU/RAM Intensive)**:
   Do model `buffalo_l` chạy trên CPU (chưa bật GPU Acceleration trong môi trường Docker local), việc nhận diện hàng nghìn ảnh media cùng lúc sẽ làm tăng tải CPU và kéo dài thời gian xử lý của hàng đợi Kafka.
2. **Nhạy Cảm Với Chất Lượng Ảnh Đăng Ký (Enrollment Quality Sensitivity)**:
   Nếu phụ huynh chỉ tải lên 1 ảnh mẫu góc nghiêng, bị mờ, hoặc thiếu sáng, khả năng vector bị chệch cao dẫn đến việc ảnh chụp chuyến đi bị xếp vào `LOW_CONFIDENCE` hoặc `UNKNOWN`.
3. **Thách Thức Với Ảnh Tập Thể Đông Người (Group Photo Crowded Faces)**:
   Ảnh tập thể lớp (20–40 học sinh) có nhiều khuôn mặt quá nhỏ (nhỏ hơn 20x20 pixel) hoặc bị che khuất một phần có thể bị RetinaFace bỏ sót (missed detection) hoặc không trích xuất đủ vector 512 chiều chuẩn xác.
4. **Lưu Trữ Vector Chưa Tách Biệt Ra Vector DB Chuyên Dụng**:
   Hiện tại vector lưu trực tiếp trong PostgreSQL (`pgvector`). Khi quy mô dữ liệu phát triển lên hàng triệu vector học sinh toàn quốc, PostgreSQL có thể chịu tải lớn hơn so với các Vector Database chuyên dụng như Qdrant, Milvus hoặc Elasticsearch ANN Vector Search.

---

## 5. BẢNG TỔNG HỢP SO SÁNH PHẠM VI SỬ DỤNG

| Công nghệ | Thành phần chính trong Code | Chức năng nghiệp vụ chính | Cơ chế dự phòng (Fallback) khi OFF |
| :--- | :--- | :--- | :--- |
| **Apache Kafka** | `KafkaTopicConfig`<br>`KafkaEventPublisher`<br>`MediaFaceProcessingConsumer`<br>`ElasticsearchSyncConsumer` | • Xử lý ảnh khuôn mặt AI bất đồng bộ (`media.events`)<br>• Gửi thông báo livestream/sự cố (`notification.events`)<br>• Ghi nhận event điểm danh (`attendance.events`)<br>• Đẩy sự kiện đồng bộ tìm kiếm (`elasticsearch.sync.events`) | `NoopKafkaEventPublisher`<br>(Chuyển sang chạy inline/đồng bộ trực tiếp khi `ventourkids.kafka.enabled=false`) |
| **Elasticsearch** | `ElasticsearchConfig`<br>`ElasticsearchIndexInitializer`<br>`StudentImageSearchService`<br>`TourPackageSearchService`<br>`SearchController` | • Tìm kiếm học sinh & ảnh khuôn mặt theo tên bỏ dấu/không dấu (`ventourkids-students`)<br>• Tìm kiếm ảnh/video tour được tag học sinh (`ventourkids-media`)<br>• Tìm kiếm & lọc nâng cao danh sách gói tour công khai (`ventourkids-tour-packages`) | Trường hợp `elasticsearch.enabled=false` hoặc lỗi connection:<br>Tự động fallback truy vấn trực tiếp từ PostgreSQL DB |
| **InsightFace (Model AI)** | `insightface-service`<br>`TourMediaService`<br>`FaceVectorService`<br>`pgvector` (PostgreSQL) | • Trích xuất vector khuôn mặt 512 chiều (`buffalo_l`)<br>• Tìm kiếm vector khuôn mặt học sinh khoảng cách Cosine<br>• Tự động tag tên học sinh vào bộ sưu tập ảnh tour | Khi chưa enroll mặt hoặc lỗi AI:<br>Lưu ảnh media bình thường, gán trạng thái `FAILED` hoặc `NOT_ENROLLED` |

---

> Báo cáo được khởi tạo tự động dựa trên mã nguồn thực tế của dự án VentourKids.
