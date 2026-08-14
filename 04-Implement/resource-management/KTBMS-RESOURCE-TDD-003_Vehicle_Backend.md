# KTBMS-RESOURCE-TDD-003 — Vehicle & Vehicle Type Management: Backend Test Cases

| Field | Value |
| --------------- | ---------------------------------------- |
| **Document ID** | `KTBMS-RESOURCE-TDD-003` |
| **Parent** | `KTBMS-RESOURCE-TDD-000_Overview.md` |
| **EDS** | `KTBMS-RESOURCE-EDS-003_Vehicle_Backend.md` |
| **Applies to** | `05-Development/ventourkid-api` |

---

## Test Fixtures

```java
private static final UUID ACTOR_ACCOUNT_ID = UUID.fromString("00000000-0000-0000-0000-0000000000a1"); // FX-R05

private VehicleType makeType() { // FX-R07
    VehicleType t = new VehicleType();
    t.setId(UUID.randomUUID());
    t.setName("Xe 45 chỗ");
    t.setCapacity(45);
    return t;
}

private Vehicle makeVehicle(VehicleStatus status, TransportProvider provider) {
    Vehicle v = new Vehicle();
    v.setId(UUID.randomUUID());
    v.setPlateNumber("51B-123.45");
    v.setVehicleType(makeType());
    v.setProvider(provider);
    v.setStatus(status);
    return v;
}
```

---

### VHC-TC-001 — `VehicleTypeService.create()` tạo loại xe; tên trùng (ignore-case) → `VHC_TYPE_NAME_DUPLICATE` 409

**Severity:** `HIGH` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-01`, `RC-04`
**Test File:** `src/test/java/com/ventourkids/management/transportsupplier/service/VehicleTypeServiceImplTest.java`
**Oracle Source:** `ADR-RESOURCE-03 §Decision` (name unique) + `EDS-000 §4`
**Test Steps:** create "Xe 45 chỗ" OK → `existsByNameIgnoreCase("xe 45 CHỖ")` true → create lần 2 throw 409, không save.
**Current Status:** 🔴 Not written

---

### VHC-TC-002 — `VehicleTypeService.create()` capacity ≤ 0 → 400 (Bean Validation `@Positive`)

**Severity:** `HIGH` · **TDD Phase:** 🔴 RED
**Test File:** `VehicleTypeControllerTest.java`
**Oracle Source:** `EDS-003 §8.2`; DB CHECK (capacity > 0) là lớp phòng hộ thứ 2 — verify tại INT-001
**Current Status:** 🔴 Not written

---

### VHC-TC-003 — `VehicleService.create()` happy path: chuẩn hóa plate + status ACTIVE

**Severity:** `HIGH` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-01`
**Test File:** `VehicleServiceImplTest.java`
**Oracle Source:** `ADR-RESOURCE-03 §AI Prompt Constraint 3` (trim + upper-case)
**Test Steps:** request plate `"  51b-123.45 "` → Assert entity save có `plateNumber == "51B-123.45"`, `status == ACTIVE`, `VehicleCreatedEvent` publish.
**Current Status:** 🔴 Not written

---

### VHC-TC-004 — `VehicleService.create()` provider INACTIVE → `VHC_PROVIDER_NOT_ACTIVE` 422

**Severity:** `CRITICAL` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-05`
**Oracle Source:** `ADR-RESOURCE-03 §Decision` (guard, mirror Activity→Destination ADR-08); `BR-SRS-53`
**Test Steps:** `providerRepository.findById` → provider INACTIVE → Assert throw 422, `vehicleRepository.save` KHÔNG gọi.
**Expected (FAIL = bug):** xe được tạo dưới nhà xe đã ngừng hợp tác.
**Current Status:** 🔴 Not written

---

### VHC-TC-005 — `VehicleService.create()` plate trùng (sau chuẩn hóa) → `VHC_PLATE_DUPLICATE` 409

**Severity:** `HIGH` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-04`
**Test Steps:** `existsByPlateNumber("51B-123.45")` true; request plate `"51b-123.45"` → throw 409.
**Implementation Note:** chuẩn hóa TRƯỚC khi check exists — nếu check trước chuẩn hóa, test này FAIL (đúng chủ đích bắt bug).
**Current Status:** 🔴 Not written

---

### VHC-TC-006 — `VehicleService.create()` vehicleTypeId không tồn tại → `VHC_TYPE_NOT_FOUND` 404

**Severity:** `MEDIUM` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-05`
**Current Status:** 🔴 Not written

---

### VHC-TC-007 — `deactivate()` ACTIVE → INACTIVE + event; lặp lại → `VHC_ALREADY_INACTIVE` 409

**Severity:** `HIGH` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-02`, `RC-09`
**Current Status:** 🔴 Not written

---

### VHC-TC-008 — `update()` đổi provider sang provider INACTIVE → `VHC_PROVIDER_NOT_ACTIVE` 422 (guard như create)

**Severity:** `HIGH` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-05`
**Oracle Source:** `EDS-003 §8.1` ("update … guard như create")
**Current Status:** 🔴 Not written

---

### VHC-TC-009 — `findAll()` truyền cả 4 filter (status, providerId, vehicleTypeId, keyword) xuống `search()`

**Severity:** `MEDIUM` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-10`
**Current Status:** 🔴 Not written

---

### SECURITY TEST CASES

### VHC-TC-SEC-001 — Chỉ `VEHICLE_VIEW` (FX-R02) POST /vehicles và POST /vehicle-types → body 403, DB không đổi

**Severity:** `CRITICAL` · **OWASP:** `A01:2021` · **CWE:** `CWE-862` · **Condition Ref:** `RC-06` · **TDD Phase:** 🔴 RED
**Implementation Note:** cả 2 controller (Vehicle + VehicleType) dùng chung cặp code `VEHICLE_*` (ADR-RESOURCE-03 §AI Constraint 7) — test cả 2.
**Current Status:** 🔴 Not written

---

### VHC-TC-SEC-002 — FX-R03 GET → 403; FX-R02 GET cả 2 resource → 200

**Severity:** `HIGH` · **Condition Ref:** `RC-07` · **TDD Phase:** 🔴 RED
**Current Status:** 🔴 Not written

---

### INTEGRATION TEST CASES (Testcontainers + init script V38)

### VHC-TC-INT-001 — Full flow xuyên 3 bảng + constraint thật

**Severity:** `HIGH` · **TDD Phase:** 🔴 RED
**Test Steps:**
1. Tạo provider (EDS-002 API) → tạo vehicle-type capacity 45 → tạo vehicle → 201, DB đủ 3 row, FK đúng.
2. `PATCH /transport-providers/:id/deactivate` → tạo vehicle thứ 2 dưới provider đó → body 422 `VHC_PROVIDER_NOT_ACTIVE`.
3. Insert trực tiếp SQL capacity = 0 → DB CHECK reject (verify constraint tay V38 hoạt động).
4. Tạo vehicle trùng plate qua API → 409; DB vẫn 1 row.
**Current Status:** 🔴 Not written

---

## 5. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN (commit) | 🔵 REFACTOR note |
|-------|-----------|-----------------|-------------------|------------------|
| `VHC-TC-001..002` | `VehicleTypeServiceImplTest` / `VehicleTypeControllerTest` | `[ ]` | — | — |
| `VHC-TC-003..009` | `VehicleServiceImplTest.java` | `[ ]` | — | — |
| `VHC-TC-SEC-001..002` | `VehicleControllerSecurityTest.java` | `[ ]` | — | — |
| `VHC-TC-INT-001` | `VehicleIntegrationTest.java` | `[ ]` | — | — |

Red Gate: theo TDD-000 §5.

---

*TDD-003 v1.0 — Vehicle & Vehicle Type Management Backend, tạo 2026-07-18.*
