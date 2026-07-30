# KTBMS-BOOKING-EDS-004 — Frontend Specification: Tour Manager

| Field                      | Value                                                                                                              |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| **Document ID**      | `KTBMS-BOOKING-EDS-004`                                                                                          |
| **Parent**           | `KTBMS-BOOKING-EDS-000_Overview.md`                                                                              |
| **Version**          | `2.0`                                                                                                            |
| **Date**             | `2026-07-29`                                                                                                     |
| **Status**           | `Approved — reconciled to code`                                                                                  |
| **Applies to**       | `05-Development/ventourkid-web` — `src/features/booking/pages/tourManager/*`                                  |

> Chỉ phần **duyệt NỘI DUNG hợp đồng** (ADR-ALT-02) thuộc phạm vi Booking. Trang TM thực tế: `PendingContractsPage`, `ContractReviewPage`.

> ## ⚠ HIỆN TRẠNG CODE (2026-07-29) — TM chỉ duyệt NỘI DUNG trước ký; KHÔNG confirm tour
> Vòng đời hợp đồng đổi sang ADR-ALT-02 (xem EDS-000 banner + EDS-001 §6.3). Hệ quả cho tài liệu này (các mục §2/§3 dưới là mô hình CŨ, giữ làm lịch sử):
> - **`PendingContractsPage`** lọc `Contract.status === 'PENDING_REVIEW'` (`GET /contracts?status=PENDING_REVIEW`), KHÔNG phải `SUBMITTED`.
> - **`ContractReviewPage`**: "Duyệt" → `PATCH /contracts/:id/approve` đưa contract sang **`APPROVED_FOR_SIGNING`** (duyệt NỘI DUNG để được in/ký), KHÔNG phải trạng thái cuối. "Từ chối" → `/reject` đưa về **DRAFT** + `rejectionReason` (không phải về ACCEPTED).
> - **KHÔNG có `ConfirmTourInstancePage`** và route `/tour-manager/contracts/:id/confirm` — booking CONFIRMED do **Sales** `PATCH /contracts/:id/finalize` (sau khi đính scan → SIGNED). Permission `BOOKING_CONFIRM` không dùng trong luồng này.
> - `ContractStatus` = `DRAFT/PENDING_REVIEW/APPROVED_FOR_SIGNING/SIGNED/REJECTED`. Guard dùng `hasAuthority('CONTRACT_APPROVE')`.

---

## 1. Phạm vi vai trò Tour Manager (trong Booking feature)

| Use Case                                          | Màn hình                                       |
| ------------------------------------------------- | ------------------------------------------------ |
| UC-TM-07 (phần Contract) Approve/Reject Contract | `PendingContractsPage`, `ContractReviewPage` |
| UC-TM-07 (phần Confirm) Confirm Tour Instance    | `ConfirmTourInstancePage`                      |

> `AssignOperator.tsx` trong prototype là bước **NGAY SAU** khi Booking `CONFIRMED` nhưng thuộc bounded context Operation Planning (gán Tour Operator Staff, BR liên quan UC-TM-03) — **không đặc tả chi tiết trong tài liệu Booking**, chỉ ghi nhận là điểm điều hướng kế tiếp sau `ConfirmTourInstancePage`.

## 2. Route Table

| Path                                    | Component                   | Permission Guard                             |
| --------------------------------------- | --------------------------- | -------------------------------------------- |
| `/tour-manager/contracts`             | `PendingContractsPage`    | `CONTRACT_APPROVE` + role `TOUR_MANAGER` |
| `/tour-manager/contracts/:id/review`  | `ContractReviewPage`      | `CONTRACT_APPROVE`                         |
| `/tour-manager/contracts/:id/confirm` | `ConfirmTourInstancePage` | `BOOKING_CONFIRM`                          |

## 3. Đặc tả màn hình

### 3.1. `PendingContractsPage` (`/tour-manager/contracts`)

Danh sách contract có `status === 'SUBMITTED'` (⚠ prototype dùng literal `CONTRACT_UPLOADED` cho field này — đây là **gap đặt tên đã ghi nhận**: prototype lẫn `Booking.status` và `Contract.status`, xem ADR-04 §1 Bối cảnh; implementation thật PHẢI filter theo `Contract.status === 'SUBMITTED'`, không phải `Booking.status`).
Cột: Mã hợp đồng, Trường, Gói tour, Số HS, Người upload (Sales Staff), Ngày upload, Trạng thái. `EmptyState` nếu không có hợp đồng chờ duyệt. Note giữ nguyên: "BR-12."
Data: `GET /api/v1/contracts?status=SUBMITTED`.

### 3.2. `ContractReviewPage` (`/tour-manager/contracts/:id/review`)

- Nội dung hợp đồng (`contract.content`, sinh từ booking hoặc template — xem ADR-04 Amendment 2) hiển thị dạng text; link "Xem file đã ký" mở `contract.signedFileUrl` (presigned URL sinh mới mỗi lần đọc, hết hạn 15 phút) ở tab mới — **đã nối logic thật (2026-07-06)**, trước đó khung này chỉ là placeholder tĩnh (icon + chữ), không có file/URL nào thật, dù `AwsS3ContractStorageService.generatePresignedGetUrl()` đã tồn tại từ đầu nhưng chưa từng được gọi.
- Checklist thông tin (hiển thị, không phải checkbox tương tác — theo prototype): proposal đã accepted ✓, file hợp lệ/đã ký ✓.
- 2 hành động:
  - "Duyệt hợp đồng" → `PATCH /contracts/:id/approve` → điều hướng `ConfirmTourInstancePage`.
  - "Từ chối" → hiện `Lý do từ chối` textarea (**PHẢI required**, backend `RejectContractRequest.reason` `@NotBlank`) → `PATCH /contracts/:id/reject` → quay lại `PendingContractsPage` (booking quay về `ACCEPTED`, Sales Staff phải upload lại).
- Note giữ nguyên: "Chỉ Tour Manager mới có quyền duyệt hợp đồng (BR-12)."

### 3.3. `ConfirmTourInstancePage` (`/tour-manager/contracts/:id/confirm`)

Checklist tĩnh (BR-13, giữ nguyên nội dung từ prototype): proposal đã accepted, hợp đồng đã approved, số học sinh khớp hợp đồng, các điều kiện tiên quyết khác (đặt cọc, hồ sơ học sinh) đã hoàn tất. Nút "Xác nhận Tour chính thức" → `PATCH /bookings/:id/confirm` → điều hướng bước kế tiếp (`AssignOperator`, ngoài phạm vi tài liệu này, xem §1).

**Quan trọng:** trang này CHỈ được truy cập khi `Contract.status === 'APPROVED'` — nếu người dùng vào thẳng URL khi hợp đồng chưa duyệt, gọi `PATCH /bookings/:id/confirm` sẽ trả `BKG_CONTRACT_NOT_APPROVED` (409, EDS-000 §10); UI PHẢI hiển thị lỗi rõ ràng và điều hướng lại `ContractReviewPage`, không chỉ hiện toast chung chung.

## 4. Ghi chú khoảng trống Prototype-vs-Spec

- `PendingContracts.tsx` lọc theo literal `CONTRACT_UPLOADED` cho `contract.status`, trong khi hệ thống thật phân biệt `Booking.status` (10 giá trị, EDS-000) và `Contract.status` (`DRAFT/SUBMITTED/APPROVED/REJECTED`, ADR-04) là 2 enum độc lập — implementation PHẢI dùng đúng `Contract.status='SUBMITTED'` để filter trang này, KHÔNG copy nguyên literal từ mock data.
- Không có màn hình nào trong prototype cho việc Tour Manager xem lại lịch sử reject cũ của cùng một `BookingVersion` (nhiều lần upload lại) — cân nhắc bổ sung ở `ContractReviewPage` nếu cần trong review UI/UX tiếp theo (không chặn MVP).

---

*EDS-004 Frontend (Tour Manager) v1.0 — tạo 2026-07-02.*
