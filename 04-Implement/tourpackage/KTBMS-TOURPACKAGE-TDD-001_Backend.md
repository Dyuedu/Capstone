# KTBMS-TOURPACKAGE-TDD-001 — Backend Test Cases

| Field | Value |
| --------------- | ---------------------------------------- |
| **Document ID** | `KTBMS-TOURPACKAGE-TDD-001` |
| **Parent** | `KTBMS-TOURPACKAGE-TDD-000_Overview.md` |
| **Applies to** | `05-Development/ventourkid-api` |

---

## Test Fixtures

```java
// Props Isolation Pattern

private Destination makeDestination(DestinationStatus status) { /* xem KTBMS-DESTINATION-TDD-001 */ }
private Activity makeActivity(Destination destination, ActivityStatus status) { /* xem KTBMS-ACTIVITY-TDD-001 */ }

private TourPackage makeTourPackage(TourPackageStatus status) {
    TourPackage p = new TourPackage();
    p.setId(UUID.randomUUID());
    p.setName("Khám phá Bảo tàng & Làng nghề");
    p.setTargetGrade("Khối 4 - 5");
    p.setStatus(status);
    p.setCreatedByStaffProfileId(UUID.randomUUID());
    p.setCreatedAt(Instant.now());
    p.setUpdatedAt(Instant.now());
    return p;
}

private AddItineraryItemRequest makeItineraryRequest(UUID activityId) {
    AddItineraryItemRequest req = new AddItineraryItemRequest();
    req.setStartTime(Instant.parse("2026-09-15T08:00:00Z"));
    req.setActivityId(activityId);
    return req;
}
```

---

### PKG-TC-001 — `create()` mặc định status DRAFT

**Severity:** `HIGH`
**Feature Under Test:** `TourPackageServiceImpl.create()`
**Test File:** `src/test/java/com/ventourkids/management/tourcatalog/service/TourPackageServiceImplTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-001`
**Oracle Source:** `ADR-09 §Decision`

**Expected Result (PASS):** `res.status() == DRAFT`.
**Expected Result (FAIL):** Status khác DRAFT hoặc null.

**Current Status:** 🔴 Not written

---

### PKG-TC-002 — `publish()` thành công dù thiếu `durationDays`/`basePrice`

**Severity:** `HIGH`
**Feature Under Test:** `TourPackageServiceImpl.publish()`
**Test File:** `TourPackageServiceImplTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-002`
**Oracle Source:** `ADR-09 §Consequences` ("publish() KHÔNG bắt buộc có itinerary/field gap đầy đủ")

**Preconditions:** `TourPackage{status: DRAFT, durationDays: null, basePrice: null}`

**Test Steps:**
1. Act: `service.publish(pkg.getId(), ACTOR_ACCOUNT_ID)`
2. Assert: `res.status() == PUBLISHED`, không throw exception nào liên quan field thiếu

**Expected Result (PASS):** Publish thành công.
**Expected Result (FAIL):** Throw validation error đòi hỏi `durationDays`/`basePrice` — đây là ràng buộc KHÔNG có căn cứ (không có BR nào yêu cầu), nếu implementation tự thêm là vi phạm nguyên tắc "không suy diễn constraint không có căn cứ".

**Current Status:** 🔴 Not written
**Implementation Note:** Đây là test "phủ định" quan trọng — dễ bị AI tự ý thêm validation "hợp lý nhưng sai" (over-engineering) nếu không có test này chặn lại.

---

### PKG-TC-003 — `addItineraryItem()` thành công khi Activity ACTIVE + Destination ACTIVE

**Severity:** `CRITICAL`
**Feature Under Test:** `TourPackageServiceImpl.addItineraryItem()`
**Test File:** `TourPackageServiceImplTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-003`
**Oracle Source:** `ADR-09 §Consequences`

**Preconditions:** `Activity{status: ACTIVE, destination: Destination{status: ACTIVE}}` (FX-201)

**Expected Result (PASS):** Item được tạo, `activityRepository`/`itemRepository` gọi đúng.
**Expected Result (FAIL):** Không tạo được dù đủ điều kiện, hoặc tạo sai FK.

**Current Status:** 🔴 Not written

---

### PKG-TC-004 — `addItineraryItem()` reject khi Activity thuộc Destination INACTIVE

**Severity:** `CRITICAL`
**Feature Under Test:** `TourPackageServiceImpl.addItineraryItem()`
**Test File:** `TourPackageServiceImplTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-004`
**Oracle Source:** `ADR-08 §Consequences` (gap 2 tầng), `ADR-09 §Consequences` (module này xử lý gap)

**Preconditions:** `Activity{status: ACTIVE, destination: Destination{status: INACTIVE}}` (FX-202)

**Expected Result (PASS):** throw `AppException(PKG_ACTIVITY_NOT_USABLE, 409)`, KHÔNG tạo item.
**Expected Result (FAIL):** Tạo thành công dù destination của activity đã INACTIVE — đây là test **quan trọng nhất** của cả chuỗi 3 module (validate xuyên 2 tầng quan hệ).

**Current Status:** 🔴 Not written
**Implementation Note:** Phải load `activity.getDestination().getStatus()` (lazy-load qua JPA relation thật, KHÔNG query UUID rời) — đúng lý do chọn FK thật thay vì UUID-only ở ADR-06/08.

```java
@Test
void addItineraryItem_whenActivityDestinationInactive_shouldThrow_PKG_ACTIVITY_NOT_USABLE() {
    Destination inactiveDest = makeDestination(DestinationStatus.INACTIVE);
    Activity activity = makeActivity(inactiveDest, ActivityStatus.ACTIVE);
    TourPackage pkg = makeTourPackage(TourPackageStatus.DRAFT);
    when(tourPackageRepository.findById(pkg.getId())).thenReturn(Optional.of(pkg));
    when(activityRepository.findById(activity.getId())).thenReturn(Optional.of(activity));

    assertThatThrownBy(() -> service.addItineraryItem(pkg.getId(), makeItineraryRequest(activity.getId()), ACTOR_ACCOUNT_ID))
        .isInstanceOf(AppException.class)
        .extracting("code").isEqualTo("PKG_ACTIVITY_NOT_USABLE");
    verify(itineraryItemRepository, never()).save(any());
}
```

---

### PKG-TC-005 — `archive()` là terminal, không có transition ra khỏi ARCHIVED

**Severity:** `HIGH`
**Feature Under Test:** `TourPackageServiceImpl` state machine
**Test File:** `TourPackageServiceImplTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-005`
**Oracle Source:** `ADR-09 §Decision`

**Test Steps:** Với package `status=ARCHIVED`, gọi lần lượt `publish()`, `deactivate()`, `reactivate()`.

**Expected Result (PASS):** Cả 3 lời gọi đều throw `PKG_INVALID_STATUS_TRANSITION`.
**Expected Result (FAIL):** Bất kỳ lời gọi nào thành công — vi phạm invariant terminal state.

**Current Status:** 🔴 Not written

---

### PKG-TC-006 — Public search CHỈ trả PUBLISHED

**Severity:** `CRITICAL`
**Feature Under Test:** `PublicTourPackageServiceImpl.searchPublic()`
**Test File:** `src/test/java/com/ventourkids/management/tourcatalog/service/PublicTourPackageServiceImplTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-006`
**Oracle Source:** `BR-04`, `BR-54` (đã xác minh)

**Preconditions:** DB có 4 package: DRAFT, PUBLISHED, ARCHIVED, DEACTIVATED

**Expected Result (PASS):** Kết quả trả về CHỈ chứa package PUBLISHED, đúng 1 phần tử.
**Expected Result (FAIL):** Lẫn bất kỳ package nào khác PUBLISHED — vi phạm trực tiếp BR-04/BR-54, đây là bug bảo mật/nghiệp vụ nghiêm trọng nhất module.

**Current Status:** 🔴 Not written

---

### PKG-TC-007 — Public detail của package DRAFT → 404 (không lộ tồn tại)

**Severity:** `CRITICAL`
**Feature Under Test:** `PublicTourPackageServiceImpl.findPublicById()`
**Test File:** `PublicTourPackageServiceImplTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-007`
**Oracle Source:** `KTBMS-TOURPACKAGE-EDS-001 §9.3` (thiết kế 404 không phân biệt)

**Preconditions:** DB có 1 package DRAFT tồn tại thật (id hợp lệ)

**Expected Result (PASS):** throw `AppException(PKG_TOURPACKAGE_NOT_FOUND, 404)` — GIỐNG HỆT case id không tồn tại thật sự (không có message/code riêng biệt tiết lộ "package này có tồn tại nhưng chưa publish").
**Expected Result (FAIL):** Trả về dữ liệu package DRAFT, HOẶC trả lỗi khác biệt (vd 403) làm lộ thông tin "record này tồn tại".

**Current Status:** 🔴 Not written

---

### SECURITY TEST CASES

### PKG-TC-SEC-001 — Public endpoint KHÔNG kèm Authorization header → vẫn 200

**Severity:** `CRITICAL`
**OWASP:** `A01:2021 — Broken Access Control` *(chiều ngược — kiểm tra KHÔNG bị chặn nhầm)*
**Feature Under Test:** `GET /api/v1/public/tour-packages`
**Test File:** `src/test/java/com/ventourkids/management/tourcatalog/controller/PublicTourPackageControllerSecurityTest.java`
**TDD Phase:** 🔴 RED

**Test Steps (Attack Simulation ngược):**
1. Gọi `GET /api/v1/public/tour-packages` KHÔNG kèm header `Authorization`
2. Kiểm tra response

**Expected Result (PASS = đúng thiết kế):** HTTP 200, danh sách package PUBLISHED trả về bình thường.
**Expected Result (FAIL = lỗi cấu hình bảo mật):** HTTP 401/403 — nghĩa là `SecurityConfig` chặn nhầm route public, vi phạm trực tiếp BR-69 và chặn toàn bộ Guest truy cập trang chủ đặt tour.

**Current Status:** 🔴 Not written
**Implementation Note:** Đây là test "ngược chiều" hiếm gặp trong dự án (mọi test security khác đều kiểm tra "phải bị chặn" — test này kiểm tra "không được phép bị chặn"). Review kỹ khi viết để không nhầm lẫn assertion.

---

### PKG-TC-SEC-002 — Staff endpoint thiếu `TOURPACKAGE_MANAGE` → 403

**Severity:** `CRITICAL`
**CWE:** `CWE-862`
**Feature Under Test:** `POST /api/v1/tour-packages`
**Test File:** `src/test/java/com/ventourkids/management/tourcatalog/controller/TourPackageControllerSecurityTest.java`
**TDD Phase:** 🔴 RED

**Preconditions:** JWT authorities `["TOURPACKAGE_VIEW"]`

**Expected Result (PASS):** HTTP 200 body `code:"PKG_ACCESS_DENIED"`, `status:403`.
**Expected Result (FAIL):** Tạo thành công dù thiếu quyền.

**Current Status:** 🔴 Not written

---

### INTEGRATION TEST CASES

### PKG-TC-INT-001 — Full flow xuyên 3 module: Destination → Activity → TourPackage → publish → public query

**Severity:** `CRITICAL`
**Feature Under Test:** Full flow xuyên `management.destination` + `management.activity` + `management.tourcatalog`
**Test File:** `src/test/java/com/ventourkids/management/tourcatalog/TourPackageIntegrationTest.java`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-010`

**Preconditions:** PostgreSQL container (Testcontainers), cả 3 bảng `destinations`/`activity_templates`/`tour_packages`/`tour_package_itinerary_item` tồn tại qua `ddl-auto:update`.

**Test Steps:**
1. `POST /api/v1/destinations` (staff JWT) → `destinationId`, status ACTIVE
2. `POST /api/v1/activities` với `destinationId` trên → `activityId`
3. `POST /api/v1/tour-packages` → `packageId`, status DRAFT
4. `POST /api/v1/tour-packages/:packageId/itinerary-items` với `activityId` trên → thành công
5. `PATCH /api/v1/tour-packages/:packageId/publish` → status PUBLISHED
6. `GET /api/v1/public/tour-packages/:packageId` **không kèm JWT** → 200, `destinationNames` chứa đúng tên destination bước 1

**Expected Result (PASS):** Toàn bộ chuỗi 6 bước thành công, dữ liệu nhất quán xuyên suốt.
**Expected Result (FAIL):** Bất kỳ bước nào lỗi, hoặc bước 6 không trả đúng `destinationNames` (chứng tỏ join 2 tầng sai).

**Current Status:** 🔴 Not written

---

## 5. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN (commit) |
|-------|-----------|-----------------|-------------------|
| `PKG-TC-001` | `TourPackageServiceImplTest.java` | `[ ]` | — |
| `PKG-TC-002` | `TourPackageServiceImplTest.java` | `[ ]` | — |
| `PKG-TC-003` | `TourPackageServiceImplTest.java` | `[ ]` | — |
| `PKG-TC-004` | `TourPackageServiceImplTest.java` | `[ ]` | — |
| `PKG-TC-005` | `TourPackageServiceImplTest.java` | `[ ]` | — |
| `PKG-TC-006` | `PublicTourPackageServiceImplTest.java` | `[ ]` | — |
| `PKG-TC-007` | `PublicTourPackageServiceImplTest.java` | `[ ]` | — |
| `PKG-TC-SEC-001` | `PublicTourPackageControllerSecurityTest.java` | `[ ]` | — |
| `PKG-TC-SEC-002` | `TourPackageControllerSecurityTest.java` | `[ ]` | — |
| `PKG-TC-INT-001` | `TourPackageIntegrationTest.java` | `[ ]` | — |

### 5.1 Red Gate Protocol

```java
public class TourPackageServiceImpl implements TourPackageService {
    @Override
    public TourPackageResponse create(CreateTourPackageRequest req, UUID actorProfileId, UUID actorAccountId) {
        throw new UnsupportedOperationException("Not implemented — Red Phase stub");
    }
    // ... tương tự các method khác
}

public class PublicTourPackageServiceImpl implements PublicTourPackageService {
    @Override
    public List<PublicTourPackageResponse> searchPublic(PublicTourPackageFilter filter) {
        throw new UnsupportedOperationException("Not implemented — Red Phase stub");
    }
}
```

> ⚠️ **Lưu ý đặc biệt cho `PKG-TC-SEC-001`:** stub `throw` ở SERVICE layer không ảnh hưởng gì tới việc CONTROLLER có bị Spring Security chặn hay không (2 tầng độc lập). Test này vẫn phải FAIL ở Red Phase, nhưng vì lý do khác: endpoint gọi tới sẽ trả `500` (do service throw) thay vì `200` như kỳ vọng — chứ KHÔNG phải vì bị chặn 401/403. Cần phân biệt rõ 2 loại FAIL này khi review Red Gate, tránh nhầm "test FAIL vì lý do đúng" với "test FAIL vì lý do sai" (vd security config thật sự bị cấu hình sai ngay từ đầu, che giấu bởi service cũng đang throw).

---

*TDD-001 Backend v1.0 — Tour Package Management, tạo 2026-07-02.*
