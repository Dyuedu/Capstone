# KTBMS-DESTINATION-TDD-001 — Backend Test Cases

| Field | Value |
| --------------- | ---------------------------------------- |
| **Document ID** | `KTBMS-DESTINATION-TDD-001` |
| **Parent** | `KTBMS-DESTINATION-TDD-000_Overview.md` |
| **Applies to** | `05-Development/ventourkid-api` |

---

## Test Fixtures

```java
// ═══════════════════════════════════════════════════════════
// CASE 2.0 — Props Isolation Pattern
// Mỗi test dùng factory riêng, KHÔNG share mutable state giữa test case.
// ═══════════════════════════════════════════════════════════

private static final UUID ACTOR_ACCOUNT_ID = UUID.fromString("00000000-0000-0000-0000-0000000000a1");

private Destination makeDestination(DestinationStatus status) {
    Destination d = new Destination();
    d.setId(UUID.randomUUID());
    d.setName("Bảo tàng Dân tộc học Việt Nam"); // khớp FX-001 (TDD-000 §3 TDS-05)
    d.setAddress("Nguyễn Văn Huyên, Cầu Giấy, Hà Nội");
    d.setContactFullName("Nguyễn Văn A");
    d.setPhone("0912345678");
    d.setEmail("contact@vme.org.vn");
    d.setStatus(status);
    d.setCreatedAt(Instant.now());
    d.setUpdatedAt(Instant.now());
    return d;
}

private CreateDestinationRequest makeCreateRequest(java.util.function.Consumer<CreateDestinationRequest> overrides) {
    CreateDestinationRequest req = new CreateDestinationRequest();
    req.setName("Bảo tàng Dân tộc học Việt Nam");
    req.setAddress("Nguyễn Văn Huyên, Cầu Giấy, Hà Nội");
    req.setContactFullName("Nguyễn Văn A");
    req.setPhone("0912345678");
    req.setEmail("contact@vme.org.vn");
    if (overrides != null) overrides.accept(req);
    return req;
}
```

---

### DST-TC-001 — `create()` tạo destination mới với status mặc định ACTIVE

**Severity:** `HIGH`
**Feature Under Test:** `DestinationServiceImpl.create()`
**Test File:** `src/test/java/com/ventourkids/management/destination/service/DestinationServiceImplTest.java`
**TDD Phase:** 🔴 RED — chưa implement
**Condition Ref:** `TC-COND-001`
**Oracle Source:** `ADR-06 §Decision` (status mặc định ACTIVE) ← giá trị kỳ vọng lấy trực tiếp từ ADR, không phải AI assumption

**Preconditions:**
- `DestinationRepository.save()` mock trả về entity đã gán `id`

**Test Steps:**
1. Arrange: `CreateDestinationRequest req = makeCreateRequest(null)`
2. Act: `DestinationResponse res = service.create(req, ACTOR_ACCOUNT_ID)`
3. Assert: `res.status() == DestinationStatus.ACTIVE`, `res.name().equals(req.getName())`

**Expected Result (PASS):** `DestinationResponse` trả về với `status=ACTIVE`, `id` không null; `DestinationRepository.save()` được gọi đúng 1 lần với entity có `status=ACTIVE`.

**Expected Result (FAIL):** `status` khác `ACTIVE`, hoặc field bị thiếu/null không đúng request.

**Current Status:** 🔴 Not written
**Implementation Note:** `DestinationServiceImpl.create()` PHẢI set `status = DestinationStatus.ACTIVE` tường minh trước khi save, KHÔNG dựa vào default value của entity field (dễ vỡ nếu entity đổi default sau này).

---

### DST-TC-002 — `create()` reject khi thiếu `name` (Bean Validation)

**Severity:** `MEDIUM`
**Feature Under Test:** `POST /api/v1/destinations` (Controller layer — Bean Validation, KHÔNG phải Service)
**Test File:** `src/test/java/com/ventourkids/management/destination/controller/DestinationControllerTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-002`
**Oracle Source:** `KTBMS-DESTINATION-EDS-001 §8.2` (`@NotBlank` trên `name`)

**Preconditions:**
- MockMvc setup với `DestinationController`, security context có authority `DESTINATION_MANAGE` (FX-003)

**Test Steps:**
1. Arrange: JSON body `{"address": "..."}`  (thiếu `name`)
2. Act: `mockMvc.perform(post("/api/v1/destinations")...)`
3. Assert: response status 400, body `code=DST_VALIDATION_FAILED`, `details[0].field="name"`

**Expected Result (PASS):** HTTP 400, `DST_VALIDATION_FAILED`.
**Expected Result (FAIL):** Request được chấp nhận (status khác 400) hoặc lỗi generic 500 thay vì validation error rõ ràng.

**Current Status:** 🔴 Not written
**Implementation Note:** Dùng `@NotBlank` trên `CreateDestinationRequest.name` + `@Valid` trên controller param — để Spring tự trả 400, không tự viết validation thủ công trong service.

---

### DST-TC-003 — `deactivate()` chuyển ACTIVE → INACTIVE, publish event

**Severity:** `CRITICAL`
**Feature Under Test:** `DestinationServiceImpl.deactivate()`
**Test File:** `DestinationServiceImplTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-003`
**Oracle Source:** `ADR-06 §Decision` (2-state machine — design decision, không có BR trực tiếp)

**Preconditions:** `DestinationRepository.findById()` trả về `makeDestination(ACTIVE)`

**Test Steps:**
1. Act: `service.deactivate(destination.getId(), ACTOR_ACCOUNT_ID)`
2. Assert: entity save có `status=INACTIVE`; `ApplicationEventPublisher.publishEvent()` được gọi đúng 1 lần với `DestinationStatusChangedEvent(fromStatus=ACTIVE, toStatus=INACTIVE)`

**Expected Result (PASS):** Status đổi đúng, event đúng payload.
**Expected Result (FAIL):** Status không đổi, hoặc event không publish, hoặc publish sai payload (vd thiếu `actorAccountId`).

**Current Status:** 🔴 Not written
**Implementation Note:** KHÔNG kiểm tra reference từ Activity/TourPackage trong bước này (ADR-06 §Consequences — không phải trách nhiệm của Destination).

```java
@Test
void deactivate_whenActive_shouldSetInactiveAndPublishEvent() {
    Destination active = makeDestination(DestinationStatus.ACTIVE);
    when(repository.findById(active.getId())).thenReturn(Optional.of(active));
    when(repository.save(any(Destination.class))).thenAnswer(inv -> inv.getArgument(0));

    DestinationResponse res = service.deactivate(active.getId(), ACTOR_ACCOUNT_ID);

    assertThat(res.status()).isEqualTo(DestinationStatus.INACTIVE);
    ArgumentCaptor<DestinationStatusChangedEvent> captor = ArgumentCaptor.forClass(DestinationStatusChangedEvent.class);
    verify(eventPublisher).publishEvent(captor.capture());
    assertThat(captor.getValue().fromStatus()).isEqualTo(DestinationStatus.ACTIVE);
    assertThat(captor.getValue().toStatus()).isEqualTo(DestinationStatus.INACTIVE);
}
```

---

### DST-TC-004 — `deactivate()` khi đã INACTIVE → `DST_ALREADY_INACTIVE`

**Severity:** `HIGH`
**Feature Under Test:** `DestinationServiceImpl.deactivate()`
**Test File:** `DestinationServiceImplTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-004`
**Oracle Source:** `KTBMS-DESTINATION-EDS-000 §10` (`DST_ALREADY_INACTIVE`, 409)

**Preconditions:** `findById()` trả về `makeDestination(INACTIVE)` (khớp FX-002)

**Test Steps:**
1. Act: `service.deactivate(id, ACTOR_ACCOUNT_ID)`
2. Assert: throw `AppException` với code `DST_ALREADY_INACTIVE`, HTTP 409

**Expected Result (PASS):** Exception đúng code/status, `repository.save()` KHÔNG được gọi.
**Expected Result (FAIL):** Không throw (silent no-op) hoặc throw sai code.

**Current Status:** 🔴 Not written
**Implementation Note:** Check `status == INACTIVE` trước khi save — fail-fast, không phụ thuộc DB constraint để bắt lỗi này.

---

### DST-TC-005 — `activate()` khi đã ACTIVE → `DST_ALREADY_ACTIVE`

**Severity:** `MEDIUM`
**Feature Under Test:** `DestinationServiceImpl.activate()`
**Test File:** `DestinationServiceImplTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-005`
**Oracle Source:** `KTBMS-DESTINATION-EDS-000 §10` (`DST_ALREADY_ACTIVE`, 409)

**Test Steps:** Tương tự DST-TC-004, đảo ngược trạng thái ban đầu (ACTIVE) và action (`activate()`).

**Expected Result (PASS):** Exception `DST_ALREADY_ACTIVE`, 409.
**Expected Result (FAIL):** Không throw hoặc sai code.

**Current Status:** 🔴 Not written

---

### DST-TC-006 — `findAll()` lọc theo `status` và `keyword`

**Severity:** `MEDIUM`
**Feature Under Test:** `DestinationServiceImpl.findAll()` → `DestinationRepository.search()`
**Test File:** `DestinationServiceImplTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-010`
**Oracle Source:** `KTBMS-DESTINATION-EDS-001 §8.3`

**Test Steps:**
1. Act: `service.findAll(DestinationStatus.ACTIVE, "bảo tàng")`
2. Assert: `repository.search(DestinationStatus.ACTIVE, "bảo tàng")` được gọi đúng 1 lần với đúng tham số

**Expected Result (PASS):** Tham số truyền xuống repository đúng, không tự filter lại ở service layer (tránh N+1/duplicate logic).
**Expected Result (FAIL):** Service tự filter trong memory thay vì đẩy xuống query, hoặc gọi sai tham số.

**Current Status:** 🔴 Not written

---

### SECURITY TEST CASES

> Dùng MockMvc + Spring Security Test (`@WithMockUser` custom authorities), khớp permission code EDS-000 §16.

---

### DST-TC-SEC-001 — Account không có `DESTINATION_MANAGE` gọi POST → 403

**Severity:** `CRITICAL`
**OWASP:** `A01:2021 — Broken Access Control`
**CWE:** `CWE-862 — Missing Authorization`
**Legal:** `BR-71` (chỉ role được cấp quyền mới sửa được config/catalog)
**Feature Under Test:** `POST /api/v1/destinations` — `@PreAuthorize`
**Test File:** `DestinationControllerSecurityTest.java`
**TDD Phase:** 🔴 RED

**Preconditions:** JWT với authorities `["DESTINATION_VIEW"]` (FX-004 — chỉ có VIEW, không có MANAGE)

**Test Steps (Attack Simulation):**
1. Login với FX-004
2. Gọi `POST /api/v1/destinations` với body hợp lệ
3. Kiểm tra response

**Expected Result (PASS = an toàn):** HTTP 200 body `{success:false, code:"DST_ACCESS_DENIED", status:403}` (convention `GlobalExceptionHandler`), **KHÔNG có bản ghi mới trong DB**.
**Expected Result (FAIL = lỗ hổng):** Request thành công (201), destination được tạo dù thiếu quyền `DESTINATION_MANAGE`.

**Current Status:** 🔴 Not written

---

### DST-TC-SEC-002 — Account chỉ có `DESTINATION_VIEW` gọi GET → 200

**Severity:** `MEDIUM`
**Feature Under Test:** `GET /api/v1/destinations`
**Test File:** `DestinationControllerSecurityTest.java`
**TDD Phase:** 🔴 RED

**Preconditions:** JWT authorities `["DESTINATION_VIEW"]` (FX-004)

**Test Steps:** Gọi `GET /api/v1/destinations`.

**Expected Result (PASS):** HTTP 200, danh sách trả về đúng.
**Expected Result (FAIL):** 403 dù có đủ quyền đọc (over-restrictive bug).

**Current Status:** 🔴 Not written

---

### DST-TC-SEC-003 — Không có JWT → 401

**Severity:** `CRITICAL`
**OWASP:** `A07:2021 — Identification and Authentication Failures`
**CWE:** `CWE-306 — Missing Authentication for Critical Function`
**Feature Under Test:** Toàn bộ endpoint `DestinationController`
**Test File:** `DestinationControllerSecurityTest.java`
**TDD Phase:** 🔴 RED

**Test Steps:** Gọi `GET /api/v1/destinations` không kèm header `Authorization`.

**Expected Result (PASS = an toàn):** HTTP 200 body `code:"IAM_UNAUTHENTICATED"` hoặc tương đương, `status:401` (khớp convention Booking EDS-001 §9.2 mẫu `IAM-001`).
**Expected Result (FAIL):** Request xử lý như đã xác thực (dùng actor mặc định/null-safe fallback sai).

**Current Status:** 🔴 Not written

---

### INTEGRATION TEST CASES

> Testcontainers (`PostgreSqlContainer`). Timeout: 120s.

---

### DST-TC-INT-001 — Full flow: tạo → deactivate → verify DB

**Severity:** `HIGH`
**Feature Under Test:** Full flow `POST /destinations` → `PATCH /destinations/:id/deactivate`
**Test File:** `src/test/java/com/ventourkids/management/destination/DestinationIntegrationTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-009`

**Preconditions:**
- PostgreSQL container running (Testcontainers auto-start)
- Hibernate `ddl-auto:update` tự tạo bảng `destinations` từ entity (không cần seed script riêng)

**Test Steps:**
1. `POST /api/v1/destinations` với JWT FX-003 (đủ quyền) → lấy `id` từ response
2. `PATCH /api/v1/destinations/:id/deactivate` với cùng JWT
3. Query DB trực tiếp: `SELECT status FROM destinations WHERE id = :id`

**Expected Result (PASS):**
- Bước 1: HTTP 201, DB có 1 record `status='ACTIVE'`
- Bước 2: HTTP 200, DB record `status='INACTIVE'`

**Expected Result (FAIL):** DB state không khớp response API (race condition/transaction không commit đúng).

**DB Assertion:**
```java
Destination record = entityManager.find(Destination.class, destinationId);
assertThat(record).isNotNull();
assertThat(record.getStatus()).isEqualTo(DestinationStatus.INACTIVE);
```

**Current Status:** 🔴 Not written

---

## 5. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN (commit) | 🔵 REFACTOR note |
|-------|-----------|-----------------|-------------------|------------------|
| `DST-TC-001` | `DestinationServiceImplTest.java` | `[ ]` | — | — |
| `DST-TC-002` | `DestinationControllerTest.java` | `[ ]` | — | — |
| `DST-TC-003` | `DestinationServiceImplTest.java` | `[ ]` | — | — |
| `DST-TC-004` | `DestinationServiceImplTest.java` | `[ ]` | — | — |
| `DST-TC-005` | `DestinationServiceImplTest.java` | `[ ]` | — | — |
| `DST-TC-006` | `DestinationServiceImplTest.java` | `[ ]` | — | — |
| `DST-TC-SEC-001` | `DestinationControllerSecurityTest.java` | `[ ]` | — | — |
| `DST-TC-SEC-002` | `DestinationControllerSecurityTest.java` | `[ ]` | — | — |
| `DST-TC-SEC-003` | `DestinationControllerSecurityTest.java` | `[ ]` | — | — |
| `DST-TC-INT-001` | `DestinationIntegrationTest.java` | `[ ]` | — | — |

### 5.1 Red Gate Protocol (CASE 2.0 — GATE-2)

**Stub cho Red Phase:**

```java
public class DestinationServiceImpl implements DestinationService {
    @Override
    public DestinationResponse create(CreateDestinationRequest req, UUID actorAccountId) {
        throw new UnsupportedOperationException("Not implemented — Red Phase stub");
    }
    // ... tương tự cho update/findById/findAll/activate/deactivate
}
```

**Red Gate Verification:**

| TC ID | Stub Result | Expected | Actual | Root Cause (nếu PASS bất thường) |
|-------|-------------|----------|--------|----------------------------------|
| `DST-TC-001` | `throw UnsupportedOperationException` | 🔴 FAIL | ☐ FAIL ☐ PASS | |
| `DST-TC-003` | `throw UnsupportedOperationException` | 🔴 FAIL | ☐ FAIL ☐ PASS | |
| `DST-TC-004` | `throw UnsupportedOperationException` | 🔴 FAIL | ☐ FAIL ☐ PASS | |
| `DST-TC-SEC-001` | `throw UnsupportedOperationException` | 🔴 FAIL (vẫn phải FAIL — permission check ở tầng Controller, không phụ thuộc stub) | ☐ FAIL ☐ PASS | |

> **Nếu bất kỳ test PASS với stub:** dừng lại, xác định root cause (Tautology / Shared state / Hallucinated import) trước khi tiếp tục implement.

---

*TDD-001 Backend v1.0 — Destination Partner Management, tạo 2026-07-02.*
