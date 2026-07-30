# TEST-DRIVEN DEVELOPMENT SPECIFICATION
# VK-IAM-TDD-001 — School Representative Self-Registration & Admin Approval

**Document ID:** `VK-IAM-TDD-001`  
**Version:** `1.5`  
**Date:** `2026-07-29`  
**Status:** `Reconciled to code`  

> **✅ Đối chiếu code (2026-07-29):** test bám đúng state machine `RegistrationRequestStatus` thực tế (`PENDING_PHONE_VERIFICATION → PENDING_ADMIN_APPROVAL → APPROVED/REVISION_REQUIRED/FINAL_REJECTED`, + `CANCELLED/EXPIRED`) trong feature `schoolregistration`. Endpoint dưới `POST /api/v1/auth/school-representative-requests` (+ `/phone-verification`, `/{id}/status`, `/place/*`). Phần admin duyệt: xem `04-Implement/admin/KTBMS-IAM-TDD-002`. `ddl-auto: none`; phân quyền permission-based (`hasAuthority`).
**Standard:** `ISO/IEC/IEEE 29119-3:2021 — Software Testing Part 3: Test Documentation`  
**Author:** `ChatGPT — Technical Documentation Assistant`  
**Reviewed by:** `[ ] Tech Lead — Pending`  
**DPO Sign-off:** `[ ] Pending`  
**Approved by:** `[ ] Principal Architect — Pending`  
**Classification:** `Internal — Confidential`  
**Tech Stack:** `Spring Boot + JUnit 5 + Mockito + Testcontainers`, `Vite + React + Vitest + React Testing Library`, `Flutter + flutter_test + mocktail`

**References:**

- `Report3_Software_Requirement_Specification.docx.md` — Functional requirements / SRS
- `VK-IAM-EDS-001_school_representative_registration.md` — Engineering Design Specification
- `PHASE-4_Test-Spec.md` — TDD template
- `PHASE-3_EDS.md` — EDS template
- ADR-001 → ADR-007 from EDS

> **Quy ước TDD:** Test cases được mô tả trước production code. Thứ tự: viết test → chạy và xác nhận FAIL 🔴 → implement → PASS 🟢 → refactor 🔵. Test data dùng dữ liệu giả hoàn toàn, không dùng PII thật.

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-06-28 | ChatGPT — Technical Documentation Assistant | Bổ sung test cho retention cleanup/anonymization của hồ sơ `FINAL_REJECTED`/`EXPIRED` và test chống trùng/merge trường học qua `school_dedupe_keys`. |
| 2026-06-28 | ChatGPT — Technical Documentation Assistant | Cập nhật test theo mô hình tách `accounts` / `school_representative_profiles` / `schools`, school schema mới và luồng bổ sung hồ sơ bằng Continue Registration + phone OTP + revision token. |
| 2026-06-28 | ChatGPT — Technical Documentation Assistant | Bổ sung test cho Amazon S3 private bucket, backend-only AWS credentials và Presigned GET URL khi Admin xem file minh chứng. |
| 2026-06-28 | ChatGPT — Technical Documentation Assistant | Sửa test basis và test cases để bắt buộc xác minh số điện thoại bằng OTP trước khi Admin duyệt. |
| 2026-06-27 | ChatGPT — Technical Documentation Assistant | Khởi tạo TDD spec cho feature School Representative Self-Registration & Admin Approval. |

---

## MỤC LỤC

1. [Thông tin Module](#1-thông-tin-module)
2. [Logic Issues Resolved](#2-logic-issues-resolved)
3. [Test Design Specification](#3-test-design-specification-tds)
4. [Test Case Specification](#4-test-case-specification)
5. [Red-Green-Refactor Tracker](#5-red-green-refactor-tracker)
6. [Entry / Exit Criteria](#6-entry--exit-criteria)
7. [Rollback Plan](#7-rollback-plan)
8. [CASE 2.0 Anti-Pattern Detection](#8-case-20-anti-pattern-detection-ai-assisted-tcs)

---

## 1. Thông tin Module

| Field | Value |
|-------|-------|
| **Feature / Gap ID** | `GAP-SR-REG-001` |
| **Module** | `School Representative Registration — Identity & Access Management / School Onboarding` |
| **Spec gốc** | `VK-IAM-EDS-001` |
| **Priority** | 🔴 P0 |
| **Sprint** | `S1 — 2026-06-28 → 2026-07-11` |
| **Milestone** | `M3 Alpha — 2026-07-11` |
| **Data Classification** | `PII` |
| **Compliance Scope** | `Internal privacy policy`, `data minimization`, `least privilege`, `auditability` |
| **Upstream Dependencies** | `Account`, `SchoolRepresentativeProfile`, `School`, `Role`, `Phone OTP Verification`, `Amazon S3 Storage`, `Audit` |
| **Downstream Consumers** | `School Booking`, `Roster`, `Admin Account Management`, `Notification` |

### 1.1 AI Generation Context (CASE 2.0)

| Field | Value |
|-------|-------|
| **AI Assisted?** | `Yes` |
| **Constraint Source** | `VK-IAM-EDS-001 §17`, `ADR-001`, `ADR-002`, `ADR-003`, `ADR-004`, `ADR-006`, `ADR-007` |
| **Constraints Injected** | No immediate role assignment; account/profile/school separation; Admin-only approval; Continue Registration via phone OTP for revision; private S3 proof document; sanitized append-only audit; failed-onboarding retention cleanup; school deduplication/merge; shared API contract for React/Flutter; FSM status transitions |
| **Model** | `GPT-5.5 Thinking` |
| **Trust Level** | `T2 → T3 pending Red Gate` |

---

## 2. Logic Issues Resolved

| # | Spec gốc / Thiếu sót | Thực tế / Policy | Fix áp dụng trong test |
|---|----------------------|------------------|------------------------|
| L1 | `UC-AUTH-01 Register Account` mô tả chung, chưa rõ role-specific flow cho School Representative. | School Representative có quyền nhạy cảm nên không được auto-active. | Test encode behavior: public register chỉ tạo request, không gán `ROLE_SCHOOL_REPRESENTATIVE`. |
| L2 | Chưa có trạng thái chi tiết cho request đăng kí đại diện trường. | EDS quy định FSM: `PENDING_PHONE_VERIFICATION` → `PENDING_ADMIN_APPROVAL` → `APPROVED/REVISION_REQUIRED/FINAL_REJECTED`. | Test state transition và invalid transition `SRR-422`. |
| L3 | Chưa nêu rõ proof document xử lý như thế nào. | Proof document là PII/confidential; lưu trong Amazon S3 private bucket, DB chỉ lưu metadata. | Test file type, size, S3 PutObject metadata, private bucket contract, không public URL. |
| L4 | Chưa có rule duplicate email or phone cho pending/active request. | Email là định danh login, phone là kênh xác minh bắt buộc; cả hai phải không trùng trong active/pending/revision request. | Test duplicate active/pending/revision returns `SRR-409`. |
| L5 | Chưa có rule audit log sanitized. | Password, raw OTP, revision token, proof bytes không được log. | Test audit payload không chứa sensitive fields. |
| L6 | Chưa nêu nơi dùng AWS access key/secret key và Presigned URL. | AWS credentials chỉ nằm ở Spring backend; React/Vite và Flutter chỉ nhận Presigned GET URL ngắn hạn sau Admin RBAC check. | Test API response/log không chứa credentials; Admin endpoint trả `presignedUrl` + `expiresAt`; non-admin 403. |
| L7 | Account entity cũ có nguy cơ chứa thông tin profile như `fullName`. | Account chỉ lưu login/auth data; profile lưu thông tin người đại diện; school lưu thông tin tổ chức trường. | Test DB assertions tách `accounts`, `school_representative_profiles`, `schools`; không lưu `full_name` trong `accounts`. |
| L8 | Reject trước đây là terminal state, gây khó UX và khó sửa hồ sơ khi chưa login được. | Admin dùng `REVISION_REQUIRED` để yêu cầu bổ sung; applicant tiếp tục qua phone OTP + revision token, không dùng main login. | Test request-revision, send revision email, request/verify revision OTP, resubmit hồ sơ và quay lại `PENDING_ADMIN_APPROVAL`. |
| L9 | Chưa rõ xử lý dữ liệu rác sau `FINAL_REJECTED`/`EXPIRED`. | EDS ADR-006 quy định retention 180 ngày, purge S3 proof object, anonymize/delete never-active account/profile, và xóa orphan pending school nếu an toàn. | Test scheduled retention job dry-run và execute mode, skip khi có dependency. |
| L10 | `schools` chưa có unique constraint trực tiếp, có nguy cơ duplicate nếu nhiều người cùng trường đăng ký đồng thời. | EDS ADR-007 dùng `school_dedupe_keys` unique + Admin duplicate review/merge. | Test dedupe by phone/name-address, concurrent duplicate registration, Admin merge pending school. |
| L11 | Quan hệ approve representative và `schools.status` chưa rõ. | School tự tạo từ self-registration ở `PENDING_VERIFICATION`; Admin approve request thì school chuyển `ACTIVE` trong cùng transaction. | Test approve activates account + role + school status atomically. |

## 3. Test Design Specification (TDS)

### TDS-01 — Scope / Phạm vi

```text
School Representative Registration bao gồm:
├── Backend Spring Boot
│   ├── Domain: request status FSM, invariants, validation helpers
│   ├── Application Service: submit, verify phone number, approve, request revision, send revision email, continue registration, resubmit revision, final reject
│   ├── Controller: public registration endpoint, admin review endpoint
│   ├── Repository: Spring Data JPA + optimistic/pessimistic locking
│   └── Integration: PostgreSQL Testcontainers + mock S3/SMS
├── Web Vite + React
│   ├── Public registration form
│   ├── Continue Registration page for REVISION_REQUIRED
│   ├── Admin request list/detail/approve/request-revision/final-reject
│   └── Error mapping + route guards
└── Mobile Flutter
    ├── Registration form
    ├── File picker abstraction
    └── API repository and UI states
```

### TDS-02 — Test Basis / Cơ sở Kiểm thử

| Source | Items Derived |
|--------|---------------|
| `SRS UC-AUTH-01` | Guest can register through approved role-specific flow. |
| `SRS UC-ADM-05` | Admin can manage accounts. |
| `SRS UC-ADM-01` | Admin can manage role and permission. |
| `SRS UC-SCH-01` | School Representative must be authenticated and authorized before creating school booking. |
| `EDS ADR-001` | Two-stage registration. |
| `EDS ADR-002` | Amazon S3 private bucket for proof document, DB metadata only, Admin view through short-lived Presigned GET URL. |
| `EDS ADR-003` | Admin-only approval. |
| `EDS ADR-004` | Sanitized append-only audit. |
| `EDS ADR-005` | Separate account/profile/school entities. |
| `EDS ADR-006` | Retention cleanup for failed onboarding placeholders. |
| `EDS ADR-007` | School deduplication by dedupe keys and Admin merge review. |
| `BR-SR-001` → `BR-SR-022` | Feature-specific business rules. |

### TDS-03 — Test Conditions and Coverage Items

| Condition ID | Test Condition | Coverage Item | Test Cases |
|--------------|----------------|---------------|------------|
| `TC-COND-001` | Valid public registration creates account + profile + pending school + request in pending phone OTP verification | `RegistrationService.submitRequest()` | `SRR-TC-001`, `SRR-TC-012`, `SRR-TC-INT-001` |
| `TC-COND-002` | Required fields validated | DTO validation, React/Flutter form validation | `SRR-TC-002`, `SRR-WEB-TC-001`, `SRR-MOB-TC-001` |
| `TC-COND-003` | Duplicate active/pending/revision email or phone rejected | `RegistrationService.submitRequest()` | `SRR-TC-003` |
| `TC-COND-004` | Proof document constraints enforced | `ProofDocumentValidator` | `SRR-TC-004`, `SRR-TC-INT-003` |
| `TC-COND-005` | Phone OTP verification accepts valid OTP and rejects wrong/expired OTP | `PhoneOtpVerificationService.verify()` | `SRR-TC-005`, `SRR-TC-009` |
| `TC-COND-006` | Admin approval activates account, school, profile linkage and role atomically | `AdminApprovalService.approve()` | `SRR-TC-006`, `SRR-TC-INT-001` |
| `TC-COND-007` | Admin request revision records reason, optionally sends email, and does not assign role | `AdminApprovalService.requestRevision()` | `SRR-TC-007`, `SRR-WEB-TC-002` |
| `TC-COND-016` | Continue Registration uses phone OTP + revision token, not main login | `RegistrationRevisionService` | `SRR-TC-013`, `SRR-TC-014`, `SRR-TC-INT-004`, `SRR-WEB-TC-004`, `SRR-MOB-TC-004` |
| `TC-COND-017` | Final rejection is terminal and cannot be resubmitted | `AdminApprovalService.finalReject()` | `SRR-TC-015` |
| `TC-COND-008` | Non-admin cannot approve/request-revision/final-reject | Spring Security | `SRR-SEC-TC-001`, `SRR-TC-INT-002` |
| `TC-COND-009` | Account cannot login or access school representative functions before approval | Login/JWT/role guard | `SRR-SEC-TC-002` |
| `TC-COND-010` | Audit log sanitized | `AuditLogService` | `SRR-SEC-TC-003` |
| `TC-COND-011` | Admin React UI lists, approves, requests revision, sends email | React Admin feature | `SRR-WEB-TC-002` |
| `TC-COND-012` | Flutter maps API error to user message | Flutter repository/viewmodel | `SRR-MOB-TC-002` |
| `TC-COND-013` | Backend uploads proof document to private S3 with opaque object key and stores DB metadata only | `S3ProofDocumentStorageService.storePrivate()` | `SRR-TC-010`, `SRR-TC-INT-003` |
| `TC-COND-014` | Admin proof document view returns short-lived Presigned GET URL only after RBAC check | `ProofDocumentAccessService.createAdminViewUrl()` | `SRR-TC-011`, `SRR-TC-INT-003` |
| `TC-COND-015` | AWS credentials are never returned to client or logged | API response/log sanitizer | `SRR-SEC-TC-004` |
| `TC-COND-018` | Failed onboarding data is purged/anonymized after retention window and skipped if dependencies exist | `SchoolRepresentativeRegistrationRetentionJob` | `SRR-TC-016`, `SRR-TC-017`, `SRR-TC-INT-005` |
| `TC-COND-019` | School deduplication prevents duplicate pending/active school creation and supports Admin merge | `SchoolDeduplicationService`, `SchoolMergeService` | `SRR-TC-018`, `SRR-TC-019`, `SRR-TC-INT-006`, `SRR-WEB-TC-005` |

### TDS-04 — Test Techniques

| Technique | Applied To | Rationale |
|-----------|------------|-----------|
| Equivalence Partitioning | email, phone, school organization fields, file type | Valid/invalid input groups |
| Boundary Value Analysis | password length, max file size, text length | Prevent edge-case validation bugs |
| State Transition Testing | RegistrationRequestStatus FSM | Prevent invalid approve/revision/final-reject states |
| Error Guessing | duplicate email or phone, non-admin approval, raw phone OTP logs | Security and abuse paths |
| Decision Table Testing | approval/revision conditions | approval requires phone verified + admin role + pending status; revision requires `REVISION_REQUIRED` + phone OTP + revision token |
| Integration Testing | full API + DB transaction | role/account/request consistency |
| Concurrency Testing | duplicate school creation under parallel requests | Verify unique dedupe key and retry/fetch behavior |

### TDS-05 — Test Data Requirements

| Fixture ID | Type | Value / Logic | Mục đích |
|------------|------|---------------|----------|
| `FX-SR-001` | DTO | Valid registration for synthetic school | Happy path |
| `FX-SR-002` | DTO | Missing required fields | Validation errors |
| `FX-SR-003` | DB seed | Existing active account with same email or phone | Duplicate rejection |
| `FX-SR-009` | DB seed | `FINAL_REJECTED` request older than 180 days with never-active account/profile/school | Retention cleanup eligible |
| `FX-SR-010` | DB seed | `FINAL_REJECTED` request younger than 180 days | Retention cleanup skip |
| `FX-SR-011` | DB seed | Orphan `PENDING_VERIFICATION` school with no dependencies | School cleanup eligible |
| `FX-SR-012` | DB seed | Active/pending school with same normalized phone/name-address | School deduplication |
| `FX-SR-013` | DB seed | Two duplicate pending schools already created | Admin merge duplicate |
| `FX-SR-004` | DB seed | Existing pending or revision request with same email or phone | Duplicate pending/revision rejection |
| `FX-SR-005` | File | `school_authorization.pdf`, 200KB | Valid proof document |
| `FX-SR-006` | File | `malware.exe`, 10KB | Unsupported file type |
| `FX-SR-007` | File | `large.pdf`, >10MB | File size boundary |
| `FX-SR-008` | JWT | `{ sub: admin-001, roles: ['ROLE_ADMIN'] }` | Admin approve/revision/final-reject |
| `FX-SR-009` | JWT | `{ sub: user-001, roles: ['ROLE_USER'] }` | Non-admin denied |
| `FX-SR-010` | DB seed | request `PENDING_ADMIN_APPROVAL`, school `PENDING_VERIFICATION`, account `ADMIN_APPROVAL_PENDING` | Admin approval/revision tests |
| `FX-SR-011` | DB seed | request `PENDING_PHONE_VERIFICATION` | invalid approval state |
| `FX-SR-012` | Audit seed | none | audit creation check |
| `FX-SR-013` | Env | `AWS_ACCESS_KEY_ID=test-access-key`, `AWS_SECRET_ACCESS_KEY=test-secret-key`, `S3_PROOF_BUCKET=ventourkids-private-documents`, `S3_PRESIGNED_URL_TTL_MINUTES=5` | S3 adapter tests use fake credentials only in backend env |
| `FX-SR-014` | Mock S3 | PutObject response with `etag` and optional `versionId`; Presigner response expiring in 5 minutes | S3 storage and presigned URL tests |
| `FX-SR-015` | DB seed | request `REVISION_REQUIRED`, account `REVISION_REQUIRED`, no role assigned | Continue Registration tests |
| `FX-SR-016` | Token | short-lived `revisionToken` scoped to requestId | Revision resubmit endpoint |
| `FX-SR-017` | DB seed | request `FINAL_REJECTED` | terminal state tests |

#### FX-SR-001 — Valid DTO

```json
{
  "fullName": "Nguyễn Văn Minh",
  "email": "minh.nguyen@dienthanh.example.edu.vn",
  "phone": "0987654321",
  "password": "StrongPass@123",
  "schoolName": "Trường Tiểu học Diễn Thành",
  "schoolAddressLine": "Xã Diễn Thành, Nghệ An",
  "schoolPhone": "02383888888",
  "schoolEmail": "contact@dienthanh.example.edu.vn",
  "schoolWebsiteUrl": "https://dienthanh.example.edu.vn",
  "positionTitle": "Phó Hiệu trưởng",
  "department": "Ban giám hiệu",
  "reason": "Đăng kí tài khoản để gửi yêu cầu tổ chức tour trải nghiệm.",
  "agreeToTerms": true
}
```

---

## 4. Test Case Specification

### Props Isolation Boilerplate — Backend

```java
final class SchoolRepresentativeRegistrationFixtures {
    static SubmitRegistrationCommand validCommand() {
        return SubmitRegistrationCommand.builder()
            .fullName("Nguyễn Văn Minh")
            .email("minh.nguyen@dienthanh.example.edu.vn")
            .phone("0987654321")
            .password("StrongPass@123")
            .schoolName("Trường Tiểu học Diễn Thành")
            .schoolAddressLine("Xã Diễn Thành, Nghệ An")
            .schoolPhone("02383888888")
            .schoolEmail("contact@dienthanh.example.edu.vn")
            .positionTitle("Phó Hiệu trưởng")
            .agreeToTerms(true)
            .proofDocument(validProofDocument())
            .build();
    }

    static MockMultipartFile validProofDocument() {
        return new MockMultipartFile(
            "proofDocument",
            "school_authorization.pdf",
            "application/pdf",
            "synthetic pdf content".getBytes(StandardCharsets.UTF_8)
        );
    }
}
```

### Props Isolation Boilerplate — React

```typescript
export const makeValidSchoolRepForm = (
  overrides: Partial<SubmitSchoolRepresentativeRegistrationFormValues> = {}
): SubmitSchoolRepresentativeRegistrationFormValues => ({
  fullName: 'Nguyễn Văn Minh',
  email: 'minh.nguyen@dienthanh.example.edu.vn',
  phone: '0987654321',
  password: 'StrongPass@123',
  schoolName: 'Trường Tiểu học Diễn Thành',
  schoolAddressLine: 'Xã Diễn Thành, Nghệ An',
  schoolPhone: '02383888888',
  schoolEmail: 'contact@dienthanh.example.edu.vn',
  positionTitle: 'Phó Hiệu trưởng',
  proofDocument: new File(['synthetic'], 'school_authorization.pdf', { type: 'application/pdf' }),
  agreeToTerms: true,
  ...overrides,
});
```

### Props Isolation Boilerplate — Flutter

```dart
SubmitSchoolRepresentativeRegistrationInput makeValidInput({
  String? email,
  String? proofDocumentPath,
}) {
  return SubmitSchoolRepresentativeRegistrationInput(
    fullName: 'Nguyễn Văn Minh',
    email: email ?? 'minh.nguyen@dienthanh.example.edu.vn',
    phone: '0987654321',
    password: 'StrongPass@123',
    schoolName: 'Trường Tiểu học Diễn Thành',
    schoolAddressLine: 'Xã Diễn Thành, Nghệ An',
    schoolPhone: '02383888888',
    schoolEmail: 'contact@dienthanh.example.edu.vn',
    positionTitle: 'Phó Hiệu trưởng',
    proofDocumentPath: proofDocumentPath ?? '/tmp/school_authorization.pdf',
    agreeToTerms: true,
  );
}
```

---

### SRR-TC-001 — Submit valid registration creates pending request, no role assigned

**Severity:** `CRITICAL`  
**Feature Under Test:** `SchoolRepresentativeRegistrationService.submitRequest()`  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/SchoolRepresentativeRegistrationServiceTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-001`  
**Oracle Source:** `BR-SR-001`, `BR-SR-002`, `ADR-001`

**Preconditions:**

- No account exists for `minh.nguyen@dienthanh.example.edu.vn`.
- Storage service mock returns `documentId`.
- SMS/OTP service mock is available.

**Test Steps:**

1. Arrange valid command `FX-SR-001`.
2. Call `submitRequest(command)`.
3. Assert response status is `PENDING_PHONE_VERIFICATION`.
4. Assert account status is `PHONE_VERIFICATION_PENDING`.
5. Assert `accounts` contains login/auth data only; no `fullName`, `positionTitle`, or school fields are stored in account.
6. Assert `school_representative_profiles` contains `fullName`, `positionTitle`, contact fields, and account link.
7. Assert `schools` contains school data and status `PENDING_VERIFICATION`.
8. Assert account has no `ROLE_SCHOOL_REPRESENTATIVE`.
9. Assert audit event `SchoolRepresentativeRegistrationSubmitted` created.
10. Assert phone OTP verification sent.

**Expected Result (PASS):**

- One account created with login/auth data only.
- One school representative profile created.
- One pending school created or linked.
- One registration request created.
- No school representative role assigned.
- Response code/status maps to `201 Created`.

**Expected Result (FAIL):**

- Role is assigned immediately.
- Request status skips phone OTP verification.
- No audit log.

**Current Status:** 🔴 Not written

---

### SRR-TC-002 — Required fields are validated

**Severity:** `HIGH`  
**Feature Under Test:** `SubmitSchoolRepresentativeRegistrationRequest` validation / controller  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/SchoolRepresentativeRegistrationControllerTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-002`  
**Oracle Source:** `BR-SR-010`, `EDS §9.2`, `EDS §10`

**Preconditions:**

- Spring MVC test context.
- Mock service should not be called.

**Test Steps:**

1. Send multipart request with empty JSON `{}` and missing proof document.
2. Assert HTTP 400.
3. Assert error code `SRR-400`.
4. Assert details include `fullName`, `email`, `phone`, `password`, `schoolName`, `schoolAddressLine`, `schoolPhone`, `positionTitle`, `agreeToTerms`.
5. Verify service not called.

**Expected Result (PASS):**

- `400 Bad Request`
- Validation details per field.
- No account/request inserted.

**Current Status:** 🔴 Not written

---

### SRR-TC-003 — Duplicate active or pending email/phone returns conflict

**Severity:** `CRITICAL`  
**Feature Under Test:** `SchoolRepresentativeRegistrationService.submitRequest()`  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/SchoolRepresentativeRegistrationServiceTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-003`  
**Oracle Source:** `BR-SR-007`

**Preconditions:**

- Seed active account or pending request for same email or same phone.

**Test Steps:**

1. Arrange existing account `ACTIVE` with same email.
2. Call `submitRequest(validCommandWithSameEmail)`.
3. Arrange existing account `ACTIVE` with same phone.
4. Call `submitRequest(validCommandWithSamePhone)`.
3. Assert `ResourceConflictException` with code `SRR-409`.
4. Assert no new account created.
5. Repeat with existing request `PENDING_ADMIN_APPROVAL` and `REVISION_REQUIRED`.

**Expected Result (PASS):**

- Duplicate returns `SRR-409`.
- Database count unchanged.

**Current Status:** 🔴 Not written

---

### SRR-TC-004 — Invalid proof document rejected

**Severity:** `HIGH`  
**Feature Under Test:** `ProofDocumentValidator.validate()`  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/ProofDocumentValidatorTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-004`  
**Oracle Source:** `BR-SR-008`, `ADR-002`

**Preconditions:**

- Validator configured with allowed MIME types: `application/pdf`, `image/jpeg`, `image/png`.
- Max size = 10MB.

**Test Steps:**

1. Pass `.exe` file with `application/x-msdownload`.
2. Assert `SRR-415`.
3. Pass PDF > 10MB.
4. Assert `SRR-400` or file size specific validation detail.
5. Pass valid PDF.
6. Assert no exception.

**Expected Result (PASS):**

- Only allowed file types and sizes pass.
- Invalid file never reaches `S3ProofDocumentStorageService` and no S3 `PutObject` call is made.

**Current Status:** 🔴 Not written

---

### SRR-TC-010 — Valid proof document is uploaded to private Amazon S3 and DB stores metadata only

**Severity:** `HIGH`  
**Feature Under Test:** `S3ProofDocumentStorageService.storePrivate()`  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/S3ProofDocumentStorageServiceTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-013`  
**Oracle Source:** `BR-SR-008`, `BR-SR-013`, `BR-SR-014`, `ADR-002`

**Preconditions:**

- Fake AWS credentials exist only in backend test environment.
- Mock S3 client is configured.
- Valid `school_authorization.pdf` fixture is available.

**Test Steps:**

1. Call `storePrivate(requestId, validPdf, correlationId)`.
2. Assert S3 `PutObject` called once with configured private bucket.
3. Assert object key matches `school-representative-proof/{requestId}/{documentId}.pdf`.
4. Assert object key does not contain school name, email, phone, or original filename.
5. Assert returned metadata contains `storageProvider=S3`, `bucketName`, `objectKey`, `mimeType`, `sizeBytes`, `checksumSha256`, `etag`.
6. Assert DB/document metadata does not store file bytes.

**Expected Result (PASS):**

- File is stored in S3 private bucket.
- DB stores metadata only.
- Object key is opaque and UUID-based.

**Current Status:** 🔴 Not written

---

### SRR-TC-011 — Admin proof document endpoint returns short-lived Presigned GET URL

**Severity:** `HIGH`  
**Feature Under Test:** `ProofDocumentAccessService.createAdminViewUrl()`  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/ProofDocumentAccessServiceTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-014`  
**Oracle Source:** `BR-SR-008`, `BR-SR-015`, `ADR-002`

**Preconditions:**

- Request has `proofDocumentId` linked to S3 metadata.
- Actor has `ROLE_ADMIN`.
- Presigned URL TTL config is `5 minutes`.

**Test Steps:**

1. Call `createAdminViewUrl(requestId, adminAccountId, correlationId)`.
2. Assert response contains `presignedUrl`, `expiresAt`, `filename`, `mimeType`, `sizeBytes`.
3. Assert `expiresAt` is not more than 5 minutes from generation time.
4. Assert response does not contain `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, session token, bucket policy, or file bytes.
5. Repeat with non-admin actor and assert 403.

**Expected Result (PASS):**

- Only Admin receives a short-lived Presigned GET URL.
- No AWS credential appears in response.

**Current Status:** 🔴 Not written

---

### SRR-TC-005 — Phone OTP verification transitions request to pending admin approval

**Severity:** `CRITICAL`  
**Feature Under Test:** `SchoolRepresentativeRegistrationService.verifyPhoneOtp()`  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/SchoolRepresentativePhoneOtpVerificationTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-005`  
**Oracle Source:** `BR-SR-003`, `ADR-001`

**Preconditions:**

- Account status `PHONE_VERIFICATION_PENDING`.
- Request status `PENDING_PHONE_VERIFICATION`.
- Valid non-expired otpCode exists.

**Test Steps:**

1. Call `verifyPhoneOtp(requestId, phone, validOtpCode)`.
2. Assert account status becomes `ADMIN_APPROVAL_PENDING`.
3. Assert request status becomes `PENDING_ADMIN_APPROVAL`.
4. Assert otpCode consumed.
5. Assert Admin notification event published.
6. Assert role still not assigned.

**Expected Result (PASS):**

- Request awaits Admin approval.
- No role assigned.
- Audit event `SchoolRepresentativePhoneVerified`.

**Current Status:** 🔴 Not written

---

### SRR-TC-006 — Admin approval activates account, school and assigns role atomically

**Severity:** `CRITICAL`  
**Feature Under Test:** `AdminSchoolRepresentativeApprovalService.approve()`  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/AdminSchoolRepresentativeApprovalServiceTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-006`  
**Oracle Source:** `BR-SR-005`, `BR-SR-017`, `ADR-003`, `INV-SR-001`, `INV-SR-009`

**Preconditions:**

- Request status `PENDING_ADMIN_APPROVAL`.
- Account status `ADMIN_APPROVAL_PENDING`.
- `ROLE_SCHOOL_REPRESENTATIVE` exists.
- School status `PENDING_VERIFICATION`.
- Profile exists and links account/school.
- Admin actor exists.

**Test Steps:**

1. Call `approve(requestId, adminId)`.
2. Assert request status `APPROVED`.
3. Assert account status `ACTIVE`.
4. Assert school status `ACTIVE`.
5. Assert profile still links the activated account and active school.
6. Assert account role contains `ROLE_SCHOOL_REPRESENTATIVE`.
7. Assert `reviewedByAccountId = adminId`.
8. Assert `reviewedAt` not null.
9. Assert audit event `SchoolRepresentativeRegistrationApproved`.

**Expected Result (PASS):**

- All state changes committed in one transaction.
- If role assignment fails, request/account are not partially updated.

**Current Status:** 🔴 Not written

---

### SRR-TC-007 — Admin request revision records reason, optionally sends email, and does not assign role

**Severity:** `HIGH`  
**Feature Under Test:** `AdminSchoolRepresentativeApprovalService.requestRevision()`  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/AdminSchoolRepresentativeApprovalServiceTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-007`  
**Oracle Source:** `BR-SR-018`, `BR-SR-019`, `ADR-003`

**Preconditions:**

- Request status `PENDING_ADMIN_APPROVAL`.
- Account status `ADMIN_APPROVAL_PENDING`.
- Revision reason present.
- `sendEmail=true` case uses mocked NotificationService.

**Test Steps:**

1. Call `requestRevision(requestId, adminId, reason, sendEmail=true)`.
2. Assert request status `REVISION_REQUIRED`.
3. Assert account status `REVISION_REQUIRED`.
4. Assert no role assigned.
5. Assert `revisionReason`, `reviewedByAccountId`, `reviewedAt`, `lastRevisionRequestedAt` are stored.
6. Assert `sendRevisionEmail()` called once and `lastRevisionEmailSentAt` is set.
7. Assert audit event `SchoolRepresentativeRegistrationRevisionRequested`.

**Expected Result (PASS):**

- Applicant cannot login to dashboard.
- Applicant may only continue registration through phone OTP + revision token.
- No `ROLE_SCHOOL_REPRESENTATIVE` is assigned.

**Current Status:** 🔴 Not written

---

### SRR-TC-008 — Cannot approve invalid state

**Severity:** `CRITICAL`  
**Feature Under Test:** `AdminSchoolRepresentativeApprovalService.approve()`  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/AdminSchoolRepresentativeApprovalServiceTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-006`  
**Oracle Source:** `INV-SR-001`, `EDS §6.5`

**Preconditions:**

- Request status `PENDING_PHONE_VERIFICATION`, `REVISION_REQUIRED`, or `FINAL_REJECTED`.

**Test Steps:**

1. Call `approve()` for request not in `PENDING_ADMIN_APPROVAL`.
2. Assert exception code `SRR-422`.
3. Assert no account status change.
4. Assert no role assigned.

**Expected Result (PASS):**

- Invalid transition blocked.

**Current Status:** 🔴 Not written

---

### SRR-TC-009 — Wrong or expired phone OTP is rejected

**Severity:** `HIGH`  
**Feature Under Test:** `SchoolRepresentativeRegistrationService.verifyPhoneOtp()`  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/SchoolRepresentativePhoneOtpVerificationTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-005`  
**Oracle Source:** `BR-SR-003`, `BR-SR-011`, `BR-SR-012`, `ADR-001`

**Preconditions:**

- Account status `PHONE_VERIFICATION_PENDING`.
- Request status `PENDING_PHONE_VERIFICATION`.
- OTP record exists but is expired, consumed, or does not match the submitted code.

**Test Steps:**

1. Call `verifyPhoneOtp(requestId, phone, wrongOrExpiredOtpCode)`.
2. Assert response error code is `SRR-410` for expired OTP or `SRR-400` for invalid OTP.
3. Assert request remains `PENDING_PHONE_VERIFICATION`.
4. Assert account remains `PHONE_VERIFICATION_PENDING`.
5. Assert failed attempt counter increases and raw phone OTP code is not logged.

**Expected Result (PASS):**

- No state transition occurs.
- No Admin notification is sent.
- No role is assigned.

**Current Status:** 🔴 Not written

---

### SRR-TC-012 — Registration stores account, profile and school data in separated tables

**Severity:** `CRITICAL`  
**Feature Under Test:** `SchoolRepresentativeRegistrationService.submitRequest()`  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/AccountProfileSchoolSeparationTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-001`  
**Oracle Source:** `BR-SR-016`, `ADR-005`

**Test Steps:**

1. Submit valid registration.
2. Query `accounts` by email.
3. Query `school_representative_profiles` by account id.
4. Query `schools` by profile school id.
5. Assert account contains login/auth fields only.
6. Assert profile contains `fullName`, `positionTitle`, `department`, contact fields.
7. Assert school contains exactly MVP school fields and status `PENDING_VERIFICATION`.

**Expected Result (PASS):**

- No representative profile or school organization fields are stored in `accounts`.
- Profile and school rows are linked correctly.

**Current Status:** 🔴 Not written

---

### SRR-TC-013 — Continue Registration verifies phone OTP and returns revision token

**Severity:** `HIGH`  
**Feature Under Test:** `RegistrationRevisionService.requestRevisionOtp()` and `verifyRevisionOtp()`  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/RegistrationRevisionServiceTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-016`  
**Oracle Source:** `BR-SR-019`, `BR-SR-020`

**Preconditions:**

- Request status `REVISION_REQUIRED`.
- Account status `REVISION_REQUIRED`.
- No school representative role assigned.

**Test Steps:**

1. Call `requestRevisionOtp(phone)`.
2. Assert OTP is sent if revision-required request exists.
3. Call `verifyRevisionOtp(phone, validOtp)`.
4. Assert response contains `revisionToken`, `requestId`, and `expiresAt`.
5. Assert token is scoped to request id and is not a login JWT.

**Expected Result (PASS):**

- Applicant can access only the revision form.
- Applicant still cannot login to the main system.

**Current Status:** 🔴 Not written

---

### SRR-TC-014 — Resubmit revision updates profile, school and proof document, then returns to pending admin approval

**Severity:** `CRITICAL`  
**Feature Under Test:** `RegistrationRevisionService.resubmitRevision()`  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/RegistrationRevisionServiceTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-016`  
**Oracle Source:** `BR-SR-020`, `ADR-005`

**Preconditions:**

- Request status `REVISION_REQUIRED`.
- Valid revision token exists.
- New proof document is valid.

**Test Steps:**

1. Call `resubmitRevision(requestId, revisionToken, correctedPayload, newProofDocument)`.
2. Assert profile fields are updated.
3. Assert school fields are updated while school remains `PENDING_VERIFICATION`.
4. Assert new proof document metadata is linked; old document metadata remains for audit/retention.
5. Assert request status becomes `PENDING_ADMIN_APPROVAL`.
6. Assert account status becomes `ADMIN_APPROVAL_PENDING`.
7. Assert `revisionCount` increments and `lastResubmittedAt` is set.

**Expected Result (PASS):**

- Corrected request is ready for Admin review again.
- No login access and no role assignment happen during resubmission.

**Current Status:** 🔴 Not written

---

### SRR-TC-015 — Final rejected request cannot be continued or resubmitted

**Severity:** `HIGH`  
**Feature Under Test:** `AdminSchoolRepresentativeApprovalService.finalReject()` and `RegistrationRevisionService`  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/FinalRejectStateTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-017`  
**Oracle Source:** `BR-SR-018`, `BR-SR-019`, `INV-SR-005`

**Test Steps:**

1. Final-reject a pending/revision request with reason.
2. Assert request status `FINAL_REJECTED` and account status `FINAL_REJECTED`.
3. Try `requestRevisionOtp(phone)`.
4. Try `resubmitRevision()` with any token.
5. Assert `SRR-422` or `SRR-403` and no DB state changes.

**Expected Result (PASS):**

- Final rejection is terminal.
- Applicant must start a new business process only if policy later allows it.

**Current Status:** 🔴 Not written

---


### SRR-TC-016 — Retention job purges failed onboarding after retention window

**Severity:** `HIGH`  
**Feature Under Test:** `SchoolRepresentativeRegistrationRetentionJob.purgeExpiredFailedOnboardingData()`  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/RegistrationRetentionJobTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-018`  
**Oracle Source:** `BR-SR-021`, `ADR-006`

**Preconditions:**

- Seed `FX-SR-009`: request status `FINAL_REJECTED`, `reviewed_at` older than 180 days.
- Account has never been `ACTIVE`, has no role, no login session, and no business dependency.
- Profile belongs only to the failed request.
- School is `PENDING_VERIFICATION` and orphan.
- Proof document exists in S3 test bucket / LocalStack.

**Test Steps:**

1. Run retention job in execute mode.
2. Assert S3 proof object is deleted or lifecycle delete marker is created.
3. Assert account is anonymized or deleted according to implementation mode.
4. Assert profile is anonymized/deleted.
5. Assert orphan pending school is deleted only when no dependencies exist.
6. Assert audit event `SchoolRepresentativeRegistrationPurged` exists with masked identifiers.

**Expected Result (PASS):**

- No raw phone, email, password hash, proof document bytes, or S3 object remain accessible.
- Audit remains sanitized.
- Job report contains counts for `proofObjectsPurged`, `accountsAnonymized`, `profilesPurged`, `schoolsPurged`.

**Current Status:** 🔴 Not written

---

### SRR-TC-017 — Retention job skips failed onboarding if retention window not reached or dependencies exist

**Severity:** `HIGH`  
**Feature Under Test:** `SchoolRepresentativeRegistrationRetentionJob.purgeExpiredFailedOnboardingData()`  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/RegistrationRetentionJobTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-018`  
**Oracle Source:** `BR-SR-021`, `ADR-006`

**Preconditions:**

- Seed `FX-SR-010`: final rejected request younger than 180 days.
- Seed another final rejected request older than 180 days but school has booking/roster/tour dependency.

**Test Steps:**

1. Run retention job.
2. Assert young rejected request remains unchanged.
3. Assert dependent school is not deleted.
4. Assert S3 object is not deleted before retention window.
5. Assert job report lists skipped records with safe reason codes.

**Expected Result (PASS):**

- Cleanup is conservative and does not break FK/business dependencies.
- No accidental hard delete happens for active or dependent data.

**Current Status:** 🔴 Not written

---

### SRR-TC-018 — School deduplication reuses existing school instead of creating duplicate

**Severity:** `HIGH`  
**Feature Under Test:** `SchoolDeduplicationService.resolveOrCreatePendingSchool()`  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/SchoolDeduplicationServiceTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-019`  
**Oracle Source:** `BR-SR-022`, `ADR-007`

**Preconditions:**

- Seed `FX-SR-012`: one `schools` record with `phone = 0241234567`, `name = Trường Tiểu học Diễn Thành`, `address_line = Xã Diễn Thành, Nghệ An`.
- Seed corresponding `school_dedupe_keys` for `PHONE` and `NAME_ADDRESS`.

**Test Steps:**

1. Submit a new registration with same school phone but slightly different name spacing/case.
2. Assert no new school row is created.
3. Assert new registration request references existing `school_id`.
4. Assert audit event `SchoolDuplicateDetected` is emitted if similarity/candidate detection was used.

**Expected Result (PASS):**

- Database has only one school for the real-world school.
- Request is linked to existing school.

**Current Status:** 🔴 Not written

---

### SRR-TC-019 — Admin merge duplicate pending schools before approval

**Severity:** `HIGH`  
**Feature Under Test:** `SchoolMergeService.mergePendingSchool()` and Admin approval flow  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/SchoolMergeServiceTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-019`  
**Oracle Source:** `BR-SR-022`, `ADR-007`

**Preconditions:**

- Seed `FX-SR-013`: two `PENDING_VERIFICATION` schools suspected duplicate.
- Each school has one pending registration request.
- No booking/roster/tour dependencies exist on source school.

**Test Steps:**

1. Admin selects target school and calls merge before approval.
2. Assert source request/profile references are updated to target school.
3. Assert source school is marked `INACTIVE`/`MERGED_DUPLICATE` or deleted if implementation chooses hard delete for no-dependency pending source.
4. Assert `school_merge_records` row exists.
5. Approve representative request and assert only target school becomes `ACTIVE`.

**Expected Result (PASS):**

- Duplicate schools are consolidated before activation.
- No approved representative points to obsolete source school.

**Current Status:** 🔴 Not written

---

## SECURITY TEST CASES

### SRR-SEC-TC-001 — Non-admin cannot approve, request revision, send revision email, or final reject

**Severity:** `CRITICAL`  
**OWASP:** `A01:2021 — Broken Access Control`  
**CWE:** `CWE-862 — Missing Authorization`  
**Feature Under Test:** `POST /api/v1/admin/school-representative-requests/{id}/approve`  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/AdminApprovalSecurityTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-008`  
**Oracle Source:** `ADR-003`, `EDS §16`

**Preconditions:**

- Request exists in `PENDING_ADMIN_APPROVAL`.
- JWT role is `ROLE_USER` or `ROLE_SCHOOL_REPRESENTATIVE`.

**Test Steps:**

1. Call approve endpoint with non-admin JWT.
2. Assert 403.
3. Assert request remains pending.
4. Assert no role assignment.
5. Repeat for request-revision, revision-email, and final-reject endpoints.

**Expected Result (PASS):**

- `403 Forbidden`.
- No database side effects.

**Current Status:** 🔴 Not written

---

### SRR-SEC-TC-002 — Pending account cannot access School Representative dashboard/API

**Severity:** `CRITICAL`  
**OWASP:** `A01:2021 — Broken Access Control`  
**CWE:** `CWE-863 — Incorrect Authorization`  
**Feature Under Test:** `POST /api/v1/school/bookings` or protected School Representative route  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/PendingAccountAccessSecurityTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-009`  
**Oracle Source:** `BR-SR-002`, `UC-SCH-01 precondition`

**Preconditions:**

- Account exists with status `ADMIN_APPROVAL_PENDING` or `REVISION_REQUIRED`.
- No `ROLE_SCHOOL_REPRESENTATIVE`.

**Test Steps:**

1. Attempt normal login with pending/revision account.
2. Assert login is rejected or token has no school representative role.
3. Call school booking endpoint requiring `ROLE_SCHOOL_REPRESENTATIVE`.
4. Assert 403.
5. Assert response does not expose internal request details.

**Expected Result (PASS):**

- Pending account has no access to school representative functions.

**Current Status:** 🔴 Not written

---

### SRR-SEC-TC-003 — Audit and logs do not contain sensitive values

**Severity:** `HIGH`  
**OWASP:** `A09:2021 — Security Logging and Monitoring Failures`  
**CWE:** `CWE-532 — Insertion of Sensitive Information into Log File`  
**Feature Under Test:** `AuditLogService.append()` and request logging  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/AuditSanitizationTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-010`  
**Oracle Source:** `BR-SR-009`, `ADR-004`

**Preconditions:**

- Valid registration command contains password and proof document.
- Audit logging enabled.

**Test Steps:**

1. Submit registration.
2. Read audit payload for `SchoolRepresentativeRegistrationSubmitted`.
3. Assert payload contains requestId/accountId/email masked or allowed fields only.
4. Assert payload does not contain password.
5. Assert payload does not contain raw OTP.
6. Assert payload does not contain proof document bytes.

**Expected Result (PASS):**

- Sensitive values are not logged.

**Current Status:** 🔴 Not written

---

### SRR-SEC-TC-004 — AWS credentials must never be exposed to clients or logs

**Severity:** `CRITICAL`  
**OWASP:** `A02:2021 — Cryptographic Failures`, `A05:2021 — Security Misconfiguration`  
**CWE:** `CWE-798 — Use of Hard-coded Credentials`  
**Feature Under Test:** API responses, request logging, audit logging  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/AwsCredentialExposureSecurityTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-015`  
**Oracle Source:** `BR-SR-013`, `ADR-002`, `ADR-004`

**Preconditions:**

- Backend env contains fake `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`.
- Admin and guest flows are executed.
- Test log appender captures application logs.

**Test Steps:**

1. Submit registration with valid proof document.
2. Request Admin proof document view URL.
3. Inspect all API responses.
4. Inspect audit payloads and captured logs.
5. Assert AWS access key and secret key do not appear anywhere.

**Expected Result (PASS):**

- Responses/logs/audit do not contain AWS credentials.
- Only `presignedUrl` and `expiresAt` are exposed to Admin.

**Current Status:** 🔴 Not written

---

## INTEGRATION TEST CASES

### SRR-TC-INT-001 — Full flow: submit → verify phone number → admin approve → school active → login with role

**Severity:** `CRITICAL`  
**Feature Under Test:** Full backend flow  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/SchoolRepresentativeRegistrationIntegrationTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-001`, `TC-COND-005`, `TC-COND-006`

**Preconditions:**

- PostgreSQL Testcontainer running.
- SQL tham chiếu đã được áp dụng thủ công.
- Mock S3 storage adapter and mock S3 presigner.
- Mock SMS sender captures phone OTP.
- Admin user seeded.

**Test Steps:**

1. POST `/api/v1/auth/school-representative-requests` with valid multipart.
2. Assert 201 and status `PENDING_PHONE_VERIFICATION`.
3. Extract phone OTP from mock SMS sender.
4. POST `/api/v1/auth/school-representative-requests/phone-verification`.
5. Assert status `PENDING_ADMIN_APPROVAL`.
6. Admin JWT calls POST approve.
7. Assert status `APPROVED`.
8. Assert school status `ACTIVE`.
9. Login with approved email/password.
10. Assert JWT roles contain `ROLE_SCHOOL_REPRESENTATIVE`.

**Expected Result (PASS):**

- Database has account ACTIVE.
- Database has profile linked to account and school.
- Database has school ACTIVE.
- Role assigned once.
- Request approved.
- Audit events exist for submitted, phone number verified, approved, role activated.

**DB Assertion:**

```java
var account = accountRepository.findByEmail("minh.nguyen@dienthanh.example.edu.vn").orElseThrow();
assertThat(account.getStatus()).isEqualTo(AccountStatus.ACTIVE);
assertThat(roleRepository.existsByAccountIdAndRoleCode(account.getId(), "ROLE_SCHOOL_REPRESENTATIVE")).isTrue();
var profile = profileRepository.findByAccountId(account.getId()).orElseThrow();
assertThat(profile.getFullName()).isEqualTo("Nguyễn Văn Minh");
assertThat(profile.getSchool().getStatus()).isEqualTo(SchoolStatus.ACTIVE);
```

**Current Status:** 🔴 Not written

---

### SRR-TC-INT-002 — Non-admin approval returns 403 and DB unchanged

**Severity:** `CRITICAL`  
**Feature Under Test:** Spring Security + DB transaction  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/AdminApprovalSecurityIntegrationTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-008`

**Preconditions:**

- Pending admin approval request exists.
- Non-admin JWT exists.

**Test Steps:**

1. Call approve endpoint with non-admin JWT.
2. Assert 403.
3. Reload request.
4. Assert status still `PENDING_ADMIN_APPROVAL`.
5. Assert no role assigned.

**Expected Result (PASS):**

- Access denied and no side effects.

**Current Status:** 🔴 Not written

---

### SRR-TC-INT-003 — Proof document stored in private S3 and Admin receives Presigned GET URL only

**Severity:** `HIGH`  
**Feature Under Test:** S3 storage integration + proof document API  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/ProofDocumentIntegrationTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-004`, `TC-COND-013`, `TC-COND-014`

**Preconditions:**

- Request submitted with proof document.
- Mock S3 client records `PutObject` and mock S3 presigner records `GetObjectRequest`.
- Admin user and non-admin user seeded.

**Test Steps:**

1. Submit request with PDF proof.
2. Assert S3 `PutObject` called once with configured private bucket and UUID-based object key.
3. Assert DB `document_metadata` stores `storageProvider=S3`, `bucketName`, `objectKey`, `mimeType`, `sizeBytes`, `checksumSha256`, `etag`; no file bytes are stored.
4. Call proof document endpoint as anonymous user and assert 401/403.
5. Call proof document endpoint as `ROLE_SCHOOL_REPRESENTATIVE` and assert 403.
6. Call proof document endpoint as `ROLE_ADMIN`.
7. Assert response contains `presignedUrl` and `expiresAt` within 5 minutes.
8. Assert response does not contain AWS access key, secret key, object bytes, or public permanent URL.

**Expected Result (PASS):**

- Proof document is stored in private S3.
- Only Admin can get a short-lived Presigned GET URL.
- No AWS credential leaks to API responses/logs.

**Current Status:** 🔴 Not written

---

### SRR-TC-INT-004 — Revision flow: request revision → send email → continue registration OTP → resubmit

**Severity:** `CRITICAL`  
**Feature Under Test:** Full backend revision flow  
**Test File:** `backend/src/test/java/com/ventourkids/iam/schoolregistration/SchoolRepresentativeRevisionIntegrationTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-007`, `TC-COND-016`

**Preconditions:**

- Pending admin approval request exists.
- Mock SMS sender and mock email sender are available.
- Admin user seeded.

**Test Steps:**

1. Admin calls `POST /request-revision` with `sendEmail=true`.
2. Assert request/account status `REVISION_REQUIRED` and email was sent.
3. Applicant calls `/revision/otp/request` with phone.
4. Applicant verifies OTP and receives `revisionToken`.
5. Applicant calls `PATCH /{id}/revision` with corrected payload and new proof file.
6. Assert request status `PENDING_ADMIN_APPROVAL` and account status `ADMIN_APPROVAL_PENDING`.
7. Assert profile/school fields reflect corrected data and no role is assigned.

**Expected Result (PASS):**

- User can fix hồ sơ without logging into the main system.
- Request returns to Admin review queue.

**Current Status:** 🔴 Not written

---

## WEB TEST CASES — Vite + React

### SRR-WEB-TC-001 — Registration form validates required fields before submit

**Severity:** `HIGH`  
**Feature Under Test:** `SchoolRepresentativeRegistrationPage`  
**Test File:** `web/src/features/auth/school-representative-registration/__tests__/SchoolRepresentativeRegistrationPage.test.tsx`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-002`  
**Oracle Source:** `EDS §9.2`, `BR-SR-010`

**Preconditions:**

- React Testing Library setup.
- API client mocked.

**Test Steps:**

1. Render registration page.
2. Click submit with empty form.
3. Assert error messages for required fields.
4. Assert API client not called.
5. Fill all valid fields except proof document.
6. Assert proof document error.
7. Attach valid PDF and submit.
8. Assert API client called with `multipart/form-data`.

**Expected Result (PASS):**

- Client-side validation blocks invalid submit.
- Valid submit calls API once.

**Current Status:** 🔴 Not written

---

### SRR-WEB-TC-002 — Admin approves or requests revision from review page

**Severity:** `HIGH`  
**Feature Under Test:** `AdminSchoolRepresentativeRequestsPage`  
**Test File:** `web/src/features/admin/school-representative-requests/__tests__/AdminSchoolRepresentativeRequestsPage.test.tsx`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-011`  
**Oracle Source:** `ADR-003`, `EDS §16`

**Preconditions:**

- Admin JWT context mocked.
- API returns one request `PENDING_ADMIN_APPROVAL`.

**Test Steps:**

1. Render admin requests page.
2. Assert pending request row is displayed.
3. Open detail.
4. Click Approve.
5. Confirm approval dialog.
6. Assert API `approveRequest(id)` called and status becomes `APPROVED`.
7. Re-render pending detail, click Request Revision, fill reason and sendEmail.
8. Assert API `requestRevision(id, reason, sendEmail)` called and status becomes `REVISION_REQUIRED`.

**Expected Result (PASS):**

- Admin UI supports review, approval, request revision, and email trigger.
- Non-admin route guard test should redirect/deny.

**Current Status:** 🔴 Not written

---

### SRR-WEB-TC-003 — API error code maps to Vietnamese user message

**Severity:** `MEDIUM`  
**Feature Under Test:** `schoolRepRegistrationErrorMapper`  
**Test File:** `web/src/features/auth/school-representative-registration/__tests__/errorMapper.test.ts`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-002`, `TC-COND-003`

**Test Steps:**

1. Map `SRR-409`.
2. Assert message: `Email hoặc số điện thoại đã được đăng kí hoặc đang chờ duyệt`.
3. Map `SRR-415`.
4. Assert message: `Định dạng tài liệu không được hỗ trợ`.
5. Map unknown.
6. Assert fallback generic message.

**Expected Result (PASS):**

- User-facing message is clear and non-technical.

**Current Status:** 🔴 Not written

---

### SRR-WEB-TC-004 — Continue Registration page verifies phone OTP and resubmits corrected hồ sơ

**Severity:** `HIGH`  
**Feature Under Test:** `ContinueSchoolRepresentativeRegistrationPage`  
**Test File:** `web/src/features/auth/school-representative-registration/__tests__/ContinueRegistrationPage.test.tsx`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-016`

**Test Steps:**

1. Render Continue Registration page.
2. Enter phone and request OTP.
3. Enter OTP and assert revision form is displayed after `revisionToken` is returned.
4. Update profile/school fields and attach new proof document.
5. Submit revision.
6. Assert API called with revisionToken and multipart data.
7. Assert success message says request is waiting for Admin approval.

**Expected Result (PASS):**

- User fixes registration without main login.
- UI does not store revision token beyond the revision flow scope.

**Current Status:** 🔴 Not written

---


### SRR-WEB-TC-005 — Admin duplicate school review and merge UI

**Severity:** `HIGH`  
**Feature Under Test:** `React Admin School Representative Request Detail`  
**Test File:** `web/src/features/admin/school-representative-requests/SchoolDuplicateReview.test.tsx`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-019`

**Test Steps:**

1. Render request detail with `duplicateReviewRequired = true` and candidate schools.
2. Assert UI displays candidate school name, address, phone, status, and match reason.
3. Admin selects existing target school and confirms merge.
4. Assert UI calls merge/approve API with selected `targetSchoolId`.
5. Assert approve button is disabled until duplicate decision is made.

**Expected Result (PASS):**

- Admin cannot accidentally approve a duplicate school without choosing target school.

**Current Status:** 🔴 Not written

---

## MOBILE TEST CASES — Flutter

### SRR-MOB-TC-001 — Flutter form validates required fields and proof document

**Severity:** `HIGH`  
**Feature Under Test:** `SchoolRepresentativeRegistrationPage`  
**Test File:** `mobile/test/features/auth/school_representative_registration/school_representative_registration_page_test.dart`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-002`

**Preconditions:**

- `flutter_test`.
- Mock repository.
- Fake file picker.

**Test Steps:**

1. Pump page.
2. Tap submit with empty form.
3. Expect required field validators.
4. Fill valid fields but no file.
5. Expect proof document required.
6. Provide fake PDF path.
7. Tap submit.
8. Verify repository `submit()` called once.

**Expected Result (PASS):**

- Invalid form does not call API.
- Valid form triggers submit state.

**Current Status:** 🔴 Not written

---

### SRR-MOB-TC-002 — Flutter maps `SRR-409` API error to readable state

**Severity:** `MEDIUM`  
**Feature Under Test:** `SchoolRepresentativeRegistrationController/ViewModel`  
**Test File:** `mobile/test/features/auth/school_representative_registration/school_representative_registration_controller_test.dart`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-012`

**Preconditions:**

- Mock repository throws `ApiException(code: 'SRR-409')`.

**Test Steps:**

1. Call controller.submit(validInput).
2. Repository throws duplicate email or phone error.
3. Assert state is error.
4. Assert message equals Vietnamese duplicate email or phone message.
5. Assert no success navigation.

**Expected Result (PASS):**

- Flutter state handles backend error code consistently with Web.

**Current Status:** 🔴 Not written

---

### SRR-MOB-TC-003 — Flutter shows upload progress then success status

**Severity:** `MEDIUM`  
**Feature Under Test:** `SchoolRepresentativeRegistrationRepository` + UI state  
**Test File:** `mobile/test/features/auth/school_representative_registration/school_representative_registration_controller_test.dart`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-001`

**Test Steps:**

1. Mock repository emits progress events: 0%, 50%, 100%.
2. Submit valid input.
3. Assert loading/progress state updates.
4. Assert final state contains `PENDING_PHONE_VERIFICATION`.

**Expected Result (PASS):**

- User sees upload progress and final instruction to verify phone number.

**Current Status:** 🔴 Not written

---

### SRR-MOB-TC-004 — Flutter Continue Registration flow verifies OTP and resubmits revision

**Severity:** `HIGH`  
**Feature Under Test:** `ContinueSchoolRepresentativeRegistrationController/ViewModel`  
**Test File:** `mobile/test/features/auth/school_representative_registration/continue_registration_controller_test.dart`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-016`

**Test Steps:**

1. Call controller.requestRevisionOtp(phone).
2. Mock repository returns OTP sent state.
3. Call controller.verifyRevisionOtp(phone, otpCode).
4. Mock repository returns revisionToken.
5. Call controller.resubmitRevision(correctedInput, newProofDocumentPath).
6. Assert final state status `PENDING_ADMIN_APPROVAL`.

**Expected Result (PASS):**

- Flutter supports revision flow without normal login.
- Errors are mapped to readable messages.

**Current Status:** 🔴 Not written

---

## 5. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN commit | 🔵 REFACTOR note |
|-------|-----------|-----------------|-----------------|------------------|
| `SRR-TC-001` | `SchoolRepresentativeRegistrationServiceTest.java` | `[ ]` | `___` | — |
| `SRR-TC-002` | `SchoolRepresentativeRegistrationControllerTest.java` | `[ ]` | `___` | — |
| `SRR-TC-003` | `SchoolRepresentativeRegistrationServiceTest.java` | `[ ]` | `___` | — |
| `SRR-TC-004` | `ProofDocumentValidatorTest.java` | `[ ]` | `___` | — |
| `SRR-TC-010` | `S3ProofDocumentStorageServiceTest.java` | `[ ]` | `___` | — |
| `SRR-TC-011` | `ProofDocumentAccessServiceTest.java` | `[ ]` | `___` | — |
| `SRR-SEC-TC-004` | `AwsCredentialExposureSecurityTest.java` | `[ ]` | `___` | — |
| `SRR-TC-005` | `SchoolRepresentativePhoneOtpVerificationTest.java` | `[ ]` | `___` | — |
| `SRR-TC-009` | `SchoolRepresentativePhoneOtpVerificationTest.java` | `[ ]` | `___` | — |
| `SRR-TC-006` | `AdminSchoolRepresentativeApprovalServiceTest.java` | `[ ]` | `___` | — |
| `SRR-TC-007` | `AdminSchoolRepresentativeApprovalServiceTest.java` | `[ ]` | `___` | — |
| `SRR-TC-008` | `AdminSchoolRepresentativeApprovalServiceTest.java` | `[ ]` | `___` | — |
| `SRR-TC-012` | `AccountProfileSchoolSeparationTest.java` | `[ ]` | `___` | — |
| `SRR-TC-013` | `RegistrationRevisionServiceTest.java` | `[ ]` | `___` | — |
| `SRR-TC-014` | `RegistrationRevisionServiceTest.java` | `[ ]` | `___` | — |
| `SRR-TC-015` | `FinalRejectStateTest.java` | `[ ]` | `___` | — |
| `SRR-SEC-TC-001` | `AdminApprovalSecurityTest.java` | `[ ]` | `___` | — |
| `SRR-SEC-TC-002` | `PendingAccountAccessSecurityTest.java` | `[ ]` | `___` | — |
| `SRR-SEC-TC-003` | `AuditSanitizationTest.java` | `[ ]` | `___` | — |
| `SRR-TC-INT-001` | `SchoolRepresentativeRegistrationIntegrationTest.java` | `[ ]` | `___` | — |
| `SRR-TC-INT-002` | `AdminApprovalSecurityIntegrationTest.java` | `[ ]` | `___` | — |
| `SRR-TC-INT-003` | `ProofDocumentIntegrationTest.java` | `[ ]` | `___` | — |
| `SRR-TC-INT-004` | `SchoolRepresentativeRevisionIntegrationTest.java` | `[ ]` | `___` | — |
| `SRR-TC-INT-005` | `RegistrationRetentionIntegrationTest.java` | `[ ]` | `___` | — |
| `SRR-TC-INT-006` | `SchoolDeduplicationConcurrencyIntegrationTest.java` | `[ ]` | `___` | — |
| `SRR-WEB-TC-001` | `SchoolRepresentativeRegistrationPage.test.tsx` | `[ ]` | `___` | — |
| `SRR-WEB-TC-002` | `AdminSchoolRepresentativeRequestsPage.test.tsx` | `[ ]` | `___` | — |
| `SRR-WEB-TC-003` | `errorMapper.test.ts` | `[ ]` | `___` | — |
| `SRR-WEB-TC-004` | `ContinueRegistrationPage.test.tsx` | `[ ]` | `___` | — |
| `SRR-WEB-TC-005` | `SchoolDuplicateReview.test.tsx` | `[ ]` | `___` | — |
| `SRR-MOB-TC-001` | `school_representative_registration_page_test.dart` | `[ ]` | `___` | — |
| `SRR-MOB-TC-002` | `school_representative_registration_controller_test.dart` | `[ ]` | `___` | — |
| `SRR-MOB-TC-003` | `school_representative_registration_controller_test.dart` | `[ ]` | `___` | — |
| `SRR-MOB-TC-004` | `continue_registration_controller_test.dart` | `[ ]` | `___` | — |

### 5.1 Red Gate Protocol — CASE 2.0 / GATE-2

Before implementation, create throw stubs and verify all tests fail.

#### Backend Red Phase Stubs

```java
@Service
public class SchoolRepresentativeRegistrationServiceImpl
        implements SchoolRepresentativeRegistrationService {

    @Override
    public RegistrationRequestResponse submitRequest(SubmitRegistrationCommand command) {
        throw new UnsupportedOperationException("Not implemented — Red Phase stub");
    }

    @Override
    public RegistrationRequestResponse verifyPhoneOtp(VerifySchoolRepresentativePhoneCommand command) {
        throw new UnsupportedOperationException("Not implemented — Red Phase stub");
    }
}
```

```java
@Service
public class AdminSchoolRepresentativeApprovalServiceImpl
        implements AdminSchoolRepresentativeApprovalService {

    @Override
    public RegistrationRequestDetailResponse approve(ApproveCommand command) {
        throw new UnsupportedOperationException("Not implemented — Red Phase stub");
    }

    @Override
    public RegistrationRequestDetailResponse requestRevision(RequestRevisionCommand command) {
        throw new UnsupportedOperationException("Not implemented — Red Phase stub");
    }

    @Override
    public RegistrationRequestDetailResponse finalReject(FinalRejectCommand command) {
        throw new UnsupportedOperationException("Not implemented — Red Phase stub");
    }
}
```

#### React Red Phase Stub

```typescript
export async function submitSchoolRepresentativeRegistration(): Promise<never> {
  throw new Error('Not implemented — Red Phase stub');
}
```

#### Flutter Red Phase Stub

```dart
class SchoolRepresentativeRegistrationRepositoryImpl
    implements SchoolRepresentativeRegistrationRepository {
  @override
  Future<RegistrationResponse> submit(input) {
    throw UnimplementedError('Not implemented — Red Phase stub');
  }
}
```

### 5.2 Red Gate Verification

| TC ID | Stub Result | Expected | Actual | Root Cause if PASS |
|-------|-------------|----------|--------|--------------------|
| `SRR-TC-001` | throw | 🔴 FAIL | ☐ FAIL ☐ PASS | ☐ Tautology ☐ Shared state ☐ Hallucinated import |
| `SRR-TC-002` | throw/no service | 🔴 FAIL | ☐ FAIL ☐ PASS | ☐ Controller not wired ☐ Weak assert |
| `SRR-TC-006` | throw | 🔴 FAIL | ☐ FAIL ☐ PASS | ☐ Mocked implementation too much |
| `SRR-SEC-TC-001` | security deny | 🔴 FAIL until security implemented | ☐ FAIL ☐ PASS | ☐ Test not hitting secured endpoint |
| `SRR-WEB-TC-001` | throw API/client | 🔴 FAIL | ☐ FAIL ☐ PASS | ☐ No submit assertion |
| `SRR-MOB-TC-001` | throw repository | 🔴 FAIL | ☐ FAIL ☐ PASS | ☐ No state assertion |

**Red Gate Evidence**

- Stub commit hash: `___`
- Backend log: `backend/build/reports/tests/red-gate.log`
- Web log: `web/test-results/red-gate.log`
- Mobile log: `mobile/test-results/red-gate.log`
- All FAIL? `[ ] Yes`

### 5.3 Commands

```bash
# Backend
cd backend
./mvnw test

# Backend integration
./mvnw -Dtest=*IntegrationTest test

# Web
cd web
npm test -- --run

# Mobile
cd mobile
flutter test
```

---

## 6. Entry / Exit Criteria

### Entry Criteria

- [ ] `VK-IAM-EDS-001` reviewed by Tech Lead.
- [ ] ADR-001 → ADR-007 accepted.
- [ ] API contract agreed by backend, web, mobile members.
- [ ] DB migration approved.
- [ ] Test fixtures prepared using synthetic data.
- [ ] Mock S3 storage adapter, mock S3 presigner, and mock SMS adapter available.

### Exit Criteria — Backend

- [ ] `./mvnw test` passes.
- [ ] Integration tests with Testcontainers pass.
- [ ] Test coverage ≥ 80% for new backend package.
- [ ] No immediate role assignment during public registration.
- [ ] Admin approval, request-revision, revision-email, and final-reject endpoints protected by `ROLE_ADMIN`.
- [ ] Audit log exists for submit, verify phone number, approve, request-revision, revision email, resubmit revision, final reject.
- [ ] Sensitive fields and AWS credentials not in logs/API responses.
- [ ] Proof document stored in S3 private bucket with metadata only in DB.
- [ ] Account/profile/school data stored in separate tables according to EDS §5.2.
- [ ] Continue Registration revision flow covered; pending/revision accounts cannot login.
- [ ] Admin proof document endpoint returns Presigned GET URL with TTL ≤ configured value.
- [ ] Retention cleanup/anonymization job tested with eligible, ineligible, and dependency-protected records.
- [ ] School deduplication and Admin merge tests prevent duplicate active school records.

### Exit Criteria — Web

- [ ] `npm test -- --run` passes.
- [ ] Registration form validates required fields.
- [ ] Admin list/detail/approve/request-revision/final-reject UI covered.
- [ ] Error mapper covers all `SRR-*` codes.
- [ ] Route guard denies non-admin admin pages.

### Exit Criteria — Mobile

- [ ] `flutter test` passes.
- [ ] Registration form validation covered.
- [ ] Multipart upload repository covered with mock.
- [ ] Error mapping consistent with Web.

### Exit Criteria bổ sung — CASE 2.0

- [ ] Red Gate: tests fail with stubs before implementation.
- [ ] No shared mutable state in tests.
- [ ] Every expected value has Oracle Source.
- [ ] No hallucinated imports/contracts.
- [ ] No skipped tests without tracked reason.

### Suspension Criteria

- Storage service contract not ready.
- Phone OTP verification module not ready.
- Security role constants not finalized.
- DB schema conflict with existing account/role tables.
- DPO blocks proof document handling.

---

## 7. Rollback Plan

```bash
# Backend: revert implementation files
git checkout -- backend/src/main/java/com/ventourkids/iam/schoolregistration
git checkout -- backend/src/test/java/com/ventourkids/iam/schoolregistration

# Web
git checkout -- web/src/features/auth/school-representative-registration
git checkout -- web/src/features/admin/school-representative-requests

# Mobile
git checkout -- mobile/lib/features/auth/school_representative_registration
git checkout -- mobile/test/features/auth/school_representative_registration
```

### Database Rollback Notes

- Do not delete PII/audit records directly.
- If migration must be reverted in development:

```bash
cd backend
psql -f database/sql-reference/<file>.sql
```

- In staging/production, prefer feature flag disable:

```bash
FEATURE_SCHOOL_REP_REGISTRATION=false
FEATURE_SCHOOL_REP_APPROVAL=false
```

### Runtime Rollback

```bash
kubectl rollout undo deployment/ventourkids-api
kubectl rollout undo deployment/ventourkids-web
kubectl rollout status deployment/ventourkids-api
```

---

## 8. CASE 2.0 Anti-Pattern Detection (AI-Assisted TCs)

| AP-ID | Anti-Pattern | Dấu hiệu trong TDD spec | Check | Gate chặn |
|-------|--------------|--------------------------|-------|-----------|
| AP-AI-001 | Unconstrained Generation | TC không reference BR/ADR/EDS | `[ ]` | G-0 |
| AP-AI-002 | Green-from-Birth | Test pass with throw stub | `[ ]` | G-2 |
| AP-AI-003 | Implicit Decision | Test assumes architecture not in ADR | `[ ]` | G-1 |
| AP-AI-004 | Layer Violation | Controller tests expect business logic inside controller | `[ ]` | G-4 |
| AP-AI-005 | Hallucinated Contract | Test imports non-existing DTO/service names | `[ ]` | G-3 |
| AP-AI-006 | Weak Oracle | Expected result says “success” without exact status/code/db assertion | `[ ]` | G-2 |
| AP-AI-007 | PII Test Data | Test uses real email/phone/document | `[ ]` | G-0 |

**Kết quả review**

- [ ] Không phát hiện anti-pattern nào → TDD spec approved.
- [ ] Có AP → ghi bên dưới và fix trước implement.

| AP detected | TC ID | Mô tả | Fix action | Fixed? |
|-------------|-------|-------|------------|--------|
| `AP-AI-___` | `___` | `___` | `___` | ☐ |

---

## Appendix A — Suggested Test File Tree

```text
backend/src/test/java/com/ventourkids/iam/schoolregistration/
├── SchoolRepresentativeRegistrationServiceTest.java
├── SchoolRepresentativeRegistrationControllerTest.java
├── SchoolRepresentativePhoneOtpVerificationTest.java
├── AdminSchoolRepresentativeApprovalServiceTest.java
├── AdminApprovalSecurityTest.java
├── PendingAccountAccessSecurityTest.java
├── AuditSanitizationTest.java
├── S3ProofDocumentStorageServiceTest.java
├── ProofDocumentAccessServiceTest.java
├── AwsCredentialExposureSecurityTest.java
├── SchoolRepresentativeRegistrationIntegrationTest.java
├── AdminApprovalSecurityIntegrationTest.java
└── ProofDocumentIntegrationTest.java

web/src/features/auth/school-representative-registration/__tests__/
├── SchoolRepresentativeRegistrationPage.test.tsx
└── errorMapper.test.ts

web/src/features/admin/school-representative-requests/__tests__/
└── AdminSchoolRepresentativeRequestsPage.test.tsx

mobile/test/features/auth/school_representative_registration/
├── school_representative_registration_page_test.dart
└── school_representative_registration_controller_test.dart
```

## Appendix B — Error Code Mapping for Web/Mobile

| Code | Vietnamese Message |
|------|--------------------|
| `SRR-400` | Dữ liệu đăng kí không hợp lệ. Vui lòng kiểm tra lại thông tin. |
| `SRR-409` | Email hoặc số điện thoại đã được đăng kí hoặc đang chờ duyệt. |
| `SRR-410` | Mã OTP điện thoại đã hết hạn. Vui lòng yêu cầu gửi lại mã OTP điện thoại. |
| `SRR-415` | Định dạng tài liệu không được hỗ trợ. Vui lòng dùng PDF, JPG hoặc PNG. |
| `SRR-422` | Trạng thái xử lý không hợp lệ. Vui lòng tải lại trang. |
| `SRR-429` | Bạn đã gửi quá nhiều yêu cầu. Vui lòng thử lại sau. |
| `SRR-500` | Hệ thống đang gặp sự cố. Vui lòng thử lại sau. |
| `SRR-502` | Không thể lưu hoặc truy cập tài liệu minh chứng. Vui lòng thử lại sau. |
