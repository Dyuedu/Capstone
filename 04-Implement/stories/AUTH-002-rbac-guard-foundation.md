# AUTH-002: RBAC guard foundation

Status: BLOCKED-FOR-DEV

## Story Metadata

| Field | Value |
|---|---|
| Story ID | AUTH-002 |
| Epic | EPIC-AUTH-01 |
| Title | RBAC guard foundation |
| User role | Admin / protected endpoint consumer |
| Business value | Prevents cross-role access before booking, audit, roster, and document stories are implemented. |
| Related PRD section | FR-7, FR-32, Role Permission Matrix |
| Related BR | BR-AUTH-001, BR-AUTH-002, BR-AUTH-003, BR-AUTH-004 |
| Related UC | UC-AUTH-005 |
| Related EDS section | AUTHENTICATION_RBAC_EDS.md sections 19, 29.2, 29.5 |
| Architecture dependency | RBAC four-layer enforcement; Spring Security; RolePermissionService. |

## User Story

As an authorized system user, I want protected actions to enforce role and scope rules so that users cannot access sensitive or out-of-scope operations.

## Acceptance Criteria

1. Requests without valid token return 401.
2. Valid users without required authority receive 403.
3. Admin-only access requires explicit ADMIN role/authority.
4. Parent actor is denied staff-only or school-scoped actions unless later EDS defines parent scope.
5. Test Spec binds role labels to AccountRole enum values: PARENT, ADMIN, SCHOOL_REPRESENTATIVE, SALES_STAFF, TOUR_MANAGER, TOUR_OPERATOR_STAFF, TEACHER, TOUR_GUIDE.

## Impact Analysis

| Area | Impact |
|---|---|
| API impact | No new endpoint required; applies to protected endpoint guards. |
| DB impact | No standalone table unless role/permission mappings require migration. |
| UI impact | Role-based UI may hide inaccessible actions, but backend authorization remains mandatory. |
| Security impact | 403 coverage required for each role-sensitive action in Wave 1. |
| Data sensitivity note | Access to profile, audit, booking, roster, and document data must be filtered by role/scope. |
| Audit logging requirement | Authorization-sensitive changes and sensitive access checks emit audit where EDS requires. |

## Test and Gate Requirements

| Field | Value |
|---|---|
| Required Test Spec file path | 04-Implement/auth/AUTHENTICATION_RBAC_TEST_SPEC.md |
| Required test types | unit, integration, security, audit, migration if role seed changes |
| Red Gate required | Yes |
| Dev allowed | No until Test Spec + Red Gate evidence exists |

## Dependencies

- AUTH-001
- Current AccountRole enum
- RolePermissionService

## Definition of Done

- Test Spec maps role labels to exact enum/authority
- 403 tests exist
- No authorization rule invented outside EDS

