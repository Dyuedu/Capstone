# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0
# Quy chuẩn Tài liệu Kỹ thuật và Đặc tả Hiện thực hóa

| Field | Value |
|-------|-------|
| **Document ID** | `VTK-ADMIN-IMP-001` |
| **Version** | `2.0` |
| **Date** | `2026-07-29` |
| **Status** | `Reconciled to code` |
| **Document Owner** | `Admin Module Team` |
| **Author** | `Antigravity` (v1.0) · reconciled by Claude (v2.0) |
| **Reviewed by** | `Tech Lead` |
| **DPO Sign-off** | `[ ] Pending` |
| **Approved by** | `[ ] Pending` |
| **Last Review** | `2026-06-27` |
| **Based on EDS** | `v2.0` |

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-06-27 | Antigravity | Tạo tài liệu lần đầu |
| 2026-07-29 | Claude (AI-assisted) | Đồng bộ với code. Tài liệu gốc dùng template **Prisma/TypeScript** (§5.2 Prisma model, §8.1 TS interface `Promise<>`) — **KHÔNG khớp** stack thật (Java 17 + Spring Boot + Spring Data JPA). Sửa endpoint surface + phân quyền permission-based. Xem banner dưới. |

---

> ## ⚠ HIỆN TRẠNG CODE (2026-07-29) — đọc trước
> - **Stack là Java/Spring, KHÔNG phải Prisma/Node/TypeScript.** Bỏ qua §5.2 (Prisma model) và §8.1 (TS interface) — chỉ là template gốc. `AuditLog` là JPA `@Entity` (`com.ventourkids.features.identity.entity.AuditLog`), ghi qua service, append-only.
> - **Phân quyền là PERMISSION-based** (`@PreAuthorize hasAuthority(...)`), KHÔNG phải "role ADMIN". Admin gồm nhiều permission tách biệt: `DASHBOARD_ADMIN_VIEW`, `ROLE_MANAGE`, `AUDIT_LOG_VIEW`, `SYSTEM_POLICY_MANAGE`, `DATA_RETENTION_MANAGE`, `SESSION_MANAGE`, `SCHOOL_MANAGE`, `ACCOUNT_MANAGE`.
> - **Endpoint surface thật rộng hơn tài liệu** (2 controller):
>   - `AdminManagementController` (`/api/v1/admin`): `GET /dashboard` · `GET /roles` · `GET /permissions` · **`PUT /roles/{roleId}/permissions`** (cập nhật quyền cho role — KHÔNG có `POST /roles` hay assign-role kiểu cũ) · `GET /audit-logs` (paged, filter domain/action/actor/target) · `GET|PUT /system-policies[/{code}]` · `GET|PUT /retention-policies[/{code}]` · `GET /sessions` + `DELETE /sessions/{id}` · `GET /schools`.
>   - `AccountAdminController` (`/api/v1/admin/accounts`, class-level `ACCOUNT_MANAGE`): `GET /` (list) · `POST /staff` (tạo tài khoản nhân sự) · `POST /{id}/lock` · `POST /{id}/unlock` · **`PATCH /{id}/role`** (đổi role — 1 role/account) — xem chi tiết `KTBMS-IAM-EDS-003`.
>   - `S3AdminController` (`/api/v1/admin/media/s3`): quản trị object S3.
> - **Gán role cho account** dùng `PATCH /accounts/{id}/role` (đổi 1 role), KHÔNG phải `POST /accounts/{id}/roles`. Quản lý quyền của role dùng `PUT /roles/{roleId}/permissions`.
> - `ddl-auto: none` — schema qua SQL tay `database/sql-reference/V*`.

---

## 1. Tổng quan Module

> Module Quản trị Hệ thống, Phân quyền & Bảo mật (Admin, Security & System Policy Management) chịu trách nhiệm quản lý tài khoản người dùng, phân quyền (RBAC), cấu hình hệ thống, quản lý chính sách lưu giữ dữ liệu và theo dõi nhật ký hệ thống (Audit Logs).

| Field | Value |
|-------|-------|
| **Module Name** | `Admin, Security & System Policy Management` |
| **Bounded Context** | `Identity & System Administration` |
| **Data Classification** | `Internal` / `Sensitive-PII` |
| **Compliance Scope** | `N/A` |
| **Upstream Dependencies** | `None` |
| **Downstream Consumers** | `All Modules (via RBAC)` |

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Requirement ID | Loại (BR/ADR/US) | Mô tả yêu cầu | Thành phần Code | Compliance Target | ADR liên quan |
|----------------|------------------|---------------|-----------------|-------------------|---------------|
| UC-ADM-01 | User Story | Manage Role and Permission | `RolePermissionService` | Least Privilege | ADR-ADM-001 |
| UC-ADM-02 | User Story | View Audit Logs | `AuditLogService` | Accountability | ADR-ADM-002 |
| UC-ADM-03 | User Story | Configure System Policies | `SystemPolicyService` | System Governance | — |
| UC-ADM-04 | User Story | View System Dashboard | `DashboardService` | System Monitoring | — |
| UC-ADM-05 | User Story | Manage Account | `AccountService` | Access Control | ADR-ADM-001 |
| UC-ADM-06 | User Story | Manage Data Retention Policies | `DataRetentionService` | Data Minimization | ADR-ADM-003 |

---

## 3. Architecture Decision Records (ADR)

### ADR-ADM-001 — Sử dụng RBAC (Role-Based Access Control) cho quản lý phân quyền

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead` |
| **Date** | `2026-06-27` |

#### Bối cảnh (Context)
Hệ thống cần quản lý linh hoạt quyền truy cập cho nhiều đối tượng người dùng khác nhau (Admin, Parent, Teacher, v.v.).

#### Quyết định (Decision)
Áp dụng mô hình RBAC chuẩn. Mỗi tài khoản có thể có nhiều vai trò (Role), mỗi vai trò có nhiều quyền (Permission).

#### Hệ quả (Consequences)
**Tích cực:** Dễ dàng mở rộng, gán quyền hàng loạt.
**Tiêu cực:** Cần caching phân quyền để không ảnh hưởng hiệu năng hệ thống.

### ADR-ADM-002 — Nhật ký hệ thống (Audit Logs) dạng Append-Only

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | `Tech Lead` |
| **Date** | `2026-06-27` |

#### Bối cảnh (Context)
Các thao tác trên hệ thống (đặc biệt là liên quan đến cấu hình hệ thống, phân quyền) cần được lưu trữ minh bạch để phục vụ kiểm toán và truy vết lỗi.

#### Quyết định (Decision)
Thiết kế `AuditLogService` và table `audit_logs` ở chế độ Append-Only, không cho phép sửa xóa record.

---

## 4. Non-Functional Requirements & SLA

### 4.1. Performance & Availability

| Category | Requirement | Target SLA | Measurement Method | Compliance Basis |
|----------|-------------|------------|---------------------|------------------|
| Latency | API response (p99) | `< 500ms` | APM / k6 | — |
| Availability | Uptime (monthly) | `99.9%` | Uptime monitor | — |

### 4.2. Data Integrity & Retention

| Category | Requirement | Target | Verification Method | Compliance Basis |
|----------|-------------|--------|---------------------|------------------|
| Retention | Audit log retention | 1 năm tối thiểu | DB policy | N/A |
| Immutability| Audit logs are append-only | 100% | DB triggers / Code rules | Accountability |

### 4.3. Security

| Category | Requirement | Target | Verification Method | Compliance Basis |
|----------|-------------|--------|---------------------|------------------|
| Access control | Admin role required | Least privilege | Auth Matrix | Internal Policy |

---

## 5. Static Modeling (Mô hình Tĩnh)

### 5.1. Class Diagram (PlantUML)

```plantuml
@startuml Admin_ClassDiagram
skinparam classAttributeIconSize 0

class Account {
  + id: UUID
  + email: varchar
  + status: enum
}

class Role {
  + id: UUID
  + code: varchar
  + name: varchar
}

class Permission {
  + id: UUID
  + code: varchar
}

class AuditLog {
  + id: UUID
  + actor_account_id: UUID
  + action: varchar
  + target_type: varchar
  + target_id: UUID
  + ip_address: varchar
}

interface IRolePermissionService {
  + assignRole(accountId: UUID, roleId: UUID): Promise<void>
  + getRoles(): Promise<Role[]>
}

interface IAuditLogService {
  + logAction(actorId: UUID, action: string, targetType: string, targetId: UUID): Promise<void>
  + getLogs(filters: any): Promise<AuditLog[]>
}

IRolePermissionService --> Role
IAuditLogService --> AuditLog
@enduml
```

### 5.2. Data Structure (⚠ template Prisma — KHÔNG dùng; thực tế là JPA `@Entity AuditLog` trong Java/Spring, bảng `audit_logs`)

```prisma
model AuditLog {
  id              String   @id @default(uuid()) @db.Uuid
  actorAccountId  String   @db.Uuid
  action          String
  targetType      String
  targetId        String?  @db.Uuid
  ipAddress       String?
  userAgent       String?
  createdAt       DateTime @default(now())

  @@map("audit_logs")
}
```

---

## 6. Dynamic Modeling (Mô hình Động)

### 6.1. Sequence Diagram — Happy Path (PlantUML)

```plantuml
@startuml AssignRole_SequenceDiagram
actor       "Admin"           as Client
participant "AdminController" as Controller
participant "RolePermissionService" as Service
participant "AccountRolesRepo" as Repo
database    "PostgreSQL"      as DB
participant "AuditLogService" as Audit

Client -> Controller : POST /api/v1/admin/accounts/{id}/roles
activate Controller

Controller -> Service : assignRole(accountId, roleId)
activate Service

Service -> Repo : create(account_id, role_id)
activate Repo
Repo -> DB : INSERT
DB --> Repo : success
Repo --> Service : success
deactivate Repo

Service -> Audit : logAction(adminId, "ASSIGN_ROLE", "ACCOUNT", accountId)
Service --> Controller : SuccessResponse
deactivate Service

Controller --> Client : HTTP 200 OK
deactivate Controller
@enduml
```

---

## 7. Domain Event Catalog

### 7.1. Events Published (Phát ra)

| Event Name | Trigger | Publisher | Subscriber(s) | Payload Schema | Async? |
|------------|---------|-----------|---------------|----------------|--------|
| `RoleAssigned` | Khi Admin gán role | `RolePermissionService` | `NotificationService` | `RoleAssigned.ts` | Yes |
| `PolicyUpdated` | Khi System Policy đổi| `SystemPolicyService` | `All Modules (via Cache)` | `PolicyUpdated.ts`| Yes |

---

## 8. Interface Specification (Đặc tả Giao diện)

### 8.1. Service Interface

> ⚠ **Template TypeScript — KHÔNG dùng.** Service thật là Java: `AdminManagementService` (dashboard/roles/permissions/updateRolePermissions/audit-logs/system-policies/retention-policies/sessions/schools) và `AccountManagementService` (listAccounts/createStaffAccount/lock/unlock/changeRole). Xem controller ở banner đầu tài liệu + `KTBMS-IAM-EDS-003`.

```typescript
// IRolePermissionService.ts
// @version 1.0

export interface AssignRoleInput {
  accountId: string;
  roleId: string;
}

export interface IRolePermissionService {
  /**
   * Assign a role to an account
   * @throws {NotFoundError} When account or role not found
   */
  assignRole(input: AssignRoleInput): Promise<void>;
}
```

---

## 9. API Specification

### 9.1. Endpoints Table

> Bảng dưới đã sửa theo controller thật (permission-based `hasAuthority`).

| Method | Path | Permission |
|--------|------|------------|
| `GET` | `/api/v1/admin/dashboard` | `DASHBOARD_ADMIN_VIEW` |
| `GET` | `/api/v1/admin/roles` · `/permissions` | `ROLE_MANAGE` |
| `PUT` | `/api/v1/admin/roles/{roleId}/permissions` | `ROLE_MANAGE` |
| `GET` | `/api/v1/admin/audit-logs` (paged; filter domain/action/actorAccountId/targetAccountId) | `AUDIT_LOG_VIEW` |
| `GET`/`PUT` | `/api/v1/admin/system-policies[/{code}]` | `SYSTEM_POLICY_MANAGE` |
| `GET`/`PUT` | `/api/v1/admin/retention-policies[/{code}]` | `DATA_RETENTION_MANAGE` |
| `GET` | `/api/v1/admin/sessions` · `DELETE /sessions/{sessionId}` | `SESSION_MANAGE` |
| `GET` | `/api/v1/admin/schools` (keyword/status, paged) | `SCHOOL_MANAGE` |
| `GET` | `/api/v1/admin/accounts` (keyword/status/role, paged) | `ACCOUNT_MANAGE` |
| `POST` | `/api/v1/admin/accounts/staff` | `ACCOUNT_MANAGE` |
| `POST` | `/api/v1/admin/accounts/{id}/lock` · `/{id}/unlock` | `ACCOUNT_MANAGE` |
| `PATCH` | `/api/v1/admin/accounts/{id}/role` | `ACCOUNT_MANAGE` |
| `*` | `/api/v1/admin/media/s3/**` | (S3 admin) |

*(Bảng cũ `POST /admin/roles` + `POST /admin/accounts/:id/roles` là thiết kế ban đầu — không đúng code.)*

### 9.2. Request / Response Schemas

#### `POST /api/v1/admin/accounts/:id/roles` — Assign Role

**Request Body:**
```json
{
  "roleId": "uuid-v4"
}
```

**Response — 200 OK (Happy Path):**
```json
{
  "message": "Role assigned successfully"
}
```

---

## 10. Bảng mã lỗi (Error Codes)

| Code | HTTP Status | Message (EN) | Message (VI) | Trigger Condition |
|------|-------------|--------------|--------------|-------------------|
| `ADM-001` | 400 | Invalid role assignment | Gán quyền không hợp lệ | Trùng role hoặc role không tồn tại |
| `ADM-002` | 404 | Account not found | Không tìm thấy tài khoản | id không tồn tại |

---

## 11. Quy trình Triển khai (Step-by-Step)

- [x] Áp dụng RBAC cơ bản
- [x] Tạo `audit_logs` table
- [x] Deploy API quản lý role

---

## 12. Rollback & Incident Runbook

### 12.1. Điều kiện kích hoạt Rollback

| Điều kiện | Ngưỡng | Người quyết định |
|-----------|--------|------------------|
| Mất quyền đăng nhập toàn hệ thống | Lỗi khi deploy Role update | On-call Engineer |

---

## 13. Kịch bản Kiểm thử Chi tiết

N/A - See TDD Document.

---

## 14. Phương pháp Xác minh

```sql
SELECT * FROM audit_logs ORDER BY created_at DESC LIMIT 10;
```

---

## 15. Mẫu thử thực tế (API Verification Samples)

```bash
curl -X POST https://[host]/api/v1/admin/accounts/[account_id]/roles \
  -H "Authorization: Bearer [JWT_TOKEN]" \
  -H "Content-Type: application/json" \
  -d '{"roleId": "[role_id]"}'
```

---

## 16. Bảng tổng hợp phân quyền (Authorization Matrix)

| Endpoint | `GUEST` | `USER` | `ADMIN` |
|----------|---------|--------|---------|
| `GET /api/v1/admin/*` | ❌ | ❌ | ✅ |
| `POST /api/v1/admin/*` | ❌ | ❌ | ✅ |

---

## 17. AI Prompt Constraints (CASE 2.0)

| # | Constraint | Source (ADR/BR) | Last Verified |
|---|-----------|-----------------|---------------|
| C1 | API Admin chỉ được truy cập bởi account có role ADMIN | UC-ADM | 2026-06-27 |
| C2 | Mọi thay đổi trong Admin Module đều phải log qua `AuditLogService` | ADR-ADM-002 | 2026-06-27 |
