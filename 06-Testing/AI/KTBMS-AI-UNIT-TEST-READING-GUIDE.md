# Hướng Dẫn Đọc Report5 Unit Test Cho Attendance Và Media

Tài liệu này hướng dẫn cách đọc 2 file unit test trong thư mục `06-Testing/AI`. Hai file này được làm lại từ template gốc `06-Testing/Report5_Unit_Test.xlsx` và bám theo sheet `Guideline` của template.

## 1. Các File Báo Cáo

| Nhóm | File |
| --- | --- |
| Báo cáo unit test Attendance | `06-Testing/AI/KTBMS-ATTENDANCE-UNIT-TEST-CASES.xlsx` |
| Báo cáo unit test Media | `06-Testing/AI/KTBMS-MEDIA-UNIT-TEST-CASES.xlsx` |
| Template gốc | `06-Testing/Report5_Unit_Test.xlsx` |

Hai workbook giữ nguyên cấu trúc sheet của template:

- `Guideline`
- `Cover`
- `Functions`
- `Statistics`
- `Function 1`
- `Function 2`
- `Function3`
- `Example`

Tên cột test case trong ma trận được giữ nguyên dạng `UTCID01`, `UTCID02`, ... theo format Report5; không đổi tên thành `ATT-UT-*` hoặc `MED-UT-*`.

## 2. Cách Đọc Theo Guideline Report5

Theo guideline của template, mỗi unit test case là một tổ hợp giữa:

- `Condition`: precondition và các giá trị input.
- `Confirm`: expected output, exception hoặc log message.
- `Result`: loại case và kết quả chạy test.

Trong các sheet `Function`, đọc như sau:

| Vị trí | Ý nghĩa |
| --- | --- |
| Row 2 | Function code và function name, lấy từ sheet `Functions` |
| Row 3 | Created By và Executed By |
| Row 4 | Lines of code và lack of test cases |
| Row 5 | Test requirement của function |
| Row 9, từ column F trở đi | Cột `UTCID01`, `UTCID02`, ... |
| Row 10-30 | `Condition`: precondition, input values, phân vùng dữ liệu, giá trị biên |
| Row 14-18 | Ghi chú chi tiết theo từng UTCID: case ID thật, JUnit method, EP, BVA, Control Flow, Data Flow |
| Row 31-38 | `Confirm`: expected return, expected exception, expected log/result |
| Row 39 | Loại case: `N` normal, `A` abnormal, `B` boundary |
| Row 40 | Kết quả: `P` passed, `F` failed |
| Row 41 | Ngày execute |
| Row 42 | Defect ID, để trống nếu passed |

Ký hiệu `O` nghĩa là UTCID ở cột đó sử dụng condition hoặc confirmation tại hàng tương ứng.

## 3. Mapping Attendance

| Function sheet | Function code | Nội dung | UTCID |
| --- | --- | --- | --- |
| `Function 1` | `ATT-F01` | `startSession` và validation `StartAttendanceSessionRequest.tourId` | `UTCID01` đến `UTCID02` |
| `Function 2` | `ATT-F02` | `overrideRecord` và validation `OverrideAttendanceRecordRequest` | `UTCID01` đến `UTCID04` |
| `Function3` | `ATT-F03` | `closeSession` và summary response | `UTCID01` |

Code và test liên quan:

| Loại | Path |
| --- | --- |
| Source | `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/attendance/controller/AttendanceSessionController.java` |
| Source | `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/attendance/dto/StartAttendanceSessionRequest.java` |
| Source | `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/attendance/dto/OverrideAttendanceRecordRequest.java` |
| Test | `05-Development/ventourkid-api/src/test/java/com/ventourkids/features/attendance/controller/AttendanceSessionControllerTest.java` |
| Test | `05-Development/ventourkid-api/src/test/java/com/ventourkids/features/attendance/dto/AttendanceDtoValidationTest.java` |

Command verify:

```powershell
cd D:\Ky9\su26-sep490_g70\05-Development\ventourkid-api
.\mvnw.cmd test '-Dtest=AttendanceSessionControllerTest,AttendanceDtoValidationTest'
```

Kết quả mới nhất: `Tests run: 7, Failures: 0, Errors: 0, Skipped: 0`.

## 4. Mapping Media

| Function sheet | Function code | Nội dung | UTCID |
| --- | --- | --- | --- |
| `Function 1` | `MED-F01` | `TourMediaService`: upload, validation, moderation, timeline, policy, face processing | `UTCID01` đến `UTCID11` |
| `Function 2` | `MED-F02` | `TourMediaMapper`: map entity sang response DTO | `UTCID01` đến `UTCID02` |
| `Function3` | `MED-F03` | `MediaAccessPolicyService`: role/authority policy | `UTCID01` đến `UTCID05` |

Code và test liên quan:

| Loại | Path |
| --- | --- |
| Source | `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/media/service/TourMediaService.java` |
| Source | `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/media/mapper/TourMediaMapper.java` |
| Source | `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/media/service/MediaAccessPolicyService.java` |
| Test | `05-Development/ventourkid-api/src/test/java/com/ventourkids/features/media/service/TourMediaServiceTest.java` |
| Test | `05-Development/ventourkid-api/src/test/java/com/ventourkids/features/media/mapper/TourMediaMapperTest.java` |
| Test | `05-Development/ventourkid-api/src/test/java/com/ventourkids/features/media/service/MediaAccessPolicyServiceTest.java` |

Command verify:

```powershell
cd D:\Ky9\su26-sep490_g70\05-Development\ventourkid-api
.\mvnw.cmd test '-Dtest=TourMediaServiceTest,TourMediaMapperTest,MediaAccessPolicyServiceTest'
```

Kết quả mới nhất: `Tests run: 18, Failures: 0, Errors: 0, Skipped: 0`.

## 5. Kỹ Thuật White-box Testing

Dựa trên nguyên lý **White-box testing**, báo cáo tập trung vào các kỹ thuật chính:

| Kỹ thuật | Cách thể hiện trong workbook |
| --- | --- |
| Phân vùng tương đương | Các dòng `Equivalence Partitioning` mô tả phân vùng hợp lệ/không hợp lệ của input |
| Phân tích giá trị biên | Các dòng `Boundary Value Analysis` mô tả mốc biên như null/non-null, blank/non-blank, 500/501, 0.72/0.71 |
| Kiểm thử luồng điều khiển | Các dòng `Control Flow` mô tả nhánh code được thực thi như IMAGE/VIDEO, APPROVE/REJECT, MY_CHILD, permission pass/fail |
| Theo dõi luồng dữ liệu bổ sung | Các dòng `Data Flow` mô tả dữ liệu đi từ input/mock qua controller/service/mapper đến assertion |

## 6. Lưu Ý Môi Trường

Không chạy PostgreSQL Docker cho các unit test này. Các dependency như repository, storage, InsightFace, Kafka và database access đều được mock hoặc dùng object local. Supabase/PostgreSQL chỉ cần khi chạy integration test, e2e test hoặc app thật.
