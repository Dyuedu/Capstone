# VentourKids UX Spec

## 1. Scope and Source of Truth

- Source PRD: `/home/duy/develop/su26-sep490_g70/_bmad-output/planning-artifacts/prds/prd-VentourKids-2026-06-24/prd.md`
- PRD validation state: `pass-with-residual-risks`
- Scope rule: chỉ mô tả UX cho VentourKids MVP; không mở rộng product scope beyond PRD.
- Surface split:
  - Web: Admin, School Representative, Sales Staff, Tour Operator Staff, Tour Manager
  - Mobile/PWA: Parent, Teacher/School Supervisor, Tour Guide

## 2. Product UX Foundation

- VentourKids là hệ thống school-led. Phụ huynh theo dõi, không mua từng chỗ.
- Attendance không dùng QR attendance. QR chỉ dành cho device/tracker handling.
- Attendance chỉ hoàn tất khi face attendance support và manual headcount cùng được xác nhận.
- Group/vehicle GPS/LBS là lớp tracking mặc định.
- Selected individual tracker là ngoại lệ có lý do vận hành và consent.
- Safety UX phải luôn nói rõ: hệ thống hỗ trợ điều phối, không thay thế quyết định con người hay emergency services.

## 3. Role-Based UX Sitemap

### 3.1 Public / Shared Entry

- Public Home
- Tour Package Listing
- Tour Package Detail
- Contact / Lead Capture
- Login / Register

### 3.2 Web Sitemap by Role

#### School Representative

- Dashboard
- Booking Workspace
- Booking Detail
- Proposal / Contract Review
- Roster Import
- Roster Review / Error Repair
- Authorization Record Review
- Operation Plan Review
- Media Review Request
- Parent / School Document Review
- Notifications

#### Sales Staff

- Sales Dashboard
- Lead / Inquiry List
- Booking Request Intake
- Proposal Builder
- Contract Tracking
- Internal Billing Status
- Notifications

#### Tour Operator Staff

- Operations Dashboard
- Booking-to-Operation Queue
- Operation Plan Builder
- Vehicle / Group Assignment
- Tracker Planning
- Checklist Setup
- Tour Readiness Review
- Notifications

#### Tour Manager

- Live Operations Dashboard
- Active Tour Detail
- Incident Center
- Tracker Review Queue
- Media / Livestream Control
- Tour Closure Workspace
- Audit Snapshot
- Notifications

#### Admin

- Admin Dashboard
- User and Role Management
- Role Permission Matrix Console
- Policy Configuration
- Data Governance Settings
- Audit Log Explorer
- Sensitive Access Review

### 3.3 Mobile / PWA Sitemap by Role

#### Parent

- Parent Home
- Child Linking
- Child Profile / Consent Status
- Document Submission
- Trip Monitoring
- Media Gallery
- Livestream Viewer
- Media Review Request
- Notifications

#### Teacher / School Supervisor

- Assigned Tours
- Assigned Students
- Consent / Enrollment Readiness
- Face Enrollment
- Attendance / Headcount
- Incident Support
- Notifications

#### Tour Guide

- My Active Tour
- Checkpoint Attendance
- Manual Headcount
- Incident Report
- Checkpoint Status Update
- Media Upload
- Tracker Replacement
- Offline Sync Queue
- Notifications

## 4. UX Architecture Principles

- Mỗi role phải thấy đúng scope dữ liệu và đúng mức nhạy cảm.
- Web ưu tiên queue, dashboards, list-detail, review, approval.
- Mobile/PWA ưu tiên task-first, single-primary-action, offline-aware.
- Sensitive data không được lộ qua shortcut UI, preview ngầm, hoặc empty-state không kiểm soát.
- Parent-facing UX phải minh bạch nhưng không được ngụ ý “realtime tuyệt đối” khi tracker stale/offline.

## 5. Key User Journeys

### 5.1 School Representative: Booking Confirmation and Roster Upload

1. Mở dashboard và thấy booking cần xác nhận.
2. Vào Booking Detail để xem proposal, trạng thái thương mại, và tài liệu.
3. Xác nhận booking phía trường trong phạm vi được phép.
4. Mở Roster Import, tải file mẫu, upload roster.
5. Xem Roster Review để sửa duplicate, thiếu field, hoặc lỗi liên kết phụ huynh.
6. Kiểm tra Authorization Record Review.
7. Mở Operation Plan Review để xem xe, nhóm, guide, checkpoints.
8. Chốt booking-to-operation handoff khi đủ điều kiện.

### 5.2 Parent: Child Linking, Consent, Document Submission, and Trip Monitoring

1. Đăng nhập và mở Child Linking.
2. Nhập fallback identifiers theo flow được phép.
3. Hoàn tất liên kết child profile.
4. Vào Child Profile để xem consent status read-only.
5. Nếu hệ thống yêu cầu, mở Document Submission để nộp hồ sơ theo quy trình trường/tour.
6. Khi tour active, mở Trip Monitoring để xem checkpoint, attendance summary, vehicle/group location, media, livestream nếu được phép.
7. Nếu thấy media cần rà soát, gửi Media Review Request.

### 5.3 Teacher / School Supervisor: Assigned Student Supervision and Headcount

1. Mở Assigned Tours hoặc Assigned Students.
2. Vào danh sách học sinh được giao.
3. Xem consent/enrollment readiness cho từng học sinh.
4. Thực hiện face enrollment nếu được phép.
5. Tại checkpoint, hỗ trợ review attendance và manual headcount.
6. Nếu có học sinh chưa khớp hoặc không đủ consent, xem đúng trạng thái chặn.
7. Theo dõi thông báo incident liên quan nhóm/lớp của mình.

### 5.4 Tour Guide: Field Operation, Attendance, Incident Report, Media Upload, Tracker Replacement

1. Mở My Active Tour.
2. Chọn checkpoint hiện tại.
3. Vào Attendance để thực hiện face attendance và manual headcount.
4. Nếu có sự cố, tạo Incident Report hoặc Incident Draft khi offline.
5. Nếu cần, chụp và upload media cho tour.
6. Nếu tracker lỗi, mở Tracker Replacement và scan QR tracker mới.
7. Theo dõi Offline Sync Queue để biết bản ghi nào chưa sync.

### 5.5 Tour Manager: Live Operations Monitoring, Incident Escalation, Tracker Review, Tour Closure

1. Mở Live Operations Dashboard để xem active tours.
2. Vào Active Tour Detail khi có incident/tracker warning.
3. Xử lý Incident Center: acknowledge, escalate, update, resolve.
4. Mở Tracker Review Queue để xác nhận replacement hoặc selected-tracker case.
5. Kiểm soát Media / Livestream khi có issue nhạy cảm.
6. Cuối tour, mở Tour Closure Workspace.
7. Kiểm tra outstanding incidents, tracker assignments, media/livestream state.
8. Đóng tour và archive records theo policy.

### 5.6 Admin: RBAC, Policy, Audit, and Data Governance

1. Mở Admin Dashboard.
2. Quản lý Users and Roles.
3. Kiểm tra Role Permission Matrix Console.
4. Cập nhật Policy Configuration nếu cần thay stale threshold, retention, livestream recording rule.
5. Mở Audit Log Explorer để tra hành vi truy cập dữ liệu nhạy cảm.
6. Dùng Sensitive Access Review cho các case cần điều tra.

## 6. Critical UX States

| State | Meaning | UX treatment |
|---|---|---|
| `loading` | Đang lấy dữ liệu từ server | Skeleton hoặc loading container theo đúng bố cục screen |
| `empty` | Chưa có dữ liệu hợp lệ cho screen | Empty state nói rõ vì sao trống và hành động kế tiếp |
| `error` | Lỗi server hoặc validation không recover tự động | Message có nguyên nhân ngắn gọn + CTA retry hoặc back |
| `offline` | Thiết bị không có mạng | Banner cố định, không dùng toast ngắn |
| `saved locally` | Dữ liệu đã ghi tại thiết bị nhưng chưa lên HQ | Badge hoặc banner rõ ràng trên record |
| `sync pending` | Record đang chờ đồng bộ | Queue state với timestamp lưu local |
| `sync failed` | Đồng bộ thất bại | Nêu record nào fail và cho retry |
| `stale GPS` | Tracker quá ngưỡng stale | Hiện `Last Known Location` + thời điểm cập nhật cuối |
| `low battery` | Tracker pin yếu | Warning state ưu tiên trung bình/cao |
| `no consent` | Chưa đủ authorization/consent | Screen hoặc action bị chặn có lý do rõ |
| `access denied` | Role không có quyền | Không render dữ liệu nhạy cảm; chỉ hiện message permission |

## 7. Role-Based Visibility Rules for Sensitive Screens

### 7.1 Consent and Authorization

- Parent chỉ xem consent status của child đã link, read-only.
- Teacher / School Supervisor chỉ xem các consent flag cần cho nhóm được giao.
- School Representative xem và cập nhật records trong school scope.
- Tour Guide không thấy tài liệu consent gốc; chỉ thấy cờ “đủ/không đủ”.

### 7.2 Face Enrollment

- Parent chỉ được vào flow enrollment nếu policy cho phép role này trên child của mình.
- Teacher / School Supervisor có thể thực hiện enrollment cho assigned students.
- Tour Guide không có screen enrollment trong MVP.
- Admin/Tour Manager xem trail và trạng thái, không dùng flow enrollment như user field.

### 7.3 Selected-Student Location

- Parent chỉ thấy selected-student location nếu child của họ là target hợp lệ và policy cho phép.
- Teacher / School Supervisor chỉ thấy khi cần cho assigned student.
- Tour Guide chỉ thấy trong tour scope và case được giao.
- Tour Manager/Admin thấy đầy đủ hơn để điều phối.

### 7.4 Incident Evidence

- Parent không thấy incident evidence mặc định.
- Teacher / School Supervisor chỉ thấy phần evidence liên quan scope của mình nếu policy cho phép.
- Tour Guide thấy evidence do mình tạo hoặc cần xử lý.
- Tour Manager/Admin thấy đầy đủ để điều tra.

### 7.5 Media / Livestream

- Parent chỉ thấy approved media/livestream theo consent.
- School Representative có thể gửi request review/remove, không duyệt trực tiếp.
- Tour Guide / Teacher upload trong tour scope, không có quyền final approve.
- Tour Manager/Admin có screen approve/remove/control.

### 7.6 Audit Logs

- Chỉ Admin có audit explorer đầy đủ.
- Tour Manager chỉ thấy subset liên quan scope tour/operation khi policy cho phép.
- Các role khác không có screen audit logs.

## 8. Responsive and Platform Rules

- Web là desktop-first, chấp nhận tablet cho review nhẹ.
- Mobile/PWA là task-first, usable khi mạng yếu hoặc gián đoạn.
- Parent flow tối ưu cho read-mostly monitoring.
- Tour Guide flow tối ưu cho thao tác nhanh, ít nhập chữ, nhiều xác nhận trạng thái.
- Sensitive state luôn phải rõ trên cả mobile và web, không dựa vào hover.

## 9. Deliverable Mapping

- Role-based sitemap: có trong `## 3`
- Key journeys: có trong `## 5`
- UX states: có trong `## 6`
- Role-based visibility rules: có trong `## 7`

