# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0
# VTK-AI-EDS-001 — AI Assistant RAG Query Module

| Field | Value |
|-------|-------|
| **Document ID** | `VTK-AI-EDS-001` |
| **Version** | `1.16` (implementation) |
| **Date** | `2026-07-29` |
| **Status** | `Reconciled to code` |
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
| 2026-07-29 | Claude (AI-assisted) | **v1.16** — Đối chiếu code: (a) sửa các sơ đồ §5.1/§6.1/§6.2 và rollback §12.2 còn tham chiếu **Gemini** → **OpenAI** (`OpenAiChatClient`/`OpenAiEmbeddingClient`/`integration/openai`; models `text-embedding-3-small` + `gpt-4o-mini`); `integration/gemini` nay chỉ còn `.gitkeep` rỗng. (b) Cập nhật theo commit "Enhance AI query services with rate limiting and error handling": `AI_SERVICE_UNAVAILABLE`/`AI_KB_NOT_LOADED` fallback nhẹ nhàng thay vì 503; rate limit bỏ qua khi Redis down (§10). Phần còn lại (pipeline, pgvector, data tools, DB refactor §19) đã khớp code. |
| 2026-07-11 | Cursor Agent | **v1.14** — Phase 4 E2E: `AiKnowledgeReindexEvent` AfterCommit + force reindex sau admin CRUD; `PublicTourCount` exclude câu scoped; PII guardrail LLM data tools; manual AI-UI-018..021 |
| 2026-07-11 | Cursor Agent | **v1.13** — Phase 3d role-scoped tools `SCHOOL_TOUR_REQUEST_SUMMARY`, `PARENT_ASSIGNED_TOURS`; audit `tool_code` (V30); pilot tables V31 |
| 2026-07-11 | Cursor Agent | **v1.12** — Phase 3 data tools pilot: `PUBLIC_TOUR_COUNT`, `AiDataToolRouter`, policy `AI_DATA_TOOLS_ENABLED` |
| 2026-07-11 | Cursor Agent | **v1.11** — Phase 2 pgvector: `V28` embedding column + HNSW, `PgVectorStore`, `RoutingVectorStore`, mode `auto|memory|pgvector`, JSON snapshot fallback |
| 2026-07-21 | Cursor Agent | **v1.14** — DB refactor align: config → `system_policies.CHATBOT`, FAQ → `ai_knowledge_chunk` (FAQ), query audit → `audit_logs`, deprecate `/knowledge` API, pgvector reindex |
| 2026-07-11 | Cursor Agent | **v1.10** — Phase 3a: `ai_knowledge_chunk` (V26), admin CRUD/import, indexer đọc DB, Java seed từ classpath MD, auto reindex khi publish/sửa chunk; upload markdown → import chunks (legacy document giữ tạm) |
| 2026-07-11 | Cursor Agent | v2.0-draft — Phase 3 plan: Data Tools layer (ADR-AI-011); KB-DB đã implement ở v1.10 |
| 2026-07-11 | Cursor Agent | v1.9 — Role-aware chatbot: JWT role → audience, RAG filter, xưng hô theo vai trò, gợi ý câu hỏi theo role |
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
| BR-89 | Business Rule | Audit metadata | `AiChatQueryLogService` → `audit_logs` (`domain=AI`, `action=QUERY`) | Không lưu full answer | ADR-AI-009 |
| BR-99 | Business Rule | Client context untrusted | Chỉ nhận `question` từ client | Input validation | ADR-AI-002 |
| BR-106 | Business Rule | Source boundary / fallback | `AiConstants.FALLBACK_MESSAGE`, `AiConstants.UNGROUNDED_GUIDANCE` | User guidance | ADR-AI-003 |
| Epic 03 | Epic | AI Q&A with answer boundary | Toàn module | Approved sources only | — |

---

## 3. Architecture Decision Records (ADR)

### ADR-AI-001 — RAG với Local In-Memory Vector Store

| Field | Value |
|-------|-------|
| **Status** | `Superseded` (in-memory-only) — xem ADR-AI-012 |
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
Ghi metadata query vào `audit_logs`: `domain=AI`, `action=QUERY`, `target_type=AI_QUERY`, `reason` = question preview (≤200 ký tự), `payload` = `{ response_type, grounded, latency_ms, client_ip, tool_code }`. **Không** lưu full answer hoặc PII học sinh. (Bảng `ai_chat_query_log` đã consolidate — không dùng nữa.)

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
  - openAiChatClient: OpenAiChatClient
  + answerQuestion(question: String, context: AiQueryClientContext): AiQueryResponse
}

class KnowledgeChunkingService {
  + loadApprovedChunks(): List<KnowledgeChunk>
}

class RagRetrievalService {
  - vectorStore: VectorStore  ' RoutingVectorStore → InMemory | PgVector
  - embeddingClient: OpenAiEmbeddingClient
  + retrieve(question: String): List<ScoredChunk>
}

class InMemoryVectorStore {
  - entries: List<VectorEntry>
  + search(queryEmbedding, topK, minScore): List<ScoredChunk>
  + upsertAll(chunks): void
}

class OpenAiEmbeddingClient {
  + embed(text: String): float[]  ' text-embedding-3-small
}

class OpenAiChatClient {
  + generate(systemPrompt, userPrompt): String  ' gpt-4o-mini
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
  + grounded: boolean
  + sourceDisclaimer: String
  + sources: List<AiSourceItem>
}

AiQueryController --> AiQueryService
AiQueryService --> RagRetrievalService
AiQueryService --> OpenAiChatClient
RagRetrievalService --> InMemoryVectorStore
RagRetrievalService --> OpenAiEmbeddingClient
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
participant OpenAiEmbeddingClient
participant InMemoryVectorStore
participant OpenAiChatClient

Client -> AiQueryController : POST /api/v1/ai/query\n{ "question": "..." }
AiQueryController -> AiQueryService : answerQuestion(question, context)
AiQueryService -> RagRetrievalService : retrieve(question)
RagRetrievalService -> OpenAiEmbeddingClient : embed(question)
OpenAiEmbeddingClient --> RagRetrievalService : queryEmbedding
RagRetrievalService -> InMemoryVectorStore : search(embedding, topK, threshold)
InMemoryVectorStore --> RagRetrievalService : scoredChunks
alt score >= threshold
  RagRetrievalService --> AiQueryService : context
  AiQueryService -> OpenAiChatClient : generate(system, context+question)
  OpenAiChatClient --> AiQueryService : answer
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
AiQueryService -> OpenAiChatClient : generate(...)
OpenAiChatClient --> AiQueryService : AppException AI_SERVICE_UNAVAILABLE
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

> **Cập nhật 2026-07-29 (commit "Enhance AI query services with rate limiting and error handling") — degrade graceful:**
> - **`AI_SERVICE_UNAVAILABLE` và `AI_KB_NOT_LOADED` NAY được coi là "recoverable infrastructure error"** trong `AiQueryService`/`AiStreamService`: thay vì ném 503, pipeline **fallback nhẹ nhàng** (trả `FALLBACK_MESSAGE`, `grounded=false`) để không vỡ trải nghiệm chat khi KB chưa index xong / OpenAI tạm lỗi. (`isRecoverableAiInfrastructureError()` kiểm 2 code này.) → sơ đồ §6.2 "return 503" chỉ còn đúng cho lỗi KHÔNG recoverable.
> - **Rate limit degrade khi Redis down:** `AiQueryRateLimitService` bắt `RedisConnectionFailureException` → **bỏ qua rate limit** (log warn) thay vì chặn query; không ném `AUTH_RATE_LIMITED` khi Redis không sẵn sàng.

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
git checkout -- 05-Development/ventourkid-api/src/main/java/com/ventourkids/integration/openai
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

> **v1.9:** `AI_ROLE_BASED_CONTEXT=true` (V25). JWT role → `AiChatAudience` (GUEST / PARENT / SCHOOL_REPRESENTATIVE / STAFF). RAG lọc chunk theo `audience`; welcome, gợi ý câu hỏi và system prompt có xưng hô theo vai trò. Tắt bằng policy `AI_ROLE_BASED_CONTEXT=false`.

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
| C13 | Role-aware context khi `AI_ROLE_BASED_CONTEXT=true`: JWT → audience, lọc RAG, xưng hô system prompt | v1.9 | 2026-07-11 |
| C14 | RAG knowledge published trong `ai_knowledge_chunk`; classpath markdown chỉ seed lần đầu; CRUD admin trigger reindex | v1.10, ADR-AI-010 | 2026-07-11 |
| C15 | Vector store: `auto` (&lt;500 chunk → memory, ≥500 → pgvector); JSON snapshot fallback khi re-embed | v1.11, ADR-AI-012 | 2026-07-11 |
| C16 | Data tools: chỉ tool whitelist; `AI_DATA_TOOLS_ENABLED`; LLM diễn đạt facts, không SQL tự do | v1.12, ADR-AI-011 | 2026-07-11 |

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
| RAG ingest + retrieval | ✅ memory / pgvector (`auto`) + JSON snapshot fallback | pgvector khi ≥500 chunk hoặc `mode=pgvector` |
| Guardrail + disclaimer | ✅ `AiGuardrailService` + UI disclaimer | |
| Admin config CRUD | ✅ `/management/ai-assistant` | FAQ + knowledge upload |
| Config-driven UI | ✅ welcome/disclaimer/fallback/suggestions/system prompt | |
| Frontend widget | ✅ Bubble + public page | Ẩn khi `enabled=false` |
| Session persistence | ✅ `localStorage` sessionId + server DB | `ai_conversation` / `ai_message` |
| Message sync endpoint | ✅ `POST /api/v1/ai/messages/stream` + legacy `/query` | Stream là default |
| SSE streaming | ✅ `POST /api/v1/ai/messages/stream` | events: meta, token, done, error |
| Conversation DB | ✅ `ai_conversation`, `ai_message` | SQL tham chiếu `V24` |
| Multi-turn LLM history | ✅ 10 turns gần nhất | Chỉ khi stream path |
| Product retrieval intent | N/A | Không áp dụng |
| KB chunks in PostgreSQL | 🔲 Phase 3 draft | Hiện: classpath MD + `ai_knowledge_document` file |
| Data tools (live DB reads) | 🔲 Phase 3 draft | Hiện: chỉ RAG tĩnh |

---

## 18. Phase 3 Design Draft — KB trong DB & Data Tools

> **Trạng thái:** `DRAFT` — tài liệu thiết kế; **chưa có migration / code production** tại thời điểm v2.0-draft.  
> **Mục tiêu:** (1) Admin quản lý knowledge chunks trong DB thay vì phụ thuộc file; (2) Trả lời câu hỏi **động** (vd. số tour công khai) qua **tool layer** có kiểm soát, không nhét dữ liệu vận hành vào vector KB.

### 18.1. Rà soát hiện trạng (as-is)

#### Pipeline query (đã triển khai)

```
disabled → guardrail → intent → FAQ (DB) → RAG (vector) → LLM → fallback
```

| Thành phần | Vai trò | Lưu trữ |
|------------|---------|---------|
| `VentourKids_AI_Knowledge_Base.md` | Nguồn chunk chính (~28 Q&A + placeholder) | Classpath resource |
| `KnowledgeChunkingService` | Parse `## Q:` / `**A:**`, gán `section` + `audience` | In-memory `KnowledgeChunk` |
| `ai_knowledge_document` | Upload markdown bổ sung | Metadata DB + file disk (`storage_path`) |
| `ai_faq_entry` | Instant answer (exact + semantic embedding) | PostgreSQL |
| `ai_chatbot_config` | Welcome, disclaimer, system prompt, suggestions | PostgreSQL |
| `KnowledgeBaseIndexer` | Embed + `InMemoryVectorStore` + JSON snapshot | Startup / `POST .../reindex` |
| `RagRetrievalService` | Cosine search + role audience filter | In-memory |
| `AiQueryService` / `AiStreamService` | Orchestration + SSE | — |

#### Admin hiện có (`AiChatbotManagementPage`)

| Tab | API | Ghi chú |
|-----|-----|---------|
| Cấu hình | `GET/PUT /admin/ai-chatbot/config` | system prompt, welcome, … |
| FAQ | CRUD `/admin/ai-chatbot/faqs` | **Tách** khỏi vector index |
| Knowledge upload | `POST/DELETE /admin/ai-chatbot/knowledge` | **Deprecated hướng chunks:** upload vẫn lưu file + import vào `ai_knowledge_chunk` (`source_type=IMPORT`) |
| Reindex | `POST /admin/ai-chatbot/reindex` | Gọi `KnowledgeBaseIndexer.reindex()` |

#### Hạn chế as-is

1. **Hai nguồn Q&A trùng vai trò:** `ai_faq_entry` (instant) vs chunk markdown (RAG) — admin phải sửa hai chỗ.
2. **KB chính vẫn trong Git** — đổi câu trả lời cần deploy hoặc upload file riêng.
3. **Upload lưu file disk** — khó diff/version; reindex toàn bộ.
4. **RAG không trả lời số liệu live** — “có bao nhiêu tour” sẽ hallucinate hoặc fallback.
5. **Vector in-memory** — mất khi restart (có snapshot JSON); chưa pgvector.
6. **EDS phase 1** vẫn cấm PII/roster/booking chi tiết — data tools phải tuân thủ.

#### Dữ liệu tour công khai sẵn có (cho pilot tool)

- `PublicTourPackageService.searchPublic(...)` — chỉ package `PUBLISHED` (BR-04, BR-54, BR-69).
- `GET /api/v1/public/tour-packages` — không cần auth.
- **Chưa có** method `countPublished()` — cần thêm read nhẹ trong service/repository (không expose SQL cho LLM).

---

### 18.2. Thiết kế đích — KB chunks trong DB

#### ADR-AI-010 — Knowledge chunks authoritative trong PostgreSQL

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | Tech Lead |
| **Date** | `2026-07-11` |

**Quyết định:** Bảng `ai_knowledge_chunk` là nguồn **published** cho RAG. Classpath markdown chỉ dùng **seed một lần** (migration hoặc bootstrap job), không phải runtime source of truth.

**Schema đề xuất (`V26__ai_knowledge_chunk.sql`):**

```sql
CREATE TABLE ai_knowledge_chunk (
    id              UUID PRIMARY KEY,
    chunk_key       VARCHAR(64) NOT NULL UNIQUE,  -- vd: about-001, parent-faq-003
    section         VARCHAR(120) NOT NULL,
    audience        TEXT NOT NULL,                  -- JSON array: ["guest","parent"]
    question        TEXT NOT NULL,
    answer          TEXT NOT NULL,
    enabled         BOOLEAN NOT NULL DEFAULT TRUE,
    placeholder     BOOLEAN NOT NULL DEFAULT FALSE,
    sort_order      INTEGER NOT NULL DEFAULT 0,
    source_type     VARCHAR(32) NOT NULL DEFAULT 'ADMIN',  -- SEED | ADMIN | IMPORT
    source_ref      VARCHAR(64),                           -- slug tài liệu khi IMPORT (vd. parent-faq); ổn định để re-import / partial reindex
    updated_by      UUID,
    created_at      TIMESTAMPTZ NOT NULL,
    updated_at      TIMESTAMPTZ NOT NULL
);
CREATE INDEX idx_ai_knowledge_chunk_enabled ON ai_knowledge_chunk (enabled, sort_order);
CREATE INDEX idx_ai_knowledge_chunk_section ON ai_knowledge_chunk (section);
```

**Metadata = nhãn trang giấy (vector library metaphor):** mỗi chunk phải gắn `source_ref` (cuốn sách / file) + `chunk_key` (trang). Không chỉ `content` + `embedding` — nếu không, sửa một file buộc embed lại cả kho.

**Partial reindex (v1.15):**

| Trigger | Scope | Hành vi |
|---------|-------|---------|
| `POST/PUT` chunk admin | `CHUNK_KEY` | Embed (hoặc clear) đúng 1 `chunk_key` |
| `DELETE` chunk | `CHUNK_KEY` | Xóa embedding / memory entry |
| Import / re-import markdown | `SOURCE_REF` | `deleteBySourceRef` → insert → embed chỉ chunks của source; drop stale keys khỏi in-memory |
| `POST .../reindex?sourceRef=` | `SOURCE_REF` | Embed lại một tài liệu |
| `POST .../reindex` (không param) | `FULL` | Embed toàn bộ (startup / nút Reindex all) |

Sau partial embed (pgvector): `stampContentHash(globalHash)` trên mọi row đã có embedding để startup `isIndexCurrent` không kích hoạt full re-embed không cần thiết.

**Luồng index:**

```
CRUD/import → AiKnowledgeReindexEvent (AfterCommit)
  → KnowledgeBaseIndexer.reindexChunkKey | reindexBySourceRef | reindex(full)
```

**Re-index trigger:** sau CRUD chunk, sau import markdown, nút admin reindex (đã có), optional `@Async` với lock.

**Policy mới (optional):** `AI_KB_SOURCE=db|hybrid` — `hybrid` = DB + classpath fallback khi DB rỗng (dev).

#### Phase 3b — pgvector (v1.11)

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | Tech Lead |
| **Date** | `2026-07-11` |

**Quyết định:** Embeddings lưu trên `ai_knowledge_chunk.embedding vector(1536)`; search qua pgvector cosine (`<=>`). `RoutingVectorStore` chọn backend theo `ai.vector-store.mode`:

| Mode | Hành vi |
|------|---------|
| `memory` | In-memory + JSON snapshot (mặc định dev / &lt;500 chunk) |
| `pgvector` | Đọc/ghi embedding DB; search SQL |
| `auto` | `memory` khi indexable chunks &lt; `auto-threshold` (500), ngược lại `pgvector` |

**Migration `V28__ai_knowledge_chunk_embedding.sql`:** `CREATE EXTENSION vector`, cột `embedding`, `embedding_model`, `embedding_content_hash`, HNSW index.

**Fallback:** `ai.vector-store.snapshot-fallback=true` — nếu DB embedding lệch hash, thử load JSON snapshot rồi ghi vào pgvector trước khi gọi OpenAI embed lại.

**Classes:** `PgVectorStore`, `KnowledgeChunkEmbeddingRepository`, `RoutingVectorStore` (`@Primary`).

#### ADR-AI-012 — pgvector trên PostgreSQL (chi tiết)

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Date** | `2026-07-11` |

ADR-AI-001 vẫn hợp lệ cho corpus nhỏ; ADR-AI-012 mở rộng khi scale hoặc multi-instance.

**Phase 3b (tách sau) — pgvector** *(deprecated header — implemented v1.11)*

- `V28__ai_knowledge_chunk_embedding.sql` — cột `embedding vector(1536)`, index HNSW.
- Thay `InMemoryVectorStore` bằng `PgVectorStore` khi chunk > ~500 hoặc cần multi-instance.
- ADR-AI-001 cập nhật status `Superseded` cho in-memory-only.

---

### 18.3. Thiết kế đích — Data Tools (câu hỏi động)

#### ADR-AI-011 — Data Tools layer (không phải RAG)

| Field | Value |
|-------|-------|
| **Status** | `Accepted` (pilot `PUBLIC_TOUR_COUNT` — v1.12) |
| **Date** | `2026-07-11` |

**Nguyên tắc:**

1. LLM **không** viết SQL / không query DB trực tiếp.
2. Backend đăng ký **tool cố định** — mỗi tool = 1 service method đã review + phân quyền.
3. Tool chỉ trả **facts** (số, danh sách tóm tắt); LLM chỉ **diễn đạt** tiếng Việt.
4. Tuân BR-66 (data minimization), BR-77 (backend assemble context), EDS cấm PII phase 3 pilot.

**Pipeline mở rộng:**

```
disabled → guardrail → intent
  → dataToolRouter (mới)     ← câu hỏi động, pattern/intent
  → FAQ → RAG → LLM → fallback
```

**Package đề xuất:** `com.ventourkids.features.aiassistant.tool`

| Class | Vai trò |
|-------|---------|
| `AiDataTool` | Interface: `code()`, `supportedAudiences()`, `matches(question)`, `execute(context, params)` |
| `AiDataToolRegistry` | Đăng ký tool theo Spring beans |
| `AiDataToolRouter` | Chọn tool đầu tiên match (hoặc score) |
| `AiDataToolResult` | `facts` (structured), `grounded=true`, `toolCode` |

**Pilot tools (Phase 3c):**

| Tool code | Câu hỏi mẫu | Service | Audience | Output facts |
|-----------|-------------|---------|----------|--------------|
| `PUBLIC_TOUR_COUNT` | “có bao nhiêu tour”, “mấy gói tour” | `PublicTourPackageService.countPublished()` | GUEST, ALL | `{ "publishedPackageCount": N }` | ✅ v1.12 |
| `PUBLIC_TOUR_SEARCH` | “tour nào đi Đà Lạt”, “tour lớp 5” | `searchPublic(...)` với filter đã parse | GUEST, ALL | `{ "packages": [...], "total": N }` | Chưa |

**Phase 3d (sau pilot, cần review bảo mật):**

| Tool code | Audience | Ghi chú |
|-----------|----------|---------|
| `SCHOOL_TOUR_REQUEST_SUMMARY` | SCHOOL_REPRESENTATIVE | Đếm/trạng thái yêu cầu **của trường** (scoped JWT) | ✅ v1.13 |
| `PARENT_ASSIGNED_TOURS` | PARENT | Tour được gán cho con đã liên kết — **không** roster đầy đủ | ✅ v1.13 |

**Intent matching (phase 3c):** rule-based regex/Vietnamese patterns trước; tránh gọi LLM classify để giảm chi phí/latency. Có thể tái dùng style `AiChatIntentService`.

**Audit:** mở rộng `ai_chat_query_log.response_type` thêm `DATA_TOOL`; log `tool_code` (không log full facts nếu nhạy cảm).

**Policy:** `AI_DATA_TOOLS_ENABLED=true|false` (system_policy, default `false` đến khi pilot xong).

---

### 18.4. Danh sách Migration (đề xuất)

| SQL tham chiếu thủ công | Nội dung | Phase | Trạng thái |
|--------|----------|-------|------------|
| `V26__ai_knowledge_chunk.sql` | Bảng `ai_knowledge_chunk` | 3a | ✅ v1.10 |
| *(Java)* `ensureSeededFromClasspath()` | Seed từ `VentourKids_AI_Knowledge_Base.md` khi count=0 | 3a | ✅ v1.10 |
| `V28__ai_knowledge_chunk_embedding.sql` | pgvector + extension | 3b | ✅ v1.11 |
| `V29__ai_data_tools_policy.sql` | `AI_DATA_TOOLS_ENABLED` | 3c | ✅ v1.12 |
| `V30__ai_chat_query_log_tool_code.sql` | Cột `tool_code` nullable trên `ai_chat_query_log` | 3d | ✅ v1.13 |
| `V31__parent_child_and_student_tour_assignments.sql` | Bảng pilot `parent_child_links`, `student_tour_assignments` cho PARENT tool | 3d | ✅ v1.13 |

*Tool implementation — Java services (`SchoolTourRequestSummaryService`, `ParentAssignedTourQueryService`).*

---

### 18.5. Danh sách API (đề xuất)

#### Admin — Knowledge chunks (mới)

| Method | Path | Mô tả |
|--------|------|-------|
| `GET` | `/api/v1/admin/ai-chatbot/chunks` | List (filter `section`, `enabled`) |
| `GET` | `/api/v1/admin/ai-chatbot/chunks/{id}` | Chi tiết |
| `POST` | `/api/v1/admin/ai-chatbot/chunks` | Tạo chunk |
| `PUT` | `/api/v1/admin/ai-chatbot/chunks/{id}` | Sửa → partial reindex theo `chunk_key` |
| `DELETE` | `/api/v1/admin/ai-chatbot/chunks/{id}` | Xóa → clear embedding theo `chunk_key` |
| `POST` | `/api/v1/admin/ai-chatbot/chunks/import-markdown` | Parse upload; `sourceRef` = slug tên file (ổn định); optional part `sourceRef` |
| `POST` | `/api/v1/admin/ai-chatbot/reindex` | Full reindex; hoặc `?sourceRef=` để partial |

**Auth:** `AI_CHATBOT_MANAGE` (giữ như FAQ).

**DTO đề xuất:** `AiKnowledgeChunkResponse`, `CreateAiKnowledgeChunkRequest`, `UpdateAiKnowledgeChunkRequest` — mirror `AiFaqEntry` + `section`, `audience[]`, `chunkKey`.

#### Public / User — không thêm endpoint

Data tools chạy **nội bộ** trong `POST /api/v1/ai/query` và `POST /api/v1/ai/messages/stream`.

#### Tour catalog (phụ thuộc nhỏ)

| Method | Path | Mô tả |
|--------|------|-------|
| — | *(internal)* | `PublicTourPackageService.countPublished()` — không cần REST riêng |

---

### 18.6. Admin UI (`ventourkid-web`) — đề xuất

**File:** `management/admin/pages/AiChatbotManagementPage.jsx`

| Thay đổi | Mô tả |
|----------|-------|
| Tab **“Knowledge chunks”** (mới) | Bảng: section, audience chips, question (rút gọn), enabled, sort_order |
| Dialog create/edit | question, answer, section dropdown, audience multi-select, enabled |
| Nút **Lưu & reindex** | `PUT chunk` + `POST /reindex` hoặc backend auto-reindex |
| Tab **Upload markdown** | Đổi label → **“Import markdown → chunks”**; gọi `import-markdown` thay vì chỉ lưu file |
| Tab FAQ | Giữ phase 3a; ghi chú “sắp gộp vào chunks” nếu deprecate sau |
| `aiChatbotAdminApi.js` | Thêm `get/create/update/delete/importChunks` |

**Không cần UI cho data tools** phase pilot (bật bằng system policy). Phase sau: admin xem log `tool_code` trong audit.

---

### 18.7. Lộ trình triển khai đề xuất

| Bước | Deliverable | Phụ thuộc | Trạng thái |
|------|-------------|------------|-----------|
| **3a** | `ai_knowledge_chunk` + admin CRUD + indexer đọc DB + seed MD | — | ✅ **v1.10** |
| **3b** | pgvector (khi cần scale) | 3a | ✅ **v1.11** |
| **3c** | `PUBLIC_TOUR_COUNT` tool + policy flag + tests | `PublicTourPackageService` | ✅ pilot **v1.12** |
| **3d** | Role-scoped tools + audit `tool_code` | 3c + security review | ✅ **v1.13** |
| **4** | E2E manual + role/PII guardrails | 3d | ✅ **v1.14** |
| **4b** | Partial reindex by `source_ref` / `chunk_key` | 4 | ✅ **v1.15** |
| **3e** | Gộp / deprecate `ai_faq_entry` (tùy product) | 3a ổn định | Chưa |

---

### 18.8. Rủi ro & mitigations

| Rủi ro | Mitigation |
|--------|------------|
| FAQ vs chunk trùng lặp | Document rõ: FAQ = instant path; chunk = RAG; hướng gộp 3e |
| Reindex chậm khi nhiều chunk | Async job + status endpoint; snapshot cache giữ nguyên |
| Tool leak dữ liệu nội bộ | Whitelist tool; không generic SQL; review từng tool |
| Số tour sai do filter | Tool trả facts + disclaimer “số liệu tại thời điểm truy vấn” |
| Multi-instance in-memory vector | pgvector phase 3b |

---

### 18.9. Traceability bổ sung (draft)

| ID | Mô tả | Phase 3 mapping |
|----|-------|-----------------|
| UC-AI-02 | Build authorized context | KB chunk `audience` + tool `supportedAudiences` |
| BR-77 | Backend assembles context | Tool layer + RAG — client chỉ gửi `question` |
| BR-66 | Data minimization | Tool chỉ gửi facts tối thiểu tới LLM |
| BR-89 | Audit metadata | `tool_code`, `response_type=DATA_TOOL` |
| UC-PUB-02 | Public tour browse | `PUBLIC_TOUR_*` tools reuse `PublicTourPackageService` |

---

## 19. DB refactor status (2026-07)

| Thành phần cũ | Lưu trữ mới | Ghi chú |
|---------------|-------------|---------|
| `ai_chatbot_config` | `system_policies` code `CHATBOT` (`value_jsonb`) | `AiChatbotConfigService` |
| `ai_faq_entry` | `ai_knowledge_chunk` (`source_type=FAQ`) | API `/faqs` giữ nguyên |
| `ai_knowledge_document` | — (deprecated) | Chỉ `/chunks/import-markdown` |
| `ai_chat_query_log` | `audit_logs` (`domain=AI`, `action=QUERY`) | Filter admin: `?domain=AI&action=QUERY` |
| Embeddings | `ai_knowledge_chunk.embedding` (pgvector) | `POST /admin/ai-chatbot/reindex`; set `AI_VECTOR_STORE_MODE=pgvector` |

SQL tham chiếu: `V49`–`V53` trong `database/sql-reference/`.

---

*VTK-AI-EDS-001 — AI Assistant RAG Module*
