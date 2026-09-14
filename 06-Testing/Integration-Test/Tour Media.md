# Tour Media — Integration Test Cases (chạy tay)

> Module: Ảnh/video chuyến đi / bảng tin / duyệt media / gallery trường  
> UC: FLD-10, PAR-08, PAR-12, MED-01, MED-02, MED-03, ADM-10, SCH-09  
> IDs: MED-01 → MED-10

Đối chiếu Mobile Ảnh chuyến đi / Bảng tin, Web Ảnh tour / Duyệt media. Không theo bảng tham khảo cũ nếu sai (phải PENDING rồi mới lên gallery, hide/delete trên UI, FaceOps = search, SCH-10 sự cố).

## Hành vi hệ thống (tóm tắt)

- Upload: file lên là APPROVED ngay (hậu kiểm, không chờ moderator). Tour đã hoàn tất thì không nhận upload mới.
- Mobile Guide/Teacher: Dashboard tour đang chạy → Ảnh chuyến đi. Tab Sắp tới khóa. Tour hoàn tất: chỉ xem.
- Mobile Parent: Dashboard → Gửi ảnh/video. Gate phụ huynh đi cùng hiện không chặn trên Mobile — không fail vì parent không nằm roster accompanying.
- Like / comment: timeline và Bảng tin, chỉ media đã duyệt.
- Parent Bảng tin: chỉ ảnh đã duyệt của con mình. Parent không có ô Tìm ảnh theo học sinh. Feed trống vì chưa face-tag vẫn pass; fail khi lộ con nhà khác.
- Duyệt Web: hàng chờ chỉ PENDING_REVIEW. Upload hiện tại không vào queue → trống là đúng. Không có nút Ẩn / Xóa theo chính sách (API-only, không test UI).
- Gọi lại InsightFace: nếu có hàng Ảnh; queue trống → N/A, không fail.
- Search: Guide/Teacher Mobile Bảng tin → Tìm ảnh theo học sinh trong tour. Web Ảnh tour không search theo HS. Không dùng FaceOps.
- Gallery staff: Ảnh tour theo plan đang chọn, không dùng để duyệt.
- Gallery trường: Ảnh tour của trường (SCH-09), không phải màn sự cố.

Không complete tour đang chạy chỉ để lấy case COMPLETED.

| Kênh | Lối vào |
|------|---------|
| Mobile Guide/Teacher upload | Dashboard (tour đang chạy) → Ảnh chuyến đi |
| Mobile Guide search | Dashboard → Bảng tin → Tìm ảnh theo học sinh trong tour |
| Mobile Parent upload | Dashboard → Gửi ảnh/video → Chọn ảnh/video |
| Mobile Parent gallery | Dashboard → Bảng tin |
| Web duyệt | Menu Duyệt media |
| Web staff | Menu Ảnh tour |
| Web school | Menu Ảnh tour |

Thứ tự gợi ý: upload (01–02) → isolation parent (04) → search (07) → gallery Web (08–09) → duyệt (05–06, 10) → COMPLETED lock (03) nếu đã có tour hoàn tất.

---

## Bảng Excel (5 cột — copy)

| Test Case ID | Test Case Description | Test Case Procedure | Expected Results | Pre-conditions |
|--------------|----------------------|---------------------|------------------|----------------|
| Upload | FLD-10 / PAR-12: upload auto-APPROVED; like/comment. Accompanying gate is not enforced on Mobile. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| MED-01 | [Mobile] Guide/Teacher upload + like/comment | 1. Guide or Teacher → running tour → Ảnh chuyến đi.<br>2. Pick/capture a photo, add a caption, upload.<br>3. Confirm it appears on the timeline immediately (no pending wait).<br>4. Like (toggle unlike if shown) and add a comment → reload. | - Upload succeeds; item visible as approved (not stuck pending).<br>- Caption persists.<br>- Like count / comment persist after reload.<br>- Teacher on the same tour can upload the same way (optional). | Running tour. Guide or Teacher. Do not complete the tour. |
| MED-02 | [Mobile] Parent field upload (current product allows all parents) | 1. Parent → Gửi ảnh/video.<br>2. Confirm sheet Gửi ảnh/video tour and banner that media shows immediately.<br>3. Chọn ảnh/video → upload on the child's live/ready tour. | - Upload UI is shown (gate currently always on).<br>- File persisted and visible after upload (APPROVED).<br>- Do not fail because a non-accompanying parent could upload — API only checks MEDIA_UPLOAD. | Parent with a child on a non-COMPLETED tour. |
| MED-03 | [Mobile] Completed tour cannot upload new media | 1. Guide/Teacher → tab Lịch sử / a COMPLETED tour → Ảnh chuyến đi.<br>2. Confirm capture/upload controls are locked.<br>3. If capture is still tappable, expect snack Tour đã hoàn tất — chỉ xem thư viện... | - View-only library.<br>- No new photo/video persisted.<br>- If the environment has no COMPLETED tour: mark N/A — do not complete the running tour for this case. | A COMPLETED plan in history, or N/A. |
| Parent gallery | PAR-08: newsfeed only approved + own-child scope. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| MED-04 | [Mobile] Parent newsfeed only own child; like/comment | 1. Parent A → Bảng tin. Confirm no Tìm ảnh theo học sinh trong tour.<br>2. Confirm items (if any) are approved and do not name the other family's child.<br>3. Like and comment one visible post if present → reload.<br>4. Parent B → Bảng tin. Must not present Parent A's child as their own. | - Parent has no all-student search box.<br>- Empty feed is OK when the child has no face-tagged photos.<br>- No cross-family leak of the other parent's children.<br>- Like/comment persist when a post exists (N/A social if feed empty). | Two parents. |
| Moderation | ADM-10 / MED-02: pending queue only; hide/delete have no UI; retry if a pending image exists. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| MED-05 | [Web] Review queue (empty after auto-approve is OK) | 1. Ops/TM/Admin → menu Duyệt media.<br>2. Confirm title Duyệt media chuyến đi.<br>3. Confirm Duyệt / Từ chối / Gọi lại on rows or empty alert Không có media chuyến đi nào đang chờ duyệt...<br>4. Confirm there is no Hide / Delete-by-policy button. | - Page loads; chip n mục chờ duyệt.<br>- Empty queue after Mobile upload is pass (status APPROVED, not PENDING_REVIEW).<br>- Do not fail for missing hide/delete UI (API-only).<br>- Do not require Approve to make MED-01 appear in galleries. | MEDIA_MODERATE. After MED-01 is fine. |
| MED-06 | [Web] Retry face Gọi lại if a pending IMAGE exists | 1. On Duyệt media, if an IMAGE row exists: click Gọi lại.<br>2. If the queue is empty: stop and mark N/A. | - Toast Đã gọi lại InsightFace (or a clear API error, not a blank crash).<br>- Empty queue → N/A, not fail. | Same as MED-05. InsightFace optional. |
| Search | MED-03: Guide/Teacher Mobile student photo filter. Not FaceOps. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| MED-07 | [Mobile] Guide/Teacher search media by student | 1. Guide or Teacher → Bảng tin (running tour).<br>2. Open Tìm ảnh theo học sinh trong tour (or Tìm học sinh trong tour).<br>3. Pick a roster student. Open a result if any. | - Staff picker is shown (not on Parent).<br>- Results scoped to that student / empty if untagged.<br>- Must not dump another tour's private items.<br>- Do not use FaceOps. | Guide or Teacher. |
| School gallery | SCH-09 school views approved media of its tours. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| MED-08 | [Web] School tour media gallery | 1. School Rep → Ảnh tour.<br>2. Confirm title Ảnh tour của trường.<br>3. Pick a school tour → grid loads or empty Chưa có ảnh/video đã duyệt cho tour này. | - Only that school's tours in the picker.<br>- Approved media only.<br>- This is not the incident list (SCH-10). | School Rep. |
| Staff view | MED-01 staff approved gallery by selected plan. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| MED-09 | [Web] Staff gallery scoped to selected tour | 1. Ops/TM → Ảnh tour. Title Ảnh tour.<br>2. Select the tour used in MED-01. Confirm the uploaded item if MED-01 ran.<br>3. Select a different plan. Confirm the first tour's items do not leak. | - Description: xem đã duyệt theo chuyến; không dùng trang này để duyệt.<br>- Grid follows the selected plan only.<br>- Empty Chưa có ảnh/video đã duyệt... is OK for a plan with no media. | MEDIA_VIEW. Two plans if the list has them. |
| Web vs Mobile | Review queue is Web-only. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| MED-10 | [Both] Review queue is Web-only | 1. Guide/Parent Mobile: Dashboard. Confirm Ảnh chuyến đi / Bảng tin / Gửi ảnh/video — no moderator queue, no Duyệt / Từ chối.<br>2. Ops/TM Web: Duyệt media exists. | - Mobile = upload/view/like/comment only.<br>- Web staff with MEDIA_MODERATE can open the review page. | Guide or Parent on Mobile + Ops on Web. |

## Bảng Excel (bilingual đầy đủ)

| Test Case ID | Description (EN) | Description (VI) | Platform | Pre-conditions | Procedure (EN) | Procedure (VI) | Expected (EN) | Expected (VI) | Screenshot must show (EN) | Screenshot must show (VI) | # Screenshots |
|--------------|------------------|------------------|----------|----------------|----------------|----------------|---------------|---------------|---------------------------|---------------------------|---------------|
| MED-01 | [Mobile] Guide/Teacher upload + like/comment | [Mobile] HDV/GV upload + like/comment | Mobile | Running tour; Guide/Teacher | 1. Ảnh chuyến đi. 2. Upload with caption. 3. Like + comment → reload. | 1. Ảnh chuyến đi. 2. Upload + caption. 3. Like + bình luận → reload. | Appears immediately (APPROVED). Like/comment persist. | Hiện ngay (đã duyệt). Like/comment còn sau reload. | Timeline + caption + like/comment. | Timeline + caption + like/comment. | 1 |
| MED-02 | [Mobile] Parent upload allowed | [Mobile] Parent gửi được ảnh (gate hiện luôn mở) | Mobile | Parent; tour not COMPLETED | 1. Gửi ảnh/video. 2. Upload. | 1. Gửi ảnh/video. 2. Upload. | UI shown; persisted APPROVED. Do not fail non-accompanying. | Có UI; lưu APPROVED. Không fail vì không phải PH đi cùng. | Sheet + uploaded item. | Sheet + ảnh đã gửi. | 1 |
| MED-03 | [Mobile] No upload after COMPLETED | [Mobile] Tour COMPLETED không upload mới | Mobile | A COMPLETED tour, or N/A | 1. History → Ảnh chuyến đi. 2. Confirm lock / snack. | 1. Lịch sử → Ảnh chuyến đi. 2. Khóa / snack. | View-only. N/A if no COMPLETED tour (do not complete the running tour). | Chỉ xem. N/A nếu chưa có tour xong (đừng complete tour đang chạy). | Locked library or N/A note. | Thư viện khóa hoặc ghi N/A. | 1 |
| MED-04 | [Mobile] Parent newsfeed own child only | [Mobile] Bảng tin chỉ con mình | Mobile | Two parents | 1. Parent A Bảng tin. 2. Like/comment if a post exists. 3. Parent B Bảng tin. | 1. Parent A Bảng tin. 2. Like/comment nếu có bài. 3. Parent B Bảng tin. | No all-student search. No other-family leak. Empty OK. | Không ô tìm mọi HS. Không lộ con nhà kia. Trống vẫn pass. | Two feeds or empty + no search. | Hai bảng tin hoặc trống + không ô search. | 2 |
| MED-05 | [Web] Review queue; empty OK | [Web] Hàng chờ duyệt; trống là đúng | Web | MEDIA_MODERATE | 1. Duyệt media. 2. Read empty alert or pending rows. 3. Confirm no hide/delete buttons. | 1. Duyệt media. 2. Alert trống hoặc hàng PENDING. 3. Không nút ẩn/xóa. | Empty after auto-approve = pass. No hide/delete UI. | Queue trống sau auto-approve = pass. Không UI ẩn/xóa. | Title + empty alert or table. | Title + alert trống hoặc bảng. | 1 |
| MED-06 | [Web] Retry face if pending IMAGE | [Web] Gọi lại InsightFace nếu còn PENDING ảnh | Web | Same as MED-05 | 1. Gọi lại on an IMAGE row, or N/A if empty. | 1. Gọi lại trên hàng Ảnh, hoặc N/A nếu trống. | Toast Đã gọi lại InsightFace. Empty → N/A. | Toast Đã gọi lại InsightFace. Trống → N/A. | Toast or empty queue. | Toast hoặc hàng chờ trống. | 1 |
| MED-07 | [Mobile] Staff search by student | [Mobile] HDV/GV tìm ảnh theo HS | Mobile | Guide/Teacher | 1. Bảng tin → Tìm ảnh theo học sinh trong tour. 2. Pick a student. | 1. Bảng tin → tìm HS. 2. Chọn HS. | Staff picker; scoped results; not FaceOps. | Có ô chọn HS; đúng scope; không FaceOps. | Search field + results or empty. | Ô tìm + kết quả hoặc trống. | 1 |
| MED-08 | [Web] School gallery own tours | [Web] Gallery trường chỉ tour của trường | Web | School Rep | 1. Ảnh tour của trường. 2. Pick a tour. | 1. Ảnh tour của trường. 2. Chọn tour. | School tours only; approved grid or empty. | Chỉ tour trường; lưới đã duyệt hoặc trống. | Title + picker + grid. | Title + picker + lưới. | 1 |
| MED-09 | [Web] Staff gallery no other-tour leak | [Web] Gallery staff không lộ tour khác | Web | MEDIA_VIEW; two plans | 1. Ảnh tour pick tour A. 2. Switch to another tour. | 1. Ảnh tour chọn tour A. 2. Đổi sang tour khác. | Selected plan only. | Đúng plan đang chọn. | Two grids. | Hai lưới. | 2 |
| MED-10 | [Both] Review is Web-only | [Both] Hàng chờ duyệt chỉ Web | Both | Guide/Parent mobile + Ops Web | 1. Mobile: no Duyệt queue. 2. Web: Duyệt media. | 1. Mobile không hàng chờ. 2. Web Duyệt media. | Mobile upload/view only. Web has review page. | Mobile chỉ xem/gửi. Web có trang duyệt. | Mobile dashboard vs Web review title. | Dashboard Mobile vs title Web. | 2 |
