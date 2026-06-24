# ROS-005: Teacher assigned-student view boundary

Status: BLOCKED-BY-MISSING-EDS

## Story Metadata

| Field | Value |
|---|---|
| Story ID | ROS-005 |
| Epic | EPIC-ROS-01 |
| Title | Teacher assigned-student view boundary |
| User role | Teacher / School Supervisor |
| Business value | Captures assigned-student view requirement while preventing scope invention before Operation Planning EDS. |
| Related PRD section | FR-9, FR-13, Sensitive Data Governance |
| Related BR | BR-ROSTER-003, BR-ROSTER-004 |
| Related UC | UC-ROSTER-003 |
| Related EDS section | ROSTER_DOCUMENTATION_EDS.md sections 13, 19, 20, 29.5, 29.6, 29.8 |
| Architecture dependency | Roster/student module plus future Operation Planning assignment source. |

## User Story

As a Teacher, I want to view only students assigned to my supervision scope so that I can support safe tour operations without seeing unrelated roster data.

## Acceptance Criteria

1. This story is BLOCKED-BY-MISSING-EDS until Operation Planning EDS exists.
2. Future Teacher request to GET /api/v1/bookings/{bookingId}/students returns only assigned group/tour scope students.
3. Teacher requesting unrelated student detail receives 403.
4. Assigned student detail masks CCCD/fallback identifiers and returns only operationally necessary fields.
5. Sensitive student detail access emits audit event if policy requires.

## Impact Analysis

| Area | Impact |
|---|---|
| API impact | GET /api/v1/bookings/{bookingId}/students and GET /api/v1/students/{studentId} after Operation Planning EDS defines assignment source. |
| DB impact | student and student_tour_participation read model; group/assignment source missing until Operation Planning EDS. |
| UI impact | Teacher mobile/PWA assigned student list blocked until operation assignment exists. |
| Security impact | Assigned tour/group scope required; do not infer from role alone. |
| Data sensitivity note | Student roster identifiers are sensitive; masking required. |
| Audit logging requirement | Sensitive student detail access audit required where policy requires. |

## Test and Gate Requirements

| Field | Value |
|---|---|
| Required Test Spec file path | 04-Implement/roster/ROSTER_DOCUMENTATION_TEST_SPEC.md |
| Required test types | security, audit, integration |
| Red Gate required | Yes |
| Dev allowed | No until Test Spec + Red Gate evidence exists |

## Dependencies

- Operation Planning EDS
- Operation Planning Test Spec
- AUTH-002
- AUD-001

## Definition of Done

- Remains blocked until assignment source EDS exists
- No broad teacher roster access allowed

