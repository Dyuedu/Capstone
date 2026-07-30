# KTBMS-FACE-IMP-006 - Web FaceOps Face Attendance Scan

> **✅ Đối chiếu code (2026-07-29):** web scan gọi `POST /api/v1/face/attendance/captures/image` (multipart) + `POST /search`; gác quyền `AttendanceSecurityExpressions.CAN_OPERATE_ATTENDANCE` (role hoặc `ATTENDANCE_OPERATE`). Server tính embedding InsightFace (`InsightFaceClient`) → cosine pgvector → `face_attendance_match_log`. Xem `KTBMS-FACE-MEDIA-SHARED-CORE`.

| Field | Value |
| --- | --- |
| Document ID | `KTBMS-FACE-IMP-006` |
| Module | Face Vector / Attendance |
| Feature | Web `/face-ops` camera scan for student attendance |
| Version | `1.0` |
| Status | Implemented in current development branch |
| Date | 2026-07-16 |
| Related documents | `KTBMS-FACE-IMP-003_Face_Attendance_Flow.md`, `KTBMS-FACE-MEDIA-SHARED-CORE.md` |
| SRS source | `02-Requirement/Report3_Software_Requirement_Specification.docx.md` |

## 1. Purpose

This document describes the current project implementation for scanning a
student face in the web `/face-ops` console and using that scan to update an
attendance session.

The feature supports the field attendance lifecycle defined in the SRS:
start an attendance session, capture a face image, match the image against
enrolled face embeddings, update the attendance record, review the result,
manually override uncertain records, and close the session.

The `/face-ops` screen is a development and operations console for the current
web project. The SRS still defines the production field experience mainly as
Teacher/Tour Guide mobile/PWA flows, but this web screen exercises the same
backend attendance and face matching APIs.

## 2. Requirement Traceability

| SRS item | Requirement summary | Implementation coverage |
| --- | --- | --- |
| Epic 14 - Attendance Management | Checkpoint attendance, face attendance, result review, manual override, close session | Covered by `/face-ops` Attendance tab and backend attendance APIs |
| UC-ATT-01 | Start Checkpoint Attendance | `POST /api/v1/attendance/sessions/start` |
| UC-ATT-02 | Capture Face Attendance | Web camera/upload image -> `POST /api/v1/face/attendance/captures/image` |
| UC-ATT-03 | Review Face Attendance Results | `GET /api/v1/attendance/sessions/{sessionId}/results` after scan |
| UC-ATT-04 | Override Attendance Manually | `PUT /api/v1/attendance/sessions/{sessionId}/records/{studentId}/override` |
| UC-ATT-05 | Close Attendance Session | `POST /api/v1/attendance/sessions/{sessionId}/close` |
| UC-GUI-02 | Confirm Manual Attendance | Manual override remains available for unmatched or uncertain results |
| UC-GUI-05 | View and Confirm Attendance Status | Results action shows session records and summary |
| UC-TEA-05 | View Class Attendance Status | Active roster and attendance results are displayed for the selected tour |
| UC-PAR-05 / UC-PAR-12 | Face authorization and face enrollment visibility | The flow assumes only authorized/enrolled students are matched through active embeddings |
| Screen 3.2.33 | Face Attendance Screen | Web console includes tour info, camera scan area, scan status, result summary |
| Screen 3.2.47 | Face Attendance | Web console includes live camera view, capture control, confidence and result output |

## 3. SRS Business Rule Alignment

| Rule | Alignment |
| --- | --- |
| BR-23 | QR code attendance is not used in this workflow. |
| BR-24 | Attendance is supported by face attendance and manual confirmation. |
| BR-25 | Face attendance must be limited to students with valid face attendance authorization. |
| BR-29 | Raw face images and biometric templates must not be downloadable by normal users. |
| BR-30 | Face recognition is not the only source of truth for critical child safety decisions. |
| BR-31 | If recognition is unavailable or uncertain, staff must use manual confirmation. |
| BR-61 to BR-66 | Child biometric data is treated as sensitive data; requests to external services use the minimum required data. |
| BR-93 | Face attendance authorization is separate from media/livestream authorization. |

## 4. Current User Flow

```text
User opens /face-ops
    |
    v
Attendance tab
    |
    v
Select Active Tour
    |
    v
Start attendance session
    |
    v
Open Camera or upload an image
    |
    v
Click Scan
    |
    v
Frontend sends image multipart to backend
    |
    v
Backend extracts face embedding through InsightFace-compatible service
    |
    v
Backend searches active face_embedding vectors scoped by school/tour/group
    |
    v
MATCHED -> update attendance_records to PRESENT
LOW_CONFIDENCE / NOT_MATCHED -> keep manual review path
    |
    v
Frontend retrieves attendance session results
    |
    v
User reviews, overrides when required, then closes session
```

## 5. Frontend Implementation

### 5.1 Files

```text
05-Development/ventourkid-web/src/features/face-ops/pages/FaceOpsConsolePage.jsx
05-Development/ventourkid-web/src/features/face-ops/api/faceOpsApi.js
```

### 5.2 Attendance tab controls

| Control | Purpose |
| --- | --- |
| Active tour select | Loads active tours and student roster for attendance. |
| Start | Creates a FACE attendance session for the selected tour. |
| Results | Loads current attendance session result records. |
| Close | Closes the attendance session after review. |
| Open Camera | Requests browser camera permission using `navigator.mediaDevices.getUserMedia`. |
| Stop | Stops active camera tracks and releases the camera. |
| Upload | Allows an image fallback when camera is unavailable. |
| Scan | Captures the current video frame or uses the uploaded image, then sends it to backend. |
| Manual Capture | Keeps the legacy embedding JSON test path for developer verification. |
| Override | Allows manual attendance correction with required reason. |

### 5.3 Browser camera behavior

The web client uses:

```text
navigator.mediaDevices.getUserMedia({ video: { facingMode: 'user' } })
HTMLVideoElement for live preview
HTMLCanvasElement.toBlob('image/jpeg', 0.9) for still-frame capture
File + multipart/form-data for backend upload
```

The camera stream is stopped on page cleanup to avoid keeping the device active
after the user leaves the screen.

### 5.4 Frontend API wrapper

```javascript
export const captureFaceAttendanceImage = async (payload, file) => {
  const formData = new FormData()
  formData.append('file', file)
  return unwrap(await axiosClient.post('/v1/face/attendance/captures/image', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    params: payload,
  }))
}
```

## 6. Backend Implementation

### 6.1 Files

```text
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/facevector/controller/FaceVectorController.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/facevector/service/FaceVectorService.java
05-Development/ventourkid-api/src/main/java/com/ventourkids/features/attendance/service/AttendanceSessionService.java
```

### 6.2 New image scan endpoint

```http
POST /api/v1/face/attendance/captures/image
Content-Type: multipart/form-data
```

Query/form parameters:

| Parameter | Required | Description |
| --- | --- | --- |
| `tourId` | Yes | Active tour / operation plan identifier. |
| `schoolId` | Yes | School identifier used to scope face matching. |
| `attendanceSessionId` | Recommended | Open attendance session to update. |
| `groupId` | No | Optional group/class filter. |
| `checkpointId` | No | Optional checkpoint context. |
| `matchThreshold` | No | Defaults to backend threshold when omitted. |
| `topK` | No | Candidate count, normalized by backend. |
| `file` | Yes | JPEG, PNG, or WebP face image. |

### 6.3 Backend processing

```text
FaceVectorController.captureAttendanceImage()
    |
    v
FaceVectorService.captureAttendanceImage()
    |
    |-- validate image file type and size
    |-- read uploaded bytes
    |-- call InsightFaceClient.embed(bytes, filename)
    |-- pick first detected face with an embedding
    |-- create FaceAttendanceCaptureRequest
    v
FaceVectorService.captureAttendance()
    |
    |-- assert attendance session is OPEN
    |-- validate embedding values
    |-- pgvector similarity search
    |-- write face_attendance_match_log
    |-- update attendance_records when a student is matched
    |-- publish outbox/Kafka attendance event
    v
FaceAttendanceCaptureResponse
```

### 6.4 Existing embedding JSON endpoint

The previous developer/test path remains available:

```http
POST /api/v1/face/attendance/captures
Content-Type: application/json
```

This endpoint is still useful for testing known embeddings or local mobile
ONNX output, but normal web `/face-ops` scanning should use the multipart image
endpoint.

## 7. Data Mapping

| Logical concept | Current storage |
| --- | --- |
| Student roster | `booking_roster_students` |
| Face embedding | `face_embedding.roster_student_id` |
| Attendance session | `attendance_sessions` |
| Attendance record | `attendance_records` |
| Face match log | `face_attendance_match_log` |
| Audit events | `attendance_audit_events` |
| Outbox | `elasticsearch_sync_outbox` |

Current Supabase compatibility note:

- Some environments use `attendance_records.student_id` instead of
  `attendance_records.roster_student_id`.
- Some environments use `attendance_audit_events.student_id` instead of
  `attendance_audit_events.roster_student_id`.
- The backend checks the available column at runtime and uses the existing
  schema to avoid local PostgreSQL-only assumptions.
- `face_enrollment_capture` may be absent in the current Supabase schema; the
  backend treats it as optional for enrollment capture metadata.

## 8. Matching Policy

| Confidence band | Result | Attendance behavior |
| --- | --- | --- |
| `>= matchThreshold` | `MATCHED` | Update matched student to `PRESENT` with method `FACE_RECOGNITION`. |
| `>= LOW_CONFIDENCE_THRESHOLD` and below threshold | `LOW_CONFIDENCE` | Keep review/manual confirmation path. |
| Below low-confidence threshold | `NOT_MATCHED` | Do not update a student record automatically. |
| No image face detected | Error `FACE-020` | User must retry capture/upload or use manual confirmation. |
| InsightFace unavailable | No embedding extracted | User should use manual confirmation fallback. |

The default threshold used by the backend is `0.72`; low-confidence threshold
is `0.50`.

## 9. Security and Privacy

- Browser camera permission is requested only when the user clicks `Open Camera`.
- The web client captures a still image and sends it to the backend only after
  the user clicks `Scan`.
- Backend sends only the uploaded image bytes to the InsightFace-compatible
  embedding service.
- Normal users must not be given direct download access to raw biometric images
  or embedding templates.
- Matching must stay scoped to school, tour, and group context when available.
- Manual override requires reason and is audit-relevant.
- Face attendance is a safety/attendance purpose and must remain separate from
  media/livestream consent.

## 10. Error Handling

| Situation | Expected behavior |
| --- | --- |
| Browser has no camera support | Show camera unavailable warning; allow upload fallback. |
| User denies camera permission | Show camera permission error; allow upload fallback. |
| Camera frame is not ready | Do not call backend; show form validation error. |
| Missing tour or school | Block scan with required-field validation. |
| Missing attendance session | Block normal scan because the attendance record cannot be updated. |
| Invalid image type | Backend returns validation error. |
| No face detected | Backend returns `FACE-020`; user retries or uses manual confirmation. |
| Low confidence match | Staff reviews and uses manual override if needed. |
| Session closed | Backend returns conflict for scan/update against closed session. |

## 11. Acceptance Criteria

| ID | Scenario | Expected result |
| --- | --- | --- |
| AC-FACEOPS-01 | User opens `/face-ops` Attendance tab | Active tour selector, roster, camera scan area, and action buttons are visible. |
| AC-FACEOPS-02 | User selects an active tour | Tour ID and school ID are populated for capture; roster is loaded. |
| AC-FACEOPS-03 | User starts an attendance session | Session ID is stored in capture and override forms. |
| AC-FACEOPS-04 | User opens camera | Browser shows live video preview after permission is granted. |
| AC-FACEOPS-05 | User clicks Scan with live camera | Frontend captures a JPEG frame and posts multipart image to backend. |
| AC-FACEOPS-06 | Backend finds a high-confidence match | Response result is `MATCHED`; attendance record is updated to `PRESENT`. |
| AC-FACEOPS-07 | Backend returns low confidence or no match | No unsafe final decision is forced; manual override remains available. |
| AC-FACEOPS-08 | User uploads an image instead of camera scan | Same backend scan endpoint is used. |
| AC-FACEOPS-09 | User clicks Results after scans | Session summary and record list reflect latest attendance state. |
| AC-FACEOPS-10 | User closes session | Session is closed only after required review conditions are satisfied. |

## 12. Verification Notes

The current implementation was verified with:

```text
Backend compile: ./mvnw.cmd -q -DskipTests compile
Frontend lint: npx eslint src/features/face-ops/api/faceOpsApi.js src/features/face-ops/pages/FaceOpsConsolePage.jsx
Docker build: docker compose build ventourkid-api ventourkid-web
Docker recreate: docker compose up -d --force-recreate ventourkid-api ventourkid-web nginx
Runtime check: http://localhost:18080/face-ops returns 200
API health: http://localhost:8080/actuator/health returns UP
```

## 13. Open Follow-ups

- Enforce face authorization checks explicitly before scanning if the current
  active roster query does not already filter unauthorized students.
- Add UI result cards that map `matchedRosterStudentId` to the visible roster
  student name immediately after each scan.
- Add automated integration tests for the multipart image scan endpoint.
- Align the web console with the final Teacher/Tour Guide mobile/PWA screen
  once the production field UI is finalized.
