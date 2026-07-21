# TEST-DRIVEN DEVELOPMENT SPECIFICATION
# KTBMS-IAM-TDD-004 — Authentication & Session Lifecycle

**Document ID:** `KTBMS-IAM-TDD-004`  
**Version:** `1.0`  
**Date:** `2026-07-16`  
**Status:** `Draft`  
**Standard:** ISO/IEC/IEEE 29119-3:2021 — Software Testing Part 3  
**Author:** `Codex — Technical Documentation Assistant`  
**Reviewed by:** `[ ] Tech Lead — Pending`  
**DPO Sign-off:** `[ ] Pending`  
**Approved by:** `[ ] Pending`  
**Classification:** `Internal — Confidential`

**References:**

- `00-Policy/PHASE-4_Test-Spec.md`
- `03-Design/ADR/ADR-IAM-01_authentication-and-session-architecture.md`
- `04-Implement/authentication/KTBMS-IAM-EDS-004_authentication-session.md`
- `04-Implement/authentication/KTBMS-Auth-basic-Implement.md`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/identity`

> Tài liệu được lập sau khi một phần implementation và unit test đã tồn tại. Vì vậy đây là **baseline/regression TDD specification**: test hiện hữu được ghi nhận `🟢 Existing`; test mới vẫn phải đi qua RED → GREEN → REFACTOR và Red Gate. Không hồi tố đánh dấu RED cho test không có evidence.

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-07-16 | Codex — Technical Documentation Assistant | Triển khai test Backend/Web/Mobile; đồng bộ refresh cookie TTL với server refresh TTL; cập nhật GREEN evidence và full-suite blockers. |
| 2026-07-16 | Codex — Technical Documentation Assistant | Khởi tạo test specification từ tech stack và authentication implementation hiện tại. |

---

## 1. Thông tin Module

| Field | Value |
|-------|-------|
| **Feature / Gap ID** | `AUTH-SESSION-BASELINE` |
| **Module** | `Authentication & Session Lifecycle — IAM` |
| **Spec gốc** | `KTBMS-IAM-EDS-004` |
| **Priority** | 🔴 P0 |
| **Sprint** | `Current — review date 2026-07-16` |
| **Milestone** | `Authentication hardening` |
| **Data Classification** | `PII + Authentication Secrets` |
| **Compliance Scope** | `Internal privacy/security policy; legal mapping pending DPO` |
| **Upstream Dependencies** | PostgreSQL, Redis, SMS, SendGrid, Google UserInfo |
| **Downstream Consumers** | Web React, Mobile Flutter, protected REST APIs |

### 1.1 AI Generation Context (CASE 2.0)

| Field | Value |
|-------|-------|
| **AI Assisted?** | `Yes` |
| **Constraint Source** | `KTBMS-IAM-EDS-004 §17`, `ADR-IAM-01 §AI Prompt Constraint` |
| **Constraints Injected** | Stateless JWT; DB-backed RBAC; hashed OTP/refresh state; single-use rotation; platform-specific token storage; no secret logging |
| **Model** | `OpenAI Codex` |
| **Trust Level** | `T2 — document requires human review and Red Gate evidence for new tests` |

---

## 2. Logic Issues Resolved

| # | Spec/legacy assumption | Codebase reality | Test decision |
|---|------------------------|------------------|---------------|
| L1 | Auth basic doc cũ mô tả register bằng `phoneNumber` và email optional | DTO hiện dùng một `identifier`, hỗ trợ email-only hoặc phone-only | Test cả hai equivalence partitions qua `identifier` |
| L2 | Access TTL trong doc cũ là 900s | `application.yml` default hiện là 3600s | Oracle lấy từ `JwtProperties`, không hardcode 900 |
| L3 | Refresh session được mô hình hóa trong PostgreSQL | Runtime `RefreshTokenService` lưu hash/metadata trong Redis | Unit/integration assertions nhắm Redis; không assert insert `refresh_sessions` |
| L4 | OAuth dependency có thể gợi ý authorization-code flow | Code hiện nhận Google access token và gọi UserInfo endpoint | Contract test theo `/google-login`; security gap audience/issuer là pending hardening |
| L5 | Web login response có raw tokens | Web runtime auth dựa vào HttpOnly cookies; JSON token response vẫn phục vụ Mobile | Web test không lưu raw token localStorage; Mobile test secure storage |
| L6 | Template dùng Jest/Prisma/Testcontainers | Project dùng JUnit/Mockito/H2, Vitest và Flutter Test; chưa có Testcontainers dependency | Dùng đúng framework hiện tại; Redis/Postgres integration container là planned gap |
| L7 | Template yêu cầu mọi test RED trước production code | Một phần code/test đã tồn tại | Existing tests ghi `🟢 Existing`; chỉ test mới bắt buộc Red Gate có evidence |
| L8 | Cookie và server refresh session nên hết hạn cùng lúc | Phát hiện refresh cookie hardcode 30 ngày trong khi Redis TTL mặc định 7 ngày | Đã sửa `AuthController` dùng `security.jwt.refresh-ttl-seconds`; khóa bằng `AuthControllerTest` |
| L9 | Refresh rotation được kỳ vọng single-use atomic | Current flow đọc status rồi ghi revoke bằng nhiều Redis operations | Concurrent integration test là release gate; nếu fail phải dùng Lua/transaction/CAS trước production |

---

## 3. Test Design Specification (TDS)

### TDS-01 — Scope

```text
Authentication
├── Backend unit: AuthService, OtpService, RateLimitService
├── Token unit: JwtTokenProvider, JwtAuthenticationFilter, JwtBlacklistService
├── Session unit: RefreshTokenService
├── Backend API/security integration: AuthController + SecurityFilterChain
├── Web: authApi, Axios single-flight refresh, auth store/routes
└── Mobile: AuthRemoteDataSource, Dio single-flight refresh, secure token storage
```

Out of scope: School Representative registration/approval, forgot password, admin RBAC management and business API-specific authorization.

### TDS-02 — Test Basis

| Source | Items Derived |
|--------|---------------|
| `ADR-IAM-01` | Stateless JWT, opaque refresh Redis, cookie/Bearer split |
| `KTBMS-IAM-EDS-004 §1.4` | `BR-AUTH-001` → `BR-AUTH-012` |
| `KTBMS-IAM-EDS-004 §9` | API request/response contracts |
| `KTBMS-IAM-EDS-004 §10` | Error-code oracles |
| Current Java/JS/Dart code | Existing interfaces and storage behavior |

### TDS-03 — Conditions and Coverage

| Condition ID | Test Condition | Coverage Item | Test Cases |
|-------------|----------------|---------------|------------|
| `AUTH-COND-001` | Email/phone OTP routing và normalization | `AuthService.sendRegisterOtp` | `AUTH-TC-001/002` |
| `AUTH-COND-002` | OTP TTL/cooldown/attempt/cleanup | `OtpService` | `AUTH-TC-003/004` |
| `AUTH-COND-003` | Register verified Parent; reject role escalation | `AuthService.register` | `AUTH-TC-005/006` |
| `AUTH-COND-004` | Local login success/failure/status | `AuthService.login` | `AUTH-TC-007/008` |
| `AUTH-COND-005` | Google provider creation/mismatch/verification | `AuthService.googleLogin` | `AUTH-TC-009` |
| `AUTH-COND-006` | JWT claims và authorities | `JwtTokenProvider`, filter | `AUTH-TC-010/011` |
| `AUTH-COND-007` | Refresh create/rotate/reuse/revoke | `RefreshTokenService` | `AUTH-TC-012/013/014` |
| `AUTH-COND-008` | Session returns current server RBAC | `AuthService.getSession` | `AUTH-TC-015` |
| `AUTH-COND-009` | Web cookie/single-flight/no local token | Controller/Axios | `AUTH-TC-WEB-001/002` |
| `AUTH-COND-010` | Mobile secure storage/single-flight | Dio/repository | `AUTH-TC-MOB-001/002` |
| `AUTH-COND-011` | End-to-end lifecycle | Full API + stores | `AUTH-TC-INT-001/002` |
| `AUTH-COND-012` | Secrets absent from logs | All auth paths | `AUTH-TC-SEC-001` |

### TDS-04 — Test Techniques

| Technique | Applied To | Rationale |
|-----------|------------|-----------|
| Equivalence Partitioning | Email, phone, malformed identifier; provider types | Cover normalized branches |
| Boundary Value Analysis | OTP TTL, max attempts, password length, rate limits | Security thresholds |
| State Transition | refresh ACTIVE → REVOKED → replay; account ACTIVE/inactive | Session invariants |
| Decision Table | identifier/provider/status/password combinations | Avoid auth oracle gaps |
| Concurrency | multiple 401/refresh calls | Prove single-flight and single-use behavior |
| Error Guessing | role injection, token tampering, replay, log leak | OWASP attack paths |

### TDS-05 — Test Data Requirements

| Fixture | Type | Value/Logic | Purpose |
|---------|------|-------------|---------|
| `FX-AUTH-001` | Account | LOCAL, ACTIVE, `parent@example.test`, BCrypt test hash | Login happy path |
| `FX-AUTH-002` | Account | GOOGLE, ACTIVE, verified synthetic email | Google login |
| `FX-AUTH-003` | Account | LOCAL, LOCKED/SUSPENDED | Inactive reject |
| `FX-AUTH-004` | RBAC | PARENT + `PROFILE_READ`, `PROFILE_UPDATE` | Claims/session |
| `FX-AUTH-005` | Redis | ACTIVE refresh hash + account index + TTL | Rotation |
| `FX-AUTH-006` | Redis | REVOKED refresh hash | Replay detection |
| `FX-AUTH-007` | JWT config | ≥32-char synthetic secret; access TTL 3600 | Token tests |
| `FX-AUTH-008` | Context | IP `192.0.2.10`, UA `auth-test` | Metadata; RFC test address |

Không dùng email/phone/user-agent/token production. Mỗi test tạo fresh fixture và reset Mockito/Redis/container state.

---

## 4. Test Case Specification

### Props Isolation Boilerplate (Java)

```java
private Account makeAccount(AccountStatus status, AuthProvider provider) {
    Account account = new Account();
    account.setId(UUID.randomUUID());
    account.setEmail("parent-" + UUID.randomUUID() + "@example.test");
    account.setFullName("Synthetic Parent");
    account.setStatus(status);
    account.setAuthProvider(provider);
    return account;
}
```

Không dùng mutable `Account` static hoặc reuse Redis key giữa test cases.

### Backend Unit Test Cases

| TC ID | Severity | Test / Expected Oracle | Test File | Status |
|-------|----------|------------------------|-----------|--------|
| `AUTH-TC-001` | HIGH | Phone được normalize E.164, OTP gửi qua `SmsClient` | `AuthServiceTest.java` | 🟢 Existing |
| `AUTH-TC-002` | HIGH | Email lowercase, OTP gửi qua `EmailClient` | `AuthServiceTest.java` | 🟢 Existing |
| `AUTH-TC-003` | HIGH | Cooldown trả `AUTH_OTP_RESEND_TOO_SOON`; không tạo pending state | `OtpServiceTest.java` | 🟢 Passing |
| `AUTH-TC-004` | CRITICAL | Sai lần thứ 5 trả `AUTH_OTP_LOCKED` và xóa OTP/pending | `OtpServiceTest.java` | 🟢 Passing |
| `AUTH-TC-005` | CRITICAL | OTP hợp lệ tạo LOCAL ACTIVE account, BCrypt hash, role PARENT | `AuthServiceTest.java` | 🟢 Partial existing |
| `AUTH-TC-006` | CRITICAL | Payload role ADMIN trả `AUTH_ROLE_NOT_ALLOWED`, zero writes | `AuthServiceTest.java` | 🟢 Passing |
| `AUTH-TC-007` | CRITICAL | Login email/phone normalized, correct password issue token pair | `AuthServiceTest.java` | 🟢 Existing |
| `AUTH-TC-008` | HIGH | Missing/wrong credential dùng `AUTH_BAD_CREDENTIALS`; inactive trả 403, không issue token | `AuthServiceTest.java` | 🟢 Passing |
| `AUTH-TC-009` | CRITICAL | Google verified account; unverified email/provider mismatch bị từ chối, không auto-link | `AuthServiceTest.java` | 🟢 Passing |
| `AUTH-TC-010` | CRITICAL | JWT có sub/JTI/roles/permissions/iat/exp và reject wrong signature/expiry | `JwtTokenProviderTest.java` | 🟢 Passing |
| `AUTH-TC-011` | CRITICAL | Filter map list roles thành `ROLE_*`, permissions thành authority | `JwtAuthenticationFilterTest.java` | 🟢 Existing |
| `AUTH-TC-012` | CRITICAL | Create refresh lưu SHA-256 hash/metadata/index/TTL, không raw token | `RefreshTokenServiceTest.java` | 🟢 Existing |
| `AUTH-TC-013` | CRITICAL | Rotate revoke old và issue distinct new opaque token | `RefreshTokenServiceTest.java` | 🟢 Existing |
| `AUTH-TC-014` | CRITICAL | Reuse revoked token trả `AUTH_REFRESH_REUSE_DETECTED` và revoke all | `RefreshTokenServiceTest.java` | 🟢 Existing |
| `AUTH-TC-015` | HIGH | Session trả roles/permissions mới nhất từ DB | `AuthServiceTest.java` | 🟢 Existing |

#### AUTH-TC-006 — Public role escalation bị từ chối

**Severity:** `CRITICAL`  
**OWASP:** `A01:2021 — Broken Access Control`  
**CWE:** `CWE-269 — Improper Privilege Management`  
**Feature Under Test:** `AuthService.register()`  
**TDD Phase:** 🔴 RED — test mới chưa viết  
**Condition Ref:** `AUTH-COND-003`  
**Oracle:** `BR-AUTH-003`, `ADR-IAM-01`

**Preconditions:** fresh mocks; request chứa `role="ADMIN"`; identifier/OTP khác mọi test.

**Steps:**

1. Arrange valid-looking public registration request có role bị cấm.
2. Gọi `register`.
3. Assert `AppException.code == AUTH_ROLE_NOT_ALLOWED`.
4. Verify không gọi OTP verification, account save hoặc role assignment save.

**PASS:** 400-equivalent domain exception và zero persistence side effect.  
**FAIL:** account/ADMIN role được tạo hoặc lỗi bị nuốt.

#### AUTH-TC-014 — Refresh token replay

**Severity:** `CRITICAL`  
**OWASP:** `A07:2021 — Identification and Authentication Failures`  
**CWE:** `CWE-294 — Authentication Bypass by Capture-replay`  
**Feature Under Test:** `RefreshTokenService.rotate()`  
**Test File:** `RefreshTokenServiceTest.java`  
**TDD Phase:** 🟢 Existing implementation/test  
**Oracle:** `BR-AUTH-008`, `ADR-IAM-01`

**Steps:** arrange revoked token metadata and account index; call rotate; assert `AUTH_REFRESH_REUSE_DETECTED`; verify all indexed token keys and account index removed.

### Web Test Cases

| TC ID | Severity | Expected | Suggested File | Status |
|-------|----------|----------|----------------|--------|
| `AUTH-TC-WEB-001` | CRITICAL | Login/session uses cookies; no raw access/refresh key written to localStorage | `src/features/auth/api/authApi.test.js` | 🟢 Passing |
| `AUTH-TC-WEB-002` | CRITICAL | N concurrent 401s call `/auth/refresh` once and retry each original request once | `src/core/network/axiosClient.test.js` | 🟢 Passing |
| `AUTH-TC-WEB-003` | HIGH | Refresh fail clears cached user and redirects to `/login` | `src/core/network/axiosClient.test.js` | 🔴 Not written |
| `AUTH-TC-WEB-004` | CRITICAL | Access/refresh cookies có HttpOnly/Secure/SameSite Strict và Max-Age theo configured token TTL | `AuthControllerTest.java` | 🟢 Passing |

### Mobile Test Cases

| TC ID | Severity | Expected | Suggested File | Status |
|-------|----------|----------|----------------|--------|
| `AUTH-TC-MOB-001` | CRITICAL | Login stores both tokens through `TokenStorage`; concrete storage uses FlutterSecureStorage | `auth_repository_impl_test.dart`, `secure_token_storage_test.dart` | 🟢 Passing |
| `AUTH-TC-MOB-002` | CRITICAL | Concurrent 401s share one refresh Future and persist rotated pair | `test/core/network/dio_client_test.dart` | 🟢 Passing |
| `AUTH-TC-MOB-003` | HIGH | Refresh failure clears tokens and does not retry recursively | `test/core/network/dio_client_test.dart` | 🟢 Passing |

### Security Test Cases

#### AUTH-TC-SEC-001 — Secrets không xuất hiện trong log

**Severity:** `CRITICAL`  
**OWASP:** `A09:2021 — Security Logging and Monitoring Failures`  
**CWE:** `CWE-532 — Insertion of Sensitive Information into Log File`  
**Feature Under Test:** full authentication endpoints  
**TDD Phase:** 🔴 RED — test mới chưa viết

Thực thi register/login/Google/refresh/logout với unique synthetic marker trong từng secret. Capture application logs và assert không có password, OTP, Google token, access token, refresh token hoặc configured secret marker.

#### AUTH-TC-SEC-002 — JWT tamper/blacklist

**Severity:** `CRITICAL`  
**CWE:** `CWE-347 — Improper Verification of Cryptographic Signature`  
**Expected:** modified signature, expired JWT hoặc blacklisted JTI không tạo `Authentication`; protected endpoint trả 401.

---

### Integration Test Cases

#### AUTH-TC-INT-001 — Register → Login → Session → Refresh → Logout

**Severity:** `CRITICAL`  
**Feature:** full local auth lifecycle  
**Suggested File:** `src/test/java/com/ventourkids/features/identity/AuthLifecycleIntegrationTest.java`  
**TDD Phase:** 🔴 RED — chưa có container test  
**Condition Ref:** `AUTH-COND-011`

**Preconditions:** isolated PostgreSQL + Redis; fake Email/SMS; synthetic RBAC seed; production secrets/providers không được gọi.

**Expected:**

- OTP hash có TTL, raw OTP không có trong Redis.
- Register tạo đúng một account và PARENT assignment.
- Login trả cookie/token pair; session trả current RBAC.
- Refresh làm old refresh unusable và issue pair mới.
- Logout làm access cũ không truy cập protected API được.

#### AUTH-TC-INT-002 — Concurrent refresh cùng token

**Severity:** `CRITICAL`  
**Expected:** đúng một rotation thành công. Request dùng old token sau rotation trả replay error và account sessions bị revoke theo current policy. Test phải ghi nhận đây là security-first behavior; clients bắt buộc single-flight để tránh tự kích hoạt revoke.

---

## 5. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED evidence | 🟢 GREEN | 🔵 Refactor |
|-------|-----------|-----------------|-----------|-------------|
| AuthService cases | `AuthServiceTest.java` | N/A — pre-existing production behavior | 13 tests PASS — 2026-07-16 | Added security guards |
| `AUTH-TC-012/013/014` | `RefreshTokenServiceTest.java` | N/A — pre-existing | 4 tests PASS — 2026-07-16 | Pending review |
| `AUTH-TC-011` | `JwtAuthenticationFilterTest.java` | N/A — pre-existing | 1 test PASS — 2026-07-16 | Pending review |
| `AUTH-TC-003/004/006/008/009/010` | Java auth test files | RED not captured — current implementation mostly existed | 11 added tests PASS | Cookie TTL production fix |
| Web cases | `authApi.test.js`, `axiosClient.test.js` | RED not captured — current behavior existed | 4 tests PASS | Single-flight locked |
| Mobile cases | secure storage + Dio client tests | RED not captured — current behavior existed | 3 added tests PASS | Dio injection seam added |
| Integration/Security | Suggested integration files | `[ ]` | `[ ]` | `[ ]` |

### 5.1 Red Gate Protocol (CASE 2.0 — GATE-2)

Với mỗi test mới:

1. Vô hiệu đúng production guard hoặc dùng explicit throw stub ở seam cần test.
2. Chạy riêng test và lưu log chứng minh FAIL vì expected behavior chưa có, không phải compile/import error.
3. Restore/implement production behavior; test PASS.
4. Chạy module/full suite và refactor không đổi oracle.

| TC ID | Mutation/Stub | Expected RED reason | Actual |
|-------|---------------|---------------------|--------|
| `AUTH-TC-006` | Bỏ `rejectRole` | ADMIN payload không bị reject | ☐ |
| `AUTH-TC-010` | Parse bằng wrong secret / bỏ expiry check | Tampered/expired token bị accept | ☐ |
| `AUTH-TC-WEB-002` | Bỏ shared `refreshRequest` | Refresh endpoint bị gọi >1 | ☐ |
| `AUTH-TC-MOB-002` | Bỏ shared `_refreshRequest` | Refresh endpoint bị gọi >1 | ☐ |
| `AUTH-TC-SEC-001` | Thêm temporary secret log trong test fixture | Marker xuất hiện trong captured log | ☐ |

Không commit mutation/stub. Evidence đặt trong CI artifact hoặc `target/test-results/red-gate/` và không chứa raw secrets.

**Execution evidence — 2026-07-16:**

- Backend auth: `./mvnw -Dtest=AuthControllerTest,AuthServiceTest,OtpServiceTest,RefreshTokenServiceTest,JwtTokenProviderTest,JwtAuthenticationFilterTest test` — **25 passed**, 0 failed/error/skipped.
- Web full suite: `npm run test:run` — **22 passed** across 7 files.
- Mobile auth selection: secure storage + Dio client + auth repository — **7 passed**.
- Backend full suite: 305 executed, **18 unrelated errors** (17 AI Assistant Mockito-final-class errors; 1 Livestream strict-stubbing error). Authentication tests remained green.
- Mobile full suite: **13 passed, 2 unrelated widget failures** (`ListTile` Material assertion; login-page RenderFlex/text expectation). Authentication unit/network tests remained green.

GREEN evidence trên không được dùng làm RED evidence hồi tố. Các test/container/mutation mới tiếp theo vẫn phải lưu Red Gate log trước implementation.

---

## 6. Entry / Exit Criteria

### Entry

- [ ] ADR-IAM-01 và EDS-004 được review.
- [ ] Test uses synthetic fixtures và isolated key/database namespace.
- [ ] Provider calls được fake/mock; không gửi OTP thật.
- [ ] Oracle map tới BR/ADR/error table, không dựa vào AI assumption.

### Exit / Definition of Done

- [ ] `./mvnw test` xanh, không skip auth/security tests.
- [ ] `npm run test:run` xanh cho Web auth tests.
- [ ] `flutter test` xanh cho Mobile auth/network/storage tests.
- [ ] New tests có Red Gate evidence.
- [ ] Branch coverage ≥ 80% cho auth/session classes thay đổi; security-critical guards 100% condition coverage.
- [ ] Concurrency integration test ổn định qua tối thiểu 20 lần lặp CI.
- [ ] Không raw secret/PII trong test report/log/snapshot.
- [ ] Cookie flags, CORS và Bearer flows đều được verify.
- [ ] DPO/Security review hoàn tất trước production nếu thay đổi PII/credential processing.

### Suspension Criteria

- Redis/PostgreSQL isolation không bảo đảm, provider fake không hoạt động, hoặc CI đang dùng production credential.
- Contract/spec khác code theo cách thay đổi security decision; tạo/review ADR trước khi tiếp tục.
- Test pass với guard bị mutation/throw stub (AP-AI-002); rewrite test trước implementation.

---

## 7. Rollback Plan

Tài liệu này không authorize destructive DB/Redis command. Nếu test implementation gây regression:

1. Revert commit test/production code liên quan bằng quy trình Git review của team.
2. Redeploy artifact auth đã biết tốt; không rollback schema bằng drop/reset production.
3. Nếu thay đổi token format/secret, thực hiện session invalidation theo incident runbook trong EDS §12.
4. Giữ TC failed/open trong tracker; không xóa test để làm CI xanh.

---

## 8. CASE 2.0 Anti-Pattern Detection

| AP-ID | Anti-Pattern | Check cho spec này | Gate |
|-------|-------------|--------------------|------|
| AP-AI-001 | Unconstrained Generation | Mỗi TC reference condition + BR/ADR oracle | G-0 |
| AP-AI-002 | Green-from-Birth | Test mới có mutation/stub RED evidence | G-2 |
| AP-AI-003 | Implicit Decision | Storage/token/platform choices reference ADR-IAM-01 | G-1 |
| AP-AI-004 | Layer Violation | Controller tests HTTP; service tests rules; store tests persistence | G-4 |
| AP-AI-005 | Hallucinated Contract | Imports/classes verified against Java/JS/Dart tree | G-3 |

**Review result:**

- [ ] Không có anti-pattern — approved.
- [ ] AP detected — ghi TC, root cause, fix và Red Gate evidence trước merge.

| AP detected | TC ID | Mô tả | Fix | Fixed |
|-------------|-------|-------|-----|-------|
| — | — | Chưa review | — | ☐ |

---

*Template source: `00-Policy/PHASE-4_Test-Spec.md` — CASE 2.0.*
