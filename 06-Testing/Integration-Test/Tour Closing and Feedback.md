# Tour Closing & Feedback — Integration Test Cases (chạy tay)

> Module: Đóng tour / báo cáo sau tour / feedback / quyết toán sĩ số  
> UC: OPS-14, FLD-11, FLD-12, PAR-10, SCH-11, TM-10, TM-11  
> IDs: CLS-01 → CLS-11

Đối chiếu Web Đóng tour, Mobile Đóng tour, form feedback. Không theo bảng tham khảo cũ nếu sai (thu hồi GPS, scanner bàn giao, TM approve/reject trên UI, Guide bấm Complete).

## Hành vi hệ thống (tóm tắt)

- 3 hard gate chặn Complete: Điểm danh cuối, Bàn giao học sinh, Sự cố đã chốt.
- Điểm danh cuối: Web hiện riêng; Mobile gộp vào Bàn giao học sinh. Xanh khi session DROPOFF xong — không có nút điểm danh cuối trên UI.
- Bàn giao: xanh khi Guide xong mốc Trả HS (DROPOFF).
- Sự cố đã chốt: không còn sự cố Mới / Đã tiếp nhận / Đã leo thang.
- Không thu hồi GPS phần cứng. Mobile vẫn hiện GPS điện thoại HDV — luôn pass.
- Complete: khi 3 gate OK, hệ thống tự hoàn tất + sinh báo cáo. Web Ops/TM có nút Hoàn tất chuyến (tắt khi chưa Ready). Guide không có nút Complete.
- Báo cáo: tự sinh lúc complete. TM xem Báo cáo sau tour + Tải Word. API approve/reject không có nút UI — không test trên màn hình.
- Quyết toán sĩ số ngày đi trên tab Đóng tour. Không chặn Complete.
- Feedback: chỉ khi tour đã hoàn tất. Rating 1–5 bắt buộc. Gửi lại = cập nhật cùng account+role. Parent/Teacher = Mobile. School Rep = Web tab Đánh giá sau tour.

Tour chỉ complete một lần. Làm gate/block trước, complete sau, feedback/report cuối. Nếu tour đã COMPLETED: CLS-01/03/04/05 không lặp được trên cùng plan — dùng tour đang chạy khác.

| Kênh | Lối vào |
|------|---------|
| Web checklist | Ops/TM → kế hoạch tour đang chạy → tab Đóng tour |
| Web báo cáo TM | Menu Báo cáo sau tour |
| Web School feedback | Booking → tab Đánh giá sau tour |
| Mobile Guide | Dashboard → Đóng tour. Sau Trả HS: dialog Sang đóng tour |
| Mobile Parent | Lịch sử tour đã xong → Đánh giá sau tour |
| Mobile Teacher | Dashboard (tour đã hoàn tất) → Đánh giá chuyến đi |

Thứ tự gợi ý: gate/block (01–04, 11) → DROPOFF/complete (05) → quyết toán + báo cáo (06–07) → feedback (08–10). CLS-11 chạy trước CLS-05.

---

## Bảng Excel (5 cột — copy)

| Test Case ID | Test Case Description | Test Case Procedure | Expected Results | Pre-conditions |
|--------------|----------------------|---------------------|------------------|----------------|
| Closing gates | OPS-14 / FLD-11: 3 hard gates, auto-complete; no device-return. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| CLS-01 | [Web] Closing ready-check lists missing gates | 1. Open the running tour plan → tab Đóng tour.<br>2. Confirm Checklist đóng tour and the three gate rows.<br>3. Confirm Ready: Chưa and Hoàn tất chuyến disabled while DROPOFF is not done. | - Three gates: Điểm danh cuối, Bàn giao học sinh, Sự cố đã chốt (OK or Chưa đạt).<br>- Before DROPOFF: Bàn giao học sinh and Điểm danh cuối are Chưa đạt.<br>- No GPS-device return scanner.<br>- Hoàn tất chuyến disabled while Ready is Chưa. | Running tour; DROPOFF not finished. Ops or TM. |
| CLS-02 | [Mobile] Guide closing checklist (FLD-11) | 1. Guide Dashboard → Đóng tour.<br>2. Confirm AppBar Đóng tour, gates Bàn giao học sinh, GPS điện thoại HDV, Sự cố đã chốt.<br>3. Confirm there is no Complete button and no hardware-return scanner.<br>4. Tap Làm mới sự cố. | - Checklist visible; Sẵn sàng: Chưa before DROPOFF.<br>- GPS line always pass (no device collection).<br>- No Complete / no IMEI-return UI.<br>- Incidents refresh snack Đã làm mới danh sách sự cố. | Guide on a running tour. |
| CLS-03 | [Web] Complete blocked if DROPOFF / attendance missing | 1. On Web Đóng tour, leave DROPOFF unfinished (handover Chưa đạt).<br>2. Confirm Hoàn tất chuyến is disabled. | - Button disabled; tour stays IN_PROGRESS.<br>- No separate confirm-final-attendance button (gate follows DROPOFF). | Same running tour as CLS-01. |
| CLS-04 | [Web] Complete blocked while incident is OPEN | 1. Create or leave an open incident (Mới / Đã tiếp nhận / Đã leo thang).<br>2. Open Đóng tour → Làm mới.<br>3. Confirm Sự cố đã chốt is Chưa đạt and Hoàn tất chuyến is disabled.<br>4. Resolve/close the incident → Làm mới → incidents gate OK. | - Blocking statuses: Mới, Đã tiếp nhận, Đã leo thang.<br>- Đã giải quyết / CLOSED do not block.<br>- After resolve, incidents row OK. Must close the incident before CLS-05. | Running tour. Open incident. |
| CLS-05 | [Both] DROPOFF then tour auto-completes | 1. Guide itinerary → finish Trả HS (DROPOFF) + required vehicle attendance.<br>2. Confirm dialog Sang đóng tour or open Đóng tour.<br>3. Wait / tap Làm mới until Tour đã hoàn tất.<br>4. On Web, if still IN_PROGRESS but Ready=Có: Ops/TM click Hoàn tất chuyến. | - Handover + final attendance turn OK after DROPOFF.<br>- Plan + checklist become COMPLETED (auto, or Web Hoàn tất chuyến).<br>- Report snapshot generated automatically.<br>- Guide has no Complete button. | CLS-04 incident closed. Guide. |
| Settlement | Sĩ số ngày đi; does not block complete. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| CLS-06 | [Web] Upsert headcount settlement | 1. Ops/TM/Sales → Đóng tour → card Quyết toán sĩ số ngày đi.<br>2. Click Giữ nguyên hợp đồng or edit billed counts.<br>3. Click Chốt phụ lục / công nợ. | - Toast chốt thành công (and Word appendix if shown).<br>- Status CONFIRMED; contract counts not overwritten.<br>- Complete does not require this card. | Staff with plan/booking manage. Tour IN_PROGRESS or COMPLETED. |
| Report | TM-10/11: list, view, Word export. Approve/reject has no UI. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| CLS-07 | [Web] TM view and export post-tour report | 1. TM → menu Báo cáo sau tour.<br>2. Open the completed tour row.<br>3. Confirm Báo cáo vận hành.<br>4. Click Tải Word. | - List shows COMPLETED plans.<br>- Detail readable (or regenerate if snapshot missing).<br>- Word file downloads.<br>- No Approve/Reject buttons (API-only; do not fail). | After CLS-05. TM. |
| Feedback | PAR-10 / FLD-12 / SCH-11 after COMPLETED. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| CLS-08 | [Mobile] Parent submit post-tour feedback | 1. Parent → completed tour history → Đánh giá sau tour.<br>2. Set stars 1–5, optional comment → submit. | - Saved (re-submit updates the same row).<br>- TM report detail can show Phụ huynh · n/5. | Plan COMPLETED. Parent of a student on that tour. |
| CLS-09 | [Mobile] Teacher submit post-tour feedback | 1. Teacher → completed tour → Đánh giá chuyến đi.<br>2. Rate 1–5 + comment → submit. | - Persisted as Teacher.<br>- Blocked if plan is not COMPLETED. | Teacher on that tour; after CLS-05. |
| CLS-10 | [Web] School Rep submit post-tour feedback | 1. School Rep → booking → tab Đánh giá sau tour.<br>2. Pick Mức hài lòng 1–5, comment → Gửi đánh giá. | - Toast Đã gửi đánh giá sau tour (or Đã cập nhật).<br>- Card Feedback đã ghi nhận shows Đại diện trường · n/5. | Booking/plan COMPLETED. School Rep. |
| CLS-11 | [Web] School feedback hidden until COMPLETED | 1. Before CLS-05 (plan still IN_PROGRESS): School Rep → booking → Đánh giá sau tour. | - Message: feedback only when the trip is hoàn tất (COMPLETED).<br>- Submit is not allowed. | Run before CLS-05. School Rep. |

## Bảng Excel (bilingual đầy đủ)

| Test Case ID | Description (EN) | Description (VI) | Platform | Pre-conditions | Procedure (EN) | Procedure (VI) | Expected (EN) | Expected (VI) | Screenshot must show (EN) | Screenshot must show (VI) | # Screenshots |
|--------------|------------------|------------------|----------|----------------|----------------|----------------|---------------|---------------|---------------------------|---------------------------|---------------|
| CLS-01 | [Web] Ready-check lists missing gates | [Web] Ready-check liệt kê gate chưa đạt | Web | Running tour; DROPOFF not done | 1. Ops/TM → Đóng tour. 2. Read the three gates. 3. Confirm Complete is disabled. | 1. Ops/TM → Đóng tour. 2. Xem 3 gate. 3. Hoàn tất chuyến đang tắt. | Handover + final attendance Chưa đạt. No device-return UI. Complete disabled. | Bàn giao + điểm danh cuối Chưa đạt. Không thu hồi GPS. Nút Complete tắt. | Checklist + Chưa đạt + disabled Complete. | Checklist + Chưa đạt + nút tắt. | 1 |
| CLS-02 | [Mobile] Guide closing checklist | [Mobile] Checklist đóng tour của Guide | Mobile | Guide; running tour | 1. Dashboard → Đóng tour. 2. Confirm gates + GPS line. 3. Làm mới sự cố. | 1. Dashboard → Đóng tour. 2. Xem gate + GPS. 3. Làm mới sự cố. | AppBar Đóng tour. No Complete. GPS always pass. Incidents refresh OK. | AppBar Đóng tour. Không nút Complete. GPS luôn pass. Refresh sự cố OK. | AppBar + 3 dòng gate. | AppBar + 3 dòng gate. | 1 |
| CLS-03 | [Web] Complete blocked without DROPOFF | [Web] Chưa Trả HS thì không Complete | Web | Same as CLS-01 | 1. Leave DROPOFF undone. 2. Confirm Hoàn tất chuyến disabled. | 1. Chưa DROPOFF. 2. Hoàn tất chuyến tắt. | Stays IN_PROGRESS. No separate final-attendance button. | Vẫn IN_PROGRESS. Không có nút điểm danh cuối riêng. | Disabled Complete + Chưa đạt. | Nút tắt + Chưa đạt. | 1 |
| CLS-04 | [Web] Complete blocked if incident OPEN | [Web] Sự cố OPEN chặn Complete | Web | Open incident | 1. Leave incident OPEN. 2. Làm mới. 3. Confirm incidents Chưa đạt. 4. Resolve then refresh. | 1. Để sự cố OPEN. 2. Làm mới. 3. Sự cố Chưa đạt. 4. Đóng sự cố rồi refresh. | OPEN/ACK/ESCALATED block. CLOSED does not. Resolve before CLS-05. | OPEN/ACK/ESCALATED chặn. CLOSED không. Phải đóng trước CLS-05. | Incidents Chưa đạt. | Sự cố Chưa đạt. | 1 |
| CLS-05 | [Both] DROPOFF then auto-complete | [Both] Trả HS rồi tour tự COMPLETED | Both | Incident closed | 1. Guide finish Trả HS. 2. Open Đóng tour, refresh. 3. Web Hoàn tất chuyến only if still IN_PROGRESS and Ready. | 1. Guide xong Trả HS. 2. Đóng tour, làm mới. 3. Web Hoàn tất chuyến nếu vẫn IN_PROGRESS. | Plan COMPLETED. Report auto-generated. Guide has no Complete. | Plan COMPLETED. Báo cáo tự sinh. Guide không có nút Complete. | Mobile Tour đã hoàn tất or Web COMPLETED. | Mobile hoàn tất hoặc Web COMPLETED. | 1 |
| CLS-06 | [Web] Headcount settlement | [Web] Chốt quyết toán sĩ số | Web | Ops/TM/Sales | 1. Card Quyết toán sĩ số ngày đi. 2. Giữ nguyên hợp đồng or edit. 3. Chốt phụ lục / công nợ. | 1. Card quyết toán. 2. Giữ HĐ hoặc sửa. 3. Chốt phụ lục / công nợ. | CONFIRMED; appendix Word. Does not block complete. | Đã chốt; file Word. Không chặn Complete. | Card + Đã chốt. | Card + Đã chốt. | 1 |
| CLS-07 | [Web] TM view/export report | [Web] TM xem/tải báo cáo sau tour | Web | After CLS-05 | 1. Báo cáo sau tour. 2. Open completed tour. 3. Tải Word. | 1. Menu Báo cáo sau tour. 2. Mở tour đã xong. 3. Tải Word. | Readable report + .doc download. No Approve/Reject UI. | Báo cáo đọc được + file .doc. Không nút duyệt/từ chối. | List or detail + Word. | List/detail + Word. | 1 |
| CLS-08 | [Mobile] Parent post-tour feedback | [Mobile] Parent gửi đánh giá sau tour | Mobile | COMPLETED; Parent | 1. History → Đánh giá sau tour. 2. Stars + comment → submit. | 1. Lịch sử → Đánh giá sau tour. 2. Sao + nhận xét → gửi. | Persisted; re-submit updates. | Đã lưu; gửi lại = cập nhật. | Form + success. | Form + đã gửi. | 1 |
| CLS-09 | [Mobile] Teacher post-tour feedback | [Mobile] Teacher gửi đánh giá sau tour | Mobile | COMPLETED; Teacher | 1. Đánh giá chuyến đi. 2. Rate + submit. | 1. Đánh giá chuyến đi. 2. Chấm sao → gửi. | Persisted as Teacher. | Đã lưu vai giáo viên. | Form + success. | Form + đã gửi. | 1 |
| CLS-10 | [Web] School Rep post-tour feedback | [Web] School gửi đánh giá sau tour | Web | COMPLETED; School Rep | 1. Booking → Đánh giá sau tour. 2. Rating + Gửi đánh giá. | 1. Booking → Đánh giá sau tour. 2. Sao + Gửi đánh giá. | Toast sent; list shows Đại diện trường. | Toast đã gửi; list Đại diện trường. | Tab + feedback row. | Tab + dòng feedback. | 1 |
| CLS-11 | [Web] School feedback only after COMPLETED | [Web] School chưa COMPLETED thì không gửi | Web | Before CLS-05 | 1. School Rep → booking → Đánh giá sau tour while IN_PROGRESS. | 1. School → Đánh giá sau tour khi còn IN_PROGRESS. | Message: only when COMPLETED. Submit not allowed. | Chỉ mở khi hoàn tất. Không gửi được. | Amber message COMPLETED. | Câu chỉ mở khi hoàn tất. | 1 |
