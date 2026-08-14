# KTBMS-BOOKING-ALT-EDS-002 — Frontend Spec: Sales Staff (+ Tour Manager phần duyệt)

| Field | Value |
| --- | --- |
| **Document ID** | `KTBMS-BOOKING-ALT-EDS-002` |
| **Parent** | `KTBMS-BOOKING-ALT-EDS-000_Overview.md` |
| **Version** | `1.0` |
| **Date** | `2026-07-29` |
| **Status** | ✅ **IMPLEMENTED** — UI luồng hợp đồng chính (`pages/sales/UploadContractPage`+`SubmitApprovalPage`, `pages/tourManager/*`). |
| **Spec backend** | `KTBMS-BOOKING-ALT-EDS-001_Backend.md` |
| **Extends** | `KTBMS-BOOKING-EDS-002/004` — chỉ mô tả delta; toàn bộ text UI tiếng Việt, "chuyến tham quan" thay cho "tour" (quy ước 2026-07-09) |

---

## 1. Màn hình mới — Sales

### 1.1 Tạo booking OFFLINE — `/sales/bookings/new` (route mới)

- **Bước 1 — Chọn trường:** ô search gọi `GET /managed-schools?query=` (chọn-trước-tạo-sau, chống trùng). Không thấy → nút **"Tạo trường mới"** mở block inline (đúng pattern tạo điểm đến inline trong `CreateProposalPage`): tên trường*, địa chỉ*, SĐT trường*, email; + người liên hệ: họ tên*, chức vụ*, SĐT*, email. Submit `POST /managed-schools`; 409 trùng dedupe → hiện trường có sẵn kèm nút "Dùng trường này".
- **Bước 2 — Thông tin booking:** như form school-rep hiện tại (số học sinh*, khối lớp*, ngày chuyến tham quan dự kiến*, yêu cầu đặc biệt) + ẩn `channel=OFFLINE`. Ô số: `onWheel` blur (quy ước hiện hành).
- Submit → `POST /bookings` → điều hướng `/sales/bookings/{id}`. Booking thuộc về sale tạo, không round-robin, không có nút "Từ chối" (decline chỉ dành cho booking ONLINE được phân).

### 1.2 Ghi nhận trường từ chối — trong `/sales/bookings/:id` (sửa)

- Booking OFFLINE + đang `PROPOSAL_SENT`: tab Đề xuất thêm nút **"Ghi nhận trường từ chối"** → mở textarea **lý do (bắt buộc)** → `PATCH /bookings/{id}/record-rejection` → toast + reload (version thành "Đã từ chối", hiện nút "Tạo đề xuất mới" như luồng hiện có).
- KHÔNG có nút "Ghi nhận trường đồng ý" — chấp nhận đi qua hợp đồng ký (hiển thị hint: *"Trường đồng ý? Chuyển sang tạo hợp đồng — bản ký + đóng dấu chính là xác nhận chấp nhận."*).

## 2. Màn hình sửa — Sales

### 2.1 Chi tiết booking `/sales/bookings/:id`

- Header thêm **badge kênh**: `OFFLINE — Trường không dùng hệ thống` (tone warning) / không badge cho ONLINE.
- Tab Thông tin thêm khối "Người liên hệ phía trường" (fullName, positionTitle, phone, email từ profile) — đặc biệt quan trọng với OFFLINE.

### 2.2 Luồng hợp đồng `/sales/bookings/:id/contract/*` (rework theo vòng đời mới)

Stepper 4 bước thay 2 bước hiện tại:

| Bước | UI | API |
| --- | --- | --- |
| 1. Soạn | Danh sách clause từ template (heading đậm + body); clause `editable=true` sửa được (Phase 2 — Phase 1 read-only); biến số hiển thị đã merge, chỉnh qua đề xuất chứ không sửa tay | `POST /booking-versions/{id}/contracts` |
| 2. Duyệt | Nút "Gửi duyệt" → nếu auto-approve: nhảy thẳng bước 3 kèm toast "Hợp đồng khớp mẫu chuẩn — duyệt tự động"; nếu cần duyệt: trạng thái "Chờ Quản lý chuyến tham quan duyệt" (chỉ đọc), TM từ chối → quay bước 1 kèm lý do | `PATCH /contracts/{id}/submit-review` |
| 3. Ký | Nút **"Xuất file Word"** (gọi `GET /contracts/{id}/export` — thay logic build file phía FE hiện tại); upload bản scan PDF ≤10MB (disabled đến khi APPROVED_FOR_SIGNING) | `PATCH /contracts/{id}/signed-file` |
| 4. Hoàn tất | Nút "Hoàn tất & xác nhận chuyến tham quan" (yêu cầu SIGNED); OFFLINE: giải thích "bản ký = trường chấp nhận đề xuất" | `PATCH /contracts/{id}/finalize` |

## 3. Màn hình sửa — Tour Manager (`/tour-manager/contracts`)

- Đổi ngữ nghĩa: danh sách lấy `status=PENDING_REVIEW` — đây là **duyệt nội dung TRƯỚC ký** (chưa có file scan).
- Màn review: render clause list, **highlight clause lệch template** (`deviatedClauseIndexes` từ API — nền vàng + badge "Khác mẫu chuẩn"), hiện lý do vào hàng duyệt (lệch mẫu / vượt ngưỡng / kênh OFFLINE). Duyệt → APPROVED_FOR_SIGNING; Từ chối → về DRAFT kèm lý do bắt buộc.
- Bỏ khối "Xem file đã ký" ở màn duyệt (chưa tồn tại ở bước này); file ký xem ở chi tiết hợp đồng sau SIGNED.

## 4. Màn hình mới Phase 2 — Quản lý template (`/management/contract-templates`)

- Danh sách template + version + status; xem clause; "Tạo phiên bản mới" (copy version hiện tại); editor clause (heading/body/editable/required, kéo thứ tự); validate placeholder catalog client-side trước khi lưu; Activate/Retire.
- Gate bằng permission (`CONTRACT_TEMPLATE_MANAGE`) theo pattern AccessRoute hiện có.

## 5. API client (`bookingApi.js`) — delta

`createBooking(payload)` (thêm channel), `searchManagedSchools(query)`, `createManagedSchool(payload)`, `recordRejection(bookingId, reason)`, `submitContractReview(contractId)`, `exportContract(contractId)` (tải blob), sửa `attachSignedFile` (điều kiện mới), giữ `finalizeContract`. Bỏ `handleExportWord` tự build file trong `UploadContractPage`.

## 6. Ràng buộc UI chung

- Mọi ô nhập số: `onWheel` blur. Mọi text mới: tiếng Việt, "chuyến tham quan". Toast lỗi đọc `error.message` từ envelope (unwrap sẵn có).
- Empty state OFFLINE queue không đổi (booking OFFLINE cũng nằm trong "Danh sách booking" của sale — phân biệt bằng badge kênh + cột kênh mới trong bảng).
