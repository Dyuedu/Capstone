# ROS-004: Supporting document review

Status: BLOCKED-FOR-DEV

## Story Metadata

| Field | Value |
|---|---|
| Story ID | ROS-004 |
| Epic | EPIC-ROS-01 |
| Title | Supporting document review |
| User role | School Representative / Tour Manager / Admin |
| Business value | Provides controlled document governance without exposing raw documents broadly. |
| Related PRD section | FR-12, FR-21, Sensitive Data Governance |
| Related BR | BR-ROSTER-003, BR-ROSTER-004 |
| Related UC | UC-DOC-002 |
| Related EDS section | ROSTER_DOCUMENTATION_EDS.md sections 13, 14, 17, 18, 19, 20, 21, 29.5, 29.6, 29.7, 29.8 |
| Architecture dependency | Document module; object storage boundary; audit module. |

## User Story

As authorized staff, I want to review supporting document metadata so that required school/parent documents are accepted, rejected, or marked for replacement under audit rules.

## Acceptance Criteria

1. Authorized School Representative, assigned Tour Manager, or Admin can review document status through POST /api/v1/documents/{documentId}/review.
2. Unauthorized actor receives 403 for document review.
3. GET /api/v1/documents/{documentId} returns metadata and only authorized signed/proxied access.
4. Sensitive review note content is masked in non-admin views and audit context as required.
5. Document access or review emits audit event.

## Impact Analysis

| Area | Impact |
|---|---|
| API impact | GET /api/v1/documents/{documentId}; POST /api/v1/documents/{documentId}/review. |
| DB impact | document_record status fields; document_review append history; retention_until/archived_at/removed_at. |
| UI impact | Staff document review queue may consume later. |
| Security impact | Authorized staff only; parent browsing not in this story. |
| Data sensitivity note | Document metadata/evidence is sensitive; no raw binary in DB or logs. |
| Audit logging requirement | document access and review audit required. |

## Test and Gate Requirements

| Field | Value |
|---|---|
| Required Test Spec file path | 04-Implement/roster/ROSTER_DOCUMENTATION_TEST_SPEC.md |
| Required test types | unit, integration, security, audit, migration |
| Red Gate required | Yes |
| Dev allowed | No until Test Spec + Red Gate evidence exists |

## Dependencies

- ROS-001 or existing document metadata
- AUTH-002
- AUD-001

## Definition of Done

- Review status enum tested
- 403 tests present
- Audit tests present
- No student documents proposed endpoint used

