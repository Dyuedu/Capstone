# KTBMS-FACE-MEDIA-SHARED-CORE - Shared Face Core

| Field | Value |
| --- | --- |
| Document ID | `KTBMS-FACE-MEDIA-SHARED-CORE` |
| Module | Face Attendance / Media / Search |
| Feature | Shared face profile, embedding, model, preprocessing, and similarity contract |
| Status | Current implementation reference — reconciled to code 2026-07-29 |
| Date | 2026-07-29 |

> **✅ Đối chiếu code (2026-07-29):** tài liệu này KHỚP code. Xác nhận:
> - **Face matching = pgvector** (`FaceVectorService` + `JdbcTemplate`, bảng `face_embedding`, cosine `<=>`, InsightFace **512-dim** `buffalo_l`). **Image/photo search = Elasticsearch** (feature riêng `features.search`, sync qua Kafka `elasticsearch_sync_outbox` — chỉ metadata media đã duyệt). Đây là 2 thứ KHÁC nhau (khớp §5/§7). Embedding qua `InsightFaceClient` (gọi insightface-service) hoặc mobile on-device gửi embedding 512-dim.
> - **API surface (`FaceVectorController` @ `/api/v1/face`):** `GET /students/{id}/status` · `POST /enrollments` (JSON embedding) · `/enrollments/image` (multipart) · `/enrollments/multi-angle` + `/multi-angle/update` (center/right/left/up/down) · `POST /search` · `GET /offline/active-tours/{tourId}/embeddings` · `POST /attendance/captures` + `/captures/image`.
> - **RBAC (mới):** endpoint attendance + offline-templates gác bằng `AttendanceSecurityExpressions.CAN_OPERATE_ATTENDANCE` (role hoặc `ATTENDANCE_OPERATE`, merge JWT khi thiếu DB grant); có **parent face attendance authorization** gắn Operation Plan (commits gần đây). Enrollment không gác `@PreAuthorize` (chỉ Authentication).
> - Bảng khớp: `face_embedding`, `face_attendance_match_log`, `media_face_matches`, `attendance_records`. `ddl-auto: none`.
> *(insightface-service Python + mobile Flutter nằm ngoài phạm vi đối chiếu này.)*

## 1. Purpose

Face attendance and group-photo recognition must use the same biometric core.
The system should not keep two independent face databases or two incompatible
embedding spaces.

```text
SHARED FACE CORE

Face Profile + Face Embedding
            |
            v
Same InsightFace ONNX Model
            |
            v
Same Preprocessing + Normalization
            |
            v
Same Similarity Evaluation

FACE ATTENDANCE                 GROUP PHOTO

Mobile camera                   Media upload
      |                              |
      v                              v
Local ONNX inference            Kafka media.uploaded
      |                              |
      v                              v
Local group matching            Server AI Worker
      |                              |
      v                              v
Attendance confirmation         Multi-face matching
      |                              |
      v                              v
Local outbox                    media_student_match
      |                              |
      v                              v
Sync -> Kafka                   Elasticsearch
```

## 2. Physical Database Mapping

Use existing tables. Do not create new tables just to rename the same concept.

| Logical concept | Physical storage |
| --- | --- |
| Face Profile | `booking_roster_students` profile fields plus consent/enrollment state |
| Face Embedding | `face_embedding.roster_student_id -> booking_roster_students.id` |
| Attendance match/audit | `attendance_records`, `face_attendance_match_log` |
| Mobile local outbox | mobile app local outbox, synced later to backend/Kafka |
| Media upload | `tour_media`, `document_metadata`, `media_audit_events` |
| `media_student_match` logical step | `media_face_matches` |
| Search sync | existing public `elasticsearch_sync_outbox` |

Do not reintroduce `face_profile`, `face_sample`,
`face_vector.media_asset_ai`, `face_vector.media_face_detection`,
`face_vector.media_student_match`, or a separate
`face_vector.elasticsearch_sync_outbox` for the current implementation.

## 3. Shared Model Contract

Both flows must produce embeddings in the same vector space.

- Canonical server model: InsightFace ONNX, default `buffalo_l`.
- Mobile attendance model: InsightFace-compatible ONNX model exported for
  device inference. If a TFLite build is used temporarily, it must be exported
  from the same compatible model family and validated against the server output.
- Embedding dimension: 512 for the current InsightFace service.
- Model metadata sent/stored with captures should use the same logical identity,
  for example `modelName=InsightFace`, `modelVersion=buffalo_l` or a documented
  mobile-compatible variant such as `buffalo_l-mobile-onnx-v1`.

## 4. Shared Preprocessing And Normalization

Enrollment, attendance capture, and group-photo recognition must apply the same
steps before similarity search:

1. Detect face and reject unusable images by quality policy.
2. Use landmarks to align the face to the model input shape.
3. Convert to RGB and apply the model's expected normalization.
4. Run the InsightFace-compatible ONNX model.
5. L2-normalize the output embedding before storage or matching.
6. Store only metadata and embeddings in PostgreSQL; store images in S3 or the
   approved object-storage provider.

If preprocessing changes, bump the model/preprocessing version and do not mix
old and new embeddings without a migration or compatibility test.

## 5. Shared Similarity Evaluation

Similarity evaluation must be consistent across local mobile matching and
server-side media matching.

- Use cosine similarity over normalized embeddings.
- In PostgreSQL, use pgvector distance such as `fe.embedding <=> input`.
- Apply the same threshold bands:
  - `MATCHED`: confidence is at or above the accepted threshold.
  - `LOW_CONFIDENCE`: candidate exists but needs teacher/moderator review.
  - `UNKNOWN` or `NOT_MATCHED`: no reliable candidate.
- Use top-1/top-2 gap checks to avoid ambiguous matches.
- Restrict matching to the current tour/operation plan and group when group
  context is available.
- Exclude inactive/revoked embeddings from both flows.

## 6. Face Attendance Path

```text
Mobile camera
  -> local face detect + align
  -> local InsightFace-compatible ONNX inference
  -> local group matching against downloaded active roster embeddings
  -> teacher/guide confirms attendance
  -> mobile local outbox
  -> sync to backend
  -> Kafka attendance event
  -> attendance_records + face_attendance_match_log
  -> notification/report/search consumers
```

The mobile app may work offline. Backend remains the source of truth after sync:
it validates session, tour/group scope, student identity, confidence, and audit
requirements before finalizing attendance.

## 7. Group Photo Path

```text
Media upload
  -> tour_media + document_metadata
  -> Kafka topic media.events, eventType MEDIA_UPLOADED
     (logical alias: media.uploaded)
  -> Server AI Worker
  -> download image from object storage
  -> multi-face detect + align + embedding
  -> match against face_embedding scoped by tour/group
  -> logical media_student_match
  -> store physical rows in media_face_matches
  -> MEDIA_FACE_PROCESSED
  -> moderation approve/reject/hide/delete
  -> elasticsearch_sync_outbox
  -> Elasticsearch ventourkids-media
```

Only approved and authorized media metadata should be indexed into
Elasticsearch. Embeddings, raw face crops, and private biometric details must
not be indexed for normal search.

## 8. Event Names

| Flow | Kafka topic | Event type |
| --- | --- | --- |
| Media upload created | `media.events` | `MEDIA_UPLOADED` |
| Media face processing done | `media.events` | `MEDIA_FACE_PROCESSED` |
| Media approved for timeline/search | `media.events` / outbox | `MEDIA_APPROVED` |
| Media hidden or deleted | `media.events` / outbox | `MEDIA_HIDDEN`, `MEDIA_DELETED_BY_POLICY` |
| Attendance sync/checked | `attendance.events` | `FACE_CHECKED` or session-specific attendance event |
| Attendance session closed | `attendance.events` | `ATTENDANCE_SESSION_CLOSED` |

When older diagrams use lowercase names such as `media.uploaded`, treat them as
topic-style aliases. The backend event payload should keep explicit event types
like `MEDIA_UPLOADED`.

## 9. Acceptance Rules

- Attendance and group-photo recognition must read from the same active
  `face_embedding` source.
- Both flows must use the same embedding-space contract and threshold policy.
- Group-photo recognition stores student matches in `media_face_matches`.
- New database tables require a concrete missing capability; table name
  preference alone is not enough.
- Any consent revoke must deactivate matching for both attendance and media.
