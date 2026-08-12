# KTBMS-CLOSING-TDD-001 — Tour Closing Phase A Test Spec

**Document ID:** `KTBMS-CLOSING-TDD-001`  
**Version:** `1.4`  
**Date:** `2026-08-03`  
**Status:** `Draft`  
**Standard:** ISO/IEC/IEEE 29119-3:2021  
**Author:** `Composer — AI-assisted`  
**Spec gốc:** `KTBMS-CLOSING-EDS-001`  
**Template:** `00-Policy/PHASE-4_Test-Spec.md`

**References:**
- `04-Implement/tour-closing/KTBMS-CLOSING-EDS-001_Backend_PhaseA.md`
- `03-Design/businessflow.md` GĐ5 / G12 / BR-105 / BR-107
- `05-Development/ventourkid-api/.../features/tourclosing/`

---

## CHANGELOG

| Ngày | Người | Nội dung |
|------|-------|----------|
| 2026-07-30 | Composer | Khởi tạo TDD Phase A |
| 2026-07-30 | Composer | Thêm CLS-TC-011..013 Phase B complete |
| 2026-07-30 | Composer | Thêm CLS-TC-014..018 Phase C report + feedback |
| 2026-08-02 | Composer | CLS-TC-019 syncHandoverAfterDropoff (ADR-005) |
| 2026-08-03 | Composer | CLS-TC-020..022 GPS QR return + auto devices.ok (ADR-006) |

---

## 1. Thông tin Module

| Field | Value |
|-------|-------|
| **Feature / Gap ID** | `GAP-WF5-PHASE-A/B/C` |
| **Module** | Tour Closing — Backend Phase A+B+C |
| **Spec gốc** | `KTBMS-CLOSING-EDS-001` |
| **Priority** | 🔴 P0 |
| **Data Classification** | `Internal` |
| **Upstream** | Attendance, Tracking, Incident, OperationPlan |
| **Downstream** | Ops report UI; School/Parent feedback |

### 1.1 AI Generation Context

| Field | Value |
|-------|-------|
| **AI Assisted?** | `Yes` |
| **Constraint Source** | EDS-001 §17 |
| **Constraints Injected** | 1 bảng+JSONB; no completeManually; report không block ready; handover=vehicle |
| **Model** | `Composer` |
| **Trust Level** | `T2 → T3 pending Red Gate` |

---

## 2. Logic Issues Resolved

| # | Spec gốc / ảnh WF5 | Thực tế codebase | Fix trong test |
|---|--------------------|------------------|----------------|
| L1 | Handover theo “group” | `operation_groups` đã drop → `operation_vehicles` | Confirm bằng `operationVehicleId` |
| L2 | Incident `POST_PROCESSING` | Enum chỉ OPEN…CLOSED | Blocking = OPEN/ACKNOWLEDGED/ESCALATED |
| L3 | Feedback trước Complete | businessflow: COMPLETED rồi feedback | Phase A không có feedback API |
| L4 | Nhiều bảng report/return | Mục tiêu ít bảng | Chỉ `tour_closing_checklists` |

---

## 3. Test Design Specification (TDS)

### TDS-01 — Scope

```text
features.tourclosing
├── Service unit (Mockito) — TourClosingServiceTest  ★ Phase A
├── Controller slice — optional later
└── Integration Supabase — manual SQL + smoke API
```

### TDS-02 — Test Basis

| Source | Items |
|--------|-------|
| EDS-001 | Lazy create, 4 hard gates, report non-blocking |
| G12 | Checklist trước complete |
| BR-105 | Report after COMPLETED |

### TDS-03 — Conditions

| Condition ID | Condition | Coverage | TCs |
|--------------|-----------|----------|-----|
| TC-COND-001 | Lazy create khi plan IN_PROGRESS | `getOrCreate` | CLS-TC-001 |
| TC-COND-002 | Reject plan READY | `getOrCreate` | CLS-TC-002 |
| TC-COND-003 | Final attendance CLOSED + match → ok | `confirmFinalAttendance` | CLS-TC-003 |
| TC-COND-004 | Pending records → not ok | `confirmFinalAttendance` | CLS-TC-004 |
| TC-COND-005 | Handover confirm all vehicles → ok | `confirmHandover` | CLS-TC-005 |
| TC-COND-006 | Return devices unassign | `returnDevices` | CLS-TC-006 |
| TC-COND-007 | Inspect when complete → devices.ok | `inspectDevices` | CLS-TC-007 |
| TC-COND-020 | Return by QR → auto ok | `returnDevices(qrPayload)` | CLS-TC-020 |
| TC-COND-021 | QR not on tour → CLS-016 | `returnDevices` | CLS-TC-021 |
| TC-COND-008 | Incidents resolved → ok | `refreshIncidents` | CLS-TC-008 |
| TC-COND-009 | Ready ignores report gate | `readyCheck` | CLS-TC-009 |
| TC-COND-010 | Gate actions không COMPLETED checklist | Phase A services | CLS-TC-010 |
| TC-COND-011 | Complete rejects missing gates | `completeTour` | CLS-TC-011 |
| TC-COND-012 | Complete success locks checklist | `completeTour` | CLS-TC-012 |
| TC-COND-013 | Complete rejects non IN_PROGRESS plan | `completeTour` | CLS-TC-013 |
| TC-COND-014 | Report requires COMPLETED plan | `generateReport` | CLS-TC-014 |
| TC-COND-015 | Report rejects open sessions | `generateReport` | CLS-TC-015 |
| TC-COND-016 | Generate + approve report | generate/approve | CLS-TC-016 |
| TC-COND-017 | Feedback append JSON | `submitFeedback` | CLS-TC-017 |
| TC-COND-018 | Feedback invalid role | `submitFeedback` | CLS-TC-018 |

### TDS-04 — Techniques

| Technique | Applied |
|-----------|---------|
| Equivalence Partitioning | Session CLOSED vs OPEN; pending 0 vs &gt;0 |
| Decision table | Hard gates combination vs ready |
| Error guessing | Session wrong plan; empty return payload |

### TDS-05 — Fixtures

| ID | Value |
|----|-------|
| FX-PLAN | OperationPlan status IN_PROGRESS |
| FX-SESSION | CLOSED summary total=present+absent |
| FX-VEHICLE | one operation_vehicle |
| FX-ASSIGN | active TrackerAssignment + GpsDevice code |

---

## 4. Test Case Specification

| TC ID | Title | Steps (tóm tắt) | Expected |
|-------|-------|-----------------|----------|
| CLS-TC-001 | Lazy create | getOrCreate plan IN_PROGRESS, 1 vehicle | Checklist IN_PROGRESS; handover seeded |
| CLS-TC-002 | Reject non-progress plan | plan READY | CLS-007 |
| CLS-TC-003 | Final attendance ok | CLOSED, pending=0, accounted=expected | gate.ok=true |
| CLS-TC-004 | Final attendance pending | pending&gt;0 | gate.ok=false |
| CLS-TC-005 | Handover ok | confirm chỉ vehicle trong list | handover.ok=true |
| CLS-TC-006 | Return devices | return assignmentId (đủ thiết bị) | unassign; devices.ok=true; byDevice.returned |
| CLS-TC-007 | Inspect ok | no active + codes returned | devices.ok=true |
| CLS-TC-008 | Incidents ok | only RESOLVED | incidents.ok=true |
| CLS-TC-009 | Ready ignores report | 4 hard ok, report false | ready=true |
| CLS-TC-010 | No complete from Phase A gate | after final attendance | status ≠ COMPLETED; no completeManually |
| CLS-TC-011 | Complete gates fail | finalAttendance.ok=false | CLS-009; no completeManually |
| CLS-TC-012 | Complete success | 4 hard ok | completeManually called; checklist COMPLETED |
| CLS-TC-013 | Complete wrong plan status | plan COMPLETED | CLS-010 |
| CLS-TC-014 | Report before COMPLETED | plan IN_PROGRESS | CLS-011 |
| CLS-TC-015 | Report with open session | OPEN attendance | CLS-012 |
| CLS-TC-016 | Generate + approve | plan COMPLETED, sessions CLOSED | snapshot set; report.ok after approve |
| CLS-TC-017 | Parent feedback | rating 5 | feedbacks length +1; status stays COMPLETED |
| CLS-TC-018 | Invalid feedback role | TOUR_GUIDE JWT | CLS-014 |
| CLS-TC-019 | Feedback upsert same account | submit twice | feedbacks size stays 1; latest rating |
| CLS-TC-019 | DROPOFF sync handover | syncHandoverAfterDropoff 1 xe | handover.ok + finalAttendance.ok |
| CLS-TC-020 | Return by QR | qrPayload device thuộc tour | returnedSource=QR; devices.ok |
| CLS-TC-021 | QR not on tour | qrPayload device lạ | CLS-016 |

**Mapped to:** `TourClosingServiceTest`.

---

## 5. Red-Green-Refactor Tracker

| TC | Red | Green | Notes |
|----|-----|-------|-------|
| CLS-TC-001..018 | — | ✅ `mvn -Dtest=TourClosingServiceTest` | Unit |

### 5.1 Red Gate Protocol

Trước merge: `mvn -Dtest=TourClosingServiceTest test` phải xanh.

---

## 6. Entry / Exit Criteria

**Entry:** SQL V69 applied; Attendance/Tracking/Incident modules available.  
**Exit Phase A+B+C:** Unit tests xanh; report generate sau COMPLETED; feedback append JSON.  
**Out of scope:** livestream stop, dedicated feedback/report tables.

---

## 7. Rollback Plan

Drop table `tour_closing_checklists`; revert `features.tourclosing` package. Plan status đã COMPLETED không tự rollback.

---

## 8. CASE 2.0 Anti-Pattern Checks

| Check | Status |
|-------|--------|
| AI không thêm bảng thừa | Pass (1 table) |
| Complete chỉ qua completeManually | Pass CLS-TC-012 |
| Report không block ready/complete | Covered CLS-TC-009/012 |
| Report/feedback after COMPLETED | Covered CLS-TC-014..017 |
| No real PII in fixtures | Pass |
