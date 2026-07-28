# WF5 — Tour Closing & Post-tour Evaluation

| Field | Value |
|-------|-------|
| **Document ID** | `KTBMS-WORKFLOW-DIAGRAMS-005` |
| **Main Workflow** | WF5 — Tour Closing & Post-tour Evaluation |
| **Packages** | `features.attendance`, `management.operationplan`, `features.tracking`, `features.booking` |

---

## WF5.1 — Điểm danh cuối tour

**Actors:** Tour Guide, KTBMS System  
**Trạng thái:** ⚠️ Partial — dùng chung `AttendanceSessionService` (start/close) nhưng không có logic riêng cho final attendance, không so sánh dual-verification, không phát `ATTENDANCE_ALERT`

### Class Diagram

```plantuml
@startuml
title WF5.1 - Final Attendance (reuses WF3.3 session)

class AttendanceSessionController {
  +startSession(request)
  +closeSession(sessionId)
  +overrideRecord()
}

class AttendanceSessionService {
  +startSession()
  +closeSession()
}

note right of AttendanceSessionService
  Same API as departure attendance.
  No "final" session type or
  mismatch alert on close.
end note
@enduml
```

### State Chart

```plantuml
@startuml
title WF5.1 - Final attendance (generic session)

[*] --> SESSION_OPEN : startSession\n(at final checkpoint)
SESSION_OPEN --> SESSION_CLOSED : closeSession\n(all records resolved)

note right of SESSION_CLOSED
  Design requires:
  face count vs manual headcount compare
  → NOT implemented
end note
@enduml
```

### Sequence Diagram

```plantuml
@startuml
title WF5.1 - Final Attendance (as implemented)

actor "Tour Guide" as Guide
participant "AttendanceSessionController" as ASC
participant "AttendanceSessionService" as ASS

Guide -> ASC : POST /attendance/sessions/start\n(final checkpoint)
ASC -> ASS : startSession()
note right: same flow as WF3.3

Guide -> ASC : face captures + manual overrides
Guide -> ASC : POST /sessions/{id}/close
ASS --> Guide : summary counts

note over Guide, ASS
  WF5 design: mismatch → final attendance alert
  — NOT implemented
end note
@enduml
```

---

## WF5.2 — Bàn giao học sinh về trường

**Actors:** Tour Guide, Teacher, School  
**Trạng thái:** ❌ Chưa triển khai — không có API/entity xác nhận bàn giao Teacher

### Class Diagram

*(Chưa triển khai)*

### State Chart

*(Chưa triển khai)*

### Sequence Diagram

*(Chưa triển khai)*

---

## WF5.3 — Kết thúc tour & thu hồi GPS

**Actors:** Tour Guide, Operations Staff, KTBMS System  
**Trạng thái:** ❌ Chưa triển khai — không có `Confirm End Tour` API, không có GPS return workflow, `OperationPlanTransitionEvent.COMPLETE` không được gọi từ controller

### Class Diagram

*(Chưa triển khai)*

### State Chart

*(Chưa triển khai)*

### Sequence Diagram

*(Chưa triển khai)*

> **Ghi chú codebase:** `TrackingAdminController.unassignTracker()` và `DeviceRegistryService.revokeDevice()` tồn tại cho thao tác thủ công admin, nhưng không gắn với tour lifecycle.

---

## WF5.4 — Tạo báo cáo tour

**Actors:** Operations Staff, School  
**Trạng thái:** ❌ Chưa triển khai — chỉ có UI prototype (`03-Design/ui_prototype/.../OperationReport.tsx`), không có backend service

### Class Diagram

*(Chưa triển khai)*

### State Chart

*(Chưa triển khai)*

### Sequence Diagram

*(Chưa triển khai)*

---

## WF5.5 — Đánh giá & phản hồi

**Actors:** School, Parent, KTBMS System  
**Trạng thái:** ❌ Chưa triển khai — chỉ có UI prototype (`SubmitTourFeedback.tsx`); không có DB table hay API feedback/rating

### Class Diagram

*(Chưa triển khai)*

### State Chart

*(Chưa triển khai)*

### Sequence Diagram

*(Chưa triển khai)*

---

## Phụ lục — State machine đã có nhưng chưa kết nối WF5

Các transition sau tồn tại trong code nhưng **chưa có REST endpoint** kích hoạt từ luồng đóng tour:

```plantuml
@startuml
title WF5 - Planned but unwired transitions

state "OperationPlan" as OP {
  IN_PROGRESS --> COMPLETED : COMPLETE\n(no API)
}

state "Booking" as B {
  ONGOING --> COMPLETED : TOUR_COMPLETED\n(no API)
}

note bottom
  Cần bổ sung khi triển khai WF5.3:
  - PATCH /operation-plans/{id}/complete
  - Stop GPS ingest on COMPLETE
  - Close incidents → CLOSED
  - Trigger report generation (WF5.4)
end note
@enduml
```
