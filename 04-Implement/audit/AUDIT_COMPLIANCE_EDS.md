# AUDIT_COMPLIANCE_EDS

## Document Control

- **Document ID:** `VENTOURKIDS-AUDIT-IMP-002`
- **Owner:** Architecture / Backend Lead
- **Reviewer:** Product Owner, Security Reviewer, QA Lead
- **Status:** Ready for Test Spec

### Changelog

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0 | 2026-06-24 | BMAD Architect + Technical Writer | Initial MVP EDS for audit/compliance baseline |

## 1. Module Overview

Audit/Compliance module defines the immutable evidence trail for:

- sensitive data access
- safety-critical actions
- permission/policy changes
- operational mutations that must be reconstructable after incident

This EDS exists to stop implementation from “adding logs later”.

## 2. Scope / Out of Scope

### In Scope

- audit event schema
- event categories and required fields
- admin audit query boundary
- sensitive access logging
- archive/retention relationship
- audit events for auth, consent, attendance override, tracker replacement, incident, media/livestream, policy changes

### Out of Scope

- full SIEM integration
- legal compliance engine automation
- external GRC tooling integration

## 3. Source of Truth

- PRD: FR-33, FR-34, sensitive data governance, safety constraints
- Architecture: audit module, data boundary, NFR mapping
- Project Context: `_bmad-output/project-context.md`

## 4. Related PRD Sections

- `§4.13 Admin, Security Policy & Data Governance`
- `§6 Sensitive Data Governance`
- `§14 Cross-Cutting NFRs`
- `§15 Constraints and Guardrails`

## 5. Related BR

- `BR-AUDIT-001`: Sensitive and safety-critical actions must produce audit events.
- `BR-AUDIT-002`: Audit logs are append-only within retention window.
- `BR-AUDIT-003`: Audit log access itself is auditable.
- `BR-AUDIT-004`: Parent must not access audit exploration surfaces.

## 6. Related UC

- `UC-AUDIT-001` View audit events
- `UC-AUDIT-002` Record policy change
- `UC-AUDIT-003` Record sensitive access
- `UC-AUDIT-004` Record safety-critical mutation

## 7. Related ADR

- `ADR-001` Modular monolith
- `ADR-007` RBAC four-layer enforcement
- `ADR-009` Outbox-style domain events

## 8. Traceability Matrix

| EDS Item | PRD / BR / UC / ADR / NFR |
|---|---|
| Append-only audit schema | FR-33, BR-AUDIT-002 |
| Sensitive access logging | Sensitive data governance, BR-AUDIT-001 |
| Audit explorer endpoint | FR-33, UC-AUDIT-001 |
| Audit access to audit logs | BR-AUDIT-003 |
| Policy change auditing | FR-34, UC-AUDIT-002 |

## 9. NFR / SLA

- Write-path for audit event emission must not block core transaction success except where compliance explicitly requires hard-fail.
- Audit query must support filter by actor, resource type, action, time range.
- Tamper resistance: no update/delete endpoint in MVP runtime path.

## 10. Static Model

```plantuml
@startuml
class AuditEvent
class AuditEventIndex
class AuditService
class AuditController
class DomainEventPublisher

AuditController --> AuditService
AuditService --> AuditEvent
DomainEventPublisher --> AuditService
AuditEvent --> AuditEventIndex
@enduml
```

## 11. Sequence Diagram

```plantuml
@startuml
participant "AttendanceService" as AS
participant "DomainEventPublisher" as EP
participant "AuditService" as AU
database "SQL" as DB

AS -> EP: publish attendance.override.recorded
EP -> AU: recordAudit(event)
AU -> DB: insert audit_event
AU -> DB: insert/update audit_event_index
@enduml
```

## 12. Domain Events

- `audit.event.recorded`
- consumes:
  - `auth.logged_in`
  - `consent.updated`
  - `attendance.override.recorded`
  - `tracker.replacement.requested`
  - `tracker.replacement.confirmed`
  - `incident.reported`
  - `incident.resolved`
  - `media.approved`
  - `media.removed`
  - `livestream.started`
  - `policy.updated`

## 13. API Specification

### Confirmed MVP Contract

- `GET /api/v1/audit-events`
- `GET /api/v1/audit-events/{eventId}`

### Proposed Contract (needs review)

- `POST /api/v1/audit-events/export-requests` - PROPOSED - DO NOT INCLUDE IN MVP STORY UNLESS APPROVED.
- Export is not needed for Wave 1 MVP implementation unless Admin export is explicitly approved by PO + Security Reviewer.

## 14. DTO Contract

### Response DTO

- `AuditEventResponse`
  - eventId
  - occurredAt
  - actorId
  - actorRole
  - action
  - resourceType
  - resourceId
  - outcome
  - contextSummary
  - sensitivityClass

### Query DTO

- actorId
- action
- resourceType
- resourceId
- dateFrom/dateTo

## 15. Service Contract

```java
public interface AuditService {
    void record(AuditRecordCommand command);
    Page<AuditEventResponse> search(AuditSearchQuery query, ViewerContext viewer);
    AuditEventResponse getById(UUID eventId, ViewerContext viewer);
}
```

Rules:

- `record` is internal application contract, not public controller-only concern.
- `search/getById` must enforce admin or scoped tour-manager access.

## 16. Repository / Data Access Contract

- `AuditEventRepository`
  - append new event
  - search by filters
- `AuditEventIndexRepository`
  - optimized query view/materialized structure if needed

No repository may expose update/delete for normal runtime path.

## 17. Database Table / Entity Impact

### Expected tables

- `audit_event`
- `audit_event_index`

### Entity fields

- id
- occurred_at
- actor_id
- actor_role
- action
- resource_type
- resource_id
- outcome
- context_json / context_summary
- sensitivity_class

### Migration Note

- Flyway migration required before first audit-dependent module stories are implemented

### Rollback Note

- Rollback must preserve already-written audit history if possible; disable writer rather than delete rows

## 18. Error Codes

- `AUDIT_ACCESS_DENIED`
- `AUDIT_EVENT_NOT_FOUND`
- `AUDIT_QUERY_INVALID`
- `AUDIT_EXPORT_NOT_ALLOWED`

## 19. Authorization Matrix

| Action | Parent | Teacher | School Rep | Tour Guide | Tour Manager | Admin | System |
|---|---|---|---|---|---|---|---|
| Emit audit event | No | No | No | No | No | No | Yes |
| View full audit explorer | No | No | No | No | No | Yes | No |
| View scoped audit events | No | No | No | No | Limited by tour scope | Yes | No |
| Export audit data | No | No | No | No | Proposed review only | Proposed review only | No |

## 20. Sensitive Data Handling

- Audit payloads must not store raw password, refresh token, full CCCD, or raw face embedding payload.
- Use masked or hashed references where possible.
- Sensitive access event must record that access occurred without necessarily duplicating the full sensitive payload.

## 21. Audit Logging Rule

This module defines audit rules for others:

- every sensitive read
- every sensitive write/update/remove
- every authorization-relevant change
- every policy change
- every audit-log access

## 22. Offline Behavior

- Audit persistence occurs on backend after sync acceptance for offline-originating actions.
- Client-side local audit substitute is not authoritative.
- Offline-created records must preserve original device timestamp and sync timestamp when audit event is generated.

## 23. Implementation Steps

1. Define audit event schema.
2. Implement append-only repository + query interface.
3. Define internal `AuditRecordCommand`.
4. Wire events from auth, attendance, tracking, incident, media, policy modules.
5. Build admin-only audit explorer endpoint.
6. Add scoped tour-manager access if approved.

## 24. Rollback / Incident Runbook

- If audit write path fails:
  - mark deployment blocked for sensitive modules
  - disable affected mutation rollout if audit is mandatory for that path
- If audit query leaks data:
  - shut down audit explorer endpoint
  - review access events
  - re-open only after scope fix

## 25. Test Scenarios

### Integration

- mutation emits correct audit event
- audit event searchable by actor/resource/action
- audit access itself emits audit event

### Security

- parent requesting audit endpoint gets 403
- teacher requesting admin-only audit explorer gets 403

### Compliance

- event payload masks sensitive fields
- append-only semantics hold

## 26. Verification Method

- JUnit 5
- MockMvc for protected endpoints
- Testcontainers PostgreSQL for append/query verification
- security tests for 403 and scope filtering

## 27. API Verification Samples

```http
GET /api/v1/audit-events?resourceType=INCIDENT
Authorization: Bearer <admin-token>
```

Expected:

- `200`
- paginated wrapped response

```http
GET /api/v1/audit-events
Authorization: Bearer <parent-token>
```

Expected:

- `403`

## 28. AI Prompt Constraints

- Do not replace append-only audit with mutable debug logs.
- Do not log raw sensitive payloads just to “make debugging easier”.
- Do not expose audit explorer to Parent, Teacher, School Representative, or Tour Guide.
- Do not skip audit hooks for “temporary MVP” on safety-critical or sensitive actions.

## 29. Wave 1 Readiness Fix Addendum

This addendum supersedes shorthand endpoint, DTO, DB, test, retention, and authorization language above when a conflict exists.

### 29.1 Red Gate Evidence Requirement

Dev Agent must not implement or modify production code for Audit/Compliance before Red Gate evidence exists.

Required failing test categories before implementation:

| Category | Minimum failing cases | Expected command | Evidence location |
|---|---|---|---|
| Unit | AUD-TC-001 audit command validation, AUD-TC-002 sensitive payload masking | `cd 05-Development/ventourkid-api && mvn test` | `04-Implement/audit/evidence/red-gate/AUDIT_RED_GATE.md` |
| Integration | AUD-TC-003 append event, AUD-TC-004 searchable filters, AUD-TC-005 audit access writes access event | `cd 05-Development/ventourkid-api && mvn test` | `04-Implement/audit/evidence/red-gate/AUDIT_RED_GATE.md` |
| Security | AUD-TC-006 parent audit access -> 403, AUD-TC-007 teacher audit access -> 403, AUD-TC-008 tour manager cannot view unrelated tour audit | `cd 05-Development/ventourkid-api && mvn test` | `04-Implement/audit/evidence/red-gate/AUDIT_RED_GATE.md` |
| Compliance | AUD-TC-009 append-only semantics, AUD-TC-010 tamper hash chain mismatch detection | `cd 05-Development/ventourkid-api && mvn test` | `04-Implement/audit/evidence/red-gate/AUDIT_RED_GATE.md` |
| Migration | AUD-TC-011 audit indexes exist and retention/archive fields migrate safely | `cd 05-Development/ventourkid-api && mvn test` | `04-Implement/audit/evidence/red-gate/AUDIT_RED_GATE.md` |

Red Gate evidence must include failing test output, test class names, expected failure reason, and a statement that no production code has been changed to satisfy the tests yet.

### 29.2 Immutability, Retention, Archive, and Tamper-Control Rules

| Rule | Contract |
|---|---|
| Immutability | No update/delete repository methods are allowed in runtime service path. Corrections must be compensating audit events. |
| Retention source | Retention period is read from Policy/Configuration `retention_rule`; until that EDS exists, default policy is project-configured and not hardcoded in module code. |
| Archive transition | Audit events move from active query surface to archive/report boundary after retention/archive job marks `archived_at`; rows are not physically deleted by MVP runtime. |
| Tamper control | Each audit event stores `payload_hash`, `previous_event_hash`, and `chain_hash` for append-chain verification per aggregate or global sequence. |
| Sensitive payload control | `context_json` must not contain raw password, refresh token, full CCCD, raw face embedding, GPS precision beyond authorized summary, or document binary content. |
| Audit access auditing | Every read of audit search/detail emits `audit.accessed` with actor, filters summary, and outcome. |

### 29.3 Exact Authorization Scope Predicates

| Actor | Predicate |
|---|---|
| Admin full audit explorer | Actor has Admin authority. No school/tour scope restriction, but access itself is audited. |
| Tour Manager scoped audit | Actor has Tour Manager authority and target audit event resource resolves to a tour/booking/group assigned to that Tour Manager. Allowed resource types: INCIDENT, TRACKER_REPLACEMENT, ATTENDANCE, CHECKPOINT, MEDIA, TOUR_CLOSURE. Excluded unless approved: AUTH, POLICY, USER_ACCOUNT, GLOBAL_AUDIT. |
| Parent | Always denied for audit explorer/detail endpoints. |
| Teacher / School Supervisor | Always denied for audit explorer/detail endpoints in Wave 1. |
| School Representative | Always denied for audit explorer/detail endpoints in Wave 1. |
| Tour Guide | Always denied for audit explorer/detail endpoints in Wave 1. |
| System | May emit audit events through internal service contract only; cannot call external audit query endpoint as user. |

### 29.4 Expanded DTO Contract

| DTO | Field | Java type | Required | Validation / enum | Masking behavior | Example |
|---|---|---|---:|---|---|---|
| AuditSearchQuery | actorId | UUID | Optional | Valid UUID | Actor display details masked unless Admin | `00000000-0000-0000-0000-000000000001` |
| AuditSearchQuery | action | String | Optional | Known audit action string | No masking | `incident.reported` |
| AuditSearchQuery | resourceType | String | Optional | AUTH, BOOKING, ROSTER, DOCUMENT, INCIDENT, TRACKER_REPLACEMENT, ATTENDANCE, MEDIA, POLICY, AUDIT | No masking | `INCIDENT` |
| AuditSearchQuery | resourceId | UUID | Optional | Valid UUID | No raw sensitive data | `11111111-1111-1111-1111-111111111111` |
| AuditSearchQuery | dateFrom | Instant | Optional | ISO-8601, <= dateTo | N/A | `2026-06-24T00:00:00Z` |
| AuditSearchQuery | dateTo | Instant | Optional | ISO-8601, >= dateFrom | N/A | `2026-06-25T00:00:00Z` |
| AuditSearchQuery | page | int | Optional | >= 0 | N/A | `0` |
| AuditSearchQuery | size | int | Optional | 1..100 | N/A | `20` |
| AuditRecordCommand | actorId | UUID | Conditional | Required for user action; nullable for system | Stored as UUID only | `00000000-0000-0000-0000-000000000001` |
| AuditRecordCommand | actorRole | String | Conditional | Existing role code or SYSTEM | No masking | `TOUR_MANAGER` |
| AuditRecordCommand | action | String | Yes | Stable action code | No masking | `tracker.replacement.confirmed` |
| AuditRecordCommand | resourceType | String | Yes | Enum above | No masking | `TRACKER_REPLACEMENT` |
| AuditRecordCommand | resourceId | UUID | Optional | Valid UUID | No raw payload | `22222222-2222-2222-2222-222222222222` |
| AuditRecordCommand | outcome | String | Yes | SUCCESS, FAILURE, DENIED | No masking | `SUCCESS` |
| AuditRecordCommand | contextSummary | String | Optional | Max 500 chars, no raw PII | Must be masked/summarized | `Tracker replaced by guide; manager pending confirmation` |
| AuditRecordCommand | sensitivityClass | String | Yes | PUBLIC, INTERNAL, SENSITIVE, HIGH_SENSITIVE | No masking | `SENSITIVE` |
| AuditEventResponse | eventId | UUID | Yes | Existing ID | No masking | `33333333-3333-3333-3333-333333333333` |
| AuditEventResponse | occurredAt | Instant | Yes | ISO-8601 | No masking | `2026-06-24T10:00:00Z` |
| AuditEventResponse | contextSummary | String | Optional | Already masked | Never include raw secrets/PII | `Denied audit access` |

Example search:

~~~http
GET /api/v1/audit-events?resourceType=INCIDENT&page=0&size=20
Authorization: Bearer <admin-token>
~~~

Example error response:

~~~json
{
  "success": false,
  "data": null,
  "error": {
    "code": "AUDIT_ACCESS_DENIED",
    "message": "Audit access denied"
  }
}
~~~

### 29.5 DB / Migration-Grade Contract

| Table | Columns / types | Constraints and indexes | Notes |
|---|---|---|---|
| audit_event | id UUID PK, occurred_at timestamp not null, actor_id UUID null, actor_role varchar null, action varchar not null, resource_type varchar not null, resource_id UUID null, outcome varchar not null, context_summary varchar(500), context_json jsonb, sensitivity_class varchar not null, payload_hash varchar not null, previous_event_hash varchar null, chain_hash varchar not null, archived_at timestamp null, created_at timestamp not null | index(occurred_at), index(actor_id, occurred_at), index(resource_type, resource_id), index(action, occurred_at), index(sensitivity_class), unique(chain_hash) | Append-only. No runtime update/delete. |
| audit_event_index | id UUID PK, audit_event_id UUID FK, tour_id UUID null, booking_id UUID null, school_id UUID null, student_id UUID null, incident_id UUID null, created_at timestamp not null | index(tour_id), index(booking_id), index(school_id), index(student_id), unique(audit_event_id) | Used for scoped Tour Manager query and efficient filtering. |

Transactional guards:

- Business mutation and audit insert should occur in the same transaction where audit is mandatory.
- If asynchronous event capture is used, outbox must record the event in the same transaction as the business mutation.
- Audit search/detail must not expose records before scope filtering.

Rollback-safe behavior:

- Rollback migration must not drop audit history in shared environments.
- If query index migration fails, keep writer enabled only if audit_event insert remains safe; disable audit explorer until index is fixed.

### 29.6 Named Test Scenario IDs

| ID | Type | Scenario |
|---|---|---|
| AUD-TC-001 | Unit | AuditRecordCommand rejects missing action/resource/outcome. |
| AUD-TC-002 | Unit | Sensitive payload masking strips raw password/token/CCCD/face embedding. |
| AUD-TC-003 | Integration | A domain mutation writes audit_event row. |
| AUD-TC-004 | Integration | Audit search filters by actor/resource/action/time. |
| AUD-TC-005 | Audit | Audit search/detail access emits audit.accessed event. |
| AUD-TC-006 | Security | Parent requesting audit endpoint receives 403. |
| AUD-TC-007 | Security | Teacher requesting audit endpoint receives 403. |
| AUD-TC-008 | Security | Tour Manager cannot view unrelated tour audit event. |
| AUD-TC-009 | Compliance | Runtime repository/service exposes no update/delete path. |
| AUD-TC-010 | Compliance | Tamper chain hash mismatch is detectable. |
| AUD-TC-011 | Migration | Required indexes and archive columns exist after migration. |

### 29.7 Open Questions

- Confirm exact retention durations in Policy/Configuration EDS.
- Confirm whether Tour Manager scoped audit access is required in first story wave or delayed until incident/tracking stories.
- Confirm whether archive job is implemented in MVP or represented by archive-ready columns only.

### 29.8 EDS Readiness Summary

| Item | Status |
|---|---|
| Status | Ready for Test Spec |
| Remaining blockers | None for Test Spec; export endpoint remains proposed and excluded. |
| Required Test Spec file | `04-Implement/audit/AUDIT_COMPLIANCE_TEST_SPEC.md` |
| Red Gate required | Yes |
| Dev Agent allowed | No until Test Spec + Red Gate evidence exists. |
