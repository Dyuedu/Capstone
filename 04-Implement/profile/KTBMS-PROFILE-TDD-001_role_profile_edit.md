# TEST-DRIVEN DEVELOPMENT SPECIFICATION

# VK-PROFILE-TDD-001 — Role-based Profile Edit & Parent Phone Lock

**Document ID:** `KTBMS-PROFILE-TDD-001`  
**Version:** `1.0`  
**Date:** `2026-08-10`  
**Status:** `Implemented (backend unit tests)`  
**Standard:** ISO/IEC/IEEE 29119-3:2021  
**Author:** `Engineering — VentourKids`  
**Reviewed by:** `[ ] Tech Lead — Pending`  
**Classification:** `Internal — Confidential`

**References:**

- `04-Implement/profile/KTBMS-PROFILE-EDS-001_role_profile_edit.md`
- `00-Policy/PHASE-3_EDS.md`, `00-Policy/PHASE-4_Test-Spec.md`
- `05-Development/ventourkid-api/.../ProfileService.java`
- `05-Development/ventourkid-web/src/features/profile/`
- `05-Development/ventourkid-mobile/lib/features/profile/`

> **Quy ước TDD:** Test data `SYNTHETIC` only. Không dùng PII thật.

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-08-10 | Engineering | Khởi tạo TDD spec — profile edit theo role, Parent phone lock |

---

## MỤC LỤC

1. [Thông tin Module](#1-thông-tin-module)
2. [Logic Issues Resolved](#2-logic-issues-resolved)
3. [Test Design Specification](#3-test-design-specification-tds)
4. [Test Case Specification](#4-test-case-specification)
5. [Red-Green-Refactor Tracker](#5-red-green-refactor-tracker)
6. [Entry / Exit Criteria](#6-entry--exit-criteria)
7. [Rollback Plan](#7-rollback-plan)
8. [CASE 2.0 Anti-Pattern Detection](#8-case-20-anti-pattern-detection)

---

## 1. Thông tin Module

| Field | Value |
|-------|-------|
| **Feature / Gap ID** | `GAP-PROF-001` |
| **Module** | Identity — Profile Self-Service |
| **Spec gốc** | `KTBMS-PROFILE-EDS-001` |
| **Priority** | 🟠 P1 |
| **Sprint** | `S10 (2026-08-10 → 2026-08-24)` |
| **Data Classification** | PII |
| **Upstream Dependencies** | JWT auth, RBAC, `accounts` |
| **Downstream Consumers** | Parent link-child, Web/Mobile profile UI |

### 1.1 AI Generation Context (CASE 2.0)

| Field | Value |
|-------|-------|
| **AI Assisted?** | `Yes` |
| **Constraint Source** | `KTBMS-PROFILE-EDS-001 §17`, `ADR-PROF-001` |
| **Constraints Injected** | Parent phone lock server-side; UI omit phone for Parent; staff edit fullName+phone |
| **Trust Level** | `T3 (backend tests green)` |

---

## 2. Logic Issues Resolved

| # | Spec gốc / Thiếu sót | Thực tế codebase | Fix trong test |
|---|----------------------|------------------|----------------|
| L1 | Parent có thể sửa SĐT trên `ParentProfileInfoCard` | OTP link + roster match yêu cầu khóa SĐT | Test + UI disabled |
| L2 | Các role web chỉ view `GeneralProfileView` | API PATCH đã sẵn | Thêm `ProfileEditForm` |
| L3 | Mobile profile view-only | Cần GET/PATCH client | `ProfileRemoteDataSource` |
| L4 | School Rep cần section trường/chức vụ | API chưa trả role profile | UI read-only placeholder từ session nếu có |

---

## 3. Test Design Specification (TDS)

### TDS-01 — Scope

```text
Profile self-service bao gồm:
├── Backend: ProfileService.updateOwnProfile (Parent phone lock)
├── Web: ProfileEditForm, profileFieldConfig, ProfilePage, ParentProfileView
└── Mobile: ProfileRemoteDataSource, profile_page.dart (edit + Parent phone read-only)
```

### TDS-02 — Test Basis

| Source | Items Derived |
|--------|---------------|
| `KTBMS-PROFILE-EDS-001` BR-PROF-001 | Parent phone lock |
| `KTBMS-PROFILE-EDS-001` BR-PROF-002..005 | Role-based editable fields |
| `ADR-PROF-001` | Server-side enforcement |
| `ParentTripLinkService` | OTP gửi roster phone — lý do lock |

### TDS-03 — Test Conditions

| Condition ID | Test Condition | Coverage Item | Test Cases |
|--------------|----------------|---------------|------------|
| TC-COND-001 | Parent PATCH phone khác → 403 | `ProfileService.applyPhoneNumberUpdate` | `PROF-TC-001` |
| TC-COND-002 | Parent PATCH fullName/email → OK | `ProfileService.updateOwnProfile` | `PROF-TC-002` |
| TC-COND-003 | Sales PATCH phone/fullName → OK | `ProfileService.updateOwnProfile` | `PROF-TC-003` |
| TC-COND-004 | Parent PATCH same phone → no-op, no audit | `ProfileService` | `PROF-TC-004` |
| TC-COND-005 | Web Parent SĐT field disabled | `ProfileEditForm` | `PROF-WEB-TC-001` (manual) |
| TC-COND-006 | Web Sales form save | `ProfileEditForm` | `PROF-WEB-TC-002` (manual) |
| TC-COND-007 | Mobile Parent phone read-only | `profile_page.dart` | `PROF-MOB-TC-001` (manual) |

### TDS-04 — Test Techniques

| Technique | Applied To | Rationale |
|-----------|------------|-----------|
| Equivalence Partitioning | Parent vs Staff role | Different phone rules |
| Boundary Value Analysis | Same phone vs different phone | No-op vs 403 |
| Error Guessing | Parent bypass via API | Security |

### TDS-05 — Test Data Requirements

| Fixture ID | Type | Value | Mục đích |
|------------|------|-------|----------|
| FX-PROF-001 | Account | Parent, phone `+84901234567` | Phone lock tests |
| FX-PROF-002 | Account | Sales, phone `+84901234567` | Staff update |
| FX-PROF-003 | JWT | role PARENT + PROFILE_UPDATE | API auth |
| FX-PROF-004 | JWT | role SALES_STAFF + PROFILE_UPDATE | API auth |

---

## 4. Test Case Specification

### PROF-TC-001 — Parent changing phone is rejected

**Severity:** `CRITICAL`  
**Feature Under Test:** `ProfileService.updateOwnProfile()`  
**Test File:** `ProfileServiceTest.java`  
**TDD Phase:** 🟢 GREEN  
**Condition Ref:** `TC-COND-001`  
**Oracle Source:** `ADR-PROF-001`, `BR-PROF-001`

**Preconditions:**

- Account role `PARENT`
- Current phone `+84901234567`

**Test Steps:**

1. Call `updateOwnProfile` with `phoneNumber: +84909999999`
2. Assert exception code `PROFILE_PARENT_PHONE_LOCKED`, HTTP 403
3. Assert audit not written

**Expected Result (PASS):**

- `AppException` with code `PROFILE_PARENT_PHONE_LOCKED`
- Phone unchanged

**Current Status:** 🟢 Passing

---

### PROF-TC-002 — Parent can update fullName and email

**Severity:** `HIGH`  
**Feature Under Test:** `ProfileService.updateOwnProfile()`  
**Test File:** `ProfileServiceTest.java`  
**TDD Phase:** 🟢 GREEN  
**Condition Ref:** `TC-COND-002`

**Preconditions:**

- Account role `PARENT`

**Test Steps:**

1. PATCH `{ fullName: "Phu Huynh Moi", email: "parent@example.com" }`
2. Assert response fields updated
3. Assert phone unchanged
4. Assert audit `PROFILE_UPDATED`

**Current Status:** 🟢 Passing

---

### PROF-TC-003 — Sales staff can change phone

**Severity:** `HIGH`  
**Feature Under Test:** `ProfileService.updateOwnProfile()`  
**Test File:** `ProfileServiceTest.java`  
**TDD Phase:** 🟢 GREEN  
**Condition Ref:** `TC-COND-003`

**Preconditions:**

- Account role `SALES_STAFF`
- Target phone not registered

**Test Steps:**

1. PATCH `{ fullName: "Sales Updated", phoneNumber: "+84909999999" }`
2. Assert phone updated
3. Assert audit written

**Current Status:** 🟢 Passing

---

### PROF-TC-004 — Parent same phone is no-op

**Severity:** `MEDIUM`  
**Feature Under Test:** `ProfileService.updateOwnProfile()`  
**Test File:** `ProfileServiceTest.java`  
**TDD Phase:** 🟢 GREEN  
**Condition Ref:** `TC-COND-004`

**Test Steps:**

1. Parent PATCH same phone as current
2. Assert no audit event

**Current Status:** 🟢 Passing

---

### PROF-WEB-TC-001 — Parent web phone field disabled (Manual)

**Severity:** `HIGH`  
**Feature Under Test:** `ProfileEditForm` / Parent tab  
**TDD Phase:** Manual smoke

**Preconditions:**

- Login as Parent on web

**Test Steps:**

1. Open `/profile` → tab "Thông tin cá nhân"
2. Verify SĐT field disabled with helper text roster
3. Change fullName + email → Save
4. Verify success; network PATCH body **không** chứa `phoneNumber`

**Expected Result (PASS):**

- Save success; phone unchanged in UI

**Current Status:** 🔴 Manual — pending QA run

---

### PROF-WEB-TC-002 — Sales web profile edit (Manual)

**Severity:** `HIGH`  
**Feature Under Test:** `ProfilePage` → `ProfileEditForm`

**Preconditions:**

- Login as Sales Staff

**Test Steps:**

1. Open `/profile`
2. Edit fullName + phone → Save
3. Verify success + authStore user updated

**Current Status:** 🔴 Manual — pending QA run

---

### PROF-MOB-TC-001 — Mobile Parent phone read-only (Manual)

**Severity:** `HIGH`  
**Feature Under Test:** `profile_page.dart`

**Preconditions:**

- Login as Parent on mobile

**Test Steps:**

1. Open Profile screen
2. Verify phone field disabled + lock icon + helper text
3. Edit fullName → Save → success
4. Verify PATCH payload excludes phone

**Current Status:** 🔴 Manual — pending QA run

---

### PROF-MOB-TC-002 — Mobile Teacher can edit phone (Manual)

**Severity:** `MEDIUM`  
**Feature Under Test:** `profile_page.dart`

**Preconditions:**

- Login as Teacher on mobile

**Test Steps:**

1. Open Profile → edit fullName + phone → Save
2. Verify API success

**Current Status:** 🔴 Manual — pending QA run

---

## 5. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED | 🟢 GREEN | 🔵 REFACTOR |
|-------|-----------|--------|----------|-------------|
| PROF-TC-001 | `ProfileServiceTest.java` | [x] | [x] | Extract `applyPhoneNumberUpdate` |
| PROF-TC-002 | `ProfileServiceTest.java` | [x] | [x] | — |
| PROF-TC-003 | `ProfileServiceTest.java` | [x] | [x] | — |
| PROF-TC-004 | `ProfileServiceTest.java` | [x] | [x] | — |
| PROF-WEB-TC-001 | Manual | — | [ ] | — |
| PROF-MOB-TC-001 | Manual | — | [ ] | — |

### 5.1 Red Gate Protocol

Backend unit tests viết trước implementation logic Parent lock → confirmed FAIL → implement → PASS.

**Red Gate Evidence:** `ProfileServiceTest` — 4 tests green after `ProfileService.applyPhoneNumberUpdate` added.

---

## 6. Entry / Exit Criteria

### Entry Criteria

- [x] EDS `KTBMS-PROFILE-EDS-001` drafted
- [x] Existing API `/me/profile` confirmed
- [x] ADR-PROF-001 accepted

### Exit Criteria (DoD)

- [x] `ProfileServiceTest` — 4/4 pass (`mvn -Dtest=ProfileServiceTest test`)
- [ ] Manual web smoke Parent + Sales
- [ ] Manual mobile smoke Parent + Teacher
- [x] Web `ProfileEditForm` + Parent phone disabled
- [x] Mobile profile edit + Parent phone read-only
- [x] EDS + TDD docs in `04-Implement/profile/`

---

## 7. Rollback Plan

```bash
git checkout -- \
  05-Development/ventourkid-api/src/main/java/com/ventourkids/features/identity/service/ProfileService.java \
  05-Development/ventourkid-web/src/features/profile/ \
  05-Development/ventourkid-mobile/lib/features/profile/
```

Không có DB migration cần revert.

---

## 8. CASE 2.0 Anti-Pattern Detection

| AP-ID | Check | Result |
|-------|-------|--------|
| AP-AI-001 | Tests reference ADR-PROF-001 | ☐ Pass |
| AP-AI-002 | Unit tests failed before phone lock impl | ☐ Pass |
| AP-AI-005 | Tests use existing ProfileService (no hallucinated API) | ☐ Pass |

---

## Manual Test Checklist (Smoke)

### Backend (curl)

```bash
# Parent phone lock
curl -X PATCH "$BASE/api/v1/me/profile" \
  -H "Authorization: Bearer $PARENT_JWT" \
  -H "Content-Type: application/json" \
  -d '{"phoneNumber":"+84909999999"}'
# → 403 PROFILE_PARENT_PHONE_LOCKED

# Sales update
curl -X PATCH "$BASE/api/v1/me/profile" \
  -H "Authorization: Bearer $SALES_JWT" \
  -H "Content-Type: application/json" \
  -d '{"fullName":"Updated Name","phoneNumber":"+84908887766"}'
# → 200
```

### Web

| Role | Steps | Expected |
|------|-------|----------|
| Parent | `/profile` → edit name/email | Save OK; SĐT disabled |
| Sales | `/profile` → edit name/phone | Save OK |
| School Rep | `/profile` | Edit name/phone; school section read-only |
| Admin | `/profile` | Edit name/phone; email disabled |

### Mobile

| Role | Steps | Expected |
|------|-------|----------|
| Parent | Profile → edit name | Save OK; phone locked |
| Teacher | Profile → edit name/phone | Save OK |
| Tour Guide | Profile → edit name/phone | Save OK |

---

*TDD v2.0 — Profile edit theo role & Parent phone lock.*
