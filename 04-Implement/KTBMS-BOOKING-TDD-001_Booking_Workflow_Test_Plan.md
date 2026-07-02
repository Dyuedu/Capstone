# TEST-DRIVEN DEVELOPMENT SPECIFICATION
# Tour Request & Booking Workflow (TRB) — KTBMS

**Document ID:** `KTBMS-BOOKING-TDD-001`
**Version:** `1.1`
**Date:** `2026-06-30`
**Status:** `Draft`
**Standard:** ISO/IEC/IEEE 29119-3:2021 — Software Testing Part 3: Test Documentation
**Author:** `DuyHV — Sales & Booking Domain Lead`
**Reviewed by:** `[ ] [Tech Lead] — Pending`
**DPO Sign-off:** `[ ] Pending`
**Approved by:** `[ ] Pending`
**Classification:** `Internal — Confidential`

**References:**
- `04-implement/KTBMS-BOOKING-IMP-001_Booking_Workflow.md` v1.1 — Technical Specification
- `02-Requirement/Report3_Software_Requirement_Specification.docx.md` §2.5.2.7–2.5.2.21
- `02-Requirement/erd_v0-swimlane_booking.drawio.html`
- `05-development/ventourkid-api/src/main/resources/db/migration/V13__tour_request_and_booking.sql`
- `05-development/ventourkid-api/src/main/resources/db/migration/V14__seed_trb_role_permissions.sql`
- `00-Policy/PHASE-4_Test-Spec.md` — TDD Template

> **Quy ước TDD:** Tài liệu này mô tả test cases TRƯỚC khi viết production code.
> Thứ tự bắt buộc: viết test (JUnit) → chạy → xác nhận FAIL 🔴 → implement → PASS 🟢 → refactor 🔵.
> Không mark test là ✅ nếu `./mvnw test` chưa xanh.
> **Backend:** JUnit 5 + Mockito + Spring Boot Test. **Frontend:** React Testing Library + MSW + Playwright.
> Test data dùng synthetic data. Không dùng PII thật.

---

## CHANGELOG

| Ngày         | Người thực hiện | Nội dung thay đổi                                                                           |
| ------------ | --------------- | ------------------------------------------------------------------------------------------- |
| `2026-06-30` | `DuyHV`         | Khởi tạo TDD spec — Booking Workflow (UC-SCH-01~08, UC-SAL-01~07)                        |
| `2026-06-30` | `DuyHV`         | v1.1 — Align với Spring Boot 3 + JPA codebase. Đổi test framework Jest→JUnit5+Mockito. Đổi entity names: BookingRequest→TourRequest, Proposal→Booking (embedded). Cập nhật error codes sang TRB_* format. |

---

## MỤC LỤC

1. [Thông tin Module](#1-thông-tin-module)
2. [Logic Issues Resolved](#2-logic-issues-resolved)
3. [Test Design Specification (TDS)](#3-test-design-specification-tds)
4. [Test Case Specification — Backend](#4-test-case-specification--backend)
   - 4.1 [Test Setup & Fixtures](#41-test-setup--fixtures)
   - 4.2 [Unit Tests — TourRequestServiceImpl](#42-unit-tests--tourRequestserviceimpl)
   - 4.3 [Unit Tests — BookingServiceImpl](#43-unit-tests--bookingserviceimpl)
   - 4.4 [Unit Tests — ContractServiceImpl](#44-unit-tests--contractserviceimpl)
   - 4.5 [Security Test Cases](#45-security-test-cases)
   - 4.6 [Integration Test Cases (@SpringBootTest)](#46-integration-test-cases-springboottest)
5. [Test Case Specification — Frontend](#5-test-case-specification--frontend) ⭐ *Bổ sung*
   - 5.1 [Component Unit Tests (React Testing Library)](#51-component-unit-tests-react-testing-library)
   - 5.2 [Frontend Integration Tests (MSW + RTL)](#52-frontend-integration-tests-msw--rtl)
   - 5.3 [E2E Tests (Playwright)](#53-e2e-tests-playwright)
6. [Red-Green-Refactor Tracker](#6-red-green-refactor-tracker)
   - 6.1 [Red Gate Protocol (CASE 2.0)](#61-red-gate-protocol-case-20)
7. [Entry / Exit Criteria](#7-entry--exit-criteria)
8. [Rollback Plan](#8-rollback-plan)
9. [CASE 2.0 Anti-Pattern Detection](#9-case-20-anti-pattern-detection)

---

## 1. Thông tin Module

| Field                     | Value                                                                   |
| ------------------------- | ----------------------------------------------------------------------- |
| **Feature / Gap ID**      | `TRB-WORKFLOW`                                                         |
| **Module**                | `Tour Request & Booking — Sales & Booking Domain`                     |
| **Spec gốc**              | `KTBMS-BOOKING-IMP-001 v1.1`                                          |
| **Priority**              | 🔴 P0                                                                   |
| **Sprint**                | `S1 (2026-07-01 → 2026-07-14)`                                        |
| **Backend Framework**     | Spring Boot 3.5.15, Java 17, Spring Data JPA (ddl-auto:update — không dùng Flyway) |
| **Test Framework**        | JUnit 5, Mockito 5, Spring Boot Test, Testcontainers (integration)     |
| **Frontend Framework**    | React 18, MUI v5, React Query, Vite                                   |
| **Frontend Test**         | React Testing Library (RTL), MSW (Mock Service Worker), Playwright     |
| **DB Schema Applied**     | Hibernate `ddl-auto: update` — entity classes tự tạo tables. `V13*.sql` chỉ là reference |
| **Permissions Seeded**    | Seed thủ công từ `V14*.sql` (reference only — không auto-apply)       |
| **Data Classification**   | `Internal / Confidential`                                              |
| **Compliance Scope**      | `PDPA — thông tin trường học, liên hệ`                               |

### 1.1 AI Generation Context (CASE 2.0)

| Field               | Value                                                                   |
| ------------------- | ----------------------------------------------------------------------- |
| **AI Assisted?**    | `Yes`                                                                  |
| **Constraint Source** | `KTBMS-BOOKING-IMP-001 §17`, `ADR-TRB-001~003`                     |
| **Constraints Injected** | `C1 (State Machine)`, `C2 (Booking creation gate)`, `C3 (Contract gate)`, `C4~C5 (Ownership)`, `C6~C8 (Java patterns)` |
| **Model**           | `claude-sonnet-4-6`                                                    |
| **Trust Level**     | `T2 → T3 (pending Red Gate)`                                          |

---

## 2. Logic Issues Resolved

> **Bắt buộc điền trước khi viết test.** Liệt kê sai lệch giữa SRS, V13 schema, và codebase thực tế.

| # | Spec gốc (sai / thiếu)                                                  | Thực tế (schema / codebase)                                                      | Fix áp dụng trong test                                                                 |
| - | ----------------------------------------------------------------------- | -------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| L1 | Tài liệu v1.0 dùng entity `BookingRequest` + `Proposal` riêng       | V13: `tour_requests` + `bookings` (proposal embedded). Không có bảng `proposals` riêng | Test dùng `TourRequest` + `Booking` đúng entity name                          |
| L2 | Tài liệu v1.0 dùng NestJS/TypeScript pattern (Jest mocks, Prisma)     | Codebase: Spring Boot 3, JUnit 5, Mockito, Spring Data JPA                       | Test viết bằng Java/JUnit 5, mock repository bằng Mockito `@Mock`                    |
| L3 | Error codes dùng format `BOOK-001` (hyphen)                            | Convention codebase: `SCREAMING_SNAKE_CASE` (AUTH_INVALID_TOKEN, INTERNAL_ERROR) | Error codes đổi thành `TRB_REQUEST_NOT_FOUND`, `TRB_INVALID_STATUS`, etc.            |
| L4 | Booking.status có 9 trạng thái (ADR v1.0)                              | V13: `bookings.status` ∈ {DRAFT, PROPOSAL, CHANGES_REQUESTED, CONFIRMED, CANCELLED} (5 trạng thái) | State machine test dùng 5 status values từ V13                               |
| L5 | `GlobalExceptionHandler` map 401/403/500 → HTTP 200 body               | Đây là convention thực tế: test phải verify body `{code, message, status}` chứ không phải HTTP status | Security tests assert body chứ không assert HTTP status code cho 401/403 |
| L6 | Frontend: Tên route `/bookings/new` (v1.0)                             | Đổi thành `/tour-requests/new` vì entity đã đổi tên                             | FE tests dùng route `/tour-requests/new`                                              |

---

## 3. Test Design Specification (TDS)

### 3.1. Scope

| Layer                   | Tool                             | Scope                                                                             |
| ----------------------- | -------------------------------- | --------------------------------------------------------------------------------- |
| Backend Unit            | JUnit 5 + Mockito                | Service logic: TourRequestServiceImpl, BookingServiceImpl, ContractServiceImpl    |
| Backend Security        | Spring Boot Test + MockMvc       | JWT, permission guards, ownership check                                           |
| Backend Integration     | @SpringBootTest + Testcontainers | Full flow DB: tour_requests, bookings, contracts                                  |
| Frontend Component      | React Testing Library (RTL)      | Status badges, form validation, conditional buttons                               |
| Frontend Integration    | MSW + RTL                        | API call flow, navigate, invalidate cache                                         |
| E2E                     | Playwright                       | Full user journey: tạo request → accept → propose → confirm                      |

### 3.2. Test Basis

| Test Basis                | Source                                                   | Ảnh hưởng Test Condition                  |
| ------------------------- | -------------------------------------------------------- | ------------------------------------------ |
| State Machine TourRequest | EDS §6.5 — PENDING→ACCEPTED\|REJECTED\|CANCELLED       | TC-COND-001~003                            |
| State Machine Booking     | EDS §6.6 — DRAFT→PROPOSAL→CHANGES_REQUESTED→CONFIRMED | TC-COND-004~007                            |
| State Machine Contract    | EDS §6.7 — DRAFT→IN_REVIEW→PENDING_SIGNATURE→SIGNED   | TC-COND-008~010                            |
| Business Rules            | BR-TRB-001~004                                          | TC-COND-011~014                            |
| Permission Matrix         | V14 seed + EDS §16                                      | TC-SEC-001~004                             |
| V13 DB Schema             | tour_requests, bookings, contracts constraints          | TC-INT-001~003                             |

### 3.3. Test Conditions

| ID           | Điều kiện kiểm thử                                         | Loại     | Priority |
| ------------ | ------------------------------------------------------------ | --------- | -------- |
| TC-COND-001  | TourRequest status PENDING → chỉ accept/reject/cancel được | State     | P0       |
| TC-COND-002  | TourRequest status ACCEPTED/REJECTED → không accept/reject  | State     | P0       |
| TC-COND-003  | TourRequest status CANCELLED → không làm gì được          | State     | P0       |
| TC-COND-004  | Booking tạo khi TourRequest PENDING→ACCEPTED                | State     | P0       |
| TC-COND-005  | Booking DRAFT → PROPOSAL khi fill proposal                  | State     | P0       |
| TC-COND-006  | Booking PROPOSAL → CHANGES_REQUESTED khi school request     | State     | P0       |
| TC-COND-007  | Booking PROPOSAL → CONFIRMED khi school confirm             | P0       | P0       |
| TC-COND-008  | Contract chỉ tạo khi Booking CONFIRMED                     | State     | P0       |
| TC-COND-009  | Contract DRAFT → IN_REVIEW → PENDING_SIGNATURE → SIGNED    | State     | P1       |
| TC-COND-010  | Contract unique per booking (status ≠ CANCELLED)           | DB        | P0       |
| TC-COND-011  | desiredDate >= today + 7 days (BR-TRB-DESIRED-DATE)        | Business  | P0       |
| TC-COND-012  | Sales Staff chỉ manage request được assign (BR-TRB-004)   | Auth      | P0       |
| TC-COND-013  | School Rep chỉ thao tác trên request của mình (BR-TRB-004) | Auth      | P0       |
| TC-COND-014  | Booking unique per TourRequest (DB UNIQUE constraint V13)  | DB        | P0       |

### 3.4. Test Techniques

| Technique            | Áp dụng cho                                           |
| -------------------- | ----------------------------------------------------- |
| Equivalence Partition | studentCount (valid: 1-500, invalid: 0, 501+)        |
| Boundary Value       | desiredDate boundary (today+6 invalid, today+7 valid) |
| State Transition     | TourRequest, Booking, Contract state machines         |
| Decision Table       | Permission matrix (§16 EDS)                           |
| Error Guessing       | DB unique violation, null pointer, concurrent update  |

### 3.5. Test Fixtures (Java)

```java
// TrbTestFixtures.java
package com.ventourkids.features.booking;

import com.ventourkids.features.booking.entity.*;
import com.ventourkids.features.identity.entity.*;
import java.math.BigDecimal;
import java.time.Instant;
import java.time.LocalDate;
import java.util.UUID;

public class TrbTestFixtures {
    public static final UUID SCHOOL_REP_PROFILE_ID  = UUID.fromString("11111111-0000-4000-8000-000000000001");
    public static final UUID SALES_STAFF_PROFILE_ID = UUID.fromString("22222222-0000-4000-8000-000000000002");
    public static final UUID TOUR_REQUEST_ID        = UUID.fromString("33333333-0000-4000-8000-000000000003");
    public static final UUID BOOKING_ID             = UUID.fromString("44444444-0000-4000-8000-000000000004");
    public static final UUID PACKAGE_ID             = UUID.fromString("55555555-0000-4000-8000-000000000005");

    public static TourRequest pendingTourRequest() {
        TourRequest r = new TourRequest();
        r.setId(TOUR_REQUEST_ID);
        r.setStatus(TourRequestStatus.PENDING);
        r.setRequestType(TourRequestType.SCHOOL_INITIATED);
        r.setExpectedStudentCount(100);
        r.setDesiredDate(LocalDate.now().plusDays(10));
        return r;
    }

    public static TourRequest acceptedTourRequest() {
        TourRequest r = pendingTourRequest();
        r.setStatus(TourRequestStatus.ACCEPTED);
        return r;
    }

    public static Booking draftBooking(TourRequest tourRequest) {
        Booking b = new Booking();
        b.setId(BOOKING_ID);
        b.setTourRequest(tourRequest);
        b.setStatus(BookingStatus.DRAFT);
        return b;
    }

    public static Booking proposalBooking(TourRequest tourRequest) {
        Booking b = draftBooking(tourRequest);
        b.setStatus(BookingStatus.PROPOSAL);
        b.setEstimatedPrice(new BigDecimal("15000000"));
        b.setDepositAmount(new BigDecimal("3000000"));
        b.setProposalValidUntil(LocalDate.now().plusDays(20));
        return b;
    }

    public static Booking confirmedBooking(TourRequest tourRequest) {
        Booking b = proposalBooking(tourRequest);
        b.setStatus(BookingStatus.CONFIRMED);
        b.setConfirmedAt(Instant.now());
        return b;
    }
}
```

---

## 4. Test Case Specification — Backend

### 4.1. Test Setup & Fixtures

```java
// Unit test setup pattern (JUnit 5 + Mockito)
@ExtendWith(MockitoExtension.class)
class TourRequestServiceImplTest {
    @Mock TourRequestRepository tourRequestRepository;
    @Mock BookingRepository bookingRepository;
    @Mock TourRequestItemRepository tourRequestItemRepository;
    // Thêm mock nếu service dùng thêm dependency

    @InjectMocks TourRequestServiceImpl tourRequestService;

    // Dùng TrbTestFixtures cho test data
}

// Integration test setup pattern
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@AutoConfigureMockMvc
@Testcontainers
class TourRequestIntegrationTest {
    @Container
    static PostgreSQLContainer<?> postgres = new PostgreSQLContainer<>("postgres:15")
        .withDatabaseName("trb_test")
        .withUsername("test")
        .withPassword("test");

    @Autowired MockMvc mockMvc;
    @Autowired TourRequestRepository tourRequestRepository;
    @Autowired BookingRepository bookingRepository;
    // ...
}
```

---

### 4.2. Unit Tests — TourRequestServiceImpl

#### TRB-TC-001 — accept() với request PENDING → tạo Booking DRAFT

| Field        | Value                                       |
| ------------ | ------------------------------------------- |
| **ID**       | `TRB-TC-001`                               |
| **Trạng thái** | 🔴 RED                                  |
| **Technique**  | State Transition                          |
| **Priority** | P0                                         |

```java
@Test
void accept_whenRequestIsPending_shouldUpdateStatusAndCreateBookingDraft() {
    // Given
    TourRequest request = TrbTestFixtures.pendingTourRequest();
    when(tourRequestRepository.findById(TOUR_REQUEST_ID))
        .thenReturn(Optional.of(request));
    when(tourRequestRepository.save(any())).thenAnswer(i -> i.getArgument(0));
    when(bookingRepository.save(any())).thenAnswer(i -> i.getArgument(0));

    // When
    tourRequestService.accept(TOUR_REQUEST_ID, SALES_STAFF_PROFILE_ID);

    // Then
    ArgumentCaptor<TourRequest> requestCaptor = ArgumentCaptor.forClass(TourRequest.class);
    verify(tourRequestRepository).save(requestCaptor.capture());
    assertThat(requestCaptor.getValue().getStatus()).isEqualTo(TourRequestStatus.ACCEPTED);
    assertThat(requestCaptor.getValue().getReviewedAt()).isNotNull();

    ArgumentCaptor<Booking> bookingCaptor = ArgumentCaptor.forClass(Booking.class);
    verify(bookingRepository).save(bookingCaptor.capture());
    assertThat(bookingCaptor.getValue().getStatus()).isEqualTo(BookingStatus.DRAFT);
}
```

#### TRB-TC-002 — accept() với request REJECTED → throw TRB_INVALID_STATUS

| Field        | Value                                       |
| ------------ | ------------------------------------------- |
| **ID**       | `TRB-TC-002`                               |
| **Trạng thái** | 🔴 RED                                  |
| **Technique**  | State Transition, Error Guessing          |

```java
@Test
void accept_whenRequestIsRejected_shouldThrowInvalidStatus() {
    // Given
    TourRequest request = TrbTestFixtures.pendingTourRequest();
    request.setStatus(TourRequestStatus.REJECTED);
    when(tourRequestRepository.findById(any())).thenReturn(Optional.of(request));

    // When & Then
    AppException ex = assertThrows(AppException.class,
        () -> tourRequestService.accept(TOUR_REQUEST_ID, SALES_STAFF_PROFILE_ID));

    assertThat(ex.getCode()).isEqualTo("TRB_INVALID_STATUS");
    assertThat(ex.getStatus()).isEqualTo(HttpStatus.CONFLICT);
    verify(bookingRepository, never()).save(any());
}
```

#### TRB-TC-003 — create() với desiredDate < today + 7 days → throw TRB_DESIRED_DATE_TOO_SOON

| Field        | Value                 |
| ------------ | --------------------- |
| **ID**       | `TRB-TC-003`         |
| **Trạng thái** | 🔴 RED            |
| **Technique**  | BVA — boundary today+6 |

```java
@Test
void create_whenDesiredDateTooSoon_shouldThrow() {
    // Given
    CreateTourRequestRequest req = new CreateTourRequestRequest();
    req.setDesiredDate(LocalDate.now().plusDays(6)); // today+6 → invalid
    req.setExpectedStudentCount(100);
    req.setItems(List.of(new TourRequestItemRequest(PACKAGE_ID, null)));

    // When & Then
    AppException ex = assertThrows(AppException.class,
        () -> tourRequestService.create(req, SCHOOL_REP_PROFILE_ID));

    assertThat(ex.getCode()).isEqualTo("TRB_DESIRED_DATE_TOO_SOON");
    assertThat(ex.getStatus()).isEqualTo(HttpStatus.BAD_REQUEST);
    verify(tourRequestRepository, never()).save(any());
}
```

#### TRB-TC-004 — create() với desiredDate = today + 7 → thành công (BVA lower boundary)

```java
@Test
void create_whenDesiredDateExactlySevenDays_shouldSucceed() {
    // Given
    CreateTourRequestRequest req = new CreateTourRequestRequest();
    req.setDesiredDate(LocalDate.now().plusDays(7)); // today+7 → valid
    req.setExpectedStudentCount(100);
    req.setItems(List.of(new TourRequestItemRequest(PACKAGE_ID, null)));

    SchoolRepresentativeProfile profile = new SchoolRepresentativeProfile();
    profile.setId(SCHOOL_REP_PROFILE_ID);

    when(tourRequestRepository.save(any())).thenAnswer(i -> i.getArgument(0));

    // When — không throw → pass
    assertDoesNotThrow(() -> tourRequestService.create(req, SCHOOL_REP_PROFILE_ID));
}
```

#### TRB-TC-005 — reject() với reason → set rejectionReason, status REJECTED

```java
@Test
void reject_shouldSetRejectionReasonAndStatus() {
    // Given
    TourRequest request = TrbTestFixtures.pendingTourRequest();
    when(tourRequestRepository.findById(any())).thenReturn(Optional.of(request));
    when(tourRequestRepository.save(any())).thenAnswer(i -> i.getArgument(0));

    // When
    tourRequestService.reject(TOUR_REQUEST_ID, "Lịch không phù hợp", SALES_STAFF_PROFILE_ID);

    // Then
    ArgumentCaptor<TourRequest> captor = ArgumentCaptor.forClass(TourRequest.class);
    verify(tourRequestRepository).save(captor.capture());
    assertThat(captor.getValue().getStatus()).isEqualTo(TourRequestStatus.REJECTED);
    assertThat(captor.getValue().getRejectionReason()).isEqualTo("Lịch không phù hợp");
    verify(bookingRepository, never()).save(any()); // Không tạo booking khi reject
}
```

---

### 4.3. Unit Tests — BookingServiceImpl

#### TRB-TC-010 — updateProposal() DRAFT → PROPOSAL, fill proposal fields

| Field        | Value                 |
| ------------ | --------------------- |
| **ID**       | `TRB-TC-010`         |
| **Trạng thái** | 🔴 RED            |
| **Technique**  | State Transition    |

```java
@ExtendWith(MockitoExtension.class)
class BookingServiceImplTest {
    @Mock BookingRepository bookingRepository;
    @InjectMocks BookingServiceImpl bookingService;

    @Test
    void updateProposal_whenBookingIsDraft_shouldSetProposalFields() {
        // Given
        Booking booking = TrbTestFixtures.draftBooking(TrbTestFixtures.acceptedTourRequest());
        when(bookingRepository.findById(BOOKING_ID)).thenReturn(Optional.of(booking));
        when(bookingRepository.save(any())).thenAnswer(i -> i.getArgument(0));

        UpdateProposalRequest req = new UpdateProposalRequest();
        req.setEstimatedPrice(new BigDecimal("15000000"));
        req.setDepositAmount(new BigDecimal("3000000"));
        req.setProposalValidUntil(LocalDate.now().plusDays(20));
        req.setProposalNote("Bao gồm xe bus");

        // When
        bookingService.updateProposal(BOOKING_ID, req, SALES_STAFF_PROFILE_ID);

        // Then
        ArgumentCaptor<Booking> captor = ArgumentCaptor.forClass(Booking.class);
        verify(bookingRepository).save(captor.capture());
        assertThat(captor.getValue().getStatus()).isEqualTo(BookingStatus.PROPOSAL);
        assertThat(captor.getValue().getEstimatedPrice())
            .isEqualByComparingTo(new BigDecimal("15000000"));
        assertThat(captor.getValue().getProposalNote()).isEqualTo("Bao gồm xe bus");
    }
}
```

#### TRB-TC-011 — confirm() PROPOSAL → CONFIRMED, set confirmedAt

```java
@Test
void confirm_whenBookingIsProposal_shouldSetConfirmed() {
    // Given
    Booking booking = TrbTestFixtures.proposalBooking(TrbTestFixtures.acceptedTourRequest());
    when(bookingRepository.findById(BOOKING_ID)).thenReturn(Optional.of(booking));
    when(bookingRepository.save(any())).thenAnswer(i -> i.getArgument(0));

    // When
    bookingService.confirm(BOOKING_ID, SCHOOL_REP_PROFILE_ID);

    // Then
    ArgumentCaptor<Booking> captor = ArgumentCaptor.forClass(Booking.class);
    verify(bookingRepository).save(captor.capture());
    assertThat(captor.getValue().getStatus()).isEqualTo(BookingStatus.CONFIRMED);
    assertThat(captor.getValue().getConfirmedAt()).isNotNull();
}
```

#### TRB-TC-012 — confirm() khi Booking status DRAFT → throw TRB_INVALID_STATUS

```java
@Test
void confirm_whenBookingIsDraft_shouldThrowInvalidStatus() {
    // Given
    Booking booking = TrbTestFixtures.draftBooking(TrbTestFixtures.acceptedTourRequest());
    when(bookingRepository.findById(any())).thenReturn(Optional.of(booking));

    // When & Then
    AppException ex = assertThrows(AppException.class,
        () -> bookingService.confirm(BOOKING_ID, SCHOOL_REP_PROFILE_ID));

    assertThat(ex.getCode()).isEqualTo("TRB_INVALID_STATUS");
    assertThat(ex.getStatus()).isEqualTo(HttpStatus.CONFLICT);
}
```

#### TRB-TC-013 — requestChanges() PROPOSAL → CHANGES_REQUESTED

```java
@Test
void requestChanges_whenBookingIsProposal_shouldSetChangesRequested() {
    // Given
    Booking booking = TrbTestFixtures.proposalBooking(TrbTestFixtures.acceptedTourRequest());
    when(bookingRepository.findById(BOOKING_ID)).thenReturn(Optional.of(booking));
    when(bookingRepository.save(any())).thenAnswer(i -> i.getArgument(0));

    // When
    bookingService.requestChanges(BOOKING_ID, "Giá cao quá, giảm 10%", SCHOOL_REP_PROFILE_ID);

    // Then
    ArgumentCaptor<Booking> captor = ArgumentCaptor.forClass(Booking.class);
    verify(bookingRepository).save(captor.capture());
    assertThat(captor.getValue().getStatus()).isEqualTo(BookingStatus.CHANGES_REQUESTED);
    assertThat(captor.getValue().getChangeRequestReason()).isEqualTo("Giá cao quá, giảm 10%");
}
```

---

### 4.4. Unit Tests — ContractServiceImpl

#### TRB-TC-020 — upload() khi Booking PROPOSAL → throw TRB_BOOKING_NOT_CONFIRMED

| Field        | Value                 |
| ------------ | --------------------- |
| **ID**       | `TRB-TC-020`         |
| **Trạng thái** | 🔴 RED            |
| **Technique**  | State Transition    |

```java
@ExtendWith(MockitoExtension.class)
class ContractServiceImplTest {
    @Mock BookingRepository bookingRepository;
    @Mock ContractRepository contractRepository;
    @InjectMocks ContractServiceImpl contractService;

    @Test
    void upload_whenBookingIsNotConfirmed_shouldThrow() {
        // Given
        Booking booking = TrbTestFixtures.proposalBooking(TrbTestFixtures.acceptedTourRequest());
        when(bookingRepository.findById(BOOKING_ID)).thenReturn(Optional.of(booking));

        UploadContractRequest req = new UploadContractRequest();
        req.setContractNo("CTR-2026-001");

        // When & Then
        AppException ex = assertThrows(AppException.class,
            () -> contractService.upload(BOOKING_ID, req, SALES_STAFF_PROFILE_ID));

        assertThat(ex.getCode()).isEqualTo("TRB_BOOKING_NOT_CONFIRMED");
        assertThat(ex.getStatus()).isEqualTo(HttpStatus.CONFLICT);
        verify(contractRepository, never()).save(any());
    }
}
```

#### TRB-TC-021 — upload() khi Booking CONFIRMED → tạo Contract DRAFT

```java
@Test
void upload_whenBookingIsConfirmed_shouldCreateContractInDraftStatus() {
    // Given
    Booking booking = TrbTestFixtures.confirmedBooking(TrbTestFixtures.acceptedTourRequest());
    when(bookingRepository.findById(BOOKING_ID)).thenReturn(Optional.of(booking));
    when(contractRepository.existsByBooking_IdAndStatusNot(BOOKING_ID, ContractStatus.CANCELLED))
        .thenReturn(false);
    when(contractRepository.save(any())).thenAnswer(i -> i.getArgument(0));

    UploadContractRequest req = new UploadContractRequest();
    req.setContractNo("CTR-2026-001");

    // When
    contractService.upload(BOOKING_ID, req, SALES_STAFF_PROFILE_ID);

    // Then
    ArgumentCaptor<Contract> captor = ArgumentCaptor.forClass(Contract.class);
    verify(contractRepository).save(captor.capture());
    assertThat(captor.getValue().getStatus()).isEqualTo(ContractStatus.DRAFT);
    assertThat(captor.getValue().getContractNo()).isEqualTo("CTR-2026-001");
}
```

#### TRB-TC-022 — upload() khi đã có active contract → throw TRB_CONTRACT_ALREADY_ACTIVE

```java
@Test
void upload_whenActiveContractExists_shouldThrow() {
    // Given
    Booking booking = TrbTestFixtures.confirmedBooking(TrbTestFixtures.acceptedTourRequest());
    when(bookingRepository.findById(BOOKING_ID)).thenReturn(Optional.of(booking));
    when(contractRepository.existsByBooking_IdAndStatusNot(BOOKING_ID, ContractStatus.CANCELLED))
        .thenReturn(true); // already has active contract

    UploadContractRequest req = new UploadContractRequest();
    req.setContractNo("CTR-2026-002");

    // When & Then
    AppException ex = assertThrows(AppException.class,
        () -> contractService.upload(BOOKING_ID, req, SALES_STAFF_PROFILE_ID));

    assertThat(ex.getCode()).isEqualTo("TRB_CONTRACT_ALREADY_ACTIVE");
}
```

---

### 4.5. Security Test Cases

> Tests dùng `@SpringBootTest` + `MockMvc`. Response assertion phải check **body** (không phải HTTP status) vì GlobalExceptionHandler map 401/403 → HTTP 200 với body `{code, message, status}`.

#### TRB-TC-SEC-001 — SCHOOL_REPRESENTATIVE không có quyền accept (TOUR_REQUEST_REVIEW)

```java
@Test
void accept_withSchoolRepresentativeRole_shouldReturnAccessDeniedInBody() throws Exception {
    mockMvc.perform(
        patch("/api/v1/tour-requests/{id}/accept", TOUR_REQUEST_ID)
            .header("Authorization", "Bearer " + schoolRepJwt))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$.code").value("ACCESS_DENIED"))
        .andExpect(jsonPath("$.status").value(403));
}
```

#### TRB-TC-SEC-002 — Không có JWT → body chứa AUTH_INVALID_TOKEN

```java
@Test
void anyEndpoint_withoutJwt_shouldReturnAuthInvalidToken() throws Exception {
    mockMvc.perform(
        post("/api/v1/tour-requests")
            .contentType(MediaType.APPLICATION_JSON)
            .content("{}"))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$.code").value("AUTH_INVALID_TOKEN"));
}
```

#### TRB-TC-SEC-003 — Sales Staff không thể confirm booking (BOOKING_CONFIRM)

```java
@Test
void confirm_withSalesStaffRole_shouldReturnAccessDenied() throws Exception {
    mockMvc.perform(
        patch("/api/v1/bookings/{id}/confirm", BOOKING_ID)
            .header("Authorization", "Bearer " + salesStaffJwt))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$.code").value("ACCESS_DENIED"))
        .andExpect(jsonPath("$.status").value(403));
}
```

#### TRB-TC-SEC-004 — School Rep không thể xem request của trường khác

```java
@Test
void findById_withWrongSchoolRep_shouldReturnAccessDenied() throws Exception {
    // TourRequest thuộc school-rep-002, nhưng school-rep-001 đang truy cập
    mockMvc.perform(
        get("/api/v1/tour-requests/{id}", TOUR_REQUEST_ID)
            .header("Authorization", "Bearer " + otherSchoolRepJwt))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$.code").value("TRB_ACCESS_DENIED"));
}
```

---

### 4.6. Integration Test Cases (@SpringBootTest)

#### TRB-TC-INT-001 — Full TRB flow: create → accept → updateProposal → confirm

```java
@Test
@Transactional
void fullTrbFlow_shouldPersistCorrectlyAtEachStep() throws Exception {
    // Step 1: Create tour request
    String createJson = """
        {
          "expectedStudentCount": 100,
          "desiredDate": "%s",
          "items": [{"destinationId": "%s"}]
        }
        """.formatted(LocalDate.now().plusDays(10), UUID.randomUUID());

    String createResponse = mockMvc.perform(
        post("/api/v1/tour-requests")
            .header("Authorization", "Bearer " + schoolRepJwt)
            .contentType(MediaType.APPLICATION_JSON)
            .content(createJson))
        .andExpect(status().isCreated())
        .andReturn().getResponse().getContentAsString();

    String tourRequestId = JsonPath.read(createResponse, "$.data.id");

    // Step 2: Accept → verify Booking DRAFT created
    mockMvc.perform(
        patch("/api/v1/tour-requests/{id}/accept", tourRequestId)
            .header("Authorization", "Bearer " + salesStaffJwt))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$.data.status").value("ACCEPTED"));

    TourRequest request = tourRequestRepository.findById(UUID.fromString(tourRequestId)).orElseThrow();
    assertThat(request.getStatus()).isEqualTo(TourRequestStatus.ACCEPTED);

    Booking booking = bookingRepository.findByTourRequest_Id(UUID.fromString(tourRequestId)).orElseThrow();
    assertThat(booking.getStatus()).isEqualTo(BookingStatus.DRAFT);

    String bookingId = booking.getId().toString();

    // Step 3: Update proposal → PROPOSAL
    mockMvc.perform(
        patch("/api/v1/bookings/{id}/proposal", bookingId)
            .header("Authorization", "Bearer " + salesStaffJwt)
            .contentType(MediaType.APPLICATION_JSON)
            .content("""
                {"estimatedPrice":15000000,"depositAmount":3000000,
                 "proposalValidUntil":"%s","proposalNote":"Test"}
                """.formatted(LocalDate.now().plusDays(20))))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$.data.status").value("PROPOSAL"));

    // Step 4: Confirm → CONFIRMED
    mockMvc.perform(
        patch("/api/v1/bookings/{id}/confirm", bookingId)
            .header("Authorization", "Bearer " + schoolRepJwt))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$.data.status").value("CONFIRMED"));

    // Verify DB state
    Booking confirmedBooking = bookingRepository.findById(UUID.fromString(bookingId)).orElseThrow();
    assertThat(confirmedBooking.getStatus()).isEqualTo(BookingStatus.CONFIRMED);
    assertThat(confirmedBooking.getConfirmedAt()).isNotNull();
}
```

#### TRB-TC-INT-002 — DB unique constraint: không thể tạo 2 booking cho 1 tour request

```java
@Test
void accept_twice_shouldThrowDbUniqueConstraintViolation() throws Exception {
    // Given: TourRequest already accepted (Booking exists)
    TourRequest request = TrbTestFixtures.acceptedTourRequest();
    tourRequestRepository.save(request);
    Booking existingBooking = TrbTestFixtures.draftBooking(request);
    bookingRepository.save(existingBooking);

    // When: accept lại (sẽ cố tạo Booking 2 lần)
    // Expect: AppException TRB_INVALID_STATUS (không thể accept ACCEPTED request)
    AppException ex = assertThrows(AppException.class,
        () -> tourRequestService.accept(request.getId(), SALES_STAFF_PROFILE_ID));

    assertThat(ex.getCode()).isEqualTo("TRB_INVALID_STATUS");
}
```

#### TRB-TC-INT-003 — Contract unique active constraint (V13 idx_contracts_booking_active)

```java
@Test
void uploadContract_whenActiveContractExists_shouldThrow() {
    // Given
    TourRequest request = TrbTestFixtures.acceptedTourRequest();
    Booking booking = TrbTestFixtures.confirmedBooking(request);
    tourRequestRepository.save(request);
    bookingRepository.save(booking);

    Contract existing = new Contract();
    existing.setBooking(booking);
    existing.setContractNo("CTR-001");
    existing.setStatus(ContractStatus.IN_REVIEW); // active (not CANCELLED)
    contractRepository.save(existing);

    // When & Then
    UploadContractRequest req = new UploadContractRequest();
    req.setContractNo("CTR-002");
    AppException ex = assertThrows(AppException.class,
        () -> contractService.upload(booking.getId(), req, SALES_STAFF_PROFILE_ID));

    assertThat(ex.getCode()).isEqualTo("TRB_CONTRACT_ALREADY_ACTIVE");
}
```

---

## 5. Test Case Specification — Frontend

> ⭐ **Section bổ sung** — Frontend tests cho React 18 + MUI v5 stack.
> Test framework: React Testing Library (RTL) + MSW + Playwright.

### 5.1. Component Unit Tests (React Testing Library)

#### TRB-FE-001 — TourRequestStatusBadge render đúng màu và label

```typescript
// TourRequestStatusBadge.test.tsx
describe('TourRequestStatusBadge', () => {
  it('renders PENDING with default color', () => {
    render(<TourRequestStatusBadge status="PENDING" />);
    const chip = screen.getByText('Chờ xử lý');
    expect(chip).toBeInTheDocument();
  });

  it('renders ACCEPTED with info color', () => {
    render(<TourRequestStatusBadge status="ACCEPTED" />);
    expect(screen.getByText('Đã nhận')).toBeInTheDocument();
  });

  it('renders REJECTED with error color', () => {
    render(<TourRequestStatusBadge status="REJECTED" />);
    expect(screen.getByText('Đã từ chối')).toBeInTheDocument();
  });
});

describe('BookingStatusBadge', () => {
  it('renders PROPOSAL with primary color', () => {
    render(<BookingStatusBadge status="PROPOSAL" />);
    expect(screen.getByText('Đã gửi báo giá')).toBeInTheDocument();
  });

  it('renders CONFIRMED with success color', () => {
    render(<BookingStatusBadge status="CONFIRMED" />);
    expect(screen.getByText('Đã xác nhận')).toBeInTheDocument();
  });
});
```

#### TRB-FE-002 — TourRequestForm: desiredDate < today+7 → hiện error, không submit

```typescript
// TourRequestForm.test.tsx
it('shows validation error when desiredDate is too soon', async () => {
  render(<TourRequestFormPage />);

  const dateInput = screen.getByLabelText(/ngày dự kiến/i);
  const tooSoon = format(addDays(new Date(), 3), 'yyyy-MM-dd');
  fireEvent.change(dateInput, { target: { value: tooSoon } });

  fireEvent.click(screen.getByRole('button', { name: /gửi yêu cầu/i }));

  await waitFor(() => {
    expect(screen.getByText(/ít nhất 7 ngày/i)).toBeInTheDocument();
  });
  expect(mockPost).not.toHaveBeenCalled(); // API không được gọi
});
```

#### TRB-FE-003 — W-TRB-05: Nút "Xác nhận Proposal" chỉ hiện khi Booking.status = PROPOSAL

```typescript
// TourRequestDetailSchool.test.tsx
it('shows confirm button only when booking status is PROPOSAL', () => {
  const mockBooking = { status: 'PROPOSAL', estimatedPrice: 15000000 };
  render(<TourRequestDetailSchoolPage booking={mockBooking} />);

  expect(screen.getByRole('button', { name: /xác nhận proposal/i })).toBeInTheDocument();
});

it('hides confirm button when booking status is DRAFT', () => {
  const mockBooking = { status: 'DRAFT' };
  render(<TourRequestDetailSchoolPage booking={mockBooking} />);

  expect(screen.queryByRole('button', { name: /xác nhận proposal/i })).not.toBeInTheDocument();
});
```

#### TRB-FE-004 — W-TRB-09: Upload file sai extension → error + button disabled

```typescript
// UploadContractPage.test.tsx
it('shows error and disables upload button for non-PDF/DOCX files', async () => {
  render(<UploadContractPage />);

  const fileInput = screen.getByLabelText(/tải lên hợp đồng/i);
  const invalidFile = new File(['content'], 'malware.exe', { type: 'application/octet-stream' });
  fireEvent.change(fileInput, { target: { files: [invalidFile] } });

  await waitFor(() => {
    expect(screen.getByText(/chỉ chấp nhận.*PDF.*DOCX/i)).toBeInTheDocument();
  });
  expect(screen.getByRole('button', { name: /tải lên/i })).toBeDisabled();
});
```

#### TRB-FE-005 — W-TRB-07: Sales Staff không thấy "Xác nhận Proposal" button

```typescript
// TourRequestDetailSales.test.tsx
it('does not show confirm-proposal button for Sales Staff role', () => {
  render(<TourRequestDetailSalesPage currentRole="SALES_STAFF" />);

  expect(screen.queryByRole('button', { name: /xác nhận proposal/i })).not.toBeInTheDocument();
  // Sales Staff chỉ thấy "Cập nhật Proposal" button
  expect(screen.getByRole('button', { name: /cập nhật proposal/i })).toBeInTheDocument();
});
```

---

### 5.2. Frontend Integration Tests (MSW + RTL)

#### TRB-FE-INT-001 — Submit form → navigate đến /school/tour-requests/:id

```typescript
// TourRequestForm.integration.test.tsx
const server = setupServer(
  rest.post('/api/v1/tour-requests', (req, res, ctx) =>
    res(ctx.status(201), ctx.json({
      success: true,
      message: 'Tour request created successfully',
      data: { id: 'new-request-id', status: 'PENDING' },
      timestamp: new Date().toISOString()
    }))
  )
);

it('navigates to detail page after successful submit', async () => {
  render(
    <MemoryRouter>
      <TourRequestFormPage />
    </MemoryRouter>
  );

  // Fill form
  fireEvent.change(screen.getByLabelText(/số học sinh/i),
    { target: { value: '100' } });
  fireEvent.change(screen.getByLabelText(/ngày dự kiến/i),
    { target: { value: format(addDays(new Date(), 10), 'yyyy-MM-dd') } });

  fireEvent.click(screen.getByRole('button', { name: /gửi yêu cầu/i }));

  await waitFor(() => {
    expect(mockNavigate).toHaveBeenCalledWith('/school/tour-requests/new-request-id');
  });
});
```

#### TRB-FE-INT-002 — School Rep confirm proposal → UI cập nhật status CONFIRMED

```typescript
// TourRequestDetailSchool.integration.test.tsx
it('updates booking status to CONFIRMED after confirm action', async () => {
  server.use(
    rest.patch('/api/v1/bookings/:id/confirm', (req, res, ctx) =>
      res(ctx.json({
        success: true,
        data: { id: 'booking-id', status: 'CONFIRMED' },
        message: 'Proposal confirmed'
      }))
    )
  );

  render(<TourRequestDetailSchoolPage bookingId="booking-id" />);

  fireEvent.click(screen.getByRole('button', { name: /xác nhận proposal/i }));
  // Confirm dialog
  fireEvent.click(screen.getByRole('button', { name: /xác nhận/i }));

  await waitFor(() => {
    expect(screen.getByText('Đã xác nhận')).toBeInTheDocument(); // BookingStatusBadge
  });
});
```

---

### 5.3. E2E Tests (Playwright)

#### TRB-FE-E2E-001 — Full flow: School Rep tạo tour request → Sales Staff accept → propose

```typescript
// trb-full-flow.spec.ts
test('full TRB flow: create tour request to proposal', async ({ page, context }) => {
  // School Rep tạo tour request
  await page.goto('/tour-requests/new');
  await page.fill('[data-testid="student-count"]', '100');
  await page.fill('[data-testid="desired-date"]', format(addDays(new Date(), 10), 'yyyy-MM-dd'));
  await page.click('[data-testid="submit-request"]');

  await expect(page).toHaveURL(/\/school\/tour-requests\//);
  const requestId = page.url().split('/').pop();

  // Sales Staff login & accept
  const salesPage = await context.newPage();
  await salesPage.goto(`/sales/tour-requests/${requestId}`);
  await salesPage.click('[data-testid="accept-request"]');
  await expect(salesPage.locator('[data-testid="request-status"]')).toHaveText('Đã nhận');

  // Navigate to booking proposal
  await salesPage.click('[data-testid="update-proposal"]');
  await salesPage.fill('[data-testid="estimated-price"]', '15000000');
  await salesPage.fill('[data-testid="deposit-amount"]', '3000000');
  await salesPage.click('[data-testid="submit-proposal"]');

  // Back to school rep — verify proposal visible
  await page.reload();
  await expect(page.locator('[data-testid="booking-status"]')).toHaveText('Đã gửi báo giá');
});
```

#### TRB-FE-E2E-002 — School Rep confirm proposal → status CONFIRMED

```typescript
test('school rep confirms proposal', async ({ page }) => {
  await page.goto('/school/tour-requests/[id-with-proposal]');
  await page.click('[data-testid="confirm-proposal"]');
  await page.click('[data-testid="confirm-dialog-ok"]');

  await expect(page.locator('[data-testid="booking-status"]')).toHaveText('Đã xác nhận');
});
```

#### TRB-FE-E2E-003 — Sales Staff upload contract sau khi CONFIRMED

```typescript
test('sales staff uploads contract after booking confirmed', async ({ page }) => {
  await page.goto('/sales/bookings/[confirmed-booking-id]/contract');

  const fileBuffer = Buffer.from('PDF content');
  await page.setInputFiles('[data-testid="contract-file"]', {
    name: 'hop-dong.pdf',
    mimeType: 'application/pdf',
    buffer: fileBuffer,
  });
  await page.fill('[data-testid="contract-no"]', 'CTR-2026-001');
  await page.click('[data-testid="upload-contract"]');

  await expect(page.locator('[data-testid="upload-success"]')).toBeVisible();
});
```

---

## 6. Red-Green-Refactor Tracker

| Test ID         | Mô tả                                                          | Trạng thái | File (Java / TS)                                                   |
| --------------- | -------------------------------------------------------------- | ---------- | ------------------------------------------------------------------- |
| TRB-TC-001      | accept() PENDING → Booking DRAFT created                       | 🔴 RED     | `TourRequestServiceImplTest.java`                                  |
| TRB-TC-002      | accept() REJECTED → TRB_INVALID_STATUS                         | 🔴 RED     | `TourRequestServiceImplTest.java`                                  |
| TRB-TC-003      | create() desiredDate today+6 → TRB_DESIRED_DATE_TOO_SOON      | 🔴 RED     | `TourRequestServiceImplTest.java`                                  |
| TRB-TC-004      | create() desiredDate today+7 → success (BVA)                   | 🔴 RED     | `TourRequestServiceImplTest.java`                                  |
| TRB-TC-005      | reject() → set rejectionReason + REJECTED                      | 🔴 RED     | `TourRequestServiceImplTest.java`                                  |
| TRB-TC-010      | updateProposal() DRAFT → PROPOSAL + fill fields                | 🔴 RED     | `BookingServiceImplTest.java`                                      |
| TRB-TC-011      | confirm() PROPOSAL → CONFIRMED + confirmedAt                   | 🔴 RED     | `BookingServiceImplTest.java`                                      |
| TRB-TC-012      | confirm() DRAFT → TRB_INVALID_STATUS                           | 🔴 RED     | `BookingServiceImplTest.java`                                      |
| TRB-TC-013      | requestChanges() PROPOSAL → CHANGES_REQUESTED                  | 🔴 RED     | `BookingServiceImplTest.java`                                      |
| TRB-TC-020      | upload() Booking PROPOSAL → TRB_BOOKING_NOT_CONFIRMED          | 🔴 RED     | `ContractServiceImplTest.java`                                     |
| TRB-TC-021      | upload() Booking CONFIRMED → Contract DRAFT created            | 🔴 RED     | `ContractServiceImplTest.java`                                     |
| TRB-TC-022      | upload() active contract exists → TRB_CONTRACT_ALREADY_ACTIVE  | 🔴 RED     | `ContractServiceImplTest.java`                                     |
| TRB-TC-SEC-001  | SCHOOL_REP /accept → body ACCESS_DENIED 403                    | 🔴 RED     | `TourRequestControllerSecurityTest.java`                           |
| TRB-TC-SEC-002  | No JWT → AUTH_INVALID_TOKEN                                    | 🔴 RED     | `TourRequestControllerSecurityTest.java`                           |
| TRB-TC-SEC-003  | SALES_STAFF /confirm → ACCESS_DENIED                           | 🔴 RED     | `BookingControllerSecurityTest.java`                               |
| TRB-TC-SEC-004  | Wrong school rep → TRB_ACCESS_DENIED                           | 🔴 RED     | `TourRequestControllerSecurityTest.java`                           |
| TRB-TC-INT-001  | Full flow: create→accept→propose→confirm (DB)                  | 🔴 RED     | `TourRequestFlowIntegrationTest.java`                              |
| TRB-TC-INT-002  | accept() twice → TRB_INVALID_STATUS                            | 🔴 RED     | `TourRequestFlowIntegrationTest.java`                              |
| TRB-TC-INT-003  | Active contract unique (DB constraint)                          | 🔴 RED     | `ContractIntegrationTest.java`                                     |
| TRB-FE-001      | StatusBadge renders correct label per status                   | 🔴 RED     | `TourRequestStatusBadge.test.tsx`                                  |
| TRB-FE-002      | Form: desiredDate too soon → error, no API call                | 🔴 RED     | `TourRequestForm.test.tsx`                                         |
| TRB-FE-003      | Confirm button: only shows when Booking.status = PROPOSAL      | 🔴 RED     | `TourRequestDetailSchool.test.tsx`                                 |
| TRB-FE-004      | File upload: .exe → error + button disabled                    | 🔴 RED     | `UploadContractPage.test.tsx`                                      |
| TRB-FE-005      | Sales Staff view: no confirm button                             | 🔴 RED     | `TourRequestDetailSales.test.tsx`                                  |
| TRB-FE-INT-001  | Submit form → navigate to detail page                          | 🔴 RED     | `TourRequestForm.integration.test.tsx`                             |
| TRB-FE-INT-002  | Confirm proposal → UI shows CONFIRMED badge                    | 🔴 RED     | `TourRequestDetailSchool.integration.test.tsx`                     |
| TRB-FE-E2E-001  | Full E2E: create → accept → propose                            | 🔴 RED     | `trb-full-flow.spec.ts`                                           |
| TRB-FE-E2E-002  | School Rep E2E confirm proposal                                | 🔴 RED     | `trb-confirm-proposal.spec.ts`                                    |
| TRB-FE-E2E-003  | Sales Staff E2E upload contract                                | 🔴 RED     | `trb-upload-contract.spec.ts`                                     |

### 6.1. Red Gate Protocol (CASE 2.0)

> **GATE-2:** Tất cả tests phải được xác nhận 🔴 FAIL trước khi viết production code.
> Không implement nếu test chưa được verify là FAIL.

#### Backend Test Stubs (Java — cho Red Gate)

```java
// TourRequestServiceImpl.java — STUB ONLY (Red Gate)
@Service
public class TourRequestServiceImpl implements TourRequestService {
    @Override
    public TourRequestResponse create(CreateTourRequestRequest req, UUID actorAccountId) {
        throw new UnsupportedOperationException("Not implemented — Red Gate");
    }

    @Override
    public TourRequestResponse accept(UUID id, UUID salesProfileId) {
        throw new UnsupportedOperationException("Not implemented — Red Gate");
    }

    @Override
    public TourRequestResponse reject(UUID id, String reason, UUID salesProfileId) {
        throw new UnsupportedOperationException("Not implemented — Red Gate");
    }

    @Override
    public TourRequestResponse cancel(UUID id, UUID actorAccountId) {
        throw new UnsupportedOperationException("Not implemented — Red Gate");
    }

    @Override
    public TourRequestResponse findById(UUID id, UUID actorAccountId) {
        throw new UnsupportedOperationException("Not implemented — Red Gate");
    }

    @Override
    public List<TourRequestResponse> findAll(UUID actorAccountId) {
        throw new UnsupportedOperationException("Not implemented — Red Gate");
    }
}

// BookingServiceImpl.java — STUB ONLY
@Service
public class BookingServiceImpl implements BookingService {
    @Override
    public BookingResponse updateProposal(UUID bookingId, UpdateProposalRequest req, UUID salesProfileId) {
        throw new UnsupportedOperationException("Not implemented — Red Gate");
    }

    @Override
    public BookingResponse confirm(UUID bookingId, UUID schoolRepProfileId) {
        throw new UnsupportedOperationException("Not implemented — Red Gate");
    }

    @Override
    public BookingResponse requestChanges(UUID bookingId, String reason, UUID schoolRepProfileId) {
        throw new UnsupportedOperationException("Not implemented — Red Gate");
    }

    @Override
    public BookingResponse cancel(UUID bookingId, UUID actorAccountId) {
        throw new UnsupportedOperationException("Not implemented — Red Gate");
    }

    @Override
    public BookingResponse findById(UUID bookingId, UUID actorAccountId) {
        throw new UnsupportedOperationException("Not implemented — Red Gate");
    }

    @Override
    public BookingResponse findByTourRequestId(UUID tourRequestId, UUID actorAccountId) {
        throw new UnsupportedOperationException("Not implemented — Red Gate");
    }
}

// ContractServiceImpl.java — STUB ONLY
@Service
public class ContractServiceImpl implements ContractService {
    @Override
    public ContractResponse upload(UUID bookingId, UploadContractRequest req, UUID salesProfileId) {
        throw new UnsupportedOperationException("Not implemented — Red Gate");
    }
    // ... other methods
}
```

#### Frontend Stubs (TypeScript — Red Gate)

```typescript
// hooks/useTourRequests.ts — STUB
export const useCreateTourRequest = () =>
  useMutation({
    mutationFn: (_data: CreateTourRequestRequest) => {
      throw new Error('Not implemented — Red Gate');
    },
  });

// pages/TourRequestDetailSchoolPage.tsx — STUB
export const TourRequestDetailSchoolPage = () => (
  <div>Not implemented — Red Gate</div>
);
```

**Red Gate Command (Backend):**

```bash
cd 05-development/ventourkid-api
./mvnw test -pl . -Dtest="TourRequestServiceImplTest,BookingServiceImplTest,ContractServiceImplTest"
# Expected: All tests FAIL with UnsupportedOperationException
```

**Red Gate Command (Frontend):**

```bash
cd 05-development/ventourkid-web
npm run test -- --testPathPattern="TourRequestStatusBadge|TourRequestForm"
# Expected: All tests FAIL
```

---

## 7. Entry / Exit Criteria

### 7.1. Backend

| Criteria | Entry ✅ | Exit ✅ |
| -------- | -------- | ------- |
| DB Migration | V13 đã apply, V14 permissions đã seed | — |
| AccountPermission enum | TRB permissions chưa thêm | TRB_* permissions đã add |
| Unit Tests | Tất cả stubs throw UnsupportedOperationException | 19 backend tests PASS 🟢 |
| Security Tests | Endpoints chưa có permission rules | 4 security tests PASS 🟢 |
| Integration Tests | Testcontainers PostgreSQL running | 3 integration tests PASS 🟢 |
| Error Codes | messages.properties chưa có TRB_* | 10 TRB error keys đã add |
| Code Coverage | — | Service layer ≥ 80% branch coverage |

### 7.2. Frontend

| Criteria | Entry ✅ | Exit ✅ |
| -------- | -------- | ------- |
| Routes | TRB routes chưa exist | 7 routes đã add vào router |
| Component Tests | Components chưa exist | 5 RTL tests PASS 🟢 |
| Integration Tests | MSW handlers chưa setup | 2 integration tests PASS 🟢 |
| E2E Tests | Playwright fixtures chưa có | 3 E2E tests PASS 🟢 |
| Accessibility | — | Không có aria-label thiếu |

### 7.3. CASE 2.0 Additions

- [ ] Red Gate verified: tất cả tests 🔴 FAIL trước khi implement
- [ ] Constraint Injection Block (§17 EDS) đã inject vào mỗi AI prompt khi generate code
- [ ] Anti-Pattern Detection chạy sau mỗi PR (xem §9)

---

## 8. Rollback Plan

### 8.1. Backend Rollback

Vì V13 migration đã có trước, rollback backend chỉ cần redeploy phiên bản cũ. Không cần rollback migration.

```bash
# Rollback deployment
kubectl rollout undo deployment/ventourkid-api
kubectl rollout status deployment/ventourkid-api

# Verify
curl -X GET https://[host]/actuator/health
# Expected: {"status":"UP"}
```

### 8.2. Frontend Rollback

```bash
# Revert feature branch
git revert HEAD -m 1
git push origin main
```

### 8.3. DB Rollback

> Project dùng Hibernate `ddl-auto: update` — không có Flyway. Schema rollback phải làm thủ công:

```sql
-- Nếu entity class thêm column mới → Hibernate auto-added column to DB
-- Rollback code thôi không đủ → cần DROP COLUMN thủ công nếu muốn clean DB:
-- ALTER TABLE tour_requests DROP COLUMN IF EXISTS new_column;
```

---

## 9. CASE 2.0 Anti-Pattern Detection

| AP-ID     | Anti-Pattern                 | Dấu hiệu trong code                                              | Action                           |
| --------- | ---------------------------- | ---------------------------------------------------------------- | -------------------------------- |
| AP-AI-001 | Wrong entity name            | Code dùng `BookingRequest` hoặc `Proposal` (từ v1.0 docs)       | Reject — đổi thành `TourRequest`/`Booking` |
| AP-AI-002 | Missing ownership check      | Service không validate actor ownership trước khi update         | Reject — inject C4/C5             |
| AP-AI-003 | Wrong error code format      | Error code dùng `BOOK-001` (hyphen) thay vì `TRB_INVALID_STATUS` | Reject — inject C6              |
| AP-AI-004 | Wrong status enum            | Code check status bằng String literal `"PENDING"` thay vì enum  | Reject — dùng `TourRequestStatus.PENDING` |
| AP-AI-005 | Lombok @Data on entity       | Entity có `@Data` annotation                                    | Reject — inject C8 (manual getters) |
| AP-AI-006 | Return entity directly       | Controller/Service return JPA entity, không qua DTO             | Reject — inject C7 (ApiResponse + DTO) |
| AP-AI-007 | Wrong state transition       | Code allow accept() on ACCEPTED request                          | Reject — inject C1 (validate before update) |
| AP-FE-001 | Missing status guard          | FE render confirm button without checking booking.status         | Reject — add status check        |
| AP-FE-002 | Client skip file validation   | FE submit contract without file type check                       | Reject — add MIME validation     |

---

## PHỤ LỤC

### A. Mapping: Test Cases → Business Rules

| Business Rule | Test Cases Covering                              |
| ------------- | ------------------------------------------------- |
| BR-TRB-001    | TRB-TC-003, TRB-TC-004                           |
| BR-TRB-002    | TRB-TC-INT-002, TRB-TC-INT-003                   |
| BR-TRB-003    | TRB-TC-020, TRB-TC-FE-E2E-003                   |
| BR-TRB-004    | TRB-TC-SEC-001, TRB-TC-SEC-003, TRB-TC-SEC-004  |

### B. Test File Locations

| Test File                                  | Location                                                                                   |
| ------------------------------------------ | ------------------------------------------------------------------------------------------ |
| `TourRequestServiceImplTest.java`          | `src/test/java/com/ventourkids/features/booking/`                                        |
| `BookingServiceImplTest.java`              | `src/test/java/com/ventourkids/features/booking/`                                        |
| `ContractServiceImplTest.java`             | `src/test/java/com/ventourkids/features/booking/`                                        |
| `TourRequestControllerSecurityTest.java`   | `src/test/java/com/ventourkids/features/booking/`                                        |
| `TourRequestFlowIntegrationTest.java`      | `src/test/java/com/ventourkids/features/booking/`                                        |
| `TourRequestStatusBadge.test.tsx`          | `src/features/tour-request/components/__tests__/`                                         |
| `TourRequestForm.test.tsx`                 | `src/features/tour-request/pages/__tests__/`                                              |
| `trb-full-flow.spec.ts`                    | `e2e/`                                                                                    |

### C. mvnw Commands

```bash
# Chạy chỉ TRB tests
./mvnw test -Dtest="TourRequest*Test,BookingServiceImpl*,Contract*Test"

# Chạy tất cả tests với coverage
./mvnw verify

# Chạy integration tests
./mvnw test -Dtest="*IntegrationTest" -Dspring.profiles.active=test
```

---

*TDD Specification v1.1 — Tour Request & Booking (TRB) — KTBMS-BOOKING-TDD-001*
*Cập nhật 2026-06-30: Align với Spring Boot 3 + JPA codebase, schema V13, error code format TRB_*.*
