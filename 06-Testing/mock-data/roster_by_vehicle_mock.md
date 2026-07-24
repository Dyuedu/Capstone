# Mock data — Danh sách học sinh theo xe (cập nhật 2026-07-24)

Dữ liệu giả lập (không phải học sinh thật), lần này khớp đúng **khung thật** của một tài liệu
"DANH SÁCH HỌC SINH THAM GIA HĐTN" một trường tiểu học gửi (ảnh chụp trang phân công xe, đã redact
tên/SĐT thật) — thay vì bản dựng lại trước đó. Giữ nguyên cấu trúc gốc: **TT | Họ và tên HS | Ngày
sinh | Lớp**, tiêu đề từng xe dạng "Xe Số N: Lớp X+Y+Z", và đặc biệt — **người lớn đi kèm (Phụ
huynh/GVCN) nằm CHUNG 1 bảng với học sinh**, không tách riêng, đúng như tài liệu thật cho thấy.
Chỉ thêm đúng 4 cột theo yêu cầu: **Tên phụ huynh, Quan hệ với HS, SĐT phụ huynh, Lưu ý đặc biệt**.

- File CSV cùng thư mục (`roster_by_vehicle_mock.csv`) mở trực tiếp bằng Excel.
- Các dòng "PH"/"GVCN" ở cột Ngày sinh là điểm đặc trưng của tài liệu gốc: khi dòng đó là người lớn
  (không phải học sinh), người lập bảng dùng luôn cột Ngày sinh để đánh dấu vai trò thay vì có cột
  riêng — mock này giữ nguyên quy ước đó thay vì "dọn sạch" cho đẹp, vì đó chính là điều thực tế
  cần biết.
- **Cập nhật 2026-07-24 (2)**: đã gộp lại thành 1 luồng import duy nhất — `RosterFileParser` giờ tự
  tách dòng PH/GVCN khỏi dòng học sinh trong CÙNG 1 file (đọc cột Ngày sinh: parse được ngày →
  học sinh, parse được vai trò → GV/PH), không cần tách file làm 2 nữa như hướng giải quyết tạm ở
  mục dưới. File này giờ dùng trực tiếp được cho nút "Import danh sách" duy nhất, ra cả học sinh
  lẫn GV/PH cùng lúc. `roster_accompanying_mock.csv` (tách sẵn 14 người) vẫn còn dùng được — hệ
  thống chấp nhận cả 2 kiểu file cho cùng 1 nút.

## Đối chiếu với hệ thống import hiện tại — đã kiểm chứng bằng test thật, không phải suy đoán

Xem `MockCsvRealWorldCheckTest.java` (`features/roster/service`) — đưa thẳng nội dung file này qua
`RosterFileParser`/`RosterRowValidator` thật, không đoán mò.

| Vấn đề | Kết quả thật khi chạy qua parser |
|---|---|
| Tên cột "Họ và tên HS" **+ thiếu hẳn 3 cột bắt buộc** | Lỗi thật: `ROSTER_TEMPLATE_MISMATCH — Roster template is missing required columns: fullName, identityNumber, studentCode, gender`. Không chỉ lệch tên cột `fullName` — tài liệu trường gửi **không có cột nào** cho `identityNumber`/`studentCode`/`gender` cả, đây là khoảng cách lớn hơn ban đầu tưởng. |
| Định dạng ngày `DD/M/YYYY` (vd `22/8/2019`, không số 0 đệm) | **Không mất dữ liệu âm thầm như lo ngại ban đầu** — `parseDate()` trả về `LocalDate.MAX` khi parse lỗi, nhưng `RosterRowValidator` coi mọi ngày sau hôm nay là không hợp lệ nên vẫn bắt được (`ROSTER_INVALID_DATE_OF_BIRTH`). Chỉ là thông báo lỗi không nói rõ nguyên nhân thật (sai định dạng, không phải "ngày sinh vô lý") — vấn đề UX, không phải mất dữ liệu. |
| Dòng PH/GVCN nằm chung bảng với học sinh | **Xác nhận thật, gặp lỗi thật khi người dùng thử (2026-07-24)**: modal "Import GV/PH đi kèm" gọi `importScope=ACCOMPANYING`, đọc header của CHÍNH file này và validate thẳng bằng `AccompanyingTemplateValidator` — không có bước "lọc dòng PH/GVCN sang luồng khác" nào cả → `ROSTER_TEMPLATE_MISMATCH`. **Đã sửa tận gốc (không phải né tránh)**: `RosterFileParser` giờ đọc từng dòng của sheet/CSV có header dạng học sinh, thử parse cột Ngày sinh thành vai trò (PH/GVCN/HDV/Y tế) TRƯỚC khi thử parse thành ngày — ra vai trò thì tách sang accompanying, không thì là học sinh. Không cần tách file nữa, 1 nút "Import danh sách" duy nhất xử lý cả 2 loại trong 1 lần. Xác nhận bằng test thật với TOÀN BỘ 52 dòng thật của file này, xem `MockCsvRealWorldCheckTest.realWorldCombinedFile_studentsAndAccompanyingExtractedInOneParse` (38 học sinh + 14 GV/PH, đúng số thật). |

3 điểm này là bằng chứng thật cho thấy khoảng cách giữa "trường thực tế gửi gì" và "hệ thống đang mong đợi gì".

**Sửa kèm theo (2026-07-24)**: `AccompanyingTemplateValidator.parseRole()` trước đó không nhận "PH"/"GVCN" (chỉ nhận "phdicung"/"gvtruong" đầy đủ) dù đây là viết tắt thật trường dùng — đã thêm alias. `AccompanyingRowValidator` trước đó chặn ký tự "+" trong `assignedClassName`, sẽ làm 2 dòng GVCN phụ trách nhiều lớp ghép ("1B+1C", "1D+1A+1E+1G+1H") — đúng định dạng tài liệu gốc — bị từ chối; đã nới regex cho phép "+". 2 nút import (học sinh / GV-PH) đã gộp thành 1 nút "Import danh sách" — `REPLACE` giờ ghi đè cả 2 danh sách cùng lúc thay vì chỉ đúng loại của nút đã bấm.

## Đối chiếu 4 cột mới thêm

| Cột | Field hệ thống | Ghi chú |
|---|---|---|
| Tên phụ huynh | `parentName` (roster học sinh) | Khớp alias "Tên phụ huynh", không bắt buộc |
| Quan hệ với HS | *(không có field tương ứng)* | Với dòng học sinh: ghi Bố/Mẹ. Với dòng PH/GVCN đi kèm: tái dùng cột này để ghi rõ vai trò (vd "Phụ huynh đi kèm lớp 1D") — cách này giúp 1 cột phục vụ được cả 2 loại dòng mà không cần thêm cột thứ 5 |
| SĐT phụ huynh | `parentPhone` (bắt buộc, dòng học sinh) / SĐT người lớn đi kèm (dòng PH/GVCN) | |
| Lưu ý đặc biệt | `notes` (đã thêm alias 2026-07-24, xem `RosterTemplateValidator`) | Chỉ điền cho học sinh, dòng PH/GVCN để trống |

---

## Xe Số 01: Lớp 1B+1C

| TT | Họ và tên HS | Ngày sinh | Lớp | Tên phụ huynh | Quan hệ với HS | SĐT phụ huynh | Lưu ý đặc biệt |
|---|---|---|---|---|---|---|---|
| 1 | Đinh Gia Bảo | 14/03/2019 | 1B | Đinh Văn Long | Bố | 0900000101 | |
| 2 | Nguyễn Bảo Ngọc | 22/06/2019 | 1B | Nguyễn Thị Hoa | Mẹ | 0900000102 | Dị ứng đậu phộng |
| 3 | Trần Gia Hân | 08/09/2019 | 1B | Trần Văn Nam | Bố | 0900000103 | |
| 4 | Lê Đức Anh | 30/11/2019 | 1B | Lê Thị Lan | Mẹ | 0900000104 | |
| 5 | Phạm Thảo Vy | 17/02/2019 | 1B | Phạm Văn Sơn | Bố | 0900000105 | Hay say xe |
| 6 | Hoàng Nhật Minh | 25/04/2019 | 1C | Hoàng Thị Mai | Mẹ | 0900000106 | |
| 7 | Vũ Khánh Linh | 12/07/2019 | 1C | Vũ Văn Hùng | Bố | 0900000107 | |
| 8 | Đặng Anh Tuấn | 19/10/2019 | 1C | Đặng Thị Huyền | Mẹ | 0900000108 | |
| 9 | Bùi Thu Trang | 05/12/2019 | 1C | Bùi Văn Phúc | Bố | 0900000109 | Đang điều trị hen suyễn nhẹ |
| 10 | Ngô Hoàng Long | 28/01/2019 | 1C | Ngô Thị Nga | Mẹ | 0900000110 | |
| 11 | Đỗ Thị Hạnh | **PH** | 1B | | Phụ huynh đi kèm lớp 1B | 0911000101 | |
| 12 | Lý Văn Đức | **PH** | 1C | | Phụ huynh đi kèm lớp 1C | 0911000102 | |
| 13 | Trịnh Thị Kim | **GVCN** | 1B+1C | | Giáo viên chủ nhiệm | 0911000103 | |

## Xe Số 02: Lớp 1D+1A+1E+1G+1H

*(nhãn "1D+1A+1E+1G+1H" — bản gốc ghi "1D+1A+1G+1H+2E", nhiều khả năng lỗi đánh máy vì toàn bộ dữ
liệu dòng thật đều ghi lớp "1E" chứ không phải "2E"; sửa lại cho nhất quán với dữ liệu.)*

| TT | Họ và tên HS | Ngày sinh | Lớp | Tên phụ huynh | Quan hệ với HS | SĐT phụ huynh | Lưu ý đặc biệt |
|---|---|---|---|---|---|---|---|
| 1 | Phan Gia Bảo | 31/05/2019 | 1D | Phan Văn Khoa | Bố | 0900000201 | |
| 2 | Dương Thị Yến | 06/08/2019 | 1D | Dương Văn Tâm | Bố | 0900000202 | |
| 3 | Tô Gia Huy | 26/07/2019 | 1D | Tô Thị Hằng | Mẹ | 0900000203 | |
| 4 | Chu Bảo Trâm | 26/07/2019 | 1D | Chu Văn Đạt | Bố | 0900000204 | |
| 5 | Mai Nhật Anh | 28/09/2019 | 1D | Mai Thị Thu | Mẹ | 0900000205 | |
| 6 | Cao Gia Bình | 19/10/2019 | 1D | Cao Văn Quang | Bố | 0900000206 | |
| 7 | Kiều Thảo My | 14/08/2019 | 1D | Kiều Thị Yến | Mẹ | 0900000207 | |
| 8 | Thái Văn Sơn | **PH** | 1D | | Phụ huynh đi kèm lớp 1D | 0911000201 | |
| 9 | Lâm Bảo Châu | 03/02/2019 | 1A | Lâm Văn Hải | Bố | 0900000208 | |
| 10 | Huỳnh Gia Kỳ | 15/03/2019 | 1A | Huỳnh Thị Lan | Mẹ | 0900000209 | |
| 11 | Tăng Nhật Hào | 20/05/2019 | 1A | Tăng Văn Bình | Bố | 0900000210 | |
| 12 | Diệp Thu Hà | 09/06/2019 | 1A | Diệp Thị Nga | Mẹ | 0900000211 | |
| 13 | Ứng Gia Phát | 11/07/2019 | 1A | Ứng Văn Long | Bố | 0900000212 | |
| 14 | Nguyễn Thị Xuân | **PH** | 1A | | Phụ huynh đi kèm lớp 1A | 0911000202 | |
| 15 | Trần Minh Khuê | 10/01/2019 | 1E | Trần Văn Phong | Bố | 0900000213 | |
| 16 | Lê Bảo Ngọc | 18/03/2019 | 1E | Lê Thị Hương | Mẹ | 0900000214 | |
| 17 | Vương Gia Hưng | 22/8/2019 | 1E | Vương Văn Đức | Bố | 0900000215 | |
| 18 | Đỗ Thảo Nhi | 21/4/2019 | 1E | Đỗ Thị Loan | Mẹ | 0900000216 | |
| 19 | Bùi Thị Ngân | **PH** | 1E | | Phụ huynh đi kèm lớp 1E | 0911000203 | |
| 20 | Ngô Hải Đăng | 16/11 | 1E | Ngô Văn Tùng | Bố | 0900000217 | |
| 21 | Phạm Văn Hòa | **PH** | 1E | | Phụ huynh đi kèm lớp 1E | 0911000204 | |
| 22 | Hồ Gia Bảo | 22/8/2018 | 1E | Hồ Thị Thảo | Mẹ | 0900000218 | |
| 23 | Đinh Thục Anh | *(trống)* | 1E | Đinh Văn Kiên | Bố | 0900000219 | |
| 24 | Trương Thị Vân | **PH** | 1E | | Phụ huynh đi kèm lớp 1E | 0911000205 | |
| 25 | Lương Văn Tài | **PH** | 1E | | Phụ huynh đi kèm lớp 1E | 0911000206 | |
| 26 | Lý Gia Kiệt | 09/12/2019 | 1G | Lý Văn Thành | Bố | 0900000220 | |
| 27 | Chu Bảo Anh | 03/07/2019 | 1G | Chu Thị Hạnh | Mẹ | 0900000221 | |
| 28 | Tô Thị Diễm | 12/12/2019 | 1G | Tô Văn Lâm | Bố | 0900000222 | |
| 29 | Vũ Nhật Quang | 17/09/2019 | 1G | Vũ Thị Yến | Mẹ | 0900000223 | Dị ứng sữa |
| 30 | Đặng Thị Thu | **PH** | 1G | | Phụ huynh đi kèm lớp 1G | 0911000207 | |
| 31 | Hoàng Văn Nghĩa | **PH** | 1G | | Phụ huynh đi kèm lớp 1G | 0911000208 | |
| 32 | Phan Thị Kiều | 09/04/2019 | 1H | Phan Văn Đông | Bố | 0900000224 | |
| 33 | Dương Gia Huy | 20/09/2019 | 1H | Dương Thị Hoài | Mẹ | 0900000225 | |
| 34 | Mai Bảo Trân | 16/03/2019 | 1H | Mai Văn Khương | Bố | 0900000226 | |
| 35 | Cao Nhật Nam | 23/09/2019 | 1H | Cao Thị Linh | Mẹ | 0900000227 | |
| 36 | Kiều Thảo Ngọc | 11/12/2019 | 1H | Kiều Văn Phong | Bố | 0900000228 | Cần hỗ trợ khi lên xuống xe (chân yếu) |
| 37 | Lâm Thị Thanh | **PH** | 1H | | Phụ huynh đi kèm lớp 1H | 0911000209 | |
| 38 | Huỳnh Văn Đạt | **PH** | 1H | | Phụ huynh đi kèm lớp 1H | 0911000210 | |
| 39 | Tăng Thị Bích | **GVCN** | 1D+1A+1E+1G+1H | | Giáo viên chủ nhiệm | 0911000211 | |

---

*Ghi chú: các ngày sinh ở dòng 15-38 phần lớn lấy đúng theo dữ liệu ngày thật quan sát được trong
tài liệu gốc (chỉ redact tên/SĐT) — kể cả 2 dòng để trống ngày (`16/11` không ghi năm, 1 dòng để
trống hẳn trong bản gốc) đều giữ nguyên để phản ánh đúng chất lượng dữ liệu thực tế trường gửi.*
