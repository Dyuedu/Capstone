# Workflow: Consent, Authorization & Biometrics

**Project:** VentourKids (KTBMS) | **Group:** SEP490-G70
**Feature Module:** MF03 – Student/Parent Management | MF04 – Authorization Records
**Last Updated:** 2026-06-30

---

## Tổng quan

Hệ thống không quản lý đồng ý phụ huynh động (dynamic consent). Thay vào đó, nhà trường xác nhận ủy quyền dựa trên hồ sơ giấy tờ. Phụ huynh chỉ XEM trạng thái (BR-23, BR-24).

**4 loại Authorization:**
1. `FACE_ATTENDANCE` – điểm danh khuôn mặt
2. `MEDIA_VISIBILITY` – ảnh/video tour
3. `LIVESTREAM_ACCESS` – xem livestream
4. `INDIVIDUAL_TRACKER` – GPS cá nhân

---

## Parent-Child Linking Workflow

```mermaid
sequenceDiagram
    actor PAR as Parent
    participant SYS as System

    PAR->>SYS: Đăng ký tài khoản (UC-AUTH-01)
    SYS->>PAR: Account ACTIVE

    PAR->>SYS: Yêu cầu link con (UC-PAR-01)
    Note right of PAR: Cung cấp:<br/>Cách 1: CCCD con<br/>Cách 2: Mã HS + DOB + Phone PH

    SYS->>SYS: Đối chiếu với student roster (BR-18)

    alt Khớp roster
        SYS->>SYS: Tạo ParentChildLink (status = VERIFIED)
        SYS->>PAR: ✅ Liên kết thành công
        Note right of SYS: BR-17: Max 2 PH/con<br/>1 PH có thể link nhiều con
    else Không khớp
        SYS->>PAR: ❌ Không tìm thấy hồ sơ phù hợp
        Note right of SYS: BR-16: Phải khớp chính xác
    end
```

---

## Authorization Record Management (BR-24, BR-29)

```mermaid
sequenceDiagram
    actor SCH as School Representative
    actor TEA as Teacher (delegated)
    participant SYS as System
    actor PAR as Parent

    Note over SCH, SYS: Trường xác nhận ủy quyền (BR-23: paper-based)
    SCH->>SYS: Set AuthorizationRecord cho từng HS (per tour)
    Note right of SCH: type: FACE_ATTENDANCE, MEDIA_VISIBILITY,<br/>LIVESTREAM_ACCESS, INDIVIDUAL_TRACKER<br/>authorized: true/false
    SYS->>SYS: Lưu AuthorizationRecord (immutable – BR-29)
    SYS->>SYS: confirmedBy = schoolRepId, confirmedAt = now()

    Note over PAR, SYS: Phụ huynh chỉ XEM
    PAR->>SYS: View authorization status (UC-PAR-04 → 07)
    SYS->>PAR: Hiển thị trạng thái từng loại (view-only)

    Note over SCH, SYS: Nếu cần thay đổi (BR-29: immutable)
    SCH->>SYS: Tạo AuthorizationRecord MỚI (không sửa record cũ)
    SYS->>SYS: Ghi: actor, timestamp, reason
    SYS->>SYS: Record mới ghi đè (logic) cho tour + student
```

---

## Face Enrollment Workflow (BR-25, BR-62)

```mermaid
flowchart TD
    START([Teacher hoặc Parent khởi tạo enrollment]) --> CHECK_AUTH{Student có FACE_ATTENDANCE authorization? BR-25}
    CHECK_AUTH -->|Không| BLOCK[❌ Không được phép đăng ký]
    CHECK_AUTH -->|Có| CAPTURE[📷 Chụp ảnh khuôn mặt 3-5 tấm]

    CAPTURE --> QUALITY_CHECK{Quality check BR-62}
    QUALITY_CHECK -->|Face không detect| REJECT_ND[❌ Không nhận ra khuôn mặt]
    QUALITY_CHECK -->|Resolution thấp| REJECT_RES[❌ Ảnh quá mờ]
    QUALITY_CHECK -->|Ánh sáng kém| REJECT_LIGHT[❌ Điều kiện ánh sáng không đủ]
    QUALITY_CHECK -->|Pass| EMBED[Tạo face embedding]

    EMBED --> STORE[Lưu FaceEnrollment]
    STORE --> STATUS[FaceEnrollmentStatus = ENROLLED]
    STATUS --> READY[✅ Sẵn sàng cho face attendance]

    REJECT_ND --> RECAPTURE[Chụp lại]
    REJECT_RES --> RECAPTURE
    REJECT_LIGHT --> RECAPTURE
    RECAPTURE --> CAPTURE
```

---

## Face Attendance Authorization Check

```mermaid
flowchart TD
    ATTEND([Yêu cầu Face Attendance cho HS]) --> CHECK_AUTH2{FACE_ATTENDANCE authorized? BR-40}
    CHECK_AUTH2 -->|Không| MANUAL_ONLY2[→ Manual attendance only]
    CHECK_AUTH2 -->|Có| CHECK_ENROLL{FaceEnrollment = ENROLLED?}
    CHECK_ENROLL -->|Không| MANUAL_ONLY2
    CHECK_ENROLL -->|Có| FACE_OK[✅ Sử dụng face recognition]
    FACE_OK --> SUGGESTION[Face recognition → Suggestion + confidence score]
    SUGGESTION --> HUMAN_CONFIRM[Guide/Teacher xác nhận thủ công BR-39]
    HUMAN_CONFIRM --> FINALIZED[AttendanceRecord finalized]
    MANUAL_ONLY2 --> MANUAL_RECORD[Manual AttendanceRecord]
```

---

## Individual Tracker Authorization (BR-28)

```mermaid
flowchart TD
    REQUEST([OPS yêu cầu gán tracker cá nhân cho HS]) --> CHECK_AUTH3{INDIVIDUAL_TRACKER authorization? BR-28}
    CHECK_AUTH3 -->|Không| BLOCK3[❌ Không có authorization]
    CHECK_AUTH3 -->|Có| CHECK_REASON{Có lý do vận hành hợp lệ?}
    CHECK_REASON -->|Không| BLOCK4[❌ Phải có operational reason]
    CHECK_REASON -->|Có| CHECK_DEVICE{Device có available?}
    CHECK_DEVICE -->|Không| BLOCK5[❌ Không còn thiết bị]
    CHECK_DEVICE -->|Có| TM_APPROVE{TM đã approve?}
    TM_APPROVE -->|Chưa| PENDING2[⏳ Gửi yêu cầu cho TM]
    TM_APPROVE -->|Đã approve| ASSIGN2[✅ Gán tracker cho HS]
    ASSIGN2 --> VISIBLE[Tracker visible cho TM, OPS, Guide được assign BR-51]
    VISIBLE --> PAR_VIEW{PH có INDIVIDUAL_TRACKER auth?}
    PAR_VIEW -->|Có| PAR_SUMMARY[Parent xem tracker status summary BR-51]
    PAR_VIEW -->|Không| NO_VIEW[Parent không xem tracker]
```

---

## Authorization Impact Summary

| Authorization Type | Khi authorized = TRUE | Khi authorized = FALSE |
|---|---|---|
| FACE_ATTENDANCE | Face enrollment được phép; Face recognition trong attendance | Chỉ manual attendance |
| MEDIA_VISIBILITY | HS có thể bị tag trong media; PH/Observer thấy ảnh/video con | HS không được tag; PH không thấy media |
| LIVESTREAM_ACCESS | PH/Observer có thể xem livestream khi con có mặt trong tour | Không xem được livestream |
| INDIVIDUAL_TRACKER | GPS tracker cá nhân có thể được gán (cần TM approve) | Không gán tracker cá nhân |
