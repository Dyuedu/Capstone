# ENGINEERING DOCUMENTATION SPECIFICATION
# KTBMS-IAM-EDS-004 — Authentication & Session Lifecycle

| Field | Value |
|-------|-------|
| **Document ID** | `KTBMS-IAM-EDS-004` |
| **Version** | `1.1` |
| **Date** | `2026-07-29` |
| **Status** | `Reconciled to code` |
| **Document Owner** | `Hoang Van Duy — Backend / Requirements Owner` |
| **Author** | `Codex — Technical Documentation Assistant` |
| **Reviewed by** | `[ ] Tech Lead — Pending` |
| **DPO Sign-off** | `[ ] Pending — module xử lý PII và authentication secrets` |
| **Approved by** | `[ ] Principal Architect — Pending` |
| **Last Review** | `2026-07-16` |
| **Based on EDS** | `PHASE-3_EDS.md v2.0` |
| **ADR** | `ADR-IAM-01` |

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-07-16 | Codex — Technical Documentation Assistant | Tạo tài liệu lần đầu từ implementation authentication hiện tại. |
| 2026-07-29 | Claude (AI-assisted) | Đồng bộ với code: **forgot/reset password NAY đã implement** (chuyển vào phạm vi); bổ sung endpoint `/password-reset/otp/send` + `/password-reset`, error code mới (`AUTH_PASSWORD_RESET_INVALID`, `AUTH_PASSWORD_CONFIRM_MISMATCH`, `AUTH_ACCOUNT_NOT_FOUND`, `AUTH_MUST_ACTIVATE_INVITATION`); ghi nhận `AccountStatus` có nhiều giá trị (không chỉ ACTIVE); JWT/Google class ở package `com.ventourkids.security.jwt`. |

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

---

## 1. Tổng quan Module

### 1.1 Mục đích và phạm vi

Module cung cấp lifecycle xác thực chung cho Web và Mobile:

- Gửi OTP đăng ký qua email hoặc SMS.
- Public registration cho Parent; bắt buộc chấp nhận điều khoản và không cho client chọn role.
- Đăng nhập local bằng email/số điện thoại + password.
- Đăng nhập Google bằng token do client nhận từ Google Sign-In.
- **Quên/đặt lại mật khẩu bằng OTP** (`/password-reset/otp/send` → `/password-reset`) — ĐÃ implement (chuyển vào phạm vi 2026-07-29).
- Issue JWT access token và opaque refresh token.
- Xác minh session server-side, refresh có rotation/replay detection và logout có revoke.
- Chuyển JWT claims thành Spring Security authorities cho protected APIs.

Ngoài phạm vi: MFA sau login, account linking giữa LOCAL/GOOGLE, quản trị role/permission, đăng ký School Representative (feature `schoolregistration` — xem `KTBMS-IAM-EDS-001`) và quản lý profile.

### 1.2 Module Metadata

| Field | Value |
|-------|-------|
| **Module Name** | `Authentication & Session Lifecycle` |
| **Bounded Context** | `Identity & Access Management` |
| **Data Classification** | `PII + Authentication Secrets` |
| **Compliance Scope** | `Internal privacy/security policy; DPO legal mapping pending` |
| **Upstream Dependencies** | `PostgreSQL`, `Redis 7`, `SMS Gateway`, `SendGrid Email`, `Google UserInfo` |
| **Downstream Consumers** | `Spring Security protected APIs`, `VentourKids Web`, `VentourKids Mobile` |

### 1.3 Current Tech Stack

| Layer | Technology / Current implementation |
|-------|-------------------------------------|
| Backend | Java 17, Spring Boot 3.5.15, Spring MVC, Spring Security 6 |
| Persistence | Spring Data JPA + PostgreSQL; `ddl-auto=none` |
| Ephemeral auth state | Spring Data Redis + Redis 7 |
| Token | JJWT 0.12.6, HMAC access JWT; 32-byte opaque refresh token |
| Password | Spring Security `BCryptPasswordEncoder` |
| API docs | springdoc-openapi 2.8.5 |
| Web | React 19, Vite 8, Axios, Zustand; cookie credentials |
| Mobile | Flutter SDK 3.10, Dio 5.9, Riverpod, `flutter_secure_storage` |
| Tests | JUnit 5, Mockito, Spring Security Test, H2; Vitest; Flutter Test |

### 1.4 Business Rules

| Rule ID | Rule |
|---------|------|
| `BR-AUTH-001` | Identifier đăng ký/login là email lowercase hoặc số điện thoại normalize E.164. |
| `BR-AUTH-002` | OTP có 6 chữ số mặc định, TTL 300s, cooldown 60s, tối đa 5 lần sai. |
| `BR-AUTH-003` | Public registration không nhận role và luôn gán `PARENT`. |
| `BR-AUTH-004` | Local password phải đạt policy và chỉ lưu BCrypt hash. |
| `BR-AUTH-005` | Account chỉ login/refresh/session khi status là `ACTIVE`. (`AccountStatus` có nhiều giá trị: `ACTIVE, LOCKED, SUSPENDED, DEACTIVATED, ANONYMIZED, PENDING_SCHOOL_REVIEW, PHONE_VERIFICATION_PENDING, ADMIN_APPROVAL_PENDING, REVISION_REQUIRED, FINAL_REJECTED` — mọi giá trị ≠ ACTIVE bị chặn login.) |
| `BR-AUTH-013` | Reset password: gửi OTP tới email/phone đã tồn tại (`/password-reset/otp/send`), verify OTP + `newPassword`/`confirmPassword` khớp policy (`/password-reset`); sau reset thu hồi refresh sessions. Account tạo qua invitation phải activate trước (`AUTH_MUST_ACTIVATE_INVITATION`). |
| `BR-AUTH-006` | Access JWT chứa subject account ID, unique JTI, roles, permissions, issued/expiry time. |
| `BR-AUTH-007` | Refresh token là opaque single-use token, lưu hash trong Redis và rotate mỗi lần dùng. |
| `BR-AUTH-008` | Reuse refresh token đã revoke làm revoke toàn bộ refresh sessions của account. |
| `BR-AUTH-009` | Logout blacklist access JTI và revoke refresh token nếu được cung cấp. |
| `BR-AUTH-010` | Quyền được đọc từ RBAC DB khi issue token/session; không tin quyền từ client. |
| `BR-AUTH-011` | LOCAL và GOOGLE cùng email không tự động link; trả provider mismatch. |
| `BR-AUTH-012` | Không log credential, OTP hoặc bất kỳ raw token/secret nào. |

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Requirement ID | Loại | Mô tả | Thành phần Code | Security/Privacy Target | ADR |
|----------------|------|-------|-----------------|-------------------------|-----|
| `US-AUTH-001` | US | Parent đăng ký bằng OTP | `AuthController`, `AuthService.register`, `OtpService` | Verified identifier, least privilege | `ADR-IAM-01` |
| `US-AUTH-002` | US | User login local/Google | `AuthService.login/googleLogin` | Authentication | `ADR-IAM-01` |
| `US-AUTH-003` | US | Client refresh phiên an toàn | `RefreshTokenService.rotate` | Replay protection | `ADR-IAM-01` |
| `US-AUTH-004` | US | User logout/revoke session | `AuthService.logout`, `JwtBlacklistService` | Session termination | `ADR-IAM-01` |
| `BR-AUTH-003` | BR | Cấm self-assign role | `rejectRole`, `assignSystemRole(PARENT)` | Prevent privilege escalation | `ADR-IAM-01` |
| `BR-AUTH-006` | BR | Signed access JWT | `JwtTokenProvider` | Integrity | `ADR-IAM-01` |
| `BR-AUTH-007/008` | BR | Rotate và detect reuse | `RefreshTokenService` | Session security | `ADR-IAM-01` |
| `BR-AUTH-010` | BR | DB-backed RBAC | `AccountPermissionRepository`, `AccountRoleAssignmentRepository` | Authorization | `ADR-IAM-01` |

---

## 3. Architecture Decision Records (ADR)

### ADR-IAM-01 — JWT access + opaque refresh token trong Redis

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | Tech Lead, Backend/Web/Mobile Owners |
| **Date** | 2026-07-16 |
| **Supersedes** | N/A |

**Decision:** Spring Security stateless; PostgreSQL là source of truth cho account/RBAC; Redis là source of truth runtime cho OTP, rate limit, refresh session và JWT blacklist. Web dùng HttpOnly cookie; Mobile dùng secure storage + Bearer.

**Trade-off:** Redis là dependency bắt buộc và permissions trong JWT chỉ cập nhật khi token mới được issue.

Chi tiết đầy đủ: `03-Design/ADR/ADR-IAM-01_authentication-and-session-architecture.md`.

---

## 4. Non-Functional Requirements & SLA

### 4.1 Performance & Availability

| Category | Requirement | Target | Measurement |
|----------|-------------|--------|-------------|
| Latency | Login/refresh/session p95 (không tính provider outage) | `< 500ms` | k6 + Micrometer |
| Latency | JWT filter p95 | `< 20ms` | Micrometer timer |
| Availability | Auth API monthly | `99.9%` proposed | Uptime monitor |
| Reliability | Refresh rotation atomicity | `100%` single-use | Concurrency integration test |

### 4.2 Data Integrity & Retention

| Data | Storage | Retention / TTL | Verification |
|------|---------|-----------------|--------------|
| Account/RBAC | PostgreSQL | Theo account/privacy policy | DB inspection |
| OTP/pending/attempt | Redis | 300s mặc định | Redis TTL |
| OTP cooldown | Redis | 60s mặc định | Redis TTL |
| Rate-limit counter | Redis | 60s mặc định | Redis TTL |
| Refresh session | Redis | 604800s mặc định | Redis TTL |
| Revoked refresh marker | Redis | đủ replay-detection TTL | Unit/integration test |
| JWT blacklist JTI | Redis | phần TTL access token còn lại | Redis TTL |

### 4.3 Security

| Category | Requirement | Target | Verification |
|----------|-------------|--------|--------------|
| Transport | TLS cho non-local environment | TLS 1.2+; 1.3 preferred | SSL scan |
| Password | BCrypt, không plaintext | 100% local accounts | DB sampling without raw password |
| Token | Production secret ≥ 32 bytes, không default | 100% deploys | startup/config gate |
| Access control | RBAC least privilege | 100% protected endpoints | security tests |
| Logging | Không credential/token/OTP | Zero occurrence | log scan |
| Cookie | HttpOnly, Secure, SameSite Strict | 100% Web token cookies | response-header test |

### 4.4 Capacity Planning

Redis phải có shared deployment, persistence/HA phù hợp risk appetite và memory alert theo tổng active refresh sessions. Backend có thể scale ngang khi cùng dùng JWT access secret, PostgreSQL và Redis. Target tải cụ thể cần được xác nhận bằng load profile trước production.

---

## 5. Static Modeling (Mô hình Tĩnh)

### 5.1 Class Diagram (PlantUML)

```plantuml
@startuml Authentication_ClassDiagram
class AuthController
class AuthService
class OtpService
class RateLimitService
class RefreshTokenService
class JwtTokenProvider
class JwtAuthenticationFilter
class JwtBlacklistService
class GoogleTokenProvider
class Account
class Role
class Permission
interface AccountRepository
interface AccountRoleAssignmentRepository
interface AccountPermissionRepository
database PostgreSQL
database Redis

AuthController --> AuthService
AuthService --> OtpService
AuthService --> RateLimitService
AuthService --> RefreshTokenService
AuthService --> JwtTokenProvider
AuthService --> JwtBlacklistService
AuthService --> GoogleTokenProvider
AuthService --> AccountRepository
AuthService --> AccountRoleAssignmentRepository
AuthService --> AccountPermissionRepository
JwtAuthenticationFilter --> JwtTokenProvider
JwtAuthenticationFilter --> JwtBlacklistService
AccountRepository --> PostgreSQL
AccountRoleAssignmentRepository --> PostgreSQL
AccountPermissionRepository --> PostgreSQL
OtpService --> Redis
RateLimitService --> Redis
RefreshTokenService --> Redis
JwtBlacklistService --> Redis
@enduml
```

### 5.2 PostgreSQL Structure (current)

```sql
accounts(id uuid PK, phone_number varchar(20) UNIQUE NULL,
         email varchar(254) UNIQUE NULL, password_hash varchar(255) NULL,
         auth_provider varchar(32) NOT NULL, full_name varchar,
         status varchar(64) NOT NULL, terms_accepted_at timestamptz,
         terms_version varchar(40), created_at timestamptz, updated_at timestamptz)
roles(id uuid PK, code varchar UNIQUE, ...)
permissions(id uuid PK, code varchar UNIQUE, ...)
account_roles(account_id uuid FK, role_id uuid FK, assigned_at timestamptz)
role_permissions(role_id uuid FK, permission_id uuid FK, granted_at timestamptz)
```

`refresh_sessions` còn tồn tại trong SQL/entity cũ nhưng runtime `RefreshTokenService` hiện dùng Redis. Không được tạo write path thứ hai nếu chưa có ADR migration.

### 5.3 Redis Key Model

| Key pattern | Value | TTL |
|-------------|-------|-----|
| `auth:otp:{identifier}` | SHA-256(identifier:otp) | OTP TTL |
| `auth:otp:attempt:{identifier}` | failed count | OTP TTL |
| `auth:otp:cooldown:{identifier}` | `locked` | cooldown |
| `auth:register:pending:{identifier}` | `pending` | OTP TTL |
| `rate:auth:{operation}:...` | request count | rate window |
| `auth:refresh:token:{sha256(token)}` | Redis hash metadata/status | refresh/replay TTL |
| `auth:refresh:account:{accountId}` | Set of token hashes | refresh TTL |
| JWT blacklist key (service-owned) | revoked JTI | access TTL |

---

## 6. Dynamic Modeling (Mô hình Động)

### 6.1 Login + token issue

```plantuml
@startuml Authentication_Login
actor Client
participant AuthController
participant AuthService
participant RateLimitService
database PostgreSQL
participant JwtTokenProvider
participant RefreshTokenService
database Redis

Client -> AuthController : POST /api/v1/auth/login
AuthController -> AuthService : login(request, ip, userAgent)
AuthService -> RateLimitService : check(login key)
RateLimitService -> Redis : INCR + EXPIRE
AuthService -> PostgreSQL : find account + roles + permissions
AuthService -> AuthService : BCrypt verify + ACTIVE check
AuthService -> JwtTokenProvider : generateAccessToken
AuthService -> RefreshTokenService : create(account, device, ip, UA)
RefreshTokenService -> Redis : store token hash + account index + TTL
AuthService --> AuthController : AuthTokensResponse
AuthController --> Client : 200 JSON + HttpOnly cookies
@enduml
```

### 6.2 Refresh + replay detection

```plantuml
@startuml Authentication_Refresh
actor Client
participant AuthService
participant RefreshTokenService
database Redis
database PostgreSQL
participant JwtTokenProvider

Client -> AuthService : refresh(raw refresh, old access)
AuthService -> Redis : rate limit by SHA-256(raw refresh)
AuthService -> RefreshTokenService : rotate(raw refresh)
RefreshTokenService -> Redis : lookup hashed token
alt token ACTIVE
  RefreshTokenService -> PostgreSQL : load account
  RefreshTokenService -> Redis : mark old REVOKED; store new hash
  AuthService -> JwtTokenProvider : issue access from current RBAC
  AuthService -> Redis : blacklist old access JTI if parseable
  AuthService --> Client : new access + refresh
else token REVOKED/reused
  RefreshTokenService -> Redis : revoke all account refresh sessions
  AuthService --> Client : 401 AUTH_REFRESH_REUSE_DETECTED
else missing/expired
  AuthService --> Client : 401 AUTH_REFRESH_INVALID
end
@enduml
```

### 6.3 Session State Machine

```plantuml
@startuml Authentication_Session_State
[*] --> NO_SESSION
NO_SESSION --> ACTIVE : login / Google login
ACTIVE --> ROTATED : refresh
ROTATED --> ACTIVE : new token pair issued
ACTIVE --> REVOKED : logout / admin revocation
ROTATED --> COMPROMISED : old refresh reused
COMPROMISED --> REVOKED : revoke all account sessions
ACTIVE --> EXPIRED : token TTL reached
REVOKED --> NO_SESSION
EXPIRED --> NO_SESSION
@enduml
```

**Invariants:** refresh token chỉ thành công một lần; inactive account không được issue token mới; role/permission không lấy từ request; raw secret không lưu Redis/DB/log.

---

## 7. Domain Event Catalog

Implementation auth core hiện **không publish/consume domain event**. Side effects hiện là đồng bộ: gửi OTP, ghi account/RBAC và cập nhật Redis. Khi bổ sung audit/Kafka event phải tạo schema/version và không đưa secret/OTP/token vào payload.

| Candidate Event | Trigger | Payload tối thiểu an toàn | Status |
|-----------------|---------|---------------------------|--------|
| `AccountRegistered` | Register thành công | accountId, provider, occurredAt | Proposed |
| `AuthenticationSucceeded` | Login thành công | accountId, channel, occurredAt | Proposed |
| `RefreshTokenReuseDetected` | Reuse detected | accountId, occurredAt, correlationId | Proposed |
| `SessionRevoked` | Logout/admin revoke | accountId, occurredAt | Proposed |

---

## 8. Interface Specification (Đặc tả Giao diện)

### 8.1 Service Contract v1.0

```java
public interface AuthenticationUseCases {
    void sendRegisterOtp(RegisterOtpSendRequest request, AuthRequestContext context);
    AccountResponse register(RegisterRequest request);
    void sendPasswordResetOtp(PasswordResetOtpSendRequest request, AuthRequestContext context);
    void resetPassword(ResetPasswordRequest request);
    AuthTokensResponse login(LoginRequest request, AuthRequestContext context);
    AuthTokensResponse googleLogin(String googleToken, String deviceId, AuthRequestContext context);
    AuthTokensResponse refresh(String refreshToken, String oldAccessToken, AuthRequestContext context);
    void logout(String accessToken, String refreshToken);
    AuthSessionResponse getSession(UUID authenticatedAccountId);
}
```

Interface trên mô tả public behavior của `AuthService`; code hiện dùng concrete service, chưa tách Java interface.

### 8.2 Repository Contracts

- `AccountRepository`: find by normalized email/phone, uniqueness check, find/save account.
- `AccountRoleAssignmentRepository`: persist assignment, query role codes by account ID.
- `AccountPermissionRepository`: query effective permission codes by account ID.
- `RoleRepository`: resolve system role by code.

### 8.3 Client Contracts

- Web Axios: `withCredentials=true`; một shared refresh Promise; retry original request tối đa một lần.
- Mobile Dio: Bearer interceptor; một shared refresh Future; save rotated pair bằng secure storage; clear token khi refresh fail.

---

## 9. API Specification

### 9.1 Endpoints Table

| Method | Path | Auth | Rate limit default | Idempotent |
|--------|------|------|--------------------|------------|
| POST | `/api/v1/auth/register/otp/send` | Public | 5/60s per IP+identifier; cooldown 60s | No |
| POST | `/api/v1/auth/register` | Public (201) | OTP controls | No |
| POST | `/api/v1/auth/password-reset/otp/send` | Public | OTP controls (cooldown/attempts) | No |
| POST | `/api/v1/auth/password-reset` | Public | OTP controls | No |
| POST | `/api/v1/auth/login` | Public | 10/60s per IP+identifier | No |
| POST | `/api/v1/auth/google-login` | Public | Not separately enforced in current code | No |
| GET | `/api/v1/auth/session` | Authenticated | Global infrastructure only | Yes |
| POST | `/api/v1/auth/refresh` | Public with refresh token | 30/60s per refresh hash | No |
| POST | `/api/v1/auth/logout` | Public/idempotent cleanup | Global infrastructure only | Yes |

### 9.2 Core Schemas

**Send OTP**

```json
{ "identifier": "parent@example.com" }
```

**Register**

```json
{
  "identifier": "parent@example.com",
  "fullName": "Nguyen Van A",
  "password": "P@ssw0rd123",
  "otpCode": "123456",
  "termsAccepted": true
}
```

**Password reset** (`/password-reset/otp/send` nhận `{ "identifier": "..." }`; rồi `/password-reset`)

```json
{ "identifier": "parent@example.com", "otpCode": "123456", "newPassword": "P@ssw0rd123", "confirmPassword": "P@ssw0rd123" }
```

**Login / Google login**

```json
{ "identifier": "parent@example.com", "password": "P@ssw0rd123", "deviceId": "web-uuid" }
```

```json
{ "googleToken": "google-access-token", "deviceId": "mobile-device-id" }
```

**Token response (`ApiResponse.data`)**

```json
{
  "accessToken": "eyJ...",
  "refreshToken": "opaque-base64url-token",
  "tokenType": "Bearer",
  "expiresIn": 3600
}
```

Web đồng thời nhận cookies `accessToken` và `refreshToken` với `HttpOnly`, `Secure` theo config, path `/`, `SameSite=Strict`.

**Session response (`ApiResponse.data`)**

```json
{
  "accountId": "550e8400-e29b-41d4-a716-446655440000",
  "phoneNumber": null,
  "email": "parent@example.com",
  "fullName": "Nguyen Van A",
  "roles": ["PARENT"],
  "permissions": ["PROFILE_READ", "PROFILE_UPDATE"]
}
```

Refresh token được lấy theo thứ tự body rồi cookie. Old access token được lấy từ Bearer header rồi cookie để blacklist nếu parse được.

---

## 10. Bảng mã lỗi (Error Codes)

| Code | HTTP | Trigger |
|------|------|---------|
| `VALIDATION_FAILED` | 400 | DTO/domain validation fail |
| `AUTH_ROLE_NOT_ALLOWED` | 400 | Public request gửi role |
| `AUTH_PHONE_EXISTS` | 409 | Phone đã tồn tại |
| `AUTH_EMAIL_EXISTS` | 409 | Email đã tồn tại |
| `AUTH_OTP_EXPIRED` | 400 | Không còn OTP/pending marker |
| `AUTH_OTP_INVALID` | 400 | OTP sai dưới max attempts |
| `AUTH_OTP_LOCKED` | 429 | Đạt max attempts |
| `AUTH_OTP_RESEND_TOO_SOON` | 429 | Cooldown còn hiệu lực |
| `AUTH_RATE_LIMITED` | 429 | Vượt operation rate limit |
| `AUTH_BAD_CREDENTIALS` | 401 | Identifier/password/provider không khớp |
| `AUTH_ACCOUNT_NOT_FOUND` | 404 | Không có account cho identifier (vd password-reset OTP) |
| `AUTH_MUST_ACTIVATE_INVITATION` | 403 | Account tạo qua invitation chưa activate (không login/reset thường) |
| `AUTH_PASSWORD_RESET_INVALID` | 400 | Reset password thiếu/hết OTP hoặc token reset không hợp lệ |
| `AUTH_PASSWORD_CONFIRM_MISMATCH` | 400 | `newPassword` ≠ `confirmPassword` |
| `AUTH_ACCOUNT_INACTIVE` | 403 | Account không ACTIVE |
| `AUTH_PROVIDER_MISMATCH` | 409 | Email thuộc provider khác |
| `AUTH_INVALID_TOKEN` | 400 | Google payload thiếu email hợp lệ |
| `AUTH_PROVIDER_EMAIL_UNVERIFIED` | 401 | Provider trả `email_verified=false` |
| `AUTH_REFRESH_MISSING` | 400 | Không có refresh token |
| `AUTH_REFRESH_INVALID` | 401 | Refresh token thiếu store/expired/invalid |
| `AUTH_REFRESH_REUSE_DETECTED` | 401 | Reuse token revoked/rotated |
| `AUTH_SESSION_INVALID` | 401 | JWT subject không còn account |
| `AUTH_ROLE_CONFIG_MISSING` | 500 | Role hệ thống chưa bootstrap |
| `AUTH_UNAUTHORIZED` | 401 | Protected API không có auth hợp lệ |
| `ACCESS_DENIED` | 403 | Authenticated nhưng thiếu authority |

---

## 11. Quy trình Triển khai (Step-by-Step)

### 11.1 Prerequisites

- [ ] PostgreSQL schema account/RBAC đã áp dụng đúng thứ tự SQL migration/reference.
- [ ] Redis reachable từ mọi API instance.
- [ ] Role `PARENT` và permission mapping đã bootstrap.
- [ ] `JWT_ACCESS_SECRET` là secret production riêng, ≥ 32 bytes và không dùng default.
- [ ] PostgreSQL/Redis/SMS/SendGrid/Google egress configuration đã sẵn sàng.
- [ ] `AUTH_COOKIE_SECURE=true` ở non-local HTTPS.
- [ ] CORS origins/patterns không wildcard ngoài danh sách tin cậy.

### 11.2 Deployment

```bash
cd 05-Development/ventourkid-api
./mvnw test
./mvnw spring-boot:run
```

Web và Mobile phải trỏ `apiBaseUrl` tới cùng API version. Không copy backend secrets sang Vite env hoặc Flutter assets.

### 11.3 Verification Checklist

- [ ] `/actuator/health` trả `UP`.
- [ ] OTP email và phone delivery hoạt động với synthetic account.
- [ ] Register tạo account + `PARENT` assignment.
- [ ] Login, session, refresh rotation và logout smoke test thành công.
- [ ] Reuse old refresh token trả 401 và revoke account sessions.
- [ ] Cookie flags đúng trên HTTPS; Mobile Bearer flow hoạt động.
- [ ] Log scan không chứa password/OTP/token.

---

## 12. Rollback & Incident Runbook

### 12.1 Trigger Conditions

| Điều kiện | Ngưỡng | Owner |
|-----------|--------|-------|
| Login/refresh error rate | > 5% trong 5 phút | On-call + Backend Owner |
| Refresh reuse false positive | Bất kỳ confirmed case | Security Owner |
| Token/credential xuất hiện trong log | Bất kỳ case | Security Owner + DPO |
| JWT signing secret bị lộ | Bất kỳ nghi ngờ hợp lý | Incident Commander |
| Redis auth-state inconsistency | Ảnh hưởng nhiều user | Backend Owner |

### 12.2 Rollback Procedure

1. Dừng rollout và deploy lại application artifact trước đó.
2. Không rollback/drop schema bằng thao tác phá hủy; restore/migrate forward theo runbook DB.
3. Nếu secret bị lộ: rotate secret, revoke/flush auth session keys theo scope được phê duyệt và buộc login lại. Không flush toàn Redis nếu chưa xác nhận key namespace.
4. Verify health, login, session, refresh và logout bằng synthetic account.
5. Theo dõi 401/403/429/5xx ít nhất 15 phút.

### 12.3 Notification & PIR

Thông báo on-call ngay; thông báo Security/DPO khi có khả năng lộ PII/secret. Legal notification timeline do DPO xác định theo incident thực tế. Hoàn thành PIR trong 48 giờ với timeline, impact, root cause, remediation và prevention.

---

## 13. Kịch bản Kiểm thử Chi tiết

Test data mặc định: `SYNTHETIC`; không dùng production email/phone/token.

### 13.1 Unit

- OTP chọn đúng Email/SMS channel, normalize identifier, cleanup khi delivery fail.
- Register cấm role, yêu cầu terms/OTP, BCrypt password, gán `PARENT`.
- Login normalize identifier, không tiết lộ account existence, từ chối provider/status sai.
- Google login tạo GOOGLE Parent hoặc từ chối provider mismatch/unverified email.
- JWT issue đúng subject/JTI/roles/permissions/TTL.
- Refresh create/rotate/revoke/replay detection.
- JWT filter tạo đúng `ROLE_*` và permission authorities; bỏ qua invalid/blacklisted token.

### 13.2 Integration/Security

- Concurrent refresh với cùng token: đúng một request thành công; request còn lại kích hoạt reuse handling.
- `/auth/session` không có token trả 401; inactive account trả 403.
- Public register có `role=ADMIN` không tạo account/assignment.
- Cookie có HttpOnly/Secure/SameSite; CORS chỉ cho configured origins với credentials.
- Log capture không chứa raw password, OTP, Google/access/refresh token.

Chi tiết TC và trạng thái nằm tại `06-Testing/KTBMS-IAM-TDD-004_authentication-session.md`.

---

## 14. Phương pháp Xác minh

```bash
cd 05-Development/ventourkid-api
./mvnw -Dtest=AuthServiceTest,RefreshTokenServiceTest,JwtAuthenticationFilterTest test
```

```bash
# Chỉ kiểm tra metadata; tuyệt đối không in raw values production
redis-cli --scan --pattern 'auth:refresh:*'
redis-cli TTL 'auth:otp:test@example.com'
```

```sql
SELECT a.id, a.auth_provider, a.status, r.code
FROM accounts a
JOIN account_roles ar ON ar.account_id = a.id
JOIN roles r ON r.id = ar.role_id
WHERE a.email = 'synthetic-auth@example.test';
```

---

## 15. Mẫu thử thực tế (API Verification Samples)

```bash
curl -i -c /tmp/vk-cookie.txt \
  -H 'Content-Type: application/json' \
  -d '{"identifier":"synthetic-auth@example.test","password":"Test@12345","deviceId":"docs-smoke"}' \
  http://localhost:8080/api/v1/auth/login

curl -i -b /tmp/vk-cookie.txt http://localhost:8080/api/v1/auth/session

curl -i -b /tmp/vk-cookie.txt -c /tmp/vk-cookie.txt \
  -X POST http://localhost:8080/api/v1/auth/refresh

curl -i -b /tmp/vk-cookie.txt -X POST http://localhost:8080/api/v1/auth/logout
```

Không paste token thật vào issue, chat, screenshot hoặc tài liệu evidence.

---

## 16. Bảng tổng hợp phân quyền (Authorization Matrix)

| Endpoint | Guest | Active authenticated account | Inactive account | Required role |
|----------|-------|------------------------------|------------------|---------------|
| Send OTP (register) | ✅ | ✅ | ✅ | None |
| Register Parent | ✅ | ✅ (new identifier only) | ✅ | None |
| Send password-reset OTP / Reset password | ✅ (identifier phải tồn tại) | ✅ | ✅ | None |
| Login / Google login | ✅ | N/A | ❌ 403 after credential/provider validation | None |
| Refresh | ✅ với valid refresh | ✅ | ❌ 403 + revoke all | None |
| Logout | ✅ idempotent | ✅ | ✅ cleanup | None |
| Session | ❌ 401 | ✅ | ❌ 403 | Any authenticated authority |
| Protected business APIs | ❌ 401 | Theo permission matcher/method security | ❌ | Endpoint-specific permission |

Identity của protected request là JWT `sub` đã verify, được expose qua `Authentication.getName()`; không lấy accountId từ body/query.

---

## 17. AI Prompt Constraints (CASE 2.0)

### 17.1 Constraint Summary

| # | Constraint | Source | Last Verified |
|---|------------|--------|---------------|
| C1 | Giữ API stateless; JWT filter là nơi tạo SecurityContext. | `ADR-IAM-01` | 2026-07-16 |
| C2 | Public register luôn `PARENT`, cấm client role. | `BR-AUTH-003` | 2026-07-16 |
| C3 | Redis lưu hash/metadata có TTL, không raw OTP/refresh. | `BR-AUTH-002/007` | 2026-07-16 |
| C4 | Roles/permissions lấy từ repositories khi issue/session. | `BR-AUTH-010` | 2026-07-16 |
| C5 | Controller mapping HTTP; service điều phối; provider/store class xử lý chuyên biệt. | `ADR-IAM-01` | 2026-07-16 |
| C6 | Web cookie; Mobile secure storage + Bearer; single-flight refresh. | `ADR-IAM-01` | 2026-07-16 |

### 17.2 Constraint Injection Block

```text
[CONSTRAINT BLOCK — Module: Authentication & Session Lifecycle]
Theo KTBMS-IAM-EDS-004 và ADR-IAM-01:
1. Không tạo HttpSession; protected identity chỉ lấy từ verified JWT subject/Authentication.
2. Không nhận role/permission/accountId tin cậy từ public client; register gán PARENT qua role repository.
3. OTP và refresh token phải dùng SecureRandom, Redis hash/metadata + TTL; không lưu hoặc log raw secrets.
4. Refresh phải single-use rotation; reuse phải revoke toàn bộ refresh sessions của account.
5. Issue JWT từ roles/permissions hiện tại trong PostgreSQL; filter map role thành ROLE_{code} và permission thành authority.
6. Web không lưu raw token trong localStorage; Mobile chỉ lưu qua flutter_secure_storage; cả hai retry sau refresh tối đa một lần.
7. Giữ error codes §10 và API contracts §9; tests phải cover scenarios §13 và Test Spec KTBMS-IAM-TDD-004.
```

### 17.3 Quality Checklist

- [ ] Constraint traceable về ADR/BR.
- [ ] Không bịa interface/class ngoài §8 hoặc codebase.
- [ ] Không đổi storage source of truth của refresh session nếu chưa có ADR.
- [ ] Không giảm cookie/security flags để sửa lỗi môi trường.
- [ ] Security test fail với implementation guard bị loại bỏ.

---

*Template source: `00-Policy/PHASE-3_EDS.md` v2.0.*
