# KTBMS-FACE-IMP-003 — Luồng Điểm Danh Khuôn Mặt (Face Attendance Flow)

> **✅ Đối chiếu code (2026-07-29):** khớp `FaceVectorController` (`/attendance/captures[/image]`, `/offline/active-tours/{tourId}/embeddings`, `/search`) + pgvector matching + `face_attendance_match_log`. Bổ sung: gác quyền `AttendanceSecurityExpressions.CAN_OPERATE_ATTENDANCE`; parent face attendance authorization gắn Operation Plan (commit gần đây). Bảng/threshold canonical: xem `KTBMS-FACE-MEDIA-SHARED-CORE`. **Cập nhật 2026-07-30 (`358e091`):** `attendance_sessions` nay gắn **`operation_plan_item_id`**; `StartAttendanceSessionRequest` **bắt buộc `planItemId`** (validate `tourId`/`checkpointId` khớp plan-item) → planned↔actual (`PlanItemExecutionSummary`, xem `KTBMS-OPPLAN-EDS-002` §2.5).

> Current schema note (2026-07-15): attendance face matching should use
> `booking_roster_students` and `face_embedding.roster_student_id`. References
> below to `face_vector.student_face_profile`/`face_sample` are legacy design
> notes and should not drive new migrations.
> Shared core reference: `KTBMS-FACE-MEDIA-SHARED-CORE.md`.

| Field | Value |
| --- | --- |
| Document ID | `KTBMS-FACE-IMP-003` |
| Module | Face Vector / Attendance |
| Feature | Attendance workflow: enrollment → capture → review → override → close |
| Version | `1.0` |
| Status | Draft |
| Date | 2026-07-08 |
| Based on | `KTBMS-FACE-IMP-001`, `KTBMS-FACE-IMP-002`, SRS UC-ATT-01–05, UC-TEA-03, UC-GUI-02 |

---

## 1. Mục tiêu

Tài liệu này mô tả toàn bộ luồng điểm danh khuôn mặt trong VentourKids, bao gồm:

- **Giai đoạn 1 — Đăng ký khuôn mặt** (Face Enrollment): Teacher upload/chụp ảnh học sinh, InsightFace trích xuất embedding, lưu vào pgvector.
- **Giai đoạn 2 — Bắt đầu phiên điểm danh** (UC-ATT-01): Tạo session tại checkpoint.
- **Giai đoạn 3 — Chụp & nhận diện** (UC-ATT-02): Mobile gửi embedding, backend tìm kiếm cosine similarity.
- **Giai đoạn 4 — Xem xét kết quả** (UC-ATT-03): Teacher review MATCHED / LOW_CONFIDENCE / NOT_MATCHED.
- **Giai đoạn 5 — Override thủ công** (UC-ATT-04): Giáo viên sửa kết quả với lý do.
- **Giai đoạn 6 — Đóng phiên** (UC-ATT-05): Lock session, publish Kafka event.

---

## 2. Requirement Traceability

| Use Case | Mô tả | Actors |
| --- | --- | --- |
| UC-ATT-01 | Start Checkpoint Attendance | Teacher, Tour Guide |
| UC-ATT-02 | Capture Face Attendance | Teacher, Tour Guide |
| UC-ATT-03 | Review Face Attendance Results | Teacher, Tour Guide |
| UC-ATT-04 | Override Attendance Manually | Teacher, Tour Guide |
| UC-ATT-05 | Close Attendance Session | Teacher, Tour Guide |
| UC-TEA-03 | Register Student Face Data | Teacher |
| UC-GUI-02 | Confirm Manual Attendance | Tour Guide |
| UC-PAR-05 | Grant or Revoke Face Consent | Parent (xem trạng thái) |
| UC-FLD-01 | Save Offline Field Operation | Teacher, Tour Guide |

---

## 3. Luồng tổng thể

```text
[Teacher/Guide] --> Bắt đầu phiên điểm danh tại checkpoint
        |
        v
UC-ATT-01: POST /api/v1/attendance/sessions/start
        |
        v
UC-ATT-02: Mobile chụp ảnh --> local ONNX InsightFace-compatible embedding
        |       --> POST /api/v1/face/attendance/captures
        |       --> Backend: pgvector cosine search (`face_embedding`)
        |
        +--> confidence >= 0.72  --> MATCHED (tự động đánh dấu có mặt)
        |
        +--> 0.50–0.72           --> LOW_CONFIDENCE (Teacher xác nhận)
        |
        +--> < 0.50 / không có  --> NOT_MATCHED (override thủ công)
        |
        v
UC-ATT-03: Review results
        |
        v
UC-ATT-04: Manual override (nếu cần) --> audit log bắt buộc
        |
        v
UC-ATT-05: Close session
        |
        v
Kafka publish: attendance.session.events (SESSION_CLOSED)
        |
        +--> NotificationService  --> Push cho phụ huynh
        +--> ElasticsearchSync    --> Index kết quả
        +--> ReportService        --> Cập nhật báo cáo tour
```

---

## 4. Giai đoạn 1 — Đăng ký khuôn mặt (Face Enrollment)

### 4.1 Điều kiện tiên quyết

| Điều kiện | Nguồn xác minh |
| --- | --- |
| Consent đã được trường xác nhận | Consent/enrollment state on the current roster/authorization records |
| Teacher được gán vào tour/lớp | `operation.tour_assignment` hoặc tương đương |
| Ảnh đã upload lên S3/Supabase | `document_metadata` and `booking_roster_students.profile_image_url` |

### 4.2 Luồng đăng ký chi tiết

```text
Teacher [Mobile]
    |
    | 1. Chọn học sinh từ danh sách được gán
    | 2. Chụp ảnh / chọn từ thư viện (image_picker)
    | 3. ML Kit xác minh đúng 1 khuôn mặt
    | 4. Local ONNX tạo embedding 512-dim bằng model InsightFace-compatible
    |
    v
POST /api/v1/face/enrollments
Body:
{
  "studentId": "uuid",
  "schoolId": "uuid",
  "imageUrl": "s3://ventourkids-bucket/faces/uuid-student.jpg",
  "storageProvider": "S3",
  "embedding": [0.123, -0.456, ...],  -- 512 floats
  "modelName": "InsightFace",
  "modelVersion": "buffalo_l",
  "qualityScore": 0.92,
  "blurScore": 0.05,
  "brightnessScore": 0.87,
  "pose": "FRONTAL",
  "primaryEmbedding": true,
  "consentRecordId": "uuid-consent",
  "capturedAt": "2026-07-08T10:00:00Z",
  "accepted": true
}

    |
    v
FaceVectorService.enroll():
  1. Kiểm tra consent và roster student hiện hành
  2. Lưu metadata ảnh vào document_metadata, không lưu binary ảnh trong DB
  3. UPDATE booking_roster_students.profile_image_url nếu là ảnh đại diện
  4. INSERT/UPDATE face_embedding (roster_student_id, embedding::vector, is_primary=true, status='ACTIVE')
  5. INSERT elasticsearch_sync_outbox nếu cần đồng bộ search
    |
    v
Response:
{
  "profileId": "uuid",
  "sampleId": "uuid",
  "embeddingId": "uuid",
  "status": "ACTIVE",
  "embeddingDimension": 512
}
```

### 4.3 Trạng thái FaceProfile

```text
NOT_ENROLLED
     |-- Teacher gọi /enrollments (accepted=true, embedding đủ chất lượng)
     v
ENROLLING
     |-- InsightFace trả embedding thành công + lưu vào pgvector
     v
ACTIVE  <---- Teacher re-enroll (cập nhật thêm sample)
     |-- Phụ huynh revoke consent
     v
REVOKED / SUSPENDED
     |-- Admin / Retention policy
     v
DELETED (anonymized)
```

---

## 5. Giai đoạn 2 — Bắt đầu phiên điểm danh (UC-ATT-01)

```text
Teacher/Guide [Mobile]
    |
    | 1. Chọn checkpoint từ itinerary
    | 2. Nhấn "Bắt đầu điểm danh"
    |
    v
POST /api/v1/attendance/sessions/start
Body:
{
  "tourId": "uuid",
  "checkpointId": "uuid",
  "sessionType": "FACE",
  "groupIds": ["uuid"]  -- optional
}

    |
    v
AttendanceSessionService.startSession():
  1. Kiểm tra tour.status = ONGOING
  2. Kiểm tra actor được gán vào tour
  3. Tạo AttendanceSession { status: OPEN, startedAt: now() }
  4. Load danh sách học sinh từ roster

    |
    v
Response:
{
  "sessionId": "uuid",
  "checkpointId": "uuid",
  "status": "OPEN",
  "studentCount": 25
}
```

---

## 6. Giai đoạn 3 — Chụp & nhận diện (UC-ATT-02)

### 6.1 Luồng chi tiết

```text
Camera [Mobile]
    |
    | 1. Chụp ảnh thực tế tại checkpoint
    | 2. ML Kit detect face (google_mlkit_face_detection)
    | 3. Local ONNX extract embedding 512-dim (InsightFace-compatible)
    |
    v
POST /api/v1/face/attendance/captures
Body:
{
  "tourId": "uuid",
  "schoolId": "uuid",
  "checkpointId": "uuid",
  "attendanceSessionId": "uuid",
  "inputImageUrl": "s3://...",
  "embedding": [...512 floats...],
  "matchThreshold": 0.72,
  "topK": 5
}

    |
    v
FaceVectorService.captureAttendance():
  1. Validate embedding (không null, không NaN/Inf)
  2. searchSimilar() -- pgvector cosine query:
     SELECT fp.student_id, fp.id,
            (1 - (fe.embedding <=> ?::vector)) AS confidence
     FROM public.face_embedding fe
     JOIN public.booking_roster_students brs ON brs.id = fe.roster_student_id
     WHERE brs.school_id = ?
       AND fe.status = 'ACTIVE'
     ORDER BY fe.embedding <=> ?::vector
     LIMIT 5;

  3. Đánh giá ngưỡng:
     - confidence >= 0.72  --> result = MATCHED
     - confidence >= 0.50  --> result = LOW_CONFIDENCE
     - không có kết quả   --> result = NOT_MATCHED / MANUAL_REQUIRED

  4. Lưu face_attendance_match_log (FaceAttendanceMatchLog entity)
  5. INSERT elasticsearch_sync_outbox (FACE_ATTENDANCE_CAPTURED)
    |
    v
Response:
{
  "logId": "uuid",
  "result": "MATCHED | LOW_CONFIDENCE | NOT_MATCHED | MANUAL_REQUIRED",
  "detectedStudentId": "uuid | null",
  "confidence": 0.94,
  "processingTimeMs": 45,
  "candidates": [{ studentId, faceProfileId, confidence, distance }]
}
```

### 6.2 Bảng quyết định confidence

| Confidence | Kết quả | Hành động |
| --- | --- | --- |
| `>= 0.72` | **MATCHED** | Tự động đánh dấu PRESENT |
| `0.50 – 0.72` | **LOW_CONFIDENCE** | Hiển thị để Teacher xác nhận |
| `< 0.50` hoặc không có | **NOT_MATCHED** | Teacher phải override thủ công |
| InsightFace offline | **MANUAL_REQUIRED** | Điểm danh thủ công hoàn toàn |

---

## 7. Giai đoạn 4 — Xem xét kết quả (UC-ATT-03)

### 7.1 API lấy danh sách kết quả

```text
GET /api/v1/attendance/sessions/{sessionId}/results

Response:
{
  "sessionId": "uuid",
  "status": "OPEN",
  "summary": { "total": 25, "present": 22, "pending": 3 },
  "records": [
    {
      "studentId": "uuid",
      "studentName": "Nguyễn Văn An",
      "status": "PRESENT",
      "method": "FACE_RECOGNITION",
      "confidence": 0.94
    },
    {
      "studentId": "uuid",
      "studentName": "Lê Văn Cường",
      "status": "PENDING",
      "method": "LOW_CONFIDENCE",
      "confidence": 0.65,
      "candidates": [...]
    }
  ]
}
```

### 7.2 Giao diện review (mô phỏng)

```
+------------------------------------------------------------+
|  Attendance Review — Checkpoint: Khởi hành buổi sáng      |
|  Session: #sess-001 | Đang mở                             |
+------------------------------------------------------------+
|  [✓] Nguyễn Văn An     0.94 MATCHED (auto)               |
|  [✓] Trần Thị Bình     0.87 MATCHED (auto)               |
|  [?] Lê Văn Cường      0.65 LOW_CONFIDENCE               |
|       [Xác nhận có mặt] [Từ chối - chọn lại]            |
|  [✗] Phạm Thị Dung     0.00 NOT_MATCHED                  |
|       [Đánh dấu vắng] [Tìm theo tên]                    |
+------------------------------------------------------------+
|  22 nhận diện | 3 cần xác nhận      [Đóng phiên]         |
+------------------------------------------------------------+
```

---

## 8. Giai đoạn 5 — Override thủ công (UC-ATT-04)

```text
Teacher nhấn "Override"
    |
    v
PUT /api/v1/attendance/sessions/{sessionId}/records/{studentId}/override
Body:
{
  "finalStatus": "PRESENT | ABSENT | LATE",
  "reason": "Ảnh không rõ nét, xác nhận trực tiếp"
}

    |
    v
Hệ thống:
  1. Cập nhật AttendanceRecord.finalStatus
  2. Ghi AuditLog: { actor, timestamp, studentId, sessionId, reason }
  3. Kafka publish: attendance.record.events (RECORD_OVERRIDDEN)
```

**Business Rules Override:**

| Rule | Nội dung |
| --- | --- |
| Bắt buộc nhập lý do | `reason` không được để trống |
| Audit đầy đủ | Ghi actor, timestamp, lý do, studentId, sessionId |
| Không override session CLOSED | HTTP 409 nếu session đã đóng |
| Chỉ actor trong tour | HTTP 403 nếu không thuộc tour đang diễn ra |

---

## 9. Giai đoạn 6 — Đóng phiên (UC-ATT-05)

```text
Teacher/Guide nhấn "Đóng phiên"
    |
    v
POST /api/v1/attendance/sessions/{sessionId}/close

    |
    v
AttendanceSessionService.closeSession():
  1. Kiểm tra: không còn record PENDING
  2. UPDATE AttendanceSession.status = CLOSED, closedAt = now()
  3. Tạo summary { total, present, absent, late, overridden }

    |
    v
Kafka publish: attendance.session.events
Topic payload:
{
  "eventType": "ATTENDANCE_SESSION_CLOSED",
  "sessionId": "uuid",
  "tourId": "uuid",
  "checkpointId": "uuid",
  "schoolId": "uuid",
  "closedAt": "ISO-8601",
  "closedBy": "actor-uuid",
  "summary": { "total": 25, "present": 23, "absent": 2 }
}

    |
    +--> NotificationService Consumer
    |      - Gửi push cho phụ huynh: "Bé An đã điểm danh rồi"
    |
    +--> ElasticsearchSyncConsumer
    |      - Index kết quả vào ventourkids-students
    |
    +--> ReportService Consumer
           - Cập nhật báo cáo tour
```

---

## 10. Offline Mode (UC-FLD-01)

Khi mất kết nối mạng trong quá trình điểm danh:

```text
Mobile [Offline]
    |
    | Lưu cục bộ (SQLite / Hive):
    |   { checkpointId, studentId, result, timestamp, actorId }
    |
    v
Kết nối lại mạng
    |
    v
POST /api/v1/offline/sync
Body: { records: [...] }

    |
    v
System:
  - Xử lý theo thứ tự timestamp
  - Đánh dấu CONFLICT nếu session đã CLOSED trước đó
  - Ghi audit log cho từng record được sync
```

---

## 11. Kafka Events Summary

| Topic | Event Type | Publisher | Consumers |
| --- | --- | --- | --- |
| `face.events` | `FACE_ENROLLMENT_SAVED` | FaceVectorService | ES Sync, Notification |
| `face.events` | `FACE_ATTENDANCE_CAPTURED` | FaceVectorService | AttendanceService |
| `attendance.session.events` | `ATTENDANCE_SESSION_STARTED` | AttendanceService | Dashboard, ES Sync |
| `attendance.session.events` | `ATTENDANCE_SESSION_CLOSED` | AttendanceService | Notification, Report |
| `attendance.record.events` | `RECORD_OVERRIDDEN` | AttendanceService | AuditLog, ES Sync |

---

## 12. Error Handling

| Tình huống | Xử lý |
| --- | --- |
| InsightFace service down | result = MANUAL_REQUIRED, log WARNING |
| Không detect được khuôn mặt | HTTP 200 + result = MANUAL_REQUIRED |
| pgvector timeout | Fallback result = MANUAL_REQUIRED, ghi log |
| Kafka không kết nối | Giữ trong outbox table, relay scheduler retry sau |
| Ảnh blur (blur_score cao) | Cảnh báo trong response, cho phép retry |
| Session đã CLOSED, override muộn | HTTP 409 Conflict |

---

## 13. Acceptance Checklist

| ID | Scenario | Expected |
| --- | --- | --- |
| AC-ATT-01 | Teacher bắt đầu session | Session OPEN, studentCount đúng |
| AC-ATT-02 | Ảnh rõ, confidence 0.94 | result = MATCHED, đánh dấu PRESENT auto |
| AC-ATT-03 | Ảnh mờ, confidence 0.65 | result = LOW_CONFIDENCE, yêu cầu confirm |
| AC-ATT-04 | Không nhận diện được | result = NOT_MATCHED, chờ override |
| AC-ATT-05 | Override không có lý do | HTTP 400 validation error |
| AC-ATT-06 | Override thành công | Audit log được ghi, Kafka event published |
| AC-ATT-07 | Đóng session | status = CLOSED, summary đúng, notifications sent |
| AC-ATT-08 | Override sau khi session CLOSED | HTTP 409 Conflict |
| AC-ATT-09 | InsightFace offline | result = MANUAL_REQUIRED, không crash |
| AC-ATT-10 | Offline sync | Records được sync khi online, conflict được xử lý |

---

## 🔗 NOTE THÊM MỚI (2026-07-30) — INTEGRATION: Attendance trong tay Tour Guide, đúng phạm vi

> **Mục đích:** để HDV điểm danh trơn tru trong lúc vận hành — theo lớp/xe, phiên bắt buộc + phát sinh — và **chỉ điểm danh cho chuyến/xe mình phụ trách**. Hub: Operation Plan (`KTBMS-OPPLAN-EDS-002` §NOTE).

### Việc phải làm Ở PHÍA ATTENDANCE / FACE (module này)
1. **Siết SCOPE theo HDV (khoảng trống C — mục tiêu 7):** hiện `CAN_OPERATE_ATTENDANCE` chỉ kiểm **role** (`ATTENDANCE_OPERATE` hoặc HDV/TEACHER/...) → một HDV có thể điểm danh cho **tour bất kỳ**. Cần thêm kiểm tra **"HDV được gán vào tour/xe này"** (mẫu chuẩn: `LivestreamAccessService.assertCanStartGuide` — so `guideProfile.id == vehicle.tourGuideProfileId`). Áp cho: `sessions/start`, `captures`, `results`, `close`, `offline/sync`.
2. **Phiên bắt buộc vs phát sinh (mục tiêu 4):**
   - **Bắt buộc** = `operation_plan_item` kind ATTENDANCE `required=true` (tự seed mỗi chặng). `StartAttendanceSessionRequest.planItemId` đã bắt buộc ✅.
   - **Phát sinh thêm** = tạo plan-item ad-hoc (`POST /operation-plans/{planId}/plan-items` kind ATTENDANCE, `required=false`) rồi start session. Cần đảm bảo HDV được phép tạo plan-item ad-hoc **trong phạm vi plan mình phụ trách** (phối hợp quyền với OPPLAN).
3. **Theo lớp / theo xe (mục tiêu 4):** `active-tours/{tourId}/students` cần hỗ trợ lọc **theo xe** (`operation_vehicle`) và **theo lớp** (`normalized_class_name`) để HDV chọn nhanh phạm vi điểm danh. ⚠ xác nhận API list đã có filter theo lớp chưa.
4. **Auto-close khi plan COMPLETE:** nghe `OperationPlanCompletedEvent` → chốt/khoá các session còn mở của plan (không cho điểm danh sau khi kết thúc tour).
5. **Cấp dữ liệu cho Incident (P0) + đối soát (P1):**
   - API "attendance gần nhất theo `rosterStudentId`" cho Incident điền `ATTENDANCE_SNAPSHOT`.
   - Khi `closeSession` mà **lệch sĩ số** (PRESENT face vs roster ACTIVE của phạm vi) → phát `AttendanceMismatchEvent(tourId, checkpointId, missingStudentIds)` để Incident tự tạo `LOST_STUDENT` (xem `EDS-INCIDENT-001` §NOTE).
6. **G-FACE (readiness):** cấp API "tỷ lệ roster đã có `face_embedding` ACTIVE theo tour" để OPPLAN thêm gate `G-FACE` (đủ độ phủ enroll mới cho READY).

### ⚠️ 3 BƯỚC BẮT BUỘC trước khi code phần integration này
1. **Đọc lại code attendance/face hiện tại của bạn trên nhánh** và **so sánh với note này** — liệt kê: scope hiện chỉ theo role hay đã theo assignment, filter theo lớp/xe có chưa, đối soát sĩ số có chưa, listener plan-complete có chưa.
2. **So sánh với kế hoạch develop của bạn** — phần scope + đối soát + snapshot này khớp/xung đột/bổ sung gì với backlog?
3. **Phân tích kỹ note integration** và **cho ý kiến đánh giá**: rủi ro bảo mật khi chưa scope theo HDV, độ khó đối soát face-count vs roster, thứ tự làm, phối hợp OPPLAN/Incident, ước lượng công sức. Gửi đánh giá rồi mới code.
