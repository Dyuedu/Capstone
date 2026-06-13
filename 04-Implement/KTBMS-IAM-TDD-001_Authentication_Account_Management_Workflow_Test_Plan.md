# TEST-DRIVEN DEVELOPMENT SPECIFICATION

# Ke hoach test cho Authentication & Account Management Workflow

**Document ID:** `KTBMS-IAM-TDD-001`
**Version:** `1.0`
**Date:** `2026-06-12`
**Status:** `Draft`
**Standard:** `ISO/IEC/IEEE 29119-3:2021 - Software Testing Part 3: Test Documentation`
**Author:** `Codex - AI Engineering Assistant`
**Reviewed by:** `[ ] Tech Lead - Pending`
**DPO Sign-off:** `[ ] Pending`
**Approved by:** `[ ] Pending`
**Classification:** `Internal - Confidential`

**References:**

- `02-Requirement/Report3_Software Requirement Specification.docx.md` - SRS, section `2.2.3 Use Case Specifications`
- `00-Policy/PHASE-4_Test-Spec.md` - Test-driven development specification template
- `04-Implement/KTBMS-IAM-IMP-001_Authentication_Account_Management_Workflow.md` - Technical implementation planning draft, neu duoc approve

> Quy uoc TDD: tai lieu nay mo ta test cases truoc khi viet production code. Thu tu bat buoc: viet test -> chay voi stub -> xac nhan RED -> implement -> GREEN -> refactor. Test data dung tenant `fpt-edu` va phai la `SYNTHETIC`; khong dung PII that.

---

## CHANGELOG

| Ngay       | Nguoi thuc hien                  | Noi dung thay doi                                                                                          |
| ---------- | -------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| 2026-06-12 | Codex - AI Engineering Assistant | Khoi tao test plan cho workflow `Authentication & Account Management`, `UC-AUTH-01` den `UC-AUTH-07` |

---

## MUC LUC

1. [Thong tin Module](#1-thong-tin-module)
2. [Logic Issues Resolved](#2-logic-issues-resolved)
3. [Test Design Specification](#3-test-design-specification-tds)
4. [Test Case Specification](#4-test-case-specification)
5. [Red-Green-Refactor Tracker](#5-red-green-refactor-tracker)
6. [Entry / Exit Criteria](#6-entry--exit-criteria)
7. [Rollback Plan](#7-rollback-plan)
8. [CASE 2.0 Anti-Pattern Detection](#8-case-20-anti-pattern-detection-ai-assisted-tcs)

---

## 1. Thong tin Module

| Field                           | Value                                                                                                         |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| **Feature / Gap ID**      | `GAP-IAM-AUTH-WF-001`                                                                                       |
| **Module**                | `Identity & Account Management - Authentication & Account Management Workflow`                              |
| **Spec goc**              | `SRS 2.2.3 / 2.3.1.1 Authentication & Account Management Workflow`                                          |
| **Priority**              | `P0`                                                                                                        |
| **Sprint**                | `TBD`                                                                                                       |
| **Milestone**             | `M3 Alpha - 2026-07-11`                                                                                     |
| **Data Classification**   | `PII`                                                                                                       |
| **Compliance Scope**      | `Security & Privacy`, `Auditability`, `Data Retention` from SRS                                         |
| **Upstream Dependencies** | `Google/Facebook OAuth`, `Gmail / Notification Service`, `Admin Role Permission`, `Audit Log Writer`  |
| **Downstream Consumers**  | `All protected APIs`, `Admin Account Management`, `Profile`, `Data Lifecycle`, `Session Management` |

### 1.1 AI Generation Context (CASE 2.0)

| Field                          | Value                                                                                                                                                                                                                          |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **AI Assisted?**         | `Yes`                                                                                                                                                                                                                        |
| **Constraint Source**    | `SRS UC-AUTH-01..07`, `FR-01`, `FR-14`, `BR-13`, `BR-14`, `BR-15`, `BR-65`, `BR-71`, `BR-83`, `BR-84`                                                                                                      |
| **Constraints Injected** | Account khong hard-delete; locked/suspended/anonymized bi chan; lock/unlock phai co actor/reason/timestamp; audit fail thi khong duoc commit sensitive state change; parent anonymization khong duoc tu dong sua school roster |
| **Model**                | `Codex`                                                                                                                                                                                                                      |
| **Trust Level**          | `T2 -> T3 pending Red Gate`                                                                                                                                                                                                  |

### 1.2 Use Cases In Scope

| UC ID          | Use Case                           | Primary Actor     | Test Priority |
| -------------- | ---------------------------------- | ----------------- | ------------- |
| `UC-AUTH-01` | Register Account                   | User              | `P0`        |
| `UC-AUTH-02` | Login                              | All Users         | `P0`        |
| `UC-AUTH-03` | Lock Account                       | Admin             | `P0`        |
| `UC-AUTH-04` | Unlock Account                     | Admin             | `P0`        |
| `UC-AUTH-05` | View Profile                       | All Users         | `P1`        |
| `UC-AUTH-06` | Update Profile                     | All Users         | `P1`        |
| `UC-AUTH-07` | Request Account Data Anonymization | Parent, All Users | `P0`        |

---

## 2. Logic Issues Resolved

| #  | Spec goc sai / thieu                                                                                                | Thuc te / policy                                                                          | Fix ap dung trong test                                                             |
| -- | ------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| L1 | `UC-AUTH-01` cho phep actor chon/nhan role context, nhung SRS cung noi internal roles co the can Admin/invitation | Internal staff registration phai co invitation hoac admin-created role assignment         | Test reject self-registration vao internal role khi khong co invitation hop le     |
| L2 | `UC-AUTH-03` co exception "Audit log cannot be written - System cancels status change"                            | Lock account la sensitive action, phai atomic voi audit evidence                          | Test audit writer fail thi account status va session revoke khong thay doi         |
| L3 | `UC-AUTH-04` cho phep unlock locked account, nhung anonymized account khong duoc reactivate                       | `BR-14`: after anonymization, account inaccessible and original identifiers not exposed | Test unlock anonymized account bi reject                                           |
| L4 | `UC-AUTH-05` chi noi view profile, nhung SRS quality attributes yeu cau sensitive data masked va least privilege  | `BR-65`: sensitive data access follows least privilege and is logged                    | Test profile response mask PII va khong expose field ngoai scope                   |
| L5 | `UC-AUTH-07` gom requester-owned account va school-managed roster                                                 | `BR-83`, `BR-84`: parent anonymization khong tu dong anonymize student roster         | Test parent anonymization chi tac dong parent account/auth/contact/ParentChildLink |

---

## 3. Test Design Specification (TDS)

### TDS-01 - Scope / Pham vi

```text
Identity & Account Management test scope:
├── Domain
│   ├── AccountStatusPolicy
│   ├── PasswordPolicy
│   ├── ProfileFieldPolicy
│   └── AnonymizationScopePolicy
├── Application / Use Cases
│   ├── RegisterAccountUseCase
│   ├── LoginUseCase
│   ├── LockAccountUseCase
│   ├── UnlockAccountUseCase
│   ├── ViewProfileUseCase
│   ├── UpdateProfileUseCase
│   └── RequestAccountAnonymizationUseCase
├── Services
│   ├── TokenGenerationService
│   ├── TokenValidationMiddleware
│   ├── RefreshTokenService
│   ├── AccountLockEnforcement
│   ├── RolePermissionResolver
│   └── AuditLogWriter
├── Controller/API
│   ├── /api/v1/auth/*
│   ├── /api/v1/me/profile
│   ├── /api/v1/admin/accounts/*
│   └── /api/v1/privacy/anonymization-requests
└── Integration
    ├── PostgreSQL/Testcontainers
    ├── Redis/session cache neu co
    ├── OAuth provider mocked
    └── Notification service mocked
```

Ngoai pham vi:

- `UC-ADM-01 Manage Role and Permission`, ngoai cac permission check can thiet cho lock/unlock.
- Business workflow cua parent-child linking, tru phan `ParentChildLink` bi anh huong boi anonymization.
- Reset password la non-screen function lien quan, nhung khong thuoc 7 UC chinh cua workflow nay.

### TDS-02 - Test Basis / Co so Kiem thu

| Source                                     | Items Derived                                                                                                         |
| ------------------------------------------ | --------------------------------------------------------------------------------------------------------------------- |
| `SRS UC-AUTH-01`                         | Register account, duplicate email/phone, password policy, invitation token, OAuth callback                            |
| `SRS UC-AUTH-02`                         | Login credential/OAuth, active session/JWT, role-based navigation, locked/suspended/anonymized reject,`MSG05`       |
| `SRS UC-AUTH-03`                         | Lock account, admin permission, lock reason, session invalidation, audit rollback                                     |
| `SRS UC-AUTH-04`                         | Unlock account, unlock reason, password-reset-required alternative, anonymized cannot reactivate                      |
| `SRS UC-AUTH-05`                         | View own profile, multiple roles, masking, session expired, locked during session                                     |
| `SRS UC-AUTH-06`                         | Update editable profile fields, email/phone uniqueness, protected field rejection                                     |
| `SRS UC-AUTH-07`                         | Account data anonymization request, identity verification, legal hold, ownership boundary                             |
| `FR-01`                                  | Account registration, login, RBAC, lock/unlock, profile management, third-party login; accounts cannot be deleted     |
| `FR-14`                                  | Admin manages roles, policies, audit logs, service status and account locking                                         |
| `BR-13`                                  | User accounts cannot be physically deleted; erasure uses anonymization                                                |
| `BR-14`                                  | Account locked/suspended/deactivated/reactivated by permission; anonymized remains inaccessible                       |
| `BR-15`                                  | Lock/unlock actions include actor, reason, timestamp                                                                  |
| `BR-65`                                  | Sensitive data access follows least privilege and is logged                                                           |
| `BR-71`                                  | Account anonymization removes/replaces requester-owned direct identifiers and retains non-identifying audit reference |
| `BR-83`                                  | Parent erasure applies to parent account, auth identifiers, contact info, ParentChildLink                             |
| `BR-84`                                  | Student roster data is school-managed and not automatically anonymized by parent request                              |
| `MSG03`, `MSG04`, `MSG05`, `MSG40` | Expected user-facing messages for lock, unlock, login fail, anonymization complete                                    |

### TDS-03 - Test Conditions and Coverage Items

| Condition ID     | Test Condition                                                   | Coverage Item                                                     | Test Cases         |
| ---------------- | ---------------------------------------------------------------- | ----------------------------------------------------------------- | ------------------ |
| `IAM-COND-001` | Register parent account with valid local credentials             | `RegisterAccountUseCase`                                        | `IAM-TC-001`     |
| `IAM-COND-002` | Register rejects duplicate email/phone                           | `RegisterAccountUseCase`                                        | `IAM-TC-002`     |
| `IAM-COND-003` | Register rejects weak password                                   | `PasswordPolicy`                                                | `IAM-TC-003`     |
| `IAM-COND-004` | Internal role registration requires valid invitation             | `InvitationPolicy`                                              | `IAM-TC-004`     |
| `IAM-COND-005` | OAuth account is created only after verified provider callback   | `OAuthLoginAdapter`, `RegisterAccountUseCase`                 | `IAM-TC-005`     |
| `IAM-COND-006` | Login success creates access token and refresh session           | `LoginUseCase`, `TokenGenerationService`                      | `IAM-TC-006`     |
| `IAM-COND-007` | Login fail returns generic `MSG05`                             | `LoginUseCase`                                                  | `IAM-TC-007`     |
| `IAM-COND-008` | Inactive statuses cannot login                                   | `AccountLockEnforcement`                                        | `IAM-TC-008`     |
| `IAM-COND-009` | Lock account requires Admin permission and reason                | `LockAccountUseCase`                                            | `IAM-TC-009`     |
| `IAM-COND-010` | Lock account invalidates active sessions and logs audit          | `LockAccountUseCase`, `SessionRepository`, `AuditLogWriter` | `IAM-TC-010`     |
| `IAM-COND-011` | Audit write failure cancels lock state change                    | Transaction boundary                                              | `IAM-TC-011`     |
| `IAM-COND-012` | Unlock account stores reason and logs audit                      | `UnlockAccountUseCase`                                          | `IAM-TC-012`     |
| `IAM-COND-013` | Unlock rejects anonymized account                                | `AccountStatusPolicy`                                           | `IAM-TC-013`     |
| `IAM-COND-014` | View profile masks sensitive fields                              | `ViewProfileUseCase`, `ProfileFieldPolicy`                    | `IAM-TC-014`     |
| `IAM-COND-015` | View profile terminates if account becomes locked during session | `TokenValidationMiddleware`, `AccountLockEnforcement`         | `IAM-TC-015`     |
| `IAM-COND-016` | Update profile accepts editable fields only                      | `UpdateProfileUseCase`                                          | `IAM-TC-016`     |
| `IAM-COND-017` | Update profile rejects duplicate email/phone                     | `UpdateProfileUseCase`                                          | `IAM-TC-017`     |
| `IAM-COND-018` | Anonymization request verifies requester identity and legal hold | `RequestAccountAnonymizationUseCase`                            | `IAM-TC-018`     |
| `IAM-COND-019` | Parent anonymization preserves school-managed roster             | `AnonymizationProcessor`                                        | `IAM-TC-019`     |
| `IAM-COND-020` | Anonymized account becomes inaccessible and sessions revoked     | `AnonymizationProcessor`, `AccountLockEnforcement`            | `IAM-TC-020`     |
| `IAM-COND-021` | Protected endpoints reject stale JWT after lock/anonymization    | `TokenValidationMiddleware`, `AccountLockEnforcement`         | `IAM-TC-SEC-001` |
| `IAM-COND-022` | Login/register endpoints are rate limited                        | `RateLimitGuard`                                                | `IAM-TC-SEC-002` |
| `IAM-COND-023` | Logs do not contain plaintext password/token/PII                 | `LoggingMiddleware`, `AuditLogWriter`                         | `IAM-TC-SEC-003` |

### TDS-04 - Test Techniques / Ky thuat Kiem thu

| Technique (ISO 29119-4)  | Applied To                                                                                                        | Rationale                                                  |
| ------------------------ | ----------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------- |
| Equivalence Partitioning | Account statuses:`ACTIVE`, `PENDING_VERIFICATION`, `LOCKED`, `SUSPENDED`, `DEACTIVATED`, `ANONYMIZED` | Dam bao login/protected access xu ly dung tung nhom status |
| Boundary Value Analysis  | Password length/complexity, token expiry, rate limit thresholds                                                   | Phat hien loi o bien input va security threshold           |
| State Transition Testing | `PENDING_VERIFICATION -> ACTIVE -> LOCKED -> ACTIVE`, `ACTIVE -> ANONYMIZED`                                  | Dam bao transition hop le va transition cam bi reject      |
| Decision Table Testing   | Role + permission + target account type                                                                           | Validate lock/unlock va profile access theo RBAC           |
| Error Guessing           | OAuth provider fail, audit writer fail, duplicate identity, expired invitation                                    | Cover cac loi de bi bo sot trong happy path                |
| Security Testing         | Stale JWT, brute force, PII log leak, protected field update                                                      | Giam rui ro broken access control va PII exposure          |

### TDS-05 - Test Data Requirements

| Fixture ID     | Type       | Value / Logic                                                                                 | Muc dich                                         |
| -------------- | ---------- | --------------------------------------------------------------------------------------------- | ------------------------------------------------ |
| `FX-IAM-001` | DB seed    | Active parent:`parent.active@example.test`, role `PARENT`, verified contact               | Login/profile happy path                         |
| `FX-IAM-002` | DB seed    | Pending parent: status `PENDING_VERIFICATION`                                               | Register/verification status path                |
| `FX-IAM-003` | DB seed    | Locked user with one active refresh session                                                   | Login reject, stale token reject, session revoke |
| `FX-IAM-004` | DB seed    | Suspended/deactivated users                                                                   | Account status partition tests                   |
| `FX-IAM-005` | DB seed    | Anonymized user with `anonymizedRef` and no direct identifiers                              | Unlock reject, access reject                     |
| `FX-IAM-006` | DB seed    | Admin with account management permission                                                      | Lock/unlock happy path                           |
| `FX-IAM-007` | DB seed    | Non-admin user                                                                                | Permission reject                                |
| `FX-IAM-008` | DB seed    | Parent account + ParentChildLink + school-managed Student roster                              | Anonymization boundary                           |
| `FX-IAM-009` | Mock       | OAuth provider success callback with verified email                                           | OAuth registration/login                         |
| `FX-IAM-010` | Mock       | OAuth provider unavailable/error callback                                                     | OAuth exception path                             |
| `FX-IAM-011` | Env        | `JWT_SECRET=test-secret`, `REFRESH_TOKEN_PEPPER=test-pepper`, `PASSWORD_HASH_COST=test` | Deterministic test env                           |
| `FX-IAM-012` | Audit mock | Audit writer throws on demand                                                                 | Transaction rollback test                        |

---

## 4. Test Case Specification

> TC ID format: `IAM-TC-[NNN]`.
> Test Data Classification: `SYNTHETIC` for all test cases unless explicitly stated otherwise.
> Current Status mac dinh: `Not written`.

### Props Isolation Boilerplate

```java
// BaseIamTestFixture.java – abstract base class dung chung cho tat ca IAM unit tests
@ExtendWith(MockitoExtension.class)
public abstract class BaseIamTestFixture {

    protected static final UUID TEST_USER_ID =
        UUID.fromString("00000000-0000-4000-8000-000000000001");
    protected static final UUID TEST_TENANT = UUID.fromString("00000000-0000-0000-0000-000000000001");
    protected static final String TEST_EMAIL   = "qa-parent@example.test";
    protected static final String TEST_PHONE   = "+84900000001";

    protected static User makeUser(AccountStatus status) {
        return User.builder()
            .id(TEST_USER_ID)
            .emailHash(DigestUtils.sha256Hex(TEST_EMAIL))
            .phoneHash(DigestUtils.sha256Hex(TEST_PHONE))
            .displayName("QA Parent")
            .status(status)
            .authProvider(AuthProvider.LOCAL)
            .createdAt(Instant.now())
            .updatedAt(Instant.now())
            .build();
    }

    protected static AuthContext makeAuthContext(UUID userId, String... roles) {
        return new AuthContext(userId, List.of(roles), "fpt-edu");
    }
}
```

### IAM-TC-001 - Register valid parent account

**Severity:** `CRITICAL`
**Feature Under Test:** `RegisterAccountUseCase.execute()` / `POST /api/v1/auth/register`
**Test File:** `src/test/java/com/ktbms/iam/auth/RegisterAccountTest.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-001`
**Oracle Source:** `UC-AUTH-01`, `FR-01`

**Preconditions:**

- Registration channel enabled.
- `FX-IAM-011` env loaded.
- No existing user has same normalized email/phone hash.

**Test Steps:**

1. Arrange valid parent registration payload with strong password.
2. Act: call register use case/API.
3. Assert account is created with `ACTIVE` or `PENDING_VERIFICATION` according to role policy.
4. Assert password is hashed and not equal to raw input.
5. Assert `AccountRegistered` audit/event is emitted.

**Expected Result (PASS):**

- Account persisted with correct role context.
- Verification/onboarding notification event is queued when required.
- No plaintext password in DB or logs.

**Expected Result (FAIL):**

- Account created without audit/event.
- Raw password stored or logged.

**Current Status:** `Not written`

### IAM-TC-002 - Reject duplicate email or phone

**Severity:** `HIGH`
**Feature Under Test:** `RegisterAccountUseCase.execute()`
**Test File:** `src/test/java/com/ktbms/iam/auth/RegisterAccountTest.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-002`
**Oracle Source:** `UC-AUTH-01 E1`

**Preconditions:**

- `FX-IAM-001` exists.

**Test Steps:**

1. Arrange registration payload with same email or phone as `FX-IAM-001`.
2. Act: call register use case.
3. Assert conflict error.

**Expected Result (PASS):**

- Error code `IAM-005`.
- No new account is created.

**Expected Result (FAIL):**

- Duplicate account exists with same login identity.

**Current Status:** `Not written`

### IAM-TC-003 - Reject weak password

**Severity:** `HIGH`
**Feature Under Test:** `PasswordPolicy.validate()` / `RegisterAccountUseCase.execute()`
**Test File:** `src/test/java/com/ktbms/iam/domain/PasswordPolicyTest.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-003`
**Oracle Source:** `UC-AUTH-01 E2`

**Preconditions:**

- Registration channel enabled.

**Test Steps:**

1. Arrange payload with weak password, e.g. too short or missing complexity.
2. Act: call register.
3. Assert validation error.

**Expected Result (PASS):**

- Error code `IAM-006`.
- No account is created.

**Expected Result (FAIL):**

- Weak password accepted.

**Current Status:** `Not written`

### IAM-TC-004 - Internal role registration requires valid invitation

**Severity:** `CRITICAL`
**Feature Under Test:** `RegisterAccountUseCase.execute()` / `InvitationPolicy`
**Test File:** `src/test/java/com/ktbms/iam/auth/RegisterAccountTest.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-004`
**Oracle Source:** `UC-AUTH-01 PRE-3`, `UC-AUTH-01 AF2`, `UC-AUTH-01 E3`

**Preconditions:**

- Actor requests internal role such as `ADMIN`, `TOUR_GUIDE`, or `SCHOOL_REPRESENTATIVE`.
- No valid invitation exists.

**Test Steps:**

1. Arrange internal role registration payload without invitation token.
2. Act: call register.
3. Assert rejection.

**Expected Result (PASS):**

- Error code `IAM-007`.
- No user role assignment is created.

**Expected Result (FAIL):**

- Internal account self-registers without invitation/admin assignment.

**Current Status:** `Not written`

### IAM-TC-005 - OAuth account is created only after verified callback

**Severity:** `HIGH`
**Feature Under Test:** `OAuthCallbackUseCase.execute()`
**Test File:** `src/test/java/com/ktbms/iam/auth/OAuthAuthTest.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-005`
**Oracle Source:** `UC-AUTH-01 AF1`, `UC-AUTH-01 E4`, `UC-AUTH-02 AF2`

**Preconditions:**

- `FX-IAM-009` OAuth success mock available.
- `FX-IAM-010` OAuth failure mock available.

**Test Steps:**

1. Arrange provider callback with verified email.
2. Act: call callback use case.
3. Assert account is created or mapped only after provider verification.
4. Repeat with provider failure.

**Expected Result (PASS):**

- Success callback creates/maps account and logs event.
- Provider failure returns `IAM-008` and does not create account.

**Expected Result (FAIL):**

- Account created before verifying provider callback.

**Current Status:** `Not written`

### IAM-TC-006 - Login success creates secure session

**Severity:** `CRITICAL`
**Feature Under Test:** `LoginUseCase.execute()` / `POST /api/v1/auth/login`
**Test File:** `src/test/java/com/ktbms/iam/auth/LoginTest.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-006`
**Oracle Source:** `UC-AUTH-02`, `FR-01`

**Preconditions:**

- `FX-IAM-001` active account exists.

**Test Steps:**

1. Arrange valid email/password login.
2. Act: call login.
3. Assert access token and refresh token are returned.
4. Assert refresh token is stored as hash only.
5. Assert login activity is audited.

**Expected Result (PASS):**

- Active session/JWT created.
- Role list is available for role-based navigation.
- `LoginSucceeded` audit/event exists.

**Expected Result (FAIL):**

- Refresh token stored plaintext.
- Login succeeds without audit.

**Current Status:** `Not written`

### IAM-TC-007 - Login failure returns generic MSG05

**Severity:** `HIGH`
**Feature Under Test:** `LoginUseCase.execute()`
**Test File:** `src/test/java/com/ktbms/iam/auth/LoginTest.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-007`
**Oracle Source:** `UC-AUTH-02 E1`, `MSG05`

**Preconditions:**

- Active user exists or unknown identity input is supplied.

**Test Steps:**

1. Arrange wrong password for existing account.
2. Act: call login.
3. Assert generic failure.
4. Repeat with unknown email.

**Expected Result (PASS):**

- Error code `IAM-002`.
- Message maps to `MSG05`: "Incorrect username or password. Please check again."
- Response does not reveal whether account exists.
- Failed attempt is recorded.

**Expected Result (FAIL):**

- Error distinguishes unknown email from wrong password.

**Current Status:** `Not written`

### IAM-TC-008 - Inactive accounts cannot login

**Severity:** `CRITICAL`
**Feature Under Test:** `LoginUseCase.execute()` / `AccountLockEnforcement`
**Test File:** `src/test/java/com/ktbms/iam/auth/AccountStatusTest.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-008`
**Oracle Source:** `UC-AUTH-02 PRE-2`, `UC-AUTH-02 E2`, `BR-14`

**Preconditions:**

- Fixtures exist for `LOCKED`, `SUSPENDED`, `DEACTIVATED`, `ANONYMIZED`.

**Test Steps:**

1. For each inactive status, call login with otherwise valid credentials.
2. Assert access denied.

**Expected Result (PASS):**

- `LOCKED`, `SUSPENDED`, `DEACTIVATED`, `ANONYMIZED` return `IAM-003` or equivalent forbidden status.
- No new session is created.

**Expected Result (FAIL):**

- Any inactive status receives access token.

**Current Status:** `Not written`

### IAM-TC-009 - Lock account requires Admin permission and reason

**Severity:** `CRITICAL`
**Feature Under Test:** `LockAccountUseCase.execute()` / `POST /api/v1/admin/accounts/:id/lock`
**Test File:** `src/test/java/com/ktbms/iam/admin/LockAccountTest.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-009`
**Oracle Source:** `UC-AUTH-03 PRE-1`, `UC-AUTH-03 PRE-3`, `UC-AUTH-03 E2`, `BR-15`

**Preconditions:**

- `FX-IAM-006` admin exists.
- `FX-IAM-007` non-admin exists.
- Target active user exists.

**Test Steps:**

1. Call lock as non-admin.
2. Call lock as admin with empty reason.
3. Call lock as admin with valid reason.

**Expected Result (PASS):**

- Non-admin gets `IAM-004`.
- Missing reason gets validation error.
- Valid admin request proceeds.

**Expected Result (FAIL):**

- Account can be locked without permission or reason.

**Current Status:** `Not written`

### IAM-TC-010 - Lock account invalidates sessions and writes audit

**Severity:** `CRITICAL`
**Feature Under Test:** `LockAccountUseCase.execute()`
**Test File:** `src/test/java/com/ktbms/iam/admin/LockAccountTest.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-010`
**Oracle Source:** `UC-AUTH-03 POST-1..3`, `UC-AUTH-03 Normal Flow Step 6..7`, `BR-15`, `MSG03`

**Preconditions:**

- Active target account has at least one active session.
- Admin has account management permission.

**Test Steps:**

1. Arrange target active account and session.
2. Act: admin locks account with reason.
3. Assert account status `LOCKED`.
4. Assert target sessions revoked.
5. Assert audit contains actor, reason, timestamp.

**Expected Result (PASS):**

- Response includes success message code `MSG03`.
- User can no longer use old session.

**Expected Result (FAIL):**

- Account locked but sessions still active.
- Audit lacks reason or actor.

**Current Status:** `Not written`

### IAM-TC-011 - Audit failure cancels lock state change

**Severity:** `CRITICAL`
**Feature Under Test:** `LockAccountUseCase.execute()` transaction boundary
**Test File:** `src/test/java/com/ktbms/iam/admin/LockAccountTest.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-011`
**Oracle Source:** `UC-AUTH-03 E3`

**Preconditions:**

- `FX-IAM-012` audit writer is configured to throw.
- Target account is active and has active session.

**Test Steps:**

1. Act: admin attempts lock.
2. Assert operation fails.
3. Reload account and sessions from DB.

**Expected Result (PASS):**

- Account status remains previous value.
- Sessions remain unchanged.
- Error code `IAM-010` or equivalent audit failure is returned.

**Expected Result (FAIL):**

- Status becomes `LOCKED` even though audit failed.

**Current Status:** `Not written`

### IAM-TC-012 - Unlock account stores reason and writes audit

**Severity:** `HIGH`
**Feature Under Test:** `UnlockAccountUseCase.execute()` / `POST /api/v1/admin/accounts/:id/unlock`
**Test File:** `src/test/java/com/ktbms/iam/admin/UnlockAccountTest.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-012`
**Oracle Source:** `UC-AUTH-04 POST-1..3`, `BR-15`, `MSG04`

**Preconditions:**

- Target account exists with status `LOCKED`.
- Admin has unlock permission.

**Test Steps:**

1. Act: admin unlocks account with reason.
2. Assert status becomes `ACTIVE` or `PENDING_VERIFICATION` according to policy.
3. Assert audit contains actor, reason, timestamp.

**Expected Result (PASS):**

- Response includes `MSG04`.
- Unlock notification event is queued when configured.

**Expected Result (FAIL):**

- Account unlocks without audit reason.

**Current Status:** `Not written`

### IAM-TC-013 - Unlock rejects anonymized account

**Severity:** `CRITICAL`
**Feature Under Test:** `UnlockAccountUseCase.execute()` / `AccountStatusPolicy`
**Test File:** `src/test/java/com/ktbms/iam/admin/UnlockAccountTest.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-013`
**Oracle Source:** `UC-AUTH-04 E2`, `BR-14`

**Preconditions:**

- `FX-IAM-005` anonymized account exists.
- Admin has unlock permission.

**Test Steps:**

1. Act: admin attempts to unlock anonymized account.
2. Assert operation fails.
3. Assert original identifiers remain unavailable.

**Expected Result (PASS):**

- Error code `IAM-011`.
- Account remains `ANONYMIZED`.

**Expected Result (FAIL):**

- Anonymized account becomes active again.

**Current Status:** `Not written`

### IAM-TC-014 - View own profile masks sensitive fields

**Severity:** `HIGH`
**Feature Under Test:** `ViewProfileUseCase.execute()` / `GET /api/v1/me/profile`
**Test File:** `src/test/java/com/ktbms/iam/profile/ViewProfileTest.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-014`
**Oracle Source:** `UC-AUTH-05`, `BR-65`

**Preconditions:**

- User is authenticated and active.

**Test Steps:**

1. Act: call view own profile.
2. Assert allowed fields are returned.
3. Assert sensitive fields such as phone/email/identification references are masked where policy requires.
4. Assert access is logged when policy requires.

**Expected Result (PASS):**

- Response contains only permitted profile data.
- No unauthorized sensitive field is exposed.

**Expected Result (FAIL):**

- Raw sensitive identifiers returned to unauthorized context.

**Current Status:** `Not written`

### IAM-TC-015 - Profile access terminates when account is locked during session

**Severity:** `CRITICAL`
**Feature Under Test:** `TokenValidationMiddleware`, `AccountLockEnforcement`, `GET /api/v1/me/profile`
**Test File:** `src/test/java/com/ktbms/iam/profile/ProfileAccessTest.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-015`
**Oracle Source:** `UC-AUTH-05 E2`, `BR-14`

**Preconditions:**

- User has a valid token issued while account was active.
- Account is locked after token issuance.

**Test Steps:**

1. Arrange old token.
2. Change account status to `LOCKED`.
3. Call protected profile endpoint with old token.

**Expected Result (PASS):**

- Request rejected with forbidden/account inactive response.
- Access is not granted based only on stale JWT.

**Expected Result (FAIL):**

- Old token continues to access profile after account lock.

**Current Status:** `Not written`

### IAM-TC-016 - Update profile accepts editable fields only

**Severity:** `HIGH`
**Feature Under Test:** `UpdateProfileUseCase.execute()` / `PATCH /api/v1/me/profile`
**Test File:** `src/test/java/com/ktbms/iam/profile/UpdateProfileTest.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-016`
**Oracle Source:** `UC-AUTH-06 PRE-3`, `UC-AUTH-06 AF2`, `UC-AUTH-06 E3`

**Preconditions:**

- Actor is authenticated and active.

**Test Steps:**

1. Submit update for editable field such as display name/contact preference.
2. Submit update attempting to change role/account status/protected identity.

**Expected Result (PASS):**

- Editable fields are saved and logged.
- Protected field update is rejected.

**Expected Result (FAIL):**

- User can update own role or account status.

**Current Status:** `Not written`

### IAM-TC-017 - Update profile rejects duplicate contact identity

**Severity:** `HIGH`
**Feature Under Test:** `UpdateProfileUseCase.execute()`
**Test File:** `src/test/java/com/ktbms/iam/profile/UpdateProfileTest.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-017`
**Oracle Source:** `UC-AUTH-06 E2`

**Preconditions:**

- Two active users exist with different emails/phones.

**Test Steps:**

1. User A attempts to update email/phone to User B's value.
2. Assert conflict.

**Expected Result (PASS):**

- Error code `IAM-005`.
- User A profile remains unchanged.

**Expected Result (FAIL):**

- Duplicate email/phone accepted.

**Current Status:** `Not written`

### IAM-TC-018 - Anonymization request requires verified identity and no legal hold

**Severity:** `CRITICAL`
**Feature Under Test:** `RequestAccountAnonymizationUseCase.execute()` / `POST /api/v1/privacy/anonymization-requests`
**Test File:** `src/test/java/com/ktbms/iam/anonymization/AnonymizationRequestTest.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-018`
**Oracle Source:** `UC-AUTH-07 PRE-1..3`, `UC-AUTH-07 E1`, `UC-AUTH-07 E2`

**Preconditions:**

- Requester account exists.
- Legal hold check service is mocked.

**Test Steps:**

1. Submit request with unverified requester identity.
2. Submit request with legal hold active.
3. Submit valid request.

**Expected Result (PASS):**

- Unverified requester is rejected.
- Legal hold conflict is rejected.
- Valid request is created with review/approved status according to policy.

**Expected Result (FAIL):**

- Request bypasses identity verification or legal hold.

**Current Status:** `Not written`

### IAM-TC-019 - Parent anonymization preserves school-managed roster

**Severity:** `CRITICAL`
**Feature Under Test:** `AnonymizationProcessor.process()`
**Test File:** `src/test/java/com/ktbms/iam/anonymization/AnonymizationProcessorTest.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-019`
**Oracle Source:** `UC-AUTH-07 AF1`, `BR-71`, `BR-83`, `BR-84`

**Preconditions:**

- `FX-IAM-008` has parent account, auth identifiers, contact info, ParentChildLink, and school-managed Student roster.
- Valid approved parent anonymization request exists.

**Test Steps:**

1. Act: process parent anonymization request.
2. Assert parent account direct identifiers are anonymized/replaced.
3. Assert ParentChildLink records under parent scope are anonymized.
4. Assert Student roster CCCD/fallback keys are unchanged.
5. Assert audit stores non-identifying reference.

**Expected Result (PASS):**

- Parent-owned scope anonymized.
- School-managed roster remains intact.
- `MSG40` completion event/message available.

**Expected Result (FAIL):**

- Student roster identifiers are anonymized by parent request.
- Audit references contain original PII.

**Current Status:** `Not written`

### IAM-TC-020 - Anonymized account becomes inaccessible and sessions revoked

**Severity:** `CRITICAL`
**Feature Under Test:** `AnonymizationProcessor.process()`, `AccountLockEnforcement`
**Test File:** `src/test/java/com/ktbms/iam/anonymization/AnonymizationProcessorTest.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-020`
**Oracle Source:** `UC-AUTH-07 POST-1..3`, `BR-14`, `BR-71`

**Preconditions:**

- Target user has active session.
- Approved anonymization request exists.

**Test Steps:**

1. Process anonymization.
2. Try login with old credentials.
3. Try protected endpoint with old token.

**Expected Result (PASS):**

- Account status is `ANONYMIZED` or equivalent inaccessible terminal state.
- Active sessions are revoked.
- Old credentials and old token cannot access the system.

**Expected Result (FAIL):**

- Anonymized user can still login or use old session.

**Current Status:** `Not written`

### SECURITY TEST CASES

### IAM-TC-SEC-001 - Stale JWT rejected after account lock/anonymization

**Severity:** `CRITICAL`
**OWASP:** `A01:2021 - Broken Access Control`
**CWE:** `CWE-284 - Improper Access Control`
**Legal:** `SRS Security & Privacy`, `BR-14`, `BR-65`
**Feature Under Test:** `TokenValidationMiddleware`, `AccountLockEnforcement`
**Test File:** `src/test/java/com/ktbms/iam/security/AuthzSecurityIT.java`
**TDD Phase:** `RED - Not written`

**Preconditions:**

- Active user obtains valid JWT.
- Admin locks or anonymizes account after token issuance.

**Test Steps (Attack Simulation):**

1. Use stale JWT to call protected endpoint.
2. Repeat after account anonymization.

**Expected Result (PASS = system safe):**

- Protected endpoint returns `403 Forbidden` or account inactive error.
- No protected data is returned.

**Expected Result (FAIL = vulnerability exists):**

- Stale JWT continues to access profile/child/tour data.

**Current Status:** `Not written`

### IAM-TC-SEC-002 - Login/register rate limit blocks brute force

**Severity:** `HIGH`
**OWASP:** `A07:2021 - Identification and Authentication Failures`
**CWE:** `CWE-307 - Improper Restriction of Excessive Authentication Attempts`
**Feature Under Test:** `RateLimitGuard`, `POST /api/v1/auth/login`, `POST /api/v1/auth/register`
**Test File:** `src/test/java/com/ktbms/iam/security/RateLimitIT.java`
**TDD Phase:** `RED - Not written`

**Preconditions:**

- Rate limit config enabled for QA.

**Test Steps (Attack Simulation):**

1. Send repeated failed login requests above configured threshold.
2. Send repeated duplicate/invalid register attempts above threshold.

**Expected Result (PASS = system safe):**

- API returns `429 Too Many Requests`.
- Failed attempts are logged without plaintext password.

**Expected Result (FAIL = vulnerability exists):**

- Unlimited attempts allowed.

**Current Status:** `Not written`

### IAM-TC-SEC-003 - Logs do not leak password/token/PII

**Severity:** `CRITICAL`
**OWASP:** `A02:2021 - Cryptographic Failures`
**CWE:** `CWE-532 - Insertion of Sensitive Information into Log File`
**Legal:** `SRS Security & Privacy`, `BR-65`, `BR-71`
**Feature Under Test:** `LoggingMiddleware`, `AuditLogWriter`, all IAM endpoints
**Test File:** `src/test/java/com/ktbms/iam/security/PiiLogSecurityTest.java`
**TDD Phase:** `RED - Not written`

**Preconditions:**

- Test logger captures output for login/register/profile/anonymization flows.

**Test Steps (Attack Simulation):**

1. Execute register/login/update profile/anonymization test flows.
2. Scan captured logs for raw password, refresh token, full email, full phone, original identifiers.

**Expected Result (PASS = system safe):**

- No raw password/token/full PII appears in logs.
- Audit log keeps non-identifying references where required.

**Expected Result (FAIL = vulnerability exists):**

- Sensitive values appear in app logs or audit payload.

**Current Status:** `Not written`

### INTEGRATION TEST CASES

### IAM-TC-INT-001 - Register to login to profile happy path

**Severity:** `HIGH`
**Feature Under Test:** `Full flow: register -> login -> get own profile`
**Test File:** `src/test/java/com/ktbms/iam/integration/AuthProfileIT.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-001`, `IAM-COND-006`, `IAM-COND-014`

**Preconditions:**

- PostgreSQL Testcontainer running.
- Prisma schema applied.
- Notification and audit services mocked.

**Test Steps:**

1. Register valid parent account.
2. Login using created account.
3. Call own profile with JWT.
4. Assert DB user/session/audit records.

**Expected Result (PASS):**

- Register returns created account.
- Login returns token/session.
- Profile returns allowed/masked fields.

**Expected Result (FAIL):**

- Any step succeeds without required DB/audit side effect.

**Current Status:** `Not written`

### IAM-TC-INT-002 - Admin lock blocks old token and future login

**Severity:** `CRITICAL`
**Feature Under Test:** `Full flow: login -> admin lock -> stale token protected call -> login retry`
**Test File:** `src/test/java/com/ktbms/iam/integration/AccountLockIT.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-010`, `IAM-COND-021`

**Preconditions:**

- Active user and admin exist.

**Test Steps:**

1. User logs in and gets token.
2. Admin locks user with reason.
3. User calls profile with old token.
4. User attempts login again.

**Expected Result (PASS):**

- Old token rejected.
- New login rejected.
- Audit includes lock actor/reason/timestamp.

**Expected Result (FAIL):**

- Old token remains valid after lock.

**Current Status:** `Not written`

### IAM-TC-INT-003 - Unlock restores login according to policy

**Severity:** `HIGH`
**Feature Under Test:** `Full flow: locked account -> admin unlock -> login`
**Test File:** `src/test/java/com/ktbms/iam/integration/AccountUnlockIT.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-012`

**Preconditions:**

- Locked account exists.
- Admin exists.

**Test Steps:**

1. Confirm locked user cannot login.
2. Admin unlocks with reason.
3. User logs in or is required to reset password according to policy.

**Expected Result (PASS):**

- Unlock writes audit.
- Login allowed only if policy permits immediate active status.

**Expected Result (FAIL):**

- Unlock bypasses policy or misses audit.

**Current Status:** `Not written`

### IAM-TC-INT-004 - Parent anonymization boundary end-to-end

**Severity:** `CRITICAL`
**Feature Under Test:** `Full flow: request anonymization -> approve/process -> verify boundaries`
**Test File:** `src/test/java/com/ktbms/iam/integration/AnonymizationIT.java`
**TDD Phase:** `RED - Not written`
**Condition Ref:** `IAM-COND-018`, `IAM-COND-019`, `IAM-COND-020`

**Preconditions:**

- Parent account, ParentChildLink, and school-managed Student roster seeded.
- Admin/privacy approval path mocked or available.

**Test Steps:**

1. Parent submits anonymization request.
2. Admin/privacy workflow approves request.
3. Processor anonymizes approved parent-owned scope.
4. Verify account inaccessible.
5. Verify Student roster unchanged.

**Expected Result (PASS):**

- Parent account identifiers removed/replaced.
- ParentChildLink anonymized according to policy.
- Student roster identifiers unchanged.
- Audit contains non-identifying reference.

**Expected Result (FAIL):**

- School roster modified by parent request.
- Original parent identifiers remain exposed.

**Current Status:** `Not written`

---

## 5. Red-Green-Refactor Tracker

| TC ID                   | Test File                                                                     | RED confirmed | GREEN commit | REFACTOR note |
| ----------------------- | ----------------------------------------------------------------------------- | ------------- | ------------ | ------------- |
| `IAM-TC-001`          | `src/test/java/com/ktbms/iam/auth/RegisterAccountTest.java`                 | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-002`          | `src/test/java/com/ktbms/iam/auth/RegisterAccountTest.java`                 | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-003`          | `src/test/java/com/ktbms/iam/domain/PasswordPolicyTest.java`                | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-004`          | `src/test/java/com/ktbms/iam/auth/RegisterAccountTest.java`                 | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-005`          | `src/test/java/com/ktbms/iam/auth/OAuthAuthTest.java`                       | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-006`          | `src/test/java/com/ktbms/iam/auth/LoginTest.java`                           | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-007`          | `src/test/java/com/ktbms/iam/auth/LoginTest.java`                           | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-008`          | `src/test/java/com/ktbms/iam/auth/AccountStatusTest.java`                   | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-009`          | `src/test/java/com/ktbms/iam/admin/LockAccountTest.java`                    | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-010`          | `src/test/java/com/ktbms/iam/admin/LockAccountTest.java`                    | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-011`          | `src/test/java/com/ktbms/iam/admin/LockAccountTest.java`                    | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-012`          | `src/test/java/com/ktbms/iam/admin/UnlockAccountTest.java`                  | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-013`          | `src/test/java/com/ktbms/iam/admin/UnlockAccountTest.java`                  | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-014`          | `src/test/java/com/ktbms/iam/profile/ViewProfileTest.java`                  | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-015`          | `src/test/java/com/ktbms/iam/profile/ProfileAccessTest.java`                | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-016`          | `src/test/java/com/ktbms/iam/profile/UpdateProfileTest.java`                | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-017`          | `src/test/java/com/ktbms/iam/profile/UpdateProfileTest.java`                | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-018`          | `src/test/java/com/ktbms/iam/anonymization/AnonymizationRequestTest.java`   | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-019`          | `src/test/java/com/ktbms/iam/anonymization/AnonymizationProcessorTest.java` | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-020`          | `src/test/java/com/ktbms/iam/anonymization/AnonymizationProcessorTest.java` | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-SEC-001..003` | `src/test/java/com/ktbms/iam/security/**/*IT.java`                          | `[ ]`       | `TBD`      | `TBD`       |
| `IAM-TC-INT-001..004` | `src/test/java/com/ktbms/iam/integration/**/*IT.java`                       | `[ ]`       | `TBD`      | `TBD`       |

### 5.1 Red Gate Protocol (CASE 2.0 - GATE-2)

Truoc khi implement, thay production use cases bang throw stub va chay toan bo test suite. Moi TC phai fail dung ly do.

**Stub cho Red Phase:**

```java
// RegisterAccountUseCase.java
@Service
public class RegisterAccountUseCase {
    public RegisterResult execute(RegisterAccountInput input) {
        throw new UnsupportedOperationException("Not implemented - Red Phase stub");
    }
}

// LoginUseCase.java
@Service
public class LoginUseCase {
    public AuthSessionOutput execute(LoginInput input) {
        throw new UnsupportedOperationException("Not implemented - Red Phase stub");
    }
}

// LockAccountUseCase.java
@Service
public class LockAccountUseCase {
    public LockResult execute(LockAccountInput input) {
        throw new UnsupportedOperationException("Not implemented - Red Phase stub");
    }
}

// UnlockAccountUseCase.java
@Service
public class UnlockAccountUseCase {
    public UnlockResult execute(LockAccountInput input) {
        throw new UnsupportedOperationException("Not implemented - Red Phase stub");
    }
}

// ViewProfileUseCase.java
@Service
public class ViewProfileUseCase {
    public Map<String, Object> execute(UUID actorUserId) {
        throw new UnsupportedOperationException("Not implemented - Red Phase stub");
    }
}

// UpdateProfileUseCase.java
@Service
public class UpdateProfileUseCase {
    public Map<String, Object> execute(UpdateProfileInput input) {
        throw new UnsupportedOperationException("Not implemented - Red Phase stub");
    }
}

// RequestAccountAnonymizationUseCase.java
@Service
public class RequestAccountAnonymizationUseCase {
    public AnonymizationRequestResult execute(AnonymizationRequestInput input) {
        throw new UnsupportedOperationException("Not implemented - Red Phase stub");
    }
}
```

**Red Gate Verification:**

| TC ID                   | Stub Result                                   | Expected | Actual                | Root Cause neu PASS bat thuong                                           |
| ----------------------- | --------------------------------------------- | -------- | --------------------- | ------------------------------------------------------------------------ |
| `IAM-TC-001..020`     | `throw('Not implemented - Red Phase stub')` | `FAIL` | `[ ] FAIL [ ] PASS` | `[ ] Tautology [ ] Shared state [ ] Hallucinated import`               |
| `IAM-TC-SEC-001..003` | `throw` or disabled guard stub              | `FAIL` | `[ ] FAIL [ ] PASS` | `[ ] Tautology [ ] Weak assertion [ ] Wrong mock`                      |
| `IAM-TC-INT-001..004` | `throw`                                     | `FAIL` | `[ ] FAIL [ ] PASS` | `[ ] Route not wired [ ] Missing assertion [ ] Test bypasses use case` |

**Red Gate Evidence:**

- Stub commit hash: `TBD`
- Tat ca FAIL? `[ ] Yes` -> GATE-2 PASS -> tiep tuc implement
- Log file: `04-Implement/test-evidence/iam-auth-red-gate.log`

---

## 6. Entry / Exit Criteria

### Entry Criteria

- [ ] SRS `UC-AUTH-01..07` duoc baseline.
- [ ] Technical spec hoac implementation plan cho IAM duoc review.
- [ ] Schema/entity cho `User`, `Role`, `UserRole`, `UserSession`, `PasswordResetToken`, `DataAnonymizationRequest`, `AuditLog` duoc xac nhan.
- [ ] Audit writer contract san sang de mock.
- [ ] OAuth provider adapter co mock strategy.
- [ ] Test fixtures `FX-IAM-001..012` duoc tao bang synthetic data.
- [ ] DPO review scope cho anonymization va PII logging.

### Exit Criteria

- [ ] Tat ca unit tests `IAM-TC-001..020` pass.
- [ ] Tat ca security tests `IAM-TC-SEC-001..003` pass.
- [ ] Tat ca integration tests `IAM-TC-INT-001..004` pass.
- [ ] Test coverage >= 80% lines cho IAM files moi tao.
- [ ] Khong co skipped tests cho P0 flows.
- [ ] `./mvnw test` pass.
- [ ] `./mvnw verify -P integration` pass.
- [ ] Refresh token/password khong xuat hien plaintext trong DB/log assertions.
- [ ] Lock/unlock audit co actor, reason, timestamp.
- [ ] Parent anonymization khong sua school-managed Student roster.
- [ ] RED Gate duoc xac nhan truoc GREEN.

### Suspension Criteria

- Audit service contract chua co hoac khong mock duoc.
- Schema migration cho IAM/DataAnonymization chua duoc approve.
- OAuth provider policy chua ro cho role mapping.
- Phat hien conflict giua parent anonymization va legal/school ownership boundary can DPO/Principal Architect quyet dinh.
- CI bi broken boi module khac, khong the xac minh ket qua.

---

## 7. Rollback Plan

```bash
# Dev/test rollback only - khong chay tren production neu chua co approval

# Reset Flyway schema va re-apply migrations (dev only)
./mvnw flyway:clean flyway:migrate

# Revert implementation files neu can trong dev branch
git restore --source=HEAD -- src/main/java/com/ktbms/iam
git restore --source=HEAD -- src/test/java/com/ktbms/iam
```

Rollback policy:

- Khong xoa audit evidence hoac anonymization request da tao trong shared/staging data neu dang duoc review.
- Neu test phat hien parent anonymization cham sai school roster, dung processor va tao fix-forward migration/reconciliation script.
- Gap van de trang thai `OPEN` cho den khi RED/GREEN evidence duoc cap nhat.

---

## 8. CASE 2.0 Anti-Pattern Detection (AI-Assisted TCs)

| AP-ID         | Anti-Pattern             | Dau hieu trong TDD spec                                                        | Check   | Gate chan |
| ------------- | ------------------------ | ------------------------------------------------------------------------------ | ------- | --------- |
| `AP-AI-001` | Unconstrained Generation | TC khong reference `UC-AUTH`, `BR`, `FR`, hoac message source            | `[ ]` | `G-0`   |
| `AP-AI-002` | Green-from-Birth         | Test pass voi throw stub o Red Gate                                            | `[ ]` | `G-2`   |
| `AP-AI-003` | Implicit Decision        | Test assume architecture/token/audit behavior khong co trong SRS/spec          | `[ ]` | `G-1`   |
| `AP-AI-004` | Layer Violation          | Controller test assert business logic noi bo thay vi use case/service contract | `[ ]` | `G-4`   |
| `AP-AI-005` | Hallucinated Contract    | Test import service/type khong ton tai trong codebase/spec                     | `[ ]` | `G-3`   |

**Ket qua review:**

- [ ] Khong phat hien anti-pattern nao -> TDD spec approved
- [ ] Phat hien AP -> ghi vao bang duoi -> fix truoc khi implement

| AP detected | TC ID   | Mo ta   | Fix action | Fixed?  |
| ----------- | ------- | ------- | ---------- | ------- |
| `TBD`     | `TBD` | `TBD` | `TBD`    | `[ ]` |

---

## Appendix A - UC to Test Coverage Matrix

| UC                                                | Covered Test Cases                                                                                                             |
| ------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| `UC-AUTH-01 Register Account`                   | `IAM-TC-001`, `IAM-TC-002`, `IAM-TC-003`, `IAM-TC-004`, `IAM-TC-005`, `IAM-TC-INT-001`                             |
| `UC-AUTH-02 Login`                              | `IAM-TC-006`, `IAM-TC-007`, `IAM-TC-008`, `IAM-TC-SEC-001`, `IAM-TC-SEC-002`, `IAM-TC-INT-001`, `IAM-TC-INT-002` |
| `UC-AUTH-03 Lock Account`                       | `IAM-TC-009`, `IAM-TC-010`, `IAM-TC-011`, `IAM-TC-SEC-001`, `IAM-TC-INT-002`                                         |
| `UC-AUTH-04 Unlock Account`                     | `IAM-TC-012`, `IAM-TC-013`, `IAM-TC-INT-003`                                                                             |
| `UC-AUTH-05 View Profile`                       | `IAM-TC-014`, `IAM-TC-015`, `IAM-TC-INT-001`                                                                             |
| `UC-AUTH-06 Update Profile`                     | `IAM-TC-016`, `IAM-TC-017`, `IAM-TC-SEC-003`                                                                             |
| `UC-AUTH-07 Request Account Data Anonymization` | `IAM-TC-018`, `IAM-TC-019`, `IAM-TC-020`, `IAM-TC-SEC-001`, `IAM-TC-SEC-003`, `IAM-TC-INT-004`                     |

## Appendix B - Message Coverage

| Message ID | Source Meaning                 | Covered By                                         |
| ---------- | ------------------------------ | -------------------------------------------------- |
| `MSG03`  | Account locked successfully    | `IAM-TC-010`, `IAM-TC-INT-002`                 |
| `MSG04`  | Account unlocked successfully  | `IAM-TC-012`, `IAM-TC-INT-003`                 |
| `MSG05`  | Incorrect username or password | `IAM-TC-007`                                     |
| `MSG40`  | Account anonymized             | `IAM-TC-019`, `IAM-TC-020`, `IAM-TC-INT-004` |
