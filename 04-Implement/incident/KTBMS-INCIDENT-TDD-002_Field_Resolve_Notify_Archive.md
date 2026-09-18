# TEST DESIGN DOCUMENT (TDD) — ISO/IEC/IEEE 29119
# Incident Workflow Fixes — Field Resolve · Staff Notify · Post-tour Archive

| Field | Value |
|-------|-------|
| **Document ID** | `KTBMS-INCIDENT-TEST-002` |
| **Version** | `1.0` |
| **Date** | `2026-08-12` |
| **Status** | `Draft` |
| **Document Owner** | `G70 — QA / Incident` |
| **Author** | `G70 Backend + Mobile` |
| **Reviewed by** | `[ ] Pending` |
| **DPO Sign-off** | `[ ] Pending` |
| **Approved by** | `[ ] Pending` |
| **Last Review** | `2026-08-12` |
| **Based on TDD** | `00-Policy/PHASE-4_Test-Spec.md` |
| **Parent EDS** | `04-Implement/incident/KTBMS-INCIDENT-EDS-002_Field_Resolve_Notify_Archive.md` (`KTBMS-INCIDENT-IMP-002`) |
| **Supersedes / extends** | `04-Implement/incident/TEST-INCIDENT-001.md` *(không thay thế Epic 17; bổ sung delta)* |

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-08-12 | G70 | Tạo TEST-002 — field resolve, notify mọi create, archive CLOSED khi COMPLETED |

---

## MỤC LỤC

1. [Test Basis](#1-test-basis)
2. [Test Objectives](#2-test-objectives)
3. [Test Scope](#3-test-scope)
4. [Test Approach](#4-test-approach)
5. [Feature Interaction Matrix](#5-feature-interaction-matrix)
6. [Test Conditions](#6-test-conditions)
7. [Test Cases](#7-test-cases)
8. [Test Data Requirements](#8-test-data-requirements)
9. [Test Environment](#9-test-environment)
10. [Entry / Exit Criteria](#10-entry--exit-criteria)
11. [Traceability Matrix](#11-traceability-matrix)
12. [Risks & Assumptions](#12-risks--assumptions)

---

## 1. Test Basis

| Source | ID | Relevance |
|--------|-----|-----------|
| EDS IMP-002 | GAP-INC-001 … GAP-INC-008, ADR-INC-002-01/02/03 | Spec oracle |
| EDS IMP-001 | BR-58, BR-102, FR-23, FR-24 | Invariants không được phá |
| Code (as-is before IMP-002) | `IncidentNotificationListener`, `IncidentReviewServiceImpl`, `TourClosingService.completeTour` | Regression baseline |
| Product decisions 2026-08-12 | Guide resolve any status/severity; TM ack/escalate only; COMPLETED→CLOSED; staff notify every create | Acceptance |

---

## 2. Test Objectives

1. Chứng minh Guide/Teacher assigned (hoặc reporter) **resolve** sự cố từ `OPEN` / `ACKNOWLEDGED` / `ESCALATED` ở **mọi** severity, kể cả `CRITICAL` / `LOST_STUDENT`, khi có `resolutionNote` hợp lệ.
2. Chứng minh **không** resolve được `CLOSED` (và không resolve lần hai khi đã `RESOLVED`).
3. Chứng minh Guide **không** có path acknowledge / escalate (không endpoint mới; TM-only giữ nguyên).
4. Chứng minh khi operation plan → `COMPLETED`, mọi incident chưa `CLOSED` trở thành `CLOSED` (idempotent).
5. Chứng minh `IncidentCreatedEvent` **luôn** tạo in-app cho TM + ops + assigned guides; parent **chỉ** khi có `affectedStudentIds`.
6. Chứng minh missing-student **không** double-send staff qua `IncidentCreatedEvent`.
7. Chứng minh tracking resolve và field resolve **cùng rule**.
8. Chứng minh TM web resolve **vẫn** từ chối `OPEN` nếu chưa acknowledge (`INC_MUST_ACKNOWLEDGE`).

---

## 3. Test Scope

### In scope

| Layer | What |
|-------|------|
| API unit/integration | `PATCH /api/v1/incidents/{id}/resolve`; `POST /api/v1/tracking/incidents/{id}/resolve`; listener; complete-tour archive |
| Policy | `assertCanReportOnTour`; CLOSED lock |
| Mobile (manual / widget) | Nút **Đã giải quyết**; dialog note bắt buộc; ẩn khi RESOLVED/CLOSED / tour read-only |
| Notify | `NotificationService.createInApp` recipients + type + priority + actionPath |

### Out of scope

- Đổi nhãn VI status/severity
- Sửa TM acknowledge / escalate API
- Auto-escalate scheduler BR-102 (chỉ regression “không đụng”)
- DELETE incident
- Nút UI “Đóng sự cố” thủ công
- Push FCM delivery / LiveKit / GPS

---

## 4. Test Approach

| Technique | Apply |
|-----------|--------|
| Equivalence | status × actor × severity |
| Boundary | note empty / 19 chars / 20 chars / 3000; CLOSED vs RESOLVED |
| Decision table | notify staff vs parent vs missing-student |
| State transition | OPEN→RESOLVED (field); *→CLOSED (archive) |
| Negative | parent resolve; stranger; CLOSED resolve; TM resolve OPEN |
| Isolation | mock `NotificationService`; không hit production DB |

**Automation first:** JUnit 5 + Mockito (cùng style `IncidentNotificationListenerTest`, `IncidentServiceImpl` tests). Flutter: chỉ nếu đã có incident detail widget test; không bắt buộc golden mới.

---

## 5. Feature Interaction Matrix

| Feature A | Feature B | Interaction | Test |
|-----------|-----------|-------------|------|
| Field resolve | Closing gate | OPEN phải resolve trước khi complete; sau complete archive CLOSED | TC-INC2-030, TC-INC2-031 |
| Field resolve | TM resolve | Field cho phép OPEN→RESOLVED; TM không | TC-INC2-010, TC-INC2-016 |
| Create notify | Missing-student | Không publish IncidentCreated từ handleMissingStudent | TC-INC2-044 |
| Create notify | Parent | Parent chỉ khi có HS | TC-INC2-040, TC-INC2-041 |
| Archive | Idempotent complete | Complete lần 2 không lỗi; vẫn CLOSED | TC-INC2-032 |
| Tracking resolve | Field resolve | Cùng reject CLOSED + note required + event | TC-INC2-020 |

---

## 6. Test Conditions

| ID | Condition | Expected |
|----|-----------|----------|
| COND-01 | Actor assigned Guide, status OPEN, severity CRITICAL, note ≥20 | 200 RESOLVED + IncidentResolvedEvent |
| COND-02 | Actor assigned, status CLOSED | 409 INC_ALREADY_CLOSED |
| COND-03 | Actor assigned, status RESOLVED | 409 INC_ALREADY_RESOLVED |
| COND-04 | Actor parent / not on tour | 403 INC_TOUR_FORBIDDEN |
| COND-05 | Note blank hoặc <20 | 400 validation |
| COND-06 | Plan COMPLETED, incidents RESOLVED/OPEN leftover | tất cả → CLOSED |
| COND-07 | IncidentCreated, affected=[] | staff notified; 0 parent |
| COND-08 | IncidentCreated, affected=[student] | staff + parent |
| COND-09 | handleMissingStudent | staff via MissingStudent path only |
| COND-10 | Guide gọi acknowledge/escalate field | 404/405 — không có endpoint |

---

## 7. Test Cases

### 7.1 Field resolve — happy / policy

| TC ID | Title | Priority | Precondition | Steps | Expected | Maps |
|-------|-------|----------|--------------|-------|----------|------|
| TC-INC2-010 | Guide resolve OPEN CRITICAL không cần ack | P0 | Incident OPEN + CRITICAL; Guide assigned | PATCH resolve + note ≥20 | 200; status RESOLVED; `resolvedBy`=`guideId`; `resolvedAt` set; `IncidentResolvedEvent` | GAP-INC-001 |
| TC-INC2-011 | Guide resolve OPEN LOST_STUDENT | P0 | type LOST_STUDENT, OPEN | PATCH resolve | 200 RESOLVED | GAP-INC-001 |
| TC-INC2-012 | Guide resolve ACKNOWLEDGED | P1 | TM đã ack | PATCH resolve | 200 RESOLVED | GAP-INC-001 |
| TC-INC2-013 | Guide resolve ESCALATED | P1 | status ESCALATED | PATCH resolve | 200 RESOLVED | GAP-INC-001 |
| TC-INC2-014 | Reporter (không còn assigned?) vẫn resolve nếu policy cho reporter | P2 | `reportedBy`=actor | PATCH resolve | 200 hoặc 403 đúng `assertCanReportOnTour` hiện tại | GAP-INC-001 |
| TC-INC2-015 | Teacher assigned resolve MEDIUM | P2 | Teacher trên roster tour | PATCH resolve | 200 RESOLVED | GAP-INC-001 |

### 7.2 Field resolve — negative

| TC ID | Title | Priority | Steps | Expected | Maps |
|-------|-------|----------|-------|----------|------|
| TC-INC2-016 | Guide không resolve CLOSED | P0 | status CLOSED; PATCH resolve | 409 `INC_ALREADY_CLOSED`; không đổi row | GAP-INC-001 |
| TC-INC2-017 | Guide không resolve lại RESOLVED | P0 | đã RESOLVED | 409 `INC_ALREADY_RESOLVED` | GAP-INC-001 |
| TC-INC2-018 | Note trống / whitespace | P0 | `{ "resolutionNote": "   " }` | 400 | GAP-INC-001 |
| TC-INC2-019 | Note 19 ký tự | P1 | Size min 20 | 400 | reuse DTO |
| TC-INC2-021 | Parent PATCH resolve | P0 | parent JWT | 403 | policy |
| TC-INC2-022 | Guide tour khác | P0 | assigned plan B, incident plan A | 403 `INC_TOUR_FORBIDDEN` | policy |
| TC-INC2-023 | Không có field ACK endpoint | P0 | PATCH/POST `…/acknowledge` trên `/api/v1/incidents` | 404/405 | GAP-INC-002 |
| TC-INC2-024 | Không có field ESCALATE endpoint | P0 | tương tự | 404/405 | GAP-INC-002 |

### 7.3 Tracking resolve align

| TC ID | Title | Priority | Steps | Expected | Maps |
|-------|-------|----------|-------|----------|------|
| TC-INC2-020 | Tracking resolve OPEN + note | P0 | `POST /api/v1/tracking/incidents/{id}/resolve` | RESOLVED + event; note persisted | GAP-INC-008 |
| TC-INC2-025 | Tracking resolve CLOSED | P0 | POST tracking resolve | 409 CLOSED | GAP-INC-008 |
| TC-INC2-026 | Tracking resolve thiếu note | P0 | body rỗng / note blank | 400 | GAP-INC-008 |

### 7.4 TM resolve regression

| TC ID | Title | Priority | Steps | Expected | Maps |
|-------|-------|----------|-------|----------|------|
| TC-INC2-027 | TM resolve OPEN chưa ack | P0 | `PATCH /management/incidents/{id}/resolve` | 409 `INC_MUST_ACKNOWLEDGE` | GAP-INC-007 |
| TC-INC2-028 | TM resolve sau ACK | P1 | ack rồi resolve | 200 RESOLVED | GAP-INC-007 |
| TC-INC2-029 | TM acknowledge / escalate không đổi | P1 | existing management tests vẫn pass | green | GAP-INC-002 |

### 7.5 Archive on COMPLETED

| TC ID | Title | Priority | Precondition | Steps | Expected | Maps |
|-------|-------|----------|--------------|-------|----------|------|
| TC-INC2-030 | Complete tour đóng incident còn lại | P0 | Plan closable (không còn OPEN/ACK/ESC **hoặc** fixture bypass gate bằng RESOLVED + 1 row đã RESOLVED); incidents RESOLVED | `completeTour` / completeFromClosingChecklist | mọi incident plan → CLOSED | GAP-INC-003 |
| TC-INC2-031 | Complete đóng cả RESOLVED lẫn (nếu có) status khác ≠ CLOSED | P0 | Mix RESOLVED + (nếu test helper set trực tiếp) | complete | tất cả CLOSED; không DELETE | GAP-INC-003, BR-58 |
| TC-INC2-032 | Complete lần 2 idempotent | P1 | đã CLOSED | complete lại / archive helper 2 lần | vẫn CLOSED; không exception | GAP-INC-003 |
| TC-INC2-033 | Incident plan khác không bị CLOSED | P0 | 2 plans | complete plan A | plan B nguyên status | GAP-INC-003 |

*Ghi chú:* Hard gate chặn complete khi còn OPEN. TC-INC2-030 dùng incident đã RESOLVED (happy path thật). Archive của OPEN chỉ cover bằng unit gọi thẳng helper `archiveIncidentsForCompletedPlan` nếu gate không cho lọt.

### 7.6 Notification

| TC ID | Title | Priority | Event payload | Expected | Maps |
|-------|-------|----------|---------------|----------|------|
| TC-INC2-040 | LOW không HS vẫn notify TM/ops | P0 | severity LOW, affected=[] | `createInApp` ≥1 TM + ≥1 ops (nếu fixture có); **0** parent; type `INCIDENT_ALERT`; priority LOW; actionPath `/tour-manager/incidents` | GAP-INC-004, GAP-INC-005 |
| TC-INC2-041 | Có HS → parent + staff | P0 | affected=[studentId] | parent recipients + staff | GAP-INC-005 |
| TC-INC2-042 | HIGH → priority HIGH | P1 | severity HIGH | `NotificationPriority.HIGH` | mapPriority |
| TC-INC2-043 | CRITICAL → priority CRITICAL | P1 | severity CRITICAL | `NotificationPriority.CRITICAL` | mapPriority |
| TC-INC2-044 | Missing-student không publish IncidentCreated | P0 | `handleMissingStudent` | verify `publishEvent(IncidentCreatedEvent)` never; staff chỉ `MISSING_STUDENT` / escalated listener | GAP-INC-006 |
| TC-INC2-045 | Assigned guides nhận INCIDENT_ALERT | P1 | plan có 2 HDV | cả 2 trong recipient set | GAP-INC-004 |
| TC-INC2-046 | Listener lỗi notify không rollback create | P2 | `createInApp` throws | create incident vẫn committed (AFTER_COMMIT pattern) | NFR |

### 7.7 Mobile Guide (manual / widget)

| TC ID | Title | Priority | Steps | Expected |
|-------|-------|----------|-------|----------|
| TC-INC2-050 | Nút hiện khi OPEN + tour đang chạy | P0 | mở chi tiết | **Đã giải quyết** visible |
| TC-INC2-051 | Nút hiện ACKNOWLEDGED / ESCALATED | P1 | đổi status | visible |
| TC-INC2-052 | Ẩn khi RESOLVED / CLOSED | P0 | | không nút; hiện `resolutionNote` nếu có |
| TC-INC2-053 | Tour completed / read-only | P0 | tab Đã xong | không nút |
| TC-INC2-054 | Dialog note bắt buộc | P0 | bấm nút, submit trống | validation; không gọi API |
| TC-INC2-055 | Submit thành công | P0 | note hợp lệ | gọi PATCH resolve; refresh detail + list |

### 7.8 Invariants (không đổi)

| TC ID | Title | Priority | Expected |
|-------|-------|----------|----------|
| TC-INC2-060 | BR-102 scheduler file không sửa hành vi | P1 | `autoEscalateStaleIncidents` existing tests green |
| TC-INC2-061 | Evidence trên CLOSED vẫn lock | P1 | existing CLOSED evidence test green |
| TC-INC2-062 | Không DELETE | P0 | không có `deleteById` mới trên incident |

---

## 8. Test Data Requirements

| Data | Classification | Source |
|------|----------------|--------|
| Guide / TM / parent / student UUIDs | SYNTHETIC | unit fixtures — **không** copy PII production |
| Incident rows | SYNTHETIC | in-memory / `@DataJpaTest` |
| Seed SQL (optional e2e) | SYNTHETIC | `06-Testing/seed_data_example/seed_incident_gps_tour_guide.sql` |

Không dùng số điện thoại / CCCD thật.

---

## 9. Test Environment

| Item | Value |
|------|--------|
| Unit | JUnit 5, Mockito, Spring test slices hiện có |
| Package gợi ý | `com.ventourkids.features.incident.service` · `…notification` · `…tracking` · closing |
| Mobile | Flutter test / manual trên device Guide seed |
| Staging e2e | optional sau unit P0 green |

---

## 10. Entry / Exit Criteria

### Entry
- [ ] IMP-002 EDS approved hoặc cùng PR với code
- [ ] Baseline TEST-001 vẫn chạy được
- [ ] Không migration blocking

### Exit (P0 must pass)
- [ ] TC-INC2-010, 016, 030, 040, 041
- [ ] TC-INC2-020, 025, 027, 044
- [ ] Không regress BR-102 / CLOSED evidence
- [ ] Coverage: nhánh resolve CLOSED + listener no-students ≥ 1 assert mỗi nhánh

---

## 11. Traceability Matrix

| Requirement | Test cases |
|-------------|------------|
| GAP-INC-001 field resolve | TC-INC2-010…015, 016…019, 021, 022 |
| GAP-INC-002 no Guide ack/esc | TC-INC2-023, 024, 029 |
| GAP-INC-003 archive CLOSED | TC-INC2-030…033 |
| GAP-INC-004 staff notify always | TC-INC2-040, 042, 043, 045 |
| GAP-INC-005 parent iff students | TC-INC2-040, 041 |
| GAP-INC-006 no double missing-student | TC-INC2-044 |
| GAP-INC-007 TM resolve unchanged | TC-INC2-027, 028 |
| GAP-INC-008 tracking align | TC-INC2-020, 025, 026 |
| Mobile UI | TC-INC2-050…055 |
| BR-58 / BR-102 / CLOSED lock | TC-INC2-060…062 |

---

## 12. Risks & Assumptions

| Risk | Mitigation |
|------|------------|
| Complete path lệch (`completeManually` vs checklist) | Archive helper gọi từ mọi COMPLETED writer |
| `ResolveIncidentRequest` min 20 bất ngờ với Guide | Document + TC-INC2-019; mobile hint ≥20 ký tự |
| Staff notify volume (mọi DELAY) | Accepted product; không throttle trong IMP-002 |
| Gate chặn test archive OPEN | Unit-test helper trực tiếp |

**Assumption:** `assertCanReportOnTour` đã cover assigned Guide/Teacher + reporter — IMP-002 không viết lại policy, chỉ gọi.

---

## PHỤ LỤC

### A. Suggested test class names

```
IncidentServiceFieldResolveTest
TrackingIncidentServiceResolveAlignTest
TourClosingIncidentArchiveTest
IncidentNotificationListenerTest   // extend existing
```

### B. Tài liệu tham chiếu

| Document | Path |
|----------|------|
| TDD template | `00-Policy/PHASE-4_Test-Spec.md` |
| EDS-002 | `04-Implement/incident/KTBMS-INCIDENT-EDS-002_Field_Resolve_Notify_Archive.md` |
| TEST-001 | `04-Implement/incident/TEST-INCIDENT-001.md` |

---

*ISO/IEC/IEEE 29119 TDD — KTBMS-INCIDENT-TEST-002.*
