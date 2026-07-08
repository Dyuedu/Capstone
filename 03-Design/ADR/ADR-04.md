# ADR-04: Contract Approval Workflow — hợp đồng gắn với BookingVersion, phê duyệt bắt buộc bởi Tour Manager

| Trường | Nội dung |
|---|---|
| **ID** | ADR-04 |
| **Tiêu đề** | Contract lifecycle độc lập với Booking status; Tour Manager là actor duy nhất được phê duyệt; contract dùng template + file scan đã ký |
| **Trạng thái** | Accepted |
| **Ngày** | 2026-07-02 |
| **Tác giả** | Nhóm kiến trúc – SEP490 G70 |
| **Context tags** | #contract #approval #tour-manager #file-upload |
| **US References** | `UC-SAL-05`, `UC-SAL-06`, `UC-TM-07` |
| **BR References** | `BR-11`, `BR-12`, `BR-13`, `BR-61` |
| **Tài liệu tham chiếu** | `02-Requirement/erd_v0.drawio.html` (`contracts`, `contract_templates`), `02-Requirement/business_rule.md` (BR-11, BR-12, BR-13, BR-61), `03-Design/workflows/workflow_booking.md` (Phase 4-5), `03-Design/ui_prototype/src/routes/sales/pages/UploadContract.tsx`, `SubmitApproval.tsx`, `03-Design/ui_prototype/src/routes/tour-manager/pages/PendingContracts.tsx`, `ContractReview.tsx`, `ConfirmTourInstance.tsx` |

---

## 1. Bối cảnh (Context)

BR-11: *"A contract document must be uploaded before a Booking Request can be submitted for approval and converted to a confirmed Tour Instance."* BR-12: *"Contract approval must be performed by an authorized Tour Manager. Sales Staff cannot self-approve their own contracts."* BR-13: *"A Tour Instance can only be confirmed by the Tour Manager after: the proposal is accepted by the school, the contract is approved, and required prerequisites are met."*

ERD (`erd_v0.drawio.html`) định nghĩa `contracts` với các cột: `id, booking_version_id, content, signed_image_url, status, created_at, updated_at`, và một bảng `contract_templates: id, name, content` riêng biệt. `signed_image_url` cho thấy hợp đồng được xử lý ở dạng **file scan đã ký tay** (ảnh/PDF upload lên storage ngoài, theo BR-61: *"All uploaded files ... must be stored in the approved external storage service (Cloudinary/S3)"*), KHÔNG phải chữ ký số/digital signature workflow. `ui_prototype` xác nhận đúng luồng này: `UploadContract.tsx` là màn hình dropzone (PDF, tối đa 10MB) — không có bước "ký điện tử" nào trong prototype.

Prototype tách biệt rõ 2 hành động của Sales Staff (`UploadContract.tsx` rồi `SubmitApproval.tsx` — 2 màn hình khác nhau, nối bằng nút "Tiếp tục"), và 2 hành động của Tour Manager (`ContractReview.tsx` duyệt/từ chối, rồi `ConfirmTourInstance.tsx` xác nhận tour riêng biệt sau khi hợp đồng đã approved). Đây là cơ sở để tách rõ 2 quyết định kiến trúc: (1) Contract có lifecycle/status riêng, độc lập với `Booking.status`; (2) "duyệt hợp đồng" và "xác nhận tour" là 2 transition riêng biệt của `Booking.status` (đã quyết định trong ADR-03), không gộp làm một.

## 2. Vấn đề cần quyết định (Decision Drivers)

- Ngăn Sales Staff tự duyệt hợp đồng của chính mình (BR-12) — bắt buộc phải có actor thứ hai (Tour Manager) trong luồng.
- Hỗ trợ hợp đồng dạng file scan đã ký ngoài hệ thống (không phải chữ ký số) — khớp với cột `signed_image_url` trong ERD và UI dropzone của prototype.
- Cho phép Tour Manager từ chối hợp đồng và yêu cầu Sales Staff upload lại, mà không làm mất `Booking.status = ACCEPTED` đã đạt được (không muốn School Rep phải duyệt lại proposal chỉ vì hợp đồng bị từ chối).
- Hỗ trợ tái sử dụng nội dung hợp đồng chuẩn qua `contract_templates` (giảm lỗi nhập tay, đồng bộ điều khoản pháp lý).

## 3. Các phương án đã xem xét (Options Considered)

| Phương án | Mô tả | Ưu điểm | Nhược điểm |
|---|---|---|---|
| A | Không có `Contract.status` riêng — coi `Booking.status = CONTRACT_UPLOADED/CONTRACT_APPROVED` là đủ để biểu diễn trạng thái hợp đồng | Ít bảng hơn | Không biểu diễn được `REJECTED` (vì reject quay `Booking.status` về `ACCEPTED`, thông tin "hợp đồng vừa bị từ chối vì sao" sẽ mất nếu không có field riêng trên Contract); không hỗ trợ multiple contract attempts (upload lại sau khi bị reject) có lịch sử riêng |
| B (chọn) | `Contract` có `status` riêng (`DRAFT → SUBMITTED → APPROVED / REJECTED`) độc lập với `Booking.status`; mỗi lần Sales Staff upload lại sau khi bị từ chối tạo một `Contract` record mới (không update lại record cũ) | Giữ đầy đủ lịch sử mọi lần upload hợp đồng kể cả bị từ chối; `rejectionReason` + `reviewedByTourManagerProfileId` + `reviewedAt` lưu trên đúng record bị từ chối, không lẫn với lần upload mới | Cần 1 index đảm bảo tối đa 1 Contract "active" (status ≠ REJECTED) per `booking_version_id` tại một thời điểm |
| C | Digital signature / e-signature integration (DocuSign-style) | Chuẩn hoá pháp lý cao hơn | Không khớp với ERD (`signed_image_url` là ảnh scan, không phải signature envelope) và vượt quá phạm vi MVP capstone — không có hạ tầng tích hợp e-signature trong tech stack hiện tại |

## 4. Quyết định (Decision)

**Chọn Phương án B.**

- `Contract.status` ∈ `{DRAFT, SUBMITTED, APPROVED, REJECTED}` — độc lập với `Booking.status` (ADR-03).
  - `DRAFT`: vừa upload xong (`UploadContract.tsx` → `POST /contracts`), chưa gửi duyệt.
  - `SUBMITTED`: Sales Staff bấm "Gửi cho Tour Manager" (`SubmitApproval.tsx` → `PATCH /contracts/:id/submit`) → đồng thời `Booking.status → CONTRACT_UPLOADED` (ADR-03).
  - `APPROVED` / `REJECTED`: do Tour Manager set qua `PATCH /contracts/:id/approve` hoặc `/reject` (BR-12) → tương ứng `Booking.status → CONTRACT_APPROVED` hoặc quay lại `ACCEPTED` (ADR-03).
- Ràng buộc: tối đa 1 `Contract` có `status ∈ {DRAFT, SUBMITTED, APPROVED}` (tức "đang active") cho mỗi `booking_version_id` — thực thi ở service layer bằng `existsByBookingVersion_IdAndStatusIn(...)` trước khi tạo mới. Contract `REJECTED` không tính là active, cho phép Sales Staff tạo Contract mới (lần upload kế tiếp).
- `Contract.contractTemplateId` (nullable FK tới `ContractTemplate`) — nếu Sales Staff chọn từ template, `content` được copy từ `ContractTemplate.content` làm điểm khởi đầu; `signedImageUrl` luôn bắt buộc khi chuyển `DRAFT → SUBMITTED` (không thể submit duyệt nếu chưa có file scan đã ký, theo BR-11).
- Chỉ role `TOUR_MANAGER` được phép gọi `approve`/`reject` (BR-12) — enforce qua Authorization Matrix (EDS §16), KHÔNG dựa vào việc `reviewedByTourManagerProfileId != uploadedBySalesProfileId` (không đủ, vì 2 Tour Manager khác nhau vẫn không được là cùng 1 Sales Staff tự tạo tài khoản duyệt).
- `confirmTourInstance` (BR-13, → `Booking.status = CONFIRMED`) là một transition RIÊNG do Tour Manager thực hiện SAU KHI Contract đã `APPROVED`, không tự động confirm ngay khi approve — khớp với 2 màn hình riêng biệt trong prototype (`ContractReview.tsx` rồi `ConfirmTourInstance.tsx`).

## 5. Lý do (Rationale)

Tách `Contract.status` khỏi `Booking.status` là cách duy nhất giữ được đầy đủ lịch sử các lần hợp đồng bị từ chối (cần cho Sales Staff biết lý do để sửa và upload lại) mà không làm state machine của Booking (ADR-03) phức tạp thêm bằng cách nhồi thêm sub-state. Việc giữ `confirmTourInstance` là bước riêng (thay vì tự động sau khi approve) khớp với thiết kế UI đã có trong prototype và cho Tour Manager một điểm kiểm tra cuối cùng (checklist trong `ConfirmTourInstance.tsx`: proposal accepted, contract approved, số học sinh khớp, các điều kiện tiên quyết khác) trước khi thực sự tạo Tour Instance.

## 6. Hệ quả (Consequences)

**Positive:**
- Lý do từ chối hợp đồng (`rejectionReason`) được lưu vết đầy đủ, hỗ trợ Sales Staff sửa đúng vấn đề khi upload lại.
- Việc tách "approve contract" và "confirm tour instance" thành 2 hành động của Tour Manager cho phép audit rõ ràng 2 quyết định khác nhau (BR-12 vs BR-13), thay vì gộp làm một hành động mơ hồ.

**Negative (trade-offs accepted):**
- Nhiều bước hơn cho Tour Manager (2 lần thao tác thay vì 1) — chấp nhận được vì đúng với UX đã thiết kế trong `ui_prototype` và đúng với ngôn ngữ tách biệt của BR-12/BR-13.
- Cần thêm 1 unique-active-index cho `Contract` (tương tự Contract trong tài liệu cũ đã xoá, nhưng nay theo `booking_version_id` thay vì `booking_id`).

**Risks:**
- `contract_templates.content` và cơ chế "áp dụng template" chưa được đặc tả chi tiết ở mức UI (không có màn hình chọn template nào được tìm thấy trong `ui_prototype`) — cần xác nhận thêm với UI/UX team trước khi implement full CRUD cho `ContractTemplate`; MVP có thể chỉ cần 1 template mặc định.
- UC-PAY-01~04 (Invoice/Payment, dựa trên bảng `transaction` trong ERD với `contract_id` FK) hiện chưa có màn hình prototype nào (đã xác nhận qua khảo sát `ui_prototype`) — đặc tả trong EDS-001 (Backend) ở mức "preliminary", cần review lại khi có thiết kế UI.

**Compliance Impact:** File hợp đồng chứa thông tin trường học — phân loại `Confidential`, phải lưu trên storage ngoài theo BR-61 (Cloudinary/S3), không lưu binary trong DB.

**Decisions unlocked:** Không có ADR tiếp theo trực tiếp phụ thuộc; EDS-001 (Backend) hiện thực hoá đầy đủ 3 ADR này thành entity/API cụ thể.

---

## §AI Prompt Constraint ⭐ CASE 2.0 — BẮT BUỘC

```
Theo ADR-04:
1. PHẢI tạo Contract.status độc lập với Booking.status (DRAFT/SUBMITTED/APPROVED/REJECTED) — KHÔNG được suy luận trạng thái hợp đồng chỉ từ Booking.status.
2. KHÔNG được cho phép chuyển Contract từ DRAFT sang SUBMITTED nếu signedImageUrl null/rỗng (BR-11) — validate ở service layer trước khi transition.
3. PHẢI dùng Authorization Matrix (EDS §16) để chặn endpoint approve/reject contract — chỉ role TOUR_MANAGER, KHÔNG dùng so sánh actorId != uploaderId làm cơ chế chặn chính (không đủ theo BR-12).
4. confirmTourInstance PHẢI là API/action riêng biệt (KHÔNG tự động trigger ngay sau approveContract) — chỉ gọi được khi Contract liên kết với BookingVersion active của Booking đó có status = APPROVED.
5. File hợp đồng (signedImageUrl) PHẢI lưu qua external storage service (Cloudinary/S3 theo BR-61) — KHÔNG lưu binary trong PostgreSQL.
```

---

## Amendment (2026-07-02, khi implement) — `signedImageUrl` → `signedDocumentId`

Quyết định ở §4 vẫn giữ nguyên (Contract dùng file scan đã ký, lưu external storage theo BR-61). Chỉ **cơ chế lưu tham chiếu file thay đổi**: cột `signedImageUrl: String` (URL trực tiếp) được thay bằng `signedDocumentId: UUID` — FK tới bảng `DocumentMetadata` của feature `identity`, tái sử dụng đúng pattern lưu trữ đã có sẵn trong codebase (`ProofDocumentStorageService`/`AwsS3ProofDocumentStorageService`, feature `schoolregistration`, S3 key prefix `booking-contracts/`).

**Lý do:** file lưu trên S3 qua **presigned URL có thời hạn 15 phút**. Nếu lưu thẳng URL vào cột `signedImageUrl`, URL sẽ hỏng (403/expired) ngay khi ai đó mở lại Contract sau 15 phút kể từ lúc upload — không phù hợp với vòng đời thực tế của một Contract (có thể được xem lại nhiều ngày sau khi Tour Manager duyệt). Lưu `documentId` ổn định, sinh presigned URL mới mỗi lần cần hiển thị/tải file, giải quyết triệt để vấn đề hết hạn mà không đổi ý định kiến trúc ban đầu của ADR này.

Không phát sinh ADR mới vì đây là chi tiết triển khai (storage reference mechanism), không phải quyết định kiến trúc mới; đã cập nhật đồng bộ tại `04-Implement/booking/KTBMS-BOOKING-EDS-001_Backend.md` §5.2.1, §8.2, §9.

---

## Amendment 2 (2026-07-06, sau khi test thật) — tách `upload()` thành `createDraft()` + `attachSignedFile()`

**Phát hiện khi test với DB thật:** implementation ban đầu của endpoint `POST /booking-versions/:id/contracts` **bắt buộc phải có file PDF đã ký ngay từ đầu** mới tạo được `Contract` — tham số `contractTemplateId` được nhận nhưng không dùng, field `content` không bao giờ được set. Điều này **mâu thuẫn với chính mục tiêu §1 của ADR này và với ERD** (cả `erd_v0.drawio.html` lẫn `erd_v1.drawio.html` đều model `contracts.content` tách biệt với `contracts.signed_image_url`/`signedDocumentId`) — quy trình thật của Sales Staff là: **sinh nội dung hợp đồng từ thông tin booking/đề xuất đã chấp nhận → in ra → mang đi ký tay với nhà trường → scan → đính kèm bản đã ký**, tức file chỉ xuất hiện ở BƯỚC SAU, không phải cùng lúc tạo Contract. Bản thân `submit()` vẫn giữ nguyên check BR-11 (`signedDocumentId == null → BKG_CONTRACT_MISSING_FILE`) từ đầu — dấu vết cho thấy thiết kế gốc đã dự tính đúng trạng thái "Contract DRAFT chưa có file", chỉ là `upload()` chưa từng cho phép trạng thái đó tồn tại.

**Thêm phát hiện:** `AwsS3ContractStorageService.generatePresignedGetUrl()` tồn tại từ đầu nhưng **chưa từng được gọi ở đâu** — file lên S3 thành công nhưng không có endpoint/field nào trả URL xem file về cho frontend; `ContractReviewPage.tsx` (Tour Manager) chỉ có khung xem trước PDF dạng placeholder tĩnh (giữ nguyên từ `ui_prototype`, chưa nối logic thật).

**Quyết định sửa (không đổi ý định kiến trúc §4, chỉ tách lại API thành đúng 2 bước theo ERD):**
1. `POST /booking-versions/:id/contracts` đổi từ `multipart/form-data` bắt buộc file → nhận JSON `{contractTemplateId?, content?}`, tạo `Contract` DRAFT **không cần file**. Nội dung ưu tiên: `contractTemplateId` (copy `ContractTemplate.content`) → `content` tường minh do Sales Staff nhập → tự sinh từ `BookingVersion`/`Booking` (số học sinh, đơn giá, hạn thanh toán...) nếu cả 2 đều thiếu.
2. Thêm `PATCH /contracts/:id/signed-file` (multipart) — đính kèm/thay `signedDocumentId` cho một Contract đang ở DRAFT; gọi được nhiều lần (redo scan lỗi) trước khi `submit()`. Mã lỗi mới: `BKG_CONTRACT_NOT_DRAFT` (409) nếu gọi khi Contract không còn DRAFT.
3. `ContractResponse` bổ sung `content` và `signedFileUrl` (sinh mới mỗi lần đọc qua `generatePresignedGetUrl()`, không lưu — vẫn giữ đúng lý do hết hạn 15 phút ở Amendment 1); `findById()`/`findByStatus()` đã có `@Transactional(readOnly = true)` cần thiết cho việc này (xem mục riêng bên dưới).
4. Thêm `ContractTemplateRepository` (trước đó `ContractTemplate` tồn tại trên giấy, không có repository nào cả).

**Không xây** màn hình chọn/quản lý `ContractTemplate` (CRUD, seed data) — giữ đúng ghi chú Risk gốc của ADR này ("MVP có thể chỉ cần 1 template mặc định", không có màn hình chọn template trong `ui_prototype`); `contractTemplateId` vẫn optional, nhánh tự-sinh-nội-dung là mặc định thực tế cho MVP.

**Bug liên quan phát hiện cùng lúc (đã sửa, không phải phần của amendment kiến trúc này nhưng đáng ghi lại):** `ContractServiceImpl.findById()`/`findByStatus()` thiếu `@Transactional`, khiến `toResponse()` (truy cập `contract.getBookingVersion().getBooking()` — lazy 2 tầng) ném `LazyInitializationException` ngoài môi trường test Mockito (mock không mô phỏng session Hibernate thật, nên 40+ unit test không hề bắt được lỗi này). Đã thêm `@Transactional(readOnly = true)`.

Đã cập nhật đồng bộ `KTBMS-BOOKING-EDS-001_Backend.md` §8, §9 và `KTBMS-BOOKING-TDD-001_Backend.md` §4.

---
*Tài liệu này được tạo ngày 2026-07-02, dựa trên phân tích `erd_v0.drawio.html`, `business_rule.md` BR-11/12/13, `workflow_booking.md`, và các trang `UploadContract.tsx`/`SubmitApproval.tsx`/`PendingContracts.tsx`/`ContractReview.tsx`/`ConfirmTourInstance.tsx` trong `ui_prototype` — SEP490 G70.*
