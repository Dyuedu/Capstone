---
name: Wave B Ops Gates
overview: Wave B căn ready-gate/insurance MVP, bỏ seed op-plan lúc accept (giữ lúc CONFIRMED), và BR-55 xác nhận sĩ số theo kênh — School Rep trên web (ONLINE) hoặc Ops attestation qua điện thoại (OFFLINE) — để trường không login vẫn chạy được.
todos:
  - id: b1-ready-gates-yml
    content: application.yml ready-gates (insurance on); fix G16 message + properties javadoc; update ReadyValidator tests
    status: completed
  - id: b2-seed-on-confirm-only
    content: Remove ensureForConfirmedBooking from accept; update javadoc + BookingVersionServiceImplTest
    status: completed
  - id: b3-schema-g11
    content: V61 school_roster_confirmed_* columns; entity/DTO; G11 requires lock+confirm
    status: completed
  - id: b3-api-confirm-lock
    content: confirm-roster (School Rep); lockRoster phone attestation for OFFLINE; tests
    status: completed
  - id: b3-fe-roster-ux
    content: StudentsTab lock dialog attestation; School Rep confirm CTA; status badges
    status: completed
isProject: false
---

# Wave B — Ready gates, seed timing, BR-55 theo kênh

## Quyết định đã chốt

- **G16:** MVP file ≥1; bật `insurance-enabled`; sửa message (không làm Verify).
- **Seed:** bỏ `ensureForConfirmedBooking` khỏi proposal **accept**; giữ lúc **finalize contract → CONFIRMED** và roster import.
- **BR-55:** xác nhận sĩ số bắt buộc trước READY; **ONLINE** = School Rep trên web; **OFFLINE** (trường không login) = Ops/TM chốt kèm attestation “đã xác nhận với trường qua ĐT/tin nhắn”.
- **Coords:** giữ `coordinate-enabled: false`. **Meal G17:** giữ bật.

```mermaid
flowchart TD
  subgraph online [ONLINE School uses web]
    SR[SchoolRep confirmRoster] --> ConfirmedAt[school_roster_confirmed_at]
    OpsLock[Ops lockRoster] --> LockedAt[roster_locked_at]
  end
  subgraph offline [OFFLINE phone booking]
    OpsProxy["Ops lockRoster + phone attestation"] --> ConfirmedAt
    OpsProxy --> LockedAt
  end
  ConfirmedAt --> G11[G11-roster both required]
  LockedAt --> G11
  G11 --> Ready[APPROVED to READY]
```

---

## B1 — Ready-gate defaults + G16 message

**Files:**
- [`application.yml`](05-Development/ventourkid-api/src/main/resources/application.yml) — thêm:

```yaml
app:
  operation-plan:
    ready-gates:
      insurance-enabled: true
      meal-allergy-enabled: true
      coordinate-enabled: false
```

- [`OperationReadyGateProperties.java`](05-Development/ventourkid-api/src/main/java/com/ventourkids/management/operationplan/service/OperationReadyGateProperties.java) — sửa javadoc (không còn “TẮT cả 3”); default Java có thể giữ `insuranceEnabled=false` để yml là nguồn bật explicit.
- [`OperationPlanReadyValidator.java`](05-Development/ventourkid-api/src/main/java/com/ventourkids/management/operationplan/service/OperationPlanReadyValidator.java) — message G16: *“Chưa upload file bảo hiểm”* (bỏ “VERIFIED phủ đủ ngày/sĩ số”).
- Tests trong [`OperationPlanReadyValidatorTest.java`](05-Development/ventourkid-api/src/test/java/com/ventourkids/management/operationplan/service/OperationPlanReadyValidatorTest.java) — cập nhật assert message / flag on.

`InsuranceStatus` enum để nguyên (dead) — không wire Verify trong Wave B.

---

## B2 — Seed chỉ sau CONFIRMED

**Remove** call trong [`BookingVersionServiceImpl.accept`](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/booking/service/BookingVersionServiceImpl.java) (~L325–326).

**Keep:**
- [`ContractServiceImpl.finalizeSignedContract`](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/booking/service/ContractServiceImpl.java) (sau `TOUR_CONFIRMED`)
- [`RosterImportService.ensureOperationPlan`](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/roster/service/RosterImportService.java) (import đã yêu cầu CONFIRMED)

Cập nhật javadoc [`OperationPlanService.ensureForConfirmedBooking`](05-Development/ventourkid-api/src/main/java/com/ventourkids/management/operationplan/service/OperationPlanService.java): chỉ gọi khi booking đã CONFIRMED (hoặc tương đương sau finalize).

Cập nhật test accept: **không** còn verify `ensureForConfirmedBooking` (file `BookingVersionServiceImplTest` nếu có).

ONLINE sau accept: status `ACCEPTED`, chưa có plan cho đến finalize/contract — đúng kỳ vọng Wave B. Ops vẫn làm việc sau CONFIRMED (OFFLINE giống vậy).

---

## B3 — BR-55 xác nhận sĩ số theo kênh

### Schema

Thêm SQL reference `V61__operation_plan_roster_confirmation.sql`:

- `operation_plans.school_roster_confirmed_at TIMESTAMPTZ NULL`
- `school_roster_confirmed_by UUID NULL` (account)
- `school_roster_confirmation_channel VARCHAR(32) NULL` — `SCHOOL_ONLINE` | `PHONE_PROXY`
- `school_roster_confirmation_note TEXT NULL` (optional, OFFLINE)

Map vào [`OperationPlan`](05-Development/ventourkid-api/src/main/java/com/ventourkids/management/operationplan/entity/OperationPlan.java) + [`OperationPlanDetailResponse`](05-Development/ventourkid-api/src/main/java/com/ventourkids/management/operationplan/dto/OperationPlanDetailResponse.java).

### G11-roster

Trong `OperationPlanReadyValidator.checkRoster`:

```text
passed = rosterLockedAt != null && schoolRosterConfirmedAt != null
```

Fail message phân biệt thiếu confirm vs thiếu lock.

### API

1. **School Rep (ONLINE)** — `POST /v1/operation-plans/{id}/confirm-roster`  
   - Auth: `ROLE_SCHOOL_REPRESENTATIVE` + booking thuộc trường mình.  
   - Set `school_roster_confirmed_at/by/channel=SCHOOL_ONLINE`.  
   - Không set `roster_locked_at` (Ops vẫn chốt khóa import).  
   - Idempotent nếu đã confirm.

2. **Mở rộng `lockRoster`** (Ops/TM, quyền hiện có):  
   - Body optional: `{ schoolConfirmedViaPhone?: boolean, confirmationNote?: string }`.  
   - Nếu booking `channel=OFFLINE` **hoặc** School Rep profile không có account: **bắt buộc** `schoolConfirmedViaPhone=true`, rồi set confirm fields (`PHONE_PROXY`) **cùng lúc** với `roster_locked_at`.  
   - Nếu ONLINE và đã có `school_roster_confirmed_at`: lock như hiện tại.  
   - Nếu ONLINE mà chưa confirm: `409 OPPLAN_ROSTER_NOT_CONFIRMED_BY_SCHOOL`.

Resolve booking channel qua `plan.bookingId` → `bookings.channel`.

### Frontend

- [`StudentsTab.jsx`](05-Development/ventourkid-web/src/features/operation-plan/components/StudentsTab.jsx):  
  - OFFLINE / chưa confirm: dialog chốt kèm checkbox *“Đã xác nhận với trường qua điện thoại/tin nhắn”* + note.  
  - ONLINE đã confirm: nút chốt như cũ.  
  - Badge trạng thái: “Trường đã xác nhận sĩ số” / “Xác nhận hộ (ĐT)”.
- School Rep: nút **Xác nhận sĩ số** trên booking detail hoặc roster page (ONLINE only) gọi `confirm-roster`.
- [`ReadyCheckTab`](05-Development/ventourkid-web/src/features/operation-plan/components/ReadyCheckTab.jsx) / labels: G11 message mới nếu có trong constants.

### Tests

- G11 fail khi thiếu confirm hoặc thiếu lock.
- `lockRoster` OFFLINE thiếu attestation → 400/409.
- `lockRoster` OFFLINE + attestation → cả hai timestamp.
- `confirmRoster` School Rep ONLINE → chỉ confirm.
- `accept` không gọi ensure.

---

## Thứ tự implement

1. B1 yml + message G16 + comment properties  
2. B2 bỏ seed trên accept + tests  
3. B3 migration + entity/DTO + validator G11  
4. B3 API confirm-roster + lockRoster attestation  
5. B3 FE StudentsTab + School Rep confirm button  

## Ngoài phạm vi Wave B

Consent 4-scope, medical/allergy có cấu trúc, `CONTRACT_*` SM, insurance VERIFIED workflow, bật G-COORD.
