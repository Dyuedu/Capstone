# Phụ lục nguồn: Kiến trúc và bằng chứng cơ chế VentourKids

**Mục đích:** Tài liệu nguồn bổ sung để nạp vào NotebookLM cùng với `THUAT_TOAN_VA_CO_CHE_HE_THONG_VENTOURKIDS.md`. Tài liệu này đặt các thuật toán/cơ chế vào đúng kiến trúc hệ thống, luồng nghiệp vụ và giới hạn triển khai.

## 1. Bối cảnh kiến trúc

VentourKids là hệ thống quản lý tour học sinh gồm các lớp chính:

- Ứng dụng web và mobile phục vụ các vai trò vận hành, phụ huynh và quản trị.
- API backend điều phối quy tắc nghiệp vụ, phân quyền, lưu trữ và tích hợp dịch vụ.
- PostgreSQL lưu dữ liệu nghiệp vụ; pgvector hỗ trợ truy vấn vector khi cần.
- InsightFace service sinh face embedding từ ảnh.
- GPS phone emulator/thiết bị gửi telemetry qua MQTT hoặc HTTP.
- Map4D cung cấp bản đồ và kết quả route/ETA; LiveKit cung cấp hạ tầng livestream/egress.

**Nguyên tắc quan trọng:** InsightFace, Map4D và LiveKit là thành phần bên ngoài. VentourKids tích hợp chúng, kiểm tra dữ liệu đầu vào, áp dụng consent/phân quyền/ngưỡng nghiệp vụ và hiển thị trạng thái cho người dùng.

## 2. Luồng khuôn mặt và điểm danh

1. Phụ huynh hoặc nhân sự có thẩm quyền thực hiện enrollment theo phạm vi được cho phép.
2. Ảnh được gửi tới InsightFace service để phát hiện khuôn mặt và sinh embedding.
3. API kiểm tra consent, model/version, kích thước vector và ngữ cảnh school/tour trước khi lưu hoặc so khớp.
4. Khi điểm danh, query embedding được tìm trong tập embedding active/primary đã lọc theo ngữ cảnh.
5. Cosine score được so với ngưỡng nghiệp vụ để phân loại MATCHED, LOW_CONFIDENCE hoặc NOT_MATCHED.
6. Trường hợp low confidence không mặc định biến thành kết luận chắc chắn; có thể cần xác nhận nghiệp vụ.

**Ý nghĩa an toàn:** Vector sinh trắc học là dữ liệu nhạy cảm. Hệ thống không nên tìm kiếm không giới hạn trên toàn bộ học sinh và không được diễn giải cosine score như xác suất tuyệt đối.

## 3. Luồng GPS telemetry an toàn

1. GPS emulator/thiết bị tạo payload telemetry theo thứ tự field cố định.
2. Payload được ký HMAC-SHA256 bằng secret của credential thiết bị.
3. Server resolve credential đang active, tự tính lại chữ ký và so sánh an toàn trước khi ghi dữ liệu.
4. Server kiểm tra nonce, thời gian `recordedAt`, event type và tọa độ hợp lệ.
5. Dữ liệu được gắn với thời gian server nhận, sequence ingest và trạng thái tín hiệu để truy vết.

**Phân tách khái niệm:** TLS bảo vệ kênh truyền; HMAC xác thực nguồn/tính toàn vẹn payload; HMAC không mã hóa tọa độ và không chứng minh thiết bị thực sự ở vị trí đã gửi.

## 4. Bảo vệ dữ liệu và danh tính

| Thành phần | Cơ chế | Mục tiêu |
|---|---|---|
| PII roster lưu trong DB | AES-GCM, IV ngẫu nhiên cho mỗi lần mã hóa | Bảo mật và kiểm tra toàn vẹn dữ liệu at-rest |
| Mật khẩu người dùng | BCrypt | Chống lưu mật khẩu dạng rõ/hash nhanh không phù hợp |
| OTP, token, checksum | SHA-256 theo context | Hạn chế lưu raw secret lâu dài |
| Sinh OTP và token | SecureRandom | Bảo đảm giá trị khó đoán |
| Request có nguy cơ lạm dụng | Redis fixed-window rate limit | Giới hạn request trong cửa sổ thời gian |

## 5. Độ tin cậy và tính minh bạch vận hành

- GPS signal status dùng quy tắc thời gian: ONLINE khi dữ liệu mới nhất không quá 2 phút; STALE từ trên 2 đến 10 phút; OFFLINE trên 10 phút; UNKNOWN khi thiếu dữ liệu hoặc thiết bị đã RETIRED.
- `STALE` chỉ biểu thị dữ liệu không còn mới; không có nghĩa vị trí chắc chắn sai.
- ETA do Map4D route provider cung cấp. Khi provider suy giảm, hệ thống chỉ tái dùng ETA cache nếu cùng checkpoint và chưa quá 5 phút; kết quả được gắn nhãn STALE.
- Với LiveKit egress nhận HTTP 429, hệ thống retry có kiểm soát bằng `Retry-After` hoặc exponential backoff 2 giây, 4 giây, 8 giây.
- Rate limit fixed-window đơn giản và hiệu quả nhưng có thể burst ở ranh giới hai cửa sổ; đây là trade-off cần nêu rõ.

## 6. Các giới hạn cần trình bày trung thực

- Không khẳng định nhóm tự huấn luyện mô hình nhận diện khuôn mặt hoặc tự cài thuật toán tìm đường.
- Không khẳng định face vector đã có HNSW/IVFFlat/ANN nếu migration triển khai chưa chứng minh index đó tồn tại.
- Nonce chỉ chống replay hoàn chỉnh khi có kiểm tra uniqueness/expiry và xử lý idempotent ở ingest.
- Mean pooling embedding đa góc giúp giảm nhiễu giữa ảnh nhưng không thay liveness hoặc anti-spoofing.
- Cần kiểm thử false match/false reject trên dữ liệu hợp pháp, kiểm thử replay, key rotation, OTP throttling và ranh giới rate limit trước khi khẳng định sẵn sàng ở quy mô lớn.

## 7. Tài liệu đối chiếu trong repository

- `03-Design/_sds_docx_assets/png/architecture/VentourKids_System_Architecture.png`
- `03-Design/_sds_docx_assets/png/sequence/Enroll_Student_Face_Vectors_Sequence_Diagram.png`
- `03-Design/_sds_docx_assets/png/sequence/Capture_Face_Attendance_Sequence_Diagram.png`
- `03-Design/_sds_docx_assets/png/sequence/Register_GPS_Tracking_Device_Sequence_Diagram.png`
- `05-Development/insightface-service/README.md`
- `05-Development/gpsemulator/README.md`
- `02-Requirement/_generated/srs_business_rules.md`
- `02-Requirement/_generated/srs_main_workflows_swimlane.md`

## 8. Hướng dẫn sử dụng trong NotebookLM

Nạp tài liệu này cùng với tài liệu thuật toán gốc. Nếu cần tăng tính trực quan, nạp thêm ba file PNG sequence/architecture ở mục 7. Không nạp file `.env`, log hệ thống hoặc toàn bộ source code vì không cần cho câu chuyện slide và có thể làm loãng nguồn.
