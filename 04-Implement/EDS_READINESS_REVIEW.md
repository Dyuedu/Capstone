# VentourKids EDS Readiness Review

Review date: 2026-06-24

Review type: Wave 1 EDS re-review after fixes

Reviewer role: BMAD Reviewer + QA Architect

Input artifacts:

- Previous review: 04-Implement/EDS_READINESS_REVIEW.md
- Fix summary: 04-Implement/EDS_WAVE1_FIX_SUMMARY.md
- PRD: _bmad-output/planning-artifacts/prds/prd-VentourKids-2026-06-24/prd.md
- Architecture: _bmad-output/planning-artifacts/architecture/
- Project Context: _bmad-output/project-context.md
- EDS Roadmap: 04-Implement/VENTOURKIDS_EDS_ROADMAP.md
- EDS standard: 00-Policy/PHASE-3_EDS.md
- Test Spec template: 00-Policy/PHASE-4_Test-Spec.md
- Reviewed EDS files:
  - 04-Implement/auth/AUTHENTICATION_RBAC_EDS.md
  - 04-Implement/audit/AUDIT_COMPLIANCE_EDS.md
  - 04-Implement/booking/BOOKING_CONTRACT_EDS.md
  - 04-Implement/roster/ROSTER_DOCUMENTATION_EDS.md

## Overall Verdict

**PASS**

Wave 1 EDS is ready for Test Spec generation.

The previous critical blockers were addressed:

- Red Gate Evidence Requirement now exists in all four EDS files.
- Confirmed API contracts use /api/v1 and proposed endpoints are quarantined.
- Auth endpoints are aligned to the current backend session/profile routes.
- Auth error codes are aligned to current backend naming.
- DTO and DB contracts are detailed enough to generate Test Specs.
- Audit immutability, retention source, archive transition, scoped access, and tamper-control are defined.
- Booking lifecycle, transitions, duplicate confirmation behavior, and concurrency guard are defined.
- Roster/document upload flow is precise: upload-init + file-reference; multipart is excluded from Wave 1 MVP.
- All four EDS files are marked Ready for Test Spec.

Gate interpretation:

- Test Spec generation is allowed now for all four Wave 1 modules.
- bmad-create-epics-and-stories is allowed for planning-level stories, but Dev Agent implementation remains blocked until each story has its EDS, Test Spec, and Red Gate evidence.
- Recommended sequencing remains: generate Wave 1 Test Specs first, then create epics/stories with Test Spec references.

## Per-Module Verdict

| Module | Verdict | Ready for Test Spec | Story planning allowed | Dev Agent allowed |
|---|---|---:|---:|---:|
| Authentication / RBAC | PASS | Yes | Yes | No, requires Test Spec + Red Gate evidence |
| Audit / Compliance | PASS | Yes | Yes | No, requires Test Spec + Red Gate evidence |
| Booking / Contract | PASS | Yes | Yes | No, requires Test Spec + Red Gate evidence |
| Roster / Documentation | PASS | Yes | Yes | No, requires Test Spec + Red Gate evidence |

## Blocker Re-Check

| Check | Result | Evidence |
|---|---:|---|
| 1. Red Gate Evidence Requirement exists in each EDS | PASS | Sections 29.1 exist in all four EDS files. |
| 2. API prefix and endpoint contracts aligned with Project Context/current backend | PASS | Confirmed endpoints use /api/v1. Auth uses /api/v1/auth/session and /api/v1/me/profile matching current controllers. |
| 3. Auth error codes aligned or migration decision documented | PASS | Auth EDS uses AUTH_BAD_CREDENTIALS, AUTH_REFRESH_INVALID, AUTH_REFRESH_REUSE_DETECTED, AUTH_REFRESH_MISSING, AUTH_ACCOUNT_NOT_FOUND, and other current-style codes. |
| 4. DTO contracts detailed enough for Test Spec | PASS | Each EDS now includes field name, Java type, required/optional, validation/enum, masking behavior, and examples. |
| 5. DB contracts migration-grade | PASS | Each EDS now includes table, column, constraint, index, unique key, transaction guard, and rollback-safe behavior details. |
| 6. Authorization scope predicates exact | PASS WITH MINOR NOTE | Scope predicates are explicit. Test Spec should bind role labels to current AccountRole enum values: PARENT, ADMIN, SCHOOL_REPRESENTATIVE, SALES_STAFF, TOUR_MANAGER, TOUR_OPERATOR_STAFF, TEACHER, TOUR_GUIDE. |
| 7. Audit retention/scoped access/tamper-control clear | PASS | Audit EDS defines retention source, archive transition, append-only rule, hash-chain tamper-control, and Tour Manager scoped predicate. |
| 8. Booking state machine and concurrency rules clear | PASS | Booking EDS defines statuses, transition table, duplicate confirmation behavior, and row lock/optimistic version guard. |
| 9. Roster import/document transport flow precise | PASS | Roster EDS chooses upload-init + file-reference and excludes multipart from Wave 1 unless separately approved. |
| 10. Proposed endpoints quarantined | PASS | Auth permissions, audit export, booking handoff-ready, and student documents endpoints are marked PROPOSED - DO NOT INCLUDE IN MVP STORY UNLESS APPROVED. |
| 11. EDS status correctly set | PASS | All four reviewed EDS files are Ready for Test Spec. |

## Modules Ready for Test Spec

- Authentication / RBAC
- Audit / Compliance
- Booking / Contract
- Roster / Documentation

Required Test Spec files:

- 04-Implement/auth/AUTHENTICATION_RBAC_TEST_SPEC.md
- 04-Implement/audit/AUDIT_COMPLIANCE_TEST_SPEC.md
- 04-Implement/booking/BOOKING_CONTRACT_TEST_SPEC.md
- 04-Implement/roster/ROSTER_DOCUMENTATION_TEST_SPEC.md

## Modules Still Draft

No reviewed Wave 1 EDS remains Draft.

Modules outside this re-review still need their own EDS before story/dev work:

- Parent Linking
- Consent
- Operation Planning
- Policy / Configuration
- Face Attendance
- Field Operation / Offline Sync
- Tracking / Tracker Device
- Incident
- Notification
- Media
- Livestream Metadata
- Report / Archive

## Remaining Critical Gaps

None.

## Remaining Major Gaps

None for Wave 1 EDS readiness.

## Remaining Minor Gaps

1. Auth EDS still describes role mapping partly by business label. Test Spec should bind those labels to the current backend enum values: PARENT, ADMIN, SCHOOL_REPRESENTATIVE, SALES_STAFF, TOUR_MANAGER, TOUR_OPERATOR_STAFF, TEACHER, TOUR_GUIDE.

2. Architecture API boundary still uses shorthand endpoint paths without /api/v1. The EDS now correctly uses the current backend convention, so this is not blocking, but future architecture cleanup should remove the shorthand ambiguity.

3. Current backend RolePermissionService appears to grant only default authenticated permissions plus Admin-specific permissions today. Test Spec should explicitly capture expected failing Red Gate cases for non-admin role authorities before implementation expands permissions.

4. Roster EDS leaves accepted adapter file type as an open question: XLSX only or XLSX + CSV. This does not block Test Spec if the Test Spec treats accepted type as a configurable test fixture and asserts unsupported types are rejected.

5. Audit retention duration remains sourced from future Policy/Configuration EDS. This is acceptable for Wave 1 Test Spec if tests verify that retention is configurable and not hardcoded.

## bmad-create-epics-and-stories Allowance

Allowed with constraints.

bmad-create-epics-and-stories may be run for Wave 1 planning stories after this review, but each story touching API, DB, auth, audit, sensitive data, or authorization must include:

- EDS reference
- required Test Spec path
- Red Gate evidence path
- Dev Agent allowed: No until Test Spec + Red Gate evidence exists
- explicit exclusion of proposed endpoints unless approved

Recommended sequencing:

1. Generate Wave 1 Test Specs.
2. Create epics/stories with Test Spec references.
3. Capture Red Gate evidence.
4. Only then allow Dev Agent implementation.

## Test Spec Generation Allowance

Allowed now.

All four reviewed Wave 1 modules are ready for Test Spec generation.

## Recommended Next Prompt

~~~text
Act as BMAD QA Architect + Technical Writer for VentourKids.

Inputs:
- EDS Readiness Review: 04-Implement/EDS_READINESS_REVIEW.md
- EDS Wave 1 Fix Summary: 04-Implement/EDS_WAVE1_FIX_SUMMARY.md
- EDS files:
  - 04-Implement/auth/AUTHENTICATION_RBAC_EDS.md
  - 04-Implement/audit/AUDIT_COMPLIANCE_EDS.md
  - 04-Implement/booking/BOOKING_CONTRACT_EDS.md
  - 04-Implement/roster/ROSTER_DOCUMENTATION_EDS.md
- Test Spec template: 00-Policy/PHASE-4_Test-Spec.md
- Project Context: _bmad-output/project-context.md

Create Wave 1 Test Spec documents only.

Do not create production code.
Do not create epics/stories yet.
Do not expand scope beyond validated PRD and Wave 1 EDS.

Output files:
- 04-Implement/auth/AUTHENTICATION_RBAC_TEST_SPEC.md
- 04-Implement/audit/AUDIT_COMPLIANCE_TEST_SPEC.md
- 04-Implement/booking/BOOKING_CONTRACT_TEST_SPEC.md
- 04-Implement/roster/ROSTER_DOCUMENTATION_TEST_SPEC.md

Each Test Spec must:
- map every test to EDS test IDs
- include Red Gate protocol and evidence path
- include unit, integration, security, audit/compliance, and migration checks
- include 401/403 authorization tests
- include PII/sensitive-data masking checks
- include deterministic test data rules with no real PII
- state Entry Criteria, Exit Criteria, and Suspension Criteria
~~~

