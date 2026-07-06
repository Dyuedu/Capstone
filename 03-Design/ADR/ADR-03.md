# ADR-03: Booking Status State Machine — 8 trạng thái tuần tự (BR-117) với cổng phê duyệt 3 actor

| Trường | Nội dung |
|---|---|
| **ID** | ADR-03 |
| **Tiêu đề** | `Booking.status` phải tuân thủ đúng chuỗi tuần tự BR-117, không cho phép nhảy cóc; mỗi transition gắn với đúng 1 actor được phép |
| **Trạng thái** | Accepted |
| **Ngày** | 2026-07-02 |
| **Tác giả** | Nhóm kiến trúc – SEP490 G70 |
| **Context tags** | #booking #state-machine #approval #tour-manager |
| **US References** | `UC-SCH-01`, `UC-SCH-02`, `UC-SAL-01`, `UC-SAL-02`, `UC-SAL-03`, `UC-SAL-04`, `UC-TM-07` |
| **BR References** | `BR-08`, `BR-49`, `BR-110`, `BR-117`, `BR-118` |
| **Tài liệu tham chiếu** | `02-Requirement/business_rule.md` (BR-117, BR-118), `03-Design/workflows/workflow_booking.md` (state diagram), `02-Requirement/erd_v0-swimlane_booking.drawio.html` |

---

## 1. Bối cảnh (Context)

BR-117 quy định: *"Booking Request status must progress sequentially: DRAFT → PENDING → IN_CONSULTATION → PROPOSAL_SENT → ACCEPTED → CONTRACT_UPLOADED → CONTRACT_APPROVED → CONFIRMED. Out-of-sequence transitions must be rejected."* BR-118 yêu cầu lưu full lịch sử transition (actor + timestamp). `workflow_booking.md` bổ sung state `CANCELLED` (nhánh huỷ từ `DRAFT`/`PENDING`/`IN_CONSULTATION`) và mô tả 2 nhánh rẽ quan trọng không nằm trong chuỗi "happy path" tuyến tính:
- `PROPOSAL_SENT --> IN_CONSULTATION` khi School Rep từ chối proposal (proposal VOID, BR-110) — quay lại một bước.
- `CONTRACT_UPLOADED --> ACCEPTED` khi Tour Manager từ chối hợp đồng — quay lại một bước.

Ba actor tham gia vào state machine này: **School Representative**, **Sales Staff**, **Tour Manager** — mỗi actor chỉ được phép thực hiện một tập con transition cụ thể (ví dụ Sales Staff không được tự duyệt hợp đồng của chính mình — BR-12). Một bản nháp tài liệu trước đây (đã xoá) dùng state machine 5 trạng thái (`DRAFT/PROPOSAL/CHANGES_REQUESTED/CONFIRMED/CANCELLED`) và chỉ có 2 actor (không có Tour Manager) — không khớp BR-117/BR-12/BR-13 và bị bác bỏ bởi ADR-02.

## 2. Vấn đề cần quyết định (Decision Drivers)

- Thực thi đúng 8+2 trạng thái của BR-117 (`DRAFT, PENDING, IN_CONSULTATION, PROPOSAL_SENT, ACCEPTED, CONTRACT_UPLOADED, CONTRACT_APPROVED, CONFIRMED` + `CANCELLED`), cộng thêm `COMPLETED` (trạng thái external, do module Tour Operations set sau khi tour thực tế hoàn thành — xem §5).
- Ngăn transition ngoài chuỗi hợp lệ (ví dụ không cho `PENDING` nhảy thẳng `CONFIRMED`).
- Đảm bảo mỗi transition chỉ được thực hiện bởi đúng actor được phép (BR-12: Sales Staff không tự duyệt hợp đồng; BR-13: chỉ Tour Manager confirm).
- Ghi log đầy đủ (BR-118) không phụ thuộc vào cơ chế audit chung — cần một bảng riêng vì đây là yêu cầu nghiệp vụ tường minh (không chỉ compliance).

## 3. Các phương án đã xem xét (Options Considered)

| Phương án | Mô tả | Ưu điểm | Nhược điểm |
|---|---|---|---|
| A | Validate transition bằng `if/else` rải rác trong từng service method | Nhanh, không cần thư viện | Dễ sót case, khó audit toàn bộ transition hợp lệ ở một chỗ, khó test đầy đủ ma trận transition |
| B (chọn) | Bảng chuyển trạng thái tường minh (`Map<BookingStatus, Set<BookingStatus>>` + `Map<Transition, RequiredRole>`) trong `BookingStateMachine` (domain service), mọi transition đi qua 1 điểm kiểm tra duy nhất | Một nguồn sự thật duy nhất cho mọi transition hợp lệ + actor được phép; dễ unit test toàn bộ ma trận; dễ audit khi review code | Cần thiết kế thêm 1 class, nhưng độ phức tạp thấp (10 trạng thái, ~12 transition) |
| C | Spring State Machine library | Framework chuẩn, hỗ trợ sẵn nhiều pattern | Thêm dependency mới cho một state machine nhỏ (10 state); không cần thiết ở quy mô MVP; team chưa dùng ở module nào khác trong codebase |

## 4. Quyết định (Decision)

**Chọn Phương án B.** Tạo domain service `BookingStateMachine` (package `com.ventourkids.features.booking.service`) chứa bảng transition tường minh:

```
DRAFT             --[submit]-->              PENDING              (SCHOOL_REPRESENTATIVE, SALES_STAFF)
PENDING           --[claim]-->                IN_CONSULTATION      (SALES_STAFF)
IN_CONSULTATION   --[createProposal]-->       PROPOSAL_SENT        (SALES_STAFF)               [BR-08]
PROPOSAL_SENT     --[acceptProposal]-->       ACCEPTED             (SCHOOL_REPRESENTATIVE)     [BR-112: version→ACCEPTED, immutable]
PROPOSAL_SENT     --[rejectProposal]-->       IN_CONSULTATION      (SCHOOL_REPRESENTATIVE)     [BR-110: version→VOID]
PROPOSAL_SENT     --[expireProposal]-->       IN_CONSULTATION      (SYSTEM/scheduled job)      [BR-110: version→VOID, tự động khi quá proposalValidUntil]
ACCEPTED          --[uploadContract]-->       CONTRACT_UPLOADED    (SALES_STAFF)
CONTRACT_UPLOADED --[approveContract]-->      CONTRACT_APPROVED    (TOUR_MANAGER)               [BR-12]
CONTRACT_UPLOADED --[rejectContract]-->       ACCEPTED             (TOUR_MANAGER)               [BR-12]
CONTRACT_APPROVED --[confirmTourInstance]-->  CONFIRMED            (TOUR_MANAGER)               [BR-13]
DRAFT/PENDING/IN_CONSULTATION --[cancel]-->   CANCELLED            (SCHOOL_REPRESENTATIVE, SALES_STAFF, TOUR_MANAGER)
CONFIRMED         --[external: tour hoàn thành]--> COMPLETED       (Tour Operations module — NGOÀI phạm vi service này, chỉ đọc)
```

- Mọi service method thay đổi `Booking.status` PHẢI gọi `bookingStateMachine.transition(booking, event, actorRole)` trước khi `save()`. Method này throw `AppException("BKG_INVALID_STATUS_TRANSITION", ...)` nếu transition không tồn tại trong bảng, hoặc `AppException("BKG_ACCESS_DENIED", ...)` nếu actor không đúng role cho phép.
- Mỗi transition thành công PHẢI insert 1 record vào `BookingStatusHistory` (fromStatus, toStatus, actorAccountId, occurredAt, reason nullable) trong cùng transaction — thực thi BR-118.
- `COMPLETED` không phải transition do booking-feature quản lý ghi — Booking entity coi đây là trạng thái terminal chỉ đọc, được set bởi module Tour Operations (ngoài phạm vi tài liệu này); `BookingStateMachine` không có transition rule nào dẫn vào `COMPLETED` từ phía booking feature.

## 5. Lý do (Rationale)

Một bảng transition tường minh, tập trung tại một class duy nhất, là cách rẻ nhất để (a) làm cho toàn bộ ma trận trạng thái×actor có thể unit-test đầy đủ (đúng tinh thần Red-Green-Refactor của policy CASE 2.0 — xem TDD), và (b) tránh drift giữa các service method khác nhau tự ý thêm transition không được phép — vốn là nguyên nhân gốc khiến tài liệu cũ (đã xoá) dùng nhầm 5 trạng thái không khớp BR-117. Không cần thêm dependency Spring State Machine vì quy mô 10 trạng thái là nhỏ và team chưa có kinh nghiệm với thư viện đó ở module nào khác.

## 6. Hệ quả (Consequences)

**Positive:**
- Một điểm kiểm tra duy nhất cho toàn bộ business rule về thứ tự trạng thái (BR-117) và phân quyền theo actor (BR-12, BR-13) → dễ audit, dễ review.
- `BookingStatusHistory` cho phép hiển thị timeline trạng thái (đúng như mockup `SCH-06: Booking Detail & Status Timeline` trong `mockup_web_sales_booking.md`) mà không cần suy luận ngược từ `updated_at`.

**Negative (trade-offs accepted):**
- Thêm 1 bảng (`booking_status_history`) và 1 write bổ sung mỗi transition — chấp nhận được ở quy mô tải ~600 booking/năm.
- Nhánh `PROPOSAL_SENT → IN_CONSULTATION` (reject) và `CONTRACT_UPLOADED → ACCEPTED` (reject) là các "quay lui" hợp lệ, cần được test riêng để không bị nhầm là lỗi transition (đã đưa vào bảng transition tường minh ở trên, không phải exception case).

**Risks:**
- `expireProposal` transition cần một scheduled job (ví dụ Spring `@Scheduled`) quét `BookingVersion.status = SENT AND proposalValidUntil < now()` — nếu job không chạy, proposal hết hạn sẽ không tự VOID đúng lúc. Cần theo dõi trong NFR (EDS §4) và có test riêng.
- Prototype UI hiện tại (`ui_prototype`) chưa có đủ toàn bộ 10 trạng thái trong mock data (thiếu `ACCEPTED`, `CONTRACT_APPROVED` ở một số màn hình) — đây là khoảng trống giữa design reference và spec đầy đủ, được ghi nhận rõ trong EDS-002~004 (Frontend), KHÔNG được coi là đã "duyệt" bỏ 2 trạng thái này khỏi backend.

**Compliance Impact:** Không áp dụng.

**Decisions unlocked:**
- ADR-04: Contract Approval Workflow (chi tiết hoá 2 transition `CONTRACT_UPLOADED → CONTRACT_APPROVED/ACCEPTED`).

---

## §AI Prompt Constraint ⭐ CASE 2.0 — BẮT BUỘC

```
Theo ADR-03:
1. PHẢI implement transition table trong một class domain service duy nhất (BookingStateMachine) — KHÔNG được rải rác if/else kiểm tra status ở từng Controller/Service method riêng lẻ.
2. KHÔNG được cho phép bất kỳ transition nào ngoài bảng đã liệt kê ở §4 (Decision) — mọi transition không có trong bảng PHẢI throw AppException("BKG_INVALID_STATUS_TRANSITION", HttpStatus.CONFLICT).
3. PHẢI kiểm tra actor role đúng với transition trước khi cho phép (vd: chỉ SALES_STAFF được uploadContract, chỉ TOUR_MANAGER được approveContract/rejectContract/confirmTourInstance) — dùng danh sách role lấy từ Authorization Matrix (EDS §16), KHÔNG hardcode role check trong nhiều nơi.
4. Actor/identity PHẢI lấy từ SecurityContext (JWT principal → accountId), KHÔNG lấy từ request body.
5. Mọi transition thành công PHẢI ghi 1 record BookingStatusHistory trong CÙNG transaction với việc save Booking — dùng @Transactional bao trọn cả 2 thao tác, không tách riêng (rủi ro mất log nếu save Booking thành công nhưng ghi history thất bại).
```

---
*Tài liệu này được tạo ngày 2026-07-02, dựa trên phân tích `business_rule.md` BR-117/BR-118 và `workflow_booking.md` state diagram — SEP490 G70.*
