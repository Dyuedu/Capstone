# KTBMS-BLOG-EDS-001 — Blog, News and Announcements

| Field | Value |
|---|---|
| **Document ID** | `KTBMS-BLOG-IMP-001` |
| **Version** | `1.0` |
| **Date** | `2026-07-17` |
| **Status** | `In Review` |
| **Document Owner** | `DuyHV — SRS Owner` |
| **Author** | `GPT-5.6 Sol — AI-assisted Engineering Agent` |
| **Reviewed by** | `[ ] Tech Lead — Pending` |
| **DPO Sign-off** | `N/A — module không chủ đích xử lý PII` |
| **Approved by** | `[ ] Principal Architect — Pending` |
| **Last Review** | `2026-07-17` |
| **Based on EDS** | `v2.0 / CASE 2.0` |

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|---|---|---|
| 2026-07-17 | GPT-5.6 Sol — AI-assisted Engineering Agent | Tạo đặc tả và hiện thực đầy đủ luồng blog công khai + quản trị |

## MỤC LỤC

1. [Tổng quan Module](#1-tổng-quan-module)
2. [Ma trận Truy vết](#2-ma-trận-truy-vết-traceability-matrix)
3. [Architecture Decision Records](#3-architecture-decision-records-adr)
4. [Non-Functional Requirements & SLA](#4-non-functional-requirements--sla)
5. [Static Modeling](#5-static-modeling-mô-hình-tĩnh)
6. [Dynamic Modeling](#6-dynamic-modeling-mô-hình-động)
7. [Domain Event Catalog](#7-domain-event-catalog)
8. [Interface Specification](#8-interface-specification-đặc-tả-giao-diện)
9. [API Specification](#9-api-specification)
10. [Bảng mã lỗi](#10-bảng-mã-lỗi-error-codes)
11. [Quy trình Triển khai](#11-quy-trình-triển-khai-step-by-step)
12. [Rollback & Incident Runbook](#12-rollback--incident-runbook)
13. [Kịch bản Kiểm thử](#13-kịch-bản-kiểm-thử-chi-tiết)
14. [Phương pháp Xác minh](#14-phương-pháp-xác-minh)
15. [Mẫu thử API](#15-mẫu-thử-thực-tế-api-verification-samples)
16. [Authorization Matrix](#16-bảng-tổng-hợp-phân-quyền-authorization-matrix)
17. [AI Prompt Constraints](#17-ai-prompt-constraints-case-20)

---

## 1. Tổng quan Module

Module hiện thực `UC-PUB-05 View News and Announcements`: khách không đăng nhập xem tin tức, thông báo vận hành, cập nhật chính sách và câu chuyện tour. Quản trị viên có quyền biên tập tạo bản nháp, cập nhật, xuất bản và lưu trữ bài viết. Bài nháp/lưu trữ không được lộ qua API công khai.

| Field | Value |
|---|---|
| **Module Name** | Blog, News and Announcements |
| **Bounded Context** | Public Content / Content Management |
| **Data Classification** | Public (bài đã xuất bản), Internal (bản nháp/lưu trữ) |
| **Compliance Scope** | N/A; vẫn áp dụng data minimization và content safety |
| **Upstream Dependencies** | IAM/RBAC, PostgreSQL, Spring Security |
| **Downstream Consumers** | VentourKids Web public pages, Search/SEO crawlers |

### 1.1 Phạm vi

- Public: danh sách, tìm theo tiêu đề/tóm tắt, lọc chuyên mục, xem chi tiết theo slug.
- Management: tạo draft, sửa draft/published, publish, archive, xem toàn bộ trạng thái.
- Soạn thảo nội dung bằng TinyMCE (self-hosted, GPL) và upload ảnh đại diện/ảnh-video nội dung lên S3.
- SEO: title, description, canonical, Open Graph, JSON-LD `BlogPosting`, build-time prerender HTML shells, `sitemap.xml`, `robots.txt`.
- Không thuộc phạm vi: bình luận, CMS ngoài, phân trang, xóa cứng, dọn orphan media tự động, SSR framework.

### 1.2 Nguồn yêu cầu

- `02-Requirement/Report3_Software_Requirement_Specification.docx.md`:
  - Epic 01 — Public Website & Tour Discovery.
  - UC-PUB-05, dòng 1295–1314.
  - BR-69: thông điệp phải đúng ngữ cảnh VentourKids.
  - BR-109: thống nhất tên dự án VentourKids/KTBMS.
- `C:\Users\ADMIN\.cursor\skills\create-blog\SKILL.md`: list/detail, slug, metadata, trạng thái, accessibility, safe rendering và kiểm thử.

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Requirement ID | Loại | Mô tả | Thành phần Code | Compliance Target | ADR |
|---|---|---|---|---|---|
| UC-PUB-05 | Use Case | Guest xem tin tức và thông báo công khai | `PublicBlogController`, `PublicBlogListPage`, `PublicBlogDetailPage` | Public access | BLOG-ADR-001 |
| UC-PUB-05/AF1 | Alternative Flow | Empty state khi không có dữ liệu | `PublicBlogListPage` | Usability | — |
| UC-PUB-05/E3 | Exception | Hiển thị lỗi khi API/network thất bại | `PublicBlogListPage` | Resilience | — |
| BR-69 | Business Rule | Nội dung/UI dùng đúng ngữ cảnh VentourKids | Toàn bộ UI và message BLOG | Naming integrity | BLOG-ADR-003 |
| BR-109 | Business Rule | Tên hệ thống thống nhất | Public shell, metadata, tài liệu | Naming integrity | — |
| BLOG-BR-001 | Derived Rule | Public API chỉ trả `PUBLISHED` | `findPublished*()` | Confidentiality of draft | BLOG-ADR-001 |
| BLOG-BR-002 | Derived Rule | Slug duy nhất, ổn định sau tạo | `nextSlug()`, unique constraint | URL stability | BLOG-ADR-002 |
| BLOG-BR-003 | Derived Rule | HTML editor phải được sanitize trước khi lưu/render | `BlogHtmlSanitizer`, jsoup safelist | XSS prevention | BLOG-ADR-003 |
| BLOG-BR-005 | Derived Rule | Media blog chỉ lưu trên S3 qua API quản trị | `BlogMediaService`, `BlogMediaController` | Storage integrity | BLOG-ADR-005 |
| BLOG-BR-006 | Derived Rule | URL media inline/cover phải trỏ tới endpoint blog-media nội bộ | Sanitizer + DTO validation | Hotlink/XSS prevention | BLOG-ADR-005 |
| BLOG-BR-007 | Derived Rule | Public blog pages được prerender HTML tại build để crawler đọc metadata/content | `scripts/prerender-blog.mjs`, nginx `/blog` | SEO crawlability | BLOG-ADR-006 |

---

## 3. Architecture Decision Records (ADR)

### BLOG-ADR-001 — Tách Public API và Management API

| Field | Value |
|---|---|
| **Status** | Accepted |
| **Deciders** | Engineering Agent; pending Tech Lead review |
| **Date** | 2026-07-17 |
| **Supersedes** | N/A |

**Context:** UC-PUB-05 yêu cầu guest truy cập, trong khi draft và thao tác biên tập phải được bảo vệ.

| Phương án | Ưu điểm | Nhược điểm |
|---|---|---|
| Một endpoint, filter theo authentication | Ít controller | Dễ lộ draft do filter sai |
| Tách `/public/blog-posts` và `/blog-posts` | Boundary rõ, test đơn giản | Thêm controller |

**Decision:** Tách public controller không auth và management controller yêu cầu `BLOG_MANAGE`.

**Consequences:** Public repository lookup luôn kèm `PUBLISHED`; draft/missing trả cùng `BLOG_POST_NOT_FOUND`.

### BLOG-ADR-002 — Slug sinh một lần từ tiêu đề

**Context:** URL cần dễ đọc, duy nhất và không đổi khi sửa tiêu đề.

**Decision:** Chuẩn hóa Unicode tiếng Việt, thay `đ → d`, loại dấu/ký tự đặc biệt, suffix `-2`, `-3`; slug chỉ sinh khi tạo.

**Trade-off:** Tiêu đề đổi nhưng URL cũ giữ nguyên; đổi lại link chia sẻ không bị hỏng.

### BLOG-ADR-003 — Rich text TinyMCE + sanitize HTML bằng jsoup

**Context:** Biên tập viên cần định dạng nội dung (heading, list, ảnh, video). Render HTML thô không qua sanitize tạo nguy cơ stored XSS.

**Decision:** Dùng TinyMCE self-hosted (GPL) ở frontend; backend sanitize bằng `BlogHtmlSanitizer` (jsoup safelist) trước khi lưu. Public page render HTML đã sanitize qua `dangerouslySetInnerHTML`.

**Trade-off:** Thêm dependency jsoup + bundle TinyMCE; cần kiểm soát tag/protocol và chỉ cho phép media URL nội bộ.

### BLOG-ADR-005 — Upload media blog lên S3 qua API nội bộ

**Context:** Ảnh đại diện và media trong nội dung không được nhập URL tùy ý; cần tái sử dụng AWS SDK/S3 config hiện có.

**Decision:**
- Upload qua `POST /api/v1/blog-media` (permission `BLOG_MANAGE`).
- Lưu object key dạng `blog-media/{actorId}/{uuid}-{filename}` trên bucket `${aws.s3.bucket}`.
- File metadata lưu tại `document_metadata`; catalog entry (asset id, usage, media_type) lưu trong `system_policies` code `MEDIA_LIBRARY` (`value_jsonb` array) qua `BlogMediaLibraryStore`.
- Client nhận URL ổn định `/api/v1/public/blog-media/{assetId}`; GET public redirect 302 sang presigned S3 URL (1 giờ).

**Giới hạn upload:** ảnh JPEG/PNG/WebP/GIF ≤ 10 MB; video MP4/WebM ≤ 50 MB; cover chỉ nhận ảnh.

**Multipart Spring:** `spring.servlet.multipart.max-file-size=55MB` (application.yml) để không chặn video trước khi vào service validator.

**Trade-off:** Orphan media chưa có job dọn tự động; presigned URL hết hạn nhưng stable URL vẫn hoạt động nhờ redirect endpoint.

### BLOG-ADR-004 — Archive thay cho hard delete

**Context:** Nội dung đã công bố cần lịch sử và không nên biến mất khỏi database.

**Decision:** FSM `DRAFT → PUBLISHED → ARCHIVED`; cho phép `DRAFT → ARCHIVED`; không cung cấp DELETE.

### BLOG-ADR-006 — React SPA + build-time prerender cho SEO

**Context:** Frontend là React SPA (Vite). Metadata gắn bằng `useEffect` không đủ cho crawler/share preview (Facebook, Zalo). Đội ngũ chọn giữ SPA thay vì chuyển Next.js SSR.

**Decision:**
- Giữ SPA cho toàn bộ app (management + public).
- Sau `vite build`, chạy `scripts/prerender-blog.mjs` để sinh HTML shell:
  - `dist/blog/index.html`
  - `dist/blog/{slug}/index.html` (title/description/canonical/OG/JSON-LD + nội dung article trong `#root`)
  - `dist/sitemap.xml`, `dist/robots.txt`
- Nginx phục vụ file prerender qua `try_files $uri $uri/` trước khi fallback SPA.
- Env: `PRERENDER_API_BASE_URL`, `PRERENDER_SITE_URL`; nếu API không sẵn sàng thì fail-soft (cảnh báo, vẫn build SPA).

**Trade-off:** Bài publish mới chỉ có HTML prerender sau lần build/deploy kế tiếp. Runtime React vẫn hydrate bình thường cho người dùng.

---

## 4. Non-Functional Requirements & SLA

### 4.1 Performance & Availability

| Category | Requirement | Target SLA | Measurement |
|---|---|---|---|
| Latency | Public list/detail p95 | `< 500 ms` | Actuator + load test |
| Availability | Public blog | `99.5%` monthly | Uptime monitor |
| Payload | Nội dung một bài | `≤ 100,000` ký tự | Bean validation |
| Frontend | Responsive | 360px–desktop | Browser/manual test |

### 4.2 Data Integrity & Retention

| Category | Target | Verification |
|---|---|---|
| Slug uniqueness | 100% | DB unique constraint + unit test |
| Published timestamp | Bắt buộc khi status=PUBLISHED | DB check constraint |
| History | Không hard-delete qua API | Route inspection |
| Author snapshot | Giữ tên tác giả tại thời điểm tạo | `author_name` |

### 4.3 Security

| Category | Target | Verification |
|---|---|---|
| Public boundary | Draft/archive không thể đọc công khai | Service/API tests |
| RBAC | Mutations yêu cầu `BLOG_MANAGE` | Method security |
| XSS | HTML phải qua `BlogHtmlSanitizer`; media URL nội bộ | Unit test + static inspection |
| Validation | Cover URL: HTTP(S) hoặc `/api/v1/public/blog-media/{uuid}` | DTO + form validation |
| Media ACL | Upload yêu cầu `BLOG_MANAGE`; public chỉ GET redirect | Method security |

### 4.4 Capacity

MVP giả định dưới 10.000 bài viết. Bản hiện tại không phân trang theo yêu cầu tối giản; khi vượt 1.000 bài published cần thêm pagination và DB full-text search qua ADR mới.

---

## 5. Static Modeling (Mô hình Tĩnh)

### 5.1 Class Diagram

```plantuml
@startuml KTBMS_Blog_ClassDiagram
class BlogPost {
  +id: UUID
  +slug: String
  +title: String
  +excerpt: String
  +content: Text
  +coverImageUrl: String?
  +authorId: UUID
  +authorName: String
  +category: BlogPostCategory
  +status: BlogPostStatus
  +publishedAt: Instant?
  +createdAt: Instant
  +updatedAt: Instant
}
enum BlogPostStatus { DRAFT; PUBLISHED; ARCHIVED }
enum BlogPostCategory { NEWS; ANNOUNCEMENT; POLICY_UPDATE; TOUR_STORY }
interface BlogPostRepository
interface BlogPostService
class BlogPostServiceImpl
class BlogPostController
class PublicBlogController
class BlogMediaService
class BlogMediaController
class BlogHtmlSanitizer
class BlogMediaLibraryStore
BlogPost --> BlogPostStatus
BlogPost --> BlogPostCategory
BlogPostServiceImpl ..|> BlogPostService
BlogPostServiceImpl --> BlogPostRepository
BlogPostServiceImpl --> BlogHtmlSanitizer
BlogMediaService --> BlogMediaLibraryStore
BlogPostController --> BlogPostService
PublicBlogController --> BlogPostService
BlogMediaController --> BlogMediaService
@enduml
```

### 5.2 Data Structure

| Column | Type | Null | Rule |
|---|---|---|---|
| id | UUID | No | PK |
| slug | varchar(180) | No | Unique, stable |
| title | varchar(200) | No | Trimmed |
| excerpt | varchar(500) | No | SEO/list summary |
| content | text | No | HTML đã sanitize, max 100,000 at API |
| cover_image_url | varchar(1000) | Yes | HTTP(S) hoặc managed blog-media URL |
| author_id | UUID | No | FK accounts |
| author_name | varchar(120) | No | Snapshot |
| category | varchar(30) | No | Enum check |
| status | varchar(20) | No | Enum check |
| published_at | timestamptz | Yes | Required if published |
| created_at/updated_at | timestamptz | No | Audit timestamps |

Migration: `V32__blog_posts.sql`, `V52__blog_media_library_policy.sql`.

Blog media catalog: `system_policies` (`category=BLOG`, `code=MEDIA_LIBRARY`, `value_jsonb` array). Mỗi entry: `id`, `document_metadata_id`, `uploaded_by`, `media_type`, `usage`, `created_at`. File S3 metadata vẫn ở `document_metadata`.


## 6. Dynamic Modeling (Mô hình Động)

### 6.1 Public Happy Path

```plantuml
@startuml Blog_Public_Happy
actor Guest
participant PublicBlogListPage
participant PublicBlogController
participant BlogPostService
database PostgreSQL
Guest -> PublicBlogListPage: GET /blog
PublicBlogListPage -> PublicBlogController: GET /api/v1/public/blog-posts
PublicBlogController -> BlogPostService: findPublished(category, keyword)
BlogPostService -> PostgreSQL: status=PUBLISHED order by published_at DESC
PostgreSQL --> BlogPostService: rows
BlogPostService --> PublicBlogListPage: ApiResponse<List<BlogPostResponse>>
Guest -> PublicBlogListPage: Chọn slug
PublicBlogListPage -> PublicBlogController: GET /public/blog-posts/{slug}
PublicBlogController --> Guest: Published article
@enduml
```

### 6.2 Management Publish

```plantuml
@startuml Blog_Publish
actor Admin
participant BlogPostEditorPage
participant BlogPostController
participant BlogPostService
database PostgreSQL
Admin -> BlogPostEditorPage: Xác nhận xuất bản
BlogPostEditorPage -> BlogPostController: PATCH /blog-posts/{id}/publish + JWT
BlogPostController -> BlogPostService: publish(id)
BlogPostService -> PostgreSQL: UPDATE status, published_at
PostgreSQL --> BlogPostService: saved post
BlogPostService --> Admin: PUBLISHED response
@enduml
```

### 6.3 State Machine

```plantuml
@startuml Blog_State
[*] --> DRAFT : create
DRAFT --> PUBLISHED : publish
DRAFT --> ARCHIVED : archive
PUBLISHED --> ARCHIVED : archive
ARCHIVED --> PUBLISHED : publish/re-publish
note right of ARCHIVED
  Archived content is read-only.
  No hard delete endpoint.
end note
@enduml
```

**Invariants:** public chỉ thấy `PUBLISHED`; `PUBLISHED` phải có `publishedAt`; slug không đổi khi update; archived không được edit.

---

## 7. Domain Event Catalog

Hiện implementation dùng synchronous transaction và chưa phát domain event vì không có subscriber/audit event bus cho content.

| Event dự kiến | Trigger | Subscriber tương lai | Async |
|---|---|---|---|
| `BlogPostPublished` | Publish thành công | Sitemap/RSS/Search index | Yes |
| `BlogPostArchived` | Archive thành công | Search de-indexer | Yes |

Việc thêm event là backward-compatible enhancement và cần outbox nếu subscriber ảnh hưởng dữ liệu bên ngoài.

---

## 8. Interface Specification (Đặc tả Giao diện)

### 8.1 Service Interface — @version 1.0

```java
public interface BlogPostService {
    BlogPostResponse create(UpsertBlogPostRequest request, UUID actorId);
    BlogPostResponse update(UUID id, UpsertBlogPostRequest request);
    BlogPostResponse publish(UUID id);
    BlogPostResponse archive(UUID id);
    BlogPostResponse findAdminById(UUID id);
    List<BlogPostResponse> findAdmin(BlogPostStatus status, String keyword);
    List<BlogPostResponse> findPublished(BlogPostCategory category, String keyword);
    BlogPostResponse findPublishedBySlug(String slug);
}
```

### 8.2 Repository Interface — @version 1.0

Repository hỗ trợ unique slug, public lookup kèm status, list management theo `updatedAt`, list public theo `publishedAt`. Không có repository-level custom delete.

### 8.3 Frontend Contract

- `blogApi.js`: unwrap `ApiResponse`; public và management functions tách riêng; `uploadBlogMedia(file, usage)`.
- `BlogRichTextEditor.jsx`: TinyMCE self-hosted, upload handler gọi `/blog-media`.
- Public routes: `/blog`, `/blog/:slug`.
- Management routes: `/management/blog-posts`, `/new`, `/:id`.

---

## 9. API Specification

### 9.1 Endpoints

| Method | Path | Auth | Role/Permission | Idempotent |
|---|---|---|---|---|
| GET | `/api/v1/public/blog-posts` | None | Guest | Yes |
| GET | `/api/v1/public/blog-posts/{slug}` | None | Guest | Yes |
| GET | `/api/v1/public/blog-media/{id}` | None | Guest | Yes (302 redirect) |
| POST | `/api/v1/blog-media` | JWT | `BLOG_MANAGE` | No |
| GET | `/api/v1/blog-posts` | JWT | `BLOG_MANAGE` | Yes |
| GET | `/api/v1/blog-posts/{id}` | JWT | `BLOG_MANAGE` | Yes |
| POST | `/api/v1/blog-posts` | JWT | `BLOG_MANAGE` | No |
| PUT | `/api/v1/blog-posts/{id}` | JWT | `BLOG_MANAGE` | Yes |
| PATCH | `/api/v1/blog-posts/{id}/publish` | JWT | `BLOG_MANAGE` | No; duplicate → 409 |
| PATCH | `/api/v1/blog-posts/{id}/archive` | JWT | `BLOG_MANAGE` | No; duplicate → 409 |

Query public: `category=NEWS|ANNOUNCEMENT|POLICY_UPDATE|TOUR_STORY`, `keyword=...`.

### 9.2 Upsert Request

```json
{
  "title": "Chuẩn bị an toàn trước chuyến đi",
  "excerpt": "Danh sách việc nhà trường và phụ huynh cần chuẩn bị.",
  "content": "<p>Đây là nội dung đoạn một.</p><p>Đây là nội dung đoạn hai.</p>",
  "coverImageUrl": "/api/v1/public/blog-media/11111111-1111-1111-1111-111111111111",
  "category": "NEWS"
}
```

Success tạo mới: HTTP `201`, envelope `success=true`, `data.status=DRAFT`.

---

## 10. Bảng mã lỗi (Error Codes)

| Code | HTTP | Message EN | Message VI | Trigger |
|---|---:|---|---|---|
| `BLOG_POST_NOT_FOUND` | 404 | Blog post not found | Không tìm thấy bài viết | ID/slug không tồn tại hoặc không published |
| `BLOG_AUTHOR_NOT_FOUND` | 404 | Author account not found | Không tìm thấy tài khoản tác giả | JWT subject không map account |
| `BLOG_ARCHIVED_READ_ONLY` | 409 | Archived posts cannot be edited | Bài lưu trữ không thể sửa | PUT archived |
| `BLOG_ALREADY_PUBLISHED` | 409 | Post is already published | Bài đã được xuất bản | Publish lặp |
| `BLOG_ALREADY_ARCHIVED` | 409 | Post is already archived | Bài đã được lưu trữ | Archive lặp |
| `BLOG_CONTENT_REQUIRED` | 400 | Blog content is required | Nội dung bài viết không hợp lệ | HTML rỗng sau sanitize |
| `BLOG_MEDIA_REQUIRED` | 400 | Media file is required | Thiếu file media | Upload multipart rỗng |
| `BLOG_MEDIA_TYPE_NOT_ALLOWED` | 400 | Media type not allowed | Loại file không được hỗ trợ | MIME ngoài whitelist |
| `BLOG_MEDIA_TOO_LARGE` | 413 | Media too large | File vượt giới hạn dung lượng | >10MB ảnh / >50MB video |
| `BLOG_MEDIA_COVER_IMAGE_REQUIRED` | 400 | Cover media must be an image | Ảnh đại diện phải là ảnh | Upload video làm cover |
| `BLOG_MEDIA_NOT_FOUND` | 404 | Blog media not found | Không tìm thấy media | ID asset không tồn tại |
| `VALIDATION_FAILED` | 400 | Validation failed | Dữ liệu không hợp lệ | DTO invalid |
| `ACCESS_DENIED` | 403 | Access denied | Không đủ quyền | Thiếu BLOG_MANAGE |

---

## 11. Quy trình Triển khai (Step-by-Step)

### 11.1 Prerequisites

- [ ] Review migration V32/V33 và backup database.
- [ ] Role `ADMIN` tồn tại để seed `BLOG_MANAGE`.
- [ ] Backend Java 17, PostgreSQL và frontend Node/npm sẵn sàng.

### 11.2 Implementation/Deploy

```powershell
cd 05-Development/ventourkid-api
# Project không cài Flyway: chạy reference SQL thủ công trên DB đích.
psql "$env:DATABASE_URL" -f "src/main/resources/db/migration/V32__blog_posts.sql"
.\mvnw.cmd test
.\mvnw.cmd spring-boot:run

cd ../ventourkid-web
npm install
# Optional: $env:PRERENDER_API_BASE_URL="http://localhost:8080/api"; $env:PRERENDER_SITE_URL="https://your.domain"
npm run build
# sinh dist/blog/**/index.html + sitemap.xml + robots.txt (fail-soft nếu API offline)
```

Project không dùng Flyway. Hibernate `ddl-auto=update` có thể tạo table/column từ entity, nhưng V32 vẫn phải chạy thủ công để có check constraints, indexes, foreign key và permission seed. `CatalogPermissionSeeder` là fallback idempotent để tạo/gán `BLOG_MANAGE` khi backend khởi động. Sau deploy, đăng nhập admin, tạo draft, publish rồi xác minh `/blog/{slug}`. **Sau mỗi lần publish bài mới, chạy lại `npm run build` (hoặc `npm run prerender:blog`) để cập nhật HTML prerender/sitemap.**

### 11.3 Deployment Checklist

- [ ] V32 thành công; index và constraints tồn tại.
- [ ] `BLOG_MANAGE` được gán ADMIN.
- [ ] Public GET trả 200 không JWT.
- [ ] Draft không xuất hiện public.
- [ ] Frontend build artifact được deploy (kèm `dist/blog/**`, `sitemap.xml`).
- [ ] View-source `/blog/{slug}` có `<title>` và JSON-LD trước khi chạy JS.
- [ ] Error rate < 1% trong 10 phút đầu.

---

## 12. Rollback & Incident Runbook

### 12.1 Trigger

| Điều kiện | Ngưỡng | Quyết định |
|---|---|---|
| Public API 5xx | >5%/5 phút | On-call |
| Draft lộ công khai | Bất kỳ | Tech Lead — rollback ngay |
| Migration fail | Bất kỳ | DBA/Tech Lead |
| Frontend blank page | >1% sessions | On-call |

### 12.2 Procedure

1. Disable link `/blog` hoặc rollback frontend artifact.
2. Rollback backend deployment về version trước.
3. Không tự ý drop `blog_posts`; giữ dữ liệu để forward-fix.
4. Nếu V32 đang chạy trong transaction thủ công và chưa commit, thực hiện `ROLLBACK`.
5. Nếu V32 đã commit, tạo reference SQL sửa tiếp theo; chỉ drop table khi backup và Tech Lead phê duyệt.
6. Smoke test `/actuator/health`, `/home`, `/tour-packages`.

### 12.3 Notification/PIR

Thông báo on-call và Tech Lead ngay. Nếu nội dung draft bị lộ, thông báo Product Owner trong 30 phút; hoàn thành PIR trong 48 giờ.

---

## 13. Kịch bản Kiểm thử Chi tiết

Mọi test dùng `SYNTHETIC`, không dùng PII production.

| TC | Layer | Scenario | Expected |
|---|---|---|---|
| BLOG-TC-001 | Unit | Tạo tiêu đề tiếng Việt | Slug không dấu, status DRAFT |
| BLOG-TC-002 | Unit | Slug trùng | Suffix `-2` |
| BLOG-TC-003 | Unit | Public lookup draft | 404 |
| BLOG-TC-004 | Unit | Publish draft | PUBLISHED + publishedAt |
| BLOG-TC-005 | Unit | Keyword public | Chỉ trả kết quả match |
| BLOG-TC-006 | API | Guest list | 200, không JWT |
| BLOG-TC-007 | Security | User thiếu BLOG_MANAGE POST | 403, DB unchanged |
| BLOG-TC-008 | Validation | URL ảnh `javascript:` | 400 |
| BLOG-TC-009 | UI | API empty | Empty state |
| BLOG-TC-010 | UI | Slug missing | Generic not-found |
| BLOG-TC-011 | Security | Content chứa `<script>` | Hiển thị text, không execute |
| BLOG-TC-012 | UI/SEO | Mở bài published | title/meta/canonical/JSON-LD đúng |

---

## 14. Phương pháp Xác minh

```sql
SELECT slug, status, published_at
FROM blog_posts
ORDER BY updated_at DESC;

SELECT COUNT(*)
FROM blog_posts
WHERE status = 'PUBLISHED' AND published_at IS NULL;
-- Expected: 0
```

```powershell
cd 05-Development/ventourkid-api
.\mvnw.cmd -Dtest=BlogPostServiceImplTest test

cd ../ventourkid-web
npx eslint "src/features/blog/**/*.{js,jsx}"
npm run build
```

---

## 15. Mẫu thử thực tế (API Verification Samples)

```bash
curl "http://localhost:8080/api/v1/public/blog-posts?category=NEWS"
```

```bash
curl -X POST "http://localhost:8080/api/v1/blog-posts" \
  -H "Authorization: Bearer ${JWT_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"title":"Tin mới","excerpt":"Tóm tắt","content":"Nội dung","coverImageUrl":"","category":"NEWS"}'
```

```bash
curl -X PATCH "http://localhost:8080/api/v1/blog-posts/${ID}/publish" \
  -H "Authorization: Bearer ${JWT_TOKEN}"
```

---

## 16. Bảng tổng hợp phân quyền (Authorization Matrix)

| Endpoint | GUEST | Authenticated user | ADMIN + BLOG_MANAGE |
|---|---:|---:|---:|
| GET `/public/blog-posts` | ✅ | ✅ | ✅ |
| GET `/public/blog-media/{id}` | ✅ | ✅ | ✅ |
| POST `/blog-media` | ❌ | ❌ | ✅ |
| GET `/blog-posts/**` | ❌ | ❌ | ✅ |
| POST/PUT/PATCH `/blog-posts/**` | ❌ | ❌ | ✅ |
| DELETE | N/A | N/A | N/A |

---

## 17. AI Prompt Constraints (CASE 2.0)

### 17.1 Constraint Summary

| # | Constraint | Source | Last Verified |
|---|---|---|---|
| C1 | Public query phải ràng buộc `status=PUBLISHED` tại service/repository | BLOG-BR-001, BLOG-ADR-001 | 2026-07-17 |
| C2 | Không thay slug khi update title | BLOG-BR-002, BLOG-ADR-002 | 2026-07-17 |
| C3 | Content HTML phải sanitize trước lưu; chỉ render HTML đã sanitize | BLOG-BR-003, BLOG-ADR-003 | 2026-07-17 |
| C6 | Media blog upload qua S3 API nội bộ, không nhập URL tùy ý trong editor | BLOG-BR-005, BLOG-ADR-005 | 2026-07-17 |
| C4 | Mutation yêu cầu authority `BLOG_MANAGE` | §16 | 2026-07-17 |
| C5 | Không thêm DELETE; dùng archive | BLOG-BR-004, BLOG-ADR-004 | 2026-07-17 |
| C7 | Public blog dùng SPA + build-time prerender; không chuyển SSR trừ khi có ADR mới | BLOG-BR-007, BLOG-ADR-006 | 2026-07-17 |

### 17.2 Constraint Injection Block

```text
[CONSTRAINT BLOCK — Module: VentourKids Blog]
Theo KTBMS-BLOG-IMP-001:
1. Public API chỉ trả BlogPost.status=PUBLISHED.
2. Slug được tạo một lần và không đổi khi cập nhật tiêu đề.
3. Content là HTML đã sanitize bằng jsoup; inline media URL phải thuộc `/api/v1/public/blog-media/{uuid}`.
4. Tất cả management mutation yêu cầu BLOG_MANAGE.
5. Không hard-delete; archive theo state machine §6.3.
6. Upload ảnh/video blog qua `/api/v1/blog-media` và lưu trên S3.
7. SEO public blog: SPA + prerender (`scripts/prerender-blog.mjs`), không SSR framework.

[TASK BLOCK]
Implementation phải giữ interface §8, error codes §10, auth matrix §16
và tests phải cover các scenario §13.
```

### 17.3 Quality Checklist

- [x] Mỗi constraint traceable.
- [x] Interface và auth matrix tồn tại.
- [x] Không có contract giả định ngoài codebase.
- [ ] Tech Lead re-verify trước sprint kế tiếp.

## PHỤ LỤC

| Thuật ngữ | Định nghĩa |
|---|---|
| Slug | Chuỗi URL duy nhất, dễ đọc, ổn định |
| Draft | Bản nháp nội bộ, không public |
| Published | Bài được phép xuất hiện công khai |
| Archived | Bài bị ẩn và read-only, vẫn giữ lịch sử |

Tài liệu tham chiếu: SRS Report 3; `00-Policy/PHASE-3_EDS.md`; `00-Policy/PHASE-4_Test-Spec.md`; `04-Implement/blog/KTBMS-BLOG-TDD-001_blog_management.md`.
