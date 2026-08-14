# VentourKids Project Delivery Plan From SRS

Source: `02-Requirement/Report3_Software_Requirement_Specification.docx.md`

Last updated: 2026-07-11

## 1. Planning Principles

- Build the project around the complete school-tour lifecycle: discover package, request booking, approve proposal, upload roster, link parents, prepare operation plan, run active tour, close tour, archive data.
- Deliver MVP first, then extend to the full SRS. The MVP must prove one end-to-end active tour before broadening to every dashboard/report.
- Keep safety, authorization, audit logging, and child-data privacy as cross-cutting requirements, not late-stage extras.
- Split Jira work by product capability and implementation layer: BE, WEB, MOB, INFRA, QA, DOC.
- Treat external integrations as replaceable adapters: S3/Cloudinary, CompreFace, TrackAsia, LiveKit, Gemini, Elasticsearch, OAuth, Gmail/notification.

## 2. Product Scope

VentourKids is a Kids' Tour Booking and Monitoring System covering:

- Public website and tour discovery.
- Authentication, profile, role/permission, session, privacy, and account lifecycle.
- School booking, sales proposal, contract, invoice, payment and refund tracking.
- Student roster, parent-child linking, document review, authorization, face enrollment.
- Tour package, operation planning, itinerary, vehicle, guide, group and tracker assignment.
- Field execution through teacher/tour-guide mobile/PWA flows.
- Attendance by face recognition and manual headcount.
- GPS/LBS tracking with last-known-location, selected tracker rules, and offline field sync.
- Incident, missing-student escalation, emergency notifications, evidence, and audit history.
- Media upload, livestream, moderation, observer access, retention, and post-tour history.
- AI assistant with strict backend-controlled context boundary.
- Reporting, export, data retention, anonymization, system configuration, and training material.

## 3. Current Technical Baseline

- Backend: Spring Boot 3, Java 17, JPA, Security, OAuth2 client, Redis, Kafka, S3 SDK, Elasticsearch Java client, LiveKit server SDK, Springdoc OpenAPI.
- Web: React, Vite, MUI, Tailwind, React Query, React Router, LiveKit client, OAuth Google.
- Mobile: Flutter, Riverpod, Dio, GoRouter, secure storage, image/file picker, Google sign-in, LiveKit, MLKit face detection, TFLite face embedding asset.
- Runtime: Docker Compose, Nginx, monitoring folder, GitLab CI, LiveKit config.
- Data/storage/integration targets: PostgreSQL/Supabase-style database, S3-compatible object storage, Elasticsearch, CompreFace/face service, TrackAsia/map provider, Gmail/notification provider.

## 4. MVP Definition

The MVP is complete when the team can demo this flow with realistic data:

1. Admin configures roles, schools, staff accounts, tour packages, transport, destinations, and system policies.
2. School Representative submits a tour request.
3. Sales Staff reviews the request, prepares proposal/quotation, and converts approval into a confirmed booking.
4. School uploads roster; parent links child by identifier/name fallback; school reviews documents and authorization.
5. Tour Operator builds an operation plan with itinerary, groups, vehicles, guides, checklist, attendance list, and trackers.
6. Tour Manager approves the plan and freezes operational data.
7. Teacher/Tour Guide uses mobile/PWA for assigned tour, face/manual attendance, checkpoint update, incident report, and media upload.
8. Parent views authorized child tour status, attendance summary, media/livestream, notifications, and post-tour history.
9. Tour closes only after handover, tracker return, incident finalization, attendance lock, report export, and active monitoring stop.

## 5. Delivery Work Packages

### WP00 - Foundation, Architecture, Environment

SRS coverage: cross-cutting infrastructure, CI/CD, external interfaces, quality attributes.

Deliverables:

- Repository conventions, branch policy, issue naming standard, and release checklist.
- Docker Compose environments for API, web, mobile-facing API, database, Redis, Elasticsearch, LiveKit, Nginx, monitoring.
- Environment variable standard for OAuth, S3, Elasticsearch, LiveKit, CompreFace, Gemini, Gmail, map provider.
- API response/error convention and OpenAPI documentation baseline.
- Database migration strategy, seed/mock data scripts, and backup/restore procedure.
- Logging, health checks, metrics, and smoke-test scripts.

Acceptance criteria:

- Full local stack starts from Docker with documented commands.
- API health, web boot, Elasticsearch, S3-compatible storage, and database connection are verifiable.
- CI runs build/lint/test gates for backend and web; mobile build/lint gate is documented if runner is not available.

### WP01 - Authentication, RBAC, Privacy, Admin Core

SRS epics: Epic 02, Epic 20.

Deliverables:

- Email/password login, Google/Facebook OAuth configuration, refresh token, password reset.
- User profile, account lock/suspend/deactivate/reactivate.
- Role, permission, resource ownership, and managed data scope filter.
- Admin dashboard, account management, session management, role/permission management.
- Audit log writer/query for sensitive operations.
- Account anonymization request and processing boundary.

Acceptance criteria:

- Each protected API checks both role permission and resource ownership where relevant.
- Sensitive identifiers are masked in UI/API after verification.
- Account lock, role change, login/session, anonymization, roster import, parent-child link, document review, authorization change, face enrollment, tracker assignment, location access, incident update, and report export are audit logged.

### WP02 - Public Website, Tour Discovery, Search

SRS epics: Epic 01 plus Search non-screen functions.

Deliverables:

- Homepage, tour package listing, package detail, news/content, contact/advice request entry.
- Search/filter for public tour packages.
- Elasticsearch indexing for searchable package data and authorized internal search.
- Search permission filter for internal entities.

Acceptance criteria:

- Guests can browse and submit inquiry without protected data exposure.
- Common search and listing responses meet the 2-second normal dataset target.
- Internal search never returns unauthorized student, document, incident, or location records.

### WP03 - School Booking, Sales, Proposal, Contract, Payment

SRS epics: Epic 08, Epic 10, Epic 19.

Deliverables:

- School lead, consultation notes, draft tour request, official school tour request.
- Booking capacity validation and booking status workflow.
- Sales activity log, proposal/quotation generation, revision, school review, contract upload/approval.
- Invoice creation, payment record, payment status, refund/adjustment tracking.
- Booking confirmation notifications.

Acceptance criteria:

- Parents cannot directly book seats; official booking is school-led.
- Booking cannot be confirmed outside package capacity unless configured manager exception exists.
- Proposal approval creates official TourBooking and triggers stakeholder notifications.
- Invoice/payment/refund changes follow audit and permission rules.

### WP04 - Roster, Parent Portal, Documents, Authorization

SRS epics: Epic 05, Epic 08, Epic 09.

Deliverables:

- Roster import parser, validation, duplicate detection, student creation, roster-to-tour association.
- Parent child-linking by CCCD/personal ID and approved fallback fields; name/id search powered by Elasticsearch with DB authorization enrichment.
- Parent dashboard, child profile, tour info, tour detail, document upload, authorization status.
- School parent list, student roster, document review, paper authorization import.
- Teacher assigned student list and medical/document readiness view.

Acceptance criteria:

- Parent sees child data only after successful link and authorization.
- Linking attempts are rate-limited and logged.
- School-side reviewers can approve/reject documents with reason; sales cannot view parent documents by default.
- Authorization records store scope, student, tour, evidence source, actor, purpose, confirmation time, invalidation time where applicable.

### WP05 - Tour Package, Operation Planning, Governance

SRS epics: Epic 11, Epic 12.

Deliverables:

- Transport provider, vehicle, driver, destination partner, venue rules, capacity management.
- Tour package creation and destination/activity composition.
- Operation plan builder from confirmed booking.
- Itinerary, checkpoint, bus/group, guide, teacher, tracker and checklist planning.
- Manager review/approval, operation freeze scheduler, override request, approval audit.
- Operation dashboard and live operations monitor baseline.

Acceptance criteria:

- Operation plan cannot be approved without required itinerary, roster, group, vehicle, guide, tracker and checklist readiness.
- Operational data freezes 24 hours before departure or configured threshold.
- Post-freeze changes require authorized override, reason, and audit log.

### WP06 - Face Enrollment and Attendance Management

SRS epics: Epic 14 plus face enrollment functions.

Deliverables:

- Face enrollment session, face sample upload to S3, CompreFace quality check, embedding/template metadata.
- Parent and school/teacher-supported face registration flows.
- Active tour selector for attendance; attendance roster by selected ongoing tour.
- Manual headcount, face attendance, attendance session, detail records, mismatch detector.
- Face result confidence evaluator and manual override/review.
- Attendance summary, close attendance session, attendance lock on tour closure.

Acceptance criteria:

- Face enrollment requires valid face attendance authorization, except explicitly approved school paper authorization.
- Raw face images/templates are not downloadable by normal users.
- Face recognition uncertainty cannot be the sole source of truth for safety decisions.
- Manual headcount records actor, expected count, actual count, checkpoint/session, location where available, and timestamp.

### WP07 - Field Mobile/PWA, Tracking, Offline Operation

SRS epics: Epic 13, Epic 15, Epic 16.

Deliverables:

- Mobile login, notification center, assigned tours, tour detail for teacher/guide, pre-departure checklist.
- Route progress, checkpoint update, boarding/handover, tracker dashboard, vehicle GPS management.
- Telemetry ingestion API with device token authentication.
- GPS/LBS/Last Known source classification, accuracy/confidence, battery/offline detection.
- Tracker assignment, selected tracker authorization filter, emergency tracker replacement and pending verification.
- Offline queue for manual headcount, incident report and tracker replacement; sync conflict detection/resolution.

Acceptance criteria:

- Parent default location visibility is vehicle location for linked child tour; individual child location only with selected tracker authorization.
- Tracker can be assigned to only one active target at a time.
- Offline operations persist locally and sync when network returns.
- Sync conflict does not leave parent-facing monitoring permanently pending.

### WP08 - Incident, Emergency, Notification

SRS epics: Epic 04, Epic 17.

Deliverables:

- Incident creation, severity, involved student(s), location snapshot, evidence upload, status workflow.
- Missing student escalation with context collector.
- Severity timer job, found-student resolution, incident statistics.
- Notification event dispatcher, priority classifier, in-app/push/email/SMS fallback, retry queue, acknowledgement tracker, escalation log.
- Emergency command center web screen.

Acceptance criteria:

- Critical missing student alerts include last checkpoint, latest allowed location, attendance status, assigned guide, bus/group, and escalation history.
- Missing student unresolved timer escalates in the configured 5-10 minute range.
- Critical notification fallback triggers when push is not acknowledged or fails.
- Incident records cannot be deleted by normal users after creation.

### WP09 - Media, Livestream, Observer Monitoring

SRS epics: Epic 06, Epic 07, Epic 18.

Deliverables:

- Media upload from guide/teacher/accompanying parent, moderation status, review request, hide/remove/obscure workflow.
- Media timeline aggregation for authorized tour viewers.
- LiveKit room creation, streamer/viewer token generation, viewer audit, stop livestream.
- Recording metadata and retention job if recording policy is enabled.
- Observer read-only tour progress, incident updates, attendance summary, approved media, livestream view.

Acceptance criteria:

- Livestream starts only for approved activity, assigned actor, and valid media/livestream authorization policy.
- Authorized viewers only: linked parents, school representative, teacher, observer, tour manager, admin according to policy.
- Group media is tour-owned and not automatically deleted by one parent anonymization request.
- Viewer access is audited.

### WP10 - AI Assistant, Reporting, Closure, Data Lifecycle, Training

SRS epics: Epic 03 plus reporting, closure, retention, documentation appendices.

Deliverables:

- Backend-driven Gemini context builder and sensitive context filter.
- AI answer audit logger, source boundary disclaimer, refusal routing to human roles.
- Attendance, incident, tracking, operation reports and PDF/Excel/CSV export.
- Tour closure validation, active monitoring stopper, attendance lock, post-tour access policy.
- Data retention scheduler for documents, media, biometric data, livestream recordings and logs.
- User documentation and offline field operation guide.

Acceptance criteria:

- AI never receives real-time GPS, biometric data, raw face image, health notes, parent documents, incident details, or unauthorized student data.
- Tour cannot close until handover, tracker return, incident finalization, attendance lock and report readiness are satisfied.
- After closure, real-time location and live stream access are disabled.
- Reports containing child data are permission-controlled and audit-logged.

## 6. Suggested Sprint Roadmap

Assumption: 12 implementation sprints. Use 1-week sprints for a capstone/demo timeline or 2-week sprints for production-style delivery.

| Sprint | Main Goal | Key Deliverables | Exit Gate |
| --- | --- | --- | --- |
| S0 | Foundation | Docker, env, CI, architecture, seed data, Jira standards | Stack runs locally and CI gates are visible |
| S1 | Auth/Admin Core | Login, OAuth, profile, RBAC, account/session admin, audit baseline | Protected API/UI works by role |
| S2 | Public/Sales Entry | Public site, tour package search, school lead, consultation, draft request | Guest-to-lead flow works |
| S3 | Booking/Proposal | School request, sales review, proposal revision, contract, booking confirmation | Approved proposal creates booking |
| S4 | Roster/Parent/Auth | Roster import, parent link, docs, authorization, teacher roster view | Parent sees linked child and school can approve docs |
| S5 | Operation Plan | Packages, destinations, transport, itinerary, groups, vehicles, guide assignment, freeze | Approved/frozen operation plan exists |
| S6 | Attendance/Face MVP | S3 face samples, face enrollment, active tour selector, manual/face attendance | Active tour attendance demo works |
| S7 | Mobile Field MVP | Teacher/guide assigned tours, checklist, route progress, boarding, handover, offline queue | Field flow works online and basic offline |
| S8 | Tracking | Telemetry ingest, map, device assignment, battery/offline, last-known, tracker replacement | Location monitoring demo works |
| S9 | Incident/Notification | Incident/evidence, missing student escalation, notification priority/fallback | Critical alert flow works |
| S10 | Media/Livestream/Observer | Media moderation, timeline, LiveKit stream/view, observer read-only mode | Authorized media/livestream demo works |
| S11 | Reports/AI/Closure | Reports/export, AI boundary, tour closure, retention, post-tour history | End-to-end tour can close safely |
| S12 | Hardening/UAT | Security review, performance test, regression, docs/training, handover | UAT sign-off and release candidate |

## 7. Jira Structure Standard

Recommended hierarchy:

- Epic: one SRS epic or one delivery work package when scope is too small.
- Story: user-facing functionality with clear actor value.
- Task: backend, infra, data migration, integration, documentation, test automation, or technical enablement.
- Bug: verified defect or regression.
- Subtask: implementation-layer breakdown only when the parent story is already approved.

Recommended naming:

- Epic: `[VK][EP14] Attendance Management`
- Story: `[VK][EP14][MOB] Perform face attendance for active tour checkpoint`
- Task: `[VK][EP14][BE] Implement attendance session API and mismatch detector`
- Bug: `[VK][EP02][WEB] Fix Google OAuth origin mismatch`

Recommended components:

- Backend
- Web
- Mobile
- Database
- Infra
- Integration
- QA
- Documentation

Recommended labels:

- `srs`
- `mvp`
- `post-mvp`
- `privacy`
- `safety`
- `integration`
- `audit`
- `offline`
- `face-attendance`
- `tracking`
- `livestream`

Recommended Jira workflow:

- Backlog
- Selected for Development
- In Progress
- Code Review
- QA Testing
- UAT
- Done
- Blocked

Required fields per issue:

- Source SRS section or use case IDs.
- Actor/role.
- Scope and out-of-scope.
- Dependencies.
- Acceptance criteria.
- Test evidence requirement.
- Data/privacy impact.

## 8. High-Level Backlog by Epic

### Epic 01 - Public Website and Tour Discovery

- Build public homepage, package list, package detail, news/contact screens.
- Implement tour package search/filter and Elasticsearch index sync.
- Add contact/advice request capture and sales lead handoff.
- Add public content management and SEO-friendly metadata if required.

### Epic 02 - Authentication, Profile and Privacy

- Implement login, OAuth, reset password, refresh token and session handling.
- Implement profile management and account lock/deactivate/reactivate.
- Implement data-erasure/anonymization request flow.
- Add audit logs for sensitive account/security changes.

### Epic 03 - AI Assistant and Answer Boundary

- Implement backend-only AI context builder.
- Implement sensitive context blocker.
- Implement AI audit log and refusal reason tracking.
- Build AI UI for allowed static/policy/tour context only.

### Epic 04 - Notification Management

- Implement notification list, read/unread, priority, templates and policy rules.
- Implement event dispatcher, retry queue, acknowledgement tracker and fallback channel.
- Integrate push/email/SMS provider according to configured policy.

### Epic 05 - Parent Portal, Child Linking and Authorization

- Implement parent dashboard, child search/link, child profile and tour info.
- Implement document upload, authorization scope view, invalidation handling.
- Implement parent face registration support with S3 image storage.
- Implement post-tour history and retention-limited access.

### Epic 06 - Accompanying Parent Media and Livestream

- Implement accompanying parent media upload.
- Implement livestream start permission for approved activities if policy allows.
- Enforce visibility and authorization rules.

### Epic 07 - Observer Read-only Tour Monitoring

- Implement observer role and read-only scope.
- Implement tour progress, incident update, livestream, media and attendance summary views.

### Epic 08 - School Booking, Roster and Feedback

- Implement official school tour request flow.
- Implement roster upload/validation and teacher account request.
- Implement operation plan review and final student count confirmation.
- Implement feedback after tour.

### Epic 09 - Teacher Supervision

- Implement teacher assigned roster, medical info visibility and document readiness.
- Implement teacher face enrollment support and attendance view.
- Implement teacher tracking, livestream and media upload scope.

### Epic 10 - Sales, Proposal and Contract Management

- Implement sales activity, assigned booking, quotation/proposal and follow-up.
- Implement contract upload/approval tracking.
- Implement sales performance dashboard.

### Epic 11 - Tour Management and Operation Governance

- Implement transport provider and destination partner management.
- Implement assignment of tour operator and operation approval.
- Implement live dashboard, incident escalation and operation report review.

### Epic 12 - Operation Planning and Tour Package Management

- Implement operation plan, itinerary, vehicle, guide, tracker and attendance list planning.
- Implement plan review, dashboard, package management and plan lock/freeze.

### Epic 13 - Field Tour Guide Operations

- Implement assigned tour, manual attendance, incident report, checkpoint update.
- Implement tracker replacement and attendance confirmation flows.

### Epic 14 - Attendance Management

- Implement attendance session and detail records.
- Implement face attendance, manual override, review result and close session.
- Implement attendance summary and lock after closure.

### Epic 15 - GPS/LBS Tracker Management and Location Monitoring

- Implement tracker registration, pairing, telemetry ingestion and status monitoring.
- Implement battery/signal, last-known location, deactivate/retire.
- Implement selected tracker authorization and replacement review.

### Epic 16 - Offline Field Operation

- Implement local mobile queue for field actions.
- Implement backend sync, conflict detection and conflict resolution.

### Epic 17 - Incident and Emergency Management

- Implement incident creation, evidence, acknowledgement, escalation, resolution.
- Implement missing student escalation and severity timer.
- Implement statistics and emergency command center.

### Epic 18 - Media Moderation and Livestream Management

- Implement media review, approve/reject, delete/hide policy.
- Implement LiveKit stream stop, recording retention and playback.

### Epic 19 - Invoice, Payment and Refund Management

- Implement invoice, payment record, payment status and refund/adjustment tracking.
- Enforce payment permissions and audit logs.

### Epic 20 - Admin, Security and System Policy Management

- Implement admin dashboard, role/permission, audit logs and system policies.
- Implement system health, integration health, maintenance mode and retention settings.

## 9. Dependency Order

1. WP00 must happen first because every team needs stable Docker, env, CI, API conventions and seed data.
2. WP01 must precede protected modules because RBAC, ownership and audit are required by most SRS rules.
3. WP02 and WP03 can start once auth basics exist; public browsing is low dependency, booking depends on sales/school roles.
4. WP04 depends on booking/roster domain, and unlocks parent, teacher and face workflows.
5. WP05 depends on confirmed booking and roster.
6. WP06 depends on roster, authorization, S3 storage and face service adapter.
7. WP07 depends on approved operation plan, assigned guides/teachers and mobile auth.
8. WP08 depends on attendance/tracking context for strong emergency workflows.
9. WP09 depends on operation plan, authorization and notification policy.
10. WP10 depends on accumulated operational data and should be completed before UAT.

## 10. Testing Plan

Backend:

- Unit tests for services: auth, RBAC, ownership, booking workflow, roster parser, parent linking, authorization, attendance, tracking, incident, notification, closure.
- Integration tests for APIs with database and security context.
- Contract tests or adapter tests for S3, Elasticsearch, LiveKit, CompreFace, Gemini and notification providers.

Web:

- Component tests for forms, tables, permission gates and dashboards.
- E2E smoke tests for admin, sales, school, tour manager and face-ops flows.
- Responsive checks for key dashboards.

Mobile:

- Widget tests for parent, teacher and tour-guide flows.
- Offline queue and sync-conflict tests.
- Device permission and camera/media path tests.

Security/privacy:

- Role matrix regression test.
- IDOR tests for child, document, face, location, incident and report endpoints.
- Audit-log verification for every sensitive action.
- File type/size and signed URL access tests.

Performance/reliability:

- Common page/search response under 2 seconds for normal demo dataset.
- Telemetry ingestion demo load target: at least 500 simulated telemetry events/minute.
- Notification retry/fallback and missing-student timer tests.

UAT:

- One complete tour from request to closure.
- One privacy-sensitive scenario: authorization invalidation before tour and during active tour.
- One emergency scenario: headcount mismatch to missing-student resolution.
- One offline scenario: guide records action offline, syncs, and manager resolves conflict.

## 11. Definition of Done

An issue is Done only when:

- Code is merged and built successfully.
- Required API/UI/mobile behavior is implemented.
- Acceptance criteria are testable and verified.
- Role/permission checks are implemented.
- Sensitive data handling is masked, encrypted or access-controlled where applicable.
- Audit logging exists for sensitive actions.
- Relevant tests pass or the test gap is explicitly logged.
- Docker/local run is not broken.
- Documentation or screenshots are attached when the feature changes user workflow.

## 12. Risks and Mitigation

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Scope is too broad for timeline | High | Deliver MVP lifecycle first; mark advanced reports, analytics, payments, livestream recording and full AI as post-MVP if needed |
| Child data/privacy leakage | High | Enforce backend ownership filters, IDOR tests, audit logs and signed URLs from the first sprint |
| Face recognition reliability | High | Keep manual confirmation as authoritative fallback; store confidence and review state |
| Offline sync conflicts | Medium/High | Limit offline MVP to headcount, incident and tracker replacement; define manager review path |
| Live stream scalability | Medium | Use LiveKit SFU; demo with limited concurrency, document 300-500 viewer target as assumption |
| Tracking accuracy expectations | Medium | UI must show GPS/LBS/Last Known source, timestamp and accuracy/confidence |
| External service instability | Medium | Adapter interfaces, health checks, mock/demo providers and graceful degradation |
| Operation freeze complexity | Medium | Centralize freeze validator and override service; audit every post-freeze change |
| Jira/task inconsistency | Medium | Use naming, component, label and DoD standard in this plan |

## 13. Immediate Next Actions

1. Review this plan with the team and confirm sprint length.
2. Convert WP00-WP10 into Jira Epics or keep existing SRS epics and create stories under each.
3. Mark MVP issues with `mvp` and all full-scope follow-up items with `post-mvp`.
4. Assign owners by stack: Backend, Web, Mobile, QA, Infra, Documentation.
5. Estimate only the next 2 sprints in detail; keep later sprints as refined backlog until dependencies settle.
6. Keep `SCRUM-29` as the planning dashboard and link every created implementation issue back to this source plan.
