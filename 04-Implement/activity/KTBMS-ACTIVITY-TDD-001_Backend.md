# KTBMS-ACTIVITY-TDD-001 — Backend Test Cases

| Field | Value |
| --------------- | ---------------------------------------- |
| **Document ID** | `KTBMS-ACTIVITY-TDD-001` |
| **Parent** | `KTBMS-ACTIVITY-TDD-000_Overview.md` |
| **Applies to** | `05-Development/ventourkid-api` |

---

## Test Fixtures

```java
// Props Isolation Pattern — mỗi test dùng factory riêng.

private Destination makeDestination(DestinationStatus status) {
    Destination d = new Destination();
    d.setId(UUID.randomUUID());
    d.setName("Bảo tàng Dân tộc học Việt Nam");
    d.setStatus(status);
    d.setCreatedAt(Instant.now());
    d.setUpdatedAt(Instant.now());
    return d;
}

private Activity makeActivity(Destination destination, ActivityStatus status) {
    Activity a = new Activity();
    a.setId(UUID.randomUUID());
    a.setName("Tham quan có hướng dẫn viên");
    a.setDetail("Học sinh được hướng dẫn viên dẫn tham quan 60 phút.");
    a.setDestination(destination);
    a.setStatus(status);
    a.setCreatedAt(Instant.now());
    a.setUpdatedAt(Instant.now());
    return a;
}

private CreateActivityRequest makeCreateRequest(UUID destinationId) {
    CreateActivityRequest req = new CreateActivityRequest();
    req.setName("Tham quan có hướng dẫn viên");
    req.setDetail("Học sinh được hướng dẫn viên dẫn tham quan 60 phút.");
    req.setDestinationId(destinationId);
    return req;
}
```

---

### ACT-TC-001 — `create()` thành công khi destination ACTIVE

**Severity:** `HIGH`
**Feature Under Test:** `ActivityServiceImpl.create()`
**Test File:** `src/test/java/com/ventourkids/management/activity/service/ActivityServiceImplTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-001`
**Oracle Source:** `ADR-08 §Decision`

**Preconditions:** `DestinationRepository.findById()` trả về `makeDestination(ACTIVE)` (FX-101)

**Test Steps:**
1. Act: `service.create(makeCreateRequest(destination.getId()), actorId)`
2. Assert: `res.status() == ACTIVE`, `ActivityRepository.save()` gọi đúng 1 lần với `activity.destination.id == destination.id`

**Expected Result (PASS):** Tạo thành công, FK đúng.
**Expected Result (FAIL):** Không tạo, hoặc tạo nhưng FK sai/null.

**Current Status:** 🔴 Not written

```java
@Test
void create_whenDestinationActive_shouldSucceed() {
    Destination active = makeDestination(DestinationStatus.ACTIVE);
    when(destinationRepository.findById(active.getId())).thenReturn(Optional.of(active));
    when(activityRepository.save(any(Activity.class))).thenAnswer(inv -> inv.getArgument(0));

    ActivityResponse res = service.create(makeCreateRequest(active.getId()), ACTOR_ACCOUNT_ID);

    assertThat(res.status()).isEqualTo(ActivityStatus.ACTIVE);
    assertThat(res.destinationId()).isEqualTo(active.getId());
}
```

---

### ACT-TC-002 — `create()` reject khi `destinationId` không tồn tại

**Severity:** `HIGH`
**Feature Under Test:** `ActivityServiceImpl.create()`
**Test File:** `ActivityServiceImplTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-002`
**Oracle Source:** `KTBMS-ACTIVITY-EDS-000 §10` (`ACT_DESTINATION_NOT_FOUND`)

**Preconditions:** `destinationRepository.findById()` trả về `Optional.empty()`

**Expected Result (PASS):** throw `AppException(ACT_DESTINATION_NOT_FOUND, 404)`, `activityRepository.save()` KHÔNG được gọi.
**Expected Result (FAIL):** Tạo activity với `destinationId` không tồn tại (orphan FK), hoặc throw sai code.

**Current Status:** 🔴 Not written

---

### ACT-TC-003 — `create()` reject khi destination INACTIVE (BR-54)

**Severity:** `CRITICAL`
**Feature Under Test:** `ActivityServiceImpl.create()`
**Test File:** `ActivityServiceImplTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-003`
**Oracle Source:** `ADR-08 §Consequences` (hiện thực hoá BR-54 mà ADR-06 để ngỏ)

**Preconditions:** `destinationRepository.findById()` trả về `makeDestination(INACTIVE)` (FX-102)

**Expected Result (PASS):** throw `AppException(ACT_DESTINATION_NOT_ACTIVE, 409)`, `activityRepository.save()` KHÔNG được gọi.
**Expected Result (FAIL):** Tạo thành công dù destination INACTIVE — vi phạm trực tiếp BR-54, đây là test **quan trọng nhất** của module này.

**Current Status:** 🔴 Not written
**Implementation Note:** Đây là điểm dễ bị AI bỏ sót nhất khi implement nhanh — PHẢI có test riêng, không gộp chung với ACT-TC-002.

```java
@Test
void create_whenDestinationInactive_shouldThrow_ACT_DESTINATION_NOT_ACTIVE() {
    Destination inactive = makeDestination(DestinationStatus.INACTIVE);
    when(destinationRepository.findById(inactive.getId())).thenReturn(Optional.of(inactive));

    assertThatThrownBy(() -> service.create(makeCreateRequest(inactive.getId()), ACTOR_ACCOUNT_ID))
        .isInstanceOf(AppException.class)
        .extracting("code").isEqualTo("ACT_DESTINATION_NOT_ACTIVE");
    verify(activityRepository, never()).save(any());
}
```

---

### ACT-TC-004 — `update()` reject khi đổi sang destinationId INACTIVE

**Severity:** `HIGH`
**Feature Under Test:** `ActivityServiceImpl.update()`
**Test File:** `ActivityServiceImplTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-004`
**Oracle Source:** `KTBMS-ACTIVITY-EDS-002 §4.2` (edit case)

**Preconditions:** Activity hiện tại gắn `destination A (ACTIVE)`, request đổi sang `destination B (INACTIVE)`

**Expected Result (PASS):** throw `ACT_DESTINATION_NOT_ACTIVE`, activity KHÔNG bị đổi `destinationId`.
**Expected Result (FAIL):** Cho phép đổi sang destination B dù INACTIVE — cùng lớp lỗi với ACT-TC-003 nhưng ở nhánh `update()`, dễ bị bỏ sót nếu implement `update()` không tái dùng logic validate của `create()`.

**Current Status:** 🔴 Not written
**Implementation Note:** `create()` và `update()` PHẢI dùng chung 1 private method `validateDestinationActive(UUID destinationId)` — không viết trùng logic 2 lần (dễ lệch khi sửa sau này).

---

### ACT-TC-005 / ACT-TC-006 — `deactivate()`/`activate()` state machine

**Severity:** `HIGH`
**Feature Under Test:** `ActivityServiceImpl.deactivate()`/`activate()`
**Test File:** `ActivityServiceImplTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-005`
**Oracle Source:** `ADR-08 §Decision`

**Test Steps:** Tương tự `DST-TC-003/004/005` (Destination TDD-001) — copy pattern, đổi entity sang `Activity`/`ActivityStatus`, đổi event sang `ActivityStatusChangedEvent`.

**Expected Result (PASS):** ACTIVE ⇄ INACTIVE đúng, publish event đúng payload; gọi lặp lại cùng action → `ACT_ALREADY_ACTIVE`/`ACT_ALREADY_INACTIVE`.

**Current Status:** 🔴 Not written

---

### SECURITY TEST CASES

### ACT-TC-SEC-001 — Account thiếu `ACTIVITY_MANAGE` gọi POST → 403

**Severity:** `CRITICAL`
**OWASP:** `A01:2021 — Broken Access Control`
**CWE:** `CWE-862`
**Feature Under Test:** `POST /api/v1/activities`
**Test File:** `src/test/java/com/ventourkids/management/activity/controller/ActivityControllerSecurityTest.java`
**TDD Phase:** 🔴 RED

**Preconditions:** JWT authorities `["ACTIVITY_VIEW"]` (FX-105)

**Expected Result (PASS = an toàn):** HTTP 200 body `code:"ACT_ACCESS_DENIED"`, `status:403`, không có record mới trong DB.
**Expected Result (FAIL):** Request thành công dù thiếu quyền.

**Current Status:** 🔴 Not written

---

### INTEGRATION TEST CASES

### ACT-TC-INT-001 — Full flow: tạo Destination ACTIVE → tạo Activity → verify FK trong DB

**Severity:** `CRITICAL`
**Feature Under Test:** Full flow xuyên 2 module (Destination + Activity)
**Test File:** `src/test/java/com/ventourkids/management/activity/ActivityIntegrationTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-007`

**Preconditions:** PostgreSQL container (Testcontainers), Hibernate `ddl-auto:update` tạo cả bảng `destinations` và `activity_templates`.

**Test Steps:**
1. `POST /api/v1/destinations` (JWT đủ quyền cả 2 module) → lấy `destinationId`
2. `POST /api/v1/activities` với `destinationId` vừa tạo
3. Query DB: `SELECT destination_id FROM activity_templates WHERE id = :activityId`

**Expected Result (PASS):** `destination_id` trong DB khớp đúng `destinationId` bước 1, FK constraint không lỗi.
**Expected Result (FAIL):** FK vi phạm constraint, hoặc `destination_id` sai/null.

**DB Assertion:**
```java
Activity record = entityManager.find(Activity.class, activityId);
assertThat(record.getDestination().getId()).isEqualTo(destinationId);
```

**Current Status:** 🔴 Not written

---

## 5. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN (commit) |
|-------|-----------|-----------------|-------------------|
| `ACT-TC-001` | `ActivityServiceImplTest.java` | `[ ]` | — |
| `ACT-TC-002` | `ActivityServiceImplTest.java` | `[ ]` | — |
| `ACT-TC-003` | `ActivityServiceImplTest.java` | `[ ]` | — |
| `ACT-TC-004` | `ActivityServiceImplTest.java` | `[ ]` | — |
| `ACT-TC-005/006` | `ActivityServiceImplTest.java` | `[ ]` | — |
| `ACT-TC-SEC-001` | `ActivityControllerSecurityTest.java` | `[ ]` | — |
| `ACT-TC-INT-001` | `ActivityIntegrationTest.java` | `[ ]` | — |

### 5.1 Red Gate Protocol

```java
public class ActivityServiceImpl implements ActivityService {
    @Override
    public ActivityResponse create(CreateActivityRequest req, UUID actorAccountId) {
        throw new UnsupportedOperationException("Not implemented — Red Phase stub");
    }
    // ... tương tự các method khác
}
```

> ⚠️ Lưu ý riêng cho module này: `ACT-TC-003`/`ACT-TC-004` PHẢI vẫn FAIL với stub trên (vì stub throw `UnsupportedOperationException`, không phải `AppException(ACT_DESTINATION_NOT_ACTIVE)`) — nếu assertion dùng `assertThatThrownBy(...).isInstanceOf(AppException.class)` một cách lỏng lẻo (không check `code`), có thể vô tình PASS nhầm với stub (vì `UnsupportedOperationException` không phải `AppException`, test sẽ FAIL đúng — nhưng cần double-check nếu sau này đổi cách viết assertion).

---

*TDD-001 Backend v1.0 — Activity Catalog Management, tạo 2026-07-02.*
