# TEST-DRIVEN DEVELOPMENT SPECIFICATION: AUTHENTICATION & RBAC

**Document ID:** `VTK-AUTH-TDD-001`
**Version:** `1.0`
**Date:** `2026-06-25`
**Status:** `Ready for Red Gate`
**Standard:** ISO/IEC/IEEE 29119-3:2021
**Author:** BMAD QA Architect
**Reviewed by:** BMAD Technical Writer
**Classification:** Internal — Confidential

**Related Stories:**
- AUTH-001: Login and session lifecycle foundation
- AUTH-002: RBAC guard foundation
- AUTH-003: Account lock and unlock control

**References:**
- `04-Implement/auth/AUTHENTICATION_RBAC_EDS.md`
- `04-Implement/auth/AUTH_EDS_CONTRACT_PATCH_SUMMARY.md`
- `_bmad-output/planning-artifacts/prds/prd-VentourKids-2026-06-24/prd.md`
- `_bmad-output/planning-artifacts/architecture/ventourkids-api-boundary.md`

> **Quy ước TDD:** Tài liệu này mô tả test cases TRƯỚC khi viết production code.
> Thứ tự bắt buộc: viết test (.spec.ts hoặc Test.java) → chạy → xác nhận FAIL 🔴 → implement → PASS 🟢 → refactor 🔵.
> Test data không dùng PII thật.

---

## 1. Thông tin Module (Test Spec Metadata)

| Field | Value |
|-------|-------|
| **Module** | `auth` / `identity` |
| **EDS Contract** | `AUTHENTICATION_RBAC_EDS.md` Sections 13, 14, 18, 19, 21, 25 |
| **PRD / BR / UC** | FR-5, FR-6, FR-7, FR-32, BR-AUTH-001/002/003/004/005, UC-AUTH-002/003/004/005 |
| **Owner / Reviewer** | BMAD QA Architect / BMAD Technical Writer |
| **Status** | `Ready for Red Gate` |

### 1.1 AI Generation Context (CASE 2.0)

| Field | Value |
|-------|-------|
| **AI Assisted?** | `Yes` |
| **Constraint Source** | `PHASE-4_Test-Spec.md`, `STORY_READINESS_REVIEW.md` |
| **Constraints Injected** | No PII, No Dev Story yet, use stable IDs, Red Gate required |
| **Model** | `BMAD QA/Test Architect Agent` |

---

## 2. Logic Issues Resolved (Test Basis)

| # | Spec gốc | Thực tế | Fix áp dụng trong test |
|---|---|---|---|
| L1 | AUTH-003 lack of endpoint | Endpoints exist in codebase but missing in MVP contract | Patched EDS to include `/api/v1/admin/accounts/{id}/lock` and `/unlock`, and added AUTH-003 scope to test spec. |

---

## 3. Test Design Specification (TDS)

### TDS-01 — Scope / Phạm vi

- `com.ventourkids.features.identity` and `com.ventourkids.security`
- Layer: Controller (MockMvc), Service (JUnit5/Mockito), Repository/JPA (DataJpaTest), Security (Spring Security Test)
- Focus: Session logic, Token behavior, RBAC guards, Audit events, Lock/Unlock flows.

### TDS-02 — Test Basis / Cơ sở Kiểm thử

| Source | Items Derived |
|--------|--------------|
| `prd.md` | FR-5, FR-6, FR-7, FR-32 (Authentication, Session, RBAC) |
| `AUTHENTICATION_RBAC_EDS.md` | API routes, Error Codes (`AUTH_BAD_CREDENTIALS`, etc.), DTO limits, Authorization Matrix |
| `project-context.md` | Java / Spring Boot conventions, `ApiResponse`/`AppException` error handling |
| Architecture | `ventourkids-api-boundary.md`, JWT/Cookie security architecture, ADR-007 (Four layer RBAC) |

### TDS-03 — Test Conditions and Coverage Items

1. **Successful login:** Valid credentials -> access/refresh tokens.
2. **Wrong password:** Invalid credentials -> `401 AUTH_BAD_CREDENTIALS`.
3. **Unknown account:** Invalid identifier -> `401 AUTH_BAD_CREDENTIALS` (or `AUTH_ACCOUNT_NOT_FOUND`).
4. **Locked account:** Status LOCKED -> `403 AUTH_ACCOUNT_INACTIVE`.
5. **Missing/invalid refresh token:** Refresh requires valid token -> `400` or `401`.
6. **Valid session retrieval:** `GET /api/v1/auth/session` -> masked profile data.
7. **Protected endpoint access:** `401` if no valid token is provided.
8. **Unauthorized role access:** Valid token, wrong role -> `403 AUTH_ROLE_NOT_ALLOWED`.
9. **Parent cannot access admin/staff endpoint:** Strict RBAC separation.
10. **Admin-only action protected:** Lock/unlock require `ADMIN` role.
11. **Audit event creation:** Login, logout, lock, unlock must emit audit events.
12. **No PII/token leakage:** Logs/responses must mask tokens and raw passwords.

### TDS-04 — Test Types & Verification Method

- **Unit tests:** JUnit 5 + Mockito for service-level rules, password validation, role mapping.
- **API integration tests:** MockMvc for HTTP contract, security behavior, validation.
- **Spring Security tests:** `@WithMockUser` for role/permission enforcement.
- **Audit integration tests:** Verify mock calls to `AuditEventService`.
- **Database/Testcontainers:** Not strictly mandated for this layer unless specifically requested, using H2/Mock for Red Gate.

### TDS-05 — Test Data Requirements

| Fixture ID | Type | Value / Logic | Oracle / Rule |
|-----------|------|---------------|---------|
| `FX-USER-PARENT` | Auth User | Role PARENT, synthetic email | No real PII |
| `FX-USER-ADMIN` | Auth User | Role ADMIN, synthetic email | Admin scope |
| `FX-USER-LOCKED` | Auth User | Status LOCKED | Invalid state |

---

## 4. Test Case Specification

### Props Isolation Boilerplate

```java
// Spring Boot Test Boilerplate Guide
// Use isolated mock data per @Test method
private Account createMockAccount(UUID id, String email, AccountStatus status) {
    Account account = new Account();
    account.setId(id);
    account.setEmail(email);
    account.setStatus(status);
    account.setPasswordHash("hashed_dummy_password");
    return account;
}
```

### AUTH-TC-001 — Login success
**Severity:** HIGH | **TDD Phase:** 🔴 RED | **Oracle:** Auth EDS §13
**Preconditions:** Active account exists.
**Test Steps:** `POST /api/v1/auth/login` with correct credentials.
**Expected Result (PASS):** `200 OK`, `ApiResponse.success`, returns `accessToken`, `refreshToken`, `expiresIn`, sets HTTP-Only cookies.

### AUTH-TC-002 — Wrong password returns configured error
**Severity:** HIGH | **TDD Phase:** 🔴 RED | **Oracle:** Auth EDS §18
**Preconditions:** Active account exists.
**Test Steps:** `POST /api/v1/auth/login` with wrong password.
**Expected Result (PASS):** `401 Unauthorized`, `AUTH_BAD_CREDENTIALS`. Password not logged.

### AUTH-TC-003 — Unknown account returns configured error
**Severity:** HIGH | **TDD Phase:** 🔴 RED | **Oracle:** Auth EDS §18
**Test Steps:** `POST /api/v1/auth/login` with unknown email/phone.
**Expected Result (PASS):** `401 Unauthorized`, `AUTH_BAD_CREDENTIALS` (or `AUTH_ACCOUNT_NOT_FOUND` per codebase).

### AUTH-TC-004 — Locked account cannot login
**Severity:** HIGH | **TDD Phase:** 🔴 RED | **Oracle:** Auth EDS §18
**Preconditions:** Account exists with status `LOCKED`.
**Test Steps:** `POST /api/v1/auth/login` with correct credentials.
**Expected Result (PASS):** `403 Forbidden`, `AUTH_ACCOUNT_INACTIVE`.

### AUTH-TC-005 — Authenticated user can retrieve session/profile
**Severity:** MEDIUM | **TDD Phase:** 🔴 RED | **Oracle:** Auth EDS §13, 14
**Preconditions:** Valid access token for PARENT.
**Test Steps:** `GET /api/v1/auth/session`.
**Expected Result (PASS):** `200 OK`, returns `AuthSessionResponse` with `accountId`, `roleSummary`, `accountStatus`.

### AUTH-TC-006 — Unauthenticated request to protected endpoint returns 401
**Severity:** CRITICAL | **TDD Phase:** 🔴 RED | **Oracle:** Auth EDS §25
**Test Steps:** `GET /api/v1/me/profile` without token.
**Expected Result (PASS):** `401 Unauthorized`.

### AUTH-TC-007 — Parent cannot access Admin endpoint and receives 403
**Severity:** CRITICAL | **TDD Phase:** 🔴 RED | **Oracle:** Auth EDS §19
**Preconditions:** PARENT access token.
**Test Steps:** `POST /api/v1/admin/accounts/{id}/lock`.
**Expected Result (PASS):** `403 Forbidden` (`AUTH_ROLE_NOT_ALLOWED`).

### AUTH-TC-008 — User without required authority receives 403
**Severity:** HIGH | **TDD Phase:** 🔴 RED | **Oracle:** Auth EDS §19
**Preconditions:** User lacking specific authority calls protected route.
**Expected Result (PASS):** `403 Forbidden`.

### AUTH-TC-009 — Login success creates audit event
**Severity:** HIGH | **TDD Phase:** 🔴 RED | **Oracle:** Auth EDS §21
**Test Steps:** Complete successful login.
**Expected Result (PASS):** `AuditEventService.write` is called for LOGIN_SUCCESS. Token is NOT logged.

### AUTH-TC-010 — Login failure creates audit event without leaking password
**Severity:** HIGH | **TDD Phase:** 🔴 RED | **Oracle:** Auth EDS §20, 21
**Test Steps:** Fail login.
**Expected Result (PASS):** `AuditEventService.write` is called for LOGIN_FAILURE. Raw password is NOT logged.

### AUTH-TC-011 — Token/refresh behavior according to EDS
**Severity:** HIGH | **TDD Phase:** 🔴 RED | **Oracle:** Auth EDS §15, 18
**Test Steps:** `POST /api/v1/auth/refresh` with valid refresh token.
**Expected Result (PASS):** Old token rotated, new tokens issued. If reused, `AUTH_REFRESH_REUSE_DETECTED`.

### AUTH-TC-012 — Response follows ApiResponse/ErrorResponse convention
**Severity:** LOW | **TDD Phase:** 🔴 RED | **Oracle:** Auth EDS §18
**Test Steps:** Trigger any generic error.
**Expected Result (PASS):** JSON shape matches `{ "code": "...", "message": "..." }` or `ApiResponse`.

### AUTH-TC-LOCK-001 — Admin locks account successfully (AUTH-003)
**Severity:** HIGH | **TDD Phase:** 🔴 RED | **Oracle:** Auth EDS §19
**Preconditions:** ADMIN token. Target account PARENT.
**Test Steps:** `POST /api/v1/admin/accounts/{id}/lock` with reason.
**Expected Result (PASS):** `200 OK`, `AccountResponse` shows `LOCKED`, emits `ACCOUNT_LOCKED` audit.

### AUTH-TC-LOCK-002 — Non-admin cannot lock account (AUTH-003)
**Severity:** CRITICAL | **TDD Phase:** 🔴 RED | **Oracle:** Auth EDS §19
**Preconditions:** PARENT or STAFF token.
**Test Steps:** `POST /api/v1/admin/accounts/{id}/lock`.
**Expected Result (PASS):** `403 Forbidden`.

### AUTH-TC-LOCK-003 — Admin cannot lock protected/unauthorized target (AUTH-003)
**Severity:** HIGH | **TDD Phase:** 🔴 RED | **Oracle:** Auth EDS §18, 19
**Preconditions:** ADMIN token. Target is self OR another ADMIN.
**Test Steps:** `POST /api/v1/admin/accounts/{id}/lock`.
**Expected Result (PASS):** `400 Bad Request` (`AUTH_SELF_LOCK_FORBIDDEN`) or `403 Forbidden` (`AUTH_TARGET_ROLE_PROTECTED`).

### AUTH-TC-UNLOCK-001 — Admin unlocks account successfully (AUTH-003)
**Severity:** HIGH | **TDD Phase:** 🔴 RED | **Oracle:** Auth EDS §19
**Preconditions:** ADMIN token. Target account LOCKED.
**Test Steps:** `POST /api/v1/admin/accounts/{id}/unlock`.
**Expected Result (PASS):** `200 OK`, `AccountResponse` shows `ACTIVE`, emits `ACCOUNT_UNLOCKED` audit.

### AUTH-TC-UNLOCK-002 — Non-admin cannot unlock account (AUTH-003)
**Severity:** CRITICAL | **TDD Phase:** 🔴 RED | **Oracle:** Auth EDS §19
**Expected Result (PASS):** `403 Forbidden`.

### AUTH-TC-AUDIT-001 — Lock/unlock creates audit event (AUTH-003)
**Severity:** HIGH | **TDD Phase:** 🔴 RED | **Oracle:** Auth EDS §21
**Expected Result (PASS):** `AuditEventService` registers lock/unlock reason and actor.

---

## 5. Red-Green-Refactor Tracker & 6. Red Gate Protocol

### Red Gate Protocol (CASE 2.0 — GATE-2)

Mọi test phải được viết và **PHẢI FAIL** (chạy trên stub) trước khi code được implement.

**Stub cho Red Phase (Ví dụ Java):**
```java
@Service
public class AuthApplicationService {
    public AuthTokensResponse login(LoginRequest req, AuthRequestContext ctx) {
        throw new UnsupportedOperationException("Not implemented — Red Phase stub");
    }
}
```

**Lệnh chạy test:**
```bash
mvn clean test -Dtest=*Auth*
# Hoặc nếu dùng Gradle:
# ./gradlew test --tests "*Auth*"
```

**File log Red Gate:**
Sẽ được lưu tại `04-Implement/testing/auth/red-gate/AUTHENTICATION_RBAC_RED_GATE_EVIDENCE.md` khi QA Architect hoặc Dev thực thi Red Gate.

---

## 9. Entry / Exit Criteria

### Entry Criteria
- [x] Auth EDS Ready for Test Spec (Patched for AUTH-003).
- [x] Story marked ready for Test Spec.
- [x] Endpoint and error-code contract confirmed.
- [x] Red Gate required.

### Exit Criteria
- [ ] Test Spec reviewed.
- [ ] Test cases map to AC.
- [ ] Security tests included.
- [ ] Audit tests included.
- [ ] Red Gate protocol complete.
- [x] Ready for Red Gate.

---

## 11. CASE 2.0 Anti-Pattern Detection (Checklist)

| AP-ID | Anti-Pattern | Trạng thái |
|-------|-------------|----------|
| AP-01 | Tests passing against stub | 🔴 Chưa verify (cần Red Gate log) |
| AP-02 | Over-mocking security rules | 🟢 Tránh mock ở lớp MockMvc |
| AP-03 | Missing 403/401 cases | 🟢 Đã cover ở TC-006, TC-007, TC-008, TC-LOCK-002 |
| AP-04 | Logging password/token/PII | 🟢 Bị cấm ở TDS-05, TC-010 |
| AP-05 | Using real PII data | 🟢 Bị cấm ở TDS-05 |

---

## Final Output Summary

- **Ready for Red Gate:** Yes
- **Stories covered:** AUTH-001, AUTH-002, AUTH-003
- **Stories excluded and why:** None from the requested scope.
- **Required next command/prompt:**

```text
Act as BMAD Dev Agent for VentourKids.

Input:
- Test Spec: 04-Implement/testing/auth/AUTHENTICATION_RBAC_TEST_SPEC.md

Task:
Implement the Red Phase (stub methods) for AUTH-001, AUTH-002, AUTH-003, write the unit and integration tests as specified, and generate the RED GATE EVIDENCE.
Do not implement production logic yet.
```
