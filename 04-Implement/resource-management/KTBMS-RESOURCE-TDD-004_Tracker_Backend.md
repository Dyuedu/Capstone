# KTBMS-RESOURCE-TDD-004 — Tracker Management: Backend Test Cases

> **⚠ Đối chiếu code (2026-07-29):** `TrackerStatus` thực tế = **`AVAILABLE, IN_USE, MAINTENANCE, LOST, RETIRED`** (`IN_USE` ĐÃ tồn tại — set khi gán operation vehicle). Test status transition qua `PATCH /trackers/{id}/status` (`TRK_INVALID_STATUS_TRANSITION`, `TRK_REASON_REQUIRED`). Xem `KTBMS-RESOURCE-EDS-004` v1.1.

| Field | Value |
| --------------- | ---------------------------------------- |
| **Document ID** | `KTBMS-RESOURCE-TDD-004` |
| **Parent** | `KTBMS-RESOURCE-TDD-000_Overview.md` |
| **EDS** | `KTBMS-RESOURCE-EDS-004_Tracker_Backend.md` |
| **Applies to** | `05-Development/ventourkid-api` |

---

## Test Fixtures

```java
private static final UUID ACTOR_ACCOUNT_ID = UUID.fromString("00000000-0000-0000-0000-0000000000a1"); // FX-R05

private Tracker makeTracker(TrackerStatus status) { // FX-R08
    Tracker t = new Tracker();
    t.setId(UUID.randomUUID());
    t.setDeviceCode("VTK-0042");
    t.setStatus(status);
    return t;
}
```

---

### TRK-TC-001 — `register()` tạo tracker status AVAILABLE, chuẩn hóa deviceCode

**Severity:** `HIGH` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-01`
**Feature Under Test:** `TrackerServiceImpl.register()`
**Test File:** `src/test/java/com/ventourkids/management/gpsdevice/service/TrackerServiceImplTest.java`
**Oracle Source:** `ADR-RESOURCE-04 §Decision` (default AVAILABLE; QR ≡ device_code)
**Test Steps:** request `" vtk-0042 "` → Assert save entity `deviceCode == "VTK-0042"`, `status == AVAILABLE`, `TrackerRegisteredEvent` publish.
**Current Status:** 🔴 Not written

---

### TRK-TC-002 — `register()` deviceCode trùng → `TRK_DEVICE_CODE_DUPLICATE` 409

**Severity:** `HIGH` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-04`
**Current Status:** 🔴 Not written

---

### TRK-TC-003 — Bảng transition hợp lệ (parameterized — phủ TOÀN BỘ ma trận EDS-004 §6.1)

**Severity:** `CRITICAL` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-03`
**Oracle Source:** `EDS-004 §6.1` — bảng transition là oracle duy nhất; test viết theo bảng, không theo implementation

```java
@ParameterizedTest
@CsvSource({
    // from, to, expectOk, needsReason
    "AVAILABLE,   MAINTENANCE, true,  false",
    "MAINTENANCE, AVAILABLE,   true,  false",
    "AVAILABLE,   LOST,        true,  true",
    "MAINTENANCE, LOST,        true,  true",
    "LOST,        AVAILABLE,   true,  false",
    "AVAILABLE,   RETIRED,     true,  true",
    "MAINTENANCE, RETIRED,     true,  true",
    "LOST,        RETIRED,     true,  true",
    "LOST,        MAINTENANCE, false, false",
    "RETIRED,     AVAILABLE,   false, false",
    "RETIRED,     MAINTENANCE, false, false",
    "RETIRED,     LOST,        false, false"
})
void changeStatus_followsTransitionTable(TrackerStatus from, TrackerStatus to, boolean ok, boolean needsReason) {
    Tracker t = makeTracker(from);
    when(repository.findById(t.getId())).thenReturn(Optional.of(t));
    when(repository.save(any())).thenAnswer(inv -> inv.getArgument(0));
    ChangeTrackerStatusRequest req = new ChangeTrackerStatusRequest(to, needsReason ? "lý do hợp lệ" : null);

    if (ok) {
        assertThat(service.changeStatus(t.getId(), req, ACTOR_ACCOUNT_ID).status()).isEqualTo(to);
    } else {
        assertThatThrownBy(() -> service.changeStatus(t.getId(), req, ACTOR_ACCOUNT_ID))
            .isInstanceOf(AppException.class)
            .hasFieldOrPropertyWithValue("code", "TRK_INVALID_STATUS_TRANSITION");
        verify(repository, never()).save(any());
    }
}
```

**Current Status:** 🔴 Not written

---

### TRK-TC-004 — Chuyển LOST/RETIRED thiếu `reason` → `TRK_REASON_REQUIRED` 400, không save

**Severity:** `CRITICAL` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-03`
**Oracle Source:** `ADR-RESOURCE-04 §AI Prompt Constraint 2` (BR-65 audit)
**Test Steps:** AVAILABLE → LOST với reason null/blank → throw 400; reason "  " (whitespace) cũng fail.
**Current Status:** 🔴 Not written

---

### TRK-TC-005 — Transition no-op (AVAILABLE → AVAILABLE) → `TRK_INVALID_STATUS_TRANSITION` 409

**Severity:** `MEDIUM` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-03`
**Current Status:** 🔴 Not written

---

### TRK-TC-006 — `changeStatus()` publish `TrackerStatusChangedEvent{from, to, reason, actor}` đúng payload

**Severity:** `HIGH` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-09`
**Oracle Source:** `EDS-000 §5` — reason là field bắt buộc trong event (audit trail cho UC-TRK-06)
**Current Status:** 🔴 Not written

---

### TRK-TC-007 — `findByDeviceCode()` chuẩn hóa input trước khi lookup (phục vụ QR scan sau này)

**Severity:** `MEDIUM` · **TDD Phase:** 🔴 RED
**Test Steps:** `findByDeviceCode(" vtk-0042 ")` → repository nhận `"VTK-0042"`; không tồn tại → `TRK_DEVICE_NOT_FOUND` 404.
**Current Status:** 🔴 Not written

---

### TRK-TC-008 — `findAll()` truyền status+keyword xuống `search()` đúng tham số

**Severity:** `MEDIUM` · **TDD Phase:** 🔴 RED · **Condition Ref:** `RC-10`
**Current Status:** 🔴 Not written

---

### TRK-TC-009 — Service KHÔNG expose trạng thái IN_USE/ASSIGNED (kiểm tra âm tính theo thiết kế)

**Severity:** `MEDIUM` · **TDD Phase:** 🔴 RED
**Oracle Source:** `ADR-RESOURCE-04 §AI Prompt Constraint 3` — IN_USE là suy diễn từ assignment, không thuộc registry
**Test Steps:** Assert enum `TrackerStatus.values()` đúng 4 giá trị {AVAILABLE, MAINTENANCE, LOST, RETIRED}; `changeStatus` với giá trị ngoài enum → 400 từ deserialization.
**Implementation Note:** test này chặn "tiện tay thêm IN_USE" trong tương lai — nếu cần thêm giá trị enum phải sửa ADR trước, test nhắc điều đó.
**Current Status:** 🔴 Not written

---

### SECURITY TEST CASES

### TRK-TC-SEC-001 — Chỉ `TRACKER_VIEW` (FX-R02) POST/PATCH status → body 403, DB không đổi

**Severity:** `CRITICAL` · **OWASP:** `A01:2021` · **CWE:** `CWE-862` · **Condition Ref:** `RC-06` · **TDD Phase:** 🔴 RED
**Current Status:** 🔴 Not written

---

### TRK-TC-SEC-002 — FX-R03 GET → 403; FX-R02 GET (list, by-id, by-code) → 200

**Severity:** `HIGH` · **Condition Ref:** `RC-07` · **TDD Phase:** 🔴 RED
**Current Status:** 🔴 Not written

---

### INTEGRATION TEST CASES (Testcontainers + init script V38)

### TRK-TC-INT-001 — Full lifecycle: register → MAINTENANCE → AVAILABLE → RETIRED → mọi đường ra bị chặn

**Severity:** `HIGH` · **TDD Phase:** 🔴 RED
**Test Steps:**
1. `POST /api/v1/trackers` (JWT FX-R01) → 201 AVAILABLE; POST trùng code → 409, DB 1 row.
2. `PATCH /:id/status` MAINTENANCE → AVAILABLE → RETIRED (reason "thanh lý") — mỗi bước DB khớp.
3. Từ RETIRED thử cả 3 đích → body 409 `TRK_INVALID_STATUS_TRANSITION`, DB giữ RETIRED.
4. `GET /by-code/VTK-0042` → 200 đúng thiết bị.
**Current Status:** 🔴 Not written

---

## 5. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN (commit) | 🔵 REFACTOR note |
|-------|-----------|-----------------|-------------------|------------------|
| `TRK-TC-001..009` | `TrackerServiceImplTest.java` | `[ ]` | — | — |
| `TRK-TC-SEC-001..002` | `TrackerControllerSecurityTest.java` | `[ ]` | — | — |
| `TRK-TC-INT-001` | `TrackerIntegrationTest.java` | `[ ]` | — | — |

Red Gate: theo TDD-000 §5. Đặc biệt TRK-TC-003 (parameterized) — nếu stub PASS bất kỳ dòng nào, gần như chắc chắn là Tautology (assert theo implementation thay vì theo bảng EDS-004 §6.1).

---

*TDD-004 v1.0 — Tracker Management Backend, tạo 2026-07-18.*
