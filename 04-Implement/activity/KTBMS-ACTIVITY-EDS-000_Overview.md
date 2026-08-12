# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0 — Activity Catalog Management

# Overview — Module chung, Traceability, ADR, NFR, Error Codes, Authorization Matrix

| Field                    | Value                                   |
| ------------------------ | --------------------------------------- |
| **Document ID**    | `KTBMS-ACTIVITY-EDS-000`              |
| **Version**        | `1.1`                                 |
| **Date**           | `2026-07-29`                          |
| **Status**         | Approved — verified against code        |
| **Document Owner** | `[Tour Catalog Domain Lead — TBD]`   |
| **Author**         | `Claude (AI-assisted)`                |
| **Reviewed by**    | GiapPQ                                  |
| **DPO Sign-off**   | `N/A`                                 |

> **✅ Đối chiếu code (2026-07-29):** KHỚP `ActivityController`: `POST/GET/PATCH /api/v1/activities` + `/{id}/activate`·`/deactivate` + `GET /api/v1/destinations/{destinationId}/activities`, **KHÔNG DELETE**. Permission `hasAuthority('ACTIVITY_MANAGE'/'ACTIVITY_VIEW')`. `ActivityStatus{ACTIVE, INACTIVE}`; **`ActivityKind{NORMAL, PICKUP, DROPOFF}`** (dùng cho slot đón/trả trong booking/operation-plan). Error prefix `ACT_` (`ACT_ACTIVITY_NOT_FOUND`, `ACT_ALREADY_ACTIVE/INACTIVE`, `ACT_DESTINATION_NOT_FOUND`, `ACT_DESTINATION_NOT_ACTIVE`). Gán activity vào destination phải destination ACTIVE. FE: `src/features/activity/{api,pages,schemas}` (có test). `ddl-auto: none`.
| **Approved by**    | GiapPQ                                  |
| **Last Review**    | `2026-07-02`                          |
| **Based on EDS**   | `v2.0` (`00-Policy/PHASE-3_EDS.md`) |

---

## CHANGELOG

| Ngày      | Người thực hiện  | Nội dung thay đổi                                                                                                                                                                                                                                                                          |
| ---------- | -------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 2026-07-02 | Claude (AI-assisted) | Tạo bộ tài liệu Activity Catalog Management đầu tiên (module`management/activity` hiện là scaffold rỗng), dựa trên ERD (`erd_v0.drawio.html`, box `activity_templates`), ADR-05, ADR-08, tiếp nối module Destination (`KTBMS-DESTINATION-*`, đã approved tạm thời). |

---

## Cấu trúc bộ tài liệu Activity

| File                                                                    | Nội dung                                                                                                                                             |
| ----------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| `03-Design/ADR/ADR-05.md`                                             | Dynamic Permission Enforcement (dùng chung với Destination)                                                                                         |
| `03-Design/ADR/ADR-08.md`                                             | Activity Catalog — Data Model & liên kết Destination*(đánh số ADR-08 thay vì ADR-07 do trùng với ADR khác — xem ADR-08 §Context)*       |
| `04-Implement/activity/KTBMS-ACTIVITY-EDS-000_Overview.md`            | **(File này)** Module overview, traceability, ADR summary, NFR, Domain Event Catalog, Error Codes, Authorization Matrix, AI Prompt Constraints |
| `04-Implement/activity/KTBMS-ACTIVITY-EDS-001_Backend.md`             | Static/Dynamic modeling, Interface Spec, API Spec, implementation steps, rollback runbook                                                             |
| `04-Implement/activity/KTBMS-ACTIVITY-EDS-002_Frontend_Management.md` | UI spec màn hình quản trị Activity (route`/management/activities/*`, gating theo permission — không cứng theo actor)                         |
| `04-Implement/activity/KTBMS-ACTIVITY-TDD-000_Overview.md`            | Test Design Spec chung, Logic Issues Resolved, Entry/Exit Criteria                                                                                    |
| `04-Implement/activity/KTBMS-ACTIVITY-TDD-001_Backend.md`             | Unit/Security/Integration test cases — Backend                                                                                                       |
| `04-Implement/activity/KTBMS-ACTIVITY-TDD-002_Frontend_Management.md` | Component/Integration test cases — Frontend Management UI                                                                                            |

---

## 1. Tổng quan Module

> Module **Activity Catalog Management** quản lý danh mục các hoạt động/trải nghiệm cụ thể diễn ra tại 1 Destination (vd: "Tham quan bảo tàng có hướng dẫn viên", "Workshop làm gốm") — dữ liệu gốc được `BookingItineraryItem.activityId` (đã implement trong Booking) và `tour_package_itinerary_item.activity_id` (Tour Package, ADR sắp thiết kế) tham chiếu tới. Module thứ 2 trong bounded context "Tour Catalog Management" (sau Destination, ADR-06), phụ thuộc trực tiếp vào Destination.

| Field                           | Value                                                                                                                                                                                                                                     |
| ------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Module Name**           | `Activity Catalog Management`                                                                                                                                                                                                           |
| **Internal Prefix**       | `ACT` (dùng cho error code, package `com.ventourkids.management.activity`)                                                                                                                                                           |
| **Bounded Context**       | `Tour Catalog Management` (cùng context với Destination, ADR-06)                                                                                                                                                                      |
| **Data Classification**   | `Internal`                                                                                                                                                                                                                              |
| **Compliance Scope**      | `N/A`                                                                                                                                                                                                                                   |
| **Backend Stack**         | Spring Boot 3.5.15, Java 17, Spring Data JPA (`ddl-auto: update` — không có công cụ migration tự động)                                                                                                                                                |
| **Frontend Stack**        | React 19.2.6, MUI v9.1.1, Zustand v5, react-hook-form v7 + zod v4, react-router-dom v7, Vite v8, plain JS/JSX                                                                                                                             |
| **Upstream Dependencies** | `Identity (IAM)` (JWT/authorities, ADR-05), **`Destination` (ADR-06/08 — JPA FK thật trong cùng bounded context, KHÔNG phải UUID-only)**                                                                                   |
| **Downstream Consumers**  | `Tour Package Management` (`tour_package_itinerary_item.activity_id`, ADR sắp thiết kế), Booking (`BookingItineraryItem.activityId`, **đã implement từ trước, KHÔNG được sửa entity Booking** — xem §Phạm vi) |
| **Schema Management**     | Hibernate`ddl-auto: update`. Bảng `activity_templates` có trong ERD nhưng chưa có entity/migration nào trong code.                                                                                                              |

### Phạm vi (Scope)

**Trong phạm vi (In-scope):**

- CRUD Activity, gắn bắt buộc với 1 Destination
- Chuyển trạng thái ACTIVE ⇄ INACTIVE
- Validate `Destination.status == ACTIVE` khi tạo/đổi `destinationId` (design decision suy luận tương tự BR-54, KHÔNG phải trích dẫn trực tiếp — xem ADR-08 §Rationale)

**Ngoài phạm vi (Out-of-scope):**

- **KHÔNG sửa `Booking`/`BookingItineraryItem` entity đã implement** — `BookingItineraryItem.activityId` tiếp tục là UUID thô (theo đúng bounded-context isolation Booking↔module khác, ADR-02), module Activity chỉ đảm bảo `id` của Activity là ổn định để Booking tham chiếu, không tạo JPA relation ngược.
- Tour Package composition (`tour_package_itinerary_item`) — ADR/EDS riêng, sắp thiết kế tiếp theo.
- Kiểm tra xuyên suốt "Activity ACTIVE nhưng Destination đã INACTIVE" khi lắp ráp Tour Package — theo ADR-08 §Consequences, đây là trách nhiệm của module Tour Package, không phải Activity.

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Requirement ID | Loại         | Mô tả yêu cầu                                                                                                                                  | Thành phần Code                                                             | ADR liên quan |
| -------------- | ------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------- | -------------- |
| UC-TM-02 (gián tiếp) | Use Case | Activity được quản lý bởi role có permission phù hợp — admin điều chỉnh được (KHÔNG có BR trực tiếp trong `business_rule.md` — xem ADR-06/08 §Context "Sửa lỗi trích dẫn BR") | Authorization Matrix (§16),`hasAuthority('ACTIVITY_*')`                    | ADR-05         |
| — (design decision) | Decision | Activity bị deactivate thay vì hard-delete nếu đã dùng trong booking/tour package lịch sử (suy diễn từ nguyên tắc đã dùng cho Destination — KHÔNG có BR trực tiếp, xem ADR-08 §Rationale, Confidence Trung bình) | `ActivityServiceImpl.deactivate()` — không có endpoint DELETE            | ADR-08         |
| — (design decision, suy luận tương tự BR-54) | Decision | Chỉ Destination ACTIVE mới được dùng khi tạo Activity mới hoặc đổi`destinationId` — BR-54 thật quy định việc ẩn Tour Package chưa publish khỏi tìm kiếm công khai, không quy định thẳng rule này | `ActivityServiceImpl.create()/update()` — validate `Destination.status`  | ADR-08         |
| BR-65          | Business Rule | Mọi thay đổi bản ghi phải audit log                                                                                                           | Domain event`ActivityCreated`/`ActivityUpdated`/`ActivityStatusChanged` | ADR-08         |

---

## 3. Architecture Decision Records (ADR)

| ADR                                    | Tiêu đề                                                          | Status   |
| -------------------------------------- | ------------------------------------------------------------------- | -------- |
| [ADR-05](../../03-Design/ADR/ADR-05.md) | Dynamic Permission Enforcement cho catalog management (dùng chung) | Proposed |
| [ADR-08](../../03-Design/ADR/ADR-08.md) | Activity Catalog — Data Model & liên kết Destination             | Proposed |

---

## 4. Non-Functional Requirements & SLA

### 4.1. Performance & Availability

| Category     | Requirement                                           | Target SLA   | Measurement                               |
| ------------ | ----------------------------------------------------- | ------------ | ----------------------------------------- |
| Latency      | `GET /activities`, `GET /activities/:id` (p99)    | `< 300ms`  | k6 load test                              |
| Latency      | `POST /activities`, `PATCH /activities/:id` (p99) | `< 500ms`  | k6 load test                              |
| Availability | Activity service uptime                               | `99.5%`    | Uptime monitor                            |
| Throughput   | Concurrent requests                                   | `10 req/s` | Quy mô nhỏ — vài activity/destination |

### 4.2. Data Integrity & Retention

| Category              | Requirement                                                                     | Target | Verification                        | Compliance Basis |
| --------------------- | ------------------------------------------------------------------------------- | ------ | ----------------------------------- | ---------------- |
| Referential integrity | `destinationId` PHẢI trỏ tới Destination tồn tại + ACTIVE khi tạo/đổi | 100%   | `ACT_DESTINATION_NOT_ACTIVE` test | BR-54, ADR-08    |
| Soft-delete           | Không có endpoint hard-delete                                                 | 100%   | Code review                         | ADR-08            |

### 4.3. Security

| Category | Requirement                     | Target          | Verification               | Basis |
| -------- | ------------------------------- | --------------- | -------------------------- | ----- |
| Access   | Permission-based, động qua DB | Least privilege | Auth Matrix (§16), ADR-05 | BR-71 |

### 4.4. Scalability & Capacity Planning

> Dự kiến vài activity cho mỗi destination (vài trăm bản ghi toàn hệ thống) — không cần scale riêng cho MVP.

---

## 5. Domain Event Catalog

### 5.1. Events Published

| Event Name                | Trigger                                 | Publisher           | Subscriber(s)                                                         | Async? |
| ------------------------- | --------------------------------------- | ------------------- | --------------------------------------------------------------------- | ------ |
| `ActivityCreated`       | Tạo activity mới                      | `ActivityService` | `management/auditlog` (tương lai)                                 | Yes    |
| `ActivityUpdated`       | Sửa thông tin activity                | `ActivityService` | `management/auditlog` (tương lai)                                 | Yes    |
| `ActivityStatusChanged` | Chuyển trạng thái ACTIVE ⇄ INACTIVE | `ActivityService` | `management/auditlog` (tương lai), `Tour Package` (tương lai) | Yes    |

### 5.2. Payload Schema mẫu

```java
public record ActivityStatusChangedEvent(
    UUID activityId,
    ActivityStatus fromStatus,
    ActivityStatus toStatus,
    UUID actorAccountId,
    Instant occurredAt
) {}
```

---

## 10. Bảng mã lỗi (Error Codes)

| Code                           | HTTP Status | Message (EN)                                      | Trigger Condition                                                               |
| ------------------------------ | ----------- | ------------------------------------------------- | ------------------------------------------------------------------------------- |
| `ACT_ACTIVITY_NOT_FOUND`     | 404         | Activity not found                                | `activityId` không tồn tại                                                 |
| `ACT_VALIDATION_FAILED`      | 400         | Validation failed                                 | Bean Validation lỗi                                                            |
| `ACT_ACCESS_DENIED`          | 403         | Access denied to this resource                    | Thiếu permission`ACTIVITY_*` (ADR-05)                                        |
| `ACT_DESTINATION_NOT_FOUND`  | 404         | Referenced destination not found                  | `destinationId` không tồn tại                                              |
| `ACT_DESTINATION_NOT_ACTIVE` | 409         | Destination must be ACTIVE to link a new activity | `destinationId` trỏ tới Destination có `status=INACTIVE` (quy tắc suy luận tương tự BR-54 — xem ADR-08 §Rationale) |
| `ACT_ALREADY_ACTIVE`         | 409         | Activity is already active                        | Gọi`activate()` khi đã ACTIVE                                              |
| `ACT_ALREADY_INACTIVE`       | 409         | Activity is already inactive                      | Gọi`deactivate()` khi đã INACTIVE                                          |

---

## 16. Bảng tổng hợp phân quyền (Authorization Matrix)

> Theo ADR-05: cấu hình mặc định lúc seed, Admin điều chỉnh được qua UI Role & Permission.

| Endpoint                                                                                                                   | `GUEST` | `SCHOOL_REPRESENTATIVE` | `SALES_STAFF` | `TOUR_OPERATOR_STAFF` | `TOUR_MANAGER` (default) | `ADMIN` (default) |
| -------------------------------------------------------------------------------------------------------------------------- | --------- | ------------------------- | --------------- | ----------------------- | -------------------------- | ------------------- |
| `GET /activities`, `/activities/:id`, `/destinations/:id/activities` (`ACTIVITY_VIEW`)                             | ❌        | ❌                        | ❌              | ❌                      | ✅                         | ✅                  |
| `POST /activities`, `PATCH /activities/:id`, `PATCH /activities/:id/activate`\|`/deactivate` (`ACTIVITY_MANAGE`) | ❌        | ❌                        | ❌              | ❌                      | ✅                         | ✅                  |

**Chú thích:** ✅ = Được phép (seed mặc định) · ❌ = Bị từ chối (`ACT_ACCESS_DENIED`, HTTP 200 body `status:403`).

---

## 17. AI Prompt Constraints (CASE 2.0)

### 17.1 Constraint Summary Table

| #  | Constraint                                                                                                               | Source        | Last Verified |
| -- | ------------------------------------------------------------------------------------------------------------------------ | ------------- | ------------- |
| C1 | Entity`Activity` đúng field ERD + `destinationId` (FK bắt buộc, JPA thật) + `status` (Confidence Trung bình) | ADR-08        | 2026-07-02    |
| C2 | Mọi endpoint dùng`hasAuthority('ACTIVITY_VIEW'\|'ACTIVITY_MANAGE')` — KHÔNG hardcode `hasRole()`                  | ADR-05        | 2026-07-02    |
| C3 | `create()`/`update()` PHẢI validate `Destination.status == ACTIVE` khi set/đổi `destinationId`                | ADR-08 (suy luận tương tự BR-54) | 2026-07-02    |
| C4 | KHÔNG có endpoint DELETE — chỉ`activate()`/`deactivate()`                                                        | ADR-08 (design decision, không BR trực tiếp) | 2026-07-02    |
| C5 | KHÔNG sửa`Booking`/`BookingItineraryItem` entity đã implement — chỉ đảm bảo `Activity.id` ổn định      | §Phạm vi    | 2026-07-02    |

### 17.2 Constraint Injection Block

```
[CONSTRAINT BLOCK — Module: Activity]
Theo KTBMS-ACTIVITY-EDS-000/001 và ADR-05/08:

1. Entity Activity PHẢI có destinationId là @ManyToOne JPA FK thật tới Destination (cùng bounded context) — KHÔNG UUID-only.
2. Mọi endpoint PHẢI dùng hasAuthority('ACTIVITY_VIEW') hoặc hasAuthority('ACTIVITY_MANAGE') — KHÔNG hardcode hasRole().
3. create()/update() (khi set/đổi destinationId) PHẢI validate Destination.status == ACTIVE, trả ACT_DESTINATION_NOT_ACTIVE (409) nếu vi phạm.
4. KHÔNG có endpoint DELETE — chỉ activate()/deactivate().
5. KHÔNG được sửa bất kỳ entity/migration nào trong com.ventourkids.features.booking — Activity module độc lập, Booking tham chiếu Activity.id qua UUID thô có sẵn.

[CONTEXT BLOCK]
- Bounded Context: Tour Catalog Management (ADR-06/08)
- Existing interfaces: KTBMS-ACTIVITY-EDS-001 §8
- API contract: KTBMS-ACTIVITY-EDS-001 §9
- Auth matrix: KTBMS-ACTIVITY-EDS-000 §16

[TASK BLOCK]
Implement {feature/method} thỏa mãn constraints trên. Tests phải cover KTBMS-ACTIVITY-TDD-001 (Backend) hoặc TDD-002 (Frontend).
```

### 17.3 Constraint Quality Checklist

- [X] Mỗi constraint traceable về ADR/BR cụ thể
- [X] Không có constraint generic
- [ ] `Last Verified` cần cập nhật lại sau mỗi 2 sprint

---

## PHỤ LỤC

### A. Glossary

| Thuật ngữ | Định nghĩa                                                                                                          |
| ----------- | ---------------------------------------------------------------------------------------------------------------------- |
| Activity    | Hoạt động/trải nghiệm cụ thể diễn ra tại 1 Destination — entity`Activity`, table `activity_templates`    |
| Checkpoint  | (KHÁC Activity) — điểm dừng trong lịch trình vận hành của Operation Planning, module riêng, ngoài phạm vi |
| ACT         | Prefix mã lỗi module Activity                                                                                        |

### B. Tài liệu tham chiếu

| Document                         | Path                                                               |
| -------------------------------- | ------------------------------------------------------------------ |
| ERD gốc (nguồn ưu tiên#1)    | `02-Requirement/erd_v0.drawio.html` (box `activity_templates`) |
| Business rules                   | `02-Requirement/business_rule.md` (BR-65 — BR-51/52/54 KHÔNG áp dụng trực tiếp cho activity, xem ADR-08 §Rationale)   |
| Tiền lệ tài liệu tương tự | `04-Implement/destination/KTBMS-DESTINATION-EDS-000_Overview.md` |

---

*EDS Overview v1.0 — Activity Catalog Management — tạo ngày 2026-07-02. Chờ review/approval trước khi implement.*
