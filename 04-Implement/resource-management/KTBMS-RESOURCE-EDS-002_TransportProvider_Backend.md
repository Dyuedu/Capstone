# KTBMS-RESOURCE-EDS-002 — Transport Provider Management: Backend Specification

> **✅ Đối chiếu code (2026-07-29):** KHỚP `TransportProviderController` (`/api/v1/transport-providers`): CRUD + `PATCH /{id}/activate`·`/deactivate`, no DELETE. Permission `TRANSPORT_PROVIDER_MANAGE`/`TRANSPORT_PROVIDER_VIEW`. Status ACTIVE/INACTIVE. Error `TSP_PROVIDER_NOT_FOUND`. `ddl-auto: none`.

| Field                 | Value                                                                                                             |
| --------------------- | ----------------------------------------------------------------------------------------------------------------- |
| **Document ID** | `KTBMS-RESOURCE-EDS-002`                                                                                        |
| **Parent**      | `KTBMS-RESOURCE-EDS-000_Overview.md`                                                                            |
| **Version**     | `1.0`                                                                                                           |
| **Date**        | `2026-07-18`                                                                                                    |
| **Status**      | Approved                                                                                                          |
| **Applies to**  | `05-Development/ventourkid-api`                                                                                 |
| **Package**     | `com.ventourkids.management.transportsupplier` (scaffold rỗng — chứa cả Provider lẫn Vehicle, xem EDS-003) |
| **ADR**         | `ADR-RESOURCE-02`, `ADR-RESOURCE-00`                                                                          |

---

## 5. Static Modeling

### 5.1. Class Diagram (PlantUML)

```plantuml
@startuml TransportProvider_ClassDiagram
skinparam classAttributeIconSize 0

enum TransportProviderStatus {
  ACTIVE
  INACTIVE
}

class TransportProvider {
  + id: UUID
  + name: String                    ' ERD: provider_name
  + contactPersonFullName: String?  ' ERD: person_full_name
  + contactPersonGender: String?    ' ERD: person_gender — VARCHAR tự do, không enum (ADR-RESOURCE-02)
  + contact: String?                ' ERD: contact — SĐT/Zalo/email gộp 1 cột
  + address: String?
  + status: TransportProviderStatus
  + createdAt: Instant
  + updatedAt: Instant
}

TransportProvider ..> TransportProviderStatus
@enduml
```

### 5.2. Độ tin cậy của các field (Confidence Level)

| Field                                                                                  | Nguồn                                                                                            | Độ tin cậy                                        |
| -------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- | ---------------------------------------------------- |
| `name`, `contactPersonFullName`, `contactPersonGender`, `contact`, `address` | ERD v1 box`transport_provider`                                                                  | **Cao**                                        |
| `status` (ACTIVE/INACTIVE)                                                           | Không có trong ERD; cần cho BR-SRS-53 + soft-delete (ADR-RESOURCE-02, cùng lập luận ADR-06) | **Cao** — đã quyết tại ADR                |
| `service_areas`, `safety_documentation`, driver                                    | chỉ có văn xuôi UC-TM-01                                                                      | **Không đưa vào entity** — gap đã biết |

### 5.3. JPA Entity

```java
package com.ventourkids.management.transportsupplier.entity;

@Entity
@Table(name = "transport_providers")
public class TransportProvider {
    @Id
    private UUID id;

    @Column(nullable = false, length = 200)
    private String name;

    @Column(name = "contact_person_full_name", length = 200)
    private String contactPersonFullName;

    // ERD person_gender — giá trị tự do (MALE/FEMALE/OTHER), không enum cứng (ADR-RESOURCE-02)
    @Column(name = "contact_person_gender", length = 10)
    private String contactPersonGender;

    // ERD chỉ có 1 cột contact (SĐT/Zalo/email gộp) — KHÔNG tách phone/email
    @Column(length = 200)
    private String contact;

    @Column(length = 500)
    private String address;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private TransportProviderStatus status = TransportProviderStatus.ACTIVE;

    @Column(name = "created_at", nullable = false)
    private Instant createdAt;

    @Column(name = "updated_at", nullable = false)
    private Instant updatedAt;

    @PrePersist void prePersist() { /* id = randomUUID nếu null; createdAt = updatedAt = now */ }
    @PreUpdate  void preUpdate()  { /* updatedAt = now */ }
    // manual getters/setters — không Lombok
}
```

```java
public enum TransportProviderStatus { ACTIVE, INACTIVE }
```

---

## 6. Dynamic Modeling

### 6.1. State Machine

```plantuml
@startuml TransportProvider_StateMachine
[*] --> ACTIVE : create() [TRANSPORT_PROVIDER_MANAGE]
ACTIVE --> INACTIVE : deactivate() [TRANSPORT_PROVIDER_MANAGE]
INACTIVE --> ACTIVE : activate() [TRANSPORT_PROVIDER_MANAGE]

note right of ACTIVE
  deactivate() KHÔNG kiểm tra vehicle đang tham chiếu.
  "Chỉ tạo vehicle dưới provider ACTIVE" → module Vehicle (EDS-003).
  "Chỉ gán xe provider active" (BR-32/BR-SRS-53) → module assignment.
  (ADR-RESOURCE-02, pattern ADR-06)
end note
@enduml
```

### 6.2. Sequence Diagram — Happy Path (tạo & deactivate)

Giống hệt khuôn `Destination_Seq_HappyPath` (DESTINATION-EDS-001 §6.2), thay: controller/service/repository `TransportProvider*`, permission `TRANSPORT_PROVIDER_MANAGE`, event `TransportProviderCreated` / `TransportProviderStatusChanged`, error `TSP_ALREADY_INACTIVE`. Không lặp lại diagram — mọi sai khác so với khuôn Destination đều là bug spec.

---

## 8. Interface Specification

### 8.1. Service Interface

```java
package com.ventourkids.management.transportsupplier.service;

public interface TransportProviderService {
    TransportProviderResponse create(CreateTransportProviderRequest req, UUID actorAccountId);
    TransportProviderResponse update(UUID id, UpdateTransportProviderRequest req, UUID actorAccountId);
    TransportProviderResponse findById(UUID id);
    List<TransportProviderResponse> findAll(TransportProviderStatus statusFilter, String keyword);
    TransportProviderResponse activate(UUID id, UUID actorAccountId);   // TSP_ALREADY_ACTIVE
    TransportProviderResponse deactivate(UUID id, UUID actorAccountId); // TSP_ALREADY_INACTIVE
}
```

### 8.2. DTO chính

```java
public class CreateTransportProviderRequest {
    @NotBlank @Size(max = 200) String name;
    @Size(max = 200) String contactPersonFullName;
    @Size(max = 10)  String contactPersonGender;
    @Size(max = 200) String contact;
    @Size(max = 500) String address;
}
// UpdateTransportProviderRequest: cùng field — KHÔNG có status (đổi qua activate/deactivate riêng)

public record TransportProviderResponse(
    UUID id, String name, String contactPersonFullName, String contactPersonGender,
    String contact, String address, TransportProviderStatus status,
    Instant createdAt, Instant updatedAt
) {}
```

### 8.3. Repository

```java
public interface TransportProviderRepository extends JpaRepository<TransportProvider, UUID> {
    @Query("SELECT p FROM TransportProvider p WHERE (:status IS NULL OR p.status = :status) " +
           "AND (:keyword IS NULL OR LOWER(p.name) LIKE LOWER(CONCAT('%', :keyword, '%')))")
    List<TransportProvider> search(@Param("status") TransportProviderStatus status, @Param("keyword") String keyword);
}
```

---

## 9. API Specification

| Method    | Path                                             | Permission                    |
| --------- | ------------------------------------------------ | ----------------------------- |
| `POST`  | `/api/v1/transport-providers`                  | `TRANSPORT_PROVIDER_MANAGE` |
| `GET`   | `/api/v1/transport-providers?status=&keyword=` | `TRANSPORT_PROVIDER_VIEW`   |
| `GET`   | `/api/v1/transport-providers/:id`              | `TRANSPORT_PROVIDER_VIEW`   |
| `PATCH` | `/api/v1/transport-providers/:id`              | `TRANSPORT_PROVIDER_MANAGE` |
| `PATCH` | `/api/v1/transport-providers/:id/activate`     | `TRANSPORT_PROVIDER_MANAGE` |
| `PATCH` | `/api/v1/transport-providers/:id/deactivate`   | `TRANSPORT_PROVIDER_MANAGE` |

### 9.1. Request/Response mẫu

`POST /api/v1/transport-providers`:

```json
{
  "name": "Công ty Vận tải Hoàng Long",
  "contactPersonFullName": "Phạm Thị C",
  "contactPersonGender": "FEMALE",
  "contact": "0987654321 (Zalo)",
  "address": "KCN Sóng Thần, Dĩ An, Bình Dương"
}
```

**201 Created:** `{ "success": true, "data": { "id": "...", "status": "ACTIVE", ... } }`

`PATCH .../deactivate` khi đã INACTIVE — **409:** `{ "success": false, "code": "TSP_ALREADY_INACTIVE", "status": 409 }`

Thiếu permission — **HTTP 200 body 403:** `{ "success": false, "code": "TSP_ACCESS_DENIED", "status": 403 }` (convention GlobalExceptionHandler — EDS-000 §4).

---

## 11. Quy trình Triển khai Backend

### 11.1. Prerequisites

- [ ] ADR-RESOURCE-00/02 được review
- [ ] `ResourcePermissionSeeder` seed `TRANSPORT_PROVIDER_*` cho ADMIN
- [ ] SQL V38 phần `transport_providers` đã chạy tay (EDS-000 §6) — trước EDS-003 (vehicles FK vào bảng này)

### 11.2. Package Structure

```
management/transportsupplier/
├── entity/     TransportProvider, TransportProviderStatus   (+ Vehicle* — EDS-003)
├── dto/        Create/UpdateTransportProviderRequest, TransportProviderResponse
├── repository/ TransportProviderRepository
├── service/    TransportProviderService(-Impl)
├── controller/ TransportProviderController
└── event/      TransportProviderCreatedEvent, TransportProviderUpdatedEvent, TransportProviderStatusChangedEvent
```

### 11.3. Implementation Steps

1. SQL V38 (phần 2) → restart BE OK.
2. Entity + enum + repository + service (Red→Green theo TDD-002).
3. Controller + `@PreAuthorize`.
4. Verify: Admin `POST` + `GET` → 201/200; user không quyền → body 403.

---

## 12. Rollback & Incident Runbook

Theo khuôn EDS-000 + DESTINATION-EDS-001 §12 — bảng mới độc lập, rollback code không cần rollback SQL (bảng thừa vô hại).

---

*EDS-002 v1.0 — Transport Provider Management Backend, tạo 2026-07-18, hiện thực hóa ADR-RESOURCE-02.*
