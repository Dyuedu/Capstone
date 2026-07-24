# VentourKids Data Boundary

## 1. Data Ownership Matrix

| Data domain | Owning module | Primary store | Sensitivity | Notes |
|---|---|---|---|---|
| user_account, role_grant, session | auth/rbac | SQL + Redis | High | Redis only for ephemeral session/token control |
| school, school_membership | school | SQL | Medium | School scope used widely for row-level filtering |
| booking, proposal, contract_status, billing_status | booking/contract | SQL | Medium | No external payment processor state in MVP |
| roster_import_batch, student, student_tour_participation | roster/student | SQL | High | Student identity data and participation scope |
| parent_link_request, child_link | parent-linking | SQL | High | Handles fallback identifier verification |
| consent_record, consent_snapshot | consent | SQL | High | Controls downstream action eligibility |
| document_metadata | document | SQL + object storage | High | Files stored outside DB |
| face_enrollment_metadata, attendance_record, headcount_confirmation | face-attendance | SQL + object storage | High | Raw image binary separated from metadata |
| operation_plan, checkpoint, vehicle_assignment, guide_assignment | operation-planning | SQL | Medium | Operational core state |
| field_sync_record, sync_conflict | field-operation | SQL | Medium | Operationally sensitive but not always private |
| tracker, tracker_assignment, tracker_replacement | tracker-device | SQL | High | Device linkage and replacement chain |
| telemetry_event, tracker_state_projection, last_known_location | tracking | SQL | High | Selected-student view requires strict filtering |
| incident, incident_evidence_ref, escalation_log | incident | SQL + object storage | High | Evidence is highly sensitive |
| media_asset, media_review, media_visibility, media_review_request | media | SQL + object storage | High | Consent-sensitive |
| livestream_session, viewer_policy, recording_policy | livestream metadata | SQL | High | Raw stream not stored here |
| notification_message, delivery_status | notification | SQL | Medium | Includes references to sensitive domain events |
| audit_event, audit_index | audit | SQL | High | Immutable and access-controlled |
| policy, retention_rule, threshold_config | policy/configuration | SQL | High | Changes must be audited |
| archive_job, archive_summary | report/archive | SQL | Medium | Derived from multiple modules |

## 2. Sensitive Data Classes and Handling

### 2.1 Identity and linking

- CCCD
- date of birth
- phone number
- fallback linking evidence

Handling:

- store masked display fields separately if useful
- avoid logging raw values
- expose only minimal views by role

### 2.2 Biometric

- face raw images
- 192D/512D embeddings

Handling:

- binaries in object storage
- embeddings in restricted SQL tables
- never export embeddings via normal API
- delete/retire by consent and retention rules

### 2.3 Location

- vehicle telemetry
- selected-student telemetry
- last known location

Handling:

- selected-student location filtered harder than vehicle/group location
- never represent stale data as live
- audit access to selected-student view

### 2.4 Incident and evidence

- incident metadata
- narrative text
- evidence files

Handling:

- evidence references isolated from general incident list payloads
- parent access excluded by default
- download tightly restricted

### 2.5 Media and livestream

- uploaded images/videos
- moderation decisions
- livestream metadata/recording flags

Handling:

- hidden by default
- visibility change requires consent check
- recording policy stored separately from session metadata

### 2.6 Audit

- access history
- policy changes
- sensitive reads

Handling:

- immutable append-only design
- dedicated admin-only query surface

## 3. Cross-Module Access Rules

- Modules read their own tables directly.
- Cross-module writes happen only through service interfaces or domain commands.
- Cross-module reads prefer API/service or read-model interfaces; direct repository reach-through is discouraged.
- `audit` can observe other modules through events, not by becoming a business owner.
- `report/archive` consumes exported domain views, not raw unrestricted table joins across the codebase.

## 4. Data Lifecycle Boundaries

### 4.1 Operational lifecycle

- `Draft` / `Pending` / `Active` / `Closed` states live in owning domains.
- Tour closure triggers downstream archive/unassign/retention workflows.

### 4.2 Retention executor

Retention should be enforced by scheduled backend jobs:

- delete or archive expired objects
- anonymize fields where policy requires
- preserve audit history separately

### 4.3 Archive boundary

- Archive jobs create summarized read models for closed tours.
- Closed-tour archive must not re-open sensitive operational data to broader roles.

## 5. Encryption and Secret Boundaries

- Tracker device secrets stored only in backend secret-managed storage or encrypted DB fields.
- Object storage access should use signed URLs or backend proxying, never public bucket access.
- Refresh tokens, device secrets, and integration secrets must not be exposed to frontend code.

## 6. Recommended Tables / Aggregates by Module

### auth/rbac

- `user_account`
- `role`
- `role_grant`
- `refresh_session`

### school

- `school`
- `school_member`

### booking/contract

- `booking_request`
- `proposal`
- `contract_record`
- `billing_status`

### roster/student

- `roster_import_batch`
- `roster_import_error`
- `student`
- `student_tour_participation`

### parent-linking

- `parent_link_attempt`
- `parent_child_link`

### consent

- `consent_record`
- `consent_evidence_ref`
- `consent_snapshot`

### document

- `document_record`
- `document_review`

### face-attendance

- `face_enrollment`
- `face_embedding`
- `attendance_record`
- `headcount_confirmation`

### operation-planning

- `operation_plan`
- `checkpoint`
- `tour_group`
- `vehicle_assignment`
- `guide_assignment`

### field-operation

- `field_sync_record`
- `field_sync_conflict`

### tracker-device

- `tracker_device`
- `tracker_assignment`
- `tracker_replacement`

### tracking

- `telemetry_event`
- `tracker_state_projection`
- `last_known_location`

### incident

- `incident`
- `incident_timeline_entry`
- `incident_evidence_ref`

### media

- `media_asset`
- `media_review`
- `media_visibility_rule`
- `media_review_request`

### livestream metadata

- `livestream_session`
- `livestream_viewer_policy`

### notification

- `notification_message`
- `notification_delivery`

### audit

- `audit_event`
- `audit_event_index`

### policy/configuration

- `policy_rule`
- `retention_rule`
- `threshold_config`

### report/archive

- `archive_job`
- `tour_archive_summary`

