# VentourKids Story Readiness Review

Review date: 2026-06-25

Reviewer role: BMAD Reviewer + QA Architect

Scope: Review generated Wave 1 epics/stories before creating Test Specs. No production code or Test Spec was created.

Inputs:

- PRD: _bmad-output/planning-artifacts/prds/prd-VentourKids-2026-06-24/prd.md
- Architecture: _bmad-output/planning-artifacts/architecture/
- Project Context: _bmad-output/project-context.md
- EDS Readiness Review: 04-Implement/EDS_READINESS_REVIEW.md
- EDS files:
  - 04-Implement/auth/AUTHENTICATION_RBAC_EDS.md
  - 04-Implement/audit/AUDIT_COMPLIANCE_EDS.md
  - 04-Implement/booking/BOOKING_CONTRACT_EDS.md
  - 04-Implement/roster/ROSTER_DOCUMENTATION_EDS.md
- Epics: 04-Implement/epics/VENTOURKIDS_MVP_EPICS.md
- Stories folder: 04-Implement/stories/
- Test Spec template: 00-Policy/PHASE-4_Test-Spec.md

## Overall Verdict

**CONCERNS**

The generated Wave 1 stories are mostly ready for Test Spec planning. The story set preserves PRD scope, keeps every implementation story blocked for dev, excludes proposed endpoints, and correctly marks missing-EDS dependency stories as blocked.

The main concern is **AUTH-003 Account lock and unlock control**. The story references current backend admin endpoints under /api/v1/admin/accounts/{accountId}/lock and /unlock, and the Auth EDS discusses lock/unlock transaction behavior, but those endpoints are not listed in the Auth EDS Confirmed MVP Contract. This is not scope expansion because the endpoint exists in current backend and the user explicitly prioritized account lock/unlock, but it must be resolved before Dev Agent implementation.

Gate interpretation:

- Test Spec generation may start for ready stories.
- AUTH-003 should either get a small Auth EDS contract addendum before Test Spec or be treated as a conditional Test Spec item requiring EDS confirmation.
- ROS-003 and ROS-005 remain blocked by missing EDS and should not get implementation-focused Test Specs yet.
- Dev Agent remains blocked for every story until Test Spec + Red Gate evidence exists.

## Story-Level Verdict

| Story | Verdict | Test Spec readiness | Notes |
|---|---|---:|---|
| AUTH-001 | PASS | Ready | Small, clear auth/session lifecycle story. |
| AUTH-002 | PASS | Ready | Correctly focuses RBAC guard behavior and 401/403 coverage. |
| AUTH-003 | CONCERNS | Conditional | Lock/unlock endpoint exists in current backend but is not in Auth EDS Confirmed MVP Contract. |
| AUD-001 | PASS | Ready | Good foundation story for immutable audit events and scoped access. |
| BKG-001 | PASS | Ready | Correctly blocks parent booking and preserves school-led scope. |
| BKG-002 | PASS | Ready | Correctly preserves School Representative confirmation actor and excludes handoff-ready endpoint. |
| BKG-003 | PASS | Ready | Keeps proposal/contract/billing as internal tracking; no payment gateway. |
| ROS-001 | PASS | Ready | Uses upload-init + fileRef and states PII masking/idempotency. |
| ROS-002 | PASS | Ready | Validation report and repair are small and testable. |
| ROS-003 | BLOCKED | Not ready | Depends on Parent Linking EDS and Consent EDS. |
| ROS-004 | PASS | Ready | Document review story has clear staff-only access, audit, and metadata boundaries. |
| ROS-005 | BLOCKED | Not ready | Depends on Operation Planning EDS for assignment source. |

## Checklist Results

| Check | Result | Notes |
|---|---:|---|
| 1. Each story is small enough | PASS | Stories are scoped to one behavior cluster each. |
| 2. Each story maps to PRD/BR/UC | PASS | Every story has Related PRD, BR, and UC metadata. |
| 3. Each story maps to EDS section | PASS | Every story references an EDS file and sections. AUTH-003 needs endpoint contract clarification. |
| 4. Acceptance criteria are testable | PASS | AC are concrete enough for Test Spec. They are numbered rather than strict Given/When/Then, but still testable. |
| 5. API/DB/UI/security impact is clear | PASS | Every story has Impact Analysis table. |
| 6. Sensitive data handling is stated where needed | PASS | Auth tokens, profile data, audit payloads, roster identifiers, documents, and student data are called out. |
| 7. Audit logging is stated where needed | PASS | Auth, audit, booking, roster, and document stories include audit requirements. |
| 8. Required Test Spec path exists as planned | PASS | Paths are declared consistently; files are intentionally not created yet. |
| 9. Red Gate required for critical stories | PASS | All stories require Red Gate. |
| 10. Dev allowed set to no until Test Spec + Red Gate | PASS | All story files and matrix mark Dev allowed as No. |
| 11. No proposed endpoint included without approval | PASS | Proposed endpoints are excluded or named as out-of-scope. |
| 12. No story expands scope beyond PRD | PASS WITH CONCERN | AUTH-003 requires EDS endpoint clarification; otherwise no scope expansion found. |
| 13. No Parent direct booking story exists | PASS | BKG-001 explicitly forbids parent booking. |
| 14. No QR attendance story exists | PASS | No QR attendance story found. |

## Stories Ready for Test Spec

Ready now:

- AUTH-001 Login and session lifecycle foundation
- AUTH-002 RBAC guard foundation
- AUD-001 Immutable audit event foundation
- BKG-001 School-led booking request
- BKG-002 School Representative booking confirmation
- BKG-003 Proposal, contract metadata, and internal billing status tracking
- ROS-001 Roster import with upload-init file reference
- ROS-002 Roster validation report and repair
- ROS-004 Supporting document review

Conditional:

- AUTH-003 Account lock and unlock control
  - Ready only after Auth EDS explicitly confirms /api/v1/admin/accounts/{accountId}/lock and /unlock, or the Test Spec records this as a contract clarification precondition.

## Stories Blocked

- ROS-003 Parent document metadata submission boundary
  - Blocked by missing Parent Linking EDS.
  - Blocked by missing Consent EDS.
  - Must not enter Dev Agent implementation.

- ROS-005 Teacher assigned-student view boundary
  - Blocked by missing Operation Planning EDS.
  - Must not enter Dev Agent implementation.

## Missing EDS Dependencies

| Dependency | Blocks |
|---|---|
| Parent Linking EDS | ROS-003 parent document metadata submission and own linked child scope |
| Consent EDS | ROS-003 consent/document authorization behavior |
| Operation Planning EDS | ROS-005 teacher assigned-student view and assigned tour/group scope |
| Policy / Configuration EDS | Full audit retention duration and long-term retention enforcement; not blocking Wave 1 Test Spec if treated as configurable |

## Missing Acceptance Criteria

No critical missing AC found.

Recommended Test Spec refinements:

- AUTH-003 should add explicit AC or Test Spec precondition that lock/unlock endpoint contract is confirmed by EDS before implementation.
- AUTH-002 Test Spec should bind business role names to current backend AccountRole enum values.
- ROS-003 and ROS-005 should remain boundary/blocker stories, not implementation stories.

## Scope Review

No forbidden scope was introduced:

- No parent direct booking story exists.
- No parent seat checkout exists.
- No payment gateway story exists.
- No QR attendance story exists.
- No unapproved livestream/media/tracking/incident/face-attendance story exists.
- Proposed endpoints remain excluded.

## Recommended First Test Spec to Create

First Test Spec: 04-Implement/auth/AUTHENTICATION_RBAC_TEST_SPEC.md

Recommended first story: AUTH-001 Login and session lifecycle foundation

Reason:

- It establishes route prefix, session lifecycle, token handling, error-code behavior, and security failure behavior used by all later protected stories.
- It is the safest Red Gate starting point because failures are isolated and immediately useful for RBAC, audit, booking, and roster tests.

## Recommended Next Prompt

~~~text
Act as BMAD QA Architect + Technical Writer for VentourKids.

Inputs:
- Story Readiness Review: 04-Implement/stories/STORY_READINESS_REVIEW.md
- Story Readiness Matrix: 04-Implement/stories/STORY_READINESS_MATRIX.md
- Auth EDS: 04-Implement/auth/AUTHENTICATION_RBAC_EDS.md
- Test Spec template: 00-Policy/PHASE-4_Test-Spec.md
- Project Context: _bmad-output/project-context.md

Create only:
- 04-Implement/auth/AUTHENTICATION_RBAC_TEST_SPEC.md

Scope:
- Cover AUTH-001 and AUTH-002 first.
- Include AUTH-003 only as conditional/pending if the lock/unlock endpoint contract is not added to Auth EDS.
- Do not create production code.
- Do not create Dev Story.
- Include Red Gate protocol, 401/403 tests, token/session tests, RBAC tests, audit-event tests, migration checks, and no-real-PII test data rules.
~~~

