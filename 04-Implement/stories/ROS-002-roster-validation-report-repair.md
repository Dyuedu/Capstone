# ROS-002: Roster validation report and repair

Status: BLOCKED-FOR-DEV

## Story Metadata

| Field | Value |
|---|---|
| Story ID | ROS-002 |
| Epic | EPIC-ROS-01 |
| Title | Roster validation report and repair |
| User role | School Representative |
| Business value | Prevents bad student data from flowing into safety-critical modules. |
| Related PRD section | FR-9, FR-12 |
| Related BR | BR-ROSTER-003, BR-ROSTER-005 |
| Related UC | UC-ROSTER-002 |
| Related EDS section | ROSTER_DOCUMENTATION_EDS.md sections 13, 14, 17, 18, 19, 20, 21, 29.3, 29.4, 29.6, 29.7, 29.8 |
| Architecture dependency | Roster import batch/error model; service validation; audit dependency. |

## User Story

As a School Representative, I want to view row-level roster validation errors and submit repairs so that the roster can become usable for downstream operations.

## Acceptance Criteria

1. Authorized actor can view row-level errors with rowNumber, fieldName, errorCode, message, maskedValue, and severity.
2. Unauthorized actor receives 403 for import detail.
3. School Representative can repair import with matching repairVersion.
4. Stale repairVersion is rejected and no partial repair is applied.
5. Sensitive values in validation output use maskedValue and never raw value.

## Impact Analysis

| Area | Impact |
|---|---|
| API impact | GET /api/v1/roster-imports/{importId}; POST /api/v1/roster-imports/{importId}/repair. |
| DB impact | roster_import_batch.version/status; roster_import_error uniqueness. |
| UI impact | Roster validation report and repair form may consume later. |
| Security impact | School scope/Admin only. |
| Data sensitivity note | Validation output must mask sensitive values. |
| Audit logging requirement | roster repair audit required. |

## Test and Gate Requirements

| Field | Value |
|---|---|
| Required Test Spec file path | 04-Implement/roster/ROSTER_DOCUMENTATION_TEST_SPEC.md |
| Required test types | unit, integration, security, audit, migration |
| Red Gate required | Yes |
| Dev allowed | No until Test Spec + Red Gate evidence exists |

## Dependencies

- ROS-001
- AUTH-002
- AUD-001

## Definition of Done

- Row-level report tested
- Repair version conflict tested
- PII masking tested

