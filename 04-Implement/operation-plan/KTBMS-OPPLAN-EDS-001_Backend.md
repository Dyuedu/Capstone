# KTBMS-OPPLAN-EDS-001 — Backend Specification
# Operation Plan Creation and Roster Sync Flow

| Field | Value |
|-------|-------|
| **Document ID** | `KTBMS-OPPLAN-EDS-001` |
| **Version** | `1.0` |
| **Date** | `2026-07-13` |
| **Status** | `Draft` |
| **Document Owner** | `DuyHV` |
| **Author** | `Codex — AI-assisted engineering agent` |
| **Reviewed by** | `[ ] Tech Lead — Pending` |
| **DPO Sign-off** | `[ ] Pending — child roster/tracking-adjacent PII flow` |
| **Approved by** | `[ ] Principal Architect — Pending` |
| **Last Review** | `2026-07-13` |
| **Based on EDS** | `v2.0` |

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-07-13 | Codex — AI-assisted | Tạo tài liệu lần đầu cho operation plan creation + roster sync flow |
| 2026-07-19 | Claude (AI-assisted) | Đánh dấu phần LỖI THỜI sau V37/V38: bảng `operation_plan_students` đã bị DROP (roster gắn thẳng `operation_plan_id`); state machine chuyển sang bộ §3.4 (xem EDS-002); rule skip-TM đang được gỡ (businessflow Q4). Nội dung gốc giữ lại làm lịch sử. |
| 2026-07-29 | Claude (AI-assisted) | Plan core NAY đã code đầy đủ (EDS-002 v2.0). Cập nhật banner: mô hình xếp học sinh là **`operation_vehicle_rosters`** (xếp vào XE, audit-preserving) — cột `operation_group_id`/bảng `operation_groups` **chưa từng được tạo**. Phần "tạo plan stub + gate roster CONFIRMED" của tài liệu này vẫn đúng. |

---

> ⚠ **CẬP NHẬT HIỆN TRẠNG (cập nhật 2026-07-29) — đọc trước khi dùng tài liệu này.** Tài liệu này đặc tả đúng phần **tạo plan stub + gate roster CONFIRMED** (đã code 🟢, vẫn hợp lệ). Nhưng 3 điểm đã **lỗi thời** so với code hiện tại — chi tiết & thiết kế đúng nằm ở **`KTBMS-OPPLAN-EDS-002_Backend.md` v2.0** và **`KTBMS-OPPLAN-EDS-000_Overview` §2 (F2)**:
> 1. **`operation_plan_students` KHÔNG còn tồn tại** — V37 đã DROP; roster gắn thẳng `booking_roster_students.operation_plan_id`, **xếp học sinh vào XE qua bảng `operation_vehicle_rosters`** (KHÔNG có `operation_group_id`/`operation_groups`). Mọi chỗ nhắc `operation_plan_students` bên dưới (class diagram §5.1, SQL §5.2, sequence §6.2, repo §8.2) là mô hình CŨ.
> 2. **State machine** `PENDING_PLANNING/IN_REVIEW/APPROVED/LOCKED` (§6.3) đã được thay bằng bộ 8 trạng thái §3.4 (thêm PLANNING/READY/IN_PROGRESS/COMPLETED/CANCELLED; `LOCKED`→`READY`). Lịch sử transition dùng `AuditLog` chung.
> 3. **Rule tạm "Sales finalize skip-TM"** (nhắc ở §9/§16) đã được gỡ theo businessflow Q4 (thay bằng routing duyệt ADR-ALT-02).

---

## 1. Tổng quan Module

| Field | Value |
|-------|-------|
| **Module Name** | `Operation Plan Creation and Roster Sync` |
| **Bounded Context** | `Tour Operations & Resource Management` with upstream `Booking` and `Roster` |
| **Data Classification** | `Sensitive-PII adjacent` — mapping references child roster rows but does not copy encrypted PII |
| **Compliance Scope** | `Nghị định 13/2023/NĐ-CP`, child data minimization, BR-65 audit |
| **Upstream Dependencies** | `BookingService`, `ContractService`, `RosterImportService`, `BookingRosterStudentRepository` |
| **Downstream Consumers** | `ParentTripLinkService`, `Tracking`, `Attendance`, `Media`, `Operation Planning UI` |
| **Tech Stack** | Java 17, Spring Boot, Spring Data JPA/Hibernate, PostgreSQL/Supabase schema, Maven, React/Vite frontend consumers |

This module guarantees that every confirmed booking has exactly one `operation_plans` row and that every successful roster import creates or updates the corresponding `operation_plan_students` mapping.

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Requirement ID | Loại | Mô tả yêu cầu | Thành phần Code | Compliance Target | ADR liên quan |
|----------------|------|---------------|-----------------|-------------------|---------------|
| `BR-13` | BR | Tour instance confirm requires accepted proposal and approved contract prerequisites | `BookingServiceImpl.confirm()` | Contract governance | `ADR-10` |
| `BR-30` | BR | Operation plan only for confirmed tour instance | `OperationPlanService.ensureForConfirmedBooking()` | Data integrity | `ADR-10` |
| `BR-31` | BR | Plan must later include itinerary, vehicle, guide, attendance list before review | `operation_plans`, future plan-detail services | Operational readiness | `ADR-10` |
| `BR-55` | BR | Final student count confirmed before plan lock | `operation_plan_students` sync foundation | Child safety / operations | `ADR-10` |
| `BR-65` | BR | Sensitive record modifications must be audited | `RosterAuditService`, future `OperationPlanRosterSyncAudit` | Auditability | `ADR-10` |
| `BR-117` | BR | Booking status transitions must be sequential | `BookingStateMachineImpl` | State integrity | `ADR-03`, `ADR-10` |
| `BR-118` | BR | Booking status history must be maintained | `BookingStatusHistoryRepository` | Auditability | `ADR-03`, `ADR-10` |
| `UC-OPS-02` | US | Create Operation Plan | `OperationPlanService` | Operations handoff | `ADR-10` |
| `UC-SCH-03` | US | Upload Student Roster | `RosterImportService`, `OperationPlanRosterSyncService` | Child roster privacy | `ADR-10` |
| `UC-TM-07` | US | Confirm Tour Instance | `BookingServiceImpl.confirm()` | Contract-to-ops handoff | `ADR-10` |

---

## 3. Architecture Decision Records (ADR)

### ADR-10 — Operation Plan Creation and Roster Sync Flow

| Field | Value |
|-------|-------|
| **Status** | `Proposed` |
| **Deciders** | `DuyHV`, `GiapPQ pending`, `Codex AI-assisted` |
| **Date** | `2026-07-13` |
| **Supersedes** | `N/A` |

#### Bối cảnh

Before this change, code created `OperationPlan` in the temporary `ContractServiceImpl.finalizeSignedContract()` path but not in `BookingServiceImpl.confirm()`. The implemented flow closes this gap and makes operation plan creation an invariant of the `CONFIRMED` booking transition.

#### Các phương án đã xem xét

| Phương án | Mô tả | Ưu điểm | Nhược điểm |
|-----------|-------|----------|------------|
| A | Keep plan creation only in contract finalize | Minimal change | Misses Tour Manager confirm path |
| B | Create plan from roster import | Self-healing | Roster owns an Ops invariant |
| C | Centralize idempotent ensure service and call from all confirm paths | Correct invariant, retry-safe | Requires service/test changes |

#### Quyết định

Choose **C**. `OperationPlanService.ensureForConfirmedBooking()` is the single creation path; roster sync consumes the plan.

#### Hệ quả

**Tích cực:**
- Exactly one plan per confirmed booking.
- Roster sync can reliably insert `operation_plan_students`.
- Parent/tracking authorization has a stable operation-plan scope.

**Tiêu cực / Trade-offs:**
- Existing `createForConfirmedBooking()` signature should be changed or deprecated.
- Confirm flow tests must be updated.

**Compliance Impact:**
- Keeps roster PII in the roster table only.
- Adds auditable mapping between child roster and tour operations.

---

## 4. Non-Functional Requirements & SLA

### 4.1. Performance & Availability

| Category | Requirement | Target SLA | Measurement Method | Compliance Basis |
|----------|-------------|------------|---------------------|------------------|
| Latency | `ensureForConfirmedBooking` | p99 `< 100ms` with warm DB | Unit + integration test timing | — |
| Latency | Roster sync after import | `<= 2s` for 500 roster rows | Integration/performance test | Child safety ops readiness |
| Availability | Confirm-to-plan handoff | Same as core API | API monitor | BR-30 |

### 4.2. Data Integrity & Retention

| Category | Requirement | Target | Verification Method | Compliance Basis |
|----------|-------------|--------|---------------------|------------------|
| Uniqueness | One plan per booking | `operation_plans.booking_id` unique | DB constraint + test | BR-30 |
| Idempotency | Repeated ensure call returns same plan | No duplicate row | Service test | BR-30 |
| Roster sync | One mapping per plan/student | Unique `(operation_plan_id, roster_student_id)` | DB constraint + test | BR-55 |
| Retention | PII stays in roster table | No PII copied into `operation_plan_students` | JPA/schema test | NĐ 13 minimization |

### 4.3. Security

| Category | Requirement | Target | Verification Method | Compliance Basis |
|----------|-------------|--------|---------------------|------------------|
| Access control | Plan creation only from trusted booking service paths | No public create endpoint for stub | Controller scan/test | BR-30 |
| Privacy | Sync must not log raw roster PII | PII-free logs/audit | Log inspection | BR-65 |
| Authorization | Parent tracking later requires trip link + registered plan student | No direct parent-child bypass | Service tests | ADR-10 |

---

## 5. Static Modeling

### 5.1. Class Diagram (PlantUML)

```plantuml
@startuml OperationPlanCreation_ClassDiagram
skinparam classAttributeIconSize 0
skinparam backgroundColor #FAFAFA

enum BookingStatus {
  ACCEPTED
  CONTRACT_UPLOADED
  CONTRACT_APPROVED
  CONFIRMED
}

enum OperationPlanStatus {
  PENDING_PLANNING
  IN_REVIEW
  APPROVED
  LOCKED
}

enum OperationPlanStudentParticipationStatus {
  REGISTERED
  WITHDRAWN
}

class Booking {
  + id: UUID
  + status: BookingStatus
}

class BookingVersion {
  + id: UUID
  + booking: Booking
}

class OperationPlan {
  + id: UUID
  + bookingId: UUID
  + bookingVersionId: UUID
  + status: OperationPlanStatus
  + createdAt: Instant
  + updatedAt: Instant
}

class BookingRosterStudent {
  + id: UUID
  + bookingId: UUID
  + rosterStatus: RosterStatus
  + rosterIdentityHash: String
}

class OperationPlanStudent {
  + id: UUID
  + operationPlanId: UUID
  + rosterStudentId: UUID
  + participationStatus: OperationPlanStudentParticipationStatus
  + groupId: UUID?
}

interface OperationPlanService {
  + ensureForConfirmedBooking(bookingId: UUID, bookingVersionId: UUID): OperationPlan
}

class OperationPlanServiceImpl
class OperationPlanRosterSyncService
interface OperationPlanRepository
interface OperationPlanStudentRepository

OperationPlanServiceImpl ..|> OperationPlanService
OperationPlanServiceImpl --> OperationPlanRepository
OperationPlanRosterSyncService --> OperationPlanRepository
OperationPlanRosterSyncService --> OperationPlanStudentRepository
OperationPlanRosterSyncService --> BookingRosterStudent
Booking "1" --> "0..1" OperationPlan : booking_id unique
OperationPlan "1" --> "many" OperationPlanStudent
BookingRosterStudent "1" --> "0..1" OperationPlanStudent
@enduml
```

### 5.2. Data Structure (PostgreSQL/JPA)

> ⚠ **LỖI THỜI:** khối SQL dưới đây mô tả `operation_plan_students` — bảng này **đã bị DROP ở V37**. Schema đúng hiện tại: `booking_roster_students.operation_plan_id` (roster gắn thẳng plan) + xếp học sinh vào **xe** qua bảng `operation_vehicle_rosters` (KHÔNG có `operation_group_id`/`operation_groups`). Giữ khối cũ làm lịch sử; **dùng EDS-002 §2 v2.0 cho schema hiện hành.**

Current schema (~~cũ, tham khảo~~):

```sql
operation_plans(
  id uuid primary key,
  booking_id uuid not null unique,
  booking_version_id uuid,
  status varchar(40) not null,
  created_at timestamptz not null,
  updated_at timestamptz not null
);

operation_plan_students(
  id uuid primary key,
  operation_plan_id uuid not null references operation_plans(id) on delete cascade,
  roster_student_id uuid not null references booking_roster_students(id) on delete cascade,
  participation_status varchar(32) not null default 'REGISTERED',
  group_id uuid,
  created_at timestamptz not null,
  updated_at timestamptz not null,
  unique(operation_plan_id, roster_student_id)
);
```

Required repository additions:

- `OperationPlanRepository.findByBookingId(UUID bookingId)` already exists.
- Add `OperationPlanStudentRepository.findByOperationPlanId(UUID operationPlanId)`.
- Add `OperationPlanStudentRepository.findByOperationPlanIdAndRosterStudentId(UUID operationPlanId, UUID rosterStudentId)`.
- Add bulk query for active roster rows by booking in `BookingRosterStudentRepository`.

---

## 6. Dynamic Modeling

### 6.1. Sequence Diagram — Booking Confirm Creates Plan

```plantuml
@startuml OPPlan_Confirm_HappyPath
actor "Sales Staff / Tour Manager" as Actor
participant "ContractServiceImpl / BookingServiceImpl" as BookingSvc
participant "BookingStateMachineImpl" as FSM
participant "BookingRepository" as BookingRepo
participant "OperationPlanService" as PlanSvc
participant "OperationPlanRepository" as PlanRepo
database "PostgreSQL" as DB

Actor -> BookingSvc : finalizeSignedContract() or confirm()
BookingSvc -> FSM : transition(... TOUR_CONFIRMED ...)
FSM --> BookingSvc : Booking.status = CONFIRMED
BookingSvc -> BookingRepo : save(booking)
BookingSvc -> PlanSvc : ensureForConfirmedBooking(bookingId, bookingVersionId)
PlanSvc -> PlanRepo : findByBookingId(bookingId)
alt existing plan
  PlanRepo --> PlanSvc : OperationPlan
else missing plan
  PlanSvc -> PlanRepo : save(PENDING_PLANNING)
  PlanRepo -> DB : INSERT operation_plans
end
PlanSvc --> BookingSvc : OperationPlan
BookingSvc --> Actor : response
@enduml
```

### 6.2. Sequence Diagram — Roster Import Syncs Plan Students

```plantuml
@startuml OPPlan_RosterSync_HappyPath
actor "School Representative" as School
participant "RosterImportService" as RosterSvc
participant "BookingRosterService" as RosterRows
participant "OperationPlanRosterSyncService" as SyncSvc
participant "OperationPlanRepository" as PlanRepo
participant "OperationPlanStudentRepository" as OPSRepo
database "PostgreSQL" as DB

School -> RosterSvc : POST /bookings/{id}/rosters/import
RosterSvc -> RosterRows : updateRows/createRows
RosterSvc -> RosterSvc : resolve SUCCESS/PARTIAL_SUCCESS
RosterSvc -> SyncSvc : syncAfterSuccessfulImport(bookingId, mode)
SyncSvc -> PlanRepo : findByBookingId(bookingId)
PlanRepo --> SyncSvc : OperationPlan
SyncSvc -> DB : SELECT active booking_roster_students
SyncSvc -> OPSRepo : upsert REGISTERED mappings
SyncSvc -> OPSRepo : mark missing mappings WITHDRAWN for REPLACE mode
RosterSvc --> School : RosterImportResponse
@enduml
```

### 6.3. State Machine

> ⚠ **LỖI THỜI:** bộ trạng thái dưới đây (4 giá trị) đã được thay bằng bộ 8 trạng thái §3.4 businessflow (xem EDS-002 §3 + `ADR-OPPLAN-state-machine-and-seed`). `LOCKED` → `READY`.

```plantuml
@startuml OPPlan_StateMachine
[*] --> ABSENT : booking not confirmed
ABSENT --> PENDING_PLANNING : Booking CONFIRMED / ensureForConfirmedBooking
PENDING_PLANNING --> IN_REVIEW : Ops submits completed plan
IN_REVIEW --> APPROVED : Tour Manager approves
APPROVED --> LOCKED : Pre-tour lock / BR-36, BR-100

note right of PENDING_PLANNING
  Roster sync may create/update operation_plan_students.
  Plan details may still be incomplete.
end note

note right of LOCKED
  Roster/group/tracker changes require override + audit.
end note
@enduml
```

**Invariants:**
- No `operation_plans` row before booking reaches `CONFIRMED`.
- At most one `operation_plans` row per booking.
- `operation_plan_students` must not duplicate `(operation_plan_id, roster_student_id)`.
- Re-import must not hard-delete mapping rows that may be referenced by tracking/attendance/history.

---

## 7. Domain Event Catalog

### 7.1. Events Published

| Event Name | Trigger | Publisher | Subscriber(s) | Payload Schema | Async? |
|------------|---------|-----------|---------------|----------------|--------|
| `OperationPlanEnsured` | Plan found or created after booking confirmation | `OperationPlanServiceImpl` | Future Ops notifications | Java record or Spring event | No initially |
| `OperationPlanRosterSynced` | Roster import success/partial success sync completes | `OperationPlanRosterSyncService` | Parent/tracking readiness, audit | Java record or Spring event | No initially |

### 7.2. Events Consumed

| Event Name | Source | Handler | Action thực hiện |
|------------|--------|---------|------------------|
| `RosterImportedEvent` | `RosterAuditService` currently publishes after audit | Future listener optional | Sync can be synchronous first; async listener only after transactional boundary is clear |

---

## 8. Interface Specification

### 8.1. Service Interface

```java
public interface OperationPlanService {
    /**
     * Ensures the operation plan stub for a confirmed booking.
     * Idempotent by bookingId.
     */
    OperationPlan ensureForConfirmedBooking(UUID bookingId, UUID bookingVersionId);
}
```

```java
public class OperationPlanRosterSyncService {
    /**
     * Syncs active booking roster rows into operation_plan_students after SUCCESS/PARTIAL_SUCCESS import.
     * Must not copy raw child PII.
     */
    OperationPlanRosterSyncResult syncAfterSuccessfulImport(UUID bookingId, RosterReImportMode mode);
}
```

### 8.2. Repository Interface

```java
public interface OperationPlanRepository extends JpaRepository<OperationPlan, UUID> {
    Optional<OperationPlan> findByBookingId(UUID bookingId);
}

public interface OperationPlanStudentRepository extends JpaRepository<OperationPlanStudent, UUID> {
    List<OperationPlanStudent> findByOperationPlanId(UUID operationPlanId);
    Optional<OperationPlanStudent> findByOperationPlanIdAndRosterStudentId(UUID operationPlanId, UUID rosterStudentId);
}
```

---

## 9. API Specification

No public API is introduced for plan stub creation. Creation is an internal side effect of confirmed booking workflows.

| Method | Path | Auth Level | Required Roles | Rate Limit | Idempotent? |
|--------|------|------------|----------------|------------|-------------|
| `PATCH` | `/api/v1/bookings/{id}/confirm` | JWT Bearer | `TOUR_MANAGER` | existing booking limit | Yes for operation-plan side effect |
| `POST` | `/api/v1/contracts/{id}/finalize` | JWT Bearer | `SALES_STAFF` temporary flow | existing contract limit | Yes for operation-plan side effect |
| `POST` | `/api/v1/bookings/{bookingId}/rosters/import` | JWT Bearer | authorized school representative | existing roster limit | No; sync side effect is idempotent per plan/student |

---

## 10. Bảng mã lỗi (Error Codes)

| Code | HTTP Status | Message (EN) | Message (VI) | Trigger Condition |
|------|-------------|--------------|--------------|-------------------|
| `OPPLAN_ROSTER_SYNC_PLAN_MISSING` | 409 | Operation plan is missing for confirmed booking | Thiếu kế hoạch vận hành cho booking đã xác nhận | Sync cannot ensure/fetch plan |
| `ROSTER_BOOKING_NOT_CONFIRMED` | 409 | Roster import is only allowed after booking confirmation | Chỉ được import roster sau khi booking đã xác nhận | Roster gate rejects non-confirmed booking |

---

## 11. Quy trình Triển khai (Step-by-Step)

### 11.1. Prerequisites

- [ ] ADR-10 reviewed.
- [ ] Existing dirty schema dump reviewed separately; this EDS does not modify `scripts/supabase_backup.sql`.
- [ ] Decide whether to add migration/backfill for confirmed bookings missing plan rows.

### 11.2. Implementation Steps

#### Chặng 1 — Make plan ensure idempotent and return value

1. Change `OperationPlanService.createForConfirmedBooking(...)` to `ensureForConfirmedBooking(...)`.
2. Return existing plan if `findByBookingId` finds one.
3. Otherwise save a new plan with `PENDING_PLANNING`.
4. Keep or add a deprecated wrapper if existing callers need gradual migration.

#### Chặng 2 — Call ensure from every confirmed booking path

1. Update `ContractServiceImpl.finalizeSignedContract()` to call `ensureForConfirmedBooking`.
2. Inject `OperationPlanService` into `BookingServiceImpl`.
3. Update `BookingServiceImpl.confirm()` to find the approved/latest booking version and call `ensureForConfirmedBooking`.

#### Chặng 3 — Add roster import gate

1. Reject import unless `booking.status == CONFIRMED`.
2. Record denied audit through existing roster audit path.
3. Add tests for `ROSTER_BOOKING_NOT_CONFIRMED`.

#### Chặng 4 — Sync operation plan students

1. Add `OperationPlanStudentRepository`.
2. Add `OperationPlanRosterSyncService`.
3. After `RosterImportService` completes `SUCCESS` or `PARTIAL_SUCCESS`, call sync.
4. Sync looks up the existing plan by `booking_id`; if missing, throw `OPPLAN_ROSTER_SYNC_PLAN_MISSING`.
5. Upsert active roster rows to `REGISTERED`.
6. For `REPLACE`, mark previous mappings not present in the active roster as `WITHDRAWN`.

#### Chặng 5 — Verification

```bash
cd 05-Development/ventourkid-api
./mvnw -q -DskipTests compile
./mvnw -q -Dtest='*OperationPlan*,*RosterImport*,*BookingService*,*ContractService*' test
```

---

## 12. Rollback & Incident Runbook

### 12.1. Điều kiện kích hoạt Rollback

| Điều kiện | Ngưỡng | Người quyết định |
|-----------|--------|------------------|
| Booking confirm fails after deploy | > 1 confirmed booking error | On-call Engineer + Tech Lead |
| Duplicate or missing plan rows | Any case | Tech Lead |
| Roster import starts failing for confirmed bookings | > 5% in 10 minutes | On-call Engineer |
| Parent/tracking authorization inconsistent | Any privacy-impacting case | Tech Lead + DPO |

### 12.2. Rollback Procedure

1. Revert service code to previous version.
2. Leave created `operation_plans` rows intact; they are valid operational stubs.
3. If `operation_plan_students` sync created incorrect rows, mark bad rows `WITHDRAWN` through a corrective migration/script rather than deleting without audit.
4. Re-run booking confirm and roster import smoke tests.

### 12.3. Notification Protocol

| Thời điểm | Người nhận | Kênh | Template |
|-----------|------------|------|----------|
| Incident detected | Backend/Ops team | Project channel | `[OPPLAN] confirm/roster sync incident: <summary>` |
| PII/tracking access risk | DPO + Tech Lead | Email/project channel | `[PRIVACY] operation plan roster sync access risk` |
| Resolved | Backend/Ops team | Project channel | `[OPPLAN] incident resolved: <fix + verification>` |

---

## 13. Kịch bản Kiểm thử Chi tiết

See `KTBMS-OPPLAN-TDD-001_Backend.md`.

---

## 14. Phương pháp Xác minh

### 14.1. Database Inspection

```sql
-- one plan per confirmed booking
SELECT b.id, b.status, op.id AS operation_plan_id
FROM bookings b
LEFT JOIN operation_plans op ON op.booking_id = b.id
WHERE b.status = 'CONFIRMED';

-- no duplicated plan student mapping
SELECT operation_plan_id, roster_student_id, count(*)
FROM operation_plan_students
GROUP BY operation_plan_id, roster_student_id
HAVING count(*) > 1;

-- registered mappings only point to active roster rows
SELECT ops.id, brs.roster_status, ops.participation_status
FROM operation_plan_students ops
JOIN booking_roster_students brs ON brs.id = ops.roster_student_id
WHERE ops.participation_status = 'REGISTERED'
  AND brs.roster_status <> 'ACTIVE';
```

### 14.2. Log / Audit Verification

```bash
rg "fullName|parentPhone|dateOfBirth" 05-Development/ventourkid-api/logs
# Expected: no raw PII in operation plan sync logs
```

---

## 15. Mẫu thử thực tế (API Verification Samples)

### 15.1. Confirm Booking

```bash
curl -X PATCH "http://localhost:8080/api/v1/bookings/{bookingId}/confirm" \
  -H "Authorization: Bearer {tour_manager_jwt}"
```

Expected DB result:

```sql
SELECT booking_id, booking_version_id, status
FROM operation_plans
WHERE booking_id = '{bookingId}';
-- exactly one row, status = PENDING_PLANNING
```

### 15.2. Import Roster

```bash
curl -X POST "http://localhost:8080/api/v1/bookings/{bookingId}/rosters/import" \
  -H "Authorization: Bearer {school_rep_jwt}" \
  -F "file=@students.xlsx"
```

Expected DB result:

```sql
SELECT count(*)
FROM operation_plan_students ops
JOIN operation_plans op ON op.id = ops.operation_plan_id
WHERE op.booking_id = '{bookingId}'
  AND ops.participation_status = 'REGISTERED';
```

---

## 16. Bảng tổng hợp phân quyền (Authorization Matrix)

| Actor | Confirm booking | Ensure plan | Import roster | Sync plan students | View mapping |
|-------|-----------------|-------------|---------------|--------------------|--------------|
| `SALES_STAFF` | Temporary finalize flow only | Indirect only | No | No | No |
| `TOUR_MANAGER` | Yes | Indirect only | No | No | Yes via future Ops UI |
| `SCHOOL_REPRESENTATIVE` | No | No | Own booking only | Indirect only | No direct access to ops internals |
| `TOUR_OPERATOR_STAFF` | No | No | No | No | Future Ops planning scope |
| `PARENT` | No | No | No | No | Only via `parent_trip_links`, not direct table access |

---

## 17. AI Prompt Constraints (CASE 2.0)

1. Implement Java/Spring/JPA code in `05-Development/ventourkid-api`; do not introduce Prisma/Node patterns from the generic template.
2. Do not create a public endpoint for operation plan stub creation; the stub is created only by confirmed booking workflows.
3. Keep child PII in `booking_roster_students`; `operation_plan_students` must store UUID references and operational status only.
4. Use idempotent upsert-style logic for both plan creation and plan-student sync.
5. Add tests before implementation and verify both confirm paths: Sales temporary finalize and Tour Manager confirm.
