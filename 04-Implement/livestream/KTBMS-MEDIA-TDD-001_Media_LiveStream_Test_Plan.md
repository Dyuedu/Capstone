# TEST-DRIVEN DEVELOPMENT SPECIFICATION TEMPLATE
# Mẫu Đặc tả Kiểm thử Hướng Phát triển

**Document ID:** `KTBMS-MEDIA-TDD-001`
**Version:** `1.1`
**Date:** `2026-07-29`
**Status:** `Reconciled to code`

> **⚠ Đối chiếu code (2026-07-29):** consent gate `LIVESTREAM_ACCESS` cho phụ huynh xem **đã BỎ** (commit f99f132) — test quyền xem nên bám **parent-link ACTIVE + audience scope** (`VEHICLE/SELECTED_VEHICLES/TOUR`) + staff `LIVESTREAM_MANAGE`, không phải consent. Status `PENDING/LIVE/ENDED/ERROR`; error `LIV-002..010`. Xem `KTBMS-MEDIA-IMP-001` v1.1.
**Standard:** ISO/IEC/IEEE 29119-3:2021 — Software Testing Part 3: Test Documentation
**Author:** `Antigravity — AI Engineer`
**Reviewed by:** `[ ] [Tech Lead] — Pending`
**DPO Sign-off:** `[ ] Pending`
**Approved by:** `[ ] Pending`
**Classification:** `Internal — Confidential`

**References:**
- `01_Requirements/SRS.md` — Functional requirements
- `04_Implement/KTBMS-MEDIA-IMP-001_Media_LiveStream_Workflow.md` — Technical Specification

> **Quy ước TDD:** Tài liệu này mô tả test cases TRƯỚC khi viết production code.
> Thứ tự bắt buộc: viết test (.spec.ts) → chạy → xác nhận FAIL 🔴 → implement → PASS 🟢 → refactor 🔵.
> Không mark test là ✅ nếu `npm test` chưa xanh.
> Test data dùng tenant `fpt-edu` (QA). Không dùng PII thật.

---

## CHANGELOG

> **Policy 4.4 — Immutable History:** Không bao giờ xóa thông tin cũ.

| Ngày | Người thực hiện | Nội dung thay đổi |
|------|-----------------|-------------------|
| `2026-06-24` | `Antigravity` | Khởi tạo tài liệu — TDD spec cho Livestream Module |

---

## MỤC LỤC

1. [Thông tin Module](#1-thông-tin-module)
   - 1.1 [AI Generation Context (CASE 2.0)](#11-ai-generation-context-case-20)
2. [Logic Issues Resolved](#2-logic-issues-resolved)
3. [Test Design Specification (TDS)](#3-test-design-specification-tds)
4. [Test Case Specification](#4-test-case-specification)
5. [Red-Green-Refactor Tracker](#5-red-green-refactor-tracker)
   - 5.1 [Red Gate Protocol (CASE 2.0)](#51-red-gate-protocol-case-20--gate-2)
6. [Entry / Exit Criteria](#6-entry--exit-criteria)
7. [Rollback Plan](#7-rollback-plan)
8. [CASE 2.0 Anti-Pattern Detection](#8-case-20-anti-pattern-detection-ai-assisted-tcs)

---

## 1. Thông tin Module

| Field | Value |
|-------|-------|
| **Feature / Gap ID** | `LIVESTREAM-001` |
| **Module** | `Media Livestream Management` |
| **Spec gốc** | `KTBMS-MEDIA-IMP-001` |
| **Priority** | 🔴 P0 |
| **Sprint** | `S3` |
| **Milestone** | `M3 Alpha` |
| **Data Classification** | `PII / Confidential` |
| **Compliance Scope** | `PDPA` |
| **Upstream Dependencies** | `Tour Service`, `IAM Service` |
| **Downstream Consumers** | `S3`, `LiveKit` |

### 1.1 AI Generation Context (CASE 2.0)

| Field | Value |
|-------|-------|
| **AI Assisted?** | `Yes` |
| **Constraint Source** | `KTBMS-MEDIA-IMP-001` |
| **Constraints Injected** | Token Publish/Subscribe logic, S3 Webhook Async Processing |
| **Model** | `Gemini 3.1 Pro` |
| **Trust Level** | `T2 → T3 (pending Red Gate)` |

---

## 2. Logic Issues Resolved

| # | Spec gốc (sai / thiếu) | Thực tế (schema / policy) | Fix áp dụng trong test |
|---|------------------------|--------------------------|------------------------|
| L1 | Token chưa check quyền Publish cho Guide | API LivestreamStart yêu cầu ROLE_GUIDE | Cấp Token đúng claims `canPublish: true` |
| L2 | Trạng thái stream chưa đồng bộ | Prisma schema có `status: LIVE, ENDED` | Thêm check update trạng thái đúng luồng. |

---

## 3. Test Design Specification (TDS)

### TDS-01 — Scope / Phạm vi

```
Livestream Module bao gồm các layer:
├── Use Cases (StartLivestream, WatchLivestream, HandleWebhook)
├── Services (LiveKitService, LivestreamService)
├── Controller (LivestreamController, WebhookController)
└── Integration (PostgreSQL + Docker LiveKit / Testcontainers)
```

### TDS-02 — Test Basis / Cơ sở Kiểm thử

| Source | Items Derived |
|--------|--------------|
| `SRS.md` UC-LIV-01 | Guide start/stop livestream |
| `SRS.md` UC-OBS-03 | Observer views livestream |
| `KTBMS-MEDIA-IMP-001` ADR-LIV-002 | Xử lý Egress webhook S3 |

### TDS-03 — Test Conditions and Coverage Items

| Condition ID | Test Condition | Coverage Item | Test Cases |
|-------------|---------------|---------------|-----------|
| TC-COND-001 | Guide tạo session thành công | `LivestreamService.startLivestream` | `MEDIA-TC-001` |
| TC-COND-002 | Viewer xem session hợp lệ | `LivestreamService.getViewerToken` | `MEDIA-TC-002` |
| TC-COND-003 | Xử lý webhook cập nhật S3 URL | `WebhookController.handleLiveKitEgress` | `MEDIA-TC-003` |

### TDS-04 — Test Data Requirements

| Fixture ID | Type | Value / Logic | Mục đích |
|-----------|------|---------------|---------|
| `FX-001` | DB seed | `{ tourId: 'uuid1', guideId: 'guide1', status: 'ACTIVE' }` | Tour đang diễn ra |
| `FX-002` | Mock | Webhook Payload S3 Egress | Test webhook handler |

---

## 4. Test Case Specification

### Props Isolation Boilerplate (CASE 2.0 — BẮT BUỘC)

```typescript
const baseLivestreamProps = {
  id: 'test-uuid-001',
  tourId: 'tour-uuid-001',
  guideId: 'guide-uuid-001',
  livekitRoomId: 'tour-uuid-001',
  status: 'PENDING',
};

const makeLivestream = (overrides: Partial<typeof baseLivestreamProps> = {}) =>
  LivestreamSession.create({ ...baseLivestreamProps, ...overrides });
```

---

### MEDIA-TC-001 — Guide tạo Livestream thành công

**Severity:** `CRITICAL`
**Legal:** `PDPA`
**Feature Under Test:** `LivestreamService.startLivestream()`
**Test File:** `livestream.service.spec.ts`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-001`
**Oracle Source:** `KTBMS-MEDIA-IMP-001 ADR-LIV-001`

**Preconditions:**
- Sử dụng Docker container cho LiveKit (Testcontainers) hoặc Mock `LiveKitClient.createRoom` trả về success.

**Test Steps:**
1. Khởi tạo input: `tourId`, `guideId`.
2. Gọi `startLivestream()`.
3. Kiểm tra DB record `LivestreamSession` được tạo với `status = LIVE`.
4. Kiểm tra response chứa token (JWT).

**Expected Result (PASS):**
- Trả về đối tượng `{ token: 'eyJ...' }`.
- Token chứa permissions: `canPublish: true, canSubscribe: false`.

**Current Status:** 🔴 Not written

---

### MEDIA-TC-002 — Viewers lấy subscribe token thành công

**Severity:** `HIGH`
**Feature Under Test:** `LivestreamService.getViewerToken()`
**Test File:** `livestream.service.spec.ts`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-002`

**Test Steps:**
1. Khởi tạo DB có 1 session đang `LIVE`.
2. Khởi tạo Viewer User (Role: PARENT, có quyền truy cập Tour).
3. Gọi `getViewerToken()`.

**Expected Result (PASS):**
- Trả về token.
- Token chứa permissions: `canSubscribe: true, canPublish: false`.

**Current Status:** 🔴 Not written

---

### MEDIA-TC-003 — Webhook cập nhật S3 URL thành công

**Severity:** `CRITICAL`
**Feature Under Test:** `WebhookController.handleLiveKitEgress()`
**Test File:** `webhook.controller.spec.ts`
**TDD Phase:** 🔴 RED
**Condition Ref:** `TC-COND-003`

**Test Steps:**
1. Gửi request POST mock Webhook event `egress_ended`.
2. Payload chứa `room_name` và `s3_url`.
3. Header chứa signature hợp lệ.
4. Gọi webhook handler.

**Expected Result (PASS):**
- DB `LivestreamSession` tương ứng cập nhật `s3Url = payload.s3_url`.
- Status cập nhật thành `ENDED`.
- API trả về `200 OK`.

**Current Status:** 🔴 Not written

---

## 5. Red-Green-Refactor Tracker

| TC ID | Test File | 🔴 RED confirmed | 🟢 GREEN (commit) | 🔵 REFACTOR note |
|-------|-----------|-----------------|-------------------|------------------|
| `MEDIA-TC-001` | `livestream.service.spec.ts` | `[ ]` | `[hash]` |  |
| `MEDIA-TC-002` | `livestream.service.spec.ts` | `[ ]` | `[hash]` |  |
| `MEDIA-TC-003` | `webhook.controller.spec.ts` | `[ ]` | `[hash]` |  |

---

## 6. Entry / Exit Criteria

### Entry Criteria
- [x] Spec kỹ thuật `KTBMS-MEDIA-IMP-001` đã được review.
- [x] Sẵn sàng API token của LiveKit Test Environment.

### Exit Criteria
- [ ] Tất cả unit tests xanh.
- [ ] Không có token tĩnh, signature verify chạy đúng chuẩn.

---

## 7. Rollback Plan

```bash
# Xóa bảng livestream_sessions nếu migrate fail
npx prisma migrate reset
```

---

## 8. CASE 2.0 Anti-Pattern Detection

| AP detected | TC ID | Mô tả | Fix action | Fixed? |
|------------|-------|-------|------------|--------|
| None | - | AI tuân thủ đúng template. | N/A | [x] |
