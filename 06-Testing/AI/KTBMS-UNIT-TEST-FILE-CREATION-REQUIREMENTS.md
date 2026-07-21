# Requirement Tạo File Unit Test Theo Report5

Tài liệu này lưu lại yêu cầu chuẩn để tạo file unit test cho các chức năng sau này của dự án KTBMS / VentourKids.

## 1. Mục Tiêu

Khi cần tạo báo cáo unit test cho một chức năng mới, phải tạo file Excel dựa trên template:

`06-Testing/Report5_Unit_Test.xlsx`

File tạo ra phải dùng để:

- Mô tả đầy đủ test case theo từng function.
- Trace được từ requirement -> source code -> JUnit test -> kết quả chạy test.
- Thể hiện rõ kỹ thuật white-box testing đã áp dụng.
- Lưu bằng format Report5 để có thể nộp cùng tài liệu kiểm thử.

## 2. Quy Tắc Template Bắt Buộc

Khi tạo file test mới:

1. Copy trực tiếp từ `06-Testing/Report5_Unit_Test.xlsx`.
2. Giữ nguyên sheet `Guideline` của template gốc.
3. Giữ nguyên các sheet chuẩn:
   - `Cover`
   - `Functions`
   - `Statistics`
   - `Function 1`
   - `Function 2`
   - `Function3`
   - `Example`
4. Không đổi tên cột `UTCID01`, `UTCID02`, `UTCID03`, ...
5. Không thay `UTCIDxx` bằng mã case thật như `ATT-UT-001` hoặc `MED-UT-001`.
6. Mã case thật phải đặt trong nội dung chi tiết của case hoặc phần mô tả, không đặt ở hàng UTCID.
7. Mỗi sheet `Function` chỉ nên đại diện cho một function hoặc một nhóm function rất gần nhau.

## 3. Cấu Trúc Sheet Function

Mỗi sheet `Function` phải bám theo guideline gốc:

| Phần | Nội dung bắt buộc |
| --- | --- |
| Function metadata | Function code, function name, created by, executed by, lines of code, test requirement |
| Condition | Precondition và các giá trị input |
| Confirm | Expected return, expected exception, expected log/message |
| Result | Type `N/A/B`, Passed/Failed, executed date, defect ID |

Quy tắc dùng dấu `O`:

- Đặt `O` tại giao điểm giữa hàng condition/confirm và cột `UTCIDxx`.
- `O` nghĩa là UTCID đó sử dụng condition hoặc expected result ở hàng tương ứng.
- Một UTCID phải có ít nhất một precondition/input và ít nhất một expected result.

## 4. Kỹ Thuật Test Bắt Buộc

Dựa trên nguyên lý white-box testing, mỗi function phải có test case thể hiện các kỹ thuật sau khi phù hợp:

| Kỹ thuật | Yêu cầu thể hiện |
| --- | --- |
| Phân vùng tương đương | Chia input thành phân vùng hợp lệ và không hợp lệ |
| Phân tích giá trị biên | Kiểm thử tại giá trị sát ranh giới, ví dụ null/non-null, blank/non-blank, max/max+1 |
| Kiểm thử luồng điều khiển | Bảo đảm các nhánh `if/else`, `switch`, success/error path quan trọng được chạy |
| Theo dõi luồng dữ liệu bổ sung | Mô tả dữ liệu đi từ input/mock qua code đến assertion |

Mỗi UTCID nên ghi rõ:

- Case ID thật.
- JUnit method tương ứng.
- EP: phân vùng tương đương.
- BVA: giá trị biên nếu có.
- Control Flow: nhánh code được thực thi.
- Data Flow: dữ liệu đi từ input/mock đến assertion.

## 5. Phân Loại Case

Hàng `Type(N : Normal, A : Abnormal, B : Boundary)` phải dùng đúng:

| Type | Ý nghĩa |
| --- | --- |
| `N` | Normal case, input hợp lệ và luồng xử lý thành công |
| `A` | Abnormal case, input không hợp lệ hoặc luồng exception/error |
| `B` | Boundary case, giá trị nằm tại hoặc sát ranh giới |

Không để trống type cho UTCID đã có test case.

## 6. Quy Tắc Code Test

Trước khi điền workbook:

1. Phải có JUnit test thật trong `05-Development/ventourkid-api/src/test/java`.
2. Mỗi UTCID phải trace được đến ít nhất một JUnit method.
3. Test phải chạy pass trước khi ghi status `P`.
4. Không ghi `Passed` hoặc `P` nếu chưa chạy test.
5. Nếu cần test DTO validation, dùng Jakarta Validator local.
6. Nếu cần test service, ưu tiên mock repository, storage, Kafka, external client.

Không chạy PostgreSQL Docker cho unit test. Unit test phải dùng mock/local object. Supabase hoặc database thật chỉ dùng cho integration/e2e khi có yêu cầu riêng.

## 7. Command Verify

Chạy test từ thư mục API:

```powershell
cd D:\Ky9\su26-sep490_g70\05-Development\ventourkid-api
.\mvnw.cmd test '-Dtest=TenTestClass1,TenTestClass2'
```

Sau khi chạy, cập nhật vào workbook:

- Command đã chạy.
- Tổng số tests run.
- Failures.
- Errors.
- Skipped.
- Executed date.
- Status từng UTCID.

## 8. Quy Tắc Đặt Tên File

Đặt file theo module hoặc chức năng:

```text
KTBMS-<MODULE>-UNIT-TEST-CASES.xlsx
```

Ví dụ:

- `KTBMS-ATTENDANCE-UNIT-TEST-CASES.xlsx`
- `KTBMS-MEDIA-UNIT-TEST-CASES.xlsx`
- `KTBMS-BOOKING-UNIT-TEST-CASES.xlsx`

Nên lưu trong:

`06-Testing/AI`

hoặc thư mục kiểm thử tương ứng nếu dự án quy định nơi khác.

## 9. Checklist Trước Khi Hoàn Thành

Trước khi báo hoàn thành, phải kiểm tra:

- File được tạo từ đúng template `Report5_Unit_Test.xlsx`.
- Sheet `Guideline` còn nguyên.
- Các sheet chuẩn vẫn tồn tại.
- Các merge cell/format chính không bị phá.
- Hàng UTCID vẫn là `UTCID01`, `UTCID02`, ...
- Sheet `Functions` đã điền class/function/sheet/description/precondition.
- Sheet `Statistics` có công thức tổng hợp đúng.
- Mỗi UTCID có condition và confirm.
- Mỗi UTCID có type `N`, `A`, hoặc `B`.
- Mỗi UTCID có status `P` chỉ khi test thật đã pass.
- Workbook có đủ nội dung EP, BVA, Control Flow, Data Flow.
- Maven test đã chạy thành công.
- Không dùng PostgreSQL Docker cho unit test.

## 10. Quy Trình Thực Hiện

1. Đọc source code của function cần test.
2. Xác định các nhánh điều kiện, input hợp lệ/không hợp lệ và giá trị biên.
3. Viết hoặc cập nhật JUnit test.
4. Chạy Maven test.
5. Copy template Report5 thành file workbook mới.
6. Điền `Cover`, `Functions`, `Statistics`.
7. Điền các sheet `Function` theo ma trận `Condition / Confirm / Result`.
8. Validate lại workbook bằng cách kiểm tra số UTCID, type, status và các hàng bắt buộc.
9. Cập nhật reading guide nếu thêm module mới hoặc thay đổi quy ước.
