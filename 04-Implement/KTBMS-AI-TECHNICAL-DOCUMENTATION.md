# Tài liệu kỹ thuật các chức năng AI trong VentourKids

| Trường | Giá trị |
| --- | --- |
| Mã tài liệu | `KTBMS-AI-TECHNICAL-DOCUMENTATION` |
| Phiên bản | `1.0` |
| Ngày cập nhật | `2026-07-29` |
| Phạm vi | Backend Spring Boot, Flutter mobile, InsightFace service, Kafka, Supabase |
| Trạng thái | Đang triển khai |

## 1. Mục tiêu

Tài liệu này mô tả toàn bộ các chức năng liên quan đến AI trong dự án VentourKids:

- Trợ lý AI dùng RAG, LangChain4j, OpenAI và vector store.
- Quản lý tài liệu RAG và liên kết `document_metadata_id`.
- Đăng ký khuôn mặt học sinh nhiều góc.
- Điểm danh khuôn mặt online bằng InsightFace.
- Điểm danh offline bằng ONNX trên mobile.
- Phân loại ảnh tour/media bằng nhận diện khuôn mặt.
- Tìm ảnh có học sinh theo tên/học sinh trong media.
- Kafka event bus cho media face processing, attendance, Elasticsearch sync và các sự kiện liên quan AI/media.
- Quan sát vận hành, cấu hình, schema và hướng dẫn kiểm thử.

Nguyên tắc triển khai hiện tại:

- Backend dùng Supabase, không chạy Postgres Docker trong dự án.
- Online face attendance gọi backend, backend gọi InsightFace.
- Offline face attendance chỉ dùng ONNX trên mobile khi thiết bị không có kết nối mạng.
- Google ML Kit trên mobile chỉ dùng để phát hiện khuôn mặt, chấm chất lượng, kiểm tra góc mặt và tự chụp ảnh ổn định. ML Kit không phải model nhận diện/so khớp danh tính.
- Model nhận diện khuôn mặt chính là InsightFace-compatible, tên cấu hình mặc định `InsightFace`, version mặc định `buffalo_l`, embedding 512 chiều.

## 2. Bản đồ module

| Nhóm chức năng | Backend | Mobile | Dữ liệu chính |
| --- | --- | --- | --- |
| AI Assistant/RAG | `features.aiassistant`, `integration.openai` | `features/ai-assistant` | `ai_knowledge_chunk`, `document_metadata`, `ai_conversation`, `ai_message`, `audit_logs` |
| Face enrollment | `features.facevector` | `features/face_attendance` | `face_embedding`, `face_sample`, `document_metadata`, `booking_roster_students.face_samples` |
| Online face attendance | `features.facevector`, `features.attendance` | `features/face_attendance`, `features/attendance` | `attendance_sessions`, `attendance_records`, `audit_logs`, `face_embedding` |
| Offline attendance | `features.attendance`, `features.facevector` | `features/attendance`, `features/face_attendance` | SharedPreferences cache, `attendance_records` khi sync |
| Media face classification | `features.media`, `features.search` | `features/media` | `tour_media`, `tour_media.face_matches`, `document_metadata`, Elasticsearch nếu bật |

## 3. Kiến trúc tổng quan

```mermaid
flowchart LR
    Mobile[Flutter Mobile] --> API[VentourKids API]
    Web[VentourKids Web] --> API

    API --> Supabase[(Supabase PostgreSQL)]
    API --> S3[(S3/Supabase-compatible Storage)]
    API --> OpenAI[OpenAI qua LangChain4j]
    API --> InsightFace[InsightFace Service]
    API --> Kafka[(Kafka event bus nếu bật)]
    API --> ES[(Elasticsearch nếu bật)]
    Kafka --> ES

    Mobile --> MLKit[Google ML Kit Face Detection]
    Mobile --> ONNX[ONNX Runtime Mobile]
```

## 4. AI Assistant RAG

### 4.1 Công nghệ

Backend dùng **LangChain4j**, không dùng LangChain Python/JS.

Dependency chính:

- `dev.langchain4j:langchain4j-open-ai`
- `OpenAiChatClient` gọi chat model.
- `OpenAiEmbeddingClient` gọi embedding model.

Cấu hình trong `application.yml`:

```yaml
openai:
  api-key: ${OPENAI_API_KEY:}
  base-url: ${OPENAI_BASE_URL:https://api.openai.com}
  embedding-model: ${OPENAI_EMBEDDING_MODEL:text-embedding-3-small}
  chat-model: ${OPENAI_CHAT_MODEL:gpt-4o-mini}
  timeout-seconds: ${OPENAI_TIMEOUT_SECONDS:30}

ai:
  retrieval:
    top-k: ${AI_RETRIEVAL_TOP_K:5}
    similarity-threshold: ${AI_RETRIEVAL_SIMILARITY_THRESHOLD:0.38}
    llm-floor-threshold: ${AI_RETRIEVAL_LLM_FLOOR_THRESHOLD:0.18}
    absolute-min-score: ${AI_RETRIEVAL_ABSOLUTE_MIN_SCORE:0.12}
    faq-similarity-threshold: ${AI_FAQ_SIMILARITY_THRESHOLD:0.70}
  vector-store:
    mode: ${AI_VECTOR_STORE_MODE:auto}
    auto-threshold: ${AI_VECTOR_STORE_AUTO_THRESHOLD:500}
    snapshot-fallback: ${AI_VECTOR_STORE_SNAPSHOT_FALLBACK:true}
```

### 4.2 Luồng index knowledge base

```mermaid
sequenceDiagram
    participant Admin
    participant API as AiChatbotAdminController
    participant Doc as AiKnowledgeDocumentService
    participant KB as AiKnowledgeChunkService
    participant IDX as KnowledgeBaseIndexer
    participant OpenAI as OpenAiEmbeddingClient
    participant DB as Supabase

    Admin->>API: Upload markdown
    API->>Doc: Lưu file vào storage
    Doc->>DB: Tạo document_metadata
    API->>KB: Parse markdown thành chunks
    KB->>DB: Lưu ai_knowledge_chunk + document_metadata_id
    KB->>IDX: Phát event reindex source/document
    IDX->>OpenAI: Embed chunk.content()
    IDX->>DB: Lưu embedding nếu dùng pgvector
```

Các class chính:

- `AiChatbotAdminController`
- `AiKnowledgeDocumentService`
- `AiKnowledgeChunkService`
- `KnowledgeChunkingService`
- `KnowledgeBaseIndexer`
- `RagRetrievalService`
- `KnowledgeChunkEmbeddingRepository`
- `RoutingVectorStore`, `PgVectorStore`, `InMemoryVectorStore`

### 4.3 Quản lý tài liệu RAG và metadata

Luồng mới đã gắn metadata cho tài liệu RAG:

- File markdown upload được lưu vào storage.
- Metadata file nằm ở `document_metadata`.
- Chunk RAG nằm ở `ai_knowledge_chunk`.
- `ai_knowledge_chunk.document_metadata_id` trỏ trực tiếp đến `document_metadata.id`.
- Không cần tạo bảng tài liệu RAG mới.
- `source_ref` vẫn được giữ để tương thích với dữ liệu cũ và reimport theo tên nguồn.

Schema tham khảo:

```sql
ai_knowledge_chunk(
  id,
  chunk_key,
  section,
  audience,
  question,
  answer,
  enabled,
  placeholder,
  source_type,
  source_ref,
  document_metadata_id,
  embedding,
  embedding_model,
  embedding_content_hash
)
```

Migration tham khảo:

- `05-Development/ventourkid-api/database/sql-reference/V67__ai_knowledge_chunk_document_metadata.sql`

Runner tương thích runtime:

- `AiKnowledgeSchemaCompatibilityRunner`

Runner này giúp bổ sung cột/FK nếu Supabase hiện tại thiếu schema mới. Tuy nhiên, quy trình chuẩn vẫn là chạy SQL tham khảo trên Supabase.

### 4.4 Luồng hỏi đáp RAG

```mermaid
flowchart TD
    A[User gửi câu hỏi] --> B[AiQueryService]
    B --> C{Chatbot enabled?}
    C -- Không --> Z[Trả disabled message]
    C -- Có --> D[Guardrail]
    D --> E{Intent chào hỏi/cảm ơn?}
    E -- Có --> F[Trả lời nhanh]
    E -- Không --> G{Data tool phù hợp?}
    G -- Có --> H[Query dữ liệu backend đã kiểm soát]
    G -- Không --> I{FAQ exact/semantic match?}
    I -- Có --> J[Trả FAQ]
    I -- Không --> K[RagRetrievalService embed câu hỏi]
    K --> L[VectorStore search topK]
    L --> M{Có chunk đạt ngưỡng?}
    M -- Không --> N[Fallback]
    M -- Có --> O[Build context]
    O --> P[OpenAiChatClient generate/stream]
    P --> Q[Trả câu trả lời có grounded/source nếu bật]
```

Các lớp xử lý:

- `AiQueryService`: điều phối guardrail, intent, FAQ, data tool, RAG và LLM.
- `AiStreamService`: streaming SSE có lịch sử hội thoại.
- `AiFaqService`: FAQ exact match và semantic match.
- `AiChatRoleService`: phân quyền/audience theo vai trò.
- `AiGuardrailService`: chặn câu hỏi ngoài phạm vi hoặc rủi ro.
- `AiChatQueryLogService`: ghi audit query.

### 4.5 Endpoint AI Assistant

| Endpoint | Mục đích |
| --- | --- |
| `POST /api/v1/ai/query` | Hỏi đáp không streaming |
| `POST /api/v1/ai/conversations` | Tạo hội thoại |
| `GET /api/v1/ai/conversations` | Danh sách hội thoại |
| `POST /api/v1/ai/conversations/{id}/messages/stream` | Chat streaming SSE |
| `GET /api/v1/admin/ai-chatbot/config` | Lấy cấu hình chatbot |
| `PUT /api/v1/admin/ai-chatbot/config` | Cập nhật cấu hình |
| `GET /api/v1/admin/ai-chatbot/chunks` | Danh sách chunk |
| `POST /api/v1/admin/ai-chatbot/chunks` | Tạo chunk thủ công |
| `PUT /api/v1/admin/ai-chatbot/chunks/{id}` | Cập nhật chunk |
| `DELETE /api/v1/admin/ai-chatbot/chunks/{id}` | Xóa chunk |
| `POST /api/v1/admin/ai-chatbot/chunks/import-markdown` | Upload markdown vào RAG |
| `GET /api/v1/admin/ai-chatbot/documents` | Danh sách tài liệu RAG và `documentMetadataId` |
| `DELETE /api/v1/admin/ai-chatbot/documents/{id}` | Deactivate tài liệu RAG và xóa chunk của tài liệu |
| `POST /api/v1/admin/ai-chatbot/reindex` | Reindex toàn bộ hoặc theo `sourceRef`/`documentId` |

### 4.6 Data tools trong chatbot

Một số câu hỏi không nên trả lời bằng KB tĩnh mà cần dữ liệu hiện tại. Backend dùng data tool tự viết, không để LLM tự query DB.

| Tool | Class | Mục đích |
| --- | --- | --- |
| Public tour count | `PublicTourCountDataTool` | Đếm tour/package public |
| Tour phụ huynh được gán | `ParentAssignedToursDataTool` | Trả dữ liệu tour của phụ huynh đang đăng nhập |
| Tổng quan yêu cầu tour của trường | `SchoolTourRequestSummaryDataTool` | Tóm tắt dữ liệu theo vai trò school representative |

Nguyên tắc bảo mật:

- LLM chỉ nhận facts đã được backend truy vấn và lọc quyền.
- Không gửi SQL, schema nội bộ, token, số điện thoại/email học sinh.
- Không để client tự gửi context tin cậy.

## 5. Nhận diện khuôn mặt

### 5.1 Model và ranh giới trách nhiệm

| Thành phần | Vai trò | Khi dùng |
| --- | --- | --- |
| Google ML Kit Face Detection | Phát hiện mặt, landmark, yaw/pitch/roll, tự chụp khi mặt ổn định | Mobile enrollment, mobile scan |
| InsightFace service | Tạo embedding và nhận diện online | Enrollment upload ảnh, attendance online, media classification |
| ONNX Runtime mobile | Tạo embedding offline ngay trên máy | Chỉ khi mobile mất mạng |
| Supabase pgvector/vector | Lưu và so khớp embedding phía backend | Online search/attendance |

Model mặc định:

- Backend InsightFace: `media.insightface.embedding-model-name=InsightFace`
- Version mặc định: `media.insightface.embedding-model-version=buffalo_l`
- Số chiều embedding: `media.insightface.embedding-dimension=512`
- Mobile ONNX asset: `assets/models/insightface_mobile.onnx`
- Mobile ONNX phải tương thích InsightFace/ArcFace, output 512 chiều.

### 5.2 Đăng ký khuôn mặt học sinh nhiều góc

Mobile dùng `LiveFaceCapturePanel` và `MobileFaceEmbeddingService`:

- Mở camera trước.
- ML Kit kiểm tra số mặt, vị trí mặt trong khung, yaw/pitch/roll, landmark và chất lượng.
- Tự chụp khi mặt ổn định đủ số frame.
- Hỗ trợ 5 góc: `center`, `right`, `left`, `up`, `down`.
- Ảnh được normalize JPEG trước khi upload.

Backend endpoint:

| Endpoint | Mục đích |
| --- | --- |
| `GET /api/v1/face/students/{studentId}/status` | Kiểm tra trạng thái enrollment |
| `POST /api/v1/face/enrollments` | Lưu embedding do mobile tạo sẵn |
| `POST /api/v1/face/enrollments/image` | Upload 1 ảnh, backend gọi InsightFace embed |
| `POST /api/v1/face/enrollments/multi-angle` | Upload 1 đến 5 ảnh, backend gọi InsightFace từng ảnh và lưu embedding tổng hợp |
| `POST /api/v1/face/enrollments/multi-angle/update` | Chụp lại và thay active embedding |

Luồng multi-angle:

```mermaid
sequenceDiagram
    participant M as Mobile
    participant ML as ML Kit
    participant API as FaceVectorController
    participant IF as InsightFace
    participant DB as Supabase

    M->>ML: Detect từng góc mặt
    ML-->>M: ready + pose + qualityScore
    M->>API: Multipart center/right/left/up/down
    API->>IF: /embed từng ảnh hợp lệ
    IF-->>API: embedding 512 chiều + bbox/quality
    API->>DB: Lưu face_sample/document_metadata
    API->>DB: Lưu face_embedding ACTIVE primary
```

Lưu ý:

- Ảnh enrollment online nên gọi InsightFace để cùng pipeline với điểm danh online.
- ONNX mobile chỉ dùng khi offline hoặc khi dùng flow JSON embedding cũ.
- Nếu InsightFace không phát hiện được mặt, backend trả lỗi rõ ràng thay vì lưu embedding rỗng.

### 5.3 Điểm danh khuôn mặt online

Mobile online:

- `FaceAttendancePage` dùng camera + ML Kit để tự phát hiện khuôn mặt ổn định.
- Khi đã chụp được ảnh, mobile upload ảnh qua `captureAttendanceImage`.
- Backend gọi InsightFace để embed/recognize.
- Backend so sánh với vector trong DB.
- Nếu match đạt ngưỡng, backend cập nhật trạng thái học sinh trong `attendance_records`.
- UI chỉ hiển thị thông tin học sinh đã điểm danh, không hiển thị ID học sinh hoặc match rate.

Endpoint:

| Endpoint | Mục đích |
| --- | --- |
| `POST /api/v1/face/attendance/captures/image` | Online attendance từ ảnh camera upload |
| `POST /api/v1/face/attendance/captures` | Attendance từ embedding JSON |
| `POST /api/v1/face/search` | Tìm ứng viên gần nhất bằng embedding |

Tham số quan trọng:

- `tourId`: tour/operation plan đang hoạt động.
- `checkpointId`: checkpoint điểm danh.
- `attendanceSessionId`: session đang mở, nếu có.
- `groupId`: lọc theo nhóm nếu dùng.
- `matchThreshold`: ngưỡng match, mobile mặc định `0.72`, backend có default `0.63`.
- `topK`: số ứng viên gần nhất.

### 5.4 Cập nhật attendance record sau khi match

Khi nhận diện thành công:

- Backend resolve roster student từ kết quả match.
- Nếu có `attendanceSessionId`, backend kiểm tra session còn mở.
- Backend upsert `attendance_records`:
  - `final_status = PRESENT`
  - `recorded_at = now()`
  - `checkpoint_id` theo checkpoint request hoặc checkpoint của session
  - ghi audit payload gồm session/tour/checkpoint/model/result

Nếu không match:

- Ghi log/audit kết quả không đạt.
- Không tự đánh dấu nhầm học sinh.
- UI cho phép quét lại hoặc chuyển sang điểm danh thủ công.

## 6. Điểm danh offline trên mobile

### 6.1 Nguyên tắc

Offline mode chỉ được dùng khi thiết bị không có kết nối mạng.

Mobile dùng:

- `connectivity_plus` để nhận biết online/offline.
- `SharedPreferences` để cache tour, checkpoint, roster, face template và queue.
- `google_mlkit_face_detection` để phát hiện mặt.
- `onnxruntime` để tạo embedding 512 chiều từ ảnh đã align.
- Cosine similarity local để chọn học sinh phù hợp.

### 6.2 Chuẩn bị cache offline

Khi còn mạng:

1. Gọi `GET /api/v1/attendance/active-tours`.
2. Gọi `GET /api/v1/attendance/active-tours/{tourId}/checkpoints`.
3. Gọi `GET /api/v1/attendance/active-tours/{tourId}/students`.
4. Gọi `GET /api/v1/face/offline/active-tours/{tourId}/embeddings`.
5. Lưu cache vào SharedPreferences.

Endpoint offline template:

```http
GET /api/v1/face/offline/active-tours/{tourId}/embeddings
```

Response trả danh sách embedding đang active của học sinh trong tour để mobile so khớp offline.

### 6.3 Luồng điểm danh offline bằng mặt

```mermaid
flowchart TD
    A[Mobile mất mạng] --> B[Mở OfflineAttendancePage]
    B --> C[Chọn tour/checkpoint đã cache]
    C --> D[Mở session local nếu backend không gọi được]
    D --> E[ML Kit phát hiện mặt ổn định]
    E --> F[ONNX tạo embedding 512 chiều]
    F --> G[Cosine similarity với template cache]
    G --> H{Score >= 0.72?}
    H -- Có --> I[Lưu mark PRESENT vào queue local]
    H -- Không --> J[Báo không tìm thấy học sinh phù hợp]
    I --> K[Khi có mạng gọi /api/v1/offline/sync]
```

Queue local gồm:

- `attendanceSessionId`
- `rosterStudentId`
- `finalStatus`
- `recordedAt`
- `reason`
- `tourId`
- `checkpointId`
- `syncKey`

### 6.4 Đồng bộ offline

Endpoint:

```http
POST /api/v1/offline/sync
```

Backend xử lý:

- Nếu session vẫn `OPEN`, ghi record bằng `overrideRecord`.
- Nếu session đã đóng hoặc trạng thái không hợp lệ, trả conflict cho item đó.
- Kết quả sync được mobile dùng để xóa item đã `SYNCED` khỏi queue, giữ lại item conflict để xử lý.

## 7. Điểm danh thủ công và session

### 7.1 Session dùng như thế nào

Attendance session đại diện cho một lần điểm danh tại một checkpoint trong một tour đang hoạt động.

Luồng:

1. Tour guide chọn tour đang hoạt động.
2. Chọn checkpoint.
3. Mở session bằng `POST /api/v1/attendance/sessions/start`.
4. Chọn hình thức:
   - `FACE`: điểm danh bằng khuôn mặt.
   - `MANUAL`: điểm danh thủ công.
5. Backend tạo sẵn hoặc đảm bảo records cho roster của session.
6. Mobile hiển thị danh sách học sinh và trạng thái.
7. Có thể override thủ công từng học sinh.
8. Đóng session bằng `POST /api/v1/attendance/sessions/{sessionId}/close`.

Endpoint:

| Endpoint | Mục đích |
| --- | --- |
| `GET /api/v1/attendance/active-tours` | Tour đang active cho guide |
| `GET /api/v1/attendance/active-tours/{tourId}/students` | Roster học sinh |
| `GET /api/v1/attendance/active-tours/{tourId}/checkpoints` | Checkpoint |
| `POST /api/v1/attendance/sessions/start` | Mở session |
| `GET /api/v1/attendance/sessions/{sessionId}/results` | Xem kết quả |
| `PUT /api/v1/attendance/sessions/{sessionId}/records/{rosterStudentId}/override` | Cập nhật thủ công |
| `POST /api/v1/attendance/sessions/{sessionId}/close` | Đóng session |

### 7.2 UX hiện tại

Mobile offline attendance có 2 view:

- Danh sách học sinh: xem trạng thái và cập nhật thủ công.
- Scanner: chỉ mở khi mất mạng và chọn điểm danh khuôn mặt offline.

Khi thiết bị có mạng:

- Không dùng ONNX offline.
- Điểm danh mặt online đi qua màn `/face-attendance`.
- Điểm danh thủ công gọi backend trực tiếp.

Khi thiết bị mất mạng:

- Cho phép dùng ONNX local nếu đã có cache template.
- Thủ công lưu queue local.
- Khi có mạng, người dùng sync queue lên server.

## 8. Phân loại ảnh tour/media bằng InsightFace

### 8.1 Luồng upload media

Endpoint:

```http
POST /api/v1/media/uploads
```

Tham số:

- `tourId`
- `activityId`
- `checkpointId`
- `groupId`
- `caption`
- `file`

Luồng:

1. Upload file vào storage.
2. Tạo `document_metadata`.
3. Tạo `tour_media` với `document_metadata_id`.
4. Nếu là image, đặt `face_processing_status=PROCESSING`.
5. Gọi InsightFace `/recognize` để nhận diện học sinh trong ảnh.
6. Lưu kết quả vào `tour_media.face_matches` JSONB.
7. Media chờ duyệt hoặc được duyệt theo workflow.

Nếu Kafka bật:

- `MediaFaceProcessingConsumer` nghe event `MEDIA_UPLOADED`.
- Worker gọi `TourMediaService.processUploadedMediaFaces(mediaId)`.
- Nếu `media.insightface.inline-processing-fallback=true`, API vẫn xử lý inline sau upload/retry để tránh media kẹt `PROCESSING` khi consumer chưa chạy.

Nếu Kafka tắt:

- Service có thể xử lý trực tiếp sau upload/retry.

### 8.2 Schema media AI

```sql
tour_media(
  id,
  tour_id,
  activity_id,
  checkpoint_id,
  group_id,
  uploader_account_id,
  uploader_role,
  document_metadata_id,
  media_type,
  status,
  face_processing_status,
  face_processing_error,
  face_matches jsonb,
  created_at,
  updated_at
)
```

Trạng thái:

- `MediaStatus`: `PENDING_REVIEW`, `APPROVED`, `REJECTED`, `HIDDEN`, `DELETED`.
- `FaceProcessingStatus`: `NOT_REQUIRED`, `PROCESSING`, `COMPLETED`, `FAILED`.

### 8.3 Tìm ảnh theo học sinh

Timeline media hỗ trợ filter:

```http
GET /api/v1/media/tours/{tourId}?studentId=<uuid>
GET /api/v1/media/tours/{tourId}?studentName=<keyword>
```

Mobile media timeline có tìm kiếm theo tên học sinh. Khi người dùng nhập tên, mobile debounce và gọi API để lọc ảnh có `face_matches` chứa học sinh phù hợp.

Quyền truy cập:

- Phụ huynh chỉ xem media của con mình.
- Guide/Manager/Admin xem theo quyền media/tour.
- Media phải ở trạng thái được phép hiển thị.

## 9. Kafka event bus cho AI/media/search

### 9.1 Vai trò trong nhóm chức năng AI

Kafka không thay thế xử lý nghiệp vụ đồng bộ của API. Kafka được dùng để tách các tác vụ hậu xử lý và đồng bộ chỉ mục khỏi request chính:

- Media upload phát event để worker nhận diện khuôn mặt xử lý ảnh.
- Media moderation/face processing phát event để đồng bộ Elasticsearch/search.
- Face attendance/session phát attendance events phục vụ audit/quan sát vận hành.
- Parent-child linking/face search có thể phát Elasticsearch sync event để cập nhật chỉ mục tìm kiếm.
- Livestream/media notification phát notification event cho luồng thông báo.

Khi Kafka tắt, backend vẫn khởi động bằng `NoopKafkaEventPublisher`; các lời gọi publish không làm fail nghiệp vụ chính. Với media face processing, service có fallback xử lý inline để ảnh chờ duyệt không bị kẹt nếu worker Kafka chưa chạy.

### 9.2 Cấu hình Spring/Kafka

Cấu hình chính trong `application.yml`:

```yaml
spring:
  kafka:
    bootstrap-servers: ${KAFKA_BOOTSTRAP_SERVERS:localhost:9092}
    producer:
      key-serializer: org.apache.kafka.common.serialization.StringSerializer
      value-serializer: org.springframework.kafka.support.serializer.JsonSerializer
      acks: 1
      retries: 3
      properties:
        spring.json.add.type.headers: false
        max.block.ms: 3000
    consumer:
      group-id: ventourkid-api
      auto-offset-reset: earliest
      key-deserializer: org.apache.kafka.common.serialization.StringDeserializer
      value-deserializer: org.springframework.kafka.support.serializer.JsonDeserializer
      properties:
        spring.json.trusted.packages: "com.ventourkids.*"
        spring.json.value.default.type: com.ventourkids.integration.kafka.DomainEvent

ventourkids:
  kafka:
    enabled: ${KAFKA_ENABLED:false}
    topics:
      media-events: media.events
      attendance-events: attendance.events
      notification-events: notification.events
      audit-events: audit.events
      incident-events: incident.events
      operation-events: operation.events
      elasticsearch-sync-events: elasticsearch.sync.events
      parent-events: parent.events
      consent-events: consent.events
      tracking-events: tracking.telemetry.v1
```

Biến môi trường thường dùng:

- `KAFKA_ENABLED=true|false`
- `KAFKA_BOOTSTRAP_SERVERS=kafka:9092` khi chạy qua compose, hoặc `localhost:29092` nếu client ngoài container dùng listener host.

### 9.3 Topic và publisher

Class chính:

- `KafkaEventPublisher`: producer trung tâm, publish theo domain helper.
- `NoopKafkaEventPublisher`: no-op fallback khi `ventourkids.kafka.enabled=false`.
- `KafkaTopicConfig`: khai báo topic khi Kafka bật.
- `DomainEvent`: envelope JSON dùng chung.

Các topic liên quan trực tiếp hoặc gián tiếp đến AI/media:

| Topic | Producer helper | Consumer/luồng chính | Mục đích |
| --- | --- | --- | --- |
| `media.events` | `publishMediaEvent` | `MediaFaceProcessingConsumer` | Upload media, duyệt/reject/hide/delete, kết thúc face processing |
| `attendance.events` | `publishAttendanceEvent` | Consumer ngoài/observability nếu có | Session attendance, override record, face checked |
| `elasticsearch.sync.events` | `publishElasticsearchSyncEvent` | `ElasticsearchSyncConsumer` | Đồng bộ media/face/parent searchable index |
| `notification.events` | `publishNotificationEvent` | Notification workers nếu bật | Livestream started, thông báo liên quan media/tour |
| `parent.events` | `publishParentEvent` | Consumer ngoài/observability nếu có | Parent-child/trip link events |

Envelope event:

```json
{
  "eventId": "uuid",
  "eventType": "MEDIA_UPLOADED",
  "domain": "media",
  "occurredAt": "2026-07-29T00:00:00Z",
  "payload": {
    "mediaId": "uuid",
    "tourId": "uuid",
    "mediaType": "IMAGE",
    "status": "PENDING_REVIEW",
    "faceProcessingStatus": "PROCESSING",
    "detectedFaceCount": 0
  }
}
```

### 9.4 Media face processing qua Kafka

Luồng image media:

```mermaid
sequenceDiagram
    participant API as TourMediaService
    participant DB as Supabase
    participant K as Kafka media.events
    participant W as MediaFaceProcessingConsumer
    participant IF as InsightFace
    participant ES as Elasticsearch sync

    API->>DB: Lưu document_metadata + tour_media(PROCESSING)
    API->>K: MEDIA_UPLOADED(mediaId)
    K-->>W: consume MEDIA_UPLOADED
    W->>API: processUploadedMediaFaces(mediaId)
    API->>IF: /recognize image bytes
    IF-->>API: faces + student matches
    API->>DB: face_processing_status + face_matches
    API->>K: MEDIA_FACE_PROCESSED
    API->>ES: MEDIA_APPROVED sync nếu media đã approved
```

Event types của `MediaEventPayload`:

- `MEDIA_UPLOADED`
- `MEDIA_APPROVED`
- `MEDIA_REJECTED`
- `MEDIA_HIDDEN`
- `MEDIA_DELETED_BY_POLICY`
- `MEDIA_FACE_PROCESSED`

Fallback quan trọng:

- Nếu `KAFKA_ENABLED=false`, `NoopKafkaEventPublisher` bỏ qua event và service xử lý inline.
- Nếu `KAFKA_ENABLED=true` nhưng muốn tránh media chờ duyệt bị kẹt khi worker lỗi, giữ `media.insightface.inline-processing-fallback=true`.
- Nếu production muốn worker-only, có thể đặt `media.insightface.inline-processing-fallback=false` và phải giám sát consumer lag/stuck processing.

### 9.5 Elasticsearch sync event

Các luồng media/face/parent có thể gọi `publishElasticsearchSyncEvent`. `ElasticsearchSyncConsumer` nghe topic `elasticsearch.sync.events`, group `es-sync-group`, rồi gọi `ElasticsearchSyncService.handleSyncEvent(eventType, payload)`.

Các event thường gặp:

- `MEDIA_APPROVED`
- `MEDIA_REJECTED`
- `MEDIA_HIDDEN`
- `MEDIA_DELETED_BY_POLICY`
- Event sync từ face/parent service theo payload đã được làm sạch.

Nguyên tắc dữ liệu:

- Payload sync không được chứa raw face image, embedding vector đầy đủ, token, thông tin sức khỏe hoặc PII không cần thiết.
- Search index chỉ nhận dữ liệu đã được backend lọc theo trạng thái/quyền hiển thị.

### 9.6 Observability Kafka

Metric producer hiện có:

- `kafka.producer.topic.record.send.total{topic=...}`
- `kafka.producer.topic.record.error.total{topic=...}`

Metric/kiểm tra nên dùng thêm khi vận hành:

- Consumer lag theo topic/group, đặc biệt `media-face-processing-worker` và `es-sync-group`.
- Số media `face_processing_status=PROCESSING` quá lâu.
- Log `[Kafka] Failed to send ...` từ `KafkaEventPublisher`.
- Log lỗi trong `MediaFaceProcessingConsumer` hoặc `ElasticsearchSyncConsumer`.

### 9.7 Ranh giới triển khai

- AI Assistant RAG reindex hiện dùng Spring application event nội bộ (`AiKnowledgeReindexEvent`), chưa dùng Kafka.
- Kafka đang phục vụ domain events và hậu xử lý media/search; không dùng để gửi trực tiếp prompt, raw answer, embedding RAG hoặc dữ liệu sinh trắc học thô.
- Supabase vẫn là nguồn dữ liệu chính; Kafka chỉ là kênh event, không phải source of truth.

## 10. InsightFace service

Backend gọi InsightFace qua `HttpInsightFaceClient`.

Endpoint InsightFace nội bộ:

| Endpoint InsightFace | Mục đích |
| --- | --- |
| `POST {INSIGHTFACE_BASE_URL}/embed` | Trích embedding từ ảnh |
| `POST {INSIGHTFACE_BASE_URL}/recognize` | Nhận diện khuôn mặt trong ảnh theo tour/group |

Request dùng multipart field `image`.

Cấu hình:

```yaml
media:
  insightface:
    enabled: ${INSIGHTFACE_ENABLED:false}
    base-url: ${INSIGHTFACE_BASE_URL:}
    api-key: ${INSIGHTFACE_API_KEY:}
    match-threshold: ${INSIGHTFACE_MATCH_THRESHOLD:0.63}
    embedding-model-name: ${INSIGHTFACE_EMBEDDING_MODEL_NAME:InsightFace}
    embedding-model-version: ${INSIGHTFACE_MODEL_NAME:buffalo_l}
    embedding-dimension: ${INSIGHTFACE_EMBEDDING_DIMENSION:512}
    inline-processing-fallback: ${MEDIA_INSIGHTFACE_INLINE_PROCESSING_FALLBACK:true}
```

Lưu ý vận hành:

- Nếu `INSIGHTFACE_ENABLED=false` hoặc `base-url` rỗng, client trả response rỗng.
- Online attendance không được fallback sang ONNX backend.
- Ảnh upload từ camera được backend normalize trước khi gửi InsightFace để giảm lỗi orientation/format.
- Lỗi "không phát hiện khuôn mặt" thường đến từ ảnh bị crop sai, xoay sai, quá mờ, quá nhỏ hoặc InsightFace service không xử lý được file.

## 11. Mobile AI implementation

### 11.1 Package Flutter liên quan

```yaml
google_mlkit_face_detection: ^0.13.2
onnxruntime: ^1.4.1
camera: ^0.12.0+2
connectivity_plus: ^7.3.1
image: ^4.8.0
```

Asset:

```yaml
assets:
  - assets/models/insightface_mobile.onnx
```

### 11.2 MobileFaceEmbeddingService

Chức năng:

- `assessCameraImage`: phát hiện mặt từ camera stream bằng ML Kit.
- `assessImage`: phát hiện mặt từ file đã chụp.
- `normalizeJpegForUpload`: bake orientation, resize tối thiểu, encode JPEG.
- `createEmbedding`: detect mặt, align theo landmark ArcFace, chạy ONNX, L2 normalize embedding.

Yêu cầu model ONNX:

- Input: `[1, 3, 112, 112]`
- Chuẩn màu: RGB, NCHW float, normalize `(pixel - 127.5) / 127.5`
- Output: embedding 512 chiều

### 11.3 LiveFaceCapturePanel

Chức năng UX:

- Mở camera trước.
- Thử `ResolutionPreset.medium`, nếu lỗi surface combination thì hạ xuống `low`.
- Dùng stream image với format:
  - Android: `nv21`
  - iOS: `bgra8888`
- Scan theo interval để tránh lag.
- Cần đủ số frame ổn định trước khi chụp.
- Có fallback chụp file định kỳ nếu stream không dùng được.

## 12. Bảo mật và quyền

### 12.1 AI Assistant

- Admin mới được quản lý config, FAQ, chunk, tài liệu RAG.
- Câu hỏi người dùng được giới hạn độ dài.
- Không để LLM truy cập DB trực tiếp.
- Data tool chỉ trả facts đã lọc quyền.
- Audit query ghi metadata, không nên ghi full PII.

### 12.2 Face AI

- Enrollment và attendance gắn actor từ JWT.
- Offline templates chỉ cho `TOUR_GUIDE` tải theo active tour.
- Media timeline lọc quyền theo vai trò.
- UI điểm danh thành công không hiển thị ID học sinh hoặc match rate.
- Dữ liệu embedding là dữ liệu sinh trắc học, cần bảo vệ như dữ liệu nhạy cảm.

## 13. Observability

Metric hiện có trong backend:

- `ventourkids.media.face.processing.status`
- `ventourkids.media.face.processing.failed.recent`
- `ventourkids.media.face.processing.stuck`
- Histogram `ventourkids.face.processing`
- `kafka.producer.topic.record.send.total`
- `kafka.producer.topic.record.error.total`

Log quan trọng:

- InsightFace unavailable/failed.
- RAG index/reindex completed.
- Kafka send failure theo topic.
- Media face processing failed.
- Offline sync conflict.
- Attendance face match success/failure qua audit.

## 14. Hướng dẫn kiểm thử

### 14.1 Test RAG document metadata

1. Chạy backend với Supabase.
2. Đảm bảo schema có `V67__ai_knowledge_chunk_document_metadata.sql` hoặc để `AiKnowledgeSchemaCompatibilityRunner` tự bổ sung.
3. Upload markdown:

```http
POST /api/v1/admin/ai-chatbot/chunks/import-markdown
Content-Type: multipart/form-data
file=@faq.md
sourceRef=parent-faq
```

4. Kiểm tra:

```http
GET /api/v1/admin/ai-chatbot/documents
GET /api/v1/admin/ai-chatbot/chunks
```

Kỳ vọng:

- Document list trả `documentMetadataId`.
- Chunk import mới có `documentMetadataId`.

5. Reindex theo document:

```http
POST /api/v1/admin/ai-chatbot/reindex?documentMetadataId=<document_metadata_id>
```

6. Hỏi chatbot một câu nằm trong file vừa import.

### 14.2 Test enrollment 5 góc

1. Mở màn đăng ký khuôn mặt học sinh trên mobile.
2. Chụp đủ 5 góc: chính diện, phải, trái, lên, xuống.
3. Kiểm tra ML Kit tự báo mặt ổn định và tự chụp.
4. Submit multi-angle.
5. Kiểm tra backend trả thành công và `GET /api/v1/face/students/{studentId}/status` báo đã enroll.

### 14.3 Test điểm danh online

1. Thiết bị có mạng.
2. Mở session điểm danh trong tour active.
3. Chọn quét khuôn mặt online.
4. Đưa một học sinh đã enroll vào khung.
5. Mobile tự chụp và upload ảnh lên backend.
6. Backend gọi InsightFace.
7. Kỳ vọng:
   - UI hiển thị thông tin học sinh được điểm danh.
   - Không hiển thị ID học sinh hoặc match rate.
   - `GET /api/v1/attendance/sessions/{sessionId}/results` cập nhật `PRESENT`.

### 14.4 Test điểm danh offline

1. Khi còn mạng, tải roster và face templates cho tour.
2. Tắt mạng thiết bị.
3. Mở offline attendance.
4. Chọn tour/checkpoint đã cache.
5. Quét mặt.
6. Kỳ vọng mobile báo đang chạy ONNX trên máy và lưu queue local.
7. Bật mạng.
8. Gọi sync pending.
9. Kỳ vọng queue synced và backend có attendance record.

### 14.5 Test điểm danh thủ công

1. Mở session `MANUAL`.
2. Vào danh sách học sinh.
3. Cập nhật `PRESENT`, `ABSENT`, `LATE`.
4. Khi online, record cập nhật ngay lên backend.
5. Khi offline, record vào queue và sync sau.

### 14.6 Test media face classification

1. Upload ảnh tour có học sinh:

```http
POST /api/v1/media/uploads
```

2. Truyền đủ `tourId`, tùy chọn `activityId`, `checkpointId`, `groupId`.
3. Kiểm tra `tour_media.document_metadata_id`.
4. Kiểm tra `face_processing_status` chuyển `COMPLETED` hoặc `FAILED`.
5. Nếu có match, kiểm tra `tour_media.face_matches`.
6. Duyệt media.
7. Tìm trong timeline bằng `studentName`.

### 14.7 Test Kafka media/search events

1. Chạy backend với Supabase và Kafka bật:

```env
KAFKA_ENABLED=true
KAFKA_BOOTSTRAP_SERVERS=kafka:9092
```

2. Kiểm tra topic tồn tại hoặc được auto-create:

```bash
kafka-topics --bootstrap-server kafka:9092 --list
```

Kỳ vọng có tối thiểu:

- `media.events`
- `attendance.events`
- `elasticsearch.sync.events`
- `notification.events`
- `parent.events`

3. Upload ảnh bằng `POST /api/v1/media/uploads`.
4. Kiểm tra log producer có gửi `MEDIA_UPLOADED` vào `media.events`.
5. Kiểm tra `MediaFaceProcessingConsumer` nhận event và gọi `processUploadedMediaFaces(mediaId)`.
6. Kiểm tra DB:

```sql
SELECT id, face_processing_status, face_matches
FROM tour_media
ORDER BY created_at DESC
LIMIT 5;
```

7. Duyệt media, sau đó kiểm tra `elasticsearch.sync.events` nhận event `MEDIA_APPROVED`.
8. Nếu tắt worker hoặc Kafka lỗi, kiểm tra fallback:
   - `media.insightface.inline-processing-fallback=true` thì ảnh vẫn chuyển `COMPLETED` hoặc `FAILED`.
   - `media.insightface.inline-processing-fallback=false` thì cần giám sát media kẹt `PROCESSING`.

## 15. Checklist vận hành

Trước khi demo:

- `OPENAI_API_KEY` đã cấu hình nếu demo AI Assistant.
- `AI_VECTOR_STORE_MODE=pgvector` nếu muốn persist embedding trong Supabase.
- Supabase đã có extension pgvector và migration RAG/face cần thiết.
- Nếu demo Kafka/event processing: `KAFKA_ENABLED=true` và `KAFKA_BOOTSTRAP_SERVERS` trỏ đúng broker.
- Topic Kafka `media.events`, `attendance.events`, `elasticsearch.sync.events`, `notification.events`, `parent.events` đã tồn tại hoặc broker cho phép auto-create.
- Consumer `MediaFaceProcessingConsumer` và `ElasticsearchSyncConsumer` không có lag bất thường.
- `INSIGHTFACE_ENABLED=true`.
- `INSIGHTFACE_BASE_URL` trỏ đúng service.
- Mobile có asset `assets/models/insightface_mobile.onnx`.
- Học sinh trong tour đã có embedding active.
- Tour đang ở trạng thái active và có checkpoint.
- Thiết bị đã cấp quyền camera.

## 16. Rủi ro và hướng xử lý

| Rủi ro | Triệu chứng | Hướng xử lý |
| --- | --- | --- |
| ONNX mobile không tương thích InsightFace | Offline không match hoặc output không phải 512 chiều | Thay model `insightface_mobile.onnx` bằng model ArcFace/InsightFace-compatible đúng preprocessing |
| ML Kit detect được nhưng InsightFace không detect | Mobile tự chụp nhưng backend báo không có mặt | Kiểm tra ảnh upload đã normalize, mặt không bị crop, service InsightFace đọc được JPEG |
| Vector RAG stale | Chatbot trả lời theo nội dung cũ | Gọi reindex theo `documentId` hoặc full reindex |
| Kafka broker/consumer lỗi | Media chờ duyệt kẹt `PROCESSING`, Elasticsearch không cập nhật | Bật `media.insightface.inline-processing-fallback=true`, kiểm tra `media-face-processing-worker`, `es-sync-group`, producer error metric |
| Mất mạng giữa lúc điểm danh | Online request fail, UI lag hoặc không cập nhật | Chuyển sang offline/manual queue và sync sau |
| Dữ liệu media sai tour | FK hoặc search/filter sai | Kiểm tra `tour_media.tour_id` trỏ `operation_plans.id` |
| Lộ dữ liệu sinh trắc học | Embedding/template bị trả sai vai trò | Giữ endpoint offline templates chỉ cho `TOUR_GUIDE`, không hiển thị match rate/id trên UI |

## 17. File tham chiếu nhanh

### Backend AI Assistant

- `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/aiassistant`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/integration/openai`
- `05-Development/ventourkid-api/database/sql-reference/V67__ai_knowledge_chunk_document_metadata.sql`

### Backend Face/Attendance/Media

- `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/facevector`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/attendance`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/media`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/search`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/integration/kafka`

### Mobile

- `05-Development/ventourkid-mobile/lib/features/face_attendance`
- `05-Development/ventourkid-mobile/lib/features/attendance`
- `05-Development/ventourkid-mobile/lib/features/media`
- `05-Development/ventourkid-mobile/assets/models/insightface_mobile.onnx`
