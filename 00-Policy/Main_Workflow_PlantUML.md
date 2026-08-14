# Sơ đồ Luồng Công Việc Chính (End-to-End Workflow) - Swimlane (PlantUML)

Dưới đây là mã PlantUML mô tả luồng công việc trải nghiệm hệ thống KTBMS (VentourKids). Để biểu đồ không bị quá tải và rõ ràng hơn, tôi đã chia nhỏ thành 4 sơ đồ (Swimlane) tương ứng với 4 giai đoạn chính.

Bạn có thể copy từng đoạn mã bên dưới và dán vào [PlantUML Web Server](http://www.plantuml.com/plantuml/uml/) để gen ra ảnh.

## 1. Giai đoạn 1: Booking & Chốt Tour (Tiền kỳ)

```plantuml
@startuml
title Main Workflow - Phase 1: Booking

|#EAF2F8|School| Nhà trường
|#FEF9E7|Sale| Nhân viên Sale

|School|
start
split
   :Tạo booking trực tiếp trên hệ thống;
   |Sale|
   :Nhận booking & tạo đề xuất (Proposal);
split again
   |Sale|
   :Chủ động tạo booking thay cho nhà trường;
   :Tạo đề xuất & gửi xuất file;
end split

|School|
repeat
  :Xem xét đề xuất;
backward:Từ chối đề xuất (Yêu cầu làm lại);
repeat while (Đồng ý đề xuất?) is (Không)

|Sale|
:Tạo hợp đồng & tiến hành ký kết;
:Upload hợp đồng lên hệ thống;
:Xử lý bảo hiểm du lịch;
stop
@enduml
```

## 2. Giai đoạn 2: Chuẩn bị trước chuyến đi

```plantuml
@startuml
title Main Workflow - Phase 2: Pre-tour Preparation

|#EAF2F8|School| Nhà trường
|#E9F7EF|Parent| Phụ huynh
|#FDEBD0|Teacher| Giáo viên
|#F4ECF7|Operator| Nhân viên điều hành

start
|School|
:Gửi danh sách học sinh (Upload Roster);

|Parent|
:Đăng nhập & Liên kết tài khoản với học sinh;
:Xem trước lịch trình & check-point;

fork
  |Teacher|
  :Thu thập dữ liệu khuôn mặt học sinh\n(Bằng điện thoại);
fork again
  |Parent|
  :Thu thập dữ liệu khuôn mặt học sinh\n(Bằng điện thoại);
end fork

|Operator|
:Nhận dữ liệu & Chuẩn bị phân công;
:Lên kế hoạch vận hành (Gán xe, HDV, Giáo viên);
stop
@enduml
```

## 3. Giai đoạn 3: Monitoring & Safety Assurance (Thực thi & Đảm bảo an toàn)

Đây là **Trọng tâm (Highlight)** của đề tài. Bạn cần nhấn mạnh vào sơ đồ này khi phản biện.

```plantuml
@startuml
title Main Workflow - Phase 3: Tour Monitoring & Safety

|#FDEDEC|TourGuide| Hướng dẫn viên
|#D5DBDB|System| Hệ thống KTBMS
|#F4ECF7|Operator| Điều hành / Chỉ huy
|#E9F7EF|Parent| Phụ huynh

start
|TourGuide|
:Điểm danh (Face Attendance + Manual Headcount);
if (Khớp sĩ số?) then (Không - Báo động)
  :Kích hoạt "Missing Student Escalation";
  |System|
  :Gửi thông báo Critical (Mức độ cao nhất);
  |Operator|
  :Điều hành nhận cảnh báo & Hỗ trợ xử lý;
  |TourGuide|
else (Có - Sĩ số an toàn)
endif

|TourGuide|
:Cập nhật tiến độ lịch trình (Check-points);

fork
  |System|
  :Phát tín hiệu GPS Tracking liên tục (Xe & Tracker cá nhân);
  |Parent|
  :Theo dõi vị trí an toàn (Real-time);
fork again
  |TourGuide|
  :Hoạt động ngoại khóa / Di chuyển;
  if (Có sự cố/tai nạn nhỏ?) then (Có)
    :Tạo "Incident Report" (Kèm ảnh & Trạng thái y tế);
    |System|
    :Gửi thông báo sự cố;
    |Parent|
    :Nhận cảnh báo sự cố & Trạng thái sơ cứu;
  else (Không)
  endif
end fork

|TourGuide|
:Đăng tải media (Chỉ các bé có quyền Media Authorization);
|Parent|
:Xem media trực tiếp của con;
stop
@enduml
```

## 4. Giai đoạn 4: Kết thúc & Đánh giá (Hậu kỳ)

```plantuml
@startuml
title Main Workflow - Phase 4: Post-tour & Evaluation

|#FDEDEC|TourGuide| Hướng dẫn viên
|#F4ECF7|Operator| Điều hành / Sale
|#EAF2F8|School| Nhà trường
|#E9F7EF|Parent| Phụ huynh
|#D5DBDB|System| Hệ thống KTBMS

start
|TourGuide|
:Bàn giao học sinh lại cho Nhà trường / Phụ huynh;
:Xác nhận "End Tour";
:Xác nhận trạng thái "Thu hồi" thiết bị GPS;

|System|
:Ngắt truyền tải dữ liệu realtime (GPS/Livestream);

|Operator|
:Trích xuất báo cáo (Report) chất lượng tour, sự cố;
:Lưu trữ media có thời hạn theo quy định;

fork
  |School|
  :Xem lại media lưu trữ;
  :Gửi feedback đánh giá tour;
fork again
  |Parent|
  :Xem lại media lưu trữ;
  :Gửi feedback đánh giá tour;
end fork
stop
@enduml
```
