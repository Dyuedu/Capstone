# KTBMS-OPPLAN-TDD-001 — Backend Test Cases
# Operation Plan Creation and Roster Sync Flow

> ⚠ **LỖI THỜI MỘT PHẦN (cập nhật 2026-07-29).** `TC-006/007/008` test đồng bộ sang bảng **`operation_plan_students`** — bảng này **đã bị DROP (V37)**, code KHÔNG còn tham chiếu (roster gắn thẳng `operation_plan_id`; xếp học sinh vào xe qua `operation_vehicle_rosters`). 3 TC đó mô tả hành vi không còn tồn tại → **refactor sang F2** hoặc bỏ. TC-001..005 (tạo stub + gate CONFIRMED) vẫn đúng. Plan core đã code đầy đủ — test hành vi lifecycle/seed/ready xem `TDD-002` (`EDS-002` v2.0). Xem `TDD-000 §3` + `EDS-000 §7`.

**Document ID:** `KTBMS-OPPLAN-TDD-001`
**Version:** `1.0`
**Date:** `2026-07-13`
**Status:** `Draft`
**Standard:** ISO/IEC/IEEE 29119-3:2021 — Software Testing Part 3: Test Documentation
**Author:** `Codex — AI-assisted engineering agent`
**Reviewed by:** `[ ] Tech Lead — Pending`
**DPO Sign-off:** `[ ] Pending`
**Approved by:** `[ ] Pending`
**Classification:** `Internal — Confidential`

**References:**
- `04-Implement/operation-plan/KTBMS-OPPLAN-EDS-001_Backend.md`
- `03-Design/ADR/ADR-10.md`
- `02-Requirement/business_rule.md`
- `02-Requirement/traceability_matrix.md`
- Existing code under `05-Development/ventourkid-api`

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-07-13 | Codex | Khởi tạo TDD spec cho operation plan creation + roster sync |

---

## 1. Thông tin Module

| Field | Value |
|-------|-------|
| **Feature / Gap ID** | `GAP-OPPLAN-001` |
| **Module** | `Operation Plan — Backend` |
| **Spec gốc** | `KTBMS-OPPLAN-EDS-001` |
| **Priority** | 🔴 P0 |
| **Sprint** | `TBD` |
| **Milestone** | `Operation Planning / Tracking enablement` |
| **Data Classification** | `Sensitive-PII adjacent` |
| **Compliance Scope** | `Nghị định 13/2023/NĐ-CP`, BR-65 |
| **Upstream Dependencies** | `Booking`, `Contract`, `Roster Import` |
| **Downstream Consumers** | `Parent Trip Links`, `Tracking`, `Attendance`, `Media` |

### 1.1 AI Generation Context (CASE 2.0)

| Field | Value |
|-------|-------|
| **AI Assisted?** | `Yes` |
| **Constraint Source** | `ADR-10 §AI Prompt Constraint`, `KTBMS-OPPLAN-EDS-001 §17` |
| **Constraints Injected** | Idempotent plan ensure; all confirm paths create plan; roster sync only after confirmed booking; no raw PII copied/logged |
| **Model** | `Codex GPT-5` |
| **Trust Level** | `T2 → T3 pending Red Gate` |

---

## 2. Logic Issues Resolved

| # | Spec gốc (sai / thiếu) | Thực tế (schema / policy) | Fix áp dụng trong test |
|---|------------------------|---------------------------|------------------------|
| L1 | Plan creation documented as handoff after confirmation but only temporary contract finalize path calls it | `BookingServiceImpl.confirm()` currently transitions to `CONFIRMED` without plan creation | Tests require both confirm paths to call `ensureForConfirmedBooking` |
| L2 | `OperationPlanService.createForConfirmedBooking` returns `void` | Roster sync needs `operation_plan.id` | Tests require `ensureForConfirmedBooking` to return existing or newly saved `OperationPlan` |
| L3 | Roster import stores booking rows only | Schema already has `operation_plan_students` and unique `(operation_plan_id, roster_student_id)` | Tests require sync after `SUCCESS`/`PARTIAL_SUCCESS` |
| L4 | Re-import replacement can mark old roster rows deleted | Ops mappings may be referenced by tracking/attendance later | Tests require missing mappings to become `WITHDRAWN`, not deleted |
| L5 | Parent/tracking can be tempted to use long-lived parent-child link | ADR-10 requires trip-scoped authorization | Tests document future authorization guard using `parent_trip_links × operation_plan_students` |

---

## 3. Test Design Specification (TDS)

### TDS-01 — Scope / Phạm vi

```text
Operation Plan Creation + Roster Sync covers:
├── Service unit tests
│   ├── OperationPlanServiceImpl
│   ├── ContractServiceImpl finalize side effect
│   ├── BookingServiceImpl confirm side effect
│   └── OperationPlanRosterSyncService
├── Repository/JPA tests
│   ├── operation_plans booking_id unique
│   └── operation_plan_students plan/student unique
└── Integration tests
    ├── confirm booking creates plan
    └── roster import creates plan-student mappings
```

### TDS-02 — Test Basis / Cơ sở Kiểm thử

| Source | Items Derived |
|--------|---------------|
| `business_rule.md BR-30` | Plan exists only for confirmed tour instance |
| `business_rule.md BR-31` | Plan-student mapping is foundation for attendance list |
| `business_rule.md BR-55` | Final roster/student count before lock |
| `business_rule.md BR-65` | Sensitive changes require audit |
| `business_rule.md BR-117/118` | Booking transition and history integrity |
| `traceability_matrix.md UC-OPS-02` | Create Operation Plan |
| `traceability_matrix.md UC-SCH-03` | Upload Student Roster |
| `ADR-10` | Idempotent ensure + roster sync decision |

### TDS-03 — Test Conditions and Coverage Items

| Condition ID | Test Condition | Coverage Item | Test Cases |
|--------------|----------------|---------------|------------|
| `OP-COND-001` | Existing plan is returned without duplicate insert | `OperationPlanServiceImpl.ensureForConfirmedBooking` | `OPPLAN-TC-001` |
| `OP-COND-002` | Missing plan is created as `PENDING_PLANNING` | `OperationPlanServiceImpl.ensureForConfirmedBooking` | `OPPLAN-TC-002` |
| `OP-COND-003` | Sales temporary finalize confirms booking and ensures plan | `ContractServiceImpl.finalizeSignedContract` | `OPPLAN-TC-003` |
| `OP-COND-004` | Tour Manager confirm ensures plan | `BookingServiceImpl.confirm` | `OPPLAN-TC-004` |
| `OP-COND-005` | Roster import rejects non-confirmed booking | `RosterImportService.startImport` | `OPPLAN-TC-005` |
| `OP-COND-006` | Successful roster import syncs registered students | `OperationPlanRosterSyncService` | `OPPLAN-TC-006` |
| `OP-COND-007` | Replacement import marks missing students withdrawn | `OperationPlanRosterSyncService` | `OPPLAN-TC-007` |
| `OP-COND-008` | No raw PII copied into operation plan mapping | `OperationPlanStudent` | `OPPLAN-TC-008` |
| `OP-COND-009` | Parent tracking authorization needs active trip link + registered student | `ParentTripLinkService` future guard | `OPPLAN-TC-SEC-001` |

### TDS-04 — Test Techniques

| Technique | Applied To | Rationale |
|-----------|------------|-----------|
| State Transition Testing | Booking `CONFIRMED`, OperationPlan status | Validates BR-30/117 |
| Equivalence Partitioning | Existing vs missing plan | Ensures idempotent branch coverage |
| Error Guessing | Missing plan, non-confirmed booking, duplicate mapping | Captures likely integration bugs |
| Data Integrity Testing | Unique constraints and no hard delete | Protects tracking/attendance references |

### TDS-05 — Test Data Requirements

| Fixture ID | Type | Value / Logic | Mục đích |
|------------|------|---------------|----------|
| `FX-OP-001` | Java entity | Booking `ACCEPTED`, accepted `BookingVersion`, signed contract | Sales finalize path |
| `FX-OP-002` | Java entity | Booking `CONTRACT_APPROVED`, approved contract | Tour Manager confirm path |
| `FX-OP-003` | Java entity | Existing `OperationPlan` for booking | Idempotency |
| `FX-OP-004` | Java entity | Three active `BookingRosterStudent` rows | Roster sync |
| `FX-OP-005` | Java entity | Existing plan-student row not in replacement roster | `WITHDRAWN` behavior |

---

## 4. Test Case Specification

### Props Isolation Boilerplate (CASE 2.0)

```java
private Booking bookingWithStatus(BookingStatus status) {
    Booking booking = new Booking();
    booking.setId(UUID.randomUUID());
    booking.setStatus(status);
    booking.setDesiredTourDate(LocalDate.now().plusDays(30));
    booking.setExpectedStudentCount(30);
    return booking;
}

private OperationPlan planFor(UUID bookingId, UUID bookingVersionId) {
    OperationPlan plan = new OperationPlan();
    plan.setId(UUID.randomUUID());
    plan.setBookingId(bookingId);
    plan.setBookingVersionId(bookingVersionId);
    plan.setStatus(OperationPlanStatus.PENDING_PLANNING);
    return plan;
}
```

### OPPLAN-TC-001 — Existing plan is returned idempotently

**Severity:** `CRITICAL`
**Feature Under Test:** `OperationPlanServiceImpl.ensureForConfirmedBooking()`
**Test File:** `OperationPlanServiceImplTest.java`
**TDD Phase:** 🟢 GREEN
**Condition Ref:** `OP-COND-001`
**Oracle Source:** `ADR-10 §Decision`, `BR-30`

**Preconditions:**
- `operationPlanRepository.findByBookingId(bookingId)` returns an existing plan.

**Test Steps:**
1. Arrange existing plan for `bookingId`.
2. Call `ensureForConfirmedBooking(bookingId, bookingVersionId)`.
3. Assert returned object is the existing plan.

**Expected Result (PASS):**
- `operationPlanRepository.save(...)` is never called.
- No duplicate row is attempted.

**Expected Result (FAIL):**
- Service inserts a second plan or returns `void`.

**Current Status:** 🟢 Passing — implemented 2026-07-13

---

### OPPLAN-TC-002 — Missing plan is created with PENDING_PLANNING

**Severity:** `CRITICAL`
**Feature Under Test:** `OperationPlanServiceImpl.ensureForConfirmedBooking()`
**Test File:** `OperationPlanServiceImplTest.java`
**TDD Phase:** 🟢 GREEN
**Condition Ref:** `OP-COND-002`
**Oracle Source:** `ADR-10`, `BR-30`

**Preconditions:**
- `findByBookingId(bookingId)` returns empty.

**Test Steps:**
1. Call `ensureForConfirmedBooking`.
2. Capture saved plan.
3. Assert fields.

**Expected Result (PASS):**
- Saved plan has `bookingId`, `bookingVersionId`, `status=PENDING_PLANNING`.
- Returned plan is the saved plan.

**Current Status:** 🟢 Passing — implemented 2026-07-13

---

### OPPLAN-TC-003 — Sales finalize path confirms and ensures plan

**Severity:** `HIGH`
**Feature Under Test:** `ContractServiceImpl.finalizeSignedContract()`
**Test File:** `ContractServiceImplTest.java`
**TDD Phase:** 🟢 GREEN
**Condition Ref:** `OP-COND-003`
**Oracle Source:** `ADR-10`, temporary booking flow note in code

**Preconditions:**
- Contract has signed document.
- Booking is `ACCEPTED`.

**Test Steps:**
1. Call `finalizeSignedContract`.
2. Verify contract becomes `APPROVED`.
3. Verify booking transition event `TOUR_CONFIRMED`.
4. Verify `operationPlanService.ensureForConfirmedBooking(bookingId, bookingVersionId)` called once.

**Expected Result (PASS):**
- Existing test expectation is updated from `createForConfirmedBooking` to `ensureForConfirmedBooking`.

**Current Status:** 🟢 Passing — implemented 2026-07-13

---

### OPPLAN-TC-004 — Tour Manager confirm path ensures plan

**Severity:** `CRITICAL`
**Feature Under Test:** `BookingServiceImpl.confirm()`
**Test File:** `BookingServiceImplTest.java`
**TDD Phase:** 🟢 GREEN
**Condition Ref:** `OP-COND-004`
**Oracle Source:** `BR-13`, `BR-30`, `ADR-10`

**Preconditions:**
- Booking is `CONTRACT_APPROVED`.
- Latest booking version has an approved contract.

**Test Steps:**
1. Call `bookingService.confirm(bookingId, tourManagerProfileId, actorAccountId)`.
2. Verify state machine transition to `CONFIRMED`.
3. Verify booking saved.
4. Verify `operationPlanService.ensureForConfirmedBooking(bookingId, latestVersionId)` called once.

**Expected Result (PASS):**
- Confirmed booking always has operation plan handoff.

**Expected Result (FAIL):**
- Booking becomes `CONFIRMED` but no operation plan is created.

**Current Status:** 🟢 Passing — implemented 2026-07-13

---

### OPPLAN-TC-005 — Roster import rejects non-confirmed booking

**Severity:** `CRITICAL`
**Legal:** `NĐ 13 child data minimization`
**Feature Under Test:** `RosterImportService.importRoster()`
**Test File:** `RosterImportServiceTest.java`
**TDD Phase:** 🟢 GREEN
**Condition Ref:** `OP-COND-005`
**Oracle Source:** `ADR-10`, `BR-30`, `BR-65`

**Preconditions:**
- Booking exists but status is `PENDING`, `IN_CONSULTATION`, `PROPOSAL_SENT`, or `ACCEPTED`.

**Test Steps:**
1. Attempt roster import.
2. Assert exception.
3. Assert denied audit is recorded.

**Expected Result (PASS):**
- Error code `ROSTER_BOOKING_NOT_CONFIRMED`.
- No `roster_import_batches`, `booking_roster_students`, or `operation_plan_students` rows are created.

**Current Status:** 🟢 Passing — implemented 2026-07-13

---

### OPPLAN-TC-006 — Successful roster import syncs active rows as REGISTERED

**Severity:** `CRITICAL`
**Feature Under Test:** `OperationPlanRosterSyncService.syncAfterSuccessfulImport()`
**Test File:** `OperationPlanRosterSyncServiceTest.java`
**TDD Phase:** 🟢 GREEN
**Condition Ref:** `OP-COND-006`
**Oracle Source:** `ADR-10`, `BR-31`, `BR-55`

**Preconditions:**
- Booking is `CONFIRMED`.
- Operation plan exists for the confirmed booking.
- Three active roster rows exist for booking.

**Test Steps:**
1. Call sync.
2. Assert three mappings exist.
3. Assert each mapping is `REGISTERED`.

**Expected Result (PASS):**
- One mapping per active roster row.
- No raw PII copied into `OperationPlanStudent`.

**Current Status:** 🟢 Passing — implemented 2026-07-13

---

### OPPLAN-TC-007 — Replacement import marks missing mappings WITHDRAWN

**Severity:** `HIGH`
**Feature Under Test:** `OperationPlanRosterSyncService.syncAfterSuccessfulImport()`
**Test File:** `OperationPlanRosterSyncServiceTest.java`
**TDD Phase:** 🟢 GREEN
**Condition Ref:** `OP-COND-007`
**Oracle Source:** `ADR-10`

**Preconditions:**
- Existing plan has mappings for students A, B, C.
- Active roster after replacement has A and B only.

**Test Steps:**
1. Run sync in `REPLACE` mode.
2. Assert A/B remain or become `REGISTERED`.
3. Assert C becomes `WITHDRAWN`.
4. Assert C row is not deleted.

**Expected Result (PASS):**
- Historical mapping survives for audit/tracking references.

**Current Status:** 🟢 Passing — implemented 2026-07-13

---

### OPPLAN-TC-008 — OperationPlanStudent does not store child PII

**Severity:** `HIGH`
**Legal:** `NĐ 13 data minimization`
**Feature Under Test:** `OperationPlanStudent` entity/schema
**Test File:** `OperationPlanStudentJpaMappingTest.java`
**TDD Phase:** 🟢 GREEN
**Condition Ref:** `OP-COND-008`
**Oracle Source:** `ADR-10`

**Preconditions:**
- JPA metamodel is available.

**Test Steps:**
1. Inspect `OperationPlanStudent` declared fields.
2. Assert only UUID/status/group/timestamps exist.
3. Assert no fields like `fullName`, `dateOfBirth`, `parentPhone`, `notes`.

**Expected Result (PASS):**
- Mapping table stays PII-free.

**Current Status:** 🟢 Passing — implemented 2026-07-13

---

## SECURITY TEST CASES

### OPPLAN-TC-SEC-001 — Parent tracking cannot bypass trip-scoped authorization

**Severity:** `CRITICAL`
**OWASP:** `A01:2021 — Broken Access Control`
**CWE:** `CWE-284 — Improper Access Control`
**Legal:** Child location privacy
**Feature Under Test:** `ParentTripLinkService` / future tracking authorization guard
**Test File:** `ParentTripLinkServiceTest.java` or `TrackingAuthorizationServiceTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `OP-COND-009`

**Preconditions:**
- Parent has a long-lived parent-child relationship or matching phone.
- No active `parent_trip_links` row exists for `operation_plan_id + roster_student_id`, or `operation_plan_students.participation_status=WITHDRAWN`.

**Test Steps:**
1. Attempt to fetch child trip tracking.
2. Assert access denied.
3. Assert denied access is audited if tracking endpoint exists.

**Expected Result (PASS = hệ thống an toàn):**
- `403 Forbidden` or domain exception.
- No raw telemetry returned.

**Expected Result (FAIL = lỗ hổng tồn tại):**
- Parent can view tracking from permanent child link or roster phone alone.

**Current Status:** 🔴 Not written

---

## INTEGRATION TEST CASES

### OPPLAN-TC-INT-001 — Confirmed booking creates operation plan exactly once

**Severity:** `CRITICAL`
**Feature Under Test:** `Full flow: approved contract → confirm booking → operation_plans`
**Test File:** `OperationPlanCreationIntegrationTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `OP-COND-004`

**Preconditions:**
- PostgreSQL test database or `@DataJpaTest` context.
- Seed booking, booking version, approved contract.

**Test Steps:**
1. Call `bookingService.confirm`.
2. Call it again or call `ensureForConfirmedBooking` again.
3. Query `operation_plans` by `booking_id`.

**Expected Result (PASS):**
- Exactly one row exists.
- Status is `PENDING_PLANNING`.

**DB Assertion:**
```java
assertThat(operationPlanRepository.findByBookingId(bookingId)).isPresent();
```

**Current Status:** 🔴 Not written

---

### OPPLAN-TC-INT-002 — Roster import creates operation plan student mappings

**Severity:** `CRITICAL`
**Feature Under Test:** `Full flow: confirmed booking → roster import → operation_plan_students`
**Test File:** `RosterOperationPlanSyncIntegrationTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `OP-COND-006`

**Preconditions:**
- Confirmed booking with operation plan.
- Synthetic roster upload file with two valid rows.

**Test Steps:**
1. Call roster import.
2. Query `booking_roster_students`.
3. Query `operation_plan_students`.

**Expected Result (PASS):**
- Two roster rows exist.
- Two `REGISTERED` operation-plan-student mappings exist.
- No PII is copied to the mapping table.

**Current Status:** 🔴 Not written

---

## 5. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN (commit) | 🔵 REFACTOR note |
|-------|-----------|------------------|-------------------|------------------|
| `OPPLAN-TC-001` | `OperationPlanServiceImplTest.java` | `[x]` | `2026-07-13 local` | — |
| `OPPLAN-TC-002` | `OperationPlanServiceImplTest.java` | `[x]` | `2026-07-13 local` | — |
| `OPPLAN-TC-003` | `ContractServiceImplTest.java` | `[x]` | `2026-07-13 local` | update method name |
| `OPPLAN-TC-004` | `BookingServiceImplTest.java` | `[x]` | `2026-07-13 local` | inject plan service |
| `OPPLAN-TC-005` | `RosterImportServiceTest.java` | `[x]` | `2026-07-13 local` | add roster gate |
| `OPPLAN-TC-006` | `OperationPlanRosterSyncServiceTest.java` | `[x]` | `2026-07-13 local` | new service |
| `OPPLAN-TC-007` | `OperationPlanRosterSyncServiceTest.java` | `[x]` | `2026-07-13 local` | withdrawal logic |
| `OPPLAN-TC-008` | `OperationPlanStudentJpaMappingTest.java` | `[x]` | `2026-07-13 local` | privacy guard |
| `OPPLAN-TC-SEC-001` | `TrackingAuthorizationServiceTest.java` | `[ ]` | `[ ]` | future tracking |

### 5.1 Red Gate Protocol (CASE 2.0 — GATE-2)

Before implementation, new service methods must be stubbed to throw:

```java
throw new UnsupportedOperationException("Not implemented — Red Phase stub");
```

All new tests must fail before production code is added. Any test that passes before implementation must be rewritten.

---

## 6. Entry / Exit Criteria

**Entry Criteria:**
- ADR-10 reviewed.
- EDS-001 accepted for implementation.
- Existing booking and roster tests pass before changes.

**Exit Criteria:**
- `./mvnw -q -DskipTests compile` passes.
- `./mvnw -q -Dtest='*OperationPlan*,*RosterImport*,*BookingService*,*ContractService*' test` passes.
- Confirmed bookings have exactly one operation plan.
- Successful roster import syncs operation plan students.

---

## 7. Rollback Plan

- Revert service wiring and restore old `createForConfirmedBooking` caller if needed.
- Keep valid `operation_plans` rows; they are harmless stubs.
- For bad plan-student sync, mark rows `WITHDRAWN` through corrective script and audit reason instead of hard deleting.

---

## 8. CASE 2.0 Anti-Pattern Detection

| Anti-pattern | Detection | Required Response |
|--------------|-----------|-------------------|
| AP-AI-002 Green-from-Birth | Test passes before implementation | Rewrite test with stronger assertions |
| AP-AI-004 Mock-only confidence | Only Mockito tests exist for DB uniqueness | Add JPA/integration test |
| AP-AI-007 PII leakage | Test/log contains raw child names or phone | Replace with synthetic masked/hash data |
| AP-AI-010 Hidden authorization bypass | Parent can view tracking through parent-child link only | Add trip-link + registered plan-student guard |
