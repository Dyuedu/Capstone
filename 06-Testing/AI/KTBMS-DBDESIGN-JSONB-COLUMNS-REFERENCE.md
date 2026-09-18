# Tài liệu tham chiếu: Các cột `jsonb` trong `scripts/public_backup.sql`

> Nguồn: `pg_dump` schema + data thực tế trong `scripts/public_backup.sql` (dump ngày 2026-08-11, PostgreSQL 17.6), đối chiếu với entity/DTO trong `05-Development/ventourkid-api/src/main/java`.
> Phạm vi: liệt kê **toàn bộ** cột kiểu `jsonb` trong schema `public`, table nào dùng, dùng để lưu gì, và cấu trúc dữ liệu bên trong (kèm ví dụ thật lấy từ dữ liệu seed/demo trong file dump).
> Lưu ý: một số cột tên có vẻ là JSON (`incident_reports.affected_student_ids`, `incident_reports.last_tracker_snapshot`) nhưng thực chất là kiểu `text` chứa chuỗi JSON tự serialize — **không** phải `jsonb` thật, nên không liệt kê ở đây.

Tổng cộng: **26 bảng**, **~50 cột** `jsonb`.

---

## Mục lục

1. [Đa ngôn ngữ (i18n)](#1-đa-ngôn-ngữ-i18n)
2. [Nội dung & tương tác xã hội](#2-nội-dung--tương-tác-xã-hội)
3. [Booking & Hợp đồng](#3-booking--hợp-đồng)
4. [Vận hành chuyến đi (Operation Plan)](#4-vận-hành-chuyến-đi-operation-plan)
5. [Theo dõi GPS & Sự cố (Tracking / Incident)](#5-theo-dõi-gps--sự-cố-tracking--incident)
6. [Consent / Ủy quyền phụ huynh](#6-consent--ủy-quyền-phụ-huynh)
7. [Phân quyền & hồ sơ người dùng](#7-phân-quyền--hồ-sơ-người-dùng)
8. [Hệ thống (audit / policy / notification)](#8-hệ-thống-audit--policy--notification)
9. [Cột chưa dùng trong code](#9-cột-chưa-dùng-trong-code)

---

## 1. Đa ngôn ngữ (i18n)

Pattern lặp lại ở 4 bảng: mỗi cột `<field>_i18n` lưu **object phẳng 1 cấp**, key là mã ngôn ngữ (`en`, `ko`, `vi`), value là bản dịch chuỗi của field gốc cùng tên (không dấu key `<field>` mà bỏ hậu tố `_i18n`). Mặc định `{}` khi chưa dịch — FE fallback về cột gốc tiếng Việt (không dấu `_i18n`) khi thiếu key.

| Bảng | Cột | Field gốc tương ứng |
|---|---|---|
| `activity_templates` | `name_i18n`, `description_i18n`, `learning_objective_i18n` | `name`, `detail`, (không có field mô tả mục tiêu học tập riêng — chỉ tồn tại ở bản dịch) |
| `destinations` | `name_i18n`, `address_i18n` | `destination_name`, `address` |
| `tour_packages` | `name_i18n`, `target_grade_i18n`, `description_i18n` | `name`, `target_grade`, `description` |
| `blog_posts` | `title_i18n`, `excerpt_i18n`, `content_i18n` | `title`, `excerpt`, `content` (bản `content_i18n` giữ nguyên HTML) |

**Ví dụ thật** (`destinations.name_i18n` / `address_i18n`):
```json
// name_i18n
{"en": "Bao tang Dan toc hoc Viet Nam", "ko": "Bao tang Dan toc hoc Viet Nam", "vi": "Bao tang Dan toc hoc Viet Nam"}
// address_i18n
{"en": "Duong Nguyen Van Huyen, phuong Nghia Do, Ha Noi", "ko": "...", "vi": "..."}
```

**Ví dụ thật** (`tour_packages.target_grade_i18n` — trường hợp bản dịch khác nhau thật sự, không chỉ copy tiếng Việt):
```json
{"en": "Grade 1 - Grade 12", "ko": "1학년 - 12학년", "vi": "Khối 1 - Khối 12"}
```

**Ghi chú:** phần lớn dữ liệu seed chỉ copy y nguyên chuỗi gốc vào cả 3 key (chưa dịch thật) — trừ `target_grade_i18n` có bản dịch Hàn thật. Không có ràng buộc DB nào bắt buộc đủ 3 key.

---

## 2. Nội dung & tương tác xã hội

### 2.1 `blog_posts.media` — `jsonb[]`, default `[]`
Danh sách media (ảnh/video) đính kèm bài blog. Không có DTO cố định ở entity (`List<Map<String,Object>>` tự do) — shape do `BlogPostServiceImpl` quyết định khi ghi. Toàn bộ dữ liệu seed hiện tại đều là `[]` (bài blog demo nhúng ảnh trực tiếp trong `content` HTML thay vì dùng cột này).

### 2.2 `blog_posts.interactions` — `jsonb` object, default `{}`
```json
{
  "likes": [ { "accountId": "uuid", "likedAt": "2026-08-05T15:45:02.14Z" } ],
  "comments": [ { "id": "uuid", "accountId": "uuid", "authorName": "...", "content": "...", "createdAt": "..." } ]
}
```
Nguồn: `BlogPostServiceImpl` (`interactions.put("likes", likes)`, `interactions.put("comments", comments)`).

### 2.3 `tour_media.interactions` — `jsonb` object, default `jsonb_build_object('likes','[]','comments','[]')`
Cùng shape với `blog_posts.interactions` (like/comment trên 1 ảnh/video của chuyến đi). Ví dụ thật:
```json
{"likes": [{"likedAt": "2026-08-05T15:45:02.143204600Z", "accountId": "acf3b91f-c96a-5080-ac9c-e9c955421499"}], "comments": []}
```

### 2.4 `tour_media.face_matches` — `jsonb[]`, default `[]` — ⚠️ **cột legacy**
Ban đầu lưu kết quả nhận diện khuôn mặt trên media (matched student). **Đã bị thay thế bởi bảng riêng `media_face_matches`** (id, media_id, student_id, confidence, bounding_box, provider, match_status...). `TourMediaSchemaCompatibilityRunner` chạy lúc khởi động app sẽ tự động migrate dữ liệu cũ từ `tour_media.face_matches` sang bảng `media_face_matches` rồi để cột này rỗng. Toàn bộ seed data hiện là `[]`.

### 2.5 `livestream_sessions.interactions` — `jsonb[]`, default `[]`
Khác 2 bảng trên: đây là **mảng phẳng các sự kiện chat** trong phiên live, không tách likes/comments:
```json
[{"id": "uuid", "type": "CHAT", "userId": "uuid", "payload": "đẹp trai", "createdAt": "2026-08-06T22:36:08.63Z", "sessionId": "uuid", "senderName": "Phụ huynh", "senderRole": "PARENT"}]
```

---

## 3. Booking & Hợp đồng

### 3.1 `booking_versions.vehicles` — `jsonb[]`, default `[]`
Dòng phương tiện đề xuất trong 1 phiên bản báo giá. Bảng riêng `booking_version_vehicles` đã bị **drop** — dữ liệu nay lưu hoàn toàn trong JSONB, map với class `BookingVersionVehicle` (`@JsonIgnoreProperties(ignoreUnknown = true)`):
```json
{ "id": "uuid", "vehicleType": "string", "quantity": 1, "note": "string", "sortOrder": 0 }
```
(Seed data hiện tại toàn `[]` — số xe được chốt qua `booking_versions.number_of_vehicles`/`vehicle_type` dạng cột phẳng thay vì mảng này.)

### 3.2 `booking_versions.additional_items` — `jsonb[]`, default `[]`
Hạng mục phụ thu (ví dụ: vé tham quan thêm, bảo hiểm...). Map với `BookingAdditionalItem`:
```json
{ "id": "uuid", "name": "string", "quantity": 1, "unitPrice": 100000.00 }
```

### 3.3 `booking_versions.itinerary` — `jsonb[]`, default `[]`
Lịch trình chuyến đi tại thời điểm gửi đề xuất (đóng băng — không đổi khi `tour_packages`/`activity_templates` gốc thay đổi sau này). Map với `BookingItineraryItem`. Ví dụ thật (rút gọn):
```json
[
  {"id": "uuid", "kind": "PICKUP", "title": "Đón học sinh tại trường", "sortOrder": 0, "activityId": null, "description": null, "startDatetime": 1786147200.0},
  {"id": "uuid", "kind": "NORMAL", "title": "Bao tang Dan toc hoc Viet Nam", "sortOrder": 1, "activityId": "uuid", "description": "...", "startDatetime": 1786152600.0},
  {"id": "uuid", "kind": "DROPOFF", "title": "Trả học sinh tại trường", "sortOrder": 5, "activityId": null, "description": null, "startDatetime": 1786181400.0}
]
```
`kind` ∈ `NORMAL | PICKUP | DROPOFF`. `startDatetime` là epoch giây (số thực).

### 3.4 `contract_templates.clauses` — `jsonb[]`, default `[]`
Danh sách điều khoản mẫu của hợp đồng (chỉ 1 template do seeder tạo — xem `[[project_contract_template_mgmt_gap]]`). Mỗi phần tử:
```json
{
  "id": "uuid",
  "heading": "NỘI DUNG CHUYẾN THAM QUAN",
  "body": "- Khối lớp tham gia: {{khoi_lop}}\n- Số học sinh dự kiến: {{so_hoc_sinh}}\n...",
  "editable": false,
  "required": true,
  "template": null,
  "sortOrder": 0
}
```
`body` chứa placeholder dạng `{{bien_so}}` được điền khi sinh hợp đồng thật. `editable: true` là điều khoản duy nhất (Điều khoản khác) mà Sales được sửa tay khi tạo hợp đồng cụ thể (xem `[[project_contract_flow_decisions]]`).

### 3.5 `contracts.clauses` / `contracts.variables` — `jsonb`, nullable
Bản sao (snapshot) `clauses` từ `contract_templates` tại thời điểm tạo hợp đồng + `variables` là map giá trị đã điền cho các placeholder `{{...}}` ở trên (ví dụ `{"khoi_lop": "4-5", "so_hoc_sinh": "23", ...}`). Không có ràng buộc version — hợp đồng không có cơ chế version riêng, sửa qua flag `editable`.

### 3.6 `contracts.ocr_raw_json` — `jsonb`, nullable
Payload audit từ service nội bộ `vietocr-service` khi OCR file hợp đồng đã ký (PDF scan). Ví dụ thật (rút gọn):
```json
{
  "mode": "TEXT",
  "engine": "vietocr",
  "rawText": "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM ...(toàn văn OCR)...",
  "pageCount": 0,
  "parseNotes": ["total_keyword:tổng giá trị", "deposit_keyword:đặt cọc"],
  "proposalHints": { "proposalTotal": null, "proposalDeposit": null }
}
```
Comment DB: *"VietOCR audit payload: { engine, mode, rawText, pageCount, proposalHints, parseNotes } — no image bytes"*. Kết quả số tiền/tiền cọc suy ra từ OCR nằm ở các cột phẳng `ocr_total_amount`, `ocr_deposit_amount`, `ocr_confidence` (không authoritative — Sales phải xác nhận lại vào `confirmed_total_amount`).

---

## 4. Vận hành chuyến đi (Operation Plan)

### 4.1 `operation_plans.prep_tasks` — `jsonb[]`, default `[]`
Checklist công việc chuẩn bị trước chuyến (seed sẵn khi tạo operation plan + có thể thêm tay `source: "MANUAL"`). Mỗi phần tử:
```json
{
  "id": "uuid", "title": "Xác nhận sĩ số và chốt danh sách", "source": "SEEDED",
  "status": "TODO", "category": "STAFF", "quantity": null, "important": true,
  "description": "Đối chiếu hợp đồng, import roster, xác nhận BR-55 và lock roster.",
  "dueOffsetDays": null, "assigneeAccountId": null, "sourceServiceItemId": null,
  "createdAt": 1786210162.97, "updatedAt": 1786210162.97, "note": null
}
```
`category` quan sát được: `STAFF | OTHER | EXPERIENCE | MEDIA | MEAL`. `status`: `TODO | DONE` (có thể còn giá trị khác). `source`: `SEEDED | MANUAL`.

### 4.2 `operation_plans.staff` — `jsonb[]`, default `[]`
Danh sách nhân sự vận hành đã tự nhận (claim) plan theo role:
```json
[
  {"role": "TOUR_OPERATOR_STAFF", "active": true, "accountId": "uuid", "claimedAt": "2026-08-05 01:00:00+00"},
  {"role": "TOUR_MANAGER", "active": true, "accountId": "uuid", "claimedAt": "..."}
]
```
Ghi chú: đây chính là kết quả của cơ chế **self-claim** operation plan (xem `[[project_operation_plan_core]]`).

### 4.3 `operation_plans.insurance_documents` — `jsonb[]`, default `[]`
Danh sách chứng từ bảo hiểm đính kèm plan. Seed hiện tại `[]` (gate G16 bảo hiểm tắt mặc định — xem `[[project_prep_legal_gaps]]`).

### 4.4 `operation_plans.tracking_policy` — `jsonb`, nullable
Chính sách theo dõi GPS/tracker áp dụng cho plan này (chưa có ví dụ non-null trong seed). Quản lý qua permission `TRACKING_POLICY_MANAGE`.

### 4.5 `operation_plans.parent_consent_package` — `jsonb`, default `{}`
Snapshot gói thông báo + phạm vi xin đồng thuận phụ huynh + hạn chót, được đóng băng tại thời điểm gửi (không đổi dù chính sách công ty đổi sau đó). Ví dụ thật:
```json
{
  "title": "Đồng thuận dữ liệu chuyến đi",
  "version": "trip-consent-2026-08-15",
  "createdAt": "2026-08-08T18:13:50.73Z",
  "deadlineAt": 1786233540.0,
  "noticeText": "Vui lòng xác nhận điều khoản vận hành bắt buộc của chuyến đi và lựa chọn đồng ý điểm danh khuôn mặt (tùy chọn).",
  "scopeDescriptions": {
    "FACE_ATTENDANCE": "Dùng dữ liệu khuôn mặt để hỗ trợ điểm danh trong chuyến đi. Từ chối thì giáo viên điểm danh thủ công."
  },
  "mandatoryTourTerms": "Tham gia chuyến đi đồng nghĩa với việc chấp nhận xử lý các dữ liệu vận hành bắt buộc sau:\n1) Định vị GPS của xe...\n2) Chụp, lưu ảnh và video nội bộ...\n3) Livestream nội bộ..."
}
```
`scopeDescriptions` key là 1 trong 4 scope của `authorization_records.scope` (`FACE_ATTENDANCE | GPS_TRACKING | MEDIA_VISIBILITY | LIVESTREAM_ACCESS`). `mandatoryTourTerms` = điều khoản **bắt buộc** (GPS xe, media nội bộ, livestream nội bộ) — khác với các `scopeDescriptions` là **tùy chọn** per-student (chủ yếu là `FACE_ATTENDANCE`).

### 4.6 `operation_plan_items.attendance_config` — `jsonb`, default `{}`
Chỉ áp dụng khi `item_kind = ATTENDANCE`. Ví dụ thật:
```json
{"legType": "BOARDING", "perVehicle": true, "attendanceMode": "BOARDING"}
{"legType": "ALIGHTING", "perVehicle": true, "attendanceMode": "HEADCOUNT", "faceRecognitionRequired": false}
```
Keys quan sát được: `perVehicle` (bool), `legType` (`BOARDING | ALIGHTING`), `attendanceMode` (`BOARDING | HEADCOUNT`), `faceRecognitionRequired` (bool, optional).

### 4.7 `operation_plan_items.livestream_config` — `jsonb`, default `{}`
Chỉ áp dụng khi `item_kind = LIVESTREAM`. Theo comment DB: keys là `audienceScope`, `audienceVehicleIds` (không có ví dụ non-empty trong seed — toàn bộ item LIVESTREAM trong dump đều `{}`, cấu hình audience thực tế nằm ở `livestream_sessions.audience_scope`/`livestream_session_audiences` runtime thay vì plan item).

### 4.8 `operation_plan_items.vehicle_inspection_config` — `jsonb`, default `{}`
Chỉ áp dụng khi `item_kind = VEHICLE_INSPECTION`. Ví dụ thật:
```json
{"actorRole": "TEACHER", "checklist": ["camera", "antiForgetAlarm", "seatBelts", "vehicleManager", "safeCapacity"], "perVehicle": true, "guideVisibility": "WAIT_ONLY"}
{"actorRole": "TOUR_GUIDE", "checklist": ["Dây an toàn đầy đủ", "Bình cứu hỏa", "Búa thoát hiểm", "Tủ thuốc y tế"], "perVehicle": true, "confirmations": [], "guideVisibility": true}
```
`checklist` là mảng string (tên hạng mục kiểm tra — có cả dạng mã tiếng Anh và câu tiếng Việt tùy nguồn seed). `guideVisibility` không nhất quán kiểu dữ liệu giữa 2 ví dụ (`"WAIT_ONLY"` string vs `true` bool) — cần lưu ý khi parse ở FE/BE.

### 4.9 `attendance_sessions.summary` — `jsonb`, nullable
Số liệu tổng hợp điểm danh của 1 session, cập nhật realtime khi có record mới:
```json
{"late": 0, "total": 6, "absent": 0, "pending": 0, "present": 6, "overridden": 6}
```
`overridden` chỉ xuất hiện khi có bản ghi bị Manual Override.

### 4.10 `tour_closing_checklists.gates` — `jsonb`, default `{}`
Trạng thái orchestration 5 gate đóng chuyến (WF5 Phase A) — **chỉ là cache trạng thái**, nguồn sự thật thực tế vẫn ở bảng attendance/tracker/incident gốc (theo comment DB). 5 key cố định: `finalAttendance, handover, devices, incidents, report`. Ví dụ thật (rút gọn):
```json
{
  "finalAttendance": {"ok": true, "expected": 4, "present": 4, "absent": 0, "pending": 0, "sessionId": "uuid", "confirmedAt": null, "confirmedBy": "uuid", "discrepancies": []},
  "handover": {"ok": true, "byVehicle": [{"label": "Xe 01: 29H-456.78", "confirmed": true, "plateNumber": "29H-456.78", "operationVehicleId": "uuid", "confirmedAt": null, "confirmedBy": null, "confirmedSource": null}]},
  "devices": {"ok": true, "byDevice": [], "expectedCodes": [], "returnedCodes": [], "inspectedAt": null, "inspectedBy": null, "returnedAssignmentIds": []},
  "incidents": {"ok": true, "openCount": 0, "openIncidentIds": [], "refreshedAt": null},
  "report": {"ok": true, "approvedAt": null, "approvedBy": null, "rejectionReason": null}
}
```
Comment DB: *"Hard ready-gates exclude report (BR-105 report after COMPLETED)"* — tức 4 gate đầu phải `ok:true` mới cho COMPLETED, riêng `report` được tạo **sau** khi plan đã COMPLETED.

### 4.11 `tour_closing_checklists.report_snapshot` — `jsonb`, nullable — Phase C
Sinh sau khi plan COMPLETED (chưa dùng ở Phase A hiện tại). Ví dụ thật cho thấy đây là **báo cáo tổng kết đầy đủ**: thông tin tour, checkpoint đã qua, sự cố, thiết bị, bàn giao, điểm danh cuối:
```json
{
  "tour": {"schoolName": "...", "plannedDate": "2026-08-06", "totalAmount": 500000.0, "studentCount": 5, "tourPackageName": "...", "operationPlanId": "uuid", "pricePerStudent": 100000.0},
  "devices": {"ok": true, "deviceCount": 3, "expectedCodes": [...], "returnedCodes": [...]},
  "handover": {"ok": true, "vehicleCount": 2, "confirmedCount": 2},
  "hardGates": {"devices": true, "handover": true, "incidents": true, "finalAttendance": true},
  "incidents": {"ok": true, "openCount": 0, "openIncidentIds": []},
  "incidentsDetail": [{"id": "uuid", "type": "LOST_STUDENT", "title": "...", "status": "RESOLVED", "severity": "CRITICAL", "occurredAt": "...", "description": "..."}],
  "checkpoints": [{"id": "uuid", "kind": "PICKUP", "name": "...", "sortOrder": 0, "confirmedAt": "...", "plannedStart": "...", "vehiclesConfirmed": 1}],
  "finalAttendance": {"ok": true, "expected": 5, "present": 2, "absent": 0, "pending": 0, "sessionId": "uuid"},
  "attendanceSessionCount": 12,
  "generatedAt": "...", "generatedBy": "uuid"
}
```

### 4.12 `tour_closing_checklists.feedbacks` — `jsonb[]`, default `[]` — Phase C
Mảng feedback từ School Rep / Parent / Teacher sau chuyến đi:
```json
{"id": "uuid", "rating": 5, "comment": "Chuyến đi rất chu đáo...", "actorRole": "PARENT", "targetType": "TOUR", "submittedAt": "2026-08-01T19:12:31Z", "submittedByAccountId": "uuid"}
```
`actorRole` ∈ `PARENT | TEACHER | SCHOOL_REPRESENTATIVE` (quan sát được). `rating`: 1-5.

---

## 5. Theo dõi GPS & Sự cố (Tracking / Incident)

### 5.1 `tracker_assignments.last_location` — `jsonb`, nullable
Vị trí GPS mới nhất của thiết bị, denormalize từ `telemetry_events` sau khi event được chấp nhận (`quality_status = ACCEPTED`). Comment DB: *"Vị trí GPS mới nhất (denormalize từ telemetry_events đã ACCEPTED)"*. Ví dụ thật:
```json
{
  "deviceId": "uuid", "deviceCode": "VTK-GPS-03",
  "latitude": 21.0295193, "longitude": 105.52973, "headingDegrees": 0.0,
  "recordedAt": "2026-08-11T01:36:45.059Z",
  "targetType": "VEHICLE", "targetId": "uuid", "assignmentId": "uuid",
  "operationVehicleId": "uuid",
  "batteryLevel": 80, "signalStatus": "ONLINE", "locationSource": "DEVICE"
}
```

### 5.2 `tracker_assignments.geofence_states` — `jsonb`, default `{}`
Trạng thái debounce geofence per checkpoint, key format `{fence_type}:{fence_reference_id}` (comment DB). Ví dụ thật:
```json
{
  "CHECKPOINT:04bc89ad-...": {"inside": false, "fenceType": "CHECKPOINT", "checkpointId": "04bc89ad-...", "distanceMeters": 2206.94, "fenceReferenceId": "04bc89ad-..."}
}
```
Dùng để tránh spam alert ENTER/EXIT liên tục khi thiết bị dao động sát ranh giới geofence.

### 5.3 `tracker_assignments.eta_by_checkpoint` — `jsonb`, default `{}`
ETA dự đoán tới từng checkpoint sắp tới, key là `checkpointId` (kèm key đặc biệt `_next` = checkpoint gần nhất). Ví dụ thật:
```json
{
  "_next": {"delayed": false, "assignmentId": "uuid", "checkpointId": "uuid", "distanceMeters": null, "durationSeconds": null, "estimatedArrivalAt": null, "providerStatus": "UNAVAILABLE", "originLatitude": 21.0295193, "originLongitude": 105.52973, "calculatedAt": "..."},
  "<checkpointId>": { "...same shape as _next..." }
}
```
`providerStatus: "UNAVAILABLE"` cho thấy trong seed data, provider tính ETA (Google/Mapbox Directions...) chưa trả kết quả thật.

### 5.4 `telemetry_events.quality_flags` — `jsonb[]`, default `[]`
Danh sách cờ chất lượng gắn vào 1 event GPS (dùng cùng `quality_status`: `UNPROCESSED | ACCEPTED | DEGRADED | OUTLIER`). Toàn bộ seed data quan sát được đều `[]` (event sạch không có flag) — cấu trúc phần tử chưa xác nhận được từ seed, dự đoán là mảng string tên flag (ví dụ `SPEED_JUMP`, `LOW_ACCURACY`...) dựa theo naming convention `quality_status`.

### 5.5 `tracking_alerts.evidence` — `jsonb`, default `{}`
Bằng chứng/ngữ cảnh kèm theo 1 cảnh báo tracking, shape khác nhau tùy `alert_type`:
```json
// ETA_DELAY
{"checkpoint": "Bảo tàng Dân tộc học", "expectedEta": "+15m"}
// LOW_BATTERY
{"batteryLevel": 68}
```
`alert_type` đầy đủ: `OFFLINE | LOW_BATTERY | GEOFENCE_ENTER | GEOFENCE_EXIT | STUDENT_SEPARATION | STOP_TOO_LONG | SPEEDING | ETA_DELAY | SOS | ARRIVED | DEPARTED | DEVICE_REPLACED`.

### 5.6 `incident_reports.tracking_snapshots` — `jsonb[]`, default `[]`
Mảng snapshot vị trí của **tất cả** tracker đang active trong operation plan tại thời điểm tạo báo cáo sự cố — mỗi phần tử copy nguyên `last_location` của từng `tracker_assignments` (xem mục 5.1) tại thời điểm đó (`TrackingIncidentService.createIncident`). Dùng để "đóng băng" bối cảnh vị trí xe/thiết bị lúc xảy ra sự cố, tách biệt hoàn toàn khỏi GPS học sinh (đúng như comment DB của cột `operational_context_snapshot`).

### 5.7 `incident_reports.evidences` — `jsonb[]`, default `[]`
Danh sách bằng chứng (UC-INC-02, BR-59) — **append-only** (không xóa/sửa phần tử cũ). Ví dụ thật:
```json
{
  "id": "uuid", "evidenceType": "IMAGE",
  "fileUrl": "https://...s3...amazonaws.com/tour-media/...(pre-signed URL, expires 900s)...",
  "uploadedAt": 1786178776.63, "uploadedBy": "uuid",
  "description": null, "noteContent": null, "documentMetadataId": null
}
```

### 5.8 `incident_reports.operational_context_snapshot` — `jsonb`, nullable
Snapshot ngữ cảnh tìm kiếm vận hành, hiện chỉ dùng cho `incident_type = LOST_STUDENT` (UC-EMG-01). Ví dụ thật:
```json
{
  "trackerType": "NONE", "source": "NONE",
  "tourId": "uuid", "missingStudentId": "uuid",
  "lastCheckpointId": null, "reporterLatitude": null, "reporterLongitude": null,
  "reportedAt": "2026-08-08T09:09:13.35Z",
  "lookupStatus": "NO_TRACKER_AVAILABLE"
}
```
Comment DB nhấn mạnh: *"Vehicle GPS is explicitly distinct from student GPS"* — snapshot này mô tả rõ nguồn định vị nào (tracker cá nhân học sinh / GPS xe / không có) được dùng để khoanh vùng tìm kiếm.

---

## 6. Consent / Ủy quyền phụ huynh

### 6.1 `authorization_records.consent_proof` — `jsonb`, default `{}` NOT NULL
Bằng chứng bất biến (immutable) cho việc phụ huynh/trường xác nhận 1 scope dữ liệu (`FACE_ATTENDANCE | GPS_TRACKING | MEDIA_VISIBILITY | LIVESTREAM_ACCESS`). Comment DB: *"Immutable delivery/OTP/version/snapshot evidence for this parent-confirmed scope"*. Ví dụ thật:
```json
{
  "verifiedAt": "2026-08-08T15:40:34.148Z",
  "confirmationNote": "Parent confirmed in mobile face enrollment",
  "verificationMethod": "PARENT_MOBILE_FACE_ENROLLMENT"
}
```
Nhiều record khác trong seed có `{}` — tức không phải mọi `confirmation_channel` đều để lại `consent_proof` chi tiết (ví dụ `SCHOOL_ONLINE` do trường xác nhận trực tiếp không qua OTP).

### 6.2 `parent_links.attrs` — `jsonb`, default `{}` NOT NULL
Cột "catch-all" cho quy trình gửi + theo dõi trạng thái link/consent giữa phụ huynh và trường/học sinh. Ví dụ thật (`link_type = TRIP`, luồng gửi consent qua email):
```json
{
  "consentSentAt": "2026-08-03T14:04:04.27Z",
  "consentStatus": "PENDING",
  "consentQueuedAt": "2026-08-03T14:04:04.27Z",
  "consentTokenHash": "009d127b...",
  "consentRespondedAt": null,
  "consentDeliveryErrors": [],
  "consentDeliveryStatus": "SENT",
  "consentDeliveryChannels": ["EMAIL"],
  "consentDeliveryCompletedAt": "2026-08-03T14:04:24.42Z",
  "consentPackageSnapshot": {
    "title": "Đồng thuận dữ liệu chuyến đi", "version": "trip-consent-2026-08-04",
    "createdAt": "...", "deadlineAt": "2026-08-04T05:03:00Z",
    "noticeText": "Vui lòng xem và lựa chọn độc lập cho từng mục đích xử lý dữ liệu dưới đây.",
    "scopeDescriptions": {
      "GPS_TRACKING": "Theo dõi vị trí xe và thiết bị GPS cá nhân trong thời gian diễn ra chuyến đi.",
      "FACE_ATTENDANCE": "Dùng dữ liệu khuôn mặt để hỗ trợ điểm danh trong chuyến đi.",
      "MEDIA_VISIBILITY": "Cho phép chụp, lưu và chia sẻ ảnh/video theo phạm vi thông báo.",
      "LIVESTREAM_ACCESS": "Cho phép học sinh xuất hiện trong livestream của chuyến đi."
    }
  }
}
```
Đây chính là `consentPackageSnapshot` — bản sao của `operation_plans.parent_consent_package` (mục 4.5) gắn riêng cho 1 phụ huynh/1 link cụ thể, kèm token OTP hash + trạng thái gửi/phản hồi. `consentTokenHash` dùng cho luồng SMS/email OTP verify không cần đăng nhập (theo comment `authorization_records.confirmed_by`: *"NULL for a roster parent verified by public-link SMS OTP"*).

---

## 7. Phân quyền & hồ sơ người dùng

### 7.1 `roles.permissions` — `jsonb[]`, default `[]` NOT NULL
Mảng string mã permission gắn cho 1 role — đây chính là nguồn dữ liệu RBAC (`@EnableMethodSecurity`, xem `[[project_resource_mgmt_docs]]`). Ví dụ thật (role `TEACHER`):
```json
["ATTENDANCE_OPERATE", "DASHBOARD_STAFF_VIEW", "DATA_ANONYMIZATION_REQUEST", "DOCUMENT_REVIEW", "FACE_ENROLLMENT_CAPTURE", "INCIDENT_REPORT", "INCIDENT_VIEW", "LIVESTREAM_VIEW", "MEDIA_SEARCH_ALL_STUDENTS", "MEDIA_UPLOAD", "MEDIA_VIEW", "PROFILE_READ", "PROFILE_UPDATE", "ROSTER_VIEW", "TOUR_VIEW", "TRACKING_VIEW"]
```
Đây cũng là nơi thường xảy ra lỗi thiếu permission khi thêm role/tính năng mới (xem `[[project_permission_grant_bugs]]` — luôn kiểm tra mảng này khi 1 API trả 403 im lặng).

### 7.2 `trip_field_grants.capabilities` — `jsonb[]` NOT NULL
Danh sách quyền hạn tạm thời cấp cho 1 người lớn đi cùng đoàn (không phải account chính thức của công ty) trong phạm vi 1 chuyến — ví dụ giáo viên chủ nhiệm được cấp quyền thao tác trên xe mình phụ trách:
```json
["LIVESTREAM_VIEW", "LIVESTREAM_PUBLISH", "ATTENDANCE_OPERATE", "MEDIA_UPLOAD", "FACE_ENROLLMENT_CAPTURE"]
```
Phạm vi áp dụng (`vehicle_scope`: `ASSIGNED_VEHICLE | ALL_PLAN`) và thời hạn (`starts_at`/`expires_at`) nằm ở cột phẳng riêng, không lồng trong JSON này.

### 7.3 `user_profiles.attrs` — `jsonb`, default `{}` NOT NULL
Cột mở rộng cho `user_profiles` (đăng ký hợp nhất theo `role_type`, xem `[[project_schema_unified_user_profiles]]`) — chứa thuộc tính đặc thù theo từng role mà không cần thêm cột riêng. Toàn bộ seed data quan sát được đều `{}` (chưa có role nào thực sự dùng field mở rộng này trong dữ liệu demo hiện tại).

---

## 8. Hệ thống (audit / policy / notification)

### 8.1 `audit_logs.payload` — `jsonb`, default `{}`
Dữ liệu chi tiết đi kèm 1 sự kiện audit, schema tùy theo `domain`/`action` (ví dụ `domain=ACCOUNT, action=ROLE_CHANGED`). Toàn bộ seed data quan sát được đều `{}` — thông tin thay đổi thực tế nằm ở cột phẳng `from_status`/`to_status`/`reason` chứ chưa thấy log nào dùng `payload` chứa diff chi tiết.

### 8.2 `system_policies.value_jsonb` — `jsonb`, nullable
Giá trị cấu hình dạng JSON song song với `value_text` (bản dump: mỗi row seed hiện tại chỉ set giá trị scalar, ví dụ số/bool được JSON-encode thành `"30"`, `"10"`, `"true"` — trùng với `value_text`). Comment trong code (`BlogMediaAssetJson`) cho thấy với `category=BLOG, code=MEDIA_LIBRARY`, `value_jsonb` sẽ chứa **mảng object** thư viện media:
```json
[{ "id": "uuid", "document_metadata_id": "uuid", "uploaded_by": "uuid", "media_type": "IMAGE|VIDEO", "usage": "...", "created_at": "..." }]
```
→ đây là ví dụ cho thấy `value_jsonb` **đa hình theo `code`**: mỗi policy code có 1 schema JSON riêng, không có schema chung.

### 8.3 `notifications.payload` — `jsonb`, default `{}` NOT NULL
Dữ liệu điều hướng/deep-link kèm theo thông báo, ví dụ:
```json
{"actionPath": "/notifications"}
```
Schema tối thiểu quan sát được chỉ có `actionPath`; trong thực tế sẽ chứa thêm id đối tượng liên quan tùy `reference_type` (báo cáo, incident, contract...).

---

## 9. Cột chưa dùng trong code

### 9.1 `booking_roster_students.face_samples` — `jsonb[]`, default `[]` NOT NULL
Entity `BookingRosterStudent.java` có field `faceSamples` (`List<Map<String,Object>>`) với getter/setter, nhưng **không nơi nào trong codebase gọi `setFaceSamples(...)`** — dữ liệu mẫu khuôn mặt để enroll thực tế đi qua bảng riêng `face_embedding` (dùng `extensions.vector` — pgvector) chứ không qua cột JSON này. Toàn bộ seed data đều `[]`. Có thể là field dự phòng (reserved) chưa được wire vào flow enrollment, hoặc là tàn dư từ thiết kế cũ trước khi tách bảng `face_embedding`.

---

## Phụ lục: bảng tổng hợp nhanh

| Bảng | Cột jsonb | Kiểu | Default |
|---|---|---|---|
| `activity_templates` | `name_i18n`, `description_i18n`, `learning_objective_i18n` | object | `{}` |
| `attendance_sessions` | `summary` | object | — |
| `audit_logs` | `payload` | object | `{}` |
| `authorization_records` | `consent_proof` | object | `{}` |
| `blog_posts` | `media` | array | `[]` |
| `blog_posts` | `interactions` | object | `{}` |
| `blog_posts` | `title_i18n`, `excerpt_i18n`, `content_i18n` | object | `{}` |
| `booking_roster_students` | `face_samples` | array | `[]` |
| `booking_versions` | `vehicles`, `additional_items`, `itinerary` | array | `[]` |
| `contract_templates` | `clauses` | array | `[]` |
| `contracts` | `clauses`, `variables` | object/array | — |
| `contracts` | `ocr_raw_json` | object | — |
| `destinations` | `name_i18n`, `address_i18n` | object | `{}` |
| `incident_reports` | `tracking_snapshots`, `evidences` | array | `[]` |
| `incident_reports` | `operational_context_snapshot` | object | — |
| `livestream_sessions` | `interactions` | array | `[]` |
| `notifications` | `payload` | object | `{}` |
| `operation_plan_items` | `attendance_config`, `livestream_config`, `vehicle_inspection_config` | object | `{}` |
| `operation_plans` | `tracking_policy` | object | — |
| `operation_plans` | `prep_tasks`, `staff`, `insurance_documents` | array | `[]` |
| `operation_plans` | `parent_consent_package` | object | `{}` |
| `parent_links` | `attrs` | object | `{}` |
| `roles` | `permissions` | array | `[]` |
| `system_policies` | `value_jsonb` | polymorphic | — |
| `telemetry_events` | `quality_flags` | array | `[]` |
| `tour_closing_checklists` | `gates` | object | `{}` |
| `tour_closing_checklists` | `report_snapshot` | object | — |
| `tour_closing_checklists` | `feedbacks` | array | `[]` |
| `tour_media` | `face_matches` (legacy) | array | `[]` |
| `tour_media` | `interactions` | object | `{likes:[],comments:[]}` |
| `tour_packages` | `name_i18n`, `target_grade_i18n`, `description_i18n` | object | `{}` |
| `tracker_assignments` | `eta_by_checkpoint`, `geofence_states` | object | `{}` |
| `tracker_assignments` | `last_location` | object | — |
| `tracking_alerts` | `evidence` | object | `{}` |
| `trip_field_grants` | `capabilities` | array | — |
| `user_profiles` | `attrs` | object | `{}` |
