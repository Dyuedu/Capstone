# KTBMS-DESTINATION-TDD-000 — Test Design Overview

**Document ID:** `KTBMS-DESTINATION-TDD-000`
**Version:** `1.0`
**Date:** `2026-07-02`
**Status:** Approved
**Standard:** ISO/IEC/IEEE 29119-3:2021
**Author:** `Claude (AI-assisted)`
**Reviewed by:** `GiapPQ`
**DPO Sign-off:** `N/A`
**Approved by:** `GiapPQ`
**Classification:** `Internal`

**References:**

- `KTBMS-DESTINATION-EDS-000_Overview.md`, `KTBMS-DESTINATION-EDS-001_Backend.md`, `KTBMS-DESTINATION-EDS-002_Frontend_Management.md`
- `03-Design/ADR/ADR-05.md`, `03-Design/ADR/ADR-06.md`
- `02-Requirement/business_rule.md` (BR-65, BR-71 — BR-51/52/54 KHÔNG áp dụng cho destination, xem ADR-06 §Context)
- `02-Requirement/erd_v0.drawio.html` (box `destinations`)

> **Quy ước TDD:** Test cases mô tả TRƯỚC khi viết production code. Thứ tự bắt buộc: viết test → chạy → xác nhận FAIL 🔴 → implement → PASS 🟢 → refactor 🔵. Test data KHÔNG dùng dữ liệu thật.

---

## CHANGELOG

| Ngày      | Người thực hiện  | Nội dung thay đổi                                                                                    |
| ---------- | -------------------- | ------------------------------------------------------------------------------------------------------- |
| 2026-07-02 | Claude (AI-assisted) | Khởi tạo TDD cho Destination Partner Management (lần đầu, module trước đó là scaffold rỗng). |

---

## MỤC LỤC

1. [Thông tin Module](#1-thông-tin-module)
2. [Logic Issues Resolved](#2-logic-issues-resolved)
3. [Test Design Specification (TDS)](#3-test-design-specification-tds)
4. [Entry / Exit Criteria](#6-entry--exit-criteria)
5. [Rollback Plan](#7-rollback-plan)
6. [CASE 2.0 Anti-Pattern Detection](#8-case-20-anti-pattern-detection-ai-assisted-tcs)

> Test case chi tiết (§4 Test Case Specification, §5 Red-Green-Refactor Tracker) nằm ở `KTBMS-DESTINATION-TDD-001_Backend.md` và `KTBMS-DESTINATION-TDD-002_Frontend_Management.md`, theo đúng quy ước Booking (`KTBMS-BOOKING-TDD-000` chỉ chứa phần dùng chung).

---

## 1. Thông tin Module

| Field                           | Value                                                                                               |
| ------------------------------- | --------------------------------------------------------------------------------------------------- |
| **Feature / Gap ID**      | `GAP-DST-001`                                                                                     |
| **Module**                | `Destination Partner Management — Tour Catalog Management (ADR-06)`                              |
| **Spec gốc**             | `KTBMS-DESTINATION-EDS-001_Backend.md`, `KTBMS-DESTINATION-EDS-002_Frontend_Management.md`      |
| **Priority**              | 🟠 P1 — module nền tảng cho Activity (ADR-08, đã viết) và Tour Package (ADR-09) sắp tới                |
| **Sprint**                | `[TBD]`                                                                                           |
| **Milestone**             | `[TBD]`                                                                                           |
| **Data Classification**   | `Internal`                                                                                        |
| **Compliance Scope**      | `N/A`                                                                                             |
| **Upstream Dependencies** | Identity (JWT/authorities), rework`RolePermissionService` (ADR-05, BLOCKED — xem EDS-001 §11.1) |
| **Downstream Consumers**  | Activity Catalog (ADR-08), Tour Package Management (ADR-09)                                         |

### 1.1 AI Generation Context (CASE 2.0)

| Field                          | Value                                                                                                                                                                                                                                           |
| ------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **AI Assisted?**         | `Yes`                                                                                                                                                                                                                                         |
| **Constraint Source**    | `KTBMS-DESTINATION-EDS-000 §17`, `ADR-05 §AI Prompt Constraint`, `ADR-06 §AI Prompt Constraint`                                                                                                                                        |
| **Constraints Injected** | Entity field theo ERD (không thêm capacity/safetyRules/SUSPENDED); permission`hasAuthority('DESTINATION_VIEW'\|'DESTINATION_MANAGE')` (không hardcode role); không có endpoint DELETE; publish domain event thay vì bảng history riêng |
| **Model**                | `Claude Sonnet 5`                                                                                                                                                                                                                             |
| **Trust Level**          | `T2 → T3 (pending Red Gate — xem TDD-001 §5.1, TDD-002 §5.1)`                                                                                                                                                                             |

---

## 2. Logic Issues Resolved

> Bắt buộc điền trước khi viết test — ghi lại mọi chỗ bản nháp/nghiên cứu ban đầu sai lệch so với nguồn ưu tiên thật (ERD/03-Design), để test không vô tình encode hành vi sai.

| #  | Spec gốc (sai / thiếu)                                                                                      | Thực tế (ERD/03-Design)                                                                                                                       | Fix áp dụng trong test                                                                                                                 |
| -- | ------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| L1 | Báo cáo research ban đầu đề xuất entity có`capacity: Integer`, `safetyRules: String`              | Không có trong ERD box`destinations` hay bất kỳ file `03-Design/` nào                                                                  | Test entity/DTO KHÔNG được assert các field này tồn tại; test tạo destination KHÔNG được gửi các field này trong request |
| L2 | Báo cáo research ban đầu đề xuất`status: PartnerStatus` 3 giá trị (ACTIVE/INACTIVE/SUSPENDED)      | UI prototype (`DestinationPartnerDetail.tsx`) chỉ có 2 option ACTIVE/INACTIVE                                                               | Test state machine CHỈ cover 2 trạng thái; test PHẢI xác nhận enum`DestinationStatus` không có giá trị thứ 3                |
| L3 | Bản nháp EDS-000/001 đầu tiên dùng 4 permission code (`DESTINATION_CREATE/VIEW/UPDATE/CHANGE_STATUS`) | Convention thật trong`ventourkid-web/src/features/auth/accessControl.js` gộp CRUD-ghi thành 1 code (`USER_MANAGE`, `SCHOOL_MANAGE`...) | Test permission CHỈ dùng 2 code:`DESTINATION_VIEW` (đọc), `DESTINATION_MANAGE` (mọi thao tác ghi + đổi trạng thái)         |
| L4 | —                                                                                                            | ERD viết sai chính tả cột`longtitude`                                                                                                     | Test/DTO dùng tên đúng chính tả`longitude`, không có cột `longtitude` nào trong entity                                     |

---

## 3. Test Design Specification (TDS)

### TDS-01 — Scope / Phạm vi

```
Destination Management bao gồm các layer:
├── Domain (DestinationStatus enum — pure logic, không cần mock)
├── Service (DestinationServiceImpl — mock DestinationRepository, ApplicationEventPublisher)
├── Controller (DestinationController — MockMvc, mock DestinationService + @PreAuthorize security test)
├── Integration (Testcontainers PostgreSQL — full flow tạo → đổi trạng thái → verify DB)
└── Frontend (DestinationListPage/DestinationDetailPage — React Testing Library + MSW, xem TDD-002)
```

### TDS-02 — Test Basis / Cơ sở Kiểm thử

| Source                                 | Items Derived                                                                                                                                                                                                    |
| -------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ADR-06`                             | Entity field, state machine 2 trạng thái, không có endpoint DELETE                                                                                                                                           |
| `ADR-05`                             | `hasAuthority()` thay vì `hasRole()`, 2 permission code                                                                                                                                                     |
| — (design decision) | Soft-delete — chỉ có `activate()`/`deactivate()`, không có BR trực tiếp (xem ADR-06 §Context) |
| `BR-54`                              | Destination KHÔNG tự kiểm tra reference khi deactivate (trách nhiệm module khác) — test xác nhận`deactivate()` LUÔN thành công nếu status hợp lệ, bất kể có "đang được dùng" hay không |
| `KTBMS-DESTINATION-EDS-001` §8, §9 | Interface/API contract cụ thể                                                                                                                                                                                  |

### TDS-03 — Test Conditions and Coverage Items

| Condition ID           | Test Condition                                                                                             | Coverage Item                                     | Test Cases                   |
| ---------------------- | ---------------------------------------------------------------------------------------------------------- | ------------------------------------------------- | ---------------------------- |
| TC-COND-001            | Tạo destination hợp lệ → status mặc định ACTIVE                                                     | `DestinationServiceImpl.create()`               | `DST-TC-001`               |
| TC-COND-002            | Tạo destination thiếu`name` → lỗi validation                                                         | `CreateDestinationRequest` bean validation      | `DST-TC-002`               |
| TC-COND-003            | Deactivate destination đang ACTIVE → thành công, publish event                                         | `DestinationServiceImpl.deactivate()`           | `DST-TC-003`               |
| TC-COND-004            | Deactivate destination đã INACTIVE →`DST_ALREADY_INACTIVE`                                            | `DestinationServiceImpl.deactivate()`           | `DST-TC-004`               |
| TC-COND-005            | Activate destination đã ACTIVE →`DST_ALREADY_ACTIVE`                                                  | `DestinationServiceImpl.activate()`             | `DST-TC-005`               |
| TC-COND-006            | Account không có`DESTINATION_MANAGE` gọi POST/PATCH → 403 `DST_ACCESS_DENIED`                      | `@PreAuthorize` trên `DestinationController` | `DST-TC-SEC-001`           |
| TC-COND-007            | Account chỉ có`DESTINATION_VIEW` gọi GET → 200                                                       | `@PreAuthorize` trên `DestinationController` | `DST-TC-SEC-002`           |
| TC-COND-008            | Không có JWT gọi bất kỳ endpoint nào → 401                                                          | Spring Security filter chain                      | `DST-TC-SEC-003`           |
| TC-COND-009            | Full flow tạo → deactivate qua DB thật (Testcontainers)                                                 | Integration                                       | `DST-TC-INT-001`           |
| TC-COND-010            | List destination lọc theo`status`/`keyword`                                                           | `DestinationRepository.search()`                | `DST-TC-006`               |
| TC-COND-011 (Frontend) | `DestinationListPage` render đúng cột, ẩn nút "Thêm đối tác" nếu thiếu `DESTINATION_MANAGE` | React component                                   | `DST-FE-001` (xem TDD-002) |
| TC-COND-012 (Frontend) | `DestinationDetailPage` disable toàn bộ input nếu chỉ có `DESTINATION_VIEW`                       | React component                                   | `DST-FE-002` (xem TDD-002) |

### TDS-04 — Test Techniques

| Technique (ISO 29119-4)  | Applied To                                                        | Rationale                                                                                                    |
| ------------------------ | ----------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| Equivalence Partitioning | `name`/`email`/`phone` input hợp lệ vs không hợp lệ    | Validate boundary giữa input chấp nhận được và bị reject                                             |
| Boundary Value Analysis  | `name` max 200 ký tự, `phone` max 20 ký tự                | Field length limit theo §5.3 entity                                                                         |
| State Transition Testing | `DestinationStatus` ACTIVE ⇄ INACTIVE                          | Cốt lõi ADR-06 state machine                                                                               |
| Error Guessing           | Gọi`activate()` 2 lần liên tiếp, gọi API thiếu permission | Phát hiện lỗi race condition/authorization tương tự bug đã tìm thấy ở Booking (BR-49 hàng đợi) |

### TDS-05 — Test Data Requirements

| Fixture ID | Type    | Value / Logic                                                                   | Mục đích                                       |
| ---------- | ------- | ------------------------------------------------------------------------------- | ------------------------------------------------- |
| `FX-001` | DB seed | `{ name: "Bảo tàng Dân tộc học", status: ACTIVE }`                       | Happy path                                        |
| `FX-002` | DB seed | `{ name: "Làng gốm Bát Tràng", status: INACTIVE }`                        | Test`DST_ALREADY_INACTIVE`, test `activate()` |
| `FX-003` | JWT     | `{ sub: 'acc-001', authorities: ['DESTINATION_VIEW', 'DESTINATION_MANAGE'] }` | Actor đủ quyền (vd Tour Manager mặc định)   |
| `FX-004` | JWT     | `{ sub: 'acc-002', authorities: ['DESTINATION_VIEW'] }`                       | Actor chỉ xem, test 403 khi ghi                  |
| `FX-005` | JWT     | `{ sub: 'acc-003', authorities: [] }`                                         | Actor không có quyền gì, test 403 toàn bộ   |

---

## 6. Entry / Exit Criteria

### Entry Criteria

- [ ] `KTBMS-DESTINATION-EDS-000/001/002` đã được review/approve
- [ ] `ADR-05`/`ADR-06` đã Accepted
- [ ] Logic Issues (§2) đã confirm
- [ ] **BLOCKED note:** nếu `RolePermissionService` DB-driven rework (dependency ADR-05) chưa xong, security test (`DST-TC-SEC-*`) chỉ chạy được với JWT giả lập authority trực tiếp (bypass service thật) — ghi rõ trong test comment, không coi là test integration đầy đủ cho tới khi dependency xong.

### Exit Criteria (DoD)

- [ ] `mvn test` — toàn bộ unit test backend xanh
- [ ] `npm test` (ventourkid-web) — toàn bộ component test frontend xanh
- [ ] Coverage ≥ 80% cho `DestinationServiceImpl`, `DestinationController`
- [ ] Không có `hasRole()` hardcode trong `DestinationController` (grep xác nhận)
- [ ] Không có endpoint `DELETE` trong `DestinationController` (grep xác nhận)

**Exit Criteria bổ sung — CASE 2.0:**

- [ ] **Red Gate** — toàn bộ test FAIL với stub `throw new UnsupportedOperationException()` trước khi implement (xem TDD-001 §5.1, TDD-002 §5.1)
- [ ] **Contract Existence** — mọi import trong test file resolve đúng (không import class/DTO chưa tồn tại)
- [ ] **Oracle Source** — mọi expected value trong assert ghi rõ nguồn (BR/ADR/EDS)

### Suspension Criteria

- Dependency `RolePermissionService` rework (ADR-05) bị block quá 1 sprint mà không có ETA — cần escalate Tech Lead thay vì tiếp tục viết test giả lập.

---

## 7. Rollback Plan

```bash
# Không có migration file để revert (Hibernate ddl-auto:update, không có công cụ migration tự động)
# Nếu entity Destination gây lỗi schema, revert code deploy:
git checkout -- 05-Development/ventourkid-api/src/main/java/com/ventourkids/management/destination/
git checkout -- 05-Development/ventourkid-web/src/features/destination/

# Gap vẫn OPEN → giữ nguyên GAP-DST-001
```

---

## 8. CASE 2.0 Anti-Pattern Detection (AI-Assisted TCs)

| AP-ID     | Anti-Pattern             | Dấu hiệu trong TDD spec                                                                             | Check | Gate chặn |
| --------- | ------------------------ | ----------------------------------------------------------------------------------------------------- | ----- | ---------- |
| AP-AI-001 | Unconstrained Generation | TC không reference ADR-05/06 (hoặc dùng nhầm BR-51/52/54 làm trích dẫn trực tiếp — các BR này KHÔNG áp dụng cho destination)                                                       | ☐    | G-0        |
| AP-AI-002 | Green-from-Birth         | Test PASS với stub`throw` (§5.1 TDD-001/002)                                                      | ☐    | G-2 ★     |
| AP-AI-003 | Implicit Decision        | Test giả định`capacity`/`safetyRules`/`SUSPENDED` tồn tại (vi phạm L1/L2 §2)             | ☐    | G-1        |
| AP-AI-004 | Layer Violation          | Test kiểm tra business logic (vd tính hợp lệ status transition) trong Controller thay vì Service | ☐    | G-4        |
| AP-AI-005 | Hallucinated Contract    | Test import`DestinationCapacityService` hoặc field không tồn tại trong EDS-001 §8              | ☐    | G-3        |

**Kết quả review:**

- [ ] Không phát hiện anti-pattern nào → TDD spec approved
- [ ] Phát hiện AP → ghi vào bảng dưới → fix trước khi implement

| AP detected | TC ID | Mô tả | Fix action | Fixed? |
| ----------- | ----- | ------- | ---------- | ------ |
| —          | —    | —      | —         | ☐     |

---

*TDD-000 Overview v1.0 — Destination Partner Management, tạo 2026-07-02.*
