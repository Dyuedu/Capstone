# KTBMS-FACE-IMP-002 - Mobile TensorFlow Face Attendance Workflow

| Field | Value |
| --- | --- |
| Document ID | `KTBMS-FACE-IMP-002` |
| Module | Face Vector / Attendance |
| Feature | Mobile face enrollment and face-assisted attendance |
| Version | `1.0` |
| Status | Draft |
| Date | 2026-07-07 |
| Based on | `KTBMS-FACE-IMP-001_Face_Vector_Database_Changes.md`, backend `/api/v1/face` endpoints |

## 1. Purpose

This document defines the mobile workflow for registering student face samples
and performing face-assisted attendance using on-device TensorFlow Lite.

The mobile app captures a face image, validates that exactly one face is
visible, creates a face embedding locally with a TensorFlow Lite model, and
sends only the embedding and operational metadata to the backend. The backend
stores enrollment vectors, searches nearest enrolled faces, and writes
attendance match logs.

## 2. Functional Scope

### In Scope

- Add TensorFlow Lite runtime to the Flutter mobile app.
- Detect one face in the selected/captured image before inference.
- Generate a local face embedding from a `.tflite` model.
- Register a student's face embedding through `/api/v1/face/enrollments`.
- Capture face-assisted attendance through `/api/v1/face/attendance/captures`.
- Show success/error states on the mobile screen.
- Keep biometric matching and audit records on the backend.

### Out of Scope

- Training a face recognition model.
- Bundling a production FaceNet/MobileFaceNet model in this repository.
- Offline attendance queue synchronization.
- Parent-facing biometric management.

## 3. Mobile Dependencies

The mobile app uses:

```yaml
tflite_flutter: ^0.12.1
google_mlkit_face_detection: ^0.13.2
image_picker: ^1.2.2
image: ^4.8.0
```

Source references:

- `tflite_flutter` provides the Flutter TensorFlow Lite interpreter runtime.
- `google_mlkit_face_detection` detects faces before embedding generation.
- `image_picker` captures/selects a still image.
- `image` crops and resizes the detected face for model input.

## 4. Model Asset

Expected asset path:

```text
05-Development/ventourkid-mobile/assets/models/mobile_face_embedding.tflite
```

The repository includes a placeholder file so the Flutter asset bundle remains
stable. Replace it with a valid FaceNet/MobileFaceNet-compatible `.tflite`
model before production use.

Required model contract:

- Input tensor shape: `[1, height, width, 3]`
- Input data: RGB float values normalized as `(channel - 127.5) / 128.0`
- Output tensor: flat face embedding vector
- Recommended embedding dimension: 128, 192, or 512
- Backend vectors must use the same model name/version for enrollment and
  attendance search.

Current mobile metadata:

```text
modelName=mobile_face_embedding
modelVersion=tflite-mobile-v1
```

## 5. Enrollment Workflow

```text
Teacher / Tour Guide opens Face Attendance
        |
        v
Selects "Đăng ký"
        |
        v
Enters schoolId, studentId, optional consentRecordId
        |
        v
Captures or picks a face image
        |
        v
ML Kit verifies exactly one face
        |
        v
TensorFlow Lite creates embedding
        |
        v
POST /api/v1/face/enrollments
        |
        v
Backend stores face profile/sample/embedding
```

Request payload:

```json
{
  "studentId": "uuid",
  "schoolId": "uuid",
  "consentRecordId": "uuid",
  "imageUrl": "mobile://face/capture.jpg",
  "storageProvider": "MOBILE_ON_DEVICE",
  "pose": "FRONTAL",
  "qualityScore": 0.42,
  "accepted": true,
  "capturedAt": "2026-07-07T04:00:00Z",
  "modelName": "mobile_face_embedding",
  "modelVersion": "tflite-mobile-v1",
  "embedding": [0.01, -0.02],
  "primaryEmbedding": true
}
```

## 6. Attendance Workflow

```text
Teacher / Tour Guide opens Face Attendance
        |
        v
Selects "Điểm danh"
        |
        v
Enters schoolId, tourId, optional checkpointId
        |
        v
Captures or picks a face image
        |
        v
ML Kit verifies exactly one face
        |
        v
TensorFlow Lite creates embedding
        |
        v
POST /api/v1/face/attendance/captures
        |
        v
Backend searches enrolled vectors and writes match log
```

Request payload:

```json
{
  "tourId": "uuid",
  "schoolId": "uuid",
  "checkpointId": "uuid",
  "inputImageUrl": "mobile://face/capture.jpg",
  "embedding": [0.01, -0.02],
  "topK": 3,
  "matchThreshold": 0.72
}
```

## 7. Validation Rules

| Rule | Behavior |
| --- | --- |
| One face only | Reject images with zero or multiple faces |
| Model required | Show a clear configuration error when the `.tflite` file is invalid |
| Enrollment IDs | `schoolId` and `studentId` are required |
| Attendance IDs | `schoolId` and `tourId` are required |
| Consent | Enrollment should include `consentRecordId` when available |
| Backend trust | Backend remains the source of truth for match threshold, student identity, and audit logs |

## 8. Implemented Mobile Files

```text
05-Development/ventourkid-mobile/lib/features/face_attendance
05-Development/ventourkid-mobile/lib/features/face_attendance/data/services/mobile_face_embedding_service.dart
05-Development/ventourkid-mobile/lib/features/face_attendance/data/datasources/face_remote_data_source.dart
05-Development/ventourkid-mobile/lib/features/face_attendance/presentation/views/face_attendance_page.dart
```

Route:

```text
/face-attendance
```

Guide dashboard action:

```text
Điểm danh -> /face-attendance
```

## 9. Acceptance Criteria

| ID | Scenario | Expected result |
| --- | --- | --- |
| AC-FM-01 | User opens guide dashboard and taps `Điểm danh` | Mobile opens face attendance screen |
| AC-FM-02 | User tries to submit without image | Mobile shows validation error |
| AC-FM-03 | User uses image with no face | Mobile rejects before API call |
| AC-FM-04 | User uses image with multiple faces | Mobile rejects before API call |
| AC-FM-05 | Valid enrollment image and IDs | Mobile sends embedding to `/api/v1/face/enrollments` |
| AC-FM-06 | Valid attendance image and IDs | Mobile sends embedding to `/api/v1/face/attendance/captures` |
| AC-FM-07 | Invalid placeholder model is still bundled | Mobile shows model configuration error |
| AC-FM-08 | Backend returns match result | Mobile shows detected student and confidence |

## 10. Implementation Checklist

- [x] Add TensorFlow Lite Flutter dependency.
- [x] Add ML Kit face detection dependency.
- [x] Add model asset path and placeholder.
- [x] Add mobile face embedding service.
- [x] Add face API data source.
- [x] Add face attendance/enrollment mobile screen.
- [x] Add app route.
- [x] Add guide dashboard entry point.
- [ ] Replace placeholder model with production `.tflite`.
- [ ] Add roster picker instead of raw UUID fields.
- [ ] Add offline queue and retry policy.
- [ ] Add widget tests with mocked embedding service and face data source.
