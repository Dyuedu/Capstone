# KTBMS-CLOSING-EDS-001 — Tour Closing Phase A Backend

| Field | Value |
|-------|-------|
| **Document ID** | `KTBMS-CLOSING-EDS-001` |
| **Version** | `1.4` |
| **Date** | `2026-08-03` |
| **Status** | `Draft` |
| **Document Owner** | `GiapPQ` |
| **Author** | `Composer (AI-assisted)` |
| **Based on EDS** | `v2.0` (`00-Policy/PHASE-3_EDS.md`) |
| **Parent design** | WF5 Tour Closing & Evaluation; `03-Design/businessflow.md` GĐ5 / G12 |
| **Scope** | Phase A+B+C — gates, complete, **report snapshot + feedback JSON** |

## CHANGELOG

| Ngày | Người | Nội dung |
|------|-------|----------|
| 2026-07-30 | Composer | Khởi tạo EDS Phase A + SQL Supabase `V69` |
| 2026-07-30 | Composer | Phase B: completeTour API + wire completeManually |
| 2026-07-30 | Composer | Phase C: report generate/approve/reject + SchoolRep/Parent feedback |
| 2026-08-03 | Composer | Feedback: role từ JWT; upsert 1 entry / account; FE SchoolRep + TM post-tour reports |
| 2026-07-30 | Composer | Phase D FE: xem `KTBMS-CLOSING-EDS-002_Frontend_PhaseD.md` |
| 2026-08-02 | Composer | Auto sync handover (+ finalAttendance) khi Guide complete DROPOFF theo xe |
| 2026-08-03 | Composer | GPS return: `byDevice` progress + QR/manual; auto `devices.ok` (ADR-006) |
| 2026-08-03 | Composer | Auto-complete khi hard gates OK; report enriched + Word export (ADR-007) |

---

## 1. Tổng quan Module

| Field | Value |
|-------|-------|
| **Module Name** | Tour Closing Checklist (WF5 Phase A–C) |
| **Bounded Context** | Tour Operations / Field Closing |
| **Package** | `com.ventourkids.features.tourclosing` |
| **Data Classification** | `Internal` (feedback comment có thể chứa ý kiến phụ huynh — không Sensitive-PII bắt buộc) |
| **Upstream** | Attendance sessions, Tracker assignments, Incidents, Operation plans/vehicles |
| **Downstream** | Ops UI report review; School/Parent feedback UI |

**Mục đích:** orchestrate end-tour checklist với **1 bảng** + JSONB gates/report/feedbacks. Report/feedback **sau** plan COMPLETED (BR-105/107), không chặn closing.

---

## 2. Ma trận Truy vết

| Requirement ID | Loại | Mô tả | Thành phần Code | ADR |
|----------------|------|-------|-----------------|-----|
| G12 / GĐ5 | BR | End-tour checklist trước COMPLETED | `TourClosingService` hard gates | ADR-CLOSING-001 |
| UC-GUI-02/05 | UC | Final attendance | `confirmFinalAttendance` | — |
| WF5 SF5.2 | UC | Handover confirm | `confirmHandover` (theo `operation_vehicles`) | ADR-CLOSING-002 |
| WF5 SF5.3 | UC | GPS return (QR/manual) + auto ok | `returnDevices` / `inspectDevices` | ADR-CLOSING-006 |
| BR-58 / G12 | BR | Incident chốt trước đóng | `refreshIncidents` | — |
| BR-105 | BR | Report sau COMPLETED + sessions CLOSED | `generateReport` / approve / reject | ADR-CLOSING-004 |
| BR-107 | BR | SchoolRep (+ Parent) feedback | `submitFeedback` | ADR-CLOSING-004 |
| GĐ5 step2 | BR | Plan → COMPLETED | `completeTour` → `completeManually` | ADR-CLOSING-003 |

---

## 3. ADR

### ADR-CLOSING-001 — Một bảng + JSONB gates

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Date** | `2026-07-30` |

**Context:** Cần ít bảng, dễ quản lý, tránh `handover_*` / `operation_reports` / `feedbacks` riêng ở Phase A.

**Options:** (A) nhiều bảng chuẩn hóa (B) 1 bảng checklist + JSONB (C) chỉ cột trên `operation_plans`.

**Decision:** **B** — `tour_closing_checklists` 1–1 với plan; JSON là orchestration + evidence pointers; nguồn sự thật vẫn attendance/trackers/incidents.

**Consequences:** Query analytics feedback/report kém hơn → tách bảng ở Phase C nếu volume lớn. Report gate tồn tại nhưng không block Phase A READY.

### ADR-CLOSING-002 — Handover theo `operation_vehicles`

**Context:** `operation_groups` đã drop; field unit = `operation_vehicles`.

**Decision:** `gates.handover.byVehicle[]` keyed by `operationVehicleId`.

### ADR-CLOSING-003 — Complete qua closing façade

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Date** | `2026-07-30` |

**Context:** `PATCH /operation-plans/{id}/complete` vẫn gọi `completeManually` trực tiếp (bypass gate). WF5 cần path gated.

**Decision:** Thêm `POST .../closing/complete` — refresh incidents → validate hard gates → `completeManually` → lock checklist `COMPLETED`. Không deprecate path cũ trong Phase B (ops legacy vẫn dùng được); UI mới nên dùng closing complete.

**Consequences:** Hai đường complete tồn tại; Phase sau có thể chặn complete thẳng nếu thiếu checklist READY.

### ADR-CLOSING-004 — Report snapshot + feedback trong JSONB

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Date** | `2026-07-30` |

**Context:** Ít bảng; BR-105 báo cáo sau COMPLETED; BR-107 feedback SchoolRep (và Parent theo product).

**Decision:** Dùng cột sẵn có `report_snapshot` + `feedbacks` trên `tour_closing_checklists`. Không tạo `operation_reports` / `feedbacks` table riêng ở Phase C. Generate chỉ khi plan COMPLETED và mọi `attendance_sessions` CLOSED. Feedback: **upsert** theo account+role (re-submit cập nhật); role lấy từ JWT.

**Consequences:** Analytics feedback kém hơn bảng riêng — tách sau nếu volume lớn.

### ADR-CLOSING-005 — Auto handover từ DROPOFF theo xe Guide

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Date** | `2026-08-02` |

**Context:** Guide phải điểm danh bắt buộc trước khi `completeCheckpoint` DROPOFF (`CP_ATTENDANCE_REQUIRED`). UX muốn “DROPOFF xong xe mình = đã bàn giao xe đó”, và khi **mọi xe** xong thì UI “Bàn giao học sinh” xanh (gộp finalAttendance + handover).

**Decision:**
1. `CheckpointProgressService.completeCheckpoint` khi `kind=DROPOFF` gọi `TourClosingService.syncHandoverAfterDropoff(planId, vehicleId, actorId, checkpointId)` trong TX riêng (`REQUIRES_NEW`) — lỗi sync không rollback checkpoint.
2. Sync confirm `gates.handover.byVehicle[vehicleId]` với `confirmedSource=DROPOFF`.
3. Khi `handover.ok` (mọi xe confirmed DROPOFF/MANUAL) → set `finalAttendance.ok=true` (ưu tiên gắn session CLOSED tại DROPOFF nếu có).
4. Label xe: `externalLabel: plateNumber` (vd. `Xe số 01: 30K-901.44`); field `plateNumber` lưu riêng để FE hiển thị.
5. Legacy confirm không có `confirmedSource` (bấm tay trước ADR-005) bị **reset** khi GET checklist — không tính DROPOFF.
6. API manual `POST /final-attendance` và `/handover` (`confirmedSource=MANUAL`) giữ làm fallback Operator.
7. Response `CompleteCheckpointResponse` thêm `completedCheckpointKind` + `promptTourClosing` để mobile mở dialog đóng tour.

**Consequences:** Hard-gate backend vẫn 4 flags; FE gộp 2 gate đầu thành một label UX. Multi-guide: mỗi Guide chỉ xanh xe mình; gate tour xanh khi đủ xe DROPOFF.

### ADR-CLOSING-006 — Thu hồi GPS theo thiết bị (QR + progress x/y)

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Date** | `2026-08-03` |

**Context:** Guide cần thu hồi GPS giống UX bàn giao HS (`x/y` đã xong). Quét QR sticker thiết bị (`deviceCode:credentialRef` hoặc encrypted token) phải khớp device đang gắn tour; nhập mã là fallback khi không quét được.

**Decision:**
1. `ClosingGates.devices.byDevice[]` seed từ active `tracker_assignments` (+ `operation_vehicles.trackerDeviceCode`): `deviceCode`, `label` (xe · mã), `returned`, `returnedSource=QR|MANUAL`.
2. `POST /devices/return` nhận `qrPayload` và/hoặc `deviceCodes` / `assignmentIds`. Resolve QR qua `DeviceQrCodeService.resolveFromScan`. Chỉ chấp nhận device thuộc tour (`CLS-016` nếu lạ).
3. Matching → `unassignTracker` + mark `returned`; khi mọi `byDevice.returned` → **`devices.ok=true` ngay** (không bắt buộc Guide gọi inspect).
4. `POST /devices/inspect` giữ cho Operator re-verify / force ok.
5. Không có GPS trên tour → `byDevice` rỗng + `expectedCodes` rỗng → `devices.ok=true`.

**Consequences:** Guide tự xanh gate GPS; Ops vẫn inspect fallback. FE hiện `returnedCount/deviceCount`.

### ADR-CLOSING-007 — Auto-complete + báo cáo giàu thông tin / Word

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Date** | `2026-08-03` |

**Context:** Operator không cần bấm Complete khi checklist đã xanh. Báo cáo sau tour cần thông tin trường / đại diện / gói / checkpoint / sự cố và tải Word.

**Decision:**
1. Khi hard gates OK → `tryAutoCompleteIfReady` (`REQUIRES_NEW`) gọi `OperationPlanService.completeFromClosingChecklist` (bỏ lead check) rồi sinh `report_snapshot`.
2. Snapshot gồm `tour` (school, schoolRep, package, plannedDate), `checkpoints` (plannedStart + DEPARTURE confirmedAt), `incidentsDetail`, gates tóm tắt.
3. `GET /closing/report/export` trả file `.doc` (HTML-in-.doc như contract export).
4. Web bỏ nút Complete; giữ Generate / Tải Word / Approve / Reject.

**Consequences:** Complete có thể kích hoạt từ Guide (sau GPS cuối). Report regenerate khi còn session OPEN → CLS-012.

## 4. NFR (tóm tắt)

| Category | Target |
|----------|--------|
| Latency API checklist | p99 &lt; 500ms (đọc/patch JSON) |
| Consistency | Gate ok chỉ khi domain source khớp |
| Security | RBAC theo role/authority (§16) |

---

## 5. Static Modeling

### 5.1 SQL (chạy tay trên Supabase)

File: `04-Implement/tour-closing/sql/V69__tour_closing_checklists.sql`  
(copy: `database/sql-reference/V69__tour_closing_checklists.sql`)

```sql
-- xem file; idempotent CREATE TABLE tour_closing_checklists
```

### 5.2 Entity

- `TourClosingChecklist` — JPA
- `ClosingGates` — JSONB POJO: `finalAttendance`, `handover`, `devices`, `incidents`, `report`
- `TourClosingStatus`: `IN_PROGRESS` | `READY_TO_COMPLETE` | `COMPLETED` | `REJECTED`

### 5.3 Hard ready formula (Phase A)

```text
ready = finalAttendance.ok && handover.ok && devices.ok && incidents.ok
# report.ok KHÔNG tham gia
```

---

## 6. Dynamic Modeling

```text
GET closing → lazy create (plan IN_PROGRESS|COMPLETED)
Guide:  điểm danh bắt buộc tại DROPOFF → completeCheckpoint(DROPOFF)
        → syncHandoverAfterDropoff(vehicle)   # auto, per vehicle
        → khi mọi xe confirmed: finalAttendance.ok = true
        → mobile prompt “Sang checklist đóng tour?”
(fallback) POST closing/final-attendance {sessionId}
(fallback) POST closing/handover {operationVehicleId}
Guide:  POST closing/devices/return { qrPayload | deviceCodes }
        → unassign + byDevice.returned; devices.ok khi đủ thiết bị
        → khi mọi hard gate OK: AUTO complete tour + generate report
Ops:    GET closing/report/export   # tải Word
Ops:    POST closing/report/generate|approve|reject
Any:    POST closing/incidents/refresh
Ops:    GET closing/ready-check
Ops/TM: POST closing/complete {reason?}   # Phase B
          → refresh incidents + hard gates
          → OperationPlanService.completeManually
          → checklist.status=COMPLETED
Ops/TM: POST closing/report/generate      # Phase C (BR-105)
Ops/TM: POST closing/report/approve|reject
SchoolRep/Parent: POST closing/feedback   # Phase C (BR-107)
```

---

## 7. Domain Events

Không publish Kafka mới ở Phase A/B/C. Plan complete reuse booking sync trong `OperationPlanStateMachine` (`TOUR_COMPLETED`).

---

## 8–9. API Specification

Base: `/api/v1/operation-plans/{operationPlanId}/closing`

| Method | Path | Role | Hành vi |
|--------|------|------|---------|
| GET | `/` | VIEW / GUIDE / TEACHER / SCHOOL_REP / PARENT | getOrCreate |
| GET | `/ready-check` | VIEW / GUIDE / TEACHER | hard gates + failed list |
| POST | `/final-attendance` | GUIDE / MANAGE | set finalAttendance gate |
| POST | `/handover` | TEACHER / GUIDE / MANAGE | confirm 1 vehicle |
| POST | `/devices/return` | GUIDE / MANAGE | QR/manual return → unassign + auto `devices.ok`; có thể auto-complete |
| POST | `/devices/inspect` | MANAGE / APPROVE | Operator re-verify / force ok |
| POST | `/complete` | MANAGE / APPROVE | (legacy) complete thủ công — ưu tiên auto |
| GET | `/report/export` | VIEW / MANAGE | tải báo cáo Word `.doc` |
| POST | `/incidents/refresh` | VIEW / GUIDE | blocking = OPEN/ACKNOWLEDGED/ESCALATED |
| POST | `/complete` | MANAGE / APPROVE | Phase B: gates → completeManually → lock checklist |
| POST | `/report/generate` | MANAGE / APPROVE | Phase C: write `report_snapshot` |
| POST | `/report/approve` | MANAGE / APPROVE | `gates.report.ok=true` |
| POST | `/report/reject` | MANAGE / APPROVE | `gates.report.ok=false` + reason |
| POST | `/feedback` | SCHOOL_REPRESENTATIVE / PARENT | upsert `feedbacks[]` (1 entry / account+role; role từ JWT) |

### Phase B — `POST /complete`

Request (optional): `{ "reason": "..." }`. Response: checklist COMPLETED + plan detail.
Guards: mutable checklist, plan IN_PROGRESS, hard gates OK → `completeManually`.

### Phase C — Report & Feedback

- **Generate:** plan COMPLETED (`CLS-011`); all attendance sessions CLOSED (`CLS-012`). Writes `report_snapshot`, resets `gates.report.ok=false`.
- **Approve/Reject:** requires existing snapshot (`CLS-013`).
- **Feedback:** JSON upsert theo `submittedByAccountId`+`actorRole`; role **chỉ từ JWT** (ignore body.actorRole); rating 1–5 (`CLS-014`). Does not change plan status.

---

## 10. Error Codes

| Code | HTTP | Meaning |
|------|------|---------|
| CLS-001 | 404 | Checklist not found |
| CLS-002 | 404 | Plan not found |
| CLS-003 | 400/404 | Session invalid |
| CLS-004 | 400 | Vehicle not in handover list |
| CLS-005 | 400 | Missing qrPayload/assignmentIds/deviceCodes |
| CLS-007 | 409 | Plan not IN_PROGRESS/COMPLETED for checklist create |
| CLS-008 | 409 | Checklist locked for Phase A gates |
| CLS-009 | 409 | Hard gates not satisfied |
| CLS-010 | 409 | Plan not IN_PROGRESS on complete |
| CLS-011 | 409 | Plan not COMPLETED for report/feedback |
| CLS-012 | 409 | Open attendance sessions remain |
| CLS-013 | 409 | Report snapshot missing |
| CLS-014 | 400 | Feedback role/rating invalid |
| CLS-015 | 400 | QR thiết bị không hợp lệ / không resolve được |
| CLS-016 | 400 | Device/mã không thuộc tour |

---

## 11. Triển khai Step-by-Step

1. SQL V69 trên Supabase (đã có `report_snapshot` + `feedbacks`).
2. Deploy BE `features.tourclosing` (A+B+C).
3. Phase A: GET `/closing`. Phase B: gates → `/complete`. Phase C: `/report/generate` → approve; `/feedback`.
4. `mvn -Dtest=TourClosingServiceTest test`.

**Out of scope:** bảng report/feedback riêng; livestream stop / freeze attendance.

---

## 12. Rollback

```sql
DROP TABLE IF EXISTS public.tour_closing_checklists;
```

Revert package `features.tourclosing`. Plan COMPLETED không tự rollback.

---

## 13–14. Kiểm thử / Xác minh

`KTBMS-CLOSING-TDD-001_Backend_PhaseA.md` — CLS-TC-001..018.

---

## 15. API Samples

```http
POST .../closing/complete
{ "reason": "WF5 closing checklist passed" }

POST .../closing/report/generate
POST .../closing/report/approve
POST .../closing/feedback
{ "actorRole": "SCHOOL_REPRESENTATIVE", "rating": 4, "comment": "OK", "targetType": "TOUR" }
```

---

## 16. Authorization Matrix

| Endpoint | GUIDE | TEACHER | SCHOOL_REP | PARENT | MANAGE | APPROVE | VIEW |
|----------|-------|---------|------------|--------|--------|---------|------|
| GET closing | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| complete | — | — | — | — | ✓ | ✓ | — |
| report/* | — | — | — | — | ✓ | ✓ | — |
| feedback | — | — | ✓ | ✓ | — | — | — |

---

## 17. AI Prompt Constraints (CASE 2.0)

- Không tạo bảng handover/report/feedback riêng.
- Complete plan chỉ qua `completeManually`.
- Report/feedback chỉ sau plan COMPLETED; report cần sessions CLOSED.
- Report gate không block READY/complete.
- Feedback: SCHOOL_REPRESENTATIVE / PARENT (JWT); upsert `feedbacks` JSONB theo account.
