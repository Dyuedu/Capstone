# Face, Parent, Consent, Search - Checklist Test Đơn Giản

## Kết Luận Nhanh

Backend và web test console đã có đủ luồng API chính cho các nhóm sau:

- Đăng ký khuôn mặt: có upload ảnh, lưu metadata ảnh/profile image và `face_embedding`.
- Điểm danh khuôn mặt: có tạo session, capture/match bằng embedding, manual override, offline sync, xem kết quả, đóng phiên.
- Kết nối phụ huynh - học sinh: có link bằng thông tin học sinh và link bằng face embedding.
- Consent phụ huynh: có xem consent trong child profile và revoke `FACE_ATTENDANCE`.
- Tìm kiếm Elasticsearch: có search học sinh/media, outbox, Kafka relay, consumer sync Elasticsearch.

Chưa nên xem là hoàn tất 100% production nếu chưa test các điểm sau:

- Consent hiện thấy rõ endpoint revoke face; media/tracker consent có trong DB summary nhưng chưa thấy endpoint revoke riêng cho media/tracker.
- Face matching phụ thuộc embedding hợp lệ và InsightFace-compatible ONNX model thật; có thể test nhanh bằng embedding JSON có sẵn.
- Chưa thấy unit/integration test riêng cho `facevector`, `attendance`, `parent`, `search` trong backend test folder.
- Search Elasticsearch cần Kafka + Elasticsearch đang chạy và index đã được sync.

## Dữ Liệu Cần Chuẩn Bị

- Tài khoản có quyền: ADMIN hoặc TEACHER/TOUR_GUIDE/TOUR_MANAGER cho attendance; PARENT cho parent flow.
- `studentId`, `schoolId`, `tourId` hoặc booking id có roster trong `booking_roster_students`.
- Ảnh mặt JPEG/PNG/WebP nhỏ hơn 10MB, hoặc embedding JSON array đúng dimension.
- Nếu test search thật: bật Kafka, Elasticsearch, API, web.

## Cách Mở Màn Hình Test Nhanh

- Web route: `/face-ops`
- Console có 3 tab: `Attendance`, `Parent`, `Search`.

## Checklist 1 - Đăng Ký Khuôn Mặt Học Sinh

- [ ] Mở `/face-ops` > tab `Attendance`.
- [ ] Nhập `Student ID`, `School ID`.
- [ ] Chọn ảnh khuôn mặt hợp lệ.
- [ ] Bấm `Upload`.
- [ ] Expected: trả về `imageUrl`, `documentMetadataId`, `storageProvider`, `checksum`; nếu InsightFace bật thì có `embedding`.
- [ ] Nếu upload có embedding, bấm `Save`.
- [ ] Nếu không có embedding, dán embedding JSON vào ô `Embedding JSON array`, rồi bấm `Save`.
- [ ] Expected: trả về `profileId`, `sampleId`, `embeddingId`, `status = ACTIVE`, `embeddingDimension > 0`.
- [ ] Gọi `GET /api/v1/face/students/{studentId}/status`.
- [ ] Expected: `sampleCount >= 1`, `embeddingCount >= 1`, `status = ACTIVE`.

## Checklist 2 - Điểm Danh Khuôn Mặt

- [ ] Mở tab `Attendance`.
- [ ] Nhập `Tour ID / Booking ID`, optional `Checkpoint ID`, chọn `Session type = FACE`.
- [ ] Bấm `Start`.
- [ ] Expected: trả về `sessionId`, `status = OPEN`, `studentCount` đúng với roster.
- [ ] Copy `sessionId` sang form `Capture`.
- [ ] Nhập `Tour ID`, `School ID`, `Attendance Session ID`, embedding của học sinh đã enroll.
- [ ] Bấm `Capture`.
- [ ] Expected nếu match tốt: `result = MATCHED`, có `detectedStudentId`, `confidence >= threshold`.
- [ ] Bấm `Results`.
- [ ] Expected: học sinh vừa scan có `finalStatus = PRESENT`, `method = FACE_RECOGNITION`.
- [ ] Test override: nhập `Session ID`, `Student ID`, chọn `ABSENT` hoặc `LATE`, nhập reason, bấm `Override`.
- [ ] Expected: record đổi sang status mới, `method = MANUAL_OVERRIDE`, có `overrideReason`.
- [ ] Bấm `Results` để kiểm tra lại.
- [ ] Nếu còn record `PENDING`, override hết thành `PRESENT/ABSENT/LATE`.
- [ ] Bấm `Close`.
- [ ] Expected: `status = CLOSED`, có summary total/present/absent/late/overridden.
- [ ] Thử capture/override sau khi close.
- [ ] Expected: bị từ chối do session đã đóng.

## Checklist 3 - Kết Nối Phụ Huynh - Học Sinh

- [ ] Đăng nhập bằng tài khoản PARENT.
- [ ] Mở `/face-ops` > tab `Parent`.
- [ ] Nhập `Student code`, `Full name`, `Date of birth`, `School code`.
- [ ] Bấm `Link`.
- [ ] Expected: trả về `studentId`, `linkStatus = ACTIVE`.
- [ ] Bấm `Profile`.
- [ ] Expected: xem được thông tin child và `consentSummary`.
- [ ] Test link bằng face: nhập `School code`, embedding của con, threshold.
- [ ] Bấm `Scan Link`.
- [ ] Expected: trả về matched student/link active nếu confidence đủ ngưỡng.
- [ ] Test sai thông tin hoặc sai face.
- [ ] Expected: API trả lỗi 4xx, không tạo link.

## Checklist 4 - Consent Phụ Huynh

- [ ] Sau khi link child, bấm `Profile`.
- [ ] Expected: có `faceConsent`, `mediaConsent`, `trackerConsent` trong `consentSummary`.
- [ ] Nhập reason revoke.
- [ ] Bấm `Revoke`.
- [ ] Expected: response `consentType = FACE_ATTENDANCE`, `status = REVOKED`, có `revokedAt`.
- [ ] Gọi lại `Profile`.
- [ ] Expected: `faceConsent = REVOKED`.
- [ ] Thử upload face sample sau revoke.
- [ ] Expected: bị từ chối vì face consent không còn granted.
- [ ] Ghi chú: cần bổ sung/test riêng endpoint revoke media và tracker nếu yêu cầu bắt buộc là phụ huynh revoke cả 3 loại quyền.

## Checklist 5 - Tìm Kiếm Ảnh Bằng Elasticsearch

- [ ] Đảm bảo Kafka và Elasticsearch đang chạy.
- [ ] Enroll face hoặc approve media để tạo outbox.
- [ ] Kiểm tra bằng DB: `elasticsearch_sync_outbox` có event mới, sau vài giây status thành `SYNCED`.
- [ ] Mở `/face-ops` > tab `Search`.
- [ ] Nhập tên học sinh vào `Student Image Search`, optional `School ID`, bấm `Search`.
- [ ] Expected: trả về học sinh đúng tên, có `primaryFaceImageUrl` nếu đã enroll.
- [ ] Nhập tên học sinh vào `Approved Media Search`, optional `Tour ID/School ID`, bấm `Search`.
- [ ] Expected: trả về media đã approve và tagged với học sinh.
- [ ] Tắt Elasticsearch rồi search lại.
- [ ] Expected: API trả lỗi service unavailable hoặc fallback theo cấu hình, không crash API.

## Checklist 6 - Test Lỗi Tối Thiểu

- [ ] Upload file không phải ảnh.
- [ ] Expected: bị từ chối.
- [ ] Upload ảnh lớn hơn 10MB.
- [ ] Expected: bị từ chối.
- [ ] Enroll embedding rỗng hoặc có giá trị invalid.
- [ ] Expected: bị từ chối.
- [ ] Start attendance với tour không có roster.
- [ ] Expected: session có `studentCount = 0` hoặc xử lý theo rule team chấp nhận.
- [ ] Close session khi còn pending.
- [ ] Expected: bị từ chối conflict.
- [ ] Parent truy cập child chưa link.
- [ ] Expected: bị từ chối 403/404.
- [ ] Search không có query name/studentName.
- [ ] Expected: validation error hoặc response rỗng theo rule team chấp nhận.

## Kết Quả Đạt Tối Thiểu

- [ ] Cả 5 flow chính đều có API response thành công.
- [ ] Các bản ghi chính được tạo/cập nhật trong DB: `booking_roster_students`, `face_embedding`, `attendance_sessions`, `attendance_records`, `face_attendance_match_log`, `parent.parent_child_links`, `parent.child_consents`, `tour_media`, `media_face_matches`, `elasticsearch_sync_outbox`.
- [ ] Web `/face-ops` có thể gọi được tất cả API không lỗi frontend.
- [ ] Error cases quan trọng không làm crash API.
- [ ] Có bằng chứng test: screenshot response hoặc log API cho mỗi checklist.
