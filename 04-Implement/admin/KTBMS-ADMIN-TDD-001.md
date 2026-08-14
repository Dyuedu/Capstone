# TEST-DRIVEN DEVELOPMENT SPECIFICATION TEMPLATE
# Mẫu Đặc tả Kiểm thử Hướng Phát triển

**Document ID:** `VTK-ADMIN-TDD-001`
**Version:** `2.0`
**Date:** `2026-07-29`
**Status:** `Reconciled to code`

> **⚠ Đối chiếu code (2026-07-29):** stack là **Java/Spring** (không phải Prisma/TS như EDS-001 template). Test bám endpoint & permission thật: `AdminManagementController` (`dashboard`/`roles`/`permissions`/`PUT roles/{id}/permissions`/`audit-logs`/`system-policies`/`retention-policies`/`sessions`/`schools`) + `AccountAdminController` (`accounts`/`staff`/`lock`/`unlock`/`PATCH {id}/role`). Phân quyền `hasAuthority('DASHBOARD_ADMIN_VIEW'/'ROLE_MANAGE'/'AUDIT_LOG_VIEW'/'SYSTEM_POLICY_MANAGE'/'DATA_RETENTION_MANAGE'/'SESSION_MANAGE'/'SCHOOL_MANAGE'/'ACCOUNT_MANAGE')`. Xem `KTBMS-ADMIN-EDS-001` v2.0.
**Standard:** ISO/IEC/IEEE 29119-3:2021 — Software Testing Part 3: Test Documentation
**Author:** `Antigravity`
**Reviewed by:** `[ ] Pending`
**DPO Sign-off:** `[ ] Pending`
**Approved by:** `[ ] Pending`
**Classification:** `Internal — Confidential`

**References:**
- `01_Requirements/SRS.md`
- `04-Implement/admin/VTK-ADMIN-IMP-001.md`

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-06-27 | Antigravity | Khởi tạo tài liệu — TDD spec cho Admin Module |

---

## 1. Thông tin Module

| Field | Value |
|-------|-------|
| **Feature / Gap ID** | `GAP-ADMIN-001` |
| **Module** | `Admin, Security & System Policy Management` |
| **Spec gốc** | `VTK-ADMIN-IMP-001` |
| **Priority** | 🔴 P0 |
| **Sprint** | `S1` |
| **Data Classification** | `Internal` |

### 1.1 AI Generation Context (CASE 2.0)

| Field | Value |
|-------|-------|
| **AI Assisted?** | `Yes` |
| **Constraint Source** | `ADR-ADM-002` |
| **Constraints Injected** | Audit log always appended on role change |
| **Model** | `Gemini 3.1 Pro (High)` |
| **Trust Level** | `T2 → T3` |

---

## 2. Logic Issues Resolved

| # | Spec gốc (sai / thiếu) | Thực tế (schema / policy) | Fix áp dụng trong test |
|---|------------------------|--------------------------|------------------------|
| L1 | N/A | N/A | N/A |

---

## 3. Test Design Specification (TDS)

### TDS-01 — Scope / Phạm vi

```
Admin module bao gồm các layer:
├── Domain (Admin, Role, Permission)
├── Services (RolePermissionService, AuditLogService)
├── Controller (AdminController)
└── Integration (PostgreSQL)
```

### TDS-02 — Test Basis / Cơ sở Kiểm thử

| Source | Items Derived |
|--------|--------------|
| `SRS.md` UC-ADM-01 | Manage Role and Permission |
| `SRS.md` UC-ADM-02 | View Audit Logs |

### TDS-03 — Test Conditions and Coverage Items

| Condition ID | Test Condition | Coverage Item | Test Cases |
|-------------|---------------|---------------|-----------|
| TC-COND-001 | Assign role successfully | `RolePermissionService.assignRole` | `ADM-TC-001` |
| TC-COND-002 | Cannot assign role if non-admin | `RolePermissionService.assignRole` | `ADM-TC-002` |

### TDS-04 — Test Techniques / Kỹ thuật Kiểm thử

| Technique | Applied To | Rationale |
|------------------------|------------|-----------|
| State Transition Testing | Role Assignment | Assigning an already assigned role |
| Error Guessing | API Authorization | Security check for Admin APIs |

### TDS-05 — Test Data Requirements

| Fixture ID | Type | Value / Logic | Mục đích |
|-----------|------|---------------|---------|
| `FX-001` | DB seed | `{ role: 'ADMIN', id: 'admin-1' }` | Happy path |

---

## 4. Test Case Specification

### Props Isolation Boilerplate (CASE 2.0 — BẮT BUỘC)

```typescript
const baseProps = {
  id: 'test-uuid-001',
  role: 'USER',
};

const makeEntity = (overrides: Partial<typeof baseProps> = {}) =>
  Account.create({ ...baseProps, ...overrides });
```

---

### ADM-TC-001 — Assign Role to User Successfully

**Severity:** `CRITICAL`
**CWE:** `N/A`
**Legal:** `N/A`
**Feature Under Test:** `RolePermissionService.assignRole()`
**Test File:** `admin.service.spec.ts`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-001`
**Oracle Source:** `UC-ADM-01`

**Preconditions:**
- Account exists
- Admin user is authenticated

**Test Steps:**
1. Call `assignRole` with target account ID and new role ID
2. Verify role is saved in DB
3. Verify `AuditLogService.logAction` was called

**Expected Result (PASS — hành vi đúng):**
- Role is mapped to the account
- Audit log is generated

**Expected Result (FAIL — dấu hiệu lỗi):**
- Role not assigned or audit log missing

**Current Status:** 🔴 Not written

---

### ADM-TC-002 — Unauthorized Access to Admin Endpoint

**Severity:** `CRITICAL`
**OWASP:** `A01:2021-Broken Access Control`
**CWE:** `CWE-285`
**Legal:** `N/A`
**Feature Under Test:** `AdminController`
**Test File:** `admin.controller.spec.ts`
**TDD Phase:** 🔴 RED

**Preconditions:**
- User authenticated with role `USER` (not `ADMIN`)

**Test Steps (Attack Simulation):**
1. Send POST request to `/api/v1/admin/accounts/:id/roles`

**Expected Result (PASS = hệ thống an toàn):**
- `403 Forbidden`

**Expected Result (FAIL = lỗ hổng tồn tại):**
- 200 OK and role gets assigned

**Current Status:** 🔴 Not written

---

## 5. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN (commit) | 🔵 REFACTOR note |
|-------|-----------|-----------------|-------------------|------------------|
| `ADM-TC-001` | `admin.service.spec.ts` | `[ ]` | `[]` |  |

### 5.1 Red Gate Protocol (CASE 2.0 — GATE-2)

**Red Gate Verification:**

| TC ID | Stub Result | Expected | Actual | Root Cause (nếu PASS bất thường) |
|-------|-------------|----------|--------|----------------------------------|
| `ADM-TC-001` | `throw('Not implemented')` | 🔴 FAIL | ☐ FAIL ☐ PASS | |

---

## 6. Entry / Exit Criteria

### Entry Criteria (Điều kiện bắt đầu)
- [x] Spec kỹ thuật đã được review

### Exit Criteria (Điều kiện kết thúc — DoD)
- [ ] Tất cả unit tests xanh
- [ ] Red Gate passed

---

## 7. Rollback Plan

```bash
git checkout -- src/admin
```

---

## 8. CASE 2.0 Anti-Pattern Detection (AI-Assisted TCs)

| AP detected | TC ID | Mô tả | Fix action | Fixed? |
|------------|-------|-------|------------|--------|
| None | | | | ☐ |
