# TEST-DRIVEN DEVELOPMENT SPECIFICATION
# Mẫu Đặc tả Kiểm thử Hướng Phát triển

**Document ID:** `VTK-IAM-TDD-003`  
**Version:** `1.1`  
**Date:** `2026-07-29`  
**Status:** `Reconciled to code`  

> **✅ Đối chiếu code (2026-07-29):** khớp `AccountAdminController` (`/api/v1/admin/accounts`, `hasAuthority('ACCOUNT_MANAGE')`): list · `PATCH /{id}/role` (1 role trong `AccountRole`) · `POST /{id}/lock` · `/unlock` · **`POST /staff`** (bổ sung). Xem `KTBMS-IAM-EDS-003` v1.1.
**Standard:** `ISO/IEC/IEEE 29119-3:2021`  
**Author:** `Codex — Technical Writer`  
**Reviewed by:** `[ ] Tech Lead — Pending`  
**DPO Sign-off:** `[ ] Pending`  
**Approved by:** `[ ] Pending`  
**Classification:** `Internal — PII`

**References:**

- `02-Requirement/Report3_Software_Requirement_Specification.docx.md` — UC-ADM-01, UC-ADM-05
- `03-Design/Report4_Software_Design_Document.md` — Authentication and Account Management
- `04-Implement/admin/KTBMS-IAM-EDS-003_admin_account_role_management.md`
- `05-Development/ventourkid-api` — Spring Boot/JPA implementation

> Quy ước TDD: viết test trước, xác nhận RED với implementation stub hoặc behavior chưa có, sau đó implement để GREEN và refactor. Test data phải dùng dữ liệu giả, không dùng PII thật.

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-06-29 | Codex — Technical Writer | Khởi tạo TDD spec cho Admin Account & Role Management |

---

## 1. Thông tin Module

| Field | Value |
|-------|-------|
| **Feature / Gap ID** | `UC-ADM-01`, `UC-ADM-05` |
| **Module** | `Identity & Access Management — Admin Account & Role Management` |
| **Spec gốc** | `VTK-IAM-EDS-003` |
| **Priority** | 🔴 P0 |
| **Sprint** | `S1 (2026-06-29 -> 2026-07-12)` |
| **Milestone** | `M3 Alpha` |
| **Data Classification** | `PII` |
| **Compliance Scope** | `Internal security policy; privacy/accountability controls` |
| **Upstream Dependencies** | `Authentication`, `Spring Security`, `RolePermissionService`, `RefreshTokenService` |
| **Downstream Consumers** | `Admin Web Dashboard`, `Audit/Monitoring` |

### 1.1 AI Generation Context (CASE 2.0)

| Field | Value |
|-------|-------|
| **AI Assisted?** | `Yes` |
| **Constraint Source** | `VTK-IAM-EDS-003 §17` |
| **Constraints Injected** | `ACCOUNT_MANAGE guard`, `no hard delete`, `revoke session on lock`, `account_roles source of truth`, `AccountRole enum only` |
| **Model** | `Codex` |
| **Trust Level** | `T2 -> T3 pending Red Gate` |

---

## 2. Logic Issues Resolved

| # | Spec gốc (sai / thiếu) | Thực tế (schema / policy / codebase) | Fix áp dụng trong test |
|---|------------------------|--------------------------------------|------------------------|
| L1 | Template cũ dùng TypeScript/Prisma service | Codebase hiện tại dùng Java Spring Boot, Spring Data JPA, PostgreSQL | Test dùng JUnit 5, Mockito, MockMvc/Spring Security Test |
| L2 | Tài liệu cũ xem role assignment như service độc lập | Code có `AccountManagementService`, `AccountAdminController`, `AccountRole`, `RoleRepository`, `account_roles` | Test tập trung vào service/controller hiện có |
| L3 | Có cả `accounts.role` và `account_roles`, dễ lệch dữ liệu | SQL tham chiếu `V11` ghi `account_roles` là canonical RBAC system; `accounts.role` là denormalized quick lookup | Test role change phải assert cả hai nguồn |
| L4 | Lock account có thể chỉ đổi status | Codebase có `RefreshTokenService` và `AccountStatusFilter` | Test lock phải verify refresh session bị revoke |
| L5 | UI `/management/roles` đang là placeholder | Backend API base đã có `/api/v1/admin/accounts` | TDD ưu tiên backend; frontend test chỉ bổ sung khi màn hình thật được implement |

---

## 3. Test Design Specification (TDS)

### TDS-01 — Scope / Phạm vi

```text
Admin Account & Role Management bao gồm:
├── Service unit tests
│   └── AccountManagementService
├── Web/security tests
│   └── AccountAdminController + Spring Security authority ACCOUNT_MANAGE
├── Persistence/integration tests
│   └── AccountRepository, RoleRepository, account_roles consistency
└── Frontend consumer tests
    └── Deferred until /management/roles is no longer placeholder
```

### TDS-02 — Test Basis / Cơ sở Kiểm thử

| Source | Items Derived |
|--------|---------------|
| `SRS UC-ADM-01` | Admin quản lý role và permission |
| `SRS UC-ADM-05` | Admin quản lý account |
| `VTK-IAM-EDS-003 ADR-IAM-003` | Guard bằng authority `ACCOUNT_MANAGE` |
| `VTK-IAM-EDS-003 ADR-IAM-004` | Account status state machine, không hard delete |
| `VTK-IAM-EDS-003 ADR-IAM-005` | Lock account revoke refresh sessions |
| `VTK-IAM-EDS-003 ADR-IAM-006` | `account_roles` là source of truth |
| `AccountRole.java` | Role enum hợp lệ |
| `AccountStatus.java` | Status enum hợp lệ |

### TDS-03 — Test Conditions and Coverage Items

| Condition ID | Test Condition | Coverage Item | Test Cases |
|--------------|----------------|---------------|------------|
| TC-COND-001 | Admin có `ACCOUNT_MANAGE` xem được danh sách account phân trang | `GET /api/v1/admin/accounts`, `listAccounts` | `IAM-ADM-TC-001` |
| TC-COND-002 | User thiếu `ACCOUNT_MANAGE` bị chặn | `SecurityConfig`, `AccountAdminController` | `IAM-ADM-TC-002` |
| TC-COND-003 | Lock account ACTIVE đổi sang LOCKED và revoke refresh sessions | `lockAccount` | `IAM-ADM-TC-003` |
| TC-COND-004 | Không lock/unlock/change role account ANONYMIZED | `AccountManagementService` guard | `IAM-ADM-TC-004` |
| TC-COND-005 | Unlock account LOCKED đổi sang ACTIVE | `unlockAccount` | `IAM-ADM-TC-005` |
| TC-COND-006 | Change role cập nhật `account_roles` và `accounts.role` | `changeRole`, `RoleRepository` | `IAM-ADM-TC-006` |
| TC-COND-007 | Role không hợp lệ bị reject | DTO validation / enum binding | `IAM-ADM-TC-007` |
| TC-COND-008 | Không tìm thấy account trả 404/domain exception | `AccountRepository.findById` | `IAM-ADM-TC-008` |
| TC-COND-009 | Reason lock/unlock bắt buộc và tối đa 500 ký tự | `AccountStatusChangeRequest` | `IAM-ADM-TC-009` |

### TDS-04 — Test Techniques / Kỹ thuật Kiểm thử

| Technique | Applied To | Rationale |
|-----------|------------|-----------|
| Equivalence Partitioning | Valid/invalid role, valid/invalid status | Giảm số case nhưng vẫn bao phủ domain |
| Boundary Value Analysis | `reason` length 0, 1, 500, 501 | DTO validation |
| State Transition Testing | `ACTIVE <-> LOCKED`, terminal `ANONYMIZED` | Status management |
| Access Control Testing | 401/403/200 theo JWT authority | Security-critical |
| Error Guessing | Self-lock, stale role, missing role seed | Rủi ro vận hành thường gặp |

### TDS-05 — Test Data Requirements

| Fixture ID | Type | Value / Logic | Mục đích |
|------------|------|---------------|---------|
| `FX-ADM-001` | Account entity | `{id: account-001, phone: "+84900000001", email: "parent@example.test", role: PARENT, status: ACTIVE}` | Happy path lock/change role |
| `FX-ADM-002` | Account entity | `{id: account-002, role: PARENT, status: LOCKED}` | Unlock path |
| `FX-ADM-003` | Account entity | `{id: account-003, role: PARENT, status: ANONYMIZED}` | Terminal status reject |
| `FX-ADM-004` | Role seed | `ADMIN`, `PARENT`, `TEACHER`, `SCHOOL_REPRESENTATIVE` | RoleRepository lookup |
| `FX-ADM-005` | JWT | `{sub: admin-001, authorities: ["ACCOUNT_MANAGE"]}` | Authorized request |
| `FX-ADM-006` | JWT | `{sub: teacher-001, authorities: ["PROFILE_READ"]}` | Forbidden request |

---

## 4. Test Case Specification

### Props Isolation Boilerplate (CASE 2.0)

```java
private Account makeAccount(AccountStatus status, AccountRole role) {
    Account account = new Account();
    account.setId(UUID.randomUUID());
    account.setPhoneNumber("+84900000001");
    account.setEmail("synthetic@example.test");
    account.setFullName("Synthetic User");
    account.setStatus(status);
    account.setRole(role);
    return account;
}

private Role makeRole(String code) {
    Role role = new Role();
    role.setId(UUID.randomUUID());
    role.setCode(code);
    role.setName(code);
    role.setSystemRole(true);
    return role;
}
```

---

### IAM-ADM-TC-001 — List Accounts With Pagination

**Severity:** `HIGH`  
**Feature Under Test:** `AccountManagementService.listAccounts()` / `GET /api/v1/admin/accounts`  
**Test File:** `05-Development/ventourkid-api/src/test/java/com/ventourkids/management/account/service/AccountManagementServiceTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-001`  
**Oracle Source:** `UC-ADM-05`, `VTK-IAM-EDS-003 §9`

**Preconditions:**

- `FX-ADM-001` and additional synthetic accounts exist.
- Pageable request is `page=0,size=20`.

**Test Steps:**

1. Arrange repository to return a page of accounts.
2. Call `listAccounts(keyword, status, role, pageable)`.
3. Assert response page size and mapped `AccountResponse` fields.

**Expected Result (PASS):**

- Returns paginated account responses.
- PII fields are limited to response contract; password hash is never returned.

**Expected Result (FAIL):**

- Raw entity/password hash leaks, pagination ignored, or filter ignored.

**Current Status:** 🔴 Not written / verify existing coverage

---

### IAM-ADM-TC-002 — Missing ACCOUNT_MANAGE Is Forbidden

**Severity:** `CRITICAL`  
**OWASP:** `A01:2021 — Broken Access Control`  
**CWE:** `CWE-285 — Improper Authorization`  
**Feature Under Test:** `AccountAdminController` security guard  
**Test File:** `05-Development/ventourkid-api/src/test/java/com/ventourkids/management/account/controller/AccountAdminControllerTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-002`  
**Oracle Source:** `ADR-IAM-003`

**Preconditions:**

- Mock user is authenticated but has no `ACCOUNT_MANAGE`.

**Test Steps:**

1. Execute `GET /api/v1/admin/accounts`.
2. Use Spring Security Test with authority `PROFILE_READ`.
3. Assert HTTP status.

**Expected Result (PASS):**

- Response is `403 Forbidden`.
- `AccountManagementService` is not invoked.

**Expected Result (FAIL):**

- Response is `200 OK` or service is called.

**Current Status:** 🔴 Not written

---

### IAM-ADM-TC-003 — Lock Active Account Revokes Refresh Sessions

**Severity:** `CRITICAL`  
**Feature Under Test:** `AccountManagementService.lockAccount()`  
**Test File:** `05-Development/ventourkid-api/src/test/java/com/ventourkids/management/account/service/AccountManagementServiceTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-003`  
**Oracle Source:** `ADR-IAM-005`, `BR-IAM-ACCT-003`

**Preconditions:**

- `FX-ADM-001` account exists with `status=ACTIVE`.
- `RefreshTokenService` is mocked.

**Test Steps:**

1. Arrange `AccountRepository.findById(accountId)` to return active account.
2. Call `lockAccount(accountId, adminId, "Suspicious activity")`.
3. Verify account status becomes `LOCKED`.
4. Verify `RefreshTokenService` revoke/invalidate method is called once for `accountId`.
5. Verify repository save is called.

**Expected Result (PASS):**

- Status is `LOCKED`.
- Active refresh sessions are revoked.
- Response contains `status=LOCKED`.

**Expected Result (FAIL):**

- Status changes but sessions remain active.

**Current Status:** 🔴 Not written / verify existing coverage

---

### IAM-ADM-TC-004 — Reject Admin Action On ANONYMIZED Account

**Severity:** `HIGH`  
**Feature Under Test:** `lockAccount`, `unlockAccount`, `changeRole`  
**Test File:** `05-Development/ventourkid-api/src/test/java/com/ventourkids/management/account/service/AccountManagementServiceTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-004`  
**Oracle Source:** `ADR-IAM-004`

**Preconditions:**

- `FX-ADM-003` exists with `status=ANONYMIZED`.

**Test Steps:**

1. Call lock/unlock/change role on anonymized account.
2. Assert domain exception or HTTP conflict mapping.
3. Verify repository save is never called.
4. Verify refresh sessions are not modified.

**Expected Result (PASS):**

- Operation fails with `IAM_ACCOUNT_ANONYMIZED` / `409 Conflict`.
- Account remains unchanged.

**Expected Result (FAIL):**

- Anonymized account becomes active/locked or role is changed.

**Current Status:** 🔴 Not written

---

### IAM-ADM-TC-005 — Unlock Locked Account

**Severity:** `HIGH`  
**Feature Under Test:** `AccountManagementService.unlockAccount()`  
**Test File:** `05-Development/ventourkid-api/src/test/java/com/ventourkids/management/account/service/AccountManagementServiceTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-005`  
**Oracle Source:** `ADR-IAM-004`

**Preconditions:**

- `FX-ADM-002` exists with `status=LOCKED`.

**Test Steps:**

1. Arrange repository to return locked account.
2. Call `unlockAccount(accountId, adminId, "Issue resolved")`.
3. Assert status becomes `ACTIVE`.
4. Verify repository save is called once.

**Expected Result (PASS):**

- Response contains `status=ACTIVE`.

**Expected Result (FAIL):**

- Unlock leaves status unchanged or allows unlock from terminal statuses.

**Current Status:** 🔴 Not written / verify existing coverage

---

### IAM-ADM-TC-006 — Change Role Updates Canonical Role Relation

**Severity:** `CRITICAL`  
**Feature Under Test:** `AccountManagementService.changeRole()`  
**Test File:** `05-Development/ventourkid-api/src/test/java/com/ventourkids/management/account/service/AccountManagementServiceTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-006`  
**Oracle Source:** `ADR-IAM-006` (accounts.role DEPRECATED)

**Preconditions:**

- `FX-ADM-001` account has role `PARENT`.
- `FX-ADM-004` role seed contains `TEACHER`.

**Test Steps:**

1. Arrange account repository returns account `PARENT`.
2. Arrange role repository returns role `TEACHER`.
3. Call `changeRole(accountId, adminId, AccountRole.TEACHER)`.
4. Assert `account_roles` relation contains `TEACHER` and no stale `PARENT`.

**Expected Result (PASS):**

- Canonical role relation `account_roles` is successfully updated.

**Expected Result (FAIL):**

- Role is not updated or `account_roles` remains unchanged.

**Current Status:** 🔴 Not written

---

### IAM-ADM-TC-007 — Reject Invalid Role Code

**Severity:** `HIGH`  
**OWASP:** `A04:2021 — Insecure Design`  
**CWE:** `CWE-20 — Improper Input Validation`  
**Feature Under Test:** role DTO binding / `RoleRepository.findByCode()`  
**Test File:** `05-Development/ventourkid-api/src/test/java/com/ventourkids/management/account/controller/AccountAdminControllerTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-007`  
**Oracle Source:** `BR-IAM-ROLE-001`

**Preconditions:**

- Admin JWT has `ACCOUNT_MANAGE`.

**Test Steps:**

1. Execute `PATCH /api/v1/admin/accounts/{id}/role` with `{"role":"ROOT"}`.
2. Assert response status and error body.
3. Verify service/repository does not persist role change.

**Expected Result (PASS):**

- Response is `400 Bad Request` with `IAM_ROLE_INVALID`.

**Expected Result (FAIL):**

- Unknown role is accepted or produces 500.

**Current Status:** 🔴 Not written

---

### IAM-ADM-TC-008 — Account Not Found

**Severity:** `MEDIUM`  
**Feature Under Test:** service not-found handling  
**Test File:** `05-Development/ventourkid-api/src/test/java/com/ventourkids/management/account/service/AccountManagementServiceTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-008`  
**Oracle Source:** `VTK-IAM-EDS-003 §10`

**Preconditions:**

- `AccountRepository.findById` returns empty.

**Test Steps:**

1. Call `lockAccount(missingId, adminId, reason)`.
2. Assert not-found exception maps to `AUTH_ACCOUNT_NOT_FOUND`.
3. Verify no save/revoke call.

**Expected Result (PASS):**

- 404/domain not found.

**Expected Result (FAIL):**

- Null pointer, 500, or unintended side effect.

**Current Status:** 🔴 Not written

---

### IAM-ADM-TC-009 — Reason Validation

**Severity:** `MEDIUM`  
**Feature Under Test:** `AccountStatusChangeRequest`  
**Test File:** `05-Development/ventourkid-api/src/test/java/com/ventourkids/management/account/controller/AccountAdminControllerTest.java`  
**TDD Phase:** 🔴 RED  
**Condition Ref:** `TC-COND-009`  
**Oracle Source:** `AccountStatusChangeRequest.java`

**Preconditions:**

- Admin JWT has `ACCOUNT_MANAGE`.

**Test Steps:**

1. Submit lock request with blank reason.
2. Submit lock request with 501-character reason.
3. Submit lock request with 500-character reason.

**Expected Result (PASS):**

- Blank reason returns 400.
- 501-character reason returns 400.
- 500-character reason reaches service.

**Expected Result (FAIL):**

- Blank/oversized reason accepted, or valid boundary rejected.

**Current Status:** 🔴 Not written

---

## 5. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN (commit) | 🔵 REFACTOR note |
|-------|-----------|------------------|-------------------|------------------|
| `IAM-ADM-TC-001` | `AccountManagementServiceTest.java` | `[ ]` | `___` | `___` |
| `IAM-ADM-TC-002` | `AccountAdminControllerTest.java` | `[ ]` | `___` | `___` |
| `IAM-ADM-TC-003` | `AccountManagementServiceTest.java` | `[ ]` | `___` | `___` |
| `IAM-ADM-TC-004` | `AccountManagementServiceTest.java` | `[ ]` | `___` | `___` |
| `IAM-ADM-TC-005` | `AccountManagementServiceTest.java` | `[ ]` | `___` | `___` |
| `IAM-ADM-TC-006` | `AccountManagementServiceTest.java` | `[ ]` | `___` | `___` |
| `IAM-ADM-TC-007` | `AccountAdminControllerTest.java` | `[ ]` | `___` | `___` |
| `IAM-ADM-TC-008` | `AccountManagementServiceTest.java` | `[ ]` | `___` | `___` |
| `IAM-ADM-TC-009` | `AccountAdminControllerTest.java` | `[ ]` | `___` | `___` |

### 5.1 Red Gate Protocol (CASE 2.0 — GATE-2)

**Stub cho Red Phase:**

```java
public AccountResponse changeRole(UUID accountId, UUID adminId, AccountRole role) {
    throw new UnsupportedOperationException("Not implemented — Red Phase stub");
}
```

**Red Gate Verification:**

| TC ID | Stub Result | Expected | Actual | Root Cause nếu PASS bất thường |
|-------|-------------|----------|--------|--------------------------------|
| `IAM-ADM-TC-003` | throw/not implemented | 🔴 FAIL | ☐ FAIL ☐ PASS | ☐ Tautology ☐ Mock sai ☐ Assertion thiếu |
| `IAM-ADM-TC-006` | throw/not implemented | 🔴 FAIL | ☐ FAIL ☐ PASS | ☐ Tautology ☐ Mock sai ☐ Assertion thiếu |
| `IAM-ADM-TC-002` | remove authority | 🔴 FAIL/403 expected by scenario | ☐ FAIL ☐ PASS | ☐ Security chain bypassed |

**Red Gate Evidence:**

- Stub commit hash: `___`
- Tất cả FAIL đúng kỳ vọng? ☐ Yes
- Log file: `06-Testing/evidence/admin-account-role-red-gate.log`

---

## 6. Entry / Exit Criteria

### Entry Criteria

- [ ] `VTK-IAM-EDS-003` được review.
- [ ] Sub-path thực tế trong `AccountAdminController` được xác nhận.
- [ ] Role seed trong SQL tham chiếu thủ công có đủ code trùng `AccountRole`.
- [ ] Test fixtures không dùng PII thật.

### Exit Criteria

- [ ] `.\mvnw.cmd test -Dtest=AccountManagementServiceTest` xanh.
- [ ] Controller/security tests cho `/api/v1/admin/accounts/**` xanh.
- [ ] Coverage cho service branch lock/unlock/change role >= 80%.
- [ ] Không có hard delete account trong implementation.
- [ ] Không có `passwordHash` trong `AccountResponse`.
- [ ] Role consistency SQL không trả dòng lệch sau integration test.

### Suspension Criteria

- Sub-path API hiện hữu khác với EDS và chưa được Tech Lead quyết định.
- Role-permission seed thiếu `ACCOUNT_MANAGE`.
- Không xác định được method revoke refresh session chuẩn trong `RefreshTokenService`.

---

## 7. Rollback Plan

```bash
cd 05-Development/ventourkid-api

# Revert implementation files if feature fails before release
git checkout -- src/main/java/com/ventourkids/management/account
git checkout -- src/test/java/com/ventourkids/management/account

# Verify previous test suite
.\mvnw.cmd test
```

Nếu đã deploy và phát hiện role inconsistency:

```sql
SELECT a.id, a.role, r.code
FROM accounts a
LEFT JOIN account_roles ar ON ar.account_id = a.id
LEFT JOIN roles r ON r.id = ar.role_id
WHERE a.role <> r.code;
```

---

## 8. CASE 2.0 Anti-Pattern Detection (AI-Assisted TCs)

| AP-ID | Anti-Pattern | Dấu hiệu trong TDD spec | Check | Gate chặn |
|-------|--------------|--------------------------|-------|-----------|
| AP-AI-001 | Unconstrained Generation | TC không reference ADR/TDS | ☐ | G-0 |
| AP-AI-002 | Green-from-Birth | Test pass với stub throw | ☐ | G-2 |
| AP-AI-003 | Implicit Decision | Test tự bịa endpoint/sub-path không có trong controller | ☐ | G-1 |
| AP-AI-004 | Layer Violation | Controller test assert business logic chi tiết thay vì service behavior | ☐ | G-4 |
| AP-AI-005 | Hallucinated Contract | Import class/method không tồn tại trong codebase | ☐ | G-3 |

**Kết quả review:**

- [ ] Không phát hiện anti-pattern nào.
- [ ] Nếu phát hiện AP, ghi vào bảng dưới và sửa trước khi implement.

| AP detected | TC ID | Mô tả | Fix action | Fixed? |
|-------------|-------|-------|------------|--------|
| `AP-AI-___` | `TC-___` | `___` | `___` | ☐ |

---

## PHỤ LỤC

### A. Commands

```bash
cd 05-Development/ventourkid-api
.\mvnw.cmd test -Dtest=AccountManagementServiceTest
.\mvnw.cmd test
```

### B. Test File Targets

| Target | Path |
|--------|------|
| Service tests | `05-Development/ventourkid-api/src/test/java/com/ventourkids/management/account/service/AccountManagementServiceTest.java` |
| Controller tests | `05-Development/ventourkid-api/src/test/java/com/ventourkids/management/account/controller/AccountAdminControllerTest.java` |
| EDS | `04-Implement/admin/KTBMS-IAM-EDS-003_admin_account_role_management.md` |
