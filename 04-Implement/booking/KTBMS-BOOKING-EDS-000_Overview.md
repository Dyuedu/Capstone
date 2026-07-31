# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0 — Booking Feature (MF02)

# Overview — Module chung, Traceability, ADR, NFR, Error Codes, Authorization Matrix

| Field                    | Value                                                                                                                                                                                              |
| ------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Document ID**    | `KTBMS-BOOKING-EDS-000`                                                                                                                                                                          |
| **Version**        | `2.0`                                                                                                                                                                                            |
| **Date**           | `2026-07-29`                                                                                                                                                                                     |
| **Status**         | Approved — reconciled to code (`feature/tourprep_management`)                                                                                                                                   |
| **Document Owner** | `[Sales & Booking Domain Lead — TBD]`                                                                                                                                                           |
| **Author**         | `Claude (AI-assisted) — theo yêu cầu tổng hợp tài liệu từ 00-Policy/PHASE-2/3/4`                                                                                                         |
| **Reviewed by**    | GiapPQ                                                                                                                                                                                             |
| **DPO Sign-off**   | `N/A` — dữ liệu booking không thuộc phân loại Sensitive-PII                                                                                                                               |
| **Approved by**    | GiapPQ                                                                                                                                                                                             |
| **Last Review**    | `2026-07-02`                                                                                                                                                                                     |
| **Based on EDS**   | `v2.0` (`00-Policy/PHASE-3_EDS.md`)                                                                                                                                                            |
| **Supersedes**     | `KTBMS-BOOKING-IMP-001_Booking_Workflow.md` v1.1 — **đã xoá**, mô hình `TourRequest`+`Booking` 5-trạng thái không khớp ERD/business_rule.md, xem ADR-02/03/04 §1 Bối cảnh |

---

## CHANGELOG

| Ngày      | Người thực hiện  | Nội dung thay đổi                                                                                                                                                                                                                                                                              |
| ---------- | -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 2026-07-02 | Claude (AI-assisted) | Tạo bộ tài liệu Booking mới, thay thế hoàn toàn`KTBMS-BOOKING-IMP-001`/`TDD-001` sau khi phát hiện mô hình dữ liệu không khớp ERD. Xem ADR-02/03/04. |
| 2026-07-29 | Claude (AI-assisted) | **Đồng bộ với code base thực tế (code = nguồn sự thật).** Xem banner "HIỆN TRẠNG" ngay dưới. |

---

> ## ⚠ HIỆN TRẠNG CODE (2026-07-29) — đọc trước khi dùng bộ tài liệu này
>
> Code đã dịch chuyển đáng kể so với thiết kế v1.0 (2026-07-02). Những khác biệt LỚN (đã sửa trong EDS-000/001; các mục cũ còn sót là lịch sử):
>
> 1. **Vòng đời hợp đồng đã đổi hẳn sang mô hình `booking-alternative` (ADR-ALT-02): DUYỆT NỘI DUNG TRƯỚC KHI KÝ.** `ContractStatus` = `DRAFT → PENDING_REVIEW → APPROVED_FOR_SIGNING → SIGNED` (+`REJECTED`); `SUBMITTED`/`APPROVED` cũ **@Deprecated** (V21 map dữ liệu cũ). Endpoint: `submit-review`, `approve`/`reject` (TM duyệt nội dung), `signed-file` (đính scan), `finalize` (hoàn tất → confirm booking), `clauses` (sửa câu chữ), `export` (xuất .doc). **KHÔNG còn** `/contracts/:id/submit`. → Thư mục `booking-alternative/` nay là hiện thực CHÍNH, không phải "phương án thay thế".
> 2. **`BookingStatus`** = `DRAFT, PENDING, IN_CONSULTATION, PROPOSAL_SENT, ACCEPTED, CONFIRMED, ONGOING, CANCELLED, COMPLETED` (9). **KHÔNG có** `CONTRACT_UPLOADED`/`CONTRACT_APPROVED`. `ONGOING`/`COMPLETED` do module Operation Plan set (SYSTEM). ⚠️ **`ONGOING`/`COMPLETED` là mirror một chiều CHƯA đầy đủ (không sync Op Plan CANCEL → booking stale)** — xem 💡 ĐỀ XUẤT trong `EDS-001 §Đối chiếu code` (khuyến nghị Booking terminal ở CONFIRMED).
> 3. **Xác nhận tour (CONFIRMED) do SALES_STAFF thực hiện qua `PATCH /contracts/:id/finalize`** (không phải TM qua `/bookings/:id/confirm` — endpoint đó KHÔNG tồn tại).
> 4. **Phân quyền là PERMISSION-based** (`@PreAuthorize hasAuthority(...)`): `BOOKING_MANAGE`, `TOUR_REQUEST_CREATE`, `CONTRACT_MANAGE`, `CONTRACT_APPROVE`, `CONTRACT_VIEW` + `hasRole('SCHOOL_REPRESENTATIVE')` cho accept/reject. Ghi chú cũ "không seed permission, chỉ dùng hasRole" đã LỖI THỜI.
> 5. **Lịch sử transition ghi vào `AuditLog` chung** (`domain=BOOKING, action=STATUS_CHANGE`), KHÔNG phải bảng `booking_status_history`. `/bookings/:id/history` đọc từ AuditLog. Entity `BookingStatusHistory` là legacy.
> 6. **`ddl-auto: none`** (SQL tay `database/sql-reference/V*`), KHÔNG phải `update`. Contract có cột jsonb (`clauses`, `variables`) → bắt buộc SQL tay.
> 7. **Endpoint mới:** `PATCH /bookings/:id/decline` (từ chối + reassign), `PATCH /bookings/:id/record-rejection` (sale ghi nhận hộ trường từ chối — kênh offline), `GET /bookings/:id/proposal-template`, `GET /booking-versions/:id/contract`, `GET /contracts/:id/export`. **`GET /bookings/performance` CHƯA implement** (backlog).
> 8. **Contract nay dựa trên template + clause snapshot** (`contract_templates`/`contract_template_clauses`, cột `clauses`/`variables`/`template_version` jsonb) để render + diff (ADR-ALT-03).

---

## Cấu trúc bộ tài liệu Booking

Bộ tài liệu này được chia thành các file theo quy ước: **file `-000` chứa các mục dùng chung**, các file con chứa đặc tả riêng cho backend/frontend.

| File                                                                   | Nội dung                                                                                                                                             |
| ---------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| `03-Design/ADR/ADR-02.md`                                            | Mô hình dữ liệu Booking + BookingVersion (versioned proposal)                                                                                     |
| `03-Design/ADR/ADR-03.md`                                            | Booking Status State Machine (8 trạng thái BR-117 + CANCELLED + COMPLETED)                                                                          |
| `03-Design/ADR/ADR-04.md`                                            | Contract Approval Workflow (Tour Manager gate)                                                                                                        |
| `04-implement/booking/KTBMS-BOOKING-EDS-000_Overview.md`             | **(File này)** Module overview, traceability, ADR summary, NFR, Domain Event Catalog, Error Codes, Authorization Matrix, AI Prompt Constraints |
| `04-implement/booking/KTBMS-BOOKING-EDS-001_Backend.md`              | Static/Dynamic modeling (JPA entity, sequence diagram, state machine), Interface Spec, API Spec, implementation steps, rollback runbook               |
| `04-implement/booking/KTBMS-BOOKING-EDS-002_Frontend_Sales.md`       | UI spec cho vai trò Sales Staff (`ventourkid-web` `features/booking`, route `/sales/bookings/*`)                                               |
| `04-implement/booking/KTBMS-BOOKING-EDS-003_Frontend_SchoolRep.md`   | UI spec cho vai trò School Representative (route`/school-rep/bookings/*`, `/school-rep/tours/:id/book`)                                          |
| `04-implement/booking/KTBMS-BOOKING-EDS-004_Frontend_TourManager.md` | UI spec cho vai trò Tour Manager (route`/tour-manager/contracts/*`)                                                                                |
| `04-implement/booking/KTBMS-BOOKING-TDD-000_Overview.md`             | Test Design Spec chung, Logic Issues Resolved, Entry/Exit Criteria                                                                                    |
| `04-implement/booking/KTBMS-BOOKING-TDD-001_Backend.md`              | Unit/Security/Integration test cases — Backend                                                                                                       |
| `04-implement/booking/KTBMS-BOOKING-TDD-002/003/004_Frontend_*.md`   | Component/Integration/E2E test cases theo từng role                                                                                                  |

---

## 1. Tổng quan Module

> Module **Booking** (Sales, Booking & Contract Management — MF02) quản lý toàn bộ vòng đời thương mại: từ khi School Representative (hoặc Sales Staff thay mặt) gửi Booking Request, Sales Staff tư vấn và gửi proposal, School Rep chấp nhận, đến khi Tour Manager duyệt hợp đồng và xác nhận Tour Instance chính thức. Bao gồm cả bước ghi nhận hoá đơn/thanh toán (Invoice & Payment) vì thuộc cùng bounded context "Sales & Booking" theo ADR-01.

| Field                           | Value                                                                                                                                                                                                                                                                                                                                                                                              |
| ------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Module Name**           | `Booking (Sales, Booking & Contract Management — MF02)`                                                                                                                                                                                                                                                                                                                                         |
| **Internal Prefix**       | `BKG` (dùng cho error code, package `com.ventourkids.features.booking`)                                                                                                                                                                                                                                                                                                                       |
| **Bounded Context**       | `Sales & Booking` (theo ADR-01 §4)                                                                                                                                                                                                                                                                                                                                                              |
| **Data Classification**   | `Confidential` / `Internal` — thông tin trường học, giá cả, hợp đồng. KHÔNG phải Sensitive-PII (không có dữ liệu học sinh trực tiếp trong scope này — roster học sinh thuộc module riêng, xem §Phạm vi bên dưới)                                                                                                                                                  |
| **Compliance Scope**      | `N/A` (không áp dụng GDPR/PDPA trực tiếp — dữ liệu B2B trường học)                                                                                                                                                                                                                                                                                                                    |
| **Backend Stack**         | Spring Boot 3, Java 17, Spring Data JPA (`ddl-auto: none` — `application.yml:30`; schema đổi bằng **SQL tay** `database/sql-reference/V*.sql` + RESTART BE, không Flyway). Contract dùng cột jsonb (`clauses`/`variables`) nên bắt buộc SQL tay.                                                                                                                                                          |
| **Frontend Stack**        | React 19.2.6, MUI v9.1.1, Zustand v5 (state), react-hook-form v7 + zod v4 (form), react-router-dom v7, Vite v8, plain JS/JSX (KHÔNG phải TypeScript trong`ventourkid-web` — chỉ `ui_prototype` dùng TSX)                                                                                                                                                                                  |
| **Upstream Dependencies** | `Identity (IAM)` — xác thực + role (SchoolRepresentativeProfile, SalesStaffProfile, TourManagerProfile), `Tour Package Management` (`tour_packages`, `activity_templates`, `destinations` — bảng đã có trong ERD nhưng module CRUD riêng, ngoài phạm vi tài liệu này)                                                                                                     |
| **Downstream Consumers**  | `Operation Planning` (bắt đầu khi `Booking.status = CONFIRMED`, theo BR-30), `Notification Service`                                                                                                                                                                                                                                                                                       |
| **Schema Management**     | Hibernate`ddl-auto: none` — SQL tay `database/sql-reference/V*.sql` (idempotent) + RESTART BE. Booking đã qua nhiều migration (V17 base, V18/V19 dọn cột cũ, V21 map ContractStatus legacy, V34 booking_version_vehicles, + service-line-items/itinerary-align/template-clauses…). Mô hình `TourRequest` cũ đã bị bác bỏ hoàn toàn. |

### Phạm vi (Scope) — đã xác nhận với stakeholder

**Trong phạm vi (In-scope):**

- Tạo & xem Booking Request (`UC-SCH-01`, `UC-SCH-02`, `UC-SAL-01`, `UC-SAL-02`, `UC-SAL-03`)
- Tư vấn, tạo & duyệt Proposal/báo giá (`UC-SAL-04`, `UC-SCH-04`)
- Upload & phê duyệt Contract (`UC-SAL-05`, `UC-SAL-06`, `UC-TM-07`)
- Theo dõi hiệu suất bán hàng (`UC-SAL-07`)
- Invoice & Payment sơ bộ (`UC-PAY-01~04`) — mức đặc tả **preliminary**, xem ghi chú độ tin cậy trong EDS-001 §5.2

**Ngoài phạm vi (Out-of-scope — chỉ nêu như điểm tích hợp, có tài liệu riêng):**

- `UC-SCH-03` Upload Student Roster (MF03 — module Student/Roster riêng, dù `workflow_booking.md` Phase 2 có nhắc tới như một touchpoint tư vấn)
- `UC-SCH-05` Request Teacher Accounts (MF03)
- `UC-SCH-06` Review Operation Plan (MF04/MF05)
- `UC-SCH-07` Confirm Final Student Count, `UC-SCH-08` Submit Tour Feedback (phụ thuộc Operation Plan / tour COMPLETED — MF05)
- `UC-TM-01~06,08` (toàn bộ Tour Manager operations governance khác ngoài `UC-TM-07`)

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Requirement ID | Loại         | Mô tả yêu cầu                                                         | Thành phần Code                                                                                                   | ADR liên quan |
| -------------- | ------------- | ------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- | -------------- |
| UC-SCH-01      | Use Case      | School Rep tạo Booking Request                                           | `BookingController.POST /bookings`                                                                                | ADR-02         |
| UC-SCH-02      | Use Case      | School Rep xem trạng thái booking/proposal                              | `BookingController.GET /bookings/:id`, `BookingStatusHistory`                                                   | ADR-03         |
| UC-SCH-04      | Use Case      | School Rep chấp nhận/từ chối proposal                                 | `BookingVersionController.PATCH /booking-versions/:id/accept`                                                     | `/reject`    |
| UC-SAL-01      | Use Case      | Sales Staff tạo Booking Request thay mặt trường                       | `BookingController.POST /bookings`                                                                                | ADR-02         |
| UC-SAL-02      | Use Case      | Sales Staff xem hàng đợi booking (đã claim bởi mình + PENDING chưa ai claim) | `BookingController.GET /bookings` → `BookingRepository.findBySalesStaffProfileIdOrUnclaimed`              | —             |
| UC-SAL-03      | Use Case      | Sales Staff cập nhật Booking Request (claim → IN_CONSULTATION)         | `BookingController.PATCH /bookings/:id/claim`                                                                     | ADR-03         |
| UC-SAL-04      | Use Case      | Sales Staff tạo Proposal/báo giá                                       | `BookingVersionController.POST /bookings/:id/versions`                                                            | ADR-02, ADR-03 |
| UC-SAL-05      | Use Case      | Sales tạo Contract DRAFT (template + clause) rồi đính scan đã ký       | `ContractController.POST /booking-versions/:id/contracts`, `PATCH /contracts/:id/signed-file`                     | ADR-ALT-02     |
| UC-SAL-06      | Use Case      | Sales gửi TM duyệt NỘI DUNG trước khi ký; hoàn tất → confirm booking | `ContractController.PATCH /contracts/:id/submit-review`, `/finalize`                                              | ADR-ALT-02     |
| UC-SAL-07      | Use Case      | Sales theo dõi hiệu suất bán hàng                                      | *(chưa implement — backlog)*                                                                                       | —             |
| UC-TM-07       | Use Case      | Tour Manager duyệt/từ chối NỘI DUNG hợp đồng (trước ký)             | `ContractController.PATCH /contracts/:id/approve`\|`/reject` (`CONTRACT_APPROVE`). *Confirm Tour Instance do Sales `finalize`, không phải TM `/confirm`* | ADR-ALT-02, ADR-03 |
| UC-PAY-01~04   | Use Case      | Invoice/Payment sau CONFIRMED (preliminary)                               | `TransactionController` (xem EDS-001 §5.2)                                                                       | —             |
| BR-02          | Business Rule | Chỉ actor đã xác thực (SchoolRep/SalesStaff) tạo Booking            | `BookingServiceImpl.create()`                                                                                     | —             |
| BR-08          | Business Rule | Proposal chỉ tạo khi Booking PENDING/IN_CONSULTATION                    | `BookingStateMachine`                                                                                             | ADR-03         |
| BR-09          | Business Rule | Proposal phải đủ trường bắt buộc (giá, cọc, hạn, điều khoản) | `BookingVersionServiceImpl.createProposal()` DTO validation                                                       | ADR-02         |
| BR-10          | Business Rule | Tối đa 1 proposal active per Booking                                    | `BookingVersionServiceImpl` (partial unique + service check)                                                      | ADR-02         |
| BR-11          | Business Rule | Contract phải upload trước khi submit duyệt                           | `ContractServiceImpl.submit()`                                                                                    | ADR-04         |
| BR-12          | Business Rule | Chỉ Tour Manager duyệt hợp đồng                                      | Authorization Matrix (§16) +`ContractServiceImpl.approve()/reject()`                                             | ADR-04         |
| BR-13          | Business Rule | TM confirm Tour Instance sau khi proposal accepted + contract approved    | `BookingServiceImpl.confirm()`                                                                                    | ADR-03, ADR-04 |
| BR-49          | Business Rule | Sales Staff chỉ xem/sửa booking được assign                          | `BookingServiceImpl` ownership check mọi query (`findAll` scope thêm booking `salesStaffProfileId IS NULL` — hàng đợi tự nhận, xem ghi chú cuối §2) | —             |
| BR-110         | Business Rule | Proposal void khi reject/hết hạn                                        | `BookingVersionServiceImpl.reject()`, scheduled job `expireProposals()`                                         | ADR-03         |
| BR-112         | Business Rule | Proposal đã accepted là bất biến                                     | `BookingVersionServiceImpl` chặn update khi status=ACCEPTED                                                      | ADR-02         |
| BR-117         | Business Rule | Booking status chuyển tuần tự, không nhảy cóc                       | `BookingStateMachine`                                                                                             | ADR-03         |
| BR-118         | Business Rule | Lưu full lịch sử transition                                            | `BookingStatusHistory`                                                                                            | ADR-03         |
| BR-61          | Business Rule | File upload (hợp đồng) lưu external storage                           | `ContractServiceImpl` (Cloudinary/S3 client)                                                                      | ADR-04         |

> **Ghi chú BR-49 / hàng đợi Sales Staff (bổ sung sau khi implement, 2026-07-02):** Không có bất kỳ quy tắc gán/routing tự động nào (round-robin, theo khu vực trường, theo tải công việc...). Khi School Rep tạo Booking, `salesStaffProfileId = null`. `BookingServiceImpl.findAll()` cho role `SALES_STAFF` trả về hợp nhất của (a) booking đã được chính actor đó claim VÀ (b) mọi booking `PENDING` chưa ai claim (`salesStaffProfileId IS NULL`) — dùng `BookingRepository.findBySalesStaffProfileIdOrUnclaimed()`. "Được assign" trong BR-49 do đó bao gồm cả diện "chưa ai claim, đang chờ được claim" — nếu không, không Sales Staff nào có thể nhìn thấy booking mới để claim (bug đã phát hiện và fix, xem `BookingServiceImplTest.findAll_withSalesStaff_shouldQueryClaimedByMeOrUnclaimed`). Việc `claim()` (`PATCH /bookings/:id/claim`) là first-come-first-served, không có cơ chế "portfolio" định trước. Đây là điểm cần xác nhận thêm với Product/BA nếu muốn có quy tắc gán thật (round-robin, cân tải...).

---

## 3. Architecture Decision Records (ADR)

Toàn bộ ADR liên quan đến module Booking được lưu tại `03-Design/ADR/` theo policy chung của dự án (không nhúng trực tiếp vào EDS như template gốc đề xuất, để tránh trùng lặp — xem `03-Design/ADR/ADR-01.md` cho tiền lệ đã có trong dự án):

| ADR                                    | Tiêu đề                                                        | Status   |
| -------------------------------------- | ----------------------------------------------------------------- | -------- |
| [ADR-02](../../03-Design/ADR/ADR-02.md) | Mô hình dữ liệu Booking + BookingVersion (versioned proposal) | Accepted |
| [ADR-03](../../03-Design/ADR/ADR-03.md) | Booking Status State Machine (BR-117)                             | Accepted |
| [ADR-04](../../03-Design/ADR/ADR-04.md) | Contract Approval Workflow (Tour Manager gate)                    | Accepted |

---

## 4. Non-Functional Requirements & SLA

### 4.1. Performance & Availability

| Category     | Requirement                                                       | Target SLA   | Measurement                                                 |
| ------------ | ----------------------------------------------------------------- | ------------ | ----------------------------------------------------------- |
| Latency      | `GET /bookings`, `GET /bookings/:id` (p99)                    | `< 300ms`  | k6 load test                                                |
| Latency      | `POST /bookings`, `POST /bookings/:id/versions` (p99)         | `< 500ms`  | k6 load test                                                |
| Latency      | `POST /booking-versions/:id/contracts` (file upload, tới 10MB) | `< 3s`     | k6 load test                                                |
| Availability | Booking service uptime                                            | `99.5%`    | Uptime monitor (quy mô capstone, không SLA doanh nghiệp) |
| Throughput   | Concurrent booking submissions                                    | `20 req/s` | Load test                                                   |

### 4.2. Data Integrity & Retention

| Category     | Requirement                                                          | Target  | Verification                                       | Compliance Basis |
| ------------ | -------------------------------------------------------------------- | ------- | -------------------------------------------------- | ---------------- |
| Durability   | Zero record loss (`bookings`, `booking_versions`, `contracts`) | RPO = 0 | Transaction log                                    | —               |
| Consistency  | `BookingVersion` tối đa 1 active per Booking                     | 100%    | Reconciliation query định kỳ                    | BR-10            |
| Audit        | `BookingStatusHistory` ghi đủ mọi transition                    | 100%    | So khớp count(transition) = count(history record) | BR-118           |
| Immutability | `BookingVersion.status=ACCEPTED` không bị UPDATE                 | 100%    | Review code, test`TC-*-ImmutableAccepted`        | BR-112           |

### 4.3. Security

| Category    | Requirement                                       | Target                                                    | Verification                                                       | Basis |
| ----------- | ------------------------------------------------- | --------------------------------------------------------- | ------------------------------------------------------------------ | ----- |
| Access      | Permission-based per endpoint                     | Least privilege                                           | Auth Matrix (§16)                                                 | —    |
| File upload | Contract file validation                          | PDF only, max 10MB (theo`UploadContract.tsx` prototype) | Server-side MIME + size check                                      | BR-61 |
| Storage     | File hợp đồng lưu external (Cloudinary/S3)    | 100%                                                      | Code review — không có`@Lob byte[]` trong `Contract` entity | BR-61 |
| Ownership   | Sales Staff chỉ thao tác booking được assign HOẶC chưa ai claim (hàng đợi, xem ghi chú BR-49 §2) | 100%                                                      | Test`TC-SEC-*-Ownership`                                         | BR-49 |

### 4.4. Scalability

> Dự kiến tải: ~200 trường học đối tác, 1–3 booking request/trường/năm → ~400–600 booking request/năm. Quy mô nhỏ, không cần horizontal scaling hoặc caching layer riêng cho MVP.

---

## 5. Domain Event Catalog

### 5.1. Events Published

| Event Name            | Trigger                                        | Publisher                 | Subscriber(s)                                                | Async? |
| --------------------- | ---------------------------------------------- | ------------------------- | ------------------------------------------------------------ | ------ |
| `BookingCreated`    | School Rep/Sales tạo booking                  | `BookingService`        | `NotificationService`                                      | Yes    |
| `BookingClaimed`    | Sales Staff nhận xử lý (→ IN_CONSULTATION) | `BookingService`        | `NotificationService`                                      | Yes    |
| `ProposalSent`      | Sales Staff tạo BookingVersion mới           | `BookingVersionService` | `NotificationService`                                      | Yes    |
| `ProposalAccepted`  | School Rep chấp nhận proposal                | `BookingVersionService` | `NotificationService`                                      | Yes    |
| `ProposalVoided`    | School Rep từ chối HOẶC proposal hết hạn  | `BookingVersionService` | `NotificationService`                                      | Yes    |
| `ContractUploaded`  | Sales Staff upload file hợp đồng            | `ContractService`       | `NotificationService`                                      | Yes    |
| `ContractSubmitted` | Sales Staff submit để duyệt                 | `ContractService`       | `NotificationService` (→ Tour Manager)                    | Yes    |
| `ContractApproved`  | Tour Manager duyệt hợp đồng                | `ContractService`       | `NotificationService`                                      | Yes    |
| `ContractRejected`  | Tour Manager từ chối hợp đồng             | `ContractService`       | `NotificationService`                                      | Yes    |
| `BookingConfirmed`  | Tour Manager xác nhận Tour Instance          | `BookingService`        | `NotificationService`, `Operation Planning` (downstream) | Yes    |
| `BookingCancelled`  | Actor huỷ booking                             | `BookingService`        | `NotificationService`                                      | Yes    |

> **Ghi chú hiện trạng (2026-07-29):** bảng event trên là ý định thiết kế. Thực tế: mọi transition ghi 1 dòng `AuditLog` (`domain=BOOKING, action=STATUS_CHANGE, from/to/reason`) trong `BookingStateMachineImpl` cùng transaction (BR-118) — `/bookings/:id/history` đọc từ đây. Notification qua Spring event/SSE tuỳ module notification; tên event cụ thể (record) không cố định như bảng. `ContractSubmitted`→ nay là "submit-review" (duyệt nội dung trước ký); `BookingConfirmed` phát khi Sales `finalize` hợp đồng SIGNED.

### 5.2. Payload Schema mẫu

```java
public record BookingConfirmedEvent(
    UUID bookingId,
    UUID bookingVersionId,
    UUID schoolRepresentativeProfileId,
    UUID confirmedByTourManagerProfileId,
    Instant occurredAt
) {}
```

---

## 10. Bảng mã lỗi (Error Codes)

> Prefix `BKG_` cho toàn bộ module Booking. Format `SCREAMING_SNAKE_CASE`, khớp convention codebase hiện tại (`AUTH_INVALID_TOKEN`, `INTERNAL_ERROR`) — xác nhận qua `GlobalExceptionHandler.java` và `ErrorResponse` record (`{success, code, message, status, timestamp}`).

| Code                                | HTTP Status | Message (EN)                                               | Trigger Condition                                                 |
| ----------------------------------- | ----------- | ---------------------------------------------------------- | ----------------------------------------------------------------- |
| `BKG_BOOKING_NOT_FOUND`           | 404         | Booking not found                                          | `bookingId` không tồn tại                                    |
| `BKG_VERSION_NOT_FOUND`           | 404         | Booking version not found                                  | `bookingVersionId` không tồn tại                             |
| `BKG_CONTRACT_NOT_FOUND`          | 404         | Contract not found                                         | `contractId` không tồn tại                                   |
| `BKG_ACCESS_DENIED`               | 403         | Access denied to this resource                             | Sai role hoặc không phải owner (BR-49)                         |
| `BKG_INVALID_STATUS_TRANSITION`   | 409         | Invalid booking status transition                          | Transition không có trong bảng`BookingStateMachine` (ADR-03) |
| `BKG_PROPOSAL_ALREADY_ACTIVE`     | 409         | An active proposal already exists for this booking         | Vi phạm BR-10                                                    |
| `BKG_PROPOSAL_NOT_MUTABLE`        | 409         | Accepted proposal cannot be modified                       | Vi phạm BR-112                                                   |
| `BKG_PROPOSAL_MISSING_FIELDS`     | 400         | Proposal is missing required fields                        | Vi phạm BR-09                                                    |
| `BKG_CONTRACT_ALREADY_ACTIVE`     | 409         | An active contract already exists for this booking version | Đã có contract chưa REJECTED cho version này              |
| `BKG_CONTRACT_INVALID_FILE_TYPE`  | 400         | Only PDF files up to 10MB are accepted                     | Sai định dạng/kích thước file scan                        |
| `BKG_PROFILE_NOT_FOUND`           | 409         | No matching profile found for this account's role          | Account đổi role thủ công không có profile — `BookingActorResolver` chặn sớm tránh NPE |
| `BKG_TEMPLATE_NOT_FOUND` / `BKG_TEMPLATE_NOT_ACTIVE` | 404/409 | Contract template not found / not active | `contractTemplateId` không tồn tại / template INACTIVE |

**Vòng đời hợp đồng mới (ADR-ALT-02) — thay các mã cũ `BKG_CONTRACT_MISSING_FILE`/`BKG_CONTRACT_NOT_APPROVED`/`BKG_STATUS_HISTORY_WRITE_FAILED` (đã bỏ):**

| Code | HTTP | Trigger |
| ---- | ---- | ------- |
| `BKG_CONTRACT_NOT_DRAFT`               | 409 | thao tác chỉ cho DRAFT (đính scan/sửa clause) khi contract không còn DRAFT |
| `BKG_CONTRACT_NOT_PENDING_REVIEW`      | 409 | approve/reject khi contract không ở PENDING_REVIEW |
| `BKG_CONTRACT_NOT_APPROVED_FOR_SIGNING`| 409 | đính scan/finalize khi chưa APPROVED_FOR_SIGNING |
| `BKG_CONTRACT_NOT_SIGNED`              | 409 | finalize khi chưa SIGNED |
| `BKG_CONTRACT_CLAUSE_MISMATCH` / `BKG_CONTRACT_CLAUSE_NOT_EDITABLE` | 409 | sửa clause: lệch snapshot / clause `editable=false` |
| `BKG_PLACEHOLDER_UNKNOWN`              | 400 | render contract gặp `{{placeholder}}` không nhận |

**Booking / proposal / channel bổ sung:**

| Code | HTTP | Trigger |
| ---- | ---- | ------- |
| `BKG_CHANNEL_INVALID` / `BKG_CONTACT_REQUIRED` | 400 | channel ONLINE/OFFLINE không hợp lệ / thiếu liên hệ (offline) |
| `BKG_REASON_REQUIRED` / `BKG_NO_OTHER_SALES`   | 400/409 | decline/cancel thiếu lý do / không còn sale khác để reassign |
| `BKG_PACKAGE_CAPACITY_MISMATCH`                | 409 | sĩ số vượt sức chứa gói tour |

> Lỗi mượn từ Tour Package khi tạo proposal có activity: `PKG_ACTIVITY_NOT_FOUND`/`PKG_ACTIVITY_NOT_USABLE`/`PKG_ITINERARY_INCOMPLETE`/`PKG_TOURPACKAGE_NOT_FOUND`.

---

## 16. Bảng tổng hợp phân quyền (Authorization Matrix)

> **Cơ chế thực tế:** `@PreAuthorize("hasAuthority('<PERMISSION>')")` cấp method (permission-based, `@EnableMethodSecurity`), + `hasRole('SCHOOL_REPRESENTATIVE')` cho accept/reject. Scope sở hữu (BR-49) enforce trong service. Permission gán qua Role & Permission (admin seed).

| Endpoint                                            | Permission (hasAuthority)          | Ai (role thường có permission)              |
| --------------------------------------------------- | ----------------------------------- | -------------------------------------------- |
| `POST /bookings`                                  | `BOOKING_MANAGE` \| `TOUR_REQUEST_CREATE` | SchoolRep (own), Sales (thay mặt, BR-02) |
| `GET /bookings`, `/bookings/:id`, `/history`    | *(any authenticated, scope BR-49)* | SchoolRep own · Sales assigned+unclaimed · TM/Admin all |
| `PATCH /bookings/:id/claim`                       | `BOOKING_MANAGE`                  | Sales                                        |
| `PATCH /bookings/:id/decline`                     | `BOOKING_MANAGE`                  | Sales (từ chối + reassign)                  |
| `PATCH /bookings/:id/record-rejection`            | `BOOKING_MANAGE`                  | Sales (ghi hộ trường từ chối — offline)   |
| `PATCH /bookings/:id/cancel`                      | *(any authenticated, scope)*       | SchoolRep own · Sales · TM                   |
| `POST /bookings/:id/versions` (proposal)          | `BOOKING_MANAGE`                  | Sales (BR-08)                                |
| `GET /bookings/:id/proposal-template`             | `BOOKING_MANAGE`                  | Sales                                        |
| `PATCH /booking-versions/:id/accept`\|`/reject` | `hasRole('SCHOOL_REPRESENTATIVE')` | SchoolRep own                              |
| `POST /booking-versions/:id/contracts` (draft)    | `CONTRACT_MANAGE`                | Sales                                        |
| `PATCH /contracts/:id/clauses`                    | `CONTRACT_MANAGE`                | Sales (sửa câu chữ khi DRAFT)               |
| `PATCH /contracts/:id/signed-file`                | `CONTRACT_MANAGE` \| `hasRole('SCHOOL_REPRESENTATIVE')` | Sales / SchoolRep đính scan |
| `PATCH /contracts/:id/submit-review`              | `CONTRACT_MANAGE`                | Sales (gửi TM duyệt nội dung)               |
| `PATCH /contracts/:id/approve`\|`/reject`       | `CONTRACT_APPROVE`               | TM (BR-12)                                   |
| `PATCH /contracts/:id/finalize`                   | `CONTRACT_MANAGE`                | Sales — hoàn tất SIGNED → booking CONFIRMED |
| `GET /contracts?status=` , `/contracts/:id`     | `CONTRACT_APPROVE` / *(scope)*    | TM queue / scoped                            |
| `GET /contracts/:id/export`                       | *(public — trả file .doc)*        | —                                           |

**Chú thích:** endpoint thiếu `@PreAuthorize` chỉ yêu cầu đã đăng nhập + scope BR-49 trong service. `BKG_ACCESS_DENIED` (HTTP body `status:403`). `GET /bookings/performance` (BR-49 hiệu suất) **chưa implement** — backlog.

---

## 17. AI Prompt Constraints (CASE 2.0)

### 17.1 Constraint Summary Table

| #  | Constraint                                                                                    | Source                        | Last Verified |
| -- | --------------------------------------------------------------------------------------------- | ----------------------------- | ------------- |
| C1 | Dùng đúng entity Booking + BookingVersion (KHÔNG dùng TourRequest)                       | ADR-02                        | 2026-07-02    |
| C2 | Mọi status transition đi qua`BookingStateMachine`, KHÔNG if/else rải rác               | ADR-03                        | 2026-07-02    |
| C3 | Contract.status độc lập Booking.status; approve/reject chỉ TOUR_MANAGER                   | ADR-04, BR-12                 | 2026-07-02    |
| C4 | Identity/actor lấy từ SecurityContext (JWT), không từ request body                        | ADR-03 §AI Prompt Constraint | 2026-07-02    |
| C5 | Error response dùng`ErrorResponse{success,code,message,status,timestamp}`, prefix `BKG_` | §10 Error Codes              | 2026-07-02    |

### 17.2 Constraint Injection Block

```
[CONSTRAINT BLOCK — Module: Booking]
Theo KTBMS-BOOKING-EDS-000/001 và ADR-02/03/04:

1. Entity domain PHẢI là Booking + BookingVersion (KHÔNG phải TourRequest) — xem ADR-02.
2. Mọi thay đổi Booking.status PHẢI đi qua BookingStateMachine.transition() — KHÔNG viết if/else kiểm tra status rải rác trong Controller/Service.
3. Endpoint approve/reject contract CHỈ role TOUR_MANAGER — dùng Authorization Matrix EDS-000 §16, KHÔNG tự suy luận phân quyền.
4. Actor/identity PHẢI lấy từ SecurityContext (JWT principal), KHÔNG lấy từ request body.
5. Error code PHẢI dùng prefix BKG_ và format SCREAMING_SNAKE_CASE theo bảng EDS-000 §10 — KHÔNG tự đặt code mới ngoài bảng mà không cập nhật tài liệu trước.

[CONTEXT BLOCK]
- Bounded Context: Sales & Booking (ADR-01)
- Existing interfaces: KTBMS-BOOKING-EDS-001 §8 Service/Repository Interface
- API contract: KTBMS-BOOKING-EDS-001 §9 API Specification
- Auth matrix: KTBMS-BOOKING-EDS-000 §16

[TASK BLOCK]
Implement {feature/method} thỏa mãn constraints trên. Output phải tuân thủ EDS-001 §8 Interface Specification. Tests phải cover KTBMS-BOOKING-TDD-001 (Backend) hoặc TDD-002/003/004 (Frontend theo role) tương ứng.
```

### 17.3 Constraint Quality Checklist

- [X] Mỗi constraint traceable về ADR/BR cụ thể
- [X] Không có constraint generic
- [X] Constraint block reference EDS-001 §8 Interface + EDS-000 §16 Auth Matrix
- [ ] `Last Verified` cần cập nhật lại sau mỗi 2 sprint kể từ khi bắt đầu implement

---

## PHỤ LỤC

### A. Glossary

| Thuật ngữ               | Định nghĩa                                                                          |
| ------------------------- | -------------------------------------------------------------------------------------- |
| Booking Request           | Yêu cầu đặt tour ban đầu do School Rep/Sales Staff tạo (entity`Booking`)      |
| Proposal / BookingVersion | Bản báo giá cụ thể, có version, gắn với một Booking                           |
| Tour Instance             | Booking sau khi đã`CONFIRMED` — trở thành đối tượng cho Operation Planning  |
| TM                        | Tour Manager — actor duy nhất được phê duyệt Contract và confirm Tour Instance |
| BKG                       | Prefix mã lỗi module Booking                                                         |

### B. Tài liệu tham chiếu

| Document                                  | Path                                                                   |
| ----------------------------------------- | ---------------------------------------------------------------------- |
| ERD gốc (nguồn ưu tiên#1)             | `02-Requirement/erd_v0.drawio.html`                                  |
| ERD swimlane booking (nguồn ưu tiên#2) | `02-Requirement/erd_v0-swimlane_booking.drawio.html`                 |
| Workflow booking                          | `03-Design/workflows/workflow_booking.md`                            |
| Business rules MF02                       | `02-Requirement/business_rule.md`                                    |
| Traceability matrix                       | `02-Requirement/traceability_matrix.md`                              |
| Mockup Sales/School                       | `03-Design/mockups/mockup_web_sales_booking.md`                      |
| UI prototype (target design)              | `03-Design/ui_prototype/src/routes/{sales,school-rep,tour-manager}/` |
| EDS/TDD Template chuẩn dự án           | `00-Policy/PHASE-3_EDS.md`, `00-Policy/PHASE-4_Test-Spec.md`       |
| ADR-01 (tiền lệ định dạng ADR)       | `03-Design/ADR/ADR-01.md`                                            |

---

*EDS Overview v1.0 — Booking Feature (MF02) — tạo ngày 2026-07-02, tổng hợp từ ERD + business_rule.md + workflow_booking.md + traceability_matrix.md + ui_prototype, theo yêu cầu người dùng và đã xác nhận qua trao đổi. Chờ review/approval trước khi implement.*
