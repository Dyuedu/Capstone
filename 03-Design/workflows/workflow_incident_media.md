# Workflow: Incident Management & Media/Livestream

**Project:** VentourKids (KTBMS) | **Group:** SEP490-G70
**Feature Module:** MF06 – Attendance & Safety | MF07 – Tracking & Communication
**Last Updated:** 2026-06-30

---

## Part 1: Incident Management Workflow

### Incident Status:
```
PENDING → ACKNOWLEDGED → IN_PROGRESS → ESCALATED → RESOLVED
```

---

### Incident Lifecycle Diagram

```mermaid
sequenceDiagram
    actor GUI as Tour Guide / Teacher
    actor TM as Tour Manager
    actor OPS as Tour Operator
    participant SYS as System
    actor PAR as Parent (nếu có con liên quan)

    Note over GUI, SYS: PHASE 1 – Report Incident
    GUI->>SYS: Tạo Incident Report (BR-44)
    Note right of GUI: Bắt buộc: type, severity, time, location, description, actor

    opt Đính kèm bằng chứng
        GUI->>SYS: Upload ảnh/video/log → Cloudinary (BR-61)
        SYS->>SYS: Lưu IncidentEvidence
    end

    SYS->>SYS: Incident status = PENDING
    SYS->>TM: CRITICAL Notification: Sự cố mới
    SYS->>OPS: HIGH Notification: Sự cố mới
    SYS->>SYS: Bắt đầu escalation timer

    Note over TM, SYS: PHASE 2 – Acknowledge
    alt TM/OPS acknowledge trong thời gian (BR-45)
        TM->>SYS: Acknowledge incident
        SYS->>SYS: Incident status = ACKNOWLEDGED → IN_PROGRESS
        SYS->>GUI: Notification: Sự cố đã được tiếp nhận
    else Timer hết hạn mà chưa acknowledge
        SYS->>SYS: Auto re-notify với priority cao hơn (BR-45)
        SYS->>SYS: Incident escalated
    end

    Note over TM, SYS: PHASE 3 – Resolve
    TM->>SYS: Ghi resolution summary (BR-46)
    SYS->>SYS: Incident status = RESOLVED
    SYS->>GUI: Notification: Sự cố đã giải quyết
    SYS->>PAR: Notification: Thông báo cho PH (nếu HS bị ảnh hưởng)
```

---

### Missing Student Emergency Escalation (BR-43)

```mermaid
flowchart TD
    GUIDE([Guide đánh dấu học sinh mất tích]) --> CREATE_INC[Tạo Incident: MISSING_STUDENT]
    CREATE_INC --> CRITICAL_ALERT[Gửi CRITICAL alert ngay lập tức]
    CRITICAL_ALERT --> TM_NOTIFY[Tour Manager nhận CRITICAL]
    CRITICAL_ALERT --> ALL_GUIDES[Tất cả Tour Guides nhận CRITICAL]

    TM_NOTIFY --> CHECK_FOUND{Tìm thấy HS trong timer?}
    CHECK_FOUND -->|Có, trong timer| FOUND[Guide báo cáo: HS tìm thấy]
    FOUND --> RESOLVE[TM resolve incident]

    CHECK_FOUND -->|Không| AUTO_ESCALATE[Severity auto-escalate: HIGH → CRITICAL]
    AUTO_ESCALATE --> RE_NOTIFY[Re-notify với CRITICAL priority]
    RE_NOTIFY --> EXTERNAL[Cân nhắc liên hệ cơ quan chức năng]
    EXTERNAL --> CHECK_FOUND

    RESOLVE --> UPDATE_ESC[MissingStudentEscalation status = FOUND]
    UPDATE_ESC --> FINAL[Incident RESOLVED]
```

---

### Incident Severity Rules

| Severity | Notification | Escalation Timer | Fallback |
|---|---|---|---|
| LOW | NORMAL push | 60 phút | – |
| MEDIUM | HIGH push | 30 phút | Push retry |
| HIGH | HIGH push | 15 phút | Push + Email |
| CRITICAL | CRITICAL push | 5 phút | Push + Email + SMS |

---

## Part 2: Media & Livestream Workflow

### Media Upload & Moderation (BR-58)

```mermaid
sequenceDiagram
    actor UPLOADER as Guide / Teacher / Acc. Parent
    actor MOD as Moderator (Guide/OPS/TM)
    actor VIEWER as Parent / Observer
    participant SYS as System

    UPLOADER->>SYS: Upload ảnh/video (BR-26: cần MEDIA auth nếu tag HS)
    SYS->>SYS: Lưu lên Cloudinary/S3 (BR-61)
    SYS->>SYS: MediaItem status = PENDING_REVIEW
    SYS->>MOD: Notification: Media mới chờ duyệt

    MOD->>SYS: Review media

    alt Approve
        MOD->>SYS: Approve
        SYS->>SYS: MediaItem status = APPROVED
        SYS->>VIEWER: Notification: Media mới được duyệt (BR-53: NORMAL priority)
        Note right of VIEWER: Phụ huynh xem được sau approved
    else Reject
        MOD->>SYS: Reject + lý do
        SYS->>SYS: MediaItem status = REJECTED
        SYS->>UPLOADER: Notification: Media bị từ chối + lý do
    end
```

---

### Media Authorization Check

```mermaid
flowchart TD
    UPLOAD([Yêu cầu upload media / tag HS]) --> CHECK_AUTH{HS có MEDIA_VISIBILITY authorization? BR-26}
    CHECK_AUTH -->|Không| BLOCK[❌ Không cho phép tag HS]
    CHECK_AUTH -->|Có| CHECK_ROLE{Uploader là ai?}
    CHECK_ROLE -->|Tour Guide| ALLOW_GUIDE[✅ Upload + tag cho nhóm]
    CHECK_ROLE -->|Teacher| ALLOW_TEACHER[✅ Upload + tag cho lớp]
    CHECK_ROLE -->|Acc. Parent| CHECK_PAR_TOUR{Phụ huynh đang đi cùng đoàn?}
    CHECK_PAR_TOUR -->|Không| BLOCK2[❌ Không phải accompanying parent]
    CHECK_PAR_TOUR -->|Có| ALLOW_PAR[✅ Upload media]
    ALLOW_GUIDE --> PENDING[MediaItem: PENDING_REVIEW]
    ALLOW_TEACHER --> PENDING
    ALLOW_PAR --> PENDING
    PENDING --> MOD[Chờ moderation]
    MOD --> APPROVED[MediaItem: APPROVED]
    APPROVED --> VISIBLE[Hiển thị cho Parent/Observer có auth]
```

---

### Livestream Workflow (BR-59, BR-27, BR-60)

```mermaid
sequenceDiagram
    actor STREAMER as Teacher / Acc. Parent
    actor VIEWER as Parent / Observer
    actor TM as Tour Manager
    participant SYS as System

    Note over STREAMER, SYS: START STREAM
    STREAMER->>SYS: Request start livestream
    SYS->>SYS: Check: tour LIVE? ✓
    SYS->>SYS: Check: LIVESTREAM authorization for affected students? ✓ (BR-27)
    SYS->>SYS: Check: network + policy OK? ✓ (BR-59)
    SYS->>SYS: LivestreamSession status = ACTIVE
    SYS->>SYS: isRecorded = true (theo policy)

    loop Stream đang active
        STREAMER->>SYS: Streaming video
        SYS->>VIEWER: Broadcast to authorized viewers
        Note right of VIEWER: Chỉ viewer có LIVESTREAM_ACCESS auth (BR-27)
    end

    Note over STREAMER, TM: STOP STREAM
    alt Streamer chủ động stop
        STREAMER->>SYS: Stop stream
    else TM/OPS force stop
        TM->>SYS: Terminate stream (UC-LIV-01)
    end

    SYS->>SYS: LivestreamSession status = ENDED/TERMINATED
    SYS->>SYS: Lưu recording (nếu isRecorded = true)
    SYS->>SYS: Set recordingRetentionEnd theo DataRetentionPolicy (BR-60)

    Note over SYS: POST-TOUR
    SYS->>SYS: Khi hết retention period → Auto-delete recording (BR-60)
```

---

### Notification Priority Matrix (BR-53)

| Event | Priority | Channel | Retry | Fallback |
|---|---|---|---|---|
| Missing student | CRITICAL | Push | Mỗi 2 phút | Email + SMS |
| Incident CRITICAL | CRITICAL | Push | Mỗi 2 phút | Email + SMS |
| Incident HIGH | HIGH | Push | Mỗi 5 phút | Email |
| Tracker offline | HIGH | Push | Mỗi 5 phút | Email |
| Attendance issue | HIGH | Push | 1 lần | – |
| Media approved | NORMAL | Push | Không | – |
| Checkpoint update | NORMAL | Push | Không | – |
| Schedule reminder | LOW | Push | Không | – |

---

## Data Retention for Media & Livestream (BR-60, BR-68)

```mermaid
flowchart TD
    COMPLETE([Tour COMPLETED]) --> SET_EXPIRY[Set retention expiry theo policy]

    SET_EXPIRY --> MEDIA_EXP[Media files: X ngày]
    SET_EXPIRY --> LIVE_EXP[Livestream recordings: Y ngày]
    SET_EXPIRY --> TELEM_EXP[Telemetry data: Z ngày]

    MEDIA_EXP --> MEDIA_AUTO{Hết hạn?}
    LIVE_EXP --> LIVE_AUTO{Hết hạn?}
    TELEM_EXP --> TELEM_AUTO{Hết hạn?}

    MEDIA_AUTO -->|Có| DELETE_MEDIA[Auto-delete / Anonymize]
    LIVE_AUTO -->|Có| DELETE_LIVE[Auto-delete recording BR-60]
    TELEM_AUTO -->|Có| DELETE_TELEM[Auto-delete telemetry]

    DELETE_MEDIA --> AUDIT[Ghi audit log]
    DELETE_LIVE --> AUDIT
    DELETE_TELEM --> AUDIT

    Note right of DELETE_MEDIA: Parent không còn xem được BR-72
```
