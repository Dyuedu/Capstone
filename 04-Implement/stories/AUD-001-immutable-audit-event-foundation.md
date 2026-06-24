# AUD-001: Immutable audit event foundation

Status: BLOCKED-FOR-DEV

## Story Metadata

| Field | Value |
|---|---|
| Story ID | AUD-001 |
| Epic | EPIC-AUD-01 |
| Title | Immutable audit event foundation |
| User role | Admin / System |
| Business value | Creates the evidence trail required before sensitive booking, roster, document, and auth actions are implemented. |
| Related PRD section | FR-33, FR-34, Sensitive Data Governance, Cross-Cutting NFRs |
| Related BR | BR-AUDIT-001, BR-AUDIT-002, BR-AUDIT-003, BR-AUDIT-004 |
| Related UC | UC-AUDIT-001, UC-AUDIT-003, UC-AUDIT-004 |
| Related EDS section | AUDIT_COMPLIANCE_EDS.md sections 13, 15, 17, 19, 20, 21, 29.1 through 29.6 |
| Architecture dependency | Audit module; DB audit_event/audit_event_index; outbox/domain event approach. |

## User Story

As an Admin and system operator, I want sensitive actions to be recorded as immutable audit events so that operational and privacy-sensitive decisions can be reconstructed.

## Acceptance Criteria

1. AuditService.record appends audit_event with action, resource, actor, outcome, sensitivity class, and masked context.
2. Admin can search audit events through GET /api/v1/audit-events.
3. Admin can view audit detail through GET /api/v1/audit-events/{eventId}.
4. Parent, Teacher, School Representative, and Tour Guide receive 403 for audit explorer.
5. Tour Manager scoped audit returns only assigned operational resource types.
6. Audit read access emits audit.accessed.
7. Tamper hash-chain mismatch is observable in tests.

## Impact Analysis

| Area | Impact |
|---|---|
| API impact | GET /api/v1/audit-events and GET /api/v1/audit-events/{eventId}; export endpoint excluded. |
| DB impact | audit_event and audit_event_index with indexes, archive fields, payload_hash, previous_event_hash, chain_hash. |
| UI impact | Admin audit explorer can consume later; no UI implementation required. |
| Security impact | Admin full explorer; Tour Manager scoped audit only; other roles denied. |
| Data sensitivity note | Audit must not duplicate raw password, tokens, CCCD, raw face embeddings, document binaries, or unrestricted GPS precision. |
| Audit logging requirement | This story defines audit mechanism; audit access itself is audited. |

## Test and Gate Requirements

| Field | Value |
|---|---|
| Required Test Spec file path | 04-Implement/audit/AUDIT_COMPLIANCE_TEST_SPEC.md |
| Required test types | unit, integration, security, audit, migration |
| Red Gate required | Yes |
| Dev allowed | No until Test Spec + Red Gate evidence exists |

## Dependencies

- AUTH-001
- AUTH-002

## Definition of Done

- Append-only contract tested
- 403 tests present
- Tamper-control tests present
- Export endpoint not included

