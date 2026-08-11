# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0

# Quy chuẩn Tài liệu Kỹ thuật — Profile Edit theo Role & Khóa SĐT Parent

| Field | Value |
|-------|-------|
| **Document ID** | `KTBMS-PROFILE-IMP-001` |
| **Version** | `1.0` |
| **Date** | `2026-08-10` |
| **Status** | `Implemented` |
| **Document Owner** | `SEP490 G70 Team` |
| **Author** | `Engineering — VentourKids` |
| **Reviewed by** | `[Tech Lead] — Pending` |
| **DPO Sign-off** | `[x] N/A — chỉ cập nhật Account fields đã có; Parent phone locked` |
| **Approved by** | `[Principal Architect] — Pending` |
| **Last Review** | `2026-08-10` |
| **Based on EDS** | `v2.0 / CASE 2.0` |

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-08-10 | Engineering | Tạo EDS — edit profile theo role, khóa đổi SĐT Parent |

---

## MỤC LỤC

1. [Tổng quan Module](#1-tổng-quan-module)
2. [Ma trận Truy vết](#2-ma-trận-truy-vết-traceability-matrix)
3. [Architecture Decision Records](#3-architecture-decision-records-adr)
4. [Non-Functional Requirements & SLA](#4-non-functional-requirements--sla)
5. [Static Modeling](#5-static-modeling-mô-hình-tĩnh)
6. [Dynamic Modeling](#6-dynamic-modeling-mô-hình-động)
7. [Domain Event Catalog](#7-domain-event-catalog)
8. [Interface Specification](#8-interface-specification-đặc-tả-giao-diện)
9. [API Specification](#9-api-specification)
10. [Bảng mã lỗi](#10-bảng-mã-lỗi-error-codes)
11. [Quy trình Triển khai](#11-quy-trình-triển-khai-step-by-step)
12. [Rollback & Incident Runbook](#12-rollback--incident-runbook)
13. [Kịch bản Kiểm thử Chi tiết](#13-kịch-bản-kiểm-thử-chi-tiết)
14. [Phương pháp Xác minh](#14-phương-pháp-xác-minh)
15. [Mẫu thử thực tế](#15-mẫu-thử-thực-tế-api-verification-samples)
16. [Authorization Matrix](#16-bảng-tổng-hợp-phân-quyền-authorization-matrix)
17. [AI Prompt Constraints](#17-ai-prompt-constraints-case-20)

---

## 1. Tổng quan Module

Module cho phép người dùng **tự cập nhật hồ sơ tài khoản** (`/me/profile`) theo quy tắc từng role. Parent **không được đổi SĐT account** vì SĐT dùng để match roster và OTP liên kết con gửi về SĐT trên danh sách học sinh.

| Field | Value |
|-------|-------|
| **Module Name** | Role-based Profile Self-Service |
| **Bounded Context** | Identity & Access Management |
| **Data Classification** | PII (`fullName`, `email`, `phoneNumber` trên `accounts`) |
| **Compliance Scope** | Data minimization; Parent phone chỉ sửa qua roster (School/Admin) |
| **Upstream Dependencies** | `Account`, `AccountRoleAssignment`, RBAC `PROFILE_READ`/`PROFILE_UPDATE` |
| **Downstream Consumers** | Parent child-link, OTP consent, Web/Mobile profile UI |

### 1.1 In-scope

- `GET/PATCH /api/v1/me/profile` (Account fields)
- Web: `ProfileEditForm`, Parent tab dùng form chung với SĐT read-only
- Mobile: `ProfilePage` edit `fullName`/`email`; Parent SĐT read-only
- Backend reject Parent đổi SĐT: `PROFILE_PARENT_PHONE_LOCKED`

### 1.2 Out-of-scope (Phase 1)

- Cập nhật role-specific profile (`SchoolRepresentativeProfile.positionTitle`, `TourGuideProfile.guideCode`, …)
- OTP xác minh khi staff đổi SĐT
- Đổi mật khẩu trong màn profile

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Requirement ID | Loại | Mô tả | Thành phần Code | ADR |
|----------------|------|-------|-----------------|-----|
| BR-PROF-001 | Business Rule | Parent không tự đổi SĐT account | `ProfileService.applyPhoneNumberUpdate()` | ADR-PROF-001 |
| BR-PROF-002 | Business Rule | Staff roles sửa fullName + phone | `ProfileEditForm`, `profileFieldConfig.js` | — |
| BR-PROF-003 | Business Rule | Staff email read-only trên UI | `ProfileEditForm` | — |
| BR-PROF-004 | Business Rule | Parent sửa fullName + email | `ProfileEditForm` / mobile profile | — |
| BR-PROF-005 | Business Rule | School Rep xem read-only thông tin trường | `ProfileEditForm` section | — |
| US-PROF-001 | User Story | Parent xem/sửa profile web | `ParentProfileView` → `ProfileEditForm` | — |
| US-PROF-002 | User Story | Internal staff edit profile web | `ProfilePage` → `ProfileEditForm` | — |
| US-PROF-003 | User Story | Mobile Parent/Teacher/Guide edit profile | `profile_page.dart`, `ProfileRemoteDataSource` | — |

---

## 3. Architecture Decision Records (ADR)

### ADR-PROF-001 — Khóa Parent đổi SĐT qua self-service profile

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | Product + Backend |
| **Date** | `2026-08-10` |

#### Bối cảnh

- Roster lưu `parent_phone`; liên kết con match hash SĐT account ↔ roster.
- OTP xác nhận link gửi về SĐT trên roster.
- Cho Parent tự đổi SĐT account gây lệch match tour mới; sửa roster thuộc School/Admin.

#### Các phương án

| Phương án | Mô tả | Kết quả |
|-----------|-------|---------|
| A | Cho đổi tự do + OTP số mới | Rejected (phức tạp, chưa cần) |
| B | Khóa hoàn toàn (chỉ Admin) | **Selected** |
| C | Cho đổi lần đầu khi chưa có SĐT | Deferred |

#### Quyết định

Chọn **B**: Backend reject mọi thay đổi SĐT khi account có role `PARENT`. Frontend disabled + không gửi `phoneNumber` trong PATCH.

#### Hệ quả

+ Giữ nguồn sự thật roster ↔ account nhất quán.  
− Parent đổi SIM phải nhờ School cập nhật roster.  
Compliance: giảm rủi ro self-service PII mismatch.

---

## 4. Non-Functional Requirements & SLA

| Category | Requirement | Target |
|----------|-------------|--------|
| Latency | PATCH profile p99 | `< 300ms` |
| Security | Parent phone lock enforced server-side | 100% |
| Audit | `PROFILE_UPDATED` khi có thay đổi | Always |

---

## 5. Static Modeling (Mô hình Tĩnh)

### 5.1. Class Diagram (PlantUML)

```plantuml
@startuml Profile_ClassDiagram
skinparam backgroundColor #FAFAFA

class ProfileController {
  + getOwnProfile(auth): AccountResponse
  + updateOwnProfile(auth, request): AccountResponse
}

class ProfileService {
  + getOwnProfile(accountId): AccountResponse
  + updateOwnProfile(accountId, request): AccountResponse
  - applyPhoneNumberUpdate(...)
  - hasParentRole(accountId): boolean
}

class Account {
  + id: UUID
  + phoneNumber: String
  + email: String
  + fullName: String
}

ProfileController --> ProfileService
ProfileService --> AccountRepository
ProfileService --> AccountRoleAssignmentRepository
ProfileService --> AuditEventService

@enduml
```

### 5.2. Data touched

Bảng `accounts` — không migration mới. Role-specific tables (`user_profiles`) **không** cập nhật trong phase này.

---

## 6. Dynamic Modeling (Mô hình Động)

### 6.1. Sequence — Parent PATCH phone (rejected)

```plantuml
@startuml Profile_Sequence_ParentPhoneLocked
actor Parent
participant WebApp
participant ProfileController
participant ProfileService
database PostgreSQL

Parent -> WebApp: Save profile (phone changed)
WebApp -> ProfileController: PATCH /api/v1/me/profile
ProfileController -> ProfileService: updateOwnProfile
ProfileService -> ProfileService: hasParentRole = true
ProfileService --> ProfileController: 403 PROFILE_PARENT_PHONE_LOCKED
ProfileController --> WebApp: ApiResponse error
WebApp --> Parent: Toast error
@enduml
```

### 6.2. Sequence — Staff PATCH happy path

```plantuml
@startuml Profile_Sequence_StaffUpdate
actor Staff
participant WebApp
participant ProfileService
database PostgreSQL

Staff -> WebApp: Save fullName + phone
WebApp -> ProfileService: PATCH /me/profile
ProfileService -> PostgreSQL: UPDATE accounts
ProfileService -> AuditEventService: PROFILE_UPDATED
ProfileService --> WebApp: AccountResponse
@enduml
```

---

## 7. Domain Event Catalog

| Event Name | Trigger | Publisher | Payload |
|------------|---------|-----------|---------|
| `PROFILE_UPDATED` (audit) | Account fields changed | `AuditEventService` | accountId, actorId |

Không publish domain event async mới trong phase này.

---

## 8. Interface Specification (Đặc tả Giao diện)

### 8.1. Web — `ProfileEditForm`

```typescript
// ProfileEditForm.jsx @version 1.0
interface ProfileEditFormProps {
  profile: AccountResponse | null;
  user: SessionUser;
  onProfileUpdated?: (updated: AccountResponse) => void;
}
```

Config theo role: `getProfileFieldConfig(role)` trong `profileFieldConfig.js`.

### 8.2. Mobile — `ProfileRemoteDataSource`

```dart
abstract interface class ProfileRemoteDataSource {
  Future<ProfileApiModel> getOwnProfile();
  Future<ProfileApiModel> updateOwnProfile({
    String? fullName,
    String? email,
    String? phoneNumber,
    required bool includePhone,
  });
}
```

---

## 9. API Specification

### 9.1. Endpoints

| Method | Path | Auth | Permission |
|--------|------|------|------------|
| GET | `/api/v1/me/profile` | JWT | `PROFILE_READ` |
| PATCH | `/api/v1/me/profile` | JWT | `PROFILE_UPDATE` |

### 9.2. PATCH Request

```json
{
  "fullName": "Nguyen Van A",
  "email": "user@example.com",
  "phoneNumber": "+84901234567"
}
```

Tất cả fields optional (partial update).

### 9.3. Response — 200

```json
{
  "success": true,
  "message": "Profile updated successfully",
  "data": {
    "accountId": "uuid",
    "phoneNumber": "+84901234567",
    "email": "user@example.com",
    "fullName": "Nguyen Van A",
    "roles": ["SALES_STAFF"],
    "status": "ACTIVE"
  }
}
```

### 9.4. Editable fields theo role (UI + API)

| Role | fullName | email | phoneNumber |
|------|----------|-------|-------------|
| PARENT | ✅ | ✅ | ❌ (403 nếu khác hiện tại) |
| SALES_STAFF, TM, OPERATOR, ADMIN, TEACHER, TOUR_GUIDE | ✅ | ❌ UI | ✅ |
| SCHOOL_REPRESENTATIVE | ✅ | ❌ UI | ✅ |

---

## 10. Bảng mã lỗi (Error Codes)

| Code | HTTP | Message (EN) | Message (VI) | Trigger |
|------|------|--------------|--------------|---------|
| `PROFILE_PARENT_PHONE_LOCKED` | 403 | Parent phone cannot be changed via profile | SĐT phụ huynh không thể thay đổi qua hồ sơ | Parent PATCH phone khác current |
| `AUTH_PHONE_EXISTS` | 409 | Phone already registered | SĐT đã được đăng ký | Staff đổi sang SĐT trùng |
| `AUTH_EMAIL_EXISTS` | 409 | Email already registered | Email đã được đăng ký | Email trùng |
| `VALIDATION_FAILED` | 400 | Validation failed | Dữ liệu không hợp lệ | fullName rỗng / email invalid |

---

## 11. Quy trình Triển khai (Step-by-Step)

### 11.1. Prerequisites

- [x] API `GET/PATCH /me/profile` đã có
- [x] RBAC `PROFILE_READ`, `PROFILE_UPDATE` trên mọi role
- [ ] Không cần DB migration

### 11.2. Implementation Steps

1. **Backend:** `ProfileService.applyPhoneNumberUpdate` + test `ProfileServiceTest`
2. **Web:** `ProfileEditForm`, `profileFieldConfig.js`, cập nhật `ProfilePage`, `ParentProfileView`
3. **Mobile:** `ProfileRemoteDataSource`, cập nhật `profile_page.dart`, provider
4. **Verify:** manual smoke theo role (xem TDD)

### 11.3. Deployment Checklist

- [ ] `ProfileServiceTest` pass
- [ ] Parent web: SĐT disabled, save fullName OK
- [ ] Sales web: edit fullName + phone OK
- [ ] Parent PATCH phone → 403

---

## 12. Rollback & Incident Runbook

### 12.1. Trigger

| Điều kiện | Ngưỡng |
|-----------|--------|
| PATCH profile error rate | > 5% / 5 phút |
| Parent không link được con do phone lock bug | Any confirmed case |

### 12.2. Rollback

```bash
git revert <commit-hash>
# Redeploy API + Web + Mobile builds
```

Không có schema rollback.

---

## 13. Kịch bản Kiểm thử Chi tiết

Xem `KTBMS-PROFILE-TDD-001_role_profile_edit.md`.

---

## 14. Phương pháp Xác minh

```sql
-- Verify account sau PATCH
SELECT id, full_name, email, phone_number, updated_at
FROM accounts
WHERE id = '<account-id>';
```

```bash
# Parent phone lock
curl -X PATCH "$BASE/api/v1/me/profile" \
  -H "Authorization: Bearer $PARENT_JWT" \
  -H "Content-Type: application/json" \
  -d '{"phoneNumber":"+84909999999"}'
# Expected: 403 PROFILE_PARENT_PHONE_LOCKED
```

---

## 15. Mẫu thử thực tế (API Verification Samples)

### 15.1. Staff update phone

```bash
curl -X PATCH "$BASE/api/v1/me/profile" \
  -H "Authorization: Bearer $SALES_JWT" \
  -H "Content-Type: application/json" \
  -d '{"fullName":"Tran Minh Hai","phoneNumber":"+84901234567"}'
```

### 15.2. Parent update name only

```bash
curl -X PATCH "$BASE/api/v1/me/profile" \
  -H "Authorization: Bearer $PARENT_JWT" \
  -H "Content-Type: application/json" \
  -d '{"fullName":"Phu Huynh A","email":"parent@example.com"}'
```

---

## 16. Bảng tổng hợp phân quyền (Authorization Matrix)

| Endpoint | PARENT | SALES/TM/OPERATOR/ADMIN/TEACHER/GUIDE | SCHOOL_REP |
|----------|--------|----------------------------------------|------------|
| GET `/me/profile` | ✅ Own | ✅ Own | ✅ Own |
| PATCH `/me/profile` | ✅ Own (no phone change) | ✅ Own | ✅ Own |

Permission: `PROFILE_UPDATE` + JWT own account.

---

## 17. AI Prompt Constraints (CASE 2.0)

### 17.1 Constraint Summary

| # | Constraint | Source | Last Verified |
|---|-----------|--------|---------------|
| C1 | Parent PATCH phone khác current → 403 `PROFILE_PARENT_PHONE_LOCKED` | ADR-PROF-001 | 2026-08-10 |
| C2 | Web Parent không gửi `phoneNumber` trong payload | ADR-PROF-001 | 2026-08-10 |
| C3 | Dùng `PATCH /api/v1/me/profile`, không tạo endpoint mới | Existing API | 2026-08-10 |
| C4 | Không sửa role-specific profile tables phase 1 | Scope | 2026-08-10 |
| C5 | Sau save web cập nhật `authStore.setUser` | US-PROF-002 | 2026-08-10 |

### 17.2 Constraint Injection Block

```
[CONSTRAINT BLOCK — Module: Role-based Profile Self-Service]
Theo TDS KTBMS-PROFILE-IMP-001 và ADR-PROF-001:

1. Parent không được đổi SĐT account qua PATCH; backend reject 403.
2. Frontend Parent: SĐT disabled, omit phoneNumber trong PATCH body.
3. Staff/School Rep: edit fullName + phone; email disabled trên UI.
4. Không mở rộng API cho school/position fields trong phase 1.
5. Tái sử dụng updateOwnProfile() và audit PROFILE_UPDATED.

[TASK]
Implement/edit profile UI + ProfileService theo constraints trên.
Tests: KTBMS-PROFILE-TDD-001.
```

---

## PHỤ LỤC

### A. Glossary

| Thuật ngữ | Định nghĩa |
|-----------|------------|
| Roster parent phone | SĐT phụ huynh trên `booking_roster_students` do nhà trường nhập |
| Account phone | SĐT trên `accounts.phone_number` dùng login/match |

### B. Tài liệu tham chiếu

| Document | Path |
|----------|------|
| TDD Spec | `04-Implement/profile/KTBMS-PROFILE-TDD-001_role_profile_edit.md` |
| ProfileService | `05-Development/ventourkid-api/.../ProfileService.java` |
| Parent link OTP | `05-Development/ventourkid-api/.../ParentTripLinkService.java` |

---

*EDS v2.0 — Profile edit theo role & khóa SĐT Parent.*
