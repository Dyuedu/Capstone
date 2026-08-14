# KTBMS-FACE-IMP-001 - Face Vector Database Changes

> **✅ Đối chiếu code (2026-07-29):** face matching chạy trên **pgvector** — bảng `face_embedding` (embedding InsightFace **512-dim** `buffalo_l`, cosine `<=>`) + `face_attendance_match_log`; truy vấn qua `FaceVectorService`/`JdbcTemplate`. Enrollment/attendance/search qua `FaceVectorController` (`/api/v1/face`). Xem kiến trúc chung `KTBMS-FACE-MEDIA-SHARED-CORE` (đã đối chiếu). `ddl-auto: none`.

> Superseded implementation note (2026-07-15): do not create the separate
> `face_vector` media/enrollment schema from this draft. Current storage uses
> `booking_roster_students`, `face_embedding.roster_student_id`, `tour_media`,
> `media_face_matches`, and the existing `elasticsearch_sync_outbox` as
> normalized in `V38`.
> Shared core reference: `KTBMS-FACE-MEDIA-SHARED-CORE.md`.

## Current Implementation Mapping

This file is kept as historical design context. New implementation work should
use the current shared face core instead of creating the DDL below.

| Logical concept | Current physical storage |
| --- | --- |
| Face Profile | `booking_roster_students` profile/enrollment fields |
| Face Embedding | `face_embedding.roster_student_id -> booking_roster_students.id` |
| Face Attendance | `attendance_records`, `face_attendance_match_log` |
| Trip Media | `tour_media`, `document_metadata`, `media_audit_events` |
| Media student match | `media_face_matches` |
| Search sync | existing public `elasticsearch_sync_outbox` |

Do not create `face_vector.student_face_profile`, `face_vector.face_sample`,
`face_vector.media_asset_ai`, `face_vector.media_face_detection`,
`face_vector.media_student_match`, or `face_vector.elasticsearch_sync_outbox`
for the current flow.

## 1. Purpose

This document defines the database changes required to support face enrollment,
face-assisted attendance, and student photo search in VentourKids - Kids' Tour
Booking and Monitoring System (KTBMS).

The design is derived from:

- `02-Requirement/Report3_Software_Requirement_Specification.docx.md`
- `02-Requirement/business_rule.md`
- `02-Requirement/traceability_matrix.md`

The database implementation must satisfy these core SRS constraints:

- Parents can view face authorization and enrollment status, but cannot record
  or invalidate school-managed authorization in the MVP.
- Face enrollment and face attendance require valid school-confirmed face
  attendance authorization.
- Face recognition produces attendance suggestions with confidence scores. It
  is not the only source of truth for child safety.
- Teacher or Tour Guide must review uncertain recognition results and may use
  manual override with reason and audit log.
- Raw face images and biometric templates are sensitive data and must not be
  downloadable by normal users.
- Uploaded media must pass authorization and moderation before Parent or
  Observer visibility.
- Biometric data, face images, child identity data, media visibility changes,
  and attendance overrides must be permission-controlled, encrypted where
  applicable, retention-managed, and audit-logged.

## 2. Requirement Traceability

| Area | SRS / BR references | Database impact |
| --- | --- | --- |
| Parent views face authorization | UC-PAR-05, BR-24, BR-25, BR-93, BR-95 | Read-only query from business `AuthorizationRecord` and face profile state |
| Parent views face enrollment status | UC-PAR-12, BR-25, BR-29, BR-62 | Store enrollment status without exposing raw images/vectors |
| Teacher registers student face data | UC-TEA-03, BR-25, BR-26, BR-27, BR-28, BR-29, BR-61, BR-62 | Enrollment session, sample metadata, quality result, vector record |
| Capture face attendance | UC-ATT-02, BR-24, BR-25, BR-27, BR-28, BR-29, BR-30, BR-31, BR-61, BR-62 | Attendance capture, candidate matches, confidence, failure reasons |
| Review face attendance results | UC-ATT-03, BR-30, BR-31, BR-33, BR-65 | Review decision, reviewer identity, audit event |
| Manual attendance override | UC-ATT-04, BR-41, BR-65 | Override reason, actor, checkpoint/session, timestamp |
| Close attendance session | UC-ATT-05, BR-42, BR-105 | Finalized attendance status linked to checkpoint session |
| Media moderation and search | UC-MED-01, UC-MED-02, UC-MED-03, BR-26, BR-58, BR-61, BR-68, BR-71, BR-90, BR-91 | Media asset, detected face, student match, moderation state, search index outbox |
| Retention and privacy | UC-ADM-06, BR-68, BR-70, BR-72, SRS 5.2 | Retention policy fields, deletion/anonymization job tracking |

## 3. Legacy Architecture Decision (Superseded)

The section below describes the original isolated `face_vector` schema proposal.
It is not the current implementation plan.

### 3.1 Storage split

Face and AI-related records are isolated in a dedicated PostgreSQL schema:

```text
Business database
|-- auth
|-- roster
|-- operation
|-- attendance
|-- media
|-- audit
`-- face_vector
```

The `face_vector` schema stores only AI/recognition metadata and embeddings.
It references business entities by UUID, but it does not replace the business
source of truth for students, tours, authorizations, attendance sessions, or
audit logs.

### 3.2 Technology responsibilities

| Component | Responsibility |
| --- | --- |
| PostgreSQL + pgvector | Store face embeddings and run nearest-neighbor vector similarity search |
| Object storage: Cloudinary or S3 | Store original face samples, attendance captures, face crops, and media files |
| AI service: CompreFace or InsightFace adapter | Detect face, check quality, generate embedding, return match confidence |
| Kafka | Publish asynchronous processing, notification, audit, and search-index events |
| Elasticsearch | Keyword and filter search for approved media by student, tour, checkpoint, class |
| Redis | Short-lived processing locks, idempotency keys, and optional cache |

SRS mentions CompreFace as the external face service. This implementation keeps
the database engine-neutral: CompreFace, InsightFace, or a future model can be
registered in `face_vector.face_model` as long as the service returns quality
results, embeddings, match candidates, and confidence scores required by SRS.

## 4. Data Ownership Boundaries

The following records remain in the business schemas:

| Business concept | Source of truth | Notes |
| --- | --- | --- |
| Student roster | `roster.student` or equivalent | School-managed; not deleted by parent unlink alone |
| Authorization status | `authorization_record` or equivalent | Scope-based: `FACE_ATTENDANCE`, `MEDIA_SHARING`, `LIVE_STREAM`, etc. |
| Tour and checkpoint | `operation.tour_instance`, `operation.checkpoint` or equivalent | Attendance must be tied to approved operation plan context |
| Official attendance | `attendance.attendance_session`, `attendance.attendance_record` or equivalent | Final attendance after review/override |
| Audit log | `audit.audit_log` or equivalent | Immutable sensitive-action audit |
| Uploaded business media | `media.media_asset` if already present | `face_vector.media_asset_ai` may mirror AI processing state only |

The `face_vector` schema owns:

- Face model metadata.
- Face profile state for recognition.
- Enrollment session and sample metadata.
- Embeddings and vector indexes.
- Face attendance recognition captures and match candidates.
- Media face detection and student match metadata.
- Outbox records for Kafka and Elasticsearch synchronization.
- Retention/anonymization job state for biometric records.

## 5. Database Extension and Schema

```sql
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE SCHEMA IF NOT EXISTS face_vector;
```

Recommended UUID generation:

```sql
-- Use gen_random_uuid() from pgcrypto for primary keys.
```

## 6. Shared Status Values

Use database `CHECK` constraints or application enums for these values.

```text
authorization_scope:
  FACE_ATTENDANCE
  MEDIA_SHARING
  LIVE_STREAM
  SELECTED_TRACKER
  PAPER_AUTHORIZATION_EVIDENCE

face_profile_status:
  NOT_ENROLLED
  ENROLLING
  ACTIVE
  SUSPENDED
  RETENTION_PENDING
  DELETED

face_sample_status:
  PENDING_QUALITY_CHECK
  ACCEPTED
  REJECTED
  DELETED

attendance_match_status:
  SUGGESTED
  CONFIRMED
  UNCERTAIN
  REJECTED
  MANUAL_OVERRIDE

media_processing_status:
  UPLOADED
  FACE_DETECTION_PENDING
  FACE_DETECTED
  MATCHED
  NEEDS_REVIEW
  INDEXED
  FAILED
  REMOVED

outbox_status:
  PENDING
  PUBLISHED
  FAILED
  DEAD_LETTER
```

## 7. Table Design

### 7.1 `face_vector.face_model`

Stores AI model metadata and allows model migration without rewriting student
profiles.

```sql
CREATE TABLE face_vector.face_model (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    provider VARCHAR(50) NOT NULL,               -- COMPFACE, INSIGHTFACE, ONNX, etc.
    model_name VARCHAR(120) NOT NULL,
    model_version VARCHAR(80) NOT NULL,
    embedding_dimension INTEGER NOT NULL CHECK (embedding_dimension > 0),
    distance_metric VARCHAR(30) NOT NULL CHECK (distance_metric IN ('COSINE', 'L2', 'INNER_PRODUCT')),
    is_active BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    retired_at TIMESTAMPTZ NULL,
    UNIQUE (provider, model_name, model_version)
);
```

### 7.2 `face_vector.student_face_profile`

One record per student per recognition profile. This table does not store the
embedding vector itself.

```sql
CREATE TABLE face_vector.student_face_profile (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id UUID NOT NULL,
    school_id UUID NOT NULL,
    active_model_id UUID NULL REFERENCES face_vector.face_model(id),
    status VARCHAR(30) NOT NULL DEFAULT 'NOT_ENROLLED',
    enrollment_sample_count INTEGER NOT NULL DEFAULT 0,
    last_enrolled_at TIMESTAMPTZ NULL,
    last_used_for_attendance_at TIMESTAMPTZ NULL,
    authorization_scope VARCHAR(40) NOT NULL DEFAULT 'FACE_ATTENDANCE',
    authorization_record_id UUID NULL,
    authorization_checked_at TIMESTAMPTZ NULL,
    retention_until TIMESTAMPTZ NULL,
    deleted_at TIMESTAMPTZ NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_student_face_profile UNIQUE (student_id),
    CONSTRAINT ck_student_face_profile_status CHECK (
        status IN ('NOT_ENROLLED', 'ENROLLING', 'ACTIVE', 'SUSPENDED', 'RETENTION_PENDING', 'DELETED')
    )
);
```

Implementation rule:

- Before changing `status` to `ENROLLING` or `ACTIVE`, the service must verify
  an active school-confirmed `FACE_ATTENDANCE` authorization record.
- If authorization is invalidated, new processing must stop. Existing data moves
  to `SUSPENDED`, `RETENTION_PENDING`, or `DELETED` depending on retention policy.

### 7.3 `face_vector.face_enrollment_session`

Stores controlled enrollment attempts performed by authorized Teacher or Tour
staff.

```sql
CREATE TABLE face_vector.face_enrollment_session (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    profile_id UUID NOT NULL REFERENCES face_vector.student_face_profile(id),
    student_id UUID NOT NULL,
    tour_id UUID NULL,
    class_group_id UUID NULL,
    captured_by_user_id UUID NOT NULL,
    authorization_record_id UUID NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'OPEN',
    started_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    completed_at TIMESTAMPTZ NULL,
    rejected_reason TEXT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT ck_face_enrollment_session_status CHECK (
        status IN ('OPEN', 'COMPLETED', 'REJECTED', 'CANCELLED')
    )
);
```

SRS alignment:

- Only assigned Teacher or authorized tour staff may create a session.
- Session must point to a valid authorization record.
- Enrollment access must be audit-logged.

### 7.4 `face_vector.face_sample`

Stores metadata for enrollment images. The image binary is stored in Cloudinary
or S3, not in PostgreSQL.

```sql
CREATE TABLE face_vector.face_sample (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    enrollment_session_id UUID NOT NULL REFERENCES face_vector.face_enrollment_session(id),
    profile_id UUID NOT NULL REFERENCES face_vector.student_face_profile(id),
    student_id UUID NOT NULL,
    storage_url TEXT NOT NULL,
    storage_provider VARCHAR(40) NOT NULL,
    object_key TEXT NOT NULL,
    pose VARCHAR(30) NULL,                       -- FRONT, LEFT, RIGHT, UP, DOWN, UNKNOWN
    width INTEGER NULL,
    height INTEGER NULL,
    blur_score NUMERIC(8,4) NULL,
    brightness_score NUMERIC(8,4) NULL,
    face_confidence NUMERIC(8,6) NULL,
    quality_score NUMERIC(8,4) NULL,
    quality_status VARCHAR(30) NOT NULL DEFAULT 'PENDING_QUALITY_CHECK',
    rejection_reason TEXT NULL,
    captured_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    deleted_at TIMESTAMPTZ NULL,
    CONSTRAINT ck_face_sample_quality_status CHECK (
        quality_status IN ('PENDING_QUALITY_CHECK', 'ACCEPTED', 'REJECTED', 'DELETED')
    )
);
```

Rules:

- Low-quality samples must be rejected with a specific reason.
- Normal users must never receive direct download permission for raw face images.
- Signed URLs must be short-lived and role-scoped.

### 7.5 `face_vector.face_embedding`

Stores vector embeddings generated from accepted samples.

```sql
CREATE TABLE face_vector.face_embedding (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    profile_id UUID NOT NULL REFERENCES face_vector.student_face_profile(id),
    student_id UUID NOT NULL,
    sample_id UUID NULL REFERENCES face_vector.face_sample(id),
    model_id UUID NOT NULL REFERENCES face_vector.face_model(id),
    embedding VECTOR(512) NOT NULL,
    embedding_hash CHAR(64) NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    retired_at TIMESTAMPTZ NULL,
    deleted_at TIMESTAMPTZ NULL
);
```

If the selected model does not use 512 dimensions, create a model-specific table
or migration. pgvector requires a fixed vector dimension per column, so do not
mix dimensions in one vector column.

Recommended indexes:

```sql
CREATE INDEX idx_face_embedding_student
    ON face_vector.face_embedding(student_id)
    WHERE deleted_at IS NULL;

CREATE INDEX idx_face_embedding_profile_active
    ON face_vector.face_embedding(profile_id, is_active)
    WHERE deleted_at IS NULL;

CREATE INDEX idx_face_embedding_vector_cosine
    ON face_vector.face_embedding
    USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);
```

Vector search example:

```sql
SELECT
    fe.student_id,
    fe.profile_id,
    1 - (fe.embedding <=> :query_embedding) AS similarity
FROM face_vector.face_embedding fe
JOIN face_vector.student_face_profile fp ON fp.id = fe.profile_id
WHERE fe.is_active = TRUE
  AND fe.deleted_at IS NULL
  AND fp.status = 'ACTIVE'
  AND fp.school_id = :school_id
ORDER BY fe.embedding <=> :query_embedding
LIMIT :top_k;
```

## 8. Attendance Recognition Tables

### 8.1 `face_vector.face_attendance_capture`

Stores one captured image or frame submitted during checkpoint attendance.

```sql
CREATE TABLE face_vector.face_attendance_capture (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    attendance_session_id UUID NOT NULL,
    tour_id UUID NOT NULL,
    checkpoint_id UUID NOT NULL,
    group_id UUID NULL,
    captured_by_user_id UUID NOT NULL,
    storage_url TEXT NULL,
    storage_provider VARCHAR(40) NULL,
    object_key TEXT NULL,
    model_id UUID NULL REFERENCES face_vector.face_model(id),
    detection_count INTEGER NOT NULL DEFAULT 0,
    processing_status VARCHAR(30) NOT NULL DEFAULT 'PENDING',
    processing_error TEXT NULL,
    captured_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    processed_at TIMESTAMPTZ NULL,
    CONSTRAINT ck_face_attendance_capture_status CHECK (
        processing_status IN ('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED', 'DELETED')
    )
);
```

### 8.2 `face_vector.face_attendance_match`

Stores recognition candidates and final reviewer decisions. This table supports
the SRS requirement that face recognition is only a suggestion until reviewed.

```sql
CREATE TABLE face_vector.face_attendance_match (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    capture_id UUID NOT NULL REFERENCES face_vector.face_attendance_capture(id),
    attendance_session_id UUID NOT NULL,
    tour_id UUID NOT NULL,
    checkpoint_id UUID NOT NULL,
    detected_face_index INTEGER NOT NULL DEFAULT 0,
    candidate_student_id UUID NULL,
    candidate_profile_id UUID NULL REFERENCES face_vector.student_face_profile(id),
    similarity NUMERIC(8,6) NULL,
    confidence NUMERIC(8,6) NULL,
    rank_no INTEGER NULL,
    match_status VARCHAR(30) NOT NULL DEFAULT 'SUGGESTED',
    review_decision VARCHAR(30) NULL,
    review_reason TEXT NULL,
    reviewed_by_user_id UUID NULL,
    reviewed_at TIMESTAMPTZ NULL,
    official_attendance_record_id UUID NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT ck_face_attendance_match_status CHECK (
        match_status IN ('SUGGESTED', 'CONFIRMED', 'UNCERTAIN', 'REJECTED', 'MANUAL_OVERRIDE')
    )
);
```

Indexes:

```sql
CREATE INDEX idx_face_attendance_match_session
    ON face_vector.face_attendance_match(attendance_session_id, match_status);

CREATE INDEX idx_face_attendance_match_student
    ON face_vector.face_attendance_match(candidate_student_id, tour_id, checkpoint_id);
```

## 9. Media Face Detection and Student Photo Search

The SRS defines a media timeline and approved media visibility. This extension
adds AI-assisted tagging so authorized users can filter approved media by
student while preserving moderation and authorization boundaries.

### 9.1 `face_vector.media_asset_ai`

Mirrors the AI processing state for uploaded media. The actual media business
record may remain in the existing media schema.

```sql
CREATE TABLE face_vector.media_asset_ai (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    media_asset_id UUID NOT NULL UNIQUE,
    tour_id UUID NOT NULL,
    school_id UUID NOT NULL,
    checkpoint_id UUID NULL,
    uploaded_by_user_id UUID NOT NULL,
    media_type VARCHAR(20) NOT NULL CHECK (media_type IN ('IMAGE', 'VIDEO')),
    storage_url TEXT NOT NULL,
    thumbnail_url TEXT NULL,
    moderation_status VARCHAR(30) NOT NULL,
    processing_status VARCHAR(40) NOT NULL DEFAULT 'UPLOADED',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    deleted_at TIMESTAMPTZ NULL,
    CONSTRAINT ck_media_asset_ai_processing_status CHECK (
        processing_status IN (
            'UPLOADED',
            'FACE_DETECTION_PENDING',
            'FACE_DETECTED',
            'MATCHED',
            'NEEDS_REVIEW',
            'INDEXED',
            'FAILED',
            'REMOVED'
        )
    )
);
```

### 9.2 `face_vector.media_face_detection`

Stores detected face metadata per uploaded media item.

```sql
CREATE TABLE face_vector.media_face_detection (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    media_ai_id UUID NOT NULL REFERENCES face_vector.media_asset_ai(id),
    media_asset_id UUID NOT NULL,
    face_index INTEGER NOT NULL,
    crop_storage_url TEXT NULL,
    crop_object_key TEXT NULL,
    bounding_box JSONB NOT NULL,                 -- x, y, width, height
    detection_confidence NUMERIC(8,6) NULL,
    model_id UUID NULL REFERENCES face_vector.face_model(id),
    embedding VECTOR(512) NULL,
    processing_status VARCHAR(30) NOT NULL DEFAULT 'PENDING',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    deleted_at TIMESTAMPTZ NULL,
    CONSTRAINT ck_media_face_detection_status CHECK (
        processing_status IN ('PENDING', 'COMPLETED', 'FAILED', 'DELETED')
    )
);
```

### 9.3 `face_vector.media_student_match`

Maps detected faces to students. Low-confidence matches require moderator
review before being used in parent-facing student photo search.

```sql
CREATE TABLE face_vector.media_student_match (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    media_ai_id UUID NOT NULL REFERENCES face_vector.media_asset_ai(id),
    media_asset_id UUID NOT NULL,
    face_detection_id UUID NOT NULL REFERENCES face_vector.media_face_detection(id),
    student_id UUID NULL,
    profile_id UUID NULL REFERENCES face_vector.student_face_profile(id),
    similarity NUMERIC(8,6) NULL,
    confidence NUMERIC(8,6) NULL,
    match_status VARCHAR(30) NOT NULL DEFAULT 'SUGGESTED',
    visibility_allowed BOOLEAN NOT NULL DEFAULT FALSE,
    reviewed_by_user_id UUID NULL,
    reviewed_at TIMESTAMPTZ NULL,
    review_reason TEXT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    deleted_at TIMESTAMPTZ NULL,
    CONSTRAINT ck_media_student_match_status CHECK (
        match_status IN ('SUGGESTED', 'CONFIRMED', 'UNCERTAIN', 'REJECTED', 'REMOVED')
    )
);
```

Indexes:

```sql
CREATE INDEX idx_media_student_match_student
    ON face_vector.media_student_match(student_id, match_status, visibility_allowed)
    WHERE deleted_at IS NULL;

CREATE INDEX idx_media_student_match_media
    ON face_vector.media_student_match(media_asset_id)
    WHERE deleted_at IS NULL;

CREATE INDEX idx_media_asset_ai_tour_status
    ON face_vector.media_asset_ai(tour_id, moderation_status, processing_status)
    WHERE deleted_at IS NULL;
```

## 10. Outbox for Kafka and Elasticsearch Sync

Use the outbox pattern so database changes and async events are durable.

```sql
CREATE TABLE face_vector.face_outbox_event (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    aggregate_type VARCHAR(80) NOT NULL,
    aggregate_id UUID NOT NULL,
    event_type VARCHAR(120) NOT NULL,
    payload JSONB NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'PENDING',
    retry_count INTEGER NOT NULL DEFAULT 0,
    next_retry_at TIMESTAMPTZ NULL,
    published_at TIMESTAMPTZ NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_error TEXT NULL,
    CONSTRAINT ck_face_outbox_event_status CHECK (
        status IN ('PENDING', 'PUBLISHED', 'FAILED', 'DEAD_LETTER')
    )
);

CREATE INDEX idx_face_outbox_pending
    ON face_vector.face_outbox_event(status, next_retry_at, created_at);
```

Recommended event types:

```text
face.enrollment.completed
face.enrollment.rejected
face.authorization.invalidated
attendance.face.capture.created
attendance.face.match.completed
attendance.face.reviewed
media.ai.processing.requested
media.face.detected
media.student.match.reviewed
media.search.index.requested
media.search.remove.requested
biometric.retention.delete.requested
audit.sensitive_action.logged
```

## 11. Elasticsearch Index

Elasticsearch must not store vectors or raw biometric data. It stores only
searchable, authorized metadata for approved and visible media.

Index name:

```text
student_media_search
```

Suggested document:

```json
{
  "mediaAssetId": "uuid",
  "tourId": "uuid",
  "schoolId": "uuid",
  "checkpointId": "uuid",
  "studentIds": ["uuid"],
  "studentNames": ["Nguyen Van A"],
  "studentCodes": ["S001"],
  "className": "5A",
  "mediaType": "IMAGE",
  "thumbnailUrl": "https://...",
  "approvedUrl": "https://...",
  "moderationStatus": "APPROVED",
  "capturedAt": "2026-06-01T08:30:00Z",
  "confidenceMin": 0.84,
  "visibilityScope": "AUTHORIZED_PARENT"
}
```

Search flow:

```text
Parent / authorized role searches by student name
-> API checks actor role and linked child / assignment / tour scope
-> Elasticsearch filters approved media metadata
-> API rechecks media visibility and authorization against database
-> Gallery returns approved URLs or thumbnails only
```

Important rule: Elasticsearch result is a candidate list. The backend must
perform authorization and visibility checks before returning URLs.

## 12. Main Processing Flows

### 12.1 Face enrollment

```text
Teacher opens assigned student
-> Backend verifies assignment and FACE_ATTENDANCE authorization
-> Create face_enrollment_session
-> Upload face sample to Cloudinary/S3
-> Store face_sample metadata
-> AI service checks face detection and image quality
-> If accepted, generate embedding
-> Store face_embedding in pgvector
-> Update student_face_profile to ACTIVE when enough accepted samples exist
-> Write audit log and outbox event
```

### 12.2 Face attendance

```text
Teacher / Tour Guide starts checkpoint attendance
-> Backend verifies active tour, approved checkpoint, assignment, and policy
-> Capture image/frame and store in object storage if needed
-> Create face_attendance_capture
-> AI service detects faces and creates embeddings
-> pgvector searches active profiles in same school/tour scope
-> Store candidate rows in face_attendance_match
-> UI shows suggested, uncertain, and unmatched students
-> Teacher / Tour Guide confirms, rejects, or manually overrides
-> Official attendance table is updated
-> Audit and notification events are published
```

### 12.3 Media upload and student photo search

```text
Teacher / Tour Guide / Accompanying Parent uploads media
-> Store original media in Cloudinary/S3
-> Existing media workflow creates pending moderation record
-> face_vector.media_asset_ai mirrors AI processing state
-> AI detects faces and generates embeddings
-> pgvector matches detected faces to active profiles
-> Store media_student_match as SUGGESTED or UNCERTAIN
-> Moderator approves/rejects media and match where needed
-> Outbox publishes media.search.index.requested
-> Kafka consumer indexes authorized metadata in Elasticsearch
-> Authorized user searches approved media by student
```

## 13. Security, Privacy, and Retention

### 13.1 Access control

The API layer must enforce:

- Parent can read only linked child status and approved media within permitted
  tour/retention scope.
- Teacher can enroll or view face status only for assigned class/group/tour.
- Tour Guide can run attendance only for assigned active tour context.
- Tour Operator, Tour Manager, and Admin access follows system policy.
- Raw face samples, face crops, and embeddings are never directly downloadable
  by normal users.

### 13.2 Audit requirements

Create immutable audit records for:

- Authorization status access or invalidation.
- Face enrollment session start/completion/rejection.
- Face sample rejection due to quality.
- Face attendance capture and recognition result.
- Attendance result review and manual override.
- Media match review, approval, hiding, removal, or obscuring.
- Retention deletion or anonymization.
- Unauthorized access attempts.

### 13.3 Retention processing

Add job tracking for biometric deletion or anonymization.

```sql
CREATE TABLE face_vector.biometric_retention_job (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id UUID NOT NULL,
    profile_id UUID NULL REFERENCES face_vector.student_face_profile(id),
    job_type VARCHAR(40) NOT NULL,
    reason VARCHAR(80) NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'PENDING',
    requested_by_user_id UUID NULL,
    scheduled_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    processed_at TIMESTAMPTZ NULL,
    error_message TEXT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT ck_biometric_retention_job_type CHECK (
        job_type IN ('DELETE_RAW_SAMPLES', 'DELETE_EMBEDDINGS', 'ANONYMIZE_PROFILE', 'REMOVE_MEDIA_MATCH')
    ),
    CONSTRAINT ck_biometric_retention_job_status CHECK (
        status IN ('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED')
    )
);
```

Retention worker behavior:

- Delete or revoke access to object-storage samples and crops.
- Soft-delete or anonymize profile and match records according to policy.
- Retire embeddings from vector search immediately after invalidation or expiry.
- Preserve audit logs and legal traceability where required by school/legal
  basis.

## 14. Migration Plan

1. Enable `pgvector` and create `face_vector` schema.
2. Create model, profile, enrollment, sample, embedding, attendance, media, and
   outbox tables.
3. Seed the active face model.
4. Backfill `student_face_profile` records for existing roster students with
   `NOT_ENROLLED`.
5. Wire authorization checks to existing `AuthorizationRecord` using
   `FACE_ATTENDANCE`.
6. Implement enrollment upload flow with quality gate.
7. Implement vector search and candidate match persistence.
8. Implement attendance review and official attendance update integration.
9. Implement media AI processing and moderator review.
10. Implement outbox publisher and Elasticsearch consumer.
11. Implement retention job worker.
12. Add dashboard metrics for processing latency, match confidence, failure
    count, outbox lag, and retention errors.

## 15. Recommended API Boundary

The database should be accessed through backend services, not directly by the
mobile client.

```text
Mobile / Web
-> API Gateway / BFF
-> Attendance Service / Media Service / Face AI Service
-> PostgreSQL face_vector + business schemas
-> Kafka outbox
-> Elasticsearch
```

Recommended service endpoints:

```text
GET  /students/{studentId}/face-status
POST /students/{studentId}/face-enrollment-sessions
POST /face-enrollment-sessions/{sessionId}/samples
POST /attendance-sessions/{sessionId}/face-captures
GET  /attendance-sessions/{sessionId}/face-results
POST /attendance-sessions/{sessionId}/face-results/{matchId}/review
POST /attendance-sessions/{sessionId}/manual-overrides
POST /media/{mediaAssetId}/ai-processing
GET  /media/search?studentId=&tourId=
POST /media/{mediaAssetId}/student-matches/{matchId}/review
```

## 16. Acceptance Checklist

| Check | Expected result |
| --- | --- |
| Parent opens face authorization status | Reads status only; no authorization mutation is possible |
| Teacher enrolls unassigned student | Request is rejected and audit event is recorded |
| Teacher enrolls student without face authorization | Request is rejected with clear reason |
| Low-quality face sample is uploaded | Sample is rejected with quality reason |
| Accepted sample is processed | Embedding is stored and profile can become `ACTIVE` |
| Face attendance has high-confidence match | Match is stored as suggestion and can be confirmed by Teacher/Tour Guide |
| Face attendance is uncertain | UI requires manual review or override |
| Manual override is submitted | Actor, timestamp, checkpoint, student, status, and reason are stored |
| Attendance session is closed | Official attendance is locked into operation record |
| Raw face image URL is requested by normal user | Access is denied |
| Approved media contains student face | Search index contains authorized metadata only, not vector/raw biometric data |
| Parent searches child media | Backend filters by linked child, tour scope, media authorization, moderation, and retention |
| Authorization is invalidated | New face processing stops and retention job is scheduled if policy requires |
| Retention period expires | Samples/embeddings/media matches are deleted or anonymized according to policy |

## 17. Risks and Mitigations

| Risk | Mitigation |
| --- | --- |
| False positive face match | Store confidence, require human review, never use face result as sole source of truth |
| Unauthorized biometric access | Enforce backend-only signed URLs, RBAC, audit logs, no direct vector exposure |
| Search index leaks media | Treat Elasticsearch as candidate search only; recheck authorization in backend |
| Model dimension changes | Version models in `face_model`; use separate vector column/table per dimension |
| Kafka consumer failure | Use outbox retry, dead-letter status, and monitoring for pending lag |
| Parent erasure conflicts with school-owned tour records | Apply ownership boundaries from SRS: parent link data can be anonymized, school roster/tour records follow school/legal retention |

## 18. Summary

The proposed `face_vector` schema gives KTBMS a separate, auditable, and
privacy-aware vector data layer for face enrollment, face-assisted attendance,
and student photo search. PostgreSQL + pgvector handles nearest-neighbor face
matching, object storage keeps raw images outside the database, Kafka outbox
supports asynchronous processing and reliable indexing, and Elasticsearch is
limited to approved keyword/filter search metadata.

This design keeps the SRS safety boundary intact: face recognition supports
field operations, but final attendance and child safety decisions remain under
Teacher/Tour Guide review, with authorization, audit, moderation, and retention
controls enforced by the backend.
