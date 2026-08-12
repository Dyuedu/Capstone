# TEST-DRIVEN DEVELOPMENT SPECIFICATION — Booking Feature (MF02)

# Overview — Logic Issues Resolved, Test Design Spec chung, Entry/Exit Criteria

| Field                 | Value                                                                                                                                                                                          |
| --------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Document ID** | `KTBMS-BOOKING-TDD-000`                                                                                                                                                                      |
| **Version**     | `2.0`                                                                                                                                                                                        |
| **Date**        | `2026-07-29`                                                                                                                                                                                 |
| **Status**      | Approved — reconciled to code                                                                                                                                                                 |
| **Standard**    | ISO/IEC/IEEE 29119-3:2021                                                                                                                                                                      |
| **Author**      | `Claude (AI-assisted)`                                                                                                                                                                       |
| **Reviewed by** | GiapPQ                                                                                                                                                                                         |
| **Supersedes**  | `KTBMS-BOOKING-TDD-001_Booking_Workflow_Test_Plan.md` — **đã xoá**, test cases dựa trên mô hình `TourRequest`/5-trạng thái sai lệch |

> ## ⚠ HIỆN TRẠNG CODE (2026-07-29)
> Test case ở bộ TDD này bám thiết kế 2026-07-02. Cần cập nhật theo code hiện tại (xem `KTBMS-BOOKING-EDS-000` banner):
> - **Vòng đời hợp đồng ADR-ALT-02** (duyệt nội dung trước ký): test `submit/approve/confirm` cũ → thay bằng `submit-review` → `approve`(→APPROVED_FOR_SIGNING) → `signed-file`(→SIGNED) → `finalize`(→booking CONFIRMED, do Sales). Xem thêm bộ test `booking-alternative/KTBMS-BOOKING-ALT-TDD-001` (đã là luồng CHÍNH).
> - **`BookingStatus`** 9 giá trị (bỏ `CONTRACT_UPLOADED/CONTRACT_APPROVED`, thêm `ONGOING`); **`ContractStatus`** = DRAFT/PENDING_REVIEW/APPROVED_FOR_SIGNING/SIGNED/REJECTED.
> - Lịch sử transition assert trên **`AuditLog`** (domain=BOOKING), không phải bảng `booking_status_history`.
> - Trạng thái test backend thực tế: `BookingStateMachineImplTest`, `BookingServiceImplTest`, `BookingVersionServiceImplTest`, `ContractServiceImplTest` (+ template/export/managed-school) GREEN.

**References:**

- `04-implement/booking/KTBMS-BOOKING-EDS-000_Overview.md`, `-EDS-001_Backend.md`, `-EDS-002/003/004_Frontend_*.md`
- `03-Design/ADR/ADR-02.md`, `ADR-03.md`, `ADR-04.md`
- `02-Requirement/business_rule.md` (MF02), `02-Requirement/traceability_matrix.md`
- `00-Policy/PHASE-4_Test-Spec.md` — Template chuẩn dự án

> **Quy ước TDD:** viết test → chạy → xác nhận FAIL 🔴 → implement → PASS 🟢 → refactor 🔵. Backend: JUnit 5 + Mockito + `spring-boot-starter-test` (xác nhận không có Testcontainers dependency trong `pom.xml` — integration test dùng `@SpringBootTest` với DB thật/H2, không Testcontainers). Frontend: React Testing Library + MSW + Playwright (theo `00-Policy/PHASE-4_Test-Spec.md`, chưa xác nhận Playwright đã cài trong `ventourkid-web/package.json` — cần verify khi bắt đầu viết E2E, xem §7 Rollback Plan nếu thiếu).

---

## 1. Thông tin Module

| Field                         | Value                                                |
| ----------------------------- | ---------------------------------------------------- |
| **Feature / Gap ID**    | `BKG-WORKFLOW`                                     |
| **Module**              | `Booking — Sales & Booking Domain (MF02)`         |
| **Spec gốc**           | `KTBMS-BOOKING-EDS-000/001` v1.0                   |
| **Priority**            | 🔴 P0                                                |
| **Backend Framework**   | Spring Boot 3.5.15, Java 17, JUnit 5, Mockito 5      |
| **Frontend Framework**  | React 19.2.6, MUI v9, Zustand, react-hook-form + zod |
| **Data Classification** | `Confidential / Internal`                          |

### 1.1 AI Generation Context (CASE 2.0)

| Field                          | Value                                                                                                                                                                                                  |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **AI Assisted?**         | `Yes`                                                                                                                                                                                                |
| **Constraint Source**    | `KTBMS-BOOKING-EDS-000 §17`, `ADR-02/03/04 §AI Prompt Constraint`                                                                                                                                |
| **Constraints Injected** | `C1 (Booking+BookingVersion entity)`, `C2 (StateMachine single source)`, `C3 (Contract independent status, TM-only approve)`, `C4 (identity from SecurityContext)`, `C5 (error code format)` |
| **Model**                | `claude-sonnet-5`                                                                                                                                                                                    |
| **Trust Level**          | `T2 → T3 (pending Red Gate)`                                                                                                                                                                        |

---

## 2. Logic Issues Resolved

> **Bắt buộc điền trước khi viết test.** Đây là điểm khác biệt lớn nhất so với vòng tài liệu hoá trước — toàn bộ tài liệu `KTBMS-BOOKING-IMP-001`/`TDD-001` cũ đã bị xoá vì mô hình sai. Bảng dưới đây chính là "biên bản" ghi lại sai lệch đã tìm thấy và cách test case mới encode hành vi ĐÚNG.

| #  | Spec gốc (sai/thiếu)                                                                                           | Thực tế (ERD/business_rule.md/workflow_booking.md)                                                                                                                                                                           | Fix áp dụng trong test                                                                                                                                                                   |
| -- | ---------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| L1 | Tài liệu cũ dùng entity`TourRequest` + `Booking` (1-1), field proposal nhúng trong `Booking`          | ERD: 1 bảng`bookings` + `booking_versions` (versioned) — không có `TourRequest`                                                                                                                                      | Test dùng`Booking` + `BookingVersion`, KHÔNG dùng `TourRequest` (ADR-02)                                                                                                          |
| L2 | `Booking.status` 5 giá trị (DRAFT/PROPOSAL/CHANGES_REQUESTED/CONFIRMED/CANCELLED)                            | BR-117: 8 giá trị tuần tự + CANCELLED + COMPLETED (10 tổng)                                                                                                                                                               | Test state machine cover đủ 10 trạng thái + toàn bộ transition hợp lệ/không hợp lệ trong bảng ADR-03 §4                                                                       |
| L3 | Không có actor Tour Manager                                                                                    | BR-12, BR-13, UC-TM-07 bắt buộc Tour Manager duyệt hợp đồng + confirm                                                                                                                                                    | Test security PHẢI cover role`TOUR_MANAGER` riêng, không gộp chung `SALES_STAFF`                                                                                                   |
| L4 | Business rule ID`BR-TRB-001~004` (tự đặt, không tồn tại)                                                 | ID thật: BR-02, BR-08~13, BR-49, BR-110, BR-112, BR-117, BR-118                                                                                                                                                               | Mọi test case Oracle Source PHẢI trỏ đúng BR-ID thật, không dùng`BR-TRB-*`                                                                                                       |
| L5 | `Contract` gắn `bookingId`                                                                                  | ERD:`contracts.booking_version_id`                                                                                                                                                                                           | Test`ContractServiceImplTest` dùng `bookingVersionId` làm khoá liên kết                                                                                                           |
| L6 | Frontend: route`/tour-requests/*`, component `TourRequestStatusBadge`                                        | `ventourkid-web` thực tế chỉ có placeholder; thiết kế thật ở `ui_prototype` dùng `/sales/bookings/*`, `/school-rep/bookings/*`, `/tour-manager/contracts/*`, component `StatusPill`/`BookingStatusPill` | FE test dùng route/component mới theo EDS-002/003/004                                                                                                                                    |
| L7 | Giả định`AccountPermission` Java enum chứa hằng số TRB                                                   | Enum thật (`AccountPermission.java:3-8`) chỉ có `PROFILE_READ, PROFILE_UPDATE, DATA_ANONYMIZATION_REQUEST, DATA_ANONYMIZATION_APPROVE, ACCOUNT_MANAGE` — permission booking chỉ tồn tại dưới dạng DB seed row    | Security test KHÔNG assert against Java enum constants cho quyền booking — chỉ assert qua`@PreAuthorize`/SecurityConfig rule thực tế sau khi seed permission mới (EDS-001 §11.1) |
| L8 | Prototype UI dùng literal`CONTRACT_UPLOADED` cho cả `Booking.status` và `Contract.status` (lẫn 2 enum) | ADR-04:`Contract.status` độc lập, dùng `DRAFT/SUBMITTED/APPROVED/REJECTED`                                                                                                                                             | FE test PHẢI assert đúng enum`Contract.status` riêng, không copy nguyên literal mock data cũ                                                                                      |

---

## 3. Test Design Specification (TDS) — chung cho toàn module

### 3.1. Scope

| Layer                | Tool                                                                                                          | Scope                                                                                                       |
| -------------------- | ------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| Backend Unit         | JUnit 5 + Mockito                                                                                             | `BookingStateMachineImpl`, `BookingServiceImpl`, `BookingVersionServiceImpl`, `ContractServiceImpl` |
| Backend Security     | `@SpringBootTest` + `MockMvc`                                                                             | JWT, permission guard, ownership (BR-49), role TOUR_MANAGER (BR-12)                                         |
| Backend Integration  | `@SpringBootTest` (DB thật/H2, không Testcontainers — xác nhận `pom.xml` không có dependency đó) | Full flow DB:`bookings`, `booking_versions`, `contracts`, `booking_status_history`                  |
| Frontend Component   | React Testing Library                                                                                         | Status pill, form validation, conditional CTA theo role (xem TDD-002/003/004)                               |
| Frontend Integration | MSW + RTL                                                                                                     | API flow, navigation, cache invalidation                                                                    |
| E2E                  | Playwright*(cần verify cài đặt — xem §7)*                                                             | Hành trình đủ 3 actor: SchoolRep → Sales → TourManager                                                |

### 3.2. Test Basis

| Test Basis                | Source                                      | Ảnh hưởng Test Condition |
| ------------------------- | ------------------------------------------- | --------------------------- |
| Booking State Machine     | `KTBMS-BOOKING-EDS-001` §6.1, ADR-03 §4 | TC-COND-001~012             |
| Proposal versioning rules | BR-08, BR-09, BR-10, BR-110, BR-112         | TC-COND-013~018             |
| Contract approval gate    | BR-11, BR-12, BR-13, ADR-04                 | TC-COND-019~024             |
| Authorization Matrix      | `KTBMS-BOOKING-EDS-000` §16              | TC-SEC-001~008              |

### 3.3. Test Conditions (chung — chi tiết theo layer nằm ở TDD-001/002/003/004)

| ID          | Điều kiện kiểm thử                                                                                        | Loại     | Priority |
| ----------- | -------------------------------------------------------------------------------------------------------------- | --------- | -------- |
| TC-COND-001 | Mọi transition trong bảng ADR-03 §4 PHẢI pass khi đúng actor                                             | State     | P0       |
| TC-COND-002 | Mọi transition NGOÀI bảng ADR-03 §4 PHẢI bị từ chối`BKG_INVALID_STATUS_TRANSITION`                   | State     | P0       |
| TC-COND-003 | Transition đúng nhưng sai actor role PHẢI bị từ chối`BKG_ACCESS_DENIED`                               | Security  | P0       |
| TC-COND-004 | Mỗi transition thành công PHẢI ghi đúng 1`BookingStatusHistory` (BR-118)                               | Audit     | P0       |
| TC-COND-005 | Tạo`BookingVersion` mới khi đã có version `status=SENT` PHẢI bị từ chối (BR-10)                   | Business  | P0       |
| TC-COND-006 | Update`BookingVersion.status=ACCEPTED` PHẢI bị chặn (BR-112)                                              | Business  | P0       |
| TC-COND-007 | `expireOverdueProposals()` job set version quá hạn → `VOID` + booking quay `IN_CONSULTATION` (BR-110) | Scheduled | P1       |
| TC-COND-008 | `approveContract`/`rejectContract` chỉ role `TOUR_MANAGER` (BR-12)                                      | Security  | P0       |
| TC-COND-009 | `confirmTourInstance` chỉ khi `Contract.status=APPROVED` (BR-13)                                          | Business  | P0       |
| TC-COND-010 | Sales Staff chỉ thấy/sửa booking được assign (BR-49)                                                     | Security  | P0       |

### 3.4. Test Techniques

| Technique (ISO 29119-4)  | Áp dụng cho                                                      |
| ------------------------ | ------------------------------------------------------------------ |
| State Transition Testing | `BookingStateMachine` (10 trạng thái, ~12 transition hợp lệ) |
| Decision Table           | Authorization Matrix (EDS-000 §16) — actor × endpoint           |
| Boundary Value Analysis  | `proposalValidUntil` (hết hạn đúng ngày vs sau ngày)       |
| Equivalence Partitioning | `expectedStudentCount` (valid 1-1000, invalid 0/1001+)           |
| Error Guessing           | DB unique/race-condition khi 2 proposal tạo đồng thời (BR-10)  |

---

## 6. Red-Green-Refactor Tracker — tổng hợp

> Chi tiết từng test case nằm ở `TDD-001` (Backend) và `TDD-002/003/004` (Frontend theo role). Bảng dưới chỉ tổng hợp số lượng theo layer để theo dõi tiến độ.

| Layer                         | File                                                                                                      | Số TC dự kiến       | Trạng thái   |
| ----------------------------- | --------------------------------------------------------------------------------------------------------- | ---------------------- | -------------- |
| Backend Unit — State Machine | `BookingStateMachineImplTest.java`                                                                      | 17 (transition matrix) | 🟢 GREEN — Red Gate verified (stub throw → 17 FAIL), then real impl → 17 PASS. Files: `05-development/ventourkid-api/src/{test,main}/java/com/ventourkids/features/booking/service/BookingStateMachineImpl{Test,}.java` |
| Backend Unit — Services      | `BookingServiceImplTest.java`, `BookingVersionServiceImplTest.java`, `ContractServiceImplTest.java` | 18                     | 🔴 Not written |
| Backend Security              | `BookingControllerSecurityTest.java`, `ContractControllerSecurityTest.java`                           | 8                      | 🔴 Not written |
| Backend Integration           | `BookingFlowIntegrationTest.java`                                                                       | 3                      | 🔴 Not written |
| Frontend — Sales             | xem TDD-002                                                                                               | 8                      | 🔴 Not written |
| Frontend — School Rep        | xem TDD-003                                                                                               | 7                      | 🔴 Not written |
| Frontend — Tour Manager      | xem TDD-004                                                                                               | 6                      | 🔴 Not written |

### 6.1 Red Gate Protocol (CASE 2.0)

> **GATE-2:** Toàn bộ test PHẢI FAIL với stub `throw new UnsupportedOperationException("Not implemented — Red Gate")` trước khi implement thật. Nếu bất kỳ test PASS ngay ở giai đoạn stub → **AP-AI-002 detected**, dừng lại và rewrite test.

---

## 7. Entry / Exit Criteria

### Entry Criteria

- [ ] `KTBMS-BOOKING-EDS-000/001/002/003/004` đã được review/approve
- [ ] ADR-02/03/04 đã Accepted (đã có sẵn)
- [ ] Logic Issues (§2) đã confirm với Tech Lead
- [ ] Xác nhận `ventourkid-web/package.json` có Playwright hoặc bổ sung trước khi viết E2E test — **chưa verify trong quá trình phân tích tài liệu này, cần kiểm tra khi bắt đầu Sprint implement**

### Exit Criteria (DoD)

- [ ] `./mvnw test` xanh toàn bộ (backend)
- [ ] `npm test` xanh toàn bộ (frontend component/integration)
- [ ] Test coverage ≥ 80% lines cho `features/booking` (cả BE và FE)
- [ ] Không có `any`/implicit type trong code JS mới (dự án dùng plain JS, áp dụng JSDoc typedef nếu cần)
- [ ] Red Gate (§6.1) — toàn bộ test FAIL với stub trước khi implement

### Suspension Criteria

- Migration reference mới (EDS-001 §11.1, thay `V13`/`V14` cũ) chưa được tạo
- `TOUR_MANAGER` role/profile chưa xác nhận tồn tại trong Identity module

---

## 8. Rollback Plan

```bash
git checkout -- 05-development/ventourkid-api/src/main/java/com/ventourkids/features/booking
git checkout -- 05-development/ventourkid-web/src/features/booking
# Gap vẫn OPEN, giữ nguyên entry trong danh sách gap analysis nếu có
```

---

## 9. CASE 2.0 Anti-Pattern Detection

| AP-ID     | Anti-Pattern             | Check                                                       | Gate chặn |
| --------- | ------------------------ | ----------------------------------------------------------- | ---------- |
| AP-AI-001 | Unconstrained Generation | Test không reference ADR/BR nào                           | G-0        |
| AP-AI-002 | Green-from-Birth         | Test PASS với stub throw                                   | G-2 ★     |
| AP-AI-003 | Implicit Decision        | Test giả định kiến trúc không có trong ADR-02/03/04  | G-1        |
| AP-AI-005 | Hallucinated Contract    | Test import service/type không tồn tại trong EDS-001 §8 | G-3        |

---

*TDD-000 Overview v1.0 — Booking Feature, tạo 2026-07-02.*
