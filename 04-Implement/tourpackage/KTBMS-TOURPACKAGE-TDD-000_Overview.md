# KTBMS-TOURPACKAGE-TDD-000 — Test Design Overview

**Document ID:** `KTBMS-TOURPACKAGE-TDD-000`
**Version:** `1.0`
**Date:** `2026-07-02`
**Status:** `Approved`
**Standard:** ISO/IEC/IEEE 29119-3:2021
**Author:** `Claude (AI-assisted)`
**Reviewed by:** `GiapPQ`
**DPO Sign-off:** `N/A`
**Approved by:** `GiapPQ`
**Classification:** `Internal` (staff) `/ Public` (dữ liệu PUBLISHED)

**References:**

- `KTBMS-TOURPACKAGE-EDS-000/001/002/003`
- `03-Design/ADR/ADR-05.md`, `03-Design/ADR/ADR-09.md`
- `02-Requirement/business_rule.md` (BR-04, BR-54, BR-69 — đã tự xác minh)
- `KTBMS-DESTINATION-TDD-*`, `KTBMS-ACTIVITY-TDD-*` (tiền lệ trực tiếp)

---

## CHANGELOG

| Ngày      | Người thực hiện  | Nội dung thay đổi                                                    |
| ---------- | -------------------- | ----------------------------------------------------------------------- |
| 2026-07-02 | Claude (AI-assisted) | Khởi tạo TDD cho Tour Package Management, module catalog cuối cùng. |

---

## MỤC LỤC

1. [Thông tin Module](#1-thông-tin-module)
2. [Logic Issues Resolved](#2-logic-issues-resolved)
3. [Test Design Specification (TDS)](#3-test-design-specification-tds)
4. [Entry / Exit Criteria](#6-entry--exit-criteria)
5. [Rollback Plan](#7-rollback-plan)
6. [CASE 2.0 Anti-Pattern Detection](#8-case-20-anti-pattern-detection-ai-assisted-tcs)

> Test case chi tiết ở `KTBMS-TOURPACKAGE-TDD-001_Backend.md`, `TDD-002_Frontend_Management.md`, `TDD-003_Frontend_Public.md`.

---

## 1. Thông tin Module

| Field                           | Value                                                                                                               |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| **Feature / Gap ID**      | `GAP-PKG-001`                                                                                                     |
| **Module**                | `Tour Package Management — Tour Catalog Management (ADR-09)`                                                     |
| **Spec gốc**             | `KTBMS-TOURPACKAGE-EDS-001/002/003`                                                                               |
| **Priority**              | 🔴 P0 — module public-facing, ảnh hưởng trực tiếp booking funnel                                              |
| **Upstream Dependencies** | `Destination`, `Activity` (phải implement + GREEN trước), rework `RolePermissionService` (ADR-05, BLOCKED) |
| **Downstream Consumers**  | Booking (`tourPackageId`, đã implement), Public website                                                         |

### 1.1 AI Generation Context (CASE 2.0)

| Field                          | Value                                                                                                                                               |
| ------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| **AI Assisted?**         | `Yes`                                                                                                                                             |
| **Constraint Source**    | `KTBMS-TOURPACKAGE-EDS-000 §17`, `ADR-09 §AI Prompt Constraint`                                                                               |
| **Constraints Injected** | Tách public/staff controller; public permitAll tuyệt đối; chỉ trả PUBLISHED; validate 2 tầng Activity/Destination status khi thêm itinerary |
| **Model**                | `Claude Sonnet 5`                                                                                                                                 |
| **Trust Level**          | `T2 → T3 (pending Red Gate)`                                                                                                                     |

---

## 2. Logic Issues Resolved

| #  | Spec gốc (sai / thiếu)                                                                                                                                                               | Thực tế (ERD/03-Design/business_rule.md)                                                                                   | Fix áp dụng trong test                                                                                                                                             |
| -- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| L1 | Prototype`BrowseTourPackages.tsx`/`TourPackageDetail.tsx` dựng bên trong dashboard đã đăng nhập của School Rep                                                             | BR-69 (đã xác minh) yêu cầu public content KHÔNG cần đăng nhập                                                     | Test PHẢI xác nhận`GET /public/tour-packages*` trả 200 khi **không kèm bất kỳ header Authorization nào** — đây là test quan trọng nhất module |
| L2 | Prototype model`destination` là string đơn trên mỗi gói tour                                                                                                                   | ERD xác nhận composition đa tầng (TourPackage→ItineraryItem→Activity→Destination), 1 gói có thể nhiều destination | Test KHÔNG được assert field`destination` (số ít) tồn tại trên entity/DTO — chỉ có `destinationNames` (danh sách, derived)                          |
| L3 | `price`/`capacity`/`duration` không có trong ERD nhưng được đưa vào entity (Confidence Trung bình, khác Destination nơi field tương tự bị loại bỏ hoàn toàn) | ADR-09 §Rationale — 2 nguồn độc lập (prototype + SRS) đồng thuận, đủ căn cứ                                     | Test comment PHẢI ghi rõ đây là field Confidence Trung bình, KHÔNG coi ngang hàng`name`/`targetGrade` (Confidence Cao)                                   |
| L4 | Có thể nhầm route public`/tours` (đã tồn tại, protected, thuộc `features/tour` khác) với route mới của module này                                                     | Route public phải là`/tour-packages`, tránh đụng                                                                      | Test frontend PHẢI assert route đúng`/tour-packages`, KHÔNG test nhầm `/tours`                                                                              |

---

## 3. Test Design Specification (TDS)

### TDS-01 — Scope

```
Tour Package Management bao gồm các layer:
├── Domain (TourPackageStatus enum)
├── Service (TourPackageServiceImpl — mock ActivityRepository, TourPackageRepository, EventPublisher)
│   └── PublicTourPackageServiceImpl — service RIÊNG, test riêng (không dùng chung mock setup với staff service)
├── Controller (TourPackageController — hasAuthority test; PublicTourPackageController — permitAll test)
├── Integration (Testcontainers — full flow: Destination ACTIVE → Activity ACTIVE → TourPackage → publish → public query)
└── Frontend (Management: TDD-002; Public: TDD-003)
```

### TDS-02 — Test Basis

| Source                                           | Items Derived                                                  |
| ------------------------------------------------ | -------------------------------------------------------------- |
| `ADR-09`                                       | Entity field, state machine 4 trạng thái, tách public/staff |
| `BR-04`, `BR-54`, `BR-69` (đã xác minh) | Public filter, public no-auth                                  |
| `ADR-08 §Consequences`                        | Validate 2 tầng Activity/Destination status                   |

### TDS-03 — Test Conditions

| Condition ID                | Test Condition                                                                                                                                           | Coverage Item                                             | Test Cases                   |
| --------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------- | ---------------------------- |
| TC-COND-001                 | Tạo package mới → status mặc định DRAFT                                                                                                            | `TourPackageServiceImpl.create()`                       | `PKG-TC-001`               |
| TC-COND-002                 | `publish()` DRAFT → PUBLISHED thành công dù thiếu `durationDays`/`basePrice` (không có ràng buộc cứng)                                   | `TourPackageServiceImpl.publish()`                      | `PKG-TC-002`               |
| TC-COND-003                 | Thêm itinerary item với Activity ACTIVE + Destination ACTIVE → thành công                                                                           | `TourPackageServiceImpl.addItineraryItem()`             | `PKG-TC-003`               |
| TC-COND-004                 | Thêm itinerary item với Activity thuộc Destination INACTIVE →`PKG_ACTIVITY_NOT_USABLE`                                                             | `TourPackageServiceImpl.addItineraryItem()`             | `PKG-TC-004`               |
| TC-COND-005                 | `archive()` từ bất kỳ trạng thái nào → ARCHIVED, không có transition ra khỏi ARCHIVED                                                        | State machine                                             | `PKG-TC-005`               |
| TC-COND-006                 | Public search CHỈ trả package`status=PUBLISHED`, loại `DRAFT`/`ARCHIVED`/`DEACTIVATED`                                                        | `PublicTourPackageServiceImpl.searchPublic()`           | `PKG-TC-006`               |
| TC-COND-007                 | Public detail của package DRAFT → 404 (không phân biệt "không tồn tại" vs "chưa publish")                                                       | `PublicTourPackageServiceImpl.findPublicById()`         | `PKG-TC-007`               |
| TC-COND-008                 | Public endpoint gọi KHÔNG kèm Authorization header → 200 (không phải 401)                                                                          | `PublicTourPackageController` — Spring Security config | `PKG-TC-SEC-001`           |
| TC-COND-009                 | Staff endpoint thiếu`TOURPACKAGE_MANAGE` gọi POST → 403                                                                                             | `TourPackageController`                                 | `PKG-TC-SEC-002`           |
| TC-COND-010                 | Full flow Testcontainers: Destination ACTIVE → Activity ACTIVE → TourPackage DRAFT → thêm itinerary → publish → public query trả đúng kết quả | Integration                                               | `PKG-TC-INT-001`           |
| TC-COND-011 (FE Public)     | `PublicTourPackageListPage` render được khi `authStorage` rỗng (chưa từng đăng nhập)                                                        | React component                                           | `PKG-FE-PUB-001` (TDD-003) |
| TC-COND-012 (FE Management) | CTA publish có cảnh báo mềm nếu thiếu`durationDays`/`basePrice`, không chặn submit                                                           | React component                                           | `PKG-FE-MGT-001` (TDD-002) |

### TDS-04 — Test Techniques

| Technique                | Applied To                                                                                     | Rationale                                                   |
| ------------------------ | ---------------------------------------------------------------------------------------------- | ----------------------------------------------------------- |
| State Transition Testing | `TourPackageStatus` 4 giá trị, đặc biệt ARCHIVED terminal                               | Cốt lõi ADR-09                                            |
| Equivalence Partitioning | Activity: ACTIVE+ACTIVE destination / ACTIVE+INACTIVE destination / không tồn tại           | 3 nhánh validate 2 tầng                                   |
| Security Testing         | Public no-auth vs staff auth-required — 2 mô hình bảo mật NGƯỢC NHAU trong cùng module | Rủi ro cao nhất module này — dễ implement nhầm chiều |
| Error Guessing           | Gọi public detail với id của package DRAFT (không phải id ngẫu nhiên không tồn tại)  | Phân biệt đúng 404 "thật" vs 404 "che giấu DRAFT"     |

### TDS-05 — Test Data Requirements

| Fixture ID | Type                 | Value / Logic                                                                                                                             | Mục đích                            |
| ---------- | -------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------- |
| `FX-201` | DB seed              | `Destination{status: ACTIVE}` + `Activity{status: ACTIVE, destination: FX-201}` (tái sử dụng fixture Destination/Activity TDD-001) | Happy path itinerary                   |
| `FX-202` | DB seed              | `Destination{status: INACTIVE}` + `Activity{status: ACTIVE, destination: FX-202}`                                                     | Test`PKG_ACTIVITY_NOT_USABLE`        |
| `FX-203` | DB seed              | `TourPackage{status: DRAFT}`                                                                                                            | Test publish/archive                   |
| `FX-204` | DB seed              | `TourPackage{status: PUBLISHED}`                                                                                                        | Test public search/detail              |
| `FX-205` | DB seed              | `TourPackage{status: ARCHIVED}`                                                                                                         | Test public exclusion + terminal state |
| `FX-206` | JWT                  | `{ authorities: ['TOURPACKAGE_VIEW', 'TOURPACKAGE_MANAGE'] }`                                                                           | Actor staff đủ quyền                |
| `FX-207` | *(không có JWT)* | Request KHÔNG kèm header`Authorization`                                                                                               | Test public endpoint                   |

---

## 6. Entry / Exit Criteria

### Entry Criteria

- [ ] `KTBMS-TOURPACKAGE-EDS-000/001/002/003` đã review/approve
- [ ] `ADR-09` đã Accepted
- [ ] **Destination VÀ Activity module đã implement và test GREEN** — dependency 2 tầng
- [ ] Logic Issues (§2) đã confirm

### Exit Criteria (DoD)

- [ ] `mvn test`, `npm test` xanh
- [ ] Coverage ≥ 80% cho `TourPackageServiceImpl`, `PublicTourPackageServiceImpl`, cả 2 controller
- [ ] Không có `hasRole()` hardcode ở `TourPackageController`; không có `@PreAuthorize` nào ở `PublicTourPackageController` (grep xác nhận CẢ 2 CHIỀU — đây là module duy nhất cần check "không có" theo 2 hướng ngược nhau)
- [ ] **Security smoke test bắt buộc:** `curl -X GET .../api/v1/public/tour-packages` (không header Authorization) → 200; `curl -X GET .../api/v1/public/tour-packages/{draft-id}` → 404

**CASE 2.0 bổ sung:** Red Gate, Contract Existence, Oracle Source — như 2 module trước.

### Suspension Criteria

- Destination hoặc Activity chưa GREEN.
- Phát hiện public endpoint yêu cầu auth nhầm (hoặc ngược lại, staff endpoint permitAll nhầm) — dừng ngay, đây là lỗi bảo mật nghiêm trọng, không phải bug thông thường.

---

## 7. Rollback Plan

```bash
git checkout -- 05-Development/ventourkid-api/src/main/java/com/ventourkids/management/tourcatalog/
git checkout -- 05-Development/ventourkid-web/src/features/tourpackage/
```

---

## 8. CASE 2.0 Anti-Pattern Detection

| AP-ID     | Anti-Pattern             | Dấu hiệu                                                                                | Check | Gate   |
| --------- | ------------------------ | ----------------------------------------------------------------------------------------- | ----- | ------ |
| AP-AI-001 | Unconstrained Generation | TC không reference ADR-09/BR-04/54/69                                                    | ☐    | G-0    |
| AP-AI-002 | Green-from-Birth         | Test PASS với stub`throw`                                                              | ☐    | G-2 ★ |
| AP-AI-003 | Implicit Decision        | Test giả định field`destination` đơn hoặc `imageUrl` tồn tại                  | ☐    | G-1    |
| AP-AI-004 | Layer Violation          | Validate 2 tầng Activity/Destination viết trong Controller                              | ☐    | G-4    |
| AP-AI-005 | Hallucinated Contract    | Test dùng chung 1 service/controller cho cả public lẫn staff (vi phạm C2 tách biệt) | ☐    | G-3    |

| AP detected | TC ID | Mô tả | Fix action | Fixed? |
| ----------- | ----- | ------- | ---------- | ------ |
| —          | —    | —      | —         | ☐     |

---

*TDD-000 Overview v1.0 — Tour Package Management, tạo 2026-07-02.*
