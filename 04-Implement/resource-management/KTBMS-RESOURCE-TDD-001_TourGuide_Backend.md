# KTBMS-RESOURCE-TDD-001 — Tour Guide Management: Backend Test Cases

| Field | Value |
| --------------- | ---------------------------------------- |
| **Document ID** | `KTBMS-RESOURCE-TDD-001` |
| **Parent** | `KTBMS-RESOURCE-TDD-000_Overview.md` |
| **EDS** | `KTBMS-RESOURCE-EDS-001_TourGuide_Backend.md` |
| **Applies to** | `05-Development/ventourkid-api` |

---

## Test Fixtures

```java
private static final UUID ACTOR_ACCOUNT_ID = UUID.fromString("00000000-0000-0000-0000-0000000000a1"); // FX-R05

private Account makeTourGuideAccount() {
    Account a = new Account();
    a.setId(UUID.randomUUID());
    a.setFullName("Trần Văn B");
    a.setEmail("guide.b@ventourkids.vn");
    // role TOUR_GUIDE mock qua AccountRoleAssignmentRepository (FX-R06)
    return a;
}

private TourGuideProfile makeProfile(TourGuideStatus status) {
    TourGuideProfile p = new TourGuideProfile();
    p.setId(UUID.randomUUID());
    p.setAccount(makeTourGuideAccount());
    p.setGuideCode("TG-0007");
    p.setStatus(status);
    return p;
}
```

---

### TGD-TC-001 — `register()` tạo profile với `guideCode` từ sequence, status ACTIVE

**Severity:** `HIGH` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-01`, `RC-04`
**Feature Under Test:** `TourGuideServiceImpl.register()`
**Test File:** `src/test/java/com/ventourkids/management/tourguide/service/TourGuideServiceImplTest.java`
**Oracle Source:** `ADR-RESOURCE-01 §Decision` (TG-%04d từ sequence, status mặc định ACTIVE)

**Preconditions:** account FX-R06 có role TOUR_GUIDE, `findByAccount_Id` → empty; sequence mock trả `7`.

**Test Steps:**
1. Act: `service.register(new RegisterTourGuideRequest(accountId, null), ACTOR_ACCOUNT_ID)`
2. Assert: `res.guideCode().equals("TG-0007")`, `res.status() == ACTIVE`; `save()` gọi đúng 1 lần; `TourGuideRegisteredEvent` publish với đúng `guideCode` + `actorAccountId`.

**Expected (PASS):** đúng code/status/event. **Expected (FAIL):** guideCode null/nhập tay được, status khác ACTIVE, event thiếu.
**Current Status:** 🔴 Not written
**Implementation Note:** format `String.format("TG-%04d", seq)` — cùng transaction với save; KHÔNG set guideCode từ request.

---

### TGD-TC-002 — `register()` account không có role TOUR_GUIDE → `TGD_ACCOUNT_NOT_TOUR_GUIDE` 422

**Severity:** `CRITICAL` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-05`
**Oracle Source:** `ADR-RESOURCE-01 §AI Prompt Constraint 4` — registry không tự gán role
**Preconditions:** account FX-R06 biến thể role PARENT.
**Test Steps:** Act `register()` → Assert throw `AppException("TGD_ACCOUNT_NOT_TOUR_GUIDE", 422)`; `save()` KHÔNG gọi; KHÔNG có role nào được gán thêm.
**Current Status:** 🔴 Not written

---

### TGD-TC-003 — `register()` account đã có profile → `TGD_PROFILE_ALREADY_EXISTS` 409

**Severity:** `HIGH` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-04`
**Oracle Source:** `EDS-001 §6.3` (account_id UNIQUE từ V5)
**Preconditions:** `findByAccount_Id` → present.
**Expected (PASS):** exception đúng code, không save. **Current Status:** 🔴 Not written

---

### TGD-TC-004 — `deactivate()` ACTIVE → INACTIVE + publish event; lặp lại → `TGD_ALREADY_INACTIVE`

**Severity:** `CRITICAL` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-02`, `RC-09`
**Oracle Source:** `ADR-RESOURCE-01 §Decision 4` (2-state) + `EDS-000 §5` (payload event)

```java
@Test
void deactivate_whenActive_shouldSetInactiveAndPublishEvent() {
    TourGuideProfile active = makeProfile(TourGuideStatus.ACTIVE);
    when(repository.findById(active.getId())).thenReturn(Optional.of(active));
    when(repository.save(any())).thenAnswer(inv -> inv.getArgument(0));

    TourGuideResponse res = service.deactivate(active.getId(), ACTOR_ACCOUNT_ID);

    assertThat(res.status()).isEqualTo(TourGuideStatus.INACTIVE);
    ArgumentCaptor<TourGuideStatusChangedEvent> captor = ArgumentCaptor.forClass(TourGuideStatusChangedEvent.class);
    verify(eventPublisher).publishEvent(captor.capture());
    assertThat(captor.getValue().fromStatus()).isEqualTo(TourGuideStatus.ACTIVE);
    assertThat(captor.getValue().toStatus()).isEqualTo(TourGuideStatus.INACTIVE);
}
```

**Implementation Note:** deactivate KHÔNG query bảng assignment/plan (ADR-RESOURCE-01 §AI Constraint 6 — nếu test thấy service inject thêm repository plan là sai spec).
**Current Status:** 🔴 Not written

---

### TGD-TC-005 — `update()` chỉ đổi được `licenseUrl` — guideCode/account bất biến

**Severity:** `MEDIUM` · **TDD Phase:** 🔴 RED
**Oracle Source:** `EDS-001 §8.2` (UpdateTourGuideRequest chỉ có licenseUrl)
**Test Steps:** update với licenseUrl mới → Assert entity save có licenseUrl mới, guideCode/account KHÔNG đổi.
**Current Status:** 🔴 Not written

---

### TGD-TC-006 — `findUnregisteredAccounts()` chỉ trả account role TOUR_GUIDE chưa có profile

**Severity:** `HIGH` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-10`
**Oracle Source:** `EDS-001 §6.2` (LEFT JOIN IS NULL — đây là màn nguồn của luồng đăng ký)
**Expected (PASS):** account đã có profile / role khác KHÔNG xuất hiện; query đẩy xuống repository (không load-all rồi filter).
**Current Status:** 🔴 Not written

---

### TGD-TC-007 — `findAll()` truyền status+keyword xuống `search()` đúng tham số

**Severity:** `MEDIUM` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-10`
**Current Status:** 🔴 Not written

---

### SECURITY TEST CASES

### TGD-TC-SEC-001 — Chỉ `TOURGUIDE_VIEW` gọi POST → body 403, DB không đổi

**Severity:** `CRITICAL` · **OWASP:** `A01:2021` · **CWE:** `CWE-862` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-06`, `RC-07`
**Preconditions:** JWT FX-R02 (chỉ VIEW).
**Expected (PASS = an toàn):** HTTP 200 body `{code:"TGD_ACCESS_DENIED", status:403}` (convention GlobalExceptionHandler), không insert.
**Expected (FAIL = lỗ hổng):** 201 tạo được profile.
**Current Status:** 🔴 Not written

---

### TGD-TC-SEC-002 — JWT FX-R03 (không code resource) gọi GET → 403; FX-R02 gọi GET → 200

**Severity:** `HIGH` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-06`, `RC-07`
**Current Status:** 🔴 Not written

---

### TGD-TC-SEC-003 — Không JWT → 401 (đại diện cả 4 module — cùng filter chain)

**Severity:** `CRITICAL` · **OWASP:** `A07:2021` · **CWE:** `CWE-306` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-08`
**Expected (PASS):** body `status:401` code `IAM_UNAUTHENTICATED` (hoặc mã 401 convention hiện hành).
**Current Status:** 🔴 Not written

---

### TGD-TC-SEC-004 — Admin sau seed (`ResourcePermissionSeeder`) có đủ `TOURGUIDE_*` trong JWT

**Severity:** `HIGH` · **TDD Phase:** 🔴 RED
**Oracle Source:** `ADR-RESOURCE-00 §Decision` (seed ADMIN-only)
**Test:** integration — boot app với seeder, login admin, decode JWT claim `permissions` chứa `TOURGUIDE_VIEW`+`TOURGUIDE_MANAGE`; login TOUR_MANAGER KHÔNG chứa (chưa cấp runtime).
**Current Status:** 🔴 Not written

---

### INTEGRATION TEST CASES (Testcontainers + init script V38 — TDD-000 §1)

### TGD-TC-INT-001 — Full flow: register → deactivate → verify DB + sequence tăng

**Severity:** `HIGH` · **TDD Phase:** 🔴 RED
**Test Steps:**
1. `POST /api/v1/tour-guides` (JWT admin FX-R01) cho 2 account → guideCode `TG-0001`, `TG-0002` (sequence thật).
2. `PATCH /:id/deactivate` → 200.
3. DB: `SELECT status, guide_code FROM tour_guide_profiles` khớp; insert trùng account lần 2 qua API → 409.
**Current Status:** 🔴 Not written

---

## 5. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN (commit) | 🔵 REFACTOR note |
|-------|-----------|-----------------|-------------------|------------------|
| `TGD-TC-001..007` | `TourGuideServiceImplTest.java` | `[ ]` | — | — |
| `TGD-TC-SEC-001..004` | `TourGuideControllerSecurityTest.java` | `[ ]` | — | — |
| `TGD-TC-INT-001` | `TourGuideIntegrationTest.java` | `[ ]` | — | — |

Red Gate: stub service throw `UnsupportedOperationException` — mọi TC (kể cả SEC — permission ở tầng controller vẫn phải FAIL vì response body khác kỳ vọng khi stub nổ) phải FAIL trước khi implement; TC nào PASS bất thường → dừng, tìm root cause (Tautology/Shared state/Hallucinated import).

---

*TDD-001 v1.0 — Tour Guide Management Backend, tạo 2026-07-18.*
