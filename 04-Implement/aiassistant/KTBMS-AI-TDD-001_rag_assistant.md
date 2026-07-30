# TEST-DRIVEN DEVELOPMENT SPECIFICATION
# KTBMS-AI-TDD-001 — AI Assistant RAG Query

**Document ID:** `KTBMS-AI-TDD-001`  
**Version:** `1.16`  
**Date:** `2026-07-29`  
**Status:** `Reconciled to code`  

> **✅ Đối chiếu code (2026-07-29):** provider là **OpenAI** (`OpenAiChatClient`/`OpenAiEmbeddingClient`, models `text-embedding-3-small` + `gpt-4o-mini`, `integration.openai`) — không phải Gemini (SRS cũ). Test mock 2 client này. Pipeline: `disabled → guardrail → intent → dataToolRouter → FAQ → RAG → LLM → fallback`. Vector store `memory|pgvector|auto` (`RoutingVectorStore`). Đã sửa lệnh rollback §cuối (`integration/gemini` → `integration/openai`).
**Standard:** `ISO/IEC/IEEE 29119-3:2021 — Software Testing Part 3: Test Documentation`  
**Author:** `Cursor Agent — Technical Assistant`  
**Reviewed by:** `[ ] Tech Lead — Pending`  
**DPO Sign-off:** `[ ] Pending`  
**Approved by:** `[ ] Principal Architect — Pending`  
**Classification:** `Internal`  
**Tech Stack:** `Spring Boot 3.5 + JUnit 5 + Mockito`, `Java 17`

**References:**

- `02-Requirement/Report3_Software_Requirement_Specification.docx.md` — UC-AI-01, UC-AI-02, UC-AI-03, BR-66, BR-77, BR-78, BR-89, BR-99, BR-106
- `04-Implement/aiassistant/KTBMS-AI-EDS-001_rag_assistant.md` — Engineering Design Specification
- `00-Policy/PHASE-4_Test-Spec.md` — TDD template
- `00-Policy/PHASE-3_EDS.md` — EDS template

> **Quy ước TDD:** Test cases mô tả trước production code. Thứ tự: viết test → FAIL 🔴 → implement → PASS 🟢 → refactor 🔵. Test data dùng câu hỏi giả, không dùng PII thật.

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-07-26 | Cursor Agent | v1.15 — Partial reindex: `KnowledgeBaseIndexerPartialReindexTest`, import ổn định `source_ref`, `AiKnowledgeChunkServiceTest` scope SOURCE_REF/CHUNK_KEY; manual AI-UI-022 |
| 2026-07-11 | Cursor Agent | v1.14 — Phase 4 E2E: force reindex AfterCommit, role isolation tests (`AiDataToolRoleIsolationTest`), PII LLM guardrails; manual AI-UI-018..020 |
| 2026-07-11 | Cursor Agent | v1.13 — Role-scoped data tools: `SchoolTourRequestSummaryDataToolTest`, `ParentAssignedToursDataToolTest`, audience gating in `AiDataToolRouterTest`; audit `tool_code` (V30) |
| 2026-07-11 | Cursor Agent | v1.12 — Data tools pilot: `PublicTourCountDataToolTest`, `AiDataToolRouterTest`, `AiQueryServiceTest` data tool path; manual AI-UI-016 |
| 2026-07-11 | Cursor Agent | v1.10 — KB trong DB: `AiKnowledgeChunkServiceTest`, `KnowledgeChunkingService.loadClasspathMarkdownChunks`; admin chunk CRUD manual UI |
| 2026-07-11 | Cursor Agent | v1.7 — Role-aware: `AiChatRoleServiceTest`, context-aware RAG/config mocks |
| 2026-07-10 | Cursor Agent | v1.6 — SSE streaming + conversation DB; manual UI AI-UI-010/011 |
| 2026-07-10 | Cursor Agent | v1.5 — Guardrail, rate limit, query audit log tests; skill alignment |
| 2026-07-09 | Cursor Agent | v1.4 — Greeting intent, semantic FAQ, system prompt admin, RAG threshold 0.42 |
| 2026-07-08 | Cursor Agent | v1.3 — Admin chatbot policy coverage, Vietnamese response default, hidden source references on web |
| 2026-06-29 | Cursor Agent | v1.2 — Manual UI test cases cho Module 8 Web |
| 2026-06-29 | Cursor Agent | v1.1 — snapshot cache tests, UC-AI-03 response fields, OpenAI |
| 2026-06-29 | Cursor Agent | Khởi tạo TDD spec cho AI Assistant RAG module |

---

## 1. Thông tin Module

| Field | Value |
|-------|-------|
| **Feature / Gap ID** | `GAP-AI-RAG-001` |
| **Module** | `AI Assistant — RAG Query` |
| **Spec gốc** | `KTBMS-AI-EDS-001` |
| **Priority** | 🔴 P0 |
| **Sprint** | `S2 — 2026-06-29 → 2026-07-12` |
| **Milestone** | `M3 Alpha — 2026-07-11` |
| **Data Classification** | `Public` |
| **Compliance Scope** | `BR-66`, `BR-77`, `BR-78`, `BR-99`, `BR-106` |
| **Upstream Dependencies** | `VentourKids_AI_Knowledge_Base.md`, `OpenAI API` |
| **Downstream Consumers** | `ventourkid-web` AI Assistant Screen |

### 1.1 AI Generation Context (CASE 2.0)

| Field | Value |
|-------|-------|
| **AI Assisted?** | `Yes` |
| **Constraint Source** | `KTBMS-AI-EDS-001 §17`, `ADR-AI-001` → `ADR-AI-004` |
| **Constraints Injected** | No hallucination; fallback message exact; 1 Q&A = 1 chunk; exclude placeholder Extended FAQ; public endpoint; response `{ answer }` only |
| **Model** | `Composer` |
| **Trust Level** | `T2 → T3 pending Red Gate` |

---

## 2. Logic Issues Resolved

| # | Spec gốc / Thiếu sót | Thực tế / Policy | Fix áp dụng trong test |
|---|----------------------|------------------|------------------------|
| L1 | UC-AI-01 preconditions nói cần auth cho booking data | Phase 1 chỉ dùng public FAQ KB | Test public `POST /api/v1/ai/query` không cần JWT |
| L2 | KB có 150 placeholder Q&A | Chỉ index `is_placeholder=false` | Test chunk count ≈ 28 (preamble + 27 Q&A) |
| L3 | BR-106 yêu cầu disclaimer khi uncertain | Phase 1 dùng fallback message cố định | Test unknown question → exact fallback string |
| L4 | SRS dùng Gemini | Embedding + chat qua OpenAI REST | Mock `OpenAiEmbeddingClient` / `OpenAiChatClient` trong unit test |
| L5 | Response format trong EDS là `{ answer }` | Không bọc `ApiResponse` cho endpoint này | Test JSON body chỉ có field `answer` |

---

## 3. Test Design Specification (TDS)

### TDS-01 — Scope / Phạm vi

```text
AI Assistant RAG bao gồm:
├── features/aiassistant
│   ├── config — AiProperties
│   ├── dto — AiQueryRequest, AiQueryResponse, AiKnowledgeChunk*
│   ├── entity/repository — AiKnowledgeChunk, AiKnowledgeChunkRepository
│   ├── service — KnowledgeChunkingService, AiKnowledgeChunkService, RagRetrievalService, AiQueryService
│   ├── store — InMemoryVectorStore, KnowledgeBaseIndexer
│   └── controller — AiQueryController, AiChatbotAdminController (chunks CRUD)
└── integration/openai
    ├── OpenAiProperties
    ├── OpenAiEmbeddingClient
    └── OpenAiChatClient
```

### TDS-02 — Test Basis

| Source | Items Derived |
|--------|---------------|
| `UC-AI-01` | User asks question, gets answer from approved KB |
| `UC-AI-02` | Backend builds context from KB chunks |
| `UC-AI-03` | Fallback when no sufficient context |
| `BR-77` | Backend-only context assembly |
| `BR-99` | Only `question` accepted from client |
| `BR-106` | Fallback + no hallucination |
| `ADR-AI-001` | In-memory vector store |
| `ADR-AI-002` | 1 Q&A per chunk |
| `ADR-AI-003` | Similarity threshold gate |

### TDS-03 — Test Conditions

| Condition ID | Test Condition | Coverage Item | Test Cases |
|--------------|----------------|---------------|------------|
| `TC-COND-001` | Parse KB thành approved chunks | `KnowledgeChunkingService` | `AI-TC-001`, `AI-TC-002` |
| `TC-COND-002` | Exclude placeholder Extended FAQ | `KnowledgeChunkingService` | `AI-TC-002` |
| `TC-COND-003` | Cosine search returns top-K | `InMemoryVectorStore` | `AI-TC-003` |
| `TC-COND-004` | Low similarity → no LLM call | `AiQueryService` | `AI-TC-004` |
| `TC-COND-005` | High similarity → OpenAI with context | `AiQueryService` | `AI-TC-005` |
| `TC-COND-006` | Validation blank question → 400 | `AiQueryController` | `AI-TC-006` |
| `TC-COND-007` | Public access without JWT | `SecurityConfig` | `AI-TC-007` |
| `TC-COND-008` | OpenAI failure → 503 | `AiQueryService` | `AI-TC-008` |
| `TC-COND-009` | Admin disables chatbot via policy | `AiPolicyService`, `AiQueryService` | `AI-TC-009` |
| `TC-COND-010` | Seed classpath MD khi bảng chunk rỗng | `AiKnowledgeChunkService` | `AI-TC-013` |
| `TC-COND-011` | CRUD chunk trigger reindex | `AiKnowledgeChunkService` | `AI-TC-014` |
| `TC-COND-012` | Indexer load enabled chunks từ DB | `AiKnowledgeChunkService`, `KnowledgeBaseIndexer` | `AI-TC-015` |
| `TC-COND-013` | Parse markdown Q&A (seed/import) | `KnowledgeChunkingService` | `AI-TC-001`, `AI-TC-016` |

### TDS-04 — Test Techniques

| Technique | Applied To | Rationale |
|-----------|------------|-----------|
| Equivalence Partitioning | `question` length 0, 3-500, >500 | Validation boundaries |
| Boundary Value Analysis | `similarityThreshold` | RAG gate |
| Error Guessing | Off-topic questions | Anti-hallucination |

### TDS-05 — Test Data Requirements

| Fixture ID | Type | Value | Mục đích |
|-----------|------|-------|----------|
| `FX-KB-001` | Resource | `classpath:ai/test-knowledge-base.md` | Minimal KB for unit tests |
| `FX-Q-001` | Question | `What is VentourKids?` | Happy path |
| `FX-Q-002` | Question | `What is the weather on Mars?` | Fallback path |
| `FX-EMB-001` | float[] | `[1.0f, 0.0f, 0.0f]` | Mock embedding |

---

## 4. Test Case Specification

### AI-TC-001 — Parse markdown into Q&A chunks

**Severity:** `HIGH`  
**Feature Under Test:** `KnowledgeChunkingService.loadApprovedChunks()`  
**Test File:** `KnowledgeChunkingServiceTest.java`  
**TDD Phase:** 🔴 RED  
**Oracle Source:** `ADR-AI-002`

**Preconditions:**
- Test KB file with 2 sections, 3 Q&A pairs

**Expected Result (PASS):**
- Returns 3 chunks
- Each chunk has non-blank `question`, `answer`, `content`
- `placeholder=false`

**Current Status:** 🔴 Not written

---

### AI-TC-002 — Exclude Extended FAQ placeholders

**Severity:** `HIGH`  
**Feature Under Test:** `KnowledgeChunkingService`  
**Test File:** `KnowledgeChunkingServiceTest.java`  
**Oracle Source:** `KTBMS-AI-EDS-001 §ADR-AI-002`

**Expected Result (PASS):**
- Chunks with answer containing `placeholder answer representing approved` are excluded
- Production KB yields ~27 approved FAQ chunks (+ optional preamble chunk)

**Current Status:** 🔴 Not written

---

### AI-TC-003 — Vector store cosine similarity ranking

**Severity:** `HIGH`  
**Feature Under Test:** `InMemoryVectorStore.search()`  
**Test File:** `InMemoryVectorStoreTest.java`  
**Oracle Source:** `ADR-AI-001`

**Expected Result (PASS):**
- Query embedding closest to chunk A returns A as rank 1
- Results below `minScore` filtered out

**Current Status:** 🔴 Not written

---

### AI-TC-004 — Fallback when similarity below threshold

**Severity:** `CRITICAL`  
**Feature Under Test:** `AiQueryService.answerQuestion()`  
**Test File:** `AiQueryServiceTest.java`  
**Oracle Source:** `BR-106`, `ADR-AI-003`

**Preconditions:**
- Mock retrieval returns empty or score < threshold

**Expected Result (PASS):**
- Returns configured fallback message (Vietnamese default)
- `OpenAiChatClient` never called

**Current Status:** 🟢 `AiQueryServiceTest.answerQuestion_returnsUngroundedFallbackWhenNoChunksRetrieved`

---

### AI-TC-005a — Greeting intent returns welcome message

**Severity:** `HIGH`  
**Feature Under Test:** `AiChatIntentService`, `AiQueryService`  
**Test File:** `AiChatIntentServiceTest.java`, `AiQueryServiceTest.java`  
**Oracle Source:** `ADR-AI-006`

**Expected Result (PASS):**
- `xin chào`, `hello`, `hi` → `welcomeMessage` từ config
- Không gọi FAQ semantic, RAG hoặc LLM

**Current Status:** 🟢 Implemented

---

### AI-TC-005b — Semantic FAQ paraphrase match

**Severity:** `HIGH`  
**Feature Under Test:** `AiFaqService`, `AiFaqEmbeddingCache`  
**Test File:** `AiFaqServiceTest.java`  
**Oracle Source:** `ADR-AI-006`

**Expected Result (PASS):**
- Exact match không cần embed
- Paraphrase gần nghĩa → trả FAQ answer khi score ≥ `faq-similarity-threshold`

**Current Status:** 🟢 Implemented (unit level with mocks)

---

### AI-TC-005c — Admin system prompt injected into LLM call

**Severity:** `MEDIUM`  
**Feature Under Test:** `AiQueryService.buildSystemPrompt()`  
**Test File:** `AiQueryServiceTest.java`  
**Oracle Source:** `ADR-AI-006`

**Expected Result (PASS):**
- System prompt chứa nội dung admin `system_prompt` + ràng buộc bắt buộc tiếng Việt/fallback

**Current Status:** 🟢 Implemented

---

### AI-TC-005 — Answer from retrieved context via OpenAI

**Severity:** `CRITICAL`  
**Feature Under Test:** `AiQueryService.answerQuestion()`  
**Test File:** `AiQueryServiceTest.java`  
**Oracle Source:** `UC-AI-01`, `BR-77`

**Preconditions:**
- Mock retrieval returns chunk with answer about VentourKids
- Mock OpenAI returns synthesized answer

**Expected Result (PASS):**
- `OpenAiChatClient.generate()` called with system prompt containing "only"
- User prompt contains retrieved chunk text

**Current Status:** 🔴 Not written

---

### AI-TC-006 — Validation error for blank question

**Severity:** `HIGH`  
**Feature Under Test:** `POST /api/v1/ai/query`  
**Test File:** `AiQueryControllerTest.java`  
**Oracle Source:** `KTBMS-AI-EDS-001 §10`

**Expected Result (PASS):**
- HTTP 400, code `VALIDATION_FAILED`

**Current Status:** 🔴 Not written

---

### AI-TC-007 — Public access without authentication

**Severity:** `MEDIUM`  
**Feature Under Test:** `SecurityConfig`  
**Test File:** `AiQueryControllerTest.java`  
**Oracle Source:** `UC-AI-01` (Guest actor)

**Expected Result (PASS):**
- POST without Authorization → 200 (when service mocked)

**Current Status:** 🔴 Not written

---

### AI-TC-008 — OpenAI unavailable returns 503

**Severity:** `HIGH`  
**Feature Under Test:** `AiQueryService`  
**Test File:** `AiQueryServiceTest.java`  
**Oracle Source:** `KTBMS-AI-EDS-001 §10 AI_SERVICE_UNAVAILABLE`

**Expected Result (PASS):**
- `AppException` with code `AI_SERVICE_UNAVAILABLE`, HTTP 503

**Current Status:** 🔴 Not written

---

### AI-TC-009 — Disabled chatbot returns maintenance message

**Severity:** `HIGH`  
**Feature Under Test:** `AiQueryService.answerQuestion()`  
**Test File:** `AiQueryServiceTest.java`  
**Oracle Source:** `UC-ADM-03`, chatbot policy `AI_CHATBOT_ENABLED`

**Expected Result (PASS):**
- If `AI_CHATBOT_ENABLED=false`, API returns disabled message.
- Retrieval and LLM call are skipped.

**Current Status:** 🟢 Implemented

---

### AI-TC-010 — Guardrail blocks medical/legal questions

**Severity:** `HIGH`  
**Feature Under Test:** `AiGuardrailService`, `AiQueryService`  
**Test File:** `AiGuardrailServiceTest.java`, `AiQueryServiceTest.java`  
**Oracle Source:** `ADR-AI-007`

**Expected Result (PASS):**
- Câu hỏi chẩn đoán/điều trị hoặc tư vấn pháp lý → `GUARDRAIL_MESSAGE`
- Không gọi RAG hoặc LLM

**Current Status:** 🟢 Implemented

---

### AI-TC-011 — Rate limit returns 429

**Severity:** `MEDIUM`  
**Feature Under Test:** `AiQueryRateLimitService`, `AiQueryController`  
**Test File:** `AiQueryControllerTest.java` (planned integration)  
**Oracle Source:** `ADR-AI-008`

**Expected Result (PASS):**
- Vượt `AI_RATE_LIMIT` → HTTP 429, code `AUTH_RATE_LIMITED`

**Current Status:** 🔴 Integration test chưa viết (service wired, mock trong controller test)

---

### AI-TC-012 — Query audit log metadata

**Severity:** `MEDIUM`  
**Feature Under Test:** `AiChatQueryLogService`  
**Test File:** `AiQueryServiceTest.java` (verify mock)  
**Oracle Source:** `ADR-AI-009`, `BR-89`

**Expected Result (PASS):**
- Sau mỗi query, `queryLogService.log()` được gọi với `response_type`, `grounded`, `latency_ms`
- Không persist full answer

**Current Status:** 🟢 Verified via Mockito trong `AiQueryServiceTest`

---

### AI-TC-013 — Seed knowledge chunks from classpath when table empty

**Severity:** `HIGH`  
**Feature Under Test:** `AiKnowledgeChunkService.ensureSeededFromClasspath()`  
**Test File:** `AiKnowledgeChunkServiceTest.java`  
**Oracle Source:** `ADR-AI-010`, `KTBMS-AI-EDS-001 §18.2`

**Expected Result (PASS):**
- `count()=0` → parse classpath MD, insert rows `source_type=SEED`, return số chunk seeded
- `count()>0` → không insert

**Current Status:** 🟢 `ensureSeededFromClasspath_insertsWhenTableEmpty`, `ensureSeededFromClasspath_skipsWhenChunksExist`

---

### AI-TC-014 — Admin create chunk triggers reindex

**Severity:** `HIGH`  
**Feature Under Test:** `AiKnowledgeChunkService.create()`  
**Test File:** `AiKnowledgeChunkServiceTest.java`  
**Oracle Source:** `ADR-AI-010`

**Expected Result (PASS):**
- `save()` persist chunk với `chunk_key`, audience JSON
- `KnowledgeBaseIndexer.reindex()` được gọi

**Current Status:** 🟢 `create_persistsChunkAndReindexes`

---

### AI-TC-015 — Load approved chunks from DB for indexer

**Severity:** `HIGH`  
**Feature Under Test:** `AiKnowledgeChunkService.loadApprovedKnowledgeChunks()`  
**Test File:** `AiKnowledgeChunkServiceTest.java`  
**Oracle Source:** `ADR-AI-010`

**Expected Result (PASS):**
- Chỉ map rows `enabled=true`; exclude placeholder khi `excludePlaceholders=true`
- Output `KnowledgeChunk` có `content` chứa question/answer

**Current Status:** 🟢 `loadApprovedKnowledgeChunks_mapsEnabledRows`

---

### AI-TC-016 — Parse markdown into Q&A for seed/import

**Severity:** `HIGH`  
**Feature Under Test:** `KnowledgeChunkingService.loadClasspathMarkdownChunks()`  
**Test File:** `KnowledgeChunkingServiceTest.java`  
**Oracle Source:** `ADR-AI-002`, `ADR-AI-010`

**Expected Result (PASS):**
- Parse test KB thành chunks có `question`, `answer`, `audience`
- Placeholder Extended FAQ excluded khi configured

**Current Status:** 🟢 Implemented (`KnowledgeChunkingServiceTest`)

---

### AI-TC-017 — Public tour count data tool before RAG

**Severity:** `HIGH`  
**Feature Under Test:** `PublicTourCountDataTool`, `AiDataToolRouter`, `AiQueryService`  
**Test File:** `PublicTourCountDataToolTest.java`, `AiDataToolRouterTest.java`, `AiQueryServiceTest.java`  
**Oracle Source:** `ADR-AI-011`

**Expected Result (PASS):**
- Pattern "có bao nhiêu tour" / "mấy gói tour" matches `PUBLIC_TOUR_COUNT`
- Router empty when `AI_DATA_TOOLS_ENABLED=false`
- `AiQueryService` gọi LLM với facts từ `countPublished()`, không gọi RAG

**Current Status:** 🟢 Implemented

---

## 5. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED | 🟢 GREEN | 🔵 REFACTOR |
|-------|-----------|--------|----------|-------------|
| `AI-TC-001` | `KnowledgeChunkingServiceTest.java` | `[ ]` | `[ ]` | |
| `AI-TC-002` | `KnowledgeChunkingServiceTest.java` | `[ ]` | `[ ]` | |
| `AI-TC-003` | `InMemoryVectorStoreTest.java` | `[ ]` | `[ ]` | |
| `AI-TC-004` | `AiQueryServiceTest.java` | `[ ]` | `[ ]` | |
| `AI-TC-005` | `AiQueryServiceTest.java` | `[ ]` | `[ ]` | |
| `AI-TC-006` | `AiQueryControllerTest.java` | `[ ]` | `[ ]` | |
| `AI-TC-007` | `AiQueryControllerTest.java` | `[ ]` | `[ ]` | |
| `AI-TC-008` | `AiQueryServiceTest.java` | `[ ]` | `[ ]` | |
| `AI-TC-009` | `AiQueryServiceTest.java` | `[x]` | `[x]` | |
| `AI-TC-010` | `AiGuardrailServiceTest.java` | `[x]` | `[x]` | |
| `AI-TC-011` | `AiQueryControllerTest.java` | `[ ]` | `[ ]` | |
| `AI-TC-012` | `AiQueryServiceTest.java` | `[x]` | `[x]` | |
| `AI-TC-013` | `AiKnowledgeChunkServiceTest.java` | `[x]` | `[x]` | |
| `AI-TC-014` | `AiKnowledgeChunkServiceTest.java` | `[x]` | `[x]` | |
| `AI-TC-015` | `AiKnowledgeChunkServiceTest.java` | `[x]` | `[x]` | |
| `AI-TC-016` | `KnowledgeChunkingServiceTest.java` | `[x]` | `[x]` | |
| `AI-TC-017` | `PublicTourCountDataToolTest.java`, `AiQueryServiceTest.java` | `[x]` | `[x]` | |

---

## 6. Entry / Exit Criteria

### Entry Criteria

- [x] `KTBMS-AI-EDS-001` drafted
- [ ] Logic Issues (Section 2) confirmed
- [ ] `OPENAI_API_KEY` documented in `.env.example`

### Exit Criteria (DoD)

- [ ] `mvn test` — all AI module tests green
- [ ] Fallback message exact match verified
- [ ] Placeholder FAQ excluded from index
- [ ] No PII in OpenAI request payload
- [ ] `POST /api/v1/ai/query` documented in Swagger

---

## 7. Manual UI Tests (Module 8 — Web)

| TC ID | Bước | Kỳ vọng |
|-------|------|---------|
| `AI-UI-001` | Mở `/ai-assistant` (chưa đăng nhập), gửi "VentourKids là gì?" | Hiển thị câu trả lời tiếng Việt |
| `AI-UI-002` | Gửi câu hỏi ngoài KB (vd. giá cổ phiếu) | Fallback message + hướng dẫn liên hệ |
| `AI-UI-003` | Đăng nhập → menu **Trợ lý AI** → `/assistant` | Chat hoạt động trong dashboard layout |
| `AI-UI-004` | Gửi câu hỏi rỗng / > 500 ký tự | Toast validation, không gọi API |
| `AI-UI-005` | Click chip gợi ý câu hỏi | Tự động gửi và hiển thị phản hồi |
| `AI-UI-006` | Sau khi AI trả lời | Không hiển thị source disclaimer và danh sách source trong bubble chat |
| `AI-UI-007` | Refresh trang sau khi chat | Messages khôi phục từ server theo `sessionId` |
| `AI-UI-008` | Admin tắt chatbot (`enabled=false`) | Widget ẩn; trang `/ai-assistant` hiển thị thông báo tạm dừng |
| `AI-UI-009` | Gửi >30 câu hỏi/phút | Toast lỗi rate limit (429) |
| `AI-UI-010` | Gửi câu hỏi RAG | Phản hồi hiện dần từng đoạn (SSE token) |
| `AI-UI-011` | Hỏi tiếp câu thứ hai liên quan | Bot nhớ ngữ cảnh turn trước (multi-turn) |
| `AI-UI-012` | Đăng nhập **Phụ huynh** → mở chat trống | Welcome có "quý phụ huynh"; chip gợi ý về liên kết con; badge "Phụ huynh" |
| `AI-UI-013` | Đăng nhập **Đại diện nhà trường** → hỏi "tôi có thể làm gì" | Xưng hô quý thầy/cô; gợi ý tour trường; RAG ưu tiên chunk `school_representative` |
| `AI-UI-014` | Admin → **Knowledge chunks** → sửa answer một chunk → Lưu | Toast thành công; chat user nhận câu trả lời mới sau reindex |
| `AI-UI-015` | Admin → **Import markdown** upload file `.md` | Chunks `IMPORT` xuất hiện trong tab Knowledge chunks |
| `AI-UI-016` | Bật policy `AI_DATA_TOOLS_ENABLED=true` → hỏi "có bao nhiêu tour" (guest hoặc user) | Trả lời tiếng Việt có số gói tour PUBLISHED; không gọi RAG fallback |
| `AI-UI-017` | Policy `AI_DATA_TOOLS_ENABLED=false` → hỏi "mấy gói tour" | Không dùng data tool; đi FAQ/RAG/fallback như cũ |
| `AI-UI-018` | **E2E role isolation** — lần lượt guest / phụ huynh / đại diện trường (JWT riêng), policy data tools bật | Guest: "có bao nhiêu tour" → `PUBLIC_TOUR_COUNT`; Parent: "tour con tôi" → `PARENT_ASSIGNED_TOURS`; School rep: "yêu cầu tour trường tôi" → `SCHOOL_TOUR_REQUEST_SUMMARY`; không trả facts của role khác |
| `AI-UI-019` | **PII** — sau data-tool query, kiểm tra `audit_logs` (`domain=AI`, `action=QUERY`) | Chỉ `tool_code` trong payload + question trong `reason`; không facts nhạy cảm; câu trả lời chat không lộ email/SĐT/UUID học sinh khác |
| `AI-UI-020` | Admin sửa answer chunk → đợi ~10s (reindex OpenAI) → hỏi lại cùng câu | RAG trả nội dung answer **mới** (không còn bản cũ trong vector store) |
| `AI-UI-021` | So sánh số "có bao nhiêu tour" với `SELECT count(*) FROM tour_packages WHERE status='PUBLISHED'` | Số khớp DB tại thời điểm truy vấn |
| `AI-UI-022` | Import `Parent_FAQ.md` → sửa file → import lại cùng tên → hỏi câu trong file | Chỉ chunks `source_ref=parent-faq` đổi; câu trả lời phản ánh nội dung mới; không cần Reindex all |

---

## 8. Rollback Plan

```bash
git checkout -- 05-Development/ventourkid-api/src/main/java/com/ventourkids/features/aiassistant
git checkout -- 05-Development/ventourkid-api/src/main/java/com/ventourkids/integration/openai
git checkout -- 05-Development/ventourkid-api/src/main/resources/ai
```

---

## 9. CASE 2.0 Anti-Pattern Detection

| AP-ID | Check | Status |
|-------|-------|--------|
| AP-AI-001 | TC references ADR/BR | ☐ |
| AP-AI-002 | Red gate before implement | ☐ |
| AP-AI-005 | No hallucinated imports | ☐ |

---

*KTBMS-AI-TDD-001 — AI Assistant RAG Query*
