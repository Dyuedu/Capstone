# ENGINEERING DOCUMENTATION SPECIFICATION
# VK-IAM-EDS-001 — School Representative Self-Registration & Admin Approval

| Field | Value |
|-------|-------|
| **Document ID** | `VK-IAM-EDS-001` |
| **Version** | `1.5` |
| **Date** | `2026-07-29` |
| **Status** | `Reconciled to code` |
| **Document Owner** | `Hoang Van Duy — Backend / Requirements Owner` |
| **Author** | `ChatGPT — Technical Documentation Assistant` |
| **Reviewed by** | `[ ] Tech Lead — Pending` |
| **DPO Sign-off** | `[ ] Pending — module xử lý PII và tài liệu xác minh` |
| **Approved by** | `[ ] Principal Architect — Pending` |
| **Last Review** | `2026-06-28` |
| **Based on EDS** | `PHASE-3_EDS.md v2.0` |
| **Tech Stack** | `Spring Boot + Spring Security + Spring Data JPA`, `Vite + React`, `Flutter` |

---

> ## ✅ ĐỐI CHIẾU CODE (2026-07-29)
> Tài liệu này bám sát code — state machine khớp enum `RegistrationRequestStatus` thực tế (`PENDING_PHONE_VERIFICATION → PENDING_ADMIN_APPROVAL → {APPROVED | REVISION_REQUIRED → PENDING_ADMIN_APPROVAL | FINAL_REJECTED} `, + `CANCELLED`/`EXPIRED`). Ghi chú vị trí code để tra cứu:
> - **Feature:** `com.ventourkids.features.schoolregistration` (controller/service/dto) + entity ở `identity` (`SchoolRepresentativeRegistrationRequest`, `RegistrationRequestStatus`, `RegistrationRevisionSession`, `AccountStatus`).
> - **Endpoint (self-registration):** base `POST /api/v1/auth/school-representative-requests` (submit) · `POST …/phone-verification` · `GET …/{requestId}/status` · place autocomplete/details `GET …/place/autocomplete` · `GET …/place/details` (nhà cung cấp bản đồ). Tìm trường qua `PublicSchoolController`.
> - **Phía Admin duyệt/từ chối/yêu-cầu-sửa** đặc tả ở bộ `04-Implement/admin/KTBMS-IAM-EDS-002_admin_school_representative_approval.md` (không lặp ở đây).
> - `AccountStatus` liên quan: `PENDING_SCHOOL_REVIEW, PHONE_VERIFICATION_PENDING, ADMIN_APPROVAL_PENDING, REVISION_REQUIRED, FINAL_REJECTED` (+ `ACTIVE` sau khi duyệt). File proof lưu S3 qua `AwsS3ProofDocumentStorageService` (`documentId` → `DocumentMetadata`, presigned URL regenerate).
> - `ddl-auto: none` — schema qua SQL tay `database/sql-reference/V*`.

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-06-28 | ChatGPT — Technical Documentation Assistant | Bổ sung chính sách cleanup/anonymization cho hồ sơ `FINAL_REJECTED`/`EXPIRED`; bổ sung cơ chế chống trùng trường bằng `school_dedupe_keys` và Admin merge duplicate schools. |
| 2026-06-28 | ChatGPT — Technical Documentation Assistant | Cập nhật mô hình dữ liệu tách `accounts`, `school_representative_profiles`, `schools`; bổ sung luồng `REVISION_REQUIRED` bằng Continue Registration + phone OTP + revision token. |
| 2026-06-28 | ChatGPT — Technical Documentation Assistant | Bổ sung thiết kế Amazon S3 private bucket, backend-only AWS credentials và Presigned GET URL cho Admin xem file minh chứng. |
| 2026-06-28 | ChatGPT — Technical Documentation Assistant | Sửa luồng xác minh bắt buộc từ email sang số điện thoại bằng OTP SMS trước khi Admin duyệt. |
| 2026-06-27 | ChatGPT — Technical Documentation Assistant | Tạo EDS lần đầu cho feature đăng kí tài khoản đại diện nhà trường và Admin duyệt role `SCHOOL_REPRESENTATIVE`. |

---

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
13. [Kịch bản Kiểm thử Chi tiết](#13-kịch-bản-kiểm-thử-chi-tiết)
14. [Phương pháp Xác minh](#14-phương-pháp-xác-minh)
15. [Mẫu thử thực tế](#15-mẫu-thử-thực-tế-api-verification-samples)
16. [Bảng tổng hợp phân quyền](#16-bảng-tổng-hợp-phân-quyền-authorization-matrix)
17. [AI Prompt Constraints](#17-ai-prompt-constraints-case-20)
18. [Phụ lục](#18-phụ-lục)

---

## 1. Tổng quan Module

### 1.1 Mục đích

Feature **School Representative Self-Registration & Admin Approval** cho phép người đại diện nhà trường tự gửi yêu cầu đăng kí tài khoản trên Web hoặc Mobile. Hệ thống chỉ tạo tài khoản ở trạng thái chờ xác minh/chờ duyệt. Role `SCHOOL_REPRESENTATIVE` chỉ được gán sau khi Admin duyệt hồ sơ.

Feature này bổ sung luồng rõ ràng cho `UC-AUTH-01 Register Account`, phục vụ actor **School Representative** trước khi họ có thể sử dụng các use case như `UC-SCH-01 Create School Booking Request`, `UC-SCH-03 Upload Student Roster`, `UC-SCH-05 Request Teacher Accounts`.

### 1.2 Scope

**In scope**

- Public registration form for School Representative.
- Phone OTP verification before admin review.
- Proof document upload for school authorization evidence.
- Admin review list/detail.
- Admin approve registration request.
- Admin request revision, optionally send email asking for additional documents, and allow applicant to continue registration through phone OTP without logging in.
- Final rejection only after expiry, max revision attempts, or explicit final reject.
- Account activation and role assignment after approval.
- Audit log and notification events.
- Vite + React implementation for Web.
- Flutter implementation for Mobile/PWA-like mobile app.
- Spring Boot REST APIs and service layer.

**Out of scope**

- Direct creation of tour booking during registration.
- Import student roster during registration.
- Parent registration flow.
- Teacher account request flow after School Representative is approved.
- Manual offline approval.
- Direct integration with government school database.

### 1.3 Module Metadata

| Field | Value |
|-------|-------|
| **Module Name** | `School Representative Registration` |
| **Bounded Context** | `Identity & Access Management / School Onboarding` |
| **Data Classification** | `PII` |
| **Compliance Scope** | `Vietnam personal data protection principles`, `Internal privacy policy`, `GDPR-like minimization and security controls where applicable` |
| **Upstream Dependencies** | `Amazon S3 Storage Service`, `SMS/Notification Service`, `Audit Service`, `Role & Permission Service` |
| **Downstream Consumers** | `School Booking`, `Roster Management`, `Admin Account Management`, `Notification Center` |
| **Primary Backend Package** | `com.ventourkids.iam.schoolregistration` |
| **Primary Web Feature Folder** | `src/features/auth/school-representative-registration` |
| **Primary Mobile Feature Folder** | `lib/features/auth/school_representative_registration` |

### 1.4 Key Business Rules

| Rule ID | Rule |
|---------|------|
| `BR-SR-001` | Guest may submit a School Representative registration request. |
| `BR-SR-002` | A submitted request must not grant `SCHOOL_REPRESENTATIVE` role immediately. |
| `BR-SR-003` | Phone number must be verified by OTP before Admin can approve the request. |
| `BR-SR-004` | Admin must review school information and proof document before approval. |
| `BR-SR-005` | Approval activates account and assigns exactly one role `SCHOOL_REPRESENTATIVE`. |
| `BR-SR-006` | Rejection must store reviewer, timestamp, and rejection reason. |
| `BR-SR-007` | Duplicate email or phone cannot create another active account or another pending request. |
| `BR-SR-008` | Proof document must be stored in a private Amazon S3 bucket and exposed only to Admin through short-lived Presigned GET URL after RBAC check. |
| `BR-SR-009` | Password and proof file bytes must never be logged. |
| `BR-SR-010` | School Representative registration must collect only necessary PII for verification. |
| `BR-SR-011` | Phone OTP must expire after a short TTL and must be stored as a hash, not plaintext. |
| `BR-SR-012` | Phone OTP verification must enforce resend cooldown and max failed attempts. |
| `BR-SR-013` | AWS `accessKeyId` and `secretAccessKey` must exist only in Spring backend runtime configuration; React/Vite and Flutter must never receive AWS credentials. |
| `BR-SR-014` | S3 object keys must use opaque UUID-based paths and must not contain school name, phone number, email, or original filename. |
| `BR-SR-015` | Presigned GET URL TTL must be short-lived, default 5 minutes, and must not exceed configured maximum. |
| `BR-SR-016` | `accounts` stores login/authentication data only; School Representative personal/position data is stored in `school_representative_profiles`; school organization data is stored in `schools`. |
| `BR-SR-017` | A school record created from self-registration starts as `PENDING_VERIFICATION` and becomes `ACTIVE` only when Admin approves the related request. |
| `BR-SR-018` | Admin revision request changes request status to `REVISION_REQUIRED`; it does not activate the account and does not assign role. |
| `BR-SR-019` | Applicant cannot login while account is pending/revision-required; applicant may only continue registration via phone OTP and short-lived revision token. |
| `BR-SR-020` | After revision submission, request returns to `PENDING_ADMIN_APPROVAL`; if phone is changed, phone OTP verification is required again. |
| `BR-SR-021` | `FINAL_REJECTED` and `EXPIRED` onboarding data must not be kept forever. A scheduled retention job must purge S3 proof objects, anonymize or delete never-activated accounts/profiles, and remove orphan `PENDING_VERIFICATION` schools when safe. |
| `BR-SR-022` | School creation must run deduplication before insert. The system must reuse an existing matching school or force Admin duplicate review/merge instead of blindly creating a second real-world school record. |

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Requirement ID | Loại | Mô tả yêu cầu | Thành phần Code | Compliance Target | ADR liên quan |
|----------------|------|---------------|-----------------|-------------------|---------------|
| `UC-AUTH-01` | Use Case | Guest creates account using approved role-specific registration flow | `SchoolRepresentativeRegistrationController.register()` | Access control | `ADR-001` |
| `US-SR-001` | User Story | As a school representative, I submit a registration request with school and position information | `SchoolRepresentativeRegistrationService.submitRequest()` | Data minimization | `ADR-001`, `ADR-002` |
| `US-SR-002` | User Story | As an admin, I approve a verified request and activate the account | `AdminSchoolRepresentativeApprovalService.approve()` | Least privilege | `ADR-003` |
| `US-SR-003` | User Story | As an admin, I request revision for an incomplete request and may send a revision email | `AdminSchoolRepresentativeApprovalService.requestRevision()`, `RevisionNotificationService.sendRevisionEmail()` | Auditability | `ADR-003` |
| `US-SR-004` | User Story | As an applicant, I continue a rejected/incomplete registration by phone OTP and resubmit corrected profile/school/proof data without logging in | `RegistrationRevisionService.requestRevisionOtp()`, `RegistrationRevisionService.verifyRevisionOtp()`, `RegistrationRevisionService.resubmitRevision()` | Account integrity | `ADR-001` |
| `BR-SR-016` | Business Rule | Account/profile/school data must be separated | `Account`, `SchoolRepresentativeProfile`, `School` entities | Data minimization | `ADR-005` |
| `BR-SR-002` | Business Rule | No role granted before admin approval | `RoleAssignmentService.assignSchoolRepresentativeRole()` | Least privilege | `ADR-003` |
| `BR-SR-003` | Business Rule | Phone number verified before approval | `PhoneOtpVerificationService.verifyRegistrationOtp()` | Account integrity | `ADR-001` |
| `BR-SR-008` | Business Rule | Proof document stored in private S3 and exposed only via Admin-only Presigned GET URL | `S3ProofDocumentStorageService.storePrivate()`, `S3PresignedUrlService.createAdminViewUrl()` | PII security | `ADR-002` |
| `BR-SR-009` | Business Rule | No password/proof bytes in logs | `AuditLogSanitizer`, `RequestLoggingFilter` | PII security | `ADR-004` |
| `BR-SR-021` | Business Rule | Failed onboarding data cleaned after retention | `SchoolRepresentativeRegistrationRetentionJob` | Data minimization | `ADR-006` |
| `BR-SR-022` | Business Rule | School deduplication before create/approve | `SchoolDeduplicationService`, `SchoolMergeService` | Data integrity | `ADR-007` |
| `ADR-001` | Decision | Two-stage self-registration: phone OTP verification then admin approval | `RegistrationRequestStatus` FSM | Account integrity | — |
| `ADR-002` | Decision | Store proof document in private Amazon S3 bucket; DB stores metadata only; Admin views through short-lived Presigned GET URL | `DocumentMetadata`, `S3ProofDocumentStorageService`, `S3PresignedUrlService` | PII security | — |
| `ADR-003` | Decision | Admin-only approval activates account and role | `@PreAuthorize("hasRole('ADMIN')")` | Least privilege | — |
| `ADR-004` | Decision | Audit append-only, sanitized payload | `AuditLogService.append()` | Accountability | — |
| `ADR-006` | Decision | Retention job for failed onboarding data | `SchoolRepresentativeRegistrationRetentionJob` | Data minimization | — |
| `ADR-007` | Decision | School dedupe keys and Admin merge review | `SchoolDeduplicationService`, `SchoolMergeService` | Data integrity | — |

---

## 3. Architecture Decision Records (ADR)

### ADR-001 — Two-stage registration: phone OTP verification then admin approval

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead`, `Backend Owner`, `DPO` |
| **Date** | `2026-06-28` |
| **Supersedes** | `N/A` |

#### Bối cảnh

School Representative có quyền nghiệp vụ nhạy cảm: tạo booking, upload roster học sinh, yêu cầu teacher accounts. Nếu tự đăng kí và được gán role ngay, người ngoài có thể truy cập dashboard trường hoặc gửi yêu cầu giả.

#### Options Considered

| Phương án | Mô tả | Ưu điểm | Nhược điểm |
|-----------|-------|---------|------------|
| A | Tự đăng kí và active role ngay | UX nhanh | Rủi ro giả mạo trường, sai least privilege |
| B | Admin tạo tài khoản thủ công | An toàn | Tốn công, không thuận tiện |
| C | Guest tự gửi request, phone OTP verify, Admin duyệt role | Cân bằng UX và kiểm soát | Cần thêm trạng thái, UI duyệt |

#### Decision

Chọn **Phương án C**. Account được tạo ở trạng thái `PHONE_VERIFICATION_PENDING`, sau đó chuyển `ADMIN_APPROVAL_PENDING`. Role chỉ được gán khi Admin approve.

#### Consequences

**Tích cực**

- Giảm nguy cơ giả mạo đại diện trường.
- Có audit đầy đủ cho onboarding.
- Phù hợp với luồng Admin Manage Account và Role Permission.

**Trade-offs**

- Luồng đăng kí dài hơn.
- Cần notification và màn Admin review.

**Compliance Impact**

- Hỗ trợ data minimization và accountability.
- Không cấp quyền nhạy cảm khi chưa xác minh.

---

### ADR-002 — Store proof document in Amazon S3 private bucket and expose via Presigned GET URL

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Backend Owner`, `DPO`, `Principal Architect` |
| **Date** | `2026-06-28` |
| **Supersedes** | `ADR-002 v1.1 — generic private object storage` |

#### Bối cảnh

Proof document có thể chứa tên người đại diện, số điện thoại, chức vụ, chữ ký, dấu trường hoặc công văn ủy quyền. Đây là PII/Confidential data. Hệ thống cần lưu file để Admin kiểm tra, nhưng không được tạo public URL cố định và không được để frontend/mobile giữ AWS credential.

#### Options Considered

| Phương án | Mô tả | Ưu điểm | Nhược điểm |
|-----------|-------|---------|------------|
| A | Lưu file trực tiếp trong DB | Đơn giản transaction | DB phình lớn, backup chứa file nhạy cảm, khó lifecycle |
| B | S3 public URL | Dễ hiển thị | Rò rỉ tài liệu, không kiểm soát RBAC sau khi URL lộ |
| C | Spring backend upload file lên private S3, DB lưu metadata, Admin xem qua Presigned GET URL ngắn hạn | An toàn, phù hợp MVP, credentials không rời backend | Backend chịu tải upload file nhỏ, cần cấu hình S3 |
| D | Client upload trực tiếp bằng Presigned PUT URL | Giảm tải backend | Phức tạp hơn, cần finalize/HEAD object và chống orphan object |

#### Decision

Chọn **Phương án C** cho MVP. React/Vite và Flutter gửi `multipart/form-data` về Spring API. Spring validate MIME/size/checksum rồi upload file lên **Amazon S3 private bucket** bằng AWS SDK. DB chỉ lưu metadata gồm `storageProvider=S3`, `bucketName`, `objectKey`, `originalFilename`, `mimeType`, `sizeBytes`, `checksumSha256`, `etag`, `versionId`, `visibility=PRIVATE`.

Admin không nhận public URL. Khi Admin mở file minh chứng, Spring kiểm tra `ROLE_ADMIN`, sau đó tạo **Presigned GET URL** thời hạn ngắn, mặc định 5 phút, trả về cho UI. AWS `accessKeyId` và `secretAccessKey` chỉ được cấu hình ở Spring backend bằng environment variables hoặc secret manager; tuyệt đối không đưa vào React/Vite hoặc Flutter.

#### S3 Storage Contract

| Item | Quy định |
|------|----------|
| Bucket | Private bucket, ví dụ `ventourkids-private-documents` |
| Public access | Block all public access |
| Object ownership | ACL disabled / bucket-owner-enforced |
| Encryption | SSE-S3 tối thiểu; SSE-KMS nếu môi trường production yêu cầu |
| Object key | `school-representative-proof/{requestId}/{documentId}.{ext}` |
| Forbidden key content | Không chứa tên trường, email, số điện thoại, CCCD, tên file gốc |
| Presigned GET TTL | Default 5 minutes; maximum 10 minutes |
| Client credentials | React/Vite và Flutter không bao giờ nhận AWS access key / secret key |
| Upload strategy | Backend upload direct to S3 for MVP; Presigned PUT là future enhancement, không nằm trong scope feature này |

#### Consequences

**Tích cực**

- Không expose tài liệu qua public URL cố định.
- AWS credentials chỉ nằm ở backend, giảm rủi ro lộ key từ browser/mobile.
- DB nhẹ hơn vì chỉ lưu metadata.
- Dễ áp dụng lifecycle retention cho final-rejected/expired proof documents.

**Trade-offs**

- Backend cần cấu hình AWS SDK, bucket policy, IAM policy và xử lý lỗi upload.
- Cần test để bảo đảm Presigned URL chỉ tạo sau RBAC check.
- Cần job cleanup object khi request expired/rejected theo retention policy.

**Compliance Impact**

- Hỗ trợ least privilege, data minimization và secure processing.
- Giảm nguy cơ PII leak qua log, public URL, object key hoặc client-side credentials.

---

### ADR-003 — Approval endpoint requires ADMIN only

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead`, `Security Owner` |
| **Date** | `2026-06-28` |
| **Supersedes** | `N/A` |

#### Decision

Only `ADMIN` can approve, request revision, send revision email, or final-reject a School Representative registration request. `SALES_STAFF` may view or comment later if business requires, but cannot activate account, ask for revision, or assign role in MVP.

#### Compliance Impact

- Enforces least privilege.
- Prevents unauthorized role escalation.

---

### ADR-004 — Append-only audit with sanitized payload

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `DPO`, `Backend Owner` |
| **Date** | `2026-06-28` |
| **Supersedes** | `N/A` |

#### Decision

Every state transition emits an append-only audit log. Audit payload must not include password, OTP code, proof document bytes, or raw sensitive file content.

---

### ADR-005 — Separate login account, representative profile, and school entity

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Backend Owner`, `Principal Architect` |
| **Date** | `2026-06-28` |
| **Supersedes** | `N/A` |

#### Bối cảnh

Registration flow collects three different kinds of data: authentication data, personal/position data of the applicant, and organization data of the school. Keeping all of them in `accounts` would make the identity table too large and would mix login concerns with domain onboarding concerns.

#### Decision

Use three separated entities:

- `accounts`: login and authentication data only (`phone_number`, `email`, `password_hash`, `auth_provider`, `status`, terms fields, timestamps).
- `school_representative_profiles`: applicant identity and representative information (`full_name`, `position_title`, `department`, `contact_email`, `contact_phone`, account link, school link after approval or while pending).
- `schools`: school organization data with the exact MVP schema: `id`, `name`, `address_line`, `phone`, `email`, `website_url`, `status`, `created_at`, `updated_at`.

The registration request references account, profile, school, and proof document metadata instead of duplicating all data permanently.

#### Consequences

**Tích cực:**

- Cleaner JPA model and simpler login table.
- Better data minimization and future extensibility for other profile types.
- School can be auto-created as `PENDING_VERIFICATION` during self-registration and activated when Admin approves.

**Trade-offs:**

- Registration service must create/update multiple entities in a single transaction.
- More joins are needed for Admin review detail.

**Compliance Impact:**

- Reduces unnecessary exposure of representative profile data in authentication workflows.

---


### ADR-006 — Retention cleanup for failed onboarding placeholders

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Backend Owner`, `DPO`, `Principal Architect` |
| **Date** | `2026-06-28` |
| **Supersedes** | `N/A` |

#### Bối cảnh

Self-registration tạo nhiều bản ghi tạm: `accounts`, `school_representative_profiles`, `schools`, `school_representative_registration_requests`, `document_metadata` và S3 proof object. Nếu các request bị `FINAL_REJECTED` hoặc `EXPIRED` được giữ mãi, database sẽ phình to và email/phone bị khóa bởi unique constraint dù tài khoản chưa bao giờ được activate.

#### Options Considered

| Phương án | Mô tả | Ưu điểm | Nhược điểm |
|-----------|-------|---------|------------|
| A | Giữ toàn bộ dữ liệu thất bại mãi mãi | Dễ audit | DB phình, giữ PII không cần thiết, khóa email/phone lâu dài |
| B | Hard delete ngay khi reject/expire | Gọn DB | Mất khả năng truy vết khi có khiếu nại ngắn hạn |
| C | Giữ trong retention window, sau đó purge S3 + anonymize/hard-delete placeholder records nếu chưa từng active | Cân bằng audit và data minimization | Cần scheduled job và kiểm tra dependency |

#### Decision

Chọn **Phương án C**. `FINAL_REJECTED` và `EXPIRED` requests được giữ trong retention window mặc định **180 ngày**. Sau thời gian này, scheduled job `SchoolRepresentativeRegistrationRetentionJob` chạy hằng ngày để:

1. Xóa S3 proof object liên quan và đánh dấu `document_metadata.retention_status = PURGED` nếu cột này đã có trong document module.
2. Nếu `account.status` chưa từng `ACTIVE` và không có role/session nghiệp vụ, anonymize account bằng cách xóa hoặc thay thế `phone_number`, `email`, `password_hash`, `terms_*` theo chính sách PII purge.
3. Hard delete hoặc anonymize `school_representative_profiles` nếu profile chỉ thuộc request thất bại và account chưa từng active.
4. Với `schools.status = PENDING_VERIFICATION`, chỉ hard delete school nếu không còn request mở, không có approved request, không có active representative profile, và không có booking/roster/tour dependency.
5. Audit log chỉ giữ event metadata tối thiểu, không chứa PII/file bytes. Nếu cần audit, lưu snapshot đã mask.

`APPROVED` requests không dùng cleanup này; chúng tuân theo retention policy riêng cho operational evidence.

#### Consequences

**Tích cực:**

- Tránh DB/S3 phình do hồ sơ ảo hoặc thất bại.
- Giải phóng email/phone sau retention để người dùng có thể đăng ký lại nếu cần.
- Giữ được khả năng xử lý khiếu nại trong 180 ngày.

**Trade-offs:**

- Cần job idempotent, có báo cáo số lượng record đã purge.
- Không được purge nếu có dependency nghiệp vụ phát sinh.

**Compliance Impact:**

- Hỗ trợ data minimization và storage limitation.

---

### ADR-007 — School deduplication by dedupe keys and Admin merge review

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Backend Owner`, `Principal Architect`, `Admin UX Owner` |
| **Date** | `2026-06-28` |
| **Supersedes** | `N/A` |

#### Bối cảnh

Hai giáo viên hoặc cán bộ từ cùng một trường có thể đăng ký gần như đồng thời. Nếu backend luôn tạo `schools` mới, một trường ngoài đời thực có thể có nhiều `school_id`, gây sai booking, roster, reporting và phân quyền.

#### Options Considered

| Phương án | Mô tả | Ưu điểm | Nhược điểm |
|-----------|-------|---------|------------|
| A | Unique trực tiếp trên `schools.name` | Đơn giản | Tên trường có thể trùng ở nhiều địa phương, lỗi chính tả/cách viết khác nhau |
| B | Không unique, Admin tự nhìn thủ công | Linh hoạt | Dễ tạo duplicate trong concurrency |
| C | Giữ schema `schools` tối giản, thêm bảng `school_dedupe_keys` với unique key chuẩn hóa và Admin merge khi nghi ngờ duplicate | Giữ schema trường học theo MVP, chống trùng tốt hơn | Cần normalize và merge workflow |

#### Decision

Chọn **Phương án C**. Bảng `schools` giữ schema MVP đã chốt. Backend bổ sung bảng phụ `school_dedupe_keys` để lưu các khóa chuẩn hóa:

- `PHONE:{normalizedSchoolPhone}` nếu có số điện thoại trường.
- `EMAIL:{lowercaseSchoolEmail}` nếu có email trường.
- `NAME_ADDRESS:{normalizedSchoolName}|{normalizedAddressLine}`.

Khi submit registration, `SchoolDeduplicationService` chạy trong transaction:

1. Chuẩn hóa tên, địa chỉ, số điện thoại, email.
2. Tìm school đã tồn tại qua `school_dedupe_keys` hoặc similarity search.
3. Nếu match chắc chắn, link request vào school hiện có, không tạo school mới.
4. Nếu có conflict do transaction song song, bắt unique-constraint violation, fetch school đang sở hữu dedupe key và link vào school đó.
5. Nếu match không chắc chắn, request được gắn cờ `duplicate_review_required = true` và Admin Review Page hiển thị candidate schools.

Khi Admin approve, Admin phải xác nhận target school:

- Use existing school.
- Approve newly created pending school.
- Merge duplicate pending school into existing school.

Merge phải cập nhật request/profile sang target school, mark duplicate school as `INACTIVE` hoặc delete nếu chưa có dependency, và ghi `school_merge_records` + audit event.

#### Consequences

**Tích cực:**

- Giảm khả năng một trường ngoài đời thực có nhiều `school_id`.
- Vẫn giữ được schema `schools` tối giản như yêu cầu MVP.
- Xử lý được concurrency bằng unique constraint trên dedupe key.

**Trade-offs:**

- Cần thêm normalization utility và Admin duplicate review UI.
- Không thể đảm bảo 100% với dữ liệu trường nhập quá sai; Admin vẫn là bước xác nhận cuối.

**Compliance Impact:**

- Cải thiện data integrity và giảm sai phân quyền theo school.

---

## 4. Non-Functional Requirements & SLA

### 4.1 Performance & Availability

| Category | Requirement | Target SLA | Measurement Method | Compliance Basis |
|----------|-------------|------------|---------------------|------------------|
| Latency | Registration API p95 | `< 700ms excluding file upload time` | k6 / Spring Boot metrics | — |
| Latency | Admin list API p95 | `< 500ms` | k6 / API logs | — |
| Availability | Auth registration endpoint | `99.5% monthly` | Uptime monitor | — |
| Throughput | Registration submit | `50 req/min/IP` | Gateway rate-limit metrics | Abuse prevention |
| File Upload | Proof document size | `<= 10MB` | Request validation | Data minimization |

### 4.2 Data Integrity & Retention

| Category | Requirement | Target | Verification Method | Compliance Basis |
|----------|-------------|--------|---------------------|------------------|
| Duplicate prevention | Email and phone unique across active/pending accounts | `100%` | DB unique index | Identity integrity |
| State consistency | Request approved => account active + role assigned | Atomic transaction | Integration test | Least privilege |
| Audit coverage | State transitions audited | `100%` | Audit reconciliation query | Accountability |
| Retention | Rejected proof documents | configurable, default `180 days` | scheduled cleanup report | Data minimization |
| Retention | Approved proof document metadata | configurable, default `3 years` | retention policy job | Operational evidence |
| Retention | Failed onboarding accounts/profiles | `180 days` after `FINAL_REJECTED`/`EXPIRED` | `SchoolRepresentativeRegistrationRetentionJob` report | Data minimization |
| Retention | Orphan pending schools | purge only when `PENDING_VERIFICATION`, no open/approved requests, no active profiles, no booking/roster/tour dependencies | scheduled cleanup + FK check | Data integrity |
| Integrity | School duplicate prevention | no blind duplicate create for same phone/email/name-address key | dedupe key unique index + Admin duplicate review | Master data integrity |


#### 4.2.1 Failed Onboarding Cleanup Policy

- `FINAL_REJECTED` and `EXPIRED` requests are retained for 180 days by default for short-term dispute handling.
- After retention, proof file bytes in S3 are deleted first.
- Never-activated `accounts` are anonymized or hard-deleted only when no role/session/business dependency exists.
- `school_representative_profiles` created only for failed onboarding are hard-deleted or anonymized with the account.
- `schools.status = PENDING_VERIFICATION` records are hard-deleted only if they are orphan placeholders. Otherwise they remain and must be reviewed/merged by Admin.
- Cleanup must be idempotent and must emit `SchoolRepresentativeRegistrationPurged` audit events with masked identifiers only.

#### 4.2.2 School Deduplication Policy

- Backend must not blindly insert a new `schools` record for every registration request.
- `SchoolDeduplicationService` must check normalized phone, email, and name-address keys before insert.
- The Admin review screen must display possible duplicate schools and require Admin to choose target school when `duplicate_review_required = true`.
- If duplicate pending schools already exist, `SchoolMergeService` must merge request/profile references into the selected target school before approval.

### 4.3 Security

| Category | Requirement | Target | Verification Method | Compliance Basis |
|----------|-------------|--------|---------------------|------------------|
| Password hashing | BCrypt strength >= 10 or Argon2id | `100%` | unit test / config check | Security of processing |
| TLS | All production endpoints | TLS 1.2+; target TLS 1.3 | SSL scan | Security |
| Access control | Admin approval only | `@PreAuthorize` + integration tests | Security tests | Least privilege |
| Upload validation | Only PDF/JPG/PNG | MIME sniffing + extension check | unit/integration tests | Malware/risk reduction |
| Log sanitization | No password/otpCode/file bytes | `100%` | log grep in CI | PII protection |
| Rate limit | Registration endpoint | `50 req/min/IP` | gateway/config test | Abuse prevention |

### 4.4 Scalability & Capacity Planning

Expected 12-month load: 300 schools, 600 school representative requests, peak 50/day during school tour season. Scale strategy:

- Backend stateless Spring Boot deployment behind load balancer.
- PostgreSQL indexes on `email`, `phone`, `status`, `created_at`, `school_id`.
- Amazon S3 private bucket for proof files.
- AWS SDK for Java v2 or approved Spring Cloud AWS adapter.
- Backend runtime variables: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`, `S3_PROOF_BUCKET`, `S3_PRESIGNED_URL_TTL_MINUTES`.
- Admin list uses pagination and status filters.
- Optional Redis for phone OTP rate limiting and attempt counters.

---

## 5. Static Modeling (Mô hình Tĩnh)

### 5.1 Class Diagram (PlantUML)

```plantuml
@startuml SchoolRepresentativeRegistration_ClassDiagram
skinparam classAttributeIconSize 0
skinparam classFontStyle bold
skinparam backgroundColor #FAFAFA
skinparam ArrowColor #555555
skinparam ClassBorderColor #2E75B6
skinparam ClassHeaderBackgroundColor #D5E8F0

enum AccountStatus {
  PHONE_VERIFICATION_PENDING
  ADMIN_APPROVAL_PENDING
  REVISION_REQUIRED
  ACTIVE
  FINAL_REJECTED
  LOCKED
}

enum SchoolStatus {
  PENDING_VERIFICATION
  ACTIVE
  SUSPENDED
  INACTIVE
  MERGED_DUPLICATE
}

enum RegistrationRequestStatus {
  PENDING_PHONE_VERIFICATION
  PENDING_ADMIN_APPROVAL
  REVISION_REQUIRED
  APPROVED
  FINAL_REJECTED
  CANCELLED
  EXPIRED
}

class Account <<Entity>> {
  + UUID id
  + String phoneNumber
  + String email
  + String passwordHash
  + AuthProvider authProvider
  + AccountStatus status
  + Instant termsAcceptedAt
  + String termsVersion
  + Instant createdAt
  + Instant updatedAt
}

class SchoolRepresentativeProfile <<Entity>> {
  + UUID id
  + UUID accountId
  + UUID schoolId
  + String fullName
  + String positionTitle
  + String department
  + String contactEmail
  + String contactPhone
  + Instant createdAt
  + Instant updatedAt
}

class School <<Entity>> {
  + UUID id
  + String name
  + String addressLine
  + String phone
  + String email
  + String websiteUrl
  + SchoolStatus status
  + Instant createdAt
  + Instant updatedAt
}

class SchoolRepresentativeRegistrationRequest <<Entity>> {
  + UUID id
  + UUID accountId
  + UUID profileId
  + UUID schoolId
  + UUID proofDocumentId
  + RegistrationRequestStatus status
  + UUID reviewedByAccountId
  + Instant reviewedAt
  + String revisionReason
  + String finalRejectionReason
  + Integer revisionCount
  + Instant lastRevisionRequestedAt
  + Instant lastRevisionEmailSentAt
  + Instant lastResubmittedAt
  + Instant createdAt
  + Instant updatedAt
  + Long version
  + Boolean duplicateReviewRequired
  + UUID candidateSchoolId
}

class DocumentMetadata <<Entity>> {
  + UUID id
  + String storageProvider
  + String bucketName
  + String objectKey
  + String originalFilename
  + String mimeType
  + Long sizeBytes
  + String checksumSha256
  + String etag
  + String versionId
  + String visibility
  + Instant createdAt
}

class RegistrationRevisionSession <<Entity>> {
  + UUID id
  + UUID requestId
  + String phone
  + String otpCodeHash
  + String revisionTokenHash
  + Instant otpExpiresAt
  + Instant tokenExpiresAt
  + Instant consumedAt
}

class SchoolDedupeKey <<Entity>> {
  + UUID id
  + UUID schoolId
  + String keyType
  + String keyValue
  + Instant createdAt
}

class SchoolMergeRecord <<Entity>> {
  + UUID id
  + UUID sourceSchoolId
  + UUID targetSchoolId
  + UUID mergedByAccountId
  + String reason
  + Instant mergedAt
}

class Role <<Entity>>
class AccountRole <<Entity>>
class AuditLog <<Entity>>

interface SchoolRepresentativeRegistrationService {
  + submitRequest(command): RegistrationRequestResponse
  + verifyPhoneOtp(command): RegistrationRequestResponse
}

interface SchoolDeduplicationService {
  + resolveOrCreatePendingSchool(command): SchoolDeduplicationResult
}

interface SchoolRepresentativeRegistrationRetentionJob {
  + purgeExpiredFailedOnboardingData(): RetentionJobReport
}

interface RegistrationRevisionService {
  + requestRevisionOtp(command): void
  + verifyRevisionOtp(command): RevisionAccessResponse
  + resubmitRevision(command): RegistrationRequestResponse
}

interface AdminSchoolRepresentativeApprovalService {
  + approve(command): RegistrationRequestDetail
  + requestRevision(command): RegistrationRequestDetail
  + sendRevisionEmail(command): RegistrationRequestDetail
  + finalReject(command): RegistrationRequestDetail
}

Account "1" -- "0..1" SchoolRepresentativeProfile
School "1" -- "0..*" SchoolRepresentativeProfile
Account "1" -- "0..*" AccountRole
Role "1" -- "0..*" AccountRole
Account "1" -- "0..*" SchoolRepresentativeRegistrationRequest
SchoolRepresentativeProfile "1" -- "0..*" SchoolRepresentativeRegistrationRequest
School "1" -- "0..*" SchoolRepresentativeRegistrationRequest
School "1" -- "0..*" SchoolDedupeKey
SchoolMergeRecord --> School : sourceSchoolId/targetSchoolId
DocumentMetadata "1" -- "0..1" SchoolRepresentativeRegistrationRequest
RegistrationRevisionSession "0..*" --> SchoolRepresentativeRegistrationRequest

@enduml
```

### 5.2 Data Structure (JPA / SQL Schema)

> Thiết kế dữ liệu tách rõ 3 lớp: `accounts` chỉ lưu thông tin đăng nhập/xác thực; `school_representative_profiles` lưu thông tin cá nhân/chức vụ của người đại diện; `schools` lưu thông tin tổ chức trường học. Registration request chỉ giữ liên kết, trạng thái xét duyệt và lý do bổ sung/từ chối.

```sql
CREATE TABLE accounts (
  id UUID PRIMARY KEY,
  phone_number VARCHAR(20) UNIQUE,
  email VARCHAR(254) UNIQUE,
  password_hash VARCHAR(255),
  auth_provider VARCHAR(32) NOT NULL DEFAULT 'LOCAL',
  status VARCHAR(64) NOT NULL DEFAULT 'PHONE_VERIFICATION_PENDING',
  created_at TIMESTAMP NOT NULL,
  updated_at TIMESTAMP NOT NULL,
  terms_accepted_at TIMESTAMP,
  terms_version VARCHAR(40)
);

CREATE TABLE schools (
  id UUID PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  address_line VARCHAR(500) NOT NULL,
  phone VARCHAR(30) NOT NULL,
  email VARCHAR(255),
  website_url VARCHAR(500),
  status VARCHAR(50) NOT NULL DEFAULT 'PENDING_VERIFICATION',
  created_at TIMESTAMP NOT NULL,
  updated_at TIMESTAMP NOT NULL
);

CREATE TABLE school_representative_profiles (
  id UUID PRIMARY KEY,
  account_id UUID NOT NULL UNIQUE REFERENCES accounts(id),
  school_id UUID NOT NULL REFERENCES schools(id),
  full_name VARCHAR(150) NOT NULL,
  position_title VARCHAR(150) NOT NULL,
  department VARCHAR(150),
  contact_email VARCHAR(254),
  contact_phone VARCHAR(20),
  created_at TIMESTAMP NOT NULL,
  updated_at TIMESTAMP NOT NULL
);

CREATE TABLE school_representative_registration_requests (
  id UUID PRIMARY KEY,
  account_id UUID NOT NULL REFERENCES accounts(id),
  profile_id UUID NOT NULL REFERENCES school_representative_profiles(id),
  school_id UUID NOT NULL REFERENCES schools(id),
  proof_document_id UUID NOT NULL REFERENCES document_metadata(id),
  status VARCHAR(50) NOT NULL,
  reviewed_by_account_id UUID NULL REFERENCES accounts(id),
  reviewed_at TIMESTAMP NULL,
  revision_reason VARCHAR(1000),
  final_rejection_reason VARCHAR(1000),
  revision_count INT NOT NULL DEFAULT 0,
  last_revision_requested_at TIMESTAMP NULL,
  last_revision_email_sent_at TIMESTAMP NULL,
  last_resubmitted_at TIMESTAMP NULL,
  duplicate_review_required BOOLEAN NOT NULL DEFAULT FALSE,
  candidate_school_id UUID NULL REFERENCES schools(id),
  created_at TIMESTAMP NOT NULL,
  updated_at TIMESTAMP NOT NULL,
  version BIGINT NOT NULL DEFAULT 0
);

CREATE TABLE school_dedupe_keys (
  id UUID PRIMARY KEY,
  school_id UUID NOT NULL REFERENCES schools(id),
  key_type VARCHAR(50) NOT NULL,
  key_value VARCHAR(512) NOT NULL,
  created_at TIMESTAMP NOT NULL,
  UNIQUE (key_type, key_value)
);

CREATE TABLE school_merge_records (
  id UUID PRIMARY KEY,
  source_school_id UUID NOT NULL REFERENCES schools(id),
  target_school_id UUID NOT NULL REFERENCES schools(id),
  merged_by_account_id UUID NOT NULL REFERENCES accounts(id),
  reason VARCHAR(1000),
  merged_at TIMESTAMP NOT NULL
);

CREATE TABLE registration_revision_sessions (
  id UUID PRIMARY KEY,
  request_id UUID NOT NULL REFERENCES school_representative_registration_requests(id),
  phone VARCHAR(20) NOT NULL,
  otp_code_hash VARCHAR(255) NOT NULL,
  revision_token_hash VARCHAR(255),
  otp_expires_at TIMESTAMP NOT NULL,
  token_expires_at TIMESTAMP,
  consumed_at TIMESTAMP,
  created_at TIMESTAMP NOT NULL
);

CREATE UNIQUE INDEX uk_accounts_phone_active_or_pending
ON accounts(phone_number)
WHERE status IN ('PHONE_VERIFICATION_PENDING', 'ADMIN_APPROVAL_PENDING', 'REVISION_REQUIRED', 'ACTIVE');

CREATE UNIQUE INDEX uk_accounts_email_active_or_pending
ON accounts(email)
WHERE status IN ('PHONE_VERIFICATION_PENDING', 'ADMIN_APPROVAL_PENDING', 'REVISION_REQUIRED', 'ACTIVE');

CREATE UNIQUE INDEX uk_sr_request_open_account
ON school_representative_registration_requests(account_id)
WHERE status IN ('PENDING_PHONE_VERIFICATION', 'PENDING_ADMIN_APPROVAL', 'REVISION_REQUIRED');

CREATE INDEX idx_schools_status_created ON schools(status, created_at DESC);
CREATE INDEX idx_school_dedupe_school ON school_dedupe_keys(school_id);
CREATE INDEX idx_sr_request_duplicate_review ON school_representative_registration_requests(duplicate_review_required, created_at DESC);
CREATE INDEX idx_sr_request_status_created ON school_representative_registration_requests(status, created_at DESC);
```

```java
@Entity
@Table(name = "accounts")
public class Account {
    @Id
    private UUID id;

    @Column(name = "phone_number", unique = true, length = 20)
    private String phoneNumber;

    @Column(name = "email", unique = true, length = 254)
    private String email;

    @Column(name = "password_hash")
    private String passwordHash;

    @Enumerated(EnumType.STRING)
    @Column(name = "auth_provider", nullable = false, length = 32)
    private AuthProvider authProvider = AuthProvider.LOCAL;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 64)
    private AccountStatus status = AccountStatus.PHONE_VERIFICATION_PENDING;

    private Instant createdAt;
    private Instant updatedAt;
    private Instant termsAcceptedAt;
    private String termsVersion;
}
```

```java
@Entity
@Table(name = "school_representative_profiles")
public class SchoolRepresentativeProfile {
    @Id
    private UUID id;

    @OneToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "account_id", nullable = false, unique = true)
    private Account account;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "school_id", nullable = false)
    private School school;

    @Column(name = "full_name", nullable = false, length = 150)
    private String fullName;

    @Column(name = "position_title", nullable = false, length = 150)
    private String positionTitle;

    @Column(length = 150)
    private String department;

    @Column(name = "contact_email", length = 254)
    private String contactEmail;

    @Column(name = "contact_phone", length = 20)
    private String contactPhone;

    private Instant createdAt;
    private Instant updatedAt;
}
```

```java
@Entity
@Table(name = "schools")
public class School {
    @Id
    private UUID id;

    @Column(nullable = false, length = 255)
    private String name;

    @Column(name = "address_line", nullable = false, length = 500)
    private String addressLine;

    @Column(nullable = false, length = 30)
    private String phone;

    @Column(length = 255)
    private String email;

    @Column(name = "website_url", length = 500)
    private String websiteUrl;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 50)
    private SchoolStatus status = SchoolStatus.PENDING_VERIFICATION;

    private Instant createdAt;
    private Instant updatedAt;
}
```

```java
@Entity
@Table(name = "school_representative_registration_requests")
public class SchoolRepresentativeRegistrationRequest {
    @Id
    private UUID id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "account_id", nullable = false)
    private Account account;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "profile_id", nullable = false)
    private SchoolRepresentativeProfile profile;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "school_id", nullable = false)
    private School school;

    @Column(name = "proof_document_id", nullable = false)
    private UUID proofDocumentId;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 50)
    private RegistrationRequestStatus status;

    @Column(name = "reviewed_by_account_id")
    private UUID reviewedByAccountId;

    private Instant reviewedAt;
    private String revisionReason;
    private String finalRejectionReason;
    private Integer revisionCount = 0;
    private Instant lastRevisionRequestedAt;
    private Instant lastRevisionEmailSentAt;
    private Instant lastResubmittedAt;

    @Version
    private Long version;

    private Instant createdAt;
    private Instant updatedAt;
}
```

---

## 6. Dynamic Modeling (Mô hình Động)

### 6.1 Sequence Diagram — Submit Registration Happy Path

```plantuml
@startuml SR_Register_HappyPath
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam sequenceParticipant underline
skinparam backgroundColor #FAFAFA

actor "Guest" as Guest
participant "Vite React / Flutter UI" as UI
participant "RegistrationController" as Controller
participant "RegistrationService" as Service
participant "S3ProofDocumentStorageService" as Storage
participant "AccountRepository" as AccountRepo
participant "SchoolRepository" as SchoolRepo
participant "ProfileRepository" as ProfileRepo
participant "RegistrationRequestRepository" as RequestRepo
participant "PhoneOtpVerificationService" as OtpSvc
participant "AuditLogService" as Audit
database "PostgreSQL" as DB

Guest -> UI : Fill registration form + proof document
UI -> Controller : POST /api/v1/auth/school-representative-requests
multipart/form-data
Controller -> Controller : Validate DTO + file constraints
Controller -> Service : submitRequest(command)
activate Service
Service -> AccountRepo : existsActiveOrPendingByEmailOrPhone(email, phone)
AccountRepo -> DB : SELECT email, phone
DB --> AccountRepo : not found
Service -> Storage : storePrivate(proofDocument)
Storage --> Service : documentMetadataId
Service -> AccountRepo : save(account PHONE_VERIFICATION_PENDING)
login/auth fields only
Service -> SchoolDedup : resolveOrCreatePendingSchool(school data)
SchoolDedup -> DB : SELECT/INSERT school_dedupe_keys in transaction
SchoolDedup --> Service : existingSchool or new PENDING_VERIFICATION school + duplicateReview flag
Service -> ProfileRepo : save(profile with fullName/position/contact)
Service -> RequestRepo : save(request PENDING_PHONE_VERIFICATION)
Service -> OtpSvc : sendOtp(account.phoneNumber)
Service -> Audit : append(SchoolRepresentativeRegistrationSubmitted)
Service --> Controller : RegistrationRequestResponse
Controller --> UI : 201 Created
status=PENDING_PHONE_VERIFICATION
deactivate Service
UI --> Guest : Show OTP verification screen

@enduml
```

### 6.2 Sequence Diagram — Continue Registration after Admin Requests Revision

```plantuml
@startuml SR_Revision_ContinueRegistration
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

actor "Applicant" as Applicant
participant "Continue Registration UI" as UI
participant "RegistrationRevisionController" as Controller
participant "RegistrationRevisionService" as Service
participant "PhoneOtpVerificationService" as OtpSvc
participant "RegistrationRequestRepository" as RequestRepo
participant "ProfileRepository" as ProfileRepo
participant "SchoolRepository" as SchoolRepo
participant "S3ProofDocumentStorageService" as Storage
participant "AuditLogService" as Audit
database "PostgreSQL" as DB

Applicant -> UI : Open Continue Registration page
UI -> Controller : POST /revision/otp/request
phone
Controller -> Service : requestRevisionOtp(phone)
Service -> RequestRepo : findByPhoneAndStatus(phone, REVISION_REQUIRED)
RequestRepo -> DB : SELECT open revision request
DB --> RequestRepo : request found
Service -> OtpSvc : sendRevisionOtp(phone)
Controller --> UI : 202 Accepted

Applicant -> UI : Enter OTP
UI -> Controller : POST /revision/otp/verify
phone, otpCode
Controller -> Service : verifyRevisionOtp(phone, otpCode)
Service -> OtpSvc : verifyOtp()
Service --> Controller : revisionToken scoped to requestId
Controller --> UI : 200 OK revisionToken

Applicant -> UI : Edit allowed fields + upload new proof document
UI -> Controller : PATCH /{requestId}/revision
Authorization: Bearer revisionToken
Controller -> Service : resubmitRevision(command)
Service -> RequestRepo : findByIdForUpdate(requestId)
Service -> Storage : storePrivate(newProofDocument) if provided
Service -> SchoolRepo : update pending school data if allowed
Service -> ProfileRepo : update profile fields
Service -> RequestRepo : mark PENDING_ADMIN_APPROVAL
revisionCount++, lastResubmittedAt
Service -> Audit : append(SchoolRepresentativeRegistrationResubmitted)
Controller --> UI : 200 OK status=PENDING_ADMIN_APPROVAL

@enduml
```

### 6.3 Sequence Diagram — Admin Approves Request

```plantuml
@startuml SR_Admin_Approve_HappyPath
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

actor "Admin" as Admin
participant "Admin React UI" as UI
participant "AdminApprovalController" as Controller
participant "AdminApprovalService" as Service
participant "RegistrationRequestRepository" as RequestRepo
participant "SchoolRepository" as SchoolRepo
participant "AccountRepository" as AccountRepo
participant "RoleRepository" as RoleRepo
participant "AuditLogService" as Audit
database "PostgreSQL" as DB

Admin -> UI : Click Approve
UI -> Controller : POST /api/v1/admin/school-representative-requests/{id}/approve
JWT ADMIN
Controller -> Controller : @PreAuthorize hasRole('ADMIN')
Controller -> Service : approve(id, adminId)
Service -> RequestRepo : findByIdForUpdate(id)
RequestRepo -> DB : SELECT ... FOR UPDATE
DB --> RequestRepo : request PENDING_ADMIN_APPROVAL
Service -> SchoolDedup : ensureAdminSelectedTargetSchoolOrNoDuplicateFlag(request)
Service -> SchoolRepo : activateIfPendingVerification(targetSchoolId)
Service -> AccountRepo : activate(accountId)
Service -> RoleRepo : assignRole(accountId, SCHOOL_REPRESENTATIVE)
Service -> RequestRepo : markApproved(reviewedBy, reviewedAt)
Service -> Audit : append(SchoolRepresentativeRegistrationApproved)
Controller --> UI : 200 OK
account ACTIVE, school ACTIVE

@enduml
```

### 6.4 Sequence Diagram — Admin Requests Revision and Sends Email

```plantuml
@startuml SR_Admin_RequestRevision
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

actor "Admin" as Admin
participant "Admin React UI" as UI
participant "AdminApprovalController" as Controller
participant "AdminApprovalService" as Service
participant "NotificationService" as Notification
participant "RegistrationRequestRepository" as RequestRepo
participant "AccountRepository" as AccountRepo
participant "AuditLogService" as Audit

Admin -> UI : Click Request Revision
UI -> Controller : POST /api/v1/admin/school-representative-requests/{id}/request-revision
reason, sendEmail=true
Controller -> Service : requestRevision(id, adminId, reason, sendEmail)
Service -> RequestRepo : mark REVISION_REQUIRED
store revisionReason
Service -> AccountRepo : mark account REVISION_REQUIRED
alt sendEmail == true
  Service -> Notification : sendRevisionEmail(email, reason, continueRegistrationLink)
  Service -> RequestRepo : update lastRevisionEmailSentAt
end
Service -> Audit : append(SchoolRepresentativeRegistrationRevisionRequested)
Controller --> UI : 200 OK status=REVISION_REQUIRED

@enduml
```

### 6.5 State Machine

```plantuml
@startuml SR_Registration_StateMachine
skinparam backgroundColor #FAFAFA
skinparam StateBackgroundColor #D5E8F0
skinparam StateBorderColor #2E75B6

[*] --> PENDING_PHONE_VERIFICATION : submitRequest()
PENDING_PHONE_VERIFICATION --> PENDING_ADMIN_APPROVAL : verifyPhoneOtp()
PENDING_PHONE_VERIFICATION --> EXPIRED : otpExpired()
PENDING_PHONE_VERIFICATION --> CANCELLED : userCancel()

PENDING_ADMIN_APPROVAL --> APPROVED : adminApprove()
PENDING_ADMIN_APPROVAL --> REVISION_REQUIRED : adminRequestRevision(reason)
PENDING_ADMIN_APPROVAL --> FINAL_REJECTED : adminFinalReject(reason)
PENDING_ADMIN_APPROVAL --> EXPIRED : pendingReviewTimeout()

REVISION_REQUIRED --> PENDING_ADMIN_APPROVAL : continueRegistrationOtpVerified()
resubmitRevision()
REVISION_REQUIRED --> PENDING_PHONE_VERIFICATION : resubmitRevisionWithPhoneChange()
REVISION_REQUIRED --> FINAL_REJECTED : maxRevisionExceeded()
or adminFinalReject(reason)
REVISION_REQUIRED --> EXPIRED : revisionDeadlineExpired()

APPROVED --> [*]
FINAL_REJECTED --> [*]
CANCELLED --> [*]
EXPIRED --> [*]

note right of APPROVED
  Invariant:
  - account.status = ACTIVE
  - school.status = ACTIVE if it was PENDING_VERIFICATION
  - profile.account_id links to active account
  - account has role SCHOOL_REPRESENTATIVE
end note

note right of REVISION_REQUIRED
  Invariant:
  - account cannot login
  - no SCHOOL_REPRESENTATIVE role
  - applicant can only continue by phone OTP + revisionToken
end note

@enduml
```

### 6.6 Invariants

| ID | Invariant |
|----|-----------|
| `INV-SR-001` | A request cannot be approved unless status is `PENDING_ADMIN_APPROVAL`. |
| `INV-SR-002` | A request cannot be approved by a non-Admin account. |
| `INV-SR-003` | An account cannot have role `SCHOOL_REPRESENTATIVE` before request approval. |
| `INV-SR-004` | `REVISION_REQUIRED` must include `revisionReason`, `reviewedByAccountId`, and `reviewedAt`. |
| `INV-SR-005` | `FINAL_REJECTED` must include `finalRejectionReason`, `reviewedByAccountId`, and `reviewedAt`. |
| `INV-SR-006` | Pending/revision-required accounts cannot login to the main system. |
| `INV-SR-007` | Account login data, representative profile data, and school organization data must be stored in separate tables. |
| `INV-SR-008` | A school auto-created from registration must remain `PENDING_VERIFICATION` until Admin approval. |
| `INV-SR-009` | Approval must activate both the account and the pending school in one transaction. |
| `INV-SR-010` | Password, phone OTP, revision token, and proof document bytes must not appear in audit payload. |

---

## 7. Domain Event Catalog

### 7.1 Events Published

| Event Name | Trigger | Publisher | Subscriber(s) | Payload Schema | Async? |
|------------|---------|-----------|---------------|----------------|--------|
| `SchoolRepresentativeRegistrationSubmitted` | Guest submits valid request | `RegistrationService` | `AuditLogService`, `NotificationService` | `SchoolRepresentativeRegistrationSubmittedEvent` | Yes |
| `SchoolRepresentativePhoneVerified` | Phone OTP verification succeeds | `PhoneOtpVerificationService` | `AuditLogService`, `AdminNotificationService` | `SchoolRepresentativePhoneVerifiedEvent` | Yes |
| `SchoolRepresentativeRegistrationApproved` | Admin approves request | `AdminApprovalService` | `AuditLogService`, `NotificationService`, `RoleAuditHandler` | `SchoolRepresentativeRegistrationApprovedEvent` | Yes |
| `SchoolRepresentativeRegistrationRevisionRequested` | Admin requests additional information | `AdminApprovalService` | `AuditLogService`, `NotificationService` | `SchoolRepresentativeRegistrationRevisionRequestedEvent` | Yes |
| `SchoolRepresentativeRegistrationRevisionEmailSent` | Admin clicks send revision email | `NotificationService` | `AuditLogService` | `SchoolRepresentativeRegistrationRevisionEmailSentEvent` | Yes |
| `SchoolRepresentativeRegistrationResubmitted` | Applicant verifies phone OTP and resubmits corrected profile/school/proof data | `RegistrationRevisionService` | `AuditLogService`, `AdminNotificationService` | `SchoolRepresentativeRegistrationResubmittedEvent` | Yes |
| `SchoolRepresentativeRegistrationFinalRejected` | Admin final-rejects request or revision expires | `AdminApprovalService` | `AuditLogService`, `NotificationService` | `SchoolRepresentativeRegistrationFinalRejectedEvent` | Yes |
| `SchoolRepresentativeRegistrationPurged` | Retention job purges failed onboarding data after retention window | `SchoolRepresentativeRegistrationRetentionJob` | `AuditLogService`, `RetentionReportService` | `SchoolRepresentativeRegistrationPurgedEvent` | Yes |
| `SchoolDuplicateDetected` | Dedupe service finds possible existing school | `SchoolDeduplicationService` | `AuditLogService`, `AdminNotificationService` | `SchoolDuplicateDetectedEvent` | Yes |
| `SchoolRecordsMerged` | Admin merges duplicate pending school into target school | `SchoolMergeService` | `AuditLogService` | `SchoolRecordsMergedEvent` | Yes |
| `SchoolRepresentativeRoleActivated` | Role assigned | `RoleAssignmentService` | `AuditLogService`, `SecuritySessionService` | `SchoolRepresentativeRoleActivatedEvent` | Yes |

### 7.2 Events Consumed

| Event Name | Source | Handler | Action thực hiện |
|------------|--------|---------|------------------|
| `ProofDocumentStored` | File Storage Service | `RegistrationService` | Bind document metadata to request |
| `PhoneOtpVerificationExpired` | Phone OTP Verification Job | `RegistrationRequestExpiryHandler` | Mark request/account as `EXPIRED` if not verified |
| `AccountLocked` | IAM Account Module | `RegistrationRequestAccessHandler` | Prevent login/status access |

### 7.3 Payload Schema (Java Record)

```java
public record SchoolRepresentativeRegistrationApprovedEvent(
    UUID eventId,
    String eventType,
    Instant occurredAt,
    String version,
    Payload payload,
    Metadata metadata
) {
    public record Payload(
        UUID requestId,
        UUID accountId,
        UUID schoolId,
        String status
    ) {}

    public record Metadata(
        String correlationId,
        UUID causedBy
    ) {}
}
```

---

## 8. Interface Specification (Đặc tả Giao diện)

### 8.1 Backend Service Interface — Java

```java
// @version 1.1
public interface SchoolRepresentativeRegistrationService {
    RegistrationRequestResponse submitRequest(SubmitSchoolRepresentativeRegistrationCommand command);
    RegistrationRequestResponse verifyPhoneOtp(VerifySchoolRepresentativePhoneCommand command);
    RegistrationStatusResponse getStatusByRequestId(RegistrationStatusQuery query);
}
```

```java
// @version 1.1
public interface RegistrationRevisionService {
    void requestRevisionOtp(RequestRegistrationRevisionOtpCommand command);
    RevisionAccessResponse verifyRevisionOtp(VerifyRegistrationRevisionOtpCommand command);
    RegistrationRequestResponse resubmitRevision(ResubmitSchoolRepresentativeRegistrationCommand command);
}
```

```java
// @version 1.1
public interface AdminSchoolRepresentativeApprovalService {
    Page<RegistrationRequestSummaryResponse> listRequests(RegistrationRequestSearchQuery query, Pageable pageable);
    RegistrationRequestDetailResponse getDetail(UUID requestId);
    RegistrationRequestDetailResponse approve(ApproveSchoolRepresentativeRegistrationCommand command);
    RegistrationRequestDetailResponse requestRevision(RequestSchoolRepresentativeRegistrationRevisionCommand command);
    RegistrationRequestDetailResponse sendRevisionEmail(SendSchoolRepresentativeRevisionEmailCommand command);
    RegistrationRequestDetailResponse finalReject(FinalRejectSchoolRepresentativeRegistrationCommand command);
}
```

```java
// @version 1.1
public interface ProofDocumentStorageService {
    StoredProofDocument storePrivate(UUID requestId, MultipartFile file, String correlationId);
}

// @version 1.1
public interface ProofDocumentAccessService {
    ProofDocumentViewUrlResponse createAdminViewUrl(UUID requestId, UUID adminAccountId, String correlationId);
}
```

### 8.2 Repository Interface — Spring Data JPA

```java
public interface AccountRepository extends JpaRepository<Account, UUID> {
    boolean existsByEmailAndStatusIn(String email, Collection<AccountStatus> statuses);
    boolean existsByPhoneNumberAndStatusIn(String phoneNumber, Collection<AccountStatus> statuses);
    Optional<Account> findByPhoneNumber(String phoneNumber);
}

public interface SchoolRepository extends JpaRepository<School, UUID> {
    List<School> findByPhoneOrEmailOrNameIgnoreCase(String phone, String email, String name);
}

public interface SchoolRepresentativeProfileRepository extends JpaRepository<SchoolRepresentativeProfile, UUID> {
    Optional<SchoolRepresentativeProfile> findByAccountId(UUID accountId);
}

public interface SchoolRepresentativeRegistrationRequestRepository
        extends JpaRepository<SchoolRepresentativeRegistrationRequest, UUID> {
    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select r from SchoolRepresentativeRegistrationRequest r where r.id = :id")
    Optional<SchoolRepresentativeRegistrationRequest> findByIdForUpdate(UUID id);

    @Query("select r from SchoolRepresentativeRegistrationRequest r join r.account a where a.phoneNumber = :phone and r.status = 'REVISION_REQUIRED'")
    Optional<SchoolRepresentativeRegistrationRequest> findRevisionRequiredByPhone(String phone);

    boolean existsByAccountEmailAndStatusIn(String email, Collection<RegistrationRequestStatus> statuses);
    boolean existsByAccountPhoneNumberAndStatusIn(String phone, Collection<RegistrationRequestStatus> statuses);
}
```

### 8.3 Request DTOs

```java
public record SubmitSchoolRepresentativeRegistrationRequest(
    @NotBlank @Size(max = 150) String fullName,
    @NotBlank @Email @Size(max = 254) String email,
    @NotBlank @Pattern(regexp = "^[0-9+ ]{9,20}$") String phone,
    @NotBlank @Size(min = 8, max = 72) String password,

    @NotBlank @Size(max = 255) String schoolName,
    @NotBlank @Size(max = 500) String schoolAddressLine,
    @NotBlank @Pattern(regexp = "^[0-9+ ]{9,30}$") String schoolPhone,
    @Email @Size(max = 255) String schoolEmail,
    @Size(max = 500) String schoolWebsiteUrl,

    @NotBlank @Size(max = 150) String positionTitle,
    @Size(max = 150) String department,
    @Size(max = 1000) String reason,

    @AssertTrue Boolean agreeToTerms
) {}

public record RequestRegistrationRevisionOtpRequest(
    @NotBlank @Pattern(regexp = "^[0-9+ ]{9,20}$") String phone
) {}

public record VerifyRegistrationRevisionOtpRequest(
    @NotBlank String phone,
    @NotBlank @Size(min = 6, max = 6) String otpCode
) {}

public record ResubmitSchoolRepresentativeRegistrationRequest(
    @NotBlank @Size(max = 150) String fullName,
    @NotBlank @Size(max = 255) String schoolName,
    @NotBlank @Size(max = 500) String schoolAddressLine,
    @NotBlank @Pattern(regexp = "^[0-9+ ]{9,30}$") String schoolPhone,
    @Email @Size(max = 255) String schoolEmail,
    @Size(max = 500) String schoolWebsiteUrl,
    @NotBlank @Size(max = 150) String positionTitle,
    @Size(max = 150) String department,
    @Size(max = 1000) String reason,
    @Pattern(regexp = "^[0-9+ ]{9,20}$") String newPhone
) {}
```

### 8.4 Web Interface — Vite + React

```typescript
export type RegistrationRequestStatus =
  | 'PENDING_PHONE_VERIFICATION'
  | 'PENDING_ADMIN_APPROVAL'
  | 'REVISION_REQUIRED'
  | 'APPROVED'
  | 'FINAL_REJECTED'
  | 'CANCELLED'
  | 'EXPIRED';

export interface SubmitSchoolRepresentativeRegistrationFormValues {
  fullName: string;
  email: string;
  phone: string;
  password: string;
  schoolName: string;
  schoolAddressLine: string;
  schoolPhone: string;
  schoolEmail?: string;
  schoolWebsiteUrl?: string;
  positionTitle: string;
  department?: string;
  reason?: string;
  proofDocument: File;
  agreeToTerms: boolean;
}

export interface ContinueRegistrationFormValues {
  phone: string;
  otpCode?: string;
  revisionToken?: string;
}
```

### 8.5 Mobile Interface — Flutter

```dart
enum RegistrationRequestStatus {
  pendingPhoneVerification,
  pendingAdminApproval,
  revisionRequired,
  approved,
  finalRejected,
  cancelled,
  expired,
}

class SubmitSchoolRepresentativeRegistrationInput {
  final String fullName;
  final String email;
  final String phone;
  final String password;
  final String schoolName;
  final String schoolAddressLine;
  final String schoolPhone;
  final String? schoolEmail;
  final String? schoolWebsiteUrl;
  final String positionTitle;
  final String? department;
  final String? reason;
  final String proofDocumentPath;
  final bool agreeToTerms;

  const SubmitSchoolRepresentativeRegistrationInput({
    required this.fullName,
    required this.email,
    required this.phone,
    required this.password,
    required this.schoolName,
    required this.schoolAddressLine,
    required this.schoolPhone,
    this.schoolEmail,
    this.schoolWebsiteUrl,
    required this.positionTitle,
    this.department,
    this.reason,
    required this.proofDocumentPath,
    required this.agreeToTerms,
  });
}
```

---

## 9. API Specification

### 9.1 Endpoints Table

| Method | Path | Auth Level | Required Roles | Rate Limit | Idempotent? |
|--------|------|------------|----------------|------------|-------------|
| `POST` | `/api/v1/auth/school-representative-requests` | Public | `GUEST` | `50/min/IP` | No |
| `POST` | `/api/v1/auth/school-representative-requests/phone-verification` | Public | `GUEST` | `10/min/IP` | Yes |
| `GET` | `/api/v1/auth/school-representative-requests/{requestId}/status` | Public requestId | `GUEST` | `30/min/IP` | Yes |
| `POST` | `/api/v1/auth/school-representative-requests/revision/otp/request` | Public | `GUEST` | `5/min/IP` | Yes |
| `POST` | `/api/v1/auth/school-representative-requests/revision/otp/verify` | Public | `GUEST` | `10/min/IP` | Yes |
| `PATCH` | `/api/v1/auth/school-representative-requests/{id}/revision` | Revision Token | `GUEST_REVISION` | `20/min/IP` | No |
| `GET` | `/api/v1/admin/school-representative-requests` | JWT | `ADMIN` | `300/min` | Yes |
| `GET` | `/api/v1/admin/school-representative-requests/{id}` | JWT | `ADMIN` | `300/min` | Yes |
| `POST` | `/api/v1/admin/school-representative-requests/{id}/approve` | JWT | `ADMIN` | `60/min` | No |
| `POST` | `/api/v1/admin/school-representative-requests/{id}/request-revision` | JWT | `ADMIN` | `60/min` | No |
| `POST` | `/api/v1/admin/school-representative-requests/{id}/revision-email` | JWT | `ADMIN` | `30/min` | No |
| `POST` | `/api/v1/admin/school-representative-requests/{id}/final-reject` | JWT | `ADMIN` | `60/min` | No |
| `GET` | `/api/v1/admin/school-representative-requests/{id}/proof-document` | JWT | `ADMIN` | `60/min` | Yes |

### 9.2 `POST /api/v1/auth/school-representative-requests`

**Content-Type:** `multipart/form-data`

| Part | Type | Required | Rule |
|------|------|----------|------|
| `payload` | JSON | Yes | matches `SubmitSchoolRepresentativeRegistrationRequest` |
| `proofDocument` | File | Yes | PDF/JPG/PNG, max 10MB |

**Request payload part example:**

```json
{
  "fullName": "Nguyễn Văn Minh",
  "email": "minh.nguyen@dienthanh.edu.vn",
  "phone": "0987654321",
  "password": "StrongPass@123",
  "schoolName": "Trường Tiểu học Diễn Thành",
  "schoolAddressLine": "Xã Diễn Thành, Nghệ An",
  "schoolPhone": "02383888888",
  "schoolEmail": "contact@dienthanh.edu.vn",
  "schoolWebsiteUrl": "https://dienthanh.edu.vn",
  "positionTitle": "Phó Hiệu trưởng",
  "department": "Ban giám hiệu",
  "reason": "Đăng kí tài khoản để gửi yêu cầu tổ chức tour trải nghiệm cho học sinh.",
  "agreeToTerms": true
}
```

**Response — 201 Created**

```json
{
  "requestId": "550e8400-e29b-41d4-a716-446655440000",
  "accountId": "6d1ab430-60fb-43e3-b768-fc234a03c86a",
  "profileId": "8b30f2ab-aec9-43e3-a8f5-e33a5440c2fd",
  "schoolId": "2fa14468-6b7c-4d3e-92c2-05a9ef0f89e1",
  "accountStatus": "PHONE_VERIFICATION_PENDING",
  "schoolStatus": "PENDING_VERIFICATION",
  "status": "PENDING_PHONE_VERIFICATION",
  "message": "Registration request created. Please verify your phone number with OTP before admin review.",
  "createdAt": "2026-06-28T10:00:00Z"
}
```

### 9.3 `POST /api/v1/auth/school-representative-requests/phone-verification`

```json
{
  "requestId": "550e8400-e29b-41d4-a716-446655440000",
  "phone": "0987654321",
  "otpCode": "123456"
}
```

**Response — 200 OK**

```json
{
  "requestId": "550e8400-e29b-41d4-a716-446655440000",
  "status": "PENDING_ADMIN_APPROVAL",
  "accountStatus": "ADMIN_APPROVAL_PENDING",
  "message": "Phone number verified. Your request is waiting for admin approval. You cannot login until Admin approval."
}
```

### 9.4 Continue Registration endpoints for `REVISION_REQUIRED`

#### `POST /api/v1/auth/school-representative-requests/revision/otp/request`

```json
{
  "phone": "0987654321"
}
```

**Response — 202 Accepted**

```json
{
  "message": "If a revision-required request exists for this phone number, an OTP has been sent."
}
```

#### `POST /api/v1/auth/school-representative-requests/revision/otp/verify`

```json
{
  "phone": "0987654321",
  "otpCode": "123456"
}
```

**Response — 200 OK**

```json
{
  "requestId": "550e8400-e29b-41d4-a716-446655440000",
  "status": "REVISION_REQUIRED",
  "revisionToken": "short-lived-jwt-or-opaque-token",
  "expiresAt": "2026-06-28T11:10:00Z"
}
```

#### `PATCH /api/v1/auth/school-representative-requests/{id}/revision`

**Auth:** `Authorization: Bearer <revisionToken>`; this token is scoped only to the registration request and is not a login JWT.

**Content-Type:** `multipart/form-data`

```json
{
  "fullName": "Nguyễn Văn Minh",
  "schoolName": "Trường Tiểu học Diễn Thành",
  "schoolAddressLine": "Xã Diễn Thành, Nghệ An",
  "schoolPhone": "02383888888",
  "schoolEmail": "contact@dienthanh.edu.vn",
  "schoolWebsiteUrl": "https://dienthanh.edu.vn",
  "positionTitle": "Phó Hiệu trưởng",
  "department": "Ban giám hiệu",
  "reason": "Bổ sung giấy ủy quyền mới theo yêu cầu của Admin."
}
```

**Response — 200 OK**

```json
{
  "requestId": "550e8400-e29b-41d4-a716-446655440000",
  "status": "PENDING_ADMIN_APPROVAL",
  "accountStatus": "ADMIN_APPROVAL_PENDING",
  "message": "Registration request resubmitted and is waiting for admin approval."
}
```

### 9.5 `POST /api/v1/admin/school-representative-requests/{id}/approve`

```json
{
  "adminNote": "Verified by official school document and contact phone."
}
```

**Response — 200 OK**

```json
{
  "requestId": "550e8400-e29b-41d4-a716-446655440000",
  "accountId": "6d1ab430-60fb-43e3-b768-fc234a03c86a",
  "profileId": "8b30f2ab-aec9-43e3-a8f5-e33a5440c2fd",
  "schoolId": "2fa14468-6b7c-4d3e-92c2-05a9ef0f89e1",
  "status": "APPROVED",
  "accountStatus": "ACTIVE",
  "schoolStatus": "ACTIVE",
  "assignedRole": "SCHOOL_REPRESENTATIVE",
  "reviewedAt": "2026-06-28T11:00:00Z"
}
```

### 9.6 `POST /api/v1/admin/school-representative-requests/{id}/request-revision`

```json
{
  "reason": "Proof document is unreadable. Please submit a signed authorization letter.",
  "sendEmail": true
}
```

**Response — 200 OK**

```json
{
  "requestId": "550e8400-e29b-41d4-a716-446655440000",
  "status": "REVISION_REQUIRED",
  "accountStatus": "REVISION_REQUIRED",
  "revisionReason": "Proof document is unreadable. Please submit a signed authorization letter.",
  "revisionEmailSent": true,
  "reviewedAt": "2026-06-28T11:05:00Z"
}
```

### 9.7 `POST /api/v1/admin/school-representative-requests/{id}/revision-email`

Admin may send or resend the email asking the applicant to continue registration. The email contains a link to the Continue Registration page, not an auto-login link.

```json
{
  "messageOverride": "Vui lòng bổ sung giấy ủy quyền có chữ ký và dấu xác nhận của trường."
}
```

### 9.8 `POST /api/v1/admin/school-representative-requests/{id}/final-reject`

```json
{
  "reason": "Applicant did not provide valid proof document after revision deadline."
}
```

**Response — 200 OK**

```json
{
  "requestId": "550e8400-e29b-41d4-a716-446655440000",
  "status": "FINAL_REJECTED",
  "accountStatus": "FINAL_REJECTED",
  "finalRejectionReason": "Applicant did not provide valid proof document after revision deadline.",
  "reviewedAt": "2026-06-28T11:20:00Z"
}
```

### 9.9 `GET /api/v1/admin/school-representative-requests/{id}/proof-document`

This endpoint does **not** stream a public file and does **not** return AWS credentials. Backend checks `ROLE_ADMIN`, loads document metadata, creates a short-lived Amazon S3 Presigned GET URL, and returns URL metadata for Admin UI.

```json
{
  "documentId": "12f84f14-7e77-4c9d-9e8a-6a17f4e2a210",
  "filename": "school_authorization.pdf",
  "mimeType": "application/pdf",
  "sizeBytes": 204800,
  "presignedUrl": "https://s3.ap-southeast-1.amazonaws.com/ventourkids-private-documents/school-representative-proof/...",
  "expiresAt": "2026-06-28T11:10:00Z"
}
```

**Rules**

- `presignedUrl` TTL defaults to 5 minutes and must never exceed the configured maximum.
- Response must not include `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, session token, bucket policy, or raw object bytes.
- `objectKey` must be opaque and UUID-based; it must not contain school name, phone, email, or original filename.
- The S3 bucket remains private with block public access enabled.

---

## 10. Bảng mã lỗi (Error Codes)

| Code | HTTP Status | Message (EN) | Message (VI) | Trigger Condition |
|------|-------------|--------------|--------------|-------------------|
| `SRR-400` | 400 | Validation failed | Dữ liệu đăng kí không hợp lệ | Missing/invalid required fields |
| `SRR-401` | 401 | Authentication required | Cần đăng nhập | Admin endpoint without JWT |
| `SRR-403` | 403 | Insufficient permissions | Không đủ quyền | Non-admin calls review endpoint |
| `SRR-404` | 404 | Registration request not found | Không tìm thấy yêu cầu đăng kí | Invalid request id |
| `SRR-409` | 409 | Email or phone already registered or pending | Email hoặc số điện thoại đã được đăng kí hoặc đang chờ duyệt | Duplicate active/pending email or phone |
| `SRR-410` | 410 | Phone OTP expired | Mã OTP điện thoại đã hết hạn | Expired otpCode |
| `SRR-415` | 415 | Unsupported proof document type | Định dạng tài liệu không được hỗ trợ | File not PDF/JPG/PNG |
| `SRR-422` | 422 | Invalid state transition | Trạng thái xử lý không hợp lệ | Approve before phone OTP verification, approve `REVISION_REQUIRED` request, resubmit without valid revision token |
| `SRR-429` | 429 | Too many requests | Gửi quá nhiều yêu cầu | Rate limit exceeded |
| `SRR-500` | 500 | Internal error | Lỗi hệ thống | Unhandled exception |
| `SRR-502` | 502 | Proof document storage unavailable | Không thể lưu hoặc truy cập tài liệu minh chứng | S3 PutObject/GetObject presign failed |

---

## 11. Quy trình Triển khai (Step-by-Step)

### 11.1 Prerequisites

- [ ] ADR-001 → ADR-004 accepted.
- [ ] DPO sign-off completed.
- [ ] Amazon S3 private bucket configured with block public access enabled.
- [ ] SMS/OTP provider configured.
- [ ] Phone OTP TTL, max attempts, and resend cooldown configured.
- [ ] Database migration reviewed.
- [ ] Spring Security role constants include `ROLE_ADMIN` and `ROLE_SCHOOL_REPRESENTATIVE`.

### 11.2 Pre-Migration Checklist

- [ ] Backup database.
- [ ] Migration tested in staging.
- [ ] Rollback SQL prepared.
- [ ] S3 lifecycle policy configured for final-rejected/expired proof documents.
- [ ] IAM policy restricts backend credentials to required S3 bucket/prefix only.
- [ ] Presigned URL TTL config verified: default 5 minutes, max 10 minutes.
- [ ] Admin UI route protected.

### 11.3 Implementation Steps

#### Chặng 1 — Database Migration

```bash
# Chạy SQL tham chiếu thủ công
psql -f database/sql-reference/<file>.sql
```

Create or update:

- `accounts.status` enum values if needed.
- `schools`.
- `school_representative_registration_requests`.
- `document_metadata`.
- `phone_verification_otpCodes`.
- indexes.

#### Chặng 2 — Backend Spring Boot

```bash
./mvnw -pl backend test
./mvnw -pl backend spring-boot:run
```

Implement:

- DTO validation.
- Multipart controller.
- Registration service.
- Admin approval service.
- JPA repositories.
- Security annotations.
- Audit event publisher.
- Notification hooks.
- S3 proof document storage adapter.
- Presigned GET URL service for Admin file preview.
- No AWS credentials exposed to React/Vite or Flutter.

#### Chặng 3 — Vite + React Web

```bash
cd web
npm install
npm run test
npm run dev
```

Implement:

- Public route `/register/school-representative`.
- Admin route `/admin/school-representative-requests`.
- Detail review modal/page.
- Approve/request-revision/final-reject actions.
- API client with typed DTO.
- Form validation using zod/react-hook-form or equivalent.

#### Chặng 4 — Flutter Mobile

```bash
cd mobile
flutter pub get
flutter test
flutter run
```

Implement:

- `SchoolRepresentativeRegistrationPage`.
- Form validation.
- Proof file picker.
- Multipart repository.
- Status screen.
- Error mapping.

#### Chặng 5 — Verification After Deploy

```bash
curl -X GET https://api.ventourkids.local/api/v1/health
# Expected: {"status":"ok"}
```

- Submit one synthetic registration.
- Verify Admin can see pending request.
- Approve it.
- Login as approved account.
- Confirm JWT contains `ROLE_SCHOOL_REPRESENTATIVE`.

### 11.4 Deployment Checklist

- [ ] Migration successful.
- [ ] Health check returns 200.
- [ ] Registration endpoint accepts multipart.
- [ ] Error rate < 1% in first 10 minutes.
- [ ] Audit logs are generated.
- [ ] Admin approval protected by `ROLE_ADMIN`.
- [ ] No PII in application logs.

---


### 11.5 Scheduled Jobs

| Job | Schedule | Purpose | Safety rule |
|-----|----------|---------|-------------|
| `SchoolRepresentativeRegistrationRetentionJob` | Daily at off-peak time | Purge/anonymize `FINAL_REJECTED`/`EXPIRED` onboarding data after 180 days | Must skip records with active role, active profile dependency, booking, roster, tour, or open request |
| `SchoolDuplicateCandidateScanJob` | Daily or on-demand | Recalculate possible duplicate schools for Admin review | Must not auto-merge without Admin confirmation |

```bash
# Manual dry-run for retention cleanup
./gradlew bootRun --args='--job=registration-retention-cleanup --dry-run=true'

# Manual dry-run for duplicate candidate scan
./gradlew bootRun --args='--job=school-duplicate-scan --dry-run=true'
```

## 12. Rollback & Incident Runbook

### 12.1 Rollback Trigger Conditions

| Điều kiện | Ngưỡng | Người quyết định |
|-----------|--------|------------------|
| Registration API error rate | `> 5% for 5 minutes` | On-call Engineer |
| Admin approval fails after DB write | any confirmed case | Tech Lead |
| Role assigned without approval | any confirmed case | Tech Lead + Security Owner |
| PII leak in logs | any confirmed case | DPO + Tech Lead |
| Proof documents publicly accessible | any confirmed case | DPO + Tech Lead |

### 12.2 Rollback Procedure

```bash
# 1. Disable public registration route via feature flag
export FEATURE_SCHOOL_REP_REGISTRATION=false

# 2. Roll back application deployment
kubectl rollout undo deployment/ventourkids-api
kubectl rollout undo deployment/ventourkids-web

# 3. Verify
kubectl rollout status deployment/ventourkids-api
curl -X GET https://api.ventourkids.local/api/v1/health

# 4. Block pending approvals until data review completed
# set config: SCHOOL_REP_APPROVAL_ENABLED=false
```

**Database rollback:** avoid deleting records. For this PII/audit module, mark broken requests as `CANCELLED` or `EXPIRED` through an audited repair script after DPO approval.

### 12.3 Notification Protocol

| Thời điểm | Người nhận | Kênh | Template |
|-----------|------------|------|----------|
| Immediately | On-call + Tech Lead | Slack/Zalo | `SR Registration incident detected: [summary]` |
| Within 30 minutes | DPO | Email | `Potential PII incident: [impact]` |
| After resolution | Project stakeholders | Email | `SR Registration incident resolved: [summary]` |

### 12.4 Post-Incident Review

- Timeline.
- Root cause.
- Impacted users/requests.
- PII exposure assessment.
- Remediation.
- Prevention action items.

---

## 13. Kịch bản Kiểm thử Chi tiết

> Chi tiết đầy đủ nằm trong `VK-IAM-TDD-001_school_representative_registration.md`.

### 13.1 Unit Tests

| TC ID | Layer | Scenario |
|-------|-------|----------|
| `SRR-TC-001` | Domain | Valid input creates request in `PENDING_PHONE_VERIFICATION`. |
| `SRR-TC-002` | Domain | Duplicate email or phone rejected with `SRR-409`. |
| `SRR-TC-003` | Domain | Invalid file type rejected with `SRR-415`. |
| `SRR-TC-004` | Domain | Cannot approve before phone OTP verification. |
| `SRR-TC-005` | Service | Approval activates account, school, and assigns role atomically. |
| `SRR-TC-006` | Service | Admin request revision marks request/account `REVISION_REQUIRED` and can send email. |
| `SRR-TC-007` | Service | Continue Registration via phone OTP allows resubmission without login. |
| `SRR-TC-008` | Service | `accounts` contains only login/auth data; profile/school data stored separately. |

### 13.2 Integration Tests

| TC ID | Layer | Scenario |
|-------|-------|----------|
| `SRR-TC-INT-001` | API + DB | Full flow submit → verify phone OTP → admin approve → school ACTIVE → login. |
| `SRR-TC-INT-004` | API + DB | Revision flow request-revision → send email → continue registration OTP → resubmit → pending admin approval. |
| `SRR-TC-INT-002` | API Security | Non-admin cannot approve. |
| `SRR-TC-INT-003` | API + File | Proof document stored privately. |

### 13.3 Frontend Tests

| TC ID | Client | Scenario |
|-------|--------|----------|
| `SRR-WEB-TC-001` | Vite React | Registration form validates required fields. |
| `SRR-WEB-TC-002` | Vite React | Admin can approve pending request. |
| `SRR-MOB-TC-001` | Flutter | Form validates and maps API errors. |
| `SRR-MOB-TC-002` | Flutter | Upload progress and success state shown. |

---

## 14. Phương pháp Xác minh

### 14.1 Database Inspection

```sql
-- Verify request/account/profile/school state
SELECT r.id, r.status, a.email, a.status AS account_status, p.full_name, s.name AS school_name, s.status AS school_status
FROM school_representative_registration_requests r
JOIN accounts a ON a.id = r.account_id
JOIN school_representative_profiles p ON p.id = r.profile_id
JOIN schools s ON s.id = r.school_id
WHERE r.id = '550e8400-e29b-41d4-a716-446655440000';

-- Verify role assigned only after approval
SELECT a.email, ro.code
FROM accounts a
JOIN account_roles ar ON ar.account_id = a.id
JOIN roles ro ON ro.id = ar.role_id
WHERE a.email = 'minh.nguyen@dienthanh.edu.vn';

-- Verify audit events
SELECT event_type, entity_id, actor_id, occurred_at
FROM audit_logs
WHERE entity_id = '550e8400-e29b-41d4-a716-446655440000'
ORDER BY occurred_at;
```

### 14.2 Log / Audit Verification

```bash
# No password/otpCode/document bytes in logs
kubectl logs -l app=ventourkids-api | grep -i "password\|otpCode\|proofDocument"
# Expected: No sensitive value, only sanitized field names if any.

# Audit events exist
kubectl logs -l app=ventourkids-api | grep "SchoolRepresentativeRegistrationApproved" | head
```

### 14.3 Tool-based Verification

```bash
# Verify JWT role claim after approval
echo "$JWT_TOKEN" | cut -d'.' -f2 | base64 -d | jq '.roles'
# Expected: contains "ROLE_SCHOOL_REPRESENTATIVE"
```

---

## 15. Mẫu thử thực tế (API Verification Samples)

### 15.1 Happy Path — Submit Registration

```bash
curl -X POST https://api.ventourkids.local/api/v1/auth/school-representative-requests \
  -H "X-Correlation-Id: $(uuidgen)" \
  -F 'payload={
    "fullName":"Nguyễn Văn Minh",
    "email":"minh.nguyen@dienthanh.edu.vn",
    "phone":"0987654321",
    "password":"StrongPass@123",
    "schoolName":"Trường Tiểu học Diễn Thành",
    "schoolAddressLine":"Xã Diễn Thành, Nghệ An",
    "schoolPhone":"02383888888",
    "schoolEmail":"contact@dienthanh.edu.vn",
    "positionTitle":"Phó Hiệu trưởng",
    "agreeToTerms":true
  };type=application/json' \
  -F "proofDocument=@/tmp/school_authorization.pdf;type=application/pdf"
```

### 15.2 Happy Path — Admin Approves

```bash
curl -X PATCH https://api.ventourkids.local/api/v1/admin/school-representative-requests/550e8400-e29b-41d4-a716-446655440000/approve \
  -H "Authorization: Bearer $ADMIN_JWT" \
  -H "Content-Type: application/json" \
  -d '{"adminNote":"Verified by official school document","schoolMergeMode":"CREATE_NEW"}'
```

### 15.3 Error Path — Missing Field

```bash
curl -X POST https://api.ventourkids.local/api/v1/auth/school-representative-requests \
  -F 'payload={};type=application/json' \
  -F "proofDocument=@/tmp/school_authorization.pdf;type=application/pdf"
```

Expected:

```json
{
  "error": {
    "code": "SRR-400",
    "message": "Validation failed",
    "details": [
      {"field": "fullName", "message": "fullName is required"},
      {"field": "email", "message": "email is required"}
    ]
  }
}
```

---

## 16. Bảng tổng hợp phân quyền (Authorization Matrix)

| Endpoint | `GUEST` | `USER` | `SCHOOL_REPRESENTATIVE` | `SALES_STAFF` | `ADMIN` | `SYSTEM` |
|----------|---------|--------|--------------------------|---------------|---------|----------|
| `POST /api/v1/auth/school-representative-requests` | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `POST /api/v1/auth/school-representative-requests/phone-verification` | ✅ OTP | ✅ Own | ✅ Own | ❌ | ✅ | ✅ |
| `GET /api/v1/auth/school-representative-requests/{requestId}/status` | ✅ requestId | ✅ Own | ✅ Own | ❌ | ✅ | ✅ |
| `POST /api/v1/auth/school-representative-requests/revision/otp/request` | ✅ | ❌ | ❌ | ❌ | ✅ | ✅ |
| `POST /api/v1/auth/school-representative-requests/revision/otp/verify` | ✅ OTP | ❌ | ❌ | ❌ | ✅ | ✅ |
| `PATCH /api/v1/auth/school-representative-requests/{id}/revision` | ✅ revisionToken | ❌ | ❌ | ❌ | ✅ | ✅ |
| `GET /api/v1/admin/school-representative-requests` | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `GET /api/v1/admin/school-representative-requests/{id}` | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `POST /api/v1/admin/school-representative-requests/{id}/approve` | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `POST /api/v1/admin/school-representative-requests/{id}/request-revision` | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `POST /api/v1/admin/school-representative-requests/{id}/revision-email` | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `POST /api/v1/admin/school-representative-requests/{id}/final-reject` | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `GET /api/v1/admin/school-representative-requests/{id}/proof-document` | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |

---

## 17. AI Prompt Constraints (CASE 2.0)

### 17.1 Constraint Summary Table

| # | Constraint | Source | Last Verified |
|---|------------|--------|---------------|
| C1 | Backend must not assign `ROLE_SCHOOL_REPRESENTATIVE` during public registration. Role assignment only occurs inside `AdminSchoolRepresentativeApprovalService.approve()` after request status is `PENDING_ADMIN_APPROVAL`. | `BR-SR-002`, `ADR-001`, `ADR-003` | `2026-06-27` |
| C2 | All Admin review endpoints must be protected by Spring Security `@PreAuthorize("hasRole('ADMIN')")` and integration tests must prove non-admin receives 403. | `BR-SR-004`, `ADR-003` | `2026-06-27` |
| C3 | Proof document must be stored through backend `S3ProofDocumentStorageService.storePrivate()` into a private S3 bucket; Admin viewing must use `S3PresignedUrlService` after RBAC check. Controllers must never return public file URLs or AWS credentials. | `BR-SR-008`, `BR-SR-013`, `BR-SR-015`, `ADR-002` | `2026-06-28` |
| C4 | Audit logs must be append-only and sanitized; password, raw phone OTP code, and proof document bytes must never be logged. | `BR-SR-009`, `ADR-004` | `2026-06-28` |
| C5 | React and Flutter clients must call the same REST API contract and map backend error codes `SRR-*` to user-facing messages. | `§9 API Specification`, `§10 Error Codes` | `2026-06-27` |
| C6 | Request status transitions must follow the FSM in §6.5; invalid transition returns `SRR-422`; pending/revision accounts cannot login. | `INV-SR-001`, `INV-SR-006`, `§6.5` | `2026-06-28` |
| C7 | Keep data separation: login/auth fields in `accounts`, representative details in `school_representative_profiles`, school organization fields in `schools`. | `BR-SR-016`, `ADR-005` | `2026-06-28` |
| C8 | Admin request revision sets `REVISION_REQUIRED`; applicant continues by phone OTP and revision token, not by normal login. | `BR-SR-018`, `BR-SR-019`, `BR-SR-020` | `2026-06-28` |

### 17.2 Constraint Injection Block

```text
[CONSTRAINT BLOCK — Module: School Representative Registration]
Theo EDS VK-IAM-EDS-001 và các ADR liên quan:

1. Không được gán ROLE_SCHOOL_REPRESENTATIVE trong public registration. Chỉ AdminSchoolRepresentativeApprovalService.approve() được gán role sau khi status = PENDING_ADMIN_APPROVAL.
2. Mọi endpoint /api/v1/admin/school-representative-requests/** phải có @PreAuthorize("hasRole('ADMIN')") và test 403 cho non-admin.
3. Proof document phải lưu qua backend S3ProofDocumentStorageService.storePrivate() vào S3 private bucket; Admin xem qua S3PresignedUrlService sau RBAC check; không trả public URL cố định hoặc AWS credentials.
4. Audit log phải append-only và không chứa password, raw OTP, proof document bytes.
5. React và Flutter dùng cùng API contract trong §9, map lỗi SRR-* sang message người dùng.
6. State transition phải đúng FSM §6.5; sai trạng thái trả SRR-422. `REVISION_REQUIRED` không phải login state; chỉ cho Continue Registration bằng phone OTP + revisionToken.

[CONTEXT BLOCK]
- Bounded Context: Identity & Access Management / School Onboarding
- Data Classification: PII
- Compliance: Internal privacy policy, data minimization, least privilege
- Existing interfaces: §8 Service Interface + §8.2 Repository Interface
- Error codes: §10 Error Codes Table
- Auth matrix: §16 Authorization Matrix

[TASK BLOCK]
Implement feature School Representative Self-Registration & Admin Approval.
Output phải tuân thủ §8 Interface Specification.
Tests phải cover §13 Test Scenarios và TDD VK-IAM-TDD-001.
```

### 17.3 Constraint Quality Checklist

- [x] Mỗi constraint traceable về ADR hoặc BR.
- [x] Không có constraint generic.
- [x] Mỗi constraint có `Last Verified` date.
- [x] Constraint block có ≥ 3 constraints cụ thể.
- [x] Constraint block reference §8 Interface.
- [x] Constraint block reference §16 Auth Matrix.

### 17.4 Anti-Pattern Detection

| AP-ID | Anti-Pattern | Dấu hiệu | Hành động |
|-------|-------------|----------|-----------|
| AP-AI-001 | Unconstrained Gen | Code tự gán role khi register | Reject |
| AP-AI-003 | Implicit Decision | Code dùng public file URL không có ADR | Reject |
| AP-AI-005 | Hallucinated Contract | Code tạo DTO endpoint khác §9 | Reject |

---

## 18. Phụ lục

### 18.1 Glossary

| Thuật ngữ | Định nghĩa |
|-----------|------------|
| School Representative | Người đại diện được trường ủy quyền để làm việc với hệ thống VentourKids. |
| Proof Document | Tài liệu xác minh quyền đại diện trường, ví dụ giấy giới thiệu hoặc giấy ủy quyền. |
| Admin Approval | Hành động Admin xác nhận hồ sơ hợp lệ và kích hoạt tài khoản. |
| PII | Personally Identifiable Information. |
| Least Privilege | Mỗi role chỉ có quyền tối thiểu cần thiết. |

### 18.2 Suggested Folder Structure

```text
backend/
└── src/main/java/com/ventourkids/iam/schoolregistration/
    ├── api/
    │   ├── SchoolRepresentativeRegistrationController.java
    │   └── AdminSchoolRepresentativeApprovalController.java
    ├── application/
    │   ├── SchoolRepresentativeRegistrationService.java
    │   ├── AdminSchoolRepresentativeApprovalService.java
    │   └── dto/
    ├── domain/
    │   ├── SchoolRepresentativeRegistrationRequest.java
    │   └── RegistrationRequestStatus.java
    ├── infrastructure/
    │   ├── SchoolRepresentativeRegistrationRequestRepository.java
    │   ├── S3ProofDocumentStorageService.java
    │   └── S3PresignedUrlService.java
    └── event/

web/
└── src/features/auth/school-representative-registration/
    ├── api/
    ├── components/
    ├── pages/
    ├── schemas/
    └── types.ts

web/
└── src/features/admin/school-representative-requests/
    ├── api/
    ├── components/
    └── pages/

mobile/
└── lib/features/auth/school_representative_registration/
    ├── data/
    ├── domain/
    └── presentation/
```

### 18.3 References

| Document | Path |
|----------|------|
| SRS | `Report3_Software_Requirement_Specification.docx.md` |
| EDS Template | `PHASE-3_EDS.md` |
| TDD Template | `PHASE-4_Test-Spec.md` |
