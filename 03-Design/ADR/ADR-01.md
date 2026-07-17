# ADR-01: Thiết kế cơ sở dữ liệu quan hệ cho hệ thống VentourKids

| Trường        | Nội dung                                              |
|---------------|-------------------------------------------------------|
| **ID**        | ADR-01                                                |
| **Tiêu đề**   | Thiết kế lược đồ CSDL quan hệ cho VentourKids KTBMS  |
| **Trạng thái**| Accepted                                              |
| **Ngày**      | 2026-06-30                                            |
| **Tác giả**   | Nhóm kiến trúc – SEP490 G70                           |
| **Tài liệu tham chiếu** | `03-Design/ventourkids_erd.drawio.html`, `03-Design/Report4_Software_Design_Document.md` |

---

## 1. Bối cảnh (Context)

VentourKids là hệ thống đặt tour và giám sát trẻ em (Kids' Tour Booking and Monitoring System – KTBMS). Hệ thống phục vụ nhiều tác nhân: Phụ huynh, Giáo viên, Đại diện trường học, Nhân viên kinh doanh, Nhân viên vận hành tour, Hướng dẫn viên, Quản lý tour, và Admin. Phạm vi MVP đã được điều chỉnh theo các quyết định thiết kế sau:

- Không triển khai xác nhận đồng ý của phụ huynh theo thời gian thực (dynamic consent). Thay vào đó, hệ thống lưu trữ hồ sơ ủy quyền do nhà trường quản lý (`student_tour_authorizations`).
- Nhóm học sinh không phải là mục tiêu định vị GPS. Định vị GPS/LBS mặc định áp dụng cho **xe** và **học sinh được chọn** (yêu cầu giám sát cao hơn).
- Mã QR trên thiết bị GPS/LBS vật lý được dùng để gán và thay thế thiết bị trong trường.
- Các lịch sử thay thế thiết bị (`device_replacement_logs`) được ghi lại với đầy đủ thông tin.

Đội ngũ cần đưa ra quyết định về cách tổ chức lược đồ CSDL để hỗ trợ toàn bộ các nghiệp vụ này một cách nhất quán và có thể mở rộng.

---

## 2. Vấn đề cần quyết định (Decision Drivers)

- **Tính toàn vẹn dữ liệu**: Quan hệ giữa các thực thể phải được ràng buộc chặt (FK, PK) để tránh dữ liệu mồ côi.
- **Khả năng kiểm tra (Auditability)**: Mọi thao tác quan trọng (phân quyền, gán thiết bị, thay thế thiết bị, điểm danh) phải để lại dấu vết.
- **Phân vùng logic (Bounded Context)**: Lược đồ phải phản ánh rõ ràng các miền nghiệp vụ để hỗ trợ phát triển và bảo trì theo từng nhóm tính năng.
- **Khả năng mở rộng**: Thiết kế phải cho phép bổ sung tính năng (ví dụ: AI, báo cáo nâng cao) mà không cần tái cấu trúc lớn.
- **Bảo mật dữ liệu cá nhân**: Thông tin định danh học sinh phải được băm hoặc che giấu một phần.

---

## 3. Các phương án đã xem xét (Options Considered)

### Phương án A: Một bảng người dùng duy nhất với cột `role`
Gộp tất cả loại người dùng vào bảng `users` với trường `role` phân biệt.

- **Ưu điểm**: Đơn giản khi truy vấn thông tin người dùng cơ bản.
- **Nhược điểm**: Khó mở rộng khi mỗi role có thuộc tính riêng biệt; cột nullable tràn lan; vi phạm nguyên tắc Single Responsibility.

### Phương án B: Tách bảng Profile theo từng Role (Đã chọn)
Bảng `account` lưu thông tin xác thực chung. Mỗi role có bảng profile riêng (`parent_profiles`, `teacher_profiles`, `school_representative_profiles`, `sales_staff_profiles`, `tour_operator_profiles`, `tour_guide_profiles`, `tour_manager_profiles`, `admin_profiles`) liên kết qua FK `account_id`.

- **Ưu điểm**: Tách biệt mối quan tâm, dễ mở rộng thuộc tính cho từng role; tuân thủ chuẩn hóa 3NF; hỗ trợ RBAC qua `roles`, `permissions`, `account_roles`, `role_permissions`.
- **Nhược điểm**: Số lượng bảng nhiều hơn, JOIN phức tạp hơn khi truy vấn đa vai trò.

### Phương án C: Microservices với CSDL riêng biệt
Mỗi bounded context có CSDL độc lập.

- **Ưu điểm**: Cô lập hoàn toàn, dễ scale độc lập.
- **Nhược điểm**: Phức tạp hóa giao dịch phân tán; không phù hợp với quy mô MVP của dự án Capstone; chi phí triển khai cao.

---

## 4. Quyết định (Decision)

**Chọn Phương án B**: Sử dụng một CSDL quan hệ (PostgreSQL) duy nhất với lược đồ được phân chia theo **9 bounded context** sau:

| STT | Bounded Context | Các bảng chính |
|-----|----------------|----------------|
| 1 | **Identity & Access** | `account`, `roles`, `permissions`, `account_roles`, `role_permissions` |
| 2 | **School & Student** | `schools`, `classes`, `students`, `student_class_enrollments`, `parent_profiles`, `teacher_profiles`, `school_representative_profiles`, `parent_child_links` |
| 3 | **Sales & Booking** | `destinations`, `activities`, `tour_packages`, `tour_package_items`, `tour_requests`, `tour_request_items`, `bookings`, `contracts`, `invoices`, `payments`, `transport_providers`, `vehicles` |
| 4 | **Operation Planning** | `operation_plans`, `itinerary_items`, `vehicle_assignments`, `tour_groups`, `tour_group_members`, `tour_participants`, `guide_assignments`, `checklist_items` |
| 5 | **Documents & Authorization** | `file_resources`, `student_tour_authorizations` |
| 6 | **Attendance & Offline** | `attendance_sessions`, `attendance_records`, `attendance_overrides` |
| 7 | **Tracking & Devices** | `gps_devices`, `tracker_assignments`, `device_replacement_logs`, `tracking_points`, `tracking_alerts` |
| 8 | **Incident & Media** | `incidents`, `incident_evidences`, `media_items`, `media_student_tags`, `livestream_sessions` |
| 9 | **Notification & Audit** | `notifications`, `notification_recipients`, `audit_logs` |

---

## 5. Các nguyên tắc thiết kế được áp dụng (Design Principles)

### 5.1 Khóa chính và định danh
- **Tất cả PK đều là UUID** (không dùng auto-increment integer) để hỗ trợ phân tán, tránh lộ thứ tự record, và đảm bảo tính duy nhất khi merge/import dữ liệu.
- Các trường nghiệp vụ có ràng buộc duy nhất dùng `UNIQUE KEY` riêng (ví dụ: `account.email`, `roles.code`, `vehicles.license_plate`, `contracts.contract_no`).

### 5.2 Mô hình RBAC phân tầng

```
account ──< account_roles >── roles ──< role_permissions >── permissions
```

- Role được định nghĩa bởi code duy nhất (ví dụ: `ADMIN`, `SALES_STAFF`, `SCHOOL_REP`, `PARENT`, `TEACHER`, `TOUR_GUIDE`, `TOUR_OPERATOR`, `TOUR_MANAGER`).
- Việc gán role (`account_roles.assigned_by_account_id`) được ghi lại để kiểm tra.
- Fine-grained permission được kiểm tra qua `role_permissions`.

### 5.3 Bảo vệ dữ liệu cá nhân học sinh
- `students.personal_identifier_hash`: Băm (SHA-256 hoặc bcrypt) của số định danh cá nhân để tìm kiếm mà không lưu rõ.
- `students.personal_identifier_last4`: 4 ký tự cuối để hiển thị xác nhận cho người dùng có thẩm quyền.
- Họ tên (`full_name`) được lưu rõ vì cần hiển thị trong nghiệp vụ vận hành.

### 5.4 Định vị GPS/LBS theo đối tượng mục tiêu

```
gps_devices ──< tracker_assignments (target_type: VEHICLE | SELECTED_STUDENT) >── vehicles / students
```

- `tracker_assignments.target_type` chỉ nhận hai giá trị: `VEHICLE` và `SELECTED_STUDENT`.
- Học sinh được gán thiết bị riêng phải có ủy quyền hợp lệ (`student_tour_authorizations`).
- Nhóm học sinh (tour groups) **không** là mục tiêu GPS trực tiếp.

### 5.5 Ghi nhật ký thay thế thiết bị

```
device_replacement_logs {
  id, operation_plan_id,
  old_device_id (FK -> gps_devices),
  new_device_id (FK -> gps_devices),
  replaced_by_account_id, reason, replaced_at, sync_status
}
```

Mọi lần thay thế thiết bị vật lý bằng QR scan đều tạo một bản ghi trong `device_replacement_logs`. Trạng thái `sync_status` theo dõi việc thiết bị mới đã nhận cấu hình từ backend hay chưa.

### 5.6 Phân quyền xem media theo ủy quyền

```
media_items ──< media_student_tags >── students
```

- `media_student_tags` liên kết media với học sinh được gắn thẻ.
- Phụ huynh chỉ xem media của con mình thông qua kiểm tra `parent_child_links` và `student_tour_authorizations`.
- Giáo viên xem media của học sinh trong lớp mình phụ trách.

### 5.7 Thông báo theo người nhận (Per-Recipient)

```
notifications ──< notification_recipients (account_id, delivery_status, read_at) >
```

Thay vì lưu `status` trong bảng `notifications` (áp dụng chung cho tất cả), mỗi người nhận có hàng riêng trong `notification_recipients` để theo dõi trạng thái giao/đọc độc lập.

### 5.8 Trường thời gian chuẩn
Mọi bảng đều có:
- `created_at: timestamp` – thời điểm tạo record.
- `updated_at: timestamp` – thời điểm cập nhật cuối.
- Các bảng nghiệp vụ quan trọng bổ sung thêm timestamp sự kiện: `signed_at`, `frozen_at`, `replaced_at`, `paid_at`, `resolved_at`, v.v.

---

## 6. Hệ quả (Consequences)

### 6.1 Hệ quả tích cực
- **Toàn vẹn referential** được đảm bảo hoàn toàn qua FK constraints.
- **Kiểm tra (Audit trail)** đầy đủ: phân quyền, gán thiết bị, thay thế thiết bị, điểm danh đều có dấu vết actor + timestamp.
- **Phân tách nghiệp vụ rõ ràng**: các nhóm phát triển có thể làm việc song song trên các bounded context.
- **Khả năng mở rộng**: thêm loại thiết bị mới, loại ủy quyền mới, hay loại thông báo mới không đòi hỏi thay đổi lược đồ cốt lõi.
- **Bảo vệ dữ liệu học sinh**: định danh được băm, chỉ lưu 4 ký tự cuối hiển thị.

### 6.2 Hệ quả tiêu cực / Rủi ro
- **Số bảng lớn** (~40+ bảng): cần quản lý schema cẩn thận bằng Hibernate `ddl-auto:update` + reference SQL thủ công.
- **JOIN phức tạp**: các query liên vùng (ví dụ: lấy tất cả media của học sinh một phụ huynh) cần nhiều JOIN. Cần caching layer (Redis) cho các query thường xuyên.
- **CSDL đơn (Single DB)**: là điểm nghẽn duy nhất. Cần kế hoạch read replica và connection pooling (HikariCP) từ sớm.
- **UUID làm PK**: hiệu năng index kém hơn so với sequential integer trên một số CSDL. Nên dùng UUID v7 (time-ordered) hoặc ULID để giảm phân mảnh index.

---

## 7. Sơ đồ tóm tắt các Bounded Context

```
+---------------------------+---------------------------+---------------------------+
|   Identity & Access       |   School & Student        |   Sales & Booking         |
|  ─────────────────        |  ─────────────────────    |  ─────────────────────    |
|  account                  |  schools                  |  destinations             |
|  roles                    |  classes                  |  tour_packages            |
|  permissions              |  students                 |  tour_requests            |
|  account_roles            |  parent_profiles          |  bookings                 |
|  role_permissions         |  teacher_profiles         |  contracts                |
|                           |  parent_child_links        |  invoices / payments      |
+---------------------------+---------------------------+---------------------------+
|   Operation Planning      |  Documents & Auth         |  Attendance & Offline     |
|  ─────────────────        |  ─────────────────────    |  ─────────────────────    |
|  operation_plans          |  file_resources           |  attendance_sessions      |
|  itinerary_items          |  student_tour_            |  attendance_records       |
|  vehicle_assignments      |    authorizations         |  attendance_overrides     |
|  tour_groups              |                           |                           |
|  tour_participants        |                           |                           |
+---------------------------+---------------------------+---------------------------+
|  Tracking & Devices       |  Incident & Media         |  Notification & Audit     |
|  ─────────────────        |  ─────────────────────    |  ─────────────────────    |
|  gps_devices              |  incidents                |  notifications            |
|  tracker_assignments      |  incident_evidences       |  notification_recipients  |
|  device_replacement_logs  |  media_items              |  audit_logs               |
|  tracking_points          |  media_student_tags       |                           |
|  tracking_alerts          |  livestream_sessions      |                           |
+---------------------------+---------------------------+---------------------------+
```

---

## 8. Trạng thái triển khai

| Hạng mục | Trạng thái |
|----------|-----------|
| ERD hoàn chỉnh (draw.io) | Completed – `ventourkids_erd.drawio.html` |
| SQL migration scripts | In Progress – reference SQL, `05-Development/ventourkid-api` |
| Spring Boot Entity mapping | In Progress |
| Redis caching strategy | Pending |
| UUID v7 / ULID evaluation | Pending |
| Read replica setup | Pending (production) |

---

## 9. Ghi chú bổ sung cho lần xem xét kế tiếp

- **Partitioning**: Bảng `tracking_points` sẽ phát sinh dữ liệu lớn theo thời gian. Cần xem xét time-based partitioning (theo tháng/năm) hoặc TTL policy.
- **Soft delete**: Một số bảng (ví dụ: `accounts`, `students`) có thể cần cơ chế soft delete (`deleted_at`) thay vì xóa vật lý để đảm bảo audit trail không bị mất.
- **Idempotency**: Các endpoint nhận telemetry từ thiết bị GPS cần xử lý idempotent insert để tránh trùng lặp khi thiết bị gửi lại.
- **GDPR/Privacy**: Khi scale ra quốc tế, cần review thêm chính sách lưu trữ và xóa dữ liệu cá nhân (right to erasure).

---

*Tài liệu này được tạo vào ngày 2026-06-30 bởi kiến trúc sư hệ thống dựa trên phân tích ERD `ventourkids_erd.drawio.html` và `Report4_Software_Design_Document.md` – SEP490 G70.*
