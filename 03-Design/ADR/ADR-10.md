# ADR-10 — Operation Plan Creation and Roster Sync Flow

**Status:** `Proposed`
**Date:** 2026-07-13
**Deciders:** DuyHV, GiapPQ (pending review), Codex (AI-assisted)
**Context tags:** #operation-plan #booking #roster #tracking #privacy #br-30
**US References:** `UC-TM-07`, `UC-OPS-02`, `UC-SCH-03`, `UC-OPS-09`, `UC-OPS-16` ⭐ *CASE 2.0*
**BR References:** `BR-05`, `BR-06`, `BR-07`, `BR-13`, `BR-30`, `BR-31`, `BR-36`, `BR-55`, `BR-65`, `BR-100`, `BR-117`, `BR-118` ⭐ *CASE 2.0*

---

## Context — Bối cảnh

`operation_plans` currently exists as a minimal Spring/JPA stub in `com.ventourkids.management.operationplan`. The current implementation creates a plan only from the temporary Sales flow `ContractServiceImpl.finalizeSignedContract()` after a signed contract is finalized and the booking transitions to `CONFIRMED`.

There is a gap: `BookingServiceImpl.confirm()` performs the Tour Manager confirmation path and transitions the booking to `CONFIRMED`, but it does not create an `OperationPlan`. Therefore, two bookings can both be `CONFIRMED` while only one path has an operational handoff row. This violates the intent of BR-30 and blocks roster-to-plan sync, parent trip linking, tracker assignment, attendance, media, and tracking authorization.

The project already has:

- `operation_plans` with unique `booking_id`, `booking_version_id`, `status`.
- `operation_plan_students` with unique `(operation_plan_id, roster_student_id)`.
- `booking_roster_students` with encrypted PII, masked display values, and hash fields.
- `parent_trip_links`, `tracker_assignments`, `telemetry_events`, and `tracking_audit_events`.

The next operation-plan flow must therefore ensure that the plan is created for every confirmed booking and that successful roster imports sync active roster rows into `operation_plan_students`.

## Options Considered — Các lựa chọn đã xem xét

| Option | Mô tả | Pros | Cons |
|--------|-------|------|------|
| A | Keep plan creation only in `ContractServiceImpl.finalizeSignedContract()` | Smallest code change | Misses Tour Manager confirm flow; confirmed booking can have no plan; roster sync becomes fragile |
| B | Let roster import create `OperationPlan` if missing | Self-heals old data; roster sync can proceed | Roster import becomes responsible for an Ops invariant; plan creation may happen late and only for bookings with roster |
| C | Centralize an idempotent `ensureForConfirmedBooking()` service and call it from every booking-confirmation path; roster import only uses/ensures the already confirmed plan before syncing students | One source of truth; covers both current and future confirm paths; safe for retries; aligns BR-30 | Requires touching Booking and Contract services plus tests |

## Decision — Quyết định

Choose **Option C**.

`OperationPlanService` must expose an idempotent method that returns the plan:

```java
OperationPlan ensureForConfirmedBooking(UUID bookingId, UUID bookingVersionId);
```

Every service path that transitions a booking to `CONFIRMED` must call it after the booking transition is persisted. Roster import must treat the operation plan as the confirmed-tour operational anchor and sync students into `operation_plan_students` only after a successful import result.

## Rationale — Lý do

BR-30 states that an operation plan may only be created for a confirmed tour instance. The clean trigger is therefore the `CONFIRMED` booking transition, not the roster import itself.

The plan is the operational identity of the tour. Roster rows remain booking-scoped source data owned by the school, while `operation_plan_students` is the operations-owned mapping used by grouping, tracker assignment, parent tracking authorization, attendance, media, and incident handling.

Returning `OperationPlan` from the ensure method avoids repeated repository lookups and lets roster sync get `plan.id` safely.

## Consequences — Hệ quả

**Positive:**
- All confirmed bookings have exactly one plan row because `operation_plans.booking_id` is unique and the service is idempotent.
- Roster sync has a stable `operation_plan_id` for `operation_plan_students`.
- Parent trip linking and tracking authorization can rely on `parent_trip_links × operation_plan_students`.
- Existing temporary Sales finalize flow remains compatible.

**Negative (trade-offs accepted):**
- `BookingServiceImpl.confirm()` must gain an `OperationPlanService` dependency.
- The old `void createForConfirmedBooking(...)` interface becomes less useful and should be replaced or deprecated.
- Existing seed/test data may contain confirmed bookings without plan rows; migration or backfill may be needed.

**Risks:**
- If roster import still allows non-`CONFIRMED` bookings, student PII can be collected too early. The roster gate must be added or kept in the import authorization/service layer.
- If roster sync deletes `operation_plan_students` rows during re-import, grouping/attendance/tracking history can be lost. Missing rows in a replacement import must become `WITHDRAWN`, not hard-deleted.

**Compliance Impact:** ⭐ *CASE 2.0*
- Child PII remains in `booking_roster_students`; `operation_plan_students` stores only UUID links and operational status.
- Import and sync operations must write PII-free audit events under BR-65.
- Parent tracking access must be based on a valid trip-scoped link and registered participation, not permanent parent-child linkage.

**Decisions unlocked (ADR tiếp theo có thể viết):**
- Operation plan lifecycle upgrade: `PENDING_PLANNING → PLANNING → READY → IN_PROGRESS → COMPLETED`.
- Operation groups, vehicles, checkpoints, and tracker target semantics.
- Parent trip link expiration policy after tour closure.

---

## §AI Prompt Constraint ⭐ CASE 2.0 — BẮT BUỘC

```
Theo ADR-10:
1. Mọi code path chuyển Booking sang CONFIRMED PHẢI gọi OperationPlanService.ensureForConfirmedBooking(bookingId, bookingVersionId) sau khi transition hợp lệ; KHÔNG chỉ tạo plan trong ContractServiceImpl.finalizeSignedContract().
2. OperationPlanService.ensureForConfirmedBooking PHẢI idempotent theo operation_plans.booking_id và PHẢI trả về OperationPlan hiện có hoặc vừa tạo; KHÔNG tạo duplicate plan.
3. Roster import thành công PHẢI sync active booking_roster_students sang operation_plan_students bằng operation_plan_id + roster_student_id, participation_status=REGISTERED; re-import thiếu học sinh PHẢI mark WITHDRAWN, KHÔNG hard-delete mapping.
4. Roster sync chỉ được chạy cho Booking.status=CONFIRMED; nếu chưa confirmed, import/sync PHẢI bị từ chối bằng error nghiệp vụ và audit PII-free.
5. Parent/tracking authorization KHÔNG được dựa vào parent-child link dài hạn; phải kiểm tra parent_trip_links ACTIVE + operation_plan_students REGISTERED trước khi cho xem tracking/media theo chuyến.
```

---
*Template version 2.0 — PrivacyOps Architecture Team — Tích hợp CASE 2.0*
*Section đánh dấu ⭐ là bổ sung mới từ CASE 2.0 methodology.*
