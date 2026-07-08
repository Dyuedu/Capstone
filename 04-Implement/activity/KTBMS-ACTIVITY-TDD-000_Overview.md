# KTBMS-ACTIVITY-TDD-000 — Test Design Overview

**Document ID:** `KTBMS-ACTIVITY-TDD-000`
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

- `KTBMS-ACTIVITY-EDS-000/001/002`
- `03-Design/ADR/ADR-05.md`, `03-Design/ADR/ADR-08.md`
- `02-Requirement/erd_v0.drawio.html` (box `activity_templates`)
- `KTBMS-DESTINATION-TDD-*` (tiền lệ trực tiếp — Activity phụ thuộc Destination)

---

## CHANGELOG

| Ngày      | Người thực hiện  | Nội dung thay đổi                            |
| ---------- | -------------------- | ----------------------------------------------- |
| 2026-07-02 | Claude (AI-assisted) | Khởi tạo TDD cho Activity Catalog Management. |

---

## MỤC LỤC

1. [Thông tin Module](#1-thông-tin-module)
2. [Logic Issues Resolved](#2-logic-issues-resolved)
3. [Test Design Specification (TDS)](#3-test-design-specification-tds)
4. [Entry / Exit Criteria](#6-entry--exit-criteria)
5. [Rollback Plan](#7-rollback-plan)
6. [CASE 2.0 Anti-Pattern Detection](#8-case-20-anti-pattern-detection-ai-assisted-tcs)

> Test case chi tiết ở `KTBMS-ACTIVITY-TDD-001_Backend.md` và `KTBMS-ACTIVITY-TDD-002_Frontend_Management.md`.

---

## 1. Thông tin Module

| Field                           | Value                                                                                                                                                   |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Feature / Gap ID**      | `GAP-ACT-001`                                                                                                                                         |
| **Module**                | `Activity Catalog Management — Tour Catalog Management (ADR-08)`                                                                                     |
| **Spec gốc**             | `KTBMS-ACTIVITY-EDS-001_Backend.md`, `KTBMS-ACTIVITY-EDS-002_Frontend_Management.md`                                                                |
| **Priority**              | 🟠 P1                                                                                                                                                   |
| **Sprint**                | `[TBD]`                                                                                                                                               |
| **Data Classification**   | `Internal`                                                                                                                                            |
| **Upstream Dependencies** | `Destination` (module phải implement trước — JPA FK thật), rework `RolePermissionService` (ADR-05, BLOCKED, chung dependency với Destination) |
| **Downstream Consumers**  | Tour Package Management (ADR sắp thiết kế)                                                                                                           |

### 1.1 AI Generation Context (CASE 2.0)

| Field                          | Value                                                                                                                                             |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| **AI Assisted?**         | `Yes`                                                                                                                                           |
| **Constraint Source**    | `KTBMS-ACTIVITY-EDS-000 §17`, `ADR-08 §AI Prompt Constraint`                                                                                |
| **Constraints Injected** | FK thật tới Destination; validate`Destination.status==ACTIVE` khi create/update; 2 permission code; không DELETE; không sửa Booking entity |
| **Model**                | `Claude Sonnet 5`                                                                                                                               |
| **Trust Level**          | `T2 → T3 (pending Red Gate)`                                                                                                                   |

---

## 2. Logic Issues Resolved

| #  | Spec gốc (sai / thiếu)                                                                                    | Thực tế (ERD/03-Design)                                                                                                                                                                                             | Fix áp dụng trong test                                                                                                                                                                      |
| -- | ----------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| L1 | Có thể nhầm Activity với "Checkpoint" (Operation Planning) vì cùng dùng từ "hoạt động" trong SRS | ERD xác nhận`activity_templates` là catalog riêng, tham chiếu bởi `BookingItineraryItem.activityId`/`tour_package_itinerary_item.activity_id` — khác `Checkpoint` (Operation Planning, module riêng) | Test KHÔNG được import/giả định bất kỳ class`Checkpoint`/`OperationPlan` nào                                                                                                    |
| L2 | Có thể quên validate`destinationId` trỏ tới Destination INACTIVE                                     | ADR-08 quyết định đây là cách hiện thực hoá quy tắc (suy luận tương tự BR-54, KHÔNG trích dẫn trực tiếp) mà ADR-06 để ngỏ                                                                                                                                      | Test PHẢI cover cả 2 nhánh: destination không tồn tại (`ACT_DESTINATION_NOT_FOUND`) VÀ destination INACTIVE (`ACT_DESTINATION_NOT_ACTIVE`) — 2 lỗi khác nhau, không gộp chung |
| L3 | `status` là field suy diễn (Confidence Trung bình, không phải Cao như Destination)                  | ADR-08 §Rationale                                                                                                                                                                                                    | Test comment PHẢI ghi rõ nguồn suy diễn (nguyên tắc soft-delete đã dùng cho Destination — KHÔNG có BR trực tiếp, xem ADR-08 §Rationale), không coi là "chắc chắn 100%" như test Destination                                                        |

---

## 3. Test Design Specification (TDS)

### TDS-01 — Scope

```
Activity Management bao gồm các layer:
├── Domain (ActivityStatus enum)
├── Service (ActivityServiceImpl — mock ActivityRepository, DestinationRepository, ApplicationEventPublisher)
├── Controller (ActivityController — MockMvc + security test)
├── Integration (Testcontainers — full flow tạo Destination → tạo Activity → verify FK)
└── Frontend (xem TDD-002)
```

### TDS-02 — Test Basis

| Source                              | Items Derived                                                |
| ----------------------------------- | ------------------------------------------------------------ |
| `ADR-08`                          | Entity field, FK thật, validate Destination.status          |
| `KTBMS-DESTINATION-TDD-001`       | Fixture pattern tái sử dụng (`makeDestination(status)`) |
| `KTBMS-ACTIVITY-EDS-001` §8, §9 | Interface/API contract                                       |

### TDS-03 — Test Conditions

| Condition ID     | Test Condition                                                                                                           | Coverage Item                                   | Test Cases                     |
| ---------------- | ------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------- | ------------------------------ |
| TC-COND-001      | Tạo activity với destination ACTIVE → thành công                                                                    | `ActivityServiceImpl.create()`                | `ACT-TC-001`                 |
| TC-COND-002      | Tạo activity với destinationId không tồn tại →`ACT_DESTINATION_NOT_FOUND`                                        | `ActivityServiceImpl.create()`                | `ACT-TC-002`                 |
| TC-COND-003      | Tạo activity với destination INACTIVE →`ACT_DESTINATION_NOT_ACTIVE`                                                 | `ActivityServiceImpl.create()`                | `ACT-TC-003`                 |
| TC-COND-004      | Update activity đổi sang destinationId INACTIVE → cùng lỗi`ACT_DESTINATION_NOT_ACTIVE`                            | `ActivityServiceImpl.update()`                | `ACT-TC-004`                 |
| TC-COND-005      | Deactivate/Activate activity — state machine 2 trạng thái                                                             | `ActivityServiceImpl.activate()/deactivate()` | `ACT-TC-005`, `ACT-TC-006` |
| TC-COND-006      | Account thiếu`ACTIVITY_MANAGE` gọi POST → 403                                                                       | `@PreAuthorize`                               | `ACT-TC-SEC-001`             |
| TC-COND-007      | Full flow: tạo Destination ACTIVE (Testcontainers) → tạo Activity gắn destination đó → verify FK trong DB         | Integration                                     | `ACT-TC-INT-001`             |
| TC-COND-008 (FE) | `ActivityDetailPage` dropdown destination chỉ liệt kê ACTIVE (trừ khi edit activity có destination INACTIVE sẵn) | React component                                 | `ACT-FE-001` (xem TDD-002)   |

### TDS-04 — Test Techniques

| Technique                | Applied To                                                                   | Rationale                                                           |
| ------------------------ | ---------------------------------------------------------------------------- | ------------------------------------------------------------------- |
| Equivalence Partitioning | `destinationId` hợp lệ/không tồn tại/INACTIVE                         | 3 nhánh khác nhau, không được gộp                            |
| State Transition Testing | `ActivityStatus`                                                           | Cốt lõi ADR-08                                                    |
| Error Guessing           | Đổi`destinationId` sang activity đang có destination INACTIVE khi edit | Tình huống thực tế dễ bị bỏ sót (ADR-08 §Consequences gap) |

### TDS-05 — Test Data Requirements

| Fixture ID | Type    | Value / Logic                                                                                | Mục đích                        |
| ---------- | ------- | -------------------------------------------------------------------------------------------- | ---------------------------------- |
| `FX-101` | DB seed | `Destination{status: ACTIVE}` (tái sử dụng `makeDestination` từ Destination TDD-001) | Happy path tạo Activity           |
| `FX-102` | DB seed | `Destination{status: INACTIVE}`                                                            | Test`ACT_DESTINATION_NOT_ACTIVE` |
| `FX-103` | DB seed | `Activity{name: "Tham quan có HDV", destinationId: FX-101.id, status: ACTIVE}`            | Happy path activate/deactivate     |
| `FX-104` | JWT     | `{ authorities: ['ACTIVITY_VIEW', 'ACTIVITY_MANAGE'] }`                                    | Actor đủ quyền                  |
| `FX-105` | JWT     | `{ authorities: ['ACTIVITY_VIEW'] }`                                                       | Actor chỉ xem                     |

---

## 6. Entry / Exit Criteria

### Entry Criteria

- [ ] `KTBMS-ACTIVITY-EDS-000/001/002` đã review/approve
- [ ] `ADR-08` đã Accepted
- [ ] **Destination module đã implement và test GREEN** — Activity không thể test integration nếu Destination chưa có bảng thật
- [ ] Logic Issues (§2) đã confirm

### Exit Criteria (DoD)

- [ ] `mvn test` xanh, `npm test` (ventourkid-web) xanh
- [ ] Coverage ≥ 80% cho `ActivityServiceImpl`, `ActivityController`
- [ ] Không có `hasRole()` hardcode, không có endpoint DELETE (grep xác nhận)
- [ ] Test `ACT_DESTINATION_NOT_ACTIVE` chạy với Destination INACTIVE **thật** (Testcontainers), không chỉ mock — vì đây là logic xuyên-module quan trọng nhất của feature này

**CASE 2.0 bổ sung:** Red Gate (§5.1 TDD-001/002), Contract Existence, Oracle Source — như Destination TDD-000 §6.

### Suspension Criteria

- Destination module chưa GREEN — không bắt đầu integration test Activity.

---

## 7. Rollback Plan

```bash
git checkout -- 05-Development/ventourkid-api/src/main/java/com/ventourkids/management/activity/
git checkout -- 05-Development/ventourkid-web/src/features/activity/
```

---

## 8. CASE 2.0 Anti-Pattern Detection

| AP-ID     | Anti-Pattern             | Dấu hiệu                                                             | Check | Gate   |
| --------- | ------------------------ | ---------------------------------------------------------------------- | ----- | ------ |
| AP-AI-001 | Unconstrained Generation | TC không reference ADR-08 (hoặc BR-54 dùng sai như trích dẫn trực tiếp thay vì suy luận tương tự)                                       | ☐    | G-0    |
| AP-AI-002 | Green-from-Birth         | Test PASS với stub`throw`                                           | ☐    | G-2 ★ |
| AP-AI-003 | Implicit Decision        | Test giả định Activity có field không có trong ERD               | ☐    | G-1    |
| AP-AI-004 | Layer Violation          | Validate`Destination.status` viết trong Controller thay vì Service | ☐    | G-4    |
| AP-AI-005 | Hallucinated Contract    | Test import`Checkpoint`/`OperationPlan` (nhầm module)             | ☐    | G-3    |

| AP detected | TC ID | Mô tả | Fix action | Fixed? |
| ----------- | ----- | ------- | ---------- | ------ |
| —          | —    | —      | —         | ☐     |

---

*TDD-000 Overview v1.0 — Activity Catalog Management, tạo 2026-07-02.*
