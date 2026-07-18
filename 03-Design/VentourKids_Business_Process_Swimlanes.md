# VentourKids — Business Process Swimlanes theo giai đoạn (WF1–WF5)

| Trường | Nội dung |
|---|---|
| **Project** | VentourKids (KTBMS) — SEP490-G70 |
| **Loại tài liệu** | Business Process Design — Phase-based Swimlanes |
| **Góc nhìn** | Theo **giai đoạn vòng đời tour** (không chia theo function/module) |
| **Vai trò soạn thảo** | Business Analyst + Solution Architect |
| **Ngày** | 2026-07-16 |
| **Nguồn** | `02-Requirement/`, `03-Design/workflows/`, ADR, `04-Implement/`, `05-Development/` |
| **Công cụ** | PlantUML Activity Diagram (swimlane) |

> Copy từng khối `@startuml` … `@enduml` vào [PlantUML Online](https://www.plantuml.com/plantuml) hoặc plugin IDE để render.

---

## 1. Mục đích & nguyên tắc chia giai đoạn

Tài liệu này thiết kế lại luồng nghiệp vụ theo **5 giai đoạn end-to-end** của một tour học sinh:

| Stage | Tên | Câu hỏi nghiệp vụ |
|---|---|---|
| **WF1** | Booking, Proposal & Contract | Tour đã được bán / xác nhận thương mại chưa? |
| **WF2** | Pre-tour Preparation | Đã sẵn sàng vận hành trước ngày đi chưa? |
| **WF3** | Tour Operation & Attendance | Tour đang chạy và điểm danh thế nào? |
| **WF4** | Safety Monitoring & Incident | An toàn, GPS, sự cố được xử lý ra sao? |
| **WF5** | Tour Closing & Evaluation | Tour kết thúc, báo cáo, đóng dữ liệu thế nào? |

**Không chia theo function** (Auth, Booking, Face, AI, …). Các function chỉ xuất hiện **bên trong** lane của giai đoạn tương ứng.

Function hỗ trợ (đăng ký/đăng nhập, catalog, admin, AI chatbot) nằm ở **Phụ lục A** — chúng là *enabler*, không phải stage trên spine tour.

---

## 2. Bản đồ End-to-End Main Workflow

```plantuml
@startuml
title KTBMS - End-to-End Main Workflow

left to right direction

rectangle "WF1\nBooking, Proposal\n& Contract Upload" as WF1
rectangle "WF2\nPre-tour Preparation" as WF2
rectangle "WF3\nTour Operation\n& Attendance" as WF3
rectangle "WF4\nSafety Monitoring\n& Incident Management" as WF4
rectangle "WF5\nTour Closing\n& Evaluation" as WF5

WF1 --> WF2
WF2 --> WF3
WF3 --> WF4
WF4 --> WF5
@enduml
```

### Gate chuyển giai đoạn

| Từ → Đến | Điều kiện gate (to-be) |
|---|---|
| WF1 → WF2 | Booking = `CONFIRMED` + Contract = `APPROVED` + OperationPlan stub tồn tại |
| WF2 → WF3 | OperationPlan = `LOCKED` + Roster hợp lệ + TourInstance chuyển `LIVE` |
| WF3 ↔ WF4 | Song song trong ngày tour: điểm danh (WF3) và giám sát/sự cố (WF4) |
| WF4 → WF5 | Tour kết thúc hiện trường; không còn session LIVE bắt buộc mở |
| WF5 done | Booking/Tour = `COMPLETED` + report + freeze field data |

> **Lưu ý:** WF3 và WF4 chạy **song song** trong ngày tour. Mũi tên WF3→WF4 trên overview là thứ tự *logic trình bày*, không phải bắt buộc tuần tự tuyệt đối.

---

## 3. Phạm vi nghiệp vụ theo giai đoạn

| Stage | Nội dung nằm trong giai đoạn | Không nằm ở giai đoạn này |
|---|---|---|
| **WF1** | Tạo booking, claim/tư vấn, proposal accept/reject, upload & duyệt hợp đồng, confirm tour | Roster chi tiết, ops plan đầy đủ, điểm danh |
| **WF2** | Roster upload, liên kết phụ huynh–con, ủy quyền (school-confirmed), face enrollment, lập & lock Operation Plan | Điểm danh checkpoint, livestream ngày tour |
| **WF3** | Bắt đầu tour LIVE, checkpoint, phiên điểm danh (face/manual), cập nhật tiến độ | Escalation sự cố lớn (thuộc WF4) |
| **WF4** | GPS/tracker monitoring, missing student, incident lifecycle, media/livestream an toàn | Đóng tour / báo cáo chính thức |
| **WF5** | Checklist kết thúc, đóng live/attendance, report, COMPLETED, audit/retention | Bán tour mới (quay lại WF1) |

### Actor legend (dùng chung mọi stage)

| Lane | Actor |
|---|---|
| SchoolRep | Đại diện trường |
| Sales | Nhân viên Sales |
| TourManager | Quản lý tour |
| OpsStaff | Tour Operator Staff |
| Teacher | Giáo viên |
| TourGuide | Hướng dẫn viên |
| Parent | Phụ huynh |
| System | Backend / job / external service |

---

## 4. Đánh giá nhanh As-Is → To-Be (theo giai đoạn)

| Stage | Maturity code | Quyết định thiết kế to-be |
|---|---|---|
| WF1 | **[Live]** | Happy path bắt buộc TM duyệt hợp đồng (không dùng `finalize` shortcut) |
| WF2 | **[Partial]** | Roster/AuthZ API còn gap; Plan status dùng `PENDING_PLANNING→IN_REVIEW→APPROVED→LOCKED` |
| WF3 | **[Partial]** | Face capture có; full attendance session API cần hoàn thiện |
| WF4 | **[Partial / Designed]** | Media/Live live; Incident controller còn designed |
| WF5 | **[Designed]** | COMPLETED external từ Ops; payment/invoice post-MVP |

---

# WF1 — Booking, Proposal & Contract Upload

## WF1.1. Mục tiêu giai đoạn

Chuyển từ **nhu cầu đặt tour** của trường sang **tour đã CONFIRMED** (đã ký & duyệt hợp đồng).

**Trạng thái Booking (to-be, ADR-03 / BR-117):**

```text
DRAFT → PENDING → IN_CONSULTATION → PROPOSAL_SENT → ACCEPTED
  → CONTRACT_UPLOADED → CONTRACT_APPROVED → CONFIRMED
  ↘ CANCELLED (sớm)
```

**Đầu vào:** SchoolRep đã đăng nhập; Tour Package `PUBLISHED` (xem Phụ lục A).  
**Đầu ra gate:** Booking `CONFIRMED` + OperationPlan stub `PENDING_PLANNING`.

## WF1.2. Swimlane tổng giai đoạn

```plantuml
@startuml
title WF1 — Booking, Proposal & Contract Upload (Phase Swimlane)

|SchoolRep|
start
:Chọn Tour Package PUBLISHED;
:Tạo Booking Request\n(DRAFT → submit PENDING);
|System|
:Validate tour + actor;
:Ghi BookingStatusHistory;
:Đưa vào Sales queue;

|Sales|
:Claim booking → IN_CONSULTATION;
:Tư vấn (ngoài / trong hệ thống);
:Tạo & gửi Proposal → PROPOSAL_SENT;

|SchoolRep|
if (Quyết định proposal?) then (Accept)
  |System|
  :Proposal = ACCEPTED (immutable);
  :Booking = ACCEPTED;
elseif (Reject) then
  |System|
  :Proposal = VOID;
  :Booking = IN_CONSULTATION;
  |Sales|
  :Chỉnh / gửi proposal mới;
  stop
elseif (Hết hạn) then
  |System|
  :Auto-VOID proposal;
  :Booking = IN_CONSULTATION;
  stop
endif

|Sales|
:Tạo Contract DRAFT + attach PDF đã ký;
:Submit duyệt → CONTRACT_UPLOADED;
|System|
:Notify Tour Manager;

|TourManager|
if (Duyệt hợp đồng?) then (Approve)
  |System|
  :Contract = APPROVED;
  :Booking = CONTRACT_APPROVED;
  |TourManager|
  :Confirm Tour Instance;
  |System|
  :Booking = CONFIRMED;
  :Tạo OperationPlan stub\nPENDING_PLANNING;
  :Notify SchoolRep + Sales + Ops;
  note right
    **GATE WF1 → WF2**
  end note
  stop
else (Reject)
  |System|
  :Contract = REJECTED;
  :Booking = ACCEPTED;
  |Sales|
  :Sửa / upload lại hợp đồng;
  stop
endif
@enduml
```

## WF1.3. Nhánh hủy sớm (trong WF1)

```plantuml
@startuml
title WF1 — Early Cancellation (DRAFT / PENDING / IN_CONSULTATION)

|SchoolRep|
start
:Yêu cầu hủy booking sớm;
|System|
:Validate transition;
:Booking = CANCELLED;
:Ghi history + reason;
:Notify Sales (nếu đã claim);
stop
@enduml
```

## WF1.4. Checkpoint kiểm soát WF1

- Một booking chỉ có **một proposal active** (BR-10).
- Không nhảy `PENDING` → `CONFIRMED`.
- Sales **không** tự duyệt hợp đồng (BR-12).
- Chỉ Tour Manager **confirm** sau `CONTRACT_APPROVED` (BR-13).
- Technical debt: API `finalize` tạm bỏ qua TM — **không thuộc happy path to-be**.

---

# WF2 — Pre-tour Preparation

## WF2.1. Mục tiêu giai đoạn

Sau `CONFIRMED`, chuẩn bị đủ dữ liệu & kế hoạch để tour có thể `LIVE`: roster, liên kết phụ huynh, ủy quyền, đăng ký khuôn mặt (nếu cần), khóa Operation Plan.

**Đầu vào gate:** Booking `CONFIRMED`.  
**Đầu ra gate:** OperationPlan `LOCKED` + roster hợp lệ (+ ủy quyền tối thiểu cho feature sẽ dùng).

Các luồng trong WF2 chạy **song song / xen kẽ**, không bắt buộc tuần tự tuyệt đối — nhưng **Lock Plan** là cổng cuối.

## WF2.2. Swimlane tổng giai đoạn (orchestration)

```plantuml
@startuml
title WF2 — Pre-tour Preparation (Phase Orchestration)

|System|
start
:Booking CONFIRMED\nOperationPlan = PENDING_PLANNING;

fork
  |SchoolRep|
  :Upload Student Roster (CSV/Excel);
  |System|
  if (Validate OK?) then (yes)
    :Lưu Student + TourAssignment;
  else (no)
    :Trả lỗi theo dòng;
    stop
  endif
  |Parent|
  :Liên kết con (mã HS / CCCD + DOB + SĐT);
  |System|
  :Tạo ParentChildLink (max 2 PH/HS);
fork again
  |SchoolRep|
  :Cập nhật ủy quyền school-confirmed\n(FACE / MEDIA / LIVE / TRACKER);
  |Teacher|
  :Hỗ trợ cập nhật (nếu được ủy quyền);
  |Parent|
  :Xem trạng thái (view-only MVP);
fork again
  |Teacher|
  :Face enrollment cho HS có FACE auth;
  |System|
  :Quality check + lưu embedding;
fork again
  |OpsStaff|
  :Lập Operation Plan\n(xe, guide, checkpoint, tracker, emergency);
  |SchoolRep|
  :Xác nhận headcount cuối;
  |OpsStaff|
  :Submit → IN_REVIEW;
  |TourManager|
  if (Duyệt plan?) then (Approve → Lock)
    |System|
    :Plan = APPROVED → LOCKED;
    :Publish xuống app hiện trường;
  else (Revision)
    |OpsStaff|
    :Sửa & submit lại;
    stop
  endif
end fork

|System|
:Kiểm tra gate WF2→WF3\n(Plan LOCKED + roster sẵn sàng);
note right
  **GATE WF2 → WF3**
end note
stop
@enduml
```

## WF2.3. Swimlane chi tiết — Roster & Parent link

```plantuml
@startuml
title WF2a — Roster Upload & Parent–Child Link

|SchoolRep|
start
:Tải template roster;
:Upload file cho tour CONFIRMED;
|System|
:Validate format / bắt buộc / trùng;
if (OK?) then (yes)
  :Persist students + assignments;
else (no)
  :Báo lỗi từng dòng;
  stop
endif
|Parent|
:Đăng nhập;
:Nhập định danh đối chiếu roster;
|System|
if (Match & < 2 parents?) then (yes)
  :ParentChildLink = VERIFIED;
  stop
else (no)
  :Từ chối liên kết;
  stop
endif
@enduml
```

## WF2.4. Swimlane chi tiết — Ủy quyền (Authorization)

```plantuml
@startuml
title WF2b — School-Confirmed Authorization Records

|SchoolRep|
start
:Thu thập giấy phép PH (offline);
:Gán Granted/Denied/Pending\ncho từng HS × loại quyền;
|System|
:Lưu record + lịch sử (không sửa âm thầm);
|Parent|
:Xem trạng thái ủy quyền của con;
|System|
note right
  Gate runtime cho WF3/WF4:
  Face / Media / Live / Tracker
  chỉ chạy khi có ủy quyền hợp lệ.
end note
stop
@enduml
```

## WF2.5. Swimlane chi tiết — Operation Plan lock

```plantuml
@startuml
title WF2c — Operation Plan Create / Review / Lock

|OpsStaff|
start
:Mở plan PENDING_PLANNING;
:Itinerary + checkpoints;
:Xe + tài xế + capacity check;
:Tour Guide + conflict check;
:Vehicle / individual tracker;
:Danh sách điểm danh + liên hệ KH;
|SchoolRep|
:Confirm final student count;
|OpsStaff|
:Submit → IN_REVIEW;
|System|
:Validate BR-31..35;

|TourManager|
if (Approve?) then (yes)
  :Lock plan;
  |System|
  :Plan = LOCKED;
  :Notify field apps;
  stop
else (no)
  |System|
  :Trả về chỉnh sửa + lý do;
  stop
endif
@enduml
```

## WF2.6. Checkpoint kiểm soát WF2

- Chỉ booking `CONFIRMED` mới lập plan đầy đủ (BR-30).
- Không vượt capacity xe; không conflict lịch guide/xe/tracker.
- Face enrollment chỉ khi có `FACE_ATTENDANCE` (BR-25/40).
- Parent view-only ủy quyền trong MVP (BR-23/24).
- Sau `LOCKED`, thay đổi cần TM + audit (BR-36/37).

---

# WF3 — Tour Operation & Attendance

## WF3.1. Mục tiêu giai đoạn

Thực thi tour trong ngày: chuyển `LIVE`, đến từng checkpoint, mở/đóng phiên điểm danh (face + manual), cập nhật tiến độ hoạt động.

**Đầu vào gate:** Plan `LOCKED`.  
**Song song với WF4:** Giám sát an toàn / sự cố xảy ra đồng thời trong ngày tour.

## WF3.2. Swimlane tổng giai đoạn

```plantuml
@startuml
title WF3 — Tour Operation & Attendance (Phase Swimlane)

|TourManager|
start
:Set TourInstance = LIVE;
|System|
:Notify TourGuide + Teacher + Ops;

|TourGuide|
:Bắt đầu phase / đến checkpoint;
:Cập nhật checkpoint status;

|TourGuide|
:Mở Attendance Session (OPEN);

|Teacher|
fork
  :Face capture / upload;
  |System|
  :Match embedding →\nMATCHED / LOW / NOT_MATCHED;
  |Teacher|
  :Xác nhận từng suggestion;
fork again
  :Điểm danh thủ công phần còn lại;
end fork

|Teacher|
if (Cần override?) then (yes)
  :Override + lý do bắt buộc;
  |System|
  :Audit log override;
endif

|TourGuide|
:Đóng Attendance Session;
|System|
:So khớp với roster;
if (Thiếu học sinh?) then (yes)
  :Cảnh báo thiếu → kích hoạt WF4;
else (no)
  :Dashboard SAFE tại checkpoint;
endif

|TourGuide|
:Cập nhật tiến độ / ghi chú hoạt động;
|System|
if (Còn checkpoint?) then (yes)
  |TourGuide|
  :Chuyển checkpoint tiếp theo;
else (no)
  note right
    Sẵn sàng chuyển WF5
    khi kết thúc hiện trường
  end note
endif
stop
@enduml
```

## WF3.3. Checkpoint kiểm soát WF3

- Điểm danh gắn checkpoint cụ thể (BR-38).
- Face chỉ hỗ trợ — người xác nhận cuối (BR-39).
- Override bắt buộc có lý do (BR-41).
- Lệch số lượng so với roster → cảnh báo sớm (chuyển xử lý WF4).

---

# WF4 — Safety Monitoring & Incident Management

## WF4.1. Mục tiêu giai đoạn

Trong lúc tour `LIVE`: giám sát GPS/tracker, xử lý missing student, quản lý incident, media/livestream có kiểm soát ủy quyền.

**Quan hệ với WF3:** Cùng thời điểm; WF4 là lớp **an toàn & giám sát**, WF3 là lớp **vận hành & điểm danh**.

## WF4.2. Swimlane tổng giai đoạn

```plantuml
@startuml
title WF4 — Safety Monitoring & Incident (Phase Swimlane)

|System|
start
:Tour LIVE — bật monitoring;

fork
  |System|
  :Nhận GPS từ vehicle / individual tracker;
  |TourManager|
  :Xem dashboard vị trí;
  |Parent|
  :Xem thông tin vị trí\n(đã lọc theo quyền);
fork again
  |TourGuide|
  :Phát hiện thiếu HS / sự cố;
  :Tạo Incident PENDING;
  |System|
  :Notify TM + Ops + start SLA timer;
  |TourManager|
  :Acknowledge → IN_PROGRESS;
  |System|
  if (Quá SLA?) then (yes)
    :ESCALATED;
  endif
  |TourGuide|
  :Cập nhật hiện trường;
  |TourManager|
  :Resolve + summary;
  |System|
  :Incident = RESOLVED;
  |Parent|
  :Nhận notify nếu liên quan con;
fork again
  |TourGuide|
  :Upload media / Start livestream;
  |System|
  if (Ủy quyền MEDIA/LIVE OK?) then (yes)
    :Moderation / LiveKit room;
    |Parent|
    :Xem nếu được phép;
    |TourGuide|
    :Stop live → recording S3;
  else (no)
    :Chặn / blur / từ chối;
  endif
end fork

|System|
note right
  Khi hiện trường kết thúc
  → GATE sang WF5
end note
stop
@enduml
```

## WF4.3. Swimlane chi tiết — Incident lifecycle

```plantuml
@startuml
title WF4a — Incident State Lifecycle

|TourGuide|
start
:Report Incident;
|System|
:PENDING;
|TourManager|
:ACKNOWLEDGED;
:IN_PROGRESS;
|System|
if (Timeout SLA?) then (yes)
  :ESCALATED;
endif
|TourManager|
:Đóng với biên bản;
|System|
:RESOLVED;
:Đưa vào feed báo cáo WF5;
stop
@enduml
```

## WF4.4. Checkpoint kiểm soát WF4

- Individual tracker chỉ khi có ủy quyền + TM approve plan (BR-28).
- Media/Live không hiển thị HS thiếu `MEDIA_VISIBILITY` / `LIVESTREAM_ACCESS`.
- Incident mở phải được theo dõi vào WF5 (không “mất” khi đóng tour).

---

# WF5 — Tour Closing & Evaluation

## WF5.1. Mục tiêu giai đoạn

Kết thúc hiện trường, đóng realtime, hoàn tất báo cáo vận hành, chuyển `COMPLETED`, khóa dữ liệu nhạy cảm, chuẩn bị audit/retention.

**Đầu vào:** TourGuide/TM xác nhận kết thúc ngày tour.  
**Đầu ra:** Tour/Booking `COMPLETED` + Operation Report.

## WF5.2. Swimlane tổng giai đoạn

```plantuml
@startuml
title WF5 — Tour Closing & Evaluation (Phase Swimlane)

|TourGuide|
start
:Checklist kết thúc tour;
:Xác nhận đóng livestream / attendance còn mở;
|System|
:Dừng GPS realtime / unpair tracker;
:Đóng session field còn mở;

|TourManager|
:Rà soát incident chưa RESOLVED;
if (Còn mở?) then (yes)
  :Bắt buộc resolve hoặc ghi chú chuyển tiếp;
endif
:Tạo / duyệt Operation Report;

|System|
:Booking / TourInstance = COMPLETED;
:Freeze chỉnh sửa field data nhạy cảm;
:Notify SchoolRep + Parent (tóm tắt);
:Ghi audit / áp dụng retention policy;

|Sales|
note right
  Invoice / Payment / Refund
  (BR-74+) — EPIC post-MVP,
  không chặn COMPLETED MVP.
end note
stop
@enduml
```

## WF5.3. Checkpoint kiểm soát WF5

- Không để livestream/attendance/GPS chạy sau khi đóng tour.
- Incident mở phải được xử lý hoặc ghi nhận trước báo cáo.
- `COMPLETED` là trạng thái terminal thương mại/vận hành (external từ Ops module theo ADR-03).

---

## 5. Ma trận Actor × Giai đoạn

| Actor | WF1 | WF2 | WF3 | WF4 | WF5 |
|---|:---:|:---:|:---:|:---:|:---:|
| SchoolRep | ● | ● | | ○ | ○ |
| Sales | ● | | | | ○ |
| TourManager | ● | ● | ○ | ● | ● |
| OpsStaff | ○ | ● | ○ | ● | ○ |
| Teacher | | ● | ● | ○ | ○ |
| TourGuide | | ○ | ● | ● | ● |
| Parent | | ● | ○ | ○ | ○ |
| System | ● | ● | ● | ● | ● |

● chính · ○ phụ / view / notify

---

## 6. Mapping Stage → Module kỹ thuật (chỉ để trace, không phải cách chia luồng)

| Stage | Module / API chính trong code |
|---|---|
| WF1 | `features/booking` — Booking / Version / Contract controllers |
| WF2 | `roster` (partial), authorization (designed), `OperationPlan` stub, face enroll APIs |
| WF3 | Face attendance captures, field mobile flows |
| WF4 | Livestream / Media controllers; Incident (designed); tracking |
| WF5 | Status COMPLETED + reporting (designed) |

---

# Phụ lục A — Enabler flows (ngoài spine WF1–WF5)

Các luồng này **không phải giai đoạn tour**, nhưng cần có để actor vào được WF1–WF5.

### A1. Onboarding & Auth (trước WF1)

```plantuml
@startuml
title Enabler — SchoolRep / Parent Onboarding & Login

|Guest|
start
fork
  :Đăng ký SchoolRep + OTP;
  |Admin|
  :Duyệt / revision / reject;
  |System|
  :Activate SCHOOL_REPRESENTATIVE;
fork again
  :Đăng ký Parent (phone OTP);
  |System|
  :Account role = PARENT;
fork again
  :Login → JWT session;
end fork
stop
@enduml
```

### A2. Catalog publish (điều kiện đầu vào WF1)

```plantuml
@startuml
title Enabler — Publish Tour Package (input của WF1)

|OpsStaff|
start
:Destination ACTIVE → Activity → Package DRAFT;
:Publish Package;
|System|
:Package = PUBLISHED;
|Guest|
:Browse public catalog;
note right
  SchoolRep chọn package PUBLISHED
  để bắt đầu WF1.
end note
stop
@enduml
```

### A3. Admin IAM & AI Assistant

- **Admin IAM:** chạy ngang toàn hệ thống (khóa account, role, policy) — không thuộc WF1–WF5.
- **AI Chatbot:** hỗ trợ Q&A mọi giai đoạn (đặc biệt Guest/Parent/SchoolRep trước và trong WF1–WF2); không thay thế quy trình thương mại/vận hành.

---

## 7. Khuyến nghị triển khai theo giai đoạn

1. **Ổn định WF1** — đóng gap `finalize` bypass; giữ state machine ADR-03.
2. **Ưu tiên WF2** — roster + authorization API (blocker lớn nhất trước field day).
3. **Hoàn thiện WF3 session attendance** + đồng bộ mobile Teacher/Guide.
4. **WF4 Incident module** + harden Live/Media consent gates.
5. **WF5 report + COMPLETED** trước khi làm payment EPIC.

---

## 8. Tài liệu tham chiếu

| Stage | Tài liệu chính |
|---|---|
| Overview | `02-Requirement/business-flow-summary.md` |
| WF1 | `03-Design/workflows/workflow_booking.md`, ADR-02/03/04, Booking EDS |
| WF2 | `workflow_operation_planning.md`, `workflow_consent_authorization.md` |
| WF3–WF4 | `workflow_field_execution.md`, `workflow_incident_media.md`, FACE/MEDIA IMP |
| WF5 | `business-flow-summary.md` §§12–13, BR-72..75 |
| Rules | `02-Requirement/business_rule.md` |

---

*Tài liệu chia theo giai đoạn WF1–WF5. Cập nhật khi gate/status ADR thay đổi.*
