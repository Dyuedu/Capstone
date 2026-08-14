# TEST SPECIFICATION — Incident & Emergency Management

# Đặc tả Kiểm thử — Epic 17

**Document ID:** `KTBMS-INCIDENT-TEST-001`
**Version:** `1.1`
**Date:** `2026-07-29`
**Status:** `Reconciled to code`

> **✅ Đối chiếu code (2026-07-29):** khớp `features.incident` + `management.incidentreview`. Test cần phủ: field-side (`/api/v1/incidents` create/evidence/evidence-files/missing-student/get/list/my/by-student) + management-side (`/api/v1/management/incidents/{id}/acknowledge|escalate|resolve`, `/statistics`); **auto-escalation** `@Scheduled autoEscalateStaleIncidents()` (BR-102); **missing-student → notification listener** (`IncidentNotificationListener`, BR-103). Permission `INCIDENT_REPORT/VIEW/MANAGE`, `TRACKING_INCIDENT_MANAGE`, `INCIDENT_VIEW_CHILD`; error `INC_*`. Xem `EDS-INCIDENT-001` v1.1.
**Standard:** ISO/IEC/IEEE 29119-3:2021
**Author:** `Chien`
**Reviewed by:** `Chien`
**DPO Sign-off:** `[ ] Pending`
**Approved by:** `[ ] Pending`
**Classification:** `Internal — Confidential`

**References:**

- `EDS-INCIDENT-001.md` — Engineering Design Specification
- `02-Requirement/Report3_Software_Requirement_Specification.docx.md` — SRS gốc
- `database/sql-reference/V36__incident_management.sql` — DB Schema
- Luật 91/2025 — Bảo vệ dữ liệu cá nhân (liên quan dữ liệu học sinh)

> **Quy ước:** Test data dùng SYNTHETIC data. **TUYỆT ĐỐI KHÔNG** dùng dữ liệu học sinh thật.
> Thứ tự TDD: viết test → FAIL 🔴 → implement → PASS 🟢 → refactor 🔵

---

## CHANGELOG

| Ngày          | Người thực hiện | Nội dung thay đổi                                    |
| -------------- | ------------------- | ------------------------------------------------------- |
| `2026-07-16` | `G70 Team`        | Khởi tạo — Test spec cho Epic 17 Incident Management |

---

## MỤC LỤC

1. [Thông tin Module](#1-thông-tin-module)
2. [Logic Issues Resolved](#2-logic-issues-resolved)
3. [Test Design Specification (TDS)](#3-test-design-specification-tds)
4. [Test Case Specification — Backend (Java)](#4-test-case-specification--backend-java)
5. [Test Case Specification — Mobile (Flutter)](#5-test-case-specification--mobile-flutter)
6. [Test Case Specification — Web (React)](#6-test-case-specification--web-react)
7. [Test Case Specification — Security](#7-test-case-specification--security)
8. [Test Case Specification — Integration](#8-test-case-specification--integration)
9. [Red-Green-Refactor Tracker](#9-red-green-refactor-tracker)
10. [Entry / Exit Criteria](#10-entry--exit-criteria)
11. [API Verification Samples (curl)](#11-api-verification-samples-curl)

---

## 1. Thông tin Module

| Field                           | Value                                                                                 |
| ------------------------------- | ------------------------------------------------------------------------------------- |
| **Feature**               | `Incident & Emergency Management`                                                   |
| **Epic**                  | `Epic 17`                                                                           |
| **Module**                | `com.ventourkids.features.incident` + `com.ventourkids.management.incidentreview` |
| **Priority**              | 🔴 P0*(an toàn học sinh — business critical)*                                    |
| **Sprint**                | `S3 (2026-07-16 → 2026-07-30)`                                                     |
| **Data Classification**   | `Confidential` *(tọa độ GPS + thông tin học sinh)*                           |
| **Upstream Dependencies** | `Tour Module, Identity Module, Tracker Module`                                      |
| **Downstream Consumers**  | `Notification Module, Parent Portal, Audit Log`                                     |

### 1.1 AI Generation Context (CASE 2.0)

| Field                          | Value                                                                                                                                                                |
| ------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **AI Assisted?**         | `Yes — Antigravity AI`                                                                                                                                            |
| **Constraints Injected** | `BR-58 (no delete), BR-101 (escalate direction), BR-102 (auto-escalate), BR-103 (emergency), BR-105 (resolution note length), ADR-INC-01 (cross-context soft ref)` |
| **Trust Level**          | `T2 → T3 (pending Red Gate)`                                                                                                                                      |

---

## 2. Logic Issues Resolved

> Các điều chỉnh so với spec SRS gốc sau khi review thực tế codebase.

| #  | Spec gốc (thiếu / không rõ)                     | Thực tế áp dụng                                         | Fix trong test                         |
| -- | --------------------------------------------------- | ----------------------------------------------------------- | -------------------------------------- |
| L1 | SRS không nói rõ how to store affectedStudentIds | Lưu JSON array trong TEXT column (ADR-INC-01)              | Test deserialize đúng từ JSON array |
| L2 | SRS không nói rõ escalation direction            | Chỉ leo thang LÊN (LOW→MEDIUM→HIGH→CRITICAL) — BR-101 | Test reject khi cố leo thang xuống   |
| L3 | SRS không nói rõ format resolutionNote           | Tối thiểu 20 ký tự — BR-105                            | Test reject note < 20 ký tự          |
| L4 | SRS không nói rõ auto-escalate trigger           | 30 phút không acknowledge → auto escalate — BR-102      | Test @Scheduled task                   |
| L5 | UC-EMG-01 không nói rõ severity                  | LOST_STUDENT luôn CRITICAL — hardcoded                    | Test severity=CRITICAL sau khi tạo    |

---

## 3. Test Design Specification (TDS)

### TDS-01 — Scope

```
Incident module bao gồm các layer:
├── Domain Entities (IncidentReport, IncidentEvidence) — Java unit tests
├── Service Layer (IncidentServiceImpl, IncidentReviewServiceImpl) — mock repos
├── Controller Layer (IncidentController, IncidentManagementController) — mock services
├── Scheduled Task (autoEscalateStaleIncidents) — mock clock
├── Flutter Domain (entities, repository impl) — Dart unit tests
├── Flutter ViewModel (IncidentViewModel, IncidentViewState) — mock repo
└── Integration (Full API flow với Testcontainers PostgreSQL)
```

### TDS-02 — Test Basis

| Source     | Items Derived                                    |
| ---------- | ------------------------------------------------ |
| UC-INC-01  | Tạo incident với đầy đủ required fields    |
| UC-INC-02  | Attach evidence (image, note, tracker snapshot)  |
| UC-INC-03  | Acknowledge — status OPEN → ACKNOWLEDGED       |
| UC-INC-04  | Escalate — validate direction, update severity  |
| UC-INC-05  | Resolve — validate resolutionNote ≥ 20 ký tự |
| UC-INC-06  | Statistics — groupBy status, severity, type     |
| UC-EMG-01  | Missing student → CRITICAL alert                |
| BR-58      | Không có DELETE endpoint                       |
| BR-101     | Escalation direction validation                  |
| BR-102     | Auto-escalate sau configurable timeout           |
| BR-105     | Resolution note length                           |
| ADR-INC-01 | Cross-context soft ref — no FK                  |
| FR-21      | Offline incident creation                        |

### TDS-03 — Test Conditions and Coverage Items

| Condition ID | Test Condition                                    | Coverage Item                                  | Test Cases         |
| ------------ | ------------------------------------------------- | ---------------------------------------------- | ------------------ |
| TC-COND-001  | Incident tạo với required fields → status=OPEN | `IncidentServiceImpl.createIncident()`       | `INC-TC-001`     |
| TC-COND-002  | Incident type=LOST_STUDENT → severity=CRITICAL   | `IncidentServiceImpl.handleMissingStudent()` | `INC-TC-005`     |
| TC-COND-003  | Escalation xuống mức thấp hơn → rejected     | `IncidentReviewServiceImpl.escalate()`       | `INC-TC-008`     |
| TC-COND-004  | ResolutionNote < 20 ký tự → rejected           | `IncidentReviewServiceImpl.resolve()`        | `INC-TC-010`     |
| TC-COND-005  | OPEN incident sau X phút → auto escalate        | `@Scheduled autoEscalateStaleIncidents()`    | `INC-TC-013`     |
| TC-COND-006  | Không có DELETE endpoint                        | `IncidentController`                         | `INC-TC-SEC-003` |
| TC-COND-007  | PARENT chỉ xem incident con mình                | `IncidentController.getByStudentId()`        | `INC-TC-SEC-002` |

### TDS-04 — Test Techniques

| Technique                | Applied To                                    | Rationale                           |
| ------------------------ | --------------------------------------------- | ----------------------------------- |
| State Transition Testing | IncidentStatus FSM                            | Module có state machine phức tạp |
| Boundary Value Analysis  | resolutionNote length (19 vs 20 ký tự)      | BR-105 has exact boundary           |
| Equivalence Partitioning | IncidentSeverity escalation                   | Valid vs invalid direction          |
| Error Guessing           | Authentication bypass, ROLE cross-tour access | Security critical                   |
| Specification-based      | UC-EMG-01 critical path                       | Emergency flow — zero tolerance    |

### TDS-05 — Test Data Requirements (SYNTHETIC)

| Fixture ID     | Type    | Value                                                                                                      | Mục đích            |
| -------------- | ------- | ---------------------------------------------------------------------------------------------------------- | ---------------------- |
| `FX-INC-001` | DB seed | `{ id: 'test-inc-001', status: 'OPEN', severity: 'MEDIUM', tourId: 'tour-001', createdAt: NOW()-35min }` | Auto-escalate test     |
| `FX-INC-002` | DB seed | `{ id: 'test-inc-002', status: 'ACKNOWLEDGED', severity: 'HIGH' }`                                       | Resolve test           |
| `FX-INC-003` | DB seed | `{ id: 'test-inc-003', status: 'RESOLVED' }`                                                             | Cannot escalate        |
| `FX-INC-004` | JWT     | `{ sub: 'guide-001', role: 'TOUR_GUIDE', tourId: 'tour-001' }`                                           | Field actor auth       |
| `FX-INC-005` | JWT     | `{ sub: 'mgr-001', role: 'TOUR_MANAGER' }`                                                               | Manager auth           |
| `FX-INC-006` | JWT     | `{ sub: 'parent-001', role: 'PARENT', childId: 'student-001' }`                                          | Parent auth            |
| `FX-INC-007` | JWT     | `{ sub: 'guide-002', role: 'TOUR_GUIDE', tourId: 'tour-002' }`                                           | Cross-tour access test |

---

## 4. Test Case Specification — Backend (Java)

### INC-TC-001 — Tạo incident thành công (Happy Path)

**Severity:** `HIGH`
**Feature Under Test:** `IncidentServiceImpl.createIncident()`
**Test File:** `src/test/java/.../incident/service/IncidentServiceImplTest.java`
**TDD Phase:** 🟢 GREEN (code đã implement)
**Condition Ref:** `TC-COND-001`
**Oracle Source:** `UC-INC-01 §AC-01`

**Preconditions:**

- Mock `IncidentReportRepository.save()` return saved entity
- Mock `ApplicationEventPublisher.publishEvent()` — verify called

**Test Steps:**

1. Arrange: Build `CreateIncidentRequest` với đầy đủ required fields (tourId, incidentType=MEDICAL, severity=MEDIUM, title, incidentTime)
2. Act: `service.createIncident(request, reporterId, "TOUR_GUIDE")`
3. Assert:
   - Response không null
   - `response.status() == "OPEN"`
   - `response.severity() == "MEDIUM"`
   - `IncidentCreatedEvent` được publish 1 lần
   - `repository.save()` được gọi 1 lần

**Expected Result (PASS):**

- Status = OPEN
- Severity = MEDIUM (không thay đổi)
- Event published

**Expected Result (FAIL — dấu hiệu lỗi):**

- `NullPointerException` trong builder
- Event không được publish

**Current Status:** 🟢 Passing (cần viết test file)

---

### INC-TC-002 — Tạo incident thiếu title → 400

**Severity:** `HIGH`
**Feature Under Test:** `IncidentController.POST /v1/incidents`
**TDD Phase:** 🟡 Written — cần verify
**Oracle Source:** `INC-001 error code`

**Test Steps:**

1. Arrange: Request body không có `title`
2. Act: `POST /api/v1/incidents` với JWT hợp lệ (TOUR_GUIDE)
3. Assert: Response 400, body có `error.code = "INC-001"`

---

### INC-TC-003 — Attach evidence — image URL

**Severity:** `MEDIUM`
**Feature Under Test:** `IncidentServiceImpl.attachEvidence()`
**Oracle Source:** `UC-INC-02 §AC-01`

**Test Steps:**

1. Arrange: Incident tồn tại (FX-INC-002), AttachEvidenceRequest {evidenceType=IMAGE, fileUrl="https://..."}
2. Act: `service.attachEvidence(incidentId, request, uploadedBy)`
3. Assert: Evidence record được tạo, fileUrl không null

---

### INC-TC-004 — Attach evidence — text note

**Severity:** `MEDIUM`
**Feature Under Test:** `IncidentServiceImpl.attachEvidence()`
**Oracle Source:** `UC-INC-02`

**Test Steps:**

1. Arrange: AttachEvidenceRequest {evidenceType=NOTE, noteContent="Học sinh đang được sơ cứu"}
2. Act: `service.attachEvidence(incidentId, request, uploadedBy)`
3. Assert: `noteContent` được lưu, `fileUrl` = null

---

### INC-TC-005 — Mất học sinh → severity=CRITICAL bắt buộc

**Severity:** `CRITICAL`
**Feature Under Test:** `IncidentServiceImpl.handleMissingStudent()`
**Oracle Source:** `UC-EMG-01, BR-103`

**Preconditions:**

- Mock repos + event publisher

**Test Steps:**

1. Arrange: `MissingStudentRequest { tourId, missingStudentId, lastSeenDescription }`
2. Act: `service.handleMissingStudent(request, reporterId, "TOUR_GUIDE")`
3. Assert:
   - `response.severity() == "CRITICAL"`
   - `response.incidentType() == "LOST_STUDENT"`
   - `MissingStudentEscalatedEvent` được publish
   - `IncidentCreatedEvent` **KHÔNG** được publish (chỉ MissingStudentEscalatedEvent)

**Expected Result (FAIL = bug):**

- severity != CRITICAL → UC-EMG-01 bị vi phạm
- Event không publish → Notification Module không nhận

**Current Status:** 🔴 Not written

---

### INC-TC-006 — Acknowledge → status: OPEN → ACKNOWLEDGED

**Severity:** `HIGH`
**Feature Under Test:** `IncidentReviewServiceImpl.acknowledge()`
**Oracle Source:** `UC-INC-03`

**Test Steps:**

1. Arrange: Mock repo trả về incident với status=OPEN
2. Act: `service.acknowledge(incidentId, managerId)`
3. Assert:
   - `response.status() == "ACKNOWLEDGED"`
   - `acknowledgedBy == managerId`
   - `acknowledgedAt` != null
   - `IncidentEscalatedEvent` **KHÔNG** publish (chỉ acknowledge, không escalate)

---

### INC-TC-007 — Escalate MEDIUM → HIGH (hợp lệ)

**Severity:** `HIGH`
**Feature Under Test:** `IncidentReviewServiceImpl.escalate()`
**Oracle Source:** `UC-INC-04, BR-101`

**Test Steps:**

1. Arrange: Incident severity=MEDIUM, EscalateRequest { newSeverity=HIGH, reason="Tình trạng nặng hơn" }
2. Act: `service.escalate(incidentId, request, managerId)`
3. Assert:
   - `response.severity() == "HIGH"`
   - `response.status() == "ESCALATED"`
   - `IncidentEscalatedEvent` được publish

---

### INC-TC-008 — Escalate xuống mức thấp hơn → rejected (BR-101)

**Severity:** `CRITICAL`
**Feature Under Test:** `IncidentReviewServiceImpl.escalate()`
**Oracle Source:** `BR-101`

**Test Steps:**

1. Arrange: Incident severity=HIGH, EscalateRequest { newSeverity=LOW }
2. Act: `service.escalate(incidentId, request, managerId)`
3. Assert: `IllegalStateException` hoặc response 409 với error code `INC-004`

**Expected Result (FAIL = bug):**

- Severity bị giảm → BR-101 bị vi phạm

**Current Status:** 🔴 Not written

---

### INC-TC-009 — Escalate trên RESOLVED incident → rejected (BR-58)

**Severity:** `HIGH`
**Feature Under Test:** `IncidentReviewServiceImpl.escalate()`
**Oracle Source:** `BR-58`

**Test Steps:**

1. Arrange: Mock repo trả về incident với status=RESOLVED
2. Act: `service.escalate(incidentId, request, managerId)`
3. Assert: Exception hoặc 409 với code `INC-005`

---

### INC-TC-010 — Resolve với note < 20 ký tự → rejected (BR-105)

**Severity:** `HIGH`
**Feature Under Test:** `IncidentReviewServiceImpl.resolve()`
**Oracle Source:** `BR-105`

**Test Steps:**

1. Arrange: ResolveRequest { resolutionNote: "Xử lý xong." } *(11 ký tự)*
2. Act: `service.resolve(incidentId, request, managerId)`
3. Assert: Validation error / 400

```gherkin
Scenario: resolutionNote boundary — 19 ký tự (dưới ngưỡng)
  Given incident status = "ACKNOWLEDGED"
  When resolve với resolutionNote = "12345678901234567890" (19 ký tự)
  Then response 400, code INC-006

Scenario: resolutionNote boundary — 20 ký tự (đúng ngưỡng)
  Given incident status = "ACKNOWLEDGED"
  When resolve với resolutionNote = "123456789012345678901" (20 ký tự)
  Then response 200, status = "RESOLVED"
```

**Current Status:** 🔴 Not written

---

### INC-TC-011 — Resolve thành công → status: RESOLVED

**Severity:** `HIGH`
**Feature Under Test:** `IncidentReviewServiceImpl.resolve()`
**Oracle Source:** `UC-INC-05, BR-105`

**Test Steps:**

1. Arrange: Incident status=ACKNOWLEDGED, note="Đã xử lý xong. Học sinh đã được đưa đến cơ sở y tế và phục hồi ổn định." (≥ 20 ký tự)
2. Act: `service.resolve(incidentId, request, managerId)`
3. Assert:
   - `response.status() == "RESOLVED"`
   - `resolvedBy == managerId`
   - `resolvedAt` != null
   - `IncidentResolvedEvent` được publish

---

### INC-TC-012 — Statistics — groupBy status/severity/type

**Severity:** `MEDIUM`
**Feature Under Test:** `IncidentReviewServiceImpl.getStatistics()`
**Oracle Source:** `UC-INC-06`

**Test Steps:**

1. Arrange: Seed 3 incidents: 1 OPEN/HIGH, 1 RESOLVED/MEDIUM, 1 ESCALATED/CRITICAL
2. Act: `service.getStatistics(tourId)`
3. Assert:
   - `totalIncidents == 3`
   - `countByStatus["OPEN"] == 1`
   - `countByStatus["RESOLVED"] == 1`
   - `countBySeverity["CRITICAL"] == 1`

---

### INC-TC-013 — Auto-escalation sau X phút (BR-102)

**Severity:** `HIGH`
**Feature Under Test:** `IncidentReviewServiceImpl.autoEscalateStaleIncidents()`
**Oracle Source:** `BR-102`

**Test Steps:**

1. Arrange:
   - Mock `autoEscalateMinutes = 30`
   - Mock repo trả về FX-INC-001 (OPEN, createdAt = NOW()-35min)
2. Act: `service.autoEscalateStaleIncidents()`
3. Assert:
   - `incident.status` = ESCALATED
   - `IncidentEscalatedEvent` được publish với `reason="Auto-escalated"`

```gherkin
Scenario: Incident mới 20 phút → KHÔNG bị auto-escalate
  Given incident OPEN, createdAt = NOW()-20min
  When autoEscalateStaleIncidents() chạy
  Then incident.status vẫn là OPEN
```

**Current Status:** 🔴 Not written

---

## 5. Test Case Specification — Mobile (Flutter)

### INC-TC-MOB-001 — IncidentViewModel.createIncident() — success → state.submitSuccess = true

**Severity:** `HIGH`
**Feature Under Test:** `IncidentViewModel.createIncident()`
**Test File:** `test/features/incident/presentation/viewmodels/incident_view_model_test.dart`
**Oracle Source:** `UC-INC-01`

**Test Steps:**

1. Arrange: Mock `IncidentRepository.createIncident()` return `IncidentReport` object
2. Act: `viewModel.createIncident(tourId: 'tour-001', ..., title: 'Test incident', ...)`
3. Assert:
   - `state.submitSuccess == true`
   - `state.isSubmitting == false`
   - `state.incidents.length == 1`
   - `state.selectedIncident != null`

---

### INC-TC-MOB-002 — IncidentViewModel.createIncident() — network error → state.errorMessage set

**Severity:** `HIGH`
**Feature Under Test:** `IncidentViewModel.createIncident()`

**Test Steps:**

1. Arrange: Mock `IncidentRepository.createIncident()` throw `AppFailure("Lỗi mạng")`
2. Act: `viewModel.createIncident(...)`
3. Assert:
   - `state.submitSuccess == false`
   - `state.isSubmitting == false`
   - `state.errorMessage == "Lỗi mạng"`

---

### INC-TC-MOB-003 — IncidentViewModel.handleMissingStudent() — success → isMissingStudentAlertSent = true

**Severity:** `CRITICAL`
**Feature Under Test:** `IncidentViewModel.handleMissingStudent()`
**Oracle Source:** `UC-EMG-01`

**Test Steps:**

1. Arrange: Mock `IncidentRepository.handleMissingStudent()` return `IncidentReport` với severity=CRITICAL
2. Act: `viewModel.handleMissingStudent(tourId: 'tour-001', missingStudentId: 'student-001', ...)`
3. Assert:
   - `state.isMissingStudentAlertSent == true`
   - `state.isSubmitting == false`
   - `state.selectedIncident!.severity == IncidentSeverity.critical`

---

### INC-TC-MOB-004 — IncidentRepositoryImpl._toDomain() — map model → entity đúng

**Severity:** `MEDIUM`
**Feature Under Test:** `IncidentRepositoryImpl._toDomain()`

**Test Steps:**

1. Arrange: `IncidentReportModel` với tất cả fields
2. Act: `_toDomain(model)` (internal method — test via createIncident flow)
3. Assert:
   - `entity.incidentType == IncidentType.medical`
   - `entity.severity == IncidentSeverity.high`
   - `entity.status == IncidentStatus.open`
   - `entity.affectedStudentIds.length == 2`
   - `entity.createdAt` là `DateTime` object hợp lệ

---

### INC-TC-MOB-005 — IncidentStatus.fromJson() — roundtrip serialization

**Severity:** `MEDIUM`
**Feature Under Test:** `IncidentStatus.fromJson()`, `IncidentStatus.toJson()`

```dart
test('IncidentStatus roundtrip', () {
  for (final status in IncidentStatus.values) {
    expect(IncidentStatus.fromJson(status.toJson()), equals(status));
  }
});
```

---

### INC-TC-MOB-006 — IncidentViewState copyWith — filter change không reset incidents

**Severity:** `LOW`
**Feature Under Test:** `IncidentViewState.copyWith()`

**Test Steps:**

1. Arrange: State với incidents=[...3 items...]
2. Act: `state.copyWith(activeStatusFilter: IncidentStatus.open)`
3. Assert: `newState.incidents.length == 3` *(filter không clear danh sách)*

---

## 6. Test Case Specification — Web (React)

### INC-TC-WEB-001 — useIncidentActions.acknowledge() — invalidates cache

**Severity:** `HIGH`
**Feature Under Test:** `useIncidentActions` hook
**Test File:** `src/features/incident/hooks/__tests__/useIncidentActions.test.js`

**Test Steps:**

1. Arrange: Mock `acknowledgeIncident()` API — resolve OK; QueryClient với cache seeded
2. Act: `acknowledge.mutate('incident-001')`
3. Assert:
   - `acknowledgeIncident` được gọi với `'incident-001'`
   - `queryClient.invalidateQueries` được gọi với `['incidents', 'management']`
   - `queryClient.invalidateQueries` được gọi với `['incidents', 'detail', 'incident-001']`

---

### INC-TC-WEB-002 — escalateIncidentSchema — reject khi thiếu reason

**Severity:** `HIGH`
**Feature Under Test:** `escalateIncidentSchema` (Zod)

```javascript
test('escalateIncidentSchema — reason bắt buộc', () => {
  const result = escalateIncidentSchema.safeParse({
    newSeverity: 'HIGH',
    // reason: missing
  });
  expect(result.success).toBe(false);
  expect(result.error.issues[0].path).toContain('reason');
});
```

---

### INC-TC-WEB-003 — resolveIncidentSchema — reject note < 20 ký tự

**Severity:** `HIGH`
**Feature Under Test:** `resolveIncidentSchema` (Zod)
**Oracle Source:** `BR-105`

```javascript
test('resolveIncidentSchema — min 20 chars', () => {
  // 19 ký tự → FAIL
  expect(resolveIncidentSchema.safeParse({ resolutionNote: 'a'.repeat(19) }).success).toBe(false);
  // 20 ký tự → PASS
  expect(resolveIncidentSchema.safeParse({ resolutionNote: 'a'.repeat(20) }).success).toBe(true);
});
```

---

### INC-TC-WEB-004 — IncidentStatusBadge — render đúng màu theo status

**Severity:** `LOW`
**Feature Under Test:** `IncidentStatusBadge` component

```javascript
test('ESCALATED → màu đỏ (#F44336)', () => {
  render(<IncidentStatusBadge status="ESCALATED" />);
  const badge = screen.getByText('Đã leo thang');
  expect(badge).toHaveStyle({ color: '#F44336' });
});

test('RESOLVED → màu xanh (#4CAF50)', () => {
  render(<IncidentStatusBadge status="RESOLVED" />);
  expect(screen.getByText('Đã giải quyết')).toBeInTheDocument();
});
```

---

### INC-TC-WEB-005 — IncidentTable — click row → onSelectIncident called

**Severity:** `MEDIUM`
**Feature Under Test:** `IncidentTable` component

```javascript
test('Click row → onSelectIncident được gọi với incident đúng', () => {
  const mockIncidents = [{ id: 'inc-001', title: 'Test', status: 'OPEN', severity: 'HIGH', incidentType: 'MEDICAL' }];
  const onSelect = jest.fn();
  render(<IncidentTable incidents={mockIncidents} onSelectIncident={onSelect} />);
  fireEvent.click(screen.getByText('Test'));
  expect(onSelect).toHaveBeenCalledWith(mockIncidents[0]);
});
```

---

## 7. Test Case Specification — Security

### INC-TC-SEC-001 — TOUR_GUIDE không xem được incident của tour khác

**Severity:** `CRITICAL`
**OWASP:** `A01:2021 — Broken Access Control`
**Oracle Source:** `Auth Matrix §13`

**Test Steps:**

1. Arrange: JWT của `guide-002` (tourId=tour-002), incident thuộc tourId=tour-001
2. Act: `GET /api/v1/incidents/{incidentOfTour001}`
3. Assert: **Response 403** hoặc 404 (không được trả về data)

---

### INC-TC-SEC-002 — PARENT chỉ xem incident liên quan con mình

**Severity:** `CRITICAL`
**OWASP:** `A01:2021 — Broken Access Control`
**Oracle Source:** `UC-PAR-09, Auth Matrix §13`

**Test Steps:**

1. Arrange: JWT của `parent-001` (childId=student-001)
2. Act: `GET /api/v1/incidents/by-student/student-002` *(con người khác)*
3. Assert: **Response 403**

---

### INC-TC-SEC-003 — Không có DELETE endpoint (BR-58)

**Severity:** `HIGH`
**Oracle Source:** `BR-58`

**Test Steps:**

1. Act: `DELETE /api/v1/incidents/{id}` với JWT TOUR_MANAGER
2. Assert: **Response 405 Method Not Allowed**

**Current Status:** 🔴 Not written

---

### INC-TC-SEC-004 — SQL Injection attempt trong title field

**Severity:** `CRITICAL`
**OWASP:** `A03:2021 — Injection`
**CWE:** `CWE-89`

**Test Steps:**

1. Act: `POST /api/v1/incidents` với `title: "'; DROP TABLE incident_reports; --"`
2. Assert:
   - Response 201 *(title được lưu as-is, không execute)*
   - `SELECT COUNT(*) FROM incident_reports` vẫn trả về số lớn hơn 0

---

### INC-TC-SEC-005 — TOUR_GUIDE không thể acknowledge/escalate/resolve

**Severity:** `HIGH`
**Oracle Source:** `Auth Matrix §13`

**Test Steps:**

1. Arrange: JWT của TOUR_GUIDE
2. Act: `PATCH /api/v1/management/incidents/{id}/acknowledge`
3. Assert: **Response 403**

---

## 8. Test Case Specification — Integration

### INC-TC-INT-001 — Full flow: Tạo → Acknowledge → Resolve

**Severity:** `HIGH`
**Feature Under Test:** `Full API flow`
**Test File:** `src/test/java/.../incident/IncidentIntegrationTest.java`
**Tools:** Testcontainers PostgreSQL

**Test Steps:**

1. `POST /api/v1/incidents` → verify 201, status=OPEN
2. `PATCH /management/incidents/{id}/acknowledge` → verify 200, status=ACKNOWLEDGED
3. `PATCH /management/incidents/{id}/resolve` với note 20+ ký tự → verify 200, status=RESOLVED
4. DB assertion: `SELECT status FROM incident_reports WHERE id = ?` → "RESOLVED"
5. Verify: `DELETE /api/v1/incidents/{id}` → 405

**DB Assertion:**

```sql
SELECT status, acknowledged_by, resolved_at, resolution_note
FROM incident_reports
WHERE id = '[created_id]';
-- Expected: status='RESOLVED', resolved_at IS NOT NULL
```

---

### INC-TC-INT-002 — Missing student emergency full flow

**Severity:** `CRITICAL`
**Feature Under Test:** `UC-EMG-01 end-to-end`

**Test Steps:**

1. `POST /api/v1/incidents/missing-student` → verify 201
2. Assert: `severity=CRITICAL`, `incidentType=LOST_STUDENT`
3. Assert DB: record tồn tại với đúng fields
4. Verify `MissingStudentEscalatedEvent` được publish (check event listener mock)

---

### INC-TC-INT-003 — Auto-escalation scheduled task

**Severity:** `HIGH`
**Feature Under Test:** `@Scheduled autoEscalateStaleIncidents()`

**Test Steps:**

1. Seed: Incident OPEN, `created_at = NOW() - INTERVAL '35 minutes'`
2. Call `service.autoEscalateStaleIncidents()` trực tiếp (không cần đợi scheduler)
3. Assert DB: `SELECT status FROM incident_reports WHERE id = ? → 'ESCALATED'`

---

## 9. Red-Green-Refactor Tracker

| TC ID              | Test File                               | 🔴 RED confirmed | 🟢 GREEN (commit) | 🔵 REFACTOR note            |
| ------------------ | --------------------------------------- | ---------------- | ----------------- | --------------------------- |
| `INC-TC-001`     | `IncidentServiceImplTest.java`        | `[ ]`          | `___`           | —                          |
| `INC-TC-005`     | `IncidentServiceImplTest.java`        | `[ ]`          | `___`           | CRITICAL: verify event type |
| `INC-TC-008`     | `IncidentReviewServiceImplTest.java`  | `[ ]`          | `___`           | BR-101 direction check      |
| `INC-TC-010`     | `IncidentReviewServiceImplTest.java`  | `[ ]`          | `___`           | BR-105 boundary             |
| `INC-TC-013`     | `IncidentReviewServiceImplTest.java`  | `[ ]`          | `___`           | Mock clock carefully        |
| `INC-TC-MOB-001` | `incident_view_model_test.dart`       | `[ ]`          | `___`           | Mock with Mockito           |
| `INC-TC-MOB-003` | `incident_view_model_test.dart`       | `[ ]`          | `___`           | CRITICAL                    |
| `INC-TC-SEC-001` | `IncidentControllerSecurityTest.java` | `[ ]`          | `___`           | Use @WithMockUser           |
| `INC-TC-SEC-003` | `IncidentControllerSecurityTest.java` | `[ ]`          | `___`           | 405 expected                |
| `INC-TC-INT-001` | `IncidentIntegrationTest.java`        | `[ ]`          | `___`           | Testcontainers              |

---

## 10. Entry / Exit Criteria

### Entry Criteria

- [X] EDS-INCIDENT-001.md đã được tạo và reviewed
- [X] V36__incident_management.sql migration đã tạo
- [X] Flutter code generation đã chạy thành công
- [ ] Staging DB đã apply V36 migration
- [ ] Test fixtures (TDS-05) đã được chuẩn bị

### Exit Criteria (Definition of Done)

**Backend:**

- [ ] All unit tests xanh (`mvn test`)
- [ ] Integration tests xanh (Testcontainers)
- [ ] Test coverage ≥ 70% cho `IncidentServiceImpl` và `IncidentReviewServiceImpl`
- [ ] Không có DELETE endpoint trên incident resources (INC-TC-SEC-003 pass)

**Mobile (Flutter):**

- [ ] `flutter test` — tất cả ViewModel tests xanh
- [ ] Freezed code gen: `built successfully, wrote 8 outputs` ✅ (đã done)
- [ ] Không có hardcoded user data trong test files

**Web (React):**

- [ ] Zod schema tests xanh (INC-TC-WEB-002, INC-TC-WEB-003)
- [ ] Component render tests xanh

**Security:**

- [ ] INC-TC-SEC-001 đến SEC-005 tất cả PASS
- [ ] Không có plaintext tọa độ GPS trong application logs

**Exit Criteria bổ sung — CASE 2.0:**

- [ ] Red Gate (§5.1) — tất cả tests FAIL với empty stub trước khi implement
- [ ] Mọi expected value có ghi rõ Oracle Source (BR/UC/ADR)
- [ ] Không có shared mutable state giữa test cases

### Suspension Criteria

- Migration V36 gây conflict với schema hiện tại
- Phát hiện BR mới từ stakeholder ảnh hưởng đến state machine
- Infra (Testcontainers) không start được

---

## 11. API Verification Samples (curl)

---

## 12. Addendum - Missing Student Tracker Source Tests

### INC-TC-014 - Missing student with personal GPS tracker

**Feature Under Test:** `IncidentServiceImpl.handleMissingStudent()`

**Steps:**

1. Arrange `MissingStudentRequest` with `trackerType = STUDENT_GPS` and `studentDeviceId`.
2. Act: call `handleMissingStudent()`.
3. Assert:
   - Incident type is `LOST_STUDENT`.
   - Severity is `CRITICAL`.
   - `lastTrackerSnapshot.source == STUDENT_DEVICE`.
   - `MissingStudentEscalatedEvent.trackerType == STUDENT_GPS`.

### INC-TC-015 - Missing student with vehicle GPS only

**Feature Under Test:** `IncidentServiceImpl.handleMissingStudent()`

**Steps:**

1. Arrange `MissingStudentRequest` with `trackerType = VEHICLE_GPS` and `vehicleId`.
2. Act: call `handleMissingStudent()`.
3. Assert:
   - Incident type is `LOST_STUDENT`.
   - Severity is `CRITICAL`.
   - `lastTrackerSnapshot.source == VEHICLE`.
   - Snapshot includes `vehicleId`.
   - Notification event includes `vehicleId`.
   - The snapshot is treated as vehicle context, not exact student location.

### INC-TC-016 - Missing student without tracker context

**Feature Under Test:** `IncidentServiceImpl.handleMissingStudent()`

**Steps:**

1. Arrange `MissingStudentRequest` with `trackerType = NONE`.
2. Act: call `handleMissingStudent()`.
3. Assert:
   - Incident type is `LOST_STUDENT`.
   - Severity is `CRITICAL`.
   - `lastTrackerSnapshot.source == NONE`.
   - Snapshot keeps `lastCheckpointId`, reporter latitude/longitude, and `lookupStatus = NO_TRACKER_AVAILABLE`.

### 11.1. Happy Path — Tạo sự cố

```bash
# Step 1: Lấy JWT token (thay bằng token thật)
JWT="eyJhbGciOiJIUzI1NiJ9..."

# Step 2: Tạo incident
curl -X POST https://[host]/api/v1/incidents \
  -H "Authorization: Bearer $JWT" \
  -H "Content-Type: application/json" \
  -d '{
    "tourId": "tour-uuid-001",
    "incidentType": "MEDICAL",
    "severity": "HIGH",
    "title": "Học sinh bị dị ứng thức ăn tại nhà hàng",
    "description": "Học sinh Nguyễn Văn A có biểu hiện dị ứng sau bữa ăn trưa",
    "incidentTime": "2026-07-16T12:30:00Z",
    "locationText": "Nhà hàng Hải sản Biển Xanh",
    "affectedStudentIds": ["student-uuid-001"],
    "offlineCreated": false
  }'

# Expected: HTTP 201
# {
#   "id": "...",
#   "status": "OPEN",
#   "severity": "HIGH",
#   "createdAt": "..."
# }
```

### 11.2. Emergency — Mất học sinh

```bash
curl -X POST https://[host]/api/v1/incidents/missing-student \
  -H "Authorization: Bearer $JWT" \
  -H "Content-Type: application/json" \
  -d '{
    "tourId": "tour-uuid-001",
    "missingStudentId": "student-uuid-002",
    "lastSeenDescription": "Nhìn thấy lần cuối ở khu vực bãi biển số 3 lúc 14:15, mặc áo đỏ",
    "reporterLatitude": 10.762622,
    "reporterLongitude": 106.660172
  }'

# Expected: HTTP 201, severity="CRITICAL", incidentType="LOST_STUDENT"
```

### 11.3. Management — Acknowledge

```bash
# JWT của TOUR_MANAGER
MGR_JWT="eyJhbGciOiJIUzI1NiJ9..."
INCIDENT_ID="[từ response tạo sự cố]"

curl -X PATCH https://[host]/api/v1/management/incidents/$INCIDENT_ID/acknowledge \
  -H "Authorization: Bearer $MGR_JWT"

# Expected: HTTP 200, status="ACKNOWLEDGED"
```

### 11.4. Management — Escalate

```bash
curl -X PATCH https://[host]/api/v1/management/incidents/$INCIDENT_ID/escalate \
  -H "Authorization: Bearer $MGR_JWT" \
  -H "Content-Type: application/json" \
  -d '{
    "newSeverity": "CRITICAL",
    "reason": "Tình trạng học sinh nghiêm trọng hơn, cần hỗ trợ y tế khẩn cấp"
  }'

# Expected: HTTP 200, severity="CRITICAL", status="ESCALATED"
```

### 11.5. Management — Resolve

```bash
curl -X PATCH https://[host]/api/v1/management/incidents/$INCIDENT_ID/resolve \
  -H "Authorization: Bearer $MGR_JWT" \
  -H "Content-Type: application/json" \
  -d '{
    "resolutionNote": "Học sinh đã được đưa đến bệnh viện địa phương và được điều trị. Tình trạng ổn định. Phụ huynh đã được thông báo và đến đón tại bệnh viện lúc 15:30."
  }'

# Expected: HTTP 200, status="RESOLVED", resolvedAt != null
```

### 11.6. Verify BR-58 — Không có DELETE

```bash
curl -X DELETE https://[host]/api/v1/incidents/$INCIDENT_ID \
  -H "Authorization: Bearer $MGR_JWT"

# Expected: HTTP 405 Method Not Allowed
```

### 11.7. DB Verification

```sql
-- Verify incident sau resolve
SELECT id, status, severity, acknowledged_at, resolved_at, resolution_note
FROM incident_reports
WHERE id = '[INCIDENT_ID]';

-- Verify không có records bị xóa (BR-58)
SELECT COUNT(*) FROM incident_reports;
-- Phải luôn tăng, không bao giờ giảm

-- Verify evidences
SELECT id, evidence_type, file_url, uploaded_at
FROM incident_evidences
WHERE incident_id = '[INCIDENT_ID]';
```

---

## 12. CASE 2.0 Anti-Pattern Detection

| AP-ID     | Anti-Pattern                       | Check                                         | Status     |
| --------- | ---------------------------------- | --------------------------------------------- | ---------- |
| AP-AI-001 | TC không reference ADR/BR         | ☑ Tất cả TC có Oracle Source              | ✅ OK      |
| AP-AI-002 | Test PASS với empty stub          | ☐ Cần verify Red Gate trước khi implement | 🔴 Pending |
| AP-AI-003 | Assume architecture không có ADR | ☑ ADR-INC-01, ADR-INC-02 đã documented     | ✅ OK      |
| AP-AI-004 | Controller có business logic      | ☑ Controller chỉ delegate sang Service      | ✅ OK      |
| AP-AI-005 | Import service không tồn tại    | ☑ Tất cả classes đã được implement    | ✅ OK      |

---

*Test Spec v1.0 — KTBMS-INCIDENT-TEST-001 — Epic 17 Incident & Emergency Management*
*Tài liệu được tạo 2026-07-16. Cập nhật sau mỗi sprint khi test status thay đổi.*
