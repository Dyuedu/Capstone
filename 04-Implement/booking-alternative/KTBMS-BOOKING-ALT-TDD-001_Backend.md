# KTBMS-BOOKING-ALT-TDD-001 — Backend Test Cases (Red Gate)

| Field | Value |
| --- | --- |
| **Document ID** | `KTBMS-BOOKING-ALT-TDD-001` |
| **Parent** | `KTBMS-BOOKING-ALT-EDS-000_Overview.md` |
| **Version** | `1.0` |
| **Date** | `2026-07-29` |
| **Status** | ✅ **IMPLEMENTED** — luồng chính; test bám `ContractServiceImplTest` (+ template/export/managed-school) |
| **Spec gốc** | `KTBMS-BOOKING-ALT-EDS-001_Backend.md` |
| **Quy trình** | Red Gate TDD: viết test → chạy RED → implement → GREEN, theo đúng thứ tự implement EDS-001 §7 |

> **Ghi chú:** ID test dùng tiền tố `UT-ALT-*`. Test cập nhật vào các class test hiện có (`BookingServiceImplTest`, `BookingVersionServiceImplTest`, `ContractServiceImplTest`) + class mới (`ContractTemplateServiceTest`, `ContractExportServiceTest`, `ManagedSchoolServiceTest`). TDD frontend tách file riêng khi implement (chưa có hạ tầng test FE — rủi ro đã ghi tại bộ TDD booking chính).

---

## 1. Fixtures bổ sung (thêm vào `BookingTestFixtures`)

```java
public static Booking offlineBooking() {            // channel OFFLINE, sale sở hữu từ lúc tạo
    Booking b = pendingBooking();
    b.setChannel(BookingChannel.OFFLINE);
    b.setSalesStaffProfileId(SALES_STAFF_PROFILE_ID);
    return b;
}
public static ContractTemplate activeTemplateV1() { // 2 clause: 1 required/không editable, 1 editable
    ContractTemplate t = new ContractTemplate();
    t.setId(TEMPLATE_ID); t.setName("Mặc định"); t.setVersion(1);
    t.setStatus(ContractTemplateStatus.ACTIVE);
    return t;
}
public static Contract draftContractMatchingTemplate(BookingVersion v) { ... } // clauses == template clauses
public static Contract draftContractWithEditedClause(BookingVersion v) { ... } // clause[0].body bị sửa
```

## 2. `BookingServiceImpl` — kênh OFFLINE

| ID | Test | Arrange | Act | Assert |
| --- | --- | --- | --- | --- |
| UT-ALT-BKG-01 | Sale tạo booking OFFLINE → tự sở hữu, không round-robin | actor SALES_STAFF, req channel=OFFLINE + schoolRepProfileId managed | `create` | `salesStaffProfileId == actor`; `salesStaffProfileRepository.findAllByOrderBy...` **never called**; status PENDING |
| UT-ALT-BKG-02 | Booking OFFLINE thiếu schoolRepProfileId → chặn | req OFFLINE, schoolRepProfileId null | `create` | `BKG_CONTACT_REQUIRED` (400) |
| UT-ALT-BKG-03 | SCHOOL_REPRESENTATIVE không được tạo booking OFFLINE | actor SCHOOL_REP, channel=OFFLINE | `create` | `BKG_ACCESS_DENIED` |
| UT-ALT-BKG-04 | Booking ONLINE giữ round-robin như cũ (regression) | actor SCHOOL_REP, channel mặc định | `create` | round-robin được gọi; channel == ONLINE |
| UT-ALT-BKG-05 | `recordRejection` hợp lệ | offlineBooking PROPOSAL_SENT, version SENT, actor = sale sở hữu, reason "Giá cao" | `recordRejection` | version VOID + `decisionSource=SALES_RECORDED` + `decisionNote` set; transition PROPOSAL_REJECTED (SALES_STAFF); booking IN_CONSULTATION |
| UT-ALT-BKG-06 | `recordRejection` trên booking ONLINE → chặn | booking ONLINE PROPOSAL_SENT | `recordRejection` | `BKG_CHANNEL_INVALID` (409) |
| UT-ALT-BKG-07 | `recordRejection` không lý do → chặn | reason null/blank | `recordRejection` | 400, version không đổi |
| UT-ALT-BKG-08 | `recordRejection` bởi sale khác → chặn | actor ≠ salesStaffProfileId | `recordRejection` | `BKG_ACCESS_DENIED` |

## 3. `ContractTemplateService` — versioning & placeholder

| ID | Test | Arrange | Act | Assert |
| --- | --- | --- | --- | --- |
| UT-ALT-TPL-01 | Sửa template đã có contract tham chiếu → chặn | template v1 + 1 contract trỏ tới | `updateTemplate` | `BKG_TEMPLATE_IMMUTABLE` (409) |
| UT-ALT-TPL-02 | "Sửa" template = tạo version mới | template v1 ACTIVE | `createNewVersion` | v2 DRAFT tạo, v1 giữ nguyên; unique (name, version) |
| UT-ALT-TPL-03 | Placeholder ngoài catalog → chặn khi lưu | clause body chứa `{{khong_ton_tai}}` | `saveClauses` | `BKG_PLACEHOLDER_UNKNOWN` (400) |
| UT-ALT-TPL-04 | Resolve variables từ booking + version | version đầy đủ số liệu | `resolveVariables` | map đủ 15 key catalog; tiền định dạng vi-VN (`850.000`) |
| UT-ALT-TPL-05 | createDraft snapshot đúng template ACTIVE mới nhất | template v1 ACTIVE + v2 DRAFT | `createDraft` (không chỉ định template) | contract lưu `(templateId, templateVersion=1)` + clauses snapshot + variables JSONB |

## 4. `ContractServiceImpl` — vòng đời mới & routing

| ID | Test | Arrange | Act | Assert |
| --- | --- | --- | --- | --- |
| UT-ALT-CTR-01 | Khớp template + dưới ngưỡng + ONLINE → auto-approve | draftContractMatchingTemplate, booking ONLINE, giá trị < ngưỡng | `submitReview` | status APPROVED_FOR_SIGNING, không tạo yêu cầu duyệt |
| UT-ALT-CTR-02 | Clause bị sửa → bắt buộc duyệt | draftContractWithEditedClause | `submitReview` | status PENDING_REVIEW; `deviatedClauseIndexes` chứa index 0 |
| UT-ALT-CTR-03 | Kênh OFFLINE luôn phải duyệt (kể cả khớp template) | matching contract, booking OFFLINE | `submitReview` | PENDING_REVIEW |
| UT-ALT-CTR-04 | Vượt ngưỡng giá trị → phải duyệt | matching, totalValue > ngưỡng | `submitReview` | PENDING_REVIEW |
| UT-ALT-CTR-05 | TM duyệt | PENDING_REVIEW | `approve` | APPROVED_FOR_SIGNING, reviewedBy/reviewedAt set |
| UT-ALT-CTR-06 | TM từ chối → về DRAFT kèm lý do | PENDING_REVIEW, reason | `reject` | DRAFT, rejectionReason set (không phải trạng thái cụt REJECTED) |
| UT-ALT-CTR-07 | Đính scan khi chưa duyệt → chặn | contract DRAFT | `attachSignedFile` | `BKG_CONTRACT_NOT_APPROVED_FOR_SIGNING` (409) |
| UT-ALT-CTR-08 | Đính scan hợp lệ → SIGNED | APPROVED_FOR_SIGNING, PDF hợp lệ | `attachSignedFile` | SIGNED, signedDocumentId set (BR-61 giữ: PDF ≤10MB) |
| UT-ALT-CTR-09 | Finalize OFFLINE = contract-as-acceptance (2 transition) | offlineBooking PROPOSAL_SENT, contract SIGNED, version SENT | `finalize` | version ACCEPTED + `decisionSource=CONTRACT_SIGNED`; transition PROPOSAL_ACCEPTED **rồi** TOUR_CONFIRMED (verify thứ tự, 2 history); booking CONFIRMED; operationPlanService gọi 1 lần |
| UT-ALT-CTR-10 | Finalize khi chưa SIGNED → chặn | contract APPROVED_FOR_SIGNING | `finalize` | `BKG_CONTRACT_NOT_SIGNED` (409), version không đổi |
| UT-ALT-CTR-11 | Finalize ONLINE giữ hành vi 1 transition (regression) | booking ONLINE ACCEPTED, contract SIGNED | `finalize` | chỉ TOUR_CONFIRMED; version không bị đổi decisionSource |
| UT-ALT-CTR-12 | createDraft không còn nhánh sinh nội dung code | không template ACTIVE nào trong DB | `createDraft` | `BKG_TEMPLATE_NOT_ACTIVE` (409) — thay test cũ `...shouldAutoGenerateFromBookingAndVersion` |

## 5. `ContractExportService` — xuất Word

| ID | Test | Arrange | Act | Assert |
| --- | --- | --- | --- | --- |
| UT-ALT-EXP-01 | Render đủ placeholder | contract clauses + variables đầy đủ | `renderDoc` | output không còn chuỗi `{{`; chứa giá trị đã merge (tên trường, `850.000`) |
| UT-ALT-EXP-02 | Placeholder thiếu giá trị → giữ chỗ trống có đánh dấu | variables thiếu 1 key | `renderDoc` | output chứa `................` tại vị trí đó (hợp đồng giấy điền tay), không ném lỗi |
| UT-ALT-EXP-03 | Cấu trúc HTML ngữ nghĩa | — | `renderDoc` | có heading đậm cho từng clause, bảng 2 cột khối chữ ký, charset UTF-8 + BOM |

## 6. `ManagedSchoolService` (identity — viết sau khi auth-dev sign-off)

| ID | Test | Arrange | Act | Assert |
| --- | --- | --- | --- | --- |
| UT-ALT-SCH-01 | Tạo trường managed + profile không account | payload đủ | `createManagedSchool` | School PENDING_VERIFICATION; profile `account == null`, `createdByAccountId = actor`, fullName/phone đủ |
| UT-ALT-SCH-02 | Trùng dedupe key → 409 kèm school hiện có | school cùng dedupe key tồn tại | `createManagedSchool` | 409, response chứa id school trùng |
| UT-ALT-SCH-03 | Profile managed không match actor resolver (regression an toàn) | profile account null | `BookingActorResolver.resolve` với account bất kỳ | không bao giờ resolve ra profile managed |

## 7. Entry / Exit Criteria (Phase 1)

- **Entry:** V20/V21 đã chạy trên dev DB; auth-dev sign-off cho §6; các câu hỏi mở EDS-000 §8 (ít nhất câu 1, 2) đã chốt.
- **Exit:** toàn bộ UT-ALT-* GREEN; regression: bộ test booking hiện có (57 test @2026-07-09) vẫn GREEN sau amendment (2 test cũ được viết lại có chủ đích: skip-TM finalize test → UT-ALT-CTR-09/11; auto-generate content test → UT-ALT-CTR-12); FE lint 0 error + build sạch; smoke test luồng OFFLINE end-to-end trên dev DB theo kịch bản EDS-000 §6 Phase 1.
