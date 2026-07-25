# LUỒNG TRẢI NGHIỆM TỪ ĐẦU ĐẾN CUỐI (END-TO-END WORKFLOW)
**Dự án:** VentourKids - Kids' Tour Booking and Monitoring System (KTBMS)

Kịch bản trải nghiệm xuyên suốt của một chuyến đi, kết nối tất cả các vai trò (School Rep, Sales Staff, Parent, Teacher, Tour Operator, Tour Manager, Tour Guide) lại với nhau.

---

## Giai đoạn 1: Chuẩn bị & Chốt Tour (Tiền kỳ)
* **Đại diện trường học (School Rep)** vào web VentourKids, tạo một yêu cầu tổ chức tour ngoại khóa "Tham quan bảo tàng" cho khối 4, dự kiến 100 học sinh.
* **Nhân viên Sale (Sales Staff)** nhận yêu cầu, thiết kế lịch trình, tính chi phí và gửi lại báo giá (Proposal) qua hệ thống.
* Sau khi bàn bạc, **Đại diện trường** ấn chấp nhận báo giá. Trạng thái chuyển thành "Tour Booking Confirmed".
* **Đại diện trường** tải file Excel danh sách 100 học sinh lên hệ thống.

## Giai đoạn 2: Phụ huynh tham gia & Xác thực (Trước chuyến đi)
* **Phụ huynh (Parent)** tải app VentourKids, đăng ký tài khoản. Họ dùng "Mã học sinh" hoặc "CCCD" để Liên kết (Link Child) với bé nhà mình trong danh sách của trường.
* Trên app, **Phụ huynh** tải lên ảnh chụp giấy cam kết tham gia, điền tình trạng dị ứng của con, đồng thời tích chọn ủy quyền cho phép nhà trường: 
  1. Điểm danh bằng khuôn mặt
  2. Lên hình ảnh/Livestream.
* **Đại diện trường** trên web kiểm tra và ấn nút "Duyệt" (Approved) giấy tờ của phụ huynh.
* Vài ngày trước tour, **Giáo viên (Teacher)** dùng app để chụp mặt các bé đã có sự đồng ý của phụ huynh để hệ thống AI tạo dữ liệu nhận diện khuôn mặt.

## Giai đoạn 3: Lập kế hoạch vận hành (Điều hành)
* **Nhân viên điều hành (Tour Operator)** vào web, chia 100 bé thành 3 nhóm. Xếp mỗi nhóm lên 1 xe bus, phân công mỗi xe có 1 Hướng dẫn viên (Tour Guide) và 1 Giáo viên đi kèm.
* Gắn mã thiết bị GPS cho từng chiếc xe tải trọng. Đối với 2 học sinh có tiền sử tăng động (cần giám sát cao), nhân viên gán thêm mã GPS Tracker cá nhân.
* **Quản lý (Tour Manager)** duyệt kế hoạch. 
* Hệ thống lập tức "đóng băng" danh sách và bắn thông báo lịch trình về app của Hướng dẫn viên, Giáo viên và Phụ huynh.

## Giai đoạn 4: Ngày diễn ra chuyến đi (Thực thi hiện trường)
* **Sáng sớm:** **Hướng dẫn viên (Guide)** mở app, ấn "Start Tour".
* **Điểm danh lên xe:** Học sinh lần lượt bước lên xe. **Giáo viên** dùng app giơ camera lên, hệ thống tự động điểm danh khuôn mặt (Face Attendance). Nếu app báo thiếu 1 em, Hướng dẫn viên sẽ điểm danh thủ công (Manual Headcount). Sĩ số khớp 100%, xe lăn bánh.
* **Trên đường đi:** Thiết bị GPS trên xe gửi dữ liệu liên tục. Ở nhà, **Phụ huynh** mở app, thấy xe đang di chuyển trên bản đồ (Live Tracking) và tình trạng của con là "Đang trên xe - An toàn".
* **Đến địa điểm (Bảo tàng):** Tại phần hoạt động "Teambuilding", Hướng dẫn viên rút điện thoại, ấn nút Start Livestream. Hệ thống tự check xem nhóm này có bé nào không được phép lên hình không. Nếu thỏa mãn, luồng live bắt đầu.
* **Theo dõi Livestream:** **Phụ huynh** ở nhà nhận được push notification: *"Hoạt động Teambuilding đang diễn ra"*. Phụ huynh bấm vào app để xem trực tiếp con mình chơi đùa.
* **Sự cố (Incident):** Giả sử có 1 bé bị xây xát nhẹ, Hướng dẫn viên tạo ngay 1 Incident Report trên app, chụp ảnh vết thương, cập nhật trạng thái đã sơ cứu. Phụ huynh của bé đó ngay lập tức nhận được thông báo để yên tâm.

## Giai đoạn 5: Kết thúc & Lưu trữ (Hậu kỳ)
* Chiều về, sau khi trả học sinh lại trường và phụ huynh đã đón. Hướng dẫn viên điểm danh lần cuối và ấn "End Tour".
* Hệ thống chốt lại toàn bộ sĩ số.
* Thiết bị GPS cá nhân và thiết bị trên xe được báo "Đã thu hồi".
* Dữ liệu realtime (bản đồ, livestream) lập tức bị ngắt. Chuyến đi chuyển sang trạng thái Archived (Lưu trữ).
* **Quản lý / Sale** có thể trích xuất báo cáo (Report) về chất lượng tour, sự cố để đánh giá.
* **Phụ huynh** thì có thể vào mục "Lịch sử sau tour" để xem lại các bức ảnh, video VOD (Video on Demand) kỷ niệm đã được lưu lại.
