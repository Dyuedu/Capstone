# KTBMS-BOOKING-EDS-003 — Frontend Specification: School Representative

| Field                      | Value                                                          |
| -------------------------- | -------------------------------------------------------------- |
| **Document ID**      | `KTBMS-BOOKING-EDS-003`                                      |
| **Parent**           | `KTBMS-BOOKING-EDS-000_Overview.md`                          |
| **Version**          | `2.0`                                                        |
| **Date**             | `2026-07-29`                                                 |
| **Status**           | Approved — reconciled to code                                 |
| **Applies to**       | `05-Development/ventourkid-web` — `src/features/booking/pages/schoolRep/*` |
| **Design reference** | `03-Design/ui_prototype/src/routes/school-rep/`              |

> Stack & convention giống `KTBMS-BOOKING-EDS-002_Frontend_Sales.md` §Header — không lặp lại ở đây.

> ## ⚠ HIỆN TRẠNG CODE (2026-07-29)
> Trang School Rep thực tế: `BookingListPage`, `BookingDetailPage`, `CreateBookingRequestPage`, `ProposalReviewPage` (quyết định accept/reject nằm trong trang này, không tách `ProposalDecisionPage`). Điểm cần sửa so với §2/§4 dưới (giữ làm lịch sử):
> - **`BookingStatus` có 9 giá trị** (`DRAFT, PENDING, IN_CONSULTATION, PROPOSAL_SENT, ACCEPTED, CONFIRMED, ONGOING, CANCELLED, COMPLETED`) — **KHÔNG có** `CONTRACT_UPLOADED`/`CONTRACT_APPROVED`. Filter/gating §4.2/§4.3 phải bỏ 2 giá trị này.
> - School Rep **có thể đính bản scan hợp đồng đã ký** (`PATCH /contracts/:id/signed-file` cho `hasRole('SCHOOL_REPRESENTATIVE')`) — luồng ký ADR-ALT-02.
> - Permission thật: `hasRole('SCHOOL_REPRESENTATIVE')` cho accept/reject (không có `PROPOSAL_DECIDE`/`BOOKING_CREATE` permission code như §2).

> **⚠ SUPERSEDED (2026-07-02) — UI đã redesign theo `ui_prototype` (Tailwind, không MUI).** Xem ghi chú đầy đủ trong `KTBMS-BOOKING-EDS-002_Frontend_Sales.md` §Header (áp dụng tương tự cho School Rep). Bổ sung riêng cho School Rep:
> - **2 route mới** không có trong §2 gốc: `/school-rep/bookings/new` (`CreateBookingRequestPage`, không cần `packageId` — nút "Tạo yêu cầu mới" trên `BookingListPage`) và `/tour-requests`, `/tour-requests/new` (alias cũ, cùng trỏ `BookingListPage`/`CreateBookingRequestPage`, giữ để tương thích ngược với route cũ đã tồn tại trước khi có `/school-rep/bookings/*`).
> - `CreateBookingRequestPage`: field `tourPackageId` giờ **optional** (xem EDS-001 §5.2.1) — khi không có `:packageId` trong URL, hiển thị ô nhập UUID thủ công (Tour Package Management module chưa có UI chọn gói).
> - Tab "Lịch sử" (status history, BR-118) đã thêm vào `BookingDetailPage` — không có trong đặc tả gốc §4 dưới đây.

---

## 1. Phạm vi vai trò School Representative

| Use Case                                   | Màn hình                                       |
| ------------------------------------------ | ------------------------------------------------ |
| UC-SCH-01 Create School Booking Request    | `CreateBookingRequestPage`                     |
| UC-SCH-02 View Booking and Proposal Status | `BookingListPage`, `BookingDetailPage`       |
| UC-SCH-04 Review and Accept Proposal       | `ProposalReviewPage`, `ProposalDecisionPage` |

> `UC-SCH-03` (upload roster), `UC-SCH-07` (confirm final count), `UC-SCH-08` (feedback) — **ngoài phạm vi**, xem EDS-000 §Phạm vi.

## 2. Route Table

| Path                                         | Component                    | Permission Guard     |
| -------------------------------------------- | ---------------------------- | -------------------- |
| `/school-rep/tours/:packageId/book`        | `CreateBookingRequestPage` | `BOOKING_CREATE`   |
| `/school-rep/bookings`                     | `BookingListPage`          | `BOOKING_VIEW_OWN` |
| `/school-rep/bookings/:id`                 | `BookingDetailPage`        | `BOOKING_VIEW_OWN` |
| `/school-rep/bookings/:id/proposal`        | `ProposalReviewPage`       | `BOOKING_VIEW_OWN` |
| `/school-rep/bookings/:id/proposal/decide` | `ProposalDecisionPage`     | `PROPOSAL_DECIDE`  |

## 3. Cấu trúc thư mục

Giống cấu trúc `features/booking/{api,components,hooks,pages,schemas,store}` trong EDS-002 §3 — dùng chung module `booking` (không tách feature folder riêng theo role, chỉ tách theo `pages/schoolRep/` vs `pages/sales/` bên trong cùng feature, vì cùng domain entity).

## 4. Đặc tả màn hình

### 4.1. `CreateBookingRequestPage` (`/school-rep/tours/:packageId/book`)

Form fields (theo `CreateBookingRequest.tsx` prototype + BR-02):

| Field                    | Type                                         | Ghi chú                                                                        |
| ------------------------ | -------------------------------------------- | ------------------------------------------------------------------------------- |
| `tourPackageId`        | disabled, prefilled từ route param          | Gói tour đã chọn trước ở`TourPackageDetailPage`                        |
| `expectedStudentCount` | number, min 1                                | required                                                                        |
| `targetGrade`          | select "Khối 1"–"Khối 5"                  | required                                                                        |
| `desiredTourDate`      | date picker                                  | required,`>= today` (backend enforce thêm nếu cần buffer ngày — xem NFR) |
| `specialRequirements`  | textarea                                     | optional                                                                        |
| Người liên hệ        | disabled, prefilled từ profile đăng nhập | không phải input                                                              |

Hint giữ nguyên từ prototype: "Sau khi gửi, yêu cầu sẽ chuyển từ Draft sang Pending... (BR-117)." 2 nút: "Lưu nháp" (`POST /bookings` giữ `status=DRAFT`, không transition), "Gửi yêu cầu" (`POST /bookings` rồi transition `DRAFT→PENDING` — xem EDS-001 §6.2 sequence).

### 4.2. `BookingListPage` (`/school-rep/bookings`)

Cột: Mã booking, Gói tour, Số HS, Ngày tour, Nhân viên phụ trách, Trạng thái. Filter status: **PHẢI hỗ trợ đủ 10 giá trị** EDS-000 §Domain — prototype hiện thiếu `ACCEPTED`, `CONTRACT_APPROVED` (gap đã ghi nhận, xem EDS-002 §5). Data: `GET /api/v1/bookings` (scope `MY_SCHOOL`, BR-49 áp dụng phía School Rep tương tự).

### 4.3. `BookingDetailPage` (`/school-rep/bookings/:id`)

Tabs: Thông tin | Đề xuất | Lịch sử (bỏ "Danh sách HS" và "Kế hoạch" khỏi phạm vi tài liệu này — thuộc module Roster/Operation Planning riêng).

**Gating logic PHẢI khớp state machine EDS-001 §6.1** (không chỉ copy nguyên literal từ prototype vì prototype dùng tập status chưa đầy đủ):

- `hasProposal` = `status` ∈ `{PROPOSAL_SENT, ACCEPTED, CONTRACT_UPLOADED, CONTRACT_APPROVED, CONFIRMED, COMPLETED}` → hiện tab "Đề xuất" + `ProposalSummaryCard`
- CTA "Xem đề xuất" chỉ hiện khi `status === 'PROPOSAL_SENT'` → điều hướng `ProposalReviewPage`
- Khi `status ∈ {ACCEPTED, CONTRACT_UPLOADED, CONTRACT_APPROVED, CONFIRMED}` → tab "Đề xuất" hiển thị read-only, nút quyết định (Accept/Reject) ẩn (đã quyết định rồi, BR-112 bất biến)

### 4.4. `ProposalReviewPage` → `ProposalDecisionPage`

- `ProposalReviewPage`: read-only — Trường, Gói tour, Giá/học sinh, Đặt cọc, Hạn thanh toán, Hiệu lực đến, Điều khoản thanh toán (khớp mockup `SCH-09`). Cảnh báo "Đề xuất có hiệu lực đến {date} (còn N ngày)" tính từ `proposalValidUntil - today`. Nút "Phản hồi đề xuất" → `ProposalDecisionPage`.
- `ProposalDecisionPage`: 2 lựa chọn dạng card lớn (giữ nguyên UX prototype):
  - "Chấp nhận đề xuất" → `PATCH /booking-versions/:id/accept` — cảnh báo rõ: "Sau khi chấp nhận, đề xuất không thể chỉnh sửa (BR-112)."
  - "Từ chối đề xuất" → hiện `Lý do từ chối` textarea (**PHẢI required ở validation client, không chỉ gợi ý UX như prototype hiện tại** — backend `RejectProposalRequest.reason` là `@NotBlank`) → `PATCH /booking-versions/:id/reject`.

## 5. Ghi chú khoảng trống Prototype-vs-Spec

- `BookingList.tsx` prototype filter thiếu `ACCEPTED`, `CONTRACT_APPROVED` — bổ sung đủ 10 giá trị khi implement thật (EDS-000 §Domain / EDS-001 §5.1).
- Lý do từ chối proposal trong prototype chỉ là gợi ý UX (không validate) — implementation thật PHẢI validate required, khớp cách backend `BKG_PROPOSAL_MISSING_FIELDS`-style validation nếu thiếu.

---

*EDS-003 Frontend (School Representative) v1.0 — tạo 2026-07-02.*
