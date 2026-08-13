# Thuật toán và cơ chế xử lý trong VentourKids

**Ngày rà soát:** 13/08/2026  
**Phạm vi mã nguồn:** `05-Development/ventourkid-api`, `05-Development/insightface-service`, `05-Development/gpsemulator`  
**Mục đích:** Liệt kê các thuật toán, cơ chế tính toán và giao thức có ảnh hưởng trực tiếp đến kết quả của hệ thống. Tài liệu phân biệt rõ phần VentourKids tự điều phối/hiện thực với phần do nền tảng, thư viện hoặc dịch vụ ngoài thực hiện.

> Lưu ý thuật ngữ: không phải mọi `if/else` đều là thuật toán. Tài liệu chỉ bao gồm các cơ chế có quy tắc đầu vào - xử lý - đầu ra rõ ràng, đặc biệt là AI/vector, mật mã, chống lạm dụng, retry và phân loại trạng thái. Quy trình nghiệp vụ như chuyển trạng thái tour, phân quyền RBAC hay hiển thị bản đồ được ghi nhận ở phần cuối nhưng không gọi là thuật toán tối ưu/tìm đường.

## 1. Bản đồ tổng quan

| Nhóm | Cơ chế/thuật toán | Hệ thống dùng để làm gì | Nơi hiện thực chính |
|---|---|---|---|
| AI thị giác | InsightFace face detection và embedding | Biến khuôn mặt trong ảnh thành vector đặc trưng | `insightface-service/app/main.py` |
| AI thị giác | Cosine similarity / pgvector nearest-neighbor | Tìm học sinh có khuôn mặt gần nhất với vector đầu vào | `FaceVectorService.java`, `main.py` |
| AI thị giác | Trung bình vector đa góc rồi L2-normalize | Gộp nhiều ảnh enrollment thành một embedding đại diện | `FaceVectorService.java` |
| AI trợ lý | Embedding retrieval và cosine similarity | Chọn knowledge chunk/FAQ gần nghĩa với câu hỏi | `features/aiassistant/*` |
| GPS an toàn | HMAC-SHA256 canonical payload | Xác thực và kiểm tra toàn vẹn từng telemetry | `TelemetrySignatureVerifier.java` |
| GPS an toàn | Nonce hash + kiểm tra trùng + clock-skew | Chống phát lại và hạn chế dữ liệu GPS sai thời điểm | `TelemetryIngestService.java` |
| Bảo mật dữ liệu | AES-GCM | Mã hóa PII của roster khi lưu DB | `AesStringConverter.java` |
| Bảo mật định danh | BCrypt | Băm mật khẩu | `SecurityConfig.java` |
| Bảo mật định danh | SHA-256 | Băm OTP, token và checksum file | `HashUtils.java` và các service gọi nó |
| Bảo mật định danh | SecureRandom | Sinh OTP và token khó đoán | `ParentTripLinkService.java` và invitation services |
| Chống lạm dụng | Fixed-window rate limit Redis | Giới hạn số request theo key trong một cửa sổ thời gian | `RateLimitService.java` |
| Độ tin cậy | Exponential backoff | Thử lại LiveKit egress khi HTTP 429 | `LiveKitAdminClient.java` |
| GPS vận hành | Time-threshold state classifier | Suy ra ONLINE/STALE/OFFLINE/UNKNOWN | `GpsSignalStatusScheduler.java` |
| ETA | Provider route + stale-cache fallback | Tái dùng ETA gần nhất khi Map4D không trả route | `TrackingEtaService.java` |

## 2. Nhận diện khuôn mặt và sinh embedding

### 2.1. Bản chất và chủ thể thực hiện

Đây là cơ chế ML quan trọng nhất của dự án. VentourKids **không tự huấn luyện mạng neural**. Service Python nạp `FaceAnalysis` của thư viện InsightFace; cấu hình backend kỳ vọng model `InsightFace`, phiên bản `buffalo_l`, vector 512 chiều. InsightFace chịu trách nhiệm phát hiện khuôn mặt và suy luận embedding; mã dự án chịu trách nhiệm kiểm tra dữ liệu, chuẩn hóa, lưu vector, giới hạn phạm vi học sinh được tìm và áp dụng ngưỡng nghiệp vụ.

### 2.2. Luồng xử lý

1. Client upload ảnh enrollment, ảnh điểm danh hoặc ảnh media.
2. `FaceAnalysis.get(img)` phát hiện từng khuôn mặt trong ảnh và trả về bounding box cùng embedding.
3. Mỗi embedding được chuyển sang `float32` rồi chuẩn hóa L2:

   ```text
   e_normalized = e / ||e||₂
   ||e||₂ = sqrt(sum(e_i²))
   ```

4. Service trả mỗi khuôn mặt gồm `bbox`, embedding và `providerFaceId`.
5. API Java kiểm tra model/version, đúng chiều vector dự kiến, quyền/consent và phạm vi tour trước khi lưu hoặc tìm kiếm.

Nếu norm bằng 0, Python service không chia để tránh lỗi số học. Nếu ảnh không phát hiện được khuôn mặt, không có embedding hợp lệ và enrollment/recognition không được coi là thành công.

### 2.3. `providerFaceId` không phải định danh sinh trắc học ổn định

Mã Python tạo một SHA-256 digest từ chỉ số khuôn mặt trong ảnh, bounding box và 16 phần tử đầu của embedding. Giá trị này hữu ích để tham chiếu một detection trong response/log; nó không thay thế ID học sinh, không phải chữ ký số và không nên dùng để nhận diện cùng một người giữa các ảnh khác nhau.

### 2.4. Điểm cần trình bày khi bảo vệ

- Model là thành phần bên ngoài; dự án không tuyên bố tự xây mạng nhận diện khuôn mặt.
- Vector là dữ liệu sinh trắc học nhạy cảm. Luồng Java yêu cầu consent trước khi enrollment/attendance và giới hạn người được phép tìm.
- Chất lượng thực tế phụ thuộc ảnh, góc mặt, ánh sáng, model và ngưỡng; cosine score không phải xác suất danh tính đúng theo nghĩa thống kê tuyệt đối.

## 3. So khớp khuôn mặt bằng cosine similarity và pgvector

### 3.1. Công thức

Với query vector `q` và vector enrollment `v`, cosine similarity là:

```text
cos(q, v) = (q · v) / (||q||₂ × ||v||₂)
```

Giá trị càng gần 1 thì hai vector càng cùng hướng và càng giống nhau. Khi các vector đã L2-normalize, cosine similarity chính là dot product. Mã AI assistant tự tính công thức này trong `VectorMath.cosineSimilarity`; phần face dùng toán tử cosine distance của pgvector:

```sql
distance   = embedding <=> query_embedding
confidence = 1 - distance
ORDER BY embedding <=> query_embedding ASC
```

Nói cách khác: database chọn các vector có **cosine distance nhỏ nhất**, rồi service biểu diễn ngược lại thành `confidence` lớn hơn là tốt hơn.

### 3.2. Phạm vi tìm kiếm trước khi xếp hạng

Không tìm trên toàn bộ dữ liệu vô điều kiện. Query lọc embedding active/primary và ràng buộc theo ngữ cảnh phù hợp (school, tour; tùy luồng có thể có group). Điều này vừa giảm candidate không liên quan vừa hạn chế rủi ro một học sinh ngoài chuyến bị match.

`topK` mặc định là 5 và bị chặn tối đa 20 ở `FaceVectorService`. Python recognition service cũng áp dụng `top_k` cấu hình, sau đó chỉ giữ candidate vượt ngưỡng thấp nhất.

### 3.3. Các ngưỡng hiện có

Các ngưỡng dưới đây là **quy tắc quyết định sau similarity**, không phải bản thân thuật toán cosine:

| Luồng | Ngưỡng/cách phân loại |
|---|---|
| InsightFace media recognition | Candidate `< 0.45`: bỏ candidate; `0.45–<0.55`: LOW_CONFIDENCE; `>= 0.55`: MATCHED |
| Face attendance Java | `>= 0.72`: MATCHED; `0.50–<0.72`: LOW_CONFIDENCE; `< 0.50`: NOT_MATCHED |
| Auto-mark attendance với LOW_CONFIDENCE | Chỉ tự PRESENT khi score `>= 0.60`; còn lại PENDING |
| Liên kết parent-child bằng face | Mặc định cần score `>= 0.80` |

Ngưỡng cấu hình có thể khác theo deployment. Khi báo cáo, cần nêu đây là ngưỡng vận hành mặc định của mã hiện tại, cần hiệu chỉnh bằng tập dữ liệu thử nghiệm hợp pháp trước khi dùng thực tế.

### 3.4. Tình trạng index vector

Mã dùng pgvector và có `ORDER BY embedding <=> query`. Tuy nhiên, trong phạm vi migration SQL đã rà soát, **chưa có bằng chứng chắc chắn về `CREATE INDEX ... USING hnsw` hoặc `ivfflat` cho bảng `face_embedding` đang được triển khai**. Vì vậy không được khẳng định hệ thống đã dùng Approximate Nearest Neighbor (ANN)/HNSW. Không có index phù hợp, Postgres có thể tính khoảng cách trên nhiều dòng rồi sort; khi dữ liệu lớn cần benchmark và bổ sung index pgvector phù hợp.

## 4. Gộp embedding enrollment đa góc

Khi đăng ký khuôn mặt đa góc, API thu embedding của các ảnh được chấp nhận, tạo vector đại diện rồi lưu làm primary embedding.

### 4.1. Thuật toán mean pooling + L2 normalization

Giả sử có `n` embedding cùng chiều `e¹, e², …, eⁿ`:

```text
m_j = (e¹_j + e²_j + … + eⁿ_j) / n
final = m / ||m||₂
```

Mã `aggregateEmbeddings` kiểm tra danh sách không rỗng, tất cả vector cùng chiều, cộng từng chiều, chia cho số mẫu và chuẩn hóa L2. Nếu norm sau gộp không hợp lệ/0, service từ chối (`FACE-017`) thay vì lưu một vector hỏng.

### 4.2. Ý nghĩa và giới hạn

Mean pooling làm giảm nhiễu riêng lẻ giữa các góc/ảnh, nhưng không thay thế kiểm định liveness hay anti-spoofing. Chất lượng phụ thuộc việc các ảnh đầu vào thực sự cùng một người, rõ mặt và đủ đa dạng. Đây là vector averaging, không phải thuật toán huấn luyện hoặc clustering.

## 5. AI Assistant: semantic retrieval bằng embedding

Knowledge base và FAQ được biến thành embedding bởi embedding client. Query được embed cùng không gian vector, sau đó hệ thống lấy các chunks có cosine similarity cao nhất:

1. Indexer chia/lưu các knowledge chunks và embedding.
2. Với query, sinh query embedding.
3. `InMemoryVectorStore` duyệt từng vector, gọi `VectorMath.cosineSimilarity`, chấm điểm và xếp hạng giảm dần.
4. `PgVectorStore`/`KnowledgeChunkEmbeddingRepository` có thể để PostgreSQL làm tương đương qua `<=>`, với `score = 1 - distance`, điều kiện ngưỡng score và `ORDER BY` distance.
5. Chỉ các chunk enabled, không placeholder và vượt threshold mới trở thành context cho AI.

Độ phức tạp bản in-memory là xấp xỉ `O(N × d)` cho N chunk và d chiều vector, cộng chi phí chọn/sort top result. Đây là RAG retrieval theo vector, không phải model tự trả lời được huấn luyện từ dữ liệu dự án.

## 6. Xác thực GPS telemetry: canonical payload + HMAC-SHA256

### 6.1. Mục tiêu

GPS phone emulator/thiết bị gửi telemetry qua MQTT/HTTP. TLS bảo vệ kênh truyền; HMAC bảo đảm payload được tạo bởi bên biết secret của device credential và chưa bị thay đổi. HMAC **không mã hóa** latitude/longitude.

### 6.2. Tạo chữ ký

`TelemetrySignatureVerifier` tạo chuỗi canonical theo protocol. V2 bao gồm, theo thứ tự cố định: version `v2`, device code, credential ref, boot ID, event ID, nonce, event type, tọa độ, accuracy, source type, heading, altitude, battery, signal, firmware version, buffered flag và recordedAt epoch-millisecond. Chuỗi null/whitespace được chuyển về biểu diễn quy ước; số decimal dùng `stripTrailingZeros().toPlainString()` để client và server không ký hai chuỗi khác nhau cho cùng một số.

```text
M = canonicalPayload(request)
tag = HMAC-SHA256(device_secret_UTF8, M_UTF8)
signature = Base64Url-no-padding(tag)       // protocol v2
```

V1 dùng canonical field cũ và Base64 chuẩn. Server tự suy ra V2 nếu request có protocol version, boot ID hoặc credential ref phù hợp.

### 6.3. Xác minh

Server resolve device credential active, giải mã secret đã lưu, tính `expectedTag` lại từ payload nhận được, decode signature và so sánh với `MessageDigest.isEqual`. Cách so sánh này tránh early-exit rõ ràng theo byte khác nhau, giảm rủi ro timing attack hơn so sánh chuỗi thông thường. Nếu thiếu/không đúng chữ ký, request bị từ chối trước khi ghi telemetry.

## 7. Chống replay, trùng sự kiện và dữ liệu GPS sai thời điểm

Đây là tổ hợp nhiều cơ chế, không phải một hash đơn lẻ:

1. `nonce` là bắt buộc.
2. Server tính `nonceHash = SHA-256(nonce)` và lưu hash thay vì plaintext nonce; signature cũng được hash để audit.
3. `recordedAt` phải nằm trong sai lệch tối đa ±10 phút so với server (`MAX_CLOCK_SKEW`).
4. Server tự tăng sequence/cursor ingest của thiết bị và lưu `receivedAt`; event time của thiết bị được tách với thời điểm server nhận.
5. Tọa độ và event type được validate; event POSITION cần tọa độ hợp lệ. Một số heartbeat/no-fix có thể mang cell context thay vì giả tọa độ GPS.

**Giới hạn quan trọng của mã hiện tại:** `TelemetryEventRepository` có khai báo `findByNonceHash`, nhưng `TelemetryIngestService.ingestTelemetry` đang không gọi nó và entity/migration rà soát không cho thấy unique constraint trên `nonce_hash`. Vì vậy nonce hiện được bắt buộc, ký và lưu hash, nhưng chưa có bằng chứng rằng duplicate nonce bị chặn ở ingest. Muốn hoàn thiện replay/idempotency defense cần kiểm tra hash trước khi ghi, đồng thời đặt unique index theo phạm vi phù hợp (ít nhất credential/device + nonce hash) và xử lý xung đột một cách idempotent.

Nonce chỉ thực sự chống replay khi có kiểm tra uniqueness/expiry như trên và thiết bị không tái sử dụng nonce; secret cũng không được lộ. HMAC không ngăn một thiết bị hợp lệ cố ý gửi tọa độ giả; nó xác minh nguồn khóa bí mật, không chứng minh vị trí vật lý.

## 8. AES-GCM cho PII roster khi lưu trữ

`AesStringConverter` là JPA `AttributeConverter` mã hóa các trường string PII roster.

### 8.1. Encryption

1. Lấy khóa AES từ `VENTOURKIDS_ROSTER_ENCRYPTION_KEY`, property tương ứng hoặc legacy env theo thứ tự ưu tiên.
2. Sinh IV 12 byte mới bằng `SecureRandom` cho **mỗi lần mã hóa**.
3. Khởi tạo `AES/GCM/NoPadding` với tag 128 bit.
4. Mã hóa UTF-8 plaintext. GCM trả ciphertext kèm authentication tag.
5. Lưu `Base64(IV || encrypted-and-tag)`.

```text
iv = SecureRandom(12 bytes)
ciphertext_and_tag = AES-GCM-Encrypt(key, iv, plaintext)
db_value = Base64(iv || ciphertext_and_tag)
```

### 8.2. Decryption và thuộc tính bảo mật

Khi đọc, converter Base64-decode, tách 12 byte IV đầu, dùng cùng key và GCM tag để decrypt. Nếu ciphertext, IV, tag hoặc key sai, GCM xác thực thất bại; dữ liệu không được trả về như plaintext hợp lệ.

AES-GCM cung cấp confidentiality và integrity của dữ liệu at-rest, nhưng key management vẫn là điểm quyết định: key phải ở secret manager/environment an toàn, không log, có kế hoạch rotation. Do IV ngẫu nhiên, cùng plaintext thường tạo ciphertext khác nhau; vì vậy không thể tìm kiếm equality trực tiếp trên ciphertext AES-GCM.

## 9. BCrypt, SHA-256, SecureRandom và OTP

### 9.1. BCrypt cho password

`SecurityConfig` khai báo `BCryptPasswordEncoder`. BCrypt là password hashing function có salt và cost factor; khi đăng nhập, encoder verify password bằng cách tính/kiểm tra theo hash đã lưu. Không dùng SHA-256 đơn thuần cho password.

### 9.2. SHA-256 cho token/OTP/checksum

`HashUtils.sha256` tạo SHA-256 UTF-8 rồi hex-encode. Hệ thống dùng nó cho OTP đã bind vào context key, token public invitation và checksum tài nguyên. Ví dụ OTP được lưu theo:

```text
stored_otp_hash = SHA-256(context_key + ":" + otp)
```

Khi verify, server hash OTP người dùng nhập cùng context và so khớp với Redis. Raw OTP/token không cần được lưu DB/Redis lâu dài.

SHA-256 là hash một chiều, không mã hóa. Nó phù hợp checksum/token ngẫu nhiên đủ entropy; với mật khẩu do người dùng chọn, dùng BCrypt mới phù hợp.

### 9.3. Sinh OTP/token với SecureRandom

`ParentTripLinkService.generateOtp` dùng `SecureRandom.nextInt` để lấy số trong dải có đúng số chữ số cấu hình (OTP API request hiện xác thực 6 chữ số). Invitation services dùng `SecureRandom.nextBytes` để sinh token bytes. Không dùng `Math.random()` hoặc `java.util.Random` cho secret.

### 9.4. Vòng đời và chống brute-force OTP

- Redis lưu hash OTP với TTL cấu hình.
- Redis cooldown key ngăn gửi lại quá sớm.
- Mỗi OTP sai tăng attempt counter với TTL; đạt `maxAttempts` thì xóa OTP và khóa luồng.
- OTP đúng thì xóa OTP/attempt/cooldown liên quan.

Đây là state machine bảo mật dựa Redis. Lưu ý phép so sánh hash OTP hiện là `String.equals`; phần telemetry mới dùng so sánh constant-time rõ ràng.

## 10. Rate limiting fixed-window trên Redis

`RateLimitService.check(key, limit, windowSeconds)` làm như sau:

```text
count = INCR key
if count == 1:
    EXPIRE key windowSeconds
if count > limit:
    reject HTTP 429
else:
    allow
```

Đây là **fixed-window counter**, không phải token bucket hay sliding window. Ưu điểm: đơn giản, atomic increment phía Redis, chi phí thấp. Hạn chế: request có thể dồn ở ranh giới hai window và vượt tốc độ trung bình trong một khoảng ngắn. Ví dụ limit 10/phút: 10 request cuối phút và 10 request đầu phút kế tiếp đều có thể qua.

AI query rate-limit gọi cơ chế này; trong code có nhánh log và skip nếu Redis unavailable. Đây là lựa chọn availability-over-strict-limit cần được cân nhắc khi production.

## 11. Exponential backoff cho LiveKit egress

Khi start recording egress gặp HTTP 429, `LiveKitAdminClient` thử tối đa 4 lần. Nếu response có header `Retry-After` là số giây hợp lệ, hệ thống dùng đúng khoảng đó. Nếu không có/không parse được, delay là:

```text
delay(attempt) = 2000 ms × 2^(attempt - 1)
```

Các delay fallback là 2 s, 4 s, 8 s trước các lần retry còn lại. Chỉ 429 được retry theo nhánh này; lỗi HTTP khác log lỗi và trả placeholder egress ID. Nếu thread bị interrupt, cờ interrupt được khôi phục rồi dừng retry.

Đây là exponential backoff không jitter. Không có jitter, nhiều instance cùng bị 429 có thể retry đồng pha; nếu scale lớn nên bổ sung random jitter/circuit-breaker.

## 12. Phân loại trạng thái tín hiệu GPS theo thời gian

`GpsSignalStatusScheduler` chạy mặc định mỗi 60 giây và xét `lastSeenAt` của từng `GpsDevice`:

```text
if deviceStatus == RETIRED or lastSeenAt == null: UNKNOWN
else if now - lastSeenAt <= 2 minutes:            ONLINE
else if now - lastSeenAt <= 10 minutes:           STALE
else:                                              OFFLINE
```

Đây là rule-based temporal classifier, không phải thuật toán ML. Mục tiêu là thể hiện freshness của luồng telemetry, tách biệt với vòng đời thiết bị (`AVAILABLE`, `MAINTENANCE`, `LOST`, `RETIRED`). `STALE` không có nghĩa vị trí sai; nó nghĩa là dữ liệu mới nhất đã cũ hơn ngưỡng online.

## 13. ETA: route-provider result và fallback stale cache

`TrackingEtaService` không tự chạy Dijkstra/A* hay tự tính routing road network. Nó gọi route provider Map4D để nhận `distanceMeters` và `durationSeconds`, rồi ước tính thời điểm đến. Nếu provider trả degraded/thiếu distance hoặc duration:

- Chỉ khi checkpoint vẫn cùng checkpoint và kết quả thành công gần nhất chưa quá 5 phút, trả lại ETA cũ với `providerStatus = STALE`.
- Nếu không thỏa, trả `providerStatus = UNAVAILABLE` và không bịa distance/duration/arrival.

Do đó thuật toán tìm đường nằm ở Map4D (dịch vụ ngoài), còn phần nội bộ là cache-validity policy nhằm minh bạch độ cũ của ETA.

## 14. Các cơ chế có liên quan nhưng không nên gọi quá mức là "thuật toán"

| Cơ chế | Mô tả chính xác |
|---|---|
| Map4D map/route | SDK/API provider hiển thị bản đồ và routing; repo không chứng minh tự cài thuật toán shortest path. |
| Operation plan state machine | Luật chuyển trạng thái nghiệp vụ (`PLANNING → … → COMPLETED`), không phải thuật toán tối ưu. |
| Consent gate/RBAC | Policy enforcement theo role, scope, trạng thái consent; không phải ML hay crypto algorithm mới. |
| Kafka/outbox | Mẫu kiến trúc giao nhận event, không phải thuật toán xếp hạng. |
| MQTT | Giao thức message transport. HMAC/nonce là lớp bảo vệ payload bổ sung. |
| Face matching threshold | Quy tắc nghiệp vụ áp lên cosine score, không thay thế cơ chế nhận diện nền InsightFace. |

## 15. Kết luận và khuyến nghị kỹ thuật

VentourKids hiện có ba cụm thuật toán/cơ chế nổi bật: (1) vector embedding + cosine similarity cho face/AI retrieval, (2) mật mã và random an toàn cho GPS/PII/OTP, và (3) rule-based resilience/operations gồm rate limit, exponential backoff, TTL/cooldown và phân loại trạng thái GPS.

Các điểm cần giữ đúng khi thuyết trình hoặc viết SRS:

- Không nói hệ thống tự huấn luyện AI hoặc tự làm routing; InsightFace và Map4D là thành phần ngoài.
- Không nói HMAC mã hóa GPS: TLS bảo vệ khi truyền, HMAC xác thực/toàn vẹn payload, AES-GCM mã hóa PII khi lưu.
- Không nói cosine confidence là xác suất tuyệt đối; đó là score để so với ngưỡng vận hành.
- Chưa có bằng chứng migration về ANN index face; benchmark và bổ sung HNSW/IVFFlat trước khi khẳng định hiệu năng ở quy mô lớn.
- Thử nghiệm acceptance phải đo false match/false reject theo ngữ cảnh ảnh thực tế, kiểm tra key/secret rotation, replay test, OTP throttling và hành vi rate limit tại ranh giới window.

## 16. Tệp mã nguồn đối chiếu

- `05-Development/insightface-service/app/main.py`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/facevector/service/FaceVectorService.java`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/aiassistant/util/VectorMath.java`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/aiassistant/store/InMemoryVectorStore.java`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/aiassistant/store/KnowledgeChunkEmbeddingRepository.java`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/service/TelemetrySignatureVerifier.java`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/service/TelemetryIngestService.java`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/service/GpsSignalStatusScheduler.java`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/tracking/service/TrackingEtaService.java`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/roster/service/AesStringConverter.java`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/identity/service/RateLimitService.java`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/parent/service/ParentTripLinkService.java`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/features/livestream/service/LiveKitAdminClient.java`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/common/util/HashUtils.java`
