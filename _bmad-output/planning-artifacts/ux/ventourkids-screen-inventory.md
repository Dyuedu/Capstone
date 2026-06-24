# VentourKids MVP Screen Inventory

## 1. Web Screens

| Screen | Primary roles | Purpose | Scope tag |
|---|---|---|---|
| Public Home | Guest | Giới thiệu dịch vụ và entry vào contact / packages | MVP Must-Have |
| Tour Package Listing | Guest | Tìm và lọc gói tour | MVP Must-Have |
| Tour Package Detail | Guest | Xem chi tiết gói tour | MVP Must-Have |
| Login / Register | All web roles | Truy cập hệ thống | MVP Must-Have |
| School Dashboard | School Representative | Xem booking, tasks, notifications | MVP Must-Have |
| Booking Workspace | School Representative, Sales Staff | Tạo và quản lý booking request | MVP Must-Have |
| Booking Detail | School Representative, Sales Staff | Review proposal, contract, booking status | MVP Must-Have |
| Proposal / Contract Review | School Representative, Sales Staff | Xem điều kiện thương mại và xác nhận school-led booking | MVP Must-Have |
| Roster Import | School Representative | Upload roster | MVP Must-Have |
| Roster Review / Error Repair | School Representative | Sửa lỗi import, duplicate, missing fields | MVP Must-Have |
| Authorization Record Review | School Representative | Xem/cập nhật consent flags theo scope trường | MVP Must-Have |
| Operation Plan Review | School Representative | Xem xe, groups, guide, checkpoints | MVP Must-Have |
| Sales Dashboard | Sales Staff | Theo dõi leads và booking pipeline | MVP Must-Have |
| Proposal Builder | Sales Staff | Soạn proposal | MVP Must-Have |
| Contract Tracking | Sales Staff | Theo dõi hợp đồng | MVP Must-Have |
| Internal Billing Status | Sales Staff | Theo dõi thanh toán nội bộ | MVP Must-Have |
| Operations Dashboard | Tour Operator Staff | Queue booking-to-operation và readiness | MVP Must-Have |
| Operation Plan Builder | Tour Operator Staff | Tạo operation plan | MVP Must-Have |
| Vehicle / Group Assignment | Tour Operator Staff | Gán xe và group | MVP Must-Have |
| Tracker Planning | Tour Operator Staff | Lập kế hoạch tracker | MVP Must-Have |
| Checklist Setup | Tour Operator Staff | Chuẩn bị checklist vận hành | MVP Must-Have |
| Tour Readiness Review | Tour Operator Staff, Tour Manager | Xem trạng thái sẵn sàng trước tour | MVP Must-Have |
| Live Operations Dashboard | Tour Manager | Theo dõi tour active | MVP Must-Have |
| Active Tour Detail | Tour Manager | Xem tracker, checkpoints, attendance, incidents | MVP Must-Have |
| Incident Center | Tour Manager | Xử lý escalation và resolve incident | MVP Must-Have |
| Tracker Review Queue | Tour Manager | Review tracker replacement / selected-tracker cases | MVP Must-Have |
| Media / Livestream Control | Tour Manager | Review media requests, control livestream | MVP Must-Have |
| Tour Closure Workspace | Tour Manager | Đóng tour, unassign tracker, archive | MVP Must-Have |
| School Media Review Request | School Representative | Gửi yêu cầu review/remove media | MVP Must-Have |
| Admin Dashboard | Admin | Entry vào RBAC/policy/audit | MVP Must-Have |
| User and Role Management | Admin | Quản lý users và role assignments | MVP Must-Have |
| Role Permission Matrix Console | Admin | Xem/chỉnh quyền vai trò | MVP Must-Have |
| Policy Configuration | Admin | Cấu hình stale, retention, recording, notification rules | MVP Must-Have |
| Data Governance Settings | Admin | Quản lý rules dữ liệu nhạy cảm | MVP Must-Have |
| Audit Log Explorer | Admin | Xem audit log | MVP Must-Have |
| Sensitive Access Review | Admin | Điều tra access nhạy cảm | MVP Must-Have |
| Analytics Dashboard | Admin, Tour Manager | Phân tích nâng cao ngoài vận hành cốt lõi | Post-MVP |
| Bulk Media Moderation Console | Tour Manager, Admin | Duyệt media hàng loạt nâng cao | Demo-Limited |
| Advanced Search Workspace | Admin, Ops | Search nâng cao xuyên hệ thống | Post-MVP |

## 2. Mobile / PWA Screens

| Screen | Primary roles | Purpose | Scope tag |
|---|---|---|---|
| Parent Home | Parent | Entry vào child monitoring và notifications | MVP Must-Have |
| Child Linking | Parent | Liên kết child profile | MVP Must-Have |
| Child Profile / Consent Status | Parent | Xem consent status read-only | MVP Must-Have |
| Document Submission | Parent | Nộp tài liệu theo flow được phép | MVP Must-Have |
| Trip Monitoring | Parent | Xem checkpoint, attendance summary, vehicle/group location | MVP Must-Have |
| Media Gallery | Parent | Xem approved media | MVP Must-Have |
| Livestream Viewer | Parent | Xem livestream nếu được phép | Demo-Limited |
| Parent Media Review Request | Parent | Gửi yêu cầu rà soát media | MVP Must-Have |
| Parent Notifications | Parent | Xem notifications liên quan child/tour | MVP Must-Have |
| Assigned Tours | Teacher / School Supervisor | Xem tour được giao | MVP Must-Have |
| Assigned Students | Teacher / School Supervisor | Xem học sinh phụ trách | MVP Must-Have |
| Consent / Enrollment Readiness | Teacher / School Supervisor | Kiểm tra readiness trước enrollment | MVP Must-Have |
| Face Enrollment | Teacher / School Supervisor, allowed Parent | Thực hiện enrollment | MVP Must-Have |
| Attendance / Headcount | Teacher / School Supervisor, Tour Guide | Xác nhận attendance và headcount | MVP Must-Have |
| Incident Support | Teacher / School Supervisor | Theo dõi/hỗ trợ incident scope của mình | MVP Must-Have |
| Guide Active Tour | Tour Guide | Entry vào các tác vụ field | MVP Must-Have |
| Checkpoint Attendance | Tour Guide | Face attendance flow | MVP Must-Have |
| Manual Headcount | Tour Guide | Xác nhận headcount | MVP Must-Have |
| Incident Report | Tour Guide | Tạo incident hoặc draft offline | MVP Must-Have |
| Checkpoint Status Update | Tour Guide | Cập nhật trạng thái checkpoint | MVP Must-Have |
| Media Upload | Tour Guide, Teacher | Upload media | MVP Must-Have |
| Tracker Replacement | Tour Guide | Thay tracker tại hiện trường | MVP Must-Have |
| Offline Sync Queue | Tour Guide, Teacher | Xem pending sync / retry | MVP Must-Have |
| Mobile Notifications | Teacher, Guide, Parent | Xem notifications | MVP Must-Have |
| Guide Livestream Host | Tour Guide, Teacher | Bắt đầu / dừng livestream được chỉ định | Demo-Limited |
| Replay Library | Parent, Guide, Teacher | Xem lại livestream recording | Post-MVP |

## 3. Sensitive Screen Flags

### High sensitivity

- Child Linking
- Child Profile / Consent Status
- Face Enrollment
- Attendance / Headcount
- Incident Report
- Tracker Replacement
- Trip Monitoring
- Media / Livestream Control
- Audit Log Explorer
- Sensitive Access Review
- Policy Configuration
- Data Governance Settings

### Medium sensitivity

- Roster Import
- Roster Review / Error Repair
- Authorization Record Review
- Active Tour Detail
- Tracker Review Queue
- Document Submission
- Media Gallery
- Parent Media Review Request

### Low sensitivity

- Public Home
- Tour Package Listing
- Tour Package Detail
- Login / Register

