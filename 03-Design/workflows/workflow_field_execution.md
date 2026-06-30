# Workflow: Field Execution & Monitoring

**Project:** VentourKids (KTBMS) | **Group:** SEP490-G70
**Feature Module:** MF06 – Attendance & Safety | MF07 – Tracking & Communication
**Last Updated:** 2026-06-30

---

## Tổng quan

Workflow diễn ra trong ngày tour (TourInstance status = LIVE). Bao gồm: điểm danh tại các checkpoint, giám sát vị trí, xử lý sự cố, và kết thúc tour.

---

## Workflow Diagram – Tour Execution Day

```mermaid
sequenceDiagram
    actor TM as Tour Manager
    actor OPS as Tour Operator
    actor GUI as Tour Guide (Mobile)
    actor TEA as Teacher (Mobile)
    participant SYS as System

    Note over TM, SYS: TOUR START
    TM->>SYS: Set TourInstance status = LIVE
    SYS->>GUI: Notification: Tour bắt đầu
    SYS->>TEA: Notification: Tour bắt đầu

    loop Mỗi Checkpoint
        Note over GUI, SYS: CHECKPOINT ARRIVAL
        GUI->>SYS: Update checkpoint status (UC-GUI-04)
        SYS->>TM: Notification: Checkpoint update
        SYS->>OPS: Notification: Checkpoint update

        GUI->>SYS: Bắt đầu phiên điểm danh (UC-ATT-01)
        SYS->>SYS: AttendanceSession status = OPEN (BR-38)

        alt Face Attendance available (BR-40)
            GUI->>SYS: Capture & upload ảnh nhóm
            SYS->>SYS: Face recognition → AttendanceRecord với confidence score
            SYS-->>GUI: Kết quả: danh sách HS + confidence (BR-39)
            GUI->>SYS: Review & confirm từng suggestion
        end

        GUI->>SYS: Manual attendance cho các HS còn lại
        
        opt Override cần thiết (BR-41)
            GUI->>SYS: Override attendance record + lý do bắt buộc
            SYS->>SYS: Ghi audit log (actor, timestamp, reason)
        end

        GUI->>SYS: Đóng attendance session (UC-ATT-05)
        SYS->>SYS: AttendanceSession status = CLOSED (BR-42)
        SYS->>TM: Summary: X/Y HS đã điểm danh
        SYS->>OPS: Summary
    end

    Note over TM, SYS: TOUR END
    GUI->>SYS: Hoàn thành end-tour checklist
    TM->>SYS: Set TourInstance status = COMPLETED
    SYS->>SYS: Khóa mọi real-time data (GPS, live attendance)
```

---

## Attendance Flow Detail

```mermaid
flowchart TD
    START_SESSION([Guide/Teacher bắt đầu session]) --> VALIDATE_CP{Checkpoint hợp lệ trong plan?}
    VALIDATE_CP -->|Không| REJECT[❌ Từ chối: CP không hợp lệ]
    VALIDATE_CP -->|Có| OPEN_SESSION[AttendanceSession = OPEN]

    OPEN_SESSION --> FACE_AVAIL{HS có face auth + enrollment?}

    FACE_AVAIL -->|Có| CAPTURE[📷 Capture ảnh]
    CAPTURE --> PROCESS[Face Recognition → Confidence Scores]
    PROCESS --> REVIEW[Guide xem kết quả]
    REVIEW --> CONFIRM{Confirm suggestion?}
    CONFIRM -->|Accept| RECORD[AttendanceRecord: FACE_RECOGNITION]
    CONFIRM -->|Reject/Override| MANUAL[Manual override + lý do]

    FACE_AVAIL -->|Không| MANUAL_ONLY[Điểm danh thủ công]
    MANUAL_ONLY --> RECORD_MANUAL[AttendanceRecord: MANUAL]
    MANUAL --> RECORD_OVERRIDE[AttendanceRecord: OVERRIDE + reason]

    RECORD --> CHECK_ALL{Tất cả HS đã điểm danh?}
    RECORD_MANUAL --> CHECK_ALL
    RECORD_OVERRIDE --> CHECK_ALL
    CHECK_ALL -->|Chưa| NEXT_STUDENT[HS tiếp theo]
    NEXT_STUDENT --> FACE_AVAIL
    CHECK_ALL -->|Rồi| CLOSE_SESSION[Guide đóng session]
    CLOSE_SESSION --> SESSION_CLOSED[AttendanceSession = CLOSED]
    SESSION_CLOSED --> FINALIZED([Records finalized])
```

---

## GPS Tracking Flow

```mermaid
flowchart LR
    DEVICE[GPS/LBS Device] -->|Gửi telemetry mỗi 30s| INGEST[UC-TRK-03: Ingest Telemetry]
    INGEST --> VALIDATE{Payload hợp lệ? BR-52}
    VALIDATE -->|Không - thiếu field| REJECT_LOG[Reject + ghi log]
    VALIDATE -->|Có| STORE[Lưu TelemetryRecord]
    
    STORE --> DISTRIBUTE
    DISTRIBUTE --> TM_VIEW[TM xem Live Dashboard BR-50]
    DISTRIBUTE --> OPS_VIEW[OPS xem Tour Dashboard]
    DISTRIBUTE --> TEA_VIEW[Teacher xem xe lớp mình BR-57]
    DISTRIBUTE --> PAR_VIEW[Parent xem location summary BR-50]
    
    STORE --> ALERT{Battery < 20% hoặc Signal lost?}
    ALERT -->|Có| TRACKER_ALERT[TrackerAlert → Notification HIGH]
    TRACKER_ALERT --> OPS_VIEW
```

---

## Offline Operation Flow (BR-67)

```mermaid
flowchart TD
    ONLINE{Có kết nối mạng?}
    ONLINE -->|Có| NORMAL[Thao tác bình thường]
    ONLINE -->|Không| OFFLINE_MODE[Offline Mode Banner]

    OFFLINE_MODE --> CAPTURE_LOCAL[Thao tác được lưu local]
    CAPTURE_LOCAL --> QUEUE[OfflineOperation queue]
    QUEUE -->|Network restored| SYNC[Auto-sync lên server]
    SYNC --> CONFIRM[Xác nhận sync thành công]
    CONFIRM --> NORMAL

    CAPTURE_LOCAL --> TYPE{Loại thao tác}
    TYPE --> ATT[Attendance Record]
    TYPE --> INC[Incident Report]
    TYPE --> CP[Checkpoint Status Update]
    TYPE --> TRK[Tracker Replacement]
```

---

## Tracker Field Replacement (BR-48)

```mermaid
sequenceDiagram
    actor GUI as Tour Guide
    participant SYS as System

    GUI->>GUI: Phát hiện thiết bị cũ bị lỗi/hết pin
    GUI->>GUI: Scan QR thiết bị cũ
    SYS-->>GUI: Xác nhận: "Thiết bị TRK-045 đang gán cho Xe 30H-12345"
    GUI->>GUI: Lấy thiết bị dự phòng từ kho
    GUI->>GUI: Scan QR thiết bị mới
    GUI->>GUI: Nhập lý do thay thế
    GUI->>SYS: Confirm replacement
    SYS->>SYS: Ghi DeviceReplacementLog (old_id, new_id, actor, timestamp, reason)
    SYS->>SYS: TrackerAssignment: old inactive, new active
    SYS->>SYS: Sync status = tracking

    alt Offline
        SYS->>SYS: Lưu vào OfflineOperation queue
        Note right of SYS: Sync khi có mạng
    end
```

---

## Tour Completion Flow

```mermaid
flowchart TD
    LAST_CP([Checkpoint cuối: Handover]) --> CHECKLIST[Hoàn thành END_TOUR checklist]
    CHECKLIST --> HANDOVER[Xác nhận handover học sinh về trường]
    HANDOVER --> CLOSE_ALL{Tất cả AttendanceSessions đã CLOSED?}
    CLOSE_ALL -->|Chưa| CLOSE_REMAINING[Đóng sessions còn lại]
    CLOSE_REMAINING --> CLOSE_ALL
    CLOSE_ALL -->|Rồi| TM_COMPLETE[TM set TourInstance = COMPLETED]
    TM_COMPLETE --> REPORT[Unlock Operation Report generation BR-105]
    TM_COMPLETE --> FEEDBACK[SchoolRep có thể gửi feedback BR-107]
    TM_COMPLETE --> LOCK_LIVE[Khóa real-time data: GPS, live attendance, livestream]
