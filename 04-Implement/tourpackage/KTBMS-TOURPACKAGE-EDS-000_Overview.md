# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0 — Tour Package Management

# Overview — Module chung, Traceability, ADR, NFR, Error Codes, Authorization Matrix

| Field                    | Value                                   |
| ------------------------ | --------------------------------------- |
| **Document ID**    | `KTBMS-TOURPACKAGE-EDS-000`           |
| **Version**        | `1.1`                                 |
| **Date**           | `2026-07-29`                          |
| **Status**         | Approved — reconciled to code           |
| **Document Owner** | `[Tour Catalog Domain Lead — TBD]`   |
| **Author**         | `Claude (AI-assisted)`                |
| **Reviewed by**    | GiapPQ                                  |
| **DPO Sign-off**   | `N/A`                                 |

> **✅/⚠ Đối chiếu code (2026-07-29):** package `com.ventourkids.management.tourcatalog`. Status `TourPackageStatus{DRAFT, PUBLISHED, ARCHIVED, DEACTIVATED}` (transition: `publish`/`deactivate`/`reactivate`/`archive`). Permission `TOURPACKAGE_MANAGE`/`TOURPACKAGE_VIEW`. Error prefix `PKG_`. Public browse KHÔNG cần auth (`GET /api/v1/public/tour-packages` — `permitAll`, chỉ trả PUBLISHED). **Bổ sung so với tài liệu (xem EDS-001 banner):** (1) **quản lý ẢNH** đầy đủ (`with-images`, add/reorder/set-cover/delete, lỗi `PKG_IMAGE_*`) — tài liệu chưa mô tả; (2) **tag là chuỗi** (`/tags/{tag}` string), KHÔNG phải `tagId`; (3) itinerary-item có `title`/`description`/`sortOrder`. FE: `src/features/tourpackage/{api(public+mgmt),components,pages}`. `ddl-auto: none`.
| **Approved by**    | GiapPQ                                  |
| **Last Review**    | `2026-07-02`                          |
| **Based on EDS**   | `v2.0` (`00-Policy/PHASE-3_EDS.md`) |

---

## CHANGELOG

| Ngày      | Người thực hiện  | Nội dung thay đổi                                                                                                                                                                                                                                                                                                                                                                      |
| ---------- | -------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 2026-07-02 | Claude (AI-assisted) | Tạo bộ tài liệu Tour Package Management (module`management/tourcatalog` hiện là scaffold rỗng, tên module code khác tên tài liệu theo yêu cầu — xem §1), module catalog cuối cùng trong bounded context "Tour Catalog Management" (sau Destination `KTBMS-DESTINATION-*`, Activity `KTBMS-ACTIVITY-*`, đã approved tạm thời), dựa trên ERD, ADR-05, ADR-09. |

---

## Cấu trúc bộ tài liệu Tour Package

| File                                                                          | Nội dung                                                                                                                                             |
| ----------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| `03-Design/ADR/ADR-05.md`                                                   | Dynamic Permission Enforcement (dùng chung 3 module catalog)                                                                                         |
| `03-Design/ADR/ADR-09.md`                                                   | Tour Package — Data Model, Public/Staff Split & Publish Lifecycle                                                                                    |
| `04-Implement/tourpackage/KTBMS-TOURPACKAGE-EDS-000_Overview.md`            | **(File này)** Module overview, traceability, ADR summary, NFR, Domain Event Catalog, Error Codes, Authorization Matrix, AI Prompt Constraints |
| `04-Implement/tourpackage/KTBMS-TOURPACKAGE-EDS-001_Backend.md`             | Static/Dynamic modeling, Interface Spec, API Spec (staff + public), implementation steps, rollback runbook                                            |
| `04-Implement/tourpackage/KTBMS-TOURPACKAGE-EDS-002_Frontend_Management.md` | UI spec màn hình quản trị nội bộ (route`/management/tour-packages/*`, gating theo permission)                                                 |
| `04-Implement/tourpackage/KTBMS-TOURPACKAGE-EDS-003_Frontend_Public.md`     | UI spec màn hình công khai cho Guest/School Representative (route`/tours/*`, KHÔNG yêu cầu đăng nhập — BR-69)                             |
| `04-Implement/tourpackage/KTBMS-TOURPACKAGE-TDD-000_Overview.md`            | Test Design Spec chung, Logic Issues Resolved, Entry/Exit Criteria                                                                                    |
| `04-Implement/tourpackage/KTBMS-TOURPACKAGE-TDD-001_Backend.md`             | Unit/Security/Integration test cases — Backend (cả staff + public)                                                                                  |
| `04-Implement/tourpackage/KTBMS-TOURPACKAGE-TDD-002_Frontend_Management.md` | Component/Integration test cases — Frontend Management UI                                                                                            |
| `04-Implement/tourpackage/KTBMS-TOURPACKAGE-TDD-003_Frontend_Public.md`     | Component/Integration test cases — Frontend Public UI                                                                                                |

---

## 1. Tổng quan Module

> Module **Tour Package Management** quản lý danh mục gói tour trọn gói tái sử dụng được (kết hợp nhiều Activity, mỗi Activity gắn 1 Destination), publish công khai cho Guest/School Representative xem/lọc/đặt tour. Module catalog thứ 3 (cuối) trong bounded context "Tour Catalog Management".
>
> **Lưu ý đặt tên:** tài liệu dùng prefix `TOURPACKAGE` (thuật ngữ nghiệp vụ, theo SRS/business_rule.md) trong khi package Java là `com.ventourkids.management.tourcatalog` (tên đã có sẵn trong scaffold code) — quyết định giữ nguyên tên code hiện có, chỉ khác tên tài liệu, đã xác nhận với stakeholder.

| Field                           | Value                                                                                                                                                                               |
| ------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Module Name**           | `Tour Package Management`                                                                                                                                                         |
| **Internal Prefix**       | `PKG` (dùng cho error code, package `com.ventourkids.management.tourcatalog`)                                                                                                  |
| **Bounded Context**       | `Tour Catalog Management` (cùng context với Destination ADR-06, Activity ADR-08)                                                                                                |
| **Data Classification**   | `Public` (dữ liệu package đã PUBLISHED) / `Internal` (DRAFT/ARCHIVED/DEACTIVATED)                                                                                           |
| **Compliance Scope**      | `N/A`                                                                                                                                                                             |
| **Backend Stack**         | Spring Boot 3.5.15, Java 17, Spring Data JPA (`ddl-auto: update` — không có công cụ migration tự động)                                                                                          |
| **Frontend Stack**        | React 19.2.6, MUI v9.1.1, Zustand v5, react-hook-form v7 + zod v4, react-router-dom v7, Vite v8, plain JS/JSX                                                                       |
| **Upstream Dependencies** | `Identity (IAM)` (JWT/authorities cho phía staff, ADR-05), **`Activity` (ADR-08 — JPA FK thật, `TourPackageItineraryItem.activityId`)**                              |
| **Downstream Consumers**  | `Booking` (`Booking.tourPackageId`, đã implement — hiện là optional UUID, xem §Phạm vi), Public website (Guest browse, không auth)                                      |
| **Schema Management**     | Hibernate`ddl-auto: update`. Bảng `tour_packages`, `tour_package_itinerary_item`, `tags`, `tour_package_tags` có trong ERD, chưa có entity/migration nào trong code. |

### Phạm vi (Scope)

**Trong phạm vi (In-scope):**

- CRUD Tour Package (staff, `UC-OPS-15`)
- Lắp ráp itinerary từ Activity đã có (`TourPackageItineraryItem`)
- Gắn/gỡ Tag (`UC-PUB-03` filter theo "theme")
- Publish/Deactivate/Archive lifecycle (`UC-OPS-15`, BR-04, BR-54)
- Public browse/search/detail KHÔNG cần đăng nhập (`UC-PUB-02/03/04`, BR-04, BR-54, BR-69)

**Ngoài phạm vi (Out-of-scope):**

- **KHÔNG sửa `Booking` entity đã implement** — `Booking.tourPackageId` tiếp tục là UUID optional thô, không tạo JPA relation ngược từ Booking.
- Gán `Booking.tourPackageId` tự động khi School Rep chọn 1 package trên trang public rồi bấm "Gửi yêu cầu đặt tour" — luồng UI điều hướng sang Booking's `CreateBookingRequestPage` (đã implement) là đủ, không cần thêm logic phía Tour Package.
- Tag management UI riêng (tạo/sửa/xoá Tag) — chỉ hỗ trợ gắn/gỡ Tag đã có sẵn (seed thủ công qua DB cho MVP), không xây màn hình CRUD Tag riêng (nhẹ, có thể bổ sung sau nếu cần).
- Kiểm tra "Activity ACTIVE và Destination ACTIVE" khi thêm itinerary item — theo ADR-08 §Consequences, gap này được ghi nhận nhưng việc enforce đầy đủ 2 tầng (`Activity.status` + `Activity.destination.status`) khi lắp ráp itinerary **thuộc phạm vi module này** (xem §Consequences ADR-09 — module cuối cùng trong chuỗi phải tự xử lý gap để lại từ 2 module trước).

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Requirement ID                                                   | Loại                          | Mô tả yêu cầu                                                                             | Thành phần Code                                                                                         | ADR liên quan |
| ---------------------------------------------------------------- | ------------------------------ | --------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- | -------------- |
| UC-OPS-15                                                        | Use Case                       | Tour Operator Staff tạo/sửa/publish/deactivate gói tour                                    | `TourPackageController.POST/GET/PATCH /tour-packages`                                                   | ADR-09         |
| UC-PUB-02                                                        | Use Case                       | Guest xem danh sách gói tour đã publish                                                   | `PublicTourPackageController.GET /public/tour-packages`                                                 | ADR-09         |
| UC-PUB-03                                                        | Use Case                       | Guest tìm/lọc gói tour theo khối lớp, thời lượng, điểm đến, chủ đề (tag), giá | `PublicTourPackageController.GET /public/tour-packages?...`                                             | ADR-09         |
| UC-PUB-04                                                        | Use Case                       | Guest xem chi tiết 1 gói tour đã publish                                                  | `PublicTourPackageController.GET /public/tour-packages/:id`                                             | ADR-09         |
| BR-04                                                            | Business Rule (đã xác minh) | Chỉ package`PUBLISHED` mới hiển thị công khai                                          | `PublicTourPackageController` chỉ query `status=PUBLISHED`                                           | ADR-09         |
| BR-54                                                            | Business Rule (đã xác minh) | Kết quả tìm kiếm/lọc công khai loại trừ`ARCHIVED`/`DEACTIVATED`                   | `TourPackageRepository.searchPublic()`                                                                  | ADR-09         |
| BR-69                                                            | Business Rule (đã xác minh) | Nội dung công khai KHÔNG yêu cầu đăng nhập                                            | `PublicTourPackageController` — `permitAll()` trong `SecurityConfig`, không có `@PreAuthorize` | ADR-09         |
| — (design decision, suy luận tương tự Destination/Activity) | Decision                       | `price`/`capacity`/`duration` — gap field, xem ADR-09 §Context                        | `TourPackage.basePrice/minCapacity/maxCapacity/durationDays`                                            | ADR-09         |

---

## 3. Architecture Decision Records (ADR)

| ADR                                    | Tiêu đề                                                          | Status   |
| -------------------------------------- | ------------------------------------------------------------------- | -------- |
| [ADR-05](../../03-Design/ADR/ADR-05.md) | Dynamic Permission Enforcement cho catalog management (dùng chung) | Proposed |
| [ADR-09](../../03-Design/ADR/ADR-09.md) | Tour Package — Data Model, Public/Staff Split & Publish Lifecycle  | Proposed |

---

## 4. Non-Functional Requirements & SLA

### 4.1. Performance & Availability

| Category     | Requirement                                                                                 | Target SLA   | Measurement                                                                |
| ------------ | ------------------------------------------------------------------------------------------- | ------------ | -------------------------------------------------------------------------- |
| Latency      | `GET /public/tour-packages` (p99) — endpoint traffic cao nhất, Guest chưa đăng nhập | `< 300ms`  | k6 load test                                                               |
| Latency      | `POST /tour-packages`, `PATCH /tour-packages/:id` (p99)                                 | `< 500ms`  | k6 load test                                                               |
| Availability | Public browse uptime                                                                        | `99.9%`    | Cao hơn nội bộ vì ảnh hưởng trực tiếp marketing/booking funnel    |
| Throughput   | Concurrent public requests                                                                  | `50 req/s` | Cao hơn Destination/Activity vì traffic Guest không kiểm soát được |

### 4.2. Data Integrity & Retention

| Category    | Requirement                                                         | Target | Verification                                            | Compliance Basis |
| ----------- | ------------------------------------------------------------------- | ------ | ------------------------------------------------------- | ---------------- |
| Consistency | Public endpoint KHÔNG BAO GIỜ trả package`status != PUBLISHED` | 100%   | Test`TC-SEC-*` — không có cách nào bypass filter | BR-04, BR-54     |
| Soft-delete | Không có endpoint hard-delete                                     | 100%   | Code review                                             | —               |

### 4.3. Security

| Category        | Requirement                                           | Target          | Verification                                                    | Basis |
| --------------- | ----------------------------------------------------- | --------------- | --------------------------------------------------------------- | ----- |
| Access (staff)  | Permission-based, động qua DB                       | Least privilege | Auth Matrix (§16), ADR-05                                      | BR-71 |
| Access (public) | KHÔNG yêu cầu JWT dưới bất kỳ hình thức nào | 100% permitAll  | Test gọi endpoint không kèm`Authorization` header vẫn 200 | BR-69 |

### 4.4. Scalability & Capacity Planning

> Public endpoint là entry point marketing — traffic không kiểm soát được (SEO, chia sẻ mạng xã hội). Khuyến nghị cache tầng CDN/reverse-proxy cho `GET /public/tour-packages*` ở giai đoạn sau MVP (ngoài phạm vi tài liệu này, chỉ ghi nhận khuyến nghị).

---

## 5. Domain Event Catalog

### 5.1. Events Published

| Event Name                   | Trigger                         | Publisher              | Subscriber(s)                                                                                    | Async? |
| ---------------------------- | ------------------------------- | ---------------------- | ------------------------------------------------------------------------------------------------ | ------ |
| `TourPackageCreated`       | Tạo gói tour mới (DRAFT)     | `TourPackageService` | `management/auditlog` (tương lai)                                                            | Yes    |
| `TourPackageUpdated`       | Sửa thông tin gói tour       | `TourPackageService` | `management/auditlog` (tương lai)                                                            | Yes    |
| `TourPackagePublished`     | DRAFT/DEACTIVATED → PUBLISHED  | `TourPackageService` | `management/auditlog`, Notification (tương lai — có thể thông báo School Rep quan tâm) | Yes    |
| `TourPackageStatusChanged` | Mọi chuyển trạng thái khác | `TourPackageService` | `management/auditlog` (tương lai)                                                            | Yes    |

### 5.2. Payload Schema mẫu

```java
public record TourPackagePublishedEvent(
    UUID tourPackageId,
    UUID actorAccountId,
    Instant occurredAt
) {}
```

---

## 10. Bảng mã lỗi (Error Codes)

| Code                              | HTTP Status | Message (EN)                                                       | Trigger Condition                                                                                                                                                             |
| --------------------------------- | ----------- | ------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `PKG_TOURPACKAGE_NOT_FOUND`     | 404         | Tour package not found                                             | `id` không tồn tại (áp dụng cả staff lẫn public — public không trả 403, trả 404 cho package không `PUBLISHED` để tránh lộ thông tin tồn tại, xem §16) |
| `PKG_VALIDATION_FAILED`         | 400         | Validation failed                                                  | Bean Validation lỗi                                                                                                                                                          |
| `PKG_ACCESS_DENIED`             | 403         | Access denied to this resource                                     | Thiếu permission`TOURPACKAGE_*` (chỉ áp dụng phía staff)                                                                                                               |
| `PKG_INVALID_STATUS_TRANSITION` | 409         | Invalid tour package status transition                             | Transition không có trong bảng state machine (ADR-09)                                                                                                                      |
| `PKG_ACTIVITY_NOT_FOUND`        | 404         | Referenced activity not found                                      | `activityId` (itinerary item) không tồn tại                                                                                                                              |
| `PKG_ACTIVITY_NOT_USABLE`       | 409         | Activity is not usable (inactive activity or inactive destination) | `activity.status != ACTIVE` HOẶC `activity.destination.status != ACTIVE` khi thêm itinerary item — hiện thực hoá gap 2 tầng từ ADR-08 §Consequences              |
| `PKG_TAG_NOT_FOUND`             | 404         | Referenced tag not found                                           | `tagId` không tồn tại                                                                                                                                                    |

---

## 16. Bảng tổng hợp phân quyền (Authorization Matrix)

> ⭐ Theo ADR-05 (phía staff) + ADR-09 (phía public, permitAll hoàn toàn).

| Endpoint                                                                                                                                              | `GUEST` (không đăng nhập) | `SCHOOL_REPRESENTATIVE` | `TOUR_OPERATOR_STAFF` (default) | `ADMIN` (default) |
| ----------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------- | ------------------------- | --------------------------------- | ------------------- |
| `GET /public/tour-packages`, `/public/tour-packages/:id`                                                                                          | ✅ (permitAll, BR-69)           | ✅ (permitAll, BR-69)     | ✅                                | ✅                  |
| `GET /tour-packages`, `/tour-packages/:id` (nội bộ, `TOURPACKAGE_VIEW`)                                                                       | ❌                              | ❌                        | ✅                                | ✅                  |
| `POST /tour-packages`, `PATCH /tour-packages/:id`, `/publish`\|`/deactivate`\|`/archive`, itinerary/tag management (`TOURPACKAGE_MANAGE`) | ❌                              | ❌                        | ✅                                | ✅                  |

**Chú thích:** ✅ = Được phép · ❌ = Bị từ chối · Endpoint `/public/*` **không có khái niệm permission** — permitAll tuyệt đối theo BR-69, không phải "role GUEST được cấp quyền" (khác hẳn cơ chế `hasAuthority` của 2 module trước).

---

## 17. AI Prompt Constraints (CASE 2.0)

### 17.1 Constraint Summary Table

| #  | Constraint                                                                                                                                                       | Source                        | Last Verified |
| -- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------- | ------------- |
| C1 | Entity`TourPackage` theo ERD + 4 field gap (durationDays/minCapacity/maxCapacity/basePrice, Confidence Trung bình) — KHÔNG lưu field `destination` đơn | ADR-09                        | 2026-07-02    |
| C2 | 2 nhóm endpoint tách biệt: nội bộ`hasAuthority('TOURPACKAGE_*')` vs public `permitAll()` tuyệt đối                                                   | ADR-09, BR-69                 | 2026-07-02    |
| C3 | Public endpoint CHỈ trả`status=PUBLISHED`, loại `ARCHIVED`/`DEACTIVATED`                                                                                | BR-04, BR-54                  | 2026-07-02    |
| C4 | Status 4 giá trị DRAFT/PUBLISHED/ARCHIVED/DEACTIVATED, ARCHIVED terminal                                                                                       | ADR-09                        | 2026-07-02    |
| C5 | Thêm itinerary item PHẢI validate`Activity.status==ACTIVE` VÀ `Activity.destination.status==ACTIVE` (`PKG_ACTIVITY_NOT_USABLE`)                         | ADR-08 §Consequences, ADR-09 | 2026-07-02    |

### 17.2 Constraint Injection Block

```
[CONSTRAINT BLOCK — Module: TourPackage]
Theo KTBMS-TOURPACKAGE-EDS-000/001 và ADR-05/09:

1. Entity TourPackage PHẢI đúng field ERD + 4 field gap (đánh dấu Confidence Trung bình trong code comment) — KHÔNG lưu "destination" đơn, PHẢI derive từ itinerary.
2. PHẢI tách PublicTourPackageController (permitAll, KHÔNG @PreAuthorize) khỏi TourPackageController (hasAuthority('TOURPACKAGE_VIEW'|'TOURPACKAGE_MANAGE')) — KHÔNG dùng chung 1 controller.
3. PublicTourPackageController CHỈ query status=PUBLISHED, loại trừ ARCHIVED/DEACTIVATED ở tầng repository (KHÔNG filter ở tầng controller/DTO — tránh leak dữ liệu nếu code sau này quên filter).
4. Thêm/sửa TourPackageItineraryItem PHẢI validate Activity.status==ACTIVE VÀ Activity.destination.status==ACTIVE, trả PKG_ACTIVITY_NOT_USABLE nếu vi phạm.
5. Status transition CHỈ đi qua bảng state machine ADR-09 (DRAFT/PUBLISHED/ARCHIVED/DEACTIVATED) — KHÔNG if/else rải rác.

[CONTEXT BLOCK]
- Bounded Context: Tour Catalog Management (ADR-06/08/09)
- Existing interfaces: KTBMS-TOURPACKAGE-EDS-001 §8
- API contract: KTBMS-TOURPACKAGE-EDS-001 §9
- Auth matrix: KTBMS-TOURPACKAGE-EDS-000 §16

[TASK BLOCK]
Implement {feature/method} thỏa mãn constraints trên. Tests phải cover KTBMS-TOURPACKAGE-TDD-001 (Backend), TDD-002 (Frontend Management) hoặc TDD-003 (Frontend Public).
```

### 17.3 Constraint Quality Checklist

- [X] Mỗi constraint traceable về ADR/BR cụ thể
- [X] Constraint C2/C3 đặc biệt quan trọng — phân tách public/nội bộ là rủi ro bảo mật lớn nhất module này
- [ ] `Last Verified` cần cập nhật lại sau mỗi 2 sprint

---

## PHỤ LỤC

### A. Glossary

| Thuật ngữ    | Định nghĩa                                                                                                        |
| -------------- | -------------------------------------------------------------------------------------------------------------------- |
| Tour Package   | Gói tour trọn gói tái sử dụng, lắp ráp từ nhiều Activity — entity`TourPackage`, table `tour_packages` |
| Itinerary Item | 1 mục trong lịch trình gói tour, tham chiếu 1 Activity + thời điểm — entity`TourPackageItineraryItem`     |
| Tag            | Nhãn chủ đề gắn cho gói tour, dùng để filter (`UC-PUB-03`)                                                |
| PKG            | Prefix mã lỗi module Tour Package                                                                                  |

### B. Tài liệu tham chiếu

| Document                                      | Path                                                                                                                            |
| --------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| ERD gốc (nguồn ưu tiên#1)                 | `02-Requirement/erd_v0.drawio.html` (box `tour_packages`, `tour_package_itinerary_item`, `tags`, `tour_package_tags`) |
| UI prototype staff                            | `03-Design/ui_prototype/src/routes/tour-operator/pages/TourPackageManagement.tsx`                                             |
| UI prototype public (Gap BR-69 — xem ADR-09) | `03-Design/ui_prototype/src/routes/school-rep/pages/BrowseTourPackages.tsx`, `TourPackageDetail.tsx`                        |
| Business rules (đã tự xác minh)           | `02-Requirement/business_rule.md` (BR-04, BR-54, BR-69)                                                                       |
| Tiền lệ tài liệu tương tự              | `04-Implement/destination/`, `04-Implement/activity/`                                                                       |

---

*EDS Overview v1.0 — Tour Package Management — tạo ngày 2026-07-02. Chờ review/approval trước khi implement.*
