# KTBMS-RESOURCE-TDD-002 — Transport Provider Management: Backend Test Cases

| Field | Value |
| --------------- | ---------------------------------------- |
| **Document ID** | `KTBMS-RESOURCE-TDD-002` |
| **Parent** | `KTBMS-RESOURCE-TDD-000_Overview.md` |
| **EDS** | `KTBMS-RESOURCE-EDS-002_TransportProvider_Backend.md` |
| **Applies to** | `05-Development/ventourkid-api` |

---

## Test Fixtures

```java
private static final UUID ACTOR_ACCOUNT_ID = UUID.fromString("00000000-0000-0000-0000-0000000000a1"); // FX-R05

private TransportProvider makeProvider(TransportProviderStatus status) { // FX-R07
    TransportProvider p = new TransportProvider();
    p.setId(UUID.randomUUID());
    p.setName("Công ty Vận tải Hoàng Long");
    p.setContactPersonFullName("Phạm Thị C");
    p.setContactPersonGender("FEMALE");
    p.setContact("0987654321 (Zalo)");
    p.setAddress("KCN Sóng Thần, Dĩ An, Bình Dương");
    p.setStatus(status);
    return p;
}
```

---

### TSP-TC-001 — `create()` tạo provider với status mặc định ACTIVE

**Severity:** `HIGH` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-01`
**Feature Under Test:** `TransportProviderServiceImpl.create()`
**Test File:** `src/test/java/com/ventourkids/management/transportsupplier/service/TransportProviderServiceImplTest.java`
**Oracle Source:** `ADR-RESOURCE-02 §Decision` (create → ACTIVE)
**Test Steps:** Act `create(req, ACTOR_ACCOUNT_ID)` → Assert `status == ACTIVE`, field khớp request, `save()` 1 lần, `TransportProviderCreatedEvent` publish.
**Implementation Note:** set `status = ACTIVE` tường minh trước save — không dựa default field (cùng note DST-TC-001).
**Current Status:** 🔴 Not written

---

### TSP-TC-002 — `create()` thiếu `name` → 400 `TSP_VALIDATION_FAILED` (controller/Bean Validation)

**Severity:** `MEDIUM` · **TDD Phase:** 🔴 RED
**Test File:** `TransportProviderControllerTest.java`
**Oracle Source:** `EDS-002 §8.2` (`@NotBlank` name)
**Current Status:** 🔴 Not written

---

### TSP-TC-003 — `deactivate()` ACTIVE → INACTIVE, publish `TransportProviderStatusChangedEvent{from,to}`

**Severity:** `CRITICAL` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-02`, `RC-09`
**Oracle Source:** `ADR-RESOURCE-02 §Decision`
**Implementation Note:** KHÔNG kiểm tra vehicle tham chiếu (ADR-RESOURCE-02 §AI Constraint 4) — service không được inject `VehicleRepository`.
**Current Status:** 🔴 Not written

---

### TSP-TC-004 — `deactivate()` khi đã INACTIVE → `TSP_ALREADY_INACTIVE` 409, không save

**Severity:** `HIGH` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-02`
**Oracle Source:** `EDS-000 §4`
**Current Status:** 🔴 Not written

---

### TSP-TC-005 — `activate()` khi đã ACTIVE → `TSP_ALREADY_ACTIVE` 409

**Severity:** `MEDIUM` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-02`
**Current Status:** 🔴 Not written

---

### TSP-TC-006 — `update()` không đổi được status (DTO không có field status)

**Severity:** `MEDIUM` · **TDD Phase:** 🔴 RED
**Oracle Source:** `EDS-002 §8.2` — status chỉ qua activate/deactivate
**Test Steps:** update provider INACTIVE với field mới → Assert save giữ `status == INACTIVE`, các field khác đổi.
**Current Status:** 🔴 Not written

---

### TSP-TC-007 — `findAll()` truyền status+keyword xuống `search()` đúng tham số

**Severity:** `MEDIUM` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-10`
**Current Status:** 🔴 Not written

---

### SECURITY TEST CASES

### TSP-TC-SEC-001 — Chỉ `TRANSPORT_PROVIDER_VIEW` (FX-R02) gọi POST → body 403, DB không đổi

**Severity:** `CRITICAL` · **OWASP:** `A01:2021` · **CWE:** `CWE-862` · **Condition Ref:** `RC-06` · **TDD Phase:** 🔴 RED
**Current Status:** 🔴 Not written

---

### TSP-TC-SEC-002 — FX-R03 (không code) GET → 403; FX-R02 GET → 200

**Severity:** `HIGH` · **Condition Ref:** `RC-07` · **TDD Phase:** 🔴 RED
**Current Status:** 🔴 Not written

*(RC-08 không JWT → 401: phủ bởi TGD-TC-SEC-003 — cùng filter chain.)*

---

### INTEGRATION TEST CASES (Testcontainers + init script V38)

### TSP-TC-INT-001 — Full flow: create → deactivate → verify DB

**Severity:** `HIGH` · **TDD Phase:** 🔴 RED
**Test Steps:** `POST` (JWT FX-R01) → 201, DB `status='ACTIVE'` → `PATCH /:id/deactivate` → 200, DB `status='INACTIVE'` → `PATCH /:id/deactivate` lần 2 → body 409 `TSP_ALREADY_INACTIVE`.
**Current Status:** 🔴 Not written

---

## 5. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN (commit) | 🔵 REFACTOR note |
|-------|-----------|-----------------|-------------------|------------------|
| `TSP-TC-001..007` | `TransportProviderServiceImplTest.java` (002: ControllerTest) | `[ ]` | — | — |
| `TSP-TC-SEC-001..002` | `TransportProviderControllerSecurityTest.java` | `[ ]` | — | — |
| `TSP-TC-INT-001` | `TransportProviderIntegrationTest.java` | `[ ]` | — | — |

Red Gate: theo TDD-000 §5.

---

*TDD-002 v1.0 — Transport Provider Management Backend, tạo 2026-07-18.*
