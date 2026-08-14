# KTBMS-RESOURCE-EDS-004 — Tracker Management: Backend Specification

| Field                 | Value                                                     |
| --------------------- | --------------------------------------------------------- |
| **Document ID** | `KTBMS-RESOURCE-EDS-004`                                |
| **Parent**      | `KTBMS-RESOURCE-EDS-000_Overview.md`                    |
| **Version**     | `1.1`                                                   |
| **Date**        | `2026-07-29`                                            |
| **Status**      | Approved — reconciled to code                             |

> **✅/⚠ Đối chiếu code (2026-07-29):** `TrackerController` (`/api/v1/trackers`): `POST` · `GET` · `GET /{id}` · `GET /by-code/{deviceCode}` · **`PATCH /{id}/status`** (không activate/deactivate). Permission `TRACKER_MANAGE`/`TRACKER_VIEW`. **`TrackerStatus` = `AVAILABLE, IN_USE, MAINTENANCE, LOST, RETIRED` (5 giá trị — `IN_USE` ĐÃ tồn tại).** Error `TRK_DEVICE_CODE_DUPLICATE`/`TRK_DEVICE_NOT_FOUND`/`TRK_INVALID_STATUS_TRANSITION`/`TRK_REASON_REQUIRED`.
| **Applies to**  | `05-Development/ventourkid-api`                         |
| **Package**     | `com.ventourkids.management.gpsdevice` (scaffold rỗng) |
| **ADR**         | `ADR-RESOURCE-04`, `ADR-RESOURCE-00`                  |

> Registry thiết bị thuần (UC-TRK-01/06). **Ngoài phạm vi:** pairing/assignment (UC-TRK-02, `vehicle_tracker_assignments`/`student_tracker_assignment` — Operation Plan core), telemetry/battery/last-seen (UC-TRK-03/04 — `features/tracking`), swap QR hiện trường (UC-GUI-06 — chỉ dùng lookup `device_code` từ đây), consent tracker cá nhân (BR-28/G10/F3).

---

## 5. Static Modeling

### 5.1. Class Diagram (PlantUML)

```plantuml
@startuml Tracker_ClassDiagram
skinparam classAttributeIconSize 0

enum TrackerStatus {
  AVAILABLE
  IN_USE
  MAINTENANCE
  LOST
  RETIRED
}

class Tracker {
  + id: UUID
  + deviceCode: String   ' unique — mã in trên thiết bị, QR encode chính giá trị này
  + status: TrackerStatus
  + createdAt: Instant
  + updatedAt: Instant
}

Tracker ..> TrackerStatus

note bottom of Tracker
  Cập nhật 2026-07-29: TrackerStatus có 5 giá trị — IN_USE ĐÃ TỒN TẠI
  trong registry (set khi tracker được gán cho operation vehicle).
  Chuyển status qua PATCH /trackers/{id}/status (TRK_INVALID_STATUS_TRANSITION).
  firmware/SIM/auth-secret/battery: ngoài phạm vi (ADR-RESOURCE-04).
end note
@enduml
```

### 5.2. Độ tin cậy của các field (Confidence Level)

| Field                                                               | Nguồn                                                                                                                                        | Độ tin cậy                                                                        |
| ------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| `deviceCode`, `status`                                          | ERD v1 box`trackers`                                                                                                                        | **Cao**                                                                        |
| 5 giá trị status (AVAILABLE/**IN_USE**/MAINTENANCE/LOST/RETIRED)             | UC-TRK-06 + IN_USE (gán vào operation vehicle) + businessflow G10 ("AVAILABLE") — ERD chỉ vẽ cột`status` không định nghĩa giá trị | **Cao** — quyết định tại ADR-RESOURCE-04                                  |
| hardware_id, firmware, SIM, auth secret, qr_code_value, device_type | văn xuôi UC-TRK-01 / screen 09                                                                                                              | **Không đưa vào entity** — gap/ngoài phạm vi, chờ thiết kế telemetry |

### 5.3. JPA Entity

```java
package com.ventourkids.management.gpsdevice.entity;

@Entity
@Table(name = "trackers")
public class Tracker {
    @Id private UUID id;

    // Mã in trên thiết bị; QR dán trên thiết bị encode CHÍNH giá trị này (ADR-RESOURCE-04).
    // Service chuẩn hóa trim() + toUpperCase() trước khi lưu/so trùng.
    @Column(name = "device_code", nullable = false, unique = true, length = 50)
    private String deviceCode;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private TrackerStatus status = TrackerStatus.AVAILABLE;

    @Column(name = "created_at", nullable = false) private Instant createdAt;
    @Column(name = "updated_at", nullable = false) private Instant updatedAt;
    // @PrePersist/@PreUpdate + manual getters/setters
}
```

```java
public enum TrackerStatus { AVAILABLE, IN_USE, MAINTENANCE, LOST, RETIRED }
```

---

## 6. Dynamic Modeling

### 6.1. State Machine (thực thi bằng bảng transition tường minh trong service — không if/else rải rác)

```plantuml
@startuml Tracker_StateMachine
[*] --> AVAILABLE : register() [TRACKER_MANAGE]
AVAILABLE --> MAINTENANCE : changeStatus [TRACKER_MANAGE]
MAINTENANCE --> AVAILABLE : changeStatus
AVAILABLE --> LOST : changeStatus + reason BẮT BUỘC
MAINTENANCE --> LOST : changeStatus + reason BẮT BUỘC
LOST --> AVAILABLE : changeStatus (tìm lại được)
AVAILABLE --> RETIRED : changeStatus + reason BẮT BUỘC
MAINTENANCE --> RETIRED : changeStatus + reason BẮT BUỘC
LOST --> RETIRED : changeStatus + reason BẮT BUỘC
RETIRED --> [*]

note right of RETIRED
  TERMINAL — mọi transition từ RETIRED
  → TRK_INVALID_STATUS_TRANSITION (409).
  Không DELETE — giữ lịch sử assignment/telemetry (UC-TRK-06).
end note
@enduml
```

Bảng transition hợp lệ (bất kỳ cặp nào ngoài bảng → `TRK_INVALID_STATUS_TRANSITION`):

| From \ To   | AVAILABLE      | MAINTENANCE | LOST       | RETIRED    |
| ----------- | -------------- | ----------- | ---------- | ---------- |
| AVAILABLE   | — (409 no-op) | ✅          | ✅ +reason | ✅ +reason |
| MAINTENANCE | ✅             | —          | ✅ +reason | ✅ +reason |
| LOST        | ✅             | ❌          | —         | ✅ +reason |
| RETIRED     | ❌             | ❌          | ❌         | —         |

### 6.2. Sequence Diagram — Đăng ký & chuyển trạng thái

```plantuml
@startuml Tracker_Seq
actor "Admin (TRACKER_MANAGE)" as Admin
participant "TrackerController" as Ctrl
participant "TrackerServiceImpl" as Svc
participant "TrackerRepository" as Repo
participant "ApplicationEventPublisher" as Events

Admin -> Ctrl ++ : POST /api/v1/trackers {deviceCode:"vtk-0042"}
Ctrl -> Svc ++ : register(req, actor)
Svc -> Svc : normalize "VTK-0042"
Svc -> Repo : existsByDeviceCode? [TRK_DEVICE_CODE_DUPLICATE 409]
Svc -> Repo : save(status=AVAILABLE)
Svc -> Events : publish(TrackerRegisteredEvent)
Svc --> Ctrl -- : 201 {status: AVAILABLE}
Ctrl --> Admin --

Admin -> Ctrl ++ : PATCH /api/v1/trackers/:id/status\n{status:"RETIRED", reason:"hỏng nước, thanh lý"}
Ctrl -> Svc ++ : changeStatus(id, RETIRED, reason, actor)
Svc -> Repo : findById [TRK_DEVICE_NOT_FOUND]
Svc -> Svc : validate transition (bảng §6.1)\nreason bắt buộc cho LOST/RETIRED [TRK_REASON_REQUIRED]
Svc -> Repo : save(status=RETIRED)
Svc -> Events : publish(TrackerStatusChangedEvent{from, to, reason})
Svc --> Ctrl -- : 200 {status: RETIRED}
Ctrl --> Admin --
@enduml
```

---

## 8. Interface Specification

### 8.1. Service Interface

```java
package com.ventourkids.management.gpsdevice.service;

public interface TrackerService {
    TrackerResponse register(RegisterTrackerRequest req, UUID actorAccountId);
    TrackerResponse findById(UUID id);
    TrackerResponse findByDeviceCode(String deviceCode); // phục vụ lookup QR (UC-TRK-02/GUI-06 dùng sau)
    List<TrackerResponse> findAll(TrackerStatus statusFilter, String keyword);
    TrackerResponse changeStatus(UUID id, ChangeTrackerStatusRequest req, UUID actorAccountId);
    // KHÔNG có update deviceCode (bất biến — in trên thiết bị), KHÔNG có delete
}
```

### 8.2. DTO chính

```java
public class RegisterTrackerRequest {
    @NotBlank @Size(max = 50) String deviceCode;
}

public class ChangeTrackerStatusRequest {
    @NotNull TrackerStatus status;
    @Size(max = 500) String reason; // service enforce bắt buộc khi to ∈ {LOST, RETIRED} — TRK_REASON_REQUIRED
}

public record TrackerResponse(
    UUID id, String deviceCode, TrackerStatus status, Instant createdAt, Instant updatedAt
) {}
```

### 8.3. Repository

```java
public interface TrackerRepository extends JpaRepository<Tracker, UUID> {
    boolean existsByDeviceCode(String normalizedCode);
    Optional<Tracker> findByDeviceCode(String normalizedCode);

    @Query("SELECT t FROM Tracker t WHERE (:status IS NULL OR t.status = :status) " +
           "AND (:keyword IS NULL OR LOWER(t.deviceCode) LIKE LOWER(CONCAT('%', :keyword, '%')))")
    List<Tracker> search(@Param("status") TrackerStatus status, @Param("keyword") String keyword);
}
```

---

## 9. API Specification

| Method    | Path                                     | Permission         |
| --------- | ---------------------------------------- | ------------------ |
| `POST`  | `/api/v1/trackers`                     | `TRACKER_MANAGE` |
| `GET`   | `/api/v1/trackers?status=&keyword=`    | `TRACKER_VIEW`   |
| `GET`   | `/api/v1/trackers/:id`                 | `TRACKER_VIEW`   |
| `GET`   | `/api/v1/trackers/by-code/:deviceCode` | `TRACKER_VIEW`   |
| `PATCH` | `/api/v1/trackers/:id/status`          | `TRACKER_MANAGE` |

> Khác 3 module kia: tracker có 4 trạng thái nên dùng **1 endpoint `/status` + bảng transition** thay vì cặp activate/deactivate (2 trạng thái). Body: `{status, reason?}`.

### 9.1. Request/Response mẫu

`PATCH /api/v1/trackers/:id/status` từ RETIRED — **409:**

```json
{ "success": false, "code": "TRK_INVALID_STATUS_TRANSITION", "message": "Cannot change status of a retired tracker", "status": 409 }
```

`PATCH .../status` → LOST thiếu reason — **400:**

```json
{ "success": false, "code": "TRK_REASON_REQUIRED", "message": "A reason is required when marking a tracker as LOST or RETIRED", "status": 400 }
```

---

## 11. Quy trình Triển khai Backend

### 11.1. Prerequisites

- [ ] ADR-RESOURCE-00/04 được review
- [ ] SQL V38 phần 4 (`trackers`) đã chạy tay
- [ ] `ResourcePermissionSeeder` seed `TRACKER_*` cho ADMIN
- [ ] Đồng bộ với người làm Operation Plan core: R3 (EDS-000 §1.1) là interface đóng băng cho `vehicle_tracker_assignments`

### 11.2. Package Structure

```
management/gpsdevice/
├── entity/     Tracker, TrackerStatus
├── dto/        RegisterTrackerRequest, ChangeTrackerStatusRequest, TrackerResponse
├── repository/ TrackerRepository
├── service/    TrackerService(-Impl) — chứa TRANSITION TABLE tĩnh (Map<TrackerStatus, Set<TrackerStatus>>)
├── controller/ TrackerController
└── event/      TrackerRegisteredEvent, TrackerStatusChangedEvent
```

### 11.3. Implementation Steps

1. SQL V38 (phần 4) → restart BE OK.
2. Entity + enum + repository; transition table tĩnh trong service (Red→Green theo TDD-004).
3. Verify: register → đổi MAINTENANCE → AVAILABLE → RETIRED (kèm reason) → mọi transition tiếp theo 409.

---

## 12. Rollback & Incident Runbook

Theo khuôn EDS-000. Bảng `trackers` độc lập (chưa module nào FK vào cho tới khi Operation Plan core làm assignment) — rollback code an toàn, không cần rollback SQL.

---

*EDS-004 v1.0 — Tracker Management Backend, tạo 2026-07-18, hiện thực hóa ADR-RESOURCE-04.*
