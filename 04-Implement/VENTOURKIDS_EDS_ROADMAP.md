# VentourKids EDS Roadmap

## 1. Mục tiêu

Roadmap này xác định thứ tự tạo **Engineering Design Specification (EDS)** cho VentourKids MVP để:

- khóa API contract, service contract, DB impact, authorization matrix, error code, audit rule trước khi tạo story/dev
- tránh Dev Agent tự suy đoán contract hoặc scope
- ưu tiên các module có dependency rộng, PII/sensitive data, hoặc safety-critical flow

## 2. Nguồn sự thật

- PRD: `_bmad-output/planning-artifacts/prds/prd-VentourKids-2026-06-24/prd.md`
- Architecture:
  - `_bmad-output/planning-artifacts/architecture/ventourkids-architecture.md`
  - `_bmad-output/planning-artifacts/architecture/ventourkids-api-boundary.md`
  - `_bmad-output/planning-artifacts/architecture/ventourkids-data-boundary.md`
  - `_bmad-output/planning-artifacts/architecture/ventourkids-adrs.md`
- Project Context: `_bmad-output/project-context.md`
- EDS Standard: `00-Policy/PHASE-3_EDS.md`
- Test Spec Standard: `00-Policy/PHASE-4_Test-Spec.md`

## 3. Danh sách module cần EDS

| Module | Scope classification | Sensitive data | Security test required | Integration test required | Red Gate required | Notes |
|---|---|---:|---:|---:|---:|---|
| Authentication / RBAC | MVP Must-Have | Yes | Yes | Yes | Yes | Foundation for all protected modules |
| Audit / Compliance | MVP Must-Have | Yes | Yes | Yes | Yes | Required for safety-critical and sensitive flows |
| Booking / Contract | MVP Must-Have | No | Yes | Yes | Yes | School-led booking and school confirmation |
| Roster / Documentation | MVP Must-Have | Yes | Yes | Yes | Yes | Roster + parent/school documents + linking implications |
| Parent Linking | MVP Must-Have | Yes | Yes | Yes | Yes | CCCD/fallback identifiers, child linking |
| Consent | MVP Must-Have | Yes | Yes | Yes | Yes | Governs attendance, media, livestream, selected tracking |
| Operation Planning | MVP Must-Have | No | Yes | Yes | Yes | Vehicle/group/guide/checkpoint readiness |
| Face Attendance | MVP Must-Have | Yes | Yes | Yes | Yes | Face support + manual headcount |
| Field Operation / Offline Sync | MVP Must-Have | Yes | Yes | Yes | Yes | Offline save/sync conflict rules |
| Tracking / Tracker Device | MVP Must-Have | Yes | Yes | Yes | Yes | Vehicle default + selected tracker exception |
| Incident | MVP Must-Have | Yes | Yes | Yes | Yes | Missing-student, evidence, escalation |
| Notification | MVP Must-Have | Indirect | Yes | Yes | Yes | Fanout for auth, incident, tracking, media |
| Policy / Configuration | MVP Must-Have | Yes | Yes | Yes | Yes | Retention, thresholds, recording policy |
| Media | MVP Must-Have | Yes | Yes | Yes | Yes | Hidden by default, review/remove requests |
| Livestream Metadata | Demo-Limited | Yes | Yes | Yes | Yes | Not a dependency for core tour correctness |
| Report / Archive | MVP Must-Have | Yes | Yes | Yes | Yes | Tour closure, retention, archive boundary |
| AI Assistant | Post-MVP | Possibly | No | No | No | Explicitly not a dependency for MVP |
| Advanced Analytics | Post-MVP | Maybe | No | No | No | Out of MVP implementation scope |

## 4. Thứ tự ưu tiên EDS

### Wave 1 - Foundation EDS

1. Authentication / RBAC
2. Audit / Compliance
3. Booking / Contract
4. Roster / Documentation

### Wave 2 - Core Operational Gating

5. Parent Linking
6. Consent
7. Operation Planning
8. Policy / Configuration

### Wave 3 - Safety-Critical Runtime

9. Face Attendance
10. Field Operation / Offline Sync
11. Tracking / Tracker Device
12. Incident

### Wave 4 - Visibility and Closeout

13. Notification
14. Media
15. Livestream Metadata
16. Report / Archive

### Wave 5 - Deferred

17. AI Assistant
18. Advanced Analytics

## 5. MVP Must-Have vs Demo-Limited vs Post-MVP

### MVP Must-Have

- Authentication / RBAC
- Audit / Compliance
- Booking / Contract
- Roster / Documentation
- Parent Linking
- Consent
- Operation Planning
- Face Attendance
- Field Operation / Offline Sync
- Tracking / Tracker Device
- Incident
- Notification
- Policy / Configuration
- Media
- Report / Archive

### Demo-Limited

- Livestream Metadata
  - single-session control
  - bounded host/viewer policy
  - recording policy off by default unless explicitly approved

### Post-MVP

- AI Assistant
- Advanced Analytics
- Full replay library / durable livestream recording platform
- Expanded moderation tooling beyond MVP review queue

## 6. Module nào có PII / Sensitive Data

### Direct PII / Sensitive-PII

- Authentication / RBAC
- Audit / Compliance
- Roster / Documentation
- Parent Linking
- Consent
- Face Attendance
- Field Operation / Offline Sync
- Tracking / Tracker Device
- Incident
- Media
- Livestream Metadata
- Policy / Configuration
- Report / Archive

### Operationally Sensitive, but not always direct PII

- Booking / Contract
- Operation Planning
- Notification

## 7. Module nào bắt buộc có Security Test

Security tests are mandatory for **all MVP Must-Have modules**, with stronger 403 / masking / session tests for:

- Authentication / RBAC
- Audit / Compliance
- Roster / Documentation
- Parent Linking
- Consent
- Face Attendance
- Tracking / Tracker Device
- Incident
- Media
- Livestream Metadata
- Policy / Configuration

## 8. Module nào bắt buộc có Integration Test

Integration tests are mandatory for all modules that:

- touch DB state
- enforce authorization
- emit domain events
- write audit events
- coordinate across modules

This means **all MVP Must-Have modules** plus demo-limited Livestream Metadata.

## 9. Module nào bắt buộc có Red Gate Evidence

Red Gate evidence is mandatory for:

- all MVP Must-Have modules
- all modules with:
  - DB migration
  - API contract
  - PII/sensitive data
  - safety-critical runtime effects
  - authorization rule changes

Red Gate may be skipped only for clearly Post-MVP non-implemented idea placeholders.

## 10. Mapping module với Epic / UC / BR / NFR

| Module | PRD sections / FR | Key UJ / UC | Derived BR focus | NFR focus |
|---|---|---|---|---|
| Authentication / RBAC | FR-4, FR-5, FR-6, FR-7 | UJ-1, UJ-3, UJ-8 | role grant, token lifecycle, masked access | Security, performance |
| Audit / Compliance | FR-33, FR-34 | UJ-4, UJ-6, UJ-8 | audit for sensitive and safety actions | Security, auditability |
| Booking / Contract | FR-8, FR-28, FR-29 | UJ-1 | school-led booking, school confirmation only | Consistency, business correctness |
| Roster / Documentation | FR-9, FR-12, FR-21, document-related UX | UJ-1, UJ-3 | no real PII leakage, document control | Privacy, validation |
| Parent Linking | FR-21 | UJ-3 | fallback identifier policy | Privacy, security |
| Consent | FR-12, FR-13 | UJ-1, UJ-3, consent-to-enrollment flow | no dynamic parent override | Privacy, authorization |
| Operation Planning | FR-10, FR-11 | booking-to-operation handoff | readiness and lock rules | Reliability |
| Face Attendance | FR-14, FR-15, FR-16 | UJ-2 | no QR attendance, manual headcount required | Latency, privacy |
| Field Operation / Offline Sync | FR-35 | UJ-2, UJ-5 | local save, sync queue, conflict rules | Reliability, operability |
| Tracking / Tracker Device | FR-17, FR-18, FR-19, FR-20 | UJ-3, UJ-5, UJ-9 | vehicle default, selected-tracker exception | Reliability, privacy |
| Incident | FR-24, FR-25 | UJ-4 | no emergency-service replacement | Auditability, reliability |
| Notification | FR-30 | All active operational flows | role-scoped delivery only | Reliability |
| Media | FR-26 | UJ-6, UJ-7 | hidden by default, consent before visibility | Privacy, storage |
| Livestream Metadata | FR-27 | UJ-3 | host/viewer authorization, recording policy | Privacy, bounded scope |
| Policy / Configuration | FR-34 | UJ-8 | threshold/retention/policy changes auditable | Operability, governance |
| Report / Archive | Tour closure / archive requirements | UJ-9 | closure/unassign/archive rules | Retention, consistency |

## 11. Dependency giữa các EDS

### Core dependencies

- `AUTHENTICATION_RBAC_EDS` blocks all protected endpoint EDS.
- `AUDIT_COMPLIANCE_EDS` blocks all sensitive/safety modules from being story-ready.
- `BOOKING_CONTRACT_EDS` blocks `ROSTER`, `OPERATION_PLANNING`.
- `ROSTER_DOCUMENTATION_EDS` blocks `PARENT_LINKING`, `CONSENT`, parts of `FACE_ATTENDANCE`.
- `CONSENT_EDS` blocks `FACE_ATTENDANCE`, `MEDIA`, `LIVESTREAM_METADATA`, `TRACKING` for selected-student flows.
- `OPERATION_PLANNING_EDS` blocks `FIELD_OPERATION`, `TRACKING`, `INCIDENT`.
- `FIELD_OPERATION_EDS` blocks field-side stories in attendance, tracker replacement, incident offline save.
- `TRACKING_TRACKER_DEVICE_EDS` blocks selected-tracker and stale/offline-state stories.
- `POLICY_CONFIGURATION_EDS` blocks retention, recording, stale threshold, and admin policy stories.
- `AUDIT_COMPLIANCE_EDS` + `POLICY_CONFIGURATION_EDS` block `REPORT_ARCHIVE_EDS`.

### Practical creation order

- Never create story for `consent`, `tracking`, `incident`, `media`, `livestream`, or `field-operation` before both `AUTHENTICATION_RBAC_EDS` and `AUDIT_COMPLIANCE_EDS` are approved.

## 12. Risk còn lại trước khi tạo story

### Open architecture / policy risks

- InsightFace license/compliance still needs explicit sign-off before stories that harden 512D media pipeline.
- SMS gateway fallback still needs environment decision; auth stories must treat provider as configurable.
- Livestream durability remains demo-limited; do not create MVP stories that assume replay/durable recording.
- Recording policy is still a policy decision; livestream stories must not assume recording ON.
- Fallback identifier final policy may vary by school; parent-linking stories need approved verification matrix.

### Codebase maturity risks

- Backend module structure exists, but many PRD modules are not yet fully implemented.
- Web test footprint is still sparse.
- Mobile naming inconsistency (`offline-sync` vs `offline_sync`) must be resolved in EDS before story split.
- Standards are present in `00-Policy`, but story/dev prompts must point to the exact EDS and Test Spec artifact path to avoid drift.

## 13. Recommended EDS Build Policy

- No story enters dev if EDS is missing for:
  - API contract
  - DB change
  - auth/rbac change
  - audit-sensitive action
  - safety-critical flow
- No story enters dev if Test Spec is missing for:
  - 403 cases
  - audit event cases
  - migration verification
  - offline sync edge cases where applicable

