# VentourKids MVP Architecture

## 1. Scope and Source of Truth

- PRD: `/home/duy/develop/su26-sep490_g70/_bmad-output/planning-artifacts/prds/prd-VentourKids-2026-06-24/prd.md`
- UX Spec: `/home/duy/develop/su26-sep490_g70/_bmad-output/planning-artifacts/ux/ventourkids-ux-spec.md`
- Screen Inventory: `/home/duy/develop/su26-sep490_g70/_bmad-output/planning-artifacts/ux/ventourkids-screen-inventory.md`
- Critical Flows: `/home/duy/develop/su26-sep490_g70/_bmad-output/planning-artifacts/ux/ventourkids-critical-flows.md`

This architecture stays inside validated MVP scope:

- School-led tour booking and monitoring.
- Parent is observer/linkage actor, not booking actor.
- QR attendance is out of scope.
- Attendance = face attendance support + manual headcount confirmation.
- Vehicle/group GPS/LBS is default tracking layer.
- Selected individual tracker is exceptional and policy-controlled.
- Sensitive data boundaries are first-class architecture concerns.

## 2. Architecture Summary

VentourKids MVP should be implemented as a **modular monolith backend** with explicit domain modules, a separate **AI worker**, and integration adapters for realtime, notification, object storage, and GPS/LBS devices.

Recommended runtime shape:

- `ventourkid-web`: React + Vite web app for operations/admin/school roles.
- `ventourkid-mobile`: Flutter mobile/PWA-facing app for parent/teacher/tour guide roles.
- `ventourkid-api`: Spring Boot modular monolith exposing REST APIs, auth, RBAC, business orchestration, and policy enforcement.
- `photo-ai-worker`: Python worker for InsightFace 512D processing and media classification support.
- SQL database as system of record.
- Redis for session/token control, ephemeral queues, and short-lived sync coordination.
- Object storage for media, face raw images, incident evidence, and documents.
- LiveKit as demo-limited livestream session provider.
- FCM/Gmail for push/email notifications.
- MQTT/HTTPS ingestion adapter for GPS/LBS devices.

This is intentionally not a microservices architecture. Module boundaries are strict at code and package level, but deployment remains simple for MVP.

## 3. System Context

### 3.1 Primary actors

- Guest
- Parent
- Teacher / School Supervisor
- School Representative
- Sales Staff
- Tour Operator Staff
- Tour Guide
- Tour Manager
- Admin
- GPS/LBS Device

### 3.2 External systems

- TrackAsia map provider
- LiveKit livestream infrastructure
- FCM and email gateway
- SMS gateway (demo-limited / configurable)
- Object storage (Cloudinary or S3-compatible)
- GPS/LBS devices via MQTT/HTTPS

### 3.3 Context responsibilities

- Web app handles booking, planning, review, admin, live ops, and audit-centric workflows.
- Mobile/PWA handles field operations, child linking, monitoring, enrollment, and notifications.
- Backend API owns policy, orchestration, persistence, RBAC, and audit.
- AI worker owns heavy 512D media-side face processing only.

## 4. Deployment View

### 4.1 Logical deployment

1. `ventourkid-web`
   - Static frontend deployed behind CDN or reverse proxy.
   - Calls backend REST APIs.

2. `ventourkid-mobile`
   - Flutter mobile app for Android/iOS.
   - Optional PWA shell only for limited browser-based mobile use; authoritative mobile implementation remains Flutter.

3. `ventourkid-api`
   - Spring Boot service.
   - Exposes REST endpoints and websocket/SSE notification endpoints if needed.
   - Integrates with SQL, Redis, object storage, LiveKit metadata, and external providers.

4. `photo-ai-worker`
   - Python service polling media/face jobs.
   - Reads jobs from SQL-backed outbox/queue or Redis queue.
   - Writes structured results back via backend-owned tables or internal callback endpoint.

5. Supporting infrastructure
   - PostgreSQL or equivalent SQL DB
   - Redis 7
   - S3-compatible storage
   - MQTT broker or ingestion endpoint adapter
   - Notification gateway

### 4.2 MVP environment recommendation

- One app container for `ventourkid-api`
- One worker container for `photo-ai-worker`
- One DB container
- One Redis container
- One object storage target
- One reverse proxy

This is simple enough for capstone deployment and CI/CD.

## 5. Container / Component View

### 5.1 Web

- React Router DOM for route segmentation by role.
- Zustand for auth/session UI state and app-wide lightweight state.
- React Query for server data fetching/caching.
- Axios client with refresh-token aware interceptors.
- Forms via React Hook Form + Zod.

### 5.2 Mobile / PWA

- Flutter + Riverpod + GoRouter.
- Dio for API.
- Offline queue in local device storage for field operations.
- Secure storage for tokens.
- Local database or persistent store for pending sync queue, active tour snapshot, and last known telemetry snapshot.

### 5.3 Backend

- Spring Boot modular monolith.
- Module-to-module communication in-process through explicit service interfaces and domain events.
- No direct table access across modules except through owned repositories or sanctioned read models.

### 5.4 AI Worker

- InsightFace 512D processing for group media classification assistance.
- Never participates in day-to-day checkpoint attendance.
- Consumes media analysis jobs emitted by backend.

## 6. Backend Module Boundaries

Each module owns its aggregate roots, repositories, service layer, and policy checks.

### 6.1 auth/rbac

- Identity accounts
- login/register/session/refresh
- role binding
- permission evaluation
- access token / refresh token policies

### 6.2 school

- school entity
- school representatives
- teacher/supervisor linkage
- school-level settings relevant to tour participation

### 6.3 booking/contract

- booking request
- proposal metadata
- contract status
- internal billing state

### 6.4 roster/student

- student profile within school/tour scope
- roster import batches
- duplicate detection
- student-tour participation mapping

### 6.5 parent-linking

- parent-child linking requests
- fallback identifier verification
- child access scope

### 6.6 consent

- authorization flags
- consent evidence references
- authorization snapshots used by downstream actions

### 6.7 document

- parent/school document metadata
- review state
- secure object references

### 6.8 face-attendance

- face enrollment metadata
- mobile 192D enrollment lifecycle
- checkpoint attendance records
- manual headcount confirmation
- attendance override audit hooks

### 6.9 operation-planning

- operation plan
- checkpoints
- vehicle/group assignment
- guide assignment
- readiness rules

### 6.10 field-operation

- offline-originating operational commands
- checkpoint status updates
- sync acceptance/merge rules
- mobile pending-operation reconciliation

### 6.11 tracking

- tour tracking read model
- tracker state projection
- last known location logic
- selected-student visibility filtering

### 6.12 tracker-device

- tracker registry
- QR assignment/replacement
- device secrets
- assignment history

### 6.13 incident

- incident lifecycle
- severity/escalation
- missing-student workflow
- incident evidence references

### 6.14 media

- upload registration
- moderation status
- media visibility
- review/remove requests
- auto-tag suggestion results

### 6.15 livestream metadata

- livestream session metadata
- host authorization
- recording policy flag
- replay eligibility metadata

### 6.16 notification

- notification preference policy
- delivery queue
- push/email/in-app dispatch state

### 6.17 audit

- immutable audit event stream
- sensitive-access logging
- query/index for admin exploration

### 6.18 policy/configuration

- stale thresholds
- retention rules
- recording policy
- selected-tracker policy
- permission matrix configuration overlay if needed

### 6.19 report/archive

- closed-tour archiving
- retention job orchestration
- summarized reporting views

## 7. Data Model Ownership and Sensitive Data Boundaries

### 7.1 Ownership rules

- `auth/rbac` owns user accounts, roles, role grants, and session metadata.
- `school` owns school and school-role membership.
- `roster/student` owns student roster entities and tour participation links.
- `parent-linking` owns parent-child link assertions and fallback identifier verification state.
- `consent` owns authorization records and snapshots.
- `face-attendance` owns attendance records and enrollment metadata.
- `tracker-device` owns tracker assets and assignment history.
- `tracking` owns derived location state, not the physical device master.
- `incident` owns incident records and escalation state.
- `media` owns media lifecycle and moderation state.
- `livestream metadata` owns session state, not raw video infrastructure.
- `audit` owns immutable activity records.

### 7.2 Sensitive boundary classes

Sensitive classes requiring explicit policy gates:

- CCCD / fallback identifiers
- face images
- face embeddings
- selected-student location
- incident evidence
- media files
- livestream recording metadata
- audit log access

### 7.3 Storage split

- SQL stores structured metadata and policies.
- Object storage stores large binaries only.
- Redis stores ephemeral session/cache/queue data only.
- No sensitive binary should be stored in Redis.

## 8. RBAC Enforcement Strategy

### 8.1 Enforcement layers

1. **API gateway/controller level**
   - Authenticate actor.
   - Enforce coarse role access with Spring Security.

2. **Application service level**
   - Enforce business-scoped permissions such as “parent can only see linked child” or “tour guide can only replace tracker in assigned tour”.

3. **Query filtering layer**
   - Apply row-level scope filters on school, tour, child, or incident.

4. **Serialization layer**
   - Mask fields such as CCCD/date of birth/phone or strip sensitive sub-objects not allowed to the caller.

### 8.2 Strategy details

- Use `@PreAuthorize` or equivalent for coarse role guards.
- Use domain-specific authorization services for contextual checks.
- Never rely on frontend-only hiding for sensitive fields.
- Selected-student location requires both role permission and case-specific authorization state.
- Audit log access must itself generate audit events.

## 9. Offline Sync Architecture for Field Operations

### 9.1 Client-side model

Mobile maintains:

- `active_tour_snapshot`
- `pending_sync_queue`
- `local_operation_log`
- `last_known_tracking_snapshot`

Each offline-capable record contains:

- local UUID
- operation type
- actor ID
- device timestamp
- saved-local timestamp
- sync status
- correlation key

### 9.2 Offline-supported operations

- manual attendance/headcount
- incident draft/report
- tracker replacement request
- checkpoint status update

### 9.3 Backend sync intake

Provide dedicated sync endpoints:

- `POST /mobile-sync/attendance`
- `POST /mobile-sync/incidents`
- `POST /mobile-sync/tracker-replacements`
- `POST /mobile-sync/checkpoints`

The backend:

- accepts idempotency key / local UUID
- validates actor scope
- resolves duplicates
- records authoritative server timestamp
- returns accepted / rejected / requires-review result

### 9.4 Sync priority

1. severity-high incidents
2. tracker replacements
3. attendance/headcount
4. checkpoint status updates

### 9.5 Conflict strategy

- If server already contains a newer authoritative record, mark mobile record `requires_review`.
- Do not silently overwrite attendance overrides or incident updates from another actor.
- Keep local and server timestamps distinct.

## 10. GPS/LBS Telemetry Ingestion and Tracking States

### 10.1 Ingestion path

Recommended path:

1. Device sends telemetry to MQTT broker or HTTPS ingestion adapter.
2. Ingestion adapter validates device identity/secret.
3. Adapter writes normalized telemetry event to backend ingest endpoint or queue.
4. `tracker-device` validates assignment.
5. `tracking` projects telemetry into current tracker state and location read model.

### 10.2 Normalized telemetry event

Fields:

- device_id
- device_timestamp
- received_at
- latitude/longitude or LBS payload
- source_type (`GPS`, `LBS`)
- source_confidence
- battery_level
- signal_level
- movement_status

### 10.3 State engine

Derived states:

- `Active`
- `Stale` (> 5 minutes no valid heartbeat)
- `Offline` (> 15 minutes no valid heartbeat)
- `Low Battery` (< 20%)
- `Replaced`
- `Unassigned`
- `Last Known Location`

### 10.4 Visibility

- Parent sees vehicle/group view by default.
- Selected-student layer only for explicitly authorized cases.
- When state is `Stale` or `Offline`, UI must read from `Last Known Location` projection, not live telemetry.

## 11. Media / Livestream Guardrails

### 11.1 Media

- All uploads enter `Hidden - Pending Review`.
- Media publication requires consent check before visibility flip.
- Auto-tag suggestions never directly grant visibility.
- Review/remove requests create review tasks; they do not auto-remove media.

### 11.2 Livestream

- Treat livestream as metadata-managed integration, not core durable video platform.
- Backend stores:
  - stream session
  - host authorization
  - viewer eligibility policy
  - recording flag
  - retention metadata

### 11.3 MVP limitation

- Single-session-per-tour or per-checkpoint pattern is acceptable.
- Durability, replay library, and production-grade reliability are outside MVP confidence envelope.

## 12. Audit Logging Strategy

### 12.1 What to log

- authentication success/failure
- role/permission changes
- access to sensitive records
- roster import/export
- parent-child link events
- consent changes
- face enrollment and attendance overrides
- tracker assignment/replacement/unassignment
- incident creation/update/resolve
- media upload/approve/remove
- livestream start/stop/policy changes
- policy changes
- audit log viewing/export

### 12.2 Audit design

- Append-only audit records in SQL.
- Separate `audit_event` from domain tables.
- Domain services emit audit events through a standard publisher.
- Sensitive reads must include reason/context when policy requires it.

### 12.3 Query model

Admin UI reads from audit search/index table or materialized view optimized for filters by:

- actor
- role
- resource type
- resource ID
- action
- time range

## 13. API Boundary and Event / Message Flow

### 13.1 External API style

- REST-first for web/mobile.
- SSE or websocket optional only for live dashboard freshness; do not make them architectural dependency for MVP correctness.

### 13.2 Internal async flow

Use outbox-style domain events from backend modules for:

- notification fanout
- media analysis job creation
- tracking state changes
- audit emission
- archive/retention jobs

### 13.3 Event examples

- `booking.confirmed`
- `roster.import.completed`
- `operation_plan.locked`
- `consent.updated`
- `attendance.recorded`
- `attendance.override.recorded`
- `tracker.replacement.requested`
- `tracker.state.changed`
- `incident.reported`
- `incident.escalated`
- `media.uploaded`
- `media.approved`
- `livestream.started`
- `policy.updated`
- `tour.closed`

## 14. Residual Risk Handling

### 14.1 InsightFace license/compliance

- Architecturally isolate 512D processing to `photo-ai-worker`.
- Make the provider/model configurable.
- Keep media suggestion output optional and non-blocking to core flow.

### 14.2 SMS gateway fallback

- Treat SMS provider as configurable adapter.
- Mark self-hosted SMS gateway as demo-limited.
- Do not hardwire application logic to one specific OTP transport.

### 14.3 Livestream durability outside MVP demo

- Treat LiveKit as integration with bounded blast radius.
- If livestream fails, tour operations and attendance continue.
- No core business correctness depends on livestream success.

### 14.4 Recording policy decision

- Recording defaults to disabled in policy/configuration.
- If enabled later, retention and replay access stay inside metadata-driven policy boundaries.

### 14.5 Fallback identifier policy

- Encapsulate child-link verification in `parent-linking`.
- Do not spread CCCD/fallback verification logic into UI-specific code or unrelated modules.
- Keep verifier strategy configurable for future school-specific policy changes.

## 15. NFR Mapping

- **Performance:** modular monolith avoids distributed overhead; on-device 192D attendance preserves checkpoint latency.
- **Security:** RBAC at controller + service + query + serializer layers.
- **Privacy:** sensitive-data ownership and masking enforced per module and API response policy.
- **Reliability:** offline sync design and last-known-location tracking handle field instability.
- **Scalability:** AI worker and telemetry ingestion can scale separately without breaking backend module shape.
- **Operability:** audit search, policy/configuration, and clear deployment boundaries support maintenance.

## 16. MVP vs Post-MVP Technical Boundaries

### MVP

- modular monolith
- single AI worker
- SQL + Redis + object storage
- REST APIs
- demo-limited livestream integration
- basic notification adapters
- bounded offline sync queue

### Post-MVP

- stronger stream durability/replay architecture
- advanced analytics pipeline
- search infrastructure beyond SQL capabilities
- more elaborate moderation workflows
- richer event bus or service decomposition if justified by scale

## 17. Recommended Build Sequence

1. auth/rbac + school + booking/contract
2. roster/student + parent-linking + consent + document
3. operation-planning + tracker-device + tracking
4. face-attendance + field-operation
5. incident + notification + audit
6. media + livestream metadata
7. report/archive + policy/configuration hardening

