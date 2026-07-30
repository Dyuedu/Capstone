# KTBMS-RESOURCE-EDS-001 — Tour Guide Management: Backend Specification

> **✅ Đối chiếu code (2026-07-29):** KHỚP `TourGuideController` (`/api/v1/tour-guides`): `POST` · `POST /quick-add` · `GET` · `GET /unregistered-accounts` · `GET /{id}` · `PATCH /{id}` · `PATCH /{id}/activate`·`/deactivate`. Permission `TOURGUIDE_MANAGE`/`TOURGUIDE_VIEW`; `TOUR_OPERATOR_STAFF` cũng có `TOURGUIDE_MANAGE` (tự thêm HDV, 2026-07-24). `TourGuideStatus{ACTIVE, INACTIVE}`. Error `TGD_*` (`GUIDE_NOT_FOUND`, `GUIDE_CODE_ALREADY_EXISTS`, `PHONE_ALREADY_EXISTS`, `PROFILE_ALREADY_EXISTS`, `ACCOUNT_NOT_FOUND`, `ACCOUNT_NOT_TOUR_GUIDE`). `ddl-auto: none`.

| Field                 | Value                                                                                                                           |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| **Document ID** | `KTBMS-RESOURCE-EDS-001`                                                                                                      |
| **Parent**      | `KTBMS-RESOURCE-EDS-000_Overview.md`                                                                                          |
| **Version**     | `1.0`                                                                                                                         |
| **Date**        | `2026-07-18`                                                                                                                  |
| **Status**      | Approved                                                                                                                        |
| **Applies to**  | `05-Development/ventourkid-api`                                                                                               |
| **Package**     | `com.ventourkids.management.tourguide` (scaffold rỗng) + entity mở rộng tại `features.identity.entity.TourGuideProfile` |
| **ADR**         | `ADR-RESOURCE-01`, `ADR-RESOURCE-00`                                                                                        |

---

## 5. Static Modeling

### 5.1. Class Diagram (PlantUML)

```plantuml
@startuml TourGuide_ClassDiagram
skinparam classAttributeIconSize 0

enum TourGuideStatus {
  ACTIVE
  INACTIVE
}

class TourGuideProfile {
  + id: UUID
  + account: Account            ' OneToOne, unique — CÓ SẴN từ V5
  + guideCode: String           ' MỚI — TG-0001, sinh từ sequence
  + licenseUrl: String?         ' MỚI — URL thẻ HDV (nhập link, upload S3 để phase sau)
  + status: TourGuideStatus     ' MỚI
  + createdAt: Instant
  + updatedAt: Instant
}

class Account {
  + fullName / email / phoneNumber
  ' hiển thị trong response — KHÔNG copy sang profile
}

TourGuideProfile "1" -- "1" Account
TourGuideProfile ..> TourGuideStatus
@enduml
```

### 5.2. Độ tin cậy của các field (Confidence Level)

| Field                                                     | Nguồn                               | Độ tin cậy                                                                            |
| --------------------------------------------------------- | ------------------------------------ | ---------------------------------------------------------------------------------------- |
| `guideCode`, `status`                                 | ERD v1 box`tour_guide_profiles`    | **Cao** — quyết định tại ADR-RESOURCE-01                                      |
| `licenseUrl`                                            | ERD v1 (`license_url`)             | **Trung bình** — có trong ERD, chưa có UI/luồng upload; MVP nhập URL thuần |
| qualifications / languages (screen 08 "Available Guides") | chỉ có trong screen-req văn xuôi | **Không đưa vào entity** — gap đã biết (ADR-RESOURCE-01 §Consequences)    |

### 5.2.1. Thay đổi so với thiết kế ban đầu

- `TourGuideProfile` (entity có sẵn, scaffold từ commit `234b6da`) được **mở rộng thêm 3 field** — không tạo entity/bảng mới. Đây là lần đầu module `management/tourguide` có tài liệu.
- ADR-07 (gộp staff_profiles) **không áp dụng** — xem phân xử tại ADR-RESOURCE-01 §Context.

### 5.3. JPA Entity (phần mở rộng)

```java
// features/identity/entity/TourGuideProfile.java — THÊM vào entity có sẵn:

@Column(name = "guide_code", nullable = false, unique = true, length = 20)
private String guideCode;

@Column(name = "license_url", length = 500)
private String licenseUrl;

@Enumerated(EnumType.STRING)
@Column(nullable = false, length = 20)
private TourGuideStatus status = TourGuideStatus.ACTIVE;
```

```java
package com.ventourkids.management.tourguide.entity; // enum đặt tại module management

public enum TourGuideStatus { ACTIVE, INACTIVE }
```

> SQL kèm theo: xem EDS-000 §6 (V38 — ALTER TABLE + sequence + backfill). `ddl-auto:none` — PHẢI chạy SQL tay trước khi restart BE, nếu không Hibernate validate fail lúc boot.

---

## 6. Dynamic Modeling

### 6.1. State Machine

```plantuml
@startuml TourGuide_StateMachine
[*] --> ACTIVE : register() [TOURGUIDE_MANAGE]\naccount có role TOUR_GUIDE + chưa có profile
ACTIVE --> INACTIVE : deactivate() [TOURGUIDE_MANAGE]
INACTIVE --> ACTIVE : activate() [TOURGUIDE_MANAGE]

note right of ACTIVE
  "Đang bận chuyến" KHÔNG phải trạng thái registry —
  suy ra từ operation_tour_guides (module assignment).
  Assignment tự check ACTIVE tại thời điểm gán (R1, EDS-000 §1.1).
end note
@enduml
```

### 6.2. Sequence Diagram — Đăng ký HDV (vá provisioning gap có kiểm soát)

```plantuml
@startuml TourGuide_Seq_Register
actor "Admin (TOURGUIDE_MANAGE)" as Admin
participant "TourGuideController" as Ctrl
participant "TourGuideServiceImpl" as Svc
participant "AccountRoleAssignmentRepository" as RoleRepo
participant "TourGuideProfileRepository" as ProfRepo
database "PostgreSQL" as DB
participant "ApplicationEventPublisher" as Events

Admin -> Ctrl ++ : GET /api/v1/tour-guides/unregistered-accounts
Ctrl -> Svc ++ : findUnregisteredAccounts()
Svc -> DB : accounts có role TOUR_GUIDE\nLEFT JOIN tour_guide_profiles IS NULL
Svc --> Ctrl -- : [AccountSummary]
Ctrl --> Admin -- : 200 danh sách account chưa có profile

Admin -> Ctrl ++ : POST /api/v1/tour-guides {accountId, licenseUrl?}
Ctrl -> Ctrl : @PreAuthorize hasAuthority('TOURGUIDE_MANAGE')
Ctrl -> Svc ++ : register(req, actorAccountId)
Svc -> RoleRepo : account có role TOUR_GUIDE? [TGD_ACCOUNT_NOT_TOUR_GUIDE]
Svc -> ProfRepo : findByAccount_Id → phải empty [TGD_PROFILE_ALREADY_EXISTS]
Svc -> DB : nextval('tour_guide_code_seq') → "TG-0007"
Svc -> ProfRepo : save(profile{guideCode, status=ACTIVE})
Svc -> Events : publish(TourGuideRegisteredEvent)
Svc --> Ctrl -- : TourGuideResponse
Ctrl --> Admin -- : 201 Created {guideCode: "TG-0007", status: ACTIVE}
@enduml
```

### 6.3. Bất biến (Invariants)

- Mỗi account tối đa 1 profile (`account_id` UNIQUE — đã có từ V5).
- `guideCode` NOT NULL + UNIQUE, chỉ sinh từ sequence — không endpoint nào cho sửa.
- Không DELETE; deactivate không xóa gì, không kiểm tra assignment (R1).

---

## 8. Interface Specification

### 8.1. Service Interface

```java
package com.ventourkids.management.tourguide.service;

public interface TourGuideService {
    TourGuideResponse register(RegisterTourGuideRequest req, UUID actorAccountId);
    TourGuideResponse update(UUID id, UpdateTourGuideRequest req, UUID actorAccountId); // chỉ licenseUrl
    TourGuideResponse findById(UUID id);
    List<TourGuideResponse> findAll(TourGuideStatus statusFilter, String keyword); // keyword: guideCode / account fullName
    List<UnregisteredAccountResponse> findUnregisteredAccounts();
    TourGuideResponse activate(UUID id, UUID actorAccountId);   // TGD_ALREADY_ACTIVE
    TourGuideResponse deactivate(UUID id, UUID actorAccountId); // TGD_ALREADY_INACTIVE
}
```

### 8.2. DTO chính

```java
public class RegisterTourGuideRequest {
    @NotNull UUID accountId;
    @Size(max = 500) @URL String licenseUrl; // optional
}

public class UpdateTourGuideRequest {
    @Size(max = 500) @URL String licenseUrl; // field duy nhất sửa được — guideCode/account bất biến
}

public record TourGuideResponse(
    UUID id, String guideCode, TourGuideStatus status, String licenseUrl,
    UUID accountId, String fullName, String email, String phoneNumber, // join từ Account, không copy
    Instant createdAt, Instant updatedAt
) {}

public record UnregisteredAccountResponse(UUID accountId, String fullName, String email, String phoneNumber) {}
```

### 8.3. Repository

```java
// features/identity/repository — TourGuideProfileRepository (tạo mới, pattern SalesStaffProfileRepository)
public interface TourGuideProfileRepository extends JpaRepository<TourGuideProfile, UUID> {
    Optional<TourGuideProfile> findByAccount_Id(UUID accountId);

    @Query("""
        SELECT p FROM TourGuideProfile p JOIN FETCH p.account a
        WHERE (:status IS NULL OR p.status = :status)
          AND (:keyword IS NULL OR LOWER(p.guideCode) LIKE LOWER(CONCAT('%', :keyword, '%'))
               OR LOWER(a.fullName) LIKE LOWER(CONCAT('%', :keyword, '%')))
        """)
    List<TourGuideProfile> search(@Param("status") TourGuideStatus status, @Param("keyword") String keyword);
}
```

Sinh `guideCode`: native query `SELECT nextval('tour_guide_code_seq')` → format `String.format("TG-%04d", seq)` trong service, cùng transaction với save.

---

## 9. API Specification

| Method    | Path                                          | Permission (ADR-RESOURCE-00) |
| --------- | --------------------------------------------- | ---------------------------- |
| `POST`  | `/api/v1/tour-guides`                       | `TOURGUIDE_MANAGE`         |
| `GET`   | `/api/v1/tour-guides?status=&keyword=`      | `TOURGUIDE_VIEW`           |
| `GET`   | `/api/v1/tour-guides/:id`                   | `TOURGUIDE_VIEW`           |
| `GET`   | `/api/v1/tour-guides/unregistered-accounts` | `TOURGUIDE_MANAGE`         |
| `PATCH` | `/api/v1/tour-guides/:id`                   | `TOURGUIDE_MANAGE`         |
| `PATCH` | `/api/v1/tour-guides/:id/activate`          | `TOURGUIDE_MANAGE`         |
| `PATCH` | `/api/v1/tour-guides/:id/deactivate`        | `TOURGUIDE_MANAGE`         |

### 9.1. Request/Response mẫu

`POST /api/v1/tour-guides`:

```json
{ "accountId": "uuid-account", "licenseUrl": "https://example.com/the-hdv-123.jpg" }
```

**201 Created:**

```json
{
  "success": true,
  "message": "Tour guide registered successfully",
  "data": { "id": "uuid", "guideCode": "TG-0007", "status": "ACTIVE", "accountId": "uuid-account", "fullName": "Trần Văn B" },
  "timestamp": "2026-07-18T08:00:00Z"
}
```

`POST` với account chưa có role TOUR_GUIDE — **422:**

```json
{ "success": false, "code": "TGD_ACCOUNT_NOT_TOUR_GUIDE", "message": "Account does not have the TOUR_GUIDE role", "status": 422 }
```

---

## 11. Quy trình Triển khai Backend

### 11.1. Prerequisites

- [ ] ADR-RESOURCE-00/01 được review
- [ ] `ResourcePermissionSeeder` đã merge (seed `TOURGUIDE_VIEW`/`TOURGUIDE_MANAGE` cho ADMIN) — nếu chưa, mọi call fail-closed 403 kể cả Admin
- [ ] **SQL V38 phần tour_guide đã chạy tay trên dev DB** (EDS-000 §6) — `ddl-auto:none`, quên chạy → BE crash lúc boot (tiền lệ bug V33)
- [ ] Xác nhận với auth dev: không có luồng nào khác đang insert `tour_guide_profiles` (tránh vỡ NOT NULL `guide_code`)

### 11.2. Package Structure

```
management/tourguide/
├── entity/     TourGuideStatus.java            (TourGuideProfile nằm ở features/identity — mở rộng)
├── dto/        RegisterTourGuideRequest, UpdateTourGuideRequest, TourGuideResponse, UnregisteredAccountResponse
├── repository/ (TourGuideProfileRepository đặt ở features/identity/repository — pattern SalesStaffProfileRepository)
├── service/    TourGuideService, TourGuideServiceImpl
├── controller/ TourGuideController
└── event/      TourGuideRegisteredEvent, TourGuideStatusChangedEvent
```

### 11.3. Implementation Steps

1. SQL V38 (phần 1) → restart BE OK.
2. Mở rộng entity `TourGuideProfile` + enum + repository.
3. `TourGuideServiceImpl` theo §8.1 (Red→Green theo TDD-001).
4. `ResourcePermissionSeeder` bổ sung 2 code (nếu seeder viết chung, làm 1 lần cho cả 4 module).
5. Verify: login Admin → `GET /api/v1/tour-guides` → 200.

### 11.4. Deployment Checklist

- [ ] TDD-001 toàn bộ GREEN (unit + security + integration)
- [ ] Row seed cũ trong `tour_guide_profiles` (V5) đã backfill `guide_code` — kiểm tra `SELECT count(*) WHERE guide_code IS NULL` = 0
- [ ] Event publish đúng payload (log subscriber tạm)

---

## 12. Rollback & Incident Runbook

| Điều kiện                                    | Ngưỡng         | Người quyết định                                       |
| ----------------------------------------------- | ---------------- | ----------------------------------------------------------- |
| BE crash boot do thiếu cột (SQL chưa chạy)  | ngay lập tức   | Dev on-call — chạy V38 rồi restart, KHÔNG rollback code |
| Fail-closed toàn bộ (seeder chưa chạy/lỗi) | mọi request 403 | Tech Lead                                                   |

Rollback code: `kubectl rollout undo deployment/ventourkid-api`. Cột mới thêm (nullable-safe với code cũ, trừ `guide_code NOT NULL` — code cũ không insert bảng này nên an toàn) — KHÔNG cần rollback SQL.

---

*EDS-001 v1.0 — Tour Guide Management Backend, tạo 2026-07-18, hiện thực hóa ADR-RESOURCE-01.*
