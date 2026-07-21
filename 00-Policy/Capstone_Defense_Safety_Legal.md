# LUẬN ĐIỂM BẢO VỆ ĐỒ ÁN CAPSTONE
## CHỦ ĐỀ: BẢO ĐẢM AN TOÀN CHO HỌC SINH & TUÂN THỦ PHÁP LÝ
**Dự án:** VentourKids - Kids' Tour Booking and Monitoring System (KTBMS)

Tài liệu này được biên soạn dựa trên **Software Requirement Specification (SRS) - Phần 5.2 (Legal and Privacy Alignment Notes)** và các **Business Rules (BR)** của hệ thống, nhằm mục đích làm tài liệu tham khảo để nhóm bảo vệ đồ án trước Hội đồng Phản biện.

---

## 1. CĂN CỨ PHÁP LÝ & QUY ĐỊNH NHÀ NƯỚC (LEGAL & PRIVACY ALIGNMENT)
Hệ thống VentourKids xử lý các **dữ liệu nhạy cảm** của trẻ em, bao gồm: Mã định danh cá nhân/CCCD, Ghi chú y tế (sức khỏe), Giấy tờ ủy quyền từ phụ huynh, Dữ liệu khuôn mặt (Sinh trắc học) và Dữ liệu vị trí (Location). Do đó, kiến trúc hệ thống được thiết kế bám sát các bộ luật sau của Việt Nam:

### 1.1. Nghị định 13/2023/NĐ-CP về Bảo vệ dữ liệu cá nhân
* **Nguyên tắc ủy quyền (Authorization) & Giới hạn mục đích:** Dữ liệu chỉ được thu thập cho mục đích rõ ràng là "vận hành tour, đảm bảo an toàn, điểm danh và liên lạc". Mọi việc thu thập sinh trắc học và hình ảnh phải có sự cho phép rõ ràng từ phụ huynh.
* **Tối thiểu hóa dữ liệu (Data Minimization):** Chỉ thu thập dữ liệu thiết yếu nhất để phục vụ cho các nghiệp vụ đã được báo trước.
* **Quyền ẩn danh/Xóa dữ liệu (Anonymization - BR-61, BR-71, BR-83):** Phụ huynh có quyền yêu cầu xóa/ẩn danh dữ liệu của mình. Hệ thống sẽ gỡ bỏ các định danh cá nhân (tên, số điện thoại, email) trong phạm vi tài khoản phụ huynh, nhưng vẫn giữ lại các Record vận hành ẩn danh để đảm bảo tính toàn vẹn của Audit và pháp lý cho Nhà trường.

### 1.2. Luật Trẻ em 2016 (Bảo vệ quyền riêng tư của trẻ)
* Quy định nghiêm ngặt về quyền bí mật đời sống riêng tư.
* **Cơ chế áp dụng:** Trẻ em sẽ **không** bị đưa lên các luồng phát sóng trực tiếp (Livestream) hoặc chia sẻ hình ảnh lên hệ thống nếu phụ huynh chưa tích chọn "Ủy quyền Hình ảnh/Livestream" (Media/Livestream Authorization - BR-60, BR-92). 

### 1.3. Luật An toàn thông tin mạng 2015 & Luật An ninh mạng 2018
* **Bảo mật và Phân quyền (Least-privilege access - BR-65):** Chỉ những cá nhân có trách nhiệm (Quản lý tour, Hướng dẫn viên, Giáo viên được phân công) mới được quyền truy cập vào thông tin y tế, vị trí và khuôn mặt của trẻ.
* **Lưu vết (Auditability - BR-68, BR-89):** Mọi hành động thao tác đến dữ liệu nhạy cảm hoặc truy xuất hệ thống (kể cả gọi API AI) đều được lưu log (Audit Log) để truy vết khi có sự cố pháp lý.

---

## 2. CƠ CHẾ VẬN HÀNH ĐẢM BẢO AN TOÀN CHO HỌC SINH HIỆN TRƯỜNG (SAFETY OPERATIONS)

Hệ thống VentourKids áp dụng nguyên tắc **"Công nghệ là công cụ hỗ trợ, Con người là yếu tố quyết định"** với mô hình an toàn đa tầng:

### 2.1. Quản lý sĩ số đa lớp (Điểm danh khuôn mặt + Thủ công)
* **Face Attendance (Hỗ trợ):** Sử dụng hệ thống AI CompreFace để nhận diện khuôn mặt học sinh lúc lên/xuống xe. Rút ngắn thời gian và tăng tính hiện đại.
* **Manual Headcount (Bắt buộc - BR-85):** Dù có AI, hệ thống luôn bắt buộc Giáo viên/Hướng dẫn viên (Guide) phải chốt sổ bằng số lượng thực tế (Thủ công). Nếu AI đếm thiếu do học sinh che mặt, Giáo viên vẫn có thể xác nhận thủ công.

### 2.2. Tracking vị trí đa lớp (Vehicle Tracking & Individual Tracking)
* Hệ thống mặc định gắn GPS theo xe (Vehicle-based Tracking) để phụ huynh biết đoàn đang ở khu vực nào.
* Đối với các học sinh cần giám sát cao (ví dụ: trẻ tự kỷ, tăng động), hệ thống có thiết bị **Tracker Cá nhân (Selected Individual Tracker)**. Phụ huynh chỉ xem được vị trí cá nhân của con nếu bé được gán tracker này và có ủy quyền (BR-48).

### 2.3. Vận hành Ngoại tuyến (Offline Field Operation - BR-85, BR-86)
* Sự cố rớt mạng là rất thường xuyên ở các chuyến đi ngoại khóa. KTBMS cho phép Hướng dẫn viên thao tác **Điểm danh thủ công, Tạo báo cáo sự cố (Incident Report), hoặc Thay thế Tracker hỏng** ngay cả khi không có Internet. 
* Hệ thống sẽ lưu cục bộ (Local Storage) trên thiết bị di động, và tự động đồng bộ hóa (Sync) về server khi có kết nối trở lại. Đảm bảo luồng vận hành an toàn không bị ngắt quãng do lỗi công nghệ.

---

## 3. CƠ CHẾ XỬ LÝ SỰ CỐ & BÁO ĐỘNG KHẨN CẤP (INCIDENT & EMERGENCY)

Đây là chức năng sống còn của KTBMS để xử lý các kịch bản tồi tệ nhất (Worst-case scenarios):

### 3.1. Kịch bản Trẻ Đi Lạc (Missing Student Escalation - BR-101, BR-102)
* **Kích hoạt tức thì:** Nếu HDV báo cáo thiếu học sinh sau khi chốt sĩ số, hệ thống lập tức tạo hồ sơ **Missing Student Escalation**.
* **Đính kèm dữ liệu quan trọng:** Hệ thống tự động gom các thông tin: Điểm kiểm tra (Checkpoint) cuối cùng, Tọa độ GPS cuối cùng của xe/tracker cá nhân, Sĩ số chốt gần nhất, Tên HDV/Giáo viên và xe của bé để gửi cho bộ phận chỉ huy.
* **Quy tắc thời gian đếm ngược (Severity Timer):** Nếu sự cố không được giải quyết trong vòng 5-10 phút, trạng thái sự cố sẽ leo thang lên mức **Critical** và tự động gửi Cảnh báo khẩn cấp (Push Notification, SMS, Email) cho Quản lý Tour, Nhà trường và Phụ huynh.

### 3.2. Thay thế Tracker Khẩn cấp (Emergency Tracker Replacement - BR-81, BR-87)
* Nếu GPS hỏng/hết pin giữa rừng, HDV có thể lấy Tracker dự phòng ra quét mã QR để gán ngay cho xe/học sinh.
* Dù chưa được Quản lý duyệt ngay lập tức do lỗi mạng, hệ thống vẫn ưu tiên phát sóng vị trí từ Tracker mới (với cờ báo **Pending Verification**) để Phụ huynh ở nhà không bị mất dấu con cái.

---

## 4. GIỚI HẠN CÔNG NGHỆ VÀ RỦI RO DỮ LIỆU (TECHNOLOGY BOUNDARIES)

### 4.1. Sự tách biệt Quyền riêng tư (BR-93)
* KTBMS tách biệt rõ ràng 2 loại quyền: **Quyền Điểm danh (Face Attendance)** và **Quyền Truyền thông (Media/Livestream)**.
* Học sinh có thể được điểm danh khuôn mặt (vì lý do an toàn nội bộ), nhưng phụ huynh có quyền cấm tuyệt đối việc đưa hình ảnh con lên Livestream cho phụ huynh khác xem. HDV bị cấm bật Livestream nếu khung hình có chứa học sinh chưa được cấp quyền (BR-45, BR-92).

### 4.2. Bức tường rào cho Trợ lý AI Gemini (AI Source Boundary - BR-77, BR-106)
* Trợ lý AI (Gemini) được tích hợp để giải đáp thông tin lịch trình, chuẩn bị hành trang. 
* **Giới hạn an toàn:** KTBMS Backend sẽ loại bỏ toàn bộ dữ liệu định vị (GPS), hồ sơ y tế, sinh trắc học và chi tiết sự cố khỏi prompt đưa cho AI. AI bị "bịt mắt" với thông tin nhạy cảm của trẻ, ngăn chặn 100% nguy cơ AI "vô tình" tiết lộ con bạn đang ở đâu cho hacker hoặc người dùng mạo danh.

---

## 5. BỘ CÂU HỎI Q&A DỰ KIẾN TỪ HỘI ĐỒNG (VÀ CÁCH TRẢ LỜI)

**Q1: Nhỡ hệ thống nhận diện khuôn mặt (AI) nhận sai học sinh, hoặc không nhận diện được do học sinh đeo khẩu trang thì sao?**
> **Trả lời:** *"Dạ thưa Hội đồng, hệ thống của nhóm em tuân thủ nguyên tắc 'AI là công cụ, Con người là quyết định'. Tính năng Face Attendance chỉ mang tính chất rút ngắn thời gian. KTBMS luôn bắt buộc Giáo viên / HDV phải chốt bằng chức năng đếm số lượng thủ công (Manual Headcount). Nếu AI không nhận ra, Giáo viên sẽ điểm danh tay ngay trên app."*

**Q2: Nếu chuyến đi vào khu vực mất sóng 3G/4G (như hang động, rừng núi), thì việc tracking và điểm danh an toàn sẽ hoạt động ra sao?**
> **Trả lời:** *"Dạ hệ thống có thiết kế cơ chế **Offline Field Operation**. Ứng dụng di động (App) có khả năng lưu cục bộ các thao tác điểm danh, báo cáo sự cố và thay thế tracker. Ngay khi xe di chuyển ra khỏi vùng lõm sóng, App sẽ tự động đẩy (Sync) toàn bộ dữ liệu này về server để Quản lý và Phụ huynh cập nhật."*

**Q3: Phụ huynh tải app về và đòi xóa tài khoản thì thông tin học sinh của trường có bị mất không? Dữ liệu của con ai quản lý?**
> **Trả lời:** *"Dạ thưa thầy/cô, hệ thống tuân thủ Nghị định 13 về bảo vệ dữ liệu. Khi phụ huynh xóa tài khoản, hệ thống chỉ ẩn danh (Anonymize) thông tin liên lạc của phụ huynh đó. Nhưng Dữ liệu danh sách học sinh (Roster) và các lịch sử điểm danh là tài sản dữ liệu thuộc quyền kiểm soát của Nhà trường (School-owned). Học sinh vẫn được đảm bảo an toàn và theo dõi trong tour bởi Giáo viên, dữ liệu đó chỉ bị xóa khi Nhà trường có yêu cầu hoặc hết hạn lưu trữ pháp lý."*

**Q4: Hệ thống làm thế nào để đảm bảo hình ảnh trẻ em không bị phát tán nếu phụ huynh không đồng ý?**
> **Trả lời:** *"KTBMS quản lý chặt chẽ theo cờ **Media/Livestream Authorization**. Nếu trong một nhóm (ví dụ: Xe số 1) có học sinh bị phụ huynh từ chối quyền chia sẻ hình ảnh, HDV khi bật chức năng Livestream hoặc đăng ảnh nhóm này sẽ nhận được cảnh báo vi phạm chính sách (Cảnh báo: MSG45). Hình ảnh trên hệ thống cũng được đóng dấu watermark/bảo mật, chỉ những phụ huynh có con trong tour mới được phép xem."*
