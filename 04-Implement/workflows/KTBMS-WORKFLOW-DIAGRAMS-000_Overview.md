# KTBMS — Workflow Diagrams Overview (PlantUML)

| Field | Value |
|-------|-------|
| **Document ID** | `KTBMS-WORKFLOW-DIAGRAMS-000` |
| **Version** | `1.0` |
| **Date** | `2026-07-27` |
| **Based on** | `03-Design/KTBMS_5_Main_Workflows_PlantUML.md` |
| **Codebase** | `05-Development/ventourkid-api`, `ventourkid-web`, `ventourkid-mobile` |

---

## Mục đích

Tài liệu này chia **5 luồng nghiệp vụ chính** (WF1–WF5) thành các **luồng con** hợp lý, mỗi luồng con có:

- **Class Diagram** — lớp/domain thực tế trong codebase
- **State Chart** — trạng thái và chuyển đổi (nếu có)
- **Sequence Diagram** — tương tác actor ↔ API ↔ service

Các luồng con **chưa triển khai** trong codebase được đánh dấu và **để trống diagram** theo yêu cầu.

---

## Tổng quan 5 luồng chính

```plantuml
@startuml
title KTBMS - Five Main Workflows (Linear)

left to right direction

rectangle "WF1\nBooking, Proposal\n& Contract Upload" as WF1 #LightBlue
rectangle "WF2\nPre-tour Preparation" as WF2 #LightGreen
rectangle "WF3\nTour Operation\n& Attendance" as WF3 #LightYellow
rectangle "WF4\nSafety Monitoring\n& Incident Management" as WF4 #LightCoral
rectangle "WF5\nTour Closing\n& Evaluation" as WF5 #Plum

WF1 --> WF2
WF2 --> WF3
WF3 --> WF4
WF4 --> WF5
@enduml
```

---

## Phân rã luồng con

| WF | Luồng con | Mô tả ngắn | Trạng thái | File |
|----|-----------|------------|------------|------|
| **WF1** | WF1.1 | Tạo Booking Request (School / Sales) | ✅ Done | [WF1](KTBMS-WORKFLOW-DIAGRAMS-001_WF1_Booking.md) |
| | WF1.2 | Sales Claim & Tư vấn | ✅ Done | |
| | WF1.3 | Tạo & Gửi Proposal | ✅ Done | |
| | WF1.4 | School Duyệt / Yêu cầu sửa Proposal | ✅ Done | |
| | WF1.5 | Contract Draft & TM Pre-sign Review | ✅ Done | |
| | WF1.6 | Upload PDF đã ký & Finalize | ✅ Done | |
| **WF2** | WF2.1 | Import danh sách học sinh (Roster) | ✅ Done | [WF2](KTBMS-WORKFLOW-DIAGRAMS-002_WF2_PreTour.md) |
| | WF2.2 | Mời & Liên kết tài khoản Phụ huynh | ✅ Done | |
| | WF2.3 | Đăng ký dữ liệu khuôn mặt | ✅ Done | |
| | WF2.4 | Vòng đời Operation Plan | ✅ Done | |
| | WF2.5 | Phân công xe / HDV / GPS | ✅ Done | |
| | WF2.6 | Ready Check & Khóa tour (LOCK → READY) | ⚠️ Partial | |
| **WF3** | WF3.1 | Giáo viên bàn giao học sinh cho HDV | ❌ Chưa triển khai | [WF3](KTBMS-WORKFLOW-DIAGRAMS-003_WF3_Attendance.md) |
| | WF3.2 | Bắt đầu tour (READY → IN_PROGRESS) | ❌ Chưa triển khai | |
| | WF3.3 | Điểm danh khuôn mặt + xác nhận thủ công | ✅ Done | |
| | WF3.4 | So sánh điểm danh & cảnh báo lệch | ❌ Chưa triển khai | |
| | WF3.5 | Leo thang học sinh mất tích | ⚠️ Partial | |
| **WF4** | WF4.1 | GPS realtime & theo dõi vị trí | ✅ Done | [WF4](KTBMS-WORKFLOW-DIAGRAMS-004_WF4_Safety.md) |
| | WF4.2 | Cập nhật tiến độ checkpoint trong tour | ❌ Chưa triển khai | |
| | WF4.3 | Tạo & quản lý sự cố (Incident) | ✅ Done | |
| | WF4.4 | Thông báo sự cố tự động | ❌ Chưa triển khai | |
| | WF4.5 | Upload media & kiểm soát truy cập | ⚠️ Partial | |
| **WF5** | WF5.1 | Điểm danh cuối tour | ⚠️ Partial | [WF5](KTBMS-WORKFLOW-DIAGRAMS-005_WF5_Closing.md) |
| | WF5.2 | Bàn giao học sinh về trường | ❌ Chưa triển khai | |
| | WF5.3 | Kết thúc tour & thu hồi GPS | ❌ Chưa triển khai | |
| | WF5.4 | Tạo báo cáo tour | ❌ Chưa triển khai | |
| | WF5.5 | Đánh giá & phản hồi | ❌ Chưa triển khai | |

**Chú thích:** ✅ Done = có API/service/UI tương ứng; ⚠️ Partial = một phần; ❌ = chưa có trong codebase.

---

## Anchor entity xuyên suốt

`OperationPlan` (`operation_plans`) là **điểm neo thực thi tour** — được tạo khi booking `CONFIRMED`, dùng làm `tourId` trong attendance, tracking, incident, media, livestream.

```plantuml
@startuml
title Cross-Workflow Entity Anchor

class Booking {
  +id: UUID
  +status: BookingStatus
  +channel: BookingChannel
}

class OperationPlan {
  +id: UUID
  +status: OperationPlanStatus
  +bookingId: UUID
}

class BookingVersion {
  +versionNo: int
  +status: BookingVersionStatus
}

class Contract {
  +status: ContractStatus
  +signedFileUrl: String
}

Booking "1" --> "0..*" BookingVersion : proposals
BookingVersion "1" --> "0..1" Contract
Booking "1" --> "0..1" OperationPlan : confirmed
@enduml
```

---

## Cấu trúc file

| File | Nội dung |
|------|----------|
| `KTBMS-WORKFLOW-DIAGRAMS-000_Overview.md` | Tổng quan, bảng phân rã (file này) |
| `KTBMS-WORKFLOW-DIAGRAMS-001_WF1_Booking.md` | WF1 — 6 luồng con |
| `KTBMS-WORKFLOW-DIAGRAMS-002_WF2_PreTour.md` | WF2 — 6 luồng con |
| `KTBMS-WORKFLOW-DIAGRAMS-003_WF3_Attendance.md` | WF3 — 5 luồng con |
| `KTBMS-WORKFLOW-DIAGRAMS-004_WF4_Safety.md` | WF4 — 5 luồng con |
| `KTBMS-WORKFLOW-DIAGRAMS-005_WF5_Closing.md` | WF5 — 5 luồng con |
