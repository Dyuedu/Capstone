# Runbook Demo 2 Stage

Runbook này dùng cho demo VentourKids theo 2 stage riêng biệt:

- Stage 1: demo từ đầu, bắt đầu bằng đại diện trường đặt tour mới, đi qua sales/hợp đồng/chuẩn bị vận hành cho đến khi tour READY.
- Stage 2: demo vận hành tour bằng một operation plan đã được chuẩn bị sẵn ở trạng thái READY.

Nguyên tắc chuẩn bị dữ liệu:

- Dùng Supabase hiện tại, không chạy Postgres Docker.
- Ưu tiên tái sử dụng tour package, account, trường học và role đang có trong DB.
- Không tạo account demo mới nếu account cũ đã dùng được.
- Stage 1 không cần seed sẵn booking hay operation plan, vì booking sẽ được tạo trực tiếp trong lúc demo.
- Stage 2 dùng một tour khác Stage 1 và đã được seed sẵn đầy đủ tiêu chí READY.

## Trạng Thái Sẵn Sàng

DB đã được kiểm tra và chuẩn bị ngày 2026-09-03.

| Hạng mục               | Trạng thái                                                        |
| ------------------------ | ------------------------------------------------------------------- |
| Stage 1                  | Sẵn sàng demo live từ catalog đến booking/operation plan READY |
| Stage 2                  | Đã có operation plan READY trong Supabase                        |
| Mật khẩu account LOCAL | `Hoangduy@07`                                                     |
| Phụ huynh               | Đăng nhập bằng Google, không dùng mật khẩu LOCAL            |
| Script Stage 2           | `06-Testing/seed_data_example/seed_stage2_ready_demo.sql`         |

Kết quả verify Stage 2 sau khi seed:

| Thông tin           | Giá trị                                                  |
| -------------------- | ---------------------------------------------------------- |
| Operation Plan ID    | `d2e50000-0000-4000-8000-000000000004`                   |
| Trạng thái plan    | `READY`                                                  |
| Trạng thái booking | `CONFIRMED`                                              |
| Ngày vận hành     | `2026-09-05`                                             |
| Tour Stage 2         | `Tour Văn Miếu Quốc Tử Giám - Công viên Thủ Lệ` |
| Số xe               | 3                                                          |
| Số học sinh        | 10                                                         |
| Parent links         | 10                                                         |
| Face consents        | 10                                                         |
| Active field grants  | 8                                                          |
| Operation items      | 3 kiểm tra xe, 6 điểm danh, 1 chốt sĩ số             |

## Account Demo

Tất cả account LOCAL bên dưới dùng mật khẩu: `Hoangduy@07`.

| Role                 | Account                             | Ghi chú                                  |
| -------------------- | ----------------------------------- | ----------------------------------------- |
| Admin                | `admin@test.vn`                   | Dùng khi cần kiểm tra cấu hình tổng |
| Sales                | `giaphotboycp123@gmail.com`       | Khuyến nghị dùng chính cho Stage 1    |
| Sales                | `duyfa93@gmail.com`               | Account sales dự phòng                  |
| Đại diện trường | `giapnetherite6767@gmail.com`     | Khuyến nghị dùng cho Stage 1           |
| Đại diện trường | `thuthaox7@gmail.com`             | Đang gắn với Stage 2                   |
| Điều hành         | `giappqhe186239@fpt.edu.vn`       | Lead operator của Stage 2                |
| Điều hành         | `01687911232.fhd@gmail.com`       | Account điều hành dự phòng           |
| Quản lý tour       | `thanhgiongfhd@gmail.com`         | Có trong staff Stage 2                   |
| Quản lý tour       | `anhcpthe186751@fpt.edu.vn`       | Account quản lý dự phòng              |
| HDV xe 01            | `trunkvtv123@gmail.com`           | Đã được gán vào Stage 2            |
| HDV xe 02            | `tuananhtenvip@gmail.com`         | Đã được gán vào Stage 2            |
| HDV xe 03            | `duyhvhe180050@fpt.edu.vn`        | Đã được gán vào Stage 2            |
| Giáo viên xe 01    | `tuananhhercules@gmail.com`       | Đã có field grant Stage 2              |
| Giáo viên xe 02    | `he186184tranxuanchien@gmail.com` | Đã có field grant Stage 2              |
| Giáo viên xe 03    | `0367743796.fhd@gmail.com`        | Đã có field grant Stage 2              |

Phụ huynh đăng nhập bằng Google:

| Account Google              | Trạng thái           | Ghi chú                      |
| --------------------------- | ---------------------- | ----------------------------- |
| `hoangduy20407@gmail.com` | `GOOGLE`, `ACTIVE` | Link với 4 học sinh Stage 2 |
| `daohoang2911@gmail.com`  | `GOOGLE`, `ACTIVE` | Link với 6 học sinh Stage 2 |

## Stage 1 - Từ Đặt Tour Đến READY

Mục tiêu: trình bày luồng kinh doanh từ đầu, không dùng booking seed sẵn. Người demo tạo booking mới ngay trong buổi demo và đưa booking đi qua các bước cần thiết đến khi operation plan READY.

Tour nên dùng cho Stage 1:

| Thông tin      | Giá trị                                                 |
| --------------- | --------------------------------------------------------- |
| Tour package    | `Tour Làng Văn Hóa Các Dân Tộc - ATK Định Hóa` |
| Tour package ID | `97b805bb-5269-4a25-87d2-c291fdffd64b`                  |
| Trạng thái    | `PUBLISHED`                                             |
| Lý do chọn    | Khác tour Stage 2, phù hợp demo booking từ catalog    |

### Luồng Demo Stage 1

1. Đại diện trường đăng nhập bằng `giapnetherite6767@gmail.com`.
2. Mở catalog tour.
3. Chọn `Tour Làng Văn Hóa Các Dân Tộc - ATK Định Hóa`.
4. Bấm đặt tour.
5. Nhập thông tin booking gợi ý:
   - Ngày đi: chọn một ngày tương lai đủ xa để không đụng Stage 2, ví dụ sau `2026-09-20`.
   - Số học sinh: 75.
   - Số giáo viên: 3.
   - Số phụ huynh đi kèm: 3.
   - Khối lớp: Khối 5.
   - Ghi chú: `Demo Stage 1 - tạo booking live từ đầu`.
6. Gửi yêu cầu đặt tour.
7. Xác nhận booking mới xuất hiện ở trạng thái đầu vào của sales.

### Sales Xử Lý Booking

1. Đăng xuất đại diện trường.
2. Đăng nhập sales bằng `giaphotboycp123@gmail.com`.
3. Mở danh sách booking mới.
4. Tìm booking vừa tạo trong demo.
5. Mở chi tiết booking.
6. Nhận xử lý booking nếu màn hình có bước tiếp nhận.
7. Tạo proposal/version cho trường:
   - Số xe: 3.
   - Số HDV: 3.
   - Giá học sinh: dùng giá tour đang hiển thị hoặc giá sales muốn demo.
   - Đặt cọc: 30%.
   - Thông tin thêm: `Proposal demo Stage 1`.
8. Gửi proposal về phía trường.

### Trường Duyệt Proposal Và Ký Hợp Đồng

1. Đăng nhập lại bằng `giapnetherite6767@gmail.com`.
2. Mở booking vừa tạo.
3. Xem proposal từ sales.
4. Chấp nhận proposal.
5. Mở hợp đồng được tạo từ proposal.
6. Thực hiện thao tác ký/xác nhận hợp đồng theo UI.
7. Kỳ vọng booking chuyển sang trạng thái đã xác nhận hoặc đủ điều kiện tạo operation plan.

### Tạo Operation Plan Và Đưa Về READY

1. Đăng nhập lại sales hoặc điều hành tùy quyền UI yêu cầu.
2. Từ booking đã xác nhận, tạo operation plan.
3. Đăng nhập điều hành bằng `giappqhe186239@fpt.edu.vn`.
4. Mở operation plan mới tạo.
5. Chuẩn bị các hạng mục cần thiết:
   - Gán xe.
   - Gán HDV.
   - Import hoặc nhập roster học sinh.
   - Gán học sinh vào xe.
   - Xác nhận danh sách từ phía trường.
   - Xác nhận consent phụ huynh nếu UI yêu cầu.
   - Hoàn tất checklist trước chuyến đi.
6. Khi đủ điều kiện, bấm chuyển plan sang READY.
7. Kết thúc Stage 1 tại màn hình operation plan READY.

Điểm cần nhấn mạnh khi trình bày Stage 1: đây là dữ liệu phát sinh live trong demo, không phải tour vận hành đã chuẩn bị trước.

## Stage 2 - Tour READY Để Demo Vận Hành

Mục tiêu: không mất thời gian tạo booking nữa, vào thẳng một tour đã READY và demo các màn hình vận hành.

Tour Stage 2 đã được chuẩn bị:

| Thông tin           | Giá trị                                                  |
| -------------------- | ---------------------------------------------------------- |
| Tour                 | `Tour Văn Miếu Quốc Tử Giám - Công viên Thủ Lệ` |
| Tour package ID      | `4fe1765c-451d-4f2b-995f-f872069870c0`                   |
| Booking ID           | `d2e50000-0000-4000-8000-000000000001`                   |
| Booking Version ID   | `d2e50000-0000-4000-8000-000000000002`                   |
| Contract ID          | `d2e50000-0000-4000-8000-000000000003`                   |
| Operation Plan ID    | `d2e50000-0000-4000-8000-000000000004`                   |
| Trạng thái         | `READY`                                                  |
| Ngày vận hành     | `2026-09-05`                                             |
| Trường             | `Trường tiểu học Ứng Hoà`                          |
| Đại diện trường | `thuthaox7@gmail.com`                                    |

### Phân Công Xe Stage 2

| Xe    | Biển số      | HDV                          | Giáo viên                         | Số học sinh |
| ----- | -------------- | ---------------------------- | ----------------------------------- | ------------- |
| Xe 01 | `51B-123.45` | `trunkvtv123@gmail.com`    | `tuananhhercules@gmail.com`       | 4             |
| Xe 02 | `52B-143.25` | `tuananhtenvip@gmail.com`  | `he186184tranxuanchien@gmail.com` | 3             |
| Xe 03 | `53B-76653`  | `duyhvhe180050@fpt.edu.vn` | `0367743796.fhd@gmail.com`        | 3             |

### Roster Stage 2

| Xe    | Lớp | Học sinh                                          |
| ----- | ---- | -------------------------------------------------- |
| Xe 01 | 5A   | Nguyễn A. N., Trần M. K., Lê G. H., Phạm B. N. |
| Xe 02 | 5B   | Đỗ N. M., Vũ T. M., Bùi K. L.                  |
| Xe 03 | 5C   | Ngô H. Đ., Đặng P. A., Cao T. K.               |

Tất cả 10 học sinh đã có:

- Roster status `ACTIVE`.
- Gán xe trong `operation_vehicle_rosters`.
- Face consent `FACE_ATTENDANCE`.
- Parent link `TRIP`.
- Face sample demo trong `face_samples`.

### Luồng Demo Stage 2

1. Đăng nhập HDV xe 01 bằng `trunkvtv123@gmail.com`.
2. Mở app mobile, vào tab tour sắp tới hoặc danh sách tour được phân công.
3. Chọn tour `Tour Văn Miếu Quốc Tử Giám - Công viên Thủ Lệ`.
4. Kiểm tra trạng thái plan đang là `READY`.
5. Trình bày tổng quan:
   - Ngày vận hành `2026-09-05`.
   - Trường `Trường tiểu học Ứng Hoà`.
   - 3 xe.
   - 10 học sinh.
   - HDV và giáo viên đã gán.
6. Mở lịch trình:
   - 06:00, đón học sinh tại trường.
   - 07:30, tham quan Văn Miếu Quốc Tử Giám.
   - 10:30, dạo chơi/tham quan vườn thú.
   - 11:45, nghỉ trưa, ăn trưa.
   - 15:00, trả học sinh về trường.
7. Mở danh sách xe và roster xe 01.
8. Mở checklist/hạng mục vận hành:
   - Kiểm tra xe trước khi xuất phát.
   - Điểm danh đón theo từng xe.
   - Chốt sĩ số thực tế.
   - Điểm danh trả theo từng xe.
9. Nếu demo phần bắt đầu tour, bấm bắt đầu vận hành để chuyển từ `READY` sang `IN_PROGRESS`.
10. Mở hạng mục điểm danh đón xe 01.
11. Demo điểm danh bằng khuôn mặt hoặc nhập tay tùy thiết bị demo.
12. Đăng nhập giáo viên xe 01 bằng `tuananhhercules@gmail.com`.
13. Mở cùng tour để xem quyền giáo viên:

- Xem học sinh xe/lớp được phân công.
- Xem trạng thái điểm danh.
- Theo dõi sĩ số.

14. Đăng nhập điều hành bằng `giappqhe186239@fpt.edu.vn` hoặc quản lý bằng `thanhgiongfhd@gmail.com`.
15. Mở màn hình giám sát vận hành:

- Theo dõi 3 xe.
- Theo dõi trạng thái checkpoint.
- Theo dõi sĩ số và các hạng mục chưa hoàn tất.

16. Nếu cần demo phụ huynh, đăng nhập Google bằng `hoangduy20407@gmail.com` hoặc `daohoang2911@gmail.com`.
17. Mở tour đang liên kết để xem thông tin con/em, trạng thái chuyến đi và thông báo liên quan.

Chú ý: nếu đã bấm bắt đầu tour trong Stage 2, plan sẽ chuyển sang `IN_PROGRESS`. Muốn reset lại về READY cho buổi demo khác, chạy lại script `seed_stage2_ready_demo.sql`.

## Reset Stage 2 Về READY

Khi cần reset dữ liệu Stage 2, chạy file này trên Supabase SQL Editor:

```sql
-- Paste toàn bộ nội dung file:
-- 06-Testing/seed_data_example/seed_stage2_ready_demo.sql
```

Sau khi chạy, kết quả verify mong muốn:

| Field                  | Giá trị kỳ vọng |
| ---------------------- | ------------------- |
| `plan_status`        | `READY`           |
| `booking_status`     | `CONFIRMED`       |
| `vehicle_count`      | 3                   |
| `student_count`      | 10                  |
| `parent_link_count`  | 10                  |
| `face_consent_count` | 10                  |
| `active_grant_count` | 8                   |

Nếu chạy lại sau ngày 2026-09-03, `planned_date` sẽ tự đổi thành ngày chạy script + 2 ngày.

## Plan Cũ Chỉ Dùng Tham Khảo

DB cũng có plan cũ `Hoàng Thành Thăng Long`, nhưng không dùng làm Stage 2 chính vì đang ở `IN_PROGRESS`.

| Thông tin           | Giá trị                                |
| -------------------- | ---------------------------------------- |
| Tour                 | `Hoàng Thành Thăng Long`            |
| Booking ID           | `9874ccf3-2623-49b5-aa25-2523250605c8` |
| Operation Plan ID    | `95afe1ef-26b7-4436-9095-11dd34ec83fc` |
| Trạng thái booking | `ONGOING`                              |
| Trạng thái plan    | `IN_PROGRESS`                          |
| Ngày vận hành     | `2026-09-05`                           |
| Số xe               | 3                                        |

Plan này chỉ dùng khi muốn tham khảo dữ liệu vận hành đã phát sinh, không dùng để chứng minh tiêu chí Stage 2 READY.

## Checklist Trước Khi Demo

- [X] Xác nhận DB Supabase hiện không cần Postgres Docker.
- [X] Xác nhận Stage 1 dùng luồng tạo booking live, không cần booking seed sẵn.
- [X] Xác nhận Stage 1 và Stage 2 dùng 2 tour khác nhau.
- [X] Seed Stage 2 bằng dữ liệu tái sử dụng account/tour package cũ.
- [X] Verify Stage 2 plan `d2e50000-0000-4000-8000-000000000004` đang `READY`.
- [X] Verify Stage 2 có 3 xe, 10 học sinh, 10 parent links, 10 face consents.
- [X] Verify HDV thật đã được gán vào từng xe.
- [X] Verify phụ huynh Stage 2 là account `GOOGLE`, `ACTIVE`.
- [ ] Test đăng nhập nhanh từng role trên app trước buổi demo.
- [ ] Nếu ai đã bấm bắt đầu Stage 2 trước buổi demo, chạy lại `seed_stage2_ready_demo.sql` để reset về READY.
