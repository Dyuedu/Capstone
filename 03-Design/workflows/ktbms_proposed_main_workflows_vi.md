


# KTBMS - Đề xuất và format các luồng nghiệp vụ chính

**Project:** VentourKids - Kids' Tour Booking and Monitoring System (KTBMS)
**Nguồn tham chiếu:** `06-Testing/AI/Report7_Final Project Report.pdf`, `02-Requirement/Report3_Software_Requirement_Specification.docx.md`, `02-Requirement/business_rule.md`, `02-Requirement/business-flow-summary.md`
**Ngày cập nhật:** 2026-07-27
**Mục đích:** Đề xuất danh sách các luồng nên có trong dự án và chuẩn hóa format trình bày theo kiểu step-by-step của Report7.

---

## 1. Nguyên tắc format

Report7 trình bày workflow theo cấu trúc:

| Step | Step Name | Detailed Description | Role | Note |
| :--: | --------- | -------------------- | ---- | ---- |

Áp dụng cho KTBMS, mỗi luồng nên có:

| Trường                         | Ý nghĩa                                                       |
| -------------------------------- | --------------------------------------------------------------- |
| **Flow ID**                | Mã luồng, ví dụ`WF-01`.                                   |
| **Tên luồng**            | Tên nghiệp vụ ngắn gọn, đọc vào hiểu ngay.             |
| **Mục tiêu**             | Kết quả nghiệp vụ cần đạt được.                       |
| **Actor chính/phụ**      | Vai trò thao tác và vai trò nhận kết quả/thông báo.    |
| **Use case/FR liên quan** | Mapping nguồn từ SRS.                                         |
| **Bảng bước xử lý**   | Bảng`Step \| Step Name \| Detailed Description \| Role \| Note`. |
| **Điểm kiểm soát**     | Rule, trạng thái, bảo mật, audit, exception.                |

Khuyến nghị không chỉ giữ 7 workflow lớn của SRS vì chúng hơi rộng. Nên tách thành **16 luồng trình bày** để cover đủ workflow web, mobile, vận hành hiện trường, an toàn, media, tài chính và governance.

---

## 2. Tổng quan các luồng đề xuất

```text
WF-01 Public Discovery & IAM
-> WF-02 Tour Package & Master Data
-> WF-03 Booking, Proposal & Contract
-> WF-04 Student Roster, Parent Linking & Documents
-> WF-05 Authorization, Privacy & Face Enrollment
-> WF-06 Operation Planning & Approval
-> WF-07 Pre-Tour Readiness & Plan Lock
-> WF-08 Field Execution & Checkpoint Attendance
-> WF-09 Tracking, GPS/LBS & Tracker Replacement
-> WF-10 Incident & Missing Student Escalation
-> WF-11 Media, Livestream & Moderation
-> WF-12 Tour Closure, Report & Archive
-> WF-13 Invoice, Payment & Refund
-> WF-14 Notification Priority & Fallback
-> WF-15 AI Assistant & Source Boundary
-> WF-16 Admin, Security, Audit & Data Lifecycle
```

| Flow ID | Tên luồng                                | Actor chính                                     | SRS/Epic/FR liên quan                  | Ghi chú đề xuất                                                     |
| ------- | ------------------------------------------ | ------------------------------------------------ | --------------------------------------- | ----------------------------------------------------------------------- |
| WF-01   | Public Discovery & IAM                     | Guest, User, Admin                               | Epic 01, 02; FR-01                      | Nên có để mở đầu lifecycle và phân quyền.                     |
| WF-02   | Tour Package & Master Data                 | Tour Manager, Tour Operator Staff                | Epic 12; FR-05                          | Gồm tour package, destination, provider, vehicle, tracker catalog.     |
| WF-03   | Booking, Proposal & Contract               | School Representative, Sales Staff, Tour Manager | Epic 08, 10, 11; FR-03                  | Luồng thương mại cốt lõi.                                         |
| WF-04   | Student Roster, Parent Linking & Documents | School Representative, Parent, Teacher           | Epic 05, 08, 09; FR-02, FR-03           | Dữ liệu học sinh là nền cho attendance, tracking, authorization.   |
| WF-05   | Authorization, Privacy & Face Enrollment   | Parent, School Representative, Teacher, System   | Epic 05, 09, 14; FR-04, FR-07, FR-16    | Tách riêng vì liên quan dữ liệu nhạy cảm.                       |
| WF-06   | Operation Planning & Approval              | Tour Operator Staff, Tour Manager                | Epic 11, 12; FR-06                      | Lập kế hoạch, gán resource, review/approve.                         |
| WF-07   | Pre-Tour Readiness & Plan Lock             | Tour Operator Staff, Tour Guide, Teacher, System | Epic 12, 13; FR-06, FR-21               | Tương đương checklist/pre-trip của Report7 nhưng adapt cho tour. |
| WF-08   | Field Execution & Checkpoint Attendance    | Tour Guide, Teacher, System                      | Epic 13, 14; FR-07, FR-08               | Luồng mobile quan trọng nhất ngày tour.                             |
| WF-09   | Tracking, GPS/LBS & Tracker Replacement    | Tour Operator Staff, Tour Guide, Tour Manager    | Epic 15, 16; FR-09, FR-10, FR-19, FR-21 | Cần tách khỏi attendance vì có device lifecycle.                   |
| WF-10   | Incident & Missing Student Escalation      | Teacher, Tour Guide, Tour Manager                | Epic 17; FR-12, FR-22                   | Luồng safety critical.                                                 |
| WF-11   | Media, Livestream & Moderation             | Tour Guide, Teacher, Parent, Tour Manager        | Epic 06, 18; FR-11, FR-17, FR-25        | Bị ràng buộc bởi authorization và retention.                       |
| WF-12   | Tour Closure, Report & Archive             | Tour Guide, Tour Manager, System                 | Epic 11, 12; FR-23, FR-26               | Đóng tour, freeze data, archive.                                      |
| WF-13   | Invoice, Payment & Refund                  | Sales Staff, Tour Manager, Admin                 | Epic 19                                 | Nên tách để dễ trace tài chính.                                  |
| WF-14   | Notification Priority & Fallback           | System, All roles, Admin                         | Epic 04; FR-13, FR-24                   | Cross-cutting nhưng nên có flow riêng.                              |
| WF-15   | AI Assistant & Source Boundary             | Guest, User, System                              | Epic 03; FR-18, FR-27                   | Quan trọng cho phần AI có kiểm soát nguồn.                        |
| WF-16   | Admin, Security, Audit & Data Lifecycle    | Admin, System                                    | Epic 20; FR-14, FR-20                   | Governance, RBAC, retention/anonymization.                              |

---

## 3. Chi tiết các luồng

### WF-01. Public Discovery & IAM

**Mục tiêu:** Cho phép Guest xem nội dung công khai, sau đó đăng ký/đăng nhập để truy cập chức năng theo vai trò.
**Use case liên quan:** UC-PUB-01..06, UC-AUTH-01..03, UC-ACC-01..03.

| Step | Step Name                     | Detailed Description                                                                                                   | Role       | Note                              |
| :--: | ----------------------------- | ---------------------------------------------------------------------------------------------------------------------- | ---------- | --------------------------------- |
|  1  | Xem website công khai        | Guest xem homepage, danh sách gói tour, chi tiết tour, news và contact.                                            | Guest      | Không cần đăng nhập.         |
|  2  | Tìm kiếm/lọc tour          | Guest lọc tour theo điểm đến, độ tuổi, thời gian, chủ đề, giá tham khảo.                                 | Guest      | Chỉ hiện tour`PUBLISHED`.     |
|  3  | Đăng ký hoặc đăng nhập | User tạo tài khoản, đăng nhập, reset password nếu cần.                                                         | Guest/User | Bắt đầu vùng protected.       |
|  4  | Xác định vai trò          | Hệ thống nạp role, permission, school/tour scope của user.                                                         | System     | RBAC bắt buộc.                  |
|  5  | Điều hướng dashboard      | Hệ thống đưa user vào dashboard đúng vai trò: Parent, School, Sales, Ops, Guide, Teacher, Tour Manager, Admin. | System     | Không cho truy cập chéo scope. |
|  6  | Quản lý profile/privacy     | User xem/sửa profile hoặc request anonymization nếu đủ điều kiện.                                              | User       | Audit cho thao tác nhạy cảm.   |

**Điểm kiểm soát:** Public content không cần auth; protected operations bắt buộc session hợp lệ; token hết hạn phải đăng nhập lại; mỗi role chỉ thấy dữ liệu trong phạm vi được cấp.

---

### WF-02. Tour Package & Master Data Management

**Mục tiêu:** Quản lý dữ liệu nền để booking và operation planning có đủ catalog hợp lệ.
**Use case liên quan:** UC-OPS-15, UC-TM-01, UC-TM-02, UC-TRK-01, UC-TRK-06.

| Step | Step Name                     | Detailed Description                                                                                 | Role                | Note                                      |
| :--: | ----------------------------- | ---------------------------------------------------------------------------------------------------- | ------------------- | ----------------------------------------- |
|  1  | Tạo/cập nhật tour package  | Nhập tên gói tour, mô tả, lịch trình mẫu, giá tham khảo, độ tuổi, capacity, ảnh, tags. | Tour Operator Staff | Cần draft trước publish.               |
|  2  | Quản lý destination partner | Cập nhật điểm đến, venue rules, sức chứa, liên hệ, ghi chú an toàn.                      | Tour Manager        | Dùng khi lập itinerary.                 |
|  3  | Quản lý transport provider  | Tạo provider, driver, vehicle type, vehicle, license/status.                                        | Tour Manager        | Kiểm tra availability.                   |
|  4  | Quản lý tracker device      | Đăng ký device code/QR, loại tracker, tình trạng, pin/signal nếu có.                         | Tour Operator Staff | Device chỉ gán một target active.      |
|  5  | Review và publish            | Manager review nội dung, capacity, policy trước khi publish tour package.                         | Tour Manager        | Chỉ`PUBLISHED` mới hiện public.      |
|  6  | Deactivate/archive            | Khi hết hiệu lực, package/provider/device được deactivate/archive theo policy.                 | Tour Manager/Admin  | Không xóa data đang được reference. |

**Điểm kiểm soát:** Không publish tour thiếu ảnh/thông tin cơ bản; không gán vehicle/tracker inactive; thay đổi master data ảnh hưởng booking/operation plan phải có log.

---

### WF-03. Booking, Proposal & Contract

**Mục tiêu:** Chuyển nhu cầu của trường thành booking đã xác nhận, có proposal và contract được duyệt.
**Use case liên quan:** UC-SCH-01, UC-SCH-02, UC-SCH-04, UC-SAL-01..06, UC-TM-07.

| Step | Step Name            | Detailed Description                                                                                                | Role                  | Note                                       |
| :--: | -------------------- | ------------------------------------------------------------------------------------------------------------------- | --------------------- | ------------------------------------------ |
|  1  | Submit Tour Request  | School Representative tạo booking request gồm ngày dự kiến, điểm đến, số học sinh, nhu cầu đặc biệt. | School Representative | Start workflow.                            |
|  2  | Claim/Review Request | Sales Staff nhận/claim request, kiểm tra tính khả thi, thông tin và capacity.                                 | Sales Staff           | Nếu invalid thì từ chối kèm lý do.   |
|  3  | Request Valid?       | Sales đánh giá request có đủ điều kiện lập proposal hay không.                                           | Sales Staff           | Decision Yes/No.                           |
|  4  | Prepare Proposal     | Tạo proposal/quotation gồm itinerary, giá, deposit, due date, terms, valid until.                                | Sales Staff           | Chỉ một active proposal.                 |
|  5  | Review Proposal      | Trường xem proposal, chấp nhận hoặc yêu cầu sửa.                                                            | School Representative | Nếu reject thì proposal void.            |
|  6  | Create Booking       | Khi proposal accepted, hệ thống tạo booking/tour instance ở trạng thái chờ hợp đồng.                      | System                | Accepted proposal không sửa trực tiếp. |
|  7  | Upload Contract      | Sales upload contract file và submit for approval.                                                                 | Sales Staff           | Contract bắt buộc trước confirm.       |
|  8  | Approve Contract     | Tour Manager duyệt hoặc reject contract.                                                                          | Tour Manager          | Sales không tự duyệt contract.          |
|  9  | Confirm Tour         | Khi proposal accepted + contract approved, Tour Manager confirm tour instance.                                      | Tour Manager          | Chuyển sang operation planning.           |
|  10  | Notify Stakeholders  | Hệ thống gửi thông báo cho school, sales, manager, operator.                                                   | System                | End successful flow.                       |

**Điểm kiểm soát:** Status nên đi theo chuỗi `DRAFT -> PENDING -> IN_CONSULTATION -> PROPOSAL_SENT -> ACCEPTED -> CONTRACT_UPLOADED -> CONTRACT_APPROVED -> CONFIRMED`; mọi transition cần audit log.

---

### WF-04. Student Roster, Parent Linking & Required Documents

**Mục tiêu:** Tạo nguồn dữ liệu học sinh đúng cho tour, liên kết phụ huynh và quản lý tài liệu bắt buộc.
**Use case liên quan:** UC-SCH-03, UC-SCH-05, UC-SCH-07, UC-PAR-01..04, UC-TEA-01, UC-TEA-02.

| Step | Step Name                   | Detailed Description                                                                    | Role                          | Note                                           |
| :--: | --------------------------- | --------------------------------------------------------------------------------------- | ----------------------------- | ---------------------------------------------- |
|  1  | Upload Student Roster       | Trường upload file roster cho booking/tour đã đủ điều kiện.                    | School Representative         | Excel/CSV theo template.                       |
|  2  | Validate Roster             | Hệ thống validate cột bắt buộc, duplicate, student code, DOB, parent contact.      | System                        | Lỗi phải trả về theo dòng/cột.           |
|  3  | Store Roster                | Nếu hợp lệ, hệ thống lưu student records và gán với tour/school/class.         | System                        | Roster là source of truth.                    |
|  4  | Request Teacher Accounts    | School Representative yêu cầu tài khoản teacher/supervisor cho tour.                | School Representative         | Teacher gán school/class/tour.                |
|  5  | Link Child                  | Parent liên kết con bằng CCCD/personal ID hoặc fallback keys hợp lệ.              | Parent                        | Phải match roster.                            |
|  6  | Submit Required Documents   | Parent upload document nếu được yêu cầu: giấy cam kết, y tế, ủy quyền.       | Parent                        | Có thể là status view trong MVP.            |
|  7  | Review Documents            | Trường/teacher review tài liệu và cập nhật trạng thái participation readiness. | School Representative/Teacher | Có lý do nếu reject.                        |
|  8  | Confirm Final Student Count | Trường xác nhận số học sinh cuối trước khi lock operation plan.                | School Representative         | Sau lock cần Tour Manager approval để sửa. |

**Điểm kiểm soát:** Parent không được tự tạo child không có trong roster; dữ liệu y tế/giấy tờ là sensitive; chỉ người được gán tour/class mới xem được.

---

### WF-05. Authorization, Privacy & Face Enrollment

**Mục tiêu:** Ghi nhận quyền liên quan đến face, media, livestream, tracker và cho phép face enrollment khi hợp lệ.
**Use case liên quan:** UC-PAR-05..07, UC-PAR-12, UC-TEA-03, UC-ATT-02, UC-ATT-03.

| Step | Step Name                      | Detailed Description                                                                             | Role                          | Note                                     |
| :--: | ------------------------------ | ------------------------------------------------------------------------------------------------ | ----------------------------- | ---------------------------------------- |
|  1  | Collect Authorization Evidence | Trường thu thập/xác nhận giấy ủy quyền từ phụ huynh theo quy trình ngoài hệ thống. | School Representative/Teacher | MVP ưu tiên paper-confirmed status.    |
|  2  | Record Authorization Scope     | Cập nhật scope: face attendance, media, livestream, selected tracker.                          | School Representative/Teacher | Parent có thể xem status.              |
|  3  | Validate Authorization         | Hệ thống kiểm tra student, tour, scope và actor có quyền cập nhật.                       | System                        | Invalid thì từ chối.                  |
|  4  | Start Face Enrollment          | Teacher mở màn hình đăng ký khuôn mặt cho student có face authorization.                | Teacher                       | Chỉ với student assigned.              |
|  5  | Capture Face Sample            | Chụp ảnh khuôn mặt bằng mobile camera, có thể chụp lại nếu chất lượng kém.         | Teacher                       | Field/mobile action.                     |
|  6  | Send to Face Service           | Hệ thống gửi sample sang face recognition service để quality check/extract embedding.       | System                        | Integration.                             |
|  7  | Face Sample Valid?             | Hệ thống nhận kết quả: hợp lệ, trùng, thiếu sáng, góc mặt không đạt.              | System                        | Decision Yes/No.                         |
|  8  | Save Enrollment                | Nếu hợp lệ, lưu embedding/metadata và đánh dấu student ready for face attendance.        | System                        | Dữ liệu sinh trắc học cần bảo vệ. |

**Điểm kiểm soát:** Không có authorization thì không face enrollment/face attendance; thay đổi authorization phải tạo lịch sử; face attendance chỉ là gợi ý, cần con người confirm.

---

### WF-06. Operation Planning & Approval

**Mục tiêu:** Tạo kế hoạch vận hành từ booking đã confirm, gán nhân sự, xe, tracker, checkpoint và duyệt trước ngày tour.
**Use case liên quan:** UC-OPS-01..10, UC-TM-03, UC-TM-04, UC-SCH-06.

| Step | Step Name               | Detailed Description                                                             | Role                       | Note                                  |
| :--: | ----------------------- | -------------------------------------------------------------------------------- | -------------------------- | ------------------------------------- |
|  1  | Create Operation Plan   | Tạo draft operation plan từ tour instance`CONFIRMED`.                        | Tour Operator Staff        | Start workflow.                       |
|  2  | Prepare Itinerary       | Lập timeline, activities, checkpoint, địa điểm, expected time.              | Tour Operator Staff        | Checkpoint phải theo thứ tự.       |
|  3  | Assign Groups           | Chia nhóm học sinh, gán teacher, guide, bus/group.                            | Tour Operator Staff        | Dựa trên final roster.              |
|  4  | Assign Vehicles/Drivers | Chọn vehicle, driver, provider theo capacity và availability.                  | Tour Operator Staff        | Không vượt sức chứa.             |
|  5  | Assign Trackers         | Gán tracker cho vehicle/group hoặc selected student nếu đủ điều kiện.    | Tour Operator Staff        | QR/device active.                     |
|  6  | Prepare Attendance List | Tạo danh sách điểm danh theo checkpoint/group.                               | System/Tour Operator Staff | Dùng cho mobile.                     |
|  7  | Submit for Review       | Operator gửi plan cho Tour Manager review.                                      | Tour Operator Staff        | Plan ở trạng thái submitted.       |
|  8  | Review Plan             | Manager review resource, policy, safety, cost, completeness.                     | Tour Manager               | Có thể return for revision.         |
|  9  | Approve Plan?           | Manager approve hoặc reject/return.                                             | Tour Manager               | Decision Yes/No.                      |
|  10  | Publish Plan            | Nếu approve, hệ thống publish schedule/assignment cho mobile và stakeholder. | System                     | Chưa lock nếu cần pre-tour checks. |

**Điểm kiểm soát:** Chỉ lập plan cho tour confirmed; plan phải có itinerary, vehicle, guide, attendance list, emergency contacts; mọi sửa đổi sau submit/approve cần log.

---

### WF-07. Pre-Tour Readiness & Plan Lock

**Mục tiêu:** Kiểm tra sẵn sàng trước khi tour diễn ra và khóa dữ liệu vận hành để tránh thay đổi đột ngột.
**Use case liên quan:** UC-OPS-16, UC-GUI-01, UC-TEA-01, UC-TRK-04, UC-FLD-01.

| Step | Step Name                       | Detailed Description                                                                                | Role                             | Note                                      |
| :--: | ------------------------------- | --------------------------------------------------------------------------------------------------- | -------------------------------- | ----------------------------------------- |
|  1  | Review Assignment               | Guide/Teacher xem tour được gán, danh sách học sinh, lịch trình, checkpoint, vehicle/group. | Tour Guide/Teacher               | Mobile readback.                          |
|  2  | Check Required Data             | Hệ thống kiểm tra final roster, authorization, emergency contacts, assignments.                  | System                           | Nếu thiếu thì blocking warning.        |
|  3  | Check Vehicle/Tracker Readiness | Kiểm tra xe, driver, tracker, pin/signal, device status.                                           | Tour Operator Staff/Tour Guide   | Tương đương checklist trong Report7. |
|  4  | Verify Offline Capability       | Mobile sync data cần thiết cho attendance/incident/tracker replacement offline.                   | System                           | Cần cho field operation.                 |
|  5  | Resolve Readiness Issues        | Operator/Manager sửa thiếu sót: nhân sự, xe, tracker, roster, tài liệu.                      | Tour Operator Staff/Tour Manager | Có audit nếu sau approval.              |
|  6  | Lock Operation Plan             | Manager hoặc hệ thống khóa plan trước giờ tour.                                              | Tour Manager/System              | Sau lock muốn sửa cần lý do.          |
|  7  | Send Pre-Tour Notification      | Gửi lịch trình/assignment cho guide, teacher, school, parent theo quyền.                        | System                           | End successful flow.                      |

**Điểm kiểm soát:** Không start tour nếu plan chưa approved/locked; post-lock changes cần manager authorization; offline cache cần sẵn sàng trước ngày tour.

---

### WF-08. Field Execution & Checkpoint Attendance

**Mục tiêu:** Vận hành tour ngoài hiện trường, cập nhật checkpoint và điểm danh an toàn theo group/activity.
**Use case liên quan:** UC-GUI-01..05, UC-ATT-01..05, UC-TEA-04, UC-TEA-05, UC-FLD-01.

| Step | Step Name                 | Detailed Description                                                          | Role                      | Note                               |
| :--: | ------------------------- | ----------------------------------------------------------------------------- | ------------------------- | ---------------------------------- |
|  1  | Start Tour/Activity       | Tour Guide bắt đầu tour, phase di chuyển hoặc activity trong mobile app. | Tour Guide                | Tour status/live phase.            |
|  2  | Update Checkpoint Status  | Guide cập nhật arrived/departed/completed cho checkpoint hiện tại.        | Tour Guide                | Notify Ops/Tour Manager.           |
|  3  | Start Attendance Session  | Teacher/Guide mở attendance session gắn với checkpoint/group/activity.     | Teacher/Tour Guide        | Session = OPEN.                    |
|  4  | Capture Face Attendance   | Nếu đủ authorization/enrollment, chụp ảnh và gọi face recognition.     | Teacher/Tour Guide        | Hỗ trợ, không thay thế manual. |
|  5  | Review Face Result        | Actor review suggestions, confidence, accept/reject từng student.            | Teacher/Tour Guide        | Human confirmation.                |
|  6  | Manual Headcount/Override | Điểm danh thủ công hoặc override có lý do bắt buộc.                  | Teacher/Tour Guide        | Audit log.                         |
|  7  | Headcount Match?          | Hệ thống so sánh present count với roster/expected count.                 | System                    | Decision Yes/No.                   |
|  8  | Close Attendance Session  | Khi đã xác nhận xong, đóng session và sync lên server.                | Teacher/Tour Guide/System | Offline thì queue sync.           |
|  9  | Continue Next Checkpoint  | Nếu hợp lệ, guide tiếp tục hành trình/activity tiếp theo.             | Tour Guide                | Loop mỗi checkpoint.              |

**Điểm kiểm soát:** Attendance session phải gắn checkpoint hợp lệ; mismatch chưa giải quyết thì chuyển sang WF-10; offline operation phải sync và resolve conflict.

---

### WF-09. Tracking, GPS/LBS & Tracker Replacement

**Mục tiêu:** Theo dõi vị trí xe/group/selected student, cảnh báo thiết bị và thay tracker tại hiện trường khi cần.
**Use case liên quan:** UC-TRK-01..06, UC-GUI-06, UC-TM-05, UC-TEA-04, UC-PAR-08.

| Step | Step Name                    | Detailed Description                                                                             | Role                       | Note                                   |
| :--: | ---------------------------- | ------------------------------------------------------------------------------------------------ | -------------------------- | -------------------------------------- |
|  1  | Pair Tracker                 | Gán tracker cho vehicle/group/selected student theo operation plan.                             | Tour Operator Staff        | Cần QR/device active.                 |
|  2  | Ingest Telemetry             | GPS/LBS device gửi payload gồm device, timestamp, location, battery, signal.                   | System                     | Reject payload thiếu field.           |
|  3  | Update Live Map              | Hệ thống cập nhật dashboard nội bộ và mobile summary theo role.                           | System                     | Parent chỉ xem summary được phép. |
|  4  | Monitor Battery/Signal       | Nếu pin yếu, mất tín hiệu, location stale thì tạo alert.                                  | System                     | Priority HIGH/CRITICAL tùy case.      |
|  5  | Replace Tracker in Field     | Guide scan QR tracker cũ, scan tracker mới, nhập lý do thay.                                 | Tour Guide                 | Hỗ trợ offline queue.                |
|  6  | Resolve Replacement Conflict | Nếu sync sau gây conflict, parent-facing status ưu tiên field-reported tracker với warning. | Tour Manager/System        | Manager verify sau.                    |
|  7  | Unpair/Return Tracker        | Khi tour kết thúc, tracker được thu hồi, unpair, set available.                            | Tour Operator Staff/System | Liên kết WF-12.                      |

**Điểm kiểm soát:** Vehicle tracking là default; selected individual tracker cần approval/authorization; không hiện raw GPS cho parent nếu SRS chỉ yêu cầu summary.

---

### WF-10. Incident & Missing Student Escalation

**Mục tiêu:** Xử lý sự cố, đặc biệt missing student, theo quy trình ưu tiên cao và có audit.
**Use case liên quan:** UC-INC-01..06, UC-EMG-01, UC-TM-06.

| Step | Step Name                  | Detailed Description                                                                                  | Role                                        | Note                                  |
| :--: | -------------------------- | ----------------------------------------------------------------------------------------------------- | ------------------------------------------- | ------------------------------------- |
|  1  | Detect Incident            | Teacher/Guide phát hiện sự cố hoặc attendance mismatch không giải quyết.                      | Teacher/Tour Guide/System                   | Start/trigger.                        |
|  2  | Create Incident Report     | Nhập type, severity, mô tả, thời gian, checkpoint/location, student liên quan.                   | Teacher/Tour Guide                          | Evidence optional.                    |
|  3  | Attach Evidence            | Upload ảnh/video/file/ghi chú nếu được phép và cần thiết.                                   | Teacher/Tour Guide                          | Liên quan privacy.                   |
|  4  | Notify Responsible Roles   | Hệ thống gửi alert đến Tour Manager, Operator, Guide, Teacher, Parent liên quan.                | System                                      | Priority theo severity.               |
|  5  | Acknowledge Incident       | Manager/Operator acknowledge và nhận xử lý.                                                       | Tour Manager/Tour Operator Staff            | Nếu chưa ack thì re-notify.        |
|  6  | Missing Student Escalation | Nếu missing student, hệ thống gắn last checkpoint, last location, guide, bus, group và escalate. | System                                      | Safety critical.                      |
|  7  | Update Resolution Progress | Người xử lý cập nhật action, contact, status, timeline.                                         | Tour Manager/Tour Operator Staff/Tour Guide | Audit từng update.                   |
|  8  | Resolve/Close Incident     | Manager đóng incident với resolution summary và follow-up complete.                               | Tour Manager                                | Nếu chưa xong thì post-processing. |
|  9  | Include in Report          | Sự cố được đưa vào operation report/post-tour review.                                         | System                                      | Liên kết WF-12.                     |

**Điểm kiểm soát:** Missing student là CRITICAL; incident chưa acknowledge không được im lặng; close incident cần resolution summary; parent chỉ nhận thông tin liên quan con mình.

---

### WF-11. Media, Livestream & Moderation

**Mục tiêu:** Chia sẻ hình ảnh/video/livestream trong tour mà vẫn đảm bảo authorization, moderation và retention.
**Use case liên quan:** UC-TEA-06, UC-TEA-07, UC-PAR-10, UC-PAR-11, UC-OBS-03, UC-OBS-04, UC-MED-01..03, UC-LIV-01..03.

| Step | Step Name                  | Detailed Description                                                                      | Role                                        | Note                                |
| :--: | -------------------------- | ----------------------------------------------------------------------------------------- | ------------------------------------------- | ----------------------------------- |
|  1  | Select Activity/Checkpoint | Chọn activity hoặc checkpoint cần upload media/livestream.                             | Tour Guide/Teacher/Accompanying Parent      | Gắn đúng tour/activity.          |
|  2  | Validate Authorization     | Hệ thống kiểm tra media/livestream authorization của học sinh liên quan.            | System                                      | Không hợp lệ thì reject.        |
|  3  | Upload Media               | Actor upload ảnh/video lên storage được phê duyệt.                                 | Tour Guide/Teacher/Accompanying Parent      | Cloudinary/S3, không lưu DB blob. |
|  4  | Review Media               | Moderator review nội dung, privacy, student visibility.                                  | Tour Guide/Tour Operator Staff/Tour Manager | Tùy policy.                        |
|  5  | Approve/Reject Media       | Nếu approve thì media hiện với parent/observer được phép; nếu reject ghi lý do. | Moderator/System                            | Audit.                              |
|  6  | Start Livestream           | Actor có quyền start LiveKit session nếu tour đang LIVE và policy thỏa.             | Tour Guide/Teacher/Accompanying Parent      | Token/session secured.              |
|  7  | Notify Viewers             | Parent/Observer được phép nhận push notification và join stream.                    | System                                      | Real-time notification.             |
|  8  | Stop/Record/Retain         | Kết thúc stream, quản lý recording và retention 7-30 ngày hoặc theo cấu hình.    | System/Tour Manager                         | Sau tour disable active live.       |

**Điểm kiểm soát:** Media/livestream authorization độc lập với face authorization; không có quyền thì không share; recordings cần restricted access và auto retention.

---

### WF-12. Tour Closure, Operation Report & Archive

**Mục tiêu:** Đóng tour sau khi hoàn tất checklist an toàn, freeze dữ liệu và tạo báo cáo.
**Use case liên quan:** UC-OPS-12, UC-OPS-13, UC-TM-08, UC-SCH-08, UC-PAR-13.

| Step | Step Name                     | Detailed Description                                                             | Role                       | Note                     |
| :--: | ----------------------------- | -------------------------------------------------------------------------------- | -------------------------- | ------------------------ |
|  1  | Initiate Tour Closure         | Guide chọn End Tour sau checkpoint/handover cuối.                              | Tour Guide                 | Start closure.           |
|  2  | Validate Completion Checklist | Hệ thống kiểm tra final attendance, handover, checklist, tracker, incident.   | System                     | Nếu thiếu thì stop.   |
|  3  | Ready for Closure?            | Hệ thống quyết định có đủ điều kiện đóng tour không.               | System                     | Decision Proceed/Stop.   |
|  4  | Freeze Attendance Data        | Khóa attendance/headcount records thành final operational record.              | System                     | Không sửa tùy tiện.  |
|  5  | Finalize Incidents            | Incident đã xử lý thì close; chưa xong chuyển post-processing/follow-up.  | System/Tour Manager        | Liên kết WF-10.        |
|  6  | Disable Live Monitoring       | Tắt real-time GPS, active livestream, live attendance view cho tour.            | System                     | Parent chỉ xem history. |
|  7  | Confirm Tracker Return        | Thu hồi/unpair tracker, cập nhật device available/lost/damaged.               | Tour Operator Staff/System | Asset management.        |
|  8  | Generate Operation Report     | Tạo report gồm attendance, incident, tracker, media, checklist, handover.      | System/Tour Manager        | Chỉ khi tour completed. |
|  9  | Archive Tour Data             | Archive dữ liệu theo retention policy và mở post-tour history được phép. | System                     | End workflow.            |
|  10  | Submit Feedback               | School Representative gửi feedback sau khi tour completed.                      | School Representative      | Optional.                |

**Điểm kiểm soát:** Không đóng tour nếu attendance/checklist cuối chưa xong; sau close không còn live monitoring; report phải trace được sự kiện an toàn.

---

### WF-13. Invoice, Payment & Refund

**Mục tiêu:** Quản lý hóa đơn, thanh toán và điều chỉnh tài chính gắn với booking/tour.
**Use case liên quan:** UC-PAY-01..04, UC-SAL-07.

| Step | Step Name                 | Detailed Description                                                         | Role                           | Note                           |
| :--: | ------------------------- | ---------------------------------------------------------------------------- | ------------------------------ | ------------------------------ |
|  1  | Create Invoice            | Tạo invoice từ booking/tour đã`CONFIRMED` hoặc giai đoạn hợp lệ.  | Sales Staff/Tour Manager       | Không tạo cho draft/pending. |
|  2  | Send Payment Information  | Gửi thông tin hóa đơn/thanh toán cho School Representative.            | System/Sales Staff             | Notification/email.            |
|  3  | Record Payment            | Ghi nhận số tiền, ngày, method, bằng chứng, actor.                     | Sales Staff/Tour Manager       | Audit.                         |
|  4  | Update Payment Status     | Hệ thống cập nhật unpaid/partial/paid/overdue.                           | System                         | Dashboard sales/manager.       |
|  5  | Request Adjustment/Refund | Khi có hủy tour/điều chỉnh, tạo refund/payment adjustment kèm lý do. | Sales Staff/Tour Manager       | Cần evidence nếu có.        |
|  6  | Approve Adjustment        | Vai trò được ủy quyền approve/reject adjustment.                       | Tour Manager/Admin             | Tùy policy.                   |
|  7  | View Payment History      | Sales/TM/Admin xem lịch sử tài chính và báo cáo doanh thu.            | Sales Staff/Tour Manager/Admin | Access controlled.             |

**Điểm kiểm soát:** Payment record cần actor/time/evidence; refund cần lý do; financial data phải phân quyền chặt.

---

### WF-14. Notification Priority & Fallback

**Mục tiêu:** Gửi thông báo đúng người, đúng mức ưu tiên, có retry/fallback và liên kết đến màn hình xử lý.
**Use case liên quan:** UC-NOT-01..04, FR-13, FR-24.

| Step | Step Name             | Detailed Description                                                                                 | Role   | Note                             |
| :--: | --------------------- | ---------------------------------------------------------------------------------------------------- | ------ | -------------------------------- |
|  1  | Business Event Occurs | Có sự kiện: booking, proposal, roster, authorization, plan, attendance, incident, media, payment. | System | Trigger.                         |
|  2  | Classify Priority     | Hệ thống gán priority Low/Medium/High/Critical theo rule.                                         | System | Missing student = Critical.      |
|  3  | Resolve Recipients    | Xác định người nhận theo role, school, tour, child link, assignment.                           | System | Không gửi vượt scope.        |
|  4  | Compose Message       | Tạo nội dung ngắn gọn và deep link đến màn hình xử lý/xem chi tiết.                      | System | Không lộ dữ liệu nhạy cảm. |
|  5  | Deliver Notification  | Gửi push/app notification; nếu configured thì email/SMS fallback.                                 | System | Retry queue.                     |
|  6  | Mark Read/Action      | User xem, mark read, hoặc mở action liên quan.                                                    | User   | UC-NOT-01/02.                    |
|  7  | Escalate if Needed    | Nếu Critical/HIGH không acknowledge, hệ thống escalate đến role tiếp theo.                    | System | Audit escalation log.            |

**Điểm kiểm soát:** CRITICAL phải có retry/fallback; parent chỉ nhận thông báo liên quan con mình; notification không thay thế incident workflow.

---

### WF-15. AI Assistant & Source Boundary

**Mục tiêu:** Hỗ trợ hỏi đáp về tour, chính sách, chuẩn bị, booking và thông tin được phép mà không vượt quyền.
**Use case liên quan:** UC-AI-01..03, FR-18, FR-27.

| Step | Step Name                | Detailed Description                                                                                             | Role              | Note                                                                                 |
| :--: | ------------------------ | ---------------------------------------------------------------------------------------------------------------- | ----------------- | ------------------------------------------------------------------------------------ |
|  1  | Ask Question             | Guest/User nhập câu hỏi trong AI Assistant.                                                                   | Guest/User        | Public hoặc authenticated context.                                                  |
|  2  | Determine Context Scope  | Backend xác định user role/session và nguồn dữ liệu được phép.                                        | System            | Client không được tự gửi context nhạy cảm.                                   |
|  3  | Build Authorized Context | Hệ thống chỉ đưa approved public info và requester-authorized assignment data.                             | System            | Không đưa raw GPS, health, biometric, incident details nếu không được phép. |
|  4  | Generate Answer          | AI trả lời dựa trên knowledge base/context hợp lệ.                                                         | System/AI Service | Có thể hỏi về tour/preparation/policy.                                           |
|  5  | Show Source Boundary     | Hiện scope/source boundary và cảnh báo nếu câu trả lời giới hạn.                                       | System            | UC-AI-03.                                                                            |
|  6  | Decline or Redirect      | Nếu không có nguồn hợp lệ hoặc câu hỏi vượt quyền, từ chối và redirect đến người phụ trách. | System            | Chống hallucination.                                                                |

**Điểm kiểm soát:** AI không được tiết lộ data ngoài permission; câu trả lời cá nhân hóa phải do backend build từ session hợp lệ; cần thông báo nguồn/ranh giới.

---

### WF-16. Admin, Security, Audit & Data Lifecycle

**Mục tiêu:** Quản trị tài khoản, phân quyền, policy, audit log, retention và anonymization.
**Use case liên quan:** UC-ADM-01..06, UC-ACC-03, FR-14, FR-20, FR-26.

| Step | Step Name                     | Detailed Description                                                                            | Role               | Note                                            |
| :--: | ----------------------------- | ----------------------------------------------------------------------------------------------- | ------------------ | ----------------------------------------------- |
|  1  | Manage Accounts               | Tạo/khóa/mở khóa account, gán role, gán school/tour scope.                                | Admin              | Account không xóa vật lý tùy tiện.        |
|  2  | Manage Role & Permission      | Cập nhật permission matrix, role policy và access scope.                                     | Admin              | RBAC trung tâm.                                |
|  3  | Configure System Policies     | Cấu hình notification, retention, media, tracking, AI boundary, auth policy.                  | Admin              | Cần audit.                                     |
|  4  | View Audit Logs               | Admin xem lịch sử thao tác nhạy cảm: booking, roster, auth, attendance, incident, payment. | Admin              | Immutable log.                                  |
|  5  | Monitor System Dashboard      | Theo dõi service status, usage, incident stats, reports.                                       | Admin/Tour Manager | Reporting.                                      |
|  6  | Process Anonymization Request | Xử lý yêu cầu ẩn danh/xóa dữ liệu cá nhân theo policy và legal basis.                | Admin/System       | Không phá vỡ record audit/operation.         |
|  7  | Apply Retention Policy        | Hệ thống archive/delete/anonymize data hết hạn theo category.                               | System/Admin       | Media/livestream/location có retention riêng. |

**Điểm kiểm soát:** Audit log immutable; retention configurable; anonymization không được làm mất tính toàn vẹn của operational/legal report.

---

## 4. Đề xuất đưa vào báo cáo

### Nên đưa vào section Main Workflows

Nếu báo cáo cần ngắn gọn, đưa **7 luồng cấp cao**:

| Main Flow                                      | Gồm các luồng chi tiết |
| ---------------------------------------------- | -------------------------- |
| 1. Booking & Sales Lifecycle                   | WF-01, WF-03, WF-13        |
| 2. Student, Parent & Authorization Preparation | WF-04, WF-05               |
| 3. Operation Planning & Readiness              | WF-02, WF-06, WF-07        |
| 4. Field Execution & Attendance                | WF-08                      |
| 5. Tracking, Safety & Incident                 | WF-09, WF-10               |
| 6. Media, Livestream & Communication           | WF-11, WF-14               |
| 7. Post-Tour Governance                        | WF-12, WF-15, WF-16        |

### Nên đưa vào appendix hoặc detailed workflow

Nếu cần trình bày đầy đủ như Report7, dùng **16 luồng chi tiết** ở trên. Cách này tốt hơn cho:

- review SRS/SDD;
- mapping test case;
- tạo Jira backlog;
- làm slide defense;
- vẽ BPMN/PlantUML/Mermaid sau này.

### Không nên tách riêng trong KTBMS

Report7 có các luồng `Home to School`, `School to Home`, `Created Stops`, `Driver/Bus Monitor Check-in`. Với KTBMS, các luồng này nên được **adapt** thành:

- `Checkpoint Attendance` thay cho bus stop pickup/dropoff;
- `Pre-Tour Readiness & Plan Lock` thay cho driver/bus monitor checklist;
- `Tracking & Tracker Replacement` thay cho device/vehicle monitoring;
- `Tour Closure & Handover` thay cho end-trip attendance reconciliation.

Lý do: KTBMS là tour học sinh theo booking/operation plan, không phải hệ thống tuyến xe bus cố định hằng ngày.
