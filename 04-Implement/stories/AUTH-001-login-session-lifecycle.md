# AUTH-001: Login and session lifecycle foundation

Status: BLOCKED-FOR-DEV

## Story Metadata

| Field | Value |
|---|---|
| Story ID | AUTH-001 |
| Epic | EPIC-AUTH-01 |
| Title | Login and session lifecycle foundation |
| User role | Parent / Staff user |
| Business value | Establishes the authentication/session base for all protected MVP flows. |
| Related PRD section | FR-5, FR-6, FR-7 |
| Related BR | BR-AUTH-002, BR-AUTH-004, BR-AUTH-005 |
| Related UC | UC-AUTH-002, UC-AUTH-003, UC-AUTH-004, UC-AUTH-005 |
| Related EDS section | AUTHENTICATION_RBAC_EDS.md sections 13, 18, 20, 21, 29.1, 29.3, 29.4, 29.5 |
| Architecture dependency | API boundary auth/rbac; backend auth/rbac module; JWT/cookie security architecture. |

## User Story

As a registered VentourKids user, I want to login, refresh my session, inspect my session, and logout so that I can securely access only the functions allowed for my role.

## Acceptance Criteria

1. Valid active account login returns ApiResponse success and establishes access/refresh token behavior per Auth EDS.
2. Invalid credentials return 401 with AUTH_BAD_CREDENTIALS and no raw credential appears in logs or audit context.
3. Valid refresh rotates token and prevents old refresh token reuse.
4. Refresh reuse returns AUTH_REFRESH_REUSE_DETECTED or AUTH_REFRESH_INVALID and revokes lineage.
5. GET /api/v1/auth/session and GET /api/v1/me/profile return only role-appropriate masked fields.
6. Logout invalidates refresh session and emits audit event.

## Impact Analysis

| Area | Impact |
|---|---|
| API impact | Uses confirmed Auth MVP endpoints only: /api/v1/auth/login, /api/v1/auth/session, /api/v1/auth/refresh, /api/v1/auth/logout, /api/v1/me/profile. Does not include GET /api/v1/me/permissions. |
| DB impact | refresh_session token hash/lineage/status/version; account/account_role read paths. Migration test required if schema differs from EDS. |
| UI impact | Login/session/profile UI may consume this contract; no new UI scope required. |
| Security impact | 401 tests for invalid/missing token; token/refresh token must never be logged; inactive/locked users rejected. |
| Data sensitivity note | Password, JWT, refresh token, phone/email are sensitive; mask in logs/responses where required. |
| Audit logging requirement | Login success/failure and logout emit audit events without raw password/token. |

## Test and Gate Requirements

| Field | Value |
|---|---|
| Required Test Spec file path | 04-Implement/auth/AUTHENTICATION_RBAC_TEST_SPEC.md |
| Required test types | unit, integration, security, audit, migration |
| Red Gate required | Yes |
| Dev allowed | No until Test Spec + Red Gate evidence exists |

## Dependencies

- Existing AuthController/AuthService/JwtTokenProvider
- Audit EDS for event contract

## Definition of Done

- Test Spec exists
- Red Gate evidence exists
- All AC mapped to tests
- No proposed endpoints included
- Dev remains blocked until gate artifacts exist

