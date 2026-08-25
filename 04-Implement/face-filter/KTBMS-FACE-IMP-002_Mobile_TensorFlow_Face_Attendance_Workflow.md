# KTBMS-FACE-IMP-002 - Mobile Local ONNX Face Attendance Workflow

> **⚠ Đối chiếu code (2026-07-29):** model canonical là **InsightFace ONNX 512-dim `buffalo_l`** (SHARED-CORE §3) — mobile phải xuất embedding **InsightFace-compatible 512-dim** (không phải mobilefacenet 192-dim của bản kế hoạch cũ `photoAlbum-mobilefacenet192-worker-plan`). **Mobile upload parity:** mobile có thể GỬI ẢNH để server tính embedding (`POST /api/v1/face/enrollments/image`, `/attendance/captures/image`) HOẶC gửi embedding on-device (`POST /enrollments` JSON) — cả 2 phải cùng không gian 512-dim. *(mobile Flutter + insightface-service Python ngoài phạm vi đối chiếu này.)*

> **⚠ Đối chiếu code (2026-08-21) — vá lỗi pipeline camera/detection Android, xác nhận trên thiết
> bị thật (log `[FaceTiming]`/`[FaceScan]`, không phải suy đoán):**
> - **Độ phân giải camera** (`live_face_capture_panel.dart::_startCamera()`): trước đây thử
>   `ResolutionPreset.low` trước (log xác nhận ra ảnh 240x320 — quá nhỏ để ML Kit định landmark ổn
>   định), lý do ban đầu là né lỗi CameraX "no supported surface combination" khi kết hợp
>   `ImageAnalysis` (stream) + `ImageCapture`. Từ khi Android bị rollback hẳn về vòng lặp chụp tĩnh
>   định kỳ (không còn dùng `startImageStream`, xem điểm tiếp theo), rủi ro đó không còn áp dụng —
>   đã đổi thứ tự thử thành `medium` trước, `low` chỉ còn là phương án cuối.
> - **`_startScanLoop()` — đã thử bật `startImageStream` cho Android (né §6.3 cũ), rồi ĐẢO NGƯỢC
>   sau khi lộ lỗi thật trên máy:** ảnh từ stream khiến vùng nhận diện bị lệch tâm (phải đưa mặt
>   lệch trái-trên mới bắt được) và chập chờn ổn định/mất ngay sau đó — nguyên nhân là
>   `controller.value.deviceOrientation` (dùng để tính góc xoay ảnh cho ML Kit) không ổn định
>   trên CameraX Android trong thực tế, khác hẳn đường `takePicture()`→JPEG (đọc góc xoay từ EXIF,
>   tin cậy). Android hiện **quay lại vĩnh viễn** vòng lặp chụp tĩnh (không còn là "chưa làm", mà
>   là "đã thử, không dùng được, quay lại có chủ đích") — §6.3 của `IMP-007` nên coi là đã trả lời.
> - **Bug EXIF orientation bake-2-lần**: `assessImage()`/`createEmbedding()` từng để ML Kit tự đọc
>   EXIF của file gốc (có thể chưa bake) trong khi phần code tính `imageWidth`/`imageHeight` lại tự
>   bake riêng — 2 bên không đảm bảo cùng hệ quy chiếu (pitfall đã biết của `camera` plugin, xem
>   flutter/flutter#28180/#35334/#153667) → landmark/vector méo. Sửa bằng `_bakeOrientationOnce()`
>   dùng chung 1 lần, cả ML Kit lẫn code tự tính đều đọc từ ảnh đã bake sẵn.
> - **Khung theo dõi mặt không bao giờ hiện** — không phải lỗi camera/ML Kit, mà lỗi Flutter
>   framework thật: `AnimatedPositioned` phải là con trực tiếp của `Stack`, code cũ đặt nó trong
>   `LayoutBuilder` (chen giữa `Stack` cha) → Flutter từ chối render, im lặng không báo UI. Đã sửa
>   bằng cách lồng thêm 1 `Stack` bên trong `LayoutBuilder`.
> - **Bỏ upscale-lên-720px** trong `normalizeJpegForUpload()` — không còn ý nghĩa vì (a) ảnh luôn
>   bị crop xuống 112x112 trước khi vào model dù gốc to hay nhỏ, (b) ảnh không còn gửi lên server
>   nữa (xem `IMP-007` — fallback ảnh đã tắt) nên không cần kích thước tối thiểu để hiển thị.
>
> Chi tiết đầy đủ + phần rollout/Kafka liên quan: xem `KTBMS-FACE-IMP-007` (khối "Đối chiếu code
> 2026-08-21").

> Current implementation direction (2026-07-15): mobile attendance should use
> local InsightFace-compatible ONNX inference and the shared face core described
> in `KTBMS-FACE-MEDIA-SHARED-CORE.md`. Existing TensorFlow Lite references and
> `mobile_face_embedding.tflite` are legacy placeholders unless the model is
> proven to produce embeddings compatible with the same InsightFace vector space.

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
and performing face-assisted attendance using on-device ONNX inference.

The mobile app captures a face image, validates that exactly one face is
visible, creates a face embedding locally with an InsightFace-compatible ONNX model, and
sends only the embedding and operational metadata to the backend. The backend
stores enrollment vectors, searches nearest enrolled faces, and writes
attendance match logs.

## 2. Functional Scope

### In Scope

- Add an ONNX Runtime-compatible inference layer to the Flutter mobile app.
- Detect one face in the selected/captured image before inference.
- Generate a local face embedding from an InsightFace-compatible `.onnx` model.
- Register a student's face embedding through `/api/v1/face/enrollments`.
- Capture face-assisted attendance through `/api/v1/face/attendance/captures`.
- Show success/error states on the mobile screen.
- Keep biometric matching and audit records on the backend.

### Out of Scope

- Training a face recognition model.
- Bundling a production ONNX face model in this repository.
- Offline attendance queue synchronization.
- Parent-facing biometric management.

## 3. Mobile Dependencies

The mobile app should use:

```yaml
# Choose the approved Flutter ONNX Runtime binding/version for the mobile app.
# Existing tflite_flutter usage is legacy until the ONNX migration lands.
google_mlkit_face_detection: ^0.13.2
image_picker: ^1.2.2
image: ^4.8.0
```

Source references:

- ONNX Runtime provides local model inference on device.
- `google_mlkit_face_detection` detects faces before embedding generation.
- `image_picker` captures/selects a still image.
- `image` crops and resizes the detected face for model input.

## 4. Model Asset

Expected asset path:

```text
05-Development/ventourkid-mobile/assets/models/insightface_mobile.onnx
```

The existing `mobile_face_embedding.tflite` file is a placeholder from the old
draft. It must not be treated as production unless it is validated against the
same InsightFace embedding space used by the server.

Required model contract:

- Input: aligned RGB face crop using the same landmarks/preprocessing contract
  as server InsightFace.
- Input normalization: same as the exported ONNX model expects.
- Output tensor: flat 512-d face embedding.
- Output normalization: L2-normalized before local match or backend submit.
- Backend vectors must use the same model/preprocessing version for enrollment,
  attendance, and group-photo media matching.

Current mobile metadata:

```text
modelName=InsightFace
modelVersion=buffalo_l-mobile-onnx-v1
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
Local ONNX model creates embedding
        |
        v
POST /api/v1/face/enrollments
        |
        v
Backend stores profile image metadata and `face_embedding`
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
  "modelName": "InsightFace",
  "modelVersion": "buffalo_l-mobile-onnx-v1",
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
Local ONNX model creates embedding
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
| Model required | Show a clear configuration error when the `.onnx` file is invalid |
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

- [ ] Add approved Flutter ONNX Runtime dependency.
- [x] Add ML Kit face detection dependency.
- [x] Add model asset path and placeholder.
- [x] Add mobile face embedding service.
- [x] Add face API data source.
- [x] Add face attendance/enrollment mobile screen.
- [x] Add app route.
- [x] Add guide dashboard entry point.
- [ ] Replace placeholder model with production InsightFace-compatible `.onnx`.
- [ ] Add roster picker instead of raw UUID fields.
- [ ] Add offline queue and retry policy.
- [ ] Add widget tests with mocked embedding service and face data source.
