# KTBMS-ACTIVITY-EDS-001 — Backend Specification

| Field                 | Value                                                               |
| --------------------- | ------------------------------------------------------------------- |
| **Document ID** | `KTBMS-ACTIVITY-EDS-001`                                          |
| **Parent**      | `KTBMS-ACTIVITY-EDS-000_Overview.md`                              |
| **Version**     | `1.1`                                                             |
| **Date**        | `2026-07-29`                                                      |
| **Status**      | Approved — verified against code                                    |

> **✅ Đối chiếu code (2026-07-29):** khớp `ActivityController` (`com.ventourkids.management.activity`): endpoint/permission/error (`ACT_*`) đúng như §9/§10. `ActivityStatus{ACTIVE, INACTIVE}`, `ActivityKind{NORMAL, PICKUP, DROPOFF}`, no DELETE (soft state). `ddl-auto: none`.
| **Applies to**  | `05-Development/ventourkid-api`                                   |
| **Package**     | `com.ventourkids.management.activity` (scaffold hiện có, rỗng) |

> Hiện thực hoá ADR-08. Xem `KTBMS-ACTIVITY-EDS-000_Overview.md` cho Traceability Matrix, Error Codes, Authorization Matrix dùng chung.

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
@startuml Activity_ClassDiagram
skinparam classAttributeIconSize 0
skinparam classFontStyle bold
skinparam backgroundColor #FAFAFA
skinparam ArrowColor #555555
skinparam ClassBorderColor #2E75B6
skinparam ClassHeaderBackgroundColor #D5E8F0

enum ActivityStatus {
  ACTIVE
  INACTIVE
}

class Activity {
  + id: UUID
  + name: String
  + detail: String?      ' ERD: detail — mô tả dài, TEXT
  + status: ActivityStatus
  + createdAt: Instant
  + updatedAt: Instant
}

class Destination {
  + id: UUID
  ' xem KTBMS-DESTINATION-EDS-001 §5.3 cho đầy đủ field
}

Activity "many" --> "1" Destination : destination (FK thật, cùng bounded context — ADR-08)
Activity ..> ActivityStatus

@enduml
```

### 5.2. Độ tin cậy của các field (Confidence Level)

| Field                                   | Nguồn                                                                                               | Độ tin cậy                                                              |
| --------------------------------------- | ---------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| `name`, `detail`, `destinationId` | ERD (`activity_templates` box)                                                                     | **Cao**                                                              |
| `status` (ACTIVE/INACTIVE)            | Suy diễn từ nguyên tắc soft-delete đã dùng cho Destination (KHÔNG có BR trực tiếp) — KHÔNG có UI prototype xác nhận trực tiếp | **Trung bình** — xem ADR-08 §Rationale, khác Destination's "Cao" |

### 5.2.1. Thay đổi so với thiết kế ban đầu

- Không có — lần đầu thiết kế module này.

### 5.3. JPA Entity

```java
package com.ventourkids.management.activity.entity;

import com.ventourkids.management.destination.entity.Destination;
import jakarta.persistence.*;
import java.time.Instant;
import java.util.UUID;

@Entity
@Table(name = "activity_templates")
public class Activity {
    @Id
    private UUID id;

    @Column(nullable = false, length = 200)
    private String name;

    @Column(columnDefinition = "TEXT")
    private String detail;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "destination_id", nullable = false)
    private Destination destination; // FK thật — cùng bounded context Tour Catalog Management (ADR-08)

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private ActivityStatus status = ActivityStatus.ACTIVE;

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
package com.ventourkids.management.activity.entity;

public enum ActivityStatus {
    ACTIVE,
    INACTIVE
}
```

---

## 6. Dynamic Modeling

### 6.1. State Machine — Activity Status

```plantuml
@startuml Activity_StateMachine
skinparam backgroundColor #FAFAFA
skinparam StateBackgroundColor #D5E8F0
skinparam StateBorderColor #2E75B6

[*] --> ACTIVE : create() [permission ACTIVITY_MANAGE, validate Destination.status==ACTIVE]

ACTIVE --> INACTIVE : deactivate() [permission ACTIVITY_MANAGE]
INACTIVE --> ACTIVE : activate() [permission ACTIVITY_MANAGE]

note right of ACTIVE
  Invariant (ADR-08): deactivate() KHÔNG kiểm tra
  reference từ Tour Package — trách nhiệm module đó.
end note

@enduml
```

### 6.2. Sequence Diagram — Happy Path: Tạo Activity gắn với Destination

```plantuml
@startuml Activity_Seq_Create
skinparam sequenceArrowThickness 2
skinparam backgroundColor #FAFAFA

actor "Tour Manager / Admin" as Actor
participant "ActivityController" as Ctrl
participant "ActivityServiceImpl" as Service
participant "DestinationRepository" as DestRepo
participant "ActivityRepository" as Repo
database "PostgreSQL" as DB
participant "ApplicationEventPublisher" as Events

Actor -> Ctrl ++ : POST /api/v1/activities\n{name, detail, destinationId}
Ctrl -> Ctrl : @PreAuthorize hasAuthority('ACTIVITY_MANAGE')
Ctrl -> Service ++ : create(req, actorAccountId)
Service -> DestRepo ++ : findById(req.destinationId)
DestRepo --> Service -- : Destination (status=?)
Service -> Service : validate destination != null [ACT_DESTINATION_NOT_FOUND]\nvalidate destination.status == ACTIVE [ACT_DESTINATION_NOT_ACTIVE, BR-54]
Service -> Repo ++ : save(new Activity(status=ACTIVE))
Repo -> DB ++ : INSERT activity_templates
DB --> Repo -- : ok
Repo --> Service -- : Activity
Service -> Events ++ : publish(ActivityCreated)
Events --> Service --
Service --> Ctrl -- : ActivityResponse
Ctrl --> Actor -- : 201 Created {status: ACTIVE}

@enduml
```

### 6.3. Sequence Diagram — Error Path: Destination INACTIVE

```plantuml
@startuml Activity_Seq_ErrorPath
skinparam backgroundColor #FAFAFA

actor "Tour Manager" as Actor
participant "ActivityController" as Ctrl
participant "ActivityServiceImpl" as Service
participant "DestinationRepository" as DestRepo

Actor -> Ctrl ++ : POST /api/v1/activities\n{destinationId: "<INACTIVE destination>"}
Ctrl -> Service ++ : create(req, actorAccountId)
Service -> DestRepo ++ : findById(req.destinationId)
DestRepo --> Service -- : Destination (status=INACTIVE)
Service -> Service : validate status == ACTIVE → FAIL
Service --> Ctrl -- : throw AppException(ACT_DESTINATION_NOT_ACTIVE, 409)
Ctrl --> Actor -- : HTTP 200 body {success:false, code:"ACT_DESTINATION_NOT_ACTIVE", status:409}

note right
  Đây là cách hiện thực hoá BR-54 mà ADR-06 (Destination)
  để ngỏ cho module tạo reference tự enforce.
end note

@enduml
```

---

## 8. Interface Specification

### 8.1. Service Interface

```java
package com.ventourkids.management.activity.service;

public interface ActivityService {
    ActivityResponse create(CreateActivityRequest req, UUID actorAccountId); // ACT_DESTINATION_NOT_FOUND / ACT_DESTINATION_NOT_ACTIVE
    ActivityResponse update(UUID id, UpdateActivityRequest req, UUID actorAccountId); // cùng validate nếu destinationId đổi
    ActivityResponse findById(UUID id);
    List<ActivityResponse> findAll(ActivityStatus statusFilter, UUID destinationId, String keyword);
    ActivityResponse activate(UUID id, UUID actorAccountId);
    ActivityResponse deactivate(UUID id, UUID actorAccountId);
}
```

### 8.2. DTO chính

```java
public class CreateActivityRequest {
    @NotBlank @Size(max = 200) String name;
    String detail;
    @NotNull UUID destinationId;
}

public class UpdateActivityRequest {
    @NotBlank @Size(max = 200) String name;
    String detail;
    @NotNull UUID destinationId; // đổi destination → validate lại Destination.status==ACTIVE
}

public record ActivityResponse(
    UUID id, String name, String detail,
    UUID destinationId, String destinationName, // denormalize tên destination cho FE hiển thị (§EDS-002)
    ActivityStatus status, Instant createdAt, Instant updatedAt
) {}
```

### 8.3. Repository Interface

```java
public interface ActivityRepository extends JpaRepository<Activity, UUID> {
    List<Activity> findByDestination_Id(UUID destinationId);

    @Query("SELECT a FROM Activity a WHERE (:status IS NULL OR a.status = :status) " +
           "AND (:destinationId IS NULL OR a.destination.id = :destinationId) " +
           "AND (:keyword IS NULL OR LOWER(a.name) LIKE LOWER(CONCAT('%', :keyword, '%')))")
    List<Activity> search(@Param("status") ActivityStatus status, @Param("destinationId") UUID destinationId, @Param("keyword") String keyword);
}
```

---

## 9. API Specification

### 9.1. Endpoints Table

| Method    | Path                                                   | Permission (ADR-05) |
| --------- | ------------------------------------------------------ | ------------------- |
| `POST`  | `/api/v1/activities`                                 | `ACTIVITY_MANAGE` |
| `GET`   | `/api/v1/activities?status=&destinationId=&keyword=` | `ACTIVITY_VIEW`   |
| `GET`   | `/api/v1/activities/:id`                             | `ACTIVITY_VIEW`   |
| `GET`   | `/api/v1/destinations/:destinationId/activities`     | `ACTIVITY_VIEW`   |
| `PATCH` | `/api/v1/activities/:id`                             | `ACTIVITY_MANAGE` |
| `PATCH` | `/api/v1/activities/:id/activate`                    | `ACTIVITY_MANAGE` |
| `PATCH` | `/api/v1/activities/:id/deactivate`                  | `ACTIVITY_MANAGE` |

> `GET /destinations/:destinationId/activities` là endpoint tiện ích — dùng bởi màn hình chi tiết Destination (tương lai) và Tour Package composition (tương lai) để liệt kê activity theo destination. Vẫn nằm trong `ActivityController` (không phải `DestinationController`), chỉ khác đường dẫn.

### 9.2. Request/Response mẫu

#### `POST /api/v1/activities`

```json
{
  "name": "Tham quan có hướng dẫn viên",
  "detail": "Học sinh được hướng dẫn viên dẫn tham quan khu trưng bày chính trong 60 phút.",
  "destinationId": "uuid-destination-active"
}
```

**201 Created:**

```json
{
  "success": true,
  "data": { "id": "uuid-activity", "name": "Tham quan có hướng dẫn viên", "destinationId": "uuid-destination-active", "status": "ACTIVE" },
  "timestamp": "2026-07-02T08:00:00Z"
}
```

#### `POST /api/v1/activities` (destination INACTIVE)

**409 Conflict:**

```json
{
  "success": false,
  "code": "ACT_DESTINATION_NOT_ACTIVE",
  "message": "Destination must be ACTIVE to link a new activity",
  "status": 409,
  "timestamp": "2026-07-02T08:00:00Z"
}
```

---

## 11. Quy trình Triển khai Backend

### 11.1. Prerequisites

- [ ] ADR-05/08 đã review/Accepted
- [ ] **Module Destination (`KTBMS-DESTINATION-EDS-001`) đã implement xong** — Activity phụ thuộc JPA FK thật tới `Destination`, không thể implement trước.
- [ ] **BLOCKED (dependency chung với Destination) —** `RolePermissionService` rework + seed `ACTIVITY_VIEW`/`ACTIVITY_MANAGE` — xem ADR-05, `KTBMS-DESTINATION-EDS-001` §11.1 (cùng 1 dependency, không lặp lại công việc)
- [ ] `messages.properties`/`messages_vi.properties` — bổ sung 7 mã lỗi `ACT_*`

### 11.2. Package Structure

```
05-Development/ventourkid-api/src/main/java/com/ventourkids/
└── management/
    └── activity/
        ├── entity/
        │   ├── Activity.java, ActivityStatus.java
        ├── dto/
        │   ├── CreateActivityRequest.java, UpdateActivityRequest.java, ActivityResponse.java
        ├── repository/
        │   └── ActivityRepository.java
        ├── service/
        │   ├── ActivityService.java / ActivityServiceImpl.java
        ├── controller/
        │   └── ActivityController.java
        ├── event/
        │   └── ActivityCreatedEvent.java, ActivityUpdatedEvent.java, ActivityStatusChangedEvent.java
        └── mapper/
            └── ActivityMapper.java
```

### 11.3. Implementation Steps (tóm tắt)

1. Tạo enum `ActivityStatus` + entity `Activity` (phụ thuộc `Destination` đã tồn tại — implement Destination trước).
2. `ActivityServiceImpl.create()`/`update()` PHẢI gọi `DestinationRepository.findById()` và validate status TRƯỚC khi save — không tin tưởng client gửi `destinationId` hợp lệ.
3. Cấu hình permission `ACTIVITY_VIEW`/`ACTIVITY_MANAGE` — chờ xác nhận §11.1.
4. Verify: `curl -X GET https://localhost:8080/api/v1/activities` → 200.

### 11.4. Deployment Checklist

- [ ] Transition `activate()`/`deactivate()` có unit test PASS
- [ ] `ACT_DESTINATION_NOT_ACTIVE` test PASS với destination INACTIVE thật (không mock sai)
- [ ] Error rate < 1% trong 10 phút đầu

---

## 12. Rollback & Incident Runbook

### 12.1. Điều kiện kích hoạt Rollback

| Điều kiện                                                                             | Ngưỡng           | Người quyết định |
| ---------------------------------------------------------------------------------------- | ------------------ | --------------------- |
| `Destination.status` không được validate đúng khi tạo Activity (vi phạm BR-54) | Bất kỳ case nào | Tech Lead             |
| Error rate tăng đột biến                                                             | > 5% trong 5 phút | On-call               |

### 12.2. Rollback Procedure

```bash
kubectl rollout undo deployment/ventourkid-api
kubectl rollout status deployment/ventourkid-api
```

### 12.3. Post-Incident Review

Theo template chung `00-Policy/PHASE-3_EDS.md` §12.4.

---

*EDS-001 Backend v1.0 — Activity Catalog Management, tạo 2026-07-02.*
