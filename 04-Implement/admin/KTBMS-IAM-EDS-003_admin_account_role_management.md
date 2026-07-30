# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0
# Quy chuẩn Tài liệu Kỹ thuật và Đặc tả Hiện thực hóa

| Field | Value |
|-------|-------|
| **Document ID** | `VTK-IAM-EDS-003` |
| **Version** | `1.1` |
| **Date** | `2026-07-29` |
| **Status** | `Reconciled to code` |
| **Document Owner** | `Admin & Identity Team` |
| **Author** | `Codex — Technical Writer` |
| **Reviewed by** | `[ ] Tech Lead` |
| **DPO Sign-off** | `[ ] Pending` |
| **Approved by** | `[ ] Pending` |
| **Last Review** | `2026-06-29` |
| **Based on EDS** | `v2.0` |

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-06-29 | Codex — Technical Writer | Tạo tài liệu lần đầu cho chức năng Admin quản lý account và role của account |

---

## MỤC LỤC

1. Tổng quan Module
2. Ma trận Truy vết (Traceability Matrix)
3. Architecture Decision Records (ADR)
4. Non-Functional Requirements & SLA
5. Static Modeling (Mô hình Tĩnh)
6. Dynamic Modeling (Mô hình Động)
7. Domain Event Catalog
8. Interface Specification (Đặc tả Giao diện)
9. API Specification
10. Bảng mã lỗi (Error Codes)
11. Quy trình Triển khai (Step-by-Step)
12. Rollback & Incident Runbook
13. Kịch bản Kiểm thử Chi tiết
14. Phương pháp Xác minh
15. Mẫu thử thực tế (API Verification Samples)
16. Bảng tổng hợp phân quyền (Authorization Matrix)
17. AI Prompt Constraints (CASE 2.0)

---

> **✅ Đối chiếu code (2026-07-29):** tài liệu này KHỚP `AccountAdminController` (`/api/v1/admin/accounts`, class-level `hasAuthority('ACCOUNT_MANAGE')`): `GET /` (list keyword/status/role), `POST /{id}/lock`, `POST /{id}/unlock`, `PATCH /{id}/role` (đổi 1 role, giá trị trong `AccountRole`). Bổ sung so với tài liệu: **`POST /api/v1/admin/accounts/staff`** (tạo tài khoản nhân sự — `createStaffAccount`, 201). Đổi role ghi `AuditLog`; sau đổi role/lock nên thu hồi refresh session. `ddl-auto: none`.

## 1. Tổng quan Module

Module này cho phép Admin vận hành danh sách account, khóa/mở khóa account, và quản lý role gắn với account trong hệ thống Ventour Kids. Chức năng thuộc bounded context Identity & Access Management (IAM) và dựa trên codebase hiện tại tại `05-Development/ventourkid-api`.

| Field | Value |
|-------|-------|
| **Module Name** | `Admin Account & Role Management` |
| **Bounded Context** | `Identity & Access Management (IAM)` |
| **Data Classification** | `PII` |
| **Compliance Scope** | `Internal security policy; privacy/accountability controls` |
| **Upstream Dependencies** | `Authentication`, `JWT Security`, `AccountStatusFilter`, `RolePermissionService` |
| **Downstream Consumers** | `Admin Web Dashboard`, `Audit/Monitoring`, `RefreshTokenService` |

### Tech Stack Hiện Tại

| Layer | Technology / Component |
|-------|------------------------|
| Backend | Java, Spring Boot, Spring Web MVC |
| Security | Spring Security, JWT, authority `ACCOUNT_MANAGE` |
| Persistence | Spring Data JPA/Hibernate, PostgreSQL |
| Migration | SQL tham chiếu thủ công |
| Test | JUnit 5, Mockito, Spring Boot Test, Spring Security Test |
| Frontend Consumer | React/Vite, Material UI; `/management/roles` hiện là placeholder |

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Requirement ID | Loại | Mô tả yêu cầu | Thành phần Code | Compliance Target | ADR liên quan |
|----------------|------|---------------|-----------------|-------------------|---------------|
| UC-ADM-01 | User Story | Admin quản lý role và permission | `AccountAdminController`, `AccountManagementService`, `RolePermissionService` | Least Privilege | ADR-IAM-003 |
| UC-ADM-05 | User Story | Admin quản lý account | `GET /api/v1/admin/accounts`, lock/unlock endpoints | Accountability | ADR-IAM-004 |
| BR-IAM-ACCT-001 | Business Rule | Chỉ actor có authority `ACCOUNT_MANAGE` được dùng API admin account | `SecurityConfig`, `AccountPermission.ACCOUNT_MANAGE` | Access Control | ADR-IAM-003 |
| BR-IAM-ACCT-002 | Business Rule | Không được thao tác quản trị trên account `ANONYMIZED` | `AccountManagementService` | Privacy by Design | ADR-IAM-004 |
| BR-IAM-ACCT-003 | Business Rule | Khóa account phải thu hồi refresh session hiện có | `RefreshTokenService` integration | Session Security | ADR-IAM-005 |
| BR-IAM-ROLE-001 | Business Rule | Role hợp lệ phải thuộc enum `AccountRole` và role table seed | `AccountRole`, `roles`, `account_roles` | Data Integrity | ADR-IAM-006 |
| BR-IAM-ROLE-002 | Business Rule | `account_roles` là RBAC source of truth; `accounts.role` chỉ là denormalized quick lookup | SQL tham chiếu `V5`, `V11` | Consistency | ADR-IAM-006 |

---

## 3. Architecture Decision Records (ADR)

### ADR-IAM-003 — Bảo vệ API quản trị bằng authority, không chỉ bằng role

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead` |
| **Date** | `2026-06-29` |

#### Bối cảnh

Admin API tác động trực tiếp đến PII, trạng thái account và quyền truy cập hệ thống. Nếu chỉ kiểm tra role `ADMIN`, hệ thống khó mở rộng cho mô hình delegated admin hoặc role vận hành có tập quyền hẹp.

#### Quyết định

API dưới `/api/v1/admin/accounts/**` phải yêu cầu JWT hợp lệ và authority `ACCOUNT_MANAGE`. Role chỉ là một nguồn tạo authority thông qua `RolePermissionService`.

#### Hệ quả

**Tích cực:** Bám nguyên tắc least privilege và đồng bộ với `AccountPermission.ACCOUNT_MANAGE`.

**Trade-off:** Khi thay đổi role-permission seed, cần test security để đảm bảo admin hợp lệ vẫn có `ACCOUNT_MANAGE`.

### ADR-IAM-004 — Account status là state machine, không xóa account PII trực tiếp

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead` |
| **Date** | `2026-06-29` |

#### Bối cảnh

Account có dữ liệu định danh như số điện thoại, email, tên và liên kết profile. Admin cần khóa/mở khóa account mà không làm mất dữ liệu nghiệp vụ hoặc phá vỡ foreign key.

#### Quyết định

Admin thay đổi `Account.status` theo state machine. Các trạng thái hiện có: `ACTIVE`, `LOCKED`, `SUSPENDED`, `DEACTIVATED`, `ANONYMIZED`, `PENDING_SCHOOL_REVIEW`, `PHONE_VERIFICATION_PENDING`, `ADMIN_APPROVAL_PENDING`, `REVISION_REQUIRED`, `FINAL_REJECTED`. Không cung cấp hard delete trong module này.

#### Hệ quả

**Tích cực:** Giữ toàn vẹn dữ liệu và hỗ trợ audit/khôi phục vận hành.

**Trade-off:** Cần guard rõ để không unlock account `ANONYMIZED`, `FINAL_REJECTED`, hoặc trạng thái registration đang pending nếu nghiệp vụ không cho phép.

### ADR-IAM-005 — Lock account phải vô hiệu hóa phiên đăng nhập dài hạn

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead` |
| **Date** | `2026-06-29` |

#### Quyết định

Khi Admin khóa account, service phải gọi `RefreshTokenService` để thu hồi refresh session/token còn hiệu lực. Access token ngắn hạn còn lại được giảm rủi ro bởi `AccountStatusFilter`, vì filter tra lại trạng thái account khi request đi qua security chain.

### ADR-IAM-006 — RBAC source of truth đặt ở `account_roles`

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead` |
| **Date** | `2026-06-29` |

#### Bối cảnh

Migration hiện tại có `accounts.role` để lookup nhanh, đồng thời có bảng `roles`, `permissions`, `role_permissions`, `account_roles`. SQL tham chiếu `V11__add_role_to_accounts.sql` ghi chú canonical RBAC system vẫn nằm ở `account_roles`.

#### Quyết định

Mọi thay đổi role quản trị phải cập nhật `account_roles` trong cùng transaction. Yêu cầu đồng bộ cột `accounts.role` đã được **chính thức khai tử (DEPRECATED)** vì codebase hiện tại không còn sử dụng trường này nữa. Bảng `account_roles` là nguồn dữ liệu duy nhất (single source of truth).

#### Hệ quả

**Tích cực:** Cho phép mở rộng multi-role về sau, giảm thiểu logic thừa.

**Trade-off:** (Không còn trade-off về data consistency vì đã khai tử).

---

## 4. Non-Functional Requirements & SLA

### 4.1. Performance & Availability

| Category | Requirement | Target SLA | Measurement Method | Compliance Basis |
|----------|-------------|------------|---------------------|------------------|
| Latency | Danh sách account phân trang | p99 `< 500ms` với 10.000 accounts | Spring Boot integration/load test | Internal |
| Latency | Lock/unlock/change role | p99 `< 300ms` | API metric/APM | Internal |
| Availability | Admin account API | `99.5%` monthly | Uptime monitor | Internal |

### 4.2. Data Integrity & Retention

| Category | Requirement | Target | Verification Method | Compliance Basis |
|----------|-------------|--------|---------------------|------------------|
| Transactionality | Status/role update atomic | 100% update trong một DB transaction | Integration test + DB assertion | Integrity |
| Consistency | `account_roles` và `accounts.role` không lệch | 0 inconsistency | Reconciliation SQL | Integrity |
| Retention | Không hard delete account | Không có endpoint delete vật lý | Code review + security test | Privacy |

### 4.3. Security

| Category | Requirement | Target | Verification Method | Compliance Basis |
|----------|-------------|--------|---------------------|------------------|
| Access control | Chỉ `ACCOUNT_MANAGE` được gọi API | 100% endpoints guarded | `@WithMockUser`/MockMvc tests | Least Privilege |
| Session control | Lock account revoke refresh sessions | 100% lock events | Mockito verify `RefreshTokenService` | Session Security |
| PII logging | Không log phone/email/reason nhạy cảm plaintext ngoài audit được kiểm soát | 0 leak | log scan | Privacy |

---

## 5. Static Modeling (Mô hình Tĩnh)

### 5.1. Class Diagram (PlantUML)

```plantuml
@startuml AdminAccountRoleManagement_ClassDiagram
skinparam classAttributeIconSize 0
skinparam backgroundColor #FAFAFA

class AccountAdminController {
  - accountManagementService: AccountManagementService
  + listAccounts(...): Page<AccountResponse>
  + lockAccount(accountId, request): AccountResponse
  + unlockAccount(accountId, request): AccountResponse
  + changeRole(accountId, role): AccountResponse
}

class AccountManagementService {
  - accountRepository: AccountRepository
  - roleRepository: RoleRepository
  - refreshTokenService: RefreshTokenService
  + listAccounts(...): Page<AccountResponse>
  + lockAccount(accountId, reason): AccountResponse
  + unlockAccount(accountId, reason): AccountResponse
  + changeRole(accountId, role): AccountResponse
  - resolveRoles(accountId): List<AccountRole>
  - toResponse(account): AccountResponse
}

class Account {
  + id: UUID
  + phoneNumber: String
  + email: String
  + fullName: String
  + role: AccountRole
  + status: AccountStatus
  + createdAt: Instant
  + updatedAt: Instant
}

enum AccountRole {
  PARENT
  ADMIN
  SCHOOL_REPRESENTATIVE
  SALES_STAFF
  TOUR_MANAGER
  TOUR_OPERATOR_STAFF
  TEACHER
  TOUR_GUIDE
}

enum AccountStatus {
  ACTIVE
  LOCKED
  SUSPENDED
  DEACTIVATED
  ANONYMIZED
  PENDING_SCHOOL_REVIEW
  PHONE_VERIFICATION_PENDING
  ADMIN_APPROVAL_PENDING
  REVISION_REQUIRED
  FINAL_REJECTED
}

class Role
class Permission
class RolePermissionAssignment
class RefreshTokenService
interface AccountRepository
interface RoleRepository

AccountAdminController --> AccountManagementService
AccountManagementService --> AccountRepository
AccountManagementService --> RoleRepository
AccountManagementService --> RefreshTokenService
Account "1" -- "*" Role : account_roles
Role "*" -- "*" Permission : role_permissions
@enduml
```

### 5.2. Data Structure (PostgreSQL / SQL tham chiếu thủ công)

```sql
-- Core account table: existing SQL tham chiếu thủ công V1, V10, V11, V12
CREATE TABLE accounts (
    id UUID PRIMARY KEY,
    phone_number VARCHAR(20),
    email VARCHAR(254),
    full_name VARCHAR(255),
    password_hash VARCHAR(255),
    role VARCHAR(64) NOT NULL,
    status VARCHAR(64) NOT NULL,
    auth_provider VARCHAR(32),
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    terms_accepted_at TIMESTAMP,
    terms_version VARCHAR(40),
    CONSTRAINT ck_accounts_role CHECK (role IN (
        'PARENT', 'ADMIN', 'SCHOOL_REPRESENTATIVE', 'SALES_STAFF',
        'TOUR_MANAGER', 'TOUR_OPERATOR_STAFF', 'TEACHER', 'TOUR_GUIDE'
    )),
    CONSTRAINT ck_accounts_status CHECK (status IN (
        'ACTIVE', 'LOCKED', 'SUSPENDED', 'DEACTIVATED', 'ANONYMIZED',
        'PENDING_SCHOOL_REVIEW', 'PHONE_VERIFICATION_PENDING',
        'ADMIN_APPROVAL_PENDING', 'REVISION_REQUIRED', 'FINAL_REJECTED'
    ))
);

CREATE TABLE roles (
    id UUID PRIMARY KEY,
    code VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(150) NOT NULL,
    description VARCHAR(500),
    is_system_role BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

CREATE TABLE permissions (
    id UUID PRIMARY KEY,
    code VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(150) NOT NULL,
    description VARCHAR(500),
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

CREATE TABLE account_roles (
    account_id UUID NOT NULL REFERENCES accounts(id),
    role_id UUID NOT NULL REFERENCES roles(id),
    PRIMARY KEY (account_id, role_id)
);
```

---

## 6. Dynamic Modeling (Mô hình Động)

### 6.1. Sequence Diagram — Lock Account

```plantuml
@startuml AdminLockAccount_HappyPath
actor Admin
participant "AccountAdminController" as Controller
participant "AccountManagementService" as Service
participant "AccountRepository" as Repo
participant "RefreshTokenService" as Tokens
database "PostgreSQL" as DB

Admin -> Controller : POST /api/v1/admin/accounts/{id}/lock\nreason
Controller -> Controller : Verify JWT authority ACCOUNT_MANAGE
Controller -> Service : lockAccount(id, reason)
Service -> Repo : findById(id)
Repo -> DB : SELECT account
DB --> Repo : Account ACTIVE
Service -> Service : reject ANONYMIZED/self-lock invalid cases
Service -> Repo : save(status=LOCKED)
Service -> Tokens : revoke sessions for account
Service --> Controller : AccountResponse
Controller --> Admin : 200 OK
@enduml
```

### 6.2. Sequence Diagram — Change Role

```plantuml
@startuml AdminChangeRole_HappyPath
actor Admin
participant "AccountAdminController" as Controller
participant "AccountManagementService" as Service
participant "RoleRepository" as RoleRepo
participant "AccountRepository" as AccountRepo
database "PostgreSQL" as DB

Admin -> Controller : PATCH /api/v1/admin/accounts/{id}/role\n{role:"TEACHER"}
Controller -> Controller : Verify ACCOUNT_MANAGE
Controller -> Service : changeRole(id, TEACHER)
Service -> AccountRepo : findById(id)
Service -> RoleRepo : findByCode("TEACHER")
Service -> DB : replace account_roles in transaction
Service -> DB : update accounts.role = "TEACHER"
Service --> Controller : AccountResponse
Controller --> Admin : 200 OK
@enduml
```

### 6.3. State Machine

```plantuml
@startuml AdminAccountStatus_StateMachine
[*] --> ACTIVE : account created / approved
ACTIVE --> LOCKED : Admin lock
LOCKED --> ACTIVE : Admin unlock
ACTIVE --> SUSPENDED : Policy action
SUSPENDED --> ACTIVE : Admin restore
ACTIVE --> DEACTIVATED : User/admin deactivation workflow
DEACTIVATED --> ACTIVE : Reinstatement if allowed
ACTIVE --> ANONYMIZED : Data anonymization completed
ANONYMIZED --> [*]

note right of ANONYMIZED
  Terminal for admin management:
  no unlock, no role assignment,
  no PII restoration.
end note
@enduml
```

**Invariant bất biến:**

- Không hard delete `accounts`.
- Không unlock hoặc đổi role account `ANONYMIZED`.
- Role update phải kiểm tra role hợp lệ trong enum `AccountRole` và bảng `roles`.
- Lock account phải thu hồi refresh session.

---

## 7. Domain Event Catalog

### 7.1. Events Published

| Event Name | Trigger | Publisher | Subscriber(s) | Payload Schema | Async? |
|------------|---------|-----------|---------------|----------------|--------|
| `AccountLocked` | Admin khóa account | `AccountManagementService` | Audit/Monitoring, Notification future | `{accountId, actorId, reasonCode, occurredAt}` | No/Future |
| `AccountUnlocked` | Admin mở khóa account | `AccountManagementService` | Audit/Monitoring | `{accountId, actorId, reasonCode, occurredAt}` | No/Future |
| `AccountRoleChanged` | Admin đổi role account | `AccountManagementService` | Audit/Monitoring, JWT/session policy future | `{accountId, oldRole, newRole, actorId, occurredAt}` | No/Future |

### 7.2. Events Consumed

| Event Name | Source | Handler | Action thực hiện |
|------------|--------|---------|------------------|
| `RefreshSessionRevocationRequested` | `AccountManagementService` | `RefreshTokenService` | Thu hồi refresh token/session khi account bị khóa |

---

## 8. Interface Specification (Đặc tả Giao diện)

### 8.1. Service Interface

```java
// @version 1.0
public interface AccountManagementServiceContract {
    Page<AccountResponse> listAccounts(String keyword,
                                       AccountStatus status,
                                       AccountRole role,
                                       Pageable pageable);

    AccountResponse lockAccount(UUID accountId, UUID adminId, String reason);

    AccountResponse unlockAccount(UUID accountId, UUID adminId, String reason);

    AccountResponse changeRole(UUID accountId, UUID adminId, AccountRole role);
}
```

### 8.2. Repository Interface

```java
// Existing codebase contract
public interface AccountRepository extends JpaRepository<Account, UUID> {
    Optional<Account> findByPhoneNumber(String phoneNumber);
    Optional<Account> findByEmailIgnoreCase(String email);
}

public interface RoleRepository extends JpaRepository<Role, UUID> {
    Optional<Role> findByCode(String code);
}
```

---

## 9. API Specification

> Base path đã xác nhận trong codebase: `/api/v1/admin/accounts`. Các sub-path phải được đối chiếu với `AccountAdminController` khi triển khai UI hoặc viết MockMvc tests.

### 9.1. Endpoints Table

> **LƯU Ý:** Các API `GET` (listAccounts) và `PATCH` (changeRole) hiện tại **đang được hoãn lại (Deferred/Pending)** để implement trong giai đoạn sau. Hiện tại chỉ mới tập trung implement `lock` và `unlock`.

| Method | Path | Auth Level | Required Authority | Rate Limit | Idempotent? | Status |
|--------|------|------------|--------------------|------------|-------------|--------|
| `GET` | `/api/v1/admin/accounts?page=&size=&keyword=&status=&role=` | JWT Bearer | `ACCOUNT_MANAGE` | 100/min | Yes | **IMPLEMENTED** |
| `POST` | `/api/v1/admin/accounts/{id}/lock` | JWT Bearer | `ACCOUNT_MANAGE` | 60/min | Yes | **IMPLEMENTED** |
| `POST` | `/api/v1/admin/accounts/{id}/unlock` | JWT Bearer | `ACCOUNT_MANAGE` | 60/min | Yes | **IMPLEMENTED** |
| `PATCH` | `/api/v1/admin/accounts/{id}/role` | JWT Bearer | `ACCOUNT_MANAGE` | 60/min | No | **IMPLEMENTED** |

### 9.2. Request / Response Schemas

#### `POST /api/v1/admin/accounts/{id}/lock`

**Request Body:**

```json
{
  "reason": "Suspicious login activity"
}
```

**Response — 200 OK:**

```json
{
  "accountId": "550e8400-e29b-41d4-a716-446655440000",
  "phoneNumber": "+84901234567",
  "email": "user@example.com",
  "fullName": "Nguyen Van A",
  "roles": ["PARENT"],
  "status": "LOCKED"
}
```

#### `PATCH /api/v1/admin/accounts/{id}/role`

**Request Body:**

```json
{
  "role": "TEACHER"
}
```

**Response — 200 OK:**

```json
{
  "accountId": "550e8400-e29b-41d4-a716-446655440000",
  "roles": ["TEACHER"],
  "status": "ACTIVE"
}
```

---

## 10. Bảng mã lỗi (Error Codes)

| Code | HTTP Status | Message (EN) | Message (VI) | Trigger Condition |
|------|-------------|--------------|--------------|-------------------|
| `VALIDATION_FAILED` | 400 | Validation failed | Dữ liệu không hợp lệ | `reason` trống/quá 500 ký tự hoặc role body sai |
| `AUTH_UNAUTHORIZED` | 401 | Authentication required | Cần đăng nhập | Không có JWT hợp lệ |
| `AUTH_FORBIDDEN` | 403 | Insufficient permissions | Không đủ quyền | Thiếu authority `ACCOUNT_MANAGE` |
| `AUTH_ACCOUNT_NOT_FOUND` | 404 | Account not found | Không tìm thấy tài khoản | `accountId` không tồn tại |
| `IAM_ACCOUNT_ANONYMIZED` | 409 | Invalid account status | Trạng thái tài khoản không cho phép thao tác | Account `ANONYMIZED`, terminal status, hoặc self-lock policy |
| `IAM_ROLE_INVALID` | 400 | Invalid role | Vai trò không hợp lệ | Role không thuộc enum `AccountRole` hoặc không có trong bảng `roles` |
| `IAM_ROLE_CONSISTENCY_CONFLICT` | 409 | Role consistency conflict | Dữ liệu role không nhất quán | `accounts.role` và `account_roles` lệch sau update |

---

## 11. Quy trình Triển khai (Step-by-Step)

### 11.1. Prerequisites

- [ ] ADR-IAM-003 đến ADR-IAM-006 được review.
- [ ] SQL tham chiếu thủ công `V5`, `V11`, `V12` đã chạy thành công.
- [ ] Role seed có đủ code trùng `AccountRole`.
- [ ] Security config guard `/api/v1/admin/accounts/**` bằng `ACCOUNT_MANAGE`.

### 11.2. Implementation Steps

#### Chặng 1 — Backend API

```bash
cd 05-Development/ventourkid-api
./mvnw test -Dtest=AccountManagementServiceTest
```

#### Chặng 2 — Role Consistency

- Khi đổi role, cập nhật `account_roles` trong cùng transaction.
- Nếu dùng `accounts.role` cho quick lookup/JWT response, cập nhật trường này cùng lúc.
- Với multi-role future, xác định primary role rõ trong response.

#### Chặng 3 — Frontend Consumer

- Thay placeholder `/management/roles` bằng màn hình quản lý account-role.
- Gọi API qua `axiosClient`.
- Hiển thị filter role/status và action lock/unlock/change role theo permission `ROLE_MANAGE` hoặc authority tương ứng trả từ API.

### 11.3. Deployment Checklist

- [ ] `mvnw test` xanh.
- [ ] Security tests 401/403 xanh.
- [ ] DB consistency check không trả dòng lệch.
- [ ] Không có PII nhạy cảm trong application logs.

---

## 12. Rollback & Incident Runbook

### 12.1. Điều kiện kích hoạt Rollback

| Điều kiện | Ngưỡng | Người quyết định |
|-----------|--------|------------------|
| Admin hợp lệ bị mất quyền quản lý account | Bất kỳ production incident nào | Tech Lead |
| User không đủ quyền đổi được role/account status | Bất kỳ case nào | Tech Lead + Security |
| Role consistency conflict | Bất kỳ account nào | DBA + Tech Lead |
| Lock account không revoke session | Bất kỳ case xác nhận nào | Security |

### 12.2. Rollback Procedure

```bash
# Re-deploy phiên bản backend trước đó
kubectl rollout undo deployment/ventourkid-api

# Verify security route
curl -i https://[host]/api/v1/admin/accounts

# DB consistency check
SELECT a.id, a.role, r.code
FROM accounts a
LEFT JOIN account_roles ar ON ar.account_id = a.id
LEFT JOIN roles r ON r.id = ar.role_id
WHERE a.role <> r.code;
```

---

## 13. Kịch bản Kiểm thử Chi tiết

### 13.1. Unit Tests

#### TC-UNIT-001 — Lock active account

```gherkin
Feature: Admin locks account
  Background:
    Given test data classification: SYNTHETIC
    And account status is ACTIVE

  Scenario: Lock active account
    When AccountManagementService.lockAccount is called
    Then account status becomes LOCKED
    And RefreshTokenService revokes active sessions
```

#### TC-UNIT-002 — Reject role change for invalid role

```gherkin
Scenario: Invalid role code
  Given test data classification: SYNTHETIC
  When Admin submits role "UNKNOWN_ROLE"
  Then API returns IAM-ROLE-001
  And account_roles is unchanged
```

### 13.2. Integration / Security Tests

#### TC-INT-001 — ACCOUNT_MANAGE required

```gherkin
Scenario: Missing authority
  Given user is authenticated without ACCOUNT_MANAGE
  When GET /api/v1/admin/accounts is called
  Then response status is 403
```

#### TC-INT-002 — Role consistency after change

```gherkin
Scenario: Change account role
  Given account has role PARENT
  When Admin changes role to TEACHER
  Then accounts.role is TEACHER
  And account_roles contains only TEACHER for the account
```

---

## 14. Phương pháp Xác minh

### 14.1. Database Inspection

```sql
SELECT id, phone_number, email, role, status
FROM accounts
WHERE id = '[account_id]';

SELECT a.id, a.role AS denormalized_role, r.code AS canonical_role
FROM accounts a
JOIN account_roles ar ON ar.account_id = a.id
JOIN roles r ON r.id = ar.role_id
WHERE a.id = '[account_id]';
```

### 14.2. Security Verification

```bash
curl -i https://[host]/api/v1/admin/accounts
# Expected: 401

curl -i https://[host]/api/v1/admin/accounts \
  -H "Authorization: Bearer [JWT_WITHOUT_ACCOUNT_MANAGE]"
# Expected: 403
```

---

## 15. Mẫu thử thực tế (API Verification Samples)

### 15.1. Lock Account

```bash
curl -X POST https://[host]/api/v1/admin/accounts/[account_id]/lock \
  -H "Authorization: Bearer [ADMIN_JWT]" \
  -H "Content-Type: application/json" \
  -d '{"reason":"Suspicious activity"}'
```

### 15.2. Change Role

```bash
curl -X PATCH https://[host]/api/v1/admin/accounts/[account_id]/role \
  -H "Authorization: Bearer [ADMIN_JWT]" \
  -H "Content-Type: application/json" \
  -d '{"role":"TEACHER"}'
```

---

## 16. Bảng tổng hợp phân quyền (Authorization Matrix)

| Endpoint | `GUEST` | `PARENT` | `SCHOOL_REPRESENTATIVE` | `TEACHER` | `ADMIN` with `ACCOUNT_MANAGE` |
|----------|---------|----------|--------------------------|-----------|-------------------------------|
| `GET /api/v1/admin/accounts` | ❌ | ❌ | ❌ | ❌ | ✅ |
| `POST /api/v1/admin/accounts/{id}/lock` | ❌ | ❌ | ❌ | ❌ | ✅ |
| `POST /api/v1/admin/accounts/{id}/unlock` | ❌ | ❌ | ❌ | ❌ | ✅ |
| `PATCH /api/v1/admin/accounts/{id}/role` | ❌ | ❌ | ❌ | ❌ | ✅ |

---

## 17. AI Prompt Constraints (CASE 2.0)

### 17.1 Constraint Summary Table

| # | Constraint | Source (ADR/BR) | Last Verified |
|---|------------|-----------------|---------------|
| C1 | Mọi endpoint `/api/v1/admin/accounts/**` phải yêu cầu authority `ACCOUNT_MANAGE`; không chỉ check role string `ADMIN`. | ADR-IAM-003 / BR-IAM-ACCT-001 | 2026-06-29 |
| C2 | Không hard delete account; trạng thái account phải đi qua state machine và không thao tác trên `ANONYMIZED`. | ADR-IAM-004 / BR-IAM-ACCT-002 | 2026-06-29 |
| C3 | Lock account phải revoke refresh sessions thông qua `RefreshTokenService`. | ADR-IAM-005 / BR-IAM-ACCT-003 | 2026-06-29 |
| C4 | Role update phải dùng `account_roles` làm source of truth (yêu cầu đồng bộ `accounts.role` đã bị DEPRECATED). | ADR-IAM-006 / BR-IAM-ROLE-002 | 2026-06-29 |
| C5 | Role input chỉ được nhận các giá trị trong `AccountRole`: `PARENT`, `ADMIN`, `SCHOOL_REPRESENTATIVE`, `SALES_STAFF`, `TOUR_MANAGER`, `TOUR_OPERATOR_STAFF`, `TEACHER`, `TOUR_GUIDE`. | BR-IAM-ROLE-001 | 2026-06-29 |

### 17.2 Constraint Injection Block

```text
[CONSTRAINT BLOCK — Module: Admin Account & Role Management]
Theo VTK-IAM-EDS-003:

1. Guard toàn bộ API admin account bằng authority ACCOUNT_MANAGE.
2. Không hard delete account; không unlock/change role account ANONYMIZED.
3. Khi lock account, gọi RefreshTokenService để revoke refresh sessions.
4. Khi đổi role, cập nhật account_roles trong transaction (đã DEPRECATED đồng bộ accounts.role).
5. Không tự thêm role mới ngoài enum AccountRole và seed roles hiện có.

[CONTEXT BLOCK]
- Bounded Context: Identity & Access Management
- Tech stack: Java Spring Boot, Spring Security, Spring Data JPA, PostgreSQL
- Existing code: AccountAdminController, AccountManagementService, AccountRepository, RoleRepository, RolePermissionService
- Error codes: §10
- Auth matrix: §16
```

---

## PHỤ LỤC

### A. Tài liệu tham chiếu

| Document | Path |
|----------|------|
| SRS | `02-Requirement/Report3_Software_Requirement_Specification.docx.md` |
| SDD | `03-Design/Report4_Software_Design_Document.md` |
| Backend API | `05-Development/ventourkid-api` |
| Existing Service Test | `05-Development/ventourkid-api/src/test/java/com/ventourkids/management/account/service/AccountManagementServiceTest.java` |
| Template EDS | `00-Policy/PHASE-3_EDS.md` |
| TDD Spec | `04-Implement/admin/KTBMS-IAM-TDD-003_admin_account_role_management.md` |
