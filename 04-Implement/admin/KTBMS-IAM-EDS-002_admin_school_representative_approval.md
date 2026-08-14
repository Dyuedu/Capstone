# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0
# Quy chuẩn Tài liệu Kỹ thuật và Đặc tả Hiện thực hóa

| Field | Value |
|-------|-------|
| **Document ID** | `VTK-IAM-EDS-002` |
| **Version** | `1.1` |
| **Date** | `2026-07-29` |
| **Status** | `⚠ CHƯA IMPLEMENT — thiết kế; code auto-approve` |
| **Document Owner** | `Admin & Identity Team` |
| **Author** | `Antigravity` |
| **Reviewed by** | `Tech Lead` |
| **DPO Sign-off** | `[ ] Pending` |
| **Approved by** | `[ ] Pending` |
| **Last Review** | `2026-06-28` |
| **Based on EDS** | `v2.0` |

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-06-28 | Antigravity | Tạo tài liệu lần đầu cho tính năng Admin phê duyệt đại diện trường học |
| 2026-07-29 | Claude (AI-assisted) | ⚠ Đánh dấu CHƯA IMPLEMENT — code hiện auto-approve sau xác minh SĐT, không có bước Admin duyệt. Xem banner. |

---

> ## ⚠ TÍNH NĂNG NÀY CHƯA ĐƯỢC IMPLEMENT (đối chiếu code 2026-07-29)
> Toàn bộ luồng "Admin phê duyệt đại diện trường" trong tài liệu này **không tồn tại trong code**:
> - **KHÔNG có** `AdminSchoolRepresentativeApprovalService` và **KHÔNG có** endpoint `/api/v1/admin/school-registrations/*` (approve / request-revision / reject / proof-document). Không controller nào expose các API §9.
> - **Thực tế:** `SchoolRepresentativeRegistrationService.verifyPhoneOtp()` **AUTO-APPROVE** ngay sau khi xác minh OTP điện thoại: set `Account.status = ACTIVE`, gán role `SCHOOL_REPRESENTATIVE`, set request `APPROVED`. Không qua `PENDING_ADMIN_APPROVAL`.
> - Các giá trị enum `RegistrationRequestStatus.PENDING_ADMIN_APPROVAL / REVISION_REQUIRED / FINAL_REJECTED` **tồn tại nhưng chưa được dùng** (vestigial); `RegistrationRevisionSession` entity có nhưng chưa có endpoint `/revision`.
> - Admin hiện chỉ **xem** danh sách trường qua `GET /api/v1/admin/schools` (`SCHOOL_MANAGE`) — không duyệt hồ sơ đăng ký.
> - State machine §6.1 (`ADMIN_APPROVAL_PENDING → ACTIVE/REVISION_REQUIRED/FINAL_REJECTED`) là **thiết kế tương lai**. Nếu triển khai: cần thêm service + controller + permission (vd `SCHOOL_MANAGE`/`ACCOUNT_MANAGE`), và đổi `verifyPhoneOtp` để dừng ở `PENDING_ADMIN_APPROVAL` thay vì auto-approve.
> Giữ nội dung dưới đây làm ĐẶC TẢ THIẾT KẾ (chưa build).

---

## MỤC LỤC
1. Tổng quan Module
2. Ma trận Truy vết (Traceability Matrix)
3. Architecture Decision Records (ADR)
4. Non-Functional Requirements & SLA
5. Static Modeling (Mô hình Tĩnh)
6. Dynamic Modeling (Mô hình Động)
7. Domain Event Catalog
8. Interface Specification (Đặc tả Giao diện)
9. API Specification
10. Bảng mã lỗi (Error Codes)
11. Quy trình Triển khai (Step-by-Step)
12. Rollback & Incident Runbook
13. Kịch bản Kiểm thử Chi tiết
14. Phương pháp Xác minh
15. Mẫu thử thực tế (API Verification Samples)
16. Bảng tổng hợp phân quyền (Authorization Matrix)
17. AI Prompt Constraints (CASE 2.0)

---

## 1. Tổng quan Module

> Module này cho phép Admin xem xét, phê duyệt, yêu cầu chỉnh sửa hoặc từ chối hồ sơ đăng ký của Đại diện trường học (School Representative). Quá trình này đảm bảo chỉ những cá nhân được ủy quyền hợp lệ từ nhà trường mới được cấp quyền sử dụng hệ thống.

| Field | Value |
|-------|-------|
| **Module Name** | `Admin School Representative Approval` |
| **Bounded Context** | `Identity & Access Management (IAM)` |
| **Data Classification** | `Internal` / `Sensitive-PII` |
| **Compliance Scope** | `N/A` |
| **Upstream Dependencies** | `Authentication (Registration)` |
| **Downstream Consumers** | `Notification Service`, `School Management` |

> **Lưu ý về luồng Resubmit:**
Phía người dùng (School Representative) đã có sẵn luồng nộp lại hồ sơ thông qua `PATCH /api/v1/auth/school-representative-requests/{id}/revision` (được xử lý bởi `RegistrationRevisionService`). Khi Admin gọi API `requestRevision`, hệ thống chỉ cần chuyển trạng thái sang `REVISION_REQUIRED` để mở khóa (unlock) quyền truy cập vào endpoint resubmit kia cho người dùng.

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Requirement ID | Loại (BR/ADR/US) | Mô tả yêu cầu | Thành phần Code | Compliance Target | ADR liên quan |
|----------------|------------------|---------------|-----------------|-------------------|---------------|
| UC-ADM-05 | User Story | Admin quản lý tài khoản (phê duyệt đại diện trường) | `AdminSchoolRepresentativeApprovalService` | Accountability | ADR-IAM-002 |
| BR-IAM-003 | Business Rule | Phê duyệt hồ sơ chuyển trạng thái từ `ADMIN_APPROVAL_PENDING` sang `ACTIVE` | `approveRegistration()` | Least Privilege | — |
| BR-IAM-004 | Business Rule | Yêu cầu bổ sung hồ sơ chuyển trạng thái sang `REVISION_REQUIRED` | `requestRevision()` | Accountability | — |
| BR-IAM-005 | Business Rule | Từ chối vĩnh viễn chuyển trạng thái sang `FINAL_REJECTED` | `rejectRegistration()` | Security | — |

---

## 3. Architecture Decision Records (ADR)

### ADR-IAM-002 — Quy trình phê duyệt có trạng thái vòng lặp (State Machine)

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead` |
| **Date** | `2026-06-28` |

#### Bối cảnh (Context)
Đại diện trường có thể nộp sai hoặc thiếu minh chứng ủy quyền. Hệ thống cần cơ chế cho phép họ nộp lại thay vì bắt tạo tài khoản mới từ đầu.

#### Quyết định (Decision)
Thiết kế trạng thái của tài khoản tuân theo State Machine: `PENDING_ADMIN_APPROVAL` -> `REVISION_REQUIRED` -> (User nộp lại) -> `PENDING_ADMIN_APPROVAL` -> `APPROVED` hoặc `REJECTED`.
Lịch sử phê duyệt được ghi nhận trực tiếp trên bảng `SchoolRepresentativeRegistrationRequest` qua các trường như `reviewed_by_account_id`, `reviewed_at`, `revision_reason` (Lưu thông tin lần xử lý cuối cùng, không dùng bảng Audit Log phức tạp).

#### Hệ quả (Consequences)
**Tích cực:** Tăng trải nghiệm người dùng, giữ nguyên dữ liệu đã nhập.
**Tiêu cực:** Logic xử lý trạng thái phức tạp hơn, cần validation kỹ lưỡng để tránh chuyển trạng thái sai.

---

## 4. Non-Functional Requirements & SLA

### 4.1. Performance & Availability

| Category | Requirement | Target SLA | Measurement Method | Compliance Basis |
|----------|-------------|------------|---------------------|------------------|
| Latency | Danh sách chờ duyệt (p99) | `< 500ms` | APM | — |

### 4.2. Data Integrity & Retention

| Category | Requirement | Target | Verification Method | Compliance Basis |
|----------|-------------|--------|---------------------|------------------|
| Retention | Lưu trữ tài liệu minh chứng (Proof) | Vĩnh viễn cho đến khi account bị anonymize | S3 Object Lifecycle | — |

---

## 5. Static Modeling (Mô hình Tĩnh)

### 5.1. Class Diagram (PlantUML)

```plantuml
@startuml
class Account {
  + id: UUID
  + status: AccountStatus
}

class SchoolRepresentativeProfile {
  + id: UUID
  + account: Account
  + proofDocumentMetadataId: UUID
  + reviewerNotes: String
  + reviewedAt: Instant
  + reviewedBy: UUID
}

class AdminSchoolRepresentativeApprovalService {
  + getPendingRegistrations(pageable)
  + approveRegistration(accountId, adminId)
  + requestRevision(accountId, adminId, notes)
  + rejectRegistration(accountId, adminId, reason)
}

Account "1" -- "1" SchoolRepresentativeProfile
@enduml
```

---

## 6. Dynamic Modeling (Mô hình Động)

### 6.1. State Machine

```plantuml
@startuml
[*] --> ADMIN_APPROVAL_PENDING : User submits registration

ADMIN_APPROVAL_PENDING --> ACTIVE : Admin approves
ADMIN_APPROVAL_PENDING --> REVISION_REQUIRED : Admin requests revision
ADMIN_APPROVAL_PENDING --> FINAL_REJECTED : Admin rejects

REVISION_REQUIRED --> ADMIN_APPROVAL_PENDING : User resubmits proof
@enduml
```

---

## 7. Domain Event Catalog

### 7.1. Events Published (Phát ra)

| Event Name | Trigger | Publisher | Subscriber(s) | Payload Schema | Async? |
|------------|---------|-----------|---------------|----------------|--------|
| `SchoolRepApproved` | Admin duyệt thành công | `AdminSchoolRepresentativeApprovalService` | `SendGrid Notification Service` | `{accountId, email}` | No |
| `SchoolRepRevisionRequested` | Admin yêu cầu sửa đổi | `AdminSchoolRepresentativeApprovalService` | `SendGrid Notification Service` | `{accountId, email, notes}` | No |
| `SchoolRepRejected` | Admin từ chối vĩnh viễn | `AdminSchoolRepresentativeApprovalService` | `SendGrid Notification Service` | `{accountId, email, reason}` | No |

---

## 8. Interface Specification (Đặc tả Giao diện)

### 8.1. Service Interface

```java
public interface AdminSchoolRepresentativeApprovalService {
    Page<SchoolRepRegistrationDto> getRegistrations(RegistrationRequestFilterDto filter, Pageable pageable);
    String getProofDocumentPresignedUrl(UUID requestId);
    void approveRegistration(UUID requestId, UUID adminId);
    void requestRevision(UUID requestId, UUID adminId, String reviewerNotes);
    void rejectRegistration(UUID requestId, UUID adminId, String reason);
}
```

---

## 9. API Specification

| Method | Path | Auth Level | Required Roles | Rate Limit | Idempotent? |
|--------|------|------------|----------------|------------|-------------|
| `GET` | `/api/v1/admin/school-registrations` <br>*(Query Params: status, schoolName, fullName, phone, email, dateFrom, dateTo)*| JWT Bearer | `ADMIN` | 100/min | Yes |
| `GET` | `/api/v1/admin/school-registrations/{id}/proof-document` | JWT Bearer | `ADMIN` | 60/min | Yes |
| `POST` | `/api/v1/admin/school-registrations/{id}/approve` | JWT Bearer | `ADMIN` | 60/min | Yes |
| `POST` | `/api/v1/admin/school-registrations/{id}/request-revision` | JWT Bearer | `ADMIN` | 60/min | Yes |
| `POST` | `/api/v1/admin/school-registrations/{id}/reject` | JWT Bearer | `ADMIN` | 60/min | Yes |

---

## 10. Bảng mã lỗi (Error Codes)

| Code | HTTP Status | Message (EN) | Message (VI) | Trigger Condition |
|------|-------------|--------------|--------------|-------------------|
| `IAM-005` | 404 | Account not found | Không tìm thấy tài khoản | id không tồn tại |
| `IAM-006` | 400 | Invalid account status | Trạng thái không hợp lệ | Tài khoản không ở trạng thái PENDING |

---

## 16. Bảng tổng hợp phân quyền (Authorization Matrix)

| Endpoint | `GUEST` | `USER` | `ADMIN` |
|----------|---------|--------|---------|
| `GET /api/v1/admin/school-registrations/*` | ❌ | ❌ | ✅ |
| `POST /api/v1/admin/school-registrations/*` | ❌ | ❌ | ✅ |

---

## 17. AI Prompt Constraints (CASE 2.0)

| # | Constraint | Source (ADR/BR) | Last Verified |
|---|-----------|-----------------|---------------|
| C1 | API phê duyệt phải kiểm tra account đang ở trạng thái `ADMIN_APPROVAL_PENDING` | BR-IAM-003 | 2026-06-28 |
| C2 | Ghi nhận thời gian và người review (`reviewed_at`, `reviewed_by`) | BR-IAM-004 | 2026-06-28 |
| C3 | Gửi email thông báo sau khi thay đổi trạng thái (Approve/Reject) | UC-ADM-05 | 2026-06-28 |
