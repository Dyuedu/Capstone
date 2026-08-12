# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0 — Destination Partner Management

# Overview — Module chung, Traceability, ADR, NFR, Error Codes, Authorization Matrix

| Field                    | Value                                                                                                                  |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------- |
| **Document ID**    | `KTBMS-DESTINATION-EDS-000`                                                                                          |
| **Version**        | `1.1`                                                                                                                |
| **Date**           | `2026-07-29`                                                                                                         |
| **Status**         | Approved — verified against code                                                                                       |
| **Document Owner** | `[Tour Catalog Domain Lead — TBD]`                                                                                  |
| **Author**         | `Claude (AI-assisted) — theo yêu cầu tổng hợp tài liệu từ 00-Policy/PHASE-2/3/4, tham khảo booking feature` |
| **Reviewed by**    | GiapPQ                                                                                                                 |
| **DPO Sign-off**   | `N/A` — dữ liệu đối tác điểm đến không thuộc phân loại Sensitive-PII                                   |

> **✅ Đối chiếu code (2026-07-29):** KHỚP `DestinationController` (`/api/v1/destinations`): CRUD + `activate`/`deactivate`, **KHÔNG DELETE** (soft state). Permission `hasAuthority('DESTINATION_MANAGE'/'DESTINATION_VIEW')`. Status enum `DestinationStatus{ACTIVE, INACTIVE}`. Error prefix `DST_` (`DST_DESTINATION_NOT_FOUND`, `DST_ALREADY_ACTIVE`, `DST_ALREADY_INACTIVE`). Entity có `address`/`latitude`/`longitude` (fill từ **Map4D** autocomplete phía FE — KHÔNG phải TrackAsia, xem EDS-003 v2.0; backend không geocode). FE: `src/features/destination/{api,pages,schemas}` (có test). `ddl-auto: none`.
| **Approved by**    | GiapPQ                                                                                                                 |
| **Last Review**    | `2026-07-02`                                                                                                         |
| **Based on EDS**   | `v2.0` (`00-Policy/PHASE-3_EDS.md`)                                                                                |

---

## CHANGELOG

| Ngày      | Người thực hiện  | Nội dung thay đổi                                                                                                                                                                                                                                                                                               |
| ---------- | -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 2026-07-02 | Claude (AI-assisted) | Tạo bộ tài liệu Destination Management đầu tiên (module`management/destination` hiện là scaffold rỗng), dựa trên ERD (`erd_v0.drawio.html`), UI prototype (`ui_prototype/src/routes/tour-manager/pages/DestinationPartner*.tsx`), ADR-05 (phân quyền động), ADR-06 (data model & lifecycle). |

---

## Cấu trúc bộ tài liệu Destination

Theo đúng quy ước Booking (`KTBMS-BOOKING-EDS-000`): file `-000` chứa các mục dùng chung, các file con chứa đặc tả riêng backend/frontend.

| File                                                                          | Nội dung                                                                                                                                                   |
| ----------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `03-Design/ADR/ADR-05.md`                                                   | Dynamic Permission Enforcement cho 3 module catalog (dùng chung Destination/Activity/Tour Package)                                                         |
| `03-Design/ADR/ADR-06.md`                                                   | Destination Partner — Data Model & Lifecycle                                                                                                               |
| `04-Implement/destination/KTBMS-DESTINATION-EDS-000_Overview.md`            | **(File này)** Module overview, traceability, ADR summary, NFR, Domain Event Catalog, Error Codes, Authorization Matrix, AI Prompt Constraints       |
| `04-Implement/destination/KTBMS-DESTINATION-EDS-001_Backend.md`             | Static/Dynamic modeling (JPA entity, sequence diagram), Interface Spec, API Spec, implementation steps, rollback runbook                                    |
| `04-Implement/destination/KTBMS-DESTINATION-EDS-002_Frontend_Management.md` | UI spec cho màn hình quản trị Destination (route`/tour-manager/destination-partners/*` trong `ui_prototype`, không cứng theo actor — xem ADR-05) |
| `04-Implement/destination/KTBMS-DESTINATION-TDD-000_Overview.md`            | Test Design Spec chung, Logic Issues Resolved, Entry/Exit Criteria                                                                                          |
| `04-Implement/destination/KTBMS-DESTINATION-TDD-001_Backend.md`             | Unit/Security/Integration test cases — Backend                                                                                                             |
| `04-Implement/destination/KTBMS-DESTINATION-TDD-002_Frontend_Management.md` | Component/Integration test cases — Frontend Management UI                                                                                                  |

---

## 1. Tổng quan Module

> Module **Destination Partner Management** quản lý danh mục các đối tác điểm đến (địa điểm tổ chức trải nghiệm cho học sinh: bảo tàng, nông trại, khu di tích, v.v.) — dữ liệu gốc (master data) được Activity Catalog (`ADR-08`, đã viết) và Tour Package (`ADR-09`, sắp thiết kế) tham chiếu tới. Đây là module **catalog đầu tiên** trong bounded context mới "Tour Catalog Management" (bổ sung so với 9 bounded context liệt kê tại `ADR-01` §4 — xem `ADR-06` §Consequences).

| Field                           | Value                                                                                                                                                                                                                                              |
| ------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Module Name**           | `Destination Partner Management`                                                                                                                                                                                                                 |
| **Internal Prefix**       | `DST` (dùng cho error code, package `com.ventourkids.management.destination`)                                                                                                                                                                 |
| **Bounded Context**       | `Tour Catalog Management` (mới — xem `ADR-06` §Consequences; ADR-01 §4 chưa liệt kê context này)                                                                                                                                       |
| **Data Classification**   | `Internal` — thông tin đối tác kinh doanh (tên, địa chỉ, liên hệ công ty), KHÔNG phải PII cá nhân                                                                                                                                |
| **Compliance Scope**      | `N/A`                                                                                                                                                                                                                                            |
| **Backend Stack**         | Spring Boot 3.5.15, Java 17, Spring Data JPA (`ddl-auto: update` — **không có công cụ migration tự động**, theo quy ước dự án)                                                                                                                       |
| **Frontend Stack**        | React 19.2.6, MUI v9.1.1, Zustand v5, react-hook-form v7 + zod v4, react-router-dom v7, Vite v8, plain JS/JSX (khớp`ventourkid-web`, khác `ui_prototype` dùng TSX)                                                                          |
| **Upstream Dependencies** | `Identity (IAM)` — xác thực + `Role/Permission/RolePermissionAssignment/AccountRoleAssignment` (ADR-05)                                                                                                                                     |
| **Downstream Consumers**  | `Activity Catalog` (`activity_templates.destination_id`, ADR-08 — đã viết), `Tour Package Management` (gián tiếp qua Activity, ADR-09 — sắp thiết kế), `management/auditlog` (subscribe domain event, hiện scaffold rỗng) |
| **Schema Management**     | Hibernate`ddl-auto: update`. Bảng `destinations` đã tồn tại trong ERD (`erd_v0.drawio.html`) nhưng CHƯA có migration/entity nào trong code — đây là lần đầu implement.                                                       |

### Phạm vi (Scope)

**Trong phạm vi (In-scope):**

- CRUD đối tác điểm đến (`UC-TM-02`)
- Chuyển trạng thái ACTIVE ⇄ INACTIVE (soft-delete — design decision, xem ADR-06 §Context)
- Danh mục có thể xem bởi bất kỳ role nào có permission `DESTINATION_VIEW` (mặc định: `TOUR_MANAGER`, `ADMIN` — xem §16)

**Ngoài phạm vi (Out-of-scope — điểm tích hợp, tài liệu riêng):**

- `capacity`, `safetyRules` — không có trong ERD/UI prototype hiện tại, xem `ADR-06` §Consequences (gap đã biết, không phải thiếu sót bỏ quên)
- Kiểm tra "destination đang được Activity/Tour Package nào sử dụng" trước khi deactivate — theo `ADR-06` §Consequences, đây là trách nhiệm của module Activity/Tour Package tại thời điểm **tạo mới reference**, không phải của Destination
- Rework `RolePermissionService` thành DB-driven runtime lookup, và backend CRUD cho `management/rolepermission` (UC-ADM-01) — là dependency tiên quyết của `ADR-05`, không thuộc phạm vi module này (xem §11 Prerequisites trong EDS-001)
- Bản đồ/hiển thị vị trí theo `latitude`/`longitude` — field có trong entity (theo ERD) nhưng UI MVP chỉ cần input số, không bắt buộc có map component

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Requirement ID | Loại         | Mô tả yêu cầu                                                                                                                                               | Thành phần Code                                                                                                                          | ADR liên quan |
| -------------- | ------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ | -------------- |
| UC-TM-02       | Use Case      | Quản lý Destination Partner (tạo/sửa/xem danh sách) — mặc định Tour Manager, **admin điều chỉnh được** thay vì cố định (xem ADR-05, KHÔNG có BR trực tiếp trong `business_rule.md` cho quy tắc ownership này — xem ADR-06 §Context "Sửa lỗi trích dẫn BR") | `DestinationController.POST/GET/PATCH /destinations`, Authorization Matrix (§16), `@PreAuthorize("hasAuthority('DESTINATION_MANAGE')")` | ADR-05, ADR-06 |
| — (design decision) | Decision | Destination bị deactivate thay vì hard-delete nếu đã dùng trong tour lịch sử — **không có BR trực tiếp trong `business_rule.md`** (ADR-06 ban đầu trích nhầm "BR-52"; BR-52 thật là về validate GPS telemetry payload, không liên quan) | `DestinationServiceImpl.deactivate()` — không có endpoint DELETE | ADR-06 |
| — (design decision, suy luận tương tự BR-54) | Decision | Chỉ destination ACTIVE mới được dùng khi tạo Activity/Tour Package mới — BR-54 thật (`business_rule.md`) quy định việc **ẩn Tour Package chưa publish khỏi kết quả tìm kiếm công khai**, không quy định thẳng rule này; đây là suy luận theo tương tự triết lý toàn vẹn dữ liệu | **Enforce ở module Activity/Tour Package** (ADR-08/09), Destination chỉ expose `status` | ADR-06 |
| BR-65          | Business Rule | Mọi thay đổi bản ghi nhạy cảm phải được audit log                                                                                                     | Domain event`DestinationCreated`/`DestinationUpdated`/`DestinationStatusChanged` → subscriber `management/auditlog` (tương lai) | ADR-06         |
| BR-71          | Business Rule | Cấu hình phân quyền chỉ Admin (hoặc TM được uỷ quyền) mới sửa được                                                                              | `role_permissions` qua UC-ADM-01 (ngoài phạm vi module này, xem §Phạm vi)                                                           | ADR-05         |

---

## 3. Architecture Decision Records (ADR)

| ADR                                    | Tiêu đề                                                          | Status   |
| -------------------------------------- | ------------------------------------------------------------------- | -------- |
| [ADR-05](../../03-Design/ADR/ADR-05.md) | Dynamic Permission Enforcement cho catalog management (dùng chung) | Proposed |
| [ADR-06](../../03-Design/ADR/ADR-06.md) | Destination Partner — Data Model & Lifecycle                       | Proposed |

---

## 4. Non-Functional Requirements & SLA

### 4.1. Performance & Availability

| Category     | Requirement                                               | Target SLA   | Measurement                                                       |
| ------------ | --------------------------------------------------------- | ------------ | ----------------------------------------------------------------- |
| Latency      | `GET /destinations`, `GET /destinations/:id` (p99)    | `< 300ms`  | k6 load test                                                      |
| Latency      | `POST /destinations`, `PATCH /destinations/:id` (p99) | `< 500ms`  | k6 load test                                                      |
| Availability | Destination service uptime                                | `99.5%`    | Uptime monitor (quy mô capstone)                                 |
| Throughput   | Concurrent requests                                       | `10 req/s` | Load test — quy mô nhỏ, danh mục nội bộ vài trăm bản ghi |

### 4.2. Data Integrity & Retention

| Category    | Requirement                         | Target  | Verification                                                               | Compliance Basis |
| ----------- | ----------------------------------- | ------- | -------------------------------------------------------------------------- | ---------------- |
| Durability  | Zero record loss (`destinations`) | RPO = 0 | Transaction log                                                            | —               |
| Soft-delete | Không có endpoint hard-delete     | 100%    | Code review — không có`DeleteMapping` trong `DestinationController` | ADR-06            |

### 4.3. Security

| Category | Requirement                                           | Target          | Verification                | Basis |
| -------- | ----------------------------------------------------- | --------------- | --------------------------- | ----- |
| Access   | Permission-based per endpoint, động qua DB          | Least privilege | Auth Matrix (§16), ADR-05  | BR-71 |
| Audit    | Mọi create/update/status-change publish domain event | 100%            | Review code, subscriber log | BR-65 |

### 4.4. Scalability & Capacity Planning

> Dự kiến vài trăm đối tác điểm đến trên toàn hệ thống — không cần horizontal scaling hoặc caching layer riêng cho MVP.

---

## 5. Domain Event Catalog

### 5.1. Events Published

| Event Name                   | Trigger                                 | Publisher              | Subscriber(s)                                                                                                                                                                                | Async? |
| ---------------------------- | --------------------------------------- | ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------ |
| `DestinationCreated`       | Tạo destination mới                   | `DestinationService` | `management/auditlog` (tương lai)                                                                                                                                                        | Yes    |
| `DestinationUpdated`       | Sửa thông tin destination             | `DestinationService` | `management/auditlog` (tương lai)                                                                                                                                                        | Yes    |
| `DestinationStatusChanged` | Chuyển trạng thái ACTIVE ⇄ INACTIVE | `DestinationService` | `management/auditlog` (tương lai), `Activity`/`Tour Package` (tương lai, để họ tự quyết định cách phản ứng — vd cảnh báo nếu destination đang dùng bị deactivate) | Yes    |

> **Ghi chú:** Publishing dùng Spring `ApplicationEventPublisher` (`@EventListener`), khớp pattern hiện có trong Booking (`KTBMS-BOOKING-EDS-000` §5) — không có Kafka/RabbitMQ trong tech stack. Không tạo bảng `destination_status_history` riêng (xem ADR-06 §Consequences).

### 5.2. Payload Schema mẫu

```java
public record DestinationStatusChangedEvent(
    UUID destinationId,
    DestinationStatus fromStatus,
    DestinationStatus toStatus,
    UUID actorAccountId,
    Instant occurredAt
) {}
```

---

## 10. Bảng mã lỗi (Error Codes)

> Prefix `DST_` cho toàn bộ module Destination. Format `SCREAMING_SNAKE_CASE`, khớp convention `ErrorResponse{success,code,message,status,timestamp}` đã dùng ở Booking.

| Code                          | HTTP Status | Message (EN)                    | Trigger Condition                                                    |
| ----------------------------- | ----------- | ------------------------------- | -------------------------------------------------------------------- |
| `DST_DESTINATION_NOT_FOUND` | 404         | Destination not found           | `destinationId` không tồn tại                                   |
| `DST_VALIDATION_FAILED`     | 400         | Validation failed               | Bean Validation lỗi (thiếu field bắt buộc, sai định dạng)     |
| `DST_ACCESS_DENIED`         | 403         | Access denied to this resource  | Account không có permission`DESTINATION_*` tương ứng (ADR-05) |
| `DST_ALREADY_ACTIVE`        | 409         | Destination is already active   | Gọi`activate()` khi `status` đã là `ACTIVE`                |
| `DST_ALREADY_INACTIVE`      | 409         | Destination is already inactive | Gọi`deactivate()` khi `status` đã là `INACTIVE`            |

---

## 16. Bảng tổng hợp phân quyền (Authorization Matrix)

> ⭐ Theo ADR-05: đây là **cấu hình mặc định lúc seed**, Admin có thể điều chỉnh qua UI Role & Permission (khi được xây dựng) — bảng này KHÔNG phải hardcode vĩnh viễn.
> **Chỉ dùng 2 permission code** (`DESTINATION_VIEW`, `DESTINATION_MANAGE`), KHÔNG tách 4 code như bản nháp đầu — khớp đúng convention đã có trong `ventourkid-web/src/features/auth/accessControl.js` (`PERMISSIONS.USER_MANAGE`, `SCHOOL_MANAGE`, `ROLE_MANAGE` đều gộp chung create/update/toggle-status thành 1 code `_MANAGE`, không tách nhỏ theo action).

| Endpoint                                                                                                                            | `GUEST` | `SCHOOL_REPRESENTATIVE` | `SALES_STAFF` | `TOUR_OPERATOR_STAFF` | `TOUR_MANAGER` (default) | `ADMIN` (default) |
| ----------------------------------------------------------------------------------------------------------------------------------- | --------- | ------------------------- | --------------- | ----------------------- | -------------------------- | ------------------- |
| `GET /destinations`, `/destinations/:id` (`DESTINATION_VIEW`)                                                                 | ❌        | ❌                        | ❌              | ❌                      | ✅                         | ✅                  |
| `POST /destinations`, `PATCH /destinations/:id`, `PATCH /destinations/:id/activate`\|`/deactivate` (`DESTINATION_MANAGE`) | ❌        | ❌                        | ❌              | ❌                      | ✅                         | ✅                  |

**Chú thích:** ✅ = Được phép (theo seed mặc định) · ❌ = Bị từ chối (`DST_ACCESS_DENIED`, HTTP 200 body `status:403` theo convention `GlobalExceptionHandler`) · Admin luôn có toàn quyền theo quy ước dự án hiện tại (tương tự `ACCOUNT_MANAGE`).

---

## 17. AI Prompt Constraints (CASE 2.0)

### 17.1 Constraint Summary Table

| #  | Constraint                                                                                                                                                                                               | Source                | Last Verified |
| -- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------- | ------------- |
| C1 | Dùng đúng entity`Destination` với field theo ERD + `status` 2 giá trị — KHÔNG thêm `capacity`/`safetyRules`/`SUSPENDED`                                                               | ADR-06                | 2026-07-02    |
| C2 | Mọi endpoint dùng`@PreAuthorize("hasAuthority('DESTINATION_VIEW')")` hoặc `hasAuthority('DESTINATION_MANAGE')` — chỉ 2 code, KHÔNG tách nhỏ theo action, KHÔNG dùng `hasRole()` hardcode | ADR-05                | 2026-07-02    |
| C3 | KHÔNG có endpoint DELETE — chỉ có`activate()`/`deactivate()` (soft state)                                                                                                                       | ADR-06         | 2026-07-02    |
| C4 | Mọi thay đổi trạng thái publish domain event qua`ApplicationEventPublisher`, KHÔNG tạo bảng history riêng                                                                                     | ADR-06 §Consequences | 2026-07-02    |
| C5 | Error response dùng`ErrorResponse{success,code,message,status,timestamp}`, prefix `DST_`                                                                                                            | §10 Error Codes      | 2026-07-02    |

### 17.2 Constraint Injection Block

```
[CONSTRAINT BLOCK — Module: Destination]
Theo KTBMS-DESTINATION-EDS-000/001 và ADR-05/06:

1. Entity domain PHẢI là Destination với field đúng theo ERD (destination_name, contact_full_name, phone, email, address, last_updated_price, latitude, longitude) + status (ACTIVE/INACTIVE) — KHÔNG thêm capacity/safetyRules/SUSPENDED.
2. Mọi endpoint PHẢI dùng @PreAuthorize("hasAuthority('DESTINATION_VIEW')") (đọc) hoặc @PreAuthorize("hasAuthority('DESTINATION_MANAGE')") (create/update/activate/deactivate) — chỉ 2 code, KHÔNG hardcode hasRole('TOUR_MANAGER') như pattern Booking (ADR-04) — xem ADR-05.
3. KHÔNG có endpoint DELETE — chỉ activate()/deactivate() (soft-delete — design decision, ADR-06).
4. Mọi create/update/status-change PHẢI publish domain event qua ApplicationEventPublisher — KHÔNG tạo bảng lịch sử riêng.
5. Error code PHẢI dùng prefix DST_ theo bảng EDS-000 §10 — KHÔNG tự đặt code mới ngoài bảng mà không cập nhật tài liệu trước.

[CONTEXT BLOCK]
- Bounded Context: Tour Catalog Management (ADR-06)
- Existing interfaces: KTBMS-DESTINATION-EDS-001 §8 Service/Repository Interface
- API contract: KTBMS-DESTINATION-EDS-001 §9 API Specification
- Auth matrix: KTBMS-DESTINATION-EDS-000 §16

[TASK BLOCK]
Implement {feature/method} thỏa mãn constraints trên. Output phải tuân thủ EDS-001 §8 Interface Specification. Tests phải cover KTBMS-DESTINATION-TDD-001 (Backend) hoặc TDD-002 (Frontend).
```

### 17.3 Constraint Quality Checklist

- [X] Mỗi constraint traceable về ADR/BR cụ thể
- [X] Không có constraint generic
- [X] Constraint block reference EDS-001 §8 Interface + EDS-000 §16 Auth Matrix
- [ ] `Last Verified` cần cập nhật lại sau mỗi 2 sprint kể từ khi bắt đầu implement

---

## PHỤ LỤC

### A. Glossary

| Thuật ngữ         | Định nghĩa                                                                                                     |
| ------------------- | ----------------------------------------------------------------------------------------------------------------- |
| Destination Partner | Đối tác điểm đến (địa điểm tổ chức trải nghiệm) — entity`Destination`                           |
| Activity            | Hoạt động cụ thể diễn ra tại 1 Destination — entity `Activity` (ADR-08) |
| DST                 | Prefix mã lỗi module Destination                                                                                |

### B. Tài liệu tham chiếu

| Document                          | Path                                                                                                                  |
| --------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| ERD gốc (nguồn ưu tiên#1)     | `02-Requirement/erd_v0.drawio.html` (box `destinations`)                                                          |
| UI prototype (nguồn ưu tiên#2) | `03-Design/ui_prototype/src/routes/tour-manager/pages/DestinationPartnerList.tsx`, `DestinationPartnerDetail.tsx` |
| Screenflow Tour Manager           | `03-Design/screenflows/screenflow_tour_manager.md`                                                                  |
| Business rules                    | `02-Requirement/business_rule.md` (BR-65, BR-71 — BR-51/52/54 KHÔNG áp dụng cho destination, xem ADR-06 §Context)                                               |
| EDS/TDD Template chuẩn dự án   | `00-Policy/PHASE-3_EDS.md`, `00-Policy/PHASE-4_Test-Spec.md`                                                      |
| Tiền lệ tài liệu tương tự  | `04-Implement/booking/KTBMS-BOOKING-EDS-000_Overview.md`                                                            |

---

*EDS Overview v1.0 — Destination Partner Management — tạo ngày 2026-07-02, tổng hợp từ ERD + ui_prototype + business_rule.md + ADR-05/06. Chờ review/approval trước khi implement.*
