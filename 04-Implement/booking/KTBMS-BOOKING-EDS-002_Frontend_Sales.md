# KTBMS-BOOKING-EDS-002 — Frontend Specification: Sales Staff

| Field                      | Value                                                                                                                                |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| **Document ID**      | `KTBMS-BOOKING-EDS-002`                                                                                                            |
| **Parent**           | `KTBMS-BOOKING-EDS-000_Overview.md`                                                                                                |
| **Version**          | `2.0`                                                                                                                              |
| **Date**             | `2026-07-29`                                                                                                                       |
| **Status**           | `Approved — reconciled to code`                                                                                                    |
| **Applies to**       | `05-Development/ventourkid-web` — `src/features/booking/pages/sales/*` (đã implement)                                          |
| **Design reference** | `03-Design/ui_prototype/src/routes/sales/` (React+TS+Tailwind, KHÔNG phải code thật — chỉ dùng để lấy field/UX reference) |

> ## ⚠ HIỆN TRẠNG CODE (2026-07-29)
> Trang Sales thực tế (`src/features/booking/pages/sales/`): `BookingQueuePage`, `BookingDetailPage`, `CreateOfflineBookingPage`, `CreateProposalPage`, `UploadContractPage`, `SubmitApprovalPage`. **Không có** `SalesPerformancePage`/`ProposalDetailPage` (proposal xem trong tab của `BookingDetailPage`; performance chưa implement).
> **Vòng đời hợp đồng đã đổi (ADR-ALT-02 — xem EDS-000 banner + EDS-001 §6.3):** `SubmitApprovalPage` gọi **`PATCH /contracts/:id/submit-review`** (gửi TM duyệt NỘI DUNG trước ký), KHÔNG phải `/submit`. Sau khi duyệt + đính scan → **Sales tự `PATCH /contracts/:id/finalize`** để xác nhận tour (không cần TM `confirm`). `ContractStatus` = `DRAFT/PENDING_REVIEW/APPROVED_FOR_SIGNING/SIGNED/REJECTED`. Có thêm `PATCH /contracts/:id/clauses` (sửa câu chữ) + `GET /contracts/:id/export` (xuất .doc). Permission dùng `hasAuthority('BOOKING_MANAGE'/'CONTRACT_MANAGE')`. `BookingStatus` 9 giá trị (thêm `ONGOING`, bỏ `CONTRACT_UPLOADED/CONTRACT_APPROVED`). Các mục §2/§4 dưới đây giữ nguyên làm lịch sử UX.

> Stack thật của `ventourkid-web`: **React 19, MUI + Tailwind, react-hook-form + zod, react-router-dom v7, plain JS/JSX** (không phải TypeScript, không phải React 18/MUI v5/Redux như tài liệu cũ đã xoá từng ghi sai). API calls qua `core/network/axiosClient`, unwrap `response.data?.data`. Route guard qua `<AccessRoute roles=[...] permissions=[...]>`.

> **⚠ SUPERSEDED (2026-07-02, sau khi tài liệu này Approved) — UI đã được redesign, KHÔNG dùng MUI cho feature booking nữa.** Theo yêu cầu bổ sung "thiết kế lại UI theo `03-Design/ui_prototype`, không dùng UI cũ", toàn bộ trang booking đã được viết lại bằng Tailwind v4 + bộ component dùng chung port từ `ui_prototype` (`src/shared/components/ui/{Button,Card,PageHeader,StatusPill,EmptyState,DataTable,Tabs,FilterBar}.jsx`, TSX→JSX). `DashboardLayout` (shell MUI) giữ nguyên — chỉ nội dung trang đổi. Hệ quả cụ thể so với §2/§3 dưới đây (giữ nguyên để tham khảo ý định UX ban đầu, KHÔNG còn đúng chi tiết implementation):
> - `BookingStatusPill.jsx` (MUI Chip riêng cho booking) **không tồn tại** — thay bằng `shared/components/ui/StatusPill.jsx` dùng chung toàn app.
> - Route thật (xem `src/app/router.jsx`): `/sales/bookings` (`BookingQueuePage`), `/sales/bookings/:id` (`BookingDetailPage`), `/sales/bookings/:id/proposal/new` (`CreateProposalPage`), `/sales/bookings/:id/contract/upload` (`UploadContractPage`), `/sales/contracts/:contractId/submit` (`SubmitApprovalPage`). Không có `/sales/performance`/`SalesPerformancePage` (UC-SAL-07 chưa implement — xem EDS-001 §8.1).
> - Cấu trúc thư mục thật: `src/features/booking/{api/bookingApi.js, schemas/bookingSchemas.js, constants.js, pages/sales/*.jsx}` — không có thư mục `components/`/`hooks/` riêng cho Sales như §3 mô tả.

---

## 1. Phạm vi vai trò Sales Staff

| Use Case                                 | Màn hình                                  |
| ---------------------------------------- | ------------------------------------------- |
| UC-SAL-02 View Assigned Booking Request  | `BookingQueuePage`                        |
| UC-SAL-03 Update Booking Request (claim) | `BookingDetailPage` (action trong header) |
| UC-SAL-04 Create Proposal or Quotation   | `CreateProposalPage`                      |
| UC-SAL-05 Upload Contract                | `UploadContractPage`                      |
| UC-SAL-06 Submit Contract for Approval   | `SubmitApprovalPage`                      |
| UC-SAL-07 Track Sales Performance        | `SalesPerformancePage`                    |

## 2. Route Table (đề xuất cho `ventourkid-web`, khớp mẫu `/tour-requests` hiện có)

| Path                                    | Component                | Permission Guard                            |
| --------------------------------------- | ------------------------ | ------------------------------------------- |
| `/sales/bookings`                     | `BookingQueuePage`     | `BOOKING_VIEW_OWN` + role `SALES_STAFF` |
| `/sales/bookings/:id`                 | `BookingDetailPage`    | `BOOKING_VIEW_OWN`                        |
| `/sales/bookings/:id/proposal/new`    | `CreateProposalPage`   | `PROPOSAL_MANAGE`                         |
| `/sales/bookings/:id/proposal`        | `ProposalDetailPage`   | `BOOKING_VIEW_OWN`                        |
| `/sales/bookings/:id/contract/upload` | `UploadContractPage`   | `CONTRACT_MANAGE`                         |
| `/sales/bookings/:id/contract/submit` | `SubmitApprovalPage`   | `CONTRACT_MANAGE`                         |
| `/sales/performance`                  | `SalesPerformancePage` | `BOOKING_VIEW_OWN`                        |

> Route thực tế trong `ventourkid-web` hiện tại chỉ có placeholder `/tour-requests`, `/tour-requests/new` — cần thay bằng namespace `/sales/bookings/*` ở trên khi implement, cập nhật `src/app/router.jsx`.

## 3. Cấu trúc thư mục đề xuất

```
src/features/booking/
├── api/bookingApi.js         # getBookings, getBookingById, createProposal, uploadContract, submitApproval...
├── components/
│   ├── BookingStatusPill.jsx # map 10 status (EDS-000) → label/màu MUI Chip — thay StatusPill của prototype
│   ├── BookingTable.jsx
│   └── ProposalSummaryCard.jsx
├── hooks/useBookings.js, useBookingDetail.js
├── pages/
│   ├── BookingQueuePage.jsx, BookingDetailPage.jsx
│   ├── CreateProposalPage.jsx, ProposalDetailPage.jsx
│   ├── UploadContractPage.jsx, SubmitApprovalPage.jsx
│   └── SalesPerformancePage.jsx
├── schemas/proposalSchema.js  # zod schema — validate BR-09
├── store/bookingStore.js      # Zustand — filter/sort state cho BookingQueuePage
└── types/                     # JSDoc typedefs (dự án dùng JS, không TS)
```

## 4. Đặc tả màn hình

### 4.1. `BookingQueuePage` (`/sales/bookings`)

**Bảng** (cột theo `BookingQueue.tsx` prototype): Mã booking, Trường, Gói tour, Số HS, Ngày tour, Trạng thái (`BookingStatusPill`).
**Filter:** status select — **PHẢI cho phép lọc đủ 10 giá trị** (EDS-000 §Domain), không giới hạn 4 giá trị như prototype hiện tại (`PENDING, IN_CONSULTATION, PROPOSAL_SENT, CONFIRMED`) — đây là **gap đã ghi nhận**, prototype chưa cover hết BR-117.
**Data source:** `GET /api/v1/bookings?assignedToMe=true` (BR-49 — chỉ booking được assign).

### 4.2. `BookingDetailPage` (`/sales/bookings/:id`)

Tabs: Thông tin | Đề xuất | Hợp đồng | Lịch sử (bỏ tab "Danh sách HS" khỏi phạm vi Sales — roster thuộc module riêng, xem EDS-000 §Phạm vi).

- Header: `BookingStatusPill` + nút hành động theo status:
  - `status === 'PENDING'` → nút "Nhận xử lý" (gọi `PATCH /bookings/:id/claim`)
  - `status === 'PENDING' | 'IN_CONSULTATION'` (không có proposal active) → CTA "Tạo đề xuất" → `CreateProposalPage`
  - `status === 'ACCEPTED'` → CTA "Upload hợp đồng" → `UploadContractPage` (⚠ prototype hiện show nút này luôn bất kể status — **PHẢI gate theo `status==='ACCEPTED'`, đây là bug cần sửa so với prototype**, khớp BR-11 "contract chỉ upload sau khi proposal accepted")
- Tab "Lịch sử": render `GET /bookings/:id/history` (BookingStatusHistory, BR-118) dạng timeline, khớp mockup `SCH-06`.

### 4.3. `CreateProposalPage` (`/sales/bookings/:id/proposal/new`)

Form fields (theo `CreateProposal.tsx` prototype + BR-09, dùng react-hook-form + zod):

| Field                                                              | Type                                      | Validation (zod, BR-09)                   |
| ------------------------------------------------------------------ | ----------------------------------------- | ----------------------------------------- |
| `pricePerStudent`                                                | number input                              | `.positive()`, required                 |
| `depositAmount`                                                  | number input                              | `.positive()`, required                 |
| `paymentDueDate`                                                 | date picker                               | required,`>= today`                     |
| `proposalValidUntil`                                             | select (7 ngày / 14 ngày / custom date) | required                                  |
| `paymentTerms`                                                   | textarea                                  | required,`.min(1)`                      |
| `numberOfStudents`, `numberOfTourGuides`, `numberOfTrackers` | number input                              | `numberOfStudents` required `.min(1)` |

Hint hiển thị (giữ nguyên từ prototype): "Chỉ 1 đề xuất active tại một thời điểm cho mỗi booking (BR-10)." Submit → `POST /bookings/:id/versions` → điều hướng `ProposalDetailPage`. Xử lý lỗi `BKG_PROPOSAL_ALREADY_ACTIVE` (409) bằng toast + disable form.

> **Amendment 2026-07-19 (ADR-BOOKING-service-line-items)** — bổ sung 3 khối vào form (cạnh khối "Phương tiện (nhiều loại xe)" đã có):
> - **Số người lớn đi kèm** (`accompanyingAdultsCount`, number, default 0) — "miễn phí N phụ huynh/cô giáo"; hint "tính vào sức chứa xe".
> - **Lịch trình** (`itineraryItems`): ngoài chọn/tạo activity + giờ, thêm `title`/`description`/`sortOrder` (align tour package). Khi vào từ package (prefill qua `GET .../proposal-template` → `ProposalTemplateResponse`), giữ nguyên title/description/sort_order; giờ map theo `desiredTourDate` (không để `Instant.now()`).
> - **Dịch vụ bao gồm/không bao gồm** (`serviceItems`): bảng động — mỗi dòng: **chọn từ catalog** (autocomplete `GET /service-item-catalog?status=ACTIVE`) hoặc **gõ custom**; cột: tên · category (select) · unit · số lượng · đơn giá (bỏ trống = bao gồm/miễn phí) · toggle **Bao gồm/Loại trừ** · toggle **Cần chuẩn bị (ops_relevant)** · ghi chú/điều kiện. Nhóm hiển thị "Bao gồm" / "Không bao gồm" (như ĐIỀU 3 hợp đồng). Dòng `ops_relevant` → sẽ tự thành việc chuẩn bị bên vận hành (thông tin cho Sale).

### 4.4. `UploadContractPage` → `SubmitApprovalPage`

> **⚠ SUPERSEDED (2026-07-06, ADR-04 Amendment 2) — không còn chỉ là 1 dropzone.** Phát hiện khi test với DB thật: bắt buộc có file ngay từ đầu không khớp quy trình thật (sinh nội dung → in → ký tay với nhà trường → scan → đính kèm). `UploadContractPage` nay là **2 bước trên cùng 1 trang**:
> - **Bước 1:** textarea nội dung hợp đồng (để trống → backend tự sinh từ `BookingVersion`/`Booking`) → nút "Tạo hợp đồng nháp" → `POST /booking-versions/:id/contracts` (JSON `{contractTemplateId?, content?}`, **không phải multipart**) → hiện `content` trả về + nút "In hợp đồng" (`window.print()`).
> - **Bước 2** (chỉ hiện sau khi có draft): dropzone PDF max 10MB (giữ nguyên hành vi cũ, khớp BR-61) → nút "Đính kèm & tiếp tục" → `PATCH /contracts/:id/signed-file` (multipart) → điều hướng `SubmitApprovalPage`. Gọi lại được nhiều lần khi còn DRAFT (redo scan lỗi) — lỗi `BKG_CONTRACT_INVALID_FILE_TYPE`/`BKG_CONTRACT_NOT_DRAFT` hiển thị qua toast.
>
> `SubmitApprovalPage` không đổi: hiển thị `contract.id` + nút "Gửi cho Tour Manager" → `PATCH /contracts/:id/submit`. Note giữ nguyên: "Sales Staff không thể tự duyệt hợp đồng (BR-12)."

### 4.5. `SalesPerformancePage`

StatCards (giữ nguyên từ prototype): Booking xử lý, Hợp đồng chốt, Tỷ lệ chốt, Doanh thu quy đổi + bar chart theo tháng. Data: `GET /bookings/performance` (BR-49 — chỉ dữ liệu của chính Sales Staff đó, trừ khi role `TOUR_MANAGER`/`ADMIN` xem toàn bộ).

## 5. Ghi chú khoảng trống Prototype-vs-Spec (BẮT BUỘC xử lý khi implement)

- Prototype's `STATUS_TONE` map có `ACCEPTED` và `CONTRACT_APPROVED` nhưng **không có mock data nào dùng 2 giá trị này** — `BookingStatusPill` mới PHẢI hỗ trợ đủ 10 status theo EDS-000, không chỉ những gì đã thấy trong mock.
- `BookingDetail.tsx` prototype hiện KHÔNG gate nút "Upload hợp đồng" theo status — implementation thật PHẢI gate theo `status === 'ACCEPTED'` (§4.2).

---

*EDS-002 Frontend (Sales) v1.0 — tạo 2026-07-02.*
