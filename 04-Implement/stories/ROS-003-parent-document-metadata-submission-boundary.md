# ROS-003: Parent document metadata submission boundary

Status: BLOCKED-BY-MISSING-EDS

## Story Metadata

| Field | Value |
|---|---|
| Story ID | ROS-003 |
| Epic | EPIC-ROS-01 |
| Title | Parent document metadata submission boundary |
| User role | Parent |
| Business value | Captures future parent document path without bypassing missing Parent Linking and Consent EDS. |
| Related PRD section | FR-12, FR-21, Sensitive Data Governance |
| Related BR | BR-ROSTER-003, BR-ROSTER-004 |
| Related UC | UC-DOC-001 |
| Related EDS section | ROSTER_DOCUMENTATION_EDS.md sections 13, 19, 20, 21, 29.2, 29.4, 29.5, 29.6, 29.7, 29.8 |
| Architecture dependency | Document module plus future Parent Linking and Consent modules. |

## User Story

As a Parent, I want to submit document metadata for my linked child so that school-required documentation can be reviewed when parent-linking and consent rules are defined.

## Acceptance Criteria

1. This story is BLOCKED-BY-MISSING-EDS until Parent Linking EDS and Consent EDS exist.
2. Future parent document submission must verify own linked child scope before accepting document create.
3. No active parent-child link returns 403.
4. Accepted document metadata stores objectKey as reference only; binary remains object storage.
5. Parent document submission/access audit required and raw document content is not logged.

## Impact Analysis

| Area | Impact |
|---|---|
| API impact | Future use of POST /api/v1/documents/upload-init and POST /api/v1/documents only after Parent Linking/Consent EDS approval. No GET /api/v1/students/{studentId}/documents. |
| DB impact | document_record/document_review from roster EDS; parent_link_context depends on future Parent Linking EDS. |
| UI impact | Parent document submission UI blocked until dependencies exist. |
| Security impact | Own linked child scope required; blocked until scope source exists. |
| Data sensitivity note | Parent documents are sensitive; signed/proxied access and retention linkage required. |
| Audit logging requirement | document upload/access audit required when implemented. |

## Test and Gate Requirements

| Field | Value |
|---|---|
| Required Test Spec file path | 04-Implement/roster/ROSTER_DOCUMENTATION_TEST_SPEC.md |
| Required test types | security, audit, integration, migration |
| Red Gate required | Yes |
| Dev allowed | No until Test Spec + Red Gate evidence exists |

## Dependencies

- Parent Linking EDS
- Consent EDS
- ROS-004 for review path

## Definition of Done

- Remains blocked until dependency EDS/Test Specs exist
- No parent scope invented in Wave 1

