# KTBMS-FACE-IMP-005 — Luồng Kết Nối Phụ Huynh – Học Sinh

> **⚠ Đối chiếu code (2026-07-29):** bảng canonical là `booking_roster_students` + `face_embedding` + `parent_child_links`/`parent_links` — **KHÔNG dùng** `face_vector.student_face_profile`/`face_sample`/`face_profile` (SHARED-CORE §2 cấm tái lập). Parent liên kết học sinh qua roster (`operation_plan_id` + `roster_student_id`), có **parent face attendance authorization** gắn Operation Plan (commit gần đây). Xem `KTBMS-FACE-MEDIA-SHARED-CORE`.

> Current schema note (2026-07-15): parent/student face enrollment and revoke
> should update `booking_roster_students`, `face_sample_submissions`, and
> `face_embedding.status`. References below to `face_vector.student_face_profile`
> are legacy design notes.
> Shared core reference: `KTBMS-FACE-MEDIA-SHARED-CORE.md`.

| Field | Value |
| --- | --- |
| Document ID | `KTBMS-FACE-IMP-005` |
| Module | Parent Portal / Consent / Notification |
| Feature | Parent-child link, consent management, attendance notification |
| Version | `1.0` |
| Status | Draft |
| Date | 2026-07-08 |
| Based on | SRS UC-PAR-01–13, UC-AUTH-01, UC-NOT-01–04, BR-PAR-01–07 |

---

## 1. Mục tiêu

Tài liệu này mô tả toàn bộ luồng kết nối phụ huynh với học sinh trong VentourKids:

1. **Phụ huynh đăng ký tài khoản** (UC-AUTH-01) — qua email/Google/Facebook.
2. **Liên kết con** (UC-PAR-01) — xác minh bằng studentCode + fullName + dateOfBirth + schoolCode.
3. **Xem hồ sơ con** (UC-PAR-02) — thông tin cá nhân, trạng thái enrollment, tour sắp tới.
4. **Quản lý đồng ý** (UC-PAR-05/06/07) — face consent, media consent, tracker consent.
5. **Cung cấp ảnh khuôn mặt** (UC-PAR-12) — phụ huynh upload ảnh thay Teacher.
6. **Nhận thông báo điểm danh** (UC-NOT-01) — push khi con điểm danh.
7. **Xem lịch sử tour** (UC-PAR-13) — tổng kết mỗi tour.

---

## 2. Requirement Traceability

| Use Case | Mô tả | Actor |
| --- | --- | --- |
| UC-PAR-01 | Link Child by Verified Identifiers | Parent |
| UC-PAR-02 | View Linked Child Profile | Parent |
| UC-PAR-03 | Submit Parent Documents | Parent |
| UC-PAR-04 | View Parent Document Status | Parent |
| UC-PAR-05 | Grant or Revoke Face Consent | Parent |
| UC-PAR-06 | Grant or Revoke Media and Livestream Consent | Parent |
| UC-PAR-07 | Grant or Revoke Selected Tracker Consent | Parent |
| UC-PAR-08 | View Trip Information | Parent |
| UC-PAR-09 | View Child Incident Reports | Parent |
| UC-PAR-12 | Provide Child Face Data | Parent |
| UC-PAR-13 | View Post-Tour History | Parent |
| UC-AUTH-01 | Register Account | Parent (Guest) |
| UC-NOT-01 | View Notification List | Parent |
| UC-NOT-03 | Handle Notification Priority and Fallback | System |

---

## 3. Luồng tổng thể

```text
[Phụ huynh] Đăng ký tài khoản (UC-AUTH-01)
        |
        v
[Phụ huynh] Liên kết con bằng mã định danh (UC-PAR-01)
        |-- studentCode + fullName + dateOfBirth + schoolCode
        |
        +--> [Hợp lệ] --> Tạo ParentChildLink (ACTIVE)
        +--> [Không hợp lệ] --> HTTP 404 với thông báo lỗi
        |
        v
[Phụ huynh] Xem hồ sơ con (UC-PAR-02)
        |-- Thông tin, trạng thái enrollment, consent summary
        |
        v
[Phụ huynh] Quản lý đồng ý (UC-PAR-05/06/07)
        |-- Xem trạng thái GRANTED / PENDING / REVOKED
        |-- Yêu cầu revoke (nếu cần)
        |
        v
[Kafka] consent.events --> deactivate face_embedding ngay
        |
        v
[Phụ huynh] Nhận push notification khi con điểm danh
        |-- "Bé An đã điểm danh tại Cổng bảo tàng"
        |
        v
[Phụ huynh] Xem lịch sử tour sau khi kết thúc (UC-PAR-13)
```

---

## 4. Đăng ký và xác thực tài khoản phụ huynh

### 4.1 Đăng ký qua email

```text
POST /api/v1/auth/register
Body: { email, password, fullName, phone, role: "PARENT" }

AuthService:
  1. Kiểm tra email chưa đăng ký
  2. Rate limit: max 3 lần / 15 phút (Redis)
  3. Hash password (BCrypt)
  4. Tạo account status=PENDING_VERIFICATION
  5. Gửi OTP qua SendGrid email
    |
    v
POST /api/v1/auth/verify-otp
Body: { email, otp }
    |
    v
Account status --> ACTIVE
Kafka publish: user.registered { userId, role: PARENT }
```

### 4.2 Đăng nhập (email / OAuth)

```text
POST /api/v1/auth/login
Body: { email, password }

Response:
{
  "accessToken": "eyJ...",    -- TTL: 15 phút (JWT_ACCESS_TTL_SECONDS)
  "refreshToken": "eyJ...",   -- TTL: 7 ngày (JWT_REFRESH_TTL_SECONDS)
  "expiresIn": 900
}

OAuth2 (Google / Facebook):
  GET /oauth2/authorization/google
  GET /oauth2/authorization/facebook
  --> redirect callback --> JWT token issued
```

---

## 5. Liên kết phụ huynh với học sinh (UC-PAR-01)

### 5.1 Thông tin xác minh bắt buộc

| Trường | Mô tả | Ví dụ |
| --- | --- | --- |
| `studentCode` | Mã học sinh do trường cấp | `HS2025001` |
| `fullName` | Họ tên đầy đủ học sinh | `Nguyễn Văn An` |
| `dateOfBirth` | Ngày sinh | `2018-05-15` |
| `schoolCode` | Mã trường | `THCS-DONGDA` |

> **BR-PAR-01:** Tất cả 4 trường phải khớp chính xác với student roster đã upload bởi School Representative. So sánh tên không phân biệt hoa thường và có/không dấu tiếng Việt.

### 5.2 Luồng xác minh

```text
POST /api/v1/parents/link-child
Authorization: Bearer {parentToken}
Body: {
  "studentCode": "HS2025001",
  "fullName": "Nguyễn Văn An",
  "dateOfBirth": "2018-05-15",
  "schoolCode": "THCS-DONGDA"
}

    |
    v
ParentChildLinkService.linkChild():
  1. Tìm trường theo schoolCode
  2. SELECT student FROM roster.students
     WHERE student_code = ?
       AND school_id = ?
       AND date_of_birth = ?
       AND normalize_name(full_name) = normalize_name(?)
  3. Kiểm tra phụ huynh chưa liên kết học sinh này
  4. Kiểm tra số lượng phụ huynh <= 4 (BR-PAR-02)
  5. INSERT INTO parent_child_links
     { parent_user_id, student_id, school_id, link_status='ACTIVE' }
  6. Kafka publish: parent.events (CHILD_LINKED)

    |
    v
Response 201:
{
  "linkId": "uuid",
  "studentId": "uuid",
  "studentName": "Nguyễn Văn An",
  "schoolName": "THCS Đống Đa",
  "grade": "3A",
  "linkStatus": "ACTIVE"
}

Errors:
  404 - Không tìm thấy học sinh
  409 - Phụ huynh đã liên kết học sinh này rồi
  422 - Vượt quá 4 phụ huynh / học sinh
```

### 5.2.1 Liên kết bằng quét khuôn mặt của con

Phụ huynh có thể dùng camera để quét khuôn mặt của con trong bước kết nối tài khoản. Đây là kênh xác minh bổ sung cho trường hợp phụ huynh không nhớ đầy đủ mã học sinh hoặc muốn test nhanh bằng dữ liệu face đã được trường/teacher đăng ký trước đó.

```text
POST /api/v1/parents/link-child/face
Authorization: Bearer {parentToken}
Body: {
  "schoolCode": "THCS-DONGDA",
  "inputImageUrl": "s3://.../parent-link-scan.jpg",
  "embedding": [0.123, -0.456, ...],
  "matchThreshold": 0.80,
  "topK": 5
}

    |
    v
ParentChildLinkService.linkChildByFace():
  1. Tìm trường theo schoolCode / schoolId / schoolName
  2. Tìm `face_embedding.status = ACTIVE` trong trường bằng pgvector cosine search
  3. Nếu confidence < threshold: từ chối link, yêu cầu dùng thông tin định danh
  4. Nếu kết quả gần nhau, ambiguous: từ chối link để tránh liên kết nhầm
  5. Nếu match rõ ràng: tạo ParentChildLink ACTIVE
  6. Kafka publish: parent.events (CHILD_LINKED_BY_FACE)
  7. Ghi parent audit event với confidence và matched roster/embedding id

    |
    v
Response:
{
  "linkId": "uuid",
  "studentId": "uuid",
  "studentName": "Nguyễn Văn An",
  "schoolName": "THCS Đống Đa",
  "grade": "3A",
  "linkStatus": "ACTIVE",
  "confidence": 0.91,
  "matchedRosterStudentId": "uuid",
  "verificationMethod": "FACE_SCAN",
  "candidates": [...]
}
```

Business rule: face scan chỉ được dùng để link khi học sinh đã có enrollment/embedding `ACTIVE`. Nếu chưa có dữ liệu khuôn mặt, phụ huynh vẫn phải liên kết bằng 4 trường định danh bắt buộc.

### 5.3 Database Schema

```sql
CREATE TABLE parent_child_links (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    parent_user_id  UUID NOT NULL,   -- REFERENCES identity.users(id)
    student_id      UUID NOT NULL,   -- REFERENCES roster.students(id)
    school_id       UUID NOT NULL,
    link_status     VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
    -- ENUM: ACTIVE | REVOKED | SUSPENDED | PENDING
    linked_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    revoked_at      TIMESTAMPTZ,
    revoked_reason  TEXT,
    verified_by_system BOOLEAN NOT NULL DEFAULT true,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_parent_student UNIQUE (parent_user_id, student_id)
);

CREATE INDEX idx_parent_child_parent  ON parent_child_links (parent_user_id);
CREATE INDEX idx_parent_child_student ON parent_child_links (student_id);
```

---

## 6. Xem hồ sơ con (UC-PAR-02)

```text
GET /api/v1/parents/children/{studentId}
Authorization: Bearer {parentToken}
-- System xác minh: parent có link ACTIVE với studentId này

Response 200:
{
  "studentId": "uuid",
  "fullName": "Nguyễn Văn An",
  "displayName": "An",
  "dateOfBirth": "2018-05-15",
  "grade": "3A",
  "schoolName": "THCS Đống Đa",
  "className": "Lớp 3A",
  "teacherName": "Cô Nguyễn Thị Mai",
  "medicalNotes": "Dị ứng đậu phộng",
  "faceEnrollment": {
    "status": "ACTIVE | NOT_ENROLLED | ENROLLING | REVOKED",
    "enrolledAt": "2026-06-15T10:00:00Z"
  },
  "upcomingTour": {
    "tourId": "uuid",
    "tourName": "Tham quan Bảo tàng Dân tộc học",
    "departureDate": "2026-07-10",
    "status": "CONFIRMED"
  },
  "consentSummary": {
    "faceConsent":    "GRANTED | PENDING | REVOKED | NOT_APPLICABLE",
    "mediaConsent":   "GRANTED | PENDING | REVOKED | NOT_APPLICABLE",
    "trackerConsent": "GRANTED | PENDING | REVOKED | NOT_APPLICABLE"
  }
}
```

---

## 7. Quản lý đồng ý (UC-PAR-05/06/07)

### 7.1 Các loại consent

| Loại | Use Case | Scope | Ảnh hưởng khi REVOKE |
| --- | --- | --- | --- |
| Face Consent | UC-PAR-05 | `FACE_ATTENDANCE` | Deactivate face_embedding ngay lập tức |
| Media Consent | UC-PAR-06 | `MEDIA_AND_LIVESTREAM` | Ẩn ảnh/video của học sinh khỏi gallery |
| Tracker Consent | UC-PAR-07 | `INDIVIDUAL_TRACKER` | Hủy GPS tracker cá nhân |

> **Lưu ý SRS:** Consent được xác nhận ở cấp trường (paper form). Phụ huynh **không** tự GRANT trong app, chỉ có thể **yêu cầu REVOKE**.

### 7.2 Luồng revoke face consent

```text
PUT /api/v1/parents/children/{studentId}/consents/face
Body: { "action": "REVOKE", "reason": "Không muốn dùng nhận diện khuôn mặt" }

    |
    v
ConsentService.updateConsent():
  1. Kiểm tra parentChildLink ACTIVE
  2. UPDATE booking_roster_students enrollment/consent view state nếu cần
  3. UPDATE face_embedding SET status = 'REVOKED'
     WHERE roster_student_id = ? AND status = 'ACTIVE'
  4. INSERT audit log
  5. Kafka publish: consent.events (CONSENT_FACE_REVOKED)
     { studentId, schoolId, revokedBy: parentId, revokedAt }

    |
    v
Consumers:
  - ElasticsearchSync: update faceEnrollmentStatus='REVOKED' trong index
  - NotificationService: thông báo cho Teacher/Guide về việc revoke
```

### 7.3 Màn hình Consent Center

```
+---------------------------------------------------+
|  Consent Center — Nguyễn Văn An                  |
+---------------------------------------------------+
|  📸 Nhận diện khuôn mặt (Face Attendance)        |
|     Trạng thái: ✅ ĐÃ ĐỒNG Ý                      |
|     Xác nhận bởi: Trường THCS Đống Đa            |
|     Ngày: 01/06/2026                              |
|     [Xem chi tiết] [Yêu cầu thu hồi]             |
|                                                   |
|  📷 Ảnh & Video Tour (Media/Livestream)           |
|     Trạng thái: ✅ ĐÃ ĐỒNG Ý                      |
|     [Xem chi tiết] [Yêu cầu thu hồi]             |
|                                                   |
|  📍 Tracker GPS Cá nhân                           |
|     Trạng thái: ⚪ KHÔNG ÁP DỤNG                  |
|     (Chỉ cho học sinh cần giám sát đặc biệt)     |
+---------------------------------------------------+
```

---

## 8. Cung cấp ảnh khuôn mặt (UC-PAR-12)

Phụ huynh có thể upload ảnh học sinh thay vì Teacher trong trường hợp đặc biệt:

```text
POST /api/v1/parents/children/{studentId}/face/samples
Content-Type: multipart/form-data
Body: { image: <file>, capturedAt: "ISO-8601" }

    |
    v
ParentFaceSubmissionService:
  1. Kiểm tra consent.status = GRANTED (face)
  2. Kiểm tra parentChildLink ACTIVE
  3. Upload ảnh lên S3 --> lấy imageUrl
  4. Gọi InsightFace /embed --> embedding 512-dim
  5. Gọi FaceVectorService.enroll() với capturedBy = parentUserId
     status = ENROLLING (chờ Teacher approve)

    |
    v
Teacher cần review + confirm trước khi profile thành ACTIVE
```

---

## 9. Nhận thông báo điểm danh (UC-NOT-01)

### 9.1 Trigger thông báo

```text
Kafka Event: attendance.session.events (ATTENDANCE_SESSION_CLOSED)
    |
    v
NotificationService Consumer:
  1. Lấy danh sách học sinh trong session: { studentIds, attendanceStatus }
  2. Lấy phụ huynh có link ACTIVE:
     SELECT pcl.parent_user_id
     FROM parent_child_links pcl
     WHERE pcl.student_id IN (attended_student_ids)
       AND pcl.link_status = 'ACTIVE'
  3. Tạo notification per parent:
     {
       type: "ATTENDANCE_UPDATE",
       title: "Điểm danh đã hoàn thành",
       body: "Bé An đã được điểm danh tại Cổng bảo tàng (08:30)",
       data: { tourId, checkpointId, attendanceStatus, recordedAt }
     }
  4. Gửi qua:
     - FCM Push (Android / iOS)
     - In-app notification (notification table)
     - Email (nếu parent đăng ký email alert)
```

### 9.2 Fallback priority (UC-NOT-03)

```text
Push notification thất bại?
    --> Retry 3 lần (exponential backoff: 1s, 2s, 4s)
    --> Vẫn thất bại --> In-app notification (hiển thị khi mở app)
    --> Email fallback (nếu cấu hình)
    --> Ghi notification.events DLT cho Admin monitor
```

---

## 10. Xem thông tin tour hiện tại (UC-PAR-08)

```text
GET /api/v1/parents/children/{studentId}/tours/current
Response:
{
  "tourId": "uuid",
  "tourName": "Tham quan Bảo tàng Dân tộc học",
  "status": "ONGOING",
  "currentCheckpoint": "Vào cổng bảo tàng",
  "vehicle": {
    "busNumber": "51B-12345",
    "currentLocation": { "lat": 21.028, "lng": 105.834 }
  },
  "tourGuide": { "name": "Chị Lan", "phone": "0901111222" },
  "teacherInCharge": { "name": "Cô Mai", "phone": "0902333444" },
  "lastAttendance": {
    "checkpointName": "Vào cổng bảo tàng",
    "status": "PRESENT",
    "recordedAt": "2026-07-10T08:30:00Z"
  }
}
```

---

## 11. Xem media của con (UC-OBS-04 / UC-PAR)

```text
GET /api/v1/parents/children/{studentId}/media
Query: tourId, page=0, size=20

Điều kiện:
  - Parent có parentChildLink ACTIVE với studentId
  - Media consent = GRANTED
  - Media.moderationStatus = APPROVED
  - Media chứa studentId trong taggedStudents

Response:
{
  "total": 8,
  "media": [
    {
      "mediaId": "uuid",
      "fileUrl": "https://s3.../media/photo-1.jpg",
      "thumbnailUrl": "https://s3.../thumbs/photo-1.jpg",
      "caption": "Các bạn tham quan khu trưng bày",
      "takenAt": "2026-07-10T10:15:00Z"
    }
  ]
}
```

---

## 12. Xem lịch sử tour (UC-PAR-13)

```text
GET /api/v1/parents/children/{studentId}/tours/history
Query: page=0, size=10, year=2026

Response:
{
  "history": [
    {
      "tourId": "uuid",
      "tourName": "Tham quan Bảo tàng Dân tộc học",
      "date": "2026-07-10",
      "attendanceStatus": "PRESENT",
      "mediaCount": 12,
      "incidentCount": 0
    }
  ]
}
```

---

## 13. Kafka Events trong luồng phụ huynh

| Topic | Event Type | Publisher | Consumers |
| --- | --- | --- | --- |
| `parent.events` | `CHILD_LINKED` | ParentService | ES Sync, Notification |
| `parent.events` | `CHILD_UNLINKED` | ParentService | ES Sync |
| `consent.events` | `CONSENT_FACE_GRANTED` | ConsentService | FaceVectorService |
| `consent.events` | `CONSENT_FACE_REVOKED` | ConsentService | FaceVectorService, ES Sync |
| `consent.events` | `CONSENT_MEDIA_GRANTED` | ConsentService | MediaService |
| `consent.events` | `CONSENT_MEDIA_REVOKED` | ConsentService | MediaService, ES Sync |
| `notification.events` | `NOTIFICATION_PARENT_ATTENDANCE` | NotificationService | FCM, Email |
| `notification.events` | `NOTIFICATION_PARENT_INCIDENT` | NotificationService | FCM, Email |

---

## 14. Business Rules

| Rule ID | Nội dung |
| --- | --- |
| **BR-PAR-01** | Phải cung cấp đúng cả 4: studentCode + fullName + dateOfBirth + schoolCode |
| **BR-PAR-02** | Tối đa 4 phụ huynh liên kết 1 học sinh |
| **BR-PAR-03** | Phụ huynh chỉ xem được thông tin con khi link đang ACTIVE |
| **BR-PAR-04** | Consent quản lý ở cấp trường; phụ huynh chỉ yêu cầu revoke |
| **BR-PAR-05** | Khi face consent REVOKED: deactivate face_embedding ngay lập tức |
| **BR-PAR-06** | Phụ huynh không xem ảnh/media nếu media consent chưa GRANTED |
| **BR-PAR-07** | Push notification khi con điểm danh nếu có link ACTIVE + tour active |
| **BR-PAR-08** | Phụ huynh có thể liên kết con bằng quét khuôn mặt nếu enrollment/embedding ACTIVE và confidence đủ ngưỡng |

---

## 15. Acceptance Checklist

| ID | Scenario | Expected |
| --- | --- | --- |
| AC-PAR-01 | Phụ huynh đăng ký và xác thực OTP | Account ACTIVE |
| AC-PAR-02 | Liên kết con đúng thông tin | Link ACTIVE, xem được hồ sơ |
| AC-PAR-03 | Liên kết con sai thông tin | HTTP 404 |
| AC-PAR-04 | Liên kết quá 4 phụ huynh / học sinh | HTTP 422 |
| AC-PAR-05 | Xem hồ sơ con không link | HTTP 403 |
| AC-PAR-06 | Revoke face consent | `face_embedding.status = REVOKED` ngay lập tức |
| AC-PAR-07 | Xem ảnh tour không có media consent | HTTP 403 |
| AC-PAR-08 | Con điểm danh → phụ huynh nhận push | Push FCM trong ≤ 30s |
| AC-PAR-09 | Phụ huynh upload ảnh khuôn mặt con | status=ENROLLING, chờ Teacher approve |
| AC-PAR-10 | Phụ huynh xem lịch sử tour | Hiển thị đúng tour đã tham gia |
| AC-PAR-11 | Phụ huynh quét khuôn mặt con để liên kết | Link ACTIVE nếu confidence đạt ngưỡng và không ambiguous |
