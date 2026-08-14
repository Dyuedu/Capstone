# Kịch bản test: incident mất liên lạc

Schema tham chiếu: `scripts/public_backup.sql`. Seed: `scripts/seed_missing_student_incident_test.sql`.

## Chuẩn bị

1. Dùng database test restore từ backup, áp dụng `V91__incident_operational_context_snapshot.sql`.
2. Bảo đảm có một `operation_plans.status = IN_PROGRESS`, ít nhất hai xe, ba học sinh `ACTIVE` đã được xếp xe và hai GPS device `AVAILABLE` chưa active assignment.
3. Chạy seed bằng `psql -f scripts/seed_missing_student_incident_test.sql`. Mặc định script rollback; để giữ fixture cho API/mobile test, đổi dòng cuối thành `COMMIT`.
4. Đăng nhập bằng một HDV của plan. Với giáo viên/phụ huynh đi cùng, kiểm tra `trip_field_grants` là `ACTIVE`, chưa hết hạn và capability chứa `INCIDENT_REPORT`.

```sql
SELECT account_id, participant_role, operation_vehicle_id, vehicle_scope, capabilities
FROM trip_field_grants
WHERE operation_plan_id = '<plan-id>' AND status = 'ACTIVE';
```

## Kịch bản chính

| ID | Dữ liệu / thao tác | Kết quả mong đợi |
|---|---|---|
| MS-01 | HDV xe A chọn `tracked_student`, xem preview rồi tạo missing incident. | Incident `LOST_STUDENT/CRITICAL/OPEN`; snapshot có attendance, xe A, GPS xe và `personalTrackerTrail.points` trong 60 phút. |
| MS-02 | Mở incident bằng HDV xe B, giáo viên field-active và phụ huynh accompanying field-active. | Cả ba đọc được snapshot/trail dù không phải reporter. |
| MS-03 | Chọn `no_tracker_student`; xe A vẫn có GPS. | Incident vẫn tạo; `vehicleLocation=FOUND`; `studentTrackerLocation` và `personalTrackerTrail` là `NOT_AVAILABLE`; UI không gọi GPS xe là vị trí học sinh. |
| MS-04 | Tạo incident với opt-in vị trí HDV bật/tắt. | Bật: snapshot `reporterLocation=SHARED`; tắt/deny: `NOT_SHARED`; hai trường hợp đều tạo được incident. |
| MS-05 | Gọi API với `trackerType`, `vehicleId`, `studentDeviceId` cố ý sai. | Snapshot vẫn lấy tracker/xe server-side; input legacy không đổi kết quả. |
| MS-06 | Đăng nhập phụ huynh thường chỉ có `parent_links`, không có `trip_field_grants`. | Không tạo được incident và không đọc snapshot/trail. |
| MS-07 | Chuyển incident qua `RESOLVED`, sau đó gọi `/{id}/missing-student-snapshot`. | Field actor nhận 403; Manager/Operator/Admin vẫn xem theo quyền quản trị. |
| MS-08 | Sau khi tạo incident, thêm telemetry/đổi xe/đổi attendance. | Snapshot đã lưu không đổi; trail không xuất hiện thêm điểm mới. |

## API kiểm tra

```http
GET /api/v1/incidents/missing-student-candidates?tourId=<plan-id>
GET /api/v1/incidents/missing-student-context?tourId=<plan-id>&rosterStudentId=<student-id>
POST /api/v1/incidents/missing-student
GET /api/v1/incidents/<incident-id>/missing-student-snapshot
```

Mobile phải hiện roster thật, preview, nhãn “Vị trí xe không phải vị trí học sinh” và lộ trình tracker cá nhân. Web Map4D phải vẽ polyline chỉ khi `personalTrackerTrail.points` có dữ liệu.
