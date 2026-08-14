# TEST-DRIVEN DEVELOPMENT SPECIFICATION TEMPLATE
# Mẫu Đặc tả Kiểm thử Hướng Phát triển

**Document ID:** `VTK-IAM-TDD-002`
**Version:** `1.1`
**Date:** `2026-07-29`
**Status:** `⚠ Feature CHƯA implement`

> **⚠ Đối chiếu code (2026-07-29):** luồng Admin duyệt đại diện trường **chưa được build** — code auto-approve sau xác minh SĐT (`SchoolRepresentativeRegistrationService.verifyPhoneOtp` → ACTIVE + role + APPROVED). Không có endpoint `/api/v1/admin/school-registrations/*` để test. Các test-case dưới là cho THIẾT KẾ tương lai (`KTBMS-IAM-EDS-002` banner). Test hiện có nên phủ luồng auto-approve + `KTBMS-IAM-TDD-001` (registration).
**Standard:** ISO/IEC/IEEE 29119-3:2021 — Software Testing Part 3: Test Documentation
**Author:** `Antigravity`

---

## 1. Thông tin Module

| Field | Value |
|-------|-------|
| **Module** | `Identity & Access Management (Admin Approval)` |
| **Spec gốc** | `VK-IAM-EDS-002` |
| **Priority** | 🔴 P0 |

---

## 3. Test Design Specification (TDS)

### TDS-01 — Scope / Phạm vi

Kiểm thử `AdminSchoolRepresentativeApprovalService` xử lý logic chuyển trạng thái tài khoản:
- Phê duyệt (Approve)
- Yêu cầu chỉnh sửa (Request Revision)
- Từ chối (Reject)

### TDS-03 — Test Conditions and Coverage Items

| Condition ID | Test Condition | Coverage Item | Test Cases |
|-------------|---------------|---------------|-----------|
| TC-COND-001 | Approve registration changes status to ACTIVE | `approveRegistration` | `IAM-TC-001` |
| TC-COND-002 | Request revision changes status and sets notes | `requestRevision` | `IAM-TC-002` |
| TC-COND-003 | Cannot approve account not in PENDING status | `approveRegistration` | `IAM-TC-003` |
| TC-COND-004 | Admin can retrieve presigned URL for proof document | `getProofDocumentPresignedUrl` | `IAM-TC-004` |
| TC-COND-005 | Fetch registrations with dynamic filters | `getRegistrations` | `IAM-TC-005` |

---

## 4. Test Case Specification

### IAM-TC-005 — Fetch Registrations with Dynamic Filters

**Severity:** `HIGH`
**Feature Under Test:** `AdminSchoolRepresentativeApprovalService.getRegistrations()`
**TDD Phase:** 🔴 RED

**Preconditions:**
- Multiple `SchoolRepresentativeRegistrationRequest` records exist with varying statuses, names, and schools.

**Test Steps:**
1. Call `getRegistrations` passing a `RegistrationRequestFilterDto` with `schoolName = "XYZ"` and `status = PENDING_ADMIN_APPROVAL`.
2. Verify that `JpaSpecificationExecutor.findAll(Specification, Pageable)` is called.
3. Verify returned items only match the specified criteria.

**Expected Result (PASS):**
- Returns a paginated list of matching DTOs.

---

### IAM-TC-004 — Retrieve Proof Document Presigned URL

**Severity:** `HIGH`
**Feature Under Test:** `AdminSchoolRepresentativeApprovalService.getProofDocumentPresignedUrl()`
**TDD Phase:** 🔴 RED

**Preconditions:**
- Account exists with `ADMIN_APPROVAL_PENDING` status
- Profile has valid `proofDocumentMetadataId`
- S3 Storage Service returns a valid presigned URL for the metadata

**Test Steps:**
1. Call `getProofDocumentPresignedUrl(accountId)`
2. Verify S3 storage service is called with the metadata ID
3. Verify the returned URL is valid

**Expected Result (PASS):**
- Returns a string representing the valid presigned URL from S3

---

### IAM-TC-001 — Approve Registration Successfully

**Severity:** `CRITICAL`
**Feature Under Test:** `AdminSchoolRepresentativeApprovalService.approveRegistration()`
**TDD Phase:** 🔴 RED
**Oracle Source:** `BR-IAM-003`

**Preconditions:**
- Account exists with status `ADMIN_APPROVAL_PENDING`
- SchoolRepresentativeProfile exists

**Test Steps:**
1. Call `approveRegistration(accountId, adminId)`
2. Verify account status becomes `ACTIVE`
3. Verify profile's `reviewedBy` and `reviewedAt` are set

**Expected Result (PASS):**
- Status is updated to `ACTIVE`
- Notification event is fired

---

### IAM-TC-002 — Request Revision Successfully

**Severity:** `HIGH`
**Feature Under Test:** `AdminSchoolRepresentativeApprovalService.requestRevision()`
**TDD Phase:** 🔴 RED
**Oracle Source:** `BR-IAM-004`

**Preconditions:**
- Account exists with status `ADMIN_APPROVAL_PENDING`

**Test Steps:**
1. Call `requestRevision(accountId, adminId, "Need clearer document")`
2. Verify account status becomes `REVISION_REQUIRED`
3. Verify `reviewerNotes` are saved

**Expected Result (PASS):**
- Status is updated to `REVISION_REQUIRED`
- Notification event is fired with notes

---

### IAM-TC-003 — Fail to Approve Invalid Status

**Severity:** `MEDIUM`
**Feature Under Test:** `AdminSchoolRepresentativeApprovalService.approveRegistration()`
**TDD Phase:** 🔴 RED

**Preconditions:**
- Account exists with status `ACTIVE` (already approved)

**Test Steps:**
1. Call `approveRegistration(accountId, adminId)`

**Expected Result (PASS):**
- Throws AppException (`IAM-006` - Invalid account status)
