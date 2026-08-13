# Đề xuất nội dung slide NotebookLM: Thuật toán và cơ chế hệ thống VentourKids

**Nguồn dùng để tạo slide:** `THUAT_TOAN_VA_CO_CHE_HE_THONG_VENTOURKIDS.md`  
**Mục tiêu:** Trình bày rõ VentourKids ứng dụng các thuật toán/cơ chế nào, phần nào do hệ thống điều phối và phần nào do nền tảng bên ngoài cung cấp.

## Prompt đề xuất cho NotebookLM

Tạo bài thuyết trình tiếng Việt 14 slide, phong cách bảo vệ đồ án công nghệ: hiện đại, rõ ràng, ít chữ, ưu tiên sơ đồ luồng dữ liệu và minh họa thay vì đoạn văn dài. Đối tượng là hội đồng đánh giá. Mỗi slide chỉ giữ 3–5 ý chính, nhấn mạnh giới hạn kỹ thuật và không phóng đại năng lực hệ thống. Dùng tông xanh dương/xanh lá phù hợp chủ đề an toàn trẻ em. Không đưa bí mật, khóa, token, dữ liệu cá nhân hoặc ảnh khuôn mặt thật vào slide.

## Kịch bản slide đề xuất

### Slide 1 — Tiêu đề

**Thuật toán và cơ chế xử lý trong VentourKids**  
Phụ đề: AI nhận diện, an toàn GPS, bảo vệ dữ liệu và khả năng vận hành ổn định.

**Hình minh họa:** Bản đồ tư duy gồm 4 nhánh: AI, Security, GPS, Reliability.

### Slide 2 — Bài toán và nguyên tắc trình bày

- VentourKids hỗ trợ quản lý tour học sinh với nhận diện, theo dõi và liên lạc an toàn.
- Chỉ gọi là thuật toán khi có quy tắc đầu vào → xử lý → đầu ra rõ ràng.
- Phân biệt: cơ chế dự án tự điều phối, thư viện AI và dịch vụ bên ngoài.
- Không xem mọi `if/else`, MQTT, RBAC hay bản đồ là thuật toán tối ưu.

**Thông điệp nói:** Sự chính xác trong phạm vi tuyên bố quan trọng hơn việc liệt kê nhiều công nghệ.

### Slide 3 — Bản đồ các cơ chế cốt lõi

| Cụm | Cơ chế tiêu biểu | Giá trị mang lại |
|---|---|---|
| AI thị giác | Embedding, cosine similarity | Hỗ trợ nhận diện/điểm danh |
| AI trợ lý | Semantic retrieval | Chọn tri thức liên quan cho câu hỏi |
| An toàn GPS | HMAC, nonce, clock-skew | Xác thực và kiểm soát telemetry |
| Bảo mật dữ liệu | AES-GCM, BCrypt, SHA-256, SecureRandom | Bảo vệ PII, mật khẩu, OTP/token |
| Độ tin cậy | Rate limit, retry, state classifier, cache fallback | Hệ thống ổn định và minh bạch trạng thái |

**Hình minh họa:** 5 khối màu nối tới lõi “VentourKids”.

### Slide 4 — Nhận diện khuôn mặt: vai trò của InsightFace

- VentourKids không tự huấn luyện mạng neural.
- InsightFace `buffalo_l` phát hiện khuôn mặt và sinh embedding 512 chiều.
- Hệ thống kiểm tra dữ liệu, consent, phạm vi tour và ngưỡng nghiệp vụ.
- Không phát hiện được mặt → không coi là enrollment/recognition thành công.

**Sơ đồ:** Ảnh đầu vào → InsightFace detection + embedding → API kiểm tra điều kiện → lưu/tìm kiếm.

### Slide 5 — So khớp khuôn mặt bằng vector

- Chuẩn hóa L2 đưa embedding về cùng thang đo.
- Cosine similarity đo độ gần hướng giữa vector truy vấn và vector đã đăng ký.
- pgvector chọn vector có cosine distance nhỏ nhất; `confidence = 1 - distance`.
- Tìm kiếm luôn được lọc theo ngữ cảnh: trường học, tour, trạng thái active/primary.

**Công thức hiển thị:** `cos(q,v) = (q · v) / (||q|| × ||v||)`.

### Slide 6 — Từ score đến quyết định điểm danh

- Score không phải xác suất danh tính đúng tuyệt đối.
- Face attendance: `≥ 0.72` là MATCHED; `0.50–<0.72` là LOW_CONFIDENCE; thấp hơn là NOT_MATCHED.
- Auto-mark chỉ PRESENT khi score `≥ 0.60`; các trường hợp còn lại để PENDING.
- Ngưỡng cần hiệu chỉnh bằng dữ liệu thử nghiệm hợp pháp, gần bối cảnh sử dụng thật.

**Hình minh họa:** Thước điểm 0 → 1 với ba vùng đỏ/vàng/xanh.

### Slide 7 — Enrollment đa góc: tạo vector đại diện

- Thu nhiều ảnh khuôn mặt đạt yêu cầu ở nhiều góc.
- Mean pooling: lấy trung bình từng chiều embedding.
- L2-normalize lần cuối trước khi lưu primary embedding.
- Từ chối vector lỗi hoặc có norm bằng 0 thay vì lưu dữ liệu không hợp lệ.

**Công thức hiển thị:** `final = mean(e¹, e², …, eⁿ) / ||mean||₂`.

**Lưu ý:** Cơ chế này giảm nhiễu giữa các ảnh, không thay thế liveness/anti-spoofing.

### Slide 8 — AI Assistant: truy xuất ngữ nghĩa thay vì “AI biết tất cả”

- Knowledge base/FAQ được chia thành chunk và chuyển thành embedding.
- Câu hỏi được embedding trong cùng không gian vector.
- Hệ thống xếp hạng các chunk theo cosine similarity và chỉ chọn kết quả vượt ngưỡng.
- Context được đưa cho AI; đây là RAG retrieval, không phải mô hình được huấn luyện từ dữ liệu dự án.

**Sơ đồ:** Câu hỏi → query embedding → top knowledge chunks → context → câu trả lời.

### Slide 9 — GPS telemetry: xác thực từng bản tin

- GPS gửi dữ liệu qua MQTT/HTTP; TLS bảo vệ kênh truyền.
- HMAC-SHA256 ký canonical payload bằng secret của thiết bị.
- Server tái tạo payload, tính chữ ký kỳ vọng và so sánh constant-time.
- Sai hoặc thiếu chữ ký bị từ chối trước khi ghi telemetry.

**Công thức hiển thị:** `signature = Base64Url(HMAC-SHA256(device_secret, canonical_payload))`.

**Điểm cần nói:** HMAC xác thực nguồn và tính toàn vẹn, không mã hóa tọa độ và không chứng minh vị trí vật lý là thật.

### Slide 10 — Chống replay và kiểm soát dữ liệu GPS bất thường

- `nonce` bắt buộc; hệ thống chỉ lưu hash của nonce để audit.
- `recordedAt` bị giới hạn sai lệch tối đa ±10 phút với server.
- Tách thời gian thiết bị ghi nhận và thời gian server nhận; lưu sequence ingest.
- Kiểm tra tọa độ và event type trước khi chấp nhận.

**Rủi ro cần minh bạch:** Code hiện chưa chứng minh duplicate nonce được chặn tại ingest bằng kiểm tra uniqueness/index. Hướng hoàn thiện: kiểm tra trước khi ghi, unique index theo device/credential + nonce hash, xử lý idempotent.

### Slide 11 — Bảo vệ dữ liệu và danh tính theo từng mục đích

| Dữ liệu/tình huống | Cơ chế | Ý nghĩa |
|---|---|---|
| PII roster trong DB | AES-GCM + IV ngẫu nhiên | Mã hóa và kiểm tra toàn vẹn dữ liệu lưu trữ |
| Mật khẩu | BCrypt | Hash có salt và cost factor |
| OTP/token/checksum | SHA-256 | Không lưu raw secret lâu dài |
| Sinh OTP/token | SecureRandom | Khó đoán, không dùng `Math.random()` |

**Thông điệp nói:** Hash không phải mã hóa; AES-GCM không thay thế quản lý khóa an toàn.

### Slide 12 — Chống lạm dụng và độ tin cậy vận hành

- Fixed-window rate limit Redis: `INCR` → đặt `EXPIRE` → vượt ngưỡng trả HTTP 429.
- Ưu điểm: đơn giản, atomic, chi phí thấp; giới hạn: có thể burst ở ranh giới hai cửa sổ.
- LiveKit recording gặp HTTP 429: retry tối đa 4 lần, ưu tiên `Retry-After`.
- Fallback exponential backoff: 2 giây → 4 giây → 8 giây; hiện chưa có jitter.

**Hình minh họa:** Timeline retry với các mốc 2s, 4s, 8s.

### Slide 13 — Trạng thái GPS và ETA minh bạch

- GPS state classifier chạy mỗi 60 giây dựa trên `lastSeenAt`.
- ≤2 phút: ONLINE; >2–≤10 phút: STALE; >10 phút: OFFLINE; thiếu dữ liệu/RETIRED: UNKNOWN.
- `STALE` nghĩa là dữ liệu cũ, không tự kết luận vị trí sai.
- ETA do Map4D route provider tính; nếu provider lỗi, chỉ dùng cache cùng checkpoint còn hạn tối đa 5 phút và gắn nhãn STALE.

**Sơ đồ:** Nhánh điều kiện thời gian cho GPS + nhánh ETA `Map4D OK / Cache stale / Unavailable`.

### Slide 14 — Kết luận, giới hạn và lộ trình hoàn thiện

- Ba nhóm nổi bật: vector AI, mật mã/xác thực an toàn, và quy tắc tăng độ tin cậy vận hành.
- InsightFace và Map4D là thành phần ngoài; dự án tích hợp, kiểm soát điều kiện và chính sách nghiệp vụ.
- Chưa khẳng định có ANN/HNSW cho face vector nếu chưa có migration/index xác thực.
- Ưu tiên tiếp theo: benchmark vector search, bổ sung replay/idempotency defense, đo false match/false reject, kiểm tra key rotation và rate-limit boundary.

**Câu chốt:** VentourKids không chỉ đưa ra kết quả; hệ thống còn gắn kết quả với ngưỡng, trạng thái và giới hạn để vận hành an toàn, minh bạch.

## Gợi ý thiết kế chung

- Tỷ lệ 16:9; mỗi slide tối đa khoảng 35–45 từ ngoài bảng/công thức.
- Dùng ảnh minh họa trừu tượng (vector, khóa, GPS), không dùng ảnh sinh trắc của trẻ thật.
- Tô nổi bật các từ: “do dự án điều phối”, “dịch vụ bên ngoài”, “giới hạn”, “cần hoàn thiện”.
- Với các slide có công thức, chỉ hiển thị một công thức và diễn giải bằng tiếng Việt ngay bên dưới.
