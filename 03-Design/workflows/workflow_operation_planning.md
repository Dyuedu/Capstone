# Workflow: Operation Planning

**Project:** VentourKids (KTBMS) | **Group:** SEP490-G70
**Feature Module:** MF05 – Tour Operations & Resource Management
**Last Updated:** 2026-06-30

---

## Tổng quan

Sau khi TourInstance được CONFIRMED, Tour Operator Staff lập kế hoạch vận hành chi tiết. Tour Manager review và approve trước khi tour bắt đầu. SchoolRep xác nhận số lượng học sinh cuối cùng trước khi plan bị lock.

**OperationPlan Status:**
```
DRAFT → SUBMITTED → APPROVED (hoặc REVISION_REQUESTED → DRAFT) → LOCKED
```

---

## Workflow Diagram

```mermaid
sequenceDiagram
    actor OPS as Tour Operator Staff
    actor TM as Tour Manager
    actor SCH as School Representative
    participant SYS as System

    Note over OPS, SYS: PHASE 1 – Create Operation Plan
    TM->>OPS: Phân công cho tour CONFIRMED
    OPS->>SYS: Tạo OperationPlan (BR-30: chỉ cho CONFIRMED tour)
    SYS->>SYS: Plan status = DRAFT

    Note over OPS, SYS: PHASE 2 – Prepare Plan Components (BR-31)

    OPS->>SYS: Lập lịch trình (Itinerary)
    SYS->>SYS: Validate checkpoints theo thứ tự thời gian (BR-100)

    OPS->>SYS: Phân công xe + tài xế
    SYS->>SYS: Validate: capacity ≥ student count (BR-32)
    SYS-->>OPS: ✅ OK hoặc ❌ Capacity exceeded

    OPS->>SYS: Phân công Tour Guide
    SYS->>SYS: Validate: guide available, no conflict (BR-33)
    SYS-->>OPS: ✅ OK hoặc ❌ Conflict found

    OPS->>SYS: Gán tracker cho xe (vehicle tracker)
    SYS->>SYS: Validate: device AVAILABLE, unique assignment (BR-34, BR-35, BR-47)

    OPS->>SYS: Lập danh sách HS cần individual tracker
    SYS->>SYS: Validate: có INDIVIDUAL_TRACKER authorization (BR-28)
    TM->>SYS: Approve individual tracker plan

    OPS->>SYS: Chuẩn bị danh sách điểm danh
    OPS->>SYS: Cập nhật liên hệ khẩn cấp

    Note over OPS, TM: PHASE 3 – Submit & Review
    OPS->>SYS: Submit plan for review
    SYS->>SYS: Plan status = SUBMITTED
    SYS->>TM: Notification: Kế hoạch chờ duyệt

    TM->>SYS: Review plan (checklist: itinerary ✓, vehicle ✓, guide ✓, tracker ✓, attendance ✓, contacts ✓)

    alt Tour Manager Duyệt (BR-37)
        TM->>SYS: Approve plan
        SYS->>SYS: Plan status = APPROVED
        SYS->>OPS: Notification: Plan được duyệt
        SYS->>SCH: Notification: Kế hoạch đã sẵn sàng, cần xác nhận số HS
    else Tour Manager Trả lại
        TM->>SYS: Return with revision notes
        SYS->>SYS: Plan status = REVISION_REQUESTED
        SYS->>OPS: Notification: Cần chỉnh sửa + ghi chú TM
        OPS->>SYS: Cập nhật plan
        OPS->>SYS: Re-submit
    end

    Note over SCH, OPS: PHASE 4 – Student Count Confirmation
    SCH->>SYS: Xem kế hoạch vận hành
    SCH->>SYS: Confirm final student count (BR-55)
    SYS->>OPS: Notification: SchoolRep đã xác nhận số HS

    Note over OPS, SYS: PHASE 5 – Lock Plan
    OPS->>SYS: Lock plan before tour (BR-36)
    SYS->>SYS: Validate: plan APPROVED + school confirmed count
    SYS->>SYS: Plan status = LOCKED
    SYS->>SYS: TourInstance status → READY
    Note right of SYS: Thay đổi sau lock cần TM authorize (BR-36)
```

---

## Resource Assignment Validation Rules

### Vehicle Assignment (BR-32)

```mermaid
flowchart TD
    SELECT[Chọn xe từ danh sách AVAILABLE] --> CHECK_CAP{Capacity ≥ Student Count?}
    CHECK_CAP -->|Không| WARN[⚠ Cảnh báo: Không đủ sức chứa]
    CHECK_CAP -->|Có| CHECK_DRIVER{Tài xế available?}
    CHECK_DRIVER -->|Không| WARN2[⚠ Cảnh báo: Tài xế bận]
    CHECK_DRIVER -->|Có| ASSIGN[✅ Phân công xe thành công]
    WARN --> SELECT
    WARN2 --> SELECT
```

### Tracker Assignment (BR-34, BR-35, BR-47)

```mermaid
flowchart TD
    START([Yêu cầu gán tracker]) --> TYPE{Loại mục tiêu?}
    TYPE -->|Xe| VEH_CHECK{Device AVAILABLE?}
    TYPE -->|Học sinh được chọn| STU_CHECK{Có INDIVIDUAL_TRACKER auth?}
    
    VEH_CHECK -->|Không| UNAVAIL[❌ Thiết bị không khả dụng]
    VEH_CHECK -->|Có| UNIQUE_CHECK1{Thiết bị đang gán cho mục tiêu khác?}
    
    STU_CHECK -->|Không| NO_AUTH[❌ Chưa có ủy quyền từ trường]
    STU_CHECK -->|Có| TM_APPROVE{TM đã approve?}
    TM_APPROVE -->|Chưa| PEND[⏳ Chờ TM approve]
    TM_APPROVE -->|Rồi| UNIQUE_CHECK2{Thiết bị đang gán cho mục tiêu khác?}
    
    UNIQUE_CHECK1 -->|Có| DUAL[❌ Không cho phép gán kép]
    UNIQUE_CHECK1 -->|Không| ASSIGN_VEH[✅ Gán tracker cho xe]
    UNIQUE_CHECK2 -->|Có| DUAL
    UNIQUE_CHECK2 -->|Không| ASSIGN_STU[✅ Gán tracker cho học sinh]
```

---

## Plan Completion Checklist

```
OperationPlan DRAFT → SUBMITTED yêu cầu tất cả các mục sau (BR-31):

✅ Lịch trình (Itinerary)
   └── Tất cả checkpoints theo thứ tự thời gian (BR-100)
   └── Mỗi checkpoint có: loại, expected arrival, expected departure, điểm đến

✅ Phân công xe (Vehicle Assignments)
   └── Ít nhất 1 xe với tài xế
   └── Capacity ≥ student count mỗi nhóm (BR-32)

✅ Phân công Tour Guide (Guide Assignments)
   └── Ít nhất 1 guide
   └── Guide available, no conflict (BR-33)

✅ Tracker xe (Vehicle Tracker)
   └── Mỗi xe có 1 tracker hợp lệ (BR-34, BR-35, BR-47)

✅ Danh sách điểm danh (Attendance List)
   └── Đầy đủ học sinh theo roster

✅ Liên hệ khẩn cấp
   └── Ít nhất 1 số điện thoại khẩn cấp

Optional:
○ Individual tracker plan (nếu có HS cần giám sát cao)
○ Pre-departure checklist items
```

---

## Post-Lock Change Process

Khi cần thay đổi sau khi plan đã LOCKED (BR-36):

```mermaid
flowchart TD
    CHANGE_REQ[Yêu cầu thay đổi sau lock] --> TM_AUTH[Tour Manager authorize]
    TM_AUTH -->|Từ chối| NO_CHANGE[❌ Không được phép thay đổi]
    TM_AUTH -->|Approve| UNLOCK[Temporary unlock]
    UNLOCK --> UPDATE[Cập nhật plan]
    UPDATE --> LOG[Ghi audit log: actor, change, reason, timestamp]
    LOG --> RELOCK[Re-lock plan]
    RELOCK --> NOTIFY[Notify tất cả stakeholders]
```

---

## Business Rules Summary

| BR-ID | Rule | Phase |
|---|---|---|
| BR-28 | Individual tracker cần authorization + operational reason + TM approve | Phase 2 |
| BR-30 | Plan chỉ tạo cho CONFIRMED tour | Phase 1 |
| BR-31 | Plan phải đủ: itinerary, vehicle, guide, attendance, contacts | Phase 3 |
| BR-32 | Vehicle capacity ≥ student count | Phase 2 |
| BR-33 | Guide availability, no conflict | Phase 2 |
| BR-34, BR-35 | Tracker unique per target | Phase 2 |
| BR-36 | Changes after lock → TM authorize | Phase 5+ |
| BR-37 | TM must review and approve plan | Phase 3 |
| BR-47 | Vehicle tracker là default và mandatory | Phase 2 |
| BR-55 | SchoolRep confirm final student count trước khi lock | Phase 4 |
| BR-100 | Checkpoints theo thứ tự thời gian | Phase 2 |
