# KTBMS-DESTINATION-EDS-001 — Backend Specification

| Field                 | Value                                                                                                                                                                |
| --------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Document ID** | `KTBMS-DESTINATION-EDS-001`                                                                                                                                        |
| **Parent**      | `KTBMS-DESTINATION-EDS-000_Overview.md`                                                                                                                            |
| **Version**     | `1.0`                                                                                                                                                              |
| **Date**        | `2026-07-02`                                                                                                                                                       |
| **Status**      | Approved                                                                                                                                                             |
| **Applies to**  | `05-Development/ventourkid-api`                                                                                                                                    |
| **Package**     | `com.ventourkids.management.destination` (scaffold hiện có: `controller/dto/entity/event/mapper/repository/service`, toàn bộ rỗng — chỉ có `.gitkeep`) |

> Tài liệu này hiện thực hoá ADR-06 (data model & lifecycle) và ADR-05 (dynamic permission) thành entity/API/service cụ thể. Xem `KTBMS-DESTINATION-EDS-000_Overview.md` cho Traceability Matrix, Error Codes, Authorization Matrix dùng chung.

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
@startuml Destination_ClassDiagram
skinparam classAttributeIconSize 0
skinparam classFontStyle bold
skinparam backgroundColor #FAFAFA
skinparam ArrowColor #555555
skinparam ClassBorderColor #2E75B6
skinparam ClassHeaderBackgroundColor #D5E8F0

enum DestinationStatus {
  ACTIVE
  INACTIVE
}

class Destination {
  + id: UUID
  + name: String            ' ERD: destination_name
  + contactFullName: String? ' ERD: contact_full_name
  + phone: String?
  + email: String?
  + address: String?
  + lastUpdatedPrice: BigDecimal?  ' ERD: last_updated_price — giá tham khảo, KHÔNG tự cộng vào giá booking (xem EDS-000 §Phạm vi)
  + latitude: Double?
  + longitude: Double?      ' ERD viết sai "longtitude" — chuẩn hoá tên cột đúng chính tả
  + status: DestinationStatus
  + createdAt: Instant
  + updatedAt: Instant
}

Destination ..> DestinationStatus

@enduml
```

### 5.2. Độ tin cậy của các field (Confidence Level)

| Field                                                            | Nguồn                                                                                                                     | Độ tin cậy                                                                                                                                                 |
| ---------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `name`, `contactFullName`, `phone`, `email`, `address` | ERD (`destinations` box) + UI prototype (`DestinationPartnerDetail.tsx`), khớp nhau                                   | **Cao**                                                                                                                                                 |
| `status` (ACTIVE/INACTIVE)                                     | Không có trong ERD, nhưng có trong UI prototype (`<select>` với đúng 2 option) + cần thiết cho soft-delete + chặn dùng destination không active (design decision, không BR trực tiếp — xem ADR-06 §Context)      | **Cao** — quyết định tại ADR-06, dùng làm entity chính thức                                                                                    |
| `lastUpdatedPrice`, `latitude`, `longitude`                | Có trong ERD (`last_updated_price`, `latitude`, `longtitude`) nhưng KHÔNG có trong UI prototype hiện tại       | **Trung bình** — đưa vào entity/API theo ERD, nhưng UI MVP (EDS-002) có thể ẩn/optional các field này cho tới khi có yêu cầu UI cụ thể |
| `capacity`, `safetyRules`                                    | Không tìm thấy trong ERD, UI prototype, hay bất kỳ file`03-Design/` nào — chỉ có trong mô tả văn xuôi SRS UC-TM-02 | **Không đưa vào entity** — xem ADR-06 §Context/Consequences, ghi nhận là gap đã biết                                                         |

### 5.2.1. Thay đổi so với thiết kế ban đầu

- Không có — đây là lần đầu module `management/destination` được thiết kế (trước đó là scaffold rỗng, không có tài liệu `-IMP-001` cũ nào bị thay thế, khác với Booking).
- Chuẩn hoá tên cột `longitude` (ERD viết sai chính tả `longtitude`) — dùng tên đúng chính tả trong entity/DB, ghi chú lại discrepancy này để nếu có script đối chiếu ERD tự động thì không nhầm lẫn.

### 5.3. JPA Entity

> Convention theo `identity`/`booking` feature hiện có: `@Entity` class thường (không dùng record), `@Id UUID`, `@Column` khai báo tường minh, `@PrePersist`/`@PreUpdate` cho timestamp, KHÔNG dùng Lombok `@Data`.

```java
package com.ventourkids.management.destination.entity;

import jakarta.persistence.*;
import java.math.BigDecimal;
import java.time.Instant;
import java.util.UUID;

@Entity
@Table(name = "destinations")
public class Destination {
    @Id
    private UUID id;

    @Column(name = "destination_name", nullable = false, length = 200)
    private String name;

    @Column(name = "contact_full_name", length = 200)
    private String contactFullName;

    @Column(length = 20)
    private String phone;

    @Column(length = 254)
    private String email;

    @Column(length = 500)
    private String address;

    @Column(name = "last_updated_price", precision = 14, scale = 2)
    private BigDecimal lastUpdatedPrice; // tham khảo — xem §5.2 Confidence, KHÔNG tự cộng vào giá booking/tour package

    private Double latitude;

    private Double longitude; // ERD: "longtitude" (sai chính tả) — chuẩn hoá đúng chính tả ở đây

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private DestinationStatus status = DestinationStatus.ACTIVE;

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

    // getters / setters — theo pattern identity/booking feature, không dùng Lombok
}
```

```java
package com.ventourkids.management.destination.entity;

public enum DestinationStatus {
    ACTIVE,
    INACTIVE
}
```

---

## 6. Dynamic Modeling

### 6.1. State Machine — Destination Status (thực thi ADR-06)

```plantuml
@startuml Destination_StateMachine
skinparam backgroundColor #FAFAFA
skinparam StateBackgroundColor #D5E8F0
skinparam StateBorderColor #2E75B6

[*] --> ACTIVE : create() [permission DESTINATION_MANAGE]

ACTIVE --> INACTIVE : deactivate() [permission DESTINATION_MANAGE]
INACTIVE --> ACTIVE : activate() [permission DESTINATION_MANAGE]

note right of ACTIVE
  Invariant (ADR-06): Destination KHÔNG tự kiểm tra
  tham chiếu từ Activity/TourPackage khi deactivate.
  BR-54 ("chỉ dùng destination ACTIVE khi tạo mới")
  được module Activity/TourPackage tự enforce.
end note

@enduml
```

### 6.2. Sequence Diagram — Happy Path: Tạo & Deactivate Destination

```plantuml
@startuml Destination_Seq_HappyPath
skinparam sequenceArrowThickness 2
skinparam backgroundColor #FAFAFA

actor "Tour Manager / Admin" as Actor
participant "DestinationController" as Ctrl
participant "DestinationServiceImpl" as Service
participant "DestinationRepository" as Repo
database "PostgreSQL" as DB
participant "ApplicationEventPublisher" as Events

== Tạo mới ==
Actor -> Ctrl ++ : POST /api/v1/destinations\n{name, address, contactFullName, phone, email, ...}
Ctrl -> Ctrl : @PreAuthorize hasAuthority('DESTINATION_MANAGE')
Ctrl -> Service ++ : create(req, actorAccountId)
Service -> Repo ++ : save(new Destination(status=ACTIVE))
Repo -> DB ++ : INSERT destinations
DB --> Repo -- : ok
Repo --> Service -- : Destination
Service -> Events ++ : publish(DestinationCreated)
Events --> Service --
Service --> Ctrl -- : DestinationResponse
Ctrl --> Actor -- : 201 Created {status: ACTIVE}

== Deactivate ==
Actor -> Ctrl ++ : PATCH /api/v1/destinations/:id/deactivate
Ctrl -> Ctrl : @PreAuthorize hasAuthority('DESTINATION_MANAGE')
Ctrl -> Service ++ : deactivate(id, actorAccountId)
Service -> Repo ++ : findById(id)
Repo --> Service -- : Destination (status=ACTIVE)
Service -> Service : validate status != INACTIVE [DST_ALREADY_INACTIVE]
Service -> Repo ++ : save(status=INACTIVE)
Repo -> DB ++ : UPDATE destinations SET status=INACTIVE
DB --> Repo -- : ok
Repo --> Service --
Service -> Events ++ : publish(DestinationStatusChanged)
Events --> Service --
Service --> Ctrl -- : DestinationResponse
Ctrl --> Actor -- : 200 OK {status: INACTIVE}

@enduml
```

### 6.3. Sequence Diagram — Error Path: Không có permission

```plantuml
@startuml Destination_Seq_ErrorPath
skinparam backgroundColor #FAFAFA

actor "Sales Staff (không được cấp DESTINATION_MANAGE)" as Sales
participant "DestinationController" as Ctrl
participant "Spring Security" as Auth

Sales -> Ctrl ++ : POST /api/v1/destinations
Ctrl -> Auth ++ : @PreAuthorize hasAuthority('DESTINATION_MANAGE')
Auth --> Ctrl -- : DENY (authority không có trong JWT)
Ctrl --> Sales -- : HTTP 200 body {success:false, code:"DST_ACCESS_DENIED", status:403}

note right
  Convention GlobalExceptionHandler hiện tại: 401/403/500
  map về HTTP 200 với body chứa status field
  (khớp Booking EDS-001 §6.4)
end note

@enduml
```

---

## 8. Interface Specification

### 8.1. Service Interface

```java
package com.ventourkids.management.destination.service;

public interface DestinationService {
    DestinationResponse create(CreateDestinationRequest req, UUID actorAccountId);
    DestinationResponse update(UUID id, UpdateDestinationRequest req, UUID actorAccountId);
    DestinationResponse findById(UUID id);
    List<DestinationResponse> findAll(DestinationStatus statusFilter, String keyword);
    DestinationResponse activate(UUID id, UUID actorAccountId);   // DST_ALREADY_ACTIVE nếu status đã ACTIVE
    DestinationResponse deactivate(UUID id, UUID actorAccountId); // DST_ALREADY_INACTIVE nếu status đã INACTIVE
}
```

### 8.2. DTO chính

```java
public class CreateDestinationRequest {
    @NotBlank @Size(max = 200) String name;
    @Size(max = 200) String contactFullName;
    @Size(max = 20) String phone;
    @Email @Size(max = 254) String email;
    @Size(max = 500) String address;
    BigDecimal lastUpdatedPrice; // optional — xem §5.2 Confidence Trung bình
    Double latitude;
    Double longitude;
}

public class UpdateDestinationRequest {
    // cùng field với CreateDestinationRequest — KHÔNG có "status" (đổi status qua activate()/deactivate() riêng, không qua update chung)
    @NotBlank @Size(max = 200) String name;
    @Size(max = 200) String contactFullName;
    @Size(max = 20) String phone;
    @Email @Size(max = 254) String email;
    @Size(max = 500) String address;
    BigDecimal lastUpdatedPrice;
    Double latitude;
    Double longitude;
}

public record DestinationResponse(
    UUID id, String name, String contactFullName, String phone, String email, String address,
    BigDecimal lastUpdatedPrice, Double latitude, Double longitude,
    DestinationStatus status, Instant createdAt, Instant updatedAt
) {}
```

### 8.3. Repository Interface

```java
public interface DestinationRepository extends JpaRepository<Destination, UUID> {
    List<Destination> findByStatus(DestinationStatus status);

    @Query("SELECT d FROM Destination d WHERE (:status IS NULL OR d.status = :status) " +
           "AND (:keyword IS NULL OR LOWER(d.name) LIKE LOWER(CONCAT('%', :keyword, '%')))")
    List<Destination> search(@Param("status") DestinationStatus status, @Param("keyword") String keyword);
}
```

---

## 9. API Specification

### 9.1. Endpoints Table

| Method    | Path                                      | Permission (ADR-05)    |
| --------- | ----------------------------------------- | ---------------------- |
| `POST`  | `/api/v1/destinations`                  | `DESTINATION_MANAGE` |
| `GET`   | `/api/v1/destinations?status=&keyword=` | `DESTINATION_VIEW`   |
| `GET`   | `/api/v1/destinations/:id`              | `DESTINATION_VIEW`   |
| `PATCH` | `/api/v1/destinations/:id`              | `DESTINATION_MANAGE` |
| `PATCH` | `/api/v1/destinations/:id/activate`     | `DESTINATION_MANAGE` |
| `PATCH` | `/api/v1/destinations/:id/deactivate`   | `DESTINATION_MANAGE` |

> Cột "Permission" dùng `@PreAuthorize("hasAuthority('<code>')")` theo ADR-05 — KHÔNG dùng `hasRole()` hardcode. Chỉ 2 code (`DESTINATION_VIEW` đọc, `DESTINATION_MANAGE` ghi/đổi trạng thái) — khớp convention đã có trong `ventourkid-web/src/features/auth/accessControl.js` (`USER_MANAGE`, `SCHOOL_MANAGE`, `ROLE_MANAGE` đều gộp 1 code cho toàn bộ thao tác ghi, không tách theo action). Xem seed mặc định tại EDS-000 §16.

### 9.2. Request/Response mẫu

#### `POST /api/v1/destinations`

```json
{
  "name": "Bảo tàng Dân tộc học Việt Nam",
  "contactFullName": "Nguyễn Văn A",
  "phone": "0912345678",
  "email": "contact@vme.org.vn",
  "address": "Nguyễn Văn Huyên, Cầu Giấy, Hà Nội"
}
```

**201 Created:**

```json
{
  "success": true,
  "message": "Destination created successfully",
  "data": { "id": "uuid-destination", "name": "Bảo tàng Dân tộc học Việt Nam", "status": "ACTIVE", "createdAt": "2026-07-02T08:00:00Z" },
  "timestamp": "2026-07-02T08:00:00Z"
}
```

#### `PATCH /api/v1/destinations/:id/deactivate` (gọi khi đã INACTIVE)

**409 Conflict:**

```json
{
  "success": false,
  "code": "DST_ALREADY_INACTIVE",
  "message": "Destination is already inactive",
  "status": 409,
  "timestamp": "2026-07-02T08:00:00Z"
}
```

#### `POST /api/v1/destinations` (không có permission `DESTINATION_MANAGE`)

**HTTP 200, body status 403:**

```json
{
  "success": false,
  "code": "DST_ACCESS_DENIED",
  "message": "You do not have permission to create destinations",
  "status": 403,
  "timestamp": "2026-07-02T08:00:00Z"
}
```

---

## 11. Quy trình Triển khai Backend

### 11.1. Prerequisites

- [ ] ADR-05/06 đã được review/Accepted
- [ ] **BLOCKED (dependency ngoài phạm vi module này) —** `RolePermissionService` phải được rework để đọc `role_permissions` từ DB runtime, và Permission code `DESTINATION_VIEW`/`DESTINATION_MANAGE` phải được seed (`ApplicationRunner` idempotent, xem ADR-05 §AI Prompt Constraint C3) trước khi `@PreAuthorize("hasAuthority(...))")` có thể hoạt động đúng — nếu chưa xong, mọi request sẽ fail-closed (403) cho mọi role, kể cả Tour Manager/Admin. **Cần xác nhận với Tech Lead việc này được làm trước hay song song với module Destination.**
- [ ] `messages.properties` + `messages_vi.properties` — bổ sung 5 mã lỗi `DST_*` (EDS-000 §10)

### 11.2. Package Structure

```
05-Development/ventourkid-api/src/main/java/com/ventourkids/
└── management/
    └── destination/                          ← scaffold có sẵn, hiện rỗng
        ├── entity/
        │   ├── Destination.java, DestinationStatus.java
        ├── dto/
        │   ├── CreateDestinationRequest.java, UpdateDestinationRequest.java, DestinationResponse.java
        ├── repository/
        │   └── DestinationRepository.java
        ├── service/
        │   ├── DestinationService.java (interface) / DestinationServiceImpl.java
        ├── controller/
        │   └── DestinationController.java
        ├── event/
        │   └── DestinationCreatedEvent.java, DestinationUpdatedEvent.java, DestinationStatusChangedEvent.java
        └── mapper/
            └── DestinationMapper.java
```

### 11.3. Implementation Steps (tóm tắt)

1. Tạo enum `DestinationStatus` + entity `Destination` theo §5.3.
2. Implement `DestinationServiceImpl` — mọi thay đổi status qua `activate()`/`deactivate()`, KHÔNG qua `update()` chung (giữ tách biệt CRUD field vs lifecycle, cùng triết lý với Booking's `BookingStateMachine` dù đơn giản hơn nhiều).
3. Cấu hình permission `DESTINATION_VIEW`/`DESTINATION_MANAGE` — **chờ xác nhận §11.1 Prerequisites trước khi coi đây là "đã sẵn sàng".**
4. Verify: `curl -X GET https://localhost:8080/api/v1/destinations` → 200 (sau khi có JWT hợp lệ với authority `DESTINATION_VIEW`).

### 11.4. Deployment Checklist

- [ ] Toàn bộ transition `activate()`/`deactivate()` có unit test PASS (Red-Green-Refactor, xem TDD-001 §5.1 Red Gate)
- [ ] `DestinationCreated`/`DestinationUpdated`/`DestinationStatusChanged` publish đúng, subscriber log nhận được event (kiểm tra thủ công qua log, `management/auditlog` chưa tồn tại)
- [ ] Error rate < 1% trong 10 phút đầu sau deploy

---

## 12. Rollback & Incident Runbook

### 12.1. Điều kiện kích hoạt Rollback

| Điều kiện                                                                | Ngưỡng           | Người quyết định |
| --------------------------------------------------------------------------- | ------------------ | --------------------- |
| Permission check fail-closed toàn bộ (dependency §11.1 chưa sẵn sàng) | Bất kỳ case nào | Tech Lead             |
| Error rate tăng đột biến                                                | > 5% trong 5 phút | On-call               |

### 12.2. Rollback Procedure

```bash
kubectl rollout undo deployment/ventourkid-api
kubectl rollout status deployment/ventourkid-api
curl -X GET https://<host>/api/v1/health
```

### 12.3. Post-Incident Review

Theo template chung `00-Policy/PHASE-3_EDS.md` §12.4 — không lặp lại ở đây.

---

*EDS-001 Backend v1.0 — Destination Partner Management, tạo 2026-07-02, hiện thực hoá ADR-05/06.*
