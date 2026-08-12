# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0
# Incident Workflow Fixes — Field Resolve · Staff Notify · Post-tour Archive

| Field | Value |
|-------|-------|
| **Document ID** | `KTBMS-INCIDENT-IMP-002` |
| **Version** | `1.0` |
| **Date** | `2026-08-12` |
| **Status** | `Draft` |
| **Document Owner** | `G70 — Incident / Field Ops` |
| **Author** | `G70 Backend + Mobile` |
| **Reviewed by** | `[ ] Pending` |
| **DPO Sign-off** | `[ ] Pending` *(module Confidential — student context on incidents)* |
| **Approved by** | `[ ] Pending` |
| **Last Review** | `2026-08-12` |
| **Based on EDS** | `v2.0` (`00-Policy/PHASE-3_EDS.md`) |
| **Parent spec** | `04-Implement/incident/EDS-INCIDENT-001.md` (`KTBMS-INCIDENT-IMP-001`) |
| **Paired TDD** | `04-Implement/incident/KTBMS-INCIDENT-TDD-002_Field_Resolve_Notify_Archive.md` |

> **Phạm vi:** delta trên Epic 17 đã ship. Không redesign lifecycle, không đổi nhãn VI, không đụng TM acknowledge/escalate, không đụng BR-102 scheduler.

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-08-12 | G70 | Tạo IMP-002 — field resolve, notify TM mọi sự cố mới, archive CLOSED khi plan COMPLETED |

---

## MỤC LỤC

1. [Tổng quan Module](#1-tổng-quan-module)
2. [Ma trận Truy vết (Traceability Matrix)](#2-ma-trận-truy-vết-traceability-matrix)
3. [Architecture Decision Records (ADR)](#3-architecture-decision-records-adr)
4. [Non-Functional Requirements & SLA](#4-non-functional-requirements--sla)
5. [Static Modeling (Mô hình Tĩnh)](#5-static-modeling-mô-hình-tĩnh)
6. [Dynamic Modeling (Mô hình Động)](#6-dynamic-modeling-mô-hình-động)
7. [Domain Event Catalog](#7-domain-event-catalog)
8. [Interface Specification](#8-interface-specification)
9. [API Specification](#9-api-specification)
10. [Bảng mã lỗi](#10-bảng-mã-lỗi-error-codes)
11. [Quy trình Triển khai](#11-quy-trình-triển-khai-step-by-step)
12. [Rollback & Incident Runbook](#12-rollback--incident-runbook)
13. [Kịch bản Kiểm thử Chi tiết](#13-kịch-bản-kiểm-thử-chi-tiết)
14. [Phương pháp Xác minh](#14-phương-pháp-xác-minh)
15. [Mẫu thử thực tế](#15-mẫu-thử-thực-tế-api-verification-samples)
16. [Bảng tổng hợp phân quyền](#16-bảng-tổng-hợp-phân-quyền-authorization-matrix)
17. [AI Prompt Constraints (CASE 2.0)](#17-ai-prompt-constraints-case-20)

---

## 1. Tổng quan Module

Đóng 3 gap vận hành hiện trường: Guide không chốt được sự cố → cổng đóng tour kẹt; TM không nhận in-app khi tạo sự cố thường (listener return sớm nếu không có HS); `CLOSED` có trong enum nhưng không bao giờ được set.

| Field | Value |
|-------|-------|
| **Module Name** | Incident workflow delta (resolve / notify / archive) |
| **Bounded Context** | Field Operations + Tour Management + Notification |
| **Data Classification** | `Confidential` |
| **Compliance Scope** | `PDPA / Luật 91/2025` |
| **Upstream Dependencies** | `IncidentService`, `IncidentReviewService`, `TourClosingService`, `OperationPlanService` |
| **Downstream Consumers** | Notification in-app, Guide mobile, TM web list, closing hard gate `incidents` |

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Requirement ID | Loại | Mô tả yêu cầu | Thành phần Code | Compliance Target | ADR liên quan |
|----------------|------|---------------|-----------------|-------------------|---------------|
| GAP-INC-001 | US | Guide resolve mọi status/severity (trừ CLOSED) + `resolutionNote` | `IncidentService.resolveFieldIncident` · `IncidentController.PATCH /{id}/resolve` | — | ADR-INC-002-01 |
| GAP-INC-002 | BR | Guide không acknowledge / escalate | Không thêm endpoint field; giữ `IncidentManagementController` + `INCIDENT_MANAGE` | Least privilege | ADR-INC-002-01 |
| GAP-INC-003 | BR / FR-23 | Plan `COMPLETED` → mọi incident chưa CLOSED thành `CLOSED` | `TourClosingService.completeTour` + `OperationPlanService.completeFromClosingChecklist` / `completeManually` | Append-only status | ADR-INC-002-02 |
| GAP-INC-004 | FR-24 | Mọi `IncidentCreatedEvent` notify TM + ops + assigned guides | `IncidentNotificationListener.onIncidentCreated` | — | ADR-INC-002-03 |
| GAP-INC-005 | BR | Parent notify chỉ khi có `affectedStudentIds` | cùng listener, không early-return cả handler | PDPA minimize | ADR-INC-002-03 |
| GAP-INC-006 | BR-103 | Missing-student không double-notify staff | `handleMissingStudent` không publish `IncidentCreatedEvent` | — | ADR-INC-002-03 |
| GAP-INC-007 | US | TM resolve web giữ rule cũ (phải acknowledge trừ conflict) | `IncidentReviewServiceImpl.resolveIncident` | — | ADR-INC-002-01 |
| GAP-INC-008 | BR | Tracking resolve cùng rule field resolve | `TrackingIncidentService.resolveIncident` | — | ADR-INC-002-01 |
| BR-58 | BR | Không DELETE incident | Không thêm delete | Audit | IMP-001 |
| BR-102 | BR | Auto-escalate OPEN > 30' không đổi | `autoEscalateStaleIncidents` untouched | — | IMP-001 |

---

## 3. Architecture Decision Records (ADR)

### ADR-INC-002-01 — Field resolve tách khỏi TM resolve

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Deciders** | G70 Product + Backend |
| **Date** | `2026-08-12` |

#### Bối cảnh
TM resolve bắt buộc `ACKNOWLEDGED`/`ESCALATED` (`INC_MUST_ACKNOWLEDGE`). Guide không có API/UI → sự cố `OPEN` chặn cổng đóng tour (`BLOCKING_INCIDENT_STATUSES`).

#### Các phương án đã xem xét

| Phương án | Ưu | Nhược |
|-----------|----|-------|
| A. Nới TM resolve cho Guide (cùng endpoint + `INCIDENT_MANAGE`) | Một code path | Guide không có permission; phá least-privilege |
| B. Field `PATCH /incidents/{id}/resolve` — OPEN→RESOLVED mọi severity | Guide chốt hiện trường; TM giữ ack/escalate | Hai rule resolve |
| C. Chỉ LOW/MEDIUM được Guide resolve | An toàn hơn | User chốt: mọi mức, kể cả CRITICAL / LOST_STUDENT |

#### Quyết định
Chọn **B + C bị supersede bởi product**: Guide/Teacher assigned (hoặc reporter) resolve mọi status trừ `CLOSED`/`RESOLVED`, mọi severity. Tái sử dụng `ResolveIncidentRequest` (`@NotBlank` `@Size(min=20,max=3000)`). Publish `IncidentResolvedEvent`.

#### Hệ quả
- **+** Cổng đóng tour không phụ thuộc TM online.
- **−** Hai policy resolve (field vs TM). Giảm thiểu: tracking resolve **align field**, không giữ “set RESOLVED bỏ note”.

---

### ADR-INC-002-02 — Archive CLOSED trên transition plan COMPLETED

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Date** | `2026-08-12` |

#### Bối cảnh
`CLOSED` = archival hậu tour (IMP-001) nhưng không có writer. Completing tour không đụng `incident_reports`.

#### Quyết định
Trong cùng transaction với `COMPLETED`: mọi incident `tour_instance_id` / `operation_plan_id` = plan, status ≠ `CLOSED` → `CLOSED`. Idempotent. Không thêm nút “Đóng sự cố” trên UI.

Hook bắt buộc: `TourClosingService.completeTour` sau `completeFromClosingChecklist` thành công; và mọi path `OperationPlan` → `COMPLETED` (`completeManually` / state machine) để không lệch nếu complete không qua checklist.

Cổng đóng tour **vẫn** yêu cầu không còn OPEN/ACKNOWLEDGED/ESCALATED **trước** complete. Archive chạy **sau** khi plan đã COMPLETED.

#### Hệ quả
- **+** `CLOSED` có nghĩa vận hành.
- **−** Incident còn `OPEN` không complete được — Guide phải resolve trước (đúng gate).

---

### ADR-INC-002-03 — Staff notify trên mọi IncidentCreatedEvent

| Field | Value |
|-------|-------|
| **Status** | `Accepted` |
| **Date** | `2026-08-12` |

#### Bối cảnh
`onIncidentCreated` return nếu không có `affectedStudentIds` → DELAY không HS không báo ai. Comment FR-24 nói báo TM theo severity — code chỉ báo parent.

#### Quyết định
Mọi `IncidentCreatedEvent`: luôn `createInApp` staff = `TOUR_MANAGER` + `TOUR_OPERATOR_STAFF` ACTIVE + assigned guides (cùng resolver mất HS). Type `INCIDENT_ALERT`. Priority `mapPriority(severity)`. Title `buildIncidentTitle`. `actionPath` `/tour-manager/incidents`.

Parent notify **chỉ khi** `affectedStudentIds` non-empty.

`handleMissingStudent` **không** publish `IncidentCreatedEvent` (giữ hôm nay) — staff chỉ qua `MissingStudentEscalatedEvent` / `MISSING_STUDENT`.

---

## 4. Non-Functional Requirements & SLA

### 4.1. Performance & Availability

| Category | Requirement | Target SLA | Measurement |
|----------|-------------|------------|-------------|
| Latency | `PATCH /incidents/{id}/resolve` p99 | `< 300ms` (không tính push) | unit + staging curl |
| Notify | Staff in-app sau commit create | AFTER_COMMIT, không fail create nếu notify lỗi (giữ pattern listener hiện tại) | listener test |
| Archive | Batch update theo plan lúc COMPLETED | cùng TX complete; không N+1 chatty nếu có `update … WHERE` | service test |

### 4.2. Data Integrity & Retention

| Category | Target | Verification |
|----------|--------|--------------|
| Không DELETE incident | 100% | code review + no new delete |
| Status chỉ tiến (field: * → RESOLVED; complete: * → CLOSED) | không reopen | tests |
| `resolutionNote` bắt buộc khi resolve | min 20 chars (reuse DTO TM) | validation test |

### 4.3. Security

| Category | Target | Verification |
|----------|--------|--------------|
| Field resolve | `assertCanReportOnTour` | 403 parent / stranger |
| TM ack/escalate | `INCIDENT_MANAGE` only | không đổi |
| CLOSED lock | không resolve, không evidence | `INC_ALREADY_CLOSED` / `INC_ALREADY_RESOLVED` |

---

## 5. Static Modeling (Mô hình Tĩnh)

Không đổi schema `incident_reports`. Dùng cột sẵn: `status`, `resolved_by`, `resolved_at`, `resolution_note`, `tour_id`, `tour_instance_id`, `operation_plan_id`.

```plantuml
@startuml INC002_ClassDelta
skinparam classAttributeIconSize 0

interface IncidentService {
  + resolveFieldIncident(id, note, actorId): IncidentReportResponse
}

class IncidentServiceImpl
class IncidentAccessPolicyService {
  + assertCanReportOnTour(actor, tour)
}
class IncidentNotificationListener {
  + onIncidentCreated(IncidentCreatedEvent)
  + onMissingStudentEscalated(MissingStudentEscalatedEvent)
}
class TourClosingService {
  + completeTour(...)
}
class TrackingIncidentService {
  + resolveIncident(id, note, actor)
}

IncidentServiceImpl ..|> IncidentService
IncidentServiceImpl --> IncidentAccessPolicyService
IncidentNotificationListener ..> NotificationService
TourClosingService --> IncidentReportRepository : archive CLOSED
@enduml
```

---

## 6. Dynamic Modeling (Mô hình Động)

### 6.1. Sequence — Guide resolve (happy)

```plantuml
@startuml INC002_Seq_FieldResolve
actor Guide
participant IncidentController
participant IncidentServiceImpl
participant IncidentAccessPolicyService
database incident_reports
participant EventPublisher

Guide -> IncidentController : PATCH /api/v1/incidents/{id}/resolve\n{ resolutionNote }
IncidentController -> IncidentServiceImpl : resolveFieldIncident
IncidentServiceImpl -> IncidentAccessPolicyService : assertCanReportOnTour
IncidentServiceImpl -> IncidentServiceImpl : reject RESOLVED / CLOSED
IncidentServiceImpl -> incident_reports : status=RESOLVED, resolvedBy/At, note
IncidentServiceImpl -> EventPublisher : IncidentResolvedEvent
IncidentController --> Guide : 200 IncidentReportResponse
@enduml
```

### 6.2. Sequence — Create + notify (không HS)

```plantuml
@startuml INC002_Seq_NotifyNoStudents
participant IncidentServiceImpl
participant EventPublisher
participant IncidentNotificationListener
participant NotificationService

IncidentServiceImpl -> EventPublisher : IncidentCreatedEvent(affected=[])
EventPublisher -> IncidentNotificationListener : onIncidentCreated
IncidentNotificationListener -> NotificationService : createInApp staff (TM+ops+guides)
note right : KHÔNG return sớm\nKHÔNG gọi parent resolver
@enduml
```

### 6.3. State machine (invariant)

```plantuml
@startuml INC002_SM
[*] --> OPEN : create / missing-student

OPEN --> ACKNOWLEDGED : TM acknowledge
OPEN --> ESCALATED : TM escalate OR BR-102 timer
OPEN --> RESOLVED : Guide/Teacher field resolve\nOR tracking resolve (aligned)

ACKNOWLEDGED --> ESCALATED : TM escalate (manual only)
ACKNOWLEDGED --> RESOLVED : TM resolve OR field resolve

ESCALATED --> ACKNOWLEDGED : TM acknowledge
ESCALATED --> RESOLVED : TM resolve OR field resolve

RESOLVED --> CLOSED : plan COMPLETED archive
OPEN --> CLOSED : plan COMPLETED (chỉ nếu lọt — không xảy ra nếu gate đúng)
ACKNOWLEDGED --> CLOSED : plan COMPLETED
ESCALATED --> CLOSED : plan COMPLETED
CLOSED --> CLOSED : idempotent archive

note right of CLOSED
  Không resolve, không evidence.
  Không DELETE (BR-58).
end note
@enduml
```

**Invariant:** Guide không chuyển ACKNOWLEDGED/ESCALATED. Field resolve không đụng `acknowledged_by`. `CLOSED` chỉ từ archive COMPLETED.

---

## 7. Domain Event Catalog

### 7.1. Published

| Event | Trigger | Publisher | Subscriber | Async |
|-------|---------|-----------|------------|-------|
| `IncidentCreatedEvent` | `createIncident` only | `IncidentServiceImpl` | `IncidentNotificationListener` | AFTER_COMMIT |
| `IncidentResolvedEvent` | field resolve + TM resolve + tracking resolve | services | hiện có (nếu có) — không bắt buộc listener mới | AFTER_COMMIT |
| `MissingStudentEscalatedEvent` | `handleMissingStudent` | `IncidentServiceImpl` | listener staff+parent | AFTER_COMMIT |

### 7.2. Consumed

| Event | Handler | Action |
|-------|---------|--------|
| `IncidentCreatedEvent` | `onIncidentCreated` | staff always; parent if students |
| `MissingStudentEscalatedEvent` | `onMissingStudentEscalated` | không đổi |

Không publish `IncidentCreatedEvent` từ `handleMissingStudent`.

---

## 8. Interface Specification

```java
// IncidentService — @version 1.1 (additive)
IncidentReportResponse resolveFieldIncident(UUID incidentId, String resolutionNote, UUID actorId);
// @throws INC_NOT_FOUND
// @throws INC_TOUR_FORBIDDEN
// @throws INC_ALREADY_RESOLVED  // status RESOLVED
// @throws INC_ALREADY_CLOSED    // status CLOSED
// @throws INC_NOTE_REQUIRED     // blank / < 20 chars nếu không đi Bean Validation
```

Reuse `com.ventourkids.management.incidentreview.dto.ResolveIncidentRequest` hoặc DTO field cùng constraint — **không** nới min length lệch TM.

---

## 9. API Specification

### 9.1. Endpoints

| Method | Path | Auth | Who | Idempotent? |
|--------|------|------|-----|-------------|
| `PATCH` | `/api/v1/incidents/{id}/resolve` | JWT, `isAuthenticated()` + object ACL | Guide / Teacher assigned hoặc reporter | Yes nếu đã RESOLVED → 409 |
| `POST` | `/api/v1/tracking/incidents/{id}/resolve` | JWT (giữ) | cùng rule field | Yes → 409 CLOSED/RESOLVED |
| `PATCH` | `/api/v1/management/incidents/{id}/resolve` | `INCIDENT_MANAGE` | TM — **không đổi rule** | — |

### 9.2. `PATCH /api/v1/incidents/{id}/resolve`

**Request:**
```json
{ "resolutionNote": "Da dua hoc sinh nghi tai khu cho, theo doi 15 phut, phu huynh da duoc thong bao." }
```

**200:** `ApiResponse<IncidentReportResponse>` — `status=RESOLVED`, `resolvedBy`, `resolvedAt`, `resolutionNote`.

**409** `INC_ALREADY_CLOSED` / `INC_ALREADY_RESOLVED`.  
**400** note blank / quá ngắn.  
**403** `INC_TOUR_FORBIDDEN`.

---

## 10. Bảng mã lỗi (Error Codes)

| Code | HTTP | EN | VI | When |
|------|------|----|----|------|
| `INC_NOT_FOUND` | 404 | Incident not found | Không tìm thấy sự cố | id sai |
| `INC_TOUR_FORBIDDEN` | 403 | Not assigned | Không thuộc tour | ACL |
| `INC_ALREADY_CLOSED` | 409 | Cannot resolve closed | Sự cố đã đóng | status CLOSED |
| `INC_ALREADY_RESOLVED` | 409 | Already resolved | Sự cố đã giải quyết | status RESOLVED |
| `INC_MUST_ACKNOWLEDGE` | 409 | Must acknowledge | Phải tiếp nhận trước | **chỉ** TM web resolve từ OPEN |
| `INC_NOTE_REQUIRED` | 400 | Resolution note required | Cần ghi chú xử lý | note trống (nếu không dùng Bean Validation) |

Giữ `INC_ALREADY_CLOSED` cho evidence trên CLOSED.

---

## 11. Quy trình Triển khai (Step-by-Step)

### 11.1. Prerequisites
- [ ] IMP-001 đã hiểu (không rewrite Epic 17)
- [ ] TDD-002 tests viết trước / cùng PR
- [ ] Không migration (schema đủ)

### 11.2. Implementation Steps
1. `IncidentService.resolveFieldIncident` + controller PATCH + policy.
2. Align `TrackingIncidentService.resolveIncident` (note bắt buộc, reject CLOSED/RESOLVED, `IncidentResolvedEvent`).
3. Archive helper gọi từ complete paths.
4. Sửa `onIncidentCreated`: staff luôn; bỏ early-return cả method.
5. Mobile: nút **Đã giải quyết** + dialog note + refresh.
6. Tests § TDD-002.

### 11.3. Deployment
- [ ] API + mobile cùng release nếu Guide cần nút
- [ ] Notify không feature-flag (hành vi in-app)

---

## 12. Rollback & Incident Runbook

| Điều kiện | Hành động |
|-----------|-----------|
| Field resolve sai ACL | revert controller method; TM resolve vẫn dùng được |
| Notify spam TM | revert listener staff block; parent path độc lập |
| Archive nhầm CLOSED khi chưa complete | chỉ gọi helper sau transition COMPLETED thành công |

Không rollback schema. Revert git files listed in TDD §7.

---

## 13. Kịch bản Kiểm thử Chi tiết

Xem **TDD-002** (nguồn oracle). Tóm tắt bắt buộc:

- Guide resolve OPEN CRITICAL không cần acknowledge.
- Guide không resolve CLOSED.
- Complete tour → remaining incidents CLOSED.
- Create LOW không HS → vẫn notify TM/ops.
- Create có HS → parent + staff.

Test data: `SYNTHETIC` only.

---

## 14. Phương pháp Xác minh

```sql
-- Sau Guide resolve
SELECT status, resolved_by, resolution_note
FROM incident_reports WHERE id = :id;
-- status = RESOLVED

-- Sau complete tour
SELECT status FROM incident_reports
WHERE tour_instance_id = :planId;
-- all CLOSED

-- Notify (staging)
SELECT type, priority, recipient
FROM notifications
WHERE target_id = :incidentId AND type = 'INCIDENT_ALERT';
```

---

## 15. Mẫu thử thực tế (API Verification Samples)

```bash
# Guide resolve
curl -X PATCH "$API/api/v1/incidents/$INCIDENT_ID/resolve" \
  -H "Authorization: Bearer $GUIDE_JWT" \
  -H "Content-Type: application/json" \
  -d '{"resolutionNote":"Da xu ly tai hien truong, hoc sinh on dinh, phu huynh da biet."}'
```

Expected: 200, `"status":"RESOLVED"`.

```bash
# CLOSED → 409
curl -X PATCH "$API/api/v1/incidents/$CLOSED_ID/resolve" \
  -H "Authorization: Bearer $GUIDE_JWT" \
  -H "Content-Type: application/json" \
  -d '{"resolutionNote":"Khong duoc phep resolve su co da dong sau tour."}'
```

---

## 16. Bảng tổng hợp phân quyền (Authorization Matrix)

| Action | Guide assigned / reporter | Teacher assigned | TM (`INCIDENT_MANAGE`) | Parent | Ops staff |
|--------|---------------------------|------------------|------------------------|--------|-----------|
| Create / evidence | ✅ tour running | ✅ | ✅ | ❌ | ✅ |
| Field `PATCH …/resolve` | ✅ | ✅ | ✅ nếu `assertCanReportOnTour` | ❌ | ✅ nếu participant |
| TM acknowledge / escalate | ❌ | ❌ | ✅ | ❌ | ❌ trừ có `INCIDENT_MANAGE` |
| TM `PATCH management/…/resolve` | ❌ | ❌ | ✅ (vẫn bắt acknowledge nếu OPEN) | ❌ | ❌ |
| Receive create notify | assigned guides ✅ | ❌ trừ grant | ✅ all ACTIVE TM | ✅ nếu con trong list | ✅ all ACTIVE ops |

---

## 17. AI Prompt Constraints (CASE 2.0)

### 17.1 Constraint Summary

| # | Constraint | Source | Last Verified |
|---|-----------|--------|---------------|
| C1 | Field resolve: mọi status trừ RESOLVED/CLOSED, mọi severity; note bắt buộc (≥20) | ADR-INC-002-01 | 2026-08-12 |
| C2 | Không thêm Guide acknowledge/escalate | GAP-INC-002 | 2026-08-12 |
| C3 | CLOSED chỉ khi plan COMPLETED; cùng TX; idempotent | ADR-INC-002-02 | 2026-08-12 |
| C4 | `onIncidentCreated` luôn staff notify; parent chỉ khi có HS; không early-return cả handler | ADR-INC-002-03 | 2026-08-12 |
| C5 | Không publish `IncidentCreatedEvent` từ `handleMissingStudent` | GAP-INC-006 | 2026-08-12 |
| C6 | Không đổi nhãn VI, BR-102, không DELETE | Do-not-change | 2026-08-12 |
| C7 | Tracking resolve align field resolve | GAP-INC-008 | 2026-08-12 |
| C8 | TM web resolve giữ `INC_MUST_ACKNOWLEDGE` với OPEN | GAP-INC-007 | 2026-08-12 |

### 17.2 Injection Block

```
[CONSTRAINT BLOCK — Module: Incident IMP-002]
Theo KTBMS-INCIDENT-IMP-002 và TDD-002:

1. PATCH /api/v1/incidents/{id}/resolve — Guide/Teacher assigned or reporter; OPEN/ACKNOWLEDGED/ESCALATED → RESOLVED; note required; publish IncidentResolvedEvent.
2. Do not add field acknowledge/escalate. Do not change TM those APIs or BR-102.
3. On operation plan COMPLETED, set all plan incidents not CLOSED → CLOSED. No extra UI button.
4. IncidentCreatedEvent: always notify TM+ops+assigned guides (INCIDENT_ALERT, mapPriority). Parent only if affectedStudentIds non-empty. Remove handler-wide early return when no students.
5. handleMissingStudent must NOT publish IncidentCreatedEvent.
6. Align POST /api/v1/tracking/incidents/{id}/resolve to the same field rules.
7. Mobile: “Đã giải quyết” + required note; hide if RESOLVED/CLOSED or tour read-only.
8. No schema drop/delete. Match existing Java/Flutter style. No extra refactors.

[TASK BLOCK]
Implement IMP-002. Tests must cover TDD-002 TC list. Output follows §8–§10 of this EDS.
```

---

## PHỤ LỤC

### A. Glossary

| Thuật ngữ | Định nghĩa |
|-----------|------------|
| Field resolve | Guide/Teacher chốt `RESOLVED` trên `/api/v1/incidents/{id}/resolve` |
| Archive | Chuyển `CLOSED` khi plan `COMPLETED` |
| Staff notify | In-app tới mọi TM + ops ACTIVE + HDV được gán plan |

### B. Tài liệu tham chiếu

| Document | Path |
|----------|------|
| EDS template | `00-Policy/PHASE-3_EDS.md` |
| Epic 17 EDS | `04-Implement/incident/EDS-INCIDENT-001.md` |
| TDD-002 | `04-Implement/incident/KTBMS-INCIDENT-TDD-002_Field_Resolve_Notify_Archive.md` |

---

*EDS v2.0 delta — KTBMS-INCIDENT-IMP-002.*
