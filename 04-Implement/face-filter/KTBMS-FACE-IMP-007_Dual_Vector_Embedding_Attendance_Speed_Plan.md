# KTBMS-FACE-IMP-007 — Kế hoạch tách 2 vector embedding (mobile ONNX / server InsightFace) để tăng tốc điểm danh online

| Field | Value |
| --- | --- |
| Document ID | `KTBMS-FACE-IMP-007` |
| Module | Face Vector / Attendance / Media |
| Feature | Lưu song song 2 embedding/học sinh (nguồn mobile ONNX cho điểm danh, nguồn server InsightFace cho gắn thẻ media) |
| Version | `0.3` |
| Status | **Đã triển khai phần lõi (schema + backend matching/enroll + mobile enroll/attendance) + đợt vá lỗi thiết bị thật + tính năng re-enroll giáo viên (2026-08-21) — xem "Đối chiếu code" bên dưới. ⚠️ Có 1 bypass an ninh tạm thời đang BẬT, xem mục 4 của khối 2026-08-21. Còn vài mục § 6 chưa xử lý, xem cuối file.** |
| Date | 2026-08-19 (cập nhật 2026-08-20, 2026-08-21) |
| Based on | `KTBMS-FACE-IMP-002_Mobile_TensorFlow_Face_Attendance_Workflow.md`, `KTBMS-FACE-IMP-003_Face_Attendance_Flow.md`, `KTBMS-FACE-MEDIA-SHARED-CORE.md` |
| Liên quan | `KTBMS-FACE-IMP-004_Image_Search_Elasticsearch.md`, `KTBMS-FACE-IMP-006_Web_FaceOps_Attendance_Scan.md`, `04-Implement/KTBMS-AI-TECHNICAL-DOCUMENTATION.md` |
| Không thay thế | Tài liệu này **không sửa** các EDS trên — là kế hoạch riêng, chỉ merge vào SHARED-CORE sau khi triển khai xong và đối chiếu code |

---

> **✅ Đối chiếu code (2026-08-20):** đã triển khai §3.1-3.4 (schema V102, `FaceVectorService`
> insert/search/countEmbeddings, `enrollWithImage` fix, `enrollMultiAngle`/`updateMultiAngle` nhận
> vector mobile, `FaceVectorController` multipart param mới, mobile `parent_face_enroll_page.dart` +
> `face_attendance_page.dart` bỏ nhánh Android gửi ảnh mặc định). Backend compile + 98 test
> facevector/media/attendance xanh (thêm `FaceVectorServiceDualEmbeddingSourceTest`), `flutter
> analyze` sạch trên `lib/features/face_attendance`. **CHƯA làm**: gộp Kafka event enrollment thành
> 1 lần (§3.5 — vẫn bắn 2 lần, chấp nhận vì ES upsert idempotent), job đối soát vector thiếu 1
> trong 2 nguồn (§3.5), sửa `live_face_capture_panel.dart` (§6.3, cố ý không đụng), re-tune
> threshold bằng dữ liệu thật (§6.4), xác nhận root cause bằng log thật (§6.1 — quan trọng nhất,
> khuyến nghị làm trước khi rollout rộng). Chi tiết: xem §3 (đã đánh dấu từng mục) và cuối file.

> **⚠️ Đối chiếu code (2026-08-21) — đợt vá lỗi thực tế trên thiết bị + tính năng mới, ĐỔI vài giả
> định của bản 2026-08-20:**
> 1. **Camera/detection Android sửa nhiều lỗi thật** (phát hiện qua test trên máy thật, không phải
>    suy đoán): resolution camera đổi `low`→`medium` (log xác nhận `low` = 240x320, quá nhỏ để
>    detect ổn định); bug EXIF orientation bake-2-lần gây méo landmark (thêm
>    `_bakeOrientationOnce`/`skipOrientationBake` trong `mobile_face_embedding_service.dart`); bug
>    render thật khiến khung theo dõi mặt không bao giờ hiện (`Positioned` bên trong `LayoutBuilder`
>    thiếu `Stack` cha trực tiếp — lỗi Flutter framework, không phải camera); bỏ điều kiện
>    `continuousMode` khỏi khung theo dõi (áp dụng cho cả luồng enroll, không riêng điểm danh); bỏ
>    upscale ảnh lên tối thiểu 720px trong `normalizeJpegForUpload` (không còn ý nghĩa vì ảnh không
>    gửi server nữa — xem mục 2). Xem lịch sử log `[FaceTiming]`/`[FaceScan]` trong hội thoại phiên
>    này để có số liệu đo trên máy thật.
> 2. **Fallback ảnh/InsightFace trong `_captureAttendance()` (mobile) BỊ TẮT** (comment-out, không
>    xoá) theo yêu cầu người dùng — **đảo ngược trực tiếp giả định rollout ở §7**: trước đây học
>    sinh cũ (chỉ có vector `SERVER_INSIGHTFACE`) khi điểm danh online sẽ tự fallback sang gửi ảnh
>    và vẫn điểm danh được (chậm hơn); giờ fallback đó không còn chạy — học sinh chưa có vector
>    `MOBILE_ONNX` sẽ **NOT_MATCHED thẳng, không tự cứu được nữa** cho tới khi được re-enroll. Mục 3
>    dưới đây (tính năng re-enroll giáo viên) ra đời chính để bù lại lỗ hổng này.
> 3. **Tính năng mới: giáo viên tự lấy lại khuôn mặt học sinh đã enroll** — endpoint mới
>    `GET /v1/face/tours/{tourId}/students` (trả về TOÀN BỘ học sinh + cờ `alreadyEnrolled`, khác
>    `/students/needs-enroll` cũ chỉ trả học sinh còn thiếu) + `updateMultiAngle` được nối dây vào
>    mobile (trước đó backend đã có endpoint `/enrollments/multi-angle/update` nhưng mobile chưa
>    từng gọi). UI: `guide_dashboard_page.dart` hiện học sinh đã enroll kèm ghi chú, chạm vào để
>    lấy lại → `parent_face_enroll_page.dart` (cờ `isUpdate`) gọi đúng endpoint update thay vì tạo
>    mới.
> 4. **⚠️ BYPASS TẠM THỜI đang BẬT trong `FaceVectorService.java`** — 4 chỗ kiểm tra
>    `trip_field_grants.expires_at > now()` (cổng bảo vệ "giáo viên chỉ thao tác trong tour được
>    giao còn hạn") đã bị vô hiệu hoá bằng `if (true) { return; }`/comment-out theo yêu cầu người
>    dùng để không bị chặn khi test với dữ liệu grant hết hạn — **CẦN BẬT LẠI TRƯỚC KHI LÊN MÔI
>    TRƯỜNG THẬT**, tìm comment `TEMP BYPASS (2026-08-21)` trong file để khôi phục. Đây là lỗ hổng
>    an ninh có chủ đích, tạm thời — không phải phát hiện lỗi, là quyết định đang chờ đảo ngược.
> 5. **Kafka — phát hiện mismatch thật giữa event bắn ra và consumer** (xem §3.5 đã cập nhật):
>    path enroll duy nhất còn được mobile gọi (`enrollMultiAngle`/`updateMultiAngle`) bắn
>    `FACE_MULTI_ANGLE_ENROLLMENT_SAVED`/`_UPDATED`, nhưng `ElasticsearchSyncConsumer` chỉ xử lý
>    `FACE_ENROLLMENT_SAVED` (bắn bởi `enroll()` — **method này không còn nơi nào trong mobile app
>    gọi tới, đã xác nhận bằng grep**) → chỉ mục tìm kiếm Elasticsearch (`faceEnrollmentStatus`)
>    không được đồng bộ qua Kafka cho bất kỳ lượt enroll/re-enroll thật nào đang diễn ra.
> 6. Thêm hạ tầng chẩn đoán mới `face_timing_log.dart` (`FaceTimingLog.mark/flush`) — gom toàn bộ
>    mốc thời gian 1 lượt điểm danh thành 1 khối log duy nhất, tránh bị log native camera chen vào
>    giữa. Chỉ mang tính chẩn đoán, không đổi hành vi nghiệp vụ.

## 1. Bối cảnh & vấn đề gốc

Trong quá trình test thực tế, điểm danh khuôn mặt **online trên Android** thỉnh thoảng "không chạy được" lúc mới mở màn hình — phải đợi hoặc back ra vào lại mới điểm danh bình thường. Điểm danh **offline** không gặp vấn đề này.

Điều tra cho thấy 2 nguyên nhân gốc, xác nhận từ code (chưa xác nhận bằng log thực tế — xem §6.1):

1. **Lệch timeout end-to-end.** Android hiện gửi ẢNH thô lên `/api/v1/face/attendance/captures/image`, backend phải gọi tiếp `insightface-service` (Docker riêng) để tạo embedding trước khi so khớp:
   - Mobile → Backend: timeout cứng **15s** (`connectTimeout`/`receiveTimeout`/`sendTimeout` trong `dio_client.dart`).
   - Backend → InsightFace: `connectTimeout=3s`, `readTimeout=60s` (`HttpInsightFaceClient.java`).
   - InsightFace có thể cold-start (nạp model lần đầu sau khi rảnh) vượt quá 15s nhưng vẫn dưới 60s → mobile timeout trong khi backend vẫn đang xử lý bình thường phía sau, không có gì hỏng.
   - Offline không gọi mạng nên miễn nhiễm.
2. **2 model khác nhau xử lý 2 đầu.** Enrollment hiện chủ yếu do **InsightFace server** (buffalo_l) tạo embedding; khi Android chuyển sang gửi vector tự tạo bằng **ONNX mobile** để tránh gọi InsightFace (né vấn đề #1), vector so khớp (mobile) và vector tham chiếu (server) không cùng nguồn model → có thể giảm độ chính xác (tăng NOT_MATCHED/nhận nhầm). Rủi ro này **đã tồn tại tiềm ẩn** cho mọi học sinh enroll qua nhánh JSON hiện tại (iOS đang dùng), kể cả trước khi làm thay đổi này.

Tài liệu `KTBMS-AI-TECHNICAL-DOCUMENTATION.md` hiện ghi rõ **"Online attendance không được fallback sang ONNX backend"** — thay đổi này về bản chất đi ngược quy định đó, nhưng giải quyết bằng cách **không dùng chung 1 vector cho 2 mục đích** thay vì trộn model tuỳ tiện.

## 2. Đề xuất thay đổi chính

Lưu **2 embedding riêng biệt/học sinh**, đánh dấu nguồn gốc rõ ràng, mỗi vector chỉ dùng cho đúng 1 mục đích:

| Vector | Model tạo | Thời điểm tạo | Dùng để |
| --- | --- | --- | --- |
| `MOBILE_ONNX` | ONNX mobile (`insightface_mobile.onnx`, buffalo_l-mobile-onnx-v1) | Ngay lúc enroll, trên máy, gửi kèm JSON | So khớp khi capture đến từ **path gửi JSON embedding** (mobile app điểm danh online + offline) |
| `SERVER_INSIGHTFACE` | InsightFace server (buffalo_l) | Lúc enroll, backend tự chạy từ ảnh gốc | So khớp khi capture đến từ **path gửi ảnh thô** (gắn thẻ ảnh media/tour qua `TourMediaService`, **và cả web `/face-ops` console** — xem §6.8, console này không có on-device embedding nên luôn gửi ảnh) |

**Nguyên tắc đúng hơn "điểm danh vs media"**: nguyên tắc thật sự là **luôn so cùng-họ-model** (embedding nào tạo ra request thì so với vector cùng nguồn đó), không phải "điểm danh dùng nguồn A, media dùng nguồn B" theo mục đích. Mobile app điểm danh (JSON) → so `MOBILE_ONNX`. Bất kỳ nơi nào gửi ẢNH thô (media matching, **và cả web `/face-ops`**) → so `SERVER_INSIGHTFACE`, vì embedding của ảnh đó luôn do InsightFace tạo bất kể mục đích là điểm danh hay gắn thẻ.

Điểm danh Android (và cả iOS) khi đó **luôn gửi vector, không gửi ảnh** → loại hẳn InsightFace ra khỏi luồng điểm danh mobile chính (giải quyết vấn đề #1), đồng thời không còn trộn model giữa 2 đầu so khớp (giải quyết vấn đề #2) vì mỗi bên so đúng cặp cùng nguồn.

## 3. Phạm vi ảnh hưởng — checklist đầy đủ theo tầng

### 3.1 Database / schema (`ventourkid-api`)

- [x] Thêm cột thật vào `face_embedding`: tối thiểu `embedding_source varchar` (`'MOBILE_ONNX'` / `'SERVER_INSIGHTFACE'`). Có thể tận dụng luôn `model_name`/`model_version` — 2 cột này **đã có tên sẵn trong code** (`FaceEmbeddingSource`, `insertEmbedding()`) nhưng bị `addOptionalEmbeddingColumn()`/`hasColumn()` bọc lại vì DB thật (`public_backup.sql`) chưa từng có cột này — cần migration SQL thêm cột thật + bỏ `hasColumn()` guard tương ứng (đúng tinh thần dọn dẹp đang làm ở việc dời raw SQL về repository, xem plan `swift-nibbling-scone.md` Phase 6).
- [x] Sửa ràng buộc "primary" — `insertEmbedding()` hiện thu hồi **mọi** hàng `is_primary=true` của học sinh khi insert 1 hàng primary mới (`FaceVectorService.java:925-934`), không phân biệt nguồn → phải scope lại theo `embedding_source`, nếu không lưu vector thứ 2 sẽ tự thu hồi vector thứ nhất vừa lưu.
- [x] Cân nhắc unique constraint mới: `(roster_student_id, embedding_source) WHERE is_primary AND status='ACTIVE'`.
- [x] `countEmbeddings()` (`FaceVectorService.java:1086`, dùng cho `FaceStatusResponse.embeddingCount`) đếm theo `is_primary=true` — sau khi cho phép 2 hàng cùng `is_primary=true` (1/nguồn), hàm này sẽ đếm ra 2 thay vì 1 → cần sửa cùng lúc (đếm theo học sinh có ít nhất 1 nguồn, hoặc trả về map theo nguồn), nếu không UI hiển thị "số ảnh đã enroll" sẽ sai.

### 3.2 Backend — `FaceVectorService`

- [x] `enroll()` (JSON) — giữ nguyên, đây chính là nhánh lưu vector `MOBILE_ONNX`.
- [x] `enrollWithImage()` / `enrollMultiAngle()` / `updateMultiAngle()` — hiện các hàm này **luôn override**, không cộng thêm: `enrollWithImage()` dùng `resolvedEmbedding = embedding == null ? upload.embedding() : embedding` (dòng 241) — nếu client gửi kèm embedding, vector server-computed bị **bỏ qua hoàn toàn**, không lưu cả 2. Phải tách rõ: luôn lưu vector InsightFace tính được từ ảnh (`upload.embedding()`) làm `SERVER_INSIGHTFACE`, không override bởi tham số `embedding` truyền vào.
- [x] `searchSimilar()` (dùng chung cho `captureAttendance`, `listOfflineFaceTemplates`, `findBestTourMediaMatch`) — thêm tham số `embeddingSource` vào WHERE, xem chi tiết dưới.
- [x] `captureAttendance()` (JSON, điểm danh online mobile) — lọc `embedding_source='MOBILE_ONNX'`.
- [x] `captureAttendanceImage()` (ảnh thô — dùng bởi mobile fallback **và web `/face-ops` console**, xem §6.8) — lọc `embedding_source='SERVER_INSIGHTFACE'`, **khác** với `captureAttendance()` dù cùng là "điểm danh" — đây là hệ quả của nguyên tắc "so cùng họ model" ở §2, không phải lỗi.
- [x] `listOfflineFaceTemplates()` (tải template offline) — lọc `embedding_source='MOBILE_ONNX'` — **lợi ích phụ**: sửa luôn gap chính xác hiện tại của offline (đang so ONNX với vector có thể là server-origin).
- [x] `findBestTourMediaMatch()` (gắn thẻ ảnh media, gọi từ `TourMediaService`) — lọc `embedding_source='SERVER_INSIGHTFACE'`.
- [x] `validateEmbeddingModel()` (dòng 1515-1524) — đã sẵn sàng chấp nhận cả 2 model version, không cần sửa, chỉ cần đối chiếu lại khi thêm cột `embedding_source` thay vì suy luận qua string match `model_version`.
- [ ] `DEFAULT_MATCH_THRESHOLD=0.72` / `LOW_CONFIDENCE_THRESHOLD=0.50` — **cần re-tune riêng cho không gian embedding ONNX mobile**, xem rủi ro §6.4.
- [ ] Ngưỡng offline (hardcode `0.72` trong `offline_attendance_page.dart`, độc lập với hằng số Java) — nên đưa về 1 nguồn cấu hình chung hoặc ít nhất đồng bộ tài liệu hoá, tránh lệch dần.

### 3.3 Mobile — luồng enroll (`ventourkid-mobile`)

- [x] `parent_face_enroll_page.dart` (enroll đơn, phụ huynh) — hiện gọi `enroll()` (JSON) qua `face_remote_data_source.dart`. Cần bổ sung gọi thêm `enrollWithImage()`/tương đương gửi kèm ảnh gốc để backend tạo vector `SERVER_INSIGHTFACE`.
- [x] Luồng multi-angle (giáo viên đăng ký hàng loạt, `enrollMultiAngle`) — **đã quyết định + code theo hướng (b)** ở §6.5: vector `MOBILE_ONNX` chỉ dùng ảnh góc `center` (KHÔNG viết lại `aggregateEmbeddings()` bằng Dart), multi-angle 5 góc đầy đủ vẫn giữ nguyên cho vector `SERVER_INSIGHTFACE`. `parent_face_enroll_page.dart` tự tạo embedding ONNX từ capture center, gửi kèm `enrollMultiAngle()`; backend (`saveMultiAngleFaceProfile`) lưu thành 1 hàng `MOBILE_MULTI_ANGLE`/`MOBILE_ONNX` riêng, response trả thêm `mobileEmbeddingId`.
- [x] `face_remote_data_source.dart` — cần thêm/khớp lại DTO cho request gộp cả embedding JSON lẫn file ảnh nếu chọn hướng 1 endpoint duy nhất; hoặc giữ 2 lời gọi tuần tự nếu chọn hướng ít đổi API hơn (khuyến nghị ở lượt trao đổi trước — ít đổi contract, tái dùng endpoint có sẵn).

### 3.4 Mobile — luồng điểm danh (`face_attendance_page.dart`, `live_face_capture_panel.dart`)

- [x] Xoá nhánh `if (Platform.isAndroid) { ...captureAttendanceImage... }` ở `_captureAttendance()` — Android đi qua path tạo embedding ONNX + gửi JSON giống iOS hiện tại, chỉ fallback ảnh khi ONNX lỗi cục bộ (không phải khi mạng chậm).
- [x] `normalizeCapture: !Platform.isAndroid` (dòng 948) — rà lại điều kiện, vì giờ Android không còn luôn-luôn-gửi-ảnh.
- [ ] `live_face_capture_panel.dart::_startScanLoop()` — Android hiện dùng `_startFallbackCaptureLoop()` (chụp tĩnh định kỳ 2.2s) thay vì `startImageStream` như iOS — **CỐ Ý CHƯA ĐỘNG TỚI** khi triển khai đợt này, đúng theo khuyến nghị §6.3 (không bắt buộc, cần benchmark trước). Ngoài ra đã thêm 1 an toàn khác ở `_captureAttendance()`: nếu path JSON trả `NOT_MATCHED` (ví dụ học sinh chưa được re-enroll để có vector `MOBILE_ONNX`), tự động fallback thử lại qua `captureAttendanceImage` (ảnh, so với `SERVER_INSIGHTFACE`) trước khi báo lỗi — giảm rủi ro "học sinh cũ tự nhiên không điểm danh được" trong giai đoạn chuyển tiếp dữ liệu.

### 3.5 Kafka / Elasticsearch

- [x] (một phần) `FACE_ENROLLMENT_SAVED`/`FACE_MULTI_ANGLE_ENROLLMENT_SAVED` — **chưa gộp thành 1 lần bắn** như khuyến nghị ban đầu (giữ đơn giản, chấp nhận đánh đổi vì `upsertStudent()` idempotent) — nhưng ĐÃ thêm field `mobileEmbeddingStored` vào payload multi-angle để quan sát được trạng thái 2 vector qua log/consumer tương lai mà không cần đổi cấu trúc lớn.
- [ ] **Rủi ro nghiệp vụ quan trọng**: `publishOutbox()` (tên gọi outbox nhưng thực chất fire-and-forget, không phải transactional outbox thật — forward thẳng `kafkaEventPublisher.publishElasticsearchSyncEvent`, lỗi publish chỉ log rồi nuốt, không rollback DB) → nếu request enroll thứ 2 (ảnh → InsightFace) rớt mạng giữa chừng, học sinh đã được đánh dấu "đã enroll" (từ request 1) nhưng **không bao giờ có vector `SERVER_INSIGHTFACE`**, và **không có event Kafka nào báo lại gap này**. Hậu quả: điểm danh vẫn chạy bình thường, nhưng học sinh không bao giờ được tự động gắn thẻ trong ảnh tour — âm thầm, khó phát hiện. Cần cơ chế đối soát ở tầng DB (job định kỳ hoặc query on-demand: học sinh có 1 nguồn nhưng thiếu nguồn kia), không dựa vào Kafka để phát hiện.
- [ ] `FACE_CHECKED`/`attendance.events` — chưa có consumer nội bộ nào trong code hiện tại (chỉ publish). Rủi ro thấp cho pipeline nội bộ; cần hỏi lại có hệ thống ngoài (dashboard/BI) đang consume topic này không trước khi đổi payload.
- [ ] **2026-08-21, xác nhận bằng code — mismatch thật giữa event enrollment và consumer:** `ElasticsearchSyncConsumer`/`ElasticsearchSyncService.handleSyncEvent()` chỉ có `case` xử lý cho `FACE_ENROLLMENT_SAVED` (gọi `upsertStudent()`, cập nhật `faceEnrollmentStatus` trong index tìm kiếm). Event đó chỉ được bắn bởi `FaceVectorService.enroll()` (nhánh JSON đơn) — **method này hiện không còn được gọi từ bất kỳ đâu trong mobile app** (đã grep `\.enroll\(` trong `ventourkid-mobile/lib`, 0 kết quả). Toàn bộ enroll/re-enroll thật đang chạy qua `enrollMultiAngle`/`updateMultiAngle`, bắn `FACE_MULTI_ANGLE_ENROLLMENT_SAVED`/`_UPDATED` — **2 loại event này rơi vào nhánh `default -> log.debug(...)` của switch, bị bỏ qua hoàn toàn.** Hệ quả: chỉ mục Elasticsearch cho trạng thái enroll khuôn mặt (dùng ở đâu cần tìm/lọc học sinh theo `faceEnrollmentStatus`) không được đồng bộ qua Kafka cho bất kỳ lượt enroll thật nào — chỉ còn được refresh gián tiếp qua `ROSTER_IMPORTED`/`CONSENT_FACE_REVOKED` (nếu có) hoặc không bao giờ. Cần thêm `"FACE_MULTI_ANGLE_ENROLLMENT_SAVED", "FACE_MULTI_ANGLE_ENROLLMENT_UPDATED"` vào cùng nhánh `case` với `FACE_ENROLLMENT_SAVED` trong `ElasticsearchSyncService.java:65`.
- [ ] `MediaFaceProcessingConsumer`/`media.events` (`MEDIA_UPLOADED`) — hoàn toàn không đổi, độc lập với việc mobile gửi gì lúc điểm danh.
- [ ] Không phát hiện Schema Registry (Avro/Protobuf) cho Kafka producer — `DomainEvent` serialize JSON tự do → thêm field mới vào payload an toàn, không cần lo tương thích ngược. **Chưa verify 100%** — xem §6.6.

### 3.6 Pháp lý / retention / consent

- [x] **Đã xác nhận AN TOÀN, không cần sửa**: `FaceRetentionService.purgeStudentFaceData()` xoá bằng `DELETE FROM face_embedding WHERE roster_student_id = ?` — scope theo học sinh, không theo `is_primary`/nguồn, nên tự động xoá **cả 2 vector** khi hết hạn lưu trữ hoặc thu hồi consent. Đã đọc code xác nhận, không phải suy đoán.
- [x] Consent gate (`ConsentGateService`, gọi trong `assertFaceAttendanceAuthorized`) — **đã xác nhận**: 1 scope `AuthorizationScope.FACE_ATTENDANCE` áp dụng chung cho mọi nhánh enroll, không cần đổi gì kỹ thuật; còn 1 câu hỏi pháp lý mở (gap có sẵn, không do thay đổi này gây ra) — xem §6.2.
- [ ] Dữ liệu sinh trắc học tăng gấp đôi/học sinh (theo Luật 91/2025/QH15 Điều 2 — dữ liệu nhạy cảm gồm sinh trắc học) → tăng bề mặt dữ liệu cần bảo vệ & xoá đúng hạn, dù cơ chế xoá đã xác nhận bao trùm cả 2.

### 3.7 Test

- [x] (một phần) `FaceVectorService` — đã thêm `FaceVectorServiceDualEmbeddingSourceTest` (2 test case): xác nhận `enroll()` gắn đúng `embedding_source` theo `modelVersion` khai báo, và UPDATE thu hồi primary chỉ scope đúng nguồn đó. **Chưa test** riêng hành vi lọc nguồn của `searchSimilar`/`captureAttendance`/`listOfflineFaceTemplates`/`findBestTourMediaMatch` (đã sửa code nhưng dựa vào test tích hợp cũ + review code, chưa có test đơn vị riêng cho từng điểm gọi).
- [ ] `TourMediaService` — test `processFaces`/`findBestTourMediaMatch` phải xác nhận chỉ so với `SERVER_INSIGHTFACE`.
- [ ] Mobile: `mobile_face_embedding_service.dart` hiện **chưa có test nào** — nên thêm ít nhất test chọn nhánh theo platform/kết quả ONNX trong `_captureAttendance`.
- [ ] Test tích hợp: enroll xong → điểm danh ngay → xác nhận confidence tính trên đúng vector mobile; enroll xong → upload ảnh media có mặt học sinh → xác nhận match trên đúng vector server.
- [ ] Test lỗi mạng giữa 2 bước enroll (mô phỏng rớt mạng ở bước 2) → xác nhận job đối soát (§3.6) phát hiện được gap.

## 4. Kế hoạch theo giai đoạn (đề xuất, chưa chốt effort/thời gian)

1. **Migration schema** — thêm cột, sửa constraint `is_primary`, viết migration SQL theo `database/sql-reference/V*`.
2. **Backend service** — sửa `insertEmbedding`/`enroll`/`enrollWithImage`/`searchSimilar` + 3 điểm gọi (`captureAttendance`, `listOfflineFaceTemplates`, `findBestTourMediaMatch`), gộp lại Kafka event enrollment.
3. **Mobile enroll** — gọi thêm bước lưu vector server, xử lý multi-angle (quyết định §6.5 trước khi code).
4. **Mobile điểm danh** — bỏ nhánh `Platform.isAndroid` gửi ảnh, dùng chung path JSON như iOS.
5. **Đối soát dữ liệu** — job/query phát hiện học sinh thiếu 1 trong 2 vector (bù cho rủi ro §3.5).
6. **Re-tune threshold** — chạy thử trên roster thật, đo lại `DEFAULT_MATCH_THRESHOLD`/`LOW_CONFIDENCE_THRESHOLD` cho không gian ONNX mobile trước khi bật cho toàn bộ user.
7. **Cập nhật tài liệu** — merge phần đã triển khai vào `KTBMS-FACE-MEDIA-SHARED-CORE.md` (theo đúng convention "Đối chiếu code" các file khác đang dùng), đóng file này lại hoặc đổi Status thành "Implemented".

## 5. Rủi ro đã rõ, đã có hướng xử lý

| # | Rủi ro | Hướng xử lý |
| --- | --- | --- |
| 1 | Vector lưu 2x, tăng bề mặt dữ liệu sinh trắc học | Không tránh được nếu muốn tách nguồn; đã xác nhận cơ chế xoá bao trùm cả 2 (§3.6) |
| 2 | Enroll chậm hơn (chờ cả 2 model) | Chấp nhận được — thao tác 1 lần/học sinh, không lặp lại mỗi chuyến đi như điểm danh |
| 3 | `FACE_ENROLLMENT_SAVED` bắn 2 lần | Gộp thành 1 event sau khi cả 2 bước xong (§3.5) |
| 4 | Thu hồi nhầm vector khi insert vector nguồn khác | Sửa scope của UPDATE thu hồi primary theo `embedding_source` (§3.1) |
| 5 | Retention/erasure không xoá hết 2 vector | Đã xác nhận AN TOÀN, không cần sửa (§3.6) |

## 6. Rủi ro CHƯA rõ — cần điều tra thêm trước khi code

### 6.1 Chưa xác nhận nguyên nhân gốc bằng log thực tế
Toàn bộ phân tích timeout (§1, mục 1) suy ra từ đọc code (giá trị timeout, thứ tự gọi), **chưa đối chiếu với log backend thực tế** quanh thời điểm bug xảy ra. Cần: (a) xem log `HttpInsightFaceClient` có request nào hoàn tất sau khi mobile đã báo timeout (>15s) không; (b) đo thời gian cold-start thật của container InsightFace sau khi idle. Nếu nguyên nhân thực tế khác (ví dụ nghẽn ở tầng camera/CameraX như `live_face_capture_panel.dart` cũng có nhánh lỗi "surface combination" tự nhận là cần đóng-mở lại màn hình), toàn bộ kế hoạch tách vector này **có thể không giải quyết đúng triệu chứng ban đầu** dù vẫn có giá trị kiến trúc riêng.

### 6.2 Phạm vi consent theo từng vector — ĐÃ ĐIỀU TRA, còn 1 câu hỏi pháp lý mở
Đã đọc `assertFaceAttendanceAuthorized()` (`FaceVectorService.java:1152-1205`): cả `enroll()`, `enrollWithImage()`, `enrollMultiAngle()` đều gọi **chung 1 gate** kiểm tra `consentGateService.isAuthorized(operationPlanId, rosterStudentId, AuthorizationScope.FACE_ATTENDANCE)` — chỉ có **1 scope duy nhất** `FACE_ATTENDANCE`, không có scope riêng cho "gắn thẻ ảnh media". Về mặt kỹ thuật, **không cần thêm gì** — tách 2 vector vẫn đi qua đúng 1 gate như hiện tại, không phát sinh lỗ hổng consent mới.

Tuy nhiên việc tách vector theo mục đích sử dụng (điểm danh vs. gắn thẻ ảnh) làm lộ rõ hơn 1 câu hỏi pháp lý **đã tồn tại từ trước, không phải do thay đổi này tạo ra**: consent hiện tại được đặt tên/khoanh vùng là "FACE_ATTENDANCE" nhưng trên thực tế cùng dữ liệu đó đã và đang được dùng cho mục đích thứ 2 (gắn thẻ ảnh trong media/tour) mà không có scope consent riêng biệt. Theo tinh thần Luật 91/2025/QH15 (mỗi mục đích xử lý dữ liệu nhạy cảm nên có căn cứ pháp lý/consent tương ứng), đây là điểm nên hỏi lại người phụ trách pháp lý dự án — không chặn kế hoạch kỹ thuật này, nhưng nên ghi nhận riêng, tách khỏi phạm vi thay đổi hiện tại vì đây là gap có sẵn.

### 6.3 ✅ ĐÃ TRẢ LỜI (2026-08-21) — lý do Android dùng `_startFallbackCaptureLoop` thay vì live stream
Đã thử bật `startImageStream` cho Android thật sự (không còn là suy đoán) và quan sát 2 vấn đề độc lập trên thiết bị thật: (1) rủi ro CameraX "no supported surface combination" khi kết hợp `ImageAnalysis`+`ImageCapture` — đúng như suy đoán ban đầu; (2) **vấn đề mới, quan trọng hơn**: `controller.value.deviceOrientation` không ổn định trên CameraX Android trong thực tế, làm méo vùng nhận diện (lệch tâm, chập chờn mất-bắt). Đã đảo ngược, quay lại `_startFallbackCaptureLoop` **có chủ đích, vĩnh viễn** — không phải "chưa làm", mà "đã làm, không dùng được, đã quay lại". Chi tiết: `KTBMS-FACE-IMP-002` khối "Đối chiếu code (2026-08-21)".

### 6.4 Ngưỡng threshold cần re-tune, chưa có dữ liệu để tune
`DEFAULT_MATCH_THRESHOLD=0.72`/`LOW_CONFIDENCE_THRESHOLD=0.50` gần như chắc chắn được chọn (hoặc kế thừa mặc định) dựa trên phân phối similarity của **InsightFace-vs-InsightFace**. Không có gì đảm bảo cùng ngưỡng đó đúng cho **ONNX mobile-vs-ONNX mobile** (model nhỏ hơn, preprocessing làm tay bằng Dart khác pipeline InsightFace) — cần tập dữ liệu test thật (nhiều học sinh, nhiều điều kiện ánh sáng/góc) để đo lại phân phối confidence trước khi tin tưởng ngưỡng cũ. Nếu không re-tune, rủi ro thực tế là **tăng false NOT_MATCHED hoặc tăng nhận nhầm** — đúng thứ kế hoạch này muốn tránh.

### 6.5 Multi-angle enrollment cho vector mobile — chưa có quyết định
Chưa rõ nên: (a) viết lại `aggregateEmbeddings()` bằng Dart để mobile tự tổng hợp 5 góc thành 1 vector `MOBILE_ONNX`, tốn công và có nguy cơ lệch thuật toán aggregate giữa 2 phía; hay (b) vector `MOBILE_ONNX` chỉ dùng ảnh góc `center`, chấp nhận độ chính xác thấp hơn `SERVER_INSIGHTFACE` (vốn có đủ 5 góc); hay (c) giữ nguyên multi-angle 100% server-side, chỉ áp dụng vector kép cho luồng enroll đơn (`enroll()`/`enrollWithImage()`, phụ huynh) — cần hỏi lại use-case nào ưu tiên trước khi code, vì ảnh hưởng trực tiếp effort mobile.

### 6.6 Chưa verify tuyệt đối việc thiếu Schema Registry cho Kafka
Kết luận "an toàn thêm field JSON" (§3.5) dựa trên không thấy cấu hình `schema-registry-url`/Avro serializer khi đọc `KafkaEventPublisher`/`KafkaTopicConfig`/`DomainEvent`. Chưa rà toàn bộ `application.yml`/`application-*.yml` (theo môi trường prod/staging có thể override) để chắc chắn 100% không có serializer khác đang dùng ở môi trường triển khai thật.

### 6.7 Hiệu năng ONNX trên thiết bị Android tầm thấp — chưa benchmark
`_loadSession()`/`createEmbedding()` chạy trên main isolate, không có `compute()`/isolate riêng. Guide/giáo viên có thể dùng điện thoại phổ thông (không phải thiết bị test cao cấp) — suy luận ONNX trên CPU yếu có thể **chậm hơn** cả việc gọi InsightFace qua mạng tốt, đặc biệt lần đầu (load model từ asset bundle). Cần benchmark trên ít nhất 1 thiết bị Android tầm trung/thấp thật trước khi coi đây là "nhanh hơn" một cách chắc chắn — hiện chỉ có lý luận lý thuyết (loại bỏ round-trip InsightFace), chưa đo thực tế đầu-cuối trên thiết bị yếu.

### 6.8 Ảnh hưởng tới `FaceOpsConsolePage` (web, KTBMS-FACE-IMP-006) — ĐÃ ĐIỀU TRA, có hệ quả thiết kế cần lưu ý
Đã đọc `faceOpsApi.js` + `FaceOpsConsolePage.jsx`: web console dùng **webcam trình duyệt**, tự chụp frame (`captureAttendanceFrame`) rồi luôn gửi qua `scanFaceAttendanceFile` → `POST /v1/face/attendance/captures/image` (multipart). Trình duyệt **không có on-device embedding** (không thấy ONNX.js/TF.js trong bundle) — nghĩa là **web console không có tương đương "MOBILE_ONNX"**, và theo đúng nguyên tắc "so cùng họ model" ở §2, request điểm danh từ web console phải so khớp với `SERVER_INSIGHTFACE` — **cùng pool với media matching**, khác với điểm danh từ mobile app (JSON) dùng `MOBILE_ONNX`.

Hệ quả thiết kế cụ thể (đã cập nhật vào §3.2): **không thể lọc `embedding_source` cố định theo "mục đích gọi API"** (điểm danh luôn MOBILE_ONNX, media luôn SERVER_INSIGHTFACE) như bản nháp đầu tiên của kế hoạch này giả định — phải lọc theo **path nào tạo ra embedding** (`captureAttendance` JSON → MOBILE_ONNX; `captureAttendanceImage` ảnh thô, dùng chung bởi mobile-fallback lẫn web console → SERVER_INSIGHTFACE). Đã sửa lại §3.2 cho khớp. Không còn câu hỏi mở ở mục này, nhưng cần thêm 1 dòng test case: web console điểm danh 1 học sinh chỉ mới enroll qua mobile (có `MOBILE_ONNX`, delay tạo `SERVER_INSIGHTFACE` do lỗi mạng theo rủi ro §3.5) → phải trả lỗi/không tìm thấy rõ ràng, không được âm thầm so nhầm nguồn.

## 7. Trạng thái quyết định

Tài liệu này ban đầu là draft; §3.1-3.4 (schema + backend + mobile core) đã được code trong đợt
2026-08-20 mà **không chờ xác nhận §6.1 (log thật)** — quyết định có chủ ý: code không đổi hành vi
hiện có (chỉ CỘNG THÊM vector mới, path cũ vẫn hoạt động y hệt khi vector mobile chưa tồn tại nhờ
fallback NOT_MATCHED→ảnh ở §3.4), nên rủi ro triển khai sớm thấp dù root cause chưa xác nhận 100%
bằng log. Việc xác nhận log vẫn NÊN làm trước khi coi bug gốc "đã sửa" trong báo cáo với stakeholder.

Còn mở, chưa làm trong đợt này:
- [ ] §6.1 — xác nhận root cause bằng log backend thật (quan trọng nhất, xem ghi chú trên).
- [ ] §3.5 — gộp Kafka event enrollment thành 1 lần; viết job/query đối soát học sinh thiếu 1 trong 2 vector.
- [ ] §6.4 — re-tune `DEFAULT_MATCH_THRESHOLD`/`LOW_CONFIDENCE_THRESHOLD` bằng dữ liệu thật cho không gian ONNX mobile.
- [ ] §6.7 — benchmark hiệu năng ONNX trên thiết bị Android tầm thấp thật.
- [ ] §6.2 — báo câu hỏi pháp lý về scope consent cho người phụ trách pháp lý (không chặn kỹ thuật).
- [ ] §3.7 — bổ sung test còn thiếu: `searchSimilar` lọc đúng nguồn theo từng điểm gọi, test tích hợp enroll→điểm danh, test kịch bản rớt mạng giữa 2 bước enroll.
- [ ] **2026-08-21, ưu tiên cao — bật lại 4 chỗ TEMP BYPASS trong `FaceVectorService.java`** trước khi lên môi trường thật (tìm comment `TEMP BYPASS (2026-08-21)`): `ensureTeacherFaceAssistAccess`, `findTeacherAssignedVehicleIds`, 2 câu query trong `hasAssignedTeacherFaceCaptureScope` (`allowed`, `onVehicle`) — hiện đều bỏ qua điều kiện `trip_field_grants.status`/`expires_at`/`capabilities`.
- [ ] **2026-08-21 — thêm `FACE_MULTI_ANGLE_ENROLLMENT_SAVED`/`_UPDATED` vào `ElasticsearchSyncService.handleSyncEvent()`** (đang chỉ xử lý `FACE_ENROLLMENT_SAVED`, event từ method `enroll()` không còn ai gọi) — nếu không sửa, chỉ mục Elasticsearch `faceEnrollmentStatus` sẽ không đồng bộ cho bất kỳ lượt enroll/re-enroll thật nào.
- [x] ~~Backfill/rollout: học sinh enroll trước đợt này chỉ có vector `SERVER_INSIGHTFACE` — điểm danh mobile (JSON) sẽ NOT_MATCHED cho tới khi tự fallback ảnh (đã có) hoặc được re-enroll qua `enrollMultiAngle` mới để có thêm vector `MOBILE_ONNX`.~~ **CẬP NHẬT 2026-08-21 — giả định này không còn đúng:** fallback ảnh đã bị tắt (xem đầu file). Học sinh chỉ có `SERVER_INSIGHTFACE` giờ **NOT_MATCHED thẳng, không tự cứu được**. Bù lại bằng tính năng re-enroll giáo viên mới (mục 3, đầu file) — nhưng đây là thao tác THỦ CÔNG (giáo viên phải chủ động lấy lại từng em), không tự động như fallback cũ. Cần kế hoạch backfill chủ động (ví dụ: trước mỗi chuyến đi, giáo viên rà danh sách "chưa lấy lại khuôn mặt" và xử lý hết trước ngày đi) thay vì để phát hiện lúc điểm danh thật mới biết.

### Đối chiếu code (2026-08-20) — kết quả build/test

**Backend** (`ventourkid-api`): `./mvnw -o compile` + `test-compile` sạch. Test có chủ đích
(facevector/media/attendance, 98 test bao gồm `FaceVectorServiceDualEmbeddingSourceTest` mới) —
100% xanh. Chạy `./mvnw -o test` toàn repo: **978 test, 12 lỗi (3 failures + 9 errors) — toàn bộ
đều ở domain `roster` (thiếu cột `parentEmail` trong template test) và `identity/auth`
(login/device-id validation), không liên quan gì tới các file đã sửa trong kế hoạch này** (đã xác
nhận bằng `git status` — không file roster/identity nào bị đụng tới). Đây là lỗi có sẵn từ trước,
không phải regression của thay đổi này.

**Mobile** (`ventourkid-mobile`): `flutter analyze lib/features/face_attendance` — sạch, không lỗi.
`flutter test test/features/attendance` — xanh.

**File đã sửa/thêm:**
- `database/sql-reference/V102__face_embedding_dual_vector_source.sql` (mới)
- `features/facevector/service/FaceVectorService.java`
- `features/facevector/controller/FaceVectorController.java`
- `features/facevector/dto/MultiAngleFaceEnrollmentResponse.java`
- `src/test/.../FaceVectorServiceDualEmbeddingSourceTest.java` (mới)
- `lib/features/face_attendance/data/datasources/face_remote_data_source.dart`
- `lib/features/face_attendance/presentation/views/parent_face_enroll_page.dart`
- `lib/features/face_attendance/presentation/views/face_attendance_page.dart`

### Đối chiếu code (2026-08-21) — kết quả build/test

**Backend** (`ventourkid-api`): `./mvnw -o compile` + `test-compile` sạch. Chạy `./mvnw -o test`
toàn repo sau khi sửa hết: **964 test, 0 lỗi** (đợt này còn dọn luôn 12 lỗi tồn đọng từ trước —
14 file test tham chiếu class GPS hardware đã bị xoá ở 1 commit pull về không liên quan tới face
attendance, cộng 1 regression thật trong `RosterImportService` mất logic kiểm tra số lượng
học sinh/giáo viên/phụ huynh vượt hợp đồng — không thuộc phạm vi tài liệu này, ghi chú ở đây chỉ để
biết vì sao con số test tổng thay đổi nhiều so với lần trước).

**Mobile** (`ventourkid-mobile`): `flutter analyze` toàn repo — sạch (0 error, các info/warning còn
lại có sẵn từ trước, không liên quan face_attendance).

**File đã sửa/thêm thêm trong đợt này:**
- `lib/features/face_attendance/presentation/widgets/live_face_capture_panel.dart` (resolution, `_LiveFaceBox` render fix, bỏ gate `continuousMode`, `FaceTimingLog`)
- `lib/features/face_attendance/data/services/mobile_face_embedding_service.dart` (`_bakeOrientationOnce`, `skipOrientationBake`, bỏ upscale 720px, `warmUp()`)
- `lib/features/face_attendance/data/services/face_timing_log.dart` (mới — chẩn đoán thời gian, không đổi hành vi nghiệp vụ)
- `lib/features/face_attendance/presentation/views/face_attendance_page.dart` (tắt fallback ảnh, `warmUp()`, `FaceTimingLog`)
- `lib/features/face_attendance/data/datasources/face_remote_data_source.dart` (`updateMultiAngle`, `listStudentsForFaceEnroll`)
- `lib/features/face_attendance/presentation/views/parent_face_enroll_page.dart` (cờ `isUpdate`)
- `lib/features/guide/presentation/views/guide_dashboard_page.dart` (danh sách học sinh đầy đủ + ghi chú đã enroll, sửa lỗi hiện sai thông báo lỗi phân quyền)
- `lib/app/router.dart` (truyền `isUpdate` qua route `/face-enroll`)
- `features/facevector/dto/FaceEnrollStatusStudentResponse.java` (mới)
- `features/facevector/service/FaceVectorService.java` (`listStudentsForFaceEnroll` mới + 4 chỗ TEMP BYPASS grant-expiry)
- `features/facevector/controller/FaceVectorController.java` (endpoint `GET /tours/{tourId}/students` mới)
