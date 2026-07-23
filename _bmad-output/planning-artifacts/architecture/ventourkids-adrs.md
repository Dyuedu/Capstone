# VentourKids ADRs

## ADR-001: Use a modular monolith for the MVP backend

- **Status:** Accepted
- **Decision:** Implement `ventourkid-api` as a Spring Boot modular monolith with explicit domain module boundaries.
- **Why:** Faster capstone delivery, simpler deployment, lower operational burden, easier transactional consistency.
- **Consequences:** Must maintain code-level discipline to avoid module coupling; future extraction remains possible.

## ADR-002: Use Flutter mobile app as the authoritative field client

- **Status:** Accepted
- **Decision:** Keep Flutter mobile app as the primary field and parent client; PWA support remains limited/secondary.
- **Why:** Better control of camera, offline storage, push notifications, and field UX consistency.
- **Consequences:** Browser-only mobile support remains constrained for field-heavy use cases.

## ADR-003: Keep checkpoint attendance AI on-device for 192D matching

- **Status:** Accepted
- **Decision:** Perform checkpoint face attendance with on-device TFLite 192D matching; backend does not run heavy inference in the core checkpoint loop.
- **Why:** Lower latency, reduced network dependence, better offline behavior.
- **Consequences:** Device-side model packaging and local gallery management become important mobile concerns.

## ADR-004: Isolate InsightFace 512D processing into a separate worker

- **Status:** Accepted
- **Decision:** Use `photo-ai-worker` for media-side group photo classification and suggestion flows only.
- **Why:** Heavy processing should not impact operational API latency; licensing/provider can be isolated.
- **Consequences:** Async job orchestration and eventual consistency are required.

## ADR-005: Default tracking layer is vehicle/group, not universal student-level tracking

- **Status:** Accepted
- **Decision:** System architecture optimizes for vehicle/group telemetry as the default location layer.
- **Why:** Matches validated PRD, reduces privacy exposure, and keeps telemetry volume/control manageable.
- **Consequences:** Selected-student tracking must be policy-gated, not normalized as standard UX.

## ADR-006: Implement offline sync as operation-specific queues, not full offline replication

- **Status:** Accepted
- **Decision:** Support offline for only validated field actions with dedicated queue semantics.
- **Why:** Simpler correctness model than generic offline-first replication of all entities.
- **Consequences:** Some screens remain read-only or degraded while offline.

## ADR-007: Enforce RBAC in four layers

- **Status:** Accepted
- **Decision:** Apply authorization at controller, application service, query filtering, and serialization layers.
- **Why:** Sensitive data exposure risk is too high for coarse route-level checks alone.
- **Consequences:** Requires consistent authorization service design and test coverage.

## ADR-008: Model livestream as metadata + policy, not as a core durable media subsystem

- **Status:** Accepted
- **Decision:** Integrate LiveKit as a bounded external service while backend stores only session metadata and policy controls.
- **Why:** Livestream is demo-limited and must not dominate architecture complexity.
- **Consequences:** Replay/durability remain non-goals for MVP and need separate future design.

## ADR-009: Use outbox-style domain events for async side effects

- **Status:** Accepted
- **Decision:** Persist domain changes transactionally and emit async side effects via outbox/event processing.
- **Why:** Avoid dual-write bugs between SQL state and notifications/jobs/audit projections.
- **Consequences:** Requires background processors and idempotent consumers.

## ADR-010: Keep sensitive binaries in object storage, not the relational database

- **Status:** Accepted
- **Decision:** Store media, incident evidence, raw face images, and documents in object storage with SQL metadata references.
- **Why:** Better scaling, lower DB bloat, simpler retention enforcement by file class.
- **Consequences:** Access URLs/tokens must be controlled carefully and audited.

