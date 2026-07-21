# KTBMS-BLOG-TDD-001 — Blog Management Test Specification

**Document ID:** `KTBMS-BLOG-TDD-001`  
**Version:** `1.0`  
**Date:** `2026-07-17`  
**Status:** `In Review`  
**Standard:** `ISO/IEC/IEEE 29119-3:2021`  
**Author:** `GPT-5.6 Sol — AI-assisted Engineering Agent`  
**Reviewed by:** `[ ] Tech Lead — Pending`  
**DPO Sign-off:** `N/A — không chủ đích xử lý PII`  
**Approved by:** `[ ] Pending`  
**Classification:** `Internal`

**References:**
- `02-Requirement/Report3_Software_Requirement_Specification.docx.md` — UC-PUB-05, BR-69, BR-109.
- `04-Implement/blog/KTBMS-BLOG-EDS-001_blog_management.md`.
- `00-Policy/PHASE-4_Test-Spec.md`.
- `05-Development/ventourkid-api/src/test/java/com/ventourkids/management/blog/service/BlogPostServiceImplTest.java`.

> Test data chỉ dùng dữ liệu `SYNTHETIC`. Không sử dụng PII production.  
> Trạng thái 🟢 chỉ áp dụng cho test đã được chạy thực tế; các test chưa có file được giữ 🔴.

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|---|---|---|
| 2026-07-17 | GPT-5.6 Sol | Khởi tạo TDD spec và ghi nhận 5 unit tests đã chạy xanh |

## MỤC LỤC

1. [Thông tin Module](#1-thông-tin-module)
2. [Logic Issues Resolved](#2-logic-issues-resolved)
3. [Test Design Specification](#3-test-design-specification-tds)
4. [Test Case Specification](#4-test-case-specification)
5. [Red-Green-Refactor Tracker](#5-red-green-refactor-tracker)
6. [Entry / Exit Criteria](#6-entry--exit-criteria)
7. [Rollback Plan](#7-rollback-plan)
8. [CASE 2.0 Anti-Pattern Detection](#8-case-20-anti-pattern-detection)

---

## 1. Thông tin Module

| Field | Value |
|---|---|
| **Feature / Gap ID** | `UC-PUB-05 / GAP-BLOG-001` |
| **Module** | Blog — Public Content |
| **Spec gốc** | `KTBMS-BLOG-IMP-001` |
| **Priority** | 🟠 P1 |
| **Sprint** | `Summer 2026 — 2026-07-17` |
| **Milestone** | Report 4 / Implementation |
| **Data Classification** | Public + Internal draft |
| **Compliance Scope** | Content safety; no intended PII |
| **Upstream Dependencies** | IAM/RBAC, PostgreSQL, Spring Security |
| **Downstream Consumers** | Public web, management portal, SEO crawler |

### 1.1 AI Generation Context (CASE 2.0)

| Field | Value |
|---|---|
| **AI Assisted?** | Yes |
| **Constraint Source** | `KTBMS-BLOG-IMP-001 §17`, UC-PUB-05, create-blog skill |
| **Constraints Injected** | Published-only public data; stable slug; plain-text rendering; BLOG_MANAGE; no hard delete |
| **Model** | GPT-5.6 Sol |
| **Trust Level** | `T2`; 5 unit tests verified, full Red Gate chưa có evidence |

---

## 2. Logic Issues Resolved

| # | Spec gốc sai/thiếu | Thực tế codebase/policy | Fix áp dụng trong test |
|---|---|---|---|
| L1 | UC-PUB-05 chỉ mô tả Guest, không định nghĩa ai quản trị nội dung | Project có ADMIN + permission-based `AccessRoute`/`@PreAuthorize` | Management API/UI yêu cầu `BLOG_MANAGE`, mặc định seed ADMIN |
| L2 | SRS không định nghĩa lifecycle bài | Blog cần draft/public boundary | FSM DRAFT/PUBLISHED/ARCHIVED; public chỉ PUBLISHED |
| L3 | SRS không định nghĩa slug | create-blog yêu cầu detail URL rõ, slug ổn định | Slug sinh một lần, unique suffix |
| L4 | SRS không quy định rich text | Project chưa có sanitizer | Plain text; security test đảm bảo script không chạy |
| L5 | SRS exception E1 nói unauthorized cho public use case | Guest phải truy cập UC-PUB-05 | Public GET permitAll; chỉ management trả 401/403 |
| L6 | Template gốc dùng TypeScript/Prisma/Testcontainers | Backend là Java 17/Spring/JPA, frontend React/Vite chưa cấu hình test runner | Unit dùng JUnit 5/Mockito; integration dự kiến MockMvc/PostgreSQL |

---

## 3. Test Design Specification (TDS)

### TDS-01 — Scope

```text
Blog module
├── Domain/entity: state, category, published timestamp
├── Service: slug, filtering, lifecycle, public boundary
├── Controller/security: public GET và BLOG_MANAGE
├── Persistence: constraints/index/FK
├── Frontend public: list/detail/loading/empty/error/SEO
└── Frontend management: form validation/publish/archive
```

Ngoài phạm vi: CDN/image upload, comments, external CMS, RSS/sitemap, performance test production.

### TDS-02 — Test Basis

| Source | Items Derived |
|---|---|
| UC-PUB-05 | Guest list/detail; empty/error flow |
| BR-69 | Message/content đúng domain VentourKids |
| BR-109 | Tên VentourKids thống nhất |
| BLOG-BR-001 | Public chỉ published |
| BLOG-BR-002 | Slug unique/stable |
| BLOG-BR-003 | Plain-text safe rendering |
| BLOG-BR-004 | Archive, không hard delete |
| EDS §9/§10/§16 | API, errors, authorization |

### TDS-03 — Test Conditions and Coverage Items

| Condition ID | Test Condition | Coverage Item | Test Cases |
|---|---|---|---|
| TC-COND-001 | Tạo draft hợp lệ | `create()` | BLOG-TC-001/002 |
| TC-COND-002 | Public content boundary | `findPublished*()` | BLOG-TC-003/005/006 |
| TC-COND-003 | Publish/archive FSM | `publish()`, `archive()` | BLOG-TC-004/008 |
| TC-COND-004 | Authorization | Controllers/routes | BLOG-TC-007 |
| TC-COND-005 | Input validation | DTO/form | BLOG-TC-009 |
| TC-COND-006 | Safe rendering | Public detail | BLOG-TC-010 |
| TC-COND-007 | SEO metadata | Public detail | BLOG-TC-011 |
| TC-COND-008 | Empty/not-found/error UX | Public pages | BLOG-TC-012 |

### TDS-04 — Test Techniques

| Technique | Applied To | Rationale |
|---|---|---|
| Equivalence Partitioning | status/category/URL | Chia valid/invalid partitions |
| Boundary Value Analysis | title 200, excerpt 500, content 100k, URL 1000 | Kiểm tra Bean/form limits |
| State Transition | DRAFT/PUBLISHED/ARCHIVED | Chặn edit archived và duplicate action |
| Decision Table | auth × endpoint | Public/management boundary |
| Error Guessing | `<script>`, `javascript:` URL, duplicate slug | Stored XSS và integrity |

### TDS-05 — Test Data Requirements

| Fixture | Type | Value/Logic | Mục đích |
|---|---|---|---|
| FX-001 | Request | title=`Hành trình Đà Lạt`, category=NEWS | Vietnamese slug |
| FX-002 | Entity | status=DRAFT, slug=`ban-nhap` | Public deny |
| FX-003 | Entity | status=PUBLISHED, publishedAt=now | Public happy path |
| FX-004 | Account | UUID synthetic, fullName=`Ban biên tập` | Author snapshot |
| FX-005 | JWT | authority=`BLOG_MANAGE` | Admin allowed |
| FX-006 | JWT | authenticated, no BLOG_MANAGE | 403 |
| FX-007 | Payload | content=`<p>OK</p><script>window.pwned=true</script>` | XSS sanitize |
| FX-008 | Payload | coverImageUrl=`javascript:alert(1)` | URL validation |
| FX-009 | Multipart | image/jpeg 2MB, usage=CONTENT | S3 upload happy path |
| FX-010 | Multipart | video/mp4 60MB | Media size limit |

### Props Isolation Boilerplate

Java tests phải tạo entity mới cho từng test; không shared mutable fixture:

```java
private BlogPost post(BlogPostStatus status) {
    BlogPost post = new BlogPost();
    post.setId(UUID.randomUUID());
    post.setStatus(status);
    // set valid synthetic baseline fields
    return post;
}
```

---

## 4. Test Case Specification

### BLOG-TC-001 — Sinh slug tiếng Việt và tạo draft

**Severity:** HIGH  
**Feature Under Test:** `BlogPostServiceImpl.create()`  
**Test File:** `.../BlogPostServiceImplTest.java`  
**TDD Phase:** 🟢 GREEN  
**Condition Ref:** TC-COND-001  
**Oracle Source:** BLOG-BR-002 / BLOG-ADR-002

**Preconditions:** FX-001, FX-004; repository trống.  
**Steps:** Arrange account; gọi create; kiểm tra response.  
**Expected PASS:** slug=`hanh-trinh-da-lat`, status=DRAFT, author snapshot đúng.  
**Expected FAIL:** slug còn dấu/khoảng trắng hoặc bài tự published.  
**Current Status:** 🟢 Passing — Maven run 2026-07-17.

### BLOG-TC-002 — Slug trùng nhận suffix

**Severity:** MEDIUM  
**Feature Under Test:** `nextSlug()` qua `create()`  
**TDD Phase:** 🟢 GREEN  
**Condition Ref:** TC-COND-001  
**Oracle Source:** BLOG-BR-002

**Preconditions:** repository báo `tin-moi` đã tồn tại.  
**Steps:** Tạo request title=`Tin mới`; gọi create.  
**Expected PASS:** slug=`tin-moi-2`.  
**Expected FAIL:** duplicate slug hoặc exception DB.  
**Current Status:** 🟢 Passing.

### BLOG-TC-003 — Draft không thể đọc qua public slug

**Severity:** CRITICAL  
**CWE:** CWE-200 — Exposure of Sensitive Information  
**Feature Under Test:** `findPublishedBySlug()`  
**TDD Phase:** 🟢 GREEN  
**Condition Ref:** TC-COND-002  
**Oracle Source:** BLOG-BR-001 / BLOG-ADR-001

**Preconditions:** FX-002.  
**Steps:** Public lookup slug `ban-nhap`.  
**Expected PASS:** `AppException(BLOG_POST_NOT_FOUND, 404)`.  
**Expected FAIL:** trả nội dung draft hoặc tiết lộ trạng thái tồn tại.  
**Current Status:** 🟢 Passing.

### BLOG-TC-004 — Publish đặt status và timestamp

**Severity:** HIGH  
**Feature Under Test:** `publish()`  
**TDD Phase:** 🟢 GREEN  
**Condition Ref:** TC-COND-003  
**Oracle Source:** BLOG-BR-001 / DB check constraint

**Preconditions:** FX-002.  
**Steps:** Gọi publish(id); đọc response.  
**Expected PASS:** status=PUBLISHED và publishedAt khác null.  
**Expected FAIL:** thiếu timestamp hoặc status không đổi.  
**Current Status:** 🟢 Passing.

### BLOG-TC-005 — Keyword lọc published list

**Severity:** MEDIUM  
**Feature Under Test:** `findPublished()`  
**TDD Phase:** 🟢 GREEN  
**Condition Ref:** TC-COND-002  
**Oracle Source:** UC-PUB-05/AF2

**Preconditions:** Published title=`Thông báo lịch khởi hành`.  
**Steps:** Tìm `khởi hành`, sau đó `không tồn tại`.  
**Expected PASS:** lần lượt 1 và 0 records.  
**Current Status:** 🟢 Passing.

### BLOG-TC-006 — Guest đọc list/detail không JWT

**Severity:** CRITICAL  
**Feature Under Test:** `GET /api/v1/public/blog-posts[/{slug}]`  
**Test File:** `PublicBlogControllerTest.java` (planned)  
**TDD Phase:** 🔴 Not written  
**Condition Ref:** TC-COND-002  
**Oracle Source:** UC-PUB-05 / EDS §16

**Preconditions:** FX-003, không Authorization header.  
**Steps:** GET list; GET slug.  
**Expected PASS:** 200, envelope success, chỉ PUBLISHED.  
**Expected FAIL:** 401/403 hoặc payload có draft.  
**Current Status:** 🔴 Not written.

### BLOG-TC-007 — Mutation thiếu BLOG_MANAGE bị từ chối

**Severity:** CRITICAL  
**OWASP:** A01:2021 — Broken Access Control  
**CWE:** CWE-862 — Missing Authorization  
**Feature Under Test:** `POST /api/v1/blog-posts`  
**Test File:** `BlogPostControllerSecurityTest.java` (planned)  
**TDD Phase:** 🔴 Not written  
**Condition Ref:** TC-COND-004  
**Oracle Source:** EDS §16

**Preconditions:** FX-006, valid request.  
**Steps:** POST; query DB/repository.  
**Expected PASS:** 403 và không tạo record.  
**Expected FAIL:** 2xx hoặc service được gọi.  
**Current Status:** 🔴 Not written.

### BLOG-TC-008 — State transition không hợp lệ

**Severity:** HIGH  
**Feature Under Test:** `publish()`, `archive()`, `update()`  
**Test File:** `BlogPostServiceImplTest.java` (extension planned)  
**TDD Phase:** 🔴 Not written  
**Condition Ref:** TC-COND-003  
**Oracle Source:** BLOG-ADR-004

**Steps:** publish PUBLISHED; archive ARCHIVED; update ARCHIVED.  
**Expected PASS:** lần lượt `BLOG_ALREADY_PUBLISHED`, `BLOG_ALREADY_ARCHIVED`, `BLOG_ARCHIVED_READ_ONLY`; DB không có side effect.  
**Current Status:** 🔴 Not written.

### BLOG-TC-009 — Validation boundaries và URL scheme

**Severity:** HIGH  
**CWE:** CWE-20 — Improper Input Validation  
**Feature Under Test:** `UpsertBlogPostRequest` + editor form  
**TDD Phase:** 🔴 Not written  
**Condition Ref:** TC-COND-005  
**Oracle Source:** EDS §4.3/§9.2

**Data partitions:** title empty/200/201; excerpt 500/501; content 100000/100001; URL empty/https/javascript.  
**Expected PASS:** boundaries hợp lệ được nhận; vượt boundary hoặc `javascript:` trả 400/form error.  
**Current Status:** 🔴 Not written.

### BLOG-TC-010 — Nội dung độc hại không thực thi

**Severity:** CRITICAL  
**OWASP:** A03:2021 — Injection  
**CWE:** CWE-79 — Cross-site Scripting  
**Feature Under Test:** `PublicBlogDetailPage`  
**Test File:** `PublicBlogDetailPage.test.jsx` (planned after test runner setup)  
**TDD Phase:** 🔴 Not written  
**Condition Ref:** TC-COND-006  
**Oracle Source:** BLOG-BR-003 / BLOG-ADR-003

**Preconditions:** FX-007 được published.  
**Steps:** render detail; query DOM/window.  
**Expected PASS:** script bị loại bỏ khi sanitize/lưu; DOM detail không chứa `<script>`; `window.pwned` undefined.  
**Expected FAIL:** script chạy hoặc raw HTML được inject.  
**Current Status:** 🟢 Partial — `BlogHtmlSanitizerTest` passing; frontend E2E 🔴 Not written.

### BLOG-TC-011 — Metadata SEO theo bài

**Severity:** MEDIUM  
**Feature Under Test:** `PublicBlogDetailPage`  
**TDD Phase:** 🔴 Not written  
**Condition Ref:** TC-COND-007  
**Oracle Source:** create-blog skill §5 / EDS §1

**Expected PASS:** document title, description, og:title/description/type/url, canonical và JSON-LD BlogPosting phản ánh post; JSON-LD bị remove khi unmount.  
**Current Status:** 🔴 Not written.

### BLOG-TC-013 — Upload media blog lên S3

**Severity:** HIGH  
**Feature Under Test:** `BlogMediaService.upload()` + `BlogMediaController`  
**Test File:** `BlogMediaServiceTest.java`, planned integration test for upload  
**TDD Phase:** 🟡 Partial  
**Oracle Source:** BLOG-ADR-005 / BLOG-BR-005

**Preconditions:** FX-005, FX-009; AWS credentials/bucket cấu hình cho môi trường integration.  
**Expected PASS:** upload trả URL `/api/v1/public/blog-media/{uuid}`; GET public redirect 302; cover chỉ nhận ảnh; video >50MB trả 413.  
**Current Status:** 🟢 Partial — `BlogMediaServiceTest` passing; S3 integration 🔴 Not written.

### BLOG-TC-012 — Loading, empty, not-found, network error

**Severity:** MEDIUM  
**Feature Under Test:** Public list/detail pages  
**TDD Phase:** 🔴 Not written  
**Condition Ref:** TC-COND-008  
**Oracle Source:** UC-PUB-05 AF1/E3

**Expected PASS:** mỗi trạng thái có thông điệp tiếng Việt rõ ràng; not-found không tiết lộ draft; keyboard link hoạt động.  
**Current Status:** 🔴 Not written.

### BLOG-TC-INT-001 — Full create → publish → public read

**Severity:** HIGH  
**Feature Under Test:** Full API flow  
**Test File:** `BlogPostFlowIntegrationTest.java` (planned)  
**TDD Phase:** 🔴 Not written  
**Condition Ref:** TC-COND-001/002/003/004

**Preconditions:** PostgreSQL test database, migrations applied, FX-005.  
**Steps:** POST draft; verify public 404; PATCH publish; verify public 200; PATCH archive; verify public 404; verify row remains.  
**Expected PASS:** state and public visibility đồng bộ trong toàn flow.  
**Current Status:** 🔴 Not written.

---

## 5. Red-Green-Refactor Tracker

| TC ID | Test File | RED confirmed | GREEN evidence | Refactor note |
|---|---|---|---|---|
| BLOG-TC-001 | `BlogPostServiceImplTest.java` | `[ ] no retained evidence` | 🟢 2026-07-17 Maven | Factory helper |
| BLOG-TC-002 | same | `[ ]` | 🟢 2026-07-17 Maven | — |
| BLOG-TC-003 | same | `[ ]` | 🟢 2026-07-17 Maven | Published-specific repository query |
| BLOG-TC-004 | same | `[ ]` | 🟢 2026-07-17 Maven | — |
| BLOG-TC-005 | same | `[ ]` | 🟢 2026-07-17 Maven | — |
| BLOG-TC-006..012 | planned | `[ ]` | — | Not written |

### 5.1 Red Gate Protocol (CASE 2.0 — GATE-2)

Red Gate chưa được chứng minh vì năm unit tests được thêm cùng implementation trong cùng phiên làm việc. Không được đánh dấu GATE-2 PASS hồi tố.

Đối với TC-006..012:

1. Tạo test và import contract thật.
2. Thay method/page dependency bằng throw/empty stub.
3. Chạy test và lưu log cho thấy từng test FAIL đúng oracle.
4. Khôi phục implementation; chạy GREEN.
5. Nếu test pass với stub, đánh dấu AP-AI-002 và viết lại.

| TC range | Expected stub result | Actual |
|---|---|---|
| BLOG-TC-006..012 | 🔴 FAIL | Chưa chạy |

---

## 6. Entry / Exit Criteria

### Entry Criteria

- [x] EDS và API/interface đã tồn tại.
- [x] Migration V32 đã viết.
- [x] Synthetic fixtures xác định.
- [ ] Tech Lead review EDS.
- [ ] Frontend test runner được chọn/cấu hình.

### Exit Criteria

- [x] `BlogPostServiceImplTest`: 5 tests, 0 failure/error/skip.
- [x] Backend production code compile Java 17.
- [x] Changed frontend JS/JSX lint: 0 error.
- [x] `npm run build`: success.
- [ ] Controller/security/integration tests xanh.
- [ ] Frontend behavior/SEO tests xanh.
- [ ] Coverage module mới ≥80%.
- [ ] Red Gate evidence cho test còn lại.
- [ ] Manual accessibility/responsive smoke test.

**Ghi nhận baseline:** full-project `npm run lint` vẫn fail bởi 6 lỗi có sẵn trong AI assistant/admin files; changed blog JS/JSX lint riêng không có lỗi. `BromoHero.tsx` bị ESLint config hiện tại bỏ qua.
Full backend suite chạy 199 tests: 198 pass, 1 lỗi có sẵn tại `LivestreamServiceTest.shouldResumeWhenStreamAlreadyRunning` do Mockito strict-stubbing không khớp request LiveKit; 5 blog tests vẫn pass.

### Suspension Criteria

- Migration V32 không thể apply trên staging.
- Security test cho thấy draft exposure hoặc thiếu authorization.
- Contract import/test context không khởi động.
- Frontend test runner chưa được phê duyệt.

---

## 7. Rollback Plan

Nếu test mới làm CI hỏng, revert riêng test/fixture chưa đúng; không dùng `--skip` hoặc xóa assertion để làm xanh. Nếu production feature rollback, làm theo EDS §12 và giữ bảng `blog_posts` để forward-fix.

```powershell
# Xác minh sau rollback ứng dụng
cd 05-Development/ventourkid-api
.\mvnw.cmd test

cd ../ventourkid-web
npm run build
```

Không dùng `git checkout --` hoặc `migrate reset` trên môi trường có dữ liệu thật.

---

## 8. CASE 2.0 Anti-Pattern Detection

| AP-ID | Anti-Pattern | Check hiện tại | Gate |
|---|---|---|---|
| AP-AI-001 | TC không reference constraint | Không phát hiện; mọi TC có Oracle Source | G-0 |
| AP-AI-002 | Green-from-Birth | Chưa loại trừ cho TC-001..005 do thiếu RED evidence | G-2 |
| AP-AI-003 | Test tự quyết kiến trúc | Không; tham chiếu BLOG-ADR | G-1 |
| AP-AI-004 | Controller chứa business logic | Không; lifecycle/filters nằm service | G-4 |
| AP-AI-005 | Import contract không tồn tại | Không ở 5 test hiện có; planned files chưa tạo | G-3 |

**Kết quả review:**

- [ ] TDD spec approved.
- [x] Cần bổ sung Red Gate evidence và TC-006..012 trước approval hoàn chỉnh.

| AP detected | TC ID | Mô tả | Fix action | Fixed? |
|---|---|---|---|---|
| AP-AI-002 risk | 001–005 | Không có log RED trước implementation | Không giả lập evidence; reviewer đánh giá test oracle, bổ sung mutation test | ☐ |

## Verification Evidence

Ngày `2026-07-17`:

```text
Backend targeted test:
Tests run: 5, Failures: 0, Errors: 0, Skipped: 0
BUILD SUCCESS

Backend full suite:
Tests run: 199, Failures: 0, Errors: 1, Skipped: 0
Existing error: LivestreamServiceTest.shouldResumeWhenStreamAlreadyRunning

Frontend changed-file lint:
0 errors (BromoHero.tsx ignored by existing ESLint config)

Frontend production build:
3968 modules transformed
BUILD SUCCESS
```

Tài liệu này giữ trạng thái thực tế: implementation chạy được và five unit tests xanh, nhưng chưa tuyên bố full test coverage hoặc CASE 2.0 Gate-2 hoàn tất.
