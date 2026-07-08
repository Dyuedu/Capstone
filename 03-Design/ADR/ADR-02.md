# ADR-02: Mô hình dữ liệu Booking — một bảng `bookings` + `booking_versions` (versioned proposal)

| Trường | Nội dung |
|---|---|
| **ID** | ADR-02 |
| **Tiêu đề** | Booking là entity trung tâm duy nhất; Proposal là bản ghi có version (`booking_versions`), không phải field nhúng |
| **Trạng thái** | Accepted |
| **Ngày** | 2026-07-02 |
| **Tác giả** | Nhóm kiến trúc – SEP490 G70 |
| **Context tags** | #booking #proposal #versioning #sales |
| **US References** | `UC-SCH-01`, `UC-SCH-02`, `UC-SCH-04`, `UC-SAL-01`, `UC-SAL-02`, `UC-SAL-03`, `UC-SAL-04` |
| **BR References** | `BR-02`, `BR-08`, `BR-09`, `BR-10`, `BR-112` |
| **Tài liệu tham chiếu** | `02-Requirement/erd_v0.drawio.html` (swimlane `bookings`, `booking_versions`, `booking_itinerary_items`, `booking_additional_items`), `02-Requirement/erd_v0-swimlane_booking.drawio.html`, `02-Requirement/business_rule.md` (MF02), `03-Design/workflows/workflow_booking.md` |

---

## 1. Bối cảnh (Context)

Luồng bán hàng của VentourKids bắt đầu khi School Representative (hoặc Sales Staff thay mặt) gửi một **Booking Request**, sau đó Sales Staff tư vấn và gửi một **Proposal/báo giá**. Theo BR-10, "chỉ một proposal active tại một thời điểm cho mỗi Booking Request; proposal mới thay thế proposal cũ", và theo BR-112, "proposal đã được School Rep chấp nhận thì bất biến — mọi thay đổi phải tạo phiên bản proposal mới". Điều này có nghĩa lịch sử đàm phán giá (nhiều vòng proposal bị từ chối/hết hạn rồi tạo lại) là một yêu cầu nghiệp vụ thực sự cần được lưu vết, không chỉ là "trạng thái hiện tại".

`02-Requirement/erd_v0.drawio.html` (ERD gốc, nguồn tham khảo có độ ưu tiên cao nhất theo quy ước tài liệu hoá) đã mô hình hoá đúng yêu cầu này bằng 2 bảng tách biệt:
- `bookings`: id, school_representative_id, tour_package_id, sale_staff_id, status, created_at, updated_at — đại diện cho **một** Booking Request duy nhất xuyên suốt vòng đời.
- `booking_versions`: id, booking_id, version_no, representative_full_name, representative_gender, position_title, number_of_students, number_of_tour_guides, number_of_trackers, price_per_student, status, contract_id, created_at, updated_at — đại diện cho **từng phiên bản proposal** được Sales Staff gửi.

Một bản nháp tài liệu kỹ thuật trước đây (`04-implement/booking/KTBMS-BOOKING-IMP-001` — **đã bị xoá và thay thế bởi bộ tài liệu hiện tại**) đã đề xuất mô hình khác: 2 bảng `tour_requests` + `bookings` (1-1, `tour_request_id UNIQUE`), với các field proposal (`estimated_price`, `deposit_amount`, `proposal_valid_until`, `proposal_note`) nhúng trực tiếp vào `bookings`. Mô hình này **không khớp** với ERD, không hỗ trợ được lịch sử nhiều phiên bản proposal (BR-10/BR-112 đòi hỏi), và không có entity `TourRequest` nào tồn tại trong ERD hay bất kỳ tài liệu business rule/workflow nào. ADR này chính thức bác bỏ mô hình đó và chốt lại theo ERD.

## 2. Vấn đề cần quyết định (Decision Drivers)

- **Lịch sử đàm phán (BR-10, BR-110, BR-112):** cần lưu lại từng proposal đã gửi, kể cả những proposal bị từ chối/hết hạn (VOID), để phục vụ audit và để Sales Staff/School Rep xem lại lịch sử thương lượng.
- **Bất biến của proposal đã chấp nhận (BR-112):** proposal ACCEPTED không được sửa — chỉ có thể tạo phiên bản mới. Nếu nhúng field proposal vào `bookings`, việc "sửa" sẽ ghi đè dữ liệu, vi phạm trực tiếp BR-112.
- **Một Contract gắn với một phiên bản proposal cụ thể**, không gắn với Booking nói chung — vì hợp đồng phản ánh nội dung của đúng proposal đã được chấp nhận (ERD: `contracts.booking_version_id`).
- **Khớp với ERD đã được duyệt** (`erd_v0.drawio.html`) — nguồn tham khảo có độ ưu tiên cao nhất theo yêu cầu tài liệu hoá của dự án.

## 3. Các phương án đã xem xét (Options Considered)

### Phương án A: `TourRequest` + `Booking` (1-1), proposal nhúng field trong `Booking` — **Bác bỏ**
- **Ưu điểm:** Đơn giản, ít bảng, ít JOIN.
- **Nhược điểm:** Không lưu được lịch sử nhiều phiên bản proposal → vi phạm BR-10/BR-112. Không khớp ERD. Không có entity `TourRequest` trong bất kỳ nguồn nào khác (ERD, business_rule.md, workflow_booking.md, traceability_matrix.md, ui_prototype).

### Phương án B: Một bảng `bookings` duy nhất + bảng `booking_versions` versioned (Đã chọn — khớp ERD)
- **Ưu điểm:** Khớp hoàn toàn với ERD đã duyệt. Hỗ trợ đúng ngữ nghĩa BR-10 (chỉ 1 `booking_versions` có `status = SENT` active tại một thời điểm — các version cũ chuyển `VOID`), BR-112 (version đã `ACCEPTED` không bị UPDATE, chỉ INSERT version mới). `contracts.booking_version_id` phản ánh đúng: hợp đồng ký dựa trên đúng nội dung proposal nào.
- **Nhược điểm:** Nhiều bảng hơn (`bookings`, `booking_versions`, `booking_itinerary_items`, `booking_additional_items`), cần JOIN để lấy proposal hiện hành (`WHERE booking_id = ? ORDER BY version_no DESC LIMIT 1` hoặc filter `status = 'SENT'`).

### Phương án C: Event-sourcing đầy đủ cho toàn bộ vòng đời Booking
- **Ưu điểm:** Audit trail tuyệt đối, replay được mọi trạng thái.
- **Nhược điểm:** Quá phức tạp cho quy mô MVP capstone; không có hạ tầng event store trong tech stack hiện tại (Spring Boot 3 + JPA, không có message broker). Vượt quá nhu cầu thực tế — BR-118 chỉ yêu cầu "status history log", không yêu cầu event sourcing.

## 4. Quyết định (Decision)

**Chọn Phương án B.** Booking domain gồm các entity sau (JPA, package `com.ventourkids.features.booking.entity`, khớp cấu trúc scaffold đã có sẵn `controller/dto/entity/event/mapper/repository/service`):

```
Booking (1) ──< (N) BookingVersion ──< (0..1) Contract
Booking (1) ──< (N) BookingStatusHistory   [BR-118]
BookingVersion (1) ──< (N) BookingItineraryItem
BookingVersion (1) ──< (N) BookingAdditionalItem
Contract (N) ──> (1) ContractTemplate       [optional reference]
```

- `Booking`: đại diện Booking Request. KHÔNG có field proposal nhúng.
- `BookingVersion`: đại diện một phiên bản proposal/quote. `version_no` tăng dần theo từng lần Sales Staff tạo proposal mới cho cùng một `booking_id`. Field: `numberOfStudents`, `numberOfTourGuides`, `numberOfTrackers`, `pricePerStudent`, `depositAmount`, `paymentDueDate`, `proposalValidUntil`, `paymentTerms`, `status` (`SENT`/`ACCEPTED`/`VOID`).
- Tại một thời điểm, tối đa một `BookingVersion` của cùng `booking_id` có `status = SENT` (ràng buộc ở service layer + partial unique index) — thực thi BR-10.
- `BookingVersion.status = ACCEPTED` → immutable ở tầng service (chặn mọi update ngoài transition status hợp lệ) — thực thi BR-112.
- `Contract.bookingVersionId` (không phải `bookingId`) — hợp đồng luôn gắn với đúng phiên bản proposal đã được chấp nhận.

## 5. Lý do (Rationale)

Phương án B là lựa chọn duy nhất vừa khớp với ERD đã duyệt (`erd_v0.drawio.html`, nguồn ưu tiên cao nhất theo quy ước tài liệu hoá của dự án), vừa thực thi được đúng ngữ nghĩa BR-10/BR-112 mà không cần workaround (soft-versioning giả bằng JSON snapshot, v.v.). Chi phí JOIN thêm là chấp nhận được ở quy mô tải dự kiến (~600 booking request/năm, xem NFR trong EDS).

## 6. Hệ quả (Consequences)

**Positive:**
- Lịch sử đàm phán giá được lưu đầy đủ, tự nhiên hỗ trợ tính năng "xem lịch sử proposal" (tab "Lịch sử" trong `ui_prototype/src/routes/sales/pages/BookingDetail.tsx`).
- Tách biệt rõ ràng giữa "Booking Request" (khung yêu cầu) và "Proposal" (nội dung thương lượng) giúp state machine của `Booking.status` (xem ADR-03) đơn giản, không lẫn lộn với trạng thái proposal riêng.
- Contract luôn truy vết được về đúng phiên bản proposal đã tạo ra nó.

**Negative (trade-offs accepted):**
- Truy vấn "proposal hiện hành của một booking" cần JOIN + filter thay vì đọc trực tiếp field trên `bookings`. Giảm thiểu bằng cách bổ sung repository method `findActiveVersionByBookingId()`.
- Cần ràng buộc nghiệp vụ (không chỉ DB constraint) để đảm bảo tối đa 1 `BookingVersion.status = SENT` per booking — rủi ro race condition nếu 2 request tạo proposal đồng thời. Giảm thiểu bằng `SELECT ... FOR UPDATE` hoặc optimistic locking (`@Version`) trên `Booking` khi tạo `BookingVersion` mới.

**Risks:**
- `booking_additional_items` và `booking_itinerary_items` chưa được trích xuất đầy đủ cột từ ERD trong quá trình phân tích tài liệu này — cần đối chiếu lại `erd_v0.drawio.html` (box `booking_additional_items`) khi bắt đầu implement backend, trước khi tạo entity chính thức.

**Compliance Impact:** Không áp dụng (dữ liệu trường học/booking, không phải PII nhạy cảm theo phân loại GDPR; xem `Data Classification: Confidential/Internal` trong EDS).

**Decisions unlocked (ADR tiếp theo):**
- ADR-03: Booking Status State Machine (8 trạng thái theo BR-117) và cổng phê duyệt đa actor.
- ADR-04: Contract Approval Workflow (Tour Manager, contract templates).

---

## §AI Prompt Constraint ⭐ CASE 2.0 — BẮT BUỘC

```
Theo ADR-02:
1. PHẢI tạo 2 entity riêng biệt Booking và BookingVersion — KHÔNG được nhúng field proposal (price, deposit, validUntil, note...) trực tiếp vào entity Booking.
2. KHÔNG được cho phép UPDATE một BookingVersion có status = ACCEPTED (BR-112) — mọi thay đổi proposal sau khi accepted phải là INSERT một BookingVersion mới với version_no + 1.
3. PHẢI dùng service-layer check (kết hợp optimistic locking @Version trên Booking) để đảm bảo tối đa một BookingVersion.status = SENT tồn tại per booking_id tại một thời điểm (BR-10) — không dựa vào riêng DB constraint.
4. Contract PHẢI liên kết qua bookingVersionId, KHÔNG được liên kết trực tiếp qua bookingId.
5. Layer service (không phải controller hay repository) chịu trách nhiệm validate mọi bất biến nghiệp vụ (BR-10, BR-112) trước khi gọi repository.save().
```

---
*Tài liệu này được tạo ngày 2026-07-02, dựa trên phân tích `erd_v0.drawio.html`, `business_rule.md`, `workflow_booking.md` — SEP490 G70. Thay thế mô hình `TourRequest`+`Booking` trong tài liệu `KTBMS-BOOKING-IMP-001` (đã xoá).*
