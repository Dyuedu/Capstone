# KTBMS — Tài liệu Tổng hợp AI & Media

| Trường | Giá trị |
| --- | --- |
| **Mã tài liệu** | `KTBMS-AI-MEDIA-CONSOLIDATED` |
| **Phiên bản** | `1.0` |
| **Ngày tổng hợp** | `2026-08-10` |
| **Phạm vi** | AI Assistant (RAG), Face Recognition, Livestream, Trip Album Media |
| **Trạng thái** | Tổng hợp từ lịch sử git |
| **Tổng hợp từ** | `KTBMS-AI-EDS-001`, `KTBMS-AI-TDD-001`, `KTBMS-AI-TECHNICAL-DOCUMENTATION`, `KTBMS-FACE-MEDIA-SHARED-CORE`, `KTBMS-MEDIA-EDS-000`, `KTBMS-MEDIA-IMP-001` |

> **Mục đích:** Tài liệu này gộp chung tất cả nội dung liên quan đến **AI** (RAG chatbot, nhận diện khuôn mặt, điểm danh) và **Media** (Trip Album, Livestream, photo worker) từ nhiều commit git thành một tài liệu tham chiếu duy nhất.

---

## MỤC LỤC

1. [Kiến trúc tổng quan](#1-kiến-trúc-tổng-quan)
2. [AI Assistant (RAG Chatbot)](#2-ai-assistant-rag-chatbot)
3. [Nhận diện khuôn mặt (Face Recognition)](#3-nhận-diện-khuôn-mặt-face-recognition)
4. [Media — Trip Album (Ảnh chuyến đi)](#4-media--trip-album)
5. [Media — Livestream](#5-media--livestream)
6. [Kafka Event Bus (AI/Media/Search)](#6-kafka-event-bus)
7. [InsightFace Service](#7-insightface-service)
8. [Mobile AI Implementation (Flutter)](#8-mobile-ai-implementation-flutter)
9. [Bảo mật & Phân quyền](#9-bảo-mật--phân-quyền)
10. [Observability & Metrics](#10-observability--metrics)
11. [Hướng dẫn kiểm thử](#11-hướng-dẫn-kiểm-thử)
12. [Checklist vận hành](#12-checklist-vận-hành)
13. [Rủi ro & Hướng xử lý](#13-rủi-ro--hướng-xử-lý)
14. [File tham chiếu nhanh](#14-file-tham-chiếu-nhanh)

---

## 1. Kiến trúc tổng quan

```mermaid
flowchart LR
    Mobile[Flutter Mobile] --> API[VentourKids API]
    Web[VentourKids Web] --> API
    API --> Supabase[(Supabase PostgreSQL + pgvector)]
    API --> S3[(S3/Supabase Storage)]
    API --> OpenAI[OpenAI gpt-4o-mini / text-embedding-3-small]
    API --> InsightFace[InsightFace Service - buffalo_l 512-dim]
    API --> Kafka[(Kafka event bus)]
    API --> ES[(Elasticsearch)]
    Kafka --> ES
    Mobile --> MLKit[Google ML Kit - Face Detection]
    Mobile --> ONNX[ONNX Runtime - InsightFace Mobile]
    Mobile --> LiveKit[LiveKit SDK - Livestream publish]
    Web --> LiveKit2[LiveKit SDK - Livestream watch]
```

### Bản đồ module

| Nhóm chức năng | Backend | Mobile/Web | Dữ liệu chính |
| --- | --- | --- | --- |
| AI Assistant/RAG | `features.aiassistant`, `integration.openai` | `features/ai-assistant` | `ai_knowledge_chunk`, `ai_conversation`, `audit_logs` |
| Face enrollment | `features.facevector` | `features/face_attendance` | `face_embedding`, `document_metadata` |
| Online face attendance | `features.facevector`, `features.attendance` | `features/face_attendance` | `attendance_sessions`, `attendance_records` |
| Offline attendance | `features.attendance`, `features.facevector` | `features/attendance` | SharedPreferences cache, `attendance_records` |
| Trip Album media | `features.media`, `features.search` | `features/media` | `tour_media`, `tour_media.face_matches` |
| Livestream | `features.livestream` | `features/livestream` | `livestream_sessions`, S3 recordings |

---

## 2. AI Assistant (RAG Chatbot)

> **Nguồn:** `KTBMS-AI-EDS-001` (v1.16), `KTBMS-AI-TDD-001` (v1.16), `KTBMS-AI-TECHNICAL-DOCUMENTATION` (v1.0)

### 2.1 Công nghệ & Cấu hình

Backend dùng **LangChain4j** (không phải LangChain Python/JS).

- `OpenAiChatClient` → model `gpt-4o-mini`
- `OpenAiEmbeddingClient` → model `text-embedding-3-small`

```yaml
openai:
  api-key: ${OPENAI_API_KEY:}
  embedding-model: ${OPENAI_EMBEDDING_MODEL:text-embedding-3-small}
  chat-model: ${OPENAI_CHAT_MODEL:gpt-4o-mini}
  timeout-seconds: ${OPENAI_TIMEOUT_SECONDS:30}

ai:
  retrieval:
    top-k: ${AI_RETRIEVAL_TOP_K:5}
    similarity-threshold: ${AI_RETRIEVAL_SIMILARITY_THRESHOLD:0.38}
    faq-similarity-threshold: ${AI_FAQ_SIMILARITY_THRESHOLD:0.70}
  vector-store:
    mode: ${AI_VECTOR_STORE_MODE:auto}
    auto-threshold: ${AI_VECTOR_STORE_AUTO_THRESHOLD:500}
```

**Vector store routing:** `auto` → < 500 chunk dùng `InMemoryVectorStore`; ≥ 500 dùng `PgVectorStore` (`RoutingVectorStore` điều phối, JSON snapshot fallback).

### 2.2 Pipeline hỏi đáp

```
User gửi câu hỏi
  → AiQueryService
  → [disabled?] → trả disabled message
  → AiGuardrailService (chặn y tế/pháp lý)
  → [intent chào hỏi?] → trả welcomeMessage
  → [data tool phù hợp?] → query dữ liệu backend đã kiểm soát
  → [FAQ exact/semantic match?] → trả FAQ answer
  → RagRetrievalService embed câu hỏi → VectorStore search topK
  → [chunk đạt ngưỡng?]
      Không → FALLBACK_MESSAGE (grounded=false)
      Có → Build context → OpenAiChatClient generate/stream SSE
           → Trả câu trả lời (grounded=true)
```

**Các lớp xử lý chính:**

| Class | Vai trò |
| --- | --- |
| `AiQueryService` | Điều phối pipeline guardrail → intent → FAQ → data tool → RAG → LLM |
| `AiStreamService` | Streaming SSE + lịch sử hội thoại (10 turns gần nhất) |
| `RagRetrievalService` | Cosine search + role audience filter |
| `AiFaqService` | FAQ exact match và semantic embedding match |
| `AiChatRoleService` | Phân quyền/audience theo vai trò JWT |
| `AiGuardrailService` | Chặn câu hỏi ngoài phạm vi (y tế, pháp lý) |
| `AiChatQueryLogService` | Ghi audit query (metadata only) |
| `AiDataToolRouter` | Route câu hỏi cần dữ liệu live vào data tool whitelist |

### 2.3 Knowledge Base & Indexing

**Nguồn dữ liệu KB:**

| Nguồn | Bảng | Vai trò |
| --- | --- | --- |
| Classpath markdown | `ai_knowledge_chunk` (SEED) | Seed một lần khi bảng rỗng |
| Admin CRUD | `ai_knowledge_chunk` (ADMIN) | Thêm/sửa/xóa chunk qua UI |
| Upload markdown | `ai_knowledge_chunk` (IMPORT) | Import theo `source_ref` |
| FAQ entries | `ai_faq_entry` | Instant answer (exact + semantic) |

**Schema `ai_knowledge_chunk`:**

```sql
ai_knowledge_chunk(
  id UUID PRIMARY KEY,
  chunk_key       VARCHAR(64) UNIQUE,
  section         VARCHAR(120),
  audience        TEXT,                   -- JSON: ["guest","parent"]
  question        TEXT,
  answer          TEXT,
  enabled         BOOLEAN DEFAULT TRUE,
  placeholder     BOOLEAN DEFAULT FALSE,
  source_type     VARCHAR(32),           -- SEED | ADMIN | IMPORT
  source_ref      VARCHAR(64),
  document_metadata_id UUID,
  embedding       VECTOR(1536),
  embedding_model VARCHAR(64),
  embedding_content_hash VARCHAR(64)
)
```

**Luồng index:** Admin upload/CRUD → `AiKnowledgeChunkService` lưu DB → publish `AiKnowledgeReindexEvent` (AfterCommit) → `KnowledgeBaseIndexer` embed qua OpenAI → lưu embedding.

**Partial reindex:**

| Trigger | Scope | Hành vi |
| --- | --- | --- |
| POST/PUT chunk admin | CHUNK_KEY | Embed đúng 1 chunk_key |
| DELETE chunk | CHUNK_KEY | Xóa embedding/memory entry |
| Import markdown | SOURCE_REF | deleteBySourceRef → insert → embed chỉ source đó |
| POST .../reindex | FULL | Embed toàn bộ |

### 2.4 ADR — Quyết định kiến trúc AI

| ADR | Quyết định | Trạng thái |
| --- | --- | --- |
| ADR-AI-001 | RAG với InMemoryVectorStore ban đầu | Superseded → ADR-AI-012 |
| ADR-AI-002 | Semantic chunking: 1 Q&A = 1 chunk (parse `## Q:`) | Accepted |
| ADR-AI-003 | Anti-hallucination: threshold + strict prompt + fallback | Accepted |
| ADR-AI-004 | OpenAI embedding (`text-embedding-3-small`) & generation (`gpt-4o-mini`) | Accepted |
| ADR-AI-005 | Local embedding snapshot JSON cache | Accepted |
| ADR-AI-006 | Greeting intent, semantic FAQ, admin system prompt, RAG threshold 0.42 | Accepted |
| ADR-AI-007 | Guardrail domain nhạy cảm (y tế / pháp lý) — pattern-based | Accepted |
| ADR-AI-008 | Rate limit 30 req/min qua Redis, key `ai_query_account:{uuid}` | Accepted |
| ADR-AI-009 | Query audit log metadata only (domain=AI, không lưu full answer) | Accepted |
| ADR-AI-010 | KB chunks authoritative trong PostgreSQL | Accepted |
| ADR-AI-011 | Data tools whitelist — LLM nhận facts đã lọc, không tự query DB | Accepted |
| ADR-AI-012 | RoutingVectorStore: auto → memory (<500) hoặc pgvector (>=500) | Accepted |

### 2.5 API Endpoints AI

| Method | Path | Auth | Mô tả |
| --- | --- | --- | --- |
| GET | `/api/v1/ai/config` | Public | Lấy cấu hình chatbot |
| POST | `/api/v1/ai/query` | Public (rate-limited) | Hỏi đáp không streaming |
| POST | `/api/v1/ai/conversations` | Public | Tạo hội thoại |
| GET | `/api/v1/ai/conversations/{id}` | Public | Chi tiết hội thoại |
| POST | `/api/v1/ai/conversations/{id}/messages/stream` | Public | Chat streaming SSE |
| GET | `/api/v1/admin/ai-chatbot/config` | ADMIN | Lấy cấu hình admin |
| PUT | `/api/v1/admin/ai-chatbot/config` | ADMIN | Cập nhật cấu hình |
| GET | `/api/v1/admin/ai-chatbot/chunks` | ADMIN | Danh sách chunk |
| POST | `/api/v1/admin/ai-chatbot/chunks` | ADMIN | Tạo chunk thủ công |
| PUT | `/api/v1/admin/ai-chatbot/chunks/{id}` | ADMIN | Cập nhật chunk |
| DELETE | `/api/v1/admin/ai-chatbot/chunks/{id}` | ADMIN | Xóa chunk |
| POST | `/api/v1/admin/ai-chatbot/chunks/import-markdown` | ADMIN | Upload markdown vào RAG |
| GET | `/api/v1/admin/ai-chatbot/documents` | ADMIN | Danh sách tài liệu RAG |
| DELETE | `/api/v1/admin/ai-chatbot/documents/{id}` | ADMIN | Deactivate tài liệu + xóa chunk |
| POST | `/api/v1/admin/ai-chatbot/reindex` | ADMIN | Reindex (full / sourceRef / documentId) |

**Data tools (live DB reads):**

| Tool | Class | Mục đích |
| --- | --- | --- |
| Public tour count | `PublicTourCountDataTool` | Đếm tour/package public |
| Tour phụ huynh được gán | `ParentAssignedToursDataTool` | Dữ liệu tour của phụ huynh đang đăng nhập |
| Tổng quan yêu cầu tour trường | `SchoolTourRequestSummaryDataTool` | Tóm tắt theo role school representative |

### 2.6 Bảo mật & Guardrail AI

| Constraint | Mô tả |
| --- | --- |
| C1 | Chỉ trả lời từ retrieved context (BR-77) |
| C2 | Không hallucinate — fallback khi score thấp (BR-106) |
| C3 | Client chỉ gửi `question`, không gửi context (BR-99) |
| C10 | Guardrail chặn y tế/pháp lý trước RAG |
| C11 | Rate limit 30 req/min qua Redis |
| C12 | Audit log metadata, không lưu full answer (BR-89) |
| C13 | Role-aware context khi `AI_ROLE_BASED_CONTEXT=true` |
| C16 | Data tools chỉ whitelist; LLM không tự query DB |

**Error codes:**

| Code | HTTP | Trigger |
| --- | --- | --- |
| `VALIDATION_FAILED` | 400 | `question` blank hoặc > 500 chars |
| `AUTH_RATE_LIMITED` | 429 | Vượt `AI_RATE_LIMIT` trong cửa sổ Redis |
| `AI_SERVICE_UNAVAILABLE` | 503* | OpenAI error / not configured |
| `AI_KB_NOT_LOADED` | 503* | Startup indexing failed |
| `INTERNAL_ERROR` | 500 | Unhandled exception |

> *Kể từ commit "Enhance AI query services": `AI_SERVICE_UNAVAILABLE` và `AI_KB_NOT_LOADED` được coi là "recoverable" — pipeline fallback nhẹ nhàng (grounded=false) thay vì 503. Rate limit bỏ qua khi Redis down.

### 2.7 Test Cases AI (trạng thái)

| TC ID | Severity | Feature | Status |
| --- | --- | --- | --- |
| AI-TC-004 | CRITICAL | Fallback khi similarity dưới ngưỡng | 🟢 PASS |
| AI-TC-005a | HIGH | Greeting intent → welcomeMessage | 🟢 PASS |
| AI-TC-005b | HIGH | FAQ semantic paraphrase match | 🟢 PASS |
| AI-TC-009 | HIGH | Chatbot disabled → maintenance message | 🟢 PASS |
| AI-TC-010 | HIGH | Guardrail chặn câu hỏi y tế/pháp lý | 🟢 PASS |
| AI-TC-012 | MEDIUM | Query audit log metadata | 🟢 PASS |
| AI-TC-013 | HIGH | Seed chunks từ classpath khi bảng rỗng | 🟢 PASS |
| AI-TC-014 | HIGH | Admin tạo chunk → trigger reindex | 🟢 PASS |
| AI-TC-015 | HIGH | Load approved chunks từ DB | 🟢 PASS |
| AI-TC-016 | HIGH | Parse markdown Q&A cho seed/import | 🟢 PASS |
| AI-TC-017 | HIGH | Data tool `PublicTourCount` trước RAG | 🟢 PASS |
| AI-TC-001 | HIGH | Parse KB thành Q&A chunks | 🔴 Chưa viết |
| AI-TC-003 | HIGH | VectorStore cosine similarity ranking | 🔴 Chưa viết |
| AI-TC-006 | HIGH | Validation error blank question | 🔴 Chưa viết |

---

## 3. Nhận diện khuôn mặt (Face Recognition)

> **Nguồn:** `KTBMS-AI-TECHNICAL-DOCUMENTATION` §5-7, `KTBMS-FACE-MEDIA-SHARED-CORE`, `04-Implement/face-filter/`

### 3.1 Model & Ranh giới trách nhiệm

| Thành phần | Vai trò | Khi dùng |
| --- | --- | --- |
| **Google ML Kit Face Detection** | Phát hiện mặt, landmark, yaw/pitch/roll, tự chụp | Mobile enrollment, mobile scan |
| **InsightFace service** (`buffalo_l`) | Tạo embedding 512-dim và nhận diện online | Enrollment upload, attendance online, media |
| **ONNX Runtime mobile** | Tạo embedding offline trên thiết bị | Chỉ khi mất mạng |
| **Supabase pgvector** | Lưu và so khớp embedding (cosine `<=>`) | Online search/attendance |

```yaml
media:
  insightface:
    embedding-model-name: InsightFace
    embedding-model-version: buffalo_l
    embedding-dimension: 512
```

Mobile ONNX asset: `assets/models/insightface_mobile.onnx` (input `[1,3,112,112]`, output 512-dim)

### 3.2 Đăng ký khuôn mặt nhiều góc

Mobile dùng `LiveFaceCapturePanel` và `MobileFaceEmbeddingService`:
- Mở camera trước → ML Kit kiểm tra mặt, yaw/pitch/roll, chất lượng
- Tự chụp khi ổn định đủ frame
- **5 góc:** `center`, `right`, `left`, `up`, `down`
- Ảnh normalize JPEG trước khi upload

Backend endpoints đăng ký:

| Endpoint | Mục đích |
| --- | --- |
| `GET /api/v1/face/students/{studentId}/status` | Kiểm tra trạng thái enrollment |
| `POST /api/v1/face/enrollments` | Lưu embedding JSON do mobile tạo |
| `POST /api/v1/face/enrollments/image` | Upload 1 ảnh → backend gọi InsightFace |
| `POST /api/v1/face/enrollments/multi-angle` | Upload 1-5 ảnh → backend gọi InsightFace từng ảnh |
| `POST /api/v1/face/enrollments/multi-angle/update` | Chụp lại và thay active embedding |

### 3.3 Điểm danh online (InsightFace)

1. Mobile `FaceAttendancePage`: camera + ML Kit → upload ảnh
2. Backend gọi InsightFace embed/recognize
3. So sánh với `face_embedding` trong DB (pgvector cosine)
4. Match >= ngưỡng → upsert `attendance_records` (`final_status=PRESENT`)
5. UI hiển thị tên học sinh — **không** hiển thị ID hoặc match rate

**Ngưỡng:** mobile mặc định `0.72`, backend `INSIGHTFACE_MATCH_THRESHOLD=0.63`

Khi không match: ghi log/audit, UI cho phép quét lại hoặc điểm danh thủ công.

### 3.4 Điểm danh offline (ONNX Mobile)

**Chuẩn bị cache (khi còn mạng):**
1. `GET /api/v1/attendance/active-tours`
2. `GET /api/v1/attendance/active-tours/{tourId}/checkpoints`
3. `GET /api/v1/attendance/active-tours/{tourId}/students`
4. `GET /api/v1/face/offline/active-tours/{tourId}/embeddings`
5. Lưu vào SharedPreferences

**Luồng offline:**
```
Mobile mất mạng → Mở OfflineAttendancePage
  → Chọn tour/checkpoint đã cache
  → ML Kit phát hiện mặt → ONNX tạo embedding 512-dim
  → Cosine similarity với template cache
  → Score >= 0.72: lưu PRESENT vào queue local
  → Khi có mạng: POST /api/v1/offline/sync
```

**Queue item:** `attendanceSessionId`, `rosterStudentId`, `finalStatus`, `recordedAt`, `tourId`, `checkpointId`, `syncKey`

Backend sync: kiểm tra session còn OPEN → ghi record hoặc trả conflict.

### 3.5 Shared Face Core — Giao thức dùng chung

> **Nguyên tắc:** Face attendance và group-photo recognition phải dùng cùng biometric core — không tách 2 face database độc lập.

**Model contract:**
- Server: InsightFace ONNX `buffalo_l`, 512-dim
- Mobile: InsightFace-compatible ONNX (validate output space khớp server)
- `modelName=InsightFace`, `modelVersion=buffalo_l`

**Preprocessing chuẩn (áp dụng cả enrollment, attendance, media):**
1. Detect face + reject ảnh xấu theo quality policy
2. Align theo landmarks → model input shape
3. RGB normalization
4. Run InsightFace ONNX
5. L2-normalize output embedding

**Similarity bands:**

| Band | Ý nghĩa |
| --- | --- |
| `MATCHED` | confidence >= accepted threshold |
| `LOW_CONFIDENCE` | candidate có nhưng cần teacher/moderator review |
| `UNKNOWN` / `NOT_MATCHED` | không có candidate đáng tin |

**Bảng dữ liệu dùng chung:**

| Logical concept | Physical storage |
| --- | --- |
| Face Profile | `booking_roster_students` |
| Face Embedding | `face_embedding.roster_student_id → booking_roster_students.id` |
| Attendance audit | `attendance_records`, `face_attendance_match_log` |
| Media match | `media_face_matches` (JSONB trong `tour_media`) |
| Search sync | `elasticsearch_sync_outbox` |

> Không tạo lại `face_profile`, `face_sample` riêng. Dùng bảng hiện có.

### 3.6 API Endpoints Face

| Endpoint | Mục đích |
| --- | --- |
| `POST /api/v1/face/attendance/captures/image` | Online attendance từ ảnh camera |
| `POST /api/v1/face/attendance/captures` | Attendance từ embedding JSON |
| `POST /api/v1/face/search` | Tìm ứng viên gần nhất bằng embedding |
| `GET /api/v1/face/offline/active-tours/{tourId}/embeddings` | Template offline cho TOUR_GUIDE |
| `POST /api/v1/offline/sync` | Đồng bộ queue offline lên backend |

---

## 4. Media — Trip Album

> **Nguồn:** `KTBMS-MEDIA-EDS-000`, `KTBMS-MEDIA-IMP-002`, `KTBMS-MEDIA-IMP-004`, `KTBMS-FACE-MEDIA-SHARED-CORE`

### 4.1 Tổng quan

**Luồng nghiệp vụ:**
1. Field user (HDV, giáo viên, phụ huynh đi kèm) chụp/đăng ảnh
2. Ảnh → **PENDING_REVIEW**
3. Kiểm duyệt (duyệt / từ chối / ẩn)
4. Nhóm ảnh theo khuôn mặt học sinh (InsightFace)
5. Phụ huynh nhận thông báo `MEDIA_APPROVED` → xem timeline

> Ranh giới: chỉ ảnh (IMAGE). Nhận diện khuôn mặt dùng chung core với điểm danh.

### 4.2 Luồng upload & phân loại ảnh

**Endpoint:** `POST /api/v1/media/uploads`  
**Params:** `tourId`, `activityId`, `checkpointId`, `groupId`, `caption`, `file`

**Xử lý:**
1. Upload → S3 storage, tạo `document_metadata`
2. Tạo `tour_media` với `document_metadata_id`
3. image: đặt `face_processing_status=PROCESSING`
4. Gọi InsightFace `/recognize` → nhận diện học sinh
5. Lưu `tour_media.face_matches` JSONB
6. Media chờ duyệt

**Nếu Kafka bật:** `MediaFaceProcessingConsumer` nghe `MEDIA_UPLOADED` → gọi `TourMediaService.processUploadedMediaFaces(mediaId)`  
**Fallback:** `media.insightface.inline-processing-fallback=true` tránh media kẹt

### 4.3 Schema & Trạng thái media

```sql
tour_media(
  id, tour_id, activity_id, checkpoint_id, group_id,
  uploader_account_id, uploader_role,
  document_metadata_id,
  media_type,                   -- IMAGE | VIDEO
  status,                       -- MediaStatus
  face_processing_status,       -- FaceProcessingStatus
  face_processing_error,
  face_matches jsonb,           -- [{rosterStudentId, matchStatus, confidence}]
  created_at, updated_at
)
```

| Enum | Values |
| --- | --- |
| `MediaStatus` | `PENDING_REVIEW` / `APPROVED` / `REJECTED` / `HIDDEN` / `DELETED` |
| `FaceProcessingStatus` | `NOT_REQUIRED` / `PROCESSING` / `COMPLETED` / `FAILED` |

**Tìm ảnh theo học sinh:**
```http
GET /api/v1/media/tours/{tourId}?studentId=<uuid>
GET /api/v1/media/tours/{tourId}?studentName=<keyword>
```

### 4.4 Đối chiếu EDS ↔ Code

| Quy tắc | Code | Trạng thái | Ghi chú |
| --- | --- | --- | --- |
| BR-58 moderation trước hiển thị | `MediaStatus.PENDING_REVIEW` | ✅ Khớp | |
| BR-61 lưu ngoài (S3) | `S3MediaStorageService` | ✅ Khớp | |
| BR-65 audit hành động | `MediaAuditEvent` | ✅ Khớp | |
| BR-26 upload cần media authorization | Chưa thấy consent trong `MediaAccessPolicyService` | ⚠️ CẦN VERIFY | Legal GAP-46 |
| Nhóm ảnh cần đồng ý mục đích riêng | Face processing chạy, chưa scope consent | ⚠️ THIẾU | Legal GAP-47 |
| Phụ huynh chỉ xem ảnh con | `assertCanViewChildMedia(actorId, tourId, studentId)` | ⚠️ Cần verify parent-link | Legal GAP-48 |
| BR-68 retention cấu hình | Chưa thấy scheduler retention | ⚠️ THIẾU | Legal GAP-49 |
| BR-90/91 yêu cầu xóa của phụ huynh | Có hide/delete-by-policy, chưa review-request flow | ⚠️ Một phần | |

**Code map `features/media`:**

| Thành phần | Class |
| --- | --- |
| Entity | `TourMedia.java` |
| Status | `MediaStatus.java` |
| Face match | `MediaFaceMatch.java`, `FaceMatchStatus` |
| Face processing | `MediaFaceProcessingConsumer`, `HttpInsightFaceClient` |
| Access control | `MediaAccessPolicyService` |
| Storage | `S3MediaStorageService` |
| API | `TourMediaController` |

---

## 5. Media — Livestream

> **Nguồn:** `KTBMS-MEDIA-IMP-001` (v1.4), `KTBMS-MEDIA-IMP-003` (VOD), `KTBMS-MEDIA-OPPLAN-001`

### 5.1 Tổng quan

Tour Guide phát sóng trực tiếp qua Mobile App. Admin, TM, Parent, Teacher, Observer xem qua Web/Mobile. Video ghi tự động qua LiveKit Egress → Amazon S3. Hỗ trợ VOD replay.

**Package:** `com.ventourkids.features.livestream`  
**Status enum:** `PENDING | LIVE | ENDED | ERROR`

**Audience scope đa xe:** `audienceScope = VEHICLE | SELECTED_VEHICLES | TOUR`  
→ 1 tour có thể có nhiều session LIVE (mỗi xe 1 luồng)

> **Hiện trạng (2026-07-29):** Consent gate cho phụ huynh XEM đã bỏ. Quyền xem = staff override (`LIVESTREAM_MANAGE`) HOẶC parent-link ACTIVE + audience scope khớp (`TripFieldGrantService`).

**Phân quyền:** Kiểm tra ở `LivestreamAccessService` + SecurityConfig (không dùng `@PreAuthorize`).

### 5.2 ADR Livestream

| ADR | Quyết định |
| --- | --- |
| ADR-LIV-001 | Sử dụng **LiveKit** làm RTC provider |
| ADR-LIV-002 | Tự động ghi vào Amazon S3 qua **LiveKit Egress** (GDPR Art. 5.1(f)) |

### 5.3 API Endpoints Livestream

| Method | Path | Role | Mô tả |
| --- | --- | --- | --- |
| POST | `/api/v1/livestream/tours/{tourId}/start` | TOUR_GUIDE | Tạo/start LiveKit room + egress |
| POST | `/api/v1/livestream/sessions/{id}/stop` | TOUR_GUIDE | Stop egress, kết thúc room |
| GET | `/api/v1/livestream/tours/{tourId}/watch` | Parent/Staff | Xem live (LiveKit token) |
| GET | `/api/v1/livestream/tours/{tourId}/session` | Authenticated | Trạng thái session hiện tại |
| POST | `/api/v1/livestream/webhook` | Internal | LiveKit webhook |

### 5.4 VOD Replay

| Endpoint | Mô tả |
| --- | --- |
| `GET /api/v1/livestream/tours/{tourId}/replays` | Danh sách VOD của tour |
| `GET /api/v1/livestream/replays/recent` | VOD gần nhất |
| `GET /api/v1/livestream/sessions/{id}/replay-url` | Presigned URL S3 (hiệu lực 2h) |

---

## 6. Kafka Event Bus

> **Nguồn:** `KTBMS-AI-TECHNICAL-DOCUMENTATION` §9

### 6.1 Cấu hình

```yaml
ventourkids:
  kafka:
    enabled: ${KAFKA_ENABLED:false}
    topics:
      media-events: media.events
      attendance-events: attendance.events
      notification-events: notification.events
      elasticsearch-sync-events: elasticsearch.sync.events
      parent-events: parent.events
```

> Khi `KAFKA_ENABLED=false` → `NoopKafkaEventPublisher` bỏ qua event, nghiệp vụ không bị fail.

### 6.2 Topic & Events

| Topic | Consumer chính | Mục đích |
| --- | --- | --- |
| `media.events` | `MediaFaceProcessingConsumer` | Upload/duyệt/reject/hide/delete media, face processing |
| `attendance.events` | Observability | Session attendance, override, face checked |
| `elasticsearch.sync.events` | `ElasticsearchSyncConsumer` | Đồng bộ media/face/parent index |
| `notification.events` | Notification workers | Livestream started, thông báo media/tour |
| `parent.events` | Observability | Parent-child/trip link events |

**Event names chuẩn:**

| Flow | Topic | EventType |
| --- | --- | --- |
| Media upload created | `media.events` | `MEDIA_UPLOADED` |
| Media face processing done | `media.events` | `MEDIA_FACE_PROCESSED` |
| Media approved | `media.events` | `MEDIA_APPROVED` |
| Media hidden/deleted | `media.events` | `MEDIA_HIDDEN`, `MEDIA_DELETED_BY_POLICY` |
| Attendance face checked | `attendance.events` | `FACE_CHECKED` |
| Attendance session closed | `attendance.events` | `ATTENDANCE_SESSION_CLOSED` |

**Envelope event:**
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
    "faceProcessingStatus": "PROCESSING"
  }
}
```

### 6.3 Media face processing qua Kafka

```
TourMediaService:
  → Lưu document_metadata + tour_media(PROCESSING)
  → Publish MEDIA_UPLOADED(mediaId)
MediaFaceProcessingConsumer:
  → consume MEDIA_UPLOADED
  → processUploadedMediaFaces(mediaId)
  → InsightFace /recognize
  → Cập nhật face_processing_status + face_matches
  → Publish MEDIA_FACE_PROCESSED
  → ES sync nếu media đã approved
```

**Fallback:** `media.insightface.inline-processing-fallback=true` → API xử lý inline nếu consumer chưa chạy.

> **Ranh giới:** AI RAG reindex dùng Spring `AiKnowledgeReindexEvent` nội bộ (chưa dùng Kafka). Kafka **không** gửi prompt, raw answer, embedding RAG, biometric thô.

---

## 7. InsightFace Service

Backend gọi qua `HttpInsightFaceClient`.

```yaml
media:
  insightface:
    enabled: ${INSIGHTFACE_ENABLED:false}
    base-url: ${INSIGHTFACE_BASE_URL:}
    api-key: ${INSIGHTFACE_API_KEY:}
    match-threshold: ${INSIGHTFACE_MATCH_THRESHOLD:0.63}
    embedding-model-name: InsightFace
    embedding-model-version: buffalo_l
    embedding-dimension: 512
    inline-processing-fallback: ${MEDIA_INSIGHTFACE_INLINE_PROCESSING_FALLBACK:true}
```

| Endpoint InsightFace | Mục đích |
| --- | --- |
| `POST {base-url}/embed` | Trích embedding từ ảnh (multipart `image`) |
| `POST {base-url}/recognize` | Nhận diện khuôn mặt trong ảnh theo tour/group |

**Lưu ý:**
- `INSIGHTFACE_ENABLED=false` → client trả response rỗng
- Online attendance không fallback sang ONNX backend
- Ảnh upload được normalize trước khi gửi

---

## 8. Mobile AI Implementation (Flutter)

### 8.1 Package Flutter

```yaml
dependencies:
  google_mlkit_face_detection: ^0.13.2
  onnxruntime: ^1.4.1
  camera: ^0.12.0+2
  connectivity_plus: ^7.3.1
  image: ^4.8.0

assets:
  - assets/models/insightface_mobile.onnx
```

### 8.2 MobileFaceEmbeddingService

| Method | Vai trò |
| --- | --- |
| `assessCameraImage` | Phát hiện mặt từ camera stream (ML Kit) |
| `assessImage` | Phát hiện mặt từ file |
| `normalizeJpegForUpload` | Bake orientation, resize, encode JPEG |
| `createEmbedding` | Detect → align ArcFace landmark → ONNX → L2 normalize |

**Yêu cầu ONNX:** Input `[1, 3, 112, 112]`, RGB NCHW float normalize `(pixel-127.5)/127.5`, output 512-dim.

### 8.3 LiveFaceCapturePanel

- Camera: `ResolutionPreset.medium` → fallback `low`
- Stream: Android `nv21`, iOS `bgra8888`
- Scan theo interval → đủ frame ổn định mới chụp

---

## 9. Bảo mật & Phân quyền

### AI Assistant

| Rule | Mô tả |
| --- | --- |
| Admin only | Quản lý config/FAQ/chunk/RAG |
| Input validation | question 1-500 chars |
| No direct DB | LLM chỉ nhận facts đã lọc từ data tool |
| Audit | Metadata only, không ghi full PII |
| Rate limit | 30 req/min Redis; bỏ qua khi Redis down |

### Face AI

| Rule | Mô tả |
| --- | --- |
| RBAC | Enrollment/attendance gắn actor JWT (`AttendanceSecurityExpressions`) |
| Offline templates | Chỉ `TOUR_GUIDE` tải theo active tour |
| Media timeline | Lọc quyền theo vai trò |
| UI | Không hiển thị ID học sinh hoặc match rate |
| Biometric | Bảo vệ như dữ liệu nhạy cảm |

### Media Authorization

| Hành động | TOUR_GUIDE | TEACHER | PARENT (đi kèm) | PARENT (ở nhà) | ADMIN/TM |
| --- | --- | --- | --- | --- | --- |
| Upload ảnh | YES | YES | YES | NO | YES |
| Xem review queue | YES | YES | NO | NO | YES |
| Kiểm duyệt | NO | YES | NO | NO | YES |
| Xem timeline ảnh con | NO | YES | NO | YES | YES |
| Ẩn/Xóa media | NO | NO | NO | NO | YES |

---

## 10. Observability & Metrics

| Metric | Mô tả |
| --- | --- |
| `ventourkids.media.face.processing.status` | Trạng thái face processing |
| `ventourkids.media.face.processing.failed.recent` | Processing thất bại gần đây |
| `ventourkids.media.face.processing.stuck` | Media kẹt PROCESSING |
| `ventourkids.face.processing` (histogram) | Thời gian xử lý |
| `kafka.producer.topic.record.send.total` | Số record gửi Kafka |
| `kafka.producer.topic.record.error.total` | Lỗi gửi Kafka |

**Log quan trọng:**
- InsightFace unavailable/failed
- RAG index/reindex completed
- Kafka send failure theo topic
- Media face processing failed
- Offline sync conflict
- Consumer lag `media-face-processing-worker`, `es-sync-group`

---

## 11. Hướng dẫn kiểm thử

### 11.1 Test RAG & AI Chatbot

```bash
# Kiểm tra KB đã index
curl http://localhost:8080/actuator/health

# Test hỏi đáp
curl -X POST http://localhost:8080/api/v1/ai/query \
  -H "Content-Type: application/json" \
  -d '{"question":"VentourKids là gì?"}'

# Test fallback (ngoài KB)
curl -X POST http://localhost:8080/api/v1/ai/query \
  -H "Content-Type: application/json" \
  -d '{"question":"What is the stock price of Apple?"}'
# Kỳ vọng: grounded=false, fallback message
```

**Test import markdown:**
```http
POST /api/v1/admin/ai-chatbot/chunks/import-markdown
Content-Type: multipart/form-data
file=@faq.md
sourceRef=parent-faq
```

Verify: `GET /api/v1/admin/ai-chatbot/documents` và `GET /api/v1/admin/ai-chatbot/chunks`

### 11.2 Test enrollment 5 góc

1. Mở màn đăng ký khuôn mặt trên mobile
2. Chụp đủ 5 góc: center, right, left, up, down
3. ML Kit tự chụp khi ổn định
4. Submit multi-angle
5. Verify `GET /api/v1/face/students/{studentId}/status` → enrolled

### 11.3 Test điểm danh online

1. Thiết bị có mạng → mở session trong tour active
2. Quét khuôn mặt online → mobile tự chụp + upload
3. Backend gọi InsightFace → so khớp
4. **Kỳ vọng:** UI hiển thị tên học sinh (không ID/match rate); session results cập nhật PRESENT

### 11.4 Test điểm danh offline

1. Tải roster + face templates khi còn mạng
2. Tắt mạng → quét mặt (ONNX local) → lưu queue
3. Bật mạng → sync
4. **Kỳ vọng:** queue synced, attendance record trên backend

### 11.5 Test media face classification

```http
POST /api/v1/media/uploads
```

Kiểm tra `face_processing_status` → COMPLETED và `face_matches`. Duyệt media → tìm trong timeline bằng `studentName`.

### 11.6 Test Kafka

```bash
KAFKA_ENABLED=true
KAFKA_BOOTSTRAP_SERVERS=kafka:9092
kafka-topics --bootstrap-server kafka:9092 --list
# Cần có: media.events, attendance.events, elasticsearch.sync.events
```

Upload ảnh → kiểm tra log `MEDIA_UPLOADED` → verify `MediaFaceProcessingConsumer` xử lý → DB cập nhật.

---

## 12. Checklist vận hành

Trước khi demo:

- [ ] `OPENAI_API_KEY` đã cấu hình (demo AI Assistant)
- [ ] `AI_VECTOR_STORE_MODE=pgvector` nếu persist embedding Supabase
- [ ] Supabase có pgvector extension + migration RAG/face
- [ ] `INSIGHTFACE_ENABLED=true` + `INSIGHTFACE_BASE_URL` đúng
- [ ] Mobile có `assets/models/insightface_mobile.onnx`
- [ ] Học sinh có embedding active trong tour
- [ ] Tour active với checkpoint
- [ ] Thiết bị cấp quyền camera
- [ ] Kafka: `KAFKA_ENABLED=true`, `KAFKA_BOOTSTRAP_SERVERS` đúng
- [ ] Kafka topics tồn tại hoặc auto-create
- [ ] Consumer không có lag bất thường
- [ ] Livestream: LiveKit server + Egress đã cấu hình

---

## 13. Rủi ro & Hướng xử lý

| Rủi ro | Triệu chứng | Hướng xử lý |
| --- | --- | --- |
| ONNX mobile không tương thích InsightFace | Offline không match / output != 512-dim | Thay model ArcFace/InsightFace-compatible đúng preprocessing |
| ML Kit detect được, InsightFace không detect | Backend báo không có mặt | Kiểm tra normalize ảnh, không crop mặt, service đọc được JPEG |
| Vector RAG stale | Chatbot trả lời theo nội dung cũ | Reindex theo documentId hoặc full reindex |
| Kafka broker/consumer lỗi | Media kẹt PROCESSING, Elasticsearch không cập nhật | Bật inline-processing-fallback=true, kiểm tra consumer lag |
| Mất mạng giữa điểm danh | Online request fail | Chuyển offline/manual queue, sync sau |
| Lộ biometric data | Embedding/template trả sai role | Endpoint offline chỉ cho TOUR_GUIDE; không hiển thị match rate trên UI |
| OpenAI error rate cao | Chatbot fallback liên tục | Tăng similarity threshold, kiểm tra quota, disable tạm |
| Kafka send fail | Log "[Kafka] Failed to send" | Kiểm tra kafka.producer.record.error metric, kết nối broker |
| Media sai tour | FK/filter sai | Kiểm tra `tour_media.tour_id` trỏ đúng `operation_plans.id` |

---

## 14. File tham chiếu nhanh

### Backend AI Assistant

| Mô tả | Path |
| --- | --- |
| Feature package | `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/aiassistant` |
| OpenAI integration | `05-Development/ventourkid-api/src/main/java/com/ventourkids/integration/openai` |
| Knowledge base | `05-Development/ventourkid-api/src/main/resources/ai/VentourKids_AI_Knowledge_Base.md` |
| DB migration RAG | `05-Development/ventourkid-api/database/sql-reference/V67__ai_knowledge_chunk_document_metadata.sql` |
| EDS chi tiết | `04-Implement/aiassistant/KTBMS-AI-EDS-001_rag_assistant.md` |
| TDD spec | `04-Implement/aiassistant/KTBMS-AI-TDD-001_rag_assistant.md` |
| Technical doc | `04-Implement/KTBMS-AI-TECHNICAL-DOCUMENTATION.md` |

### Backend Face/Attendance/Media/Livestream

| Mô tả | Path |
| --- | --- |
| Face vector | `features/facevector` |
| Attendance | `features/attendance` |
| Media | `features/media` |
| Search (ES) | `features/search` |
| Kafka | `integration/kafka` |
| Livestream | `features/livestream` |

### Mobile (Flutter)

| Mô tả | Path |
| --- | --- |
| Face attendance | `lib/features/face_attendance` |
| Attendance | `lib/features/attendance` |
| Media | `lib/features/media` |
| AI Assistant | `lib/features/ai_assistant` |
| ONNX model | `assets/models/insightface_mobile.onnx` |

### Tài liệu chi tiết

| Mô tả | Path |
| --- | --- |
| Shared face core | `04-Implement/face-filter/KTBMS-FACE-MEDIA-SHARED-CORE.md` |
| Face vector DB | `04-Implement/face-filter/KTBMS-FACE-IMP-001_Face_Vector_Database_Changes.md` |
| Face attendance flow | `04-Implement/face-filter/KTBMS-FACE-IMP-003_Face_Attendance_Flow.md` |
| Image search ES | `04-Implement/face-filter/KTBMS-FACE-IMP-004_Image_Search_Elasticsearch.md` |
| Media overview | `04-Implement/media/KTBMS-MEDIA-EDS-000_Overview.md` |
| Trip photo upload | `04-Implement/media/KTBMS-MEDIA-IMP-002_Trip_Photo_Upload_Workflow.md` |
| Photo album worker | `04-Implement/media/KTBMS-MEDIA-IMP-004_Photo_Album_Worker_Plan.md` |
| Livestream EDS | `04-Implement/livestream/KTBMS-MEDIA-IMP-001_Media_LiveStream_Workflow.md` |
| VOD replay EDS | `04-Implement/livestream/KTBMS-MEDIA-IMP-003_Livestream_VOD_Replay_EDS.md` |
| Livestream multi-vehicle | `04-Implement/livestream/KTBMS-MEDIA-OPPLAN-001_Livestream_Multi_Vehicle_Audience.md` |
| Livestream TDD | `04-Implement/livestream/KTBMS-MEDIA-TDD-001_Media_LiveStream_Test_Plan.md` |
| VOD TDD | `04-Implement/livestream/KTBMS-MEDIA-TDD-002_Livestream_VOD_Replay_Test_Spec.md` |

---

*Tài liệu tổng hợp từ lịch sử git commit ngày 2026-08-10 bởi Antigravity.*  
*Cập nhật: merge nội dung mới từ các file nguồn vào tài liệu này.*
