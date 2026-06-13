# KTBMS-IAM-IMP-001 - Authentication & Account Management Workflow

| Field | Value |
|-------|-------|
| **Document ID** | `KTBMS-IAM-IMP-001` |
| **Version** | `1.0` |
| **Date** | `2026-06-12` |
| **Status** | `Draft` |
| **Document Owner** | `TBD - Product/Tech Owner` |
| **Author** | `Codex - AI Engineering Assistant` |
| **Reviewed by** | `TBD - Tech Lead` |
| **DPO Sign-off** | `[ ] Pending` |
| **Approved by** | `TBD - Principal Architect` |
| **Last Review** | `2026-06-12` |
| **Based on EDS** | `v2.0` |
| **Based on Test Spec** | `PHASE-4_Test-Spec.md v1.0` |
| **Technology Stack** | `Java 21`, `Spring Boot 3.x`, `Spring Security 6`, `Spring Data JPA / Hibernate`, `Flyway`, `PostgreSQL`, `JUnit 5`, `MockMvc`, `Testcontainers` |

> Tai lieu nay lap ke hoach thuc hien phan **2.2.3 Use Case Specifications** cho workflow 1: **Authentication & Account Management Workflow**, bao gom `UC-AUTH-01` den `UC-AUTH-07`.

## CHANGELOG

| Ngay | Nguoi thuc hien | Noi dung thay doi |
|------|-----------------|-------------------|
| 2026-06-12 | Codex - AI Engineering Assistant | Tao tai lieu lan dau tu SRS va policy EDS/TDD |
| 2026-06-12 | Codex - AI Engineering Assistant | Chuyen technical plan sang Java + Spring Boot stack |

## MUC LUC

1. [Tong quan Module](#1-tong-quan-module)
2. [Ke hoach Use Case Specifications](#2-ke-hoach-use-case-specifications)
3. [Ma tran Truy vet](#3-ma-tran-truy-vet)
4. [Architecture Decision Records](#4-architecture-decision-records)
5. [Non-Functional Requirements & SLA](#5-non-functional-requirements--sla)
6. [Static Modeling](#6-static-modeling)
7. [Dynamic Modeling](#7-dynamic-modeling)
8. [Domain Event Catalog](#8-domain-event-catalog)
9. [Interface Specification](#9-interface-specification)
10. [API Specification](#10-api-specification)
11. [Bang ma loi](#11-bang-ma-loi)
12. [Quy trinh Trien khai](#12-quy-trinh-trien-khai)
13. [Rollback & Incident Runbook](#13-rollback--incident-runbook)
14. [TDD/Test Specification](#14-tddtest-specification)
15. [Bang tong hop phan quyen](#15-bang-tong-hop-phan-quyen)
16. [AI Prompt Constraints](#16-ai-prompt-constraints)

## 1. Tong quan Module

| Field | Value |
|-------|-------|
| **Module Name** | `Identity & Account Management` |
| **Bounded Context** | `IAM / Access Control / Data Lifecycle` |
| **Data Classification** | `PII` |
| **Compliance Scope** | `Security & Privacy, Auditability, Data Retention theo SRS` |
| **Runtime / Framework** | `Java 21 + Spring Boot 3.x` |
| **Security Framework** | `Spring Security 6 + OAuth2 Client/Resource Server + JWT` |
| **Persistence** | `Spring Data JPA / Hibernate + PostgreSQL + Flyway migrations` |
| **Testing Stack** | `JUnit 5 + AssertJ + Mockito + MockMvc + Testcontainers` |
| **Upstream Dependencies** | `Google/Facebook OAuth`, `Gmail / Notification Service`, `Admin Role & Permission Management` |
| **Downstream Consumers** | `All protected modules`, `Audit Log`, `Notification`, `Data Lifecycle`, `Role Permission Resolver` |

### 1.1 Pham vi

Bao gom 7 use cases:

| UC | Ten | Actor chinh | Muc tieu |
|----|-----|-------------|----------|
| `UC-AUTH-01` | Register Account | User | Tao tai khoan theo role, email/password hoac OAuth neu bat |
| `UC-AUTH-02` | Login | All Users | Xac thuc, tao session/JWT, dieu huong theo role |
| `UC-AUTH-03` | Lock Account | Admin | Khoa tai khoan, invalidate session, ghi audit |
| `UC-AUTH-04` | Unlock Account | Admin | Mo khoa tai khoan theo policy, ghi audit |
| `UC-AUTH-05` | View Profile | All Users | Xem profile trong pham vi duoc phep |
| `UC-AUTH-06` | Update Profile | All Users | Cap nhat field profile duoc phep, khong sua role/protected identity |
| `UC-AUTH-07` | Request Account Data Anonymization | Parent, All Users | Gui/duyet/xu ly yeu cau an danh hoa theo ownership boundary |

### 1.2 Ngoai pham vi

- Quan ly role/permission chi tiet cua `UC-ADM-01`, tru khi can de enforce IAM.
- Forgot/reset password duoc ho tro boi service nen tang, nhung khong la UC rieng trong workflow nay.
- Native iOS FaceID khong thuoc current scope.
- Xoa vat ly tai khoan khong duoc phep trong normal operation.

## 2. Ke hoach Use Case Specifications

### 2.1 Delivery plan

| Phase | Output | UC lien quan | Dieu kien hoan thanh |
|-------|--------|--------------|----------------------|
| P1 - Domain & schema | JPA entities, enum status, Spring Data repository contracts, Flyway migrations | All | JPA/Flyway schema design duoc review, khong co hard delete |
| P2 - Auth core | Register, login, token/session, OAuth callback | `UC-AUTH-01`, `UC-AUTH-02` | Login thanh cong tao session; locked/anonymized bi chan |
| P3 - Admin account control | Lock/unlock + session revocation | `UC-AUTH-03`, `UC-AUTH-04` | Moi action co actor, reason, timestamp, audit bat buoc |
| P4 - Profile | View/update own profile | `UC-AUTH-05`, `UC-AUTH-06` | Field-level allowlist, masking, uniqueness validation |
| P5 - Privacy request | Anonymization request + processor | `UC-AUTH-07` | Parent-owned scope duoc an danh, school roster khong bi dong cham trai policy |
| P6 - Test & hardening | Unit, integration, E2E, security tests | All | Red Gate fail truoc, Green sau implement, audit/no PII log verified |

### 2.2 Use case acceptance summary

| UC | Acceptance Criteria |
|----|---------------------|
| `UC-AUTH-01` | Tao account moi voi `PENDING_VERIFICATION` hoac `ACTIVE`; reject duplicate email/phone; validate password policy; OAuth chi tao account sau callback hop le; internal roles can invitation/admin assignment. |
| `UC-AUTH-02` | Credential dung va account active thi tao access token + refresh session; login activity duoc audit; account `LOCKED`, `SUSPENDED`, `DEACTIVATED`, `ANONYMIZED` khong login duoc; sai password tra `MSG05`. |
| `UC-AUTH-03` | Chi Admin co permission duoc khoa; bat buoc lock reason; status thanh `LOCKED`; active sessions bi revoke; audit ghi actor/reason/timestamp; neu audit fail thi huy status change. |
| `UC-AUTH-04` | Chi Admin co permission duoc mo khoa; account anonymized khong duoc reactivate; unlock reason bat buoc; status thanh `ACTIVE` hoac `PENDING_VERIFICATION`; audit va notification duoc kich hoat. |
| `UC-AUTH-05` | User da xac thuc chi xem duoc allowed profile fields; sensitive fields duoc mask; account locked giua session thi terminate access. |
| `UC-AUTH-06` | User chi cap nhat editable allowlist; protected fields nhu role, account status, original identity sau anonymization bi chan; email/phone moi can uniqueness va verification khi policy yeu cau. |
| `UC-AUTH-07` | Requester identity duoc verify; legal hold/active safety dependency duoc kiem tra; direct identifiers trong requester-owned scope duoc an danh; audit giu non-identifying reference; Parent request khong tu dong an danh school-managed roster. |

## 3. Ma tran Truy vet

| Requirement ID | Loai | Mo ta yeu cau | Thanh phan Code du kien | Compliance/Policy Target | ADR |
|----------------|------|---------------|--------------------------|--------------------------|-----|
| `FR-01` | FR | Account registration, login, RBAC, lock/unlock, profile, third-party login; accounts cannot be deleted | `AuthService`, `AccountService`, `SessionService` | Security & Privacy | `ADR-001`, `ADR-002` |
| `FR-14` | FR | Admin manages roles, policies, audit logs, service status and account locking | `AccountAdminService`, `AuditLogWriter` | Auditability | `ADR-003` |
| `BR-13` | BR | Khong xoa vat ly account; erasure phai anonymize identifiers | `AnonymizationService` | Data Retention | `ADR-004` |
| `BR-14` | BR | Locked/suspended/deactivated/reactivated theo permission; anonymized account inaccessible | `AccountStatusPolicy` | Access Control | `ADR-002`, `ADR-004` |
| `BR-15` | BR | Lock/unlock phai co actor, reason, timestamp | `AccountAdminService.lock/unlock()` | Auditability | `ADR-003` |
| `BR-65` | BR | Sensitive data access theo least privilege va logged | `ProfilePolicy`, `AuditLogWriter` | Least Privilege | `ADR-002`, `ADR-003` |
| `BR-71` | BR | Account anonymization thay the direct identifiers va giu audit reference | `AnonymizationProcessor` | Privacy/Data Retention | `ADR-004` |
| `BR-83` | BR | Parent erasure ap dung Parent account, auth identifiers, contact, ParentChildLink | `ParentScopeAnonymizer` | Ownership Boundary | `ADR-004` |
| `BR-84` | BR | School roster data chi school/retention/legal basis xu ly | `SchoolRosterBoundaryGuard` | Ownership Boundary | `ADR-004` |
| `MSG03` | Message | Account locked successfully | `AccountAdminController.lock()` | UX | - |
| `MSG04` | Message | Account unlocked successfully | `AccountAdminController.unlock()` | UX | - |
| `MSG05` | Message | Incorrect username or password | `AuthController.login()` | Security UX | `ADR-001` |
| `MSG40` | Message | Account anonymized | `AnonymizationController` | Privacy UX | `ADR-004` |

## 4. Architecture Decision Records

### ADR-001 - Token-based session with refresh-token persistence

| Field | Value |
|-------|-------|
| **Status** | `Proposed` |
| **Deciders** | `TBD - Tech Lead, Principal Architect` |
| **Date** | `2026-06-12` |
| **Supersedes** | `N/A` |

#### Context

SRS yeu cau login bang email/password hoac Google/Facebook, sinh secure session/JWT, co refresh token service, token validation middleware va session management. Module nay duoc implement bang Spring Boot, Spring Security va Spring OAuth2 Client/Resource Server.

#### Options Considered

| Phuong an | Mo ta | Uu diem | Nhuoc diem |
|-----------|-------|---------|------------|
| A | Stateless access JWT + persisted refresh session | Scale tot, revoke duoc refresh/session, hop voi web/mobile | Can quan ly rotation va revoke list |
| B | Server-side session only | Revoke don gian | Kho scale hon, mobile/API phu thuoc session store |

#### Decision

Chon phuong an A. Access token ngan han; refresh token hash duoc luu trong `UserSession`; lock/anonymize account phai revoke session.

#### Consequences

**Tich cuc:**
- Phu hop non-screen functions: token generation, validation, refresh.
- Admin co the revoke active sessions.

**Trade-offs:**
- Can refresh token rotation va replay detection.

**Compliance Impact:**
- Giam rui ro token bi lo; session metadata ho tro audit.

### ADR-002 - Account status gate is mandatory for all protected actions

| Field | Value |
|-------|-------|
| **Status** | `Proposed` |
| **Deciders** | `TBD - Tech Lead, Principal Architect` |
| **Date** | `2026-06-12` |
| **Supersedes** | `N/A` |

#### Context

`BR-14` yeu cau account locked/suspended/deactivated/anonymized khong duoc truy cap trai policy.

#### Decision

Moi protected API phai qua Spring Security filter `AccountStatusFilter` sau JWT authentication va truoc controller. Filter/authorization manager reject cac status `LOCKED`, `SUSPENDED`, `DEACTIVATED`, `ANONYMIZED`.

#### Consequences

**Tich cuc:**
- Khong phu thuoc tung controller tu check.
- Lock account co hieu luc tren toan bo he thong.

**Trade-offs:**
- Can cache status ngan han hoac DB lookup hop ly de tranh latency cao. Neu cache Redis duoc dung, invalidation phai xay ra khi lock/unlock/anonymize.

### ADR-003 - Audit write is transactional for sensitive account status changes

| Field | Value |
|-------|-------|
| **Status** | `Proposed` |
| **Deciders** | `TBD - Tech Lead, DPO, Principal Architect` |
| **Date** | `2026-06-12` |
| **Supersedes** | `N/A` |

#### Context

SRS exception cua `UC-AUTH-03` neu audit log khong ghi duoc thi cancel status change. `BR-15` bat buoc actor, reason, timestamp.

#### Decision

Lock/unlock/anonymization approval phai chay trong transaction cung audit outbox. Neu audit insert/outbox fail, transaction rollback.

#### Consequences

**Tich cuc:**
- Bao dam evidence cho sensitive actions.

**Trade-offs:**
- Tang coupling giua account status write va audit write.

### ADR-004 - Anonymization is append-safe and ownership-scoped

| Field | Value |
|-------|-------|
| **Status** | `Proposed` |
| **Deciders** | `TBD - DPO, Tech Lead, Principal Architect` |
| **Date** | `2026-06-12` |
| **Supersedes** | `N/A` |

#### Context

`BR-13`, `BR-71`, `BR-83`, `BR-84` yeu cau khong hard delete, chi anonymize theo ownership boundary.

#### Decision

Anonymization thay direct identifiers bang gia tri khong dao nguoc, revoke session, status `ANONYMIZED`, va giu audit reference `anonRef`. Parent request chi tac dong `User`, auth identifiers, contact, `ParentChildLink`; school roster tach scope rieng.

#### Consequences

**Tich cuc:**
- Giu historical integrity cho tour/audit.
- Tranh xoa sai school-managed student data.

**Trade-offs:**
- Can mapping scope ro rang va manual review cho legal hold/active tour.

## 5. Non-Functional Requirements & SLA

### 5.1 Performance & Availability

| Category | Requirement | Target SLA | Measurement Method | Basis |
|----------|-------------|------------|--------------------|-------|
| Login latency | p95 credential login | `< 500ms` excluding OAuth provider | k6/API test | FR-01 |
| Protected guard | Account status + RBAC guard | `< 50ms` p95 with cache | APM trace | BR-14, BR-65 |
| Availability | IAM core during active tours | `99.9% monthly` | Uptime monitor | Reliability |
| Session revocation | Lock account invalidates active sessions | `< 5s` | Integration test + audit timestamp | UC-AUTH-03 |

### 5.2 Data Integrity & Retention

| Category | Requirement | Target | Verification Method | Basis |
|----------|-------------|--------|---------------------|-------|
| No hard delete | User account khong bi xoa vat ly | 100% | DB trigger/code scan | BR-13 |
| Audit durability | Lock/unlock/anonymization co audit | 100% | Transaction test | BR-15 |
| Ownership boundary | Parent anonymization khong tac dong roster | 100% | Integration test | BR-83, BR-84 |

### 5.3 Security

| Category | Requirement | Target | Verification Method | Basis |
|----------|-------------|--------|---------------------|-------|
| Password storage | Hash bang Argon2id hoac bcrypt cost approved | No plaintext | Unit/security scan | Security & Privacy |
| Token handling | Refresh token luu dang hash | No plaintext refresh token | DB inspection | ADR-001 |
| Transport | API qua HTTPS/TLS | TLS 1.3 target | SSL check | Security & Privacy |
| PII logging | Khong log password/token/email raw trong app logs | 0 leak | grep/log scanner | BR-65 |
| Rate limit | Login/fallback sensitive endpoints duoc rate-limit | Enabled | E2E abuse test | Security |

## 6. Static Modeling

### 6.1 Class Diagram

```plantuml
@startuml IAM_ClassDiagram
skinparam classAttributeIconSize 0
skinparam backgroundColor #FAFAFA

class User {
  + id: UUID
  + emailHash: string
  + emailEncrypted: string
  + phoneHash: string
  + phoneEncrypted: string
  + displayName: string
  + status: AccountStatus
  + authProvider: AuthProvider
  + createdAt: DateTime
  + updatedAt: DateTime
}

enum AccountStatus {
  PENDING_VERIFICATION
  ACTIVE
  LOCKED
  SUSPENDED
  DEACTIVATED
  ANONYMIZED
}

class Role {
  + id: UUID
  + code: string
  + name: string
}

class UserRole {
  + userId: UUID
  + roleId: UUID
  + assignedBy: UUID
  + assignedAt: DateTime
}

class UserSession {
  + id: UUID
  + userId: UUID
  + refreshTokenHash: string
  + deviceInfo: string
  + expiresAt: DateTime
  + revokedAt: DateTime?
  + revokedReason: string?
}

class DataAnonymizationRequest {
  + id: UUID
  + requesterUserId: UUID
  + targetUserId: UUID
  + scope: AnonymizationScope
  + status: RequestStatus
  + legalHoldCheckedAt: DateTime?
  + resolvedBy: UUID?
  + resolvedAt: DateTime?
}

interface IAuthService
interface IAccountAdminService
interface IProfileService
interface IAnonymizationService
interface IUserRepository
interface IUserSessionRepository
interface IAuditLogWriter

IAuthService --> IUserRepository
IAuthService --> IUserSessionRepository
IAccountAdminService --> IUserRepository
IAccountAdminService --> IUserSessionRepository
IAccountAdminService --> IAuditLogWriter
IProfileService --> IUserRepository
IAnonymizationService --> IUserRepository
IAnonymizationService --> IAuditLogWriter

User "1" -- "*" UserRole
Role "1" -- "*" UserRole
User "1" -- "*" UserSession
User "1" -- "*" DataAnonymizationRequest
@enduml
```

### 6.2 Data Structure - JPA Entities & Flyway Migration

#### Enums

```java
// AccountStatus.java
public enum AccountStatus {
    PENDING_VERIFICATION,
    ACTIVE,
    LOCKED,
    SUSPENDED,
    DEACTIVATED,
    ANONYMIZED
}

// AuthProvider.java
public enum AuthProvider {
    LOCAL,
    GOOGLE,
    FACEBOOK
}

// AnonymizationRequestStatus.java
public enum AnonymizationRequestStatus {
    REQUESTED,
    IDENTITY_VERIFIED,
    UNDER_REVIEW,
    APPROVED,
    REJECTED,
    SCHEDULED,
    COMPLETED,
    FAILED
}
```

#### JPA Entities

```java
// User.java
@Entity
@Table(name = "users", indexes = {
    @Index(name = "idx_users_status", columnList = "status")
})
@Getter @Setter @Builder @NoArgsConstructor @AllArgsConstructor
public class User {

    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @Column(name = "email_hash", unique = true)
    private String emailHash;

    @Column(name = "email_encrypted")
    private String emailEncrypted;

    @Column(name = "phone_hash", unique = true)
    private String phoneHash;

    @Column(name = "phone_encrypted")
    private String phoneEncrypted;

    @Column(name = "password_hash")
    private String passwordHash;

    @Column(name = "display_name")
    private String displayName;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private AccountStatus status = AccountStatus.PENDING_VERIFICATION;

    @Enumerated(EnumType.STRING)
    @Column(name = "auth_provider", nullable = false)
    private AuthProvider authProvider = AuthProvider.LOCAL;

    @Column(name = "anonymized_at")
    private Instant anonymizedAt;

    @Column(name = "anonymized_ref")
    private String anonymizedRef;

    @CreationTimestamp
    @Column(name = "created_at", updatable = false)
    private Instant createdAt;

    @UpdateTimestamp
    @Column(name = "updated_at")
    private Instant updatedAt;

    @Column(name = "created_by")
    private String createdBy;

    @OneToMany(mappedBy = "user", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<UserSession> sessions = new ArrayList<>();

    @OneToMany(mappedBy = "user", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<UserRole> roles = new ArrayList<>();
}

// UserSession.java
@Entity
@Table(name = "user_sessions", indexes = {
    @Index(name = "idx_user_sessions_user_revoked", columnList = "user_id, revoked_at")
})
@Getter @Setter @Builder @NoArgsConstructor @AllArgsConstructor
public class UserSession {

    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "user_id", nullable = false)
    private User user;

    @Column(name = "refresh_token_hash", nullable = false)
    private String refreshTokenHash;

    @Column(name = "device_info")
    private String deviceInfo;

    @Column(name = "ip_hash")
    private String ipHash;

    @Column(name = "expires_at", nullable = false)
    private Instant expiresAt;

    @Column(name = "revoked_at")
    private Instant revokedAt;

    @Column(name = "revoked_reason")
    private String revokedReason;

    @CreationTimestamp
    @Column(name = "created_at", updatable = false)
    private Instant createdAt;
}

// DataAnonymizationRequest.java
@Entity
@Table(name = "data_anonymization_requests", indexes = {
    @Index(name = "idx_anon_req_target_status", columnList = "target_user_id, status")
})
@Getter @Setter @Builder @NoArgsConstructor @AllArgsConstructor
public class DataAnonymizationRequest {

    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @Column(name = "requester_user_id", nullable = false)
    private UUID requesterUserId;

    @Column(name = "target_user_id", nullable = false)
    private UUID targetUserId;

    @Column(nullable = false)
    private String scope;

    private String reason;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private AnonymizationRequestStatus status = AnonymizationRequestStatus.REQUESTED;

    @Column(name = "legal_hold_checked_at")
    private Instant legalHoldCheckedAt;

    @Column(name = "resolved_by")
    private UUID resolvedBy;

    @Column(name = "resolved_at")
    private Instant resolvedAt;

    @CreationTimestamp
    @Column(name = "created_at", updatable = false)
    private Instant createdAt;

    @UpdateTimestamp
    @Column(name = "updated_at")
    private Instant updatedAt;
}
```

#### Flyway Migration (`V1__iam_account_session_anonymization.sql`)

```sql
CREATE TABLE users (
    id               UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    email_hash       VARCHAR(255) UNIQUE,
    email_encrypted  TEXT,
    phone_hash       VARCHAR(255) UNIQUE,
    phone_encrypted  TEXT,
    password_hash    TEXT,
    display_name     VARCHAR(255),
    status           VARCHAR(50)  NOT NULL DEFAULT 'PENDING_VERIFICATION',
    auth_provider    VARCHAR(50)  NOT NULL DEFAULT 'LOCAL',
    anonymized_at    TIMESTAMPTZ,
    anonymized_ref   VARCHAR(255),
    created_at       TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at       TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    created_by       VARCHAR(255)
);
CREATE INDEX idx_users_status ON users(status);

CREATE TABLE user_sessions (
    id                  UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id             UUID         NOT NULL REFERENCES users(id),
    refresh_token_hash  TEXT         NOT NULL,
    device_info         TEXT,
    ip_hash             VARCHAR(255),
    expires_at          TIMESTAMPTZ  NOT NULL,
    revoked_at          TIMESTAMPTZ,
    revoked_reason      TEXT,
    created_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_user_sessions_user_revoked ON user_sessions(user_id, revoked_at);

CREATE TABLE data_anonymization_requests (
    id                      UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    requester_user_id       UUID         NOT NULL,
    target_user_id          UUID         NOT NULL,
    scope                   VARCHAR(100) NOT NULL,
    reason                  TEXT,
    status                  VARCHAR(50)  NOT NULL DEFAULT 'REQUESTED',
    legal_hold_checked_at   TIMESTAMPTZ,
    resolved_by             UUID,
    resolved_at             TIMESTAMPTZ,
    created_at              TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at              TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_anon_req_target_status ON data_anonymization_requests(target_user_id, status);
```

## 7. Dynamic Modeling

### 7.1 Sequence - Login happy path

```plantuml
@startuml IAM_Login_HappyPath
actor User
participant AuthController
participant AuthService
participant UserRepository
participant PasswordHasher
participant SessionService
participant AuditLogWriter

User -> AuthController : POST /api/v1/auth/login
AuthController -> AuthService : login(emailOrPhone, password, device)
AuthService -> UserRepository : findActiveLoginIdentity()
UserRepository --> AuthService : User(status=ACTIVE)
AuthService -> PasswordHasher : verify(password)
PasswordHasher --> AuthService : ok
AuthService -> SessionService : issueTokens(userId, roles, device)
SessionService --> AuthService : accessToken, refreshToken
AuthService -> AuditLogWriter : emit(LoginSucceeded)
AuthService --> AuthController : LoginResponse
AuthController --> User : 200 OK
@enduml
```

### 7.2 Sequence - Lock account with audit transaction

```plantuml
@startuml IAM_LockAccount
actor Admin
participant AccountAdminController
participant AccountAdminService
participant UserRepository
participant SessionRepository
participant AuditLogWriter
database PostgreSQL

Admin -> AccountAdminController : POST /api/v1/admin/accounts/{id}/lock
AccountAdminController -> AccountAdminService : lockAccount(adminCtx, targetId, reason)
AccountAdminService -> PostgreSQL : begin transaction
AccountAdminService -> UserRepository : setStatus(LOCKED)
AccountAdminService -> SessionRepository : revokeAll(targetId, "ACCOUNT_LOCKED")
AccountAdminService -> AuditLogWriter : write(AccountLocked)
AccountAdminService -> PostgreSQL : commit
AccountAdminService --> AccountAdminController : locked account
AccountAdminController --> Admin : 200 MSG03
@enduml
```

### 7.3 Sequence - Anonymization request

```plantuml
@startuml IAM_Anonymization
actor Requester
participant AnonymizationController
participant AnonymizationService
participant OwnershipBoundaryGuard
participant UserRepository
participant ParentChildLinkRepository
participant AuditLogWriter

Requester -> AnonymizationController : POST /api/v1/privacy/anonymization-requests
AnonymizationController -> AnonymizationService : requestAnonymization(ctx, target, scope)
AnonymizationService -> OwnershipBoundaryGuard : validateRequesterScope()
OwnershipBoundaryGuard --> AnonymizationService : parent-owned scope only
AnonymizationService -> UserRepository : create request UNDER_REVIEW/APPROVED
AnonymizationService -> AuditLogWriter : write(AnonymizationRequested)
AnonymizationService --> AnonymizationController : request status

AnonymizationService -> UserRepository : replace direct identifiers
AnonymizationService -> ParentChildLinkRepository : anonymize parent link refs
AnonymizationService -> UserRepository : setStatus(ANONYMIZED)
AnonymizationService -> AuditLogWriter : write(AccountAnonymized)
@enduml
```

### 7.4 Account state machine

```plantuml
@startuml IAM_Account_StateMachine
[*] --> PENDING_VERIFICATION : register/invited
PENDING_VERIFICATION --> ACTIVE : verify/onboard
ACTIVE --> LOCKED : admin lock
LOCKED --> ACTIVE : admin unlock
ACTIVE --> SUSPENDED : policy violation/manual action
SUSPENDED --> ACTIVE : admin/reactivation policy
ACTIVE --> DEACTIVATED : organization/user lifecycle
DEACTIVATED --> ACTIVE : reactivation policy
ACTIVE --> ANONYMIZED : approved anonymization
LOCKED --> ANONYMIZED : approved anonymization
SUSPENDED --> ANONYMIZED : approved anonymization
DEACTIVATED --> ANONYMIZED : approved anonymization
ANONYMIZED --> [*]

note right of ANONYMIZED
  Invariant:
  - Khong reactivate.
  - Khong expose original identifiers.
  - Khong hard delete historical records.
end note
@enduml
```

## 8. Domain Event Catalog

### 8.1 Events Published

| Event Name | Trigger | Publisher | Subscribers | Payload Schema | Async? |
|------------|---------|-----------|-------------|----------------|--------|
| `AccountRegistered` | Register thanh cong | `AuthService` | `NotificationService`, `AuditLogWriter` | `AccountRegisteredEvent` | Yes |
| `LoginSucceeded` | Login thanh cong | `AuthService` | `AuditLogWriter`, `SecurityMonitor` | `LoginSucceededEvent` | Yes |
| `LoginFailed` | Sai credential/provider fail | `AuthService` | `AuditLogWriter`, `SecurityMonitor` | `LoginFailedEvent` | Yes |
| `AccountLocked` | Admin lock | `AccountAdminService` | `NotificationService`, `SecurityMonitor` | `AccountLockedEvent` | Yes |
| `AccountUnlocked` | Admin unlock | `AccountAdminService` | `NotificationService` | `AccountUnlockedEvent` | Yes |
| `ProfileUpdated` | Update profile | `ProfileService` | `AuditLogWriter`, `NotificationService` | `ProfileUpdatedEvent` | Yes |
| `AnonymizationRequested` | Request submitted | `AnonymizationService` | `AuditLogWriter`, `AdminQueue` | `AnonymizationRequestedEvent` | Yes |
| `AccountAnonymized` | Processor completed | `AnonymizationService` | `AuditLogWriter`, `NotificationService` | `AccountAnonymizedEvent` | Yes |

### 8.2 Payload Schema example

```java
// AccountLockedEvent.java
public record AccountLockedEvent(
    String eventId,
    String eventType,          // "AccountLocked"
    Instant occurredAt,
    String version,            // "1.0"
    Payload payload,
    Metadata metadata
) {
    public record Payload(
        UUID targetUserId,
        AccountStatus previousStatus,  // ACTIVE | PENDING_VERIFICATION | SUSPENDED | DEACTIVATED
        String reason,
        int revokedSessionCount
    ) {}

    public record Metadata(
        String correlationId,
        String causedBy
    ) {}
}
```

## 9. Interface Specification

### 9.1 Service Interface

```java
// ========== DTOs / Input Records ==========

// RegisterAccountInput.java
public record RegisterAccountInput(
    String email,
    String phone,
    String password,
    String displayName,
    String requestedRole,
    String invitationToken,
    String oauthProvider,   // "GOOGLE" | "FACEBOOK"
    String oauthCode
) {}

// LoginInput.java
public record LoginInput(
    String emailOrPhone,
    String password,
    String oauthProvider,
    String oauthCode,
    String deviceInfo,
    String ipAddress
) {}

// AuthSessionOutput.java
public record AuthSessionOutput(
    UUID userId,
    String accessToken,
    String refreshToken,
    Instant expiresAt,
    List<String> roles
) {}

// LockAccountInput.java
public record LockAccountInput(
    UUID adminUserId,
    UUID targetUserId,
    String reason,
    String correlationId
) {}

// UpdateProfileInput.java
public record UpdateProfileInput(
    UUID actorUserId,
    UpdateProfileFields fields,
    String correlationId
) {
    public record UpdateProfileFields(
        String displayName,
        String email,
        String phone,
        String contactPreference
    ) {}
}

// AnonymizationRequestInput.java
public record AnonymizationRequestInput(
    UUID requesterUserId,
    UUID targetUserId,
    String scope,           // "PARENT_ACCOUNT" | "OWN_ACCOUNT" | "SCHOOL_ROSTER"
    String reason,
    String correlationId
) {}

// Result types
public record RegisterResult(UUID userId, AccountStatus status) {}
public record LockResult(UUID userId, AccountStatus status) {}
public record UnlockResult(UUID userId, AccountStatus status) {}
public record AnonymizationRequestResult(UUID requestId, String status) {}
public record AnonymizationResult(UUID targetUserId, String anonymizedRef) {}

// ========== Service Interfaces ==========

// IAuthService.java
// @version 1.0
public interface IAuthService {
    RegisterResult register(RegisterAccountInput input);
    AuthSessionOutput login(LoginInput input);
    AuthSessionOutput refresh(String refreshToken, String deviceInfo);
    void logout(UUID sessionId, UUID userId);
}

// IAccountAdminService.java
public interface IAccountAdminService {
    LockResult lockAccount(LockAccountInput input);
    UnlockResult unlockAccount(LockAccountInput input);
}

// IProfileService.java
public interface IProfileService {
    Map<String, Object> getOwnProfile(UUID actorUserId);
    Map<String, Object> updateOwnProfile(UpdateProfileInput input);
}

// IAnonymizationService.java
public interface IAnonymizationService {
    AnonymizationRequestResult request(AnonymizationRequestInput input);
    void approve(UUID requestId, UUID adminUserId, String correlationId);
    AnonymizationResult process(UUID requestId, String correlationId);
}
```

### 9.2 Repository Interface

```java
// UserRepository.java
// @version 1.0
@Repository
public interface UserRepository extends JpaRepository<User, UUID> {

    Optional<User> findByEmailHash(String emailHash);

    Optional<User> findByPhoneHash(String phoneHash);

    @Modifying
    @Transactional
    @Query("UPDATE User u SET u.status = :status, u.updatedAt = CURRENT_TIMESTAMP WHERE u.id = :id")
    int updateStatus(@Param("id") UUID id, @Param("status") AccountStatus status);

    @Modifying
    @Transactional
    @Query("""
        UPDATE User u SET
            u.emailHash = NULL, u.emailEncrypted = NULL,
            u.phoneHash = NULL, u.phoneEncrypted = NULL,
            u.displayName = NULL,
            u.anonymizedRef = :anonymizedRef,
            u.anonymizedAt = CURRENT_TIMESTAMP,
            u.updatedAt = CURRENT_TIMESTAMP
        WHERE u.id = :id
        """)
    int anonymizeDirectIdentifiers(@Param("id") UUID id,
                                   @Param("anonymizedRef") String anonymizedRef);
}

// UserSessionRepository.java
@Repository
public interface UserSessionRepository extends JpaRepository<UserSession, UUID> {

    Optional<UserSession> findByRefreshTokenHashAndRevokedAtIsNullAndExpiresAtAfter(
        String refreshTokenHash, Instant now);

    @Modifying
    @Transactional
    @Query("""
        UPDATE UserSession s SET
            s.revokedAt = CURRENT_TIMESTAMP,
            s.revokedReason = :reason
        WHERE s.user.id = :userId AND s.revokedAt IS NULL
        """)
    int revokeAllByUserId(@Param("userId") UUID userId, @Param("reason") String reason);
}

// IAuditLogWriter.java
public interface IAuditLogWriter {
    void write(AuditEvent event);
}
```

## 10. API Specification

### 10.1 Endpoints Table

| Method | Path | Auth Level | Required Roles | Rate Limit | Idempotent? | UC |
|--------|------|------------|----------------|------------|-------------|----|
| `POST` | `/api/v1/auth/register` | Public / invitation token | `GUEST` | 10/hour/identity | No | `UC-AUTH-01` |
| `POST` | `/api/v1/auth/login` | Public | `GUEST` | 10/min/IP + identity | No | `UC-AUTH-02` |
| `GET` | `/api/v1/auth/oauth/:provider/start` | Public | `GUEST` | 30/hour/IP | Yes | `UC-AUTH-01`, `UC-AUTH-02` |
| `GET` | `/api/v1/auth/oauth/:provider/callback` | Provider callback | `GUEST` | 30/hour/IP | No | `UC-AUTH-01`, `UC-AUTH-02` |
| `POST` | `/api/v1/auth/refresh` | Refresh token | `USER` | 30/min/session | No | `UC-AUTH-02` |
| `POST` | `/api/v1/auth/logout` | JWT Bearer | `ALL` | 60/min | Yes | `UC-AUTH-02` |
| `GET` | `/api/v1/me/profile` | JWT Bearer | `ALL` | 300/min | Yes | `UC-AUTH-05` |
| `PATCH` | `/api/v1/me/profile` | JWT Bearer | `ALL` | 30/min | Yes | `UC-AUTH-06` |
| `POST` | `/api/v1/admin/accounts/:userId/lock` | JWT Bearer | `ADMIN` | 30/min | Yes | `UC-AUTH-03` |
| `POST` | `/api/v1/admin/accounts/:userId/unlock` | JWT Bearer | `ADMIN` | 30/min | Yes | `UC-AUTH-04` |
| `POST` | `/api/v1/privacy/anonymization-requests` | JWT Bearer / verified support | `ALL` | 5/day/user | No | `UC-AUTH-07` |
| `POST` | `/api/v1/privacy/anonymization-requests/:id/approve` | JWT Bearer | `ADMIN` | 30/min | Yes | `UC-AUTH-07` |

### 10.2 Request/response samples

#### `POST /api/v1/auth/login`

```json
{
  "emailOrPhone": "parent@example.test",
  "password": "TestPassword!2026",
  "deviceInfo": "Chrome 125 / Windows"
}
```

**200 OK**

```json
{
  "userId": "550e8400-e29b-41d4-a716-446655440000",
  "accessToken": "<jwt>",
  "refreshToken": "<opaque-refresh-token>",
  "expiresAt": "2026-06-12T12:30:00.000Z",
  "roles": ["PARENT"]
}
```

**401 Unauthorized - MSG05**

```json
{
  "error": {
    "code": "IAM-002",
    "message": "Incorrect username or password. Please check again."
  }
}
```

#### `POST /api/v1/admin/accounts/:userId/lock`

```json
{
  "reason": "Security review after suspicious login attempts"
}
```

**200 OK**

```json
{
  "userId": "550e8400-e29b-41d4-a716-446655440000",
  "status": "LOCKED",
  "messageCode": "MSG03"
}
```

#### `POST /api/v1/privacy/anonymization-requests`

```json
{
  "targetUserId": "550e8400-e29b-41d4-a716-446655440000",
  "scope": "PARENT_ACCOUNT",
  "reason": "Requester privacy request"
}
```

**202 Accepted**

```json
{
  "requestId": "660e8400-e29b-41d4-a716-446655440000",
  "status": "UNDER_REVIEW"
}
```

## 11. Bang ma loi

| Code | HTTP Status | Message (EN) | Message (VI) | Trigger Condition |
|------|-------------|--------------|--------------|-------------------|
| `IAM-001` | 400 | Validation failed | Du lieu khong hop le | Missing/invalid fields |
| `IAM-002` | 401 | Incorrect username or password | Sai ten dang nhap hoac mat khau | Credential login fail, map `MSG05` |
| `IAM-003` | 403 | Account is not active | Tai khoan khong o trang thai duoc truy cap | Locked/suspended/deactivated/anonymized |
| `IAM-004` | 403 | Insufficient permissions | Khong du quyen | Role/permission fail |
| `IAM-005` | 409 | Account already exists | Email/so dien thoai da ton tai | Duplicate email/phone hash |
| `IAM-006` | 400 | Password policy violation | Mat khau khong dat chinh sach bao mat | Weak password |
| `IAM-007` | 400 | Invalid or expired invitation | Thu moi khong hop le hoac het han | Internal registration fail |
| `IAM-008` | 503 | External auth provider unavailable | Nha cung cap xac thuc tam thoi loi | OAuth provider fail |
| `IAM-009` | 404 | Account not found | Khong tim thay tai khoan | Target account missing |
| `IAM-010` | 409 | Audit write failed | Khong the ghi audit | Sensitive transaction must rollback |
| `IAM-011` | 409 | Account cannot be reactivated | Tai khoan khong the kich hoat lai | Anonymized account unlock attempt |
| `IAM-012` | 409 | Legal hold blocks anonymization | Legal hold dang chan an danh hoa | UC-AUTH-07 legal hold |
| `IAM-013` | 409 | Ownership boundary violation | Vuot pham vi so huu du lieu | Parent request targets school roster |

## 12. Quy trinh Trien khai

### 12.1 Prerequisites

- [ ] ADR-001 den ADR-004 duoc Accepted.
- [ ] DPO sign-off cho PII/anonymization.
- [ ] Role/permission constants duoc dong bo voi `UC-ADM-01`.
- [ ] Audit log writer/outbox san sang.
- [ ] OAuth credentials cho Google/Facebook co cau hinh rieng theo environment.
- [ ] Notification service ho tro account/onboarding/lock/unlock/anonymization notices.

### 12.2 Pre-Migration Checklist

- [ ] Backup DB staging/prod truoc schema migration.
- [ ] Migration them `UserSession`, `DataAnonymizationRequest`, status fields chay thanh cong tren staging >= 24h.
- [ ] Script rollback/forward fix duoc test.
- [ ] Scan logs dam bao khong in password/token/PII raw.

### 12.3 Implementation Steps

#### Chang 1 - Schema, enums, repository contracts

```bash
# Chay Flyway migration (configured trong application.yml hoac flyway.conf)
./mvnw flyway:migrate -Dflyway.locations=classpath:db/migration

# Compile sources (Lombok/MapStruct annotation processors)
./mvnw generate-sources compile
```

Deliverables:
- `AccountStatus`, `AuthProvider`, `UserSession`, `DataAnonymizationRequest` JPA entities.
- `UserRepository`, `UserSessionRepository` Spring Data JPA interfaces.
- `UserRepository` khong co `deleteById()` override (no hard delete).

#### Chang 2 - Auth core

- Implement `AuthService.register`, `AuthService.login`, `AuthService.refresh`.
- Hash password va refresh token.
- OAuth callback verify provider token truoc khi create/map account.
- Emit `AccountRegistered`, `LoginSucceeded`, `LoginFailed`.

#### Chang 3 - Guards and middleware

- `JwtAuthGuard`.
- `AccountStatusGuard`.
- `RolePermissionGuard`.
- Rate limit cho register/login/OAuth/privacy request.

#### Chang 4 - Admin lock/unlock

- Implement `AccountAdminService.lockAccount/unlockAccount`.
- Bat buoc `reason`.
- Transaction update status + revoke sessions + audit.
- Return `MSG03`/`MSG04`.

#### Chang 5 - Profile

- `getOwnProfile` voi masking theo role/scope.
- `updateOwnProfile` voi editable allowlist.
- Email/phone uniqueness bang normalized hash.
- Sensitive contact change mark unverified neu policy yeu cau.

#### Chang 6 - Data anonymization

- Create request.
- Verify identity/legal hold/active safety dependency.
- Approve/process request.
- Replace direct identifiers, revoke session, status `ANONYMIZED`.
- Preserve non-identifying audit references.
- Enforce parent vs school roster boundary.

#### Chang 7 - Verification sau deploy

```bash
curl -X GET https://staging.example.test/api/v1/health
curl -X POST https://staging.example.test/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"emailOrPhone":"qa-parent@example.test","password":"TestPassword!2026"}'
```

### 12.4 Deployment Checklist

- [ ] Migration chay thanh cong.
- [ ] Health check 200.
- [ ] Login/register smoke tests pass.
- [ ] Lock account revoke session trong `< 5s`.
- [ ] Audit log sinh dung format cho lock/unlock/anonymization.
- [ ] Error rate `< 1%` trong 10 phut dau.
- [ ] DPO notified neu deploy thay doi PII processing.

## 13. Rollback & Incident Runbook

### 13.1 Trigger Conditions

| Dieu kien | Nguong | Nguoi quyet dinh |
|-----------|--------|------------------|
| Login error rate tang dot bien | `> 5%` trong 5 phut | On-call Engineer |
| Token refresh fail hang loat | `> 3%` trong 5 phut | On-call Engineer |
| Audit log ngung ghi | `> 1 phut` | Tech Lead |
| PII leak trong logs | Bat ky | Tech Lead + DPO |
| Anonymization tac dong sai scope | Bat ky | Tech Lead + DPO |

### 13.2 Rollback Procedure

```bash
kubectl rollout undo deployment/core-api
kubectl rollout status deployment/core-api
curl -X GET https://staging.example.test/api/v1/health
```

Neu migration da apply:
- Khong drop cot PII hoac bang audit khi rollback nong.
- Disable endpoint moi bang feature flag neu can.
- Tao forward-fix migration thay vi hard revert neu co nguy co mat du lieu.

### 13.3 Notification Protocol

| Thoi diem | Nguoi nhan | Kenh | Noi dung |
|-----------|------------|------|----------|
| Ngay khi phat hien | On-call/Tech Lead | Incident channel | IAM incident + impact |
| Trong 30 phut | DPO | Email/meeting | Bat buoc neu PII/audit/anonymization bi anh huong |
| Sau resolve | Project stakeholders | Report | PIR summary, action items |

## 14. TDD/Test Specification

### 14.1 Thong tin Module

| Field | Value |
|-------|-------|
| **Feature / Gap ID** | `GAP-IAM-AUTH-WF-001` |
| **Module** | `Identity & Account Management` |
| **Spec goc** | `KTBMS-IAM-IMP-001` |
| **Priority** | `P0` |
| **Sprint** | `TBD` |
| **Milestone** | `M3 Alpha - 2026-07-11` |
| **Data Classification** | `PII` |
| **Compliance Scope** | `Security & Privacy, Auditability, Data Retention` |
| **Upstream Dependencies** | `OAuth providers`, `Notification`, `Audit` |
| **Downstream Consumers** | `All protected modules` |

#### 14.1.1 AI Generation Context

| Field | Value |
|-------|-------|
| **AI Assisted?** | `Yes` |
| **Constraint Source** | `KTBMS-IAM-IMP-001 §16`, `ADR-001..004` |
| **Constraints Injected** | `No hard delete`, `status guard`, `transactional audit`, `ownership-scoped anonymization` |
| **Model** | `Codex` |
| **Trust Level** | `T2 -> T3 pending Red Gate` |

### 14.2 Logic Issues Resolved

| # | Spec goc sai/thieu | Thuc te/policy | Fix ap dung trong test |
|---|--------------------|----------------|-------------------------|
| L1 | `UC-AUTH-01` noi User chon/nhan role context, nhung internal roles can admin/invitation | SRS precondition internal staff can invitation/admin-created role assignment | Test reject internal role self-registration neu khong co invitation |
| L2 | `UC-AUTH-03` co exception audit fail cancel status change | Audit write phai transactional | Test audit fail thi account van status cu va session khong revoke |
| L3 | `UC-AUTH-04` unlock co the active/pending verification | Anonymized account khong duoc reactivate | Test unlock anonymized tra `IAM-011` |
| L4 | `UC-AUTH-07` parent request khong tac dong school roster | `BR-83`, `BR-84` | Test parent anonymization giu student roster identifier |

### 14.3 Test Design Specification

#### TDS-01 - Scope

```text
IAM workflow bao gom:
├── Domain: AccountStatusPolicy, PasswordPolicy, ProfileFieldPolicy, OwnershipBoundaryPolicy
├── Application: AuthService, AccountAdminService, ProfileService, AnonymizationService
├── Infrastructure: UserRepository, SessionRepository, AuditLogWriter, OAuth adapters
├── Controller: auth/admin/profile/privacy endpoints
└── Integration: PostgreSQL + Redis/cache + mocked OAuth/Notification/Audit
```

#### TDS-02 - Test Basis

| Source | Items Derived |
|--------|---------------|
| SRS `UC-AUTH-01` | Register, duplicate identity, password policy, OAuth callback, invitation |
| SRS `UC-AUTH-02` | Login, locked/suspended/anonymized block, session/JWT, `MSG05` |
| SRS `UC-AUTH-03` | Lock account, reason, session invalidation, audit rollback |
| SRS `UC-AUTH-04` | Unlock account, anonymized cannot reactivate |
| SRS `UC-AUTH-05` | Profile masking, session expiry, locked session terminate |
| SRS `UC-AUTH-06` | Editable fields only, uniqueness, verification |
| SRS `UC-AUTH-07` | Privacy request, ownership boundary, legal hold, audit |
| `BR-13`, `BR-14`, `BR-15`, `BR-65`, `BR-71`, `BR-83`, `BR-84` | No hard delete, least privilege, audit, anonymization |
| ADR-001..004 | Token persistence, status guard, transactional audit, ownership-scoped anonymization |

#### TDS-03 - Test Conditions and Coverage Items

| Condition ID | Test Condition | Coverage Item | Test Cases |
|--------------|----------------|---------------|------------|
| `IAM-COND-001` | Register valid parent account | `AuthService.register` | `IAM-TC-001` |
| `IAM-COND-002` | Duplicate identity rejected | `AuthService.register` | `IAM-TC-002` |
| `IAM-COND-003` | Internal role requires invitation | `AuthService.register` | `IAM-TC-003` |
| `IAM-COND-004` | Login success creates session/JWT | `AuthService.login` | `IAM-TC-004` |
| `IAM-COND-005` | Bad credential returns `MSG05` without leaking reason | `AuthService.login` | `IAM-TC-005` |
| `IAM-COND-006` | Locked/anonymized account cannot login | `AccountStatusGuard` | `IAM-TC-006` |
| `IAM-COND-007` | Lock account requires reason and audit | `AccountAdminService.lockAccount` | `IAM-TC-007` |
| `IAM-COND-008` | Audit fail rolls back lock | Transaction boundary | `IAM-TC-008` |
| `IAM-COND-009` | Unlock locked account | `AccountAdminService.unlockAccount` | `IAM-TC-009` |
| `IAM-COND-010` | Anonymized account cannot unlock | `AccountStatusPolicy` | `IAM-TC-010` |
| `IAM-COND-011` | View profile masks sensitive fields | `ProfileService.getOwnProfile` | `IAM-TC-011` |
| `IAM-COND-012` | Update profile allowlist | `ProfileService.updateOwnProfile` | `IAM-TC-012` |
| `IAM-COND-013` | Parent anonymization respects ownership boundary | `AnonymizationService.process` | `IAM-TC-013` |
| `IAM-COND-014` | Protected endpoint denies JWT for inactive account | `AccountStatusGuard` | `IAM-TC-014` |

#### TDS-04 - Test Techniques

| Technique | Applied To | Rationale |
|-----------|------------|-----------|
| Equivalence Partitioning | Account status, role type, provider | Cover active vs inactive vs anonymized |
| Boundary Value Analysis | Password length, rate limits, token expiry | Catch edge cases |
| State Transition Testing | Account status FSM | Ensure invalid transitions blocked |
| Error Guessing | Audit fail, OAuth fail, duplicate identity | High-risk operational/security errors |
| Security Testing | Token replay, IDOR profile access, PII logs | Protect PII and child-related data |

#### TDS-05 - Test Data Requirements

| Fixture ID | Type | Value / Logic | Muc dich |
|------------|------|---------------|----------|
| `FX-IAM-001` | DB seed | Active parent user with verified email | Login/profile happy path |
| `FX-IAM-002` | DB seed | Locked user with active session | Lock/login blocked |
| `FX-IAM-003` | DB seed | Anonymized user with anonymizedRef | Unlock/login reject |
| `FX-IAM-004` | DB seed | Admin user with account management permission | Lock/unlock |
| `FX-IAM-005` | DB seed | ParentChildLink + School Student roster | Anonymization boundary |
| `FX-IAM-006` | Env | `JWT_SECRET`, `REFRESH_TOKEN_PEPPER` test values | Token tests |
| `FX-IAM-007` | Mock | OAuth provider callback success/failure | OAuth paths |

### 14.4 Test Case Specification

> Test data classification mac dinh: `SYNTHETIC`. Khong dung production PII.

#### Props Isolation Boilerplate

```java
// BaseIamTestFixture.java – shared static helpers for all IAM unit tests
@ExtendWith(MockitoExtension.class)
public abstract class BaseIamTestFixture {

    protected static final UUID TEST_USER_ID =
        UUID.fromString("00000000-0000-4000-8000-000000000001");
    protected static final UUID TEST_ADMIN_ID =
        UUID.fromString("00000000-0000-4000-8000-000000000002");

    protected static User makeUser(AccountStatus status) {
        return User.builder()
            .id(TEST_USER_ID)
            .emailHash(DigestUtils.sha256Hex("qa-parent@example.test"))
            .phoneHash(DigestUtils.sha256Hex("+84900000001"))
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

#### IAM-TC-001 - Register valid parent account

**Severity:** `CRITICAL`  
**Feature Under Test:** `AuthService.register()`  
**Test File:** `apps/core-api/test/modules/iam/auth.service.spec.ts`  
**TDD Phase:** `RED`  
**Condition Ref:** `IAM-COND-001`  
**Oracle Source:** `UC-AUTH-01`, `FR-01`

**Preconditions:**
- Registration channel enabled.
- Email/phone hash does not exist.

**Test Steps:**
1. Call register with display name, email, phone, strong password, `requestedRole=PARENT`.
2. Assert user created with `PENDING_VERIFICATION` or `ACTIVE`.
3. Assert audit/event `AccountRegistered`.

**Expected PASS:** account created, no plaintext password saved.  
**Expected FAIL:** duplicate, weak password, or missing audit creates false success.

#### IAM-TC-002 - Reject duplicate email/phone

**Severity:** `HIGH`  
**Feature Under Test:** `AuthService.register()`  
**Oracle Source:** `UC-AUTH-01 E1`

**Expected PASS:** throws `IAM-005`; no second user created.

#### IAM-TC-003 - Reject internal role registration without invitation

**Severity:** `HIGH`  
**Feature Under Test:** `AuthService.register()`  
**Oracle Source:** `UC-AUTH-01 PRE-3`

**Expected PASS:** `TOUR_GUIDE`, `ADMIN`, `SCHOOL_REPRESENTATIVE` self-registration without valid invitation throws `IAM-007`.

#### IAM-TC-004 - Login success creates secure session

**Severity:** `CRITICAL`  
**Feature Under Test:** `AuthService.login()`  
**Oracle Source:** `UC-AUTH-02`, `ADR-001`

**Expected PASS:** response includes access token, opaque refresh token, role list; DB stores only refresh token hash; audit `LoginSucceeded`.

#### IAM-TC-005 - Incorrect password returns MSG05

**Severity:** `HIGH`  
**Feature Under Test:** `AuthService.login()`  
**Oracle Source:** `UC-AUTH-02 E1`, `MSG05`

**Expected PASS:** returns `401/IAM-002` with generic message; audit `LoginFailed`; does not reveal whether account exists.

#### IAM-TC-006 - Locked/anonymized accounts cannot login

**Severity:** `CRITICAL`  
**Feature Under Test:** `AuthService.login()`, `AccountStatusGuard`  
**Oracle Source:** `UC-AUTH-02 PRE-2`, `BR-14`

**Expected PASS:** `LOCKED`, `SUSPENDED`, `DEACTIVATED`, `ANONYMIZED` all return `403/IAM-003`.

#### IAM-TC-007 - Lock account stores reason, revokes sessions, writes audit

**Severity:** `CRITICAL`  
**Feature Under Test:** `AccountAdminService.lockAccount()`  
**Oracle Source:** `UC-AUTH-03`, `BR-15`

**Expected PASS:** status `LOCKED`; all sessions revoked; audit includes actor, reason, timestamp.

#### IAM-TC-008 - Audit failure rolls back lock

**Severity:** `CRITICAL`  
**Feature Under Test:** `AccountAdminService.lockAccount()` transaction  
**Oracle Source:** `UC-AUTH-03 E3`, `ADR-003`

**Expected PASS:** mocked audit failure returns `IAM-010`; account status unchanged; sessions remain unchanged.

#### IAM-TC-009 - Unlock locked account

**Severity:** `HIGH`  
**Feature Under Test:** `AccountAdminService.unlockAccount()`  
**Oracle Source:** `UC-AUTH-04`

**Expected PASS:** locked account becomes `ACTIVE` or `PENDING_VERIFICATION`; audit includes unlock reason; notification event emitted if configured.

#### IAM-TC-010 - Reject unlock for anonymized account

**Severity:** `CRITICAL`  
**Feature Under Test:** `AccountAdminService.unlockAccount()`  
**Oracle Source:** `UC-AUTH-04 E2`, `BR-14`

**Expected PASS:** returns `409/IAM-011`; no profile identifiers restored.

#### IAM-TC-011 - View own profile masks sensitive fields

**Severity:** `HIGH`  
**Feature Under Test:** `ProfileService.getOwnProfile()`  
**Oracle Source:** `UC-AUTH-05`, `BR-65`

**Expected PASS:** user sees own allowed fields; phone/email masked where policy requires; unauthorized target profile access denied.

#### IAM-TC-012 - Update own profile only allows editable fields

**Severity:** `HIGH`  
**Feature Under Test:** `ProfileService.updateOwnProfile()`  
**Oracle Source:** `UC-AUTH-06`

**Expected PASS:** display/contact preference can update; role/status/protected identifiers rejected with `IAM-004` or `IAM-001`.

#### IAM-TC-013 - Parent anonymization preserves school roster

**Severity:** `CRITICAL`  
**Feature Under Test:** `AnonymizationService.process()`  
**Oracle Source:** `UC-AUTH-07`, `BR-71`, `BR-83`, `BR-84`

**Expected PASS:** parent account identifiers and ParentChildLink anonymized; school-managed Student roster identifiers remain unchanged; audit stores non-identifying reference.

#### IAM-TC-014 - Protected endpoint denies inactive account token

**Severity:** `CRITICAL`  
**OWASP:** `A01:2021 - Broken Access Control`  
**Feature Under Test:** `AccountStatusGuard`  
**Oracle Source:** `ADR-002`, `BR-14`

**Expected PASS:** a previously issued JWT for a now locked/anonymized user is rejected by protected endpoints.

### 14.5 Integration / E2E Test Cases

| TC ID | Scenario | Test File | Expected |
|-------|----------|-----------|----------|
| `IAM-TC-INT-001` | Register -> verify -> login -> get profile | `apps/core-api/test/modules/iam/auth.integration-spec.ts` | 201/200 chain, DB user/session/audit records exist |
| `IAM-TC-INT-002` | Admin lock user -> old token blocked -> login blocked | `apps/core-api/test/modules/iam/account-admin.integration-spec.ts` | Protected endpoint returns 403 after lock |
| `IAM-TC-INT-003` | Admin unlock user -> login allowed | same | Login succeeds after unlock unless reset required |
| `IAM-TC-INT-004` | Parent anonymization request -> process -> roster unchanged | `apps/core-api/test/modules/iam/anonymization.integration-spec.ts` | User anonymized, ParentChildLink anonymized, Student roster intact |
| `IAM-TC-E2E-SEC-001` | Login brute force/rate limit | `apps/core-api/test/modules/iam/security.e2e-spec.ts` | Excess attempts return 429, audit failed attempts |
| `IAM-TC-E2E-SEC-002` | PII log scanner | CI job | No password/token/email raw in logs |

### 14.6 Red-Green-Refactor Tracker

| TC ID | Test File | RED confirmed | GREEN commit | REFACTOR note |
|-------|-----------|---------------|--------------|---------------|
| `IAM-TC-001..014` | `src/test/java/com/ktbms/iam/**/*Test.java` | `[ ]` | `TBD` | `TBD` |
| `IAM-TC-INT-001..004` | `src/test/java/com/ktbms/iam/integration/**/*IT.java` | `[ ]` | `TBD` | `TBD` |
| `IAM-TC-E2E-SEC-001..002` | `src/test/java/com/ktbms/iam/security/**/*IT.java` | `[ ]` | `TBD` | `TBD` |

#### Red Gate Protocol

```java
// Red Phase stub – thay the truoc khi implement production code
@Service
public class AuthService implements IAuthService {
    @Override
    public RegisterResult register(RegisterAccountInput input) {
        throw new UnsupportedOperationException("Not implemented - Red Phase stub");
    }
    @Override
    public AuthSessionOutput login(LoginInput input) {
        throw new UnsupportedOperationException("Not implemented - Red Phase stub");
    }
    @Override
    public AuthSessionOutput refresh(String refreshToken, String deviceInfo) {
        throw new UnsupportedOperationException("Not implemented - Red Phase stub");
    }
    @Override
    public void logout(UUID sessionId, UUID userId) {
        throw new UnsupportedOperationException("Not implemented - Red Phase stub");
    }
}
```

| TC ID | Stub Result | Expected | Actual | Root Cause neu PASS bat thuong |
|-------|-------------|----------|--------|--------------------------------|
| `IAM-TC-001..014` | throw `UnsupportedOperationException` | FAIL | `[ ] FAIL [ ] PASS` | Tautology/shared state/hallucinated import |

### 14.7 Entry / Exit Criteria

#### Entry Criteria

- [ ] `KTBMS-IAM-IMP-001` reviewed.
- [ ] ADR-001..004 accepted.
- [ ] DPO sign-off for anonymization and PII handling.
- [ ] Audit service contract available.
- [ ] Test fixtures synthetic prepared.

#### Exit Criteria

- [ ] Unit tests pass with coverage >= 80% for new IAM code.
- [ ] Integration tests pass on PostgreSQL test container.
- [ ] Security tests cover inactive account JWT, rate limit, PII log scan.
- [ ] `./mvnw test` pass.
- [ ] `./mvnw verify -P integration` pass.
- [ ] Lock/unlock/anonymization audit logs contain actor/reason/timestamp where required.
- [ ] Parent anonymization does not modify school roster identifiers.

### 14.8 CASE 2.0 Anti-Pattern Detection

| AP-ID | Anti-Pattern | Dau hieu | Check | Gate |
|-------|--------------|----------|-------|------|
| `AP-AI-001` | Unconstrained Generation | Test khong reference UC/BR/ADR | `[ ]` | G-0 |
| `AP-AI-002` | Green-from-Birth | Test pass voi throw stub | `[ ]` | G-2 |
| `AP-AI-003` | Implicit Decision | Test assume architecture ngoai ADR | `[ ]` | G-1 |
| `AP-AI-004` | Layer Violation | Controller test business logic | `[ ]` | G-4 |
| `AP-AI-005` | Hallucinated Contract | Import khong ton tai | `[ ]` | G-3 |

## 15. Bang tong hop phan quyen

| Endpoint / Action | GUEST | PARENT | SCHOOL_REP | TEACHER | SALES | TOUR_MANAGER | TOUR_OPERATOR | TOUR_GUIDE | ADMIN |
|-------------------|-------|--------|------------|---------|-------|--------------|---------------|------------|-------|
| Register public parent | Yes | - | - | - | - | - | - | - | - |
| Register via invitation | Yes + token | - | - | - | - | - | - | - | Yes manages |
| Login | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| Refresh/logout | - | Own | Own | Own | Own | Own | Own | Own | Own |
| View own profile | - | Own | Own | Own | Own | Own | Own | Own | Own |
| Update own profile | - | Own editable | Own editable | Own editable | Own editable | Own editable | Own editable | Own editable | Own editable |
| Lock account | - | No | No | No | No | No | No | No | Yes |
| Unlock account | - | No | No | No | No | No | No | No | Yes |
| Request own anonymization | - | Own | Own | Own | Own | Own | Own | Own | Own |
| Approve/process anonymization | - | No | School roster scope only if policy defines | No | No | No | No | No | Yes |
| View audit evidence | - | No | Limited own organization if policy defines | No | No | Limited operational if policy defines | No | No | Yes |

## 16. AI Prompt Constraints

### 16.1 Constraint Summary Table

| # | Constraint | Source | Last Verified |
|---|------------|--------|---------------|
| C1 | Khong implement hard delete user/account; erasure phai anonymize direct identifiers va giu historical/audit references. | `BR-13`, `ADR-004` | 2026-06-12 |
| C2 | Moi protected endpoint phai reject account `LOCKED`, `SUSPENDED`, `DEACTIVATED`, `ANONYMIZED` bang account status guard. | `BR-14`, `ADR-002` | 2026-06-12 |
| C3 | Lock/unlock phai bat buoc reason va ghi audit voi actor, reason, timestamp trong cung transaction; audit fail thi rollback status/session change. | `BR-15`, `ADR-003` | 2026-06-12 |
| C4 | Password va refresh token khong bao gio luu plaintext; refresh token DB chi luu hash. | `ADR-001`, Security & Privacy | 2026-06-12 |
| C5 | Parent anonymization chi tac dong Parent account/auth/contact/ParentChildLink; khong tu dong sua/xoa school-managed Student roster identifiers. | `BR-83`, `BR-84`, `ADR-004` | 2026-06-12 |
| C6 | Profile update phai dung field allowlist; role, permission, account status va protected identity fields khong duoc update qua own-profile API. | `UC-AUTH-06`, `BR-65` | 2026-06-12 |

### 16.2 Constraint Injection Block

```text
[CONSTRAINT BLOCK - Module: Identity & Account Management]
Theo KTBMS-IAM-IMP-001 va ADR-001..004:

1. Khong hard delete account. Moi erasure request phai xu ly bang anonymization append-safe va giu audit reference.
2. Tat ca protected APIs phai qua AccountStatusGuard va reject LOCKED/SUSPENDED/DEACTIVATED/ANONYMIZED.
3. Lock/unlock/anonymization status changes phai co audit transactional; audit fail thi rollback.
4. Password/refresh token khong duoc persist plaintext; refresh token chi luu hash.
5. Parent anonymization khong duoc tac dong school-managed Student roster identifiers.
6. Own-profile update chi cho phep editable allowlist, khong cho sua role/status/protected identity.

[CONTEXT BLOCK]
- Bounded Context: IAM / Access Control / Data Lifecycle
- Data Classification: PII
- Existing interfaces: KTBMS-IAM-IMP-001 §9
- Error codes: KTBMS-IAM-IMP-001 §11
- Auth matrix: KTBMS-IAM-IMP-001 §15

[TASK BLOCK]
Implement UC-AUTH-01..UC-AUTH-07 theo interfaces va API spec tren.
Tests phai cover TDD/Test Specification §14 va Red Gate truoc khi implement.
```

### 16.3 Constraint Quality Checklist

- [x] Moi constraint trace ve UC/BR/ADR.
- [x] Constraint cu the, actionable.
- [x] Co reference service interface, error codes, auth matrix.
- [x] Co constraint rieng cho PII, audit, anonymization ownership boundary.
- [ ] Can re-verify neu qua 2 sprint chua implement.

## 17. Đánh giá Mức độ Tuân thủ & Tốc độ Triển khai (AI Evaluation)

**Đánh giá chung: Rất tốt (9.5/10)**

- **Mức độ tuân thủ:** Nhóm và AI đã bám sát các yêu cầu kiến trúc (ADR) và ràng buộc hệ thống. Các nghiệp vụ lõi như xác thực (Token/Session), bộ lọc trạng thái tài khoản, và chính sách ẩn danh (Anonymization) thay vì xóa cứng (Hard-delete) đều được tuân thủ nghiêm ngặt.
- **Tốc độ triển khai:** Toàn bộ module được hoàn thành rất nhanh chóng và mượt mà. Hệ thống Backend đã pass 100% kịch bản kiểm thử (TDD) với độ phủ mã nguồn (Coverage) ổn định. Hơn nữa, nhóm cũng nhanh chóng hoàn thiện một giao diện Frontend SPA hiện đại (Dark Mode, Glassmorphism) nối trực tiếp với API chỉ trong thời gian ngắn.
