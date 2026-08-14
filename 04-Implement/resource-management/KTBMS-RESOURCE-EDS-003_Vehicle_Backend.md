# KTBMS-RESOURCE-EDS-003 — Vehicle & Vehicle Type Management: Backend Specification

> **✅ Đối chiếu code (2026-07-29):** KHỚP `VehicleController` (`/api/v1/vehicles`): CRUD + `PATCH /{id}/activate`·`/deactivate`, no DELETE. Permission `VEHICLE_MANAGE`/`VEHICLE_VIEW`; `TOUR_OPERATOR_STAFF` cũng có `VEHICLE_MANAGE` (tự đăng ký xe, V46). Status ACTIVE/INACTIVE. Error `VHC_VEHICLE_NOT_FOUND`, `VHC_PLATE_DUPLICATE`, `VHC_PROVIDER_NOT_ACTIVE` (gán xe vào provider phải ACTIVE). `ddl-auto: none`.

| Field                 | Value                                                                                             |
| --------------------- | ------------------------------------------------------------------------------------------------- |
| **Document ID** | `KTBMS-RESOURCE-EDS-003`                                                                        |
| **Parent**      | `KTBMS-RESOURCE-EDS-000_Overview.md`                                                            |
| **Version**     | `1.0`                                                                                           |
| **Date**        | `2026-07-18`                                                                                    |
| **Status**      | Approved                                                                                          |
| **Applies to**  | `05-Development/ventourkid-api`                                                                 |
| **Package**     | `com.ventourkids.management.transportsupplier` (cùng bounded context với Provider — EDS-002) |
| **ADR**         | `ADR-RESOURCE-03`, `ADR-RESOURCE-00`                                                          |

> ⚠️ **KHÔNG đụng booking**: `booking_version_vehicles.vehicle_type` (text tự do, V34) giữ nguyên. Hai cách ghi "loại xe" cùng tồn tại có chủ đích — xem ADR-RESOURCE-03 §Decision/Risks.

---

## 5. Static Modeling

### 5.1. Class Diagram (PlantUML)

```plantuml
@startuml Vehicle_ClassDiagram
skinparam classAttributeIconSize 0

enum VehicleStatus {
  ACTIVE
  INACTIVE
}

class VehicleType {
  + id: UUID
  + name: String                 ' unique — "Xe 45 chỗ", "Xe 16 chỗ"
  + capacity: Integer            ' số ghế > 0 — căn cứ máy cho BR-32
  + lastUpdatedPrice: BigDecimal? ' giá tham khảo — KHÔNG tự cộng vào giá booking
  + createdAt / updatedAt: Instant
}

class Vehicle {
  + id: UUID
  + plateNumber: String          ' unique, chuẩn hóa TRIM + UPPER
  + vehicleType: VehicleType     ' @ManyToOne FK thật (cùng context)
  + provider: TransportProvider  ' @ManyToOne FK thật (cùng context)
  + status: VehicleStatus
  + createdAt / updatedAt: Instant
}

Vehicle "N" --> "1" VehicleType
Vehicle "N" --> "1" TransportProvider
Vehicle ..> VehicleStatus

note bottom of Vehicle
  KHÔNG có field tài xế — driver là dữ liệu theo chuyến,
  thuộc operation_vehicles (Operation Plan core).
  ADR-RESOURCE-03: "xe là master data, tài xế là dữ liệu theo chuyến"
end note
@enduml
```

### 5.2. Độ tin cậy của các field (Confidence Level)

| Field                                                            | Nguồn                                                                      | Độ tin cậy                                                                              |
| ---------------------------------------------------------------- | --------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| `vehicles`: plate_number, vehicle_type_id, provider_id, status | ERD v1 box`vehicles`                                                      | **Cao**                                                                              |
| `vehicle_types`: name, capacity, last_updated_price            | ERD v1 box`vehicle_types`                                                 | **Cao** (capacity), **Trung bình** (last_updated_price — chưa có UI dùng) |
| `created_at/updated_at` trên vehicles                         | không vẽ trong box ERD, bổ sung theo convention mọi bảng của codebase | **Cao** (convention)                                                                 |
| driver, safety documentation, MAINTENANCE status                 | văn xuôi UC-TM-01                                                         | **Không đưa vào entity** — gap/phân định tại ADR-RESOURCE-03                |

### 5.3. JPA Entity

```java
package com.ventourkids.management.transportsupplier.entity;

@Entity
@Table(name = "vehicle_types")
public class VehicleType {
    @Id private UUID id;

    @Column(nullable = false, unique = true, length = 100)
    private String name;

    @Column(nullable = false)
    private Integer capacity; // > 0 — validate ở DTO + CHECK constraint DB

    @Column(name = "last_updated_price", precision = 14, scale = 2)
    private BigDecimal lastUpdatedPrice;

    @Column(name = "created_at", nullable = false) private Instant createdAt;
    @Column(name = "updated_at", nullable = false) private Instant updatedAt;
    // @PrePersist/@PreUpdate + manual getters/setters — pattern chung
}
```

```java
@Entity
@Table(name = "vehicles")
public class Vehicle {
    @Id private UUID id;

    @Column(name = "plate_number", nullable = false, unique = true, length = 20)
    private String plateNumber; // service chuẩn hóa trim().toUpperCase() trước khi lưu

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "vehicle_type_id", nullable = false)
    private VehicleType vehicleType;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "provider_id", nullable = false)
    private TransportProvider provider;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private VehicleStatus status = VehicleStatus.ACTIVE;

    @Column(name = "created_at", nullable = false) private Instant createdAt;
    @Column(name = "updated_at", nullable = false) private Instant updatedAt;
}
```

```java
public enum VehicleStatus { ACTIVE, INACTIVE }
```

---

## 6. Dynamic Modeling

### 6.1. State Machine (Vehicle)

```plantuml
@startuml Vehicle_StateMachine
[*] --> ACTIVE : create() [VEHICLE_MANAGE]\nguard: provider.status == ACTIVE (VHC_PROVIDER_NOT_ACTIVE)\n+ vehicleType tồn tại (VHC_TYPE_NOT_FOUND)
ACTIVE --> INACTIVE : deactivate() [VEHICLE_MANAGE]
INACTIVE --> ACTIVE : activate() [VEHICLE_MANAGE]

note right of ACTIVE
  VehicleType KHÔNG có state machine (danh mục thuần).
  BR-32 (capacity ≥ sĩ số) check tại assignment, KHÔNG tại đây.
end note
@enduml
```

### 6.2. Sequence Diagram — Tạo Vehicle (guard provider ACTIVE)

```plantuml
@startuml Vehicle_Seq_Create
actor "Admin (VEHICLE_MANAGE)" as Admin
participant "VehicleController" as Ctrl
participant "VehicleServiceImpl" as Svc
participant "TransportProviderRepository" as ProvRepo
participant "VehicleTypeRepository" as TypeRepo
participant "VehicleRepository" as VehRepo
participant "ApplicationEventPublisher" as Events

Admin -> Ctrl ++ : POST /api/v1/vehicles\n{plateNumber:"51b-123.45", vehicleTypeId, providerId}
Ctrl -> Ctrl : @PreAuthorize hasAuthority('VEHICLE_MANAGE')
Ctrl -> Svc ++ : create(req, actorAccountId)
Svc -> ProvRepo : findById → [TSP_PROVIDER_NOT_FOUND]\nstatus==ACTIVE? [VHC_PROVIDER_NOT_ACTIVE 422]
Svc -> TypeRepo : findById → [VHC_TYPE_NOT_FOUND]
Svc -> Svc : normalize plate "51B-123.45"\nexistsByPlateNumber? [VHC_PLATE_DUPLICATE 409]
Svc -> VehRepo : save(status=ACTIVE)
Svc -> Events : publish(VehicleCreatedEvent)
Svc --> Ctrl -- : VehicleResponse
Ctrl --> Admin -- : 201 Created
@enduml
```

---

## 8. Interface Specification

### 8.1. Service Interfaces

```java
public interface VehicleTypeService {
    VehicleTypeResponse create(CreateVehicleTypeRequest req, UUID actorAccountId);   // VHC_TYPE_NAME_DUPLICATE
    VehicleTypeResponse update(UUID id, UpdateVehicleTypeRequest req, UUID actorAccountId);
    VehicleTypeResponse findById(UUID id);
    List<VehicleTypeResponse> findAll(String keyword);
    // KHÔNG có delete/status — danh mục thuần (ADR-RESOURCE-03)
}

public interface VehicleService {
    VehicleResponse create(CreateVehicleRequest req, UUID actorAccountId);
    VehicleResponse update(UUID id, UpdateVehicleRequest req, UUID actorAccountId); // đổi type/provider được, guard như create
    VehicleResponse findById(UUID id);
    List<VehicleResponse> findAll(VehicleStatus statusFilter, UUID providerId, UUID vehicleTypeId, String keyword);
    VehicleResponse activate(UUID id, UUID actorAccountId);   // VHC_ALREADY_ACTIVE
    VehicleResponse deactivate(UUID id, UUID actorAccountId); // VHC_ALREADY_INACTIVE
}
```

### 8.2. DTO chính

```java
public class CreateVehicleTypeRequest {
    @NotBlank @Size(max = 100) String name;
    @NotNull @Positive Integer capacity;
    BigDecimal lastUpdatedPrice; // optional
}

public class CreateVehicleRequest {
    @NotBlank @Size(max = 20) String plateNumber;
    @NotNull UUID vehicleTypeId;
    @NotNull UUID providerId;
}
// Update*Request: cùng field; VehicleResponse nhúng summary type + provider:

public record VehicleResponse(
    UUID id, String plateNumber, VehicleStatus status,
    UUID vehicleTypeId, String vehicleTypeName, Integer capacity,
    UUID providerId, String providerName,
    Instant createdAt, Instant updatedAt
) {}

public record VehicleTypeResponse(
    UUID id, String name, Integer capacity, BigDecimal lastUpdatedPrice,
    Instant createdAt, Instant updatedAt
) {}
```

### 8.3. Repository

```java
public interface VehicleTypeRepository extends JpaRepository<VehicleType, UUID> {
    boolean existsByNameIgnoreCase(String name);
}

public interface VehicleRepository extends JpaRepository<Vehicle, UUID> {
    boolean existsByPlateNumber(String normalizedPlate);

    @Query("""
        SELECT v FROM Vehicle v JOIN FETCH v.vehicleType t JOIN FETCH v.provider p
        WHERE (:status IS NULL OR v.status = :status)
          AND (:providerId IS NULL OR p.id = :providerId)
          AND (:typeId IS NULL OR t.id = :typeId)
          AND (:keyword IS NULL OR LOWER(v.plateNumber) LIKE LOWER(CONCAT('%', :keyword, '%')))
        """)
    List<Vehicle> search(@Param("status") VehicleStatus status, @Param("providerId") UUID providerId,
                         @Param("typeId") UUID typeId, @Param("keyword") String keyword);
}
```

---

## 9. API Specification

| Method    | Path                                                             | Permission         |
| --------- | ---------------------------------------------------------------- | ------------------ |
| `POST`  | `/api/v1/vehicle-types`                                        | `VEHICLE_MANAGE` |
| `GET`   | `/api/v1/vehicle-types?keyword=`                               | `VEHICLE_VIEW`   |
| `GET`   | `/api/v1/vehicle-types/:id`                                    | `VEHICLE_VIEW`   |
| `PATCH` | `/api/v1/vehicle-types/:id`                                    | `VEHICLE_MANAGE` |
| `POST`  | `/api/v1/vehicles`                                             | `VEHICLE_MANAGE` |
| `GET`   | `/api/v1/vehicles?status=&providerId=&vehicleTypeId=&keyword=` | `VEHICLE_VIEW`   |
| `GET`   | `/api/v1/vehicles/:id`                                         | `VEHICLE_VIEW`   |
| `PATCH` | `/api/v1/vehicles/:id`                                         | `VEHICLE_MANAGE` |
| `PATCH` | `/api/v1/vehicles/:id/activate`                                | `VEHICLE_MANAGE` |
| `PATCH` | `/api/v1/vehicles/:id/deactivate`                              | `VEHICLE_MANAGE` |

### 9.1. Request/Response mẫu

`POST /api/v1/vehicles` với provider INACTIVE — **422:**

```json
{ "success": false, "code": "VHC_PROVIDER_NOT_ACTIVE", "message": "Cannot register a vehicle under an inactive transport provider", "status": 422 }
```

`POST /api/v1/vehicles` trùng biển số (sau chuẩn hóa `"51b-123.45"` → `"51B-123.45"`) — **409:**

```json
{ "success": false, "code": "VHC_PLATE_DUPLICATE", "message": "A vehicle with this plate number already exists", "status": 409 }
```

---

## 11. Quy trình Triển khai Backend

### 11.1. Prerequisites

- [ ] **EDS-002 (Transport Provider) đã xong** — `vehicles.provider_id` FK cứng vào `transport_providers`
- [ ] SQL V38 phần 3 đã chạy tay (sau phần 2)
- [ ] `ResourcePermissionSeeder` seed `VEHICLE_*` cho ADMIN

### 11.2. Package Structure

```
management/transportsupplier/
├── entity/     VehicleType, Vehicle, VehicleStatus          (+ TransportProvider* — EDS-002)
├── dto/        Create/UpdateVehicleTypeRequest, Create/UpdateVehicleRequest, VehicleTypeResponse, VehicleResponse
├── repository/ VehicleTypeRepository, VehicleRepository
├── service/    VehicleTypeService(-Impl), VehicleService(-Impl)
├── controller/ VehicleTypeController, VehicleController
└── event/      VehicleCreated/Updated/StatusChangedEvent, VehicleTypeCreated/UpdatedEvent
```

### 11.3. Implementation Steps

1. SQL V38 (phần 3) → restart BE OK.
2. `VehicleType` trước (không phụ thuộc), rồi `Vehicle` (Red→Green theo TDD-003).
3. Chuẩn hóa plate: 1 hàm util duy nhất `normalizePlate = trim + upper` — dùng ở cả create/update/existsBy.
4. Verify: tạo type → tạo provider (EDS-002) → tạo vehicle → deactivate provider → tạo vehicle nữa phải 422.

---

## 12. Rollback & Incident Runbook

Theo khuôn EDS-000. Lưu ý riêng: 2 bảng mới có FK — nếu cần drop lại trên dev DB, drop theo thứ tự `vehicles` → `vehicle_types` (và `transport_providers` cuối cùng).

---

*EDS-003 v1.0 — Vehicle & Vehicle Type Management Backend, tạo 2026-07-18, hiện thực hóa ADR-RESOURCE-03.*
