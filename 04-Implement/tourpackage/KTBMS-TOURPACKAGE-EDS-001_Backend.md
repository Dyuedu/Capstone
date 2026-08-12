# KTBMS-TOURPACKAGE-EDS-001 — Backend Specification

| Field                 | Value                                                                  |
| --------------------- | ---------------------------------------------------------------------- |
| **Document ID** | `KTBMS-TOURPACKAGE-EDS-001`                                          |
| **Parent**      | `KTBMS-TOURPACKAGE-EDS-000_Overview.md`                              |
| **Version**     | `1.1`                                                                |
| **Date**        | `2026-07-29`                                                         |
| **Status**      | Approved — reconciled to code                                          |
| **Applies to**  | `05-Development/ventourkid-api`                                      |
| **Package**     | `com.ventourkids.management.tourcatalog` (đã implement)            |

> Hiện thực hoá ADR-09. Xem `KTBMS-TOURPACKAGE-EDS-000_Overview.md` cho Traceability Matrix, Error Codes, Authorization Matrix dùng chung.

> **✅/⚠ Đối chiếu code (2026-07-29):** `TourPackageController` + `PublicTourPackageController`. Đã sửa §9.1: bổ sung nhóm ẢNH (`with-images`/`/images`/reorder/cover/delete + `PKG_IMAGE_*`) và PATCH itinerary-item; **tag là chuỗi** (`/tags/{tag}`, `PKG_TAG_INVALID`) không phải tagId; `GET /api/v1/tags`. Status `DRAFT/PUBLISHED/ARCHIVED/DEACTIVATED`. Itinerary-item có `title`/`description`/`sortOrder` (align booking — xem BOOKING-EDS-001 §5.4). `PKG_ACTIVITY_NOT_USABLE` khi activity thuộc destination INACTIVE. `ddl-auto: none`.

---

## MỤC LỤC

5. [Static Modeling](#5-static-modeling)
6. [Dynamic Modeling](#6-dynamic-modeling)
7. [Interface Specification](#8-interface-specification)
8. [API Specification](#9-api-specification)
9. [Quy trình Triển khai Backend](#11-quy-trình-triển-khai-backend)
10. [Rollback &amp; Incident Runbook](#12-rollback--incident-runbook)

---

## 5. Static Modeling

### 5.1. Class Diagram (PlantUML)

```plantuml
@startuml TourPackage_ClassDiagram
skinparam classAttributeIconSize 0
skinparam classFontStyle bold
skinparam backgroundColor #FAFAFA
skinparam ArrowColor #555555
skinparam ClassBorderColor #2E75B6
skinparam ClassHeaderBackgroundColor #D5E8F0

enum TourPackageStatus {
  DRAFT
  PUBLISHED
  ARCHIVED
  DEACTIVATED
}

class TourPackage {
  + id: UUID
  + name: String
  + targetGrade: String       ' ERD: target_grade
  + description: String?
  + durationDays: Integer?    ' GAP field — Confidence Trung bình, xem ADR-09 §Context
  + minCapacity: Integer?     ' GAP field
  + maxCapacity: Integer?     ' GAP field
  + basePrice: BigDecimal?    ' GAP field
  + status: TourPackageStatus
  + createdByStaffProfileId: UUID   ' UUID thô, không FK — pattern Booking ADR-02
  + updatedByStaffProfileId: UUID?
  + createdAt: Instant
  + updatedAt: Instant
}

class TourPackageItineraryItem {
  + id: UUID
  + startTime: Instant       ' ERD: start_time
  + createdAt: Instant
  + updatedAt: Instant
}

class Tag {
  + id: UUID
  + name: String
  + description: String?
  + createdAt: Instant
  + updatedAt: Instant
}

class TourPackageTag {
  + updatedAt: Instant
  ' composite key (tourPackageId, tagId) — xem §5.3
}

class Activity {
  + id: UUID
  ' xem KTBMS-ACTIVITY-EDS-001 §5.3
}

TourPackage "1" *-- "many" TourPackageItineraryItem : itineraryItems
TourPackageItineraryItem "many" --> "1" Activity : activity (FK thật, cùng bounded context — ADR-09)
TourPackage "many" -- "many" Tag : tags (qua TourPackageTag)
TourPackage ..> TourPackageStatus

@enduml
```

### 5.2. Độ tin cậy của các field (Confidence Level)

| Field                                                                                                            | Nguồn                                                                                                                                          | Độ tin cậy                                                                                                                                           |
| ---------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `name`, `targetGrade`, `description`, `status`, `createdByStaffProfileId`, `updatedByStaffProfileId` | ERD (`tour_packages` box)                                                                                                                     | **Cao**                                                                                                                                           |
| `TourPackageItineraryItem` (`startTime`, `activityId`)                                                     | ERD (`tour_package_itinerary_item` box)                                                                                                       | **Cao**                                                                                                                                           |
| `Tag`, `TourPackageTag`                                                                                      | ERD (`tags`, `tour_package_tags` box)                                                                                                       | **Cao**                                                                                                                                           |
| `durationDays`, `minCapacity`, `maxCapacity`, `basePrice`                                                | KHÔNG có trong ERD — suy ra từ 2 nguồn độc lập đồng thuận (UI prototype 2 màn hình + SRS`UC-OPS-15`/`UC-PUB-03/04`)            | **Trung bình** — xem ADR-09 §Context/Rationale, khác với gap field của Destination (KHÔNG đưa vào) vì có bằng chứng mạnh hơn hẳn |
| `status` 4 giá trị (DRAFT/PUBLISHED/ARCHIVED/DEACTIVATED)                                                    | ERD có cột`status` (kiểu String, không có enum values) + `business_rule.md` BR-04/BR-54 (đã tự xác minh) nêu rõ 4 giá trị này | **Cao**                                                                                                                                           |

### 5.2.1. Thay đổi so với thiết kế ban đầu

- Không có — lần đầu thiết kế module này.

### 5.3. JPA Entity

```java
package com.ventourkids.management.tourcatalog.entity;

import jakarta.persistence.*;
import java.math.BigDecimal;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

@Entity
@Table(name = "tour_packages")
public class TourPackage {
    @Id
    private UUID id;

    @Column(nullable = false, length = 200)
    private String name;

    @Column(name = "target_grade", length = 100)
    private String targetGrade;

    @Column(columnDefinition = "TEXT")
    private String description;

    @Column(name = "duration_days")
    private Integer durationDays; // GAP field — Confidence Trung bình, ADR-09

    @Column(name = "min_capacity")
    private Integer minCapacity; // GAP field

    @Column(name = "max_capacity")
    private Integer maxCapacity; // GAP field

    @Column(name = "base_price", precision = 14, scale = 2)
    private BigDecimal basePrice; // GAP field

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private TourPackageStatus status = TourPackageStatus.DRAFT;

    @Column(name = "created_by_staff_profile_id", nullable = false)
    private UUID createdByStaffProfileId; // UUID thô — pattern Booking ADR-02, không JPA FK sang Identity

    @Column(name = "updated_by_staff_profile_id")
    private UUID updatedByStaffProfileId;

    @Column(name = "created_at", nullable = false)
    private Instant createdAt;

    @Column(name = "updated_at", nullable = false)
    private Instant updatedAt;

    @OneToMany(mappedBy = "tourPackage", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<TourPackageItineraryItem> itineraryItems = new ArrayList<>();

    @OneToMany(mappedBy = "tourPackage", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<TourPackageTag> tags = new ArrayList<>();

    @PrePersist
    void prePersist() {
        Instant now = Instant.now();
        if (id == null) id = UUID.randomUUID();
        createdAt = now;
        updatedAt = now;
    }

    @PreUpdate
    void preUpdate() { updatedAt = Instant.now(); }

    // getters / setters
}
```

```java
package com.ventourkids.management.tourcatalog.entity;

import com.ventourkids.management.activity.entity.Activity;
import jakarta.persistence.*;
import java.time.Instant;
import java.util.UUID;

@Entity
@Table(name = "tour_package_itinerary_item")
public class TourPackageItineraryItem {
    @Id
    private UUID id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "tour_package_id", nullable = false)
    private TourPackage tourPackage;

    @Column(name = "start_time", nullable = false)
    private Instant startTime;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "activity_id", nullable = false)
    private Activity activity; // FK thật — cùng bounded context (ADR-09)

    @Column(name = "created_at", nullable = false)
    private Instant createdAt;

    @Column(name = "updated_at", nullable = false)
    private Instant updatedAt;

    @PrePersist
    void prePersist() {
        Instant now = Instant.now();
        if (id == null) id = UUID.randomUUID();
        createdAt = now;
        updatedAt = now;
    }

    @PreUpdate
    void preUpdate() { updatedAt = Instant.now(); }

    // getters / setters
}
```

```java
package com.ventourkids.management.tourcatalog.entity;

public enum TourPackageStatus {
    DRAFT,
    PUBLISHED,
    ARCHIVED,
    DEACTIVATED
}
```

> `Tag`, `TourPackageTag` theo cùng convention — `Tag{id, name, description, createdAt, updatedAt}`, `TourPackageTag` dùng `@EmbeddedId` composite key `(tourPackageId, tagId)` + `updatedAt`, theo đúng pattern `RolePermissionAssignment`/`AccountRoleAssignment` đã có trong `features.identity`.

---

## 6. Dynamic Modeling

### 6.1. State Machine — Tour Package Status (thực thi ADR-09)

```plantuml
@startuml TourPackage_StateMachine
skinparam backgroundColor #FAFAFA
skinparam StateBackgroundColor #D5E8F0
skinparam StateBorderColor #2E75B6

[*] --> DRAFT : create() [permission TOURPACKAGE_MANAGE]

DRAFT --> PUBLISHED : publish() [BR-04 — KHÔNG bắt buộc có itinerary item, xem ADR-09 §Consequences]
PUBLISHED --> DEACTIVATED : deactivate()
DEACTIVATED --> PUBLISHED : reactivate()
DRAFT --> ARCHIVED : archive() [huỷ bản nháp]
PUBLISHED --> ARCHIVED : archive()
DEACTIVATED --> ARCHIVED : archive()

note right of ARCHIVED
  Invariant (ADR-09): ARCHIVED là terminal —
  KHÔNG có transition nào ra khỏi ARCHIVED.
end note

@enduml
```

### 6.2. Sequence Diagram — Happy Path: Thêm Itinerary Item (validate 2 tầng)

```plantuml
@startuml TourPackage_Seq_AddItineraryItem
skinparam sequenceArrowThickness 2
skinparam backgroundColor #FAFAFA

actor "Tour Operator Staff" as Actor
participant "TourPackageController" as Ctrl
participant "TourPackageServiceImpl" as Service
participant "ActivityRepository" as ActRepo
participant "TourPackageItineraryItemRepository" as ItemRepo
database "PostgreSQL" as DB

Actor -> Ctrl ++ : POST /api/v1/tour-packages/:id/itinerary-items\n{startTime, activityId}
Ctrl -> Ctrl : @PreAuthorize hasAuthority('TOURPACKAGE_MANAGE')
Ctrl -> Service ++ : addItineraryItem(packageId, req, actorAccountId)
Service -> ActRepo ++ : findById(req.activityId)
ActRepo --> Service -- : Activity (status=?, destination.status=?)
Service -> Service : validate activity != null [PKG_ACTIVITY_NOT_FOUND]\nvalidate activity.status==ACTIVE AND activity.destination.status==ACTIVE [PKG_ACTIVITY_NOT_USABLE]
Service -> ItemRepo ++ : save(new TourPackageItineraryItem)
ItemRepo -> DB ++ : INSERT tour_package_itinerary_item
DB --> ItemRepo -- : ok
ItemRepo --> Service -- : TourPackageItineraryItem
Service --> Ctrl -- : TourPackageItineraryItemResponse
Ctrl --> Actor -- : 201 Created

note right
  Đây là chỗ hiện thực hoá gap 2 tầng
  ("Activity ACTIVE nhưng Destination INACTIVE")
  mà ADR-08 §Consequences để lại cho module này xử lý.
end note

@enduml
```

### 6.3. Sequence Diagram — Public Browse (không auth)

```plantuml
@startuml TourPackage_Seq_PublicBrowse
skinparam backgroundColor #FAFAFA

actor "Guest (chưa đăng nhập)" as Guest
participant "PublicTourPackageController" as PubCtrl
participant "TourPackageServiceImpl" as Service
participant "TourPackageRepository" as Repo
database "PostgreSQL" as DB

Guest -> PubCtrl ++ : GET /api/v1/public/tour-packages?targetGrade=&durationDays=&tag=\n(KHÔNG có Authorization header)
PubCtrl -> PubCtrl : SecurityConfig permitAll() — KHÔNG có @PreAuthorize, KHÔNG check JWT
PubCtrl -> Service ++ : searchPublic(filters)
Service -> Repo ++ : findByStatusAndFilters(PUBLISHED, filters)\n' loại trừ ARCHIVED/DEACTIVATED ngay ở query, KHÔNG filter sau ở tầng service
Repo -> DB ++ : SELECT ... WHERE status = 'PUBLISHED' AND ...
DB --> Repo -- : rows
Repo --> Service -- : List<TourPackage>
Service --> PubCtrl -- : List<PublicTourPackageResponse>
PubCtrl --> Guest -- : 200 OK (không kèm field nội bộ như createdByStaffProfileId)

@enduml
```

### 6.4. Sequence Diagram — Error Path: Thêm itinerary item với Activity thuộc Destination INACTIVE

```plantuml
@startuml TourPackage_Seq_ErrorPath
skinparam backgroundColor #FAFAFA

actor "Tour Operator Staff" as Actor
participant "TourPackageController" as Ctrl
participant "TourPackageServiceImpl" as Service
participant "ActivityRepository" as ActRepo

Actor -> Ctrl ++ : POST /api/v1/tour-packages/:id/itinerary-items\n{activityId: "<activity thuộc destination INACTIVE>"}
Ctrl -> Service ++ : addItineraryItem(packageId, req, actorAccountId)
Service -> ActRepo ++ : findById(req.activityId)
ActRepo --> Service -- : Activity (status=ACTIVE, destination.status=INACTIVE)
Service -> Service : validate destination.status==ACTIVE → FAIL
Service --> Ctrl -- : throw AppException(PKG_ACTIVITY_NOT_USABLE, 409)
Ctrl --> Actor -- : HTTP 200 body {success:false, code:"PKG_ACTIVITY_NOT_USABLE", status:409}

@enduml
```

---

## 8. Interface Specification

### 8.1. Service Interface

```java
package com.ventourkids.management.tourcatalog.service;

public interface TourPackageService {
    TourPackageResponse create(CreateTourPackageRequest req, UUID actorProfileId, UUID actorAccountId);
    TourPackageResponse update(UUID id, UpdateTourPackageRequest req, UUID actorProfileId, UUID actorAccountId);
    TourPackageResponse findById(UUID id); // staff — trả đủ field kể cả DRAFT/ARCHIVED
    List<TourPackageResponse> findAll(TourPackageStatus statusFilter, String keyword);

    TourPackageResponse publish(UUID id, UUID actorAccountId);     // DRAFT|DEACTIVATED -> PUBLISHED
    TourPackageResponse deactivate(UUID id, UUID actorAccountId);  // PUBLISHED -> DEACTIVATED
    TourPackageResponse reactivate(UUID id, UUID actorAccountId);  // DEACTIVATED -> PUBLISHED
    TourPackageResponse archive(UUID id, UUID actorAccountId);     // DRAFT|PUBLISHED|DEACTIVATED -> ARCHIVED (terminal)

    TourPackageItineraryItemResponse addItineraryItem(UUID packageId, AddItineraryItemRequest req, UUID actorAccountId); // PKG_ACTIVITY_NOT_FOUND / PKG_ACTIVITY_NOT_USABLE
    void removeItineraryItem(UUID packageId, UUID itemId, UUID actorAccountId);
    List<TourPackageItineraryItemResponse> findItineraryItems(UUID packageId);

    void attachTag(UUID packageId, String tag, UUID actorAccountId); // tag là chuỗi (validate PKG_TAG_INVALID), không phải tagId
    void detachTag(UUID packageId, UUID tagId, UUID actorAccountId);
}

// Public — KHÔNG dùng chung interface với staff, tách biệt để không lộ nhầm field/method nội bộ
public interface PublicTourPackageService {
    List<PublicTourPackageResponse> searchPublic(PublicTourPackageFilter filter); // CHỈ status=PUBLISHED
    PublicTourPackageResponse findPublicById(UUID id); // PKG_TOURPACKAGE_NOT_FOUND nếu không tồn tại HOẶC không PUBLISHED (không phân biệt 2 case — tránh lộ tồn tại của DRAFT)
}
```

### 8.2. DTO chính

```java
public class CreateTourPackageRequest {
    @NotBlank @Size(max = 200) String name;
    @NotBlank @Size(max = 100) String targetGrade;
    String description;
    @Positive Integer durationDays;
    @PositiveOrZero Integer minCapacity;
    @Positive Integer maxCapacity;
    @Positive BigDecimal basePrice;
}

public record TourPackageResponse(
    UUID id, String name, String targetGrade, String description,
    Integer durationDays, Integer minCapacity, Integer maxCapacity, BigDecimal basePrice,
    TourPackageStatus status, List<String> tagNames,
    Instant createdAt, Instant updatedAt
) {}

public class AddItineraryItemRequest {
    @NotNull Instant startTime;
    @NotNull UUID activityId;
}

public record TourPackageItineraryItemResponse(
    UUID id, Instant startTime, UUID activityId, String activityName, UUID destinationId, String destinationName
) {}

// Public — KHÔNG có createdByStaffProfileId/updatedByStaffProfileId, KHÔNG có status khác PUBLISHED
public record PublicTourPackageResponse(
    UUID id, String name, String targetGrade, String description,
    Integer durationDays, Integer minCapacity, Integer maxCapacity, BigDecimal basePrice,
    List<String> destinationNames, // derived — distinct từ itinerary items, KHÔNG lưu field "destination" đơn (ADR-09)
    List<String> tagNames
) {}

public class PublicTourPackageFilter {
    String targetGrade;
    Integer durationDays;
    String destinationName; // filter theo tên destination (derived join)
    String tag;
    BigDecimal minPrice;
    BigDecimal maxPrice;
    String keyword;
}
```

### 8.3. Repository Interface

```java
public interface TourPackageRepository extends JpaRepository<TourPackage, UUID> {
    @Query("SELECT p FROM TourPackage p WHERE (:status IS NULL OR p.status = :status) " +
           "AND (:keyword IS NULL OR LOWER(p.name) LIKE LOWER(CONCAT('%', :keyword, '%')))")
    List<TourPackage> search(@Param("status") TourPackageStatus status, @Param("keyword") String keyword);

    // Public — CHỈ status=PUBLISHED, filter ngay ở query (KHÔNG filter sau ở service — xem AI Prompt Constraint C3)
    @Query("SELECT DISTINCT p FROM TourPackage p JOIN p.itineraryItems i JOIN i.activity a JOIN a.destination d " +
           "WHERE p.status = 'PUBLISHED' " +
           "AND (:targetGrade IS NULL OR p.targetGrade = :targetGrade) " +
           "AND (:durationDays IS NULL OR p.durationDays = :durationDays) " +
           "AND (:destinationName IS NULL OR LOWER(d.name) LIKE LOWER(CONCAT('%', :destinationName, '%')))")
    List<TourPackage> searchPublic(@Param("targetGrade") String targetGrade, @Param("durationDays") Integer durationDays,
                                    @Param("destinationName") String destinationName);
}

public interface TourPackageItineraryItemRepository extends JpaRepository<TourPackageItineraryItem, UUID> {
    List<TourPackageItineraryItem> findByTourPackage_IdOrderByStartTimeAsc(UUID tourPackageId);
}

public interface TagRepository extends JpaRepository<Tag, UUID> {
    Optional<Tag> findByNameIgnoreCase(String name);
}

public interface TourPackageTagRepository extends JpaRepository<TourPackageTag, TourPackageTagId> {
    List<TourPackageTag> findByTourPackage_Id(UUID tourPackageId);
}
```

---

## 9. API Specification

### 9.1. Endpoints Table — Nội bộ (Staff)

| Method     | Path                                                  | Permission (ADR-05)                                                                                                                                                         |
| ---------- | ----------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
> **Cập nhật 2026-07-29:** thêm nhóm endpoint ẢNH (thiếu ở bản gốc); sửa tag `:tagId` → `{tag}` (chuỗi); thêm PATCH itinerary-item + GET /tags.

| Method     | Path                                                  | Permission (ADR-05)                                                                                                                                                         |
| ---------- | ----------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `POST`   | `/api/v1/tour-packages`                             | `TOURPACKAGE_MANAGE`                                                                                                                                                      |
| `POST`   | `/api/v1/tour-packages/with-images` (multipart: `package`, `images[]`, `coverIndex`, `captions`) | `TOURPACKAGE_MANAGE` — tạo kèm ảnh |
| `GET`    | `/api/v1/tour-packages?status=&keyword=`            | `TOURPACKAGE_VIEW`                                                                                                                                                        |
| `GET`    | `/api/v1/tour-packages/:id`                         | `TOURPACKAGE_VIEW`                                                                                                                                                        |
| `PATCH`  | `/api/v1/tour-packages/:id`                         | `TOURPACKAGE_MANAGE`                                                                                                                                                      |
| `PATCH`  | `/api/v1/tour-packages/:id/publish` · `/deactivate` · `/reactivate` · `/archive` | `TOURPACKAGE_MANAGE` (state machine `PKG_INVALID_STATUS_TRANSITION`) |
| `POST`   | `/api/v1/tour-packages/:id/itinerary-items`         | `TOURPACKAGE_MANAGE`                                                                                                                                                      |
| `PATCH`  | `/api/v1/tour-packages/:id/itinerary-items/:itemId` | `TOURPACKAGE_MANAGE`                                                                                                                                                      |
| `DELETE` | `/api/v1/tour-packages/:id/itinerary-items/:itemId` | `TOURPACKAGE_MANAGE` (DELETE hợp lệ — xoá 1 dòng itinerary, không phải xoá package)                                                                            |
| `GET`    | `/api/v1/tour-packages/:id/itinerary-items`         | `TOURPACKAGE_VIEW`                                                                                                                                                        |
| `GET`    | `/api/v1/tour-packages/:id/images`                  | `TOURPACKAGE_VIEW`                                                                                                                                                        |
| `POST`   | `/api/v1/tour-packages/:id/images` (multipart)      | `TOURPACKAGE_MANAGE`                                                                                                                                                      |
| `PATCH`  | `/api/v1/tour-packages/:id/images/reorder`          | `TOURPACKAGE_MANAGE`                                                                                                                                                      |
| `PATCH`  | `/api/v1/tour-packages/:id/images/:imageId/cover`   | `TOURPACKAGE_MANAGE`                                                                                                                                                      |
| `DELETE` | `/api/v1/tour-packages/:id/images/:imageId`         | `TOURPACKAGE_MANAGE`                                                                                                                                                      |
| `POST`   | `/api/v1/tour-packages/:id/tags/{tag}`              | `TOURPACKAGE_MANAGE` — tag là **chuỗi** (không phải tagId)                                                                                                     |
| `DELETE` | `/api/v1/tour-packages/:id/tags/{tag}`              | `TOURPACKAGE_MANAGE`                                                                                                                                                      |
| `GET`    | `/api/v1/tags`                                      | `TOURPACKAGE_VIEW` — liệt kê tag                                                                                                                                     |

> **Ảnh (`PKG_IMAGE_*`):** giới hạn số lượng/kích thước/định dạng (`PKG_IMAGE_LIMIT_EXCEEDED`, `PKG_IMAGE_TOO_LARGE`, `PKG_IMAGE_UNSUPPORTED_TYPE`), `coverIndex`/`captions` (JSON array — `PKG_IMAGE_CAPTIONS_INVALID`/`PKG_IMAGE_COVER_INDEX_INVALID`), reorder khớp tập id (`PKG_IMAGE_REORDER_MISMATCH`), upload S3 (`PKG_IMAGE_UPLOAD_FAILED`). Ảnh lưu S3 (`documentId` → presigned URL).

### 9.2. Endpoints Table — Public (Guest, không auth)

| Method  | Path                                                                                                           | Auth                     |
| ------- | -------------------------------------------------------------------------------------------------------------- | ------------------------ |
| `GET` | `/api/v1/public/tour-packages?targetGrade=&durationDays=&destinationName=&tag=&minPrice=&maxPrice=&keyword=` | `permitAll()` — BR-69 |
| `GET` | `/api/v1/public/tour-packages/:id`                                                                           | `permitAll()` — BR-69 |

### 9.3. Request/Response mẫu

#### `POST /api/v1/tour-packages/:id/itinerary-items` (activity thuộc destination INACTIVE)

**409 Conflict:**

```json
{
  "success": false,
  "code": "PKG_ACTIVITY_NOT_USABLE",
  "message": "Activity is not usable (inactive activity or inactive destination)",
  "status": 409,
  "timestamp": "2026-07-02T08:00:00Z"
}
```

#### `GET /api/v1/public/tour-packages/:id` (Guest, không kèm Authorization header)

**200 OK:**

```json
{
  "success": true,
  "data": {
    "id": "uuid-package",
    "name": "Khám phá Bảo tàng & Làng nghề",
    "targetGrade": "Khối 4 - 5",
    "durationDays": 2,
    "minCapacity": 20,
    "maxCapacity": 100,
    "basePrice": 850000,
    "destinationNames": ["Bảo tàng Dân tộc học Việt Nam", "Làng gốm Bát Tràng"],
    "tagNames": ["Văn hoá", "Trải nghiệm"]
  },
  "timestamp": "2026-07-02T08:00:00Z"
}
```

#### `GET /api/v1/public/tour-packages/:id` (package tồn tại nhưng đang DRAFT)

**404 Not Found** (không phân biệt "không tồn tại" vs "chưa publish" — tránh lộ thông tin):

```json
{
  "success": false,
  "code": "PKG_TOURPACKAGE_NOT_FOUND",
  "message": "Tour package not found",
  "status": 404,
  "timestamp": "2026-07-02T08:00:00Z"
}
```

---

## 11. Quy trình Triển khai Backend

### 11.1. Prerequisites

- [ ] ADR-05/09 đã review/Accepted
- [ ] **Destination và Activity module đã implement xong** — TourPackage phụ thuộc JPA FK thật tới Activity (qua đó tới Destination)
- [ ] **BLOCKED (dependency chung) —** `RolePermissionService` rework + seed `TOURPACKAGE_VIEW`/`TOURPACKAGE_MANAGE` — xem ADR-05
- [ ] **`SecurityConfig` phải cấu hình `permitAll()` cho `/api/v1/public/**`** — xác nhận pattern matcher không vô tình yêu cầu JWT (kiểm tra kỹ vì đây là điểm dễ sai nhất — nếu security filter chain default-deny, cần whitelist tường minh)
- [ ] `messages.properties`/`messages_vi.properties` — bổ sung 7 mã lỗi `PKG_*`
- [ ] Seed thủ công vài `Tag` mẫu qua DB (không có Tag CRUD UI trong MVP, xem EDS-000 §Phạm vi)

### 11.2. Package Structure

```
05-Development/ventourkid-api/src/main/java/com/ventourkids/
└── management/
    └── tourcatalog/
        ├── entity/
        │   ├── TourPackage.java, TourPackageStatus.java
        │   ├── TourPackageItineraryItem.java
        │   ├── Tag.java, TourPackageTag.java, TourPackageTagId.java
        ├── dto/
        │   ├── CreateTourPackageRequest.java, UpdateTourPackageRequest.java, TourPackageResponse.java
        │   ├── AddItineraryItemRequest.java, TourPackageItineraryItemResponse.java
        │   ├── PublicTourPackageResponse.java, PublicTourPackageFilter.java
        ├── repository/
        │   ├── TourPackageRepository.java, TourPackageItineraryItemRepository.java
        │   ├── TagRepository.java, TourPackageTagRepository.java
        ├── service/
        │   ├── TourPackageService.java / TourPackageServiceImpl.java
        │   └── PublicTourPackageService.java / PublicTourPackageServiceImpl.java
        ├── controller/
        │   ├── TourPackageController.java          ← nội bộ, hasAuthority
        │   └── PublicTourPackageController.java     ← permitAll
        ├── event/
        │   └── TourPackageCreatedEvent.java, ... TourPackagePublishedEvent.java, TourPackageStatusChangedEvent.java
        └── mapper/
            └── TourPackageMapper.java
```

### 11.3. Implementation Steps (tóm tắt)

1. Tạo enum + entity theo §5.3 (phụ thuộc `Activity` đã tồn tại).
2. Implement `TourPackageServiceImpl` — mọi status transition qua state machine đơn giản (4 trạng thái, có thể inline trong service, không cần class riêng như `BookingStateMachine` vì độ phức tạp thấp hơn nhiều).
3. Implement `addItineraryItem()` với validate 2 tầng (`Activity.status` + `Activity.destination.status`) — viết unit test TRƯỚC (xem TDD-001).
4. Implement `PublicTourPackageServiceImpl` — **review kỹ đảm bảo KHÔNG có code path nào trả về package không PUBLISHED.**
5. Cấu hình `SecurityConfig`: whitelist `/api/v1/public/**` là `permitAll()`, các path `/api/v1/tour-packages/**` khác yêu cầu JWT + authority tương ứng.
6. Verify: `curl -X GET https://localhost:8080/api/v1/public/tour-packages` (không kèm header Authorization) → 200.

### 11.4. Deployment Checklist

- [ ] Toàn bộ state transition có unit test PASS
- [ ] `PKG_ACTIVITY_NOT_USABLE` test PASS với Activity thật thuộc Destination INACTIVE (Testcontainers, không chỉ mock)
- [ ] **Security smoke test: gọi `GET /api/v1/public/tour-packages` không kèm JWT → PHẢI 200, không phải 401/403** (ngược lại với mọi endpoint khác trong dự án — dễ bị cấu hình nhầm)
- [ ] **Security smoke test: gọi `GET /api/v1/public/tour-packages/:id` với id của 1 package DRAFT → PHẢI 404, không được trả dữ liệu**
- [ ] Error rate < 1% trong 10 phút đầu

---

## 12. Rollback & Incident Runbook

### 12.1. Điều kiện kích hoạt Rollback

| Điều kiện                                                             | Ngưỡng           | Người quyết định                                                  |
| ------------------------------------------------------------------------ | ------------------ | ---------------------------------------------------------------------- |
| Public endpoint lộ package chưa PUBLISHED (vi phạm BR-04/BR-54)       | Bất kỳ case nào | Tech Lead — mức độ nghiêm trọng cao nhất trong 3 module catalog |
| Public endpoint yêu cầu auth nhầm (vi phạm BR-69, chặn Guest thật) | Bất kỳ case nào | Tech Lead                                                              |
| Error rate tăng đột biến                                             | > 5% trong 5 phút | On-call                                                                |

### 12.2. Rollback Procedure

```bash
kubectl rollout undo deployment/ventourkid-api
kubectl rollout status deployment/ventourkid-api
```

### 12.3. Post-Incident Review

Theo template chung `00-Policy/PHASE-3_EDS.md` §12.4.

---

*EDS-001 Backend v1.0 — Tour Package Management, tạo 2026-07-02.*
