# Screen Flow — Admin (Quản trị viên Hệ thống)

**Project:** VentourKids (KTBMS) | **Group:** SEP490-G70
**Platform:** Web Portal
**Last Updated:** 2026-06-30

---

## Actor Overview

| Thuộc tính | Nội dung |
|---|---|
| Actor | Admin |
| Platform | Web |
| Authentication | Bắt buộc – quyền cao nhất |
| Mục tiêu chính | Quản lý tài khoản, phân quyền, audit log, cấu hình hệ thống, chính sách lưu trữ |

---

## Screen Inventory

| ID | Tên màn hình | Mô tả | Use Cases |
|---|---|---|---|
| ADM-01 | System Dashboard | KPI toàn hệ thống, alerts | UC-ADM-04 |
| ADM-02 | Account Management | CRUD tài khoản tất cả roles | UC-ADM-05 |
| ADM-03 | Account Detail | Xem/sửa thông tin tài khoản | UC-ADM-05 |
| ADM-04 | Role & Permission | Quản lý roles và permissions | UC-ADM-01 |
| ADM-05 | Role Detail | Xem/sửa permission của một role | UC-ADM-01 |
| ADM-06 | Audit Logs | Xem lịch sử thao tác toàn hệ thống | UC-ADM-02 |
| ADM-07 | System Policies | Cấu hình chính sách: tracking, AI, media, notification | UC-ADM-03 |
| ADM-08 | Data Retention Policies | Cấu hình thời gian lưu trữ dữ liệu | UC-ADM-06 |
| ADM-09 | Erasure Requests | Xử lý yêu cầu xóa dữ liệu phụ huynh | UC-ACC-03, UC-ADM-06 |
| ADM-10 | Notification Policies | Cấu hình ưu tiên và kênh thông báo | UC-NOT-04 |

---

## Screen Flow Diagram

```mermaid
flowchart TD
    LOGIN([Login]) --> ADM01[ADM-01: System Dashboard]

    ADM01 --> ADM02[ADM-02: Account Management]
    ADM01 --> ADM04[ADM-04: Role & Permission]
    ADM01 --> ADM06[ADM-06: Audit Logs]
    ADM01 --> ADM07[ADM-07: System Policies]
    ADM01 --> ADM08[ADM-08: Data Retention Policies]
    ADM01 --> ADM09[ADM-09: Erasure Requests]
    ADM01 --> ADM10[ADM-10: Notification Policies]

    ADM02 --> ADM03[ADM-03: Account Detail]
    ADM03 --> ADM02

    ADM04 --> ADM05[ADM-05: Role Detail]
    ADM05 --> ADM04

    ADM08 --> ADM09
```

---

## Detailed Screen Flows

### Luồng 1: Quản lý Tài khoản
1. **ADM-02**: Danh sách tất cả accounts (filter theo role, status)
2. **ADM-03**: Xem/sửa tài khoản:
   - Kích hoạt/Khóa tài khoản
   - Reset password
   - Thay đổi role assignment
   - Xem audit trail của tài khoản
3. Mọi thay đổi → audit log (BR-65)

### Luồng 2: Quản lý Phân quyền (BR-01, BR-03)
1. **ADM-04**: Danh sách roles (`ADMIN`, `SALES_STAFF`, `SCHOOL_REP`, ...)
2. **ADM-05**: Xem và chỉnh sửa permission của role:
   - Feature code + action + scope
   - Thêm/xóa permission
3. Thay đổi có hiệu lực ngay lập tức (BR-71: chỉ Admin mới sửa được)

### Luồng 3: Xem Audit Logs (BR-66: immutable)
1. **ADM-06**: Filter theo:
   - Actor (user)
   - Action type (CREATE, UPDATE, DELETE, LOGIN, ...)
   - Entity (BookingRequest, Contract, AttendanceRecord, ...)
   - Khoảng thời gian
2. Export CSV nếu cần
3. Audit logs chỉ READ – không thể sửa/xóa (BR-66)

### Luồng 4: Cấu hình Hệ thống
1. **ADM-07**: System Policies:
   - Tracking policy (vehicle-first, individual threshold)
   - AI boundary (approved sources, redirect rules)
   - Media policy (moderation required roles)
   - Session timeout (BR-109)
2. **ADM-10**: Notification Policies:
   - Ưu tiên theo event type
   - Kênh delivery (push/email/SMS)
   - Retry limit, escalation timer
   - (BR-53: CRITICAL dùng push + fallback)

### Luồng 5: Chính sách Lưu trữ & Xóa dữ liệu
1. **ADM-08**: Cấu hình retention days theo category (BR-68):
   - Tour history, Location/Telemetry, Livestream, Media, Incidents, Audit logs, Face enrollment
   - Chọn hành động khi hết hạn: HARD_DELETE / ANONYMIZE / ARCHIVE
2. **ADM-09**: Xử lý erasure requests từ phụ huynh (BR-70):
   - Xem danh sách yêu cầu
   - Review: xóa parent account + parent-child link
   - Student roster → governed by school/retention, không xóa theo yêu cầu phụ huynh đơn lẻ

---

## Business Rules Applied

| BR-ID | Màn hình | Mô tả |
|---|---|---|
| BR-01, BR-03 | ADM-04, ADM-05 | RBAC enforcement |
| BR-65 | ADM-03 | Mọi thay đổi account được audit |
| BR-66 | ADM-06 | Audit logs immutable |
| BR-68 | ADM-08 | Retention configurable per category |
| BR-70 | ADM-09 | Parent erasure chỉ xóa parent account + link |
| BR-71 | ADM-07, ADM-08, ADM-10 | Chỉ Admin sửa được policies |
| BR-109 | ADM-07 | Session timeout configurable |
