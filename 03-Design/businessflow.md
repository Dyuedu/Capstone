# Business Flow — VenTourKids (KTBMS) — Bản hợp nhất & thiết kế lại

**Project:** VentourKids (KTBMS) | **Group:** SEP490-G70
**Loại tài liệu:** Business Flow — Single Source of Truth
**Ngày:** 2026-07-17
**Trạng thái:** Proposed — chờ review nhóm (GiapPQ + các domain lead)
**Người soạn:** BA/SA audit (AI-assisted), trên cơ sở đọc toàn bộ 02-Requirement, 03-Design (ADR + workflows + screenflows), 04-Implement, và code 05-Development (ventourkid-api)

---

## 0. Mục đích, phạm vi và quy ước

### 0.1 Vì sao cần tài liệu này

Business flow của dự án hiện đang được mô tả **rải rác và mâu thuẫn** ở ít nhất 5 tầng tài liệu, mỗi tầng phản ánh một thời điểm khác nhau của thiết kế:

| Tầng                | Tài liệu                                                           | Thời điểm        | Vấn đề                                                                                                                                                          |
| -------------------- | -------------------------------------------------------------------- | ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Requirement          | SRS Report3 §2.6,`business_rule.md`, `business-flow-summary.md` | 2026-06-26/30       | 2 hệ đánh số BR trùng ID khác nội dung; SRS §2.6.1 bỏ qua giai đoạn hợp đồng; SRS §2.6.2/2.6.3 vẽ Parent nộp giấy ủy quyền — trái với EX-09 |
| Design workflows     | `workflows/workflow_*.md`                                          | 2026-06-30          | Chưa cập nhật theo ADR-ALT (duyệt hợp đồng trước ký), roster gate, parent_trip_links; khái niệm TourInstance không tồn tại trong code               |
| ADR gốc             | ADR-01..10                                                           | 2026-06-30 → 07-13 | ADR-03/04 (Accepted) đã bị ADR-ALT-02/03 sửa đáng kể nhưng chưa amendment                                                                                 |
| ADR mới + Implement | ADR-ALT-*, ADR-BOOKING-*, 04-Implement                             | 2026-07-06 → 07-13 | Phần lớn Proposed nhưng nhiều phần đã chạy trong code                                                                                                      |
| Code                 | `ventourkid-api`                                                   | hiện tại          | Nguồn phản ánh hành vi thật, nhưng chứa cả rule tạm (skip Tour Manager) và enum lệch tài liệu                                                         |

Tài liệu này **hợp nhất tất cả thành một business flow chuẩn duy nhất**, chọn phương án phù hợp nhất tại mỗi điểm mâu thuẫn (căn cứ ghi ở §8 — Decision Log), và là căn cứ để: (a) cập nhật lại `workflow_*.md`/SRS, (b) dev đối chiếu khi implement, (c) giảng viên chấm hiểu đúng nghiệp vụ.

### 0.2 Quy ước

- Tên trạng thái viết theo **enum trong code** (tiếng Anh, UPPER_SNAKE) — code là nơi duy nhất enum được thực thi.
- `BR-xx` trích theo `02-Requirement/business_rule.md` (83 rule, nhóm theo MF). Rule trong phụ lục SRS §5.1 được ghi rõ là `BR-SRS-xx` để tránh nhầm (hai hệ số trùng ID, khác nội dung — xem §8, mục Q1).
- Mốc chuẩn cho khái niệm "chuyến đi thật" (tour): **`operation_plans.id ≡ tour_id`** toàn hệ thống (theo ADR-BOOKING-roster-and-operation-plan-02). Không tồn tại entity TourInstance riêng.

---

## 1. Bức tranh tổng thể — một chuyến đi từ đầu đến cuối

Hệ thống phục vụ mô hình **trường đặt tour theo nhóm** (không phải marketplace bán lẻ cho phụ huynh). Mục tiêu trung tâm không chỉ là bán tour mà là **an toàn học sinh + kiểm soát dữ liệu nhạy cảm** (PII trẻ em, sinh trắc học, vị trí) trong toàn bộ vòng đời.

Vòng đời chia thành **7 giai đoạn**, với 2 trục chạy song song (tài chính và thông báo):

```mermaid
flowchart LR
    P0[GĐ0<br/>Khám phá &<br/>danh mục tour] --> P1[GĐ1<br/>Booking &<br/>đàm phán]
    P1 --> P2[GĐ2<br/>Hợp đồng &<br/>xác nhận]
    P2 --> P3[GĐ3<br/>Chuẩn bị vận hành:<br/>roster + ủy quyền + kế hoạch]
    P3 --> P4[GĐ4<br/>Thực địa:<br/>điểm danh, tracking,<br/>sự cố, media]
    P4 --> P5[GĐ5<br/>Đóng tour &<br/>hậu tour]
    P2 -.song song.-> F[Tài chính:<br/>invoice, cọc,<br/>tất toán, refund]
    F -.-> P5
    P5 --> P6[GĐ6<br/>Vòng đời dữ liệu:<br/>retention, anonymize, audit]
```

**Nguyên tắc xương sống** (kế thừa ADR-BOOKING-roster-and-operation-plan): *"Đề xuất cam kết SỐ LƯỢNG — Kế hoạch gán DANH TÍNH"*:

- Giai đoạn **thương mại** (GĐ1–2) chỉ làm việc với con số: 80 học sinh, 2 xe 45 chỗ, 3 HDV, giá/học sinh. **Bất biến sau ký** (BR-112).
- Giai đoạn **vận hành** (GĐ3–4) biến số thành danh tính: 78 em cụ thể (roster), xe biển số nào, HDV nào, giờ checkpoint nào. **Sống và được sửa đến sát ngày đi**, seed từ cam kết thương mại, không nhập lại tay.
- **PII học sinh chỉ vào hệ thống sau khi có quan hệ hợp đồng** (booking CONFIRMED) — căn cứ Nghị định 13/2023/NĐ-CP về dữ liệu trẻ em.

### 1.1 Hai kênh bán (channel)

Mọi booking mang thuộc tính `channel` quyết định ai thao tác ở các mốc quyết định (ADR-ALT-01/02):

|                            | **ONLINE**                                                                                      | **OFFLINE** (sales-managed)                                                                                                   |
| -------------------------- | ----------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| Trường dùng hệ thống? | Có — School Representative có tài khoản                                                          | Không — người liên hệ là profile managed (`account_id IS NULL`), mọi trao đổi qua điện thoại/Zalo/email              |
| Ai tạo booking            | Trường (hoặc Sales thay mặt)                                                                      | Sales tạo và**tự sở hữu** (không qua hàng đợi claim)                                                                 |
| Chấp nhận đề xuất     | Trường bấm Accept trên hệ thống                                                                 | **Không có bước bấm riêng — bản hợp đồng ký + đóng dấu chính là sự chấp nhận** (contract-as-acceptance)   |
| Từ chối đề xuất       | Trường bấm Reject kèm lý do                                                                      | Sales ghi nhận hộ (proxy-reject),**lý do bắt buộc**, audit đầy đủ                                                    |
| Duyệt hợp đồng         | Auto-approve nếu khớp template chuẩn + dưới ngưỡng giá trị; ngược lại Tour Manager duyệt | **Luôn** phải Tour Manager duyệt trước ký (kiểm soát bù trừ xung đột lợi ích của sale)                         |
| Onboarding sau này        | —                                                                                                    | Trường đăng ký tài khoản → claim gắn`account_id` vào profile managed có sẵn, giữ nguyên toàn bộ lịch sử booking |

---

## 2. Actor và trách nhiệm (chuẩn hóa)

| Actor                                          | Nền tảng        | Trách nhiệm cốt lõi                                                                                                                                                                                                                                                                            |
| ---------------------------------------------- | ----------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Guest**                                | Web public        | Xem tour package PUBLISHED, tin tức, hỏi AI assistant; đăng ký làm School Representative hoặc Parent                                                                                                                                                                                        |
| **School Representative**                | Web               | Tạo booking (ONLINE), chấp nhận/từ chối đề xuất, nộp & re-import roster (chỉ sau CONFIRMED), ghi nhận trạng thái ủy quyền giấy, xác nhận sĩ số cuối, feedback sau tour                                                                                                        |
| **Người liên hệ trường (managed)** | Ngoài hệ thống | Không phải actor hệ thống; đại diện trường kênh OFFLINE, ký hợp đồng giấy                                                                                                                                                                                                           |
| **Sales Staff**                          | Web               | Claim/tư vấn booking, tạo đề xuất (BookingVersion), soạn hợp đồng từ template, xuất Word, đính bản scan ký, finalize; kênh OFFLINE: tạo trường/liên hệ managed, tạo & sở hữu booking, proxy-reject                                                                        |
| **Tour Manager**                         | Web               | Duyệt hợp đồng**trước ký** (lệch template / vượt ngưỡng / OFFLINE), quản lý contract template, quản lý catalog (Destination/Activity theo permission), duyệt operation plan, duyệt individual tracker, giám sát live, xử lý sự cố cấp quản lý, xem báo cáo      |
| **Tour Operator Staff**                  | Web               | Nhận operation plan (lead), xếp nhóm/xe/HDV/tracker, tinh chỉnh checkpoint, submit plan, lock/READY, kiểm duyệt media, quản lý tour package (theo permission), sinh báo cáo vận hành                                                                                                   |
| **Tour Guide**                           | Mobile            | Thực địa: điểm danh (face gợi ý + xác nhận tay), cập nhật checkpoint, báo sự cố, missing student alert, thay tracker qua QR, upload media, livestream, end-tour checklist                                                                                                            |
| **Teacher**                              | Mobile            | Giám sát nhóm/lớp được trường cử; hỗ trợ điểm danh, đăng ký khuôn mặt (khi có ủy quyền), báo sự cố.*Hiện tại chưa là user hệ thống đầy đủ — lưu `teacher_name/phone` trên operation_groups; nâng cấp khi module Teacher có thật*                     |
| **Parent**                               | Mobile            | Xác thực OTP theo SĐT trong roster → nhận quyền theo dõi**theo chuyến** (`parent_trip_links`); xem điểm danh/vị trí tóm tắt/media đã duyệt/livestream của con theo đúng scope ủy quyền; **chỉ XEM** trạng thái ủy quyền (không grant trong app — EX-09) |
| **Accompanying Parent**                  | Mobile            | Phụ huynh đi cùng đoàn (được ghi nhận trong plan); được upload media (vào hàng kiểm duyệt)                                                                                                                                                                                         |
| **Observer**                             | Mobile            | Read-only theo quyền được cấp                                                                                                                                                                                                                                                                 |
| **Admin**                                | Web               | Tài khoản/role/permission, duyệt đăng ký School Representative, merge trường trùng, chính sách retention, audit log, quản trị AI assistant                                                                                                                                            |
| **System**                               | —                | Round-robin/hàng đợi sale, auto-approve hợp đồng khớp chuẩn, seed plan từ đề xuất, sync roster→plan, notification theo priority, escalation timer, retention job                                                                                                                      |

**Ma trận RACI theo giai đoạn** (R=Responsible, A=Accountable, C=Consulted, I=Informed):

| Giai đoạn                   | SchoolRep                  | Sales         | TourManager                          | Operator              | Guide         | Teacher | Parent                   | Admin         |
| ----------------------------- | -------------------------- | ------------- | ------------------------------------ | --------------------- | ------------- | ------- | ------------------------ | ------------- |
| GĐ0 Danh mục tour           | I                          | C             | **A/R** (Destination/Activity) | **R** (Package) | –            | –      | –                       | C             |
| GĐ1 Booking & đàm phán    | **R** (ONLINE)       | **R/A** | I                                    | –                    | –            | –      | –                       | I             |
| GĐ2 Hợp đồng & xác nhận | R (ký)                    | **R**   | **A** (duyệt)                 | I                     | –            | –      | –                       | I             |
| GĐ3 Roster & ủy quyền      | **R**                | I             | I                                    | C                     | –            | C       | I                        | –            |
| GĐ3 Operation plan           | C (xác nhận sĩ số)     | I             | **A** (duyệt)                 | **R**           | I             | I       | –                       | –            |
| GĐ4 Thực địa              | I                          | –            | **A** (giám sát)             | R (điều phối)      | **R**   | R       | I                        | –            |
| GĐ5 Đóng tour & báo cáo  | C (feedback)               | I             | **A**                          | **R**           | R (checklist) | –      | I                        | –            |
| Tài chính                   | I (xem)                    | R             | **A**                          | –                    | –            | –      | –                       | C             |
| GĐ6 Dữ liệu & audit        | C (data controller roster) | –            | –                                   | –                    | –            | –      | C (quyền dữ liệu con) | **A/R** |

---

## 3. Các state machine chuẩn

> Đây là **bộ trạng thái duy nhất có hiệu lực**. Mọi tài liệu khác (workflow_booking.md, SRS §3.1.4, screen-requirements) nếu lệch thì phải sửa theo đây. Căn cứ chọn: xem §8.

### 3.1 Booking (`BookingStatus` — giữ 11 giá trị enum hiện có trong code)

```mermaid
stateDiagram-v2
    [*] --> DRAFT: SchoolRep/Sales tạo (ONLINE)
    DRAFT --> PENDING: submit
    PENDING --> IN_CONSULTATION: Sales claim (ONLINE)
    [*] --> IN_CONSULTATION: Sales tạo booking OFFLINE (tự sở hữu)
    IN_CONSULTATION --> PROPOSAL_SENT: Sales tạo đề xuất (BR-08)
    PROPOSAL_SENT --> ACCEPTED: ONLINE — SchoolRep accept (BR-112)
    PROPOSAL_SENT --> IN_CONSULTATION: reject — ONLINE SchoolRep / OFFLINE Sales proxy (lý do bắt buộc, version VOID BR-110)
    PROPOSAL_SENT --> IN_CONSULTATION: Sales thu hồi đề xuất để sửa (MỚI, version VOID + lý do)
    ACCEPTED --> CONTRACT_UPLOADED: hợp đồng vào kiểm soát nội dung (submit-review)
    CONTRACT_UPLOADED --> CONTRACT_APPROVED: nội dung được duyệt / auto-approve (APPROVED_FOR_SIGNING)
    CONTRACT_UPLOADED --> ACCEPTED: TM từ chối nội dung (contract về DRAFT)
    CONTRACT_APPROVED --> CONFIRMED: finalize sau khi contract SIGNED
    PROPOSAL_SENT --> ACCEPTED: OFFLINE — finalize (contract SIGNED = chấp nhận)
    ACCEPTED --> CONFIRMED: OFFLINE — cùng lệnh finalize (2 transition, 2 history)
    CONFIRMED --> ONGOING: OperationPlan IN_PROGRESS (Ops module)
    ONGOING --> COMPLETED: OperationPlan COMPLETED (Ops module)
    DRAFT --> CANCELLED
    PENDING --> CANCELLED
    IN_CONSULTATION --> CANCELLED
    PROPOSAL_SENT --> CANCELLED: MỚI — lý do bắt buộc
    ACCEPTED --> CANCELLED: MỚI — lý do bắt buộc
    CONFIRMED --> CANCELLED: MỚI — hủy chuyến, chỉ TourManager,<br/>kèm xử lý hợp đồng + refund + plan CANCELLED
```

Quy tắc đi kèm (giữ nguyên hiệu lực):

- **BR-117**: chuyển tuần tự, cấm nhảy trạng thái; mọi transition qua duy nhất `BookingStateMachine` với bảng transition×actor tường minh (ADR-03).
- **BR-118**: mỗi transition ghi 1 record `BookingStatusHistory` (from, to, actor, occurredAt, reason) cùng transaction.
- **Điểm thay đổi so với hiện trạng** (đánh dấu MỚI ở diagram):
  1. **Bổ sung đường hủy sau giai đoạn đầu**: hiện code chỉ cho CANCELLED từ DRAFT/PENDING/IN_CONSULTATION — thực tế trường hoàn toàn có thể rút lui sau khi nhận đề xuất hoặc thậm chí sau ký (thời tiết, ngân sách). Hủy từ PROPOSAL_SENT/ACCEPTED cần lý do; hủy từ CONFIRMED là **hủy chuyến** — chỉ Tour Manager, bắt buộc đi kèm: đóng operation plan (CANCELLED), ghi nhận xử lý hợp đồng, tạo refund record nếu đã thanh toán.
  2. **Thay auto-expire proposal bằng "Sales thu hồi đề xuất"**: đợt cải tiến 2026-07-06 đã bỏ `proposalValidUntil` + scheduled job; nếu không có đường thu hồi, booking kẹt vĩnh viễn ở PROPOSAL_SENT khi trường im lặng (deadlock đã nêu trong workflow_booking.md). Sales chủ động VOID version (lý do bắt buộc) → quay IN_CONSULTATION.
  3. **Tái định nghĩa 2 trạng thái hợp đồng** theo vòng đời duyệt-trước-ký: `CONTRACT_UPLOADED` = "hợp đồng đã đưa vào kiểm soát nội dung" (trigger: submit-review); `CONTRACT_APPROVED` = "nội dung được phép in/ký" (trigger: APPROVED_FOR_SIGNING, kể cả auto-approve). Không đổi tên enum để tránh migration; định nghĩa ngữ nghĩa ghi tại đây là chuẩn. Kênh OFFLINE không đi qua 2 trạng thái này (hợp đồng chạy song song khi booking còn PROPOSAL_SENT).
  4. **ONGOING/COMPLETED đồng bộ từ Operation Plan** (đã có sẵn trong enum, mô tả "set externally") — mapping cụ thể ở §3.4.
- **Xóa bỏ vĩnh viễn rule tạm "Sales finalize skip Tour Manager"** (2026-07-06): được thay bằng routing duyệt có điều kiện của ADR-ALT-02 (đã có trong code ContractStatus). Không còn bất kỳ đường nào để hợp đồng có hiệu lực mà không qua kiểm soát nội dung (auto-approve chỉ khi khớp 100% template chuẩn + dưới ngưỡng + ONLINE).

### 3.2 BookingVersion / Đề xuất (`SENT / ACCEPTED / VOID`)

- Tối đa **1 version SENT** mỗi booking (BR-10). `SENT → ACCEPTED` (bất biến từ đó — BR-112; sửa gì cũng là version mới). `SENT → VOID` khi: trường từ chối (ONLINE), sales proxy-reject (OFFLINE), sales thu hồi (MỚI).
- `decision_source` bắt buộc ghi trên version khi có quyết định: `SCHOOL_ONLINE` / `SALES_RECORDED` / `CONTRACT_SIGNED` (+ decision_note, decided_at) — nền tảng audit cho kênh OFFLINE.
- Mỗi đề xuất **tự động chứa 2 mốc Đón/Trả học sinh tại trường** (activity kind PICKUP/DROPOFF trỏ destination-neo của trường — đã implement V35): sale chỉ sửa giờ, không xóa được. Đề xuất hỗ trợ nhiều loại xe (`booking_version_vehicles` — V34).
- **Snapshot chống trôi**: khi tạo/chấp nhận version, tên + giá activity được snapshot vào `booking_itinerary_items`; đề xuất/hợp đồng render **từ snapshot**, không bao giờ đọc lại catalog sống (ADR-PLATFORM — phải hoàn tất implement, xem §9).

### 3.3 Contract (`ContractStatus` — vòng đời duyệt-TRƯỚC-ký, đã có trong code)

```mermaid
stateDiagram-v2
    [*] --> DRAFT: Sales tạo từ template ACTIVE (snapshot clause + variables)
    DRAFT --> APPROVED_FOR_SIGNING: submit-review — AUTO khi khớp 100% template + dưới ngưỡng giá trị + kênh ONLINE
    DRAFT --> PENDING_REVIEW: submit-review — lệch clause / vượt ngưỡng / kênh OFFLINE
    PENDING_REVIEW --> APPROVED_FOR_SIGNING: TourManager duyệt (màn highlight clause lệch)
    PENDING_REVIEW --> DRAFT: TourManager từ chối + rejectionReason
    APPROVED_FOR_SIGNING --> SIGNED: Sales xuất Word bản ĐÃ DUYỆT → in → ký tay + đóng dấu → đính bản scan
    SIGNED --> [*]: finalize (booking chuyển trạng thái theo kênh)
```

- Điểm mấu chốt nghiệp vụ: **duyệt nội dung xảy ra trước khi ký** — Tour Manager không bao giờ phải từ chối một bản đã có chữ ký của trường (thảm họa đàm phán của vòng đời cũ ADR-04).
- Template versioned trong DB (`DRAFT/ACTIVE/RETIRED`), cấu trúc theo clause (editable/required), placeholder theo catalog cố định; template đã có contract tham chiếu là **bất biến** — sửa tạo version mới (BR-ALT-07). Sale chỉ sửa clause `editable=true`; hệ thống diff clause với template gốc để routing duyệt.
- File scan ký lưu S3 qua `signedDocumentId`, presigned URL 15 phút sinh mỗi lần đọc.
- Trạng thái cũ `SUBMITTED/APPROVED` chỉ còn cho dữ liệu legacy (map: SUBMITTED→PENDING_REVIEW, APPROVED→SIGNED); `REJECTED` không dùng trong vòng đời mới (từ chối quay về DRAFT kèm lý do — không có trạng thái cụt).

### 3.4 Operation Plan (`OperationPlanStatus` — HỢP NHẤT 3 bộ trạng thái đang lệch nhau)

Đây là điểm lệch nặng nhất giữa các tài liệu (workflow: DRAFT→SUBMITTED→APPROVED→LOCKED; ADR: PENDING_PLANNING→PLANNING→READY→IN_PROGRESS→COMPLETED; code: PENDING_PLANNING/IN_REVIEW/APPROVED/LOCKED). Bộ hợp nhất — phủ cả pha duyệt lẫn pha thực thi:

```mermaid
stateDiagram-v2
    [*] --> PENDING_PLANNING: tự tạo idempotent khi Booking CONFIRMED (BR-30)<br/>+ seed checkpoints ← itinerary, vehicles ← version vehicles
    PENDING_PLANNING --> PLANNING: Operator (lead) nhận plan
    PLANNING --> IN_REVIEW: submit — đủ checklist BR-31
    IN_REVIEW --> PLANNING: TourManager trả lại kèm ghi chú
    IN_REVIEW --> APPROVED: TourManager duyệt (BR-37)
    APPROVED --> READY: lock — điều kiện: roster đã chốt (roster_locked_at)<br/>+ SchoolRep xác nhận sĩ số (BR-55) + đủ nhóm/xe/HDV/tọa độ
    READY --> IN_PROGRESS: tự động khi mở AttendanceSession đầu tiên tại checkpoint PICKUP<br/>(guard: đúng planned_date; force-start thủ công dự phòng — §8.2)<br/>(→ Booking ONGOING)
    IN_PROGRESS --> COMPLETED: end-tour checklist đạt (→ Booking COMPLETED)
    PENDING_PLANNING --> CANCELLED: hủy chuyến
    PLANNING --> CANCELLED: hủy chuyến
    IN_REVIEW --> CANCELLED: hủy chuyến
    APPROVED --> CANCELLED: hủy chuyến
    READY --> CANCELLED: hủy chuyến (TM, kèm xử lý hợp đồng/refund)
```

- `operation_plans.id` **là tour_id của toàn hệ thống** — media, face attendance, tracking, AI tool đều trỏ về đây. Không có bảng "tours"/"tour_instances" riêng.
- Thay đổi sau READY: cần Tour Manager authorize + lý do + audit (BR-36), theo mẫu temporary-unlock → update → re-lock → notify.
- Điều kiện READY gồm **cổng cứng tọa độ**: mọi địa điểm của chuyến phải có lat/long — phục vụ tracking. ⚠ **Cập nhật 2026-07-18:** mô hình "destination-neo per trường" đã bị bỏ (V38); điểm Đón/Trả nay là **slot** trong itinerary (`kind=PICKUP/DROPOFF`, `activity_id=NULL`), địa chỉ trường lấy từ `schools.address_line`. **Hệ quả: hiện KHÔNG còn chỗ lưu lat/long của trường** (`schools` chỉ có address text) → cổng cứng tọa độ cho điểm Đón/Trả **chưa có nguồn dữ liệu** — xem §11.6 gap G-COORD.
- Cấu trúc dữ liệu vận hành (thiết kế đích): `operation_plan_students` ⚠ **đã đổi (V37): roster gắn thẳng `operation_plan_id`, bảng mapping `operation_plan_students` đã bị DROP** · `operation_groups` (nhóm ≈ xe, HDV, giáo viên text, tracker) · `operation_vehicles` (loại xe seed từ đề xuất → điền biển số/tài xế) · `operation_checkpoints` (seed từ `booking_itinerary_items` — nay có cột `kind`, `title/description/sort_order` per V38/V41; slot Đón/Trả không có activity_id). **3 bảng operation_* này vẫn CHƯA tồn tại trong code — là việc của Operation Plan core.**

### 3.5 Các state machine phụ trợ (giữ nguyên từ thiết kế hiện có, chuẩn hóa từ vựng)

| Đối tượng                                        | Trạng thái chuẩn                                                                                                                                                        | Ghi chú                                                                                                                                                                                                                                                              |
| ---------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **RegistrationRequest** (đăng ký SchoolRep) | PENDING_PHONE_VERIFICATION → PENDING_ADMIN_APPROVAL → APPROVED / REVISION_REQUIRED (vòng lặp bổ sung qua OTP + revision token) / FINAL_REJECTED / EXPIRED / CANCELLED | Approve = 1 transaction: account ACTIVE + school ACTIVE + gán role.**Bổ sung (đã ghi nhận với auth dev): approve phải TÌM profile managed có sẵn để gắn account (claim) thay vì luôn tạo profile mới** — tránh xung đột với kênh OFFLINE |
| **RosterImportBatch**                          | SUCCESS / PARTIAL_SUCCESS / FAILED → ANONYMIZED                                                                                                                           | Gate: chỉ khi booking CONFIRMED (`ROSTER_BOOKING_NOT_CONFIRMED`); dedupe theo hash trong phạm vi booking                                                                                                                                                          |
| **BookingRosterStudent**                       | ACTIVE → ANONYMIZED (retention: tour date + 30 ngày)                                                                                                                     | PII mã hóa AES + masked; là nơi duy nhất giữ PII học sinh                                                                                                                                                                                                      |
| **operation_plan_students**                    | REGISTERED ⇄ WITHDRAWN                                                                                                                                                    | Upsert theo`roster_identity_hash`; không bao giờ DELETE (giữ audit/attendance)                                                                                                                                                                                   |
| **parent_trip_links**                          | ACTIVE → EXPIRED / REVOKED                                                                                                                                                | Quyền phụ huynh**theo chuyến**; cấp khi roster ACTIVE + học sinh REGISTERED; hết chuyến tự EXPIRED sau grace period (đề xuất: 7 ngày để xem media — cần chốt, §9)                                                                             |
| **operation_plan_insurances** (mới)            | PENDING → SUBMITTED → VERIFIED                                                                                                                                          | Operator nhập thông tin + upload scan sau chốt roster; TM verify; cảnh báo lệch ngày hiệu lực/sĩ số; điều kiện READY (G16); màn incident đọc read-only để liên hệ claim                                                                       |
| **AttendanceSession**                          | OPEN → CLOSED                                                                                                                                                             | Gắn checkpoint hợp lệ trong plan (BR-38); record nguồn FACE_SUGGESTED (bắt buộc người xác nhận — BR-39) / MANUAL / OVERRIDE (lý do bắt buộc — BR-41); đóng session chốt bản ghi (BR-42)                                                            |
| **Incident**                                   | PENDING → ACKNOWLEDGED → IN_PROGRESS → RESOLVED; ESCALATED là**nhánh** (quá timer chưa acknowledge), quay được về IN_PROGRESS                             | Timer theo severity: LOW 60' / MEDIUM 30' / HIGH 15' / CRITICAL 5'; missing student auto-escalate + CRITICAL alert; incident chưa xong khi đóng tour → POST_PROCESSING                                                                                            |
| **MediaItem**                                  | PENDING_REVIEW → APPROVED / REJECTED → hidden/removed theo policy                                                                                                        | Moderator =**Operator/TourManager** (bỏ Guide khỏi vai moderator — xung đột lợi ích tự duyệt media mình upload); chỉ tag học sinh có MEDIA_VISIBILITY                                                                                              |
| **LivestreamSession**                          | ACTIVE → ENDED / TERMINATED (TM/Ops cưỡng chế)                                                                                                                         | Chỉ khi plan IN_PROGRESS; viewer lọc theo LIVESTREAM_ACCESS; recording theo retention                                                                                                                                                                               |
| **Invoice**                                    | ISSUED → SUPERSEDED (bản điều chỉnh); trạng thái thanh toán suy diễn: UNPAID → DEPOSIT_PAID → PARTIALLY_PAID → FULLY_PAID / OVERDUE                            | Chỉ tạo cho booking CONFIRMED; 1 invoice active; hệ thống**tracking-only** (EX-05), không chuyển tiền thật                                                                                                                                              |
| **TourPackage**                                | DRAFT → PUBLISHED ⇄ DEACTIVATED; mọi trạng thái → ARCHIVED (terminal)                                                                                                | Public chỉ thấy PUBLISHED;**bổ sung rule: không publish khi itinerary rỗng** (nâng từ cảnh báo mềm thành chặn — trường không được thấy gói tour không có lịch trình)                                                                   |
| **Destination / Activity**                     | ACTIVE ⇄ INACTIVE + cờ hoàn thiện riêng (stub PENDING_VERIFICATION → verified)                                                                                       | "Còn dùng không" tách khỏi "đủ thông tin chưa"; sale tạo stub nhanh khi báo giá, TourManager curate async, Operator điền tọa độ trước READY                                                                                                        |

---

## 4. Chi tiết luồng theo giai đoạn

### GĐ0 — Danh mục tour & khám phá

```mermaid
flowchart TB
    subgraph CAT["Catalog nội bộ"]
        TM1["TourManager tạo/curate Destination"] --> ACT["Activity gắn Destination ACTIVE"]
        ACT --> PKG["Operator lắp Tour Package<br/>validate 2 tầng + slot Đón/Trả generic theo kind"]
        PKG --> PUB{"Publish?"}
    end
    NEWSCH["Tạo trường mới - mọi đường"] -.tự động.-> ANCHOR["Destination-neo + 2 activity Đón/Trả<br/>của trường - ẩn khỏi picker"]
    PUB -->|PUBLISHED| WEB["Trang public /tour-packages<br/>không cần đăng nhập - BR-69"]
    WEB --> GUEST["Guest xem, lọc, xem chi tiết, hỏi AI assistant"]
    GUEST -->|"đăng nhập SchoolRep"| CTA["CTA Gửi yêu cầu đặt tour"]
    CTA --> GD1["GĐ1 - Booking"]
```

1. Tour Manager quản lý **Destination** (đối tác điểm đến) và **Activity** (hoạt động, FK destination, chỉ tạo trên destination ACTIVE). Mỗi trường có 1 **destination-neo** + 2 activity Đón/Trả hệ thống (tự tạo khi tạo trường, ẩn khỏi picker).
2. Tour Operator Staff lắp **Tour Package** từ Activity (validate 2 tầng activity + destination ACTIVE), slot đón/trả trong package là slot generic theo `kind` — khi tạo booking từ package sẽ resolve thành activity đón/trả của đúng trường (V36).
3. Guest xem package PUBLISHED trên route public không cần đăng nhập (BR-69); School Representative đã đăng nhập thấy CTA "Gửi yêu cầu đặt tour" → GĐ1.
4. AI assistant (RAG + data tools theo audience) trả lời trong ranh giới nội dung công khai + dữ liệu được phép của người hỏi; không đủ tự tin → hướng về nhân sự phù hợp.

### GĐ1 — Booking & đàm phán

```mermaid
sequenceDiagram
    actor SCH as SchoolRep
    actor SAL as Sales Staff
    participant SYS as System

    alt Kênh ONLINE
        SCH->>SYS: Tạo booking (DRAFT → PENDING)
        SAL->>SYS: Claim từ hàng đợi (→ IN_CONSULTATION)
    else Kênh OFFLINE
        SAL->>SYS: Tìm-hoặc-tạo trường managed + người liên hệ (dedupe key)
        SAL->>SYS: Tạo booking OFFLINE, tự sở hữu (→ IN_CONSULTATION)
    end

    SAL->>SYS: Tạo đề xuất — giá/HS, % cọc, số HDV/tracker,<br/>nhiều loại xe, itinerary (Đón/Trả tự chèn + khóa vị trí)
    SYS->>SYS: Booking → PROPOSAL_SENT (BR-08, BR-10)
    SYS-->>SCH: Notify đề xuất mới (ONLINE)

    alt ONLINE — trường quyết định trên hệ thống
        SCH->>SYS: Accept (→ ACCEPTED, version bất biến BR-112)
        Note over SCH,SYS: hoặc Reject + lý do (→ IN_CONSULTATION, version VOID BR-110)
    else OFFLINE — trường quyết định ngoài hệ thống
        SAL->>SYS: Proxy-reject + lý do BẮT BUỘC (→ IN_CONSULTATION)
        Note over SAL,SYS: Trường ĐỒNG Ý = không có bước bấm nào,<br/>đi thẳng GĐ2 ký hợp đồng (contract-as-acceptance)
    end

    opt Trường im lặng / đề xuất cần sửa
        SAL->>SYS: Thu hồi đề xuất + lý do (version VOID, → IN_CONSULTATION)
    end
```

**ONLINE:** SchoolRep tạo booking (DRAFT→PENDING) → vào hàng đợi, Sales claim first-come-first-served (PENDING→IN_CONSULTATION; nếu Product cần phân công tất định thì đổi sang round-robin — câu hỏi mở §9) → tư vấn (điện thoại/hệ thống) → Sales tạo đề xuất: giá/học sinh, % cọc, số HDV, số tracker, **danh sách xe nhiều loại**, itinerary (tự chèn Đón/Trả khóa vị trí), thông tin khác → PROPOSAL_SENT → trường Accept (→ACCEPTED) / Reject kèm lý do (→IN_CONSULTATION, version VOID) / Sales thu hồi để sửa.

**OFFLINE:** Sales tìm-hoặc-tạo trường managed (dedupe key chống trùng) + người liên hệ → tạo booking channel=OFFLINE, tự sở hữu, vào thẳng IN_CONSULTATION → đề xuất như trên; trường quyết định **ngoài hệ thống**: từ chối → Sales proxy-reject (lý do bắt buộc); đồng ý → không có bước bấm, đi thẳng sang GĐ2 ký hợp đồng.

Ràng buộc giai đoạn: chỉ số lượng, **chưa có bất kỳ PII học sinh nào** (roster bị gate); báo giá cần số lượng, không cần danh tính.

### GĐ2 — Hợp đồng & xác nhận

```mermaid
sequenceDiagram
    actor SAL as Sales
    actor TM as TourManager
    participant SYS as System

    SAL->>SYS: Tạo contract DRAFT từ template ACTIVE (snapshot clause + variables)
    SAL->>SYS: Sửa clause editable (nếu cần) → submit-review
    Note over SYS: ONLINE — Booking ACCEPTED → CONTRACT_UPLOADED

    alt Khớp 100% template + dưới ngưỡng giá trị + kênh ONLINE
        SYS->>SYS: AUTO → APPROVED_FOR_SIGNING (Booking → CONTRACT_APPROVED)
    else Lệch clause / vượt ngưỡng / kênh OFFLINE
        SYS->>TM: PENDING_REVIEW — màn duyệt highlight clause lệch
        TM->>SYS: Duyệt (→ APPROVED_FOR_SIGNING) hoặc Từ chối + lý do (→ DRAFT)
    end

    SAL->>SYS: Xuất Word bản ĐÃ DUYỆT → in → ký tay + đóng dấu với trường
    SAL->>SYS: Đính bản scan ký (→ SIGNED)
    SAL->>SYS: Finalize

    alt ONLINE
        SYS->>SYS: Booking CONTRACT_APPROVED → CONFIRMED
    else OFFLINE — hợp đồng ký chính là sự chấp nhận
        SYS->>SYS: PROPOSAL_SENT → ACCEPTED → CONFIRMED<br/>(2 transition, 2 history, decision_source = CONTRACT_SIGNED)
    end

    SYS->>SYS: Tự tạo Operation Plan khung + seed (BR-30, idempotent)
    SYS-->>TM: Notify các bên; phát hành Invoice cọc (trục Tài chính §6)
```

1. Sales tạo contract DRAFT từ template ACTIVE mới nhất (snapshot clause, resolve placeholder từ đề xuất được chấp nhận/mới nhất).
2. Sales sửa các clause `editable` nếu cần → submit-review. Hệ thống diff với template gốc: khớp 100% + dưới ngưỡng giá trị (đề xuất 100 triệu VNĐ — chờ chốt) + ONLINE → auto APPROVED_FOR_SIGNING; ngược lại PENDING_REVIEW.
3. Tour Manager duyệt nội dung (highlight clause lệch) → APPROVED_FOR_SIGNING, hoặc trả về DRAFT kèm lý do.
4. Sales xuất **Word đúng format chuẩn hợp đồng VN** từ backend → in → ký tay + đóng dấu với trường → đính bản scan → SIGNED.
5. Sales finalize: ONLINE `CONTRACT_APPROVED→CONFIRMED`; OFFLINE `PROPOSAL_SENT→ACCEPTED→CONFIRMED` (decision_source=CONTRACT_SIGNED). Hệ thống **tự tạo Operation Plan khung** (idempotent, BR-30) + seed checkpoint/xe từ đề xuất, và thông báo các bên.
6. Song song: Tour Manager/Sales phát hành **Invoice** (deposit theo % cọc của đề xuất; thanh toán ngoài hệ thống, ghi nhận tay; xem trục Tài chính §6).

### GĐ3 — Chuẩn bị vận hành (từ CONFIRMED đến READY)

```mermaid
sequenceDiagram
    actor SCH as SchoolRep
    actor OPS as Tour Operator
    actor TM as Tour Manager
    participant SYS as System

    Note over SYS: Booking CONFIRMED → plan khung PENDING_PLANNING (đã seed)
    SCH->>SYS: Nộp roster học sinh (Excel/CSV) — GATE: booking CONFIRMED
    SYS->>SYS: Validate + mã hóa PII + dedupe theo hash
    SYS->>SYS: Sync upsert operation_plan_students (REGISTERED)
    SCH->>SYS: Ghi nhận trạng thái ủy quyền giấy theo học sinh × 4 scope
    OPS->>SYS: Nhận plan (PLANNING): nhóm, xe (biển số/tài xế), HDV, giáo viên, tracker, giờ checkpoint
    SCH-->>SYS: Re-import roster (tự do đến roster_locked_at) → plan cảnh báo out-of-sync
    OPS->>SYS: Submit (IN_REVIEW) — đủ checklist BR-31
    TM->>SYS: Duyệt (APPROVED) / trả lại kèm ghi chú
    SCH->>SYS: Xác nhận sĩ số cuối (BR-55)
    OPS->>SYS: Ghi nhận bảo hiểm chuyến — nhà bảo hiểm, số GCN,<br/>hiệu lực từ–đến, sĩ số được bảo hiểm + đính bản scan
    TM->>SYS: Xác nhận bảo hiểm hợp lệ (VERIFIED)
    OPS->>SYS: Lock → READY (roster chốt + đủ phân công + đủ tọa độ + bảo hiểm VERIFIED)
    SYS-->>SCH: Publish kế hoạch, notify Guide/Teacher
    Note over SYS: Parent nhận OTP theo SĐT trong roster → parent_trip_links ACTIVE
```

Ràng buộc chính: capacity xe ≥ sĩ số nhóm (BR-32); HDV không trùng lịch (BR-33); tracker xe mặc định bắt buộc, tracker cá nhân cần ủy quyền + lý do + TM duyệt (BR-28); sau `roster_locked_at` trường hết quyền re-import, Ops override từng dòng có lý do; học sinh rút → WITHDRAWN (không xóa), quyền parent link tương ứng bị thu hồi.

**Bảo hiểm chuyến đi (bổ sung 2026-07-17):** doanh nghiệp lữ hành có nghĩa vụ mua bảo hiểm cho khách trong thời gian thực hiện chương trình du lịch (Luật Du lịch 2017, trừ khi khách đã có bảo hiểm cho toàn bộ chương trình), và hợp đồng với trường thường cam kết mức bảo hiểm/người — vì vậy bảo hiểm là một **điều kiện READY (gate G16)**, không chỉ là một file đính kèm. Mô hình MVP: 1 bảng `operation_plan_insurances` gắn plan, gồm: nhà bảo hiểm (text, chưa cần catalog), số hợp đồng/giấy chứng nhận, hiệu lực từ–đến, sĩ số được bảo hiểm, mức bảo hiểm/người (đối chiếu với clause bảo hiểm trong template hợp đồng), phí (tùy chọn), bản scan (S3 — cùng pattern presigned URL như hợp đồng), trạng thái `PENDING → SUBMITTED → VERIFIED` (Tour Manager xác nhận). Quy trình: Operator mua **ngoài hệ thống, sau khi chốt roster** (nhà bảo hiểm cần danh sách họ tên + ngày sinh) → nhập thông tin + upload scan → TM verify. Hệ thống chỉ cần 2 cảnh báo tự động: (a) hiệu lực không phủ `planned_date` — kể cả khi dời ngày sau đó; (b) sĩ số được bảo hiểm < số REGISTERED + người lớn đi kèm — kể cả khi re-import roster sau khi đã VERIFIED (flag out-of-sync, cùng pattern cảnh báo roster). Màn incident hiển thị read-only thông tin bảo hiểm để liên hệ claim khi có sự cố. **Ngoài phạm vi MVP:** quản lý bồi thường (claim), catalog nhà bảo hiểm, tích hợp API nhà bảo hiểm. **Lưu ý privacy:** gửi danh sách học sinh cho nhà bảo hiểm là chia sẻ PII cho bên thứ ba — phải được nêu trong điều khoản hợp đồng với trường; nút "xuất danh sách bảo hiểm" từ roster (kèm audit) để phase 2, MVP operator tự trích ngoài hệ thống.

**Ủy quyền (consent) — mô hình chuẩn:** trường thu giấy từ phụ huynh (ngoài app), SchoolRep/Teacher được ủy quyền ghi nhận vào hệ thống theo 4 scope: `FACE_ATTENDANCE`, `MEDIA_VISIBILITY`, `LIVESTREAM_ACCESS`, `INDIVIDUAL_TRACKER`. Record bất biến — thay đổi tạo record mới (BR-29). Parent **chỉ xem** trong app (EX-09); riêng yêu cầu **thu hồi** dữ liệu sinh trắc học của phụ huynh có hiệu lực ngay (deactivate embedding) — đây là quyền dữ liệu, không phải consent động. Nên đính kèm bản scan giấy ủy quyền làm bằng chứng (khuyến nghị mới — tránh tranh chấp).

**Đăng ký khuôn mặt:** chỉ học sinh có FACE_ATTENDANCE; Teacher chụp mẫu → quality check → embedding (một model thống nhất toàn hệ — phải chốt InsightFace hay TFLite on-device, §9); mẫu do Parent gửi phải được Teacher duyệt; **cấm** liên kết phụ huynh-con chỉ bằng quét khuôn mặt (kênh "test nhanh" trong FACE-IMP-005 phải gỡ — rủi ro an toàn trẻ em).

#### GĐ3.X — Dữ liệu y tế / dị ứng và xử lý bữa ăn (bổ sung 2026-07-17)

> Đây là mảng **an toàn tính mạng** trực tiếp (sốc phản vệ do dị ứng thức ăn có thể gây tử vong trong vài phút) nên tách riêng, mô tả đầy đủ cả mô hình dữ liệu lẫn ai-nhập-lúc-nào. Hiện trạng code: roster **chưa có** trường y tế có cấu trúc (chỉ có `notes` chung chung, mã hóa); bữa ăn **chưa** được mô hình riêng — chỉ là activity thường. Cả 2 phải bổ sung trong GĐ prep.

**1. Mô hình dữ liệu y tế theo học sinh.** Thêm bảng `roster_student_medical` gắn `booking_roster_students` (1-1, PII mã hóa AES như các trường roster khác), gồm: `has_medical_condition` (bool), `allergies` (text — danh sách dị ứng, **trong đó tách riêng dị ứng THỰC PHẨM** vì nó chi phối bữa ăn), `chronic_conditions` (hen, tim…), `medications` (thuốc mang theo + liều), `dietary_restrictions` (chay, không thịt bò…), `emergency_note` (xử trí khi lên cơn), `severity` (LOW/MEDIUM/**CRITICAL** — CRITICAL = sốc phản vệ/cần EpiPen). Retention + anonymize **cùng nhịp roster** (tour date + 30 ngày). Đây là **dữ liệu nhạy cảm bậc cao nhất** — chỉ Teacher/Guide phụ trách nhóm của em đó + TM/Ops được xem trong khung thời gian tour; audit mọi lần đọc.

**2. Ai nhập, nhập lúc nào (thứ tự bảo đảm an toàn nhất):**

```mermaid
flowchart TB
    A["Cột y tế trong template Excel roster<br/>allergies / food_allergy / medical / diet"] --> B["SchoolRep import roster<br/>parse thẳng vào roster_student_medical - nếu trường có sẵn"]
    B --> C{"Trường có đủ dữ liệu y tế?"}
    C -->|Thường KHÔNG đủ| D["GV chủ nhiệm bổ sung/sửa theo học sinh<br/>hoặc Parent tự khai qua app - cần Teacher duyệt"]
    C -->|Có| E["Đã có dữ liệu y tế"]
    D --> E
    E --> F["Hệ thống tổng hợp DANH SÁCH DỊ ỨNG THỰC PHẨM của chuyến<br/>gom theo món/nhà hàng"]
    F --> G["Operator: với mỗi checkpoint bữa ăn<br/>gọi nhà hàng xác nhận thực đơn an toàn + đánh dấu confirmed"]
    G --> H{"Còn em CRITICAL chưa có phương án bữa ăn?"}
    H -->|Còn| G
    H -->|Hết| I["Gate G17: bữa ăn đã xử lý dị ứng<br/>- điều kiện READY"]
```

- **Nhập sớm nhất có thể, nhiều lớp phòng hộ:** (a) đưa cột y tế/dị ứng vào **template Excel roster** để trường điền ngay khi nhập danh sách — dữ liệu vào cùng lúc với roster, không phải quy trình tách rời; (b) vì thực tế trường thường không nắm đủ, cho **GV chủ nhiệm bổ sung/hiệu chỉnh** theo từng em, và/hoặc **Parent tự khai** qua app (Parent là người biết rõ nhất dị ứng của con) — khai của Parent phải qua **Teacher duyệt** trước khi thành hiệu lực (tránh sai/nghịch). Dù nhập bằng đường nào, dữ liệu **phải chốt trước `roster_locked_at`**.
- **Không để trống âm thầm:** nếu một em không có bản ghi y tế, hệ thống coi là "chưa xác nhận" chứ không phải "không có bệnh" — màn chuẩn bị bữa ăn hiển thị rõ để Operator biết còn thiếu.

**3. Bữa ăn & nhà hàng — mô hình.** Nhà hàng là **một Destination** (đối tác), bữa ăn là **một Activity** tại destination đó (đã render được trong hợp đồng: `danh_sach_hoat_dong` = "Ăn trưa (Nhà hàng X)"). Nhưng cần 2 bổ sung:
  - Đánh dấu **loại checkpoint = MEAL** trên `operation_checkpoints` (bên cạnh PICKUP/DROPOFF/NORMAL) để hệ thống biết checkpoint nào cần đối chiếu dị ứng.
  - Thêm bước vận hành **"xác nhận bữa ăn an toàn"**: với mỗi checkpoint MEAL, hệ thống hiện danh sách dị ứng thực phẩm của các em trong nhóm → Operator gọi nhà hàng (số liên hệ lấy từ Destination) → xác nhận thực đơn thay thế/loại trừ → đánh dấu `meal_allergy_cleared = true` + ghi chú. Đây là một **mục checklist tiền khởi hành** (thuộc Checklist management), và với em `severity = CRITICAL` thì là **gate cứng G17** của READY (không cho khởi hành khi chưa có phương án ăn cho em dị ứng nặng).

**4. Nối tiếp sang thực địa:** thông tin y tế + phương án bữa ăn phải **hiển thị nổi bật trên app của Guide/Teacher** trong ngày đi (màn nhóm — icon cảnh báo cho em CRITICAL), và **màn incident** truy cập nhanh dữ liệu y tế của em liên quan (xử trí khi có sự cố sức khỏe). Đây là lý do dữ liệu y tế phải đi theo `operation_plan`/nhóm, không chỉ nằm im trong roster.

**Câu trả lời gọn cho câu hỏi "nhà hàng có được note vào booking/hợp đồng không":** CÓ — bữa ăn tại nhà hàng đã nằm trong `danh_sach_hoat_dong` của đề xuất và hợp đồng (dưới dạng Activity tại Destination nhà hàng). Nhưng đó chỉ là **cam kết thương mại** (có ăn trưa ở đâu); phần **an toàn dị ứng** là việc **vận hành** phát sinh sau khi có roster — không thuộc hợp đồng, và là đầu việc mới phải thêm ở GĐ prep.

### GĐ4 — Thực địa (plan IN_PROGRESS, booking ONGOING)

Vòng lặp theo **checkpoint** (mốc đầu = Đón tại trường, mốc cuối = Trả tại trường — luôn tồn tại nhờ school anchor):

```mermaid
flowchart TB
    START(["Plan READY → IN_PROGRESS<br/>Booking → ONGOING"]) --> CP["Checkpoint kế tiếp<br/>đầu = Đón tại trường · cuối = Trả tại trường"]
    CP --> ST1["Guide cập nhật trạng thái checkpoint → notify TM/Ops"]
    ST1 --> ATT["Mở AttendanceSession gắn checkpoint - BR-38"]
    ATT --> FACE{"HS có ủy quyền FACE<br/>+ đã enroll?"}
    FACE -->|Có| SUG["Face đưa GỢI Ý + confidence"] --> HUM["Guide/Teacher xác nhận từng em - BR-39<br/>không có auto-present"]
    FACE -->|Không| MAN["Điểm danh tay"]
    HUM --> OVR["Override nếu cần - lý do bắt buộc BR-41"]
    MAN --> OVR
    OVR --> CLOSE["Đóng session - BR-42 → summary X/Y về dashboard"]
    CLOSE --> CHECK{"Đủ sĩ số?"}
    CHECK -->|Thiếu| RECOUNT["Kiểm đếm tay"] --> STILL{"Vẫn thiếu?"}
    STILL -->|Có| MISS["🚨 MISSING STUDENT<br/>incident CRITICAL - alert TM + toàn bộ Guide<br/>auto-escalate theo timer"]
    STILL -->|Không| NEXT["Checkpoint tiếp theo"]
    CHECK -->|Đủ| NEXT
    MISS --> FOUND["Tìm thấy → FOUND + resolution"] --> NEXT
    NEXT --> CP

    subgraph PAR["Chạy song song suốt ngày đi"]
        GPS["GPS: tracker xe telemetry 30s → dashboard nội bộ<br/>Parent chỉ thấy summary · pin yếu/mất tín hiệu → alert<br/>thay tracker hiện trường qua QR + log"]
        MED["Media: upload theo nhóm/checkpoint<br/>→ kiểm duyệt Ops/TM → Parent xem sau APPROVED"]
        LIVE["Livestream: Guide phát khi tour đang chạy<br/>check LIVESTREAM_ACCESS · TM/Ops dừng được"]
        INC["Incident khác: PENDING → ACK → IN_PROGRESS → RESOLVED<br/>timer theo severity"]
        OFF["Offline mode: queue local → sync khi có mạng<br/>xung đột → Pending Verification → TM review"]
    end
```

1. Guide cập nhật trạng thái checkpoint → notify TM/Ops.
2. Guide/Teacher mở **AttendanceSession** gắn checkpoint (BR-38) → điểm danh: face đưa **gợi ý kèm confidence, con người luôn xác nhận cuối** (BR-39 — không có auto-present); còn lại điểm danh tay; override cần lý do (BR-41) → đóng session (BR-42) → summary X/Y về dashboard.
3. Thiếu học sinh sau kiểm đếm tay → **Missing Student**: incident CRITICAL, alert tức thời TM + toàn bộ Guide, auto-escalate theo timer, dữ liệu hỗ trợ (checkpoint cuối, tracker, trạng thái điểm danh); giải quyết → FOUND + resolution.
4. **GPS**: tracker xe gửi telemetry → dashboard nội bộ realtime; Parent chỉ thấy **summary** theo quyền; pin yếu/mất tín hiệu → alert; thay tracker hiện trường qua QR + log.
5. **Media/Livestream**: upload gắn nhóm/checkpoint → kiểm duyệt (Ops/TM) → Parent/Observer thấy sau APPROVED và đúng scope ủy quyền; livestream chỉ khi tour đang chạy + học sinh trong khung hình có LIVESTREAM_ACCESS; TM/Ops cưỡng chế dừng được.
6. **Sự cố** khác: tạo incident theo severity → acknowledge trong timer → xử lý → resolve kèm summary; Parent của học sinh liên quan được thông báo.
7. **Offline mode**: điểm danh/sự cố/checkpoint/thay tracker lưu local, sync khi có mạng; **xung đột sync → giữ bản hiện trường + cờ Pending Verification → TM review** (quy tắc thống nhất, kể cả 2 thiết bị cùng điểm danh 1 học sinh).

### GĐ5 — Đóng tour & hậu tour

```mermaid
flowchart LR
    CPL(["Checkpoint cuối:<br/>Trả HS tại trường"]) --> CL["End-tour checklist:<br/>điểm danh cuối + 100% bàn giao<br/>+ incident chốt hoặc POST_PROCESSING<br/>+ tracker thu hồi/unpair"]
    CL -->|chưa đạt| FIX["Hoàn tất mục thiếu"] --> CL
    CL -->|đạt| DONE["Plan COMPLETED<br/>Booking COMPLETED"]
    DONE --> FRZ["Freeze điểm danh<br/>tắt realtime GPS + livestream"]
    FRZ --> REP["Báo cáo vận hành - BR-105<br/>sau khi mọi session CLOSED"]
    FRZ --> FB["SchoolRep feedback - BR-107"]
    FRZ --> PAY["Đối soát tất toán / refund - trục §6"]
    FRZ --> GRACE["Parent xem lại media trong grace period<br/>→ parent_trip_links EXPIRED"]
```

1. Guide chạy **end-tour checklist**: điểm danh cuối tại mốc Trả, bàn giao 100% học sinh, incident còn mở → POST_PROCESSING, tracker thu hồi/unpair.
2. Đạt checklist → plan COMPLETED (booking COMPLETED): freeze dữ liệu điểm danh, tắt realtime tracking + livestream.
3. Báo cáo vận hành chỉ sinh sau COMPLETED + mọi session đã đóng (BR-105); SchoolRep gửi feedback (BR-107); Sales/TM đối soát công nợ còn lại.
4. Parent xem lại ảnh/điểm danh của con trong **grace period** của `parent_trip_links` (đề xuất 7 ngày), sau đó link EXPIRED.

### GĐ6 — Vòng đời dữ liệu

```mermaid
flowchart LR
    T0(["Plan COMPLETED"]) --> POL["Áp DataRetentionPolicy<br/>theo từng loại dữ liệu"]
    POL --> R1["Roster PII: tour + 30 ngày<br/>→ ANONYMIZED - cần scheduled job"]
    POL --> R2["Media / recording / telemetry:<br/>X/Y/Z ngày → xóa hoặc anonymize"]
    POL --> R3["Sinh trắc học: theo chính sách<br/>chốt ở §9 câu 4"]
    POL --> R4["parent_trip_links → EXPIRED<br/>sau grace period"]
    R1 --> AUD["Audit log bất biến - BR-65/66<br/>account không xóa vật lý, chỉ anonymize"]
    R2 --> AUD
    R3 --> AUD
    R4 --> AUD
```

- Roster: anonymize sau tour date + 30 ngày (đang thiếu scheduled job — phải bổ sung, §9).
- Media/recording/telemetry: xóa/anonymize theo `DataRetentionPolicy` từng loại (cần chốt số ngày cụ thể thay cho placeholder X/Y/Z, §9) + audit.
- Sinh trắc học: **quyền giám hộ dữ liệu tách khỏi quyền theo dõi chuyến** — face data + consent tồn tại theo chính sách riêng (đề xuất: xóa theo chuyến, đồng nhịp retention với link; hoặc guardian-link dài hạn chỉ để quản lý consent/xóa — phải chốt 1 trong 2, §9).
- Audit log bất biến cho mọi thao tác nhạy cảm (BR-65/66); account không xóa vật lý — anonymize.

---

## 5. Điểm kiểm soát then chốt (gates) — bảng tra nhanh

| #   | Gate                              | Điều kiện                                                                                          | Chặn gì nếu thiếu                            |
| --- | --------------------------------- | ----------------------------------------------------------------------------------------------------- | ------------------------------------------------ |
| G1  | Tạo đề xuất                   | Booking PENDING/IN_CONSULTATION + chưa có version SENT                                              | BR-08, BR-10                                     |
| G2  | Auto-approve hợp đồng          | Khớp 100% template chuẩn + dưới ngưỡng + kênh ONLINE                                           | Mọi trường hợp khác bắt buộc TM duyệt    |
| G3  | Đính bản scan ký              | Contract APPROVED_FOR_SIGNING                                                                         | Không cho ký bản chưa duyệt nội dung       |
| G4  | Finalize / CONFIRMED              | Contract SIGNED (+ ONLINE: version ACCEPTED trước đó)                                             | Không có đường nào khác vào CONFIRMED    |
| G5  | Import roster (PII trẻ em)       | Booking CONFIRMED                                                                                     | `ROSTER_BOOKING_NOT_CONFIRMED`; NĐ 13/2023    |
| G6  | Re-import roster                  | Trước`roster_locked_at`                                                                           | Sau mốc: chỉ Ops override từng dòng + lý do |
| G7  | Face enrollment / face attendance | Ủy quyền FACE_ATTENDANCE + đã ENROLLED                                                            | Chỉ điểm danh tay                             |
| G8  | Media hiển thị cho Parent       | MEDIA_VISIBILITY + media APPROVED + link ACTIVE                                                       | Ẩn                                              |
| G9  | Livestream                        | Plan IN_PROGRESS + LIVESTREAM_ACCESS của học sinh trong khung hình                                 | Từ chối kèm lý do                            |
| G10 | Tracker cá nhân                 | INDIVIDUAL_TRACKER + lý do vận hành + thiết bị AVAILABLE + TM approve                            | Không gán                                      |
| G11 | Plan READY                        | APPROVED + roster chốt + sĩ số xác nhận (BR-55) + đủ nhóm/xe/HDV + đủ tọa độ mọi điểm + bảo hiểm VERIFIED (G16) | Không khóa được plan                        |
| G12 | Đóng tour (COMPLETED)           | End-tour checklist: điểm danh cuối + 100% handover + incident chốt/chuyển + tracker thu hồi     | Không cho đóng                                |
| G13 | Báo cáo vận hành              | COMPLETED + mọi attendance session CLOSED                                                            | BR-105                                           |
| G14 | Invoice                           | Booking CONFIRMED; 1 invoice active                                                                   | BR-SRS-111/112                                   |
| G15 | Parent link                       | OTP khớp SĐT hash trong roster + học sinh REGISTERED                                               | Không cấp quyền theo dõi                     |
| G16 | Bảo hiểm chuyến                 | ≥1 bản ghi bảo hiểm VERIFIED + hiệu lực phủ planned_date + sĩ số được bảo hiểm đủ | Không vào READY; nghĩa vụ Luật Du lịch 2017 |
| G17 | Bữa ăn xử lý dị ứng          | Mọi checkpoint MEAL: đã xác nhận nhà hàng cho các em dị ứng thực phẩm; không còn em severity=CRITICAL chưa có phương án | Không vào READY; an toàn tính mạng (sốc phản vệ) |

---

## 6. Trục tài chính (chạy song song GĐ2 → GĐ5)

```mermaid
flowchart LR
    C[Booking CONFIRMED] --> INV[Phát hành Invoice<br/>tham chiếu version ACCEPTED:<br/>giá × sĩ số, % cọc]
    INV --> DEP[Ghi nhận thanh toán CỌC<br/>DEPOSIT_PAID]
    DEP --> BAL[Ghi nhận tất toán<br/>trước/sau tour theo điều khoản<br/>FULLY_PAID]
    INV -.quá hạn.-> OVD[OVERDUE → Sales follow-up]
    C -.hủy chuyến / điều chỉnh.-> REF[Refund record:<br/>lý do + trần hoàn + audit<br/>trạng thái riêng REFUND_RECORDED]
    INV -.điều chỉnh.-> SUP[Invoice mới, bản cũ SUPERSEDED]
```

- Hệ thống **chỉ ghi nhận** (tracking-only, EX-05) — không tích hợp cổng thanh toán.
- Sửa mô hình cũ: refund **không** quay về trạng thái PAID (mất dấu vết) — refund là bản ghi riêng gắn invoice + lý do, trạng thái thanh toán suy diễn lại từ tổng (paid − refunded).
- Hủy chuyến sau CONFIRMED (G-hủy ở §3.1) bắt buộc đi kèm quyết định tài chính: mức phạt/hoàn theo điều khoản hợp đồng (clause chuẩn trong template — thêm clause "chính sách hủy" vào template seed).
- SchoolRep chỉ xem hóa đơn/trạng thái thanh toán của trường mình.

---

## 7. Thông báo (chuẩn hóa một bảng duy nhất)

Mức ưu tiên chuẩn: `CRITICAL / HIGH / NORMAL / LOW` (bỏ từ vựng Low/Medium/High/Critical của BR-SRS-103).

| Sự kiện                                                                                                                  | Người nhận                                             | Ưu tiên | Fallback                    |
| -------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------- | --------- | --------------------------- |
| Missing student, incident CRITICAL                                                                                         | TM, tất cả Guide, Ops (+ Parent liên quan khi resolve) | CRITICAL  | Push retry 2' + Email + SMS |
| Incident HIGH, tracker offline/pin yếu                                                                                    | TM, Ops                                                   | HIGH      | Push retry 5' + Email       |
| Booking mới, đề xuất mới/kết quả, hợp đồng chờ duyệt/kết quả, plan chờ duyệt/kết quả, sĩ số xác nhận | Actor kế tiếp trong luồng (theo RACI §2)              | NORMAL    | –                          |
| Media approved, checkpoint update                                                                                          | Parent/Observer đúng scope                              | NORMAL    | –                          |
| Nhắc lịch, follow-up thanh toán                                                                                         | Sales, SchoolRep                                          | LOW       | –                          |

Nguyên tắc: Parent chỉ nhận thông báo liên quan con mình; mọi thông báo deep-link đến màn hình xử lý; CRITICAL yêu cầu acknowledge.

---

## 8. Decision Log — các mâu thuẫn đã phân xử

| #   | Mâu thuẫn (nguồn)                                                                                                    | Quyết định trong tài liệu này                                                                                                                                                                           | Lý do                                                                                                                                              |
| --- | ----------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| Q1  | 2 hệ BR trùng ID khác nội dung (`business_rule.md` 83 rule vs SRS §5.1 121 rule)                                 | `business_rule.md` là chuẩn trích dẫn `BR-xx`; rule phụ lục SRS gọi `BR-SRS-xx`; cần hợp nhất về 1 file trong đợt sửa SRS                                                                 | Traceability matrix đã theo business_rule.md; tránh map sai rule khi đọc chéo                                                                 |
| Q2  | Booking state: BR-117 (8 trạng thái) vs SRS §3.1.4 (draft→proposed→…→archived) vs swimlane (Pending/Rejected)    | Enum code 11 giá trị (§3.1) là chuẩn duy nhất                                                                                                                                                           | Đã implement + có state machine tường minh + history                                                                                           |
| Q3  | Vòng đời Contract: ADR-04 duyệt-sau-ký vs ADR-ALT-02 duyệt-trước-ký                                            | **Duyệt trước ký** cho cả 2 kênh (auto-approve có điều kiện cho ONLINE)                                                                                                                       | Code đã theo ALT; duyệt sau ký là ngược thực tế đàm phán; cần amendment ADR-04 + sửa workflow_booking.md                              |
| Q4  | Rule tạm Sales finalize skip TM (2026-07-06)                                                                           | **Bãi bỏ** — thay bằng routing duyệt có điều kiện                                                                                                                                              | Không thể để kênh không kiểm soát nội dung hợp đồng; xung đột lợi ích sale                                                          |
| Q5  | Thời điểm nộp roster: workflow_booking Phase 2 (khi tư vấn) vs BR-ROSTER-GATE (sau CONFIRMED)                     | **Sau CONFIRMED** (G5); báo giá chỉ cần số lượng                                                                                                                                                 | NĐ 13/2023 PII trẻ em; roster bản chất là dữ liệu hậu hợp đồng                                                                           |
| Q6  | OperationPlan status lệch 3 nguồn (workflow / ADR / code)                                                             | Bộ hợp nhất 8 trạng thái §3.4 (PENDING_PLANNING→PLANNING→IN_REVIEW→APPROVED→READY→IN_PROGRESS→COMPLETED, +CANCELLED)                                                                              | Phủ cả pha duyệt (BR-31/37) lẫn pha thực thi; giữ được IN_REVIEW/APPROVED của code, READY/IN_PROGRESS/COMPLETED của ADR; LOCKED ≡ READY |
| Q7  | TourInstance (SRS/workflows) không tồn tại trong code                                                                | `operation_plans.id ≡ tour_id`; trạng thái LIVE/COMPLETED của "TourInstance" map vào plan IN_PROGRESS/COMPLETED                                                                                        | Tránh bảng trung gian không mang dữ liệu; đã là hướng ADR roster-02                                                                       |
| Q8  | Parent-child link dài hạn (workflow_consent, FACE-IMP-005) vs parent_trip_links theo chuyến (ADR roster-02, V35/V36) | **parent_trip_links theo chuyến** là nguồn quyền theo dõi; tách riêng quyền giám hộ dữ liệu sinh trắc (chính sách chọn ở §9)                                                          | Privacy mạnh hơn; link dài hạn trỏ dữ liệu per-booking vốn đã gãy ngữ nghĩa                                                            |
| Q9  | Ai được liên kết con bằng quét khuôn mặt (FACE-IMP-005 BR-PAR-08)                                              | **Cấm** — chỉ OTP theo SĐT trong roster                                                                                                                                                             | Người lạ có ảnh trẻ có thể chiếm quyền xem hồ sơ/vị trí — rủi ro an toàn trẻ em nghiêm trọng                                    |
| Q10 | Face auto-present ≥ 0.72 (FACE-IMP-003) vs face-chỉ-là-gợi-ý (BR-39, LI-03)                                        | **Không auto-present** — mọi kết quả face phải được Guide/Teacher xác nhận                                                                                                                   | An toàn trẻ em là mục tiêu trung tâm; nhận nhầm mặt trong điểm danh là lỗi nghiêm trọng nhất có thể                               |
| Q11 | Consent scope tên lệch (MEDIA_SHARING/LIVE_STREAM/SELECTED_TRACKER vs MEDIA_AND_LIVESTREAM/INDIVIDUAL_TRACKER…)      | Chuẩn 4 scope: FACE_ATTENDANCE, MEDIA_VISIBILITY, LIVESTREAM_ACCESS, INDIVIDUAL_TRACKER                                                                                                                      | Theo workflow_consent (rõ nhất, media và livestream là 2 quyền khác nhau)                                                                     |
| Q12 | Parent nộp giấy ủy quyền trong app (SRS §2.6.2/2.6.3) vs school-managed paper (EX-09, BR-23/24)                    | **School-managed paper** — Parent chỉ xem; riêng yêu cầu thu hồi dữ liệu sinh trắc có hiệu lực ngay                                                                                         | EX-09 là quyết định phạm vi MVP; 2 diagram SRS phải sửa                                                                                      |
| Q13 | Guide có trong danh sách moderator media (workflow_incident_media)                                                    | Moderator = Ops/TM; Guide chỉ upload                                                                                                                                                                         | Không tự duyệt nội dung mình đăng                                                                                                            |
| Q14 | Ai start livestream (Guide theo §2.6.6 vs Teacher/Acc.Parent theo BR-59)                                               | **Tour Guide là streamer chính** (khớp thiết kế LiveKit đã implement — token canPublish cho Guide); Teacher/Acc.Parent theo cấu hình                                                          | Code/mobile đã xây quanh Guide; BR-59 cần sửa                                                                                                  |
| Q15 | Booking không hủy được sau IN_CONSULTATION; refund quay về PAID                                                   | Bổ sung đường hủy 3 mức (§3.1) + refund record riêng (§6)                                                                                                                                            | Nghiệp vụ tour học sinh rất dễ hoãn/hủy (thời tiết); thiếu đường hủy là khoảng trống vận hành thật                              |
| Q16 | Tracker target: GROUP/VEHICLE/GUIDE/CHILD (BR-SRS-42) vs vehicle + selected student (LI-01/EX-02, ADR-01)               | **VEHICLE (mặc định, bắt buộc) + SELECTED_STUDENT (có điều kiện)** — không tracking nhóm                                                                                                    | Report1 đã loại trừ; ADR-01 Accepted                                                                                                            |
| Q17 | Sales phân bổ: claim first-come-first-served (EDS-000) vs round-robin (ALT-TDD regression)                            | Ghi nhận**claim từ hàng đợi** là hành vi chuẩn ONLINE hiện tại; OFFLINE gán thẳng sale tạo; nếu Product muốn tất định → đổi sang round-robin có decline (1 quyết định BA, §9) | Cần đối chiếu code thật trước khi viết thêm tài liệu về round-robin                                                                     |
| Q18 | Notification priority từ vựng lệch                                                                                   | CRITICAL/HIGH/NORMAL/LOW                                                                                                                                                                                      | Theo business_rule.md BR-53                                                                                                                         |
| Q19 | Điều khoản dịch vụ (bữa ăn/mũ/vé...) model đến đâu; ops nhắc việc kiểu gì | **3 tầng** (ADR-BOOKING-service-line-items): cột+gate (xe/HDV/#người lớn) · service line item catalog-backed + cờ `ops_relevant` (bữa ăn/mũ/vé) · clause (nghĩa vụ prose). Hợp đồng SINH từ line item (`{{danh_sach_dich_vu}}`); line `ops_relevant` → seed `operation_prep_tasks` (checkbox+due→remind). Tài chính tracking-only: không enforce thời điểm cọc; hoàn tiền manual + policy tùy chọn | Structure theo consumer, không theo đầy đủ; cấu trúc tối thiểu để remind = line item + 1 cờ, không cột-mỗi-loại |
| Q20 | 2 mô hình itinerary lệch: `tour_package_itinerary_item` (có title/description/sort_order) vs `booking_itinerary_items` (không) — cái nào đúng | **Package giàu hơn là đúng** → booking THÊM `title/description/sort_order` để mô tả bước sống sót qua copy package→booking→operation_checkpoints. Package→booking hiện là **template-read** (`ProposalTemplateResponse` prefill form, sale sửa) — hợp lý; cần sửa: map giờ theo `desired_tour_date` (không `Instant.now()`), mang title/description, và (ADR-PLATFORM) package nên dùng giờ tương đối day_no+time_of_day | Booking đúng về THỜI GIAN (tuyệt đối, có ngày thật); package đúng về ĐỘ GIÀU; package `start_time` tuyệt đối là chỗ sai (template không nên có ngày thật) |
| Q21 | Trigger `READY → IN_PROGRESS`: ADR chỉ ghi nhãn "ngày đi", chưa từng nghiên cứu ai/khi nào/cách nào kích hoạt — code xác nhận **không có nơi nào** (backend/web/mobile) từng gọi event `START` | **Tự động** khi mở `AttendanceSession` đầu tiên tại checkpoint `kind=PICKUP` của plan (guard: đúng `planned_date`) + Operator/TM có force-start thủ công dự phòng — chi tiết nghiên cứu §8.2 | Khớp thực tiễn ngành field-trip apps (start gắn liền lúc điểm danh lên xe, không phải nút rời dễ quên); nhiều xe → xe đầu boarding là đủ, không chờ đủ N xe (khớp convoy doctrine) |

---

## 8.1 Nghiên cứu mô hình phân công: gán booking cho Sale vs gán Operation Plan cho Operator (2026-07-19)

Nghiên cứu thực tiễn ngành (CRM lead distribution + tour operations/field-service dispatch) để trả lời: cách gán hiện tại (round-robin cho Sale) có thực tế/đúng đắn không, và Operator nên gán kiểu gì.

**Luận điểm cốt lõi: đây là HAI bài toán khác nhau, KHÔNG dùng chung cơ chế.**

| | Gán booking → Sale | Gán operation plan → Operator |
|---|---|---|
| Bản chất | phân phối **cơ hội doanh thu** (lead) | phân công **khối lượng công việc** (dispatch) |
| Tối ưu | tốc độ phản hồi, công bằng, tỉ lệ chốt | khớp kỹ năng/năng lực, cân tải, **không trùng ngày**, địa lý |
| Round-robin | hợp lý có điều kiện | **sai bản chất** (rotation mù bỏ qua lịch/tải) |

**Phía Sale:** round-robin là phương pháp có thật, dùng rộng rãi (công bằng, minh bạch, tự động), nhưng thực tế hiếm ai dùng thuần — luôn **hybrid**: round-robin default + lớp territory/weighting/availability + SLA reassignment. Nhược điểm round-robin thuần: chỉ đếm số lead không cân tải thật; bỏ qua chuyên môn; gán cho rep đang bận/nghỉ; thất bại "âm thầm" (mọi chỉ số tệ đi một chút). **Với bối cảnh KTBMS** (bán tour trường = B2B quan hệ dài hạn, có tính lãnh thổ, volume thấp ~vài booking/ngày): **account/territory-sticky thực tế hơn round-robin** — booking của trường cũ nên tự về sale đang phụ trách trường đó; round-robin chỉ nên áp cho **trường mới chưa có ai phụ trách**. Round-robin thuần chỉ tỏa sáng ở inbound volume lớn nơi tốc độ+công bằng > quan hệ (không phải trường hợp này).

**Phía Operator:** đây là **dispatch công việc** — ngành field-service/tour-ops match theo kỹ năng + năng lực còn trống + địa lý + **không đè lịch cùng ngày**. Round-robin hỏng: 2 tour cùng ngày không thể cùng 1 operator dù "công bằng"; operator ôm 3 chuyến/tuần không nên nhận chuyến 4. Thực tế: điều phối viên/trưởng nhóm phân công theo lịch+tải (PUSH), hoặc operator tự nhận từ hàng chờ (PULL). Đội nhỏ + volume thấp → **self-claim (PULL) là lựa chọn MVP**, nhất quán với pattern claim booking đã có trong code, tránh bẫy round-robin. Điều bắt buộc dù PUSH/PULL: **cảnh báo/chặn trùng ngày cho cùng operator** (capacity-aware) — đây mới quyết định an toàn vận hành, không phải "công bằng rotation".

**Quyết định (áp dụng):**
- **Sale ← booking:** giữ claim-queue hiện có làm chính; thêm **account-sticky** (trường cũ → sale phụ trách); round-robin **chỉ cho trường mới**. Bỏ dần round-robin thuần.
- **Operator ← operation plan:** **self-claim** từ pool `PENDING_PLANNING` (bê pattern `claim`/`nextSalesStaffAfter` của booking); thêm field `lead_operator_staff_profile_id`; sau này bổ sung cảnh báo trùng ngày. → quyết định của stakeholder 2026-07-19 (hướng self-claim).

**Sources:** [LeanData — Round Robin Best Practices](https://www.leandata.com/blog/round-robin-lead-distribution-best-practices/) · [Default — Round Robin Assignment & khi nào hỏng](https://www.default.com/post/round-robin-assignment) · [Kubaru — Round Robin drawbacks](https://kubaru.io/blog/round-robin-salesforce-assignment-how-to-set-up-lead-distribution/) · [Bokun — Tour Operations Management](https://www.bokun.io/tour-operations-management) · [Atlasperk — Tour Operations stages](https://atlasperk.com/guides/operations-compliance-for-travel/operations-management/) · [item.com — Field Service Workload Balancing](https://www.item.com/field-management-system/technician-management-workload-balancing) · [Oracle Field Service — Work Skills & Conditions](https://docs.oracle.com/en/cloud/saas/field-service/farcu/c-work-skills-and-work-skill-conditions.html)

---

## 8.2 Nghiên cứu: khi nào Operation Plan nên chuyển READY → IN_PROGRESS (2026-07-23)

Rà code xác nhận: state machine có sẵn transition `READY --START--> IN_PROGRESS`, nhưng **không có bất kỳ endpoint/nút bấm/job lịch nào trong toàn bộ backend, web, mobile từng gọi event này** — ADR gốc (`ADR-OPPLAN-state-machine-and-seed`) chỉ ghi nhãn "ngày đi", chưa từng nghiên cứu ai/khi nào/cách nào kích hoạt. Hệ quả đã xác minh: gate theo `IN_PROGRESS` (Livestream — `LIV-011`) không bao giờ dùng được; điểm danh vẫn "sống" nhờ fallback riêng trong `AttendanceSessionService.ensureActiveTour()` (kiểm `booking.status=ONGOING` HOẶC `desired_tour_date=hôm nay`, hoàn toàn không kiểm `plan.status`).

**Nghiên cứu thực tiễn ngành** (4 nguồn, xem Sources cuối mục):

| Ngành | Pattern quan sát được | Áp dụng vào KTBMS |
|---|---|---|
| Field service management (kỹ thuật viên hiện trường) | Người có mặt bấm 1 nút ("Started") đổi trạng thái real-time — không tự động theo lịch hẹn (giờ thực tế luôn lệch kế hoạch) | Actor tại hiện trường kích hoạt, không phải hệ thống tự theo `planned_date` |
| App quản lý field trip trường học (đúng domain — SafeSteps Control, GoChaperone, FieldTripMe) | Tính năng "start/end trip one tap" do tài xế/chaperone bấm, luôn đi kèm bước check-in học sinh lên xe | Trigger nên gắn liền hành động điểm danh lúc lên xe, không phải một nút tách rời dễ quên |
| Convoy doctrine (đoàn nhiều xe — sát tình huống nhiều xe/plan của KTBMS) | "Convoy begins only at convoy commander's signal" — 1 tín hiệu cho cả đoàn, không chờ từng xe báo riêng | Xe đầu tiên bắt đầu là đủ để coi cả plan "vận hành", không chờ đủ N xe |
| Automation pattern (Jira: auto-chuyển "In Progress" khi phát hiện commit đầu tiên) | Trạng thái tự đổi theo **hành động thật đầu tiên đã xảy ra**, không cần thao tác thừa | Tận dụng hành động Guide đằng nào cũng phải làm (mở điểm danh Đón) làm trigger, thay vì thêm nút mới |

**Quyết định (áp dụng):**
- **Trigger chính**: tự động chuyển `READY → IN_PROGRESS` (đồng bộ `booking → ONGOING`) khi `AttendanceSession` **đầu tiên** của plan được mở tại checkpoint `kind=PICKUP`.
- **Nhiều xe**: không chờ đủ mọi xe — phiên điểm danh Đón đầu tiên của **bất kỳ xe nào** trong plan là đủ để trigger toàn plan.
- **Guard**: chỉ tự trigger nếu `plan.plannedDate` == hôm nay (tránh mở nhầm sớm/test).
- **Dự phòng thủ công**: Operator hoặc Tour Manager có hành động force-start riêng cho trường hợp bất thường (lệch ngày có lý do, plan không qua flow điểm danh chuẩn).
- **Vai trò**: actor thực tế kích hoạt là Guide/Teacher (gián tiếp, qua hành động điểm danh) — không phải Operator, không phải Tour Manager, không phải cron tự động theo ngày.

**Sources:** [SafeSteps Control](https://apps.apple.com/no/app/safesteps-control/id6670721936?l=nb) · [Top 10 Best Field Trip Software of 2026](https://wifitalents.com/best/field-trip-software/) · [Best Field Trip Software 2026](https://gitnux.org/best/field-trip-software/) · [Repair-CRM — Real-Time Job Status Updates](https://www.repair-crm.com/2026/04/14/real-time-job-status-updates-the-field-service-guide-to-efficiency) · [Jira automation triggers](https://support.atlassian.com/cloud-automation/docs/jira-automation-triggers/) · [Convoy Commanders Guide (US Army Reserve)](https://www.usar.army.mil/Portals/98/Documents/Publications/PAMS/Convoy%20Commanders%20Guide.pdf) · [FM 55-65 Convoy Operations](https://www.globalsecurity.org/military/library/policy/army/fm/55-65/ch5.htm)

---

## 9. Câu hỏi mở cần stakeholder chốt (không tự quyết trong tài liệu này)

1. **Ngưỡng giá trị hợp đồng** bắt buộc TM duyệt (đề xuất khởi điểm 100.000.000 VNĐ)?
2. **Mốc chốt roster** X ngày trước khởi hành = bao nhiêu (đưa vào clause template hợp đồng)? Ops override sau chốt có bắt buộc lý do (khuyến nghị: có)?
3. **Grace period parent_trip_links** sau COMPLETED: 7 ngày? Hay read-only vĩnh viễn với media đã match đúng con mình?
4. **Chính sách dữ liệu sinh trắc học**: (a) xóa theo chuyến (đồng nhịp link) hay (b) guardian-link dài hạn chỉ để quản lý consent/xóa? — phải chốt trước khi làm parent-facing face features.
5. **Model face embedding chính thức**: InsightFace backend hay TFLite on-device? (embedding khác model không so khớp được — hiện 3 tài liệu dùng 3 model.)
6. ~~**Phân bổ booking ONLINE**: giữ claim tự nhận hay chuyển round-robin/territory?~~ → **Đã nghiên cứu & khuyến nghị §8.1** (account-sticky + round-robin cho trường mới cho Sale; self-claim cho Operator). Còn lại: stakeholder xác nhận có làm account-sticky ở MVP hay để phase sau.
7. **Số ngày retention cụ thể** cho media / livestream recording / telemetry (thay X/Y/Z).
8. **Số phụ huynh tối đa/học sinh**: 2 (BR-17) hay theo chính sách trường (BR-SRS-12)?
9. Kênh ONLINE có cần mốc "trường đồng ý miệng" tách khỏi hợp đồng, hay cũng hợp nhất contract-as-acceptance?
10. Escalation missing student: trần thời gian trước khi bắt buộc báo cơ quan chức năng + trạng thái kết thúc khi không tìm thấy (hiện vòng lặp không có điều kiện dừng).
11. **Mức bảo hiểm/người** chuẩn đưa vào clause template hợp đồng (ví dụ các gói phổ biến 20/50/100 triệu VNĐ/người/vụ — cần hỏi báo giá nhà bảo hiểm)? Phí bảo hiểm do công ty chịu hay tính vào đơn giá tour?
12. Trường đã tự mua bảo hiểm cho học sinh (bảo hiểm tai nạn học đường…): điều khoản loại trừ thế nào — Luật Du lịch cho phép miễn khi khách đã có bảo hiểm cho toàn bộ chương trình; khi đó có bắt buộc trường nộp bằng chứng bảo hiểm vào hệ thống để vẫn qua gate G16 không?
13. **Dữ liệu dị ứng CRITICAL do ai chịu trách nhiệm cuối:** GV chủ nhiệm hay Parent? Nếu Parent khai mà GV chưa duyệt kịp trước `roster_locked_at` thì xử lý thế nào (chặn READY hay cảnh báo)?
14. **Chuẩn hóa danh mục dị ứng thực phẩm** (đậu phộng/hải sản/trứng/sữa/gluten…) thành enum để đối chiếu máy với thực đơn, hay để text tự do? Enum an toàn hơn cho việc cảnh báo tự động nhưng cần chốt danh sách.
15. **(G-COORD, mới 2026-07-18; có phương án 2026-07-19)** Sau khi V38 bỏ destination-neo, **lưu lat/long của trường ở đâu** cho điểm Đón/Trả (tracking/geofence)? Thêm 2 cột vào `schools`, hay bảng `school_locations` riêng, hay nhập tọa độ ngay trong operation plan? Ai nhập (SchoolRep lúc đăng ký / Operator lúc lập plan)? — **Phương án kỹ thuật đã có**: Map4D `autocomplete + details(placeId)` (đã thay TrackAsia) resolve địa chỉ → lat/long; chỉ cần chốt lưu ở đâu + ai nhập.

---

## 10. Việc phải làm để tài liệu/code khớp bản chuẩn này (ưu tiên giảm dần)

| #  | Việc                                                                                                                                                                                    | Loại     | Ghi chú                                                  |
| -- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------- | --------------------------------------------------------- |
| 1  | Gỡ rule tạm`finalize` skip-TM; bật routing duyệt ADR-ALT-02 cho mọi kênh                                                                                                         | Code      | Q4 — khoảng trống kiểm soát đang tồn tại thật    |
| 2  | ~~Bật `@EnableMethodSecurity`~~ ✅ **ĐÃ XONG** (SecurityConfig:32, dùng hasAuthority) + V39 seed catalog permission — còn lại: rà các module mới có gán đúng permission chưa | Code | §11.6 — hết là blocker |
| 3  | Enforce gate roster CONFIRMED ở**mọi** đường import + đồng bộ EDS_Student_Roster_Import với OPPLAN-EDS                                                                    | Code+Docs | Q5                                                        |
| 4  | Bổ sung transitions hủy (PROPOSAL_SENT/ACCEPTED/CONFIRMED→CANCELLED) + thu hồi đề xuất + đồng bộ ONGOING/COMPLETED từ plan                                                    | Code      | Q15                                                       |
| 5  | Nâng OperationPlanStatus theo §3.4 (thêm PLANNING/READY/IN_PROGRESS/COMPLETED/CANCELLED) + SQL tay                                                                                    | Code      | Q6                                                        |
| 6  | Gỡ kênh liên kết con bằng quét mặt; gỡ auto-present ≥0.72                                                                                                                       | Code+Docs | Q9, Q10 — an toàn trẻ em                               |
| 7  | Viết lại`workflow_booking.md`, `workflow_operation_planning.md`, `workflow_consent_authorization.md` theo tài liệu này; sửa 2 diagram SRS §2.6.2/2.6.3; amendment ADR-03/04 | Docs      | Q3, Q5, Q12                                               |
| 8  | Hợp nhất BR: 1 file duy nhất, đổi số phụ lục SRS                                                                                                                                 | Docs      | Q1                                                        |
| 9  | Scheduled job cho roster retention + (nếu giữ) proposal nhắc hạn                                                                                                                     | Code      | hiện trigger tay                                         |
| 10 | Hoàn tất snapshot catalog→booking (ADR-PLATFORM) để hợp đồng đã ký không trôi theo catalog                                                                                  | Code      | rủi ro pháp lý đang mở                               |
| 11 | Chuẩn hóa HTTP error convention (bỏ map 401/403/409→200 body-status) — quyết định 1 lần toàn dự án                                                                           | Code      | ảnh hưởng test/FE/monitoring                           |
| 12 | Đánh dấu superseded: ADR-BOOKING-roster-…-01 (bởi -02), KTBMS-ADMIN-EDS-001 (bởi IAM-EDS-003), parent_child_links (deprecated → retire sau khi AI tool đổi query)               | Docs      | tránh đọc nhầm bản cũ                               |
| 13 | **Reconcile attendance với F1**: đổi `attendance_sessions.tour_id` từ `booking_id` sang `operation_plans.id`; validate `checkpoint_id` theo `operation_checkpoints` (hiện text tự do) | Code | attendance đã xây trước, phải sửa khi core plan xong |
| 14 | **Thêm dữ liệu y tế/dị ứng**: bảng `roster_student_medical` + cột y tế trong template Excel roster + luồng nhập (trường/GV/Parent) + gate G17 bữa ăn | Code+Docs | §GĐ3.X — an toàn tính mạng, không để phase sau |
| 15 | **Loại checkpoint MEAL** + bước "xác nhận bữa ăn an toàn" trong checklist (Operator gọi nhà hàng theo dị ứng thực phẩm) | Code | phụ thuộc operation_checkpoints (core plan) + dữ liệu y tế |

---

## 11. Trình tự phát triển & bản đồ phụ thuộc (roadmap chia việc)

> Bổ sung 2026-07-17 theo định hướng phân kỳ của stakeholder. Mục đích: chia việc cho nhiều người mà **không phải sửa lại phần đã code**. Ký hiệu: ✅ đã có trong code · 🔶 có một phần / cần sửa lại · ⬜ chưa làm.

### 11.1 Nguyên tắc chia song song

Hai việc chỉ được làm **song song** khi thỏa cả 3 điều kiện:

1. Khác bounded context — không cùng ghi một bảng / một state machine;
2. Chỉ giao tiếp qua **hợp đồng giao diện đã đóng băng** (UUID tham chiếu + enum trạng thái + tên event + error code);
3. Điểm hội tụ (nếu có) được giao cho đúng **1 người own**.

Mọi thay đổi **state machine dùng chung** (Booking, OperationPlan, Contract) là việc **tuần tự** — phải chốt xong trước khi chia nhánh. Đây chính là nguồn gốc của các lần "phát sinh phía sau phải sửa phần đã code": nhánh sau đổi transition/enum mà nhánh trước đã build UI + test quanh bộ cũ.

### 11.2 Năm hợp đồng giao diện phải đóng băng TRƯỚC khi chia việc (F1–F5)

| # | Hợp đồng | Nội dung chốt | Module bị vỡ nếu đổi sau |
|---|---|---|---|
| **F1** | Định danh chuyến | `tour_id ≡ operation_plans.id`, `checkpoint_id ≡ operation_checkpoints.id`, `group_id ≡ operation_groups.id` (Q7) | media, face, attendance, tracking, AI tool |
| **F2** | Sync roster→plan | upsert `operation_plan_students` REGISTERED/WITHDRAWN theo `roster_identity_hash` + mốc `roster_locked_at` — ✅ đã implement | roster, ops, parent link |
| **F3** | Gate ủy quyền | 4 scope chuẩn (Q11) + 1 API check dùng chung cho mọi module | face, media, livestream, tracker cá nhân |
| **F4** | Catalog notification | tên event + payload + priority (§7) | mọi module từ GĐ booking trở đi |
| **F5** | Convention lỗi | HTTP status thật hay body-status (§10 mục 11) + prefix error code | FE + toàn bộ test |

Chốt F1–F5 chỉ tốn một buổi họp — nhưng là bảo hiểm rẻ nhất chống rework.

### 11.3 Bản đồ phụ thuộc

```mermaid
flowchart TB
    subgraph S0["0 · Nền tảng"]
        AUTH["Auth cơ bản ✅"] --> ACCM["Account management ✅"]
        ACCM --> PROV["Profile provisioning + management 🔶<br/>vá gap: gán role không tạo profile"]
        PROV --> PERM["Bật @EnableMethodSecurity<br/>+ permission động ADR-05 ⬜"]
    end

    subgraph S1["1 · GĐ0 Khám phá"]
        DST["Destination ✅"] --> ACT2["Activity ✅"]
        ACT2 --> PKG2["Tour Package 🔶<br/>rule publish + cờ stub/verified"]
    end

    subgraph S2["2 · GĐ Booking"]
        BKG["Booking ✅"] --> VER["BookingVersion ✅"]
        VER --> CTR["Contract 🔶<br/>gỡ skip-TM, bật routing duyệt Q4"]
        CTR --> CXL["Transitions hủy + thu hồi đề xuất ⬜ Q15"]
        CTR --> INV2["Invoice + ghi nhận cọc ⬜<br/>kéo LÊN từ hậu tour"]
    end

    NOTI["Notification skeleton ⬜ - F4"]

    subgraph S3["3 · GĐ Prep — 2 nhánh song song"]
        OPC["Operation Plan core 🚧 ĐÃ GIAO - GiapPQ, làm ngay<br/>THỰC TẾ: plan vẫn là STUB trần id/booking/status<br/>chưa có planned_date/roster_locked_at/lead<br/>chưa có bảng groups/vehicles/checkpoints, seed CHƯA làm<br/>đóng băng F1 + F2 cho các nhánh sau"]
        ROS["Roster management ✅ gate CONFIRMED<br/>V37: roster gắn THẲNG operation_plan_id<br/>operation_plan_students đã bị DROP"]
        MED2["Dữ liệu y tế/dị ứng ⬜ MỚI<br/>roster hiện chỉ có notes chung chung"]
        APM["Parent link + accompanying parent 🔶 V35/V36"]
        ASR["Ủy quyền 4 scope ⬜ - F3<br/>blocker của GĐ vận hành"]
        INS["Assurance = bảo hiểm chuyến ⬜<br/>nhập thông tin + upload scan + TM verify<br/>mua SAU chốt roster - G16"]
        VEH["Vehicle assignment ⬜"]
        GDA["Guide assignment ⬜"]
        TRK["Tracker registry + assignment 🔶"]
        CKL["Checklist management ⬜<br/>gồm mục xác nhận bữa ăn an toàn - G17"]
        RDY["READY gate - 1 người own ⬜"]
        OPC --> VEH & GDA & TRK & CKL --> RDY
        ROS --> MED2 --> RDY
        ROS --> APM
        ROS --> ASR --> RDY
        ROS --> INS --> RDY
        MED2 -.dị ứng thực phẩm.-> CKL
    end

    subgraph S4["4 · GĐ Vận hành — 5 nhánh song song sau F1+F3+F4"]
        ATTD["Attendance + face 🔶 ĐÃ XÂY TRƯỚC<br/>dùng booking_id làm tour_id + checkpoint_id text tự do<br/>PHẢI reconcile theo F1 khi core xong"]
        MEDA["Media 🔶"]
        LIVE2["Livestream 🔶<br/>đồng bộ lại doc sai stack"]
        INCD["Incident ⬜"]
        TRKG["Tracking + swap tracker ⬜"]
    end

    subgraph S5["5 · Đóng tour + hậu tour"]
        CLOSE["End-tour checklist → COMPLETED ⬜"]
        RETR["Thu hồi tracker ⬜"]
        FDBK["Feedback ⬜"]
        SETT["Tất toán + refund ⬜"]
    end

    subgraph S6["6 · GĐ cuối"]
        STAT["Thống kê / báo cáo ⬜"]
        PRIV["Retention jobs / privacy ⬜"]
    end

    S0 --> S1 --> S2
    S2 --> NOTI --> S3
    S2 -->|CONFIRMED| S3
    S3 -->|"F1+F2+F3 đóng băng, READY chạy được"| S4
    S4 --> S5 --> S6
```

### 11.4 Đánh giá từng nhóm song song trong kế hoạch phân kỳ

| Nhóm trong kế hoạch | Kết luận | Điều kiện / điều chỉnh |
|---|---|---|
| Auth → account → profile | ✅ đúng thứ tự | Thêm bước 4 bắt buộc: bật `@EnableMethodSecurity` + permission động (ADR-05) — nếu bỏ qua, mọi module sau viết phân quyền trên nền không chạy runtime; đồng thời vá gap provisioning profile (gán role/duyệt không tạo profile → lỗi BKG_PROFILE_NOT_FOUND lan sang mọi module dùng profile) |
| Destination → Activity → TourPackage | ✅ đúng (chuỗi FK) | Phần lớn đã có trong code; việc còn lại là tinh chỉnh: rule chặn publish khi itinerary rỗng, cờ hoàn thiện stub/verified, quyền view chéo cho Operator (gap ACTIVITY_VIEW khi lắp itinerary) |
| Booking → Version → Contract | ✅ đúng (chuỗi FK) | Đã implement phần lớn. **Trước khi "tạm dừng" nhánh này phải đóng 2 nợ: gỡ skip-TM (Q4) và bổ sung transitions hủy/thu hồi (Q15)** — đây là state machine dùng chung, để nợ thì mọi nhánh sau xây quanh bộ transition sẽ phải sửa theo |
| roster ∥ teacher ∥ accompanying-parent | ⚠ không hoàn toàn song song | Roster ✅ độc lập (đã xong phần lớn). **Accompanying-parent phụ thuộc roster** (SĐT hash → OTP → parent_trip_links) → làm **sau** roster. **Teacher: khuyến nghị HOÃN** — ADR roster-02 đã chốt lưu `teacher_name/phone` dạng text trên operation_groups cho phase này; module Teacher đầy đủ đụng Identity context (cần auth-dev sign-off) và chưa cần cho MVP |
| → assurance = **bảo hiểm chuyến** (làm rõ 2026-07-17) | ✅ đúng vị trí sau roster | Module NHẸ (1 bảng `operation_plan_insurances` + upload scan + TM verify — chi tiết ở GĐ3): mua sau chốt roster vì nhà bảo hiểm cần danh sách họ tên + DOB; là điều kiện READY (G16); ghi bảng riêng → song song an toàn với vehicle/guide/tracker/checklist. "Upload ảnh là đủ" đúng về cốt lõi, nhưng cần thêm ~6 trường metadata + bước TM verify + 2 cảnh báo (ngày hiệu lực, sĩ số) — vì ảnh scan không tự cảnh báo hết hạn khi dời ngày hay thiếu người khi trường nộp thêm học sinh |
| (thiếu trong kế hoạch) **Ủy quyền 4 scope** | ➕ phải bổ sung như một mục riêng | Trước đây bị đọc nhầm vào "assurance". Là **blocker của cả GĐ vận hành** (face/media/livestream/tracker cá nhân đều check gate F3) — phải xong **trước khi chia 5 nhánh vận hành**, không phải "việc cuối của prep" |
| vehicle ∥ guide ∥ tracker ∥ checklist | ✅ song song được, sau 1 tiền đề | Phải dựng **Operation Plan core** trước. **Đính chính hiện trạng code:** plan hiện chỉ là **stub trần** (id/booking/version/status) — bảng `operation_groups/vehicles/checkpoints` **chưa tồn tại**, `planned_date`/`roster_locked_at`/`lead` **chưa có**, seed từ booking **chưa làm**. Nên core này là việc thật, không phải "đã có sẵn". 4 việc ghi 4 bảng khác nhau → an toàn; hội tụ duy nhất ở validator READY → giao 1 người own |
| roster (nhập liệu) + dữ liệu y tế/dị ứng | ➕ bổ sung, ưu tiên an toàn | **Roster hiện KHÔNG có trường y tế có cấu trúc** (chỉ `notes` chung chung). Thêm bảng `roster_student_medical` + cột y tế trong template Excel (§GĐ3.X). Dị ứng thực phẩm nối sang checklist bữa ăn (G17) — an toàn tính mạng, không được để phase sau |
| nhánh (roster/ủy quyền) ∥ nhánh (phân bổ tài nguyên) | ✅ an toàn | Giao diện duy nhất giữa 2 nhánh là F2 (đã implement) + thống nhất ngữ nghĩa `roster_locked_at` |
| checklist checking → rồi mới vận hành | ⚠ nghiệp vụ đúng, dev không cần chờ | Các module vận hành chỉ cần plan ở IN_PROGRESS (mock/seed được); điều kiện thật để chia việc là **F1+F3+F4 đóng băng**, không phải checklist xong |
| media ∥ livestream ∥ attendance ∥ incident ∥ tracking | ✅ song song được, 3 điều kiện | (1) F1+F3+F4 đóng băng; (2) attendance ↔ media dùng chung pipeline face-match → cùng 1 người làm hoặc tách interface FaceMatchService rõ ràng; (3) chốt **một** model embedding duy nhất (§9 câu 5). **Cảnh báo hiện trạng: attendance ĐÃ được xây trước** (bảng `attendance_sessions/records`, service JdbcTemplate) nhưng dùng `tour_id = booking_id` và `checkpoint_id` là UUID text tự do không có bảng checkpoint — **VI PHẠM F1**. Khi core plan xong phải reconcile: đổi `tour_id` sang `operation_plans.id` + validate checkpoint theo `operation_checkpoints`. Đây chính là ví dụ "phát sinh phía sau phải sửa phần đã code" → làm sớm F1 để attendance sửa 1 lần |
| payment update ở hậu tour | ⚠ tách đôi | **Invoice + ghi nhận cọc thuộc GĐ booking** (ngay sau CONFIRMED — gate G14): hợp đồng đã chốt % cọc, không có invoice thì Sales không theo được công nợ trong suốt các chuyến đầu. Hậu tour chỉ còn tất toán + refund |
| (thiếu trong kế hoạch) | ➕ bổ sung | **Notification skeleton (F4)** ngay sau GĐ booking — mọi module sau đều bắn event, để muộn thì mỗi người tự chế một kiểu rồi phải gom lại; **Audit log** dùng chung; thống kê GĐ cuối ăn theo status history (BR-118) — đã có nền, chỉ cần giữ kỷ luật ghi history ở mọi module |

### 11.5 Thứ tự khuyến nghị (kế hoạch gốc + điều chỉnh)

1. **Đóng nợ nền tảng (tuần tự, ngắn):** gỡ skip-TM → bật method security + permission động → vá profile provisioning → **họp chốt F1–F5** (nửa ngày).
2. **GĐ0 + GĐ booking:** chỉ còn tinh chỉnh (rule publish, transitions hủy/thu hồi, **invoice cọc**).
3. **Operation Plan core** (1 người — **đã giao GiapPQ, 2026-07-17, ưu tiên làm ngay**) — chìa khóa mở toàn bộ GĐ prep; người làm core chịu trách nhiệm **công bố và đóng băng F1 + F2** (enum status §3.4, tên bảng/cột `operation_groups/vehicles/checkpoints`, quy tắc seed, ngữ nghĩa `roster_locked_at`) ngay khi schema chốt — các nhánh song song bám vào đó, không chờ core code xong.
4. **GĐ prep — 2 nhánh song song:** (a) roster → accompanying-parent → ủy quyền 4 scope ∥ bảo hiểm chuyến (sau chốt roster); (b) vehicle ∥ guide ∥ tracker ∥ checklist → hội tụ READY gate (1 owner). Teacher hoãn (text field đủ dùng).
5. **GĐ vận hành — 5 nhánh song song** theo điều kiện 11.4 → hội tụ ở end-tour checklist.
6. **Đóng tour/hậu tour** (thu hồi tracker, feedback, tất toán/refund) → **GĐ cuối** (thống kê + retention jobs + rà quét privacy).

### 11.6 Cập nhật hiện trạng code sau merge origin/dev (2026-07-18)

Rà lại code sau khi merge origin/dev (commit `e870461` + `99e1d71`, migration V38–V42). Một số nhận định ở các mục trên đã **thay đổi** — ghi lại để không dùng nhầm bản cũ:

| Điểm | Trước | Nay (đã verify trong code) | Ảnh hưởng |
|---|---|---|---|
| **Method security** | `@PreAuthorize` inert (thiếu `@EnableMethodSecurity`) — blocker | ✅ **ĐÃ BẬT** `@EnableMethodSecurity` (SecurityConfig:32) + dùng `hasAuthority(permission)` | Nợ nền tảng #2 (§10) coi như xong phần khung; các module sau viết phân quyền chạy thật |
| **Catalog permissions** | seed bằng `CatalogPermissionSeeder` (dead code), lo Operator thiếu ACTIVITY_VIEW | ✅ V39 seed SQL: DESTINATION/ACTIVITY/TOURPACKAGE _VIEW/_MANAGE; **TOUR_OPERATOR_STAFF đã được cấp ACTIVITY_VIEW + DESTINATION_VIEW** | Gap "Operator không populate được dropdown activity" đã fix |
| **School anchor / Đón-Trả** | destination-neo per trường + 2 activity PICKUP/DROPOFF (ADR-BOOKING-student-pickup-dropoff) | 🔄 **ĐẢO THIẾT KẾ (V38)**: bỏ destination-neo, xóa `destinations.school_id`, xóa activity PICKUP/DROPOFF khỏi catalog; Đón/Trả nay là **slot** trong `booking_itinerary_items`/`tour_package_itinerary_item` (`kind`, `activity_id=NULL`); `SchoolAnchorService` đã xóa | Sạch hơn (không rác catalog). **Operation Plan core khi seed `operation_checkpoints` phải xử lý slot kind=PICKUP/DROPOFF không có activity_id** |
| **Tọa độ trường (tracking)** | lấy từ destination-neo (có lat/long) | ❌ **GAP MỚI (G-COORD)**: `schools` chỉ có `address_line` text, **không có lat/long**; destination-neo đã bỏ → không còn nguồn tọa độ điểm Đón/Trả | Tracking/geofence điểm đón-trả chưa có dữ liệu; cần thêm lat/long vào `schools` hoặc bảng school-location. **Câu hỏi mở #15** |
| **Itinerary item** | chỉ `activity_id + start_datetime` | ➕ V41: `tour_package_itinerary_item` thêm `title/description/sort_order`; `booking_itinerary_items` thêm `kind` | "Nội dung chuyến" giàu hơn; seed checkpoint có tiêu đề/mô tả/thứ tự |
| **Attendance checkpoint** | `checkpoint_id` nullable, text tự do | 🔶 V42: `attendance_records.checkpoint_id` **NOT NULL** + unique(session,checkpoint,student) + placeholder UUID cho legacy; **vẫn CHƯA có bảng `operation_checkpoints`** | Checkpoint nay là chiều bắt buộc của điểm danh nhưng chưa có thực thể checkpoint để trỏ — càng cần core plan; **F1 vẫn phải reconcile `tour_id`/`checkpoint_id`** |
| **Operation Plan core** | stub trần | ❗ **KHÔNG ĐỔI — vẫn stub trần** (id/booking/version/status). Chưa có planned_date/roster_locked_at/lead, chưa có 3 bảng con, chưa seed | Vẫn là việc chính của anh; các thay đổi trên **làm rõ hơn** input seed (slot kind, itinerary detail) |

**Tóm lại cho người làm Operation Plan core:** hai thứ mới cần đưa vào thiết kế seed — (1) `booking_itinerary_items` nay có `kind` (NORMAL/PICKUP/DROPOFF) và `activity_id` nullable → seed `operation_checkpoints` phải map cả slot Đón/Trả (không activity) lẫn hoạt động thường; (2) cần quyết định **nơi lưu tọa độ trường** cho điểm Đón/Trả trước khi làm cổng cứng tọa độ của READY (G-COORD). Phần method security + catalog permission đã sẵn sàng, không còn là blocker.

### 11.7 Cập nhật hiện trạng code sau merge origin/dev lần 2 (2026-07-19)

HEAD `c57a1d1` → **`30d449f`**. 3 commit mới: `a954273` (Map4D thay TrackAsia), `fb247b9` (booking proposal request), + merge. Ngoài ra nhánh nay có **bộ tài liệu resource-management** (đây là tin quan trọng nhất cho việc chia GĐ prep).

| Điểm | Phát hiện (đã verify) | Ảnh hưởng roadmap |
|---|---|---|
| **Resource registries — có SPEC, CHƯA CODE** | Mới có đủ **ADR-RESOURCE-00..04** + **EDS/TDD 000–004** (TourGuide, TransportProvider, Vehicle+VehicleType, Tracker). Nhưng 3 package `management/tourguide`, `management/transportsupplier`, `management/gpsdevice` **rỗng 0 file .java**; **chưa có migration** (V43 resource chưa tạo). | Các node `GDA/VEH/TRK` (§11.3) nay đã có đặc tả sẵn sàng để **giao code ngay** — đây chính là "feature avail để làm song song" khi anh làm core. Có sẵn hợp đồng đóng băng **R1–R4** trong EDS-000 (kiểu F1) |
| **Thứ tự registry ↔ assignment (làm rõ)** | EDS-000 chốt: **registry (master data) là UPSTREAM của phần GÁN** trong operation plan. Registry build **song song** với plan core được; nhưng logic gán (`operation_vehicles`/`operation_tour_guides`/tracker assignment) cần **cả hai** xong | Tinh chỉnh §11.4: VEH/GDA/TRK tách 2 lớp — **registry (song song ngay)** vs **assignment (chờ core + registry)** |
| **businessflow.md = SSOT chính thức** | EDS-000 §0 ghi thứ tự nguồn: **businessflow.md → ADR mới nhất → code → ERD v1 → 04-Implement → SRS**; dùng R1–R4 theo mẫu F1–F5 | Xác nhận tài liệu này là đỉnh SSOT — mọi module mới bám theo |
| **Map4D thay TrackAsia** | `integration/map4d`: `autocomplete(input)` + `details(placeId)` (trả tọa độ) + routing origin→destination. `integration/trackasia` còn lại nhưng đã bị thay | **Lời giải cho G-COORD**: nhập địa chỉ trường qua Map4D autocomplete → `details()` resolve ra lat/long → lưu vào `schools`. Câu hỏi #15 nay có phương án kỹ thuật cụ thể |
| **Booking proposal request** | `fb247b9` chỉ sửa `CreateProposalRequest` (+4) + 1 test + `CreateProposalPage.jsx` — tinh chỉnh nhỏ GĐ booking | Không đụng operation plan |
| **Operation Plan core** | ❗ vẫn **stub trần**, chưa có gì mới | Vẫn là việc chính của anh |

**Chốt cho việc chia người ngay bây giờ:** 4 registry resource (guide/provider/vehicle/tracker) **đã đủ đặc tả để giao 1–4 người code song song NGAY**, không phải chờ anh xong core — chúng là master data độc lập, chỉ hội tụ với core ở bước GÁN. Đây là câu trả lời trực tiếp cho câu hỏi "khi tôi làm core thì có gì để làm song song": ngoài ủy quyền 4 scope / bảo hiểm / notification (đã nêu §11.5), nay có thêm **4 registry resource đã sẵn spec**.

---

*Tài liệu này thay thế vai trò "mô tả business flow" của các phần lệch nhau trong SRS §2.6, workflow_*.md và business-flow-summary.md cho đến khi các file đó được cập nhật. Mọi thay đổi nghiệp vụ mới: sửa ở đây trước, rồi lan xuống tài liệu chi tiết và code.*
