---
name: Vehicle inspection fail
overview: Implement teacher Fail signing for vehicle inspection (no on-site re-pass), notify the tour’s lead operator in-app + email, let that operator replace the vehicle and email school the new plate/driver; school postpone/cancel stays on the existing school-rep cancellation channel.
todos:
  - id: api-fail
    content: Add fail API + failures JSON; gate/status only PASS unlocks PICKUP
    status: pending
  - id: notify-lead
    content: Event + in-app + email notify to plan lead operator
    status: pending
  - id: ops-replace
    content: Lead operator vehicle PATCH on READY/IN_PROGRESS; clear pass; email school plate/driver
    status: pending
  - id: web-ops-ui
    content: Unlock Vehicles edit for lead/TM on READY/IN_PROGRESS; show Fail state
    status: pending
  - id: mobile-fail-ui
    content: Teacher Fail CTA + reason + OTP; itinerary FAILED chip; no replace/cancel
    status: pending
  - id: tests
    content: API/unit tests for fail gate, lead auth, notify targeting
    status: pending
isProject: false
---

# Vehicle inspection FAIL + lead-operator replace

## Decided product rules

- Teacher mobile: **ký Fail + xem trạng thái only** — no “Đổi xe” / “Hủy chuyến”.
- No on-site fix / re-Pass on the same failed vehicle in this flow.
- After Fail: only **đổi xe** (ops) or **dời/hủy via school** (existing cancel channel).
- Notify **lead operator of that plan** (`operation_plans.lead_operator_staff_profile_id`) via **in-app + email** (Gmail SMTP path already used by `EmailClient` / `LifecycleEmailDispatcher`).
- After operator replaces vehicle/driver: **email school** (school rep accounts / school contact) with new vehicle + driver info.
- School rep uses **existing tour-cancellation** APIs/UI for dời/hủy negotiation with Bên B — **no new postpone API** in this plan.

```mermaid
flowchart TD
  gv[Teacher] -->|"OTP Fail"| failAPI[POST vehicle-inspection/fail]
  failAPI --> block[PICKUP attendance blocked]
  failAPI --> notifyOp[In-app + email to lead operator]
  notifyOp --> replace[Lead operator updates operation vehicle]
  replace --> emailSchool[Email school: plate + driver]
  replace --> pending[New vehicle PENDING inspect]
  pending --> pass[Teacher Pass OTP on new vehicle]
  pass --> pickup[PICKUP attendance allowed]
  failAPI --> schoolCancel[School rep existing cancel channel]
```



## 1. Persist FAIL without unlocking attendance

**Files:** `[VehicleInspectionService.java](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/attendance/service/VehicleInspectionService.java)`, DTOs, `[AttendanceSessionController.java](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/attendance/controller/AttendanceSessionController.java)`, gate in `[AttendanceSessionJdbcRepository.java](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/attendance/repository/AttendanceSessionJdbcRepository.java)` / `[AttendanceSessionService.ensureRequiredVehicleInspectionConfirmed](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/attendance/service/AttendanceSessionService.java)`, status in `[OperationPlanExecutionService.guideVehicleInspectionStatus](05-Development/ventourkid-api/src/main/java/com/ventourkids/management/operationplan/service/OperationPlanExecutionService.java)`.

- Add `POST /api/v1/attendance/active-tours/{tourId}/vehicle-inspection/fail` (teacher-only, OTP required — same Redis OTP scope as Pass).
- Request: `planItemId`, `operationVehicleId`, `otpCode`, `checks` (map; **at least one required key false**), `reason` (required, non-blank).
- Write under `vehicle_inspection_config.failures[vehicleKey]` (do **not** put FAIL into `confirmations`):
  - `checks`, `reason`, `failedAt`, `failedBy`, `status: "FAILED"`.
- Keep Pass writing `confirmations[...]` as today.
- Gate / `isVehicleInspectionConfirmed`: unlock PICKUP **only** if `confirmations` has the vehicle (or `ALL`) — Fail must never satisfy this.
- Itinerary status: if failure exists and no pass for that vehicle → `FAILED` (UI: “Không đạt — chờ đổi xe”); else existing `WAITING_TEACHER` / `COMPLETED`.

## 2. Notify lead operator (in-app + email)

**Files:** notification type + listener (mirror `[IncidentNotificationListener](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/notification/event/IncidentNotificationListener.java)` / `[LifecycleEmailDispatcher](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/notification/service/LifecycleEmailDispatcher.java)`), `[NotificationRecipientResolver](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/notification/service/NotificationRecipientResolver.java)`.

- Publish domain event after Fail commit (e.g. `VehicleInspectionFailedEvent`).
- Recipients: **only lead operator** account for `leadOperatorStaffProfileId` (not all operators). If lead missing → fallback TM accounts + log warning.
- In-app: new `NotificationType` (e.g. `VEHICLE_INSPECTION_FAILED`) with tour/school/plate/failed items/reason.
- Email: `sendLifecycleNotice` (or thin dedicated method) to lead operator email — subject/body Vietnamese summarizing Fail + CTA to open operation plan vehicles.

## 3. Lead operator replaces vehicle + email school

**Today:** `[OperationVehicleServiceImpl.requireNotLocked](05-Development/ventourkid-api/src/main/java/com/ventourkids/management/operationplan/service/OperationVehicleServiceImpl.java)` allows READY/IN_PROGRESS edits only for TM/Admin; web `[OperationPlanWorkspacePage.jsx](05-Development/ventourkid-web/src/features/operation-plan/pages/OperationPlanWorkspacePage.jsx)` sets `canEdit` only when `PLANNING`.

**Changes:**

- Allow **lead operator of that plan** (and TM/Admin) to `PATCH` operation vehicle (plate/driver/seats/provider fields as today) when status is `READY` or `IN_PROGRESS`.
- On successful vehicle identity change after a Fail for that row (plate and/or driver changed, or explicit replace):
  - Keep `failures[oldKey]` history.
  - Remove any stale `confirmations[vehicleKey]` if present.
  - Ensure itinerary shows waiting teacher Pass for that vehicle again.
  - Email **school representatives** (reuse `findSchoolRepresentativeAccountIds` / school contact emails) with **biển số + tài xế (+ SĐT nếu có)** of the replacement; CC or also notify accompanying teachers optional — **school email is required**.
- Web: enable Vehicles tab edit for lead operator (and TM) when plan is READY/IN_PROGRESS; show Fail banner on inspection item / vehicle row when `failures` present without Pass.

School **cancel/postpone**: no new mobile/web buttons for teacher; document + optional notification deep-link text pointing school rep to existing tour-cancellation UI (`TourCancellationPanel` / requests). Postpone-as-reschedule API remains out of scope.

## 4. Mobile teacher UI

**Files:** `[vehicle_inspection_confirm_page.dart](05-Development/ventourkid-mobile/lib/features/vehicle_inspection/presentation/views/vehicle_inspection_confirm_page.dart)`, checklist/domain, data source in `[offline_attendance_data_source.dart](05-Development/ventourkid-mobile/lib/features/attendance/data/datasources/offline_attendance_data_source.dart)`, chips in `[guide_itinerary_page.dart](05-Development/ventourkid-mobile/lib/features/guide/presentation/views/guide_itinerary_page.dart)`.

- Dual outcome on same screen: **Pass** (all checks true + OTP) | **Không đạt** (≥1 unchecked + required reason + OTP).
- No replace/cancel CTAs.
- After Fail: pop with result; itinerary chip shows failed / waiting replacement.
- After ops replaces vehicle: teacher opens inspection again → Pass on new vehicle (full checklist).

## 5. Tests

- API: Fail rejects missing reason / all-true checks; Fail does not unlock PICKUP; Pass still unlocks; OTP required.
- Status maps to `FAILED`.
- Notify targets lead operator only (unit/listener test with mocks).
- Vehicle PATCH allowed for lead on READY; forbidden for non-lead operator.
- Mobile: domain/widget tests for fail validation if lightweight; at least repository method wiring.

## Out of scope

- On-site fix then re-Pass same vehicle as a first-class branch.
- Teacher/school “request replace vehicle” button.
- New postpone/reschedule date API.
- Cancel when plan already `IN_PROGRESS` (existing product limit).
- Changing contract template wording.

