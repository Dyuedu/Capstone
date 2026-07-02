# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0

# Quy chuẩn Tài liệu Kỹ thuật và Đặc tả Hiện thực hóa — Booking Workflow (TRB)

| Field                    | Value                                    |
| ------------------------ | ---------------------------------------- |
| **Document ID**    | `KTBMS-BOOKING-IMP-001`                |
| **Version**        | `1.1`                                  |
| **Date**           | `2026-06-30`                           |
| **Status**         | `Draft`                                |
| **Document Owner** | `DuyHV`                                |
| **Author**         | `DuyHV — Sales & Booking Domain Lead` |
| **Reviewed by**    | `[Tech Lead]`                          |
| **DPO Sign-off**   | `[ ] Pending`                          |
| **Approved by**    | `[Principal Architect]`                |
| **Last Review**    | `2026-06-30`                           |
| **Based on EDS**   | `v2.0`                                 |

---

## CHANGELOG

> **Policy 4.4 — Immutable History:** Không bao giờ xóa thông tin cũ. Mọi thay đổi phải ghi vào bảng này.

| Ngày       | Người thực hiện | Nội dung thay đổi                                                                                         |
| ---------- | --------------- | --------------------------------------------------------------------------------------------------------- |
| 2026-06-30 | DuyHV           | Tạo tài liệu lần đầu — EDS cho Booking Workflow (UC-SCH-01~08, UC-SAL-01~07)                         |
| 2026-06-30 | DuyHV           | v1.1 — Cập nhật toàn bộ tech stack sang Spring Boot 3 + JPA + Flyway theo codebase thực tế (`05-development/ventourkid-api`). Schema V13 đã tồn tại. Đổi tên entity: BookingRequest→TourRequest, Proposal→embedded in Booking. Cập nhật error code format, permission codes, package path. |

---

## MỤC LỤC

1. [Tổng quan Module](#1-tổng-quan-module)
2. [Ma trận Truy vết (Traceability Matrix)](#2-ma-trận-truy-vết-traceability-matrix)
3. [Architecture Decision Records (ADR)](#3-architecture-decision-records-adr)
4. [Non-Functional Requirements & SLA](#4-non-functional-requirements--sla)
5. [Static Modeling (Mô hình Tĩnh)](#5-static-modeling-mô-hình-tĩnh)
6. [Dynamic Modeling (Mô hình Động)](#6-dynamic-modeling-mô-hình-động)
7. [Domain Event Catalog](#7-domain-event-catalog)
8. [Interface Specification (Đặc tả Giao diện)](#8-interface-specification-đặc-tả-giao-diện)
9. [API Specification](#9-api-specification)
10. [Bảng mã lỗi (Error Codes)](#10-bảng-mã-lỗi-error-codes)
11. [Quy trình Triển khai Backend (Step-by-Step)](#11-quy-trình-triển-khai-backend-step-by-step)
12. [Rollback & Incident Runbook](#12-rollback--incident-runbook)
13. [Kịch bản Kiểm thử Chi tiết](#13-kịch-bản-kiểm-thử-chi-tiết)
14. [Phương pháp Xác minh](#14-phương-pháp-xác-minh)
15. [Mẫu thử thực tế (API Verification Samples)](#15-mẫu-thử-thực-tế-api-verification-samples)
16. [Bảng tổng hợp phân quyền (Authorization Matrix)](#16-bảng-tổng-hợp-phân-quyền-authorization-matrix)
17. [AI Prompt Constraints (CASE 2.0)](#17-ai-prompt-constraints-case-20)
18. [Frontend Specification (Web React)](#18-frontend-specification-web-react) ⭐ *Bổ sung — Booking*

---

## 1. Tổng quan Module

> Module **Tour Request & Booking (TRB)** quản lý toàn bộ vòng đời từ khi School Representative gửi tour request, Sales Staff review và tạo proposal (embedded trong Booking), đến khi hợp đồng được ký kết.

| Field                           | Value                                                                  |
| ------------------------------- | ---------------------------------------------------------------------- |
| **Module Name**           | `Tour Request & Booking (TRB)`                                       |
| **Internal Prefix**       | `TRB` (dùng trong audit table `trb_audit_events`, permission codes) |
| **Bounded Context**       | `Sales & Booking Domain`                                             |
| **Data Classification**   | `Confidential` / `Internal`                                        |
| **Compliance Scope**      | `PDPA` (thông tin trường học, học sinh)                         |
| **Backend Stack**         | Spring Boot 3.5.15, Java 17, Spring Data JPA (ddl-auto:update), PostgreSQL |
| **Frontend Stack**        | React 18, MUI v5, React Query, Vite                                  |
| **Upstream Dependencies** | `IAM (Auth)`, `Tour Package Management`, `Notification Service`  |
| **Downstream Consumers**  | `Tour Operation`, `Invoice & Payment`, `Operation Planning`      |
| **Schema Management**     | Hibernate `ddl-auto: update` — **không dùng Flyway**. File `V13*.sql` chỉ là reference |
| **Permissions seeded**    | File `V14*.sql` là reference — permissions cần seed thủ công hoặc qua data initializer |

**Swimlane tổng quan (từ erd_v0-swimlane_booking):**

```
School Representative        System                        Sale Staff
─────────────────────────────────────────────────────────────────────
1. Select Tour Package
2. Enter initial info & notes
3. Send Tour Request      ──► 4. Find & notify suitable staff ──► 5. Review Request w/ schedule
                                                                   6. Accept?
                                                                    ├─Yes──► 7. Create Booking DRAFT → fill proposal
                          ◄── 8. Notify School Rep ◄───────────────┘
9. Review proposal (Booking.status = PROPOSAL)
10. Accept?
  ├─Yes──────────────────►   11. Notify Sale Staff to create Contract ──► 12. Create Contract
  │                                                                        13. Upload signed Contract
  └─No (CHANGES_REQUESTED)►  14. Notify Sale Staff to update proposal ──► (loop to step 7)
```

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Requirement ID | Loại        | Mô tả yêu cầu                                              | Thành phần Code                                             | Compliance | ADR liên quan |
| -------------- | ----------- | ------------------------------------------------------------ | ------------------------------------------------------------ | ---------- | -------------- |
| UC-SCH-01      | User Story  | School Rep tạo tour request                                 | `TourRequestController.POST /tour-requests`                | PDPA       | ADR-TRB-001    |
| UC-SCH-02      | User Story  | School Rep xem trạng thái booking & proposal               | `BookingController.GET /bookings/:id`                      | —         | —             |
| UC-SCH-04      | User Story  | School Rep confirm proposal                                  | `BookingController.PATCH /bookings/:id/confirm`            | —         | ADR-TRB-002    |
| UC-SAL-01      | User Story  | Sales Staff tạo tour request thay mặt school               | `TourRequestController.POST /tour-requests`                | —         | ADR-TRB-001    |
| UC-SAL-02      | User Story  | Sales Staff xem assigned tour requests                       | `TourRequestController.GET /tour-requests`                 | —         | —             |
| UC-SAL-03      | User Story  | Sales Staff accept/reject tour request                       | `TourRequestController.PATCH /:id/accept` / `/:id/reject`  | —         | —             |
| UC-SAL-04      | User Story  | Sales Staff cập nhật proposal (Booking)                   | `BookingController.PATCH /bookings/:id/proposal`           | —         | ADR-TRB-002    |
| UC-SAL-05      | User Story  | Sales Staff upload contract                                  | `ContractController.POST /contracts`                       | —         | ADR-TRB-003    |
| UC-SAL-06      | User Story  | Sales Staff submit contract for review                       | `ContractController.PATCH /contracts/:id/review`           | —         | ADR-TRB-003    |
| UC-SAL-07      | User Story  | Sales Staff track sales performance                          | `BookingController.GET /bookings`                          | —         | —             |
| BR-TRB-001     | Business Rule | Tour request phải gắn package đã publish (nếu có)       | `TourRequestServiceImpl.validatePackage()`                 | —         | ADR-TRB-001    |
| BR-TRB-002     | Business Rule | Booking (proposal) chỉ 1 active per tour request         | `bookings.tour_request_id UNIQUE` (V13 DB constraint)      | —         | ADR-TRB-002    |
| BR-TRB-003     | Business Rule | Contract upload chỉ khi Booking.status = CONFIRMED       | `ContractServiceImpl.validateBookingConfirmed()`           | —         | ADR-TRB-003    |
| BR-TRB-004     | Business Rule | Sales Staff chỉ review request được assign cho mình     | `TourRequestServiceImpl.validateSalesOwnership()`          | —         | ADR-TRB-001    |

---

## 3. Architecture Decision Records (ADR)

### ADR-TRB-001 — TourRequest là entity trung tâm, Booking embed proposal

| Field              | Value                    |
| ------------------ | ------------------------ |
| **Status**   | `Accepted`             |
| **Deciders** | `DuyHV — Domain Lead` |
| **Date**     | `2026-06-30`           |

#### Bối cảnh

Cần một entity trung tâm gom thông tin yêu cầu đặt tour từ School Rep hoặc Sales Staff tạo thay. Proposal (báo giá) không có bảng riêng mà được embedded vào `Booking` (các field: `estimated_price`, `deposit_amount`, `proposal_valid_until`, `proposal_note`).

#### Quyết định

Hai-bảng: `tour_requests` (yêu cầu) + `bookings` (proposal + confirmation), liên kết 1-1 qua `tour_request_id UNIQUE`. Booking được tạo khi Sales Staff accept tour request.

| Phương án | Mô tả                                    | Ưu điểm               | Nhược điểm           |
| ---------- | ------------------------------------------ | ----------------------- | ---------------------- |
| A (chọn)  | TourRequest + Booking (2 bảng)           | Tách giai đoạn rõ ràng | Cần JOIN khi query    |
| B         | Một bảng BookingRequest tất cả-trong-một | Đơn giản              | Khó mở rộng proposal |

#### Hệ quả

- `tour_requests.status` ∈ {PENDING, ACCEPTED, REJECTED, CANCELLED}
- `bookings.status` ∈ {DRAFT, PROPOSAL, CHANGES_REQUESTED, CONFIRMED, CANCELLED}
- `TourRequest.requestType` ∈ {SCHOOL_INITIATED, SALES_DRAFT} — phân biệt nguồn tạo

---

### ADR-TRB-002 — Booking là Proposal duy nhất per TourRequest (DB Constraint)

| Field              | Value          |
| ------------------ | -------------- |
| **Status**   | `Accepted`   |
| **Date**     | `2026-06-30` |

#### Quyết định

`bookings.tour_request_id` có `UNIQUE` constraint (V13 migration). Một tour request tối đa 1 booking/proposal tại mọi thời điểm. Khi school yêu cầu chỉnh sửa (`CHANGES_REQUESTED`), Sales cập nhật trực tiếp trên booking record hiện có (không tạo mới). Lịch sử thay đổi được ghi qua `trb_audit_events`.

---

### ADR-TRB-003 — Contract Upload sau khi Booking CONFIRMED

| Field              | Value          |
| ------------------ | -------------- |
| **Status**   | `Accepted`   |
| **Date**     | `2026-06-30` |

#### Quyết định

Contract chỉ được tạo khi `Booking.status = CONFIRMED`. File hợp đồng signed lưu qua `contracts.signed_file_url` (URL tới S3/storage), không lưu binary trong DB. Unique index `idx_contracts_booking_active` (V13) đảm bảo 1 contract active per booking.

---

## 4. Non-Functional Requirements & SLA

### 4.1. Performance & Availability

| Category     | Requirement                              | Target SLA   | Measurement      |
| ------------ | ---------------------------------------- | ------------ | ---------------- |
| Latency      | API response (p99) GET /tour-requests   | `< 300ms`  | k6 load test     |
| Latency      | POST /tour-requests (tạo request)      | `< 500ms`  | k6 load test     |
| Availability | Booking service uptime                   | `99.9%`    | Uptime monitor   |
| Throughput   | Concurrent booking submissions           | `50 req/s` | Load test        |

### 4.2. Data Integrity & Retention

| Category    | Requirement                                | Target  | Verification      | Compliance Basis |
| ----------- | ------------------------------------------ | ------- | ----------------- | ---------------- |
| Durability  | Zero record loss (tour_requests, bookings) | RPO = 0 | Transaction log   | —               |
| Retention   | `trb_audit_events` audit log              | 5 năm  | DB backup policy  | PDPA             |
| Consistency | TourRequest ↔ Booking sync               | 100%    | Reconciliation    | BR-TRB-002       |

### 4.3. Security

| Category   | Requirement              | Target                  | Verification           | Basis     |
| ---------- | ------------------------ | ----------------------- | ---------------------- | --------- |
| Access     | Permission-based per endpoint | Least privilege    | Auth Matrix (§16)     | V14 seeds |
| File upload | Contract file validation | PDF/DOCX only, max 10MB | Server-side MIME check | —        |
| CSRF       | Disabled (Stateless JWT) | N/A                     | SecurityConfig         | OWASP A01 |

### 4.4. Scalability

> Dự kiến: 200 trường học/năm, 1-3 tour requests/trường. ~600 requests/năm.

---

## 5. Static Modeling (Mô hình Tĩnh)

### 5.1. Class Diagram (PlantUML)

```plantuml
@startuml TRB_ClassDiagram
skinparam classAttributeIconSize 0
skinparam classFontStyle bold
skinparam backgroundColor #FAFAFA
skinparam ArrowColor #555555
skinparam ClassBorderColor #2E75B6
skinparam ClassHeaderBackgroundColor #D5E8F0

' === ENUMS ===
enum TourRequestType {
  SCHOOL_INITIATED
  SALES_DRAFT
}

enum TourRequestStatus {
  PENDING
  ACCEPTED
  REJECTED
  CANCELLED
}

enum BookingStatus {
  DRAFT
  PROPOSAL
  CHANGES_REQUESTED
  CONFIRMED
  CANCELLED
}

enum ContractType {
  SERVICE_AGREEMENT
  ADDENDUM
}

enum ContractStatus {
  DRAFT
  IN_REVIEW
  PENDING_SIGNATURE
  SIGNED
  CANCELLED
}

' === ENTITIES ===
class TourRequest {
  + id: UUID
  + requestedByProfileId: UUID
  + createdBySalesProfileId: UUID?
  + reviewedBySalesProfileId: UUID?
  + packageId: UUID?
  + requestType: TourRequestType
  + expectedStudentCount: int
  + desiredDate: LocalDate
  + status: TourRequestStatus
  + notes: String?
  + rejectionReason: String?
  + reviewedAt: Instant?
  + createdAt: Instant
  + updatedAt: Instant
}

class TourRequestItem {
  + id: UUID
  + tourRequestId: UUID
  + destinationId: UUID
  + activityId: UUID?
  + createdAt: Instant
  + updatedAt: Instant
}

class Booking {
  + id: UUID
  + tourRequestId: UUID
  + confirmedByProfileId: UUID?
  + proposedPackageId: UUID?
  + estimatedPrice: BigDecimal?
  + depositAmount: BigDecimal?
  + proposalValidUntil: LocalDate?
  + proposalNote: String?
  + changeRequestReason: String?
  + status: BookingStatus
  + confirmedAt: Instant?
  + createdAt: Instant
  + updatedAt: Instant
}

class Contract {
  + id: UUID
  + bookingId: UUID
  + uploadedBySalesProfileId: UUID
  + contractNo: String
  + contractType: ContractType
  + status: ContractStatus
  + signedFileId: UUID?
  + signedFileName: String?
  + signedFileUrl: String?
  + signedAt: Instant?
  + createdAt: Instant
  + updatedAt: Instant
}

class TrbAuditEvent {
  + id: UUID
  + actorAccountId: UUID
  + targetEntityType: String
  + targetEntityId: UUID
  + action: String
  + reason: String?
  + createdAt: Instant
}

' === RELATIONS ===
TourRequest "1" *-- "many" TourRequestItem : items
TourRequest "1" *-- "0..1" Booking : booking
Booking "1" *-- "many" Contract : contracts
TourRequest ..> TourRequestType
TourRequest ..> TourRequestStatus
Booking ..> BookingStatus
Contract ..> ContractType
Contract ..> ContractStatus

@enduml
```

### 5.2. JPA Entity Classes

> **Lưu ý:** Schema đã được apply qua `V13__tour_request_and_booking.sql`. Không cần migration mới trừ khi có schema change. Package: `com.ventourkids.features.booking.entity`

```java
// TourRequestType.java
package com.ventourkids.features.booking.entity;

public enum TourRequestType {
    SCHOOL_INITIATED, SALES_DRAFT
}

// TourRequestStatus.java
public enum TourRequestStatus {
    PENDING, ACCEPTED, REJECTED, CANCELLED
}

// BookingStatus.java
public enum BookingStatus {
    DRAFT, PROPOSAL, CHANGES_REQUESTED, CONFIRMED, CANCELLED
}

// ContractType.java
public enum ContractType {
    SERVICE_AGREEMENT, ADDENDUM
}

// ContractStatus.java
public enum ContractStatus {
    DRAFT, IN_REVIEW, PENDING_SIGNATURE, SIGNED, CANCELLED
}
```

```java
// TourRequest.java
package com.ventourkids.features.booking.entity;

import com.ventourkids.features.identity.entity.SchoolRepresentativeProfile;
import com.ventourkids.features.identity.entity.SalesStaffProfile;
import jakarta.persistence.*;
import java.time.Instant;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

@Entity
@Table(name = "tour_requests")
public class TourRequest {
    @Id
    private UUID id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "requested_by_profile_id", nullable = false)
    private SchoolRepresentativeProfile requestedByProfile;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "created_by_sales_profile_id")
    private SalesStaffProfile createdBySalesProfile;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "reviewed_by_sales_profile_id")
    private SalesStaffProfile reviewedBySalesProfile;

    @Column(name = "package_id")
    private UUID packageId;

    @Enumerated(EnumType.STRING)
    @Column(name = "request_type", nullable = false, length = 40)
    private TourRequestType requestType = TourRequestType.SCHOOL_INITIATED;

    @Column(name = "expected_student_count", nullable = false)
    private int expectedStudentCount;

    @Column(name = "desired_date", nullable = false)
    private LocalDate desiredDate;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 40)
    private TourRequestStatus status = TourRequestStatus.PENDING;

    @Column(length = 2000)
    private String notes;

    @Column(name = "rejection_reason", length = 500)
    private String rejectionReason;

    @Column(name = "reviewed_at")
    private Instant reviewedAt;

    @Column(name = "created_at", nullable = false)
    private Instant createdAt;

    @Column(name = "updated_at", nullable = false)
    private Instant updatedAt;

    @OneToMany(mappedBy = "tourRequest", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<TourRequestItem> items = new ArrayList<>();

    @OneToOne(mappedBy = "tourRequest")
    private Booking booking;

    @PrePersist
    void prePersist() {
        Instant now = Instant.now();
        if (id == null) id = UUID.randomUUID();
        createdAt = now;
        updatedAt = now;
    }

    @PreUpdate
    void preUpdate() { updatedAt = Instant.now(); }

    // getters / setters omitted for brevity — follow identity pattern (no @Data)
}
```

```java
// Booking.java — embeds proposal fields (proposal_note, estimated_price, etc.)
package com.ventourkids.features.booking.entity;

import com.ventourkids.features.identity.entity.SchoolRepresentativeProfile;
import jakarta.persistence.*;
import java.math.BigDecimal;
import java.time.Instant;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

@Entity
@Table(name = "bookings")
public class Booking {
    @Id
    private UUID id;

    @OneToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "tour_request_id", nullable = false, unique = true)
    private TourRequest tourRequest;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "confirmed_by_profile_id")
    private SchoolRepresentativeProfile confirmedByProfile;

    @Column(name = "proposed_package_id")
    private UUID proposedPackageId;

    @Column(name = "estimated_price", precision = 14, scale = 2)
    private BigDecimal estimatedPrice;

    @Column(name = "deposit_amount", precision = 14, scale = 2)
    private BigDecimal depositAmount;

    @Column(name = "proposal_valid_until")
    private LocalDate proposalValidUntil;

    @Column(name = "proposal_note", length = 2000)
    private String proposalNote;

    @Column(name = "change_request_reason", length = 2000)
    private String changeRequestReason;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 40)
    private BookingStatus status = BookingStatus.DRAFT;

    @Column(name = "confirmed_at")
    private Instant confirmedAt;

    @Column(name = "created_at", nullable = false)
    private Instant createdAt;

    @Column(name = "updated_at", nullable = false)
    private Instant updatedAt;

    @OneToMany(mappedBy = "booking", cascade = CascadeType.ALL)
    private List<Contract> contracts = new ArrayList<>();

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
// Contract.java
package com.ventourkids.features.booking.entity;

import com.ventourkids.features.identity.entity.SalesStaffProfile;
import jakarta.persistence.*;
import java.time.Instant;
import java.util.UUID;

@Entity
@Table(name = "contracts")
public class Contract {
    @Id
    private UUID id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "booking_id", nullable = false)
    private Booking booking;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "uploaded_by_sales_profile_id", nullable = false)
    private SalesStaffProfile uploadedBySalesProfile;

    @Column(name = "contract_no", nullable = false, unique = true, length = 40)
    private String contractNo;

    @Enumerated(EnumType.STRING)
    @Column(name = "contract_type", nullable = false, length = 40)
    private ContractType contractType = ContractType.SERVICE_AGREEMENT;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 40)
    private ContractStatus status = ContractStatus.DRAFT;

    @Column(name = "signed_file_id")
    private UUID signedFileId;

    @Column(name = "signed_file_name", length = 255)
    private String signedFileName;

    @Column(name = "signed_file_url", length = 1000)
    private String signedFileUrl;

    @Column(name = "signed_at")
    private Instant signedAt;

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

---

## 6. Dynamic Modeling (Mô hình Động)

### 6.1. Sequence Diagram — School Rep tạo Tour Request

```plantuml
@startuml TRB_Seq_CreateRequest
skinparam sequenceArrowThickness 2
skinparam backgroundColor #FAFAFA

actor "School Representative" as SchoolRep
participant "TourRequestController" as Controller
participant "TourRequestServiceImpl" as Service
participant "TourRequestRepository" as Repo
database "PostgreSQL" as DB

SchoolRep -> Controller : POST /api/v1/tour-requests\n{packageId?, expectedStudentCount,\n desiredDate, notes, items[]}
activate Controller

Controller -> Service : create(req, actorAccountId)
activate Service

Service -> Service : validate: desiredDate >= now + 7d\n[BR-TRB-DESIRED-DATE]
Service -> Service : validate: packageId exists & PUBLISHED\n[BR-TRB-001 — nếu packageId có]
Service -> Repo : save(tourRequest)
Repo -> DB : INSERT INTO tour_requests\nINSERT INTO tour_request_items
DB --> Repo : persisted entity
Repo --> Service : TourRequest

Service --> Controller : TourRequestResponse
deactivate Service

Controller --> SchoolRep : HTTP 201 Created\n{id, status: "PENDING", ...}
deactivate Controller

@enduml
```

### 6.2. Sequence Diagram — Sales Staff Accept → Tạo Booking (Proposal)

```plantuml
@startuml TRB_Seq_AcceptAndPropose
skinparam backgroundColor #FAFAFA

actor "Sales Staff" as Sales
participant "TourRequestController" as TRCtrl
participant "TourRequestServiceImpl" as TRService
participant "BookingRepository" as BookRepo
database "PostgreSQL" as DB

Sales -> TRCtrl : PATCH /api/v1/tour-requests/:id/accept
activate TRCtrl

TRCtrl -> TRService : accept(id, salesProfileId)
activate TRService

TRService -> TRService : validateStatus(PENDING → ACCEPTED)
TRService -> TRService : validateSalesOwnership() [BR-TRB-004]
TRService -> DB : UPDATE tour_requests SET status=ACCEPTED,\n reviewed_by_sales_profile_id=salesId, reviewed_at=now
TRService -> BookRepo : save(new Booking{tourRequest, status=DRAFT})
BookRepo -> DB : INSERT INTO bookings
TRService --> TRCtrl : TourRequestResponse

deactivate TRService
TRCtrl --> Sales : HTTP 200 OK {status: "ACCEPTED"}
deactivate TRCtrl

note right
  Sales tiếp tục cập nhật Booking proposal:
  PATCH /api/v1/bookings/:id/proposal
  → Booking.status = PROPOSAL
end note

@enduml
```

### 6.3. Sequence Diagram — School Rep Confirm Proposal

```plantuml
@startuml TRB_Seq_ConfirmProposal
skinparam backgroundColor #FAFAFA

actor "School Representative" as SchoolRep
participant "BookingController" as Ctrl
participant "BookingServiceImpl" as Service
database "PostgreSQL" as DB

SchoolRep -> Ctrl : PATCH /api/v1/bookings/:id/confirm
activate Ctrl

Ctrl -> Service : confirmProposal(bookingId, schoolRepProfileId)
activate Service

Service -> Service : validateStatus(PROPOSAL → CONFIRMED)
Service -> Service : validateSchoolOwnership() [BR-TRB-004]
Service -> DB : UPDATE bookings SET status=CONFIRMED,\n confirmed_by_profile_id=profileId, confirmed_at=now
Service --> Ctrl : BookingResponse
deactivate Service

Ctrl --> SchoolRep : HTTP 200 OK {status: "CONFIRMED"}
deactivate Ctrl

@enduml
```

### 6.4. Sequence Diagram — Error: Unauthorized Access

```plantuml
@startuml TRB_Seq_ErrorPath
skinparam backgroundColor #FAFAFA

actor "Unauthorized User" as User
participant "TourRequestController" as Ctrl
participant "JwtAuthenticationFilter" as JwtFilter

User -> Ctrl : PATCH /api/v1/tour-requests/:id/accept\n[Không có JWT]
Ctrl -> JwtFilter : validateJWT()
JwtFilter --> Ctrl : 401 Unauthorized
Ctrl --> User : HTTP 200 body {code: "AUTH_INVALID_TOKEN", status: 401}

note right
  GlobalExceptionHandler maps 401/403/500
  sang HTTP 200 với body chứa status field
  (theo convention codebase hiện tại)
end note

@enduml
```

### 6.5. State Machine — TourRequest Status

```plantuml
@startuml TRB_TourRequestStateMachine
skinparam backgroundColor #FAFAFA
skinparam StateBackgroundColor #D5E8F0
skinparam StateBorderColor #2E75B6

[*] --> PENDING : School Rep / Sales Staff tạo request

PENDING  --> ACCEPTED   : Sales Staff accept\n[→ tạo Booking DRAFT]
PENDING  --> REJECTED   : Sales Staff reject\n[rejectionReason required]
PENDING  --> CANCELLED  : Actor cancel
ACCEPTED --> CANCELLED  : Actor cancel (trước khi CONFIRMED)
REJECTED --> [*]
CANCELLED --> [*]

@enduml
```

### 6.6. State Machine — Booking Status

```plantuml
@startuml TRB_BookingStateMachine
skinparam backgroundColor #FAFAFA
skinparam StateBackgroundColor #FFF9C4
skinparam StateBorderColor #F9A825

[*] --> DRAFT : Sales Staff accept TourRequest

DRAFT             --> PROPOSAL           : Sales Staff điền proposal\n(estimatedPrice, depositAmount, ...)
PROPOSAL          --> CHANGES_REQUESTED  : School Rep yêu cầu chỉnh sửa
CHANGES_REQUESTED --> PROPOSAL           : Sales Staff cập nhật lại
PROPOSAL          --> CONFIRMED          : School Rep confirm\n[BR-TRB-003: Contract có thể được upload]
PROPOSAL          --> CANCELLED          : Actor cancel
CONFIRMED         --> [*]
CANCELLED         --> [*]

@enduml
```

### 6.7. State Machine — Contract Status

```plantuml
@startuml TRB_ContractStateMachine
skinparam backgroundColor #FAFAFA
skinparam StateBackgroundColor #E8F5E9
skinparam StateBorderColor #388E3C

[*] --> DRAFT : Sales Staff upload contract\n[Booking phải CONFIRMED]

DRAFT               --> IN_REVIEW          : Sales Staff submit
IN_REVIEW           --> PENDING_SIGNATURE  : Review passed
PENDING_SIGNATURE   --> SIGNED             : Contract signed & uploaded
DRAFT               --> CANCELLED
IN_REVIEW           --> CANCELLED
CANCELLED --> [*]
SIGNED --> [*]

@enduml
```

---

## 7. Domain Event Catalog

### 7.1. Events Published

| Event Name                  | Trigger                                    | Publisher              | Subscriber(s)              | Async? |
| --------------------------- | ------------------------------------------ | ---------------------- | -------------------------- | ------ |
| `TourRequestCreated`      | School Rep / Sales Staff tạo request     | `TourRequestService` | `NotificationService`    | Yes    |
| `TourRequestAccepted`     | Sales Staff accept request                 | `TourRequestService` | `NotificationService`    | Yes    |
| `TourRequestRejected`     | Sales Staff reject request                 | `TourRequestService` | `NotificationService`    | Yes    |
| `BookingProposalUpdated`  | Sales Staff fill/update proposal           | `BookingService`     | `NotificationService`    | Yes    |
| `BookingConfirmed`        | School Rep confirm                         | `BookingService`     | `NotificationService`    | Yes    |
| `BookingChangesRequested` | School Rep request changes                 | `BookingService`     | `NotificationService`    | Yes    |
| `ContractUploaded`        | Sales Staff upload contract                | `ContractService`    | `NotificationService`    | Yes    |
| `ContractSigned`          | Contract status → SIGNED                  | `ContractService`    | `NotificationService`    | Yes    |

> **Note:** Event publishing hiện tại có thể dùng Spring Application Events (`@EventListener`) hoặc direct notification call — tùy implementation. Không có message broker (Kafka/RabbitMQ) trong tech stack hiện tại.

### 7.2. Payload Schema mẫu

```java
// TourRequestAccepted event payload (Spring ApplicationEvent)
public record TourRequestAcceptedEvent(
    UUID tourRequestId,
    UUID salesProfileId,
    Instant occurredAt
) {}

// BookingConfirmed event payload
public record BookingConfirmedEvent(
    UUID bookingId,
    UUID tourRequestId,
    UUID schoolRepProfileId,
    Instant occurredAt
) {}
```

---

## 8. Interface Specification (Đặc tả Giao diện)

### 8.1. Service Interfaces (Java)

```java
// package com.ventourkids.features.booking.service

// TourRequestService.java
public interface TourRequestService {
    TourRequestResponse create(CreateTourRequestRequest req, UUID actorAccountId);
    TourRequestResponse findById(UUID id, UUID actorAccountId);
    List<TourRequestResponse> findAll(UUID actorAccountId);
    TourRequestResponse accept(UUID id, UUID salesProfileId);
    TourRequestResponse reject(UUID id, String reason, UUID salesProfileId);
    TourRequestResponse cancel(UUID id, UUID actorAccountId);
}

// BookingService.java
public interface BookingService {
    BookingResponse findByTourRequestId(UUID tourRequestId, UUID actorAccountId);
    BookingResponse findById(UUID bookingId, UUID actorAccountId);
    BookingResponse updateProposal(UUID bookingId, UpdateProposalRequest req, UUID salesProfileId);
    BookingResponse confirm(UUID bookingId, UUID schoolRepProfileId);
    BookingResponse requestChanges(UUID bookingId, String reason, UUID schoolRepProfileId);
    BookingResponse cancel(UUID bookingId, UUID actorAccountId);
}

// ContractService.java
public interface ContractService {
    ContractResponse upload(UUID bookingId, UploadContractRequest req, UUID salesProfileId);
    ContractResponse submitForReview(UUID contractId, UUID salesProfileId);
    ContractResponse markAsPendingSignature(UUID contractId, UUID actorAccountId);
    ContractResponse markAsSigned(UUID contractId, UUID actorAccountId);
    ContractResponse findById(UUID contractId, UUID actorAccountId);
}
```

### 8.2. DTO Schemas

```java
// CreateTourRequestRequest.java
public class CreateTourRequestRequest {
    @NotNull UUID packageId;                      // nullable nếu chưa chọn package
    @NotNull @Min(1) @Max(500)
    int expectedStudentCount;
    @NotNull @Future LocalDate desiredDate;        // phải >= now + 7 days (custom validator)
    @Size(max = 2000) String notes;
    @NotEmpty List<TourRequestItemRequest> items; // destinations
}

public class TourRequestItemRequest {
    @NotNull UUID destinationId;
    UUID activityId; // optional
}

// TourRequestResponse.java
public record TourRequestResponse(
    UUID id,
    TourRequestType requestType,
    TourRequestStatus status,
    UUID packageId,
    int expectedStudentCount,
    LocalDate desiredDate,
    String notes,
    String rejectionReason,
    UUID requestedByProfileId,
    UUID reviewedBySalesProfileId,
    Instant reviewedAt,
    List<TourRequestItemResponse> items,
    Instant createdAt,
    Instant updatedAt
) {}

// UpdateProposalRequest.java
public class UpdateProposalRequest {
    UUID proposedPackageId;
    @NotNull @Positive BigDecimal estimatedPrice;
    @NotNull @Positive BigDecimal depositAmount;
    @NotNull LocalDate proposalValidUntil;
    @Size(max = 2000) String proposalNote;
}

// BookingResponse.java
public record BookingResponse(
    UUID id,
    UUID tourRequestId,
    BookingStatus status,
    UUID proposedPackageId,
    BigDecimal estimatedPrice,
    BigDecimal depositAmount,
    LocalDate proposalValidUntil,
    String proposalNote,
    String changeRequestReason,
    UUID confirmedByProfileId,
    Instant confirmedAt,
    Instant createdAt,
    Instant updatedAt
) {}

// UploadContractRequest.java
public class UploadContractRequest {
    @NotBlank String contractNo;
    ContractType contractType = ContractType.SERVICE_AGREEMENT;
    // file upload via MultipartFile — separate @RequestParam
}

// ContractResponse.java
public record ContractResponse(
    UUID id,
    UUID bookingId,
    String contractNo,
    ContractType contractType,
    ContractStatus status,
    String signedFileName,
    String signedFileUrl,
    Instant signedAt,
    Instant createdAt,
    Instant updatedAt
) {}
```

### 8.3. Repository Interfaces

```java
// TourRequestRepository.java
public interface TourRequestRepository extends JpaRepository<TourRequest, UUID> {
    List<TourRequest> findByRequestedByProfile_Id(UUID profileId);
    List<TourRequest> findByReviewedBySalesProfile_Id(UUID salesProfileId);
    List<TourRequest> findByStatus(TourRequestStatus status);
    Optional<TourRequest> findByIdAndRequestedByProfile_Id(UUID id, UUID profileId);
}

// BookingRepository.java
public interface BookingRepository extends JpaRepository<Booking, UUID> {
    Optional<Booking> findByTourRequest_Id(UUID tourRequestId);
    boolean existsByTourRequest_Id(UUID tourRequestId);
}

// ContractRepository.java
public interface ContractRepository extends JpaRepository<Contract, UUID> {
    List<Contract> findByBooking_Id(UUID bookingId);
    boolean existsByBooking_IdAndStatusNot(UUID bookingId, ContractStatus status);
}
```

---

## 9. API Specification

### 9.1. Endpoints Table

| Method    | Path                                          | Permission Required           | Roles                                         |
| --------- | --------------------------------------------- | ----------------------------- | --------------------------------------------- |
| `POST`  | `/api/v1/tour-requests`                     | `TOUR_REQUEST_CREATE`       | `SCHOOL_REPRESENTATIVE`, `SALES_STAFF`    |
| `GET`   | `/api/v1/tour-requests`                     | `TOUR_REQUEST_VIEW_OWN`     | `SCHOOL_REPRESENTATIVE`, `SALES_STAFF`, `ADMIN` |
| `GET`   | `/api/v1/tour-requests/:id`                 | `TOUR_REQUEST_VIEW_OWN`     | Scope by role                                 |
| `PATCH` | `/api/v1/tour-requests/:id/accept`          | `TOUR_REQUEST_REVIEW`       | `SALES_STAFF`, `ADMIN`                    |
| `PATCH` | `/api/v1/tour-requests/:id/reject`          | `TOUR_REQUEST_REVIEW`       | `SALES_STAFF`, `ADMIN`                    |
| `PATCH` | `/api/v1/tour-requests/:id/cancel`          | `TOUR_REQUEST_CREATE`       | `SCHOOL_REPRESENTATIVE`, `SALES_STAFF`    |
| `GET`   | `/api/v1/bookings/:id`                      | `BOOKING_VIEW`              | All với permission                            |
| `PATCH` | `/api/v1/bookings/:id/proposal`             | `BOOKING_MANAGE`            | `SALES_STAFF`                              |
| `PATCH` | `/api/v1/bookings/:id/confirm`              | `BOOKING_CONFIRM`           | `SCHOOL_REPRESENTATIVE`                    |
| `PATCH` | `/api/v1/bookings/:id/request-changes`      | `BOOKING_CONFIRM`           | `SCHOOL_REPRESENTATIVE`                    |
| `PATCH` | `/api/v1/bookings/:id/cancel`               | `BOOKING_MANAGE`            | `SALES_STAFF`, `ADMIN`                    |
| `POST`  | `/api/v1/contracts`                         | `CONTRACT_MANAGE`           | `SALES_STAFF`                              |
| `GET`   | `/api/v1/contracts/:id`                     | `CONTRACT_VIEW`             | All với permission                            |
| `PATCH` | `/api/v1/contracts/:id/review`              | `CONTRACT_MANAGE`           | `SALES_STAFF`, `ADMIN`                    |
| `PATCH` | `/api/v1/contracts/:id/sign`                | `CONTRACT_MANAGE`           | `SALES_STAFF`, `ADMIN`                    |

### 9.2. Request / Response Schemas

#### `POST /api/v1/tour-requests`

**Request Body:**

```json
{
  "packageId": "uuid-tour-package",
  "expectedStudentCount": 120,
  "desiredDate": "2026-09-20",
  "notes": "Cần xe lăn cho 2 học sinh",
  "items": [
    { "destinationId": "uuid-dest-1", "activityId": "uuid-act-1" }
  ]
}
```

**Response — 201 Created:**

```json
{
  "success": true,
  "message": "Tour request created successfully",
  "data": {
    "id": "uuid-tour-request",
    "requestType": "SCHOOL_INITIATED",
    "status": "PENDING",
    "packageId": "uuid-tour-package",
    "expectedStudentCount": 120,
    "desiredDate": "2026-09-20",
    "items": [{ "destinationId": "uuid-dest-1", "activityId": "uuid-act-1" }],
    "createdAt": "2026-06-30T08:00:00Z"
  },
  "timestamp": "2026-06-30T08:00:00Z"
}
```

**Response — 400 Bad Request:**

```json
{
  "code": "VALIDATION_FAILED",
  "message": "Desired date must be at least 7 days from today",
  "status": 400
}
```

#### `PATCH /api/v1/bookings/:id/proposal`

**Request Body:**

```json
{
  "proposedPackageId": "uuid-package",
  "estimatedPrice": 15000000,
  "depositAmount": 3000000,
  "proposalValidUntil": "2026-07-15",
  "proposalNote": "Bao gồm xe và bữa trưa"
}
```

**Response — 200 OK:**

```json
{
  "success": true,
  "message": "Proposal updated successfully",
  "data": {
    "id": "uuid-booking",
    "tourRequestId": "uuid-tour-request",
    "status": "PROPOSAL",
    "estimatedPrice": 15000000,
    "depositAmount": 3000000,
    "proposalValidUntil": "2026-07-15",
    "updatedAt": "2026-06-30T09:00:00Z"
  },
  "timestamp": "2026-06-30T09:00:00Z"
}
```

---

## 10. Bảng mã lỗi (Error Codes)

> Error codes theo format `SCREAMING_SNAKE_CASE` — phù hợp với convention codebase (`AUTH_INVALID_TOKEN`, `INTERNAL_ERROR`, ...). Được add vào `messages.properties` + `messages_vi.properties`.

| Code                            | HTTP Status | Message (EN)                             | Trigger Condition                                      |
| ------------------------------- | ----------- | ---------------------------------------- | ------------------------------------------------------ |
| `TRB_REQUEST_NOT_FOUND`       | 404         | Tour request not found                   | tourRequestId không tồn tại                         |
| `TRB_BOOKING_NOT_FOUND`       | 404         | Booking not found                        | bookingId không tồn tại                             |
| `TRB_CONTRACT_NOT_FOUND`      | 404         | Contract not found                       | contractId không tồn tại                            |
| `TRB_ACCESS_DENIED`           | 403         | Access denied to this resource           | Sai role hoặc không phải owner                      |
| `TRB_INVALID_STATUS`          | 409         | Invalid status transition                | Status transition không hợp lệ theo state machine   |
| `TRB_BOOKING_ALREADY_EXISTS`  | 409         | Booking already exists for this request  | Cố tạo booking khi đã có (DB unique constraint)     |
| `TRB_DESIRED_DATE_TOO_SOON`   | 400         | Desired date must be at least 7 days out | desiredDate < today + 7 days                           |
| `TRB_BOOKING_NOT_CONFIRMED`   | 409         | Booking must be CONFIRMED to upload contract | Upload contract khi Booking chưa CONFIRMED        |
| `TRB_INVALID_FILE_TYPE`       | 400         | Only PDF or DOCX files are accepted      | Upload file không phải PDF/DOCX                      |
| `TRB_CONTRACT_ALREADY_ACTIVE` | 409         | An active contract already exists        | Đã có contract non-CANCELLED cho booking này        |

**Cách throw trong code:**

```java
throw new AppException("TRB_REQUEST_NOT_FOUND",
    "Tour request not found", HttpStatus.NOT_FOUND);

// GlobalExceptionHandler sẽ map 404 → HTTP 404
// Nhưng 403/401/500 → HTTP 200 với status field (convention codebase)
```

**messages.properties additions:**

```properties
TRB_REQUEST_NOT_FOUND=Tour request not found
TRB_BOOKING_NOT_FOUND=Booking not found
TRB_CONTRACT_NOT_FOUND=Contract not found
TRB_ACCESS_DENIED=You do not have access to this resource
TRB_INVALID_STATUS=Invalid status transition
TRB_BOOKING_ALREADY_EXISTS=A booking already exists for this tour request
TRB_DESIRED_DATE_TOO_SOON=Desired date must be at least 7 days from today
TRB_BOOKING_NOT_CONFIRMED=Booking must be confirmed before uploading a contract
TRB_INVALID_FILE_TYPE=Only PDF or DOCX files are accepted
TRB_CONTRACT_ALREADY_ACTIVE=An active contract already exists for this booking
```

---

## 11. Quy trình Triển khai Backend (Step-by-Step)

### 11.1. Prerequisites

> **Schema Management:** Project dùng Hibernate `ddl-auto: update` — **không dùng Flyway**.
> Schema tự động tạo/update dựa trên JPA entity annotations khi app khởi động.
> Các file `db/migration/V*.sql` chỉ là tài liệu tham khảo thiết kế DB, **không được auto-apply**.

- [ ] Entity classes tạo xong → Hibernate tự tạo tables khi app start
- [ ] `AccountPermission` enum cần thêm TRB permissions
- [ ] `SecurityConfig` cần thêm TRB endpoint rules
- [ ] `messages.properties` cần thêm TRB error codes
- [ ] Permissions seed thủ công: chạy script SQL hoặc dùng `CommandLineRunner` / `ApplicationRunner`

### 11.2. Package Structure cần tạo

```
05-development/ventourkid-api/src/main/java/com/ventourkids/
└── features/
    └── booking/                         ← Tạo mới package này
        ├── entity/
        │   ├── TourRequest.java
        │   ├── TourRequestItem.java
        │   ├── TourRequestType.java
        │   ├── TourRequestStatus.java
        │   ├── Booking.java
        │   ├── BookingStatus.java
        │   ├── Contract.java
        │   ├── ContractType.java
        │   ├── ContractStatus.java
        │   └── TrbAuditEvent.java
        ├── dto/
        │   ├── CreateTourRequestRequest.java
        │   ├── TourRequestItemRequest.java
        │   ├── TourRequestResponse.java
        │   ├── TourRequestItemResponse.java
        │   ├── UpdateProposalRequest.java
        │   ├── BookingResponse.java
        │   ├── UploadContractRequest.java
        │   └── ContractResponse.java
        ├── repository/
        │   ├── TourRequestRepository.java
        │   ├── TourRequestItemRepository.java
        │   ├── BookingRepository.java
        │   ├── ContractRepository.java
        │   └── TrbAuditEventRepository.java
        ├── service/
        │   ├── TourRequestService.java         (interface)
        │   ├── TourRequestServiceImpl.java
        │   ├── BookingService.java             (interface)
        │   ├── BookingServiceImpl.java
        │   ├── ContractService.java            (interface)
        │   └── ContractServiceImpl.java
        └── controller/
            ├── TourRequestController.java
            ├── BookingController.java
            └── ContractController.java
```

### 11.3. Implementation Steps

#### Bước 1 — Update `AccountPermission` enum

```java
// Thêm vào com.ventourkids.security.permission.AccountPermission
public enum AccountPermission {
    PROFILE_READ,
    PROFILE_UPDATE,
    DATA_ANONYMIZATION_REQUEST,
    DATA_ANONYMIZATION_APPROVE,
    ACCOUNT_MANAGE,
    // TRB permissions (V14 seeded)
    TOUR_REQUEST_CREATE,
    TOUR_REQUEST_VIEW_OWN,
    TOUR_REQUEST_VIEW_ASSIGNED,
    TOUR_REQUEST_REVIEW,
    BOOKING_VIEW,
    BOOKING_MANAGE,
    BOOKING_CONFIRM,
    CONTRACT_VIEW,
    CONTRACT_MANAGE;

    public String authority() { return name(); }
}
```

#### Bước 2 — Tạo Entity classes

Theo §5.2 — implement tất cả entity với `@PrePersist`, `@PreUpdate`, manual getters/setters. Không dùng `@Data` (follow identity feature pattern).

#### Bước 3 — Tạo Repository interfaces

```java
// Tất cả extend JpaRepository<Entity, UUID>
// Thêm custom query methods dùng method naming hoặc @Query
@Repository
public interface TourRequestRepository extends JpaRepository<TourRequest, UUID> {
    List<TourRequest> findByRequestedByProfile_IdOrderByCreatedAtDesc(UUID profileId);
    List<TourRequest> findByReviewedBySalesProfile_IdOrderByCreatedAtDesc(UUID salesProfileId);
}
```

#### Bước 4 — Implement Services

```java
// TourRequestServiceImpl.java — pattern giống AuthService
@Service
public class TourRequestServiceImpl implements TourRequestService {
    private final TourRequestRepository tourRequestRepository;
    private final BookingRepository bookingRepository;
    // ... constructor injection

    @Override
    @Transactional
    public TourRequestResponse accept(UUID id, UUID salesProfileId) {
        TourRequest request = tourRequestRepository.findById(id)
            .orElseThrow(() -> new AppException(
                "TRB_REQUEST_NOT_FOUND", "Tour request not found", HttpStatus.NOT_FOUND));

        if (request.getStatus() != TourRequestStatus.PENDING) {
            throw new AppException("TRB_INVALID_STATUS",
                "Invalid status transition", HttpStatus.CONFLICT);
        }

        request.setStatus(TourRequestStatus.ACCEPTED);
        request.setReviewedAt(Instant.now());
        tourRequestRepository.save(request);

        // Tạo Booking DRAFT
        Booking booking = new Booking();
        booking.setTourRequest(request);
        booking.setStatus(BookingStatus.DRAFT);
        bookingRepository.save(booking);

        return toResponse(request);
    }
}
```

#### Bước 5 — Implement Controllers

```java
// TourRequestController.java
@Tag(name = "Tour Requests", description = "Tour Request & Booking workflow")
@RestController
@RequestMapping("/api/v1/tour-requests")
public class TourRequestController {
    private final TourRequestService tourRequestService;

    public TourRequestController(TourRequestService tourRequestService) {
        this.tourRequestService = tourRequestService;
    }

    @Operation(summary = "Create a new tour request")
    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public ApiResponse<TourRequestResponse> create(
            @Valid @RequestBody CreateTourRequestRequest req,
            Authentication authentication) {
        UUID actorId = extractAccountId(authentication);
        return ApiResponse.success("Tour request created successfully",
            tourRequestService.create(req, actorId));
    }

    @Operation(summary = "Accept a tour request (Sales Staff)")
    @PatchMapping("/{id}/accept")
    public ApiResponse<TourRequestResponse> accept(
            @PathVariable UUID id,
            Authentication authentication) {
        UUID salesId = extractProfileId(authentication);
        return ApiResponse.success("Tour request accepted",
            tourRequestService.accept(id, salesId));
    }

    // ... reject, cancel, findById, findAll
}
```

#### Bước 6 — Update SecurityConfig

```java
// Thêm vào SecurityConfig.authorizeHttpRequests():
.requestMatchers(HttpMethod.POST, "/api/v1/tour-requests")
    .hasAnyAuthority(AccountPermission.TOUR_REQUEST_CREATE.authority())
.requestMatchers(HttpMethod.GET, "/api/v1/tour-requests", "/api/v1/tour-requests/*")
    .hasAnyAuthority(
        AccountPermission.TOUR_REQUEST_VIEW_OWN.authority(),
        AccountPermission.TOUR_REQUEST_VIEW_ASSIGNED.authority())
.requestMatchers(HttpMethod.PATCH, "/api/v1/tour-requests/*/accept",
                                   "/api/v1/tour-requests/*/reject")
    .hasAuthority(AccountPermission.TOUR_REQUEST_REVIEW.authority())
.requestMatchers(HttpMethod.GET, "/api/v1/bookings/*")
    .hasAuthority(AccountPermission.BOOKING_VIEW.authority())
.requestMatchers(HttpMethod.PATCH, "/api/v1/bookings/*/proposal",
                                   "/api/v1/bookings/*/cancel")
    .hasAuthority(AccountPermission.BOOKING_MANAGE.authority())
.requestMatchers(HttpMethod.PATCH, "/api/v1/bookings/*/confirm",
                                   "/api/v1/bookings/*/request-changes")
    .hasAuthority(AccountPermission.BOOKING_CONFIRM.authority())
.requestMatchers(HttpMethod.POST, "/api/v1/contracts")
    .hasAuthority(AccountPermission.CONTRACT_MANAGE.authority())
.requestMatchers(HttpMethod.GET, "/api/v1/contracts/*")
    .hasAuthority(AccountPermission.CONTRACT_VIEW.authority())
```

#### Bước 7 — Add error codes vào messages.properties

Xem §10 — thêm 10 TRB error keys vào cả 3 file: `messages.properties`, `messages_vi.properties`, `messages_ko.properties`.

### 11.4. Deployment Checklist

- [ ] `AccountPermission` enum đã có TRB permissions
- [ ] Entity classes compile không lỗi
- [ ] Application start — không có `BeanCreationException`
- [ ] `GET /api/v1/tour-requests` trả 403 khi không có JWT
- [ ] `POST /api/v1/tour-requests` tạo được record trong DB
- [ ] `POST /api/v1/tour-requests/:id/accept` tạo được Booking DRAFT
- [ ] Error message trả đúng locale

---

## 12. Rollback & Incident Runbook

### 12.1. Điều kiện kích hoạt Rollback

| Điều kiện                     | Ngưỡng             | Người quyết định |
| ------------------------------- | ------------------- | --------------------- |
| Error rate tăng đột biến    | > 5% trong 5 phút  | On-call Engineer      |
| Booking creation failure rate   | > 10%               | Tech Lead             |
| Booking/TourRequest inconsistency | Bất kỳ case nào | Tech Lead             |

### 12.2. Rollback Procedure

```bash
# Bước 1: Re-deploy phiên bản cũ
kubectl rollout undo deployment/ventourkid-api

# Bước 2: Verify rollback
kubectl rollout status deployment/ventourkid-api
curl -X GET https://[host]/actuator/health

# Bước 3: Smoke test
curl -X GET https://[host]/api/v1/tour-requests \
  -H "Authorization: Bearer [TOKEN]"
```

> **Lưu ý:** Project dùng Hibernate `ddl-auto: update`, không có Flyway. Rollback code là đủ — Hibernate sẽ giữ nguyên schema (không tự downgrade). Nếu có column mới thêm vào, cần xóa thủ công nếu muốn rollback hoàn toàn.

### 12.3. Post-Incident Review

> Bắt buộc PIR trong **48 giờ** sau resolve. Template: Timeline → Root Cause → Impact → Remediation → Prevention.

---

## 13. Kịch bản Kiểm thử Chi tiết

> **Policy:** Mọi test dùng dữ liệu `SYNTHETIC`. Không dùng PII thật.

### 13.1. Unit Tests (JUnit 5 + Mockito)

#### TC-UNIT-001 — TourRequestServiceImpl.accept() với request REJECTED

```gherkin
Scenario: Không thể accept TourRequest đã REJECTED
  Given TourRequest "req-001" status = REJECTED
  When TourRequestServiceImpl.accept("req-001", salesProfileId) được gọi
  Then AppException được throw với code "TRB_INVALID_STATUS"
  And HTTP status 409
  And Booking KHÔNG được tạo
```

#### TC-UNIT-002 — BookingServiceImpl.updateProposal() cập nhật status → PROPOSAL

```gherkin
Scenario: Sales Staff fill proposal → Booking.status = PROPOSAL
  Given Booking "booking-001" status = DRAFT
  When BookingServiceImpl.updateProposal("booking-001", {estimatedPrice: 15000000, ...}, salesId)
  Then booking.status = PROPOSAL
  And booking.estimatedPrice = 15000000
  And booking.updatedAt được cập nhật
```

#### TC-UNIT-003 — ContractServiceImpl.upload() khi Booking chưa CONFIRMED

```gherkin
Scenario: Upload contract khi Booking status = PROPOSAL
  Given Booking "booking-002" status = PROPOSAL (chưa CONFIRMED)
  When ContractServiceImpl.upload("booking-002", req, salesId)
  Then AppException với code "TRB_BOOKING_NOT_CONFIRMED"
  And HTTP status 409
```

### 13.2. Integration Tests (Spring Boot Test + Testcontainers)

#### TC-INT-001 — Full flow: create → accept → propose → confirm

```gherkin
Scenario: Full happy path TRB flow
  Given DB có SchoolRepresentativeProfile "school-rep-001"
  And SalesStaffProfile "sales-001"
  When POST /api/v1/tour-requests bởi school-rep-001 → 201
  And PATCH /:id/accept bởi sales-001 → 200
  And PATCH /bookings/:id/proposal bởi sales-001 → 200
  And PATCH /bookings/:id/confirm bởi school-rep-001 → 200
  Then tour_requests.status = ACCEPTED
  And bookings.status = CONFIRMED
  And bookings.confirmed_by_profile_id = school-rep-001.profile_id
```

#### TC-INT-002 — Changes requested loop

```gherkin
Scenario: School request changes → Sales cập nhật lại
  Given Booking "booking-003" status = PROPOSAL
  When PATCH /bookings/booking-003/request-changes bởi school-rep
  Then booking.status = CHANGES_REQUESTED
  When PATCH /bookings/booking-003/proposal bởi sales-staff (update)
  Then booking.status = PROPOSAL (lại)
```

### 13.3. Security Tests

#### TC-SEC-001 — SCHOOL_REPRESENTATIVE không thể accept tour request

```gherkin
Scenario: School Rep cố gắng accept request
  Given School Rep đã đăng nhập (permission: TOUR_REQUEST_VIEW_OWN)
  When PATCH /api/v1/tour-requests/:id/accept
  Then HTTP 200 body {code: "ACCESS_DENIED", status: 403}
```

#### TC-SEC-002 — Sales Staff không thể xem request của người khác

```gherkin
Scenario: sales-002 cố xem request được assign cho sales-001
  Given TourRequest assigned cho sales-001
  When GET /api/v1/tour-requests/:id bởi sales-002
  Then HTTP 200 body {code: "TRB_ACCESS_DENIED", status: 403}
```

---

## 14. Phương pháp Xác minh

### 14.1. Database Inspection

```sql
-- Verify tour request được tạo đúng
SELECT id, request_type, status, expected_student_count, desired_date, created_at
FROM tour_requests
WHERE id = '[uuid]';

-- Verify booking được tạo khi TourRequest accepted
SELECT b.id, b.status, b.estimated_price, b.deposit_amount
FROM bookings b
JOIN tour_requests tr ON tr.id = b.tour_request_id
WHERE tr.id = '[uuid]';

-- Verify chỉ 1 booking per tour request (BR-TRB-002 — DB UNIQUE constraint)
SELECT tour_request_id, COUNT(*) as cnt
FROM bookings
GROUP BY tour_request_id
HAVING COUNT(*) > 1;
-- Expected: 0 rows

-- Verify contract unique per booking (active only)
SELECT booking_id, COUNT(*) as active_contracts
FROM contracts
WHERE status <> 'CANCELLED'
GROUP BY booking_id
HAVING COUNT(*) > 1;
-- Expected: 0 rows (unique index idx_contracts_booking_active đảm bảo)
```

### 14.2. Log Verification

```bash
# Verify Spring Boot application logs
docker logs ventourkid-api --tail 100 | grep "TRB"

# Verify audit events
SELECT actor_account_id, target_entity_type, target_entity_id, action, created_at
FROM trb_audit_events
WHERE target_entity_type = 'TOUR_REQUEST'
ORDER BY created_at DESC
LIMIT 10;
```

### 14.3. Actuator Health Check

```bash
# Spring Boot Actuator health endpoint
curl -X GET https://[host]/actuator/health
# Expected: {"status":"UP"}
```

---

## 15. Mẫu thử thực tế (API Verification Samples)

### 15.1. Happy Path

```bash
# [1] Tạo tour request (School Rep)
curl -X POST https://[host]/api/v1/tour-requests \
  -H "Authorization: Bearer [JWT_SCHOOL_REP]" \
  -H "Content-Type: application/json" \
  -d '{
    "packageId": "uuid-published-package",
    "expectedStudentCount": 100,
    "desiredDate": "2026-09-20",
    "notes": "Cần xe lăn cho 2 học sinh",
    "items": [{"destinationId": "uuid-dest-1"}]
  }'
# Expected: 201 {"success":true,"data":{"id":"...","status":"PENDING",...}}

# [2] Accept (Sales Staff)
curl -X PATCH https://[host]/api/v1/tour-requests/[id]/accept \
  -H "Authorization: Bearer [JWT_SALES_STAFF]"
# Expected: 200 {"success":true,"data":{"status":"ACCEPTED",...}}

# [3] Update proposal (Sales Staff)
curl -X PATCH https://[host]/api/v1/bookings/[bookingId]/proposal \
  -H "Authorization: Bearer [JWT_SALES_STAFF]" \
  -H "Content-Type: application/json" \
  -d '{
    "estimatedPrice": 15000000,
    "depositAmount": 3000000,
    "proposalValidUntil": "2026-07-20",
    "proposalNote": "Bao gồm xe bus và bữa trưa"
  }'
# Expected: 200 {"success":true,"data":{"status":"PROPOSAL",...}}

# [4] Confirm (School Rep)
curl -X PATCH https://[host]/api/v1/bookings/[bookingId]/confirm \
  -H "Authorization: Bearer [JWT_SCHOOL_REP]"
# Expected: 200 {"success":true,"data":{"status":"CONFIRMED",...}}
```

### 15.2. Error Paths

```bash
# Desired date quá gần → 400
curl -X POST https://[host]/api/v1/tour-requests \
  -H "Authorization: Bearer [JWT]" \
  -d '{ ..., "desiredDate": "2026-07-01" }'
# Expected: 400 {"code":"TRB_DESIRED_DATE_TOO_SOON","message":"..."}

# Upload contract khi booking chưa CONFIRMED → 409
curl -X POST https://[host]/api/v1/contracts \
  -H "Authorization: Bearer [JWT_SALES]" \
  -d '{"bookingId": "uuid-booking-PROPOSAL"}'
# Expected: 200 {"code":"TRB_BOOKING_NOT_CONFIRMED","status":409}
```

---

## 16. Bảng tổng hợp phân quyền (Authorization Matrix)

> Permissions seeded qua `V14__seed_trb_role_permissions.sql`. Role codes: `SCHOOL_REPRESENTATIVE`, `SALES_STAFF`, `TOUR_MANAGER`, `ADMIN`.

| Endpoint                                 | Permission Required          | `SCHOOL_REP` | `SALES_STAFF`    | `TOUR_MANAGER` | `ADMIN` |
| ---------------------------------------- | ---------------------------- | ------------- | ------------------ | ---------------- | --------- |
| `POST /tour-requests`                  | `TOUR_REQUEST_CREATE`      | ✅            | ✅                 | ❌               | ✅        |
| `GET /tour-requests`                   | `TOUR_REQUEST_VIEW_OWN`    | ✅ Own only   | ✅ Assigned        | ❌               | ✅ All    |
| `GET /tour-requests/:id`               | `TOUR_REQUEST_VIEW_OWN`    | ✅ Own        | ✅ Assigned        | ❌               | ✅        |
| `PATCH /tour-requests/:id/accept`      | `TOUR_REQUEST_REVIEW`      | ❌            | ✅                 | ❌               | ✅        |
| `PATCH /tour-requests/:id/reject`      | `TOUR_REQUEST_REVIEW`      | ❌            | ✅                 | ❌               | ✅        |
| `PATCH /tour-requests/:id/cancel`      | `TOUR_REQUEST_CREATE`      | ✅ Own        | ✅                 | ❌               | ✅        |
| `GET /bookings/:id`                    | `BOOKING_VIEW`             | ✅            | ✅                 | ✅               | ✅        |
| `PATCH /bookings/:id/proposal`         | `BOOKING_MANAGE`           | ❌            | ✅ Assigned        | ❌               | ✅        |
| `PATCH /bookings/:id/confirm`          | `BOOKING_CONFIRM`          | ✅ Own        | ❌                 | ❌               | ✅        |
| `PATCH /bookings/:id/request-changes`  | `BOOKING_CONFIRM`          | ✅ Own        | ❌                 | ❌               | ✅        |
| `PATCH /bookings/:id/cancel`           | `BOOKING_MANAGE`           | ❌            | ✅                 | ❌               | ✅        |
| `POST /contracts`                      | `CONTRACT_MANAGE`          | ❌            | ✅ Assigned        | ❌               | ✅        |
| `GET /contracts/:id`                   | `CONTRACT_VIEW`            | ✅            | ✅                 | ✅               | ✅        |
| `PATCH /contracts/:id/review`          | `CONTRACT_MANAGE`          | ❌            | ✅                 | ❌               | ✅        |
| `PATCH /contracts/:id/sign`            | `CONTRACT_MANAGE`          | ❌            | ✅                 | ❌               | ✅        |

**Chú thích:** ✅ = Có permission | ❌ = 403 (HTTP 200 body status=403 theo convention) | `Own` = Resource của chính mình | `Assigned` = Được assign

---

## 17. AI Prompt Constraints (CASE 2.0)

### 17.1 Constraint Summary Table

| #  | Constraint                                                                                              | Source         | Last Verified  |
| -- | ------------------------------------------------------------------------------------------------------- | -------------- | -------------- |
| C1 | `TourRequest.status` chỉ chuyển theo State Machine §6.5 — validate trong Service trước khi update | ADR-TRB-001    | `2026-06-30` |
| C2 | `Booking` chỉ được tạo khi `TourRequest.status = PENDING → ACCEPTED` (trong `@Transactional`) | ADR-TRB-002    | `2026-06-30` |
| C3 | Contract chỉ được tạo khi `Booking.status = CONFIRMED`                                             | ADR-TRB-003    | `2026-06-30` |
| C4 | Sales Staff chỉ accept/reject/manage booking của mình (`reviewed_by_sales_profile_id = actor`)  | BR-TRB-004     | `2026-06-30` |
| C5 | School Rep chỉ thao tác trên request/booking do chính mình tạo (`requested_by_profile_id`)     | BR-TRB-004     | `2026-06-30` |
| C6 | Error codes phải follow format `TRB_*` (SCREAMING_SNAKE_CASE) — dùng `AppException(code, msg, status)` | §10 Error Codes | `2026-06-30` |
| C7 | Response wrap trong `ApiResponse<T>` — không return entity trực tiếp                               | §8 DTOs        | `2026-06-30` |
| C8 | Entities dùng constructor injection + manual getters/setters — không dùng `@Data`               | Identity pattern | `2026-06-30` |

### 17.2 Constraint Injection Block

```
[CONSTRAINT BLOCK — Module: Tour Request & Booking (TRB)]
Theo KTBMS-BOOKING-IMP-001 v1.1:

1. [C1] TourRequest.status → State Machine: PENDING→ACCEPTED|REJECTED|CANCELLED only
2. [C2] Booking tạo trong @Transactional cùng accept(). Không tạo Booking riêng lẻ.
3. [C3] ContractService.upload() phải validate Booking.status == CONFIRMED trước
4. [C4] Sales ownership check: reviewed_by_sales_profile_id == actorSalesProfileId
5. [C5] School ownership check: requested_by_profile_id == actorSchoolRepProfileId
6. [C6] throw new AppException("TRB_*", message, HttpStatus.*)
7. [C7] return ApiResponse.success("message", dto) — không return entity
8. [C8] Constructor injection, no Lombok @Data, @PrePersist/@PreUpdate for timestamps

[TECH CONTEXT]
- Backend: Spring Boot 3.5.15, Java 17, Spring Data JPA, Flyway
- Package: com.ventourkids.features.booking.{entity,dto,repository,service,controller}
- DB schema: V13__tour_request_and_booking.sql (tables: tour_requests, bookings, contracts, trb_audit_events)
- Auth: Spring Security JWT + permission-based (AccountPermission enum)
- Error handling: GlobalExceptionHandler + AppException(code, message, HttpStatus)
```

### 17.3 Anti-Pattern Detection

| AP-ID     | Anti-Pattern              | Dấu hiệu                                    | Hành động              |
| --------- | ------------------------- | --------------------------------------------- | ----------------------- |
| AP-AI-001 | Wrong status check        | Code check status trực tiếp bằng String     | Reject — dùng enum     |
| AP-AI-002 | Missing ownership check   | Service không check actor ownership         | Reject — inject C4/C5  |
| AP-AI-003 | Direct entity return      | Controller return entity không wrap DTO     | Reject — inject C7     |
| AP-AI-004 | Lombok @Data on entity   | Entity có @Data thay vì manual getters     | Reject — inject C8     |
| AP-AI-005 | Wrong error code format   | Error code dùng "BOOK-001" style (hyphen)  | Reject — inject C6     |

---

## 18. Frontend Specification (Web React)

> ⭐ **Section bổ sung cho Booking module** — Template EDS gốc chưa có phần Frontend. Section này mô tả UI specification cho Web React (Vite + MUI v5).

### 18.1. Tổng quan Platform

| Platform             | Framework         | Actors                                                  | Ghi chú                                  |
| -------------------- | ----------------- | ------------------------------------------------------- | ----------------------------------------- |
| **Web (React/Vite)** | React 18 + MUI v5 | School Representative, Sales Staff, Tour Manager, Admin | TRB workflow chủ yếu qua Web            |
| **Mobile (Flutter)** | Flutter           | Không áp dụng cho TRB workflow                       | Mobile không dùng cho booking/tour request |

### 18.2. Screen Inventory

| Screen ID   | Tên màn hình                  | Actor                     | Route                                       | Mô tả                                               |
| ----------- | ------------------------------ | ------------------------- | ------------------------------------------- | ----------------------------------------------------- |
| `W-TRB-01` | Tour Package List (Public)     | Guest, School Rep         | `/tours`                                  | Xem danh sách gói tour                              |
| `W-TRB-02` | Tour Package Detail (Public)   | Guest, School Rep         | `/tours/:id`                              | Chi tiết gói tour + nút "Đặt tour"                |
| `W-TRB-03` | Tour Request Form              | School Rep, Sales Staff   | `/tour-requests/new`                      | Form tạo tour request                                |
| `W-TRB-04` | My Tour Requests (School Rep)  | School Rep                | `/school/tour-requests`                   | Danh sách requests của trường                     |
| `W-TRB-05` | Tour Request Detail (School)   | School Rep                | `/school/tour-requests/:id`               | Chi tiết request, xem proposal, confirm/reject        |
| `W-TRB-06` | Assigned Requests (Sales)      | Sales Staff               | `/sales/tour-requests`                    | Danh sách request được assign                      |
| `W-TRB-07` | Tour Request Detail (Sales)    | Sales Staff               | `/sales/tour-requests/:id`                | Chi tiết request, accept/reject, update proposal      |
| `W-TRB-08` | Update Proposal Form           | Sales Staff               | `/sales/bookings/:id/proposal`            | Form cập nhật proposal/quotation                     |
| `W-TRB-09` | Upload Contract                | Sales Staff               | `/sales/bookings/:id/contract`            | Upload contract file                                  |
| `W-TRB-10` | Sales Dashboard                | Sales Staff, Tour Manager | `/sales/dashboard`                        | Dashboard hiệu suất                                 |
| `W-TRB-11` | Contract List (Admin/Manager)  | Tour Manager, Admin       | `/admin/contracts`                        | Danh sách contract để review                         |

### 18.3. Screen Flow Diagram

```
[Public]                    [School Rep Portal]              [Sales Staff Portal]
W-TRB-01 (Tour List)
  │
  ▼
W-TRB-02 (Tour Detail)
  │ click "Đặt tour"
  ▼
W-TRB-03 (Request Form) ── POST /tour-requests ──────────► W-TRB-06 (Assigned List)
  │ submit OK                                                    │ select request
  ▼                                                              ▼
W-TRB-04 (My Requests) ◄──── GET /tour-requests ─────────── W-TRB-07 (Request Detail)
  │ select request                                               │ accept → Booking DRAFT
  ▼                                                              │ PATCH /tour-requests/:id/accept
W-TRB-05 (Detail — School)                                      ▼
  │ xem Booking proposal                              W-TRB-08 (Proposal Form)
  │ confirm / request-changes                          │ PATCH /bookings/:id/proposal
  │                                                    │ → Booking.status = PROPOSAL
  │◄── GET /bookings/:id ──────────────────────────── │
  │ confirm proposal                                   │
  │ PATCH /bookings/:id/confirm                        │ (sau khi confirm)
  │ → Booking.status = CONFIRMED                       ▼
  │                                          W-TRB-09 (Upload Contract)
  │                                          POST /contracts
  │                                                    │
  │                                                    ▼
  │                                          W-TRB-11 (Contract List) ← Tour Manager
  └── (xem contract sau khi uploaded)
```

### 18.4. Screen Layouts

#### W-TRB-03 — Tour Request Form

**Route:** `/tour-requests/new?packageId=[uuid]`
**Auth:** `SCHOOL_REPRESENTATIVE` | `SALES_STAFF`

```
┌─────────────────────────────────────────────────┐
│  Tạo yêu cầu đặt tour                          │
│  ─────────────────────────────────────          │
│  Gói tour đã chọn: [PackageCard — readonly]     │
│                                                  │
│  THÔNG TIN CHUYẾN ĐI                            │
│  ┌───────────────────┐  ┌──────────────────┐    │
│  │ Ngày dự kiến *    │  │ Số học sinh *    │    │
│  │ DatePicker        │  │ 1–500            │    │
│  └───────────────────┘  └──────────────────┘    │
│                                                  │
│  ĐIỂM ĐẾN (có thể thêm nhiều)                  │
│  ┌─────────────────────────────────┐            │
│  │ [Chọn điểm đến] + [Hoạt động]  │ [+ Thêm]  │
│  └─────────────────────────────────┘            │
│                                                  │
│  Ghi chú (không bắt buộc)                       │
│  ┌─────────────────────────────────┐            │
│  │ Textarea — max 2000 chars       │            │
│  └─────────────────────────────────┘            │
│                                                  │
│  [Hủy]                 [Gửi yêu cầu đặt tour]  │
└─────────────────────────────────────────────────┘
```

**Client-side validation:**
- `desiredDate`: required, phải >= today + 7 days
- `expectedStudentCount`: required, 1–500
- `items`: tối thiểu 1 destination

#### W-TRB-05 — Tour Request Detail (School Rep)

```
┌──────────────────────────────────────────────────────┐
│  Yêu cầu #uuid-short            [TourRequestStatus]  │
│  ─────────────────────────────────────────────────   │
│  Gói tour: [Package Name] | Ngày dự kiến: 20/09/2026 │
│  Số học sinh: 120                                     │
│                                                       │
│  ═══ PROPOSAL (Booking.status = PROPOSAL) ═══════    │
│  ┌─────────────────────────────────────────────────┐ │
│  │ Giá dự kiến: 15,000,000 VND                     │ │
│  │ Đặt cọc: 3,000,000 VND                          │ │
│  │ Hiệu lực đến: 20/07/2026                        │ │
│  │ Ghi chú: Bao gồm xe bus và bữa trưa             │ │
│  └─────────────────────────────────────────────────┘ │
│                                                       │
│  [Yêu cầu chỉnh sửa]        [Xác nhận Proposal]     │
│        ↑ chỉ hiện khi Booking.status = PROPOSAL      │
└──────────────────────────────────────────────────────┘
```

#### W-TRB-08 — Update Proposal Form (Sales Staff)

```
┌─────────────────────────────────────────────────┐
│  Cập nhật Proposal                              │
│  ─────────────────────────────────────          │
│  ┌─────────────────┐  ┌─────────────────┐      │
│  │ Giá dự kiến *   │  │ Tiền cọc *      │      │
│  │ VND format      │  │ VND format      │      │
│  └─────────────────┘  └─────────────────┘      │
│  ┌─────────────────┐                           │
│  │ Hiệu lực đến *  │  DatePicker               │
│  └─────────────────┘                           │
│  ┌─────────────────────────────────────┐       │
│  │ Ghi chú proposal (Textarea)         │       │
│  └─────────────────────────────────────┘       │
│                                                  │
│  [Hủy]            [Gửi Proposal cho Trường]     │
└─────────────────────────────────────────────────┘
```

### 18.5. Status Badge Components

```typescript
// TourRequestStatusBadge.tsx
type TourRequestStatus = 'PENDING' | 'ACCEPTED' | 'REJECTED' | 'CANCELLED';

const TOUR_REQUEST_STATUS_CONFIG: Record<TourRequestStatus, { label: string; color: ChipProps['color'] }> = {
  PENDING:   { label: 'Chờ xử lý',   color: 'default'  },
  ACCEPTED:  { label: 'Đã nhận',     color: 'info'     },
  REJECTED:  { label: 'Đã từ chối', color: 'error'    },
  CANCELLED: { label: 'Đã hủy',      color: 'default'  },
};

export const TourRequestStatusBadge = ({ status }: { status: TourRequestStatus }) => {
  const { label, color } = TOUR_REQUEST_STATUS_CONFIG[status];
  return <Chip label={label} color={color} size="small" />;
};

// BookingStatusBadge.tsx
type BookingStatus = 'DRAFT' | 'PROPOSAL' | 'CHANGES_REQUESTED' | 'CONFIRMED' | 'CANCELLED';

const BOOKING_STATUS_CONFIG: Record<BookingStatus, { label: string; color: ChipProps['color'] }> = {
  DRAFT:             { label: 'Nháp',              color: 'default' },
  PROPOSAL:          { label: 'Đã gửi báo giá',  color: 'primary' },
  CHANGES_REQUESTED: { label: 'Yêu cầu chỉnh sửa',color: 'warning' },
  CONFIRMED:         { label: 'Đã xác nhận',      color: 'success' },
  CANCELLED:         { label: 'Đã hủy',            color: 'error'   },
};
```

### 18.6. API Binding Map (React Query)

| Hook                                    | API Endpoint                                     | Stale Time | Cache Key                               |
| --------------------------------------- | ------------------------------------------------ | ---------- | --------------------------------------- |
| `useTourRequests()`                   | `GET /api/v1/tour-requests`                    | 30s        | `['tour-requests']`                   |
| `useTourRequest(id)`                  | `GET /api/v1/tour-requests/:id`                | 15s        | `['tour-request', id]`                |
| `useCreateTourRequest()`              | `POST /api/v1/tour-requests`                   | —         | invalidates `['tour-requests']`         |
| `useAcceptTourRequest(id)`            | `PATCH /api/v1/tour-requests/:id/accept`       | —         | invalidates `['tour-request', id]`      |
| `useRejectTourRequest(id)`            | `PATCH /api/v1/tour-requests/:id/reject`       | —         | invalidates `['tour-request', id]`      |
| `useBooking(id)`                      | `GET /api/v1/bookings/:id`                     | 15s        | `['booking', id]`                      |
| `useUpdateProposal(bookingId)`        | `PATCH /api/v1/bookings/:id/proposal`          | —         | invalidates `['booking', bookingId]`    |
| `useConfirmProposal(bookingId)`       | `PATCH /api/v1/bookings/:id/confirm`           | —         | invalidates `['booking']`, `['tour-request']` |
| `useRequestChanges(bookingId)`        | `PATCH /api/v1/bookings/:id/request-changes`   | —         | invalidates `['booking', bookingId]`    |
| `useUploadContract(bookingId)`        | `POST /api/v1/contracts`                       | —         | invalidates `['booking']`               |

### 18.7. Frontend Implementation Steps

#### Chặng FE-1 — Setup Routes & Auth Guard

```typescript
// Booking routes (thêm vào React Router)
{
  path: '/tour-requests/new',
  element: <ProtectedRoute roles={['SCHOOL_REPRESENTATIVE', 'SALES_STAFF']}>
             <TourRequestFormPage />
           </ProtectedRoute>
},
{
  path: '/school/tour-requests',
  element: <ProtectedRoute roles={['SCHOOL_REPRESENTATIVE']}>
             <MyTourRequestsPage />
           </ProtectedRoute>
},
{
  path: '/school/tour-requests/:id',
  element: <ProtectedRoute roles={['SCHOOL_REPRESENTATIVE']}>
             <TourRequestDetailSchoolPage />
           </ProtectedRoute>
},
{
  path: '/sales/tour-requests',
  element: <ProtectedRoute roles={['SALES_STAFF']}>
             <AssignedRequestsPage />
           </ProtectedRoute>
},
{
  path: '/sales/tour-requests/:id',
  element: <ProtectedRoute roles={['SALES_STAFF']}>
             <TourRequestDetailSalesPage />
           </ProtectedRoute>
},
{
  path: '/sales/bookings/:id/proposal',
  element: <ProtectedRoute roles={['SALES_STAFF']}>
             <UpdateProposalPage />
           </ProtectedRoute>
},
{
  path: '/sales/bookings/:id/contract',
  element: <ProtectedRoute roles={['SALES_STAFF']}>
             <UploadContractPage />
           </ProtectedRoute>
}
```

#### Chặng FE-2 — Tạo file structure

```bash
mkdir -p src/features/tour-request/{hooks,components,pages,types}
mkdir -p src/features/booking/{hooks,components,pages,types}
mkdir -p src/features/contract/{hooks,components,pages,types}
```

#### Chặng FE-3 — Pages & Components (theo thứ tự)

1. `TourRequestFormPage` (W-TRB-03)
2. `MyTourRequestsPage` (W-TRB-04)
3. `TourRequestDetailSchoolPage` (W-TRB-05) — confirm/request-changes
4. `AssignedRequestsPage` (W-TRB-06)
5. `TourRequestDetailSalesPage` (W-TRB-07) — accept/reject
6. `UpdateProposalPage` (W-TRB-08)
7. `UploadContractPage` (W-TRB-09)

#### Chặng FE-4 — Checklist

- [ ] Routes bảo vệ đúng role (`ProtectedRoute`)
- [ ] `desiredDate` validation >= today + 7 days (client-side)
- [ ] `TourRequestStatusBadge` + `BookingStatusBadge` đúng màu
- [ ] Nút "Xác nhận Proposal" chỉ hiện khi `Booking.status = PROPOSAL`
- [ ] Nút "Accept/Reject" chỉ hiện với Sales Staff trên request PENDING
- [ ] File upload validate: PDF/DOCX only, max 10MB
- [ ] Loading state (`CircularProgress`) khi fetching
- [ ] Error message từ `response.data.message`

### 18.8. Frontend Test Scenarios

#### TC-FE-001 — Form validation: desiredDate quá gần

```gherkin
Scenario: User nhập ngày < 7 ngày từ hôm nay
  Given W-TRB-03 đang mở
  When User nhập desiredDate = today + 3 days
  And User click "Gửi yêu cầu"
  Then Error: "Ngày dự kiến phải ít nhất 7 ngày từ hôm nay"
  And POST /tour-requests KHÔNG được gọi
```

#### TC-FE-002 — School Rep không thấy nút "Accept/Reject"

```gherkin
Scenario: School Rep mở W-TRB-05
  Given Role = SCHOOL_REPRESENTATIVE
  Then Nút "Accept" và "Reject" KHÔNG hiển thị
  And Nút "Xác nhận Proposal" CHỈ hiện khi Booking.status = PROPOSAL
```

#### TC-FE-003 — Upload contract file sai định dạng

```gherkin
Scenario: Upload file .exe trên W-TRB-09
  Given Role = SALES_STAFF
  When User chọn file .exe
  Then Error: "Chỉ chấp nhận file PDF hoặc DOCX"
  And Nút Upload bị disabled
```

---

## PHỤ LỤC

### A. Glossary

| Thuật ngữ         | Định nghĩa                                                                    |
| ----------------- | ----------------------------------------------------------------------------- |
| TourRequest       | Entity trung tâm — yêu cầu đặt tour từ School Rep hoặc Sales Staff        |
| Booking           | Entity proposal/booking — được tạo khi Sales Staff accept TourRequest       |
| Contract          | Hợp đồng — chỉ tạo được khi Booking.status = CONFIRMED                    |
| SCHOOL_INITIATED  | TourRequest do School Rep tự tạo                                             |
| SALES_DRAFT       | TourRequest do Sales Staff tạo thay mặt school                               |
| trb_audit_events  | Bảng audit log cho toàn bộ TRB module                                       |
| TRB               | Tour Request & Booking — internal prefix cho module này                      |

### B. Tài liệu tham chiếu

| Document                 | Path                                                                               |
| ------------------------ | ---------------------------------------------------------------------------------- |
| SRS — Booking Use Cases | `02-Requirement/Report3_Software_Requirement_Specification.docx.md`              |
| Booking Swimlane Diagram | `02-Requirement/erd_v0-swimlane_booking.drawio.html`                             |
| DB Schema Reference V13  | `05-development/ventourkid-api/src/main/resources/db/migration/V13__tour_request_and_booking.sql` (reference only — Hibernate ddl-auto quản lý) |
| Permission Reference V14 | `05-development/ventourkid-api/src/main/resources/db/migration/V14__seed_trb_role_permissions.sql` (reference only — seed thủ công) |
| Identity Feature Pattern | `05-development/ventourkid-api/src/main/java/com/ventourkids/features/identity/` |
| EDS Template             | `00-Policy/PHASE-3_EDS.md`                                                       |
| TDD Spec — Booking      | `04-implement/KTBMS-BOOKING-TDD-001_Booking_Workflow_Test_Plan.md`               |

---

*EDS v2.0 — Tour Request & Booking (TRB) Module — KTBMS-BOOKING-IMP-001 v1.1*
*Cập nhật 2026-06-30: Align với codebase thực tế Spring Boot 3 + JPA, schema V13.*
