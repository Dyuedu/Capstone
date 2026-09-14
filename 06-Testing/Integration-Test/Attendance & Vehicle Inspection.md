# Attendance & Vehicle Inspection — Integration Test Cases (chạy tay)

> Module: Điểm danh hiện trường / kiểm tra xe OTP / mốc lịch trình / sĩ số / dị ứng  
> UC: FLD-01, FLD-02, FLD-03, FLD-04, FLD-05, FLD-06 · pre-trip checklist riêng = OUT  
> IDs: ATT-01 → ATT-12

Đối chiếu Mobile lịch trình / Điểm danh và Web Lịch sử điểm danh. Không theo bảng tham khảo cũ nếu sai (nút Bắt đầu tour trước điểm danh, đóng phiên tự Vắng, override riêng, checklist pre-trip ngoài Kiểm tra xe). Offline Airplane / Tải roster để sheet Offline Sync.

## Hành vi hệ thống (tóm tắt)

- Vào điểm danh từ lịch trình (item Điểm danh hoặc Mốc hiện tại), không tile dashboard riêng.
- Kiểm tra xe: chỉ Teacher, OTP email, Ký đạt / Ký không đạt. Guide chỉ xem (Chờ giáo viên). Chặn PICKUP nếu chưa xác nhận.
- Phiên: Mở phiên / Đóng phiên. Tab Khuôn mặt | Thủ công. Có không cần lý do; Vắng bắt buộc Lý do vắng mặt. Không nút Ghi đè riêng. Đóng phiên khi còn chưa điểm danh thì bị chặn.
- PICKUP/DROPOFF = mốc Đón/Trả. Lên xe / Xuống xe = chân phiên. Mở phiên PICKUP đầu có thể tự đưa plan sang đang chạy — không có nút Bắt đầu tour.
- Hoàn thành mốc này khóa điểm danh mốc đó. Xác nhận xe đã đến là bước riêng + lý do.
- Sĩ số thực tế bắt buộc ảnh giấy ký. Dị ứng thực phẩm là list đọc theo xe được gán.
- Web Lịch sử điểm danh chỉ xem. Teacher assist = cùng UI Điểm danh, không GPS.

| Kênh | Lối vào |
|------|---------|
| Mobile Guide | Điều khiển HDV → Quản lý lịch trình → Lịch trình tour |
| Mobile Teacher | Điều khiển GV → cùng lịch trình; item Kiểm tra xe |
| Mobile điểm danh | Item Điểm danh → Mở phiên |
| Mobile dị ứng | Dashboard → Dị ứng thực phẩm |
| Web staff | Menu Lịch sử điểm danh |

Thứ tự gợi ý: dashboard (01) → kiểm tra xe (02) → PICKUP (03–05) → chặn chưa tới ngày (07) → mốc (08–09) → DROPOFF (06) → dị ứng / sĩ số (10–11) → Web (12).

---

## Bảng Excel (5 cột — copy)

| Test Case ID | Test Case Description | Test Case Procedure | Expected Results | Pre-conditions |
|--------------|----------------------|---------------------|------------------|----------------|
| Dashboard | FLD-01: Guide/Teacher dashboard and itinerary. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| ATT-01 | [Mobile] Guide/Teacher dashboard and itinerary | 1. Guide: Điều khiển HDV → Quản lý lịch trình → Lịch trình tour.<br>2. Teacher: Điều khiển GV → same itinerary.<br>3. Confirm Mốc hiện tại, Đón / Trả, items Điểm danh / Kiểm tra xe / Sĩ số thực tế. | - Assigned tour and checkpoints visible.<br>- Guide vs Teacher titles differ; Teacher sees Kiểm tra xe (Chờ bạn xác nhận / trạng thái).<br>- Guide tap Kiểm tra xe: snack Mốc kiểm tra xe do giáo viên xác nhận — HDV chỉ theo dõi trạng thái. | Tour READY or running. Guide and Teacher. |
| Inspection | FLD-04: Teacher vehicle OTP. No dedicated pre-trip checklist UC. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| ATT-02 | [Mobile] Teacher vehicle inspection OTP | 1. Teacher itinerary → Kiểm tra xe → Xác nhận kiểm tra xe.<br>2. Fill checklist → Gửi mã OTP xác nhận.<br>3. Enter a wrong 6-digit code (expect Mã OTP không đúng).<br>4. Enter the real OTP → Ký đạt (Pass). | - Wrong OTP is rejected.<br>- Pass snack Đã xác nhận kiểm tra xe thành công.<br>- No dedicated pre-trip checklist UC beyond this mốc. | Teacher on a running or READY tour. |
| Attendance | FLD-02: open session, face/manual, close rules, teacher assist, DROPOFF, not-run-day block. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| ATT-03 | [Mobile] Start PICKUP attendance after inspection | 1. After inspection, Guide/Teacher open Đón → Điểm danh.<br>2. Tap Mở phiên.<br>3. Without inspection (other tour or before ATT-02): confirm block Giáo viên chưa xác nhận kiểm tra tình trạng xe… | - Session opens (title Điểm danh).<br>- First PICKUP open may move the plan to running — there is no Bắt đầu tour button. | Inspection done for the happy path. |
| ATT-04 | [Mobile] Face + manual + close in one session | 1. Tab Khuôn mặt → capture an enrolled student.<br>2. Tab Thủ công → Có on another; Vắng on a third with Lý do vắng mặt → Lưu lý do.<br>3. Try Đóng phiên while someone is still unchecked. | - Face snack …đã điểm danh.<br>- Manual Có needs no reason; Vắng needs a reason.<br>- Close blocked: Bạn cần điểm danh hết học sinh trước khi đóng phiên…<br>- Leave Airplane / Tải roster to Offline Sync. | Open session. Mix of enrolled / not enrolled is OK. |
| ATT-05 | [Mobile] Teacher assisting attendance | 1. Teacher opens the same itinerary Điểm danh (no GPS gate).<br>2. Mở phiên or mark Có / Vắng. | - Teacher can operate on the assigned vehicle.<br>- Same UI as Guide; not a separate assist mode. | Teacher on that tour. |
| ATT-06 | [Mobile] DROPOFF attendance | 1. Open a Trả / DROPOFF mốc → Điểm danh.<br>2. Mở phiên and mark at least one student. | - DROPOFF session works after PICKUP is done (or on that mốc).<br>- Do not complete the tour here if Closing still needs it. | Running tour near dropoff. |
| ATT-07 | [Mobile] Cannot open attendance off run day / not READY | 1. Open a Sắp tới tour that is not the run day, or a plan not READY/IN_PROGRESS.<br>2. Try Điểm danh / Mở phiên. | - Blocked (Tour chưa tới ngày đi… / Kế hoạch vận hành phải ở trạng thái sẵn sàng hoặc đang thực hiện / Không tìm thấy tour đang hoạt động).<br>- Not a missing Bắt đầu tour button. | Upcoming or not-started plan. |
| Checkpoint | FLD-05: complete checkpoint vs manual arrival. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| ATT-08 | [Mobile] Complete checkpoint | 1. Itinerary → Hoàn thành mốc này → confirm Hoàn thành. | - Checkpoint completed; attendance at that mốc locks. | Running tour. Guide (GPS may gate). |
| ATT-09 | [Mobile] Manual arrival + reason | 1. Xác nhận xe đã đến.<br>2. Pick a reason (GPS mất tín hiệu / GPS lệch vị trí / Xe đỗ ngoài vùng geofence / Khác) → Xác nhận. | - Snack Đã lưu xác nhận thủ công kèm lý do; dữ liệu GPS không bị thay đổi.<br>- Separate from Hoàn thành mốc này. | Running tour. |
| Allergy | FLD-06 food-allergy list. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| ATT-10 | [Mobile] Food allergy alerts | 1. Dashboard → Dị ứng thực phẩm. | - AppBar Dị ứng thực phẩm.<br>- Assigned-vehicle students with allergy notes, or empty Không có dị ứng thực phẩm cần lưu ý. | Field actor. Roster may have allergy notes. |
| Headcount | FLD-03 actual headcount + signed photo. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| ATT-11 | [Mobile] Submit actual headcount | 1. Itinerary → Sĩ số thực tế.<br>2. Fill Số học sinh thực tế / Số giáo viên đi cùng / Số phụ huynh đi cùng.<br>3. Chụp ảnh or Chọn ảnh → Gửi về vận hành. | - Photo required (Cần chụp ảnh giấy xác nhận có chữ ký HDV và giáo viên).<br>- Persisted after submit. | Running tour. |
| Web vs Mobile | Field capture is Mobile; Web is attendance history. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| ATT-12 | [Web] Staff attendance history is read-only | 1. Ops/TM → Lịch sử điểm danh.<br>2. Open a tour / session. | - History loads (Có mặt / Vắng / Chưa điểm danh).<br>- No field Mở phiên / face capture on this page. | Staff with attendance view. |

## Bảng Excel (bilingual đầy đủ)

| Test Case ID | Description (EN) | Description (VI) | Platform | Pre-conditions | Procedure (EN) | Procedure (VI) | Expected (EN) | Expected (VI) | Screenshot must show (EN) | Screenshot must show (VI) | # Screenshots |
|--------------|------------------|------------------|----------|----------------|----------------|----------------|---------------|---------------|---------------------------|---------------------------|---------------|
| ATT-01 | [Mobile] Dashboard + itinerary | [Mobile] Dashboard + lịch trình | Mobile | Guide/Teacher | 1. Điều khiển HDV/GV → Quản lý lịch trình. 2. Read Đón/Trả items. | 1. Điều khiển HDV/GV → Quản lý lịch trình. 2. Xem Đón/Trả. | Assigned tour visible. Teacher has Kiểm tra xe. | Thấy tour. Teacher có Kiểm tra xe. | Dashboard + itinerary. | Dashboard + lịch trình. | 1 |
| ATT-02 | [Mobile] Vehicle inspection OTP | [Mobile] OTP kiểm tra xe | Mobile | Teacher | 1. Kiểm tra xe. 2. Wrong OTP. 3. Ký đạt. | 1. Kiểm tra xe. 2. OTP sai. 3. Ký đạt. | Wrong rejected. Pass snack. No extra pre-trip UC. | OTP sai bị từ chối. Pass OK. Không UC pre-trip riêng. | OTP + Pass. | OTP + Ký đạt. | 1 |
| ATT-03 | [Mobile] Start PICKUP session | [Mobile] Mở phiên Đón | Mobile | After inspection | 1. Điểm danh → Mở phiên. 2. Without inspection: confirm gate. | 1. Điểm danh → Mở phiên. 2. Chưa kiểm tra xe: bị chặn. | Session open. No Bắt đầu tour button. | Phiên mở. Không nút Bắt đầu tour. | Mở phiên. | Mở phiên. | 1 |
| ATT-04 | [Mobile] Face + manual + close rules | [Mobile] Khuôn mặt + thủ công + đóng phiên | Mobile | Open session | 1. Face. 2. Có / Vắng + reason. 3. Close while pending. | 1. Khuôn mặt. 2. Có / Vắng + lý do. 3. Đóng khi còn thiếu. | Face/manual persist. Close blocked if pending. | Có/Vắng lưu. Đóng bị chặn nếu còn thiếu. | Tabs + close error. | Tab + lỗi đóng phiên. | 1 |
| ATT-05 | [Mobile] Teacher assist | [Mobile] Teacher điểm danh hộ | Mobile | Teacher | 1. Teacher Điểm danh. 2. Mark Có/Vắng. | 1. Teacher Điểm danh. 2. Có/Vắng. | Same UI; no GPS. | Cùng UI; không GPS. | Teacher session. | Phiên Teacher. | 1 |
| ATT-06 | [Mobile] DROPOFF session | [Mobile] Phiên Trả HS | Mobile | Running tour | 1. Trả → Điểm danh → Mở phiên. | 1. Trả → Điểm danh → Mở phiên. | DROPOFF session works. | Phiên Trả chạy được. | DROPOFF list. | List Trả. | 1 |
| ATT-07 | [Mobile] Block off run day | [Mobile] Chưa tới ngày / chưa READY thì không mở | Mobile | Upcoming plan | 1. Sắp tới → try Điểm danh. | 1. Sắp tới → thử Điểm danh. | Blocked with product message. | Bị chặn đúng câu hệ thống. | Lock / error. | Khóa / lỗi. | 1 |
| ATT-08 | [Mobile] Complete checkpoint | [Mobile] Hoàn thành mốc | Mobile | Guide | 1. Hoàn thành mốc này. | 1. Hoàn thành mốc này. | Completed; attendance locked. | Mốc xong; điểm danh khóa. | Confirm dialog. | Dialog hoàn thành. | 1 |
| ATT-09 | [Mobile] Manual arrival | [Mobile] Xác nhận xe đã đến | Mobile | Guide | 1. Xác nhận xe đã đến + reason. | 1. Xác nhận xe đã đến + lý do. | Saved; GPS unchanged. | Đã lưu; GPS không đổi. | Reason dialog. | Dialog lý do. | 1 |
| ATT-10 | [Mobile] Allergy list | [Mobile] Dị ứng thực phẩm | Mobile | Field actor | 1. Dị ứng thực phẩm. | 1. Dị ứng thực phẩm. | List or empty OK. | List hoặc trống OK. | AppBar + list. | AppBar + list. | 1 |
| ATT-11 | [Mobile] Actual headcount | [Mobile] Sĩ số thực tế | Mobile | Running tour | 1. Sĩ số thực tế + photo → Gửi về vận hành. | 1. Sĩ số thực tế + ảnh → Gửi về vận hành. | Photo required; persisted. | Bắt buộc ảnh; đã lưu. | Form + photo. | Form + ảnh. | 1 |
| ATT-12 | [Web] Attendance history read-only | [Web] Lịch sử điểm danh chỉ xem | Web | Staff | 1. Lịch sử điểm danh. 2. Open a session. | 1. Lịch sử điểm danh. 2. Mở phiên. | Read-only. No Mở phiên. | Chỉ xem. Không Mở phiên. | History table. | Bảng lịch sử. | 1 |
