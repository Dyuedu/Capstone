# AUTH-003: Account lock and unlock control

Status: BLOCKED-FOR-DEV

## Story Metadata

| Field | Value |
|---|---|
| Story ID | AUTH-003 |
| Epic | EPIC-AUTH-01 |
| Title | Account lock and unlock control |
| User role | Admin |
| Business value | Provides operational safety control for account access before sensitive workflows go live. |
| Related PRD section | FR-6, FR-7, FR-32, FR-33 |
| Related BR | BR-AUTH-002, BR-AUTH-004, BR-AUTH-005 |
| Related UC | UC-AUTH-005 |
| Related EDS section | AUTHENTICATION_RBAC_EDS.md sections 17, 18, 21, 29.2, 29.4, 29.5 |
| Architecture dependency | Auth/RBAC backend module; audit module dependency. |

## User Story

As an Admin, I want to lock or unlock user accounts so that compromised or invalid accounts cannot access protected VentourKids functions.

## Acceptance Criteria

1. Admin can lock an account through current admin account endpoint and the operation is audited.
2. Locked account cannot login or refresh.
3. Admin can unlock an account so authentication can resume if no other policy blocks it.
4. Non-admin actor receives 403 for lock/unlock.
5. Concurrent lock/unlock uses version or transaction guard so only one transition succeeds.

## Impact Analysis

| Area | Impact |
|---|---|
| API impact | Uses current admin account endpoints under /api/v1/admin/accounts/{accountId}/lock and /unlock. |
| DB impact | account.status and account.version or equivalent transactional guard. Migration test if missing. |
| UI impact | Admin account management screen may consume later; no UI implementation required. |
| Security impact | Admin-only; no Parent/Teacher/Sales/Tour role can lock or unlock accounts. |
| Data sensitivity note | Account profile data is sensitive; response must not expose unrelated PII. |
| Audit logging requirement | Lock/unlock success/failure must emit audit event. |

## Test and Gate Requirements

| Field | Value |
|---|---|
| Required Test Spec file path | 04-Implement/auth/AUTHENTICATION_RBAC_TEST_SPEC.md |
| Required test types | unit, integration, security, audit, migration |
| Red Gate required | Yes |
| Dev allowed | No until Test Spec + Red Gate evidence exists |

## Dependencies

- AUTH-001
- AUTH-002
- AUD-001 for final audit implementation

## Definition of Done

- Lock/unlock Test Spec exists
- Red Gate includes 403 and locked-login failing tests
- No bypass of session lifecycle

