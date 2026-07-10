# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0
# VTK-AI-EDS-001 — AI Assistant RAG Query Module

| Field | Value |
|-------|-------|
| **Document ID** | `VTK-AI-EDS-001` |
| **Version** | `1.8` |
| **Date** | `2026-07-10` |
| **Status** | `Draft` |
| **Document Owner** | `AI Assistant Module Team` |
| **Author** | `Cursor Agent — Technical Assistant` |
| **Reviewed by** | `[ ] Tech Lead — Pending` |
| **DPO Sign-off** | `[ ] Pending` |
| **Approved by** | `[ ] Principal Architect — Pending` |
| **Last Review** | `2026-07-08` |
| **Based on EDS** | `v2.0` |

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-07-10 | Cursor Agent | v1.8 — RAG hai tầng (llm-floor 0.18), intent POLITE, conversational LLM, FAQ threshold 0.70 |
| 2026-07-10 | Cursor Agent | v1.7 — SSE streaming, conversation/message DB (`ai_conversation`, `ai_message`), multi-turn history |
| 2026-07-10 | Cursor Agent | v1.6 — Guardrail y tế/pháp lý, rate limit Redis, audit log `ai_chat_query_log`, sessionStorage frontend, checklist align skill `create-chatbot` |
| 2026-07-09 | Cursor Agent | v1.5 — Greeting intent, semantic FAQ matching, lower RAG threshold (0.42), admin-configurable system prompt |
| 2026-07-08 | Cursor Agent | v1.4 — Admin chatbot management page (welcome/disclaimer/fallback/suggestions/FAQ/knowledge upload) |
| 2026-07-08 | Cursor Agent | v1.3 — Admin chatbot policies, Vietnamese-first responses, hidden source references on web, shared context for guest/user |
| 2026-06-29 | Cursor Agent | v1.2 — Module 8 Web UI (`ventourkid-web` chat screen, public + dashboard routes) |
| 2026-06-29 | Cursor Agent | v1.1 — OpenAI thay Gemini; embedding snapshot cache; UC-AI-03 response boundary |
| 2026-06-29 | Cursor Agent | Tạo tài liệu lần đầu — RAG AI Assistant |

---

## 1. Tổng quan Module

> Module AI Assistant (RAG) cho phép Guest và User đặt câu hỏi về nền tảng VentourKids. Hệ thống chỉ trả lời dựa trên knowledge base đã được phê duyệt, không truy cập dữ liệu học sinh/PII và không hallucinate.

| Field | Value |
|-------|-------|
| **Module Name** | `AI Assistant — RAG Query` |
| **Bounded Context** | `features.aiassistant` |
| **Data Classification** | `Public` / `Internal` |
| **Compliance Scope** | `BR-66`, `BR-77`, `BR-78`, `BR-89`, `BR-99`, `BR-106` |
| **Upstream Dependencies** | `VentourKids_AI_Knowledge_Base.md`, `OpenAI API` |
| **Downstream Consumers** | `ventourkid-web` (AI Assistant Screen), `ventourkid-mobile` |

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Requirement ID | Loại | Mô tả yêu cầu | Thành phần Code | Compliance Target | ADR liên quan |
|----------------|------|---------------|-----------------|-------------------|---------------|
| UC-AI-01 | User Story | Ask AI Assistant | `AiQueryController`, `AiQueryService` | Approved context only | ADR-AI-001 |
| UC-AI-02 | User Story | Build Authorized AI Context | `RagContextBuilder`, `KnowledgeChunkingService` | BR-77 | ADR-AI-002 |
| UC-AI-03 | User Story | Show AI Answer Source Boundary | `AiQueryResponse.grounded`, fallback guidance message | BR-106 | ADR-AI-003 |
| BR-66 | Business Rule | Minimum data to external service | `OpenAiChatClient` — chỉ gửi question + retrieved chunks | Data minimization | ADR-AI-001 |
| BR-77 | Business Rule | Backend assembles context | `RagRetrievalService` | No client-trusted context | ADR-AI-002 |
| BR-78 | Business Rule | AI cannot override official policy | System prompt constraints | Support info only | ADR-AI-003 |
| BR-89 | Business Rule | Audit metadata | `AiChatQueryLogService`, bảng `ai_chat_query_log` | Không lưu full answer | ADR-AI-009 |
| BR-99 | Business Rule | Client context untrusted | Chỉ nhận `question` từ client | Input validation | ADR-AI-002 |
| BR-106 | Business Rule | Source boundary / fallback | `AiConstants.FALLBACK_MESSAGE`, `AiConstants.UNGROUNDED_GUIDANCE` | User guidance | ADR-AI-003 |
| Epic 03 | Epic | AI Q&A with answer boundary | Toàn module | Approved sources only | — |

---

## 3. Architecture Decision Records (ADR)

### ADR-AI-001 — RAG với Local In-Memory Vector Store

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead` |
| **Date** | `2026-06-29` |

#### Bối cảnh (Context)
Knowledge base hiện tại là FAQ markdown (~28 câu hỏi thực + placeholder). Cần retrieval chính xác, triển khai đơn giản, không phụ thuộc vector DB bên ngoài.

#### Các phương án đã xem xét

| Phương án | Mô tả | Ưu điểm | Nhược điểm |
|-----------|-------|---------|------------|
| A | In-memory vector store + cosine similarity | Đơn giản, nhanh, phù hợp quy mô FAQ | Không scale cho corpus lớn |
| B | PostgreSQL pgvector | Tích hợp DB hiện có | Over-engineering cho phase 1 |
| C | Pinecone / external vector DB | Managed scale | Thêm dependency, chi phí |

#### Quyết định (Decision)
Chọn **Phương án A**: index embeddings vào `InMemoryVectorStore` khi startup; persist snapshot JSON tùy chọn.

#### Hệ quả (Consequences)
**Tích cực:** Triển khai nhanh, test dễ, phù hợp FAQ.
**Tiêu cực:** Re-index khi restart; cần migrate sang pgvector nếu KB > 10k chunks.

---

### ADR-AI-002 — Semantic Chunking: 1 Q&A = 1 Chunk

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead` |
| **Date** | `2026-06-29` |

#### Quyết định (Decision)
Parse markdown theo pattern `## Q:` / `## Qn:`; mỗi cặp Q&A là một chunk. Loại trừ Extended FAQ placeholder (`is_placeholder=true`). Thêm section/audience prefix vào nội dung embed.

---

### ADR-AI-003 — Anti-Hallucination: Threshold + Strict Prompt + Fallback

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead` |
| **Date** | `2026-06-29` |

#### Quyết định (Decision)
1. Nếu `topScore < similarityThreshold` → trả fallback, **không** gọi LLM.
2. System prompt bắt buộc chỉ dùng retrieved context.
3. Fallback mặc định: `Xin lỗi, tôi chưa tìm thấy thông tin này trong kho tri thức VentourKids.` (admin override qua `fallbackMessage`).

---

### ADR-AI-006 — Greeting Intent, Semantic FAQ và System Prompt Admin

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead` |
| **Date** | `2026-07-09` |

#### Bối cảnh (Context)
FAQ exact match và RAG threshold `0.55` khiến câu hỏi paraphrase hoặc chào hỏi (`xin chào`) thường rơi vào fallback mà không gọi LLM.

#### Quyết định (Decision)
1. **Greeting intent:** `AiChatIntentService` nhận diện lời chào ngắn (VI/EN) → trả `welcomeMessage` từ `ai_chatbot_config`.
2. **Semantic FAQ:** sau exact match, embed câu hỏi user và so cosine với FAQ embeddings; ngưỡng `faq-similarity-threshold` mặc định `0.78`.
3. **RAG threshold:** hạ `similarity-threshold` mặc định từ `0.55` → `0.42`.
4. **System prompt admin:** cột `system_prompt` trong `ai_chatbot_config`; backend append ràng buộc bắt buộc.

---

### ADR-AI-007 — Guardrail Domain Nhạy Cảm (Y tế / Pháp lý)

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead` |
| **Date** | `2026-07-10` |

#### Quyết định (Decision)
`AiGuardrailService` chặn câu hỏi chứa pattern chẩn đoán/điều trị y tế hoặc tư vấn pháp lý (sau normalize bỏ dấu). Trả `GUARDRAIL_MESSAGE` cố định, không gọi RAG/LLM.

#### Hệ quả (Consequences)
**Tích cực:** Giảm rủi ro compliance, align skill `create-chatbot`.
**Tiêu cực:** Pattern-based; có thể false positive/negative — mở rộng bằng admin policy sau.

---

### ADR-AI-008 — Rate Limit AI Query qua Redis

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead` |
| **Date** | `2026-07-10` |

#### Quyết định (Decision)
Tái sử dụng `RateLimitService` (Redis) với key `ai_query_account:{uuid}` hoặc `ai_query_ip:{ip}`. Mặc định `AI_RATE_LIMIT=30` / `AI_RATE_LIMIT_WINDOW_SECONDS=60`. Vượt ngưỡng → HTTP 429 `AUTH_RATE_LIMITED`.

---

### ADR-AI-009 — Query Audit Log (Metadata Only)

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead` |
| **Date** | `2026-07-10` |

#### Quyết định (Decision)
Bảng `ai_chat_query_log` (Flyway `V23`) lưu: `account_id`, `client_ip`, `question_preview` (≤200 ký tự), `response_type`, `grounded`, `latency_ms`, `created_at`. **Không** lưu full answer hoặc PII học sinh.

#### Hệ quả (Consequences)
**Tích cực:** Đáp ứng BR-89, hỗ trợ vận hành/debug.
**Tiêu cực:** Không thay thế conversation history đầy đủ (xem Phase 2).

---

### ADR-AI-004 — OpenAI cho Embedding và Generation

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead` |
| **Date** | `2026-06-29` |

#### Quyết định (Decision)
Dùng OpenAI REST API (`text-embedding-3-small`, `gpt-4o-mini`) qua `integration.openai` package, pattern `RestClient` giống `GatewaySmsClient`.

---

### ADR-AI-005 — Local Embedding Snapshot Cache

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead` |
| **Date** | `2026-06-29` |

#### Bối cảnh (Context)
Mỗi lần restart API gọi OpenAI embed ~27 chunk, tốn quota và chậm. User đã gặp `insufficient_quota` khi index.

#### Quyết định (Decision)
Lưu snapshot JSON tại `./data/ai-knowledge-vectors.json` với `contentHash` + `embeddingModel`. Nếu KB không đổi → load cache, bỏ qua embed API.

#### Hệ quả (Consequences)
**Tích cực:** Restart nhanh, tiết kiệm quota.
**Tiêu cực:** File local cần invalidate khi đổi KB hoặc embedding model; file được gitignore.

---

## 4. Non-Functional Requirements & SLA

### 4.1. Performance & Availability

| Category | Requirement | Target SLA | Measurement Method |
|----------|-------------|------------|---------------------|
| Latency | `POST /api/v1/ai/query` (p99) | `< 3000ms` | APM (OpenAI network bound) |
| Availability | API uptime | `99.5%` | Health check |

### 4.2. Security

| Category | Requirement | Target | Verification Method |
|----------|-------------|--------|---------------------|
| Access control | Public endpoint (Guest + User) | `permitAll` | SecurityConfig |
| Data minimization | Không gửi PII tới OpenAI | 100% | Code review + prompt audit |
| Input validation | `question` 1–500 chars | Bean Validation | Unit test |

---

## 5. Static Modeling (Mô hình Tĩnh)

### 5.1. Class Diagram (PlantUML)

```plantuml
@startuml AiAssistant_ClassDiagram
skinparam classAttributeIconSize 0

class AiQueryController {
  - aiQueryService: AiQueryService
  + query(request: AiQueryRequest): AiQueryResponse
}

class AiQueryService {
  - ragRetrievalService: RagRetrievalService
  - geminiChatClient: GeminiChatClient
  + answerQuestion(question: String): String
}

class KnowledgeChunkingService {
  + loadApprovedChunks(): List<KnowledgeChunk>
}

class RagRetrievalService {
  - vectorStore: VectorStore
  - embeddingClient: GeminiEmbeddingClient
  + retrieve(question: String): List<ScoredChunk>
}

class InMemoryVectorStore {
  - entries: List<VectorEntry>
  + search(queryEmbedding, topK, minScore): List<ScoredChunk>
  + upsertAll(chunks): void
}

class GeminiEmbeddingClient {
  + embed(text: String): float[]
}

class GeminiChatClient {
  + generate(systemPrompt, userPrompt): String
}

record KnowledgeChunk {
  + chunkId: String
  + section: String
  + audience: List<String>
  + question: String
  + answer: String
  + content: String
  + placeholder: boolean
}

record AiQueryRequest {
  + question: String
}

record AiQueryResponse {
  + answer: String
}

AiQueryController --> AiQueryService
AiQueryService --> RagRetrievalService
AiQueryService --> GeminiChatClient
RagRetrievalService --> InMemoryVectorStore
RagRetrievalService --> GeminiEmbeddingClient
KnowledgeChunkingService ..> KnowledgeChunk
@enduml
```

### 5.2. Data Structure (JPA — không bắt buộc phase 1)

Phase 1 không lưu vectors vào PostgreSQL. Vector snapshot (optional):

```json
{
  "version": "2026-06-29",
  "chunks": [
    {
      "chunkId": "about-001",
      "embedding": [0.01, 0.02],
      "metadata": { "section": "About VentourKids", "audience": ["guest","parent","school_representative"] }
    }
  ]
}
```

---

## 6. Dynamic Modeling (Mô hình Động)

### 6.1. Sequence Diagram — Happy Path

```plantuml
@startuml AiQuery_HappyPath
actor Client
participant AiQueryController
participant AiQueryService
participant RagRetrievalService
participant GeminiEmbeddingClient
participant InMemoryVectorStore
participant GeminiChatClient

Client -> AiQueryController : POST /api/v1/ai/query\n{ "question": "..." }
AiQueryController -> AiQueryService : answerQuestion(question)
AiQueryService -> RagRetrievalService : retrieve(question)
RagRetrievalService -> GeminiEmbeddingClient : embed(question)
GeminiEmbeddingClient --> RagRetrievalService : queryEmbedding
RagRetrievalService -> InMemoryVectorStore : search(embedding, topK, threshold)
InMemoryVectorStore --> RagRetrievalService : scoredChunks
alt score >= threshold
  RagRetrievalService --> AiQueryService : context
  AiQueryService -> GeminiChatClient : generate(system, context+question)
  GeminiChatClient --> AiQueryService : answer
else score < threshold
  RagRetrievalService --> AiQueryService : empty
  AiQueryService --> AiQueryService : return FALLBACK_MESSAGE
end
AiQueryService --> AiQueryController : answer
AiQueryController --> Client : 200 { "answer": "..." }
@enduml
```

### 6.2. Sequence Diagram — Error Path

```plantuml
@startuml AiQuery_ErrorPath
Client -> AiQueryController : POST /api/v1/ai/query\n{ "question": "" }
AiQueryController --> Client : 400 VALIDATION_FAILED

Client -> AiQueryController : POST /api/v1/ai/query\n{ "question": "..." }
AiQueryController -> AiQueryService : answerQuestion
AiQueryService -> GeminiChatClient : generate(...)
GeminiChatClient --> AiQueryService : AppException AI_SERVICE_UNAVAILABLE
AiQueryService --> Client : 503 AI_SERVICE_UNAVAILABLE
@enduml
```

---

## 7. Domain Event Catalog

Phase 1: không publish domain events. Audit metadata ghi đồng bộ qua `AiChatQueryLogService` sau mỗi query (ADR-AI-009).

---

## 8. Interface Specification

### 8.1. Service Interface

```java
// AiQueryService.java — @version 1.1
public class AiQueryService {
    /**
     * Pipeline: disabled → guardrail → intent → FAQ → RAG → LLM → fallback
     * @throws AppException AI_VALIDATION_FAILED when question invalid
     * @throws AppException AI_SERVICE_UNAVAILABLE when OpenAI unreachable
     */
    AiQueryResponse answerQuestion(String question, AiQueryClientContext context);
}
```

### 8.2. VectorStore Interface

```java
// VectorStore.java — @version 1.0
public interface VectorStore {
    void upsertAll(List<IndexedChunk> chunks);
    List<ScoredChunk> search(float[] queryEmbedding, int topK, double minScore);
    int size();
}
```

---

## 9. API Specification

### 9.1. Endpoints Table

| Method | Path | Auth Level | Required Roles | Rate Limit | Idempotent? |
|--------|------|------------|----------------|------------|-------------|
| `GET` | `/api/v1/ai/config` | Public | Guest, User | — | Yes |
| `POST` | `/api/v1/ai/conversations` | Public | Guest, User (optional JWT) | — | Yes |
| `GET` | `/api/v1/ai/conversations/{sessionId}` | Public | Guest, User | — | Yes |
| `POST` | `/api/v1/ai/messages/stream` | Public | Guest, User (optional JWT) | 30/min per IP hoặc account | No |
| `POST` | `/api/v1/ai/query` | Public | Guest, User (optional JWT) | 30/min per IP hoặc account | Yes |

### 9.2. Request / Response Schemas

#### `POST /api/v1/ai/query`

**Request Body:**
```json
{
  "question": "Can parents buy tours directly?"
}
```

**Response — 200 OK:**
```json
{
  "answer": "Phu huynh khong mua tour truc tiep. Tour duoc to chuc thong qua nha truong.",
  "grounded": true,
  "sourceDisclaimer": null,
  "sources": []
}
```

**Response — 200 OK (no knowledge match):**
```json
{
  "answer": "Xin loi, toi chua tim thay thong tin nay trong kho tri thuc VentourKids.",
  "grounded": false,
  "sourceDisclaimer": "Neu can ho tro them, vui long lien he nha truong, nhan vien kinh doanh, huong dan vien hoac quan ly tour.",
  "sources": []
}
```

**Response — 400 Bad Request:**
```json
{
  "success": false,
  "code": "VALIDATION_FAILED",
  "message": "Question is required",
  "timestamp": "2026-06-29T10:00:00Z"
}
```

---

## 10. Bảng mã lỗi (Error Codes)

| Code | HTTP Status | Message (EN) | Trigger Condition |
|------|-------------|--------------|-------------------|
| `VALIDATION_FAILED` | 400 | Validation failed | `question` blank or > 500 chars |
| `AUTH_RATE_LIMITED` | 429 | Too many requests | Vượt `AI_RATE_LIMIT` trong cửa sổ Redis |
| `AI_SERVICE_UNAVAILABLE` | 503 | AI service is temporarily unavailable | OpenAI API error / not configured |
| `AI_KB_NOT_LOADED` | 503 | Knowledge base is not ready | Startup indexing failed |
| `INTERNAL_ERROR` | 500 | Unexpected server error | Unhandled exception |

---

## 11. Quy trình Triển khai (Step-by-Step)

### 11.1. Prerequisites

- [ ] `OPENAI_API_KEY` configured in `.env`
- [ ] Knowledge base file at `src/main/resources/ai/VentourKids_AI_Knowledge_Base.md`
- [ ] EDS approved

### 11.2. Implementation Steps

#### Chặng 1 — Core RAG (phase 1)

1. Config: `AiProperties`, `OpenAiProperties`
2. Chunking: `KnowledgeChunkingService`
3. Integration: `OpenAiEmbeddingClient`, `OpenAiChatClient`
4. Vector store: `InMemoryVectorStore`, `KnowledgeBaseIndexer` (startup)
5. Service: `RagRetrievalService`, `AiQueryService`
6. API: `AiQueryController`
7. Security: permit `POST /api/v1/ai/query`

#### Chặng 2 — Verification

```bash
curl -X POST http://localhost:8080/api/v1/ai/query \
  -H "Content-Type: application/json" \
  -d '{"question":"What is VentourKids?"}'
```

#### Chặng 3 — Web UI (Module 8)

| Route | Đối tượng | Mô tả |
|-------|-----------|-------|
| `/ai-assistant` | Guest (public) | Chat standalone, không cần đăng nhập |
| `/assistant` | User (dashboard) | Chat trong `DashboardLayout`, menu **Trợ lý AI** |

**Cấu trúc `ventourkid-web/src/features/ai-assistant/`:**

| File | Vai trò |
|------|---------|
| `api/aiAssistantApi.js` | `POST /v1/ai/query`, `skipAuthRefresh: true`, timeout 60s |
| `hooks/useAiChat.js` | Bootstrap conversation, SSE stream, load history từ server |
| `utils/chatConversationStorage.js` | `sessionId` + `conversationId` trong `localStorage` |
| `api/aiStreamApi.js` | Parse SSE (`meta`, `token`, `done`, `error`) |
| `components/ChatMessageList.jsx` | Danh sách tin nhắn + gợi ý câu hỏi |
| `components/ChatComposer.jsx` | Input, validate Zod, Enter gửi |
| `management/admin/pages/AiChatbotManagementPage.jsx` | Admin quản lý chatbot: cấu hình UI (welcome/disclaimer/fallback/**system prompt**/suggestions), FAQ semantic instant answer, upload markdown knowledge |
| `pages/AiAssistantPage.jsx` | Màn chat trong portal |
| `pages/AiAssistantPublicPage.jsx` | Màn chat public |

---

## 12. Rollback & Incident Runbook

### 12.1. Trigger Conditions

| Điều kiện | Ngưỡng | Hành động |
|-----------|--------|----------|
| OpenAI API error rate | > 10% trong 5 phút | Disable endpoint / return 503 |
| Hallucination report | Any confirmed | Tăng similarity threshold |

### 12.2. Rollback

```bash
git checkout -- 05-Development/ventourkid-api/src/main/java/com/ventourkids/features/aiassistant
git checkout -- 05-Development/ventourkid-api/src/main/java/com/ventourkids/integration/gemini
```

---

## 13. Kịch bản Kiểm thử Chi tiết

Xem `KTBMS-AI-TDD-001_rag_assistant.md`.

---

## 14. Phương pháp Xác minh

```bash
# Verify KB indexed
curl http://localhost:8080/actuator/health

# Verify fallback for unknown question
curl -X POST http://localhost:8080/api/v1/ai/query \
  -H "Content-Type: application/json" \
  -d '{"question":"What is the stock price of Apple?"}'
# Expected: fallback message
```

---

## 15. Mẫu thử thực tế (API Verification Samples)

```bash
curl -X POST http://localhost:8080/api/v1/ai/query \
  -H "Content-Type: application/json" \
  -d '{"question":"How do I link my child?"}'
```

---

## 16. Bảng tổng hợp phân quyền (Authorization Matrix)

| Endpoint | `GUEST` | `USER` (authenticated) | `ADMIN` |
|----------|---------|------------------------|---------|
| `POST /api/v1/ai/query` | ✅ | ✅ | ✅ |

> Cấu hình mặc định hiện tại: dùng cùng knowledge base public FAQ cho mọi role (guest/user/admin), không áp dụng role-based context.

---

## 17. AI Prompt Constraints (CASE 2.0)

### 17.1 Constraint Summary Table

| # | Constraint | Source | Last Verified |
|---|-----------|--------|---------------|
| C1 | Chỉ trả lời từ retrieved context | BR-77, ADR-AI-003 | 2026-06-29 |
| C2 | Không hallucinate — dùng fallback khi score thấp | BR-106, ADR-AI-003 | 2026-06-29 |
| C3 | Client chỉ gửi `question`, không gửi context | BR-99 | 2026-06-29 |
| C4 | Dùng `RestClient` + constructor injection + Lombok `@RequiredArgsConstructor` | Project convention | 2026-06-29 |
| C5 | Response body trả lời tiếng Việt theo policy `AI_RESPONSE_LANGUAGE=vi` | Admin system policy | 2026-07-08 |
| C6 | Greeting intent trả `welcomeMessage`, không gọi RAG/LLM | ADR-AI-006 | 2026-07-09 |
| C7 | FAQ semantic match qua embedding + `faq-similarity-threshold` | ADR-AI-006 | 2026-07-09 |
| C8 | RAG `similarity-threshold` mặc định `0.42` | ADR-AI-006 | 2026-07-09 |
| C9 | System prompt admin + ràng buộc backend bắt buộc | ADR-AI-006 | 2026-07-09 |
| C10 | Guardrail chặn y tế/pháp lý trước RAG | ADR-AI-007 | 2026-07-10 |
| C11 | Rate limit 30 req/min qua Redis | ADR-AI-008 | 2026-07-10 |
| C12 | Audit log metadata, không lưu full answer | ADR-AI-009, BR-89 | 2026-07-10 |

### 17.2 Constraint Injection Block

```
[CONSTRAINT BLOCK — Module: AI Assistant RAG]
1. Answer ONLY from retrieved knowledge base chunks.
2. If similarity < threshold, return FALLBACK_MESSAGE without calling OpenAI.
3. Never access student PII, GPS, roster, or booking data in phase 1.
4. Package: com.ventourkids.features.aiassistant.*
5. Integration: com.ventourkids.integration.openai.*
```

---

## PHỤ LỤC

### A. Glossary

| Thuật ngữ | Định nghĩa |
|-----------|------------|
| RAG | Retrieval-Augmented Generation |
| Chunk | Một cặp Q&A semantic unit từ knowledge base |
| Fallback | Câu trả lời khi không tìm thấy trong KB |

### B. Tài liệu tham chiếu

| Document | Path |
|----------|------|
| SRS UC-AI-01 → UC-AI-03 | `02-Requirement/Report3_Software_Requirement_Specification.docx.md` |
| Knowledge Base | `src/main/resources/ai/VentourKids_AI_Knowledge_Base.md` |
| TDD Spec | `04-Implement/aiassistant/KTBMS-AI-TDD-001_rag_assistant.md` |
| Skill tham chiếu | `create-chatbot` (Cursor skill) |

### C. Skill Alignment — `create-chatbot`

| Hạng mục skill | VentourKids | Ghi chú |
|----------------|-------------|---------|
| Public config endpoint | ✅ `GET /api/v1/ai/config` | |
| RAG ingest + retrieval | ✅ In-memory + JSON snapshot | Chưa pgvector |
| Guardrail + disclaimer | ✅ `AiGuardrailService` + UI disclaimer | |
| Admin config CRUD | ✅ `/management/ai-assistant` | FAQ + knowledge upload |
| Config-driven UI | ✅ welcome/disclaimer/fallback/suggestions/system prompt | |
| Frontend widget | ✅ Bubble + public page | Ẩn khi `enabled=false` |
| Session persistence | ✅ `localStorage` sessionId + server DB | `ai_conversation` / `ai_message` |
| Message sync endpoint | ✅ `POST /api/v1/ai/messages/stream` + legacy `/query` | Stream là default |
| SSE streaming | ✅ `POST /api/v1/ai/messages/stream` | events: meta, token, done, error |
| Conversation DB | ✅ `ai_conversation`, `ai_message` | Flyway `V24` |
| Multi-turn LLM history | ✅ 10 turns gần nhất | Chỉ khi stream path |
| Product retrieval intent | N/A | Không áp dụng |

---

*VTK-AI-EDS-001 — AI Assistant RAG Module*
