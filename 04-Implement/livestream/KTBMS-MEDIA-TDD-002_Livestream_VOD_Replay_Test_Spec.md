# TEST-DRIVEN DEVELOPMENT SPECIFICATION TEMPLATE
# Mẫu Đặc tả Kiểm thử Hướng Phát triển

**Document ID:** `KTBMS-MEDIA-TDD-002`
**Version:** `1.1`
**Date:** `2026-07-29`
**Status:** `Reconciled to code`

> **✅ Đối chiếu code (2026-07-29):** VOD replay khớp `LivestreamController` (`/{tourId}/replays`, `/replays/recent`, `/sessions/{id}/replay-url` presigned 2h) + Egress webhook → S3. Error `LIV-007`/`LIV-008`. Consent gate `LIVESTREAM_ACCESS` cho phụ huynh đã BỎ (f99f132) — quyền xem replay theo parent-link + audience scope. Xem `KTBMS-MEDIA-IMP-003` v1.1.
**Standard:** ISO/IEC/IEEE 29119-3:2021 — Software Testing Part 3: Test Documentation
**Author:** `Antigravity — AI Engineer`
**Reviewed by:** `[ ] [Tech Lead] — Pending`
**DPO Sign-off:** `[ ] Pending`
**Approved by:** `[ ] Pending`
**Classification:** `Internal — Confidential`

**References:**
- `04-Implement/KTBMS-MEDIA-IMP-001_Media_LiveStream_Workflow.md` — Livestream Core Spec
- `04-Implement/livestream/KTBMS-MEDIA-IMP-003_Livestream_VOD_Replay_EDS.md` — Technical Specification (EDS)
- `00-Policy/PHASE-3_EDS.md` §13 — Test scenario template
- `ADR-VOD-001`, `ADR-VOD-002` — Architecture decisions

> **Quy ước TDD:** Tài liệu này mô tả test cases TRƯỚC khi viết production code.
> Thứ tự bắt buộc: viết test → chạy → xác nhận FAIL 🔴 → implement → PASS 🟢 → refactor 🔵.
> Không mark test là ✅ nếu test chưa xanh.
> Test data dùng dữ liệu SYNTHETIC. Không dùng PII thật (video thật có hình trẻ em).

---

## CHANGELOG

> **Policy 4.4 — Immutable History:** Không bao giờ xóa thông tin cũ.

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| `2026-07-20` | `Antigravity` | Khởi tạo tài liệu — TDD spec cho Livestream VOD Replay (xem lại video sau livestream) |

---

## MỤC LỤC

1. [Thông tin Module](#1-thông-tin-module)
   - 1.1 [AI Generation Context (CASE 2.0)](#11-ai-generation-context-case-20)
2. [Logic Issues Resolved](#2-logic-issues-resolved)
3. [Test Design Specification (TDS)](#3-test-design-specification-tds)
4. [Test Case Specification](#4-test-case-specification)
   - Props Isolation Boilerplate
5. [Red-Green-Refactor Tracker](#5-red-green-refactor-tracker)
   - 5.1 [Red Gate Protocol (CASE 2.0)](#51-red-gate-protocol-case-20--gate-2)
6. [Entry / Exit Criteria](#6-entry--exit-criteria)
7. [Rollback Plan](#7-rollback-plan)
8. [CASE 2.0 Anti-Pattern Detection](#8-case-20-anti-pattern-detection-ai-assisted-tcs)

---

## 1. Thông tin Module

| Field | Value |
|-------|-------|
| **Feature / Gap ID** | `LIVESTREAM-VOD-001` |
| **Module** | `Livestream VOD Replay — Media & Broadcasting` |
| **Spec gốc** | `KTBMS-MEDIA-IMP-003` |
| **Priority** | 🟠 P1 |
| **Sprint** | `S4 (2026-07-14 → 2026-07-27)` |
| **Milestone** | `M4 Beta` |
| **Data Classification** | `Confidential` (video chứa hình ảnh trẻ em) |
| **Compliance Scope** | `GDPR Art. 32` / `PDPA` |
| **Upstream Dependencies** | `LiveKit Egress Webhook`, `Amazon S3`, `LivestreamSession entity` |
| **Downstream Consumers** | `Frontend Web ReplayHistoryPage`, `ReplayPlayerPage` |

### 1.1 AI Generation Context (CASE 2.0)

| Field | Value |
|-------|-------|
| **AI Assisted?** | `Yes` |
| **Constraint Source** | `KTBMS-MEDIA-IMP-003 §17`, `ADR-VOD-001`, `ADR-VOD-002` |
| **Constraints Injected** | C1 (s3Key format), C2 (URL TTL 2h), C3 (ENDED only), C4 (LIV-008 on null s3Url), C5 (try-with-resources), C6 (durationSeconds calc), C7 (credentials from @Value) |
| **Model** | `Gemini 2.5 Pro` |
| **Trust Level** | `T2 → T3 (pending Red Gate §5.1)` |

---

## 2. Logic Issues Resolved

> **Bắt buộc điền trước khi viết test.**
> Liệt kê mọi sai lệch giữa spec thiết kế và codebase thực tế.

| # | Spec gốc (sai / thiếu) | Thực tế (schema / policy) | Fix áp dụng trong test |
|---|------------------------|--------------------------|------------------------|
| L1 | s3Url tưởng là full HTTPS URL (`https://bucket.s3.../key`) | LiveKit webhook trả về `r.getFilename()` = S3 key (`recordings/tour-id/file.mp4`) | Test verify `getReplayPresignedUrl()` truyền giá trị s3Url nguyên vẹn vào `GetObjectRequest.key()` — không parse hay transform |
| L2 | Spec ban đầu không rõ trạng thái `ENDED_WITH_RECORDING` | Không có enum riêng — là logic UI: `status=ENDED AND s3Url IS NOT NULL` | Test `hasRecording = (s3Url != null && !s3Url.isBlank())` — field tính toán trong DTO, không lưu DB |
| L3 | durationSeconds tính từ âm nếu endedAt < startedAt (bug tiềm ẩn) | Không có validation thứ tự thời gian trong entity | Test edge case: endedAt null → durationSeconds = -1; startedAt null → -1; cả hai null → -1 |
| L4 | S3Presigner tưởng có thể inject làm Spring Bean | AWS SDK v2 S3Presigner là AutoCloseable — phải dùng try-with-resources | Test mock strategy: mock `S3Presigner.builder()` static method hoặc dùng integration test với minio container |

---

## 3. Test Design Specification (TDS)

### TDS-01 — Scope / Phạm vi

```
VOD Replay Module bao gồm các layer:
├── Service (Business Logic)
│   ├── getReplaySessions(UUID tourId) — query + map
│   └── getReplayPresignedUrl(UUID sessionId) — S3Presigner
├── Repository
│   └── findAllByTourIdAndStatusOrderByEndedAtDesc()
├── Controller (API Endpoints)
│   ├── GET /{tourId}/replays
│   └── GET /sessions/{sessionId}/replay-url
└── Frontend (React Components)
    ├── useReplaySessions hook
    ├── useReplayPlayer hook
    ├── ReplayHistoryPage component
    └── ReplayPlayerPage component
```

### TDS-02 — Test Basis / Cơ sở Kiểm thử

| Source | Items Derived |
|--------|--------------|
| `UC-LIV-03` | Xem lại bản ghi Livestream — session ENDED, s3Url có giá trị |
| `UC-LIV-04` | Sinh presigned URL an toàn — TTL 2 giờ, không expose S3 key |
| `ADR-VOD-001` | S3Presigner thay vì public URL — presigned URL có chữ ký |
| `ADR-VOD-002` | s3Url là S3 key, không phải HTTPS URL |
| `BR-VOD-001` | URL TTL = 2 giờ |
| `BR-VOD-002` | Chỉ session ENDED có trong danh sách |
| `KTBMS-MEDIA-IMP-003 §10` | Error codes LIV-007, LIV-008 |

### TDS-03 — Test Conditions and Coverage Items

| Condition ID | Test Condition | Coverage Item | Test Cases |
|-------------|---------------|---------------|-----------|
| TC-COND-001 | Session ENDED + s3Url hợp lệ → replay sẵn sàng | `getReplayPresignedUrl()` | `VOD-TC-001`, `VOD-TC-INT-001` |
| TC-COND-002 | Session ENDED + s3Url = null → recording chưa xong | `getReplayPresignedUrl()` | `VOD-TC-002` |
| TC-COND-003 | Session không tồn tại → 404 | `getReplayPresignedUrl()` | `VOD-TC-003` |
| TC-COND-004 | Tour có nhiều session ENDED → sắp xếp mới nhất trước | `getReplaySessions()` | `VOD-TC-004` |
| TC-COND-005 | Tour không có session ENDED → trả về [] | `getReplaySessions()` | `VOD-TC-005` |
| TC-COND-006 | Tính durationSeconds từ startedAt/endedAt | `mapReplaySession()` | `VOD-TC-006` |
| TC-COND-007 | Unauthenticated access → 401 | API Endpoints | `VOD-TC-SEC-001` |
| TC-COND-008 | presignedUrl bắt đầu bằng https:// | `getReplayPresignedUrl()` | `VOD-TC-001` |
| TC-COND-009 | presignedUrl chứa X-Amz-Expires=7200 | `getReplayPresignedUrl()` | `VOD-TC-INT-001` |
| TC-COND-010 | Frontend hook useReplayPlayer staleTime = 90 phút | `useReplayPlayer.js` | `VOD-TC-FE-001` |

### TDS-04 — Test Techniques / Kỹ thuật Kiểm thử

| Technique (ISO 29119-4) | Applied To | Rationale |
|------------------------|------------|-----------| 
| Equivalence Partitioning | s3Url: null / empty / valid key | Các nhóm đầu vào dẫn đến hành vi khác nhau |
| Boundary Value Analysis | durationSeconds: startedAt=null, endedAt=null, cả hai valid | Edge cases tính thời lượng |
| State Transition Testing | LivestreamStatus: LIVE → ENDED → s3Url set | Kiểm tra chuyển trạng thái ảnh hưởng replay availability |
| Error Guessing | s3Key rỗng, s3Key là full URL (s3://...), sessionId không hợp lệ | Lỗi thường gặp từ input sai |

### TDS-05 — Test Data Requirements

| Fixture ID | Type | Value / Logic | Mục đích |
|-----------|------|---------------|---------| 
| `FX-VOD-001` | DB seed | `{ id: 'session-with-rec', tourId: 'tour-001', status: 'ENDED', s3Url: 'recordings/tour-001/test.mp4', startedAt: T-2h, endedAt: T-30m }` | Happy path — có recording |
| `FX-VOD-002` | DB seed | `{ id: 'session-no-rec', tourId: 'tour-001', status: 'ENDED', s3Url: null, endedAt: T-1h }` | Recording chưa sẵn sàng |
| `FX-VOD-003` | DB seed | `{ id: 'session-live', tourId: 'tour-001', status: 'LIVE', s3Url: null }` | Session đang phát — không được hiện trong replay list |
| `FX-VOD-004` | DB seed | `{ id: 'session-tour-002', tourId: 'tour-002', status: 'ENDED', s3Url: 'recordings/tour-002/test.mp4' }` | Tour khác — không được lẫn vào |
| `FX-VOD-005` | DB seed | 3 session ENDED của tour-001 với endedAt: T-10m, T-1h, T-3h | Test thứ tự sắp xếp |
| `FX-VOD-006` | env | `aws.access-key=test-key, aws.secret-key=test-secret, aws.region=ap-southeast-1, aws.bucket-name=test-bucket` | AWS credentials cho integration test |
| `FX-VOD-007` | JWT | `{ sub: 'parent-001', role: 'PARENT' }` | Auth context |
| `FX-VOD-008` | JWT | `{ sub: 'admin-001', role: 'ADMIN' }` | Auth context admin |

---

## 4. Test Case Specification

> **TC ID format:** `VOD-TC-[NNN]`
> **Severity:** CRITICAL / HIGH / MEDIUM / LOW
> **Status:** 🔴 Not written / 🟡 Written-failing / 🟢 Passing

### Props Isolation Boilerplate (CASE 2.0 — BẮT BUỘC)

> ⭐ Mỗi test PHẢI tạo fresh instance qua factory. Không shared mutable state giữa các test.

```java
// ═══════════════════════════════════════════════════════════════
// CASE 2.0 — Props Isolation Pattern (Java / Spring Boot Test)
// ═══════════════════════════════════════════════════════════════

// Base props cho LivestreamSession — đồng bộ với FX-VOD-001
private static final UUID TOUR_ID_001 = UUID.fromString("aaaaaaaa-0000-0000-0000-000000000001");
private static final UUID SESSION_WITH_REC = UUID.fromString("bbbbbbbb-0000-0000-0000-000000000001");
private static final String VALID_S3_KEY = "recordings/tour-001/test.mp4";

// Factory — tạo entity mới mỗi test (không share)
private LivestreamSession makeSession(Consumer<LivestreamSession> overrides) {
    LivestreamSession s = new LivestreamSession();
    s.setId(UUID.randomUUID());
    s.setTourId(TOUR_ID_001);
    s.setGuideId(UUID.randomUUID());
    s.setStatus(LivestreamStatus.ENDED);
    s.setS3Url(VALID_S3_KEY);
    s.setStartedAt(Instant.now().minus(2, ChronoUnit.HOURS));
    s.setEndedAt(Instant.now().minus(30, ChronoUnit.MINUTES));
    s.setTitle("Test Session");
    if (overrides != null) overrides.accept(s);
    return s;
}
```

```javascript
// ═══════════════════════════════════════════════════════════════
// CASE 2.0 — Props Isolation Pattern (Frontend / React Testing)
// ═══════════════════════════════════════════════════════════════

const baseReplaySession = {
  id: 'session-uuid-001',
  tourId: 'tour-uuid-001',
  guideId: 'guide-uuid-001',
  title: 'Test Session',
  description: null,
  thumbnailUrl: null,
  startedAt: '2026-07-20T07:00:00.000Z',
  endedAt: '2026-07-20T09:30:00.000Z',
  durationSeconds: 9000,
  hasRecording: true,
};

const makeReplaySession = (overrides = {}) => ({ ...baseReplaySession, ...overrides });

const baseReplayUrl = {
  sessionId: 'session-uuid-001',
  presignedUrl: 'https://test-bucket.s3.ap-southeast-1.amazonaws.com/recordings/test.mp4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Expires=7200',
  expiresAt: new Date(Date.now() + 2 * 60 * 60 * 1000).toISOString(),
  title: 'Test Session',
  startedAt: '2026-07-20T07:00:00.000Z',
  endedAt: '2026-07-20T09:30:00.000Z',
  durationSeconds: 9000,
};

const makeReplayUrl = (overrides = {}) => ({ ...baseReplayUrl, ...overrides });
```

---

### VOD-TC-001 — `getReplayPresignedUrl` happy path: session có s3Url hợp lệ

**Severity:** `HIGH`
**Feature Under Test:** `LivestreamService.getReplayPresignedUrl(UUID sessionId)`
**Test File:** `src/test/java/com/ventourkids/features/livestream/service/LivestreamServiceVODTest.java`
**TDD Phase:** 🔴 RED — chưa chạy
**Condition Ref:** `TC-COND-001`, `TC-COND-008`
**Oracle Source:** `ADR-VOD-001 §Decision` (presigned URL với Sig V4), `BR-VOD-001` (TTL 2h)

**Preconditions:**
- FX-VOD-001 đã seed vào DB test (hoặc mock repository)
- AWS credentials giả được cấu hình (`FX-VOD-006`)
- LocalStack hoặc MinIO đang chạy (integration test) / mock S3Presigner (unit test)

**Test Steps:**
1. **Arrange:** Mock `sessionRepository.findById(SESSION_WITH_REC)` → trả về `makeSession(null)` (s3Url = `VALID_S3_KEY`)
2. **Act:** Gọi `livestreamService.getReplayPresignedUrl(SESSION_WITH_REC)`
3. **Assert:**
   - `result.presignedUrl()` bắt đầu bằng `"https://"`
   - `result.sessionId()` = `SESSION_WITH_REC`
   - `result.durationSeconds()` = 90 * 60 = 5400 (±10s)
   - `result.expiresAt()` nằm trong khoảng [now+1h50m, now+2h10m]
   - `result.title()` = `"Test Session"`

**Expected Result (PASS):**
- `ReplayUrlResponse` không null, `presignedUrl` là HTTPS URL hợp lệ
- `expiresAt` = khoảng 2 giờ sau thời điểm gọi

**Expected Result (FAIL — dấu hiệu lỗi):**
- `NullPointerException` → s3Key null được truyền vào S3Presigner
- `IllegalArgumentException` → bucket/key không hợp lệ
- URL bắt đầu bằng `s3://` → đang truyền full URI thay vì key

**Current Status:** 🔴 Not written
**Implementation Note:** Mock `S3Presigner.builder()` bằng PowerMock hoặc tách interface `PresignerFactory` để dễ test. Hoặc dùng integration test với LocalStack S3.

---

### VOD-TC-002 — `getReplayPresignedUrl` error path: s3Url = null → LIV-008

**Severity:** `HIGH`
**Feature Under Test:** `LivestreamService.getReplayPresignedUrl(UUID sessionId)`
**Test File:** `src/test/java/com/ventourkids/features/livestream/service/LivestreamServiceVODTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-002`
**Oracle Source:** `KTBMS-MEDIA-IMP-003 §10` Error Code LIV-008, `C4` (không silent fail)

**Preconditions:**
- FX-VOD-002 seed (session ENDED, s3Url = null)

**Test Steps:**
1. **Arrange:** Mock `sessionRepository.findById(SESSION_NO_REC)` → `makeSession(s -> s.setS3Url(null))`
2. **Act:** Gọi `livestreamService.getReplayPresignedUrl(SESSION_NO_REC)` — expect exception
3. **Assert:**
   - `AppException` được ném
   - `exception.getCode()` = `"LIV-008"`
   - `exception.getHttpStatus()` = `HttpStatus.NOT_FOUND` (404)
   - Message chứa "not ready"

**Expected Result (PASS):**
- `AppException` với code `LIV-008` và status 404

**Expected Result (FAIL — dấu hiệu lỗi):**
- Không ném exception → trả về null hoặc URL rỗng
- Ném `NullPointerException` thay vì `AppException` (lỗi handling thiếu)

**Current Status:** 🔴 Not written

---

### VOD-TC-003 — `getReplayPresignedUrl` error path: session không tồn tại → LIV-007

**Severity:** `HIGH`
**Feature Under Test:** `LivestreamService.getReplayPresignedUrl(UUID sessionId)`
**Test File:** `src/test/java/com/ventourkids/features/livestream/service/LivestreamServiceVODTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-003`
**Oracle Source:** `KTBMS-MEDIA-IMP-003 §10` Error Code LIV-007

**Test Steps:**
1. **Arrange:** Mock `sessionRepository.findById(NON_EXISTENT_ID)` → `Optional.empty()`
2. **Act:** Gọi `getReplayPresignedUrl(NON_EXISTENT_ID)` — expect exception
3. **Assert:** `AppException` với code `"LIV-007"`, status 404

**Expected Result (PASS):** `AppException(LIV-007, 404)`

**Expected Result (FAIL):** `NoSuchElementException` không được wrap vào `AppException`

**Current Status:** 🔴 Not written

---

### VOD-TC-004 — `getReplaySessions` trả về đúng thứ tự, đúng tour, đúng status

**Severity:** `HIGH`
**Feature Under Test:** `LivestreamService.getReplaySessions(UUID tourId)`
**Test File:** `src/test/java/com/ventourkids/features/livestream/service/LivestreamServiceVODTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-004`
**Oracle Source:** `BR-VOD-002` (chỉ ENDED), `UC-LIV-03` (mới nhất trước)

**Preconditions:**
- FX-VOD-005: 3 session ENDED của tour-001 với endedAt T-10m, T-1h, T-3h

**Test Steps:**
1. **Arrange:** Mock `repository.findAllByTourIdAndStatusOrderByEndedAtDesc(TOUR_ID_001, ENDED)` → list 3 session theo thứ tự [T-10m, T-1h, T-3h]
2. **Act:** Gọi `getReplaySessions(TOUR_ID_001)`
3. **Assert:**
   - Kết quả có 3 phần tử
   - Phần tử 0 có `endedAt` gần nhất (T-10m)
   - Phần tử 2 có `endedAt` cũ nhất (T-3h)
   - Không có session của `TOUR_ID_002` trong kết quả
   - `hasRecording` đúng với từng session (true nếu s3Url != null)

**Expected Result (PASS):**
- List 3 ReplaySessionResponse, sắp xếp mới nhất trước

**Expected Result (FAIL):**
- List không sắp xếp đúng thứ tự
- List chứa session của tour khác

**Current Status:** 🔴 Not written

---

### VOD-TC-005 — `getReplaySessions` trả về danh sách rỗng khi không có session ENDED

**Severity:** `MEDIUM`
**Feature Under Test:** `LivestreamService.getReplaySessions(UUID tourId)`
**Test File:** `src/test/java/com/ventourkids/features/livestream/service/LivestreamServiceVODTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-005`
**Oracle Source:** `UC-LIV-03`

**Test Steps:**
1. **Arrange:** Mock repository trả về `List.of()` (empty list)
2. **Act:** Gọi `getReplaySessions(TOUR_ID_NO_ENDED)`
3. **Assert:** Result là empty list (`result.size() == 0`), không phải null, không throw exception

**Current Status:** 🔴 Not written

---

### VOD-TC-006 — `mapReplaySession` tính durationSeconds đúng, xử lý null

**Severity:** `MEDIUM`
**Feature Under Test:** `LivestreamService.mapReplaySession(LivestreamSession)` (private — test qua `getReplaySessions`)
**Test File:** `src/test/java/com/ventourkids/features/livestream/service/LivestreamServiceVODTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-006`
**Oracle Source:** `KTBMS-MEDIA-IMP-003 §8.1` (C6: durationSeconds = endedAt - startedAt, -1 nếu null)

**Test Steps:**

*Case A: cả hai có giá trị*
1. **Arrange:** Session với `startedAt = T`, `endedAt = T + 5400s`
2. **Act:** Gọi `getReplaySessions()` → lấy phần tử đầu
3. **Assert:** `result.durationSeconds() == 5400`

*Case B: endedAt = null*
1. **Arrange:** Session với `endedAt = null`
2. **Assert:** `result.durationSeconds() == -1`

*Case C: startedAt = null*
1. **Arrange:** Session với `startedAt = null`
2. **Assert:** `result.durationSeconds() == -1`

**Expected Result (PASS):** Đúng seconds hoặc -1 theo cases
**Expected Result (FAIL):** `NullPointerException` khi endedAt hoặc startedAt là null

**Current Status:** 🔴 Not written

---

### VOD-TC-007 — `hasRecording` field logic đúng trong DTO

**Severity:** `MEDIUM`
**Feature Under Test:** `LivestreamService.mapReplaySession()` — field `hasRecording`
**Test File:** `src/test/java/com/ventourkids/features/livestream/service/LivestreamServiceVODTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-001`, `TC-COND-002`
**Oracle Source:** `KTBMS-MEDIA-IMP-003 §7.3` (`hasRecording = s3Url != null && !s3Url.isBlank()`)

| s3Url value | Expected `hasRecording` |
|-------------|------------------------|
| `"recordings/tour/test.mp4"` | `true` |
| `null` | `false` |
| `""` (empty string) | `false` |
| `"  "` (blank string) | `false` |

**Current Status:** 🔴 Not written

---

### SECURITY TEST CASES

---

### VOD-TC-SEC-001 — Unauthenticated access → 401

**Severity:** `CRITICAL`
**OWASP:** `A01:2021 — Broken Access Control`
**CWE:** `CWE-285 — Improper Authorization`
**Legal:** `GDPR Art. 32 — Security of processing`
**Feature Under Test:** `GET /api/v1/livestreams/{tourId}/replays`, `GET /api/v1/livestreams/sessions/{sessionId}/replay-url`
**Test File:** `src/test/java/com/ventourkids/features/livestream/controller/LivestreamControllerVODSecurityTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-007`

**Preconditions:**
- Spring Security filter chain đang hoạt động

**Test Steps (Attack Simulation):**
1. **Arrange:** Không có Authorization header
2. **Act A:** `GET /api/v1/livestreams/{tourId}/replays` (không có JWT)
3. **Act B:** `GET /api/v1/livestreams/sessions/{sessionId}/replay-url` (không có JWT)
4. **Assert A+B:** Response status = 401

**Expected Result (PASS = hệ thống an toàn):**
- `401 Unauthorized` cho cả 2 endpoints

**Expected Result (FAIL = lỗ hổng tồn tại):**
- `200 OK` với data trả về (video accessible không cần auth)
- `404 Not Found` (endpoint tồn tại nhưng không protect)

**Current Status:** 🔴 Not written

---

### VOD-TC-SEC-002 — Presigned URL không chứa S3 credentials dạng plaintext

**Severity:** `HIGH`
**OWASP:** `A02:2021 — Cryptographic Failures`
**CWE:** `CWE-312 — Cleartext Storage of Sensitive Information`
**Legal:** `GDPR Art. 32`
**Feature Under Test:** `LivestreamController.getReplayPresignedUrl()` — response schema
**Test File:** `src/test/java/com/ventourkids/features/livestream/controller/LivestreamControllerVODSecurityTest.java`
**TDD Phase:** 🔴 RED

**Test Steps:**
1. **Arrange:** Session với s3Url hợp lệ, AWS credentials trong env
2. **Act:** Gọi `GET /api/v1/livestreams/sessions/{sessionId}/replay-url` với JWT hợp lệ
3. **Assert:**
   - `data.presignedUrl` bắt đầu bằng `"https://"`
   - `data.presignedUrl` KHÔNG chứa `awsAccessKey` dạng plain text
   - Response không chứa field `s3Url` hoặc S3 key gốc
   - Response không chứa `awsSecretKey`

**Expected Result (PASS = an toàn):**
- URL là HTTPS presigned URL với query params AWS Sig V4 (không phải plaintext credentials)

**Expected Result (FAIL = lỗ hổng):**
- Response chứa `"s3Url": "recordings/..."` (expose S3 internal path)
- URL chứa access key rõ ràng

**Current Status:** 🔴 Not written

---

### INTEGRATION TEST CASES

---

### VOD-TC-INT-001 — End-to-end: Webhook set s3Url → Replay available → Presigned URL playable

**Severity:** `HIGH`
**Feature Under Test:** Full flow: `handleEgressEndedWebhook` → `getReplaySessions` → `getReplayPresignedUrl`
**Test File:** `src/test/java/com/ventourkids/features/livestream/integration/VODReplayIntegrationTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-001`, `TC-COND-009`

**Preconditions:**
- PostgreSQL container running (Testcontainers auto-start)
- LocalStack S3 container running (hoặc MinIO) với bucket `test-bucket`
- Session seed: `{ id: SESSION_A, tourId: TOUR_001, status: ENDED, s3Url: null }`
- File test MP4 upload sẵn lên LocalStack bucket tại key `recordings/tour-001/test.mp4`

**Test Steps:**
1. **Seed:** Insert session với `s3Url = null` vào DB
2. **Act 1:** Simulate webhook `handleEgressEndedWebhook(SESSION_A.egressId, "recordings/tour-001/test.mp4")`
3. **Assert 1:** `sessionRepository.findById(SESSION_A).s3Url == "recordings/tour-001/test.mp4"`
4. **Act 2:** `GET /api/v1/livestreams/{TOUR_001}/replays` → session-A có `hasRecording = true`
5. **Act 3:** `GET /api/v1/livestreams/sessions/{SESSION_A}/replay-url`
6. **Assert 3:**
   - Response 200
   - `data.presignedUrl` bắt đầu bằng `"https://"`
   - `data.presignedUrl` chứa `X-Amz-Expires=7200`
   - HTTP GET tới `presignedUrl` trả về 200 (file tồn tại trong LocalStack)

**Expected Result (PASS):**
- DB có s3Url sau webhook
- API trả về presignedUrl có thể dùng để tải video

**Expected Result (FAIL):**
- s3Url vẫn null sau webhook
- presignedUrl không hợp lệ (404 từ S3)

```java
// DB Assertion
LivestreamSession session = sessionRepository.findById(SESSION_A).orElseThrow();
assertThat(session.getS3Url()).isEqualTo("recordings/tour-001/test.mp4");

// URL Validity Assertion (LocalStack)
String presignedUrl = replayUrlResponse.presignedUrl();
HttpClient client = HttpClient.newHttpClient();
HttpResponse<Void> videoResponse = client.send(
    HttpRequest.newBuilder(URI.create(presignedUrl)).GET().build(),
    HttpResponse.BodyHandlers.discarding());
assertThat(videoResponse.statusCode()).isEqualTo(200);
```

**Current Status:** 🔴 Not written

---

### VOD-TC-INT-002 — Repository query đúng khi có nhiều tours và trạng thái khác nhau

**Severity:** `MEDIUM`
**Feature Under Test:** `LivestreamSessionRepository.findAllByTourIdAndStatusOrderByEndedAtDesc()`
**Test File:** `src/test/java/com/ventourkids/features/livestream/repository/LivestreamSessionRepositoryTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-004`, `TC-COND-005`

**Test Steps:**
1. **Seed:** Insert FX-VOD-001, FX-VOD-002, FX-VOD-003, FX-VOD-004 (các session từ TDS-05)
2. **Act:** `repository.findAllByTourIdAndStatusOrderByEndedAtDesc(TOUR_ID_001, ENDED)`
3. **Assert:**
   - Kết quả chỉ chứa session của TOUR_ID_001
   - Không chứa session status LIVE (FX-VOD-003)
   - Không chứa session của TOUR_ID_002 (FX-VOD-004)
   - Thứ tự: FX-VOD-001 (endedAt T-30m) trước FX-VOD-002 (endedAt T-1h)

```java
// DB Assertion
List<LivestreamSession> results = repository
    .findAllByTourIdAndStatusOrderByEndedAtDesc(TOUR_ID_001, LivestreamStatus.ENDED);

assertThat(results).hasSize(2);
assertThat(results.get(0).getId()).isEqualTo(SESSION_WITH_REC_ID);
assertThat(results.stream().map(LivestreamSession::getTourId))
    .containsOnly(TOUR_ID_001);
assertThat(results.stream().map(LivestreamSession::getStatus))
    .containsOnly(LivestreamStatus.ENDED);
```

**Current Status:** 🔴 Not written

---

### FRONTEND TEST CASES

---

### VOD-TC-FE-001 — `useReplayPlayer` hook có staleTime = 90 phút

**Severity:** `MEDIUM`
**Feature Under Test:** `useReplayPlayer.js` — React Query configuration
**Test File:** `src/features/livestream/hooks/__tests__/useReplayPlayer.test.js`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-010`
**Oracle Source:** `ADR-VOD-001` — presigned URL TTL 2h, refresh trước 30 phút

**Test Steps:**
1. **Arrange:** Import hook, setup QueryClient wrapper
2. **Act:** Render hook với valid `sessionId`
3. **Assert:**
   - `queryClient.getQueryCache().find([key])?.options?.staleTime === 5_400_000` (90 * 60 * 1000)

**Current Status:** 🔴 Not written

---

### VOD-TC-FE-002 — `ReplayHistoryPage` hiển thị "Đang xử lý…" khi `hasRecording = false`

**Severity:** `MEDIUM`
**Feature Under Test:** `ReplayHistoryPage.jsx` — `ReplayCard` component
**Test File:** `src/features/livestream/pages/__tests__/ReplayHistoryPage.test.jsx`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-002`
**Oracle Source:** UI spec trong `KTBMS-MEDIA-UI-001` §placeholder state

**Preconditions:**
- Mock `useReplaySessions` trả về `[makeReplaySession({ hasRecording: false, thumbnailUrl: null })]`

**Test Steps:**
1. **Arrange:** Mock hook với session không có recording
2. **Act:** Render `ReplayHistoryPage`
3. **Assert:**
   - Text "Đang xử lý…" hiển thị trong card
   - Card không có `cursor: pointer` style (không clickable)
   - Nút Play KHÔNG hiển thị

**Current Status:** 🔴 Not written

---

### VOD-TC-FE-003 — `ReplayHistoryPage` navigate đúng khi click card có recording

**Severity:** `HIGH`
**Feature Under Test:** `ReplayHistoryPage.jsx` — card click navigation
**Test File:** `src/features/livestream/pages/__tests__/ReplayHistoryPage.test.jsx`
**TDD Phase:** 🔴 RED

**Preconditions:**
- Mock `useReplaySessions` trả về `[makeReplaySession({ id: 'session-001', hasRecording: true })]`
- Mock `useNavigate`

**Test Steps:**
1. **Arrange:** Mock hook, render page với `tourId = 'tour-001'`
2. **Act:** Click vào card
3. **Assert:** `navigate` được gọi với `/tours/tour-001/livestream/sessions/session-001/replay`

**Current Status:** 🔴 Not written

---

### VOD-TC-FE-004 — `VideoPlayer` hiển thị nút "Xem lại video" khi status=ended và onViewReplay được truyền

**Severity:** `HIGH`
**Feature Under Test:** `VideoPlayer.jsx` — prop `onViewReplay`
**Test File:** `src/features/livestream/components/__tests__/VideoPlayer.test.jsx`
**TDD Phase:** 🔴 RED
**Oracle Source:** Implementation `VideoPlayer.jsx` — `{onViewReplay && <Button ...>📼 Xem lại video</Button>}`

**Test Steps:**
1. **Arrange A:** Render `<VideoPlayer status="ended" onViewReplay={mockFn} />`
2. **Assert A:** Button "Xem lại video" tồn tại trong DOM
3. **Act A:** Click button
4. **Assert A:** `mockFn` được gọi 1 lần

5. **Arrange B:** Render `<VideoPlayer status="ended" />` (không truyền onViewReplay)
6. **Assert B:** Button "Xem lại video" KHÔNG tồn tại

7. **Arrange C:** Render `<VideoPlayer status="live" onViewReplay={mockFn} />`
8. **Assert C:** Button "Xem lại video" KHÔNG tồn tại (chỉ hiện khi ended)

**Current Status:** 🔴 Not written

---

### VOD-TC-FE-005 — `ReplayPlayerPage` hiển thị error và nút "Thử lại" khi recording chưa sẵn sàng

**Severity:** `HIGH`
**Feature Under Test:** `ReplayPlayerPage.jsx` — error state
**Test File:** `src/features/livestream/pages/__tests__/ReplayPlayerPage.test.jsx`
**TDD Phase:** 🔴 RED

**Preconditions:**
- Mock `useReplayPlayer` trả về `{ isError: true, error: { response: { status: 404 } }, refetch: mockRefetch }`

**Test Steps:**
1. **Act:** Render `ReplayPlayerPage`
2. **Assert:**
   - Text "Video chưa sẵn sàng" hiển thị
   - Button "Thử lại" hiển thị
3. **Act:** Click "Thử lại"
4. **Assert:** `mockRefetch` được gọi

**Current Status:** 🔴 Not written

---

## 5. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN (commit) | 🔵 REFACTOR note |
|-------|-----------|-----------------|-------------------|------------------|
| `VOD-TC-001` | `LivestreamServiceVODTest.java` | `[ ]` | _____ | Có thể extract `presignUrl()` method riêng |
| `VOD-TC-002` | `LivestreamServiceVODTest.java` | `[ ]` | _____ | — |
| `VOD-TC-003` | `LivestreamServiceVODTest.java` | `[ ]` | _____ | — |
| `VOD-TC-004` | `LivestreamServiceVODTest.java` | `[ ]` | _____ | — |
| `VOD-TC-005` | `LivestreamServiceVODTest.java` | `[ ]` | _____ | — |
| `VOD-TC-006` | `LivestreamServiceVODTest.java` | `[ ]` | _____ | Extract `calcDuration()` utility |
| `VOD-TC-007` | `LivestreamServiceVODTest.java` | `[ ]` | _____ | — |
| `VOD-TC-SEC-001` | `LivestreamControllerVODSecurityTest.java` | `[ ]` | _____ | — |
| `VOD-TC-SEC-002` | `LivestreamControllerVODSecurityTest.java` | `[ ]` | _____ | — |
| `VOD-TC-INT-001` | `VODReplayIntegrationTest.java` | `[ ]` | _____ | Có thể tách webhook test riêng |
| `VOD-TC-INT-002` | `LivestreamSessionRepositoryTest.java` | `[ ]` | _____ | — |
| `VOD-TC-FE-001` | `useReplayPlayer.test.js` | `[ ]` | _____ | — |
| `VOD-TC-FE-002` | `ReplayHistoryPage.test.jsx` | `[ ]` | _____ | — |
| `VOD-TC-FE-003` | `ReplayHistoryPage.test.jsx` | `[ ]` | _____ | — |
| `VOD-TC-FE-004` | `VideoPlayer.test.jsx` | `[ ]` | _____ | — |
| `VOD-TC-FE-005` | `ReplayPlayerPage.test.jsx` | `[ ]` | _____ | — |

### 5.1 Red Gate Protocol (CASE 2.0 — GATE-2)

> ⭐ Trước khi implement, chạy toàn bộ test suite với empty/throw stub.
> Mọi test PHẢI FAIL. Nếu test PASS ngay → **AP-AI-002 detected** → reject và rewrite.

**Backend Stub cho Red Phase:**

```java
// LivestreamService — VOD Stubs (chạy trước khi implement thật)
public List<ReplaySessionResponse> getReplaySessions(UUID tourId) {
    throw new UnsupportedOperationException("Not implemented — Red Phase stub");
}

public ReplayUrlResponse getReplayPresignedUrl(UUID sessionId) {
    throw new UnsupportedOperationException("Not implemented — Red Phase stub");
}
```

**Frontend Stub cho Red Phase:**

```javascript
// useReplaySessions.js stub
export function useReplaySessions(tourId) {
  throw new Error('Not implemented — Red Phase stub');
}

// useReplayPlayer.js stub
export function useReplayPlayer(sessionId) {
  throw new Error('Not implemented — Red Phase stub');
}
```

**Red Gate Verification:**

| TC ID | Stub Result | Expected | Actual | Root Cause (nếu PASS bất thường) |
|-------|-------------|----------|--------|----------------------------------|
| `VOD-TC-001` | `throw('Not implemented')` | 🔴 FAIL | ☐ FAIL ☐ PASS | ☐ Tautology ☐ Shared state ☐ Hallucinated import |
| `VOD-TC-002` | `throw('Not implemented')` | 🔴 FAIL | ☐ FAIL ☐ PASS | |
| `VOD-TC-003` | `throw('Not implemented')` | 🔴 FAIL | ☐ FAIL ☐ PASS | |
| `VOD-TC-004` | `throw('Not implemented')` | 🔴 FAIL | ☐ FAIL ☐ PASS | |
| `VOD-TC-005` | `throw('Not implemented')` | 🔴 FAIL | ☐ FAIL ☐ PASS | |
| `VOD-TC-006` | `throw('Not implemented')` | 🔴 FAIL | ☐ FAIL ☐ PASS | |
| `VOD-TC-007` | `throw('Not implemented')` | 🔴 FAIL | ☐ FAIL ☐ PASS | |
| `VOD-TC-SEC-001` | Spring Security 401 | 🔴 FAIL (nếu endpoint chưa có) | ☐ | |
| `VOD-TC-FE-001` | `throw('Not implemented')` | 🔴 FAIL | ☐ FAIL ☐ PASS | |
| `VOD-TC-FE-002` | Component không render | 🔴 FAIL | ☐ FAIL ☐ PASS | |

**Red Gate Evidence:**
- Stub commit hash: `___`
- Tất cả FAIL? ☐ Yes → **GATE-2 PASS** (T2→T3) → tiếp tục implement
- Log file: `[path/to/red-gate-evidence.log]`

---

## 6. Entry / Exit Criteria

### Entry Criteria (Điều kiện bắt đầu)

- [x] EDS `KTBMS-MEDIA-IMP-003` đã được viết
- [x] Logic Issues (Section 2) đã được confirm: s3Url là S3 key, không phải URL
- [x] Code implementation đã hoàn thành (backend + frontend)
- [x] Test fixtures (Section 3 TDS-05) đã được định nghĩa

### Exit Criteria (Điều kiện kết thúc — DoD)

- [ ] Tất cả Backend unit tests xanh (`mvn test`)
- [ ] Tất cả Frontend tests xanh (`npm test`)
- [ ] Integration test `VOD-TC-INT-001` xanh (cần LocalStack/MinIO)
- [ ] Test coverage ≥ 80% lines cho các file mới:
  - `LivestreamService` — VOD methods
  - `ReplayHistoryPage.jsx`
  - `ReplayPlayerPage.jsx`
  - `useReplaySessions.js`
  - `useReplayPlayer.js`
- [ ] Không có `s3Url` hoặc AWS credentials bị log ra console/log file
- [ ] Presigned URL không tồn tại quá 2 giờ (verify bằng `VOD-TC-INT-001`)

**Exit Criteria bổ sung — CASE 2.0:**

- [ ] **Red Gate (§5.1)** — tất cả tests FAIL với empty/throw stub trước khi implement
- [ ] **Contract Existence** — mọi import trong test files đều resolve:
  ```bash
  # Frontend
  npx tsc --noEmit src/features/livestream/hooks/__tests__/useReplayPlayer.test.js
  # Expected: no output
  ```
- [ ] **Props Isolation** — không có shared mutable state giữa tests (factory `makeSession()` được dùng)
- [ ] **Oracle Source** — mọi expected value trong assert có ghi rõ nguồn (BR/AC/ADR)

### Suspension Criteria (Điều kiện tạm dừng)

- LiveKit Egress webhook chưa được test với môi trường thật (cần recording thật để verify presigned URL)
- LocalStack/MinIO container chưa sẵn sàng trong CI pipeline

---

## 7. Rollback Plan

```bash
# Nếu test integration FAIL liên tục do LocalStack:
# Tạm thời skip integration tests, chỉ chạy unit + security tests
mvn test -Dtest="!VODReplayIntegrationTest"

# Revert implementation nếu cần
git checkout -- \
  src/main/java/com/ventourkids/features/livestream/service/LivestreamService.java \
  src/main/java/com/ventourkids/features/livestream/controller/LivestreamController.java \
  src/main/java/com/ventourkids/features/livestream/dto/ReplaySessionResponse.java \
  src/main/java/com/ventourkids/features/livestream/dto/ReplayUrlResponse.java

# Frontend rollback
git checkout -- \
  src/features/livestream/pages/ReplayHistoryPage.jsx \
  src/features/livestream/pages/ReplayPlayerPage.jsx \
  src/features/livestream/hooks/useReplaySessions.js \
  src/features/livestream/hooks/useReplayPlayer.js

# Gap vẫn OPEN → giữ nguyên entry trong backlog
```

---

## 8. CASE 2.0 Anti-Pattern Detection (AI-Assisted TCs)

| AP-ID | Anti-Pattern | Dấu hiệu trong TDD spec | Check | Gate chặn |
|-------|-------------|--------------------------|-------|-----------| 
| AP-AI-001 | Unconstrained Generation | TC không reference ADR/TDS constraint nào | ☐ | G-0 |
| AP-AI-002 | Green-from-Birth | Test PASS với empty/throw stub (§5.1) | ☐ | G-2 ★ |
| AP-AI-003 | Implicit Decision | Test assume s3Url là HTTPS URL (không có ADR-VOD-002) | ☐ | G-1 |
| AP-AI-004 | Layer Violation | Test verify controller có business logic (presign trong controller) | ☐ | G-4 |
| AP-AI-005 | Hallucinated Contract | Test import `PresignerService` không tồn tại trong codebase | ☐ | G-3 |

**Kết quả review:**

- [ ] Không phát hiện anti-pattern nào → TDD spec approved
- [ ] Phát hiện AP → ghi vào bảng dưới → fix trước khi implement

| AP detected | TC ID | Mô tả | Fix action | Fixed? |
|------------|-------|-------|------------|--------|
| — | — | — | — | — |

---

*TDD Template v2.0 — KTBMS-MEDIA-TDD-002*
*Tài liệu kiểm thử cho tính năng Livestream VOD Replay.*
*Bổ sung cho KTBMS-MEDIA-TDD-001 (Livestream Core Test Plan).*
*Tích hợp CASE 2.0 Anti-Pattern Detection & Red Gate Protocol.*
