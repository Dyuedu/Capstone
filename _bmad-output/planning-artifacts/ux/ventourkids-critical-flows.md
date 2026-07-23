# VentourKids Critical Flows

## 1. Booking-to-Operation Handoff

### Goal

Chuyển booking đã được trường xác nhận sang operation plan có thể khóa và triển khai.

### Primary roles

- School Representative
- Sales Staff
- Tour Operator Staff
- Tour Manager

### Flow

1. Sales Staff hoặc School Representative tạo / cập nhật Booking Detail.
2. School Representative xác nhận booking phía trường.
3. School Representative upload roster.
4. Hệ thống đưa user vào Roster Review / Error Repair nếu có duplicate hoặc thiếu field.
5. Authorization Record Review xác minh consent flags cần thiết.
6. Tour Operator Staff tạo Operation Plan Builder.
7. Vehicle / Group Assignment và Tracker Planning được hoàn tất.
8. Tour Manager mở Tour Readiness Review.
9. Nếu đủ điều kiện, Tour Manager hoặc policy flow cho phép lock plan.

### UX risks to handle

- Booking confirmed nhưng roster chưa hợp lệ.
- Operation plan thiếu vehicle assignment hoặc selected-tracker justification.
- School Representative không hiểu vì sao handoff bị chặn.

### Key states

- `loading`
- `empty`
- `error`
- `no consent`
- `access denied`

## 2. Consent-to-Face-Enrollment

### Goal

Chỉ cho phép enrollment khi consent hợp lệ và user đúng vai trò.

### Primary roles

- Parent
- Teacher / School Supervisor
- School Representative

### Flow

1. User mở Assigned Students hoặc Child Profile.
2. Vào Consent / Enrollment Readiness.
3. Hệ thống kiểm tra face-related consent flag.
4. Nếu thiếu consent, user thấy `no consent` và không vào capture step.
5. Nếu đủ consent, user mở Face Enrollment.
6. Capture nhiều samples theo flow.
7. Hệ thống xác nhận lưu enrollment artifact và audit trail.

### UX risks to handle

- User được vào camera rồi mới biết thiếu consent.
- Parent hiểu nhầm mình có thể tự thay đổi consent.
- Enrollment thành công nhưng user không biết dữ liệu mới chỉ lưu local hay đã sync.

### Key states

- `loading`
- `no consent`
- `offline`
- `saved locally`
- `sync pending`
- `sync failed`

## 3. Field Attendance / Headcount

### Goal

Hoàn tất checkpoint attendance bằng face support và manual headcount.

### Primary roles

- Tour Guide
- Teacher / School Supervisor

### Flow

1. User mở Guide Active Tour hoặc Assigned Tours.
2. Chọn checkpoint hiện tại.
3. Vào Checkpoint Attendance.
4. Thực hiện face attendance support.
5. Hệ thống nhóm kết quả: matched, needs confirmation, unresolved.
6. User mở Manual Headcount để xác nhận tổng số hiện diện.
7. Nếu cần, override/correct attendance với lý do.
8. Checkpoint chỉ hoàn tất khi headcount được xác nhận.

### UX risks to handle

- User nghĩ face attendance là đủ.
- Attendance override không đủ trace.
- Mạng yếu làm user hiểu sai dữ liệu đã lên HQ.

### Key states

- `loading`
- `offline`
- `saved locally`
- `sync pending`
- `sync failed`
- `error`

## 4. Offline Incident Report and Later Sync

### Goal

Cho phép guide ghi nhận incident khi offline nhưng không làm HQ hiểu nhầm đã nhận được.

### Primary roles

- Tour Guide
- Tour Manager

### Flow

1. Guide mở Incident Report.
2. Thiết bị đang offline hoặc mạng yếu.
3. User tạo incident draft với type, severity, affected students, note, evidence.
4. Hệ thống lưu local record với local identifier.
5. Screen chuyển sang `saved locally` hoặc `sync pending`.
6. User thấy record trong Offline Sync Queue.
7. Khi có mạng, hệ thống retry sync theo priority.
8. Tour Manager chỉ thấy incident sau khi sync thành công.

### UX risks to handle

- Guide tưởng HQ đã biết incident.
- Duplicates khi user tạo lại bản ghi do không thấy sync state.
- Evidence upload fail nhưng incident text đã lên server.

### Key states

- `offline`
- `saved locally`
- `sync pending`
- `sync failed`
- `error`

## 5. Tracker Replacement

### Goal

Thay tracker tại hiện trường với trace rõ và không làm sai active assignment.

### Primary roles

- Tour Guide
- Tour Manager

### Flow

1. Guide mở Tracker Replacement từ Guide Active Tour hoặc tracker warning.
2. Scan QR tracker mới.
3. Chọn target đang được thay.
4. Nhập lý do replacement và evidence nếu cần.
5. Nếu offline, record được lưu local và gắn `Pending manager confirmation`.
6. Nếu online, request được gửi tới Tracker Review Queue.
7. Tour Manager review replacement.
8. Khi confirm, tracker cũ chuyển `Replaced`, tracker mới `Active`.

### UX risks to handle

- Parent thấy location của tracker mới trước khi assignment hợp lệ.
- Guide thay nhầm target.
- Stale/low-battery warning không dẫn tới action phù hợp.

### Key states

- `loading`
- `offline`
- `saved locally`
- `sync pending`
- `stale GPS`
- `low battery`
- `error`

## 6. Media Review / Removal Request

### Goal

Cho phép parent hoặc school gửi yêu cầu rà soát media mà không bypass moderation authority.

### Primary roles

- Parent
- School Representative
- Tour Manager
- Admin

### Flow

1. Parent mở Media Gallery hoặc School Representative mở media review request area.
2. Chọn media cần rà soát.
3. Gửi request với lý do.
4. Hệ thống ghi request và trạng thái chờ review.
5. Tour Manager hoặc Admin mở Media / Livestream Control.
6. Review consent scope và media state.
7. Quyết định giữ, ẩn, che mờ, hoặc gỡ.
8. Requester thấy kết quả xử lý.

### UX risks to handle

- Requester tưởng media bị gỡ ngay sau khi submit request.
- Media preview vô tình lộ non-consenting student.
- Thiếu distinction giữa approved media và pending-review media.

### Key states

- `loading`
- `empty`
- `error`
- `access denied`

## 7. Missing Student Escalation

### Goal

Hỗ trợ điều phối nhanh khi học sinh bị đánh dấu mất liên lạc hoặc missing.

### Primary roles

- Tour Guide
- Teacher / School Supervisor
- Tour Manager

### Flow

1. Guide hoặc Teacher tạo Incident Report severity cao / `missing student`.
2. Nếu online, HQ nhận incident; nếu offline, local record được giữ và user thấy rõ chưa sync.
3. Tour Manager mở Incident Center.
4. Xem last checkpoint, attendance/headcount, tracker state, last known location, liên hệ liên quan.
5. Xác nhận escalation path nội bộ.
6. Cập nhật incident state và ghi quyết định vận hành.
7. Khi resolved hoặc chuyển sang xử lý ngoài hệ thống, VentourKids giữ trail và archive logic phù hợp.

### UX risks to handle

- Telemetry stale nhưng UI làm như realtime.
- User tưởng hệ thống tự dispatch emergency services.
- Incident evidence lộ cho role không đủ quyền.

### Key states

- `loading`
- `offline`
- `sync pending`
- `stale GPS`
- `low battery`
- `access denied`

## 8. Cross-Flow State Rules

- `offline` luôn dùng banner/persistent state, không dùng toast ngắn.
- `saved locally` và `sync pending` phải gắn với record cụ thể, không chỉ hiển thị global.
- `stale GPS` luôn đi cùng `Last Known Location`.
- `no consent` phải nêu rõ action nào bị chặn, không chỉ báo lỗi chung chung.
- `access denied` không được render preview dữ liệu nhạy cảm trước rồi mới chặn.

