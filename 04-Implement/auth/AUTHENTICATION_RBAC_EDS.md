# AUTHENTICATION_RBAC_EDS

## Document Control

- **Document ID:** `VENTOURKIDS-AUTH-IMP-001`
- **Owner:** Architecture / Backend Lead
- **Reviewer:** Product Owner, Security Reviewer, QA Lead
- **Status:** Ready for Test Spec

### Changelog

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0 | 2026-06-24 | BMAD Architect + Technical Writer | Initial MVP EDS for authentication, session lifecycle, and RBAC |

## 1. Module Overview

Auth/RBAC module defines:

- account registration/login
- JWT access token + refresh token lifecycle
- web cookie session behavior
- bearer token support where needed
- account status check
- role/permission resolution
- authorization matrix baseline for protected modules

This module is a hard dependency for all protected MVP modules.

## 2. Scope / Out of Scope

### In Scope

- register via OTP-backed or password-capable onboarding path already described by PRD and codebase
- login via phone/email/password and Google OAuth
- refresh/logout/session invalidation
- role-to-permission mapping
- account status enforcement
- `GET /api/v1/auth/session` and `GET /api/v1/me/profile`

### Out of Scope

- dynamic authorization policy editing UI
- social login beyond Google
- passwordless universal login redesign
- organization SSO
- cross-tenant federation

## 3. Source of Truth

- PRD: FR-4, FR-5, FR-6, FR-7
- Architecture:
  - `ventourkids-architecture.md`
  - `ventourkids-api-boundary.md`
  - `ventourkids-data-boundary.md`
  - `ventourkids-adrs.md`
- Project Context: `_bmad-output/project-context.md`
- Existing code:
  - `05-Development/ventourkid-api/src/main/java/com/ventourkids/config/security/SecurityConfig.java`
  - `05-Development/ventourkid-api/src/main/java/com/ventourkids/security/jwt/JwtTokenProvider.java`
  - `05-Development/ventourkid-api/src/main/java/com/ventourkids/security/permission/RolePermissionService.java`
  - `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/identity/controller/AuthController.java`
  - `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/identity/service/AuthService.java`

## 4. Related PRD Sections

- `§4.2 Authentication, Profile & Privacy`
- `§5 Role Permission Matrix`
- `§6 Sensitive Data Governance`
- `§7 MVP Release Boundary`
- `§14 Cross-Cutting NFRs`

## 5. Related BR

Derived BRs from validated PRD:

- `BR-AUTH-001`: Client must not self-assign role during registration.
- `BR-AUTH-002`: Protected resources require valid session and scope-aware authorization.
- `BR-AUTH-003`: Parent may only access linked child scope.
- `BR-AUTH-004`: Authorization-sensitive data must be masked and filtered by role.
- `BR-AUTH-005`: Auth changes and sensitive access must be auditable.

## 6. Related UC

- `UC-AUTH-001` Register account
- `UC-AUTH-002` Login
- `UC-AUTH-003` Refresh session
- `UC-AUTH-004` Logout
- `UC-AUTH-005` Read current user and permissions

## 7. Related ADR

- `ADR-001` Modular monolith backend
- `ADR-007` RBAC enforced in four layers
- `ADR-009` Outbox/domain events for async side effects

## 8. Traceability Matrix

| EDS Item | PRD / BR / UC / ADR / NFR |
|---|---|
| Register / login / refresh endpoints | FR-4, FR-5, FR-6, UC-AUTH-001..004 |
| Role permission resolution | `§5 Role Permission Matrix`, BR-AUTH-002, ADR-007 |
| Session/token storage policy | FR-6, Security NFR |
| Masked profile/self scope rules | FR-7, BR-AUTH-004 |
| Audit events for auth flows | FR-33, BR-AUTH-005 |

## 9. NFR / SLA

### Performance

- Login p95 <= 500ms under normal load
- Refresh p95 <= 300ms
- Permission resolution in-request should not trigger N+1 role/permission lookups

### Reliability

- Refresh token rotation must be deterministic and idempotent on retry-safe paths
- Logout must invalidate current refresh lineage

### Security

- 100% protected endpoints behind authentication and authorization checks
- Refresh token hashes only; no plain refresh token persistence
- Cookies HttpOnly and SameSite strict for web

## 10. Static Model

```plantuml
@startuml
skinparam classAttributeIconSize 0

class Account
class AccountRole
class RefreshSession
class JwtTokenProvider
class RolePermissionService
class AuthService
class AuthController

AuthController --> AuthService
AuthService --> JwtTokenProvider
AuthService --> RolePermissionService
AuthService --> RefreshSession
AuthService --> Account
Account --> AccountRole
@enduml
```

## 11. Sequence Diagram

```plantuml
@startuml
actor Client
participant "AuthController" as C
participant "AuthService" as S
participant "JwtTokenProvider" as J
database "PostgreSQL" as DB

Client -> C: POST /api/v1/auth/login
C -> S: login(request, context)
S -> DB: load account by identifier
S -> S: validate password + status
S -> J: generate access/refresh tokens
S -> DB: persist refresh session hash
S --> C: AuthTokensResponse
C --> Client: ApiResponse + Set-Cookie
@enduml
```

## 12. Domain Events

- `auth.registered`
- `auth.logged_in`
- `auth.session_refreshed`
- `auth.logged_out`
- `auth.permission_scope_viewed`

## 13. API Specification

### Confirmed MVP Contract

- `POST /api/v1/auth/register/otp/send`
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/google-login`
- `GET /api/v1/auth/session`
- `POST /api/v1/auth/refresh`
- `POST /api/v1/auth/logout`
- `GET /api/v1/me/profile`
- `PATCH /api/v1/me/profile`
- `POST /api/v1/admin/accounts/{accountId}/lock`
- `POST /api/v1/admin/accounts/{accountId}/unlock`

### Proposed Contract

- `GET /api/v1/me/permissions` - PROPOSED - DO NOT INCLUDE IN MVP STORY UNLESS APPROVED.
- Legacy architecture shorthand `GET /me` is quarantined. Use `GET /api/v1/auth/session` and `GET /api/v1/me/profile` for Wave 1 stories.

## 14. DTO Contract

### Request DTOs

- `RegisterRequest`
  - identifier
  - password
  - termsAccepted
  - optional login identifier type if already modeled
- `LoginRequest`
  - identifier
  - password
- `RefreshRequest`
  - refreshToken only if bearer-based path is used; cookie path may omit body
- `AccountStatusChangeRequest`
  - reason

### Response DTOs

- `AuthTokensResponse`
  - accessToken or cookie-set outcome
  - expiresIn
  - refreshToken only where policy allows non-cookie transport
- `AuthSessionResponse`
  - accountId
  - role summary
  - accountStatus
- `PermissionResponse`
  - authorities[]
  - role[]
  - scoped visibility hints
- `AccountResponse`
  - accountId
  - phoneNumber
  - email
  - fullName
  - roles
  - status

### Validation Rules

- phone/email identifier validated via shared validators
- password validation via existing password validator rules
- terms accepted required on registration
- status change reason: cannot be blank, maximum 500 characters

## 15. Service Contract

### Interface

```java
public interface AuthApplicationService {
    AuthSessionResponse register(RegisterRequest request, AuthRequestContext context);
    AuthTokensResponse login(LoginRequest request, AuthRequestContext context);
    AuthTokensResponse refresh(String refreshToken, String accessToken, AuthRequestContext context);
    void logout(String refreshToken, String accessToken, AuthRequestContext context);
    AuthSessionResponse getSession(UUID accountId);
    PermissionResponse getPermissions(UUID accountId);
    AccountResponse lockAccount(UUID actorAccountId, UUID targetAccountId, String reason);
    AccountResponse unlockAccount(UUID actorAccountId, UUID targetAccountId, String reason);
}
```

### Rules

- service owns token rotation and session invalidation
- service must reject inactive/disabled accounts
- service must not expose full profile/entity payload as auth response

## 16. Repository / Data Access Contract

- `AccountRepository`
  - find by login identifier
  - find by ID with roles
- `RefreshSessionRepository`
  - save hashed refresh token lineage
  - find active session by token hash / account
  - revoke session lineage
- `RolePermissionResolver`
  - map `AccountRole -> authorities`

Repository layer must not embed web cookie or request-context logic.

## 17. Database Table / Entity Impact

### Existing / expected entities

- `account`
- `account_role`
- `refresh_session`

### Migration Notes

- New columns/tables must use Flyway `V#__description.sql`
- Any schema change must preserve existing refresh/session semantics

### Rollback Note

- Rollback migrations must not orphan active sessions without explicit invalidation plan

## 18. Error Codes

- `AUTH_BAD_CREDENTIALS`
- `AUTH_ACCOUNT_INACTIVE`
- `AUTH_REFRESH_MISSING`
- `AUTH_REFRESH_INVALID`
- `AUTH_REFRESH_REUSE_DETECTED`
- `AUTH_ACCESS_DENIED`
- `AUTH_ROLE_NOT_ALLOWED`
- `AUTH_SESSION_EXPIRED`
- `AUTH_VALIDATION_FAILED`
- `AUTH_ACCOUNT_NOT_FOUND`
- `AUTH_OTP_EXPIRED`
- `AUTH_OTP_INVALID`
- `AUTH_OTP_LOCKED`
- `AUTH_RATE_LIMITED`
- `AUTH_PHONE_INVALID`
- `AUTH_EMAIL_EXISTS`
- `AUTH_PHONE_EXISTS`
- `IAM_ACCOUNT_ANONYMIZED`
- `AUTH_SELF_LOCK_FORBIDDEN`
- `AUTH_TARGET_ROLE_PROTECTED`

All errors must flow through `ApiResponse` + `ErrorResponse` / `AppException` handling pattern.

## 19. Authorization Matrix

| Action | Guest | Authenticated User | Parent | School Staff | Tour Staff | Tour Manager | Admin |
|---|---|---|---|---|---|---|---|
| Register | Yes | No | Yes | Proposed by policy | Proposed by policy | Proposed by policy | Admin provision optional |
| Login | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| Refresh | No | Yes | Yes | Yes | Yes | Yes | Yes |
| Logout | No | Yes | Yes | Yes | Yes | Yes | Yes |
| View self session | No | Yes | Yes | Yes | Yes | Yes | Yes |
| View own permissions | No | Yes | Yes | Yes | Yes | Yes | Yes |
| View another account auth scope | No | No | No | No | No | Limited operational need | Admin only |
| Lock Account | No | No | No | No | No | No | Admin only |
| Unlock Account | No | No | No | No | No | No | Admin only |

### Account Lock / Unlock Authorization Policies
- **Admin Only:** Only accounts with the `ADMIN` role/authority can execute lock or unlock actions.
- **Accidental Self-Lock Prevention:** An Admin cannot lock their own account. The application must enforce `actorAccountId != targetAccountId`.
- **Target Role Protection:** An Admin cannot lock or unlock another account with the `ADMIN` role. This prevents privilege escalation or lockout loops among administrators. Attempts must return `AUTH_TARGET_ROLE_PROTECTED`.

## 20. Sensitive Data Handling

- Never log raw password, refresh token, JWT, CCCD, or fallback identifier.
- Persist refresh token hashes only.
- Mask self/other account fields according to role and endpoint purpose.
- Parent-child scope checks belong outside raw auth entity loading.

## 21. Audit Logging Rule

Must emit audit events for:

- registration
- login success/failure
- refresh
- logout
- permission lookup on sensitive context if policy requires
- role/permission change
- account lock (`ACCOUNT_LOCKED`)
- account unlock (`ACCOUNT_UNLOCKED`)

## 22. Offline Behavior

- No offline auth mutation flow.
- Existing access token may continue client-side until expiry, but no offline refresh contract is defined.
- Mobile/web offline UX may cache current session snapshot only; server-side authorization still rules on reconnect.

## 23. Implementation Steps

1. Normalize routing and DTO shapes against current code.
2. Confirm `ApiResponse` and exception mapping consistency across auth endpoints.
3. Confirm refresh token hash storage and reuse detection.
4. Wire role permission response contract.
5. Add missing auth audit events.
6. Add integration/security tests.

## 24. Rollback / Incident Runbook

- If refresh rotation bug introduced:
  - disable new rollout
  - revoke affected refresh sessions
  - force re-login
- If role permission mapping leaks scope:
  - freeze affected endpoint
  - review audit access logs
  - patch permission resolver before reopening

## 25. Test Scenarios

### Unit

- password validation
- identifier normalization
- role to authority mapping
- token generation metadata

### Integration

- register -> login -> refresh -> logout lifecycle
- refresh token reuse detection
- inactive account login rejection
- cookie-based session behavior

### Security

- invalid credentials -> 401/expected code
- expired/invalid refresh -> 401
- missing token on protected endpoint -> 401
- forbidden role on protected endpoint -> 403

### Audit

- login success emits audit event
- login failure emits audit event
- logout emits audit event
- lock/unlock account success/failure emits audit event with actor, target, and reason

## 26. Verification Method

- JUnit 5 + Mockito for service-level rules
- MockMvc for HTTP contract and security behavior
- Testcontainers PostgreSQL for refresh/session persistence integration where feasible
- Spring Security Test for role/permission enforcement

## 27. API Verification Samples

### Login success

```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "identifier": "parent1@example.test",
  "password": "DemoPass123!"
}
```

Expected:

- `200`
- `ApiResponse.success`
- `Set-Cookie` for `accessToken` and `refreshToken` on web flow

### Forbidden admin-only endpoint

```http
GET /api/v1/audit-events
Authorization: Bearer <parent-token>
```

Expected:

- `403`
- stable error code from auth/error mapping

## 28. AI Prompt Constraints

- Do not add new social login provider.
- Do not replace JWT/cookie model with session-only server model.
- Do not invent public admin endpoints.
- Do not expose account entity directly.
- Do not change authorization semantics outside EDS-reviewed updates.

## 29. Wave 1 Readiness Fix Addendum

This addendum supersedes any shorthand endpoint, DTO, DB, test, or error-code language above when a conflict exists.

### 29.1 Red Gate Evidence Requirement

Dev Agent must not implement or modify production code for Auth/RBAC before Red Gate evidence exists.

Required failing test categories before implementation:

| Category | Minimum failing cases | Expected command | Evidence location |
|---|---|---|---|
| Unit | AUTH-TC-001 password validation, AUTH-TC-002 identifier normalization, AUTH-TC-003 role-to-authority mapping | `cd 05-Development/ventourkid-api && mvn test` | `04-Implement/auth/evidence/red-gate/AUTH_RED_GATE.md` |
| Integration | AUTH-TC-004 register-login-refresh-logout lifecycle, AUTH-TC-005 refresh reuse detection | `cd 05-Development/ventourkid-api && mvn test` | `04-Implement/auth/evidence/red-gate/AUTH_RED_GATE.md` |
| Security | AUTH-TC-006 bad credentials -> 401, AUTH-TC-007 missing token -> 401, AUTH-TC-008 forbidden role -> 403 | `cd 05-Development/ventourkid-api && mvn test` | `04-Implement/auth/evidence/red-gate/AUTH_RED_GATE.md` |
| Audit | AUTH-TC-009 login success/failure audit, AUTH-TC-010 logout audit | `cd 05-Development/ventourkid-api && mvn test` | `04-Implement/auth/evidence/red-gate/AUTH_RED_GATE.md` |
| Migration | AUTH-TC-011 refresh-session schema compatibility | `cd 05-Development/ventourkid-api && mvn test` | `04-Implement/auth/evidence/red-gate/AUTH_RED_GATE.md` |

Red Gate evidence must include failing test output, commit hash or working-tree note, test class names, and the reason the failure is expected before implementation.

### 29.2 Role Enum / Authority Mapping and Scope Predicates

| Concept | Contract |
|---|---|
| Role enum source | Existing backend role/permission model resolved by `RolePermissionService`. Story/Test Spec must confirm exact persisted names before implementation. |
| Parent | Authority set must not grant roster import, booking confirmation, audit explorer, selected-student location, or document review. |
| School Representative | May create/confirm school-scoped booking and upload/repair roster for own school scope. |
| Teacher / School Supervisor | May access assigned tour/student supervision scope only after operation planning assigns the actor. |
| Sales Staff | May create booking/proposal/commercial status within sales scope; cannot confirm school booking. |
| Tour Operator Staff | Operational read/update only where assigned by operation plan. |
| Tour Guide | Assigned tour scope only; no account, role, or policy administration. |
| Tour Manager | Assigned tour or managed operation scope; no global audit unless Admin. |
| Admin | Global administrative access through explicit admin authority only. |
| System | Internal service actor for audit/event processing only, never an end-user JWT role. |

Scope predicates:

- Own account: `actor.accountId == targetAccountId`.
- Admin global access: actor has Admin role/authority and request passes standard authentication.
- School scope: actor school membership includes `schoolId` on the target resource.
- Assigned tour scope: operation plan assigns actor to `tourId`, `bookingId`, or group/vehicle linked to the request.
- Own linked child: parent-child link exists, is active, and is not revoked.
- Staff-only sensitive operation access: actor has staff role plus school/assigned-tour scope; role alone is insufficient.

### 29.3 Expanded DTO Contract

| DTO | Field | Java type | Required | Validation / enum | Masking behavior | Example |
|---|---|---|---:|---|---|---|
| SendOtpRequest | identifier | String | Yes | Email or E.164 phone | Never echoed raw in errors | `parent1@example.test` |
| SendOtpRequest | channel | String | Optional | EMAIL, SMS; defaults by identifier | N/A | `EMAIL` |
| RegisterRequest | identifier | String | Yes | Email or E.164 phone | Mask in response | `parent1@example.test` |
| RegisterRequest | password | String | Yes | Current password validator | Never logged/returned | `DemoPass123!` |
| RegisterRequest | otpCode | String | Yes | Numeric/OTP policy | Never logged | `123456` |
| RegisterRequest | termsAccepted | Boolean | Yes | Must be true | N/A | `true` |
| LoginRequest | identifier | String | Yes | Email or E.164 phone | Mask in audit context | `parent1@example.test` |
| LoginRequest | password | String | Yes | Non-empty | Never logged/returned | `DemoPass123!` |
| RefreshRequest | refreshToken | String | Optional | Required only for bearer transport; cookie flow may omit | Never logged | `opaque-refresh-token` |
| ProfileUpdateRequest | displayName | String | Optional | Max length from existing validator | Returned as provided if allowed | `Nguyen Van A` |
| ProfileUpdateRequest | email | String | Optional | Valid email, unique | Mask in audit | `parent1@example.test` |
| ProfileUpdateRequest | phone | String | Optional | E.164, unique | Mask in response except own profile | `+84901234567` |
| AuthTokensResponse | accessToken | String | Conditional | JWT string or cookie-set outcome | Never stored in logs | `eyJ...` |
| AuthTokensResponse | expiresIn | Long | Yes | Positive seconds | N/A | `900` |
| AuthTokensResponse | refreshToken | String | Conditional | Only non-cookie transport | Never logged | `opaque-refresh-token` |
| AuthSessionResponse | accountId | UUID | Yes | Existing account ID | Visible to own account/admin | `00000000-0000-0000-0000-000000000001` |
| AuthSessionResponse | roleSummary | List<String> | Yes | Existing role names | No sensitive payload | `[PARENT]` |
| AuthSessionResponse | accountStatus | String | Yes | ACTIVE, LOCKED, DISABLED, PENDING_VERIFICATION | No masking | `ACTIVE` |
| PermissionResponse | authorities | List<String> | Yes | Derived, not user-supplied | Hide sensitive scope details from non-admin | `[BOOKING_CREATE]` |
| AccountStatusChangeRequest | reason | String | Yes | Not empty, max 500 characters | N/A | `policy violation` |
| AccountResponse | accountId | UUID | Yes | Existing account ID | Visible to own account/admin | `00000000-0000-0000-0000-000000000001` |
| AccountResponse | phoneNumber | String | Yes | E.164, unique | Mask in response except own/admin | `+84901234567` |
| AccountResponse | email | String | Yes | Valid email, unique | Mask in response except own/admin | `parent1@example.test` |
| AccountResponse | fullName | String | Yes | Max 100 characters | N/A | `Nguyen Van A` |
| AccountResponse | roles | List<AccountRole> | Yes | Derived list of roles | N/A | `[ADMIN]` |
| AccountResponse | status | AccountStatus | Yes | ACTIVE, LOCKED, ANONYMIZED | N/A | `LOCKED` |

Example request:

~~~json
{
  "identifier": "parent1@example.test",
  "password": "DemoPass123!"
}
~~~

Example success response:

~~~json
{
  "success": true,
  "data": {
    "accountId": "00000000-0000-0000-0000-000000000001",
    "roleSummary": ["PARENT"],
    "accountStatus": "ACTIVE"
  },
  "error": null
}
~~~

Example error response:

~~~json
{
  "success": false,
  "data": null,
  "error": {
    "code": "AUTH_BAD_CREDENTIALS",
    "message": "Invalid credentials"
  }
}
~~~

### 29.4 DB / Migration-Grade Contract

| Table | Columns / types | Constraints and indexes | Notes |
|---|---|---|---|
| account | id UUID PK, email varchar, phone varchar, password_hash varchar, status varchar, display_name varchar, created_at timestamp, updated_at timestamp, version bigint | unique(email) where not null, unique(phone) where not null, index(status) | Do not expose entity directly. version supports lock/unlock optimistic control. |
| account_role | id UUID PK, account_id UUID FK, role_code varchar, granted_at timestamp, granted_by UUID | unique(account_id, role_code), index(role_code) | Role changes must be audited. |
| refresh_session | id UUID PK, account_id UUID FK, token_hash varchar, parent_token_hash varchar, status varchar, expires_at timestamp, revoked_at timestamp, rotated_at timestamp, created_at timestamp, version bigint | unique(token_hash), index(account_id,status), index(expires_at) | Store hashes only; refresh rotation must run in one transaction. |
| audit_event | owned by Audit EDS | N/A | Auth emits events through AuditService, not direct table writes from controller. |

Transactional guards:

- Refresh-token rotation must lock the active refresh session row or use optimistic version check before issuing the next token.
- Lock/unlock account operations must update account status and audit event in the same application transaction or use outbox-style audit fallback.
- Duplicate refresh replay must mark the refresh lineage revoked and return `AUTH_REFRESH_REUSE_DETECTED`.

Rollback-safe behavior:

- Never roll back by deleting account or session rows in shared environments.
- If refresh schema migration fails, disable refresh endpoint and force login only after explicit incident decision.

### 29.5 Named Test Scenario IDs

| ID | Type | Scenario |
|---|---|---|
| AUTH-TC-001 | Unit | Password validation rejects weak password. |
| AUTH-TC-002 | Unit | Identifier normalization handles email and E.164 phone. |
| AUTH-TC-003 | Unit | RolePermissionService maps persisted role to expected authorities. |
| AUTH-TC-004 | Integration | Register -> login -> refresh -> logout lifecycle succeeds. |
| AUTH-TC-005 | Integration | Refresh token reuse is detected and revokes lineage. |
| AUTH-TC-006 | Security | Bad credentials return 401 and AUTH_BAD_CREDENTIALS. |
| AUTH-TC-007 | Security | Missing token on protected endpoint returns 401. |
| AUTH-TC-008 | Security | Authenticated user without admin authority receives 403. |
| AUTH-TC-009 | Audit | Login success and failure emit audit events without raw password/token. |
| AUTH-TC-010 | Audit | Logout emits audit event. |
| AUTH-TC-011 | Migration | Refresh-session schema supports token hash uniqueness and rollback-safe migration. |
| AUTH-TC-LOCK-001 | Integration / Security | Admin locks account successfully |
| AUTH-TC-LOCK-002 | Security | Non-admin cannot lock account |
| AUTH-TC-LOCK-003 | Security | Admin cannot lock protected/unauthorized target (Admin target or self) |
| AUTH-TC-UNLOCK-001 | Integration / Security | Admin unlocks account successfully |
| AUTH-TC-UNLOCK-002 | Security | Non-admin cannot unlock account |
| AUTH-TC-AUDIT-001 | Audit | Lock/unlock creates audit event |

### 29.6 Open Questions

- Confirm final persisted role codes in the current seed/migration data before Test Spec.
- Confirm whether `GET /api/v1/me/permissions` is needed in MVP or remains proposed.
- Confirm whether Google login remains MVP-enabled in all environments or demo/configurable only.

### 29.7 EDS Readiness Summary

| Item | Status |
|---|---|
| AUTH-001 Ready for Test Spec | Yes |
| AUTH-002 Ready for Test Spec | Yes |
| AUTH-003 Ready for Test Spec | Yes (clarified via contract patch) |
| Dev Agent allowed | No until Test Spec + Red Gate evidence exists |
