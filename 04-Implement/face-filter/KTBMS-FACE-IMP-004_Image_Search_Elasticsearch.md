# KTBMS-FACE-IMP-004 — Tìm Kiếm Ảnh theo Tên & Tích hợp Elasticsearch

> **✅ Đối chiếu code (2026-07-29):** Elasticsearch = **tìm kiếm ẢNH/media** (feature `features.search`: `ElasticsearchConfig`, `ElasticsearchSyncService`, `StudentImageSearchService`), sync qua Kafka `elasticsearch_sync_outbox` — **chỉ index metadata media đã duyệt**, KHÔNG index embedding/biometric. **KHÁC với face MATCHING (điểm danh) chạy trên pgvector** (`face_embedding`, xem `KTBMS-FACE-MEDIA-SHARED-CORE`). Dependency `co.elastic.clients:elasticsearch-java` có trong pom.

> Current schema note (2026-07-15): search sync uses the existing public
> `elasticsearch_sync_outbox`; media search indexes approved `tour_media`
> enriched from `media_face_matches`. Do not create a separate
> `face_vector.elasticsearch_sync_outbox` for this flow.
> Shared core reference: `KTBMS-FACE-MEDIA-SHARED-CORE.md`.

| Field | Value |
| --- | --- |
| Document ID | `KTBMS-FACE-IMP-004` |
| Module | Face Vector / Media / Search |
| Feature | Image search by student name using Elasticsearch + Kafka sync |
| Version | `1.0` |
| Status | Draft |
| Date | 2026-07-08 |
| Based on | `KTBMS-FACE-IMP-001`, `KTBMS-OPS-IMP-001`, SRS UC-OBS-04, UC-PAR-02, UC-TEA-01 |

---

## 1. Mục tiêu

Tài liệu này mô tả:

1. **Luồng Index** — Đồng bộ dữ liệu học sinh, ảnh khuôn mặt, và media tour vào Elasticsearch qua Kafka Outbox.
2. **Luồng Tìm kiếm** — API tìm kiếm ảnh theo tên học sinh (hỗ trợ tiếng Việt có dấu).
3. **Phân quyền** — Ai được tìm kiếm gì, theo phạm vi nào.
4. **Triển khai** — Cấu hình Elasticsearch trong docker-compose, dependency Maven, và Spring Boot.

---

## 2. Requirement Traceability

| Use Case | Mô tả | Liên quan |
| --- | --- | --- |
| UC-TEA-01 | Teacher xem danh sách học sinh được gán | Tìm kiếm học sinh theo tên/lớp |
| UC-OBS-04 | Observer xem media đã được duyệt | Tìm kiếm ảnh tour theo tên |
| UC-PAR-02 | Phụ huynh xem hồ sơ con | Lấy ảnh đại diện từ roster/enrollment state |
| UC-GUI-05 | Tour Guide xem + xác nhận trạng thái điểm danh | Tìm học sinh để manual confirm |
| UC-MED-01/02 | Duyệt và phê duyệt media | Chỉ ảnh APPROVED mới vào ES index |

---

## 3. Kiến trúc Luồng Index (Write Path)

```text
Event xảy ra trong hệ thống:
  - FACE_ENROLLMENT_SAVED   (học sinh đăng ký khuôn mặt)
  - MEDIA_APPROVED          (ảnh tour được duyệt)
  - ATTENDANCE_SESSION_CLOSED (điểm danh hoàn thành)
  - ROSTER_IMPORTED         (học sinh được import từ roster)
          |
          v
  elasticsearch_sync_outbox (PostgreSQL)
  { event_type, aggregate_id, payload, sync_status='PENDING' }
          |
  OutboxRelayScheduler (every 5s)
          |
          v
  Kafka Producer
  topic: elasticsearch.sync.events
          |
          v
  ElasticsearchSyncConsumer (Spring Kafka)
          |
    +-----+-----+-----+
    |           |     |
    v           v     v
Index:      Index:  Index:
students    face-   media
(học sinh)  samples (ảnh tour)
```

---

## 4. Elasticsearch Index Mappings

### 4.1 Index `ventourkids-students`

Dùng để tìm học sinh theo tên, lớp, trường, trạng thái enrollment.

```json
{
  "mappings": {
    "properties": {
      "studentId":              { "type": "keyword" },
      "schoolId":               { "type": "keyword" },
      "classId":                { "type": "keyword" },
      "tourId":                 { "type": "keyword" },
      "fullName": {
        "type": "text",
        "analyzer": "vietnamese_analyzer",
        "fields": {
          "keyword": { "type": "keyword" }
        }
      },
      "displayName":            { "type": "text", "analyzer": "vietnamese_analyzer" },
      "grade":                  { "type": "keyword" },
      "faceEnrollmentStatus":   { "type": "keyword" },
      "primaryFaceImageUrl":    { "type": "keyword", "index": false },
      "updatedAt":              { "type": "date" }
    }
  },
  "settings": {
    "analysis": {
      "analyzer": {
        "vietnamese_analyzer": {
          "type": "custom",
          "tokenizer": "standard",
          "filter": ["lowercase", "asciifolding", "vietnamese_stop"]
        }
      },
      "filter": {
        "vietnamese_stop": {
          "type": "stop",
          "stopwords": ["của", "và", "là", "các", "một", "có", "trong"]
        }
      }
    }
  }
}
```

> **asciifolding** chuyển `Nguyễn` → `nguyen`, `Trần` → `tran`, cho phép tìm không dấu vẫn ra kết quả.

### 4.2 Index `ventourkids-face-samples`

Dùng để tra cứu ảnh khuôn mặt đã đăng ký theo học sinh / checkpoint.

```json
{
  "mappings": {
    "properties": {
      "sampleId":         { "type": "keyword" },
      "studentId":        { "type": "keyword" },
      "schoolId":         { "type": "keyword" },
      "tourId":           { "type": "keyword" },
      "studentName":      { "type": "text", "analyzer": "vietnamese_analyzer" },
      "imageUrl":         { "type": "keyword", "index": false },
      "qualityScore":     { "type": "float" },
      "accepted":         { "type": "boolean" },
      "capturedAt":       { "type": "date" },
      "checkpointId":     { "type": "keyword" },
      "attendanceResult": { "type": "keyword" }
    }
  }
}
```

### 4.3 Index `ventourkids-media`

Dùng để tìm ảnh/video tour đã được phê duyệt theo tên học sinh được tag.

```json
{
  "mappings": {
    "properties": {
      "mediaId":              { "type": "keyword" },
      "tourId":               { "type": "keyword" },
      "schoolId":             { "type": "keyword" },
      "uploadedBy":           { "type": "keyword" },
      "uploaderRole":         { "type": "keyword" },
      "mediaType":            { "type": "keyword" },
      "fileUrl":              { "type": "keyword", "index": false },
      "thumbnailUrl":         { "type": "keyword", "index": false },
      "caption":              { "type": "text", "analyzer": "vietnamese_analyzer" },
      "taggedStudents":       { "type": "keyword" },
      "taggedStudentNames":   { "type": "text", "analyzer": "vietnamese_analyzer" },
      "moderationStatus":     { "type": "keyword" },
      "takenAt":              { "type": "date" },
      "checkpoint":           { "type": "keyword" },
      "visibilityScope":      { "type": "keyword" }
    }
  }
}
```

---

## 5. Luồng Tìm Kiếm (Read Path)

### 5.1 Tìm học sinh + ảnh khuôn mặt theo tên

```text
Client query
GET /api/v1/search/students/images
  ?name=nguyen van an&schoolId=uuid&enrolled=true&page=0&size=20
          |
          v
StudentImageSearchService.searchByName()
          |
  Elasticsearch query DSL (multi_match + bool filter):
  {
    "query": {
      "bool": {
        "must": [{
          "multi_match": {
            "query": "nguyen van an",
            "fields": ["fullName^3", "displayName^2"],
            "fuzziness": "AUTO",
            "operator": "and"
          }
        }],
        "filter": [
          { "term": { "schoolId": "uuid-school" } },
          { "term": { "faceEnrollmentStatus": "ACTIVE" } }
        ]
      }
    },
    "sort": [{ "_score": "desc" }, { "fullName.keyword": "asc" }],
    "from": 0, "size": 20
  }
          |
          v
Response:
{
  "total": 3,
  "hits": [
    {
      "studentId": "uuid",
      "fullName": "Nguyễn Văn An",
      "grade": "3A",
      "faceEnrollmentStatus": "ACTIVE",
      "primaryFaceImageUrl": "https://s3.../face/uuid.jpg",
      "score": 2.34
    }
  ]
}
```

### 5.2 Tìm ảnh tour theo tên học sinh được tag

```text
GET /api/v1/search/media
  ?studentName=tran thi binh&tourId=uuid&approved=true&page=0&size=20
          |
          v
Elasticsearch query:
  multi_match trên fields: ["taggedStudentNames^3", "caption"]
  filter: moderationStatus=APPROVED, tourId=uuid
          |
          v
Response:
{
  "total": 12,
  "hits": [
    {
      "mediaId": "uuid",
      "fileUrl": "https://s3.../media/photo-1.jpg",
      "thumbnailUrl": "https://s3.../media/thumb/photo-1.jpg",
      "taggedStudentNames": ["Trần Thị Bình"],
      "moderationStatus": "APPROVED",
      "takenAt": "2026-07-10T09:30:00Z"
    }
  ]
}
```

---

## 6. Kafka → Elasticsearch Sync Implementation

### 6.1 Outbox Pattern

```text
FaceVectorService.enroll() hoặc MediaService.approve()
  [trong cùng @Transactional]
  1. INSERT business data (face_embedding / tour_media)
  2. INSERT elasticsearch_sync_outbox
     { event_type, aggregate_id, payload, sync_status='PENDING' }
  -- COMMIT --

OutboxRelayScheduler (@Scheduled, fixedDelay=5000ms):
  SELECT * FROM outbox WHERE status='PENDING' LIMIT 100 FOR UPDATE SKIP LOCKED
  FOR each record:
    kafkaTemplate.send(topic, payload)
    UPDATE outbox SET status='SYNCED', processed_at=now()
  (lỗi: status='FAILED', retry_count += 1, max 5 lần)
```

### 6.2 Kafka Consumer xử lý sync

```java
// ElasticsearchSyncConsumer.java
@KafkaListener(topics = "elasticsearch.sync.events", groupId = "es-sync-group")
public void handleSyncEvent(ConsumerRecord<String, Map<String, Object>> record,
                             Acknowledgment ack) {
    String eventType = (String) record.value().get("event_type");
    switch (eventType) {
        case "FACE_ENROLLMENT_SAVED"     -> syncStudentFaceProfile(record.value());
        case "MEDIA_APPROVED"            -> syncApprovedMedia(record.value());
        case "ATTENDANCE_SESSION_CLOSED" -> syncAttendanceSummary(record.value());
        case "ROSTER_IMPORTED"           -> syncStudentBatch(record.value());
        case "CONSENT_FACE_REVOKED"      -> updateEnrollmentStatus(record.value(), "REVOKED");
    }
    ack.acknowledge(); // manual commit
}
```

### 6.3 Sync khi enroll khuôn mặt

```text
Event: FACE_ENROLLMENT_SAVED
Payload: { rosterStudentId, studentId, schoolId, accepted: true }

Consumer action:
  1. Lấy fullName, grade từ PostgreSQL roster
  2. Lấy imageUrl từ `booking_roster_students.profile_image_url`
  3. Upsert vào ventourkids-students:
     {
       studentId, schoolId, fullName, grade,
       faceEnrollmentStatus: "ACTIVE",
       primaryFaceImageUrl: imageUrl,
       updatedAt: now()
     }
```

### 6.4 Sync khi media được approve

```text
Event: MEDIA_APPROVED
Payload: { mediaId, tourId, schoolId, fileUrl, thumbnailUrl, taggedStudents }

Consumer action:
  1. Lấy tên học sinh được tag từ PostgreSQL
  2. Upsert vào ventourkids-media:
     {
       mediaId, tourId, fileUrl, thumbnailUrl,
       taggedStudents: [uuid1, uuid2],
       taggedStudentNames: ["Nguyễn Văn An", "Trần Thị Bình"],
       moderationStatus: "APPROVED",
       visibilityScope: "AUTHORIZED_PARENT"
     }
```

---

## 7. Phân quyền tìm kiếm

| Actor | Được tìm kiếm gì | Filter bắt buộc |
| --- | --- | --- |
| **Teacher** | Học sinh trong lớp/nhóm được gán | `schoolId + classId` |
| **Tour Guide** | Học sinh trong tour được gán | `schoolId + tourId` |
| **Parent** | Ảnh của con đã được APPROVED | `studentId = child + moderationStatus=APPROVED` |
| **Observer** | Ảnh tour APPROVED (không có ảnh khuôn mặt cá nhân) | `tourId + moderationStatus=APPROVED` |
| **Tour Manager** | Toàn bộ tour được quản lý | `tourId IN managed_tours` |
| **Admin** | Toàn bộ | không giới hạn |

> **Security rule:** ES kết quả là candidate list. Backend phải recheck authorization và visibility trước khi trả URL cho client. Không bao giờ expose ES trực tiếp ra client.

---

## 8. Triển khai Elasticsearch

### 8.1 Thêm vào docker-compose.yml

```yaml
elasticsearch:
  image: docker.elastic.co/elasticsearch/elasticsearch:8.13.0
  container_name: ventourkid-elasticsearch
  restart: unless-stopped
  environment:
    - discovery.type=single-node
    - xpack.security.enabled=false        # dev only
    - ES_JAVA_OPTS=-Xms512m -Xmx1g
    - cluster.name=ventourkids-cluster
  expose:
    - "9200"
  ports:
    - "${ES_PORT:-9200}:9200"
  volumes:
    - ventourkid_es_data:/usr/share/elasticsearch/data
  healthcheck:
    test: ["CMD-SHELL", "curl -sf http://localhost:9200/_cluster/health?wait_for_status=yellow || exit 1"]
    interval: 20s
    timeout: 10s
    retries: 10
    start_period: 60s

# Exporter cho Prometheus
elasticsearch-exporter:
  image: quay.io/prometheuscommunity/elasticsearch-exporter:v1.7.0
  container_name: ventourkid-es-exporter
  restart: unless-stopped
  command: ["--es.uri=http://elasticsearch:9200", "--web.listen-address=:9114"]
  expose:
    - "9114"
  depends_on:
    elasticsearch:
      condition: service_healthy

# Thêm vào volumes section
ventourkid_es_data:
```

### 8.2 Thêm vào ventourkid-api environment (docker-compose.yml)

```yaml
ELASTICSEARCH_HOST: elasticsearch
ELASTICSEARCH_PORT: 9200
ELASTICSEARCH_ENABLED: ${ELASTICSEARCH_ENABLED:-true}
```

### 8.3 Thêm dependency vào pom.xml

```xml
<!-- Elasticsearch Java Client -->
<dependency>
    <groupId>co.elastic.clients</groupId>
    <artifactId>elasticsearch-java</artifactId>
    <version>8.13.0</version>
</dependency>
<dependency>
    <groupId>jakarta.json</groupId>
    <artifactId>jakarta.json-api</artifactId>
    <version>2.1.3</version>
</dependency>
```

### 8.4 Thêm vào .env

```bash
ES_PORT=9200
ELASTICSEARCH_HOST=elasticsearch
ELASTICSEARCH_PORT=9200
ELASTICSEARCH_ENABLED=true
```

### 8.5 Spring Boot Config

```java
@Configuration
public class ElasticsearchConfig {

    @Value("${elasticsearch.host:localhost}")
    private String host;

    @Value("${elasticsearch.port:9200}")
    private int port;

    @Bean
    public ElasticsearchClient elasticsearchClient() {
        RestClient restClient = RestClient.builder(new HttpHost(host, port)).build();
        ElasticsearchTransport transport = new RestClientTransport(
            restClient, new JacksonJsonpMapper()
        );
        return new ElasticsearchClient(transport);
    }
}
```

---

## 9. Prometheus Metrics cho Elasticsearch

Thêm vào `monitoring/prometheus/prometheus.yml`:

```yaml
- job_name: 'elasticsearch'
  static_configs:
    - targets: ['elasticsearch-exporter:9114']
  metrics_path: '/metrics'
```

Key metrics cần theo dõi:

```text
elasticsearch_cluster_health_status            -- green/yellow/red
elasticsearch_indices_docs_count               -- số documents
elasticsearch_indices_store_size_bytes         -- dung lượng
elasticsearch_process_cpu_percent              -- CPU
elasticsearch_jvm_memory_used_bytes            -- JVM heap
```

---

## 10. Grafana Alert cho Elasticsearch

Thêm alert trong Grafana:

| Alert | Điều kiện | Severity |
| --- | --- | --- |
| ES Cluster không healthy | `health != green` > 5 phút | CRITICAL |
| ES consumer lag cao | `outbox PENDING > 500 records` | WARNING |
| ES index size tăng bất thường | `> 5GB` | INFO |
| Sync lỗi nhiều | `outbox FAILED > 50 records` | WARNING |

---

## 11. Acceptance Checklist

| ID | Scenario | Expected |
| --- | --- | --- |
| AC-ES-01 | Teacher tìm "nguyen van an" | Trả về học sinh Nguyễn Văn An |
| AC-ES-02 | Tìm "nguyen" không dấu | Vẫn tìm được Nguyễn, Nguyền... |
| AC-ES-03 | Phụ huynh tìm ảnh con trong tour | Chỉ thấy ảnh APPROVED của con mình |
| AC-ES-04 | Observer tìm ảnh tour | Thấy tất cả ảnh APPROVED, không thấy ảnh face cá nhân |
| AC-ES-05 | Enroll khuôn mặt xong | Sau 5-10s, học sinh có trong ES index |
| AC-ES-06 | Media được approve | Sau 5-10s, media có trong ES với tên học sinh được tag |
| AC-ES-07 | Consent bị revoke | faceEnrollmentStatus cập nhật thành REVOKED trong ES |
| AC-ES-08 | ES cluster down | API trả 503 với message rõ ràng, không crash |
| AC-ES-09 | Outbox FAILED records | Admin thấy alert Grafana, có thể replay thủ công |
