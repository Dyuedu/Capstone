# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0
# Quy chuẩn Tài liệu Kỹ thuật và Đặc tả Hiện thực hóa

| Field | Value |
|-------|-------|
| **Document ID** | `VTK-ADMIN-IMP-001` |
| **Version** | `1.0` |
| **Date** | `2026-06-27` |
| **Status** | `Draft` |
| **Document Owner** | `Admin Module Team` |
| **Author** | `Antigravity` |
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

### 5.2. Data Structure (Prisma Schema)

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

| Method | Path | Auth Level | Required Roles | Rate Limit | Idempotent? |
|--------|------|------------|----------------|------------|-------------|
| `GET` | `/api/v1/admin/audit-logs` | JWT Bearer | `ADMIN` | 100/min | Yes |
| `POST` | `/api/v1/admin/roles` | JWT Bearer | `ADMIN` | 60/min | No |
| `POST` | `/api/v1/admin/accounts/:id/roles` | JWT Bearer | `ADMIN` | 60/min | Yes |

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
