# KTBMS-NOT-TDD-001 — In-App Notification Center (Basic + SSE) Test Cases

| Field | Value |
|-------|-------|
| **Document ID** | `KTBMS-NOT-TDD-001` |
| **Version** | `2.2` |
| **Date** | `2026-07-29` |
| **Status** | `Reconciled to code` |

> **✅ Đối chiếu code (2026-07-29):** khớp `NotificationController` (list/unread-count/stream/read/read-all/demo, tự-scope accountId). Cần phủ thêm: vòng đời `DeliveryStatus{PENDING,DELIVERED,FAILED,RETRYING,ESCALATED}`; tích hợp `@EventListener` (vd `IncidentNotificationListener` incident→notification); SSE `NotificationRealtimePublisher`. Xem `KTBMS-NOT-EDS-001` v2.2.
| **Standard** | ISO/IEC/IEEE 29119-3:2021 |
| **Author** | `Cursor Agent — Technical Assistant` |
| **Reviewed by** | `[ ] Tech Lead — Pending` |
| **DPO Sign-off** | `[ ] N/A` |
| **Approved by** | `[ ] Pending` |
| **Classification** | `Internal` |

**References:**

- `00-Policy/PHASE-4_Test-Spec.md` — TDD template
- `04-Implement/notification/KTBMS-NOT-EDS-001_sse_in_app_notifications.md` — Tech Spec v2.1
- `02-Requirement/Report3_Software_Requirement_Specification.docx.md` — UC-NOT-01, UC-NOT-02
- `02-Requirement/traceability_matrix.md` — Epic 04
- `03-Design/ADR/ADR-01.md` §5.7

> **Quy ước TDD:** Viết test → FAIL 🔴 → implement → PASS 🟢 → refactor.  
> TC ID: `NOT-TC-[NNN]`. Test data dùng UUID random — **không PII thật**.  
> Stack: JUnit 5 + Mockito (backend); manual UI/SSE smoke.

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| 2026-07-26 | Cursor Agent | **v2.1** — chuyển TC realtime từ WebSocket/STOMP sang SSE (`SseEmitter` / EventSource) |
| 2026-07-26 | Cursor Agent | v2.0 — TDD WebSocket basic + demo API; loại Kafka/email/push |
| 2026-07-22 | Cursor Agent | v1.x — (deprecated) Phase 1–3 in-app/email/Kafka |

---

## MỤC LỤC

1. [Thông tin Module](#1-thông-tin-module)
2. [Logic Issues Resolved](#2-logic-issues-resolved)
3. [Test Design Specification (TDS)](#3-test-design-specification-tds)
4. [Test Case Specification](#4-test-case-specification)
5. [Red-Green-Refactor Tracker](#5-red-green-refactor-tracker)
6. [Entry / Exit Criteria](#6-entry--exit-criteria)
7. [Rollback Plan](#7-rollback-plan)
8. [CASE 2.0 Anti-Pattern Detection](#8-case-20-anti-pattern-detection)

---

## 1. Thông tin Module

| Field | Value |
|-------|-------|
| **Feature / Gap ID** | `Epic-04-Basic-SSE` |
| **Module** | Notification & Audit — In-App Basic |
| **Spec gốc** | `KTBMS-NOT-IMP-001` (EDS-001 v2.1) |
| **Priority** | 🟠 P1 |
| **Sprint** | `S-Notification-Basic (2026-07)` |
| **Data Classification** | `Internal` |
| **Compliance Scope** | BR-01; BR-53 partial |
| **Upstream Dependencies** | Identity/JWT, PostgreSQL |
| **Downstream Consumers** | ventourkid-web |

### 1.1 AI Generation Context (CASE 2.0)

| Field | Value |
|-------|-------|
| **AI Assisted?** | `Yes` |
| **Constraint Source** | `KTBMS-NOT-EDS-001 §17`, `ADR-01 §5.7` |
| **Constraints Injected** | Per-recipient; no Kafka/email/FCM/WebSocket; demo gated; JWT scoped inbox + SSE |
| **Model** | `Cursor Agent` |
| **Trust Level** | `T2 → T3 (pending Red Gate)` |

---

## 2. Logic Issues Resolved

| # | Spec / giả định cũ | Thực tế project | Fix trong test |
|---|--------------------|-----------------|----------------|
| L1 | Kafka delivery worker bắt buộc | Không dùng Kafka cho notification v2.1 | Không assert Kafka publish |
| L2 | Email/SMS/FCM trong UC-NOT-03 | Deferred; chỉ SSE + priority | Không mock EmailClient/SmsClient |
| L3 | Booking handler trong Phase 1 | Skeleton + demo API only | Test `createInApp` + `/demo` |
| L4 | Poll badge / STOMP WebSocket | SSE `GET /stream` + EventSource | Unit: subscribe/publish; smoke: EventStream |
| L5 | Flyway auto-migrate | Manual SQL reference | Tests mock repository; smoke assumes V54 |
| L6 | `SimpMessagingTemplate` mock | `SseEmitter` registry | `NotificationRealtimePublisherTest` không mock STOMP |

---

## 3. Test Design Specification (TDS)

### TDS-01 — Scope

```
Notification Basic bao gồm:
├── Domain entities (Notification, NotificationRecipient, enums)
├── Application services (NotificationService, NotificationRealtimePublisher)
├── Controller REST + SSE stream (+ demo)
├── SSE hub (in-memory emitters) — unit/manual
└── Web UI EventSource (manual / future component tests)
```

### TDS-02 — Test Basis

| Source | Items Derived |
|--------|---------------|
| UC-NOT-01 | List inbox, filter UNREAD/ACTIVITY/SAFETY |
| UC-NOT-02 | Mark one / mark all read |
| UC-NOT-03 (partial) | Priority persisted; SSE push after create |
| ADR-01 §5.7 | recipientId scope for mark read |
| EDS §8–10 | SSE contract, demo validation, error codes |
| BR-01 | Cross-account isolation |

### TDS-03 — Test Conditions and Coverage Items

| Condition ID | Test Condition | Coverage Item | Test Cases |
|--------------|----------------|---------------|------------|
| TC-COND-001 | createInApp no recipients → no-op | `NotificationService.createInApp` | NOT-TC-001 |
| TC-COND-002 | createInApp persists + dedupe accounts | `createInApp` | NOT-TC-002 |
| TC-COND-003 | listInbox maps page + unread | `listInbox` | NOT-TC-003 |
| TC-COND-004 | markRead sets readAt | `markRead` | NOT-TC-004 |
| TC-COND-005 | markRead wrong recipient → 404 | `markRead` | NOT-TC-005 |
| TC-COND-006 | markAllRead delegates | `markAllRead` | NOT-TC-006 |
| TC-COND-007 | After create → realtime publish | `NotificationRealtimePublisher` | NOT-TC-007 |
| TC-COND-008 | Demo disabled → 403 | Demo endpoint / service gate | NOT-TC-008 |
| TC-COND-009 | Cross-account mark read blocked | Security | NOT-TC-SEC-001 |
| TC-COND-010 | UI filter + SSE badge | Manual FE | NOT-UI-001, NOT-SMOKE-001 |
| TC-COND-011 | SSE subscribe registers emitter | `subscribe(accountId, unread)` | NOT-TC-007 |

### TDS-04 — Techniques

| Technique | Applied To | Rationale |
|-----------|------------|-----------|
| Equivalence Partitioning | filters ALL/UNREAD/ACTIVITY/SAFETY | Filter mapping |
| Boundary Value | page size 1..50 | Clamp size |
| Error Guessing | foreign recipientId | IDOR |
| State Transition | unread → read | read_at null → set |

### TDS-05 — Test Data

| Fixture ID | Type | Value / Logic | Mục đích |
|------------|------|---------------|----------|
| `FX-001` | UUID | random `ACCOUNT_A` | Owner |
| `FX-002` | UUID | random `ACCOUNT_B` | Other user (security) |
| `FX-003` | Notification | type=SYSTEM, priority=NORMAL | Happy path |
| `FX-004` | env | `notification.demo.enabled=false` | Demo gate |
| `FX-005` | env | `notification.sse.enabled=false` | SSE gate |

### Props Isolation Boilerplate (CASE 2.0)

```java
UUID accountId = UUID.randomUUID();
Notification n = Notification.create(SYSTEM, NORMAL, ACTIVITY, "t", "b", null, null, Map.of(), "DEMO");
NotificationRecipient r = NotificationRecipient.forAccount(n, accountId);
```

---

## 4. Test Case Specification

### NOT-TC-001 — createInApp skips when no recipients

**Severity:** `MEDIUM`  
**Feature Under Test:** `NotificationService.createInApp`  
**Test File:** `NotificationServiceTest.java`  
**Condition Ref:** `TC-COND-001`  

**Expected Result (PASS):** return `null`; no DB write  

**Current Status:** 🟢 Implemented  

---

### NOT-TC-002 — createInApp persists notification and dedupes recipients

**Severity:** `HIGH`  
**Feature Under Test:** `NotificationService.createInApp`  
**Test File:** `NotificationServiceTest.java`  
**Condition Ref:** `TC-COND-002`  

**Expected Result (PASS):** 1 notification, 1 recipient row; returns `notificationId`  

**Current Status:** 🟢 Implemented  

---

### NOT-TC-003 — listInbox returns mapped page and unreadCount

**Severity:** `HIGH`  
**Feature Under Test:** `NotificationService.listInbox`  
**Test File:** `NotificationServiceTest.java`  
**Condition Ref:** `TC-COND-003`  

**Expected Result (PASS):** items mapped; `unreadCount` from count query  

**Current Status:** 🟢 Implemented  

---

### NOT-TC-004 — markRead sets readAt when unread

**Severity:** `HIGH`  
**Feature Under Test:** `NotificationService.markRead`  
**Test File:** `NotificationServiceTest.java`  
**Condition Ref:** `TC-COND-004`  

**Expected Result (PASS):** `readAt` non-null; response `read=true`; `publishUnreadCount` called  

**Current Status:** 🟢 Implemented  

---

### NOT-TC-005 — markRead not found throws AppException 404

**Severity:** `CRITICAL`  
**Feature Under Test:** `NotificationService.markRead`  
**Test File:** `NotificationServiceTest.java`  
**Condition Ref:** `TC-COND-005`  
**Oracle Source:** EDS §10 `NOT_RECIPIENT_NOT_FOUND`

**Expected Result (PASS):** `AppException` status NOT_FOUND  

**Current Status:** 🟢 Implemented  

---

### NOT-TC-006 — markAllRead delegates to repository

**Severity:** `MEDIUM`  
**Feature Under Test:** `NotificationService.markAllRead`  
**Test File:** `NotificationServiceTest.java`  
**Condition Ref:** `TC-COND-006`  

**Expected Result (PASS):** returns update count; `publishUnreadCount(accountId, 0)`  

**Current Status:** 🟢 Implemented  

---

### NOT-TC-007 — create path / subscribe triggers SSE publisher

**Severity:** `HIGH`  
**Feature Under Test:** `NotificationRealtimePublisher` + service orchestration  
**Test File:** `NotificationRealtimePublisherTest.java`, `NotificationServiceTest.java`  
**Condition Ref:** `TC-COND-007`, `TC-COND-011`  
**Oracle Source:** EDS ADR-NOT-002, §6.1

**Preconditions:** publisher enabled  

**Test Steps:**
1. `subscribe(accountId, unread)` → emitter registered (`activeEmitterCount == 1`)
2. Create notification for FX-001 → verify `publishCreated` once per recipient (service test)
3. `notification.sse.enabled=false` → subscribe không giữ emitter; publish no-op

**Expected Result (PASS):** SSE hub hoạt động; **không** gọi Kafka/Email/STOMP  

**Current Status:** 🟢 Implemented  

---

### NOT-TC-008 — demo disabled returns forbidden

**Severity:** `HIGH`  
**Feature Under Test:** Demo create gate  
**Test File:** `NotificationServiceTest.java`  
**Condition Ref:** `TC-COND-008`  
**Oracle Source:** EDS §10 `NOT_DEMO_DISABLED`, FX-004

**Expected Result (PASS):** 403 / `NOT_DEMO_DISABLED` khi `notification.demo.enabled=false`  

**Current Status:** 🟢 Implemented  

---

### NOT-TC-SEC-001 — cannot mark read another account's recipient

**Severity:** `CRITICAL`  
**OWASP:** `A01:2021 — Broken Access Control`  
**CWE:** `CWE-639`  
**Feature Under Test:** `markRead(accountId, recipientId)`  
**Test File:** `NotificationServiceTest.java`  
**Condition Ref:** `TC-COND-009`  

**Expected Result (PASS):** NOT_FOUND; `read_at` unchanged  

**Current Status:** 🟢 Implemented  

---

### NOT-UI-001 — NotificationsPage filters and mark read

**Severity:** `HIGH`  
**Feature Under Test:** `NotificationsPage.jsx`  
**TDD Phase:** Manual  
**Oracle Source:** UC-NOT-01, UC-NOT-02

**Test Steps:**
1. Login → mở `/notifications`
2. Filter UNREAD / ACTIVITY
3. Click item → mark read + optional navigate

**Current Status:** 🔴 Manual  

---

### NOT-SMOKE-001 — Demo create → SSE badge → mark read

**Severity:** `HIGH`  
**Oracle Source:** Epic 04 exit criteria basic  
**TDD Phase:** Manual

**Test Steps:**
1. Apply V54; start API + web; login
2. Confirm DevTools → Network → `notifications/stream` (EventStream) open
3. `POST /notifications/demo` (or UI demo button)
4. Assert badge increments without full page reload
5. Open inbox → item visible → mark read → badge decrements
6. Kill SSE → reconnect → `CONNECTED` unread matches REST

**Current Status:** 🔴 Manual  

---

## 5. Red-Green-Refactor Tracker

| TC ID | Phase | Status | Test File |
|-------|-------|--------|-----------|
| NOT-TC-001 | 🟢 GREEN | ✅ | `NotificationServiceTest` |
| NOT-TC-002 | 🟢 GREEN | ✅ | `NotificationServiceTest` |
| NOT-TC-003 | 🟢 GREEN | ✅ | `NotificationServiceTest` |
| NOT-TC-004 | 🟢 GREEN | ✅ | `NotificationServiceTest` |
| NOT-TC-005 | 🟢 GREEN | ✅ | `NotificationServiceTest` |
| NOT-TC-006 | 🟢 GREEN | ✅ | `NotificationServiceTest` |
| NOT-TC-007 | 🟢 GREEN | ✅ | `NotificationRealtimePublisherTest` |
| NOT-TC-008 | 🟢 GREEN | ✅ | `NotificationServiceTest` |
| NOT-TC-SEC-001 | 🟢 GREEN | ✅ | `NotificationServiceTest` |
| NOT-UI-001 | 🔴 Manual | ⬜ | Manual |
| NOT-SMOKE-001 | 🔴 Manual | ⬜ | Manual |

### 5.1 Red Gate Protocol (CASE 2.0)

Trước khi mark GREEN: viết test → FAIL → implement → PASS.

**Exit Gate Basic:**

- [x] NOT-TC-001..008 + SEC-001 unit GREEN
- [ ] NOT-SMOKE-001 manual PASS
- [ ] Không regression auth/security tests hiện có

---

## 6. Entry / Exit Criteria

### Entry

- [x] EDS-001 v2.1 Draft (SSE basic)
- [x] V54 SQL script finalized per EDS §5.4
- [x] Team agree: no Kafka/email/WebSocket in this sprint

### Exit (Basic)

- [x] Unit NOT-TC-001..008, SEC-001 GREEN
- [ ] V54 applied on dev Supabase
- [ ] NOT-SMOKE-001 PASS (demo → SSE → mark read)
- [ ] NOT-UI-001 PASS
- [ ] Demo disabled config verified on prod profile

---

## 7. Rollback Plan

| Scenario | Action |
|----------|--------|
| API break | Revert deploy; domain modules unaffected |
| Bad demo spam | Set `NOTIFICATION_DEMO_ENABLED=false` |
| Schema rollback (dev) | `DROP notification_recipients; DROP notifications;` |
| SSE unstable | Feature-flag `NOTIFICATION_SSE_ENABLED=false`; badge fallback REST poll temporary |

---

## 8. CASE 2.0 Anti-Pattern Detection

| Anti-Pattern | Prevention |
|--------------|------------|
| AP-AI-001 Green-from-birth | Red Gate §5.1 |
| AP-AI-002 Shared mutable state | Fresh UUID/entity per test (TDS-05) |
| AP-AI-003 Wrong ID for mark read | NOT-TC-004/005 use `recipientId` |
| AP-AI-004 Scope leak | NOT-TC-SEC-001 |
| Scope creep (email/Kafka/WS) | L1–L6; EDS out-of-scope; NOT-TC-007 asserts no email/Kafka/STOMP |

---

## Commands

```bash
mvn test -Dtest=NotificationServiceTest,NotificationRealtimePublisherTest

# Manual smoke: NOT-SMOKE-001 — DevTools EventStream on /api/v1/notifications/stream
```

---

## References

- `00-Policy/PHASE-4_Test-Spec.md`
- `04-Implement/notification/KTBMS-NOT-EDS-001_sse_in_app_notifications.md`
- `02-Requirement/Report3_Software_Requirement_Specification.docx.md`
