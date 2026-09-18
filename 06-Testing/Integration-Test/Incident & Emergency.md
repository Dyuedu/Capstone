# Incident & Emergency — Integration Test Cases (chạy tay)

> Module: Sự cố hiện trường / mất học sinh / TM quản lý / trường xem  
> UC: FLD-07, FLD-08, FLD-09, INC-01..04, SCH-10 · PAR-09 = OUT  
> IDs: INC-01 → INC-11

Đối chiếu Mobile Báo cáo sự cố và Web Quản lý sự cố. Không theo bảng tham khảo cũ nếu sai (field resolve chỉ low-severity, phải ACK mới leo thang, map tracker phần cứng, PAR-09 đã có màn).

## Hành vi hệ thống (tóm tắt)

- Sự cố thường: form Mobile không có loại mất HS. Ảnh bằng chứng tùy chọn. Status mặc định Mới. Tour đã hoàn tất thì không tạo mới.
- Mất học sinh: luồng riêng. CRITICAL, title kiểu mất liên lạc, status vẫn Mới (không tự thành Đã leo thang). Bản đồ GPS điện thoại HDV; thiếu tọa độ vẫn mở được.
- Giải quyết hiện trường: Guide/Teacher, ghi chú bắt buộc, được khi còn Mới / Đã tiếp nhận / Đã leo thang. Parent không có nút này.
- TM Web: Tiếp nhận (Mới hoặc Đã leo thang). Leo thang không cần ack trước (Mới → Đã leo thang được). Giải quyết chỉ khi đã tiếp nhận hoặc đã leo thang — không khi còn Mới.
- Thông báo parent: chỉ parent của học sinh được gắn vào sự cố. Async, không bắt email tức thì.
- School: chỉ xem tour của trường. PAR-09 không có màn theo từng con → N/A.

Nên đóng (resolve) các sự cố còn mở trước khi test đóng tour.

| Kênh | Lối vào |
|------|---------|
| Mobile hiện trường | Dashboard tour đang chạy → Báo cáo sự cố |
| Mobile Parent | Sự cố / Thông báo |
| Web TM | Quản lý sự cố |
| Web School | Sự cố |

Thứ tự gợi ý: tạo sự cố (01–03) → parent notify/isolation (06–07) → TM (04–05, 10) → school / platform (08–09) → N/A (11).

---

## Bảng Excel (5 cột — copy)

| Test Case ID | Test Case Description | Test Case Procedure | Expected Results | Pre-conditions |
|--------------|----------------------|---------------------|------------------|----------------|
| Field reporting | FLD-07/08/09: create + evidence, missing-student + search-map, field resolve. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| INC-01 | [Mobile] Guide/Teacher create incident + evidence | 1. Open field incident list → FAB Báo cáo sự cố.<br>2. Fill a regular type (not missing-student), optional photo.<br>3. Gửi báo cáo. Leave it open. | - Status Mới.<br>- Evidence stored if a photo was added (or attach later via Thêm).<br>- Missing-student is not a type on this form. | Running tour. Guide or Teacher. |
| INC-02 | [Mobile] Missing-student + search map | 1. Open the missing-student flow (Mất liên lạc học sinh?).<br>2. Pick a roster student; fill last-seen + witness; submit.<br>3. Open the incident → Mở bản đồ. | - Critical missing-student report, still Mới.<br>- Map opens (guide-phone / checkpoints). Empty GPS is OK.<br>- Not a hardware-tracker map. | Running tour. Student on that tour. |
| INC-03 | [Mobile] Field resolve with note | 1. Open an open field incident (or create another regular one).<br>2. Đã giải quyết → enter a note. | - Status Đã giải quyết.<br>- Allowed from Mới, not only low-severity.<br>- Note required. Parent has no this button. | Field actor on a running tour. |
| Management | TM queue, ack, escalate from OPEN, TM cannot resolve OPEN, parent isolation. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| INC-04 | [Web] TM incident queue | 1. Open Quản lý sự cố.<br>2. Confirm the queue lists recent field incidents. | - List and status chips load. | Staff with incident view/manage. |
| INC-05 | [Web] Escalate OPEN without ack; TM resolve not from OPEN | 1. Open an Mới regular incident. Confirm Giải quyết is hidden.<br>2. Leo thang (higher severity + reason) → Đã leo thang → Giải quyết.<br>3. On another open item: Tiếp nhận then Giải quyết. | - Escalate from Mới is valid.<br>- TM cannot resolve while still Mới. | Incident manage permission. Open incidents exist. |
| INC-06 | [Mobile] Parent notified only for own child | 1. After a missing-student (or named-student) report, wait briefly.<br>2. Inbox of that child’s parent vs another parent. | - Only the related parent gets the alert.<br>- Other parent does not. Email delay is OK. | Two parents; incident names one child. |
| INC-07 | [Mobile] Parent cannot view other child incident | 1. Each parent opens Sự cố / tour incident list. | - Only own-child / own-tour items.<br>- Other family’s incident is hidden. | Two parents. |
| School | SCH-10 school views incidents for its tours. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| INC-08 | [Web] School views incidents of own tours | 1. School Rep → Sự cố tour của trường.<br>2. Pick a school tour. | - Own-school tours only.<br>- Read-only (no ack / escalate / resolve). | School Rep. |
| Web vs Mobile | Field resolve on Mobile; TM actions on Web. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| INC-09 | [Mobile] Guide cannot TM-escalate on Mobile | 1. Guide opens an open incident. | - No Tiếp nhận / Leo thang.<br>- Đã giải quyết may exist. | Guide. |
| INC-10 | [Web] Incident list status filters | 1. Lọc theo trạng thái chips.<br>2. Switch chips. | - Table follows the filter.<br>- No tour dropdown on this page is OK. | Queue has rows. |
| Not in 114 (N/A) | PAR-09 per-child screen is not routed. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| INC-11 | [Mobile] Parent by-student incident screen (PAR-09) | 1. Look for a per-child incident screen. | - Not routed → N/A. Do not fail the suite. | Parent. |

## Bảng Excel (bilingual đầy đủ)

| Test Case ID | Description (EN) | Description (VI) | Platform | Pre-conditions | Procedure (EN) | Procedure (VI) | Expected (EN) | Expected (VI) | Screenshot must show (EN) | Screenshot must show (VI) | # Screenshots |
|--------------|------------------|------------------|----------|----------------|----------------|----------------|---------------|---------------|---------------------------|---------------------------|---------------|
| INC-01 | [Mobile] Create + evidence | [Mobile] Tạo sự cố + bằng chứng | Mobile | Running tour; Guide/Teacher | 1. FAB Báo cáo sự cố. 2. Regular type + optional photo. 3. Submit. Leave open. | 1. FAB Báo cáo sự cố. 2. Loại thường + ảnh tùy chọn. 3. Gửi. Để mở. | Mới + evidence. No missing-student type on this form. | Mới + ảnh. Form thường không có loại mất HS. | Form + list row. | Form + dòng list. | 1 |
| INC-02 | [Mobile] Missing student + map | [Mobile] Mất HS + bản đồ | Mobile | Running tour | 1. Missing-student flow. 2. Student + SOP + submit. 3. Mở bản đồ. | 1. Luồng mất HS. 2. Chọn HS + SOP + gửi. 3. Mở bản đồ. | Critical, still Mới. Map = phone GPS, not IMEI. | Khẩn, vẫn Mới. Map GPS điện thoại, không IMEI. | Dialog or map. | Dialog hoặc map. | 1 |
| INC-03 | [Mobile] Field resolve | [Mobile] Giải quyết hiện trường | Mobile | Field actor | 1. Open an incident. 2. Đã giải quyết + note. | 1. Mở sự cố. 2. Đã giải quyết + ghi chú. | Resolved from Mới. Note required. | Đã giải quyết từ Mới. Bắt buộc ghi chú. | Detail + success. | Detail + thành công. | 1 |
| INC-04 | [Web] TM queue | [Web] Hàng đợi TM | Web | Incident view | 1. Quản lý sự cố. 2. Read the list. | 1. Quản lý sự cố. 2. Xem list. | Queue lists incidents. | Có danh sách. | Title + table. | Title + bảng. | 1 |
| INC-05 | [Web] Escalate OPEN; resolve after ack/escalate | [Web] Leo thang từ Mới; không resolve khi còn Mới | Web | Incident manage | 1. Escalate an Mới item then resolve. 2. Ack another then resolve. | 1. Leo thang một sự cố Mới rồi giải quyết. 2. Tiếp nhận sự cố khác rồi giải quyết. | Escalate from Mới OK. TM cannot resolve Mới. | Leo thang từ Mới được. TM không giải quyết khi còn Mới. | Panel + resolved. | Panel + đã giải quyết. | 2 |
| INC-06 | [Mobile] Parent notify own child only | [Mobile] Chỉ parent của HS được báo | Mobile | Two parents | 1. Related parent inbox. 2. Other parent inbox. | 1. Inbox parent liên quan. 2. Inbox parent kia. | Only related parent is notified. | Chỉ parent liên quan được báo. | Two inboxes. | Hai hộp thư. | 2 |
| INC-07 | [Mobile] No other-child incident | [Mobile] Không xem sự cố con nhà khác | Mobile | Two parents | 1. Each parent opens tour incidents. | 1. Mỗi parent mở list sự cố. | No other-family leak. | Không lộ sự cố nhà kia. | Two lists. | Hai list. | 2 |
| INC-08 | [Web] School own-tour incidents | [Web] Trường xem sự cố tour mình | Web | School Rep | 1. Sự cố tour của trường. 2. Pick a tour. | 1. Sự cố tour của trường. 2. Chọn tour. | Own school only; read-only. | Chỉ tour trường; chỉ xem. | Title + picker, no TM buttons. | Title + picker, không nút TM. | 1 |
| INC-09 | [Mobile] No TM escalate | [Mobile] Guide không leo thang TM | Mobile | Guide | 1. Open an open incident. | 1. Mở sự cố đang mở. | No ack/escalate. Field resolve may exist. | Không tiếp nhận/leo thang. | Detail without TM buttons. | Detail không nút TM. | 1 |
| INC-10 | [Web] Status filters | [Web] Lọc trạng thái | Web | Queue has rows | 1. Status chips. 2. Switch. | 1. Chip trạng thái. 2. Đổi chip. | Table follows filter. | Bảng theo chip. | Chips + table. | Chip + bảng. | 1 |
| INC-11 | [Mobile] PAR-09 N/A | [Mobile] PAR-09 không có màn | Mobile | Parent | 1. Look for per-child incident screen. | 1. Tìm màn sự cố theo từng con. | Not routed → N/A. | Không có route → N/A. | N/A / dashboard only. | Ghi N/A. | 1 |
