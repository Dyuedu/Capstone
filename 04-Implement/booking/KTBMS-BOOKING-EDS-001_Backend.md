# KTBMS-BOOKING-EDS-001 — Backend Specification

| Field                 | Value                                                                                                                                                                |
| --------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Document ID** | `KTBMS-BOOKING-EDS-001`                                                                                                                                            |
| **Parent**      | `KTBMS-BOOKING-EDS-000_Overview.md`                                                                                                                                |
| **Version**     | `2.0`                                                                                                                                                              |
| **Date**        | `2026-07-29`                                                                                                                                                       |
| **Status**      | Approved — reconciled to code                                                                                                                                       |
| **Applies to**  | `05-Development/ventourkid-api`                                                                                                                                    |
| **Package**     | `com.ventourkids.features.booking` (`controller/dto/entity/repository/service` — đã implement đầy đủ) |

> Tài liệu này hiện thực hoá ADR-02 (data model), ADR-03 (state machine), **ADR-ALT-02 (vòng đời hợp đồng duyệt-trước-ký)**, ADR-ALT-03 (template/clause diff). Xem `KTBMS-BOOKING-EDS-000_Overview.md` cho Error Codes, Authorization Matrix dùng chung.

> ## ⚠ HIỆN TRẠNG CODE (2026-07-29) — các mục §5.1/§6/§8/§9 dưới đây đã được sửa theo code. Điểm khác chính so với thiết kế 2026-07-02:
> - **Enum `BookingStatus`** bỏ `CONTRACT_UPLOADED`/`CONTRACT_APPROVED`, thêm `ONGOING` (9 giá trị — §5.1/§6.1).
> - **Enum `ContractStatus`** = `DRAFT/PENDING_REVIEW/APPROVED_FOR_SIGNING/SIGNED/REJECTED` (+`SUBMITTED`/`APPROVED` @Deprecated). Vòng đời **duyệt nội dung TRƯỚC khi ký** (ADR-ALT-02).
> - **Contract** thêm `contractTemplate`, `templateVersion`, `clauses` (jsonb `ContractClauseSnapshot`), `variables` (jsonb) — template + clause snapshot để render/diff (ADR-ALT-03).
> - **Booking confirm** do Sales qua `PATCH /contracts/:id/finalize` (state machine rule `ACCEPTED --TOUR_CONFIRMED--> CONFIRMED` role SALES_STAFF). KHÔNG có `/bookings/:id/confirm`.
> - **Lịch sử** ghi `AuditLog` (`domain=BOOKING, action=STATUS_CHANGE`); `BookingStatusHistory` entity là legacy (không được ghi).
> - **`ddl-auto: none`** — SQL tay; **phân quyền permission-based** (`hasAuthority('BOOKING_MANAGE'/'CONTRACT_MANAGE'/'CONTRACT_APPROVE')`).
> - **Đồng bộ Operation Plan:** `CONFIRMED --TOUR_STARTED(SYSTEM)--> ONGOING --TOUR_COMPLETED(SYSTEM)--> COMPLETED`.

> ### 💡 ĐỀ XUẤT (2026-07-31) — Xem lại `ONGOING`/`COMPLETED` trên Booking
>
> **Vấn đề:** `ONGOING`/`COMPLETED` trên Booking chỉ là **bản sao một chiều (mirror)** từ Operation Plan (quan hệ 1:1), do SYSTEM đẩy. Nhưng **mirror này KHÔNG đầy đủ**: state machine chỉ đồng bộ START→ONGOING và COMPLETE→COMPLETED; **Op Plan CANCEL (huỷ ở prep) KHÔNG đồng bộ** — và Booking không có transition CANCEL từ `CONFIRMED`. Hệ quả: **booking đã CONFIRMED mà op plan bị huỷ ở prep sẽ đứng nguyên CONFIRMED (stale)** → phản ánh sai thực trạng, và có thể ảnh hưởng **kích hoạt retention/báo cáo**.
>
> **Không có ràng buộc pháp lý** buộc trạng thái vận hành phải nằm trên Booking — trách nhiệm giải trình & kích hoạt retention đã do **AuditLog + vòng đời Op Plan** (nguồn thật) đảm nhận.
>
> **Đề xuất (2 lựa chọn):**
> 1. **(Khuyến nghị) Booking terminal ở `CONFIRMED`** (+`CANCELLED`): bỏ `ONGOING`/`COMPLETED` khỏi Booking; mọi trạng thái runtime (IN_PROGRESS/COMPLETED/huỷ-ở-prep) chỉ sống trên Op Plan; ai cần đọc Op Plan (1:1). Ranh giới sạch, 1 nguồn sự thật.
> 2. **Giữ mirror nhưng ĐẦY ĐỦ & một chiều rõ ràng:** đồng bộ cả Op Plan CANCEL → Booking (thêm trạng thái phản ánh huỷ-ở-prep), ghi rõ Booking status là *projection read-only* của Op Plan.
>
> *Xem luồng lý tưởng `02-Requirement/businessflow/BF-01, BF-03` (đã áp Lựa chọn 1).*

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
@startuml Booking_ClassDiagram
skinparam classAttributeIconSize 0
skinparam classFontStyle bold
skinparam backgroundColor #FAFAFA
skinparam ArrowColor #555555
skinparam ClassBorderColor #2E75B6
skinparam ClassHeaderBackgroundColor #D5E8F0

enum BookingStatus {
  DRAFT
  PENDING
  IN_CONSULTATION
  PROPOSAL_SENT
  ACCEPTED
  CONFIRMED
  ONGOING      ' set externally by Operation Plan (SYSTEM)
  CANCELLED
  COMPLETED    ' set externally by Operation Plan (SYSTEM)
  ' (đã bỏ CONTRACT_UPLOADED/CONTRACT_APPROVED — hợp đồng theo contracts.status)
}

enum BookingVersionStatus {
  SENT
  ACCEPTED
  VOID
}

enum ContractStatus {
  DRAFT
  PENDING_REVIEW        ' chờ TM duyệt nội dung (chưa có scan)
  APPROVED_FOR_SIGNING  ' nội dung đã duyệt/auto-approve — được in, ký, đính scan
  SIGNED                ' bản scan đã ký đính kèm — trạng thái cuối
  REJECTED
  ' SUBMITTED, APPROVED = @Deprecated (vòng đời cũ; V21 map dữ liệu cũ)
}

enum TransactionType {
  DEPOSIT
  BALANCE
  REFUND
}

class Booking {
  + id: UUID
  + schoolRepresentativeProfileId: UUID
  + tourPackageId: UUID?  ' optional (bổ sung sau khi implement) — booking không bắt buộc gắn tour package có sẵn
  + salesStaffProfileId: UUID?
  + status: BookingStatus
  + expectedStudentCount: int
  + targetGrade: String
  + desiredTourDate: LocalDate
  + specialRequirements: String?
  + version: long  ' @Version — optimistic lock cho BR-10 (ADR-02 negative consequence)
  + createdAt: Instant
  + updatedAt: Instant
}

class BookingVersion {
  + id: UUID
  + bookingId: UUID
  + versionNo: int
  + representativeFullName: String
  + representativeGender: String
  + positionTitle: String
  + numberOfStudents: int
  + numberOfTourGuides: int
  + numberOfTrackers: int
  + pricePerStudent: BigDecimal
  + depositAmount: BigDecimal
  + paymentDueDate: LocalDate
  + proposalValidUntil: LocalDate
  + paymentTerms: String
  + status: BookingVersionStatus
  + createdAt: Instant
  + updatedAt: Instant
}

class BookingItineraryItem {
  + id: UUID
  + bookingVersionId: UUID
  + startDatetime: Instant
  + activityId: UUID?          ' null cho slot PICKUP/DROPOFF (V38)
  + kind: ActivityKind         ' NORMAL/PICKUP/DROPOFF (V38)
  + title: String?             ' MỚI (align tour_package_itinerary_item — xem §5.4)
  + description: String?       ' MỚI
  + sortOrder: int             ' MỚI — thứ tự hiển thị (không chỉ dựa startDatetime)
  + createdAt: Instant
  + updatedAt: Instant
}

class BookingAdditionalItem {  ' = "service line item" (ADR-BOOKING-service-line-items) — xem §5.4
  + id: UUID
  + bookingVersionId: UUID
  + catalogItemId: UUID?       ' null = dòng custom
  + name: String
  + category: String          ' MEAL/TICKET/GIFT/STAFF/MEDIA/EXPERIENCE/OTHER
  + unit: String              ' PER_STUDENT/PER_TRIP/PER_GROUP
  + quantity: int
  + unitPrice: BigDecimal?    ' nullable — item bao gồm/miễn phí
  + included: boolean         ' true=bao gồm, false=loại trừ (VAT...)
  + opsRelevant: boolean      ' true → seed operation_prep_tasks (remind)
  + conditionalNote: String?  ' "nếu có"
  + note: String?
  + createdAt: Instant
  + updatedAt: Instant
}

class ServiceItemCatalog {     ' MỚI — danh mục dịch vụ tái dùng (ADR-BOOKING-service-line-items §D2)
  + id: UUID
  + name: String
  + category: String
  + defaultUnit: String
  + defaultOpsRelevant: boolean
  + status: String            ' ACTIVE/INACTIVE
}

class Contract {
  + id: UUID
  + bookingVersionId: UUID
  + contractTemplateId: UUID?
  + templateVersion: Integer?                 ' MỚI — mốc diff (ADR-ALT-03)
  + clauses: List<ContractClauseSnapshot>     ' MỚI — jsonb, body còn {{placeholder}}, nguồn diff
  + variables: Map<String,String>             ' MỚI — jsonb, giá trị merge (ten_truong, don_gia...) render lúc xuất
  + content: String
  + signedDocumentId: UUID?  ' đổi từ signedImageUrl (String) — presigned S3 15', luôn regenerate
  + status: ContractStatus
  + rejectionReason: String?
  + submittedAt: Instant?
  + reviewedByTourManagerProfileId: UUID?
  + reviewedAt: Instant?
  + createdAt: Instant
  + updatedAt: Instant
}

class ContractTemplate {                      ' + ContractTemplateClause (clause chuẩn, editable flag), ContractTemplateStatus
  + id: UUID
  + name: String
  + version: Integer
  + status: ContractTemplateStatus            ' ACTIVE/INACTIVE
  + content: String
}

class BookingStatusHistory {
  + id: UUID
  + bookingId: UUID
  + fromStatus: BookingStatus?
  + toStatus: BookingStatus
  + actorAccountId: UUID
  + reason: String?
  + occurredAt: Instant
}

class Transaction {
  + id: UUID
  + contractId: UUID
  + amount: BigDecimal
  + type: TransactionType      ' DEPOSIT/BALANCE/REFUND
  + occurredAt: Instant        ' MỚI — ngày thực tế trả/hoàn (tracking-only, không enforce thời điểm cọc)
  + reason: String?            ' MỚI — bắt buộc cho REFUND
  + createdByAccountId: UUID?  ' MỚI — audit
  + note: String?             ' MỚI
  + createdAt: Instant
  ' Tracking-only (EX-05): ghi nhận, KHÔNG enforce; hoàn tiền tính tay + clause chính sách — xem §5.4
}

Booking "1" *-- "many" BookingVersion : versions
Booking "1" *-- "many" BookingStatusHistory : history
BookingVersion "1" *-- "many" BookingItineraryItem : itineraryItems
BookingVersion "1" *-- "many" BookingAdditionalItem : additionalItems (service line items)
BookingAdditionalItem "many" --> "0..1" ServiceItemCatalog : from catalog
BookingVersion "1" *-- "0..1" Contract : contract
' Lưu ý: BookingVersion thêm field accompanyingAdultsCount (int) — xem §5.4
Contract "many" --> "0..1" ContractTemplate : basedOn
Contract "1" *-- "many" Transaction : transactions
Booking ..> BookingStatus
BookingVersion ..> BookingVersionStatus
Contract ..> ContractStatus
Transaction ..> TransactionType

@enduml
```

### 5.4. Amendment 2026-07-19 — Service line items + Itinerary alignment + Package→Booking

> Thực thi `ADR-BOOKING-service-line-items-and-contract-modeling` + hòa giải 2 mô hình itinerary (package vs booking). Bổ sung cho §5.1; SQL ở cuối mục.

**(a) Service line items (dịch vụ bao gồm/không bao gồm):** nới `booking_additional_items` (§5.1 đã cập nhật) + bảng `service_item_catalog`. Sale chọn từ catalog (autocomplete) hoặc gõ dòng custom (`catalogItemId=null`); dòng `opsRelevant=true` sẽ seed `operation_prep_tasks` bên vận hành (OPPLAN-EDS-002 §4). Item bao gồm/miễn phí → `unitPrice=null`, `included=true`. Loại trừ (VAT) → `included=false`. Render hợp đồng qua placeholder `{{danh_sach_dich_vu}}` (xem ALT-EDS-001).

**(b) Số người lớn đi kèm:** `BookingVersion.accompanyingAdultsCount` (int, default 0) — "miễn phí 5 phụ huynh/cô giáo". Là CỘT (không phải line item) vì nuôi **capacity gate** (BR-32) và headcount ngày đi (người lớn ngồi xe).

**(c) Itinerary alignment — hòa giải package vs booking (điểm stakeholder chỉ ra):**

| | `tour_package_itinerary_item` | `booking_itinerary_items` (TRƯỚC) | Sửa |
|---|---|---|---|
| Thời gian | `start_time` (tuyệt đối) | `start_datetime` (tuyệt đối) | xem (d) |
| `title/description` | ✅ có (V41) | ❌ không | **THÊM** vào booking (để mô tả bước sống sót khi copy + chảy tới operation_checkpoints) |
| `sort_order` | ✅ có | ❌ (chỉ theo start_datetime) | **THÊM** vào booking |
| `kind` | ✅ | ✅ | khớp |

Kết luận: **mô hình package giàu hơn (title/description/sort_order) là đúng — booking cần bổ sung 3 field này**, nếu không phần mô tả lịch trình ("08:00 Tập trung điểm danh…") bị mất ngay khi copy package→booking, rồi mất tiếp khi seed operation_checkpoints.

**(d) Package→Booking — quy trình hiện có + điểm cần sửa:**
- ĐÃ CÓ (commit fb247b9): `BookingVersionServiceImpl` đọc `tour_package_itinerary_item` trả `ProposalTemplateResponse` (name, basePrice, itineraryItems) → **prefill form** `CreateProposalPage`. Sale sửa → `createProposal` lưu `booking_itinerary_items` từ `req.itineraryItems`. Đây là **template-read** (không auto-copy DB) — hợp lý (sale đàm phán từ mẫu).
- ⚠ **Cần sửa:** (1) `createProposal` hiện default `startDatetime = Instant.now()` nếu FE bỏ trống (dòng ~185) — smell; phải map theo **ngày tour thật** (`desired_tour_date`) + giờ-trong-ngày của package. (2) Copy phải mang theo `title/description/sort_order/kind` (hiện rơi mất). (3) Package `start_time` tuyệt đối là **sai ngữ nghĩa cho template** — theo `ADR-PLATFORM-catalog-data-model-and-booking-snapshots`, package nên dùng **giờ tương đối** (`day_no + time_of_day`), materialize sang tuyệt đối khi có `desired_tour_date`. → hạng mục của ADR-PLATFORM, chưa implement; MVP tối thiểu: coi phần ngày của package `start_time` là vô nghĩa, chỉ lấy giờ-trong-ngày ghép với ngày tour.

**(e) Tài chính (tracking-only):** nới `transactions` (occurred_at, reason, created_by, note). KHÔNG enforce thời điểm cọc (cọc hôm sau/lúc ký chỉ là ngày bản ghi; tùy chọn `expected_deposit_date` để nhắc). Hoàn tiền: `type=REFUND` nhập tay + reason; chính sách hoàn nằm ở clause; (tùy chọn) `cancellation_policy` gợi ý — KHÔNG hard-code công thức.

**(f) Migration (đề xuất, kiểm tra số V mới nhất trước khi commit):**
```sql
-- service line items + catalog
ALTER TABLE booking_additional_items
  ADD COLUMN IF NOT EXISTS catalog_item_id uuid,
  ADD COLUMN IF NOT EXISTS category varchar(30) NOT NULL DEFAULT 'OTHER',
  ADD COLUMN IF NOT EXISTS unit varchar(20) NOT NULL DEFAULT 'PER_TRIP',
  ADD COLUMN IF NOT EXISTS included boolean NOT NULL DEFAULT true,
  ADD COLUMN IF NOT EXISTS ops_relevant boolean NOT NULL DEFAULT false,
  ADD COLUMN IF NOT EXISTS conditional_note varchar(300),
  ADD COLUMN IF NOT EXISTS note varchar(500);
ALTER TABLE booking_additional_items ALTER COLUMN unit_price DROP NOT NULL;
CREATE TABLE IF NOT EXISTS service_item_catalog (
  id uuid PRIMARY KEY, name varchar(200) NOT NULL, category varchar(30) NOT NULL DEFAULT 'OTHER',
  default_unit varchar(20) NOT NULL DEFAULT 'PER_TRIP', default_ops_relevant boolean NOT NULL DEFAULT false,
  status varchar(20) NOT NULL DEFAULT 'ACTIVE', created_at timestamptz NOT NULL, updated_at timestamptz NOT NULL);
-- accompanying adults
ALTER TABLE booking_versions ADD COLUMN IF NOT EXISTS accompanying_adults_count int NOT NULL DEFAULT 0;
-- itinerary alignment (booking nhận title/description/sort_order như package)
ALTER TABLE booking_itinerary_items
  ADD COLUMN IF NOT EXISTS title varchar(200),
  ADD COLUMN IF NOT EXISTS description text,
  ADD COLUMN IF NOT EXISTS sort_order int NOT NULL DEFAULT 0;
-- transactions tracking-only enrich
ALTER TABLE transactions
  ADD COLUMN IF NOT EXISTS occurred_at timestamptz,
  ADD COLUMN IF NOT EXISTS reason varchar(2000),
  ADD COLUMN IF NOT EXISTS created_by_account_id uuid,
  ADD COLUMN IF NOT EXISTS note varchar(500);
```

### 5.2. Độ tin cậy của các entity (Confidence Level)

| Entity                                                              | Nguồn                                                                                                                                                                                         | Độ tin cậy                                                                                                                                                                                                                                        |
| ------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `Booking`, `BookingVersion`, `Contract`, `ContractTemplate` | ERD (`erd_v0.drawio.html`) + business_rule.md + workflow_booking.md, đối chiếu chéo 3 nguồn khớp nhau                                                                                  | **Cao** — dùng trực tiếp để implement                                                                                                                                                                                                    |
| `BookingItineraryItem`                                            | ERD (box`booking_itinerary_items`, đã đọc đủ cột)                                                                                                                                     | Cao                                                                                                                                                                                                                                                  |
| `BookingAdditionalItem` (= service line item)                     | Code (bảng đã tồn tại) + `ADR-BOOKING-service-line-items` (nới cột) + `ServiceItemCatalog` (mới)                                                                                | **Cao** — thiết kế chốt tại §5.4; migration §5.4(f)                                                                                                                                                                                    |
| `BookingStatusHistory`                                            | Suy ra từ yêu cầu BR-118 (không có tên bảng tường minh trong ERD đã khảo sát)                                                                                                     | Trung bình — tên bảng/entity do nhóm kiến trúc đặt, cần đối chiếu ERD lần nữa xem có bảng`audit_logs`/`trb_audit_events` chung nào nên dùng thay vì bảng riêng                                                            |
| `Transaction`                                                     | Code (bảng `transactions`: id, contract_id, amount, type DEPOSIT/BALANCE/REFUND) + `ADR-BOOKING-service-line-items §D6` (nới occurred_at/reason/created_by/note)                 | **Trung bình.** Tracking-only (EX-05): ghi nhận, KHÔNG enforce thời điểm cọc; hoàn tiền tính tay + clause chính sách. UC-PAY-01~04 vẫn preliminary — xem §5.4(e).                                                                        |

### 5.2.1. Thay đổi so với thiết kế ban đầu (phát hiện/quyết định khi implement)

- **`Booking.tourPackageId` chuyển từ bắt buộc → optional.** Yêu cầu bổ sung: cho phép tạo Booking mà không cần chọn gói tour có sẵn (module Tour Package Management chưa có UI hoàn chỉnh). `@NotNull`/`nullable=false` đã được gỡ khỏi entity và `CreateBookingRequest`.
- **`Contract.signedImageUrl: String` → `signedDocumentId: UUID` (tham chiếu `DocumentMetadata` của feature `identity`).** Lý do: pattern lưu file dùng lại từ `ProofDocumentStorageService`/`AwsS3ProofDocumentStorageService` (feature `schoolregistration`) — file lưu trên S3 qua presigned URL, và presigned URL **hết hạn sau 15 phút**. Lưu thẳng URL vào DB sẽ hỏng sau 15 phút; thay vào đó lưu `documentId` (UUID) trỏ tới bản ghi `DocumentMetadata`, và sinh presigned URL mới mỗi lần cần hiển thị/tải file. ADR-04 §4 (quyết định kiến trúc: Contract có file scan đã ký, lưu external storage theo BR-61) không đổi — chỉ đổi cơ chế lưu tham chiếu.

### 5.3. JPA Entity — mẫu chính (Booking, BookingVersion)

> Convention theo `identity` feature hiện có: `@Entity` class thường (không dùng record), `@Id UUID`, `@Column` khai báo tường minh, `@PrePersist`/`@PreUpdate` cho timestamp, KHÔNG dùng Lombok `@Data` (xác nhận qua `SchoolRepresentativeProfile.java`).

```java
package com.ventourkids.features.booking.entity;

import jakarta.persistence.*;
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

    @Column(name = "school_representative_profile_id", nullable = false)
    private UUID schoolRepresentativeProfileId;

    @Column(name = "tour_package_id") // optional — xem §5.2.1
    private UUID tourPackageId;

    @Column(name = "sales_staff_profile_id")
    private UUID salesStaffProfileId; // null cho tới khi Sales Staff claim (IN_CONSULTATION)

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 40)
    private BookingStatus status = BookingStatus.DRAFT;

    @Column(name = "expected_student_count", nullable = false)
    private int expectedStudentCount;

    @Column(name = "target_grade", length = 40)
    private String targetGrade;

    @Column(name = "desired_tour_date", nullable = false)
    private LocalDate desiredTourDate;

    @Column(name = "special_requirements", length = 2000)
    private String specialRequirements;

    @Version
    private long version; // optimistic lock — ADR-02 §6, tránh race condition khi tạo BookingVersion

    @Column(name = "created_at", nullable = false)
    private Instant createdAt;

    @Column(name = "updated_at", nullable = false)
    private Instant updatedAt;

    @OneToMany(mappedBy = "booking", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<BookingVersion> versions = new ArrayList<>();

    @PrePersist
    void prePersist() {
        Instant now = Instant.now();
        if (id == null) id = UUID.randomUUID();
        createdAt = now;
        updatedAt = now;
    }

    @PreUpdate
    void preUpdate() { updatedAt = Instant.now(); }

    // getters / setters — theo pattern identity feature, không dùng Lombok
}
```

```java
package com.ventourkids.features.booking.entity;

import jakarta.persistence.*;
import java.math.BigDecimal;
import java.time.Instant;
import java.time.LocalDate;
import java.util.UUID;

@Entity
@Table(name = "booking_versions")
public class BookingVersion {
    @Id
    private UUID id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "booking_id", nullable = false)
    private Booking booking;

    @Column(name = "version_no", nullable = false)
    private int versionNo;

    @Column(name = "representative_full_name", length = 200)
    private String representativeFullName;

    @Column(name = "representative_gender", length = 20)
    private String representativeGender;

    @Column(name = "position_title", length = 100)
    private String positionTitle;

    @Column(name = "number_of_students", nullable = false)
    private int numberOfStudents;

    @Column(name = "number_of_tour_guides")
    private int numberOfTourGuides;

    @Column(name = "number_of_trackers")
    private int numberOfTrackers;

    @Column(name = "price_per_student", nullable = false, precision = 14, scale = 2)
    private BigDecimal pricePerStudent;

    @Column(name = "deposit_amount", nullable = false, precision = 14, scale = 2)
    private BigDecimal depositAmount;

    @Column(name = "payment_due_date", nullable = false)
    private LocalDate paymentDueDate;

    @Column(name = "proposal_valid_until", nullable = false)
    private LocalDate proposalValidUntil;

    @Column(name = "payment_terms", length = 2000)
    private String paymentTerms;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 40)
    private BookingVersionStatus status = BookingVersionStatus.SENT;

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

> `Contract`, `ContractTemplate`, `BookingItineraryItem`, `BookingAdditionalItem`, `BookingStatusHistory`, `Transaction` theo cùng convention — xem `entity/` package đầy đủ khi implement, mỗi entity tương ứng field liệt kê ở §5.1.

---

## 6. Dynamic Modeling

### 6.1. State Machine — Booking Status (thực thi ADR-03)

```plantuml
@startuml Booking_StateMachine
skinparam backgroundColor #FAFAFA
skinparam StateBackgroundColor #D5E8F0
skinparam StateBorderColor #2E75B6

[*] --> DRAFT : create() [SCHOOL_REPRESENTATIVE | SALES_STAFF]

DRAFT --> PENDING : SUBMIT [SCHOOL_REPRESENTATIVE | SALES_STAFF]
PENDING --> IN_CONSULTATION : CLAIM [SALES_STAFF]
IN_CONSULTATION --> PROPOSAL_SENT : PROPOSAL_CREATED [SALES_STAFF, BR-08]
PROPOSAL_SENT --> ACCEPTED : PROPOSAL_ACCEPTED [SCHOOL_REPRESENTATIVE | SALES_STAFF, BR-112]
PROPOSAL_SENT --> IN_CONSULTATION : PROPOSAL_REJECTED [SCHOOL_REPRESENTATIVE | SALES_STAFF, BR-110]
PROPOSAL_SENT --> IN_CONSULTATION : PROPOSAL_EXPIRED [SYSTEM, BR-110]
ACCEPTED --> CONFIRMED : TOUR_CONFIRMED [SALES_STAFF] — khi finalize hợp đồng SIGNED
CONFIRMED --> ONGOING : TOUR_STARTED [SYSTEM] — đồng bộ từ Operation Plan READY→IN_PROGRESS
ONGOING --> COMPLETED : TOUR_COMPLETED [SYSTEM] — đồng bộ từ Operation Plan IN_PROGRESS→COMPLETED

DRAFT --> CANCELLED : CANCEL
PENDING --> CANCELLED : CANCEL
IN_CONSULTATION --> CANCELLED : CANCEL

note right of CONFIRMED
  Vòng đời HỢP ĐỒNG nằm trên contracts.status (ADR-ALT-02, duyệt-trước-ký),
  KHÔNG phải trạng thái booking. Booking chỉ chuyển ACCEPTED→CONFIRMED khi
  Sales finalize hợp đồng SIGNED (event TOUR_CONFIRMED, role SALES_STAFF).
  Mọi transition đi qua BookingStateMachine.transition() + ghi AuditLog.
end note

@enduml
```

> **Đối chiếu code** (`BookingStateMachineImpl.RULES` + `BookingTransitionEvent`): event = SUBMIT, CLAIM, PROPOSAL_CREATED, PROPOSAL_ACCEPTED, PROPOSAL_REJECTED, PROPOSAL_EXPIRED, TOUR_CONFIRMED, TOUR_STARTED, TOUR_COMPLETED, CANCEL. Actor role kiểm ngay trong state machine (SYSTEM cho EXPIRED/STARTED/COMPLETED). Ghi `AuditLog(domain=BOOKING, action=STATUS_CHANGE)`.

### 6.2. Sequence Diagram — Phase 1-3: Create → Claim → Propose → Accept

```plantuml
@startuml Booking_Seq_CreateToAccept
skinparam sequenceArrowThickness 2
skinparam backgroundColor #FAFAFA

actor "School Representative" as SchoolRep
actor "Sales Staff" as Sales
participant "BookingController" as BCtrl
participant "BookingServiceImpl" as BService
participant "BookingVersionServiceImpl" as VService
participant "BookingStateMachine" as SM
database "PostgreSQL" as DB

== Phase 1: Create Booking Request ==
SchoolRep -> BCtrl ++ : POST /api/v1/bookings\n{tourPackageId, expectedStudentCount, desiredTourDate, ...}
BCtrl -> BService ++ : create(req, actorAccountId)
BService -> DB ++ : INSERT bookings (status=DRAFT)
DB --> BService -- : ok
BService -> SM ++ : transition(booking, SUBMIT, SCHOOL_REPRESENTATIVE)
SM -> DB ++ : UPDATE bookings SET status=PENDING\nINSERT booking_status_history
DB --> SM -- : ok
SM --> BService -- : booking (status=PENDING)
BService --> BCtrl -- : BookingResponse
BCtrl --> SchoolRep -- : 201 Created {status: PENDING}

== Phase 2: Sales Staff Claim ==
Sales -> BCtrl ++ : PATCH /api/v1/bookings/:id/claim
BCtrl -> BService ++ : claim(id, salesProfileId)
BService -> SM ++ : transition(booking, CLAIM, SALES_STAFF)
SM -> DB ++ : UPDATE status=IN_CONSULTATION\nINSERT booking_status_history
DB --> SM -- : ok
SM --> BService -- : booking (status=IN_CONSULTATION)
BService --> BCtrl -- : BookingResponse
BCtrl --> Sales -- : 200 OK {status: IN_CONSULTATION}

== Phase 3: Sales Staff Create Proposal ==
Sales -> BCtrl ++ : POST /api/v1/bookings/:id/versions\n{pricePerStudent, depositAmount, paymentDueDate, ...}
BCtrl -> VService ++ : createProposal(bookingId, req, salesProfileId)
VService -> VService : validate booking.status ∈ {PENDING, IN_CONSULTATION} [BR-08]
VService -> VService : validate no active version exists [BR-10]
VService -> DB ++ : INSERT booking_versions (status=SENT, version_no=n+1)
DB --> VService -- : ok
VService -> SM ++ : transition(booking, PROPOSAL_CREATED, SALES_STAFF)
SM -> DB ++ : UPDATE bookings SET status=PROPOSAL_SENT
DB --> SM -- : ok
SM --> VService -- : booking (status=PROPOSAL_SENT)
VService --> BCtrl -- : BookingVersionResponse
BCtrl --> Sales -- : 201 Created {versionNo, status: SENT}

== Phase 3: School Rep Accept Proposal ==
SchoolRep -> BCtrl ++ : PATCH /api/v1/booking-versions/:id/accept
BCtrl -> VService ++ : accept(versionId, schoolRepProfileId)
VService -> VService : validate booking.status == PROPOSAL_SENT
VService -> DB ++ : UPDATE booking_versions SET status=ACCEPTED [BR-112: immutable từ đây]
DB --> VService -- : ok
VService -> SM ++ : transition(booking, PROPOSAL_ACCEPTED, SCHOOL_REPRESENTATIVE)
SM -> DB ++ : UPDATE bookings SET status=ACCEPTED
DB --> SM -- : ok
SM --> VService -- : booking (status=ACCEPTED)
VService --> BCtrl -- : BookingVersionResponse
BCtrl --> SchoolRep -- : 200 OK {status: ACCEPTED}

@enduml
```

### 6.3. Sequence Diagram — Contract (ADR-ALT-02: duyệt NỘI DUNG trước khi ký → Sales finalize confirm booking)

> Thay hoàn toàn sơ đồ cũ (upload-file → TM approve → TM confirm). Vòng đời thực tế: DRAFT → (submit-review) → PENDING_REVIEW/auto APPROVED_FOR_SIGNING → (đính scan) → SIGNED → finalize.

```plantuml
@startuml Booking_Seq_ContractAltFlow
skinparam backgroundColor #FAFAFA

actor "Sales Staff" as Sales
actor "Tour Manager" as TM
participant "ContractController" as CCtrl
participant "ContractServiceImpl" as CService
participant "BookingStateMachine" as SM
participant "S3 (DocumentMetadata)" as Storage
database "PostgreSQL" as DB

== Tạo DRAFT từ template + clause snapshot ==
Sales -> CCtrl ++ : POST /booking-versions/:id/contracts {contractTemplateId?, content?}
CCtrl -> CService ++ : createDraft(...) — copy clauses + variables từ template + booking/đề xuất
CService -> DB : INSERT contracts (status=DRAFT, clauses jsonb, variables jsonb, templateVersion)
CService --> Sales -- : 201 {status: DRAFT}
note right of Sales : (tuỳ chọn) PATCH /contracts/:id/clauses — sửa câu chữ clause editable=true

== Gửi TM duyệt NỘI DUNG (trước khi ký) — routing có điều kiện ==
Sales -> CCtrl ++ : PATCH /contracts/:id/submit-review
CCtrl -> CService ++ : submitReview(...)
alt clause khớp template chuẩn → auto-approve
  CService -> DB : status = APPROVED_FOR_SIGNING
else có sửa nội dung
  CService -> DB : status = PENDING_REVIEW
  TM -> CCtrl : PATCH /contracts/:id/approve  → APPROVED_FOR_SIGNING
  ' hoặc: PATCH /contracts/:id/reject {reason} → quay về DRAFT (không còn trạng thái cụt)
end
CService --> Sales -- : {status}

== Đính bản scan đã ký → SIGNED ==
Sales -> CCtrl ++ : PATCH /contracts/:id/signed-file (multipart, chỉ khi APPROVED_FOR_SIGNING)
CCtrl -> CService ++ : attachSignedFile(...) — validate PDF/10MB [BR-61]
CService -> Storage : upload → documentId (presigned URL 15', regenerate mỗi lần đọc)
CService -> DB : signedDocumentId, status = SIGNED
CService --> Sales -- : {status: SIGNED}

== Hoàn tất → confirm booking (Sales, kênh contract-as-acceptance) ==
Sales -> CCtrl ++ : PATCH /contracts/:id/finalize
CCtrl -> CService ++ : finalizeSignedContract(...) — validate status==SIGNED [BKG_CONTRACT_NOT_SIGNED]
CService -> SM : transition(booking, TOUR_CONFIRMED, SALES_STAFF) → CONFIRMED
CService -> CService : ensureForConfirmedBooking(...) — tạo/seed Operation Plan (BR-30)
CService --> Sales -- : {contract SIGNED, booking CONFIRMED}

@enduml
```

> **Kênh:** `submit-review` route TM duyệt nếu nội dung sửa lệch template; nếu khớp template chuẩn → auto `APPROVED_FOR_SIGNING` (bỏ qua TM). `finalize` là contract-as-acceptance (offline). Booking confirm là side-effect của finalize, do **Sales** (không phải TM).

### 6.4. Sequence Diagram — Error: Sales Staff tự duyệt hợp đồng (BR-12 violation)

```plantuml
@startuml Booking_Seq_ErrorPath
skinparam backgroundColor #FAFAFA

actor "Sales Staff" as Sales
participant "ContractController" as CCtrl
participant "SecurityConfig / Authorization" as Auth

Sales -> CCtrl ++ : PATCH /api/v1/contracts/:id/approve\n[role=SALES_STAFF]
CCtrl -> Auth ++ : check role ∈ {TOUR_MANAGER}
Auth --> CCtrl -- : DENY
CCtrl --> Sales -- : HTTP 200 body {success:false, code:"BKG_ACCESS_DENIED", status:403}

note right
  GlobalExceptionHandler map 401/403/500 → HTTP 200
  với body chứa status field (convention codebase hiện tại,
  xác nhận qua ErrorResponse.java + GlobalExceptionHandler.java:129-136)
end note

@enduml
```

---

## 8. Interface Specification

### 8.1. Service Interfaces

> Cập nhật theo chữ ký thật đã implement (khác bản nháp ban đầu: dùng `actorProfileId` + `Set<String> actorRoles` tách biệt thay vì chỉ `actorAccountId`, vì actor role/profileId được `BookingActorResolver` resolve trước khi vào service — xem §8.1.1).

```java
package com.ventourkids.features.booking.service;

public interface BookingService {
    /** actorRole ∈ {"SCHOOL_REPRESENTATIVE", "SALES_STAFF"} (BR-02). */
    BookingResponse create(CreateBookingRequest req, UUID actorProfileId, String actorRole, UUID actorAccountId);

    /** BR-49 ownership scoping. */
    BookingResponse findById(UUID id, UUID actorProfileId, Set<String> actorRoles);

    /** SALES_STAFF: claimed-by-me + unclaimed queue (xem §8.3 findBySalesStaffProfileIdOrUnclaimed, EDS-000 §2). */
    List<BookingResponse> findAll(UUID actorProfileId, Set<String> actorRoles);

    BookingResponse claim(UUID id, UUID salesProfileId, UUID actorAccountId);
    BookingResponse decline(UUID id, UUID salesProfileId, UUID actorAccountId);            // từ chối + reassign
    BookingResponse recordRejection(UUID id, String reason, UUID salesProfileId, UUID actorAccountId); // ghi hộ trường từ chối (offline)
    BookingResponse cancel(UUID id, String reason, Set<String> actorRoles, UUID actorAccountId);

    /** BR-118 — timeline UI. Đọc từ AuditLog (domain=BOOKING, action=STATUS_CHANGE). */
    List<BookingStatusHistoryResponse> findHistory(UUID bookingId, UUID actorProfileId, Set<String> actorRoles);

    // Booking CONFIRMED do ContractServiceImpl.finalizeSignedContract() kích hoạt (event TOUR_CONFIRMED,
    // role SALES_STAFF) — KHÔNG có BookingService.confirm() / endpoint /bookings/:id/confirm.
    // `performance(...)` (UC-SAL-07) — chưa implement (backlog).
}

public interface BookingVersionService {
    BookingVersionResponse createProposal(UUID bookingId, CreateProposalRequest req, UUID salesProfileId, UUID actorAccountId); // BR-08,09,10
    BookingVersionResponse accept(UUID versionId, UUID schoolRepProfileId, UUID actorAccountId); // BR-112
    BookingVersionResponse reject(UUID versionId, String reason, UUID schoolRepProfileId, UUID actorAccountId); // BR-110
    void expireOverdueProposals(); // scheduled job, BR-110

    /** Bổ sung sau — cần cho tab "Đề xuất" xem proposal hiện hành: SENT nếu có, else bản mới nhất theo versionNo. */
    BookingVersionResponse findActiveOrLatest(UUID bookingId, UUID actorProfileId, Set<String> actorRoles);
}

public interface ContractService {  // chữ ký thật — ADR-ALT-02 (duyệt nội dung trước khi ký)
    /** Tạo Contract DRAFT từ template (copy clauses + variables) hoặc content tường minh/tự sinh. */
    ContractResponse createDraft(UUID bookingVersionId, UUID contractTemplateId, String content,
            UUID salesProfileId, UUID actorAccountId);

    /** Sửa câu chữ clause khi còn DRAFT (clause editable=true); lệch snapshot → BKG_CONTRACT_CLAUSE_MISMATCH. */
    ContractResponse updateClauses(UUID contractId, UpdateContractClausesRequest req, UUID profileId, UUID actorAccountId);

    /** Gửi TM duyệt NỘI DUNG trước khi ký — routing có điều kiện: khớp template chuẩn → auto APPROVED_FOR_SIGNING. */
    ContractResponse submitReview(UUID contractId, UUID salesProfileId, UUID actorAccountId);

    ContractResponse approve(UUID contractId, UUID tourManagerProfileId, UUID actorAccountId); // PENDING_REVIEW→APPROVED_FOR_SIGNING
    ContractResponse reject(UUID contractId, String reason, UUID tourManagerProfileId, UUID actorAccountId); // →DRAFT + reason

    /** Đính/thay bản scan đã ký (chỉ khi APPROVED_FOR_SIGNING) → SIGNED. Sales hoặc School Rep. */
    ContractResponse attachSignedFile(UUID contractId, MultipartFile file, UUID profileId, Set<String> roles, UUID actorAccountId);

    /** Hoàn tất SIGNED → booking CONFIRMED (Sales) + seed Operation Plan (BR-30). */
    ContractResponse finalizeSignedContract(UUID contractId, UUID salesProfileId, UUID actorAccountId);

    ContractResponse findById(UUID contractId, UUID actorProfileId, Set<String> actorRoles);
    ContractResponse findActiveByBookingVersion(UUID bookingVersionId, UUID actorProfileId, Set<String> actorRoles);
    List<ContractResponse> findByStatus(ContractStatus status); // TM queue, default PENDING_REVIEW
    byte[] exportDoc(UUID contractId); // xuất .doc render server-side
}

// Domain service — thực thi ADR-03, dùng nội bộ bởi BookingService/BookingVersionService/ContractService
public interface BookingStateMachine {
    void transition(Booking booking, BookingTransitionEvent event, Set<String> actorRoles, UUID actorAccountId, String reason);
}
```

#### 8.1.1. `BookingActor` / `BookingActorResolver`

Bổ sung khi implement, không có trong bản thiết kế ban đầu: JWT chỉ mang `accountId` + `roles` (1 role/account), nhưng service layer cần `profileId` cụ thể (`SchoolRepresentativeProfile.id`/`SalesStaffProfile.id`/`TourManagerProfile.id`) để thực thi BR-49. `BookingActorResolver` (package `controller`) resolve `accountId + role → profileId` qua các repository identity tương ứng (`SchoolRepresentativeProfileRepository.findByAccount_Id`, `SalesStaffProfileRepository`, `TourManagerProfileRepository`), trả về `BookingActor(accountId, roles, profileId)`.

**Trường hợp lệch dữ liệu:** nếu account bị đổi role thủ công trong DB (vd UPDATE trực tiếp `account_roles`) mà không có profile tương ứng được tạo, `BookingActorResolver` throw `AppException("BKG_PROFILE_NOT_FOUND", ..., HttpStatus.CONFLICT)` ngay lập tức thay vì trả về `profileId = null` (tránh NPE mơ hồ ở tầng dưới khi so sánh ownership). Đây là lỗi dữ liệu identity, không phải lỗi business logic của booking — xem `BKG_PROFILE_NOT_FOUND` trong EDS-000 §10.

### 8.2. DTO chính

```java
public class CreateBookingRequest {
    UUID tourPackageId;                                // optional — xem §5.2.1, không còn @NotNull
    @NotNull @Min(1) @Max(1000) int expectedStudentCount;
    @NotBlank String targetGrade;
    @NotNull @Future LocalDate desiredTourDate;
    @Size(max = 2000) String specialRequirements;
    UUID schoolRepresentativeProfileId;                // chỉ dùng khi actorRole=SALES_STAFF (UC-SAL-01, tạo thay mặt trường)
}

public record BookingResponse(
    UUID id, BookingStatus status, UUID tourPackageId,
    UUID schoolRepresentativeProfileId, UUID salesStaffProfileId,
    int expectedStudentCount, String targetGrade, LocalDate desiredTourDate,
    String specialRequirements, Instant createdAt, Instant updatedAt
) {}

public class CreateProposalRequest {
    @NotNull @Min(1) int numberOfStudents;
    int numberOfTourGuides;
    int numberOfTrackers;
    int accompanyingAdultsCount;                       // MỚI (§5.4b) — người lớn đi kèm, nuôi capacity gate
    @NotNull @Positive BigDecimal pricePerStudent;    // BR-09
    @NotNull @Positive BigDecimal depositAmount;       // BR-09
    // ⚠ paymentDueDate/proposalValidUntil/paymentTerms đã BỎ ở "cải tiến 2" (thay bằng depositPercent/otherInfo) — xem §11.1
    List<VehicleLine> vehicles;                         // nhiều loại xe (V34)
    List<ItineraryItem> itineraryItems;                // activityId? + startDatetime + kind + title? + description? + sortOrder (§5.4c)
    List<ServiceItem> serviceItems;                     // MỚI (§5.4a) — dịch vụ: catalogItemId?/name/category/unit/quantity/unitPrice?/included/opsRelevant/conditionalNote/note
    String otherInfo;
}
// ServiceItem: khi opsRelevant=true → seed operation_prep_tasks (OPPLAN-EDS-002 §4)

public record BookingVersionResponse(
    UUID id, UUID bookingId, int versionNo, BookingVersionStatus status,
    BigDecimal pricePerStudent, BigDecimal depositAmount,
    LocalDate paymentDueDate, LocalDate proposalValidUntil, String paymentTerms,
    Instant createdAt, Instant updatedAt
) {}

public record ContractResponse(
    UUID id, UUID bookingVersionId, UUID bookingId, ContractStatus status,   // bookingId bổ sung sau — cần cho ConfirmTourInstancePage đi từ contract ngược lên booking
    String content,                                                         // bổ sung (ADR-04 Amendment 2) — nội dung để in/ký tay
    UUID signedDocumentId, String signedFileUrl,                            // signedFileUrl: presigned URL sinh mới mỗi lần đọc, hết hạn 15 phút — KHÔNG lưu (xem §5.2.1)
    String rejectionReason,
    Instant submittedAt, Instant reviewedAt, Instant createdAt, Instant updatedAt
) {}
```

### 8.3. Repository Interfaces

```java
public interface BookingRepository extends JpaRepository<Booking, UUID> {
    List<Booking> findBySchoolRepresentativeProfileId(UUID profileId);
    List<Booking> findBySalesStaffProfileId(UUID salesProfileId);
    List<Booking> findByStatus(BookingStatus status);

    // Hàng đợi Sales Staff: booking đã claim bởi actor này HOẶC chưa ai claim.
    // KHÔNG có quy tắc gán/routing tự động (round-robin, khu vực...) — bất kỳ Sales
    // Staff nào cũng có thể claim booking PENDING chưa ai nhận. Xem EDS-000 §2 ghi
    // chú BR-49. Nếu chỉ dùng findBySalesStaffProfileId(actorId), booking mới
    // (salesStaffProfileId=null) không bao giờ match được — bug đã phát hiện khi
    // implement, xem TDD-001 §2.
    @Query("SELECT b FROM Booking b WHERE b.salesStaffProfileId = :salesStaffProfileId OR b.salesStaffProfileId IS NULL")
    List<Booking> findBySalesStaffProfileIdOrUnclaimed(@Param("salesStaffProfileId") UUID salesStaffProfileId);
}

public interface BookingVersionRepository extends JpaRepository<BookingVersion, UUID> {
    List<BookingVersion> findByBooking_IdOrderByVersionNoDesc(UUID bookingId);
    Optional<BookingVersion> findByBooking_IdAndStatus(UUID bookingId, BookingVersionStatus status); // active version, BR-10
    List<BookingVersion> findByStatusAndProposalValidUntilBefore(BookingVersionStatus status, LocalDate date); // scheduled expire job
}

public interface ContractRepository extends JpaRepository<Contract, UUID> {
    List<Contract> findByBookingVersion_Id(UUID bookingVersionId);
    boolean existsByBookingVersion_IdAndStatusIn(UUID bookingVersionId, List<ContractStatus> statuses); // ADR-04 §4
}

public interface BookingStatusHistoryRepository extends JpaRepository<BookingStatusHistory, UUID> {
    List<BookingStatusHistory> findByBooking_IdOrderByOccurredAtAsc(UUID bookingId); // BR-118, timeline UI
}
```

---

## 9. API Specification

### 9.1. Endpoints Table

| Method    | Path                                       | Permission           | Roles                                                                   |
| --------- | ------------------------------------------ | -------------------- | ----------------------------------------------------------------------- |
| `POST`  | `/api/v1/bookings`                       | `BOOKING_MANAGE` \| `TOUR_REQUEST_CREATE` | SchoolRep (own), Sales (thay mặt) |
| `GET`   | `/api/v1/bookings`                       | *(auth + scope BR-49)* | SchoolRep own · Sales assigned+unclaimed · TM/Admin all |
| `GET`   | `/api/v1/bookings/:id`                   | `BOOKING_VIEW_OWN` | Scoped theo BR-49                                                       |
| `PATCH` | `/api/v1/bookings/:id/claim`             | `BOOKING_MANAGE`   | Sales — nhận việc                                                    |
| `PATCH` | `/api/v1/bookings/:id/decline`           | `BOOKING_MANAGE`   | Sales — từ chối + reassign (MỚI)                                    |
| `PATCH` | `/api/v1/bookings/:id/record-rejection`  | `BOOKING_MANAGE`   | Sales — ghi hộ trường từ chối, offline (MỚI)                       |
| `PATCH` | `/api/v1/bookings/:id/cancel`            | *(auth + scope)*   | SchoolRep own · Sales · TM                                            |
| `POST`  | `/api/v1/bookings/:id/versions`          | `BOOKING_MANAGE`   | Sales                                                                  |
| `GET`   | `/api/v1/bookings/:id/proposal-template` | `BOOKING_MANAGE`   | Sales — prefill từ tour package (MỚI)                               |
| `PATCH` | `/api/v1/booking-versions/:id/accept`    | `hasRole('SCHOOL_REPRESENTATIVE')`  | SchoolRep own                                       |
| `PATCH` | `/api/v1/booking-versions/:id/reject`    | `hasRole('SCHOOL_REPRESENTATIVE')`  | SchoolRep own                                       |
| `POST`  | `/api/v1/booking-versions/:id/contracts` | `CONTRACT_MANAGE`  | Sales — tạo DRAFT từ template `{contractTemplateId?, content?}`      |
| `PATCH` | `/api/v1/contracts/:id/clauses`          | `CONTRACT_MANAGE`  | Sales — sửa câu chữ clause khi DRAFT (MỚI)                          |
| `PATCH` | `/api/v1/contracts/:id/submit-review`    | `CONTRACT_MANAGE`  | Sales — gửi TM duyệt nội dung (auto-approve nếu khớp template)      |
| `PATCH` | `/api/v1/contracts/:id/approve`          | `CONTRACT_APPROVE` | TM — PENDING_REVIEW→APPROVED_FOR_SIGNING                             |
| `PATCH` | `/api/v1/contracts/:id/reject`           | `CONTRACT_APPROVE` | TM — →DRAFT + rejectionReason                                        |
| `PATCH` | `/api/v1/contracts/:id/signed-file`      | `CONTRACT_MANAGE` \| `hasRole('SCHOOL_REPRESENTATIVE')` | đính scan đã ký (chỉ khi APPROVED_FOR_SIGNING) → SIGNED |
| `PATCH` | `/api/v1/contracts/:id/finalize`         | `CONTRACT_MANAGE`  | Sales — SIGNED → booking CONFIRMED + seed Operation Plan (MỚI)      |
| `GET`   | `/api/v1/contracts/:id`                  | *(auth + scope)*   | Scoped                                                                 |
| `GET`   | `/api/v1/contracts/:id/export`           | *(public)*         | trả file `.doc` (không bọc ApiResponse)                             |
| `GET`   | `/api/v1/booking-versions/:id/contract`  | *(auth + scope)*   | hợp đồng active của version                                         |
| `GET`   | `/api/v1/bookings/:id/history`           | *(auth + scope)*   | BR-118 timeline (đọc AuditLog)                                        |
| `GET`   | `/api/v1/bookings/:id/versions/active` · `/versions` | *(auth + scope)* | `findActiveOrLatest` / tất cả version               |
| `GET`   | `/api/v1/contracts?status=`              | `CONTRACT_APPROVE` | TM queue (default `PENDING_REVIEW`)                                  |

> **Phân quyền thật = PERMISSION-based** (`@PreAuthorize("hasAuthority('<PERMISSION>')")`, `@EnableMethodSecurity`) — ghi chú cũ "chỉ dùng hasRole, không seed permission" đã LỖI THỜI. Permission seed qua Role & Permission (admin). Endpoint không có `@PreAuthorize` chỉ yêu cầu đăng nhập + scope BR-49 trong service. `GET /bookings/performance` **chưa implement**.

### 9.2. Request/Response mẫu

#### `POST /api/v1/bookings`

```json
{
  "tourPackageId": "uuid-package",
  "expectedStudentCount": 80,
  "targetGrade": "Lớp 4",
  "desiredTourDate": "2026-09-15",
  "specialRequirements": "Cần 3 giáo viên đi kèm, xe lăn cho 1 học sinh"
}
```

**201 Created:**

```json
{
  "success": true,
  "message": "Booking created successfully",
  "data": { "id": "uuid-booking", "status": "PENDING", "expectedStudentCount": 80, "createdAt": "2026-07-02T08:00:00Z" },
  "timestamp": "2026-07-02T08:00:00Z"
}
```

#### `POST /api/v1/bookings/:id/versions`

```json
{
  "numberOfStudents": 80,
  "numberOfTourGuides": 3,
  "numberOfTrackers": 5,
  "pricePerStudent": 850000,
  "depositAmount": 20400000,
  "paymentDueDate": "2026-07-31",
  "proposalValidUntil": "2026-07-15",
  "paymentTerms": "30% đặt cọc, 70% trước ngày khởi hành 7 ngày"
}
```

**409 Conflict (BR-10 violation):**

```json
{
  "success": false,
  "code": "BKG_PROPOSAL_ALREADY_ACTIVE",
  "message": "An active proposal already exists for this booking",
  "status": 409,
  "timestamp": "2026-07-02T08:00:00Z"
}
```

#### `PATCH /api/v1/contracts/:id/approve` (Sales Staff gọi nhầm — BR-12)

**HTTP 200, body status 403** (convention `GlobalExceptionHandler`):

```json
{
  "success": false,
  "code": "BKG_ACCESS_DENIED",
  "message": "You do not have permission to approve contracts",
  "status": 403,
  "timestamp": "2026-07-02T08:00:00Z"
}
```

---

## 11. Quy trình Triển khai Backend

### 11.1. Prerequisites

- [x] ADR-02/03/04 đã Accepted (đã có sẵn)
- [x] **Migration reference** `database/sql-reference/V17__booking_and_versions.sql` — đã tạo, thay thế `V13__tour_request_and_booking.sql` + `V14__seed_trb_role_permissions.sql` (mô hình `TourRequest` cũ). Thuần tuý tài liệu mô tả schema — dự án không có công cụ migration tự động, Hibernate `ddl-auto:update` tự tạo bảng từ JPA entity.
- [x] **~~AccountPermission enum + DB permission seed~~ — ĐÃ ĐỔI HƯỚNG khi implement.** Phát hiện `RolePermissionService` (map tĩnh) là code chết, không được dùng ở đâu; cơ chế phân quyền thật là JWT `roles` claim (1 role/account) → Spring Security `ROLE_*` authority. Controller mới nhất trong codebase (`AdminSchoolRepresentativeApprovalController`) dùng `@PreAuthorize("hasRole('ADMIN')")` cấp method, không dùng `SecurityConfig` path-matcher tập trung. Booking controllers đã theo đúng pattern này (`@PreAuthorize("hasRole('SCHOOL_REPRESENTATIVE')")` v.v. — xem `controller/Booking*Controller.java`), **không cần** thêm hằng số vào `AccountPermission` enum hay seed bảng `permissions`/`role_permissions`.
- [x] `messages.properties` + `messages_vi.properties` — đã bổ sung 13 mã lỗi `BKG_*` (EDS-000 §10).
- [x] Bổ sung `SchoolRepresentativeProfileRepository.findByAccount_Id`, tạo mới `SalesStaffProfileRepository`, `TourManagerProfileRepository` (identity feature — trước đó chưa có cách resolve accountId→profileId cho 2 role này) — dùng bởi `BookingActorResolver`.
- [x] Xác nhận vai trò `TOUR_MANAGER` đã tồn tại trong Identity module — `TourManagerProfile.java` entity đã có sẵn trong codebase.
- [ ] **BLOCKED — cần môi trường có Postgres thật:** Security test (`@PreAuthorize` qua MockMvc) và Integration test (`@SpringBootTest` full flow) chưa viết được — `application.yml` yêu cầu `POSTGRES_URL` không có default/H2 fallback, không có Testcontainers, sandbox hiện tại không có DB chạy. Ngoài ra phát hiện bug có sẵn không liên quan: các `@WebMvcTest` hiện tại (vd `AdminSchoolRepresentativeApprovalControllerTest`) thiếu `@Import(CustomErrorResponseWriter.class)` nên fail độc lập với booking — cần Tech Lead xác nhận trước khi viết thêm test cùng kiểu.

**Thay đổi phát sinh sau khi tài liệu này được duyệt lần đầu (chưa có ở bản gốc §5–§9):**

- [x] `Booking.tourPackageId` đổi thành optional (yêu cầu bổ sung: cho phép tạo booking không cần chọn tour package có sẵn) — xem §5.2.1.
- [x] `Contract.signedImageUrl` (String) → `signedDocumentId` (UUID, tham chiếu `DocumentMetadata`) — xem §5.2.1. **ADR-04 cần amendment note tương ứng** (đã thêm — xem `03-Design/ADR/ADR-04.md`).
- [x] Thêm mã lỗi thứ 14 `BKG_PROFILE_NOT_FOUND` (409) — `BookingActorResolver` chặn sớm khi account bị đổi role thủ công trong DB không có profile tương ứng, tránh NPE — xem EDS-000 §10, §8.1.1.
- [x] **Bug fix quan trọng — hàng đợi Sales Staff:** `findAll()` ban đầu chỉ query `salesStaffProfileId = actorProfileId`, không bao giờ trả về booking chưa ai claim (`salesStaffProfileId IS NULL`) → không Sales Staff nào thấy được booking mới để claim. Đã fix bằng `BookingRepository.findBySalesStaffProfileIdOrUnclaimed()` — xem §8.3, EDS-000 §2 (ghi chú BR-49), TDD-001 §2.
- [x] Bổ sung 3 GET endpoint còn thiếu so với đặc tả ban đầu (phát hiện khi build UI thật): `GET /bookings/:id/history` (BR-118 timeline), `GET /bookings/:id/versions/active` (`findActiveOrLatest`), `GET /contracts?status=` (Tour Manager "Pending Contracts" queue) — xem §9.1.
- [x] `ContractResponse` bổ sung field `bookingId` (cần cho `ConfirmTourInstancePage` đi từ Contract ngược lên Booking mà không cần thêm 1 round-trip API).
- [ ] `CreateBookingRequest.schoolRepresentativeProfileId` (dùng khi Sales Staff tạo booking thay mặt trường, UC-SAL-01) hiện là UUID nhập tay ở FE do module Tour Package/School Management chưa có UI chọn trường — cần theo dõi khi module đó hoàn thiện.
- [x] **Redesign quan trọng — tách `upload()` thành `createDraft()` + `attachSignedFile()` (ADR-04 Amendment 2), phát hiện khi test với DB thật:** `upload()` ban đầu bắt buộc có file PDF ngay từ đầu, không khớp quy trình thật "sinh nội dung → in → ký tay → scan → đính kèm" (mục tiêu gốc của `Contract.content`/`ContractTemplate` theo ADR-04 §4 và cả 2 bản ERD `erd_v0`/`erd_v1`). Đã tách API thành 2 bước — xem ADR-04 Amendment 2, §6.3, §8.1, §9.1.
- [x] Nối `AwsS3ContractStorageService.generatePresignedGetUrl()` (tồn tại từ đầu nhưng chưa từng được gọi) vào `ContractResponse.signedFileUrl` — trước đó file lên S3 thành công nhưng không có cách nào cho FE xem/tải lại (`ContractReviewPage` chỉ có khung xem trước PDF dạng placeholder tĩnh từ `ui_prototype`, chưa nối logic thật). Đã sửa cả 2 phía.
- [x] **Bug fix quan trọng — `LazyInitializationException` khi xem Contract:** `ContractServiceImpl.findById()`/`findByStatus()` thiếu `@Transactional`, trong khi `toResponse()` cần truy cập `contract.getBookingVersion().getBooking()` (lazy 2 tầng) — ném exception ngoài môi trường test Mockito (mock không mô phỏng session Hibernate thật nên 40+ unit test không bắt được). Đã thêm `@Transactional(readOnly = true)`.
- [x] Thêm mã lỗi thứ 15, 16: `BKG_CONTRACT_NOT_DRAFT` (409), `BKG_TEMPLATE_NOT_FOUND` (404) — xem EDS-000 §10.

**Đợt cải tiến 2 (2026-07-06, theo phản hồi khi test thật):**

- [x] **Redesign đề xuất (BookingVersion):** bỏ `paymentDueDate`/`proposalValidUntil` (không có trong `erd_v1`), đổi `paymentTerms` → `otherInfo` ("thông tin khác" — giá bao gồm/không bao gồm...), thêm `depositPercent` (đặt cọc nhập theo %, `depositAmount` tính server-side = giá × số HS × %/100), thêm `numberOfVehicles`/`vehicleType`. Bỏ scheduled job `expireOverdueProposals` (phụ thuộc `proposalValidUntil` đã bỏ) + repo method tương ứng. Migration reference `V19__proposal_redesign_drop_legacy_version_columns.sql` (drop cột NOT NULL cũ — ddl-auto không tự drop).
- [x] **Activity trong đề xuất:** `CreateProposalRequest.itineraryItems` (activityId + startDatetime optional) → lưu `BookingItineraryItem`; `BookingVersionResponse.itineraryItems` resolve tên activity + destination (đọc cross-context vào `management.activity`). FE `CreateProposalPage` cho phép chọn activity có sẵn HOẶC tạo mới inline (`POST /activities`, chọn destination), prefill số HS từ booking, ô auto-tính tiền cọc.
- [x] **Xem lại các phiên bản đề xuất đã gửi:** `GET /api/v1/bookings/:id/versions` (tất cả version, mới nhất trước) + hiển thị trong tab Đề xuất (Sales).
- [x] **`Booking.displayName`** (BookingResponse): tên trường + tối đa 2 destination nổi bật từ đề xuất mới nhất (null-safe: chỉ tên trường khi chưa có đề xuất). `findById`/`findAll` chuyển `@Transactional(readOnly=true)` để đọc lazy School.
- [x] **Bug hiển thị hợp đồng:** thêm `GET /api/v1/booking-versions/:id/contract` (hợp đồng active của version) — tab Hợp đồng giờ hiển thị hợp đồng thật thay vì đoán theo status.
- [x] **TẠM THỜI skip duyệt Tour Manager + tạo Operation Plan:** thêm `PATCH /api/v1/contracts/:id/finalize` — sau khi đính kèm bản đã ký, Sales Staff hoàn tất: contract → APPROVED, booking `ACCEPTED → CONFIRMED` (rule state-machine riêng cho SALES_STAFF, không đụng rule TOUR_MANAGER cũ), tạo `OperationPlan` stub (`management/operationplan`, bảng `operation_plans`) để module Tour Operations sau này hook vào (BR-30/31). Bỏ rule tạm này = khôi phục duyệt của TM.
- [x] Thêm mã lỗi FE grade tự do (bỏ giới hạn Khối 1-5); bỏ toàn bộ note BR hiển thị trên UI; sắp xếp danh sách booking theo `createdAt` giảm dần; nhãn trạng thái tiếng Việt trong tab Lịch sử.

> **⚠ Cần chạy trên DB dev:** `V18` (dọn cột `tour_request_id`/`school_id`/`academic_year` + CHECK cũ) và `V19` (drop `payment_due_date`/`proposal_valid_until`/`payment_terms`) — ddl-auto:update KHÔNG tự drop cột/constraint cũ.

**Vấn đề ghi nhận, CHƯA xử lý (2026-07-12 — phát hiện khi nhập đề xuất thật):**

- [x] **Nhiều loại xe trong một chuyến:** ĐÃ implement (2026-07-13) — bảng con `booking_version_vehicles` + `CreateProposalRequest.vehicles[]` + placeholder `{{danh_sach_xe}}`; 2 cột cũ giữ lại (deprecated, server tự tổng hợp). SQL tay `V34__booking_version_vehicles.sql`. Xem `03-Design/ADR/ADR-BOOKING-multiple-vehicle-types-in-proposal.md` (Accepted).
- [ ] **Roster × Booking:** thời điểm thu danh sách học sinh (đề xuất gate theo `CONFIRMED`) + lớp ánh xạ sang operation plan — thảo luận liên nhóm tại `03-Design/ADR/ADR-BOOKING-roster-and-operation-plan-01.md` (Proposed).

### 11.2. Package Structure

```
05-development/ventourkid-api/src/main/java/com/ventourkids/
└── features/
    └── booking/                              ← scaffold có sẵn, hiện rỗng
        ├── entity/
        │   ├── Booking.java, BookingStatus.java
        │   ├── BookingVersion.java, BookingVersionStatus.java
        │   ├── BookingItineraryItem.java, BookingAdditionalItem.java
        │   ├── Contract.java, ContractStatus.java, ContractTemplate.java
        │   ├── BookingStatusHistory.java
        │   └── Transaction.java, TransactionType.java   [Preliminary — §5.2]
        ├── dto/
        │   ├── CreateBookingRequest.java, BookingResponse.java, BookingFilter.java
        │   ├── CreateProposalRequest.java, BookingVersionResponse.java
        │   └── ContractResponse.java, BookingPerformanceStat.java
        ├── repository/
        │   ├── BookingRepository.java, BookingVersionRepository.java
        │   ├── ContractRepository.java, BookingStatusHistoryRepository.java
        │   └── ...
        ├── service/
        │   ├── BookingService.java (interface) / BookingServiceImpl.java
        │   ├── BookingVersionService.java / BookingVersionServiceImpl.java
        │   ├── ContractService.java / ContractServiceImpl.java
        │   └── BookingStateMachine.java / BookingStateMachineImpl.java   ← ADR-03 §4
        ├── controller/
        │   ├── BookingController.java, BookingVersionController.java, ContractController.java
        ├── event/
        │   └── BookingConfirmedEvent.java, ... (EDS-000 §5)
        └── mapper/
            └── BookingMapper.java, ... (Entity ↔ DTO, MapStruct hoặc thủ công theo convention hiện có)
```

### 11.3. Implementation Steps (tóm tắt)

1. Tạo enum + entity theo §5.3, verify cột `booking_additional_items` với ERD trước (§5.2).
2. Implement `BookingStateMachineImpl` với transition table §4 ADR-03 — viết unit test đầy đủ TRƯỚC (xem `KTBMS-BOOKING-TDD-001_Backend.md`).
3. Implement `BookingServiceImpl`, `BookingVersionServiceImpl`, `ContractServiceImpl` — mỗi service gọi `BookingStateMachine.transition()` cho mọi thay đổi status, không tự ý update status trực tiếp.
4. Implement scheduled job `expireOverdueProposals()` (`@Scheduled(cron = "0 0 * * * *")`, chạy hàng giờ) — quét `booking_versions` `status=SENT AND proposalValidUntil < today`.
5. Cấu hình `AccountPermission`, `SecurityConfig`, `messages.properties`.
6. Verify: `curl -X GET https://localhost:8080/api/v1/bookings` → 200 (sau khi có JWT hợp lệ).

### 11.4. Deployment Checklist

- [x] Toàn bộ transition trong `BookingStateMachine` có unit test PASS (Red-Green-Refactor, xem TDD-001 §6.1 Red Gate) — 41/41 test GREEN (`BookingStateMachineImplTest` 17, `BookingServiceImplTest` 10, `BookingVersionServiceImplTest` 7, `ContractServiceImplTest` 7).
- [ ] `BookingStatusHistory` sinh đúng 1 record mỗi transition (kiểm tra thủ công qua `GET /bookings/:id` rồi query DB)
- [ ] File hợp đồng upload thành công tới Cloudinary/S3, KHÔNG có byte[] trong bảng `contracts`
- [ ] Error rate < 1% trong 10 phút đầu sau deploy

---

## 12. Rollback & Incident Runbook

### 12.1. Điều kiện kích hoạt Rollback

| Điều kiện                                                                                 | Ngưỡng           | Người quyết định |
| -------------------------------------------------------------------------------------------- | ------------------ | --------------------- |
| `BookingStateMachine` cho phép transition sai (vi phạm BR-117) phát hiện ở production | Bất kỳ case nào | Tech Lead             |
| `BookingVersion.status=ACCEPTED` bị UPDATE (vi phạm BR-112)                              | Bất kỳ case nào | Tech Lead             |
| Error rate tăng đột biến                                                                 | > 5% trong 5 phút | On-call               |

### 12.2. Rollback Procedure

```bash
# Hibernate ddl-auto:update không có migration để revert tự động —
# nếu entity mới gây lỗi schema, cần disable module qua feature flag
# hoặc revert code deploy (kubectl rollout undo / re-deploy version cũ)
kubectl rollout undo deployment/ventourkid-api
kubectl rollout status deployment/ventourkid-api
curl -X GET https://<host>/api/v1/health
```

### 12.3. Post-Incident Review

Theo template chung `00-Policy/PHASE-3_EDS.md` §12.4 — không lặp lại ở đây.

---

*EDS-001 Backend v1.0 — Booking Feature, tạo 2026-07-02, hiện thực hoá ADR-02/03/04.*
