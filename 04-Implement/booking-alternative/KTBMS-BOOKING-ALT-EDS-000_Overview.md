# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0 — Booking Alternative Flow (Kênh OFFLINE / Sales-managed)

# Overview — Phạm vi, Traceability, Roadmap, Error Codes, Authorization Matrix

| Field | Value |
| --- | --- |
| **Document ID** | `KTBMS-BOOKING-ALT-EDS-000` |
| **Version** | `1.0` |
| **Date** | `2026-07-29` |
| **Status** | ✅ **IMPLEMENTED — đây là luồng hợp đồng CHÍNH đang chạy** (ADR-ALT-02 đã merge vào `features/booking`; không còn là "phương án thay thế"). `ContractStatus` = DRAFT/PENDING_REVIEW/APPROVED_FOR_SIGNING/SIGNED/REJECTED; endpoint `submit-review`/`approve`/`reject`/`signed-file`/`finalize`/`clauses`/`export`. Xem `KTBMS-BOOKING-EDS-000` banner. |
| **Document Owner** | `[Sales & Booking Domain Lead — TBD]` |
| **Author** | `Claude (AI-assisted) — theo yêu cầu stakeholder GiapPQ 2026-07-09` |
| **Reviewed by** | *(chờ)* GiapPQ |
| **Approved by** | *(chờ)* |
| **Based on EDS** | `v2.0` (`00-Policy/PHASE-3_EDS.md`) |
| **Extends** | Bộ tài liệu `04-Implement/booking/KTBMS-BOOKING-EDS-000..004` — tài liệu này KHÔNG thay thế, chỉ mô tả phần *khác biệt/bổ sung* cho luồng alternative |

---

## CHANGELOG

| Ngày | Người thực hiện | Nội dung thay đổi |
| --- | --- | --- |
| 2026-07-09 | Claude (AI-assisted) | Tạo bộ tài liệu kế hoạch implement luồng booking alternative (trường không dùng hệ thống). Đặt tại thư mục riêng `booking-alternative/` theo yêu cầu stakeholder ("tam thoi khong cho vao cung thu muc booking"). |

---

## Cấu trúc bộ tài liệu

| File | Nội dung |
| --- | --- |
| `03-Design/ADR/ADR-ALT-01_Offline_Sales_Managed_Booking_Channel.md` | Kênh OFFLINE + profile đại diện trường account-nullable (quyết định mô hình dữ liệu) |
| `03-Design/ADR/ADR-ALT-02_Contract_As_Acceptance_And_PreSign_Review.md` | Hợp đồng ký = chấp nhận đề xuất (OFFLINE); duyệt hợp đồng TRƯỚC khi ký, routing có điều kiện |
| `03-Design/ADR/ADR-ALT-03_Contract_Template_Versioned_Clauses.md` | Template hợp đồng trong DB (versioned, clause-structured) + sinh tài liệu Word chuẩn |
| `KTBMS-BOOKING-ALT-EDS-000_Overview.md` | **(File này)** Phạm vi, traceability, roadmap 3 phase, error codes, authorization matrix, câu hỏi mở |
| `KTBMS-BOOKING-ALT-EDS-001_Backend.md` | Schema changes, API spec, state machine amendments, migration references, thứ tự implement |
| `KTBMS-BOOKING-ALT-EDS-002_Frontend_Sales.md` | UI spec các màn hình mới/sửa cho Sales Staff (+ Tour Manager phần duyệt) |
| `KTBMS-BOOKING-ALT-TDD-001_Backend.md` | Test cases backend (Red Gate — viết test trước khi implement) |

> TDD frontend (`ALT-TDD-002`) sẽ tách khi bắt đầu implement Phase 1 — hiện dự án chưa có hạ tầng test FE (ghi nhận tại TDD-001 §Ghi chú).

---

## 1. Tổng quan

> Luồng **Booking Alternative** phục vụ nhóm trường **không sử dụng hệ thống**: mọi trao đổi (yêu cầu, tư vấn, quyết định, ký kết) diễn ra qua điện thoại/Zalo/email với Sales Staff; hệ thống là công cụ quản lý quy trình **nội bộ**. Khác biệt cốt lõi so với luồng chính: (1) sale tạo và sở hữu booking từ đầu, không round-robin; (2) không có bước trường bấm chấp nhận — **bản hợp đồng ký + đóng dấu là sự chấp nhận**; (3) duyệt hợp đồng chuyển lên **trước khi ký** với routing có điều kiện; (4) hợp đồng sinh từ **template chuẩn versioned trong DB**, xuất Word đúng format để sale không phải "trang điểm" tay.

| Field | Value |
| --- | --- |
| **Module Name** | `Booking Alternative Flow (kênh OFFLINE)` — mở rộng MF02 |
| **Internal Prefix** | `BKG` (dùng chung error-code space với booking; mã mới liệt kê §5) |
| **Bounded Context** | `Sales & Booking` (ADR-01) — có 1 điểm chạm sang `Identity & Access` (nới `account_id`, cần sign-off, xem §7 Rủi ro) |
| **Backend/Frontend Stack** | Không đổi so với `KTBMS-BOOKING-EDS-000` (Spring Boot 3.5.15 / React 19, ddl-auto update, không Flyway) |
| **Upstream Dependencies** | `Identity` (School, SchoolRepresentativeProfile, SchoolDedupeKey), `Catalog` (Activity/Destination — như luồng chính) |
| **Downstream Consumers** | `Operation Planning` (không đổi — vẫn kích hoạt tại CONFIRMED, BR-30), `Notification` |

### Phạm vi

**In-scope (Phase 1–3, xem §6):** cột `channel`; profile managed (account nullable); tạo trường + người liên hệ bởi sale; booking OFFLINE; ghi nhận từ chối hộ; contract-as-acceptance; vòng đời Contract mới (duyệt trước ký, routing có điều kiện); template versioned + clause + seed; export Word backend; màn quản lý template; claim/onboarding khi trường bắt đầu dùng hệ thống.

**Out-of-scope:** thay đổi luồng ONLINE hiện có (trừ phần vòng đời Contract dùng chung); guest-link acceptance (ghi roadmap Phase 2, chưa đặc tả); Invoice/Payment; OTP xác minh SĐT người liên hệ; notification đa kênh (Zalo/SMS).

---

## 2. Traceability

| Nguồn | Liên kết |
| --- | --- |
| Yêu cầu stakeholder 2026-07-09 (hội thoại) | "truong hop nha truong khong su dung he thong ma tat ca deu do sale quan ly" → ADR-ALT-01/02; "buoc duyet hop dong nen de truoc khi ki" → ADR-ALT-02; "lam sao de format contract gen ra that chuan" → ADR-ALT-03 |
| `business_rule.md` | BR-02, BR-49 (giữ, mở rộng theo kênh); BR-08/10/110/112 (giữ); BR-11/12/13 (amendment theo vòng đời Contract mới); **BR-ALT-01..08 mới** (định nghĩa trong từng ADR, cần bổ sung vào business_rule.md khi Accept) |
| ADR hiện có | ADR-01/02 (bounded context, UUID thô — tuân thủ); ADR-03 (state machine — amendment); ADR-04 (contract workflow — bị sửa đáng kể bởi ADR-ALT-02/03); ADR-07 (staff profile — không ảnh hưởng) |
| Quyết định tạm bị thay thế | Rule skip-TM `ACCEPTED→CONFIRMED (SALES_STAFF)` 2026-07-06 → thay bằng routing có điều kiện (ADR-ALT-02 §Decision) |

---

## 3. Ma trận phân quyền (bổ sung/thay đổi)

| Hành động | SALES_STAFF | SCHOOL_REP | TOUR_MANAGER | ADMIN | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| Tạo trường + người liên hệ managed | ✅ | ❌ | ✅ | ✅ | endpoint mới, Identity feature |
| Tạo booking kênh OFFLINE | ✅ (tự sở hữu) | ❌ | ❌ | ❌ | không round-robin |
| Ghi nhận trường TỪ CHỐI đề xuất (proxy) | ✅ chỉ booking OFFLINE của mình, lý do bắt buộc | ❌ | ❌ | ❌ | version → VOID |
| Chấp nhận đề xuất | ❌ (không có bước này ở OFFLINE — hợp đồng ký thay thế) | ✅ chỉ ONLINE | ❌ | ❌ | |
| Submit hợp đồng vào review | ✅ | ❌ | ❌ | ❌ | auto-approve nếu đủ điều kiện |
| Duyệt/từ chối hợp đồng (trước ký) | ❌ | ❌ | ✅ | ❌ | màn highlight clause lệch |
| Đính bản scan đã ký | ✅ (chỉ khi APPROVED_FOR_SIGNING) | ❌ | ❌ | ❌ | |
| Finalize (OFFLINE: ACCEPTED + CONFIRMED) | ✅ | ❌ | ❌ | ❌ | 2 transition, ghi history riêng |
| Quản lý template hợp đồng (CRUD, version) | ❌ | ❌ | ✅ | ✅ | Phase 2 |
| Xem hợp đồng | ✅ | ✅ | ✅ | ✅ | như hiện tại |

> ⚠️ `@PreAuthorize` toàn app hiện **inert** (thiếu `@EnableMethodSecurity` — lỗi thuộc auth dev, đã note). Ma trận trên viết cho trạng thái đích; khi auth dev bật method security, các role trên cần được cấp permission tương ứng.

---

## 4. NFR đáng chú ý

- **Audit:** mọi quyết định ghi nhận hộ (từ chối proxy, finalize) phải truy vết được actor + thời điểm + lý do (`BookingStatusHistory` + `decision_source/decision_note/decided_at` trên version).
- **Bất biến pháp lý:** template đã dùng và contract đã SIGNED là immutable; bản scan ký lưu S3 như hiện tại (presigned URL 15 phút).
- **Hiệu năng:** diff clause là so sánh chuỗi trong bộ nhớ trên ≤ ~20 clause/hợp đồng — không đáng kể; export Word render server-side, không cache.

---

## 5. Error Codes mới (prefix `BKG` dùng chung)

| Code | HTTP | Ngữ cảnh |
| --- | --- | --- |
| `BKG_CHANNEL_INVALID` | 409 | Thao tác không hợp lệ với kênh của booking (vd. proxy-reject trên booking ONLINE) |
| `BKG_CONTACT_REQUIRED` | 400 | Tạo booking OFFLINE thiếu trường/người liên hệ |
| `BKG_CONTRACT_NOT_APPROVED_FOR_SIGNING` | 409 | Đính scan/xuất bản ký khi contract chưa APPROVED_FOR_SIGNING |
| `BKG_CONTRACT_NOT_SIGNED` | 409 | Finalize khi chưa SIGNED |
| `BKG_CONTRACT_REVIEW_REQUIRED` | 409 | Cố bỏ qua review khi hợp đồng thuộc diện bắt buộc duyệt |
| `BKG_TEMPLATE_NOT_ACTIVE` | 409 | Tạo hợp đồng từ template không ACTIVE |
| `BKG_TEMPLATE_IMMUTABLE` | 409 | Sửa template version đã có contract tham chiếu |
| `BKG_PLACEHOLDER_UNKNOWN` | 400 | Template chứa placeholder ngoài catalog |
| `BKG_CLAUSE_REQUIRED_MISSING` | 400 | Xoá clause `required=true` khỏi hợp đồng |

---

## 6. Roadmap 3 Phase

| Phase | Nội dung | Tiêu chí xong |
| --- | --- | --- |
| **1 — Nền tảng OFFLINE + template seed** | V20/V21 (schema); profile managed + endpoint tạo trường/liên hệ; booking OFFLINE (channel, tạo, ghi nhận từ chối); vòng đời Contract mới + contract-as-acceptance; template seed v1 dạng clause; export `.doc` HTML-styled từ backend | Sale chạy trọn luồng: tạo trường offline → booking → đề xuất → xuất đề xuất → hợp đồng auto-approve (khớp template) → xuất Word → đính scan → finalize → CONFIRMED + operation plan; TM duyệt được hợp đồng lệch chuẩn |
| **2 — Template management + kiểm soát** | Màn CRUD template versioned (TM/Admin); sale sửa clause trong giới hạn `editable`; routing duyệt theo diff + ngưỡng giá trị; (tuỳ chọn) guest-link acceptance | TM sửa điều khoản không cần dev; hợp đồng lệch chuẩn tự động vào hàng duyệt, màn duyệt highlight clause lệch |
| **3 — Onboarding + format chuẩn brand** | Claim flow (trường đăng ký → gắn account vào profile managed, phối hợp auth dev); poi-tl `.docx` skeleton (logo, header/footer) | Trường onboard thấy toàn bộ lịch sử booking; file xuất đúng brand không cần chỉnh |

---

## 7. Rủi ro & phụ thuộc

| Rủi ro/Phụ thuộc | Mức | Xử lý |
| --- | --- | --- |
| Nới `account_id` chạm bảng của Identity context | Cao | **Blocker Phase 1** — cần auth-dev sign-off trước khi code (ADR-ALT-01 §Decision đk 4); booking team liệt kê điểm chạm tại EDS-001 §9 |
| Luồng đăng ký trường hiện tạo profile mới → xung đột claim flow | Trung bình | Phase 3; ghi nhận sớm cho auth dev cùng lượt sign-off |
| Xung đột lợi ích sale (proxy) | Trung bình | Kiểm soát bù trừ: hợp đồng ký là bằng chứng chấp nhận duy nhất; OFFLINE bắt buộc TM duyệt trước ký; audit đầy đủ |
| Trùng lặp trường nhập tay | Thấp | `SchoolDedupeKey` + UI chọn-trước-tạo-sau |
| 2 nhánh làm việc song song trên repo (đã từng va số ADR) | Thấp | Tiền tố `ADR-ALT-xx` + thư mục riêng `booking-alternative/` |

---

## 8. Câu hỏi mở (cần stakeholder chốt trước khi implement)

1. Ngưỡng giá trị hợp đồng bắt buộc TM duyệt — đề xuất khởi điểm 100.000.000 VNĐ? (ADR-ALT-02)
2. Kênh ONLINE có cần mốc "trường đồng ý" tách khỏi hợp đồng như hiện tại không, hay cũng hợp nhất contract-as-acceptance? (hiện: giữ nguyên ONLINE)
3. Ai được tạo trường managed ngoài sale — Tour Manager/Admin có cần không? (ma trận §3 đang cho phép, cần xác nhận)
4. Guest-link acceptance có đưa vào Phase 2 chính thức không hay để backlog?
