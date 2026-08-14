# KTBMS-MEDIA-IMP-002 - Trip Photo Upload Workflow

| Field | Value |
| --- | --- |
| Document ID | `KTBMS-MEDIA-IMP-002` |
| Module | Media & Broadcasting |
| Feature | Upload trip photos captured during tour |
| Version | `1.0` |
| Status | Draft |
| Date | 2026-07-06 |
| Based on | `02-Requirement/Report3_Software_Requirement_Specification.docx.md`, `business_rule.md`, `traceability_matrix.md` |

> Current face/media reference (2026-07-15): group-photo recognition follows
> `04-Implement/face-filter/KTBMS-FACE-MEDIA-SHARED-CORE.md`. The logical
> `media_student_match` step is stored physically in `media_face_matches`; do
> not create a separate table for it.

## 1. Purpose

This document defines the implementation design for uploading trip photos in
VentourKids - Kids' Tour Booking and Monitoring System (KTBMS).

The feature allows authorized field users to upload photos captured during a
tour. Uploaded photos are linked to a tour, activity, checkpoint, or group,
stored in an approved external storage service, reviewed by authorized
moderators, and then shown in the Media Timeline only when approved and allowed
by media authorization policy.

This document covers still-image upload. Video upload can reuse the same media
record and moderation lifecycle, but livestream and livestream recording are
handled by `KTBMS-MEDIA-IMP-001`.

## 2. SRS Traceability

| Requirement | SRS meaning | Implementation impact |
| --- | --- | --- |
| UC-PAR-10 Upload Tour Media as Accompanying Parent | Accompanying Parent uploads tour images/videos; system verifies assignment and links media to tour/activity/checkpoint/group for moderation | Parent upload endpoint must check tour assignment and create `PENDING_REVIEW` media |
| UC-TEA-07 Upload Tour Media | Teacher uploads tour images/videos and links them to the relevant tour context | Teacher upload uses same storage/moderation flow |
| UC-MED-01 Review Uploaded Media | Tour Guide, Tour Operator Staff, or Tour Manager reviews uploaded media for relevance, authorization, visibility, and content | Review queue and moderator permission required |
| UC-MED-02 Approve or Reject Media | Moderator approves media for authorized viewers or rejects with reason | Status transition with reviewer, timestamp, reason, audit |
| UC-MED-03 Delete Media by Policy | Admin or Tour Manager hides/removes media by privacy, retention, legal, or moderation policy | Hide/delete action preserves audit information |
| UC-OBS-04 View Approved Tour Media | Observer views approved media read-only according to tour access and authorization | Timeline returns only approved and authorized media |
| FR-11 Media Timeline | Approved photos/videos are shown to Parent/School; group media is tour-owned operational media | Timeline aggregator must filter by status, tour, access scope, and retention |

## 3. Business Rules

| Rule | Required behavior |
| --- | --- |
| BR-26 | Media upload and visibility require school-confirmed media authorization for the relevant student/media scope. |
| BR-58 | Uploaded photos/videos must pass moderation before being visible to Parents or Observers. |
| BR-61 | Uploaded files must be stored in Cloudinary/S3 or another approved external storage service, not as binary data in the application database. |
| BR-65 | Sensitive actions such as media approval/rejection must be audit-logged with actor identity, timestamp, and action detail. |
| BR-68 | Media retention periods must be configurable and expired records must be deleted or anonymized according to policy. |
| BR-71 | Media/retention policies can be modified only by Admin or authorized Tour Manager. |
| BR-90 | Approved group media is tour-owned operational media and is not automatically deleted by an individual parent erasure request. |
| BR-91 | A parent request about approved group media must create a review request; the result may be hide, remove, blur/obscure, or keep unchanged. |

## 4. Actors and Permissions

| Actor | Can upload | Can review | Can view approved media | Notes |
| --- | --- | --- | --- | --- |
| Accompanying Parent | Yes, only for assigned tour | No | Yes, within linked child/tour authorization | Upload goes to moderation first |
| Teacher | Yes, only for assigned class/group/tour | No by default | Yes, for assigned tour/class | Upload context should include tour and optional checkpoint/group |
| Tour Guide | Yes, for assigned tour | Yes, if configured as moderator | Yes, for assigned tour | Often first reviewer in field |
| Tour Operator Staff | No by default | Yes | Yes | Back-office moderation |
| Tour Manager | Optional | Yes | Yes | Can hide/delete by policy |
| Admin | No field upload by default | Policy-level review/removal | Yes, according to admin scope | Can manage retention/policy |
| Parent / Observer | No, unless accompanying parent | No | Yes, approved media only | Read-only timeline |

Minimum permission codes:

```text
MEDIA_UPLOAD
MEDIA_VIEW
MEDIA_MODERATE
MEDIA_DELETE_BY_POLICY
MEDIA_REVIEW_REQUEST
```

## 5. Functional Scope

### 5.1 In Scope

- Upload a trip photo from mobile gallery or camera.
- Link uploaded photo to `tourId` and optional `activityId`, `checkpointId`,
  `groupId`.
- Store file in Cloudinary/S3.
- Store metadata in database.
- Set initial media status to `PENDING_REVIEW`.
- Create media audit event.
- Publish optional media event for notification/indexing.
- Allow moderator to approve or reject uploaded photo.
- Show only approved media in timeline.
- Support `ALL`, `PHOTOS`, `VIDEOS`, and `MY_CHILD` timeline filters.
- Run AI face classification asynchronously after image upload using the shared
  `face_embedding` vectors from roster/attendance when media is an image.

### 5.2 Out of Scope

- Live video streaming.
- Livestream recording lifecycle.
- Parent dynamic in-app consent editing.
- Permanent deletion of school-owned group media based only on parent account
  erasure.
- Client-side direct database upload.

## 6. Data Model

### 6.1 Primary Tables

Recommended table names based on the current backend:

```text
tour_media
media_face_matches
media_audit_events
document_metadata
booking_roster_students
face_embedding
elasticsearch_sync_outbox
```

Do not add a separate media AI schema for this flow. `tour_media` is the media
asset record, `media_face_matches` stores recognized faces/tags, and
`face_embedding` remains the single vector source reused by attendance and
photo search.

### 6.2 `tour_media`

| Column | Type | Required | Description |
| --- | --- | --- | --- |
| `id` | UUID | Yes | Media item ID |
| `tour_id` | UUID | Yes | Tour instance |
| `activity_id` | UUID | No | Activity/itinerary item |
| `checkpoint_id` | UUID | No | Checkpoint context |
| `group_id` | UUID | No | Bus/class/group context |
| `uploader_account_id` | UUID | Yes | Actor uploading file |
| `uploader_role` | VARCHAR | Yes | Role at upload time |
| `document_metadata_id` | UUID | Yes | External storage metadata |
| `media_type` | ENUM | Yes | `IMAGE` or `VIDEO` |
| `status` | ENUM | Yes | `PENDING_REVIEW`, `APPROVED`, `REJECTED`, `HIDDEN`, `DELETED` |
| `caption` | VARCHAR | No | User caption |
| `rejection_reason` | VARCHAR | No | Moderator rejection reason |
| `face_processing_status` | ENUM | Yes | `NOT_REQUIRED`, `PROCESSING`, `COMPLETED`, `FAILED` |
| `face_processing_error` | VARCHAR | No | AI processing error |
| `reviewed_by_account_id` | UUID | No | Moderator |
| `reviewed_at` | TIMESTAMPTZ | No | Review timestamp |
| `captured_at` | TIMESTAMPTZ | No | Photo captured time if known |
| `created_at` | TIMESTAMPTZ | Yes | Created time |
| `updated_at` | TIMESTAMPTZ | Yes | Updated time |

### 6.3 `media_audit_events`

| Column | Type | Description |
| --- | --- | --- |
| `id` | UUID | Audit event ID |
| `media_id` | UUID | Media record |
| `actor_account_id` | UUID | User who performed action |
| `action` | VARCHAR | `UPLOAD`, `APPROVE`, `REJECT`, `HIDE`, `DELETE_BY_POLICY`, `REVIEW_REQUEST` |
| `detail` | VARCHAR/TEXT | Human-readable detail |
| `created_at` | TIMESTAMPTZ | Audit timestamp |

### 6.4 `media_face_matches`

AI-assisted tagging table for child/student search. One row represents one
detected face result in one uploaded media item; low-confidence or unknown faces
stay in this table instead of being promoted to confirmed student visibility.

| Column | Type | Description |
| --- | --- | --- |
| `media_id` | UUID | Uploaded media |
| `student_id` | UUID | Matched `booking_roster_students.id` if known |
| `student_display_name` | VARCHAR | Display-only student name |
| `confidence` | NUMERIC | AI match confidence |
| `bounding_box` | TEXT/JSON | Face location in image |
| `provider` | VARCHAR | AI provider, e.g. InsightFace |
| `provider_face_id` | VARCHAR | Provider-specific face ID |
| `match_status` | ENUM | `MATCHED`, `UNKNOWN`, `LOW_CONFIDENCE` |

## 7. Upload Workflow

```text
Teacher / Tour Guide / Accompanying Parent
        |
        | Select camera or gallery photo
        v
Mobile App validates file type and size
        |
        | POST multipart /api/v1/media/uploads
        v
Backend validates actor, tour assignment, media policy
        |
        | Upload binary file
        v
Cloudinary / S3
        |
        | Save storage metadata
        v
document_metadata
        |
        | Save media record
        v
tour_media(status=PENDING_REVIEW)
        |
        | Publish media upload event
        v
Kafka media.events: MEDIA_UPLOADED (logical media.uploaded)
        |
        | Server AI Worker handles IMAGE records
        v
multi-face matching -> media_face_matches
        |
        | Audit + event
        v
media_audit_events + Kafka media.events
```

## 8. Moderation Workflow

```text
Moderator opens review queue
        |
        v
System lists tour_media where status=PENDING_REVIEW
        |
        v
Moderator checks relevance, authorization, privacy, content
        |
        +-- Approve
        |       |
        |       v
        |   status=APPROVED
        |   reviewed_by_account_id set
        |   reviewed_at set
        |   approved media appears in timeline
        |
        +-- Reject
                |
                v
            status=REJECTED
            rejection_reason required
            media remains hidden from parent/observer timeline
```

## 9. Parent / Observer Timeline Workflow

```text
Parent or Observer opens Media Timeline
        |
        v
Backend verifies actor, linked child/tour scope, authorization
        |
        v
Query approved media only
        |
        v
Apply filters: ALL / PHOTOS / VIDEOS / MY_CHILD
        |
        v
Generate signed URL or restricted public URL
        |
        v
Return timeline response
```

The backend must not trust only frontend filters. Even if the client sends
`studentId`, the backend must verify that the requesting user is allowed to view
that student's media.

## 10. API Specification

### 10.1 Upload Trip Photo

```http
POST /api/v1/media/uploads
Content-Type: multipart/form-data
Authorization: Bearer <JWT>
```

Form fields:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `tourId` | UUID | Yes | Tour context |
| `activityId` | UUID | No | Activity context |
| `checkpointId` | UUID | No | Checkpoint context |
| `groupId` | UUID | No | Class/bus/group context |
| `caption` | String | No | Caption, max 500 chars |
| `capturedAt` | ISO datetime | No | Client photo capture time |
| `file` | Binary | Yes | JPEG/PNG/WebP photo |

Response:

```json
{
  "success": true,
  "message": "Media uploaded for moderation",
  "data": {
    "mediaId": "uuid",
    "documentMetadataId": "uuid",
    "mediaType": "IMAGE",
    "status": "PENDING_REVIEW",
    "faceProcessingStatus": "PROCESSING",
    "detectedFaceCount": 0,
    "faceMatches": []
  }
}
```

### 10.2 Get Media Timeline

```http
GET /api/v1/media/tours/{tourId}?filter=ALL&page=0&size=20
Authorization: Bearer <JWT>
```

Supported filters:

```text
ALL
PHOTOS
VIDEOS
MY_CHILD
```

For `MY_CHILD`, request includes `studentId`; backend must verify linked child
or assigned student access.

### 10.3 Review Queue

```http
GET /api/v1/media/review-queue?tourId={tourId}
Authorization: Bearer <JWT>
```

Requires `MEDIA_MODERATE`.

### 10.4 Approve or Reject

```http
POST /api/v1/media/{mediaId}/moderation
Content-Type: application/json
Authorization: Bearer <JWT>
```

Request:

```json
{
  "decision": "APPROVE",
  "reason": null
}
```

Reject request:

```json
{
  "decision": "REJECT",
  "reason": "Photo is not relevant to the tour activity."
}
```

## 11. Validation Rules

| Validation | Rule |
| --- | --- |
| File required | Empty file is rejected |
| File type | Allow `image/jpeg`, `image/png`, `image/webp` |
| File size | Recommended max `10MB` for MVP |
| Caption | Optional, max 500 characters |
| Tour context | `tourId` is mandatory |
| Assignment | Actor must be assigned to the tour or be authorized accompanying parent |
| Media authorization | Upload/visibility must respect media authorization policy |
| Moderation | Parent/Observer cannot view media until approved |
| URL exposure | Return signed/restricted URLs; do not expose storage credentials |

## 12. Authorization Design

### 12.1 Upload Authorization

Backend must check:

- User is authenticated.
- User has `MEDIA_UPLOAD`.
- User role is eligible: `ACCOMPANYING_PARENT`, `TEACHER`, `TOUR_GUIDE`, or
  another configured role.
- User is assigned to the selected tour, group, or class.
- The selected tour is active, upcoming, or within the configured upload window.
- Media authorization policy allows upload for the visible students/context.

### 12.2 View Authorization

Backend must check:

- User has `MEDIA_VIEW`.
- Media status is `APPROVED`.
- User has access to the tour.
- Parent can view only linked child/tour media allowed by policy.
- Observer is read-only and limited to assigned tour visibility.
- Post-tour access is within configured retention window.

### 12.3 Moderation Authorization

Backend must check:

- User has `MEDIA_MODERATE`.
- User role is Tour Guide, Tour Operator Staff, Tour Manager, or Admin.
- Moderator is assigned to the tour or has administrative scope.

## 13. Event Design

Recommended Kafka topic:

```text
media.events
```

Events:

| Event | Trigger | Payload |
| --- | --- | --- |
| `MEDIA_UPLOADED` | Upload saved | `mediaId`, `tourId`, `uploaderAccountId`, `mediaType`, `status` |
| `MEDIA_FACE_PROCESSED` | AI face processing completed | `mediaId`, `detectedFaceCount`, `matchStatuses` |
| `MEDIA_APPROVED` | Moderator approves | `mediaId`, `tourId`, `reviewedBy`, `reviewedAt` |
| `MEDIA_REJECTED` | Moderator rejects | `mediaId`, `tourId`, `reason` |
| `MEDIA_HIDDEN` | Policy hide | `mediaId`, `tourId`, `reason` |
| `MEDIA_DELETED_BY_POLICY` | Policy delete/retention action | `mediaId`, `tourId`, `reason` |
| `MEDIA_REVIEW_REQUESTED` | Parent/school requests review of group media | `mediaId`, `requesterId`, `reason` |

Consumers:

- Notification worker.
- Audit worker.
- Search index worker via existing `elasticsearch_sync_outbox`.
- Analytics/report worker.

## 14. AI Face Classification Optional Flow

Photo upload triggers AI-assisted classification asynchronously so Parents can filter
`MY_CHILD` media. The implementation reuses the attendance face-recognition
foundation rather than creating a second biometric database.

```text
Uploaded IMAGE
        |
        v
Backend stores tour_media + document_metadata
        |
        v
Kafka media.events: MEDIA_UPLOADED (logical media.uploaded)
        |
        v
Server AI Worker downloads the image
        |
        v
InsightFace ONNX detects all faces
        |
        v
InsightFace creates normalized 512-d embeddings
        |
        v
Match against face_embedding joined to booking_roster_students
        |
        | scope: tour_media.tour_id -> booking_roster_students.operation_plan_id
        | optional scope: tour_media.group_id -> existing class/group column if present
        |
        v
Logical media_student_match results are stored in media_face_matches
        |
        v
Backend publishes MEDIA_FACE_PROCESSED
        |
        v
Moderation approves/rejects tour_media
        |
        v
Approved media writes MEDIA_APPROVED to elasticsearch_sync_outbox
```

Rules:

- Do not create `media_asset`, `media_face_detection`, or `media_student_match`
  for this flow; the current tables already cover the required lifecycle.
  Use `media_student_match` only as a logical step name in diagrams.
- A detected face can become `MATCHED`, `LOW_CONFIDENCE`, or `UNKNOWN` in
  `media_face_matches`.
- The worker/service should avoid assigning the same roster student to multiple
  detected faces in one image unless a reviewer later overrides it.
- AI match is metadata for search/filtering, not consent by itself.
- Low confidence must not automatically expose a student's media.
- Raw face crops and biometric data must not be downloadable by normal users.
- Search index must store only approved, authorized metadata, not embeddings.

## 15. UI Requirements

### 15.1 Mobile Upload Screen

Fields and controls:

| UI element | Behavior |
| --- | --- |
| Tour information | Shows tour name, activity, checkpoint/group if available |
| Gallery button | Opens local media picker |
| Camera button | Opens camera capture |
| Preview area | Shows selected image thumbnail |
| Caption input | Optional caption |
| Upload button | Disabled until image is selected |
| Upload progress | Shows loading state |
| Success toast | "Media uploaded for review." |
| Error toast | Shows validation or network error |

### 15.2 Media Timeline

Fields and controls:

| UI element | Behavior |
| --- | --- |
| Filter tabs | `All`, `My Child`, `Photos`, `Videos` |
| Media item card | Shows thumbnail, caption/activity, capture time |
| Status label | Internal users may see `Pending Review`; parents see approved only |
| Empty state | "No approved media available." |
| Detail view | Opens full image/video where allowed |

### 15.3 Review Queue

Fields and controls:

| UI element | Behavior |
| --- | --- |
| Pending list | Shows uploaded media awaiting moderation |
| Preview | Shows image thumbnail/full preview |
| Metadata | Tour, uploader, checkpoint, upload time |
| Approve button | Sets status `APPROVED` |
| Reject button | Requires reason |
| Audit panel | Shows previous media actions if available |

## 16. Error Codes

| Code | HTTP | Message | Trigger |
| --- | --- | --- | --- |
| `MED-001` | 401 | Authenticated actor is required | Missing/invalid JWT |
| `MED-002` | 400 | tourId is required | Missing tour context |
| `MED-003` | 400 | Media file is required | Empty upload |
| `MED-004` | 404 | Media item not found | Invalid media ID |
| `MED-005` | 400 | Unsupported media type | Non-image/video file |
| `MED-006` | 400 | studentId is required for My Child media filter | Missing student filter |
| `MED-007` | 400 | Unable to read uploaded media | Multipart read failure |
| `MED-008` | 403 | Media item is not visible | Not approved or no access |
| `MED-009` | 403 | Media authorization missing | Policy blocks upload/view |
| `MED-010` | 403 | User is not assigned to this tour | Assignment validation fails |
| `MED-011` | 403 | Moderator permission required | Non-moderator tries to review |
| `MED-012` | 409 | Media is already reviewed | Duplicate moderation conflict |

## 17. Acceptance Criteria

| ID | Scenario | Expected result |
| --- | --- | --- |
| AC-UP-01 | Accompanying Parent uploads JPEG for assigned tour | File is stored externally; `tour_media` status is `PENDING_REVIEW`; audit event is recorded |
| AC-UP-02 | Teacher uploads PNG with checkpoint context | Media is linked to tour and checkpoint; hidden from parents until approved |
| AC-UP-03 | User uploads unsupported file type | Request is rejected with `MED-005` |
| AC-UP-04 | Unassigned user uploads to tour | Request is rejected with `MED-010` |
| AC-UP-05 | Moderator approves media | Status becomes `APPROVED`; reviewer and timestamp are recorded; media appears in timeline |
| AC-UP-06 | Moderator rejects media | Status becomes `REJECTED`; reason is saved; media does not appear in parent timeline |
| AC-UP-07 | Parent opens timeline | Only approved and authorized media is returned |
| AC-UP-08 | Parent uses `MY_CHILD` filter | Backend verifies linked child access before returning media |
| AC-UP-09 | AI face processing fails | Media remains in moderation flow; `face_processing_status=FAILED`; upload is not lost |
| AC-UP-10 | Parent requests review of group media | Review request/audit is created; media is not automatically deleted |

## 18. Implementation Checklist

- [ ] Add/verify `MEDIA_UPLOAD`, `MEDIA_VIEW`, `MEDIA_MODERATE` permissions.
- [ ] Implement strict assignment checks in media access policy.
- [ ] Implement media authorization check before upload and before timeline
  visibility.
- [ ] Store uploaded photo in Cloudinary/S3.
- [ ] Store metadata in `document_metadata` and `tour_media`.
- [ ] Set uploaded photo status to `PENDING_REVIEW`.
- [ ] Implement review queue for moderators.
- [ ] Implement approve/reject with reason and audit log.
- [ ] Return only approved media to Parent/Observer timeline.
- [ ] Generate signed/restricted media URLs.
- [ ] Publish `MEDIA_UPLOADED`, `MEDIA_FACE_PROCESSED`, `MEDIA_APPROVED`, `MEDIA_REJECTED` events.
- [ ] Add retention job for expired media.
- [ ] Add tests for upload, authorization, moderation, timeline filtering, and
  unsupported files.

## 19. Notes for Current Codebase

Current backend code already contains a starting implementation under:

```text
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/media
```

Relevant implemented pieces:

- `TourMediaController`
- `TourMediaService`
- `TourMediaRepository`
- `MediaFaceMatchRepository`
- `MediaAuditEventRepository`
- `V18__tour_media_and_face_classification.sql`
- `V38__normalize_face_media_schema.sql`

Important remaining hardening:

- Keep the canonical schema on `tour_media`, `media_face_matches`,
  `booking_roster_students`, and `face_embedding`; do not reintroduce the
  old `face_vector.media_*` media tables.
- `MediaAccessPolicyService` must be expanded beyond null checks to enforce
  role, tour assignment, parent-child link, and media authorization.
- Timeline `MY_CHILD` filter must verify requester-child relationship.
- Moderation must prevent duplicate or invalid state transitions.
- Media deletion/hiding by policy must also remove stale documents from
  Elasticsearch through `elasticsearch_sync_outbox`.

## 20. Summary

Trip photo upload in KTBMS is not a direct public gallery upload. It is a
controlled operational media workflow: assigned users upload photos, the system
stores files externally, records metadata and audit events, routes items through
moderation, and exposes only approved and authorized media in the Media
Timeline. This preserves school authorization boundaries, child privacy, and
post-tour retention requirements from the SRS.
