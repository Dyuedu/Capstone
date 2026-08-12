# KTBMS-BOOKING-TDD-001 — Backend Test Cases

| Field | Value |
|---|---|
| **Document ID** | `KTBMS-BOOKING-TDD-001` |
| **Parent** | `KTBMS-BOOKING-TDD-000_Overview.md` |
| **Version** | `2.0` |
| **Date** | `2026-07-29` |
| **Spec gốc** | `KTBMS-BOOKING-EDS-001_Backend.md` (v2.0, reconciled) |

---

> ## ⚠ HIỆN TRẠNG CODE (2026-07-29) — cập nhật test theo code
> - **Hợp đồng (ADR-ALT-02):** test cho `ContractServiceImpl` phủ `createDraft`/`updateClauses`/`submitReview`(routing auto-approve/PENDING_REVIEW)/`approve`(→APPROVED_FOR_SIGNING)/`reject`(→DRAFT)/`attachSignedFile`(→SIGNED)/`finalizeSignedContract`(→booking CONFIRMED + seed Operation Plan). **Bỏ** test `submit()`/`approve→CONTRACT_APPROVED`/`BookingService.confirm()` (không còn trong code).
> - **State machine:** `BookingStateMachineImplTest` phủ đúng 10 event thật (SUBMIT/CLAIM/PROPOSAL_CREATED/ACCEPTED/REJECTED/EXPIRED/TOUR_CONFIRMED/TOUR_STARTED/TOUR_COMPLETED/CANCEL); assert ghi `AuditLog`, không phải `BookingStatusHistory`.
> - Thêm class test theo code mới: `ContractTemplateServiceTest`, `ContractExportServiceTest`, `ManagedSchoolServiceTest`. Chi tiết luồng alternative: `booking-alternative/KTBMS-BOOKING-ALT-TDD-001` (đã là luồng CHÍNH).
> - Các fixture/test dùng `CONTRACT_UPLOADED`/`CONTRACT_APPROVED`/`ContractStatus.SUBMITTED/APPROVED` là mô hình CŨ — cập nhật khi refactor.

## Test Fixtures (Java)

```java
package com.ventourkids.features.booking;

import com.ventourkids.features.booking.entity.*;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.UUID;

public class BookingTestFixtures {
    public static final UUID SCHOOL_REP_PROFILE_ID = UUID.fromString("11111111-0000-4000-8000-000000000001");
    public static final UUID SALES_STAFF_PROFILE_ID = UUID.fromString("22222222-0000-4000-8000-000000000002");
    public static final UUID TOUR_MANAGER_PROFILE_ID = UUID.fromString("33333333-0000-4000-8000-000000000003");
    public static final UUID BOOKING_ID = UUID.fromString("44444444-0000-4000-8000-000000000004");
    public static final UUID TOUR_PACKAGE_ID = UUID.fromString("55555555-0000-4000-8000-000000000005");

    public static Booking pendingBooking() {
        Booking b = new Booking();
        b.setId(BOOKING_ID);
        b.setSchoolRepresentativeProfileId(SCHOOL_REP_PROFILE_ID);
        b.setTourPackageId(TOUR_PACKAGE_ID);
        b.setStatus(BookingStatus.PENDING);
        b.setExpectedStudentCount(80);
        b.setDesiredTourDate(LocalDate.now().plusMonths(2));
        return b;
    }

    public static Booking inConsultationBooking() {
        Booking b = pendingBooking();
        b.setStatus(BookingStatus.IN_CONSULTATION);
        b.setSalesStaffProfileId(SALES_STAFF_PROFILE_ID);
        return b;
    }

    public static Booking acceptedBooking() {
        Booking b = inConsultationBooking();
        b.setStatus(BookingStatus.ACCEPTED);
        return b;
    }

    public static Booking contractUploadedBooking() {
        Booking b = acceptedBooking();
        b.setStatus(BookingStatus.CONTRACT_UPLOADED);
        return b;
    }

    public static Booking contractApprovedBooking() {
        Booking b = contractUploadedBooking();
        b.setStatus(BookingStatus.CONTRACT_APPROVED);
        return b;
    }

    public static BookingVersion sentVersion(Booking booking) {
        BookingVersion v = new BookingVersion();
        v.setId(UUID.randomUUID());
        v.setBooking(booking);
        v.setVersionNo(1);
        v.setNumberOfStudents(80);
        v.setPricePerStudent(new BigDecimal("850000"));
        v.setDepositAmount(new BigDecimal("20400000"));
        v.setPaymentDueDate(LocalDate.now().plusDays(30));
        v.setProposalValidUntil(LocalDate.now().plusDays(15));
        v.setPaymentTerms("30% đặt cọc, 70% trước ngày khởi hành 7 ngày");
        v.setStatus(BookingVersionStatus.SENT);
        return v;
    }

    public static BookingVersion acceptedVersion(Booking booking) {
        BookingVersion v = sentVersion(booking);
        v.setStatus(BookingVersionStatus.ACCEPTED);
        return v;
    }

    public static Contract submittedContract(BookingVersion version) {
        Contract c = new Contract();
        c.setId(UUID.randomUUID());
        c.setBookingVersion(version);
        c.setSignedDocumentId(UUID.randomUUID()); // đổi từ signedImageUrl — xem EDS-001 §5.2.1
        c.setStatus(ContractStatus.SUBMITTED);
        return c;
    }
}
```

---

## 1. Unit Tests — `BookingStateMachineImpl` (thực thi ADR-03 §4)

> Toàn bộ ma trận transition ADR-03 §4 PHẢI được test cả chiều "hợp lệ" (positive) và "không hợp lệ" (negative — mọi transition không có trong bảng).

### BKG-TC-001 — `DRAFT --submit--> PENDING` (actor SCHOOL_REPRESENTATIVE hoặc SALES_STAFF)

**Severity:** CRITICAL · **Oracle Source:** BR-02, ADR-03 §4 · **Test File:** `BookingStateMachineImplTest.java`

```java
@Test
void transition_draftToPending_withSchoolRepOrSalesStaff_shouldSucceedAndWriteHistory() {
    Booking booking = BookingTestFixtures.pendingBooking();
    booking.setStatus(BookingStatus.DRAFT);
    when(bookingStatusHistoryRepository.save(any())).thenAnswer(i -> i.getArgument(0));

    stateMachine.transition(booking, BookingTransitionEvent.SUBMIT,
        Set.of("SCHOOL_REPRESENTATIVE"), SCHOOL_REP_PROFILE_ID, null);

    assertThat(booking.getStatus()).isEqualTo(BookingStatus.PENDING);
    ArgumentCaptor<BookingStatusHistory> captor = ArgumentCaptor.forClass(BookingStatusHistory.class);
    verify(bookingStatusHistoryRepository).save(captor.capture());
    assertThat(captor.getValue().getFromStatus()).isEqualTo(BookingStatus.DRAFT);
    assertThat(captor.getValue().getToStatus()).isEqualTo(BookingStatus.PENDING);
}
```

### BKG-TC-002 — Transition không có trong bảng ADR-03 §4 → `BKG_INVALID_STATUS_TRANSITION`

**Severity:** CRITICAL · **Oracle Source:** BR-117, ADR-03 §4

```java
@Test
void transition_pendingDirectlyToConfirmed_shouldThrowInvalidTransition() {
    Booking booking = BookingTestFixtures.pendingBooking();

    AppException ex = assertThrows(AppException.class, () ->
        stateMachine.transition(booking, BookingTransitionEvent.CONFIRM_TOUR_INSTANCE,
            Set.of("TOUR_MANAGER"), TOUR_MANAGER_PROFILE_ID, null));

    assertThat(ex.getCode()).isEqualTo("BKG_INVALID_STATUS_TRANSITION");
    assertThat(ex.getStatus()).isEqualTo(HttpStatus.CONFLICT);
    assertThat(booking.getStatus()).isEqualTo(BookingStatus.PENDING); // không đổi
}
```

### BKG-TC-003 — Transition đúng nhưng sai actor role → `BKG_ACCESS_DENIED`

**Severity:** CRITICAL · **Oracle Source:** BR-12

```java
@Test
void transition_approveContract_withSalesStaffRole_shouldThrowAccessDenied() {
    Booking booking = BookingTestFixtures.contractUploadedBooking();

    AppException ex = assertThrows(AppException.class, () ->
        stateMachine.transition(booking, BookingTransitionEvent.CONTRACT_APPROVED,
            Set.of("SALES_STAFF"), SALES_STAFF_PROFILE_ID, null));

    assertThat(ex.getCode()).isEqualTo("BKG_ACCESS_DENIED");
    assertThat(booking.getStatus()).isEqualTo(BookingStatus.CONTRACT_UPLOADED); // không đổi
}
```

### BKG-TC-004 — `PROPOSAL_SENT --rejectProposal--> IN_CONSULTATION` (nhánh quay lui hợp lệ, không phải lỗi)

**Severity:** HIGH · **Oracle Source:** BR-110, workflow_booking.md state diagram

```java
@Test
void transition_proposalSentToInConsultation_onReject_shouldSucceed() {
    Booking booking = BookingTestFixtures.inConsultationBooking();
    booking.setStatus(BookingStatus.PROPOSAL_SENT);

    stateMachine.transition(booking, BookingTransitionEvent.PROPOSAL_REJECTED,
        Set.of("SCHOOL_REPRESENTATIVE"), SCHOOL_REP_PROFILE_ID, "Giá cao quá");

    assertThat(booking.getStatus()).isEqualTo(BookingStatus.IN_CONSULTATION);
}
```

### BKG-TC-005 — `CONTRACT_UPLOADED --rejectContract--> ACCEPTED` (nhánh quay lui hợp lệ)

**Severity:** HIGH · **Oracle Source:** BR-12, workflow_booking.md state diagram

```java
@Test
void transition_contractUploadedToAccepted_onTmReject_shouldSucceed() {
    Booking booking = BookingTestFixtures.contractUploadedBooking();

    stateMachine.transition(booking, BookingTransitionEvent.CONTRACT_REJECTED,
        Set.of("TOUR_MANAGER"), TOUR_MANAGER_PROFILE_ID, "Thiếu chữ ký trang 2");

    assertThat(booking.getStatus()).isEqualTo(BookingStatus.ACCEPTED);
}
```

### BKG-TC-006~012 — Toàn bộ transition còn lại trong bảng ADR-03 §4

> Lặp lại pattern BKG-TC-001 cho: `PENDING→IN_CONSULTATION` (claim, SALES_STAFF), `IN_CONSULTATION→PROPOSAL_SENT` (createProposal, SALES_STAFF, BR-08), `PROPOSAL_SENT→ACCEPTED` (acceptProposal, SCHOOL_REPRESENTATIVE), `ACCEPTED→CONTRACT_UPLOADED` (uploadContract, SALES_STAFF), `CONTRACT_UPLOADED→CONTRACT_APPROVED` (approveContract, TOUR_MANAGER), `CONTRACT_APPROVED→CONFIRMED` (confirmTourInstance, TOUR_MANAGER, BR-13), `DRAFT/PENDING/IN_CONSULTATION→CANCELLED` (cancel, 3 role). Mỗi test: given trạng thái nguồn đúng + actor đúng → assert trạng thái đích + `BookingStatusHistory` ghi đúng. **Trạng thái:** 🔴 RED — chưa implement.

---

## 2. Unit Tests — `BookingServiceImpl`

> Bổ sung sau lần duyệt tài liệu đầu tiên — thiếu hoàn toàn trong bản gốc dù `BookingServiceImpl` (`create`, `claim`, `confirm`, `cancel`, `findById`, `findAll`, `findHistory`) đã có 10 unit test thật trong `BookingServiceImplTest.java`. Ghi lại các case quan trọng nhất, không liệt kê từng test.

### BKG-TC-SVC-001 — `create()` với role `SCHOOL_REPRESENTATIVE` → persist + transition `SUBMIT` (BR-02)

**Severity:** HIGH · **Oracle Source:** BR-02, ADR-02

```java
@Test
void create_withSchoolRepresentativeRole_shouldPersistAndSubmit() {
    when(bookingRepository.save(any())).thenAnswer(i -> i.getArgument(0));

    BookingResponse response = bookingService.create(validCreateRequest(), SCHOOL_REP_PROFILE_ID,
            "SCHOOL_REPRESENTATIVE", ACTOR_ACCOUNT_ID);

    assertThat(response.schoolRepresentativeProfileId()).isEqualTo(SCHOOL_REP_PROFILE_ID);
}
```

### BKG-TC-SVC-002 — `create()` với role `TOUR_MANAGER` → `BKG_ACCESS_DENIED` (BR-02)

**Severity:** HIGH · **Oracle Source:** BR-02

### BKG-TC-SVC-003 — `claim()` gán `salesStaffProfileId` + transition `CLAIM`

**Severity:** HIGH · **Oracle Source:** ADR-03 §4

### BKG-TC-SVC-004 — `confirm()` khi phiên bản active chưa có contract `APPROVED` → `BKG_CONTRACT_NOT_APPROVED` (BR-13)

**Severity:** CRITICAL · **Oracle Source:** BR-13

### BKG-TC-SVC-005 — `findById()` — Sales Staff không sở hữu booking → `BKG_ACCESS_DENIED`; School Rep sở hữu → OK; Tour Manager → OK bất kể ownership (BR-49)

**Severity:** HIGH · **Oracle Source:** BR-49

**Bug phát hiện sau khi implement (bổ sung, không có ở bản gốc):** `assertOwnership()` ban đầu chỉ coi actor là chủ sở hữu khi `actorProfileId` khớp `salesStaffProfileId` — với booking **chưa ai claim** (`salesStaffProfileId == null`), điều kiện này luôn `false` với MỌI Sales Staff, kể cả người sắp claim nó. Hệ quả: Sales Staff thấy booking trong `findAll()` (hàng đợi, BKG-TC-SVC-006) nhưng bấm vào xem chi tiết lại bị `BKG_ACCESS_DENIED` — mâu thuẫn ngay trong luồng "xem hàng đợi → mở chi tiết → quyết định claim". Đã sửa: Sales Staff được xem (không phải sửa) booking nếu `salesStaffProfileId == null` HOẶC `== actorProfileId`; vẫn bị chặn nếu booking đã bị Sales Staff KHÁC claim.

```java
@Test
void findById_withSalesStaffOnUnclaimedBooking_shouldReturnBooking() {
    Booking booking = bookingWithStatus(BookingStatus.PENDING);
    booking.setSalesStaffProfileId(null);
    when(bookingRepository.findById(BOOKING_ID)).thenReturn(Optional.of(booking));

    BookingResponse response = bookingService.findById(BOOKING_ID, OTHER_SALES_STAFF_PROFILE_ID,
            Set.of("SALES_STAFF"));

    assertThat(response.id()).isEqualTo(BOOKING_ID);
}
```

### BKG-TC-SVC-006 — `findAll()` với role `SALES_STAFF` → phải query hàng đợi (claimed-by-me + unclaimed), KHÔNG được chỉ query `salesStaffProfileId = actorProfileId`

**Severity:** CRITICAL · **Oracle Source:** BR-49 (xem ghi chú "hàng đợi Sales Staff" trong `KTBMS-BOOKING-EDS-000_Overview.md` §2). Bug đã phát hiện khi implement: dùng `findBySalesStaffProfileId(actorProfileId)` (query cũ) sẽ không bao giờ match booking mới (`salesStaffProfileId IS NULL`), khiến không Sales Staff nào thấy được booking `PENDING` nào để claim. Test này khoá lại hành vi đúng.

```java
@Test
void findAll_withSalesStaff_shouldQueryClaimedByMeOrUnclaimed() {
    when(bookingRepository.findBySalesStaffProfileIdOrUnclaimed(SALES_STAFF_PROFILE_ID))
            .thenReturn(List.of(bookingWithStatus(BookingStatus.PENDING)));

    List<BookingResponse> result = bookingService.findAll(SALES_STAFF_PROFILE_ID, Set.of("SALES_STAFF"));

    assertThat(result).hasSize(1);
    verify(bookingRepository).findBySalesStaffProfileIdOrUnclaimed(SALES_STAFF_PROFILE_ID);
    verify(bookingRepository, never()).findBySalesStaffProfileId(any());
}
```

### BKG-TC-SVC-007 — `BookingActorResolver.resolve()` khi account có role booking-relevant nhưng không có profile tương ứng → `BKG_PROFILE_NOT_FOUND` (409), không phải NPE

**Severity:** CRITICAL · **Oracle Source:** phát hiện khi điều tra kịch bản "đổi role thủ công trong DB" — xem EDS-000 §10. Ngăn `actorProfileId == null` lan xuống các so sánh ownership (`assertOwnership`) gây `NullPointerException` mơ hồ (HTTP 500 không rõ nguyên nhân).

**Trạng thái toàn bộ §2:** 🟢 GREEN — đã implement, 10/10 test PASS (`BookingServiceImplTest.java`, xác nhận qua `./mvnw -q -o test -Dtest="com.ventourkids.features.booking.**"`, EXIT=0).

---

## 3. Unit Tests — `BookingVersionServiceImpl`

### BKG-TC-013 — `createProposal()` khi đã có version `SENT` → `BKG_PROPOSAL_ALREADY_ACTIVE`

**Severity:** CRITICAL · **Oracle Source:** BR-10

```java
@Test
void createProposal_whenActiveVersionExists_shouldThrow() {
    Booking booking = BookingTestFixtures.inConsultationBooking();
    when(bookingVersionRepository.findByBooking_IdAndStatus(BOOKING_ID, BookingVersionStatus.SENT))
        .thenReturn(Optional.of(BookingTestFixtures.sentVersion(booking)));

    CreateProposalRequest req = validProposalRequest();

    AppException ex = assertThrows(AppException.class, () ->
        bookingVersionService.createProposal(BOOKING_ID, req, SALES_STAFF_PROFILE_ID));

    assertThat(ex.getCode()).isEqualTo("BKG_PROPOSAL_ALREADY_ACTIVE");
    verify(bookingVersionRepository, never()).save(any());
}
```

### BKG-TC-014 — `createProposal()` khi `Booking.status = CONFIRMED` → `BKG_INVALID_STATUS_TRANSITION` (BR-08)

```java
@Test
void createProposal_whenBookingNotPendingOrInConsultation_shouldThrow() {
    Booking booking = BookingTestFixtures.contractApprovedBooking();
    booking.setStatus(BookingStatus.CONFIRMED);
    when(bookingRepository.findById(BOOKING_ID)).thenReturn(Optional.of(booking));

    AppException ex = assertThrows(AppException.class, () ->
        bookingVersionService.createProposal(BOOKING_ID, validProposalRequest(), SALES_STAFF_PROFILE_ID));

    assertThat(ex.getCode()).isEqualTo("BKG_INVALID_STATUS_TRANSITION");
}
```

### BKG-TC-015 — `accept()` khi `status = ACCEPTED` → chặn update (BR-112 immutability)

**Severity:** CRITICAL · **Oracle Source:** BR-112

```java
@Test
void accept_whenAlreadyAccepted_shouldThrowNotMutable() {
    Booking booking = BookingTestFixtures.acceptedBooking();
    BookingVersion version = BookingTestFixtures.acceptedVersion(booking);
    when(bookingVersionRepository.findById(version.getId())).thenReturn(Optional.of(version));

    AppException ex = assertThrows(AppException.class, () ->
        bookingVersionService.accept(version.getId(), SCHOOL_REP_PROFILE_ID));

    assertThat(ex.getCode()).isEqualTo("BKG_PROPOSAL_NOT_MUTABLE");
}
```

### BKG-TC-016 — `createProposal()` thiếu `paymentTerms` → `BKG_PROPOSAL_MISSING_FIELDS` (BR-09, Bean Validation)

```java
@Test
void createProposal_missingPaymentTerms_shouldFailValidation() {
    CreateProposalRequest req = validProposalRequest();
    req.setPaymentTerms(null);

    Set<ConstraintViolation<CreateProposalRequest>> violations = validator.validate(req);

    assertThat(violations).anyMatch(v -> v.getPropertyPath().toString().equals("paymentTerms"));
}
```

### BKG-TC-017 — `expireOverdueProposals()` — version SENT quá `proposalValidUntil` → VOID + booking quay `IN_CONSULTATION` (BVA boundary)

**Severity:** HIGH · **Oracle Source:** BR-110 · **Technique:** Boundary Value Analysis

```java
@Test
void expireOverdueProposals_whenValidUntilYesterday_shouldVoidAndRevertBookingStatus() {
    Booking booking = BookingTestFixtures.inConsultationBooking();
    booking.setStatus(BookingStatus.PROPOSAL_SENT);
    BookingVersion expired = BookingTestFixtures.sentVersion(booking);
    expired.setProposalValidUntil(LocalDate.now().minusDays(1)); // quá hạn 1 ngày
    when(bookingVersionRepository.findByStatusAndProposalValidUntilBefore(
        BookingVersionStatus.SENT, LocalDate.now())).thenReturn(List.of(expired));

    bookingVersionService.expireOverdueProposals();

    assertThat(expired.getStatus()).isEqualTo(BookingVersionStatus.VOID);
    assertThat(booking.getStatus()).isEqualTo(BookingStatus.IN_CONSULTATION);
}

@Test
void expireOverdueProposals_whenValidUntilToday_shouldNotExpireYet() {
    // BVA lower boundary: proposalValidUntil == today → chưa hết hạn, không nằm trong query "Before(today)"
    // Test khẳng định query repository dùng `< today` chứ không phải `<= today`
}
```

---

## 4. Unit Tests — `ContractServiceImpl`

> **Sửa lại sau khi test với DB thật (ADR-04 Amendment 2):** `upload()` (bắt buộc file ngay từ đầu) đã bị bỏ, thay bằng `createDraft()` (không cần file, sinh `content`) + `attachSignedFile()` (đính kèm/thay file, chỉ khi DRAFT). Các case dưới đây khớp `ContractServiceImplTest.java` thật.

### BKG-TC-018 — `createDraft()` khi đã có contract active (DRAFT/SUBMITTED/APPROVED) cho cùng version → `BKG_CONTRACT_ALREADY_ACTIVE`

**Severity:** CRITICAL · **Oracle Source:** ADR-04 §4

```java
@Test
void createDraft_whenActiveContractExists_shouldThrow() {
    BookingVersion version = BookingTestFixtures.acceptedVersion(BookingTestFixtures.acceptedBooking());
    when(contractRepository.existsByBookingVersion_IdAndStatusIn(version.getId(),
        List.of(ContractStatus.DRAFT, ContractStatus.SUBMITTED, ContractStatus.APPROVED)))
        .thenReturn(true);

    AppException ex = assertThrows(AppException.class, () ->
        contractService.createDraft(version.getId(), null, null, SALES_STAFF_PROFILE_ID, ACTOR_ACCOUNT_ID));

    assertThat(ex.getCode()).isEqualTo("BKG_CONTRACT_ALREADY_ACTIVE");
}
```

### BKG-TC-018b — `createDraft()` không có `contractTemplateId`/`content` → tự sinh nội dung từ `BookingVersion`/`Booking`

**Severity:** HIGH · **Oracle Source:** ADR-04 Amendment 2 — mục tiêu "sinh nội dung từ booking → in → ký tay → scan"

```java
@Test
void createDraft_withoutContentOrTemplate_shouldAutoGenerateFromBookingAndVersion() {
    Booking booking = bookingWithStatus(BookingStatus.ACCEPTED);
    booking.setTargetGrade("Khối 4");
    BookingVersion version = versionOf(booking);
    version.setNumberOfStudents(80);
    version.setPricePerStudent(BigDecimal.valueOf(850000));
    when(bookingVersionRepository.findById(BOOKING_VERSION_ID)).thenReturn(Optional.of(version));
    when(contractRepository.existsByBookingVersion_IdAndStatusIn(any(), any())).thenReturn(false);
    when(contractRepository.save(any())).thenAnswer(i -> i.getArgument(0));

    ContractResponse response = contractService.createDraft(BOOKING_VERSION_ID, null, null,
            SALES_STAFF_PROFILE_ID, ACTOR_ACCOUNT_ID);

    assertThat(response.content()).contains("Khối 4").contains("80").contains("850000");
}
```

### BKG-TC-018c — `attachSignedFile()` khi Contract không còn DRAFT → `BKG_CONTRACT_NOT_DRAFT`

**Severity:** HIGH · **Oracle Source:** ADR-04 Amendment 2 — chỉ cho phép đính kèm/thay file khi còn DRAFT

```java
@Test
void attachSignedFile_whenContractNotDraft_shouldThrow() {
    Contract contract = new Contract();
    contract.setId(CONTRACT_ID);
    contract.setStatus(ContractStatus.SUBMITTED);
    when(contractRepository.findById(CONTRACT_ID)).thenReturn(Optional.of(contract));

    AppException ex = assertThrows(AppException.class, () ->
        contractService.attachSignedFile(CONTRACT_ID, pdfFile(), SALES_STAFF_PROFILE_ID, ACTOR_ACCOUNT_ID));

    assertThat(ex.getCode()).isEqualTo("BKG_CONTRACT_NOT_DRAFT");
}
```

### BKG-TC-019 — `submit()` khi `signedDocumentId == null` → `BKG_CONTRACT_MISSING_FILE` (BR-11)

```java
@Test
void submit_whenNoSignedFile_shouldThrow() {
    Contract contract = new Contract();
    contract.setStatus(ContractStatus.DRAFT);
    contract.setSignedDocumentId(null); // đổi từ signedImageUrl — xem EDS-001 §5.2.1
    when(contractRepository.findById(any())).thenReturn(Optional.of(contract));

    AppException ex = assertThrows(AppException.class, () ->
        contractService.submit(contract.getId(), SALES_STAFF_PROFILE_ID));

    assertThat(ex.getCode()).isEqualTo("BKG_CONTRACT_MISSING_FILE");
}
```

### BKG-TC-020 — `approve()` bởi đúng Tour Manager → `Contract.status=APPROVED`, `Booking.status=CONTRACT_APPROVED`

**Severity:** CRITICAL · **Oracle Source:** BR-12, ADR-04

```java
@Test
void approve_byTourManager_shouldSetApprovedAndTransitionBooking() {
    Booking booking = BookingTestFixtures.contractUploadedBooking();
    BookingVersion version = BookingTestFixtures.acceptedVersion(booking);
    Contract contract = BookingTestFixtures.submittedContract(version);
    when(contractRepository.findById(contract.getId())).thenReturn(Optional.of(contract));

    contractService.approve(contract.getId(), TOUR_MANAGER_PROFILE_ID);

    assertThat(contract.getStatus()).isEqualTo(ContractStatus.APPROVED);
    assertThat(contract.getReviewedByTourManagerProfileId()).isEqualTo(TOUR_MANAGER_PROFILE_ID);
    assertThat(booking.getStatus()).isEqualTo(BookingStatus.CONTRACT_APPROVED);
}
```

### BKG-TC-021 — `confirmTourInstance()` khi `Contract.status != APPROVED` → `BKG_CONTRACT_NOT_APPROVED` (BR-13)

```java
@Test
void confirm_whenContractNotApproved_shouldThrow() {
    Booking booking = BookingTestFixtures.contractUploadedBooking(); // contract chưa approved
    when(bookingRepository.findById(BOOKING_ID)).thenReturn(Optional.of(booking));

    AppException ex = assertThrows(AppException.class, () ->
        bookingService.confirm(BOOKING_ID, TOUR_MANAGER_PROFILE_ID));

    assertThat(ex.getCode()).isEqualTo("BKG_CONTRACT_NOT_APPROVED");
}
```

---

## 5. Security Test Cases

> `@SpringBootTest` + `MockMvc`. Response assertion PHẢI check **body** (không phải HTTP status) cho 401/403/500, theo convention `GlobalExceptionHandler` (§ đã xác nhận qua audit backend).

### BKG-TC-SEC-001 — Sales Staff gọi `PATCH /contracts/:id/approve` → body `BKG_ACCESS_DENIED`, status 403

```java
@Test
void approveContract_withSalesStaffRole_shouldReturnAccessDeniedInBody() throws Exception {
    mockMvc.perform(patch("/api/v1/contracts/{id}/approve", CONTRACT_ID)
            .header("Authorization", "Bearer " + salesStaffJwt))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$.code").value("BKG_ACCESS_DENIED"))
        .andExpect(jsonPath("$.status").value(403));
}
```

### BKG-TC-SEC-002 — Không có JWT → `AUTH_INVALID_TOKEN`

```java
@Test
void anyBookingEndpoint_withoutJwt_shouldReturnAuthInvalidToken() throws Exception {
    mockMvc.perform(post("/api/v1/bookings").contentType(MediaType.APPLICATION_JSON).content("{}"))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$.code").value("AUTH_INVALID_TOKEN"));
}
```

### BKG-TC-SEC-003 — Sales Staff xem booking KHÔNG được assign cho mình → `BKG_ACCESS_DENIED` (BR-49)

```java
@Test
void getBooking_withUnassignedSalesStaff_shouldReturnAccessDenied() throws Exception {
    mockMvc.perform(get("/api/v1/bookings/{id}", OTHER_SALES_BOOKING_ID)
            .header("Authorization", "Bearer " + salesStaffJwt))
        .andExpect(status().isOk())
        .andExpect(jsonPath("$.code").value("BKG_ACCESS_DENIED"));
}
```

### BKG-TC-SEC-004 — School Rep gọi `PATCH /contracts/:id/approve` → `BKG_ACCESS_DENIED` (chỉ TOUR_MANAGER)

### BKG-TC-SEC-005 — Tour Manager gọi `POST /bookings/:id/versions` (tạo proposal) → `BKG_ACCESS_DENIED` (chỉ SALES_STAFF)

### BKG-TC-SEC-006~008 — Tương tự cho `claim`, `acceptProposal` (chỉ SCHOOL_REPRESENTATIVE), `confirmTourInstance` (chỉ TOUR_MANAGER)

> Pattern giống BKG-TC-SEC-001, thay endpoint + role sai tương ứng. **Trạng thái:** 🔴 RED.

---

## 6. Integration Test Cases (`@SpringBootTest`)

### BKG-TC-INT-001 — Full flow: create → claim → propose → accept → upload → submit → approve → confirm

**Severity:** HIGH · **Test File:** `BookingFlowIntegrationTest.java`

```java
@Test
@Transactional
void fullBookingFlow_shouldPersistCorrectlyAtEachStep() throws Exception {
    // Step 1: School Rep tạo booking
    String createJson = """
        {"tourPackageId":"%s","expectedStudentCount":80,"targetGrade":"Lớp 4","desiredTourDate":"%s"}
        """.formatted(TOUR_PACKAGE_ID, LocalDate.now().plusMonths(2));
    String bookingId = JsonPath.read(
        mockMvc.perform(post("/api/v1/bookings").header("Authorization", "Bearer " + schoolRepJwt)
                .contentType(MediaType.APPLICATION_JSON).content(createJson))
            .andExpect(status().isCreated())
            .andReturn().getResponse().getContentAsString(), "$.data.id");
    assertThat(bookingRepository.findById(UUID.fromString(bookingId)).orElseThrow().getStatus())
        .isEqualTo(BookingStatus.PENDING);

    // Step 2: Sales claims
    mockMvc.perform(patch("/api/v1/bookings/{id}/claim", bookingId)
            .header("Authorization", "Bearer " + salesStaffJwt))
        .andExpect(jsonPath("$.data.status").value("IN_CONSULTATION"));

    // Step 3: Sales creates proposal
    String versionId = JsonPath.read(
        mockMvc.perform(post("/api/v1/bookings/{id}/versions", bookingId)
                .header("Authorization", "Bearer " + salesStaffJwt)
                .contentType(MediaType.APPLICATION_JSON)
                .content(validProposalJson()))
            .andExpect(status().isCreated())
            .andReturn().getResponse().getContentAsString(), "$.data.id");
    assertThat(bookingRepository.findById(UUID.fromString(bookingId)).orElseThrow().getStatus())
        .isEqualTo(BookingStatus.PROPOSAL_SENT);

    // Step 4: School Rep accepts
    mockMvc.perform(patch("/api/v1/booking-versions/{id}/accept", versionId)
            .header("Authorization", "Bearer " + schoolRepJwt))
        .andExpect(jsonPath("$.data.status").value("ACCEPTED"));

    // Step 5: Sales uploads + submits contract
    String contractId = uploadAndSubmitContract(versionId, salesStaffJwt);
    assertThat(bookingRepository.findById(UUID.fromString(bookingId)).orElseThrow().getStatus())
        .isEqualTo(BookingStatus.CONTRACT_UPLOADED);

    // Step 6: Tour Manager approves + confirms
    mockMvc.perform(patch("/api/v1/contracts/{id}/approve", contractId)
            .header("Authorization", "Bearer " + tourManagerJwt))
        .andExpect(jsonPath("$.data.status").value("APPROVED"));
    mockMvc.perform(patch("/api/v1/bookings/{id}/confirm", bookingId)
            .header("Authorization", "Bearer " + tourManagerJwt))
        .andExpect(jsonPath("$.data.status").value("CONFIRMED"));

    // Verify BR-118: full history log
    List<BookingStatusHistory> history = bookingStatusHistoryRepository
        .findByBooking_IdOrderByOccurredAtAsc(UUID.fromString(bookingId));
    assertThat(history).extracting("toStatus").containsExactly(
        BookingStatus.PENDING, BookingStatus.IN_CONSULTATION, BookingStatus.PROPOSAL_SENT,
        BookingStatus.ACCEPTED, BookingStatus.CONTRACT_UPLOADED,
        BookingStatus.CONTRACT_APPROVED, BookingStatus.CONFIRMED);
}
```

### BKG-TC-INT-002 — DB race condition: 2 request tạo proposal đồng thời cho cùng booking → chỉ 1 thành công (BR-10)

```java
@Test
void concurrentCreateProposal_onlyOneShouldSucceed() throws Exception {
    // Dùng @Version optimistic lock trên Booking (ADR-02 §5.3) —
    // request thứ 2 phải nhận ObjectOptimisticLockingFailureException → map sang BKG_PROPOSAL_ALREADY_ACTIVE
    ExecutorService executor = Executors.newFixedThreadPool(2);
    List<Future<Integer>> results = executor.invokeAll(List.of(
        () -> callCreateProposal(bookingId, salesStaffJwt).getStatus(),
        () -> callCreateProposal(bookingId, salesStaffJwt).getStatus()
    ));
    long successCount = results.stream().filter(f -> unchecked(f::get) == 201).count();
    assertThat(successCount).isEqualTo(1);
}
```

### BKG-TC-INT-003 — Reject contract quay `Booking.status` về `ACCEPTED`, Sales upload lại thành công (multiple Contract records cho cùng version)

```java
@Test
void rejectThenReupload_shouldCreateNewContractRecordKeepingHistory() throws Exception {
    // Contract #1 SUBMITTED → TM reject → status REJECTED, booking quay ACCEPTED
    // Contract #2 tạo mới (KHÔNG update lại #1) cho cùng bookingVersionId → upload/submit/approve thành công
    // Assert: contractRepository.findByBookingVersion_Id(versionId) trả về 2 record, #1 REJECTED, #2 APPROVED
}
```

---
*TDD-001 Backend v1.0 — Booking Feature, tạo 2026-07-02. Xem `KTBMS-BOOKING-TDD-000_Overview.md` cho Red Gate Protocol và Entry/Exit Criteria chung.*
