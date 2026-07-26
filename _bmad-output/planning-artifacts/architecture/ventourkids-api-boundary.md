# VentourKids API Boundary

## 1. API Style

- REST-first external API for web and mobile.
- JSON request/response.
- Role- and scope-aware responses.
- Optional SSE/websocket for live refresh only; core correctness must not depend on persistent socket availability.

## 2. Client-Facing API Domains

### 2.1 auth/rbac

- `POST /auth/register`
- `POST /auth/login`
- `POST /auth/refresh`
- `POST /auth/logout`
- `GET /me`
- `GET /me/permissions`

### 2.2 school

- `GET /schools/{schoolId}`
- `GET /schools/{schoolId}/members`
- `PATCH /schools/{schoolId}/settings`

### 2.3 booking/contract

- `GET /bookings`
- `POST /bookings`
- `GET /bookings/{bookingId}`
- `POST /bookings/{bookingId}/confirm-school`
- `PATCH /bookings/{bookingId}/commercial-status`
- `POST /bookings/{bookingId}/proposal`

### 2.4 roster/student

- `POST /bookings/{bookingId}/roster-imports`
- `GET /roster-imports/{importId}`
- `POST /roster-imports/{importId}/repair`
- `GET /bookings/{bookingId}/students`
- `GET /students/{studentId}`

### 2.5 parent-linking

- `POST /parent-links/verify`
- `POST /parent-links`
- `GET /parent-links/me`

### 2.6 consent

- `GET /students/{studentId}/consent`
- `PATCH /students/{studentId}/consent`
- `POST /students/{studentId}/consent-evidence`

### 2.7 document

- `POST /documents/upload-init`
- `POST /documents`
- `GET /documents/{documentId}`
- `POST /documents/{documentId}/review`

### 2.8 face-attendance

- `POST /students/{studentId}/face-enrollments`
- `GET /students/{studentId}/face-enrollments`
- `POST /checkpoints/{checkpointId}/attendance-records`
- `POST /checkpoints/{checkpointId}/headcount-confirmations`
- `POST /attendance-records/{attendanceId}/override`

### 2.9 operation-planning

- `POST /bookings/{bookingId}/operation-plans`
- `GET /operation-plans/{planId}`
- `PATCH /operation-plans/{planId}`
- `POST /operation-plans/{planId}/lock`
- `POST /operation-plans/{planId}/readiness-review`

### 2.10 field-operation

- `POST /mobile-sync/attendance`
- `POST /mobile-sync/incidents`
- `POST /mobile-sync/tracker-replacements`
- `POST /mobile-sync/checkpoints`
- `GET /mobile-sync/status`

### 2.11 tracking / tracker-device

- `GET /tours/{tourId}/tracking`
- `GET /students/{studentId}/tracking`
- `POST /trackers`
- `GET /trackers/{trackerId}`
- `POST /tracker-assignments`
- `POST /tracker-replacements`
- `POST /tracker-replacements/{replacementId}/confirm`

### 2.12 incident

- `GET /incidents`
- `POST /incidents`
- `GET /incidents/{incidentId}`
- `POST /incidents/{incidentId}/acknowledge`
- `POST /incidents/{incidentId}/escalate`
- `POST /incidents/{incidentId}/resolve`

### 2.13 media

- `POST /media/upload-init`
- `POST /media`
- `GET /media`
- `POST /media/{mediaId}/approve`
- `POST /media/{mediaId}/hide`
- `POST /media/{mediaId}/remove`
- `POST /media/{mediaId}/review-requests`

### 2.14 livestream metadata

- `POST /livestream-sessions`
- `POST /livestream-sessions/{sessionId}/start`
- `POST /livestream-sessions/{sessionId}/stop`
- `GET /livestream-sessions/{sessionId}`

### 2.15 notification

- `GET /notifications`
- `POST /notification-preferences`

### 2.16 audit

- `GET /audit-events`
- `GET /audit-events/{eventId}`

### 2.17 policy/configuration

- `GET /policies`
- `PATCH /policies/{policyCode}`
- `GET /retention-rules`

### 2.18 report/archive

- `POST /tours/{tourId}/close`
- `GET /tours/{tourId}/archive-summary`

## 3. Internal Event / Message Flow

### 3.1 Command flow examples

- Booking confirmed:
  - REST command -> booking/contract
  - emits `booking.confirmed`
  - notification consumes for downstream alerts
  - audit logs action

- Tracker replacement:
  - mobile sync or direct request -> tracker-device
  - emits `tracker.replacement.requested`
  - Tour Manager review flow updates assignment
  - tracking projection updates state
  - notification informs interested roles

- Media upload:
  - upload init -> object storage
  - media register -> media module
  - emits `media.uploaded`
  - worker job or review queue created
  - media visibility remains hidden until approval

### 3.2 Async consumers

- notification dispatcher
- audit projector
- media AI job creator
- tracking state projector
- archive/retention processor

## 4. Boundary Rules

- No external client talks directly to SQL, Redis, object storage bucket internals, LiveKit internals, or MQTT broker internals.
- GPS/LBS devices use dedicated ingest boundary only.
- AI worker is internal-only and never receives end-user tokens.
- Sensitive access endpoints must route through auth/rbac + domain policy checks.

