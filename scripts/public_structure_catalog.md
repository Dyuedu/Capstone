# Danh mục bảng schema `public`

Nguồn: `scripts/public_structure_only.sql`.
Schema có 53 bảng. Sequence `tour_guide_code_seq` chỉ phát mã hướng dẫn viên, không phải bảng.
Quan hệ một-một được kết luận khi khóa ngoại đồng thời là khóa chính hoặc có ràng buộc `UNIQUE` trên đúng cột đó.
Cột kết thúc bằng `_id` nhưng không có `FOREIGN KEY` trong dump được ghi là tham chiếu logic.

## Bảng, nhiệm vụ và thuộc tính

### `account_roles`

Bảng nối nhiều-nhiều giữa tài khoản và vai trò hệ thống. Một tài khoản có thể giữ nhiều vai trò.

Khóa chính: `account_id`, `role_id`.

| Thuộc tính    | Kiểu                        | Bắt buộc | Nhiệm vụ                             |
| --------------- | ---------------------------- | ---------- | -------------------------------------- |
| `account_id`  | `uuid`                     | Có        | Tài khoản được gán vai trò.     |
| `role_id`     | `uuid`                     | Có        | Vai trò được gán cho tài khoản. |
| `assigned_at` | `timestamp with time zone` | Có        | Thời điểm gán vai trò.            |

### `accounts`

Tài khoản đăng nhập: định danh, mật khẩu hoặc nhà cung cấp ngoài, trạng thái và việc kích hoạt qua lời mời.

Khóa chính: `id`.

| Thuộc tính                | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                                                                                               |
| --------------------------- | ---------------------------- | ---------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `id`                      | `uuid`                     | Có        | Khóa chính.                                                                                                                                            |
| `phone_number`            | `character varying(20)`    | Không     | Số điện thoại đăng nhập. Duy nhất khi có giá trị. Tài khoản phải có điện thoại hoặc email.                                            |
| `password_hash`           | `character varying(255)`   | Không     | Mật khẩu đã băm. Để trống nếu đăng nhập bằng nhà cung cấp ngoài.                                                                         |
| `full_name`               | `character varying(255)`   | Không     | Họ tên hiển thị của chủ tài khoản.                                                                                                               |
| `status`                  | `character varying(64)`    | Có        | Trạng thái tài khoản, mặc định đang hoạt động.                                                                                                |
| `created_at`              | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                                                                                              |
| `updated_at`              | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                                                                                      |
| `username`                | `character varying(50)`    | Không     | Tên đăng nhập, duy nhất.                                                                                                                            |
| `email`                   | `character varying(254)`   | Không     | Email đăng nhập. Duy nhất không phân biệt hoa thường khi có giá trị.                                                                         |
| `terms_accepted_at`       | `timestamp with time zone` | Không     | Thời điểm chấp nhận điều khoản sử dụng.                                                                                                        |
| `terms_version`           | `character varying(40)`    | Không     | Phiên bản điều khoản đã chấp nhận.                                                                                                              |
| `auth_provider`           | `character varying(32)`    | Có        | Cách đăng nhập: tài khoản nội bộ, Google hoặc Facebook.                                                                                         |
| `must_change_password`    | `boolean`                  | Có        | Đúng khi tài khoản phụ huynh hoặc giáo viên được cấp sẵn và phải kích hoạt qua liên kết mời trước khi đăng nhập bình thường. |
| `invitation_activated_at` | `timestamp with time zone` | Không     | Thời điểm tài khoản được kích hoạt lần đầu qua luồng đặt mật khẩu từ lời mời.                                                       |

### `activity_templates`

Hoạt động mẫu trong catalog điểm đến, dùng để dựng lịch trình gói tour và checkpoint.

Khóa chính: `id`.

| Thuộc tính                | Kiểu                           | Bắt buộc | Nhiệm vụ                                                 |
| --------------------------- | ------------------------------- | ---------- | ---------------------------------------------------------- |
| `id`                      | `uuid`                        | Có        | Khóa chính.                                              |
| `created_at`              | `timestamp(6) with time zone` | Có        | Thời điểm tạo bản ghi.                                |
| `detail`                  | `text`                        | Không     | Mô tả chi tiết hoạt động.                            |
| `name`                    | `character varying(200)`      | Có        | Tên hoạt động.                                         |
| `status`                  | `character varying(20)`       | Có        | Đang dùng hoặc ngừng dùng.                            |
| `updated_at`              | `timestamp(6) with time zone` | Có        | Thời điểm cập nhật gần nhất.                        |
| `destination_id`          | `uuid`                        | Có        | Điểm đến mà hoạt động thuộc về.                  |
| `kind`                    | `character varying(20)`       | Có        | Loại hoạt động, mặc định là hoạt động thường. |
| `name_i18n`               | `jsonb`                       | Không     | Tên hoạt động theo từng ngôn ngữ.                   |
| `description_i18n`        | `jsonb`                       | Không     | Mô tả theo từng ngôn ngữ.                             |
| `learning_objective_i18n` | `jsonb`                       | Không     | Mục tiêu học tập theo từng ngôn ngữ.                |

### `ai_conversation`

Phiên hội thoại với trợ lý AI, gắn với một tài khoản khi người dùng đã đăng nhập.

Khóa chính: `id`.

| Thuộc tính   | Kiểu                           | Bắt buộc | Nhiệm vụ                                                           |
| -------------- | ------------------------------- | ---------- | -------------------------------------------------------------------- |
| `id`         | `uuid`                        | Có        | Khóa chính.                                                        |
| `account_id` | `uuid`                        | Không     | Tài khoản chủ phiên. Để trống với phiên chưa đăng nhập. |
| `created_at` | `timestamp(6) with time zone` | Có        | Thời điểm tạo bản ghi.                                          |
| `session_id` | `character varying(64)`       | Có        | Mã phiên hội thoại phía máy khách. Duy nhất.                 |
| `status`     | `character varying(16)`       | Có        | Trạng thái phiên hội thoại.                                     |
| `updated_at` | `timestamp(6) with time zone` | Có        | Thời điểm cập nhật gần nhất.                                  |

### `ai_knowledge_chunk`

Đoạn tri thức RAG: câu hỏi, câu trả lời, embedding và tài liệu nguồn.

Khóa chính: `id`.

| Thuộc tính               | Kiểu                           | Bắt buộc | Nhiệm vụ                                                              |
| -------------------------- | ------------------------------- | ---------- | ----------------------------------------------------------------------- |
| `id`                     | `uuid`                        | Có        | Khóa chính.                                                           |
| `answer`                 | `text`                        | Có        | Câu trả lời dùng để truy hồi.                                    |
| `audience`               | `text`                        | Có        | Nhóm người đọc mà đoạn tri thức này dành cho.                |
| `chunk_key`              | `character varying(64)`       | Có        | Khóa nghiệp vụ của đoạn tri thức. Duy nhất.                     |
| `created_at`             | `timestamp(6) with time zone` | Có        | Thời điểm tạo bản ghi.                                             |
| `enabled`                | `boolean`                     | Có        | Đoạn này có được đưa vào truy hồi hay không.                |
| `placeholder`            | `boolean`                     | Có        | Đánh dấu đoạn giữ chỗ, chưa phải tri thức thật.              |
| `question`               | `text`                        | Có        | Câu hỏi hoặc cụm truy vấn tương ứng.                            |
| `section`                | `character varying(120)`      | Có        | Mục trong tài liệu nguồn.                                           |
| `sort_order`             | `integer`                     | Có        | Thứ tự hiển thị trong cùng mục.                                   |
| `source_ref`             | `character varying(64)`       | Không     | Mã tham chiếu nguồn, nếu có.                                       |
| `source_type`            | `character varying(32)`       | Có        | Loại nguồn tri thức.                                                 |
| `updated_at`             | `timestamp(6) with time zone` | Có        | Thời điểm cập nhật gần nhất.                                     |
| `updated_by`             | `uuid`                        | Không     | Tài khoản sửa đoạn tri thức gần nhất. Không có khóa ngoại.  |
| `embedding`              | `extensions.vector(1536)`     | Không     | Vector nhúng 1536 chiều để tìm đoạn gần nghĩa.                 |
| `embedding_model`        | `character varying(64)`       | Không     | Tên mô hình tạo vector.                                             |
| `embedding_content_hash` | `character varying(64)`       | Không     | Hash nội dung đã nhúng, để biết khi nào cần tính lại vector. |
| `document_metadata_id`   | `uuid`                        | Không     | File nguồn của đoạn tri thức.                                      |

### `ai_message`

Từng lượt tin trong một hội thoại AI (người dùng hoặc trợ lý).

Khóa chính: `id`.

| Thuộc tính        | Kiểu                           | Bắt buộc | Nhiệm vụ                                                          |
| ------------------- | ------------------------------- | ---------- | ------------------------------------------------------------------- |
| `id`              | `uuid`                        | Có        | Khóa chính.                                                       |
| `content`         | `text`                        | Có        | Nội dung một lượt tin.                                          |
| `conversation_id` | `uuid`                        | Có        | Hội thoại chứa lượt tin này.                                  |
| `created_at`      | `timestamp(6) with time zone` | Có        | Thời điểm tạo bản ghi.                                         |
| `grounded`        | `boolean`                     | Không     | Câu trả lời có bám đoạn tri thức đã truy hồi hay không. |
| `response_type`   | `character varying(32)`       | Không     | Kiểu câu trả lời của trợ lý.                                 |
| `role`            | `character varying(16)`       | Có        | Vai trong hội thoại: người dùng hoặc trợ lý.                |

### `attendance_records`

Kết quả điểm danh của một học sinh trong một phiên, gồm phương thức nhận diện và ghi đè thủ công.

Khóa chính: `id`.

| Thuộc tính            | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                                                                        |
| ----------------------- | ---------------------------- | ---------- | --------------------------------------------------------------------------------------------------------------------------------- |
| `id`                  | `uuid`                     | Có        | Khóa chính.                                                                                                                     |
| `session_id`          | `uuid`                     | Có        | Phiên điểm danh chứa kết quả này.                                                                                          |
| `student_id`          | `uuid`                     | Có        | Học sinh được điểm danh. Không có khóa ngoại trong dump này.                                                           |
| `final_status`        | `character varying(30)`    | Có        | Kết quả cuối: chờ, có mặt, vắng hoặc muộn.                                                                               |
| `method`              | `character varying(40)`    | Có        | Cách ghi nhận: nhận diện khuôn mặt, độ tin cậy thấp, không khớp, thủ công, ghi đè hoặc đồng bộ ngoại tuyến. |
| `confidence`          | `numeric(8,6)`             | Không     | Độ tin cậy của lần nhận diện khuôn mặt.                                                                                  |
| `source_match_log_id` | `uuid`                     | Không     | Bản ghi khớp khuôn mặt nguồn. Không có khóa ngoại.                                                                       |
| `override_reason`     | `text`                     | Không     | Lý do ghi đè kết quả tự động.                                                                                             |
| `overridden_by`       | `uuid`                     | Không     | Tài khoản đã ghi đè kết quả.                                                                                              |
| `overridden_at`       | `timestamp with time zone` | Không     | Thời điểm ghi đè.                                                                                                            |
| `recorded_at`         | `timestamp with time zone` | Không     | Thời điểm ghi nhận điểm danh.                                                                                               |
| `created_at`          | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                                                                       |
| `updated_at`          | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                                                               |
| `checkpoint_id`       | `uuid`                     | Không     | Checkpoint của lần điểm danh.                                                                                                 |

### `attendance_sessions`

Phiên điểm danh đang chạy hoặc đã đóng, gắn checkpoint, xe và hạng mục kế hoạch.

Khóa chính: `id`.

| Thuộc tính                | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                                        |
| --------------------------- | ---------------------------- | ---------- | ------------------------------------------------------------------------------------------------- |
| `id`                      | `uuid`                     | Có        | Khóa chính.                                                                                     |
| `tour_id`                 | `uuid`                     | Có        | Chuyến hoặc booking mà phiên điểm danh thuộc về. Không có khóa ngoại trong dump này. |
| `school_id`               | `uuid`                     | Không     | Trường của phiên điểm danh.                                                                 |
| `session_type`            | `character varying(30)`    | Có        | Kiểu phiên: khuôn mặt, thủ công hoặc kết hợp.                                            |
| `status`                  | `character varying(30)`    | Có        | Phiên đang mở, đã đóng hoặc đã hủy.                                                    |
| `started_by`              | `uuid`                     | Có        | Tài khoản mở phiên.                                                                           |
| `closed_by`               | `uuid`                     | Không     | Tài khoản đóng phiên.                                                                        |
| `started_at`              | `timestamp with time zone` | Có        | Mốc thời gian của sự kiện tương ứng.                                                      |
| `closed_at`               | `timestamp with time zone` | Không     | Mốc thời gian của sự kiện tương ứng.                                                      |
| `summary`                 | `jsonb`                    | Không     | Tóm tắt số liệu khi đóng phiên.                                                            |
| `created_at`              | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                                       |
| `updated_at`              | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                               |
| `operation_checkpoint_id` | `uuid`                     | Không     | Checkpoint diễn ra phiên điểm danh.                                                           |
| `operation_vehicle_id`    | `uuid`                     | Không     | Xe của phiên điểm danh.                                                                       |
| `operation_plan_item_id`  | `uuid`                     | Không     | Hạng mục điểm danh trên kế hoạch cho phép mở phiên.                                     |
| `session_name`            | `character varying(120)`   | Không     | Tên hiển thị do người vận hành đặt cho phiên điểm danh tại checkpoint.               |

### `audit_logs`

Nhật ký kiểm toán các thao tác nghiệp vụ: ai làm, trên đối tượng nào, đổi trạng thái nào.

Khóa chính: `id`.

| Thuộc tính         | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                                                |
| -------------------- | ---------------------------- | ---------- | --------------------------------------------------------------------------------------------------------- |
| `id`               | `uuid`                     | Có        | Khóa chính.                                                                                             |
| `domain`           | `character varying(40)`    | Có        | Phân hệ phát sinh sự kiện.                                                                           |
| `action`           | `character varying(80)`    | Có        | Hành động được ghi.                                                                                 |
| `actor_account_id` | `uuid`                     | Không     | Tài khoản thực hiện thao tác.                                                                        |
| `target_id`        | `uuid`                     | Không     | Định danh đối tượng bị tác động. Không có khóa ngoại vì đối tượng thuộc nhiều bảng. |
| `target_type`      | `character varying(40)`    | Không     | Loại đối tượng bị tác động.                                                                      |
| `from_status`      | `character varying(40)`    | Không     | Trạng thái trước khi đổi.                                                                           |
| `to_status`        | `character varying(40)`    | Không     | Trạng thái sau khi đổi.                                                                               |
| `reason`           | `text`                     | Không     | Lý do thao tác.                                                                                         |
| `payload`          | `jsonb`                    | Không     | Dữ liệu bổ sung của sự kiện.                                                                        |
| `created_at`       | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                                               |

### `authorization_records`

Biên bản ủy quyền theo học sinh, chuyến và phạm vi (khuôn mặt, GPS, media, livestream). Chỉ thêm mới, không sửa đè.

Ghi chú trong database: BR-23/24/29 school-managed paper authorization per student×tour×scope; immutable append-only

Khóa chính: `id`.

| Thuộc tính             | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                                                                                                                   |
| ------------------------ | ---------------------------- | ---------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `id`                   | `uuid`                     | Có        | Khóa chính.                                                                                                                                                                |
| `operation_plan_id`    | `uuid`                     | Có        | Kế hoạch mà biên bản ủy quyền thuộc về.                                                                                                                             |
| `roster_student_id`    | `uuid`                     | Có        | Học sinh được ủy quyền.                                                                                                                                                |
| `scope`                | `character varying(40)`    | Có        | Phạm vi ủy quyền: điểm danh khuôn mặt, GPS, xem media hoặc livestream.                                                                                               |
| `authorized`           | `boolean`                  | Có        | Phụ huynh hoặc nhà trường có đồng ý phạm vi này hay không.                                                                                                       |
| `confirmation_channel` | `character varying(32)`    | Có        | Kênh xác nhận: nhà trường trên web, ủy quyền qua điện thoại, phụ huynh trực tuyến, hoặc hết hạn gói đồng ý thì tự từ chối điểm danh khuôn mặt. |
| `confirmation_note`    | `text`                     | Không     | Ghi chú khi xác nhận.                                                                                                                                                     |
| `reason`               | `text`                     | Không     | Lý do đồng ý hoặc từ chối.                                                                                                                                            |
| `evidence_document_id` | `uuid`                     | Không     | File bằng chứng. Không có khóa ngoại tới document_metadata.                                                                                                           |
| `confirmed_by`         | `uuid`                     | Không     | Tài khoản xác nhận. Không có khóa ngoại.                                                                                                                             |
| `confirmed_at`         | `timestamp with time zone` | Có        | Mốc thời gian của sự kiện tương ứng.                                                                                                                                 |
| `superseded_at`        | `timestamp with time zone` | Không     | Thời điểm biên bản này bị thay bằng biên bản mới hơn cùng kế hoạch, học sinh và phạm vi.                                                                   |
| `created_at`           | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                                                                                                                  |
| `consent_proof`        | `jsonb`                    | Có        | Bằng chứng không sửa: gửi thông báo, OTP, phiên bản và ảnh chụp nội dung phụ huynh đã xác nhận.                                                            |

### `blog_posts`

Bài viết tin tức, thông báo, chính sách hoặc câu chuyện tour trên trang công khai.

Khóa chính: `id`.

| Thuộc tính        | Kiểu                           | Bắt buộc | Nhiệm vụ                                                                     |
| ------------------- | ------------------------------- | ---------- | ------------------------------------------------------------------------------ |
| `id`              | `uuid`                        | Có        | Khóa chính.                                                                  |
| `author_id`       | `uuid`                        | Có        | Tài khoản tác giả.                                                         |
| `author_name`     | `character varying(120)`      | Có        | Tên tác giả lưu kèm bài, để hiển thị kể cả khi hồ sơ đổi.      |
| `category`        | `character varying(30)`       | Có        | Nhóm bài: tin, thông báo, cập nhật chính sách hoặc câu chuyện tour. |
| `content`         | `text`                        | Có        | Nội dung bài viết.                                                          |
| `cover_image_url` | `character varying(1000)`     | Không     | Ảnh bìa.                                                                     |
| `created_at`      | `timestamp(6) with time zone` | Có        | Thời điểm tạo bản ghi.                                                    |
| `excerpt`         | `character varying(500)`      | Có        | Đoạn trích ngắn.                                                           |
| `published_at`    | `timestamp(6) with time zone` | Không     | Thời điểm xuất bản.                                                       |
| `slug`            | `character varying(180)`      | Có        | Đường dẫn thân thiện, duy nhất.                                         |
| `status`          | `character varying(20)`       | Có        | Nháp, đã xuất bản hoặc lưu trữ.                                        |
| `title`           | `character varying(200)`      | Có        | Tiêu đề.                                                                    |
| `updated_at`      | `timestamp(6) with time zone` | Có        | Thời điểm cập nhật gần nhất.                                            |
| `media`           | `jsonb`                       | Có        | Danh sách media đính kèm.                                                  |
| `interactions`    | `jsonb`                       | Có        | Lượt tương tác lưu kèm bài.                                            |
| `title_i18n`      | `jsonb`                       | Không     | Tiêu đề theo từng ngôn ngữ.                                              |
| `excerpt_i18n`    | `jsonb`                       | Không     | Đoạn trích theo từng ngôn ngữ.                                           |
| `content_i18n`    | `jsonb`                       | Không     | Nội dung theo từng ngôn ngữ.                                               |

### `booking_roster_accompanying`

Người lớn đi cùng chuyến (giáo viên, phụ huynh, hướng dẫn viên, nhân viên y tế) khai trong roster. Thông tin cá nhân được mã hóa.

Ghi chú trong database: Người lớn đi chuyến (GV trường cử, PH đi cùng, HDV/y tế khai trong roster). PII mã hoá; gán xe qua operation_vehicle_id. Import qua roster_import_batches.

Khóa chính: `id`.

| Thuộc tính                   | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                                                                |
| ------------------------------ | ---------------------------- | ---------- | ------------------------------------------------------------------------------------------------------------------------- |
| `id`                         | `uuid`                     | Có        | Khóa chính.                                                                                                             |
| `school_id`                  | `uuid`                     | Có        | Trường của người đi cùng.                                                                                          |
| `import_batch_id`            | `uuid`                     | Không     | Lô nhập đã tạo dòng này.                                                                                           |
| `operation_plan_id`          | `uuid`                     | Có        | Kế hoạch của người đi cùng.                                                                                        |
| `row_number`                 | `integer`                  | Không     | Số dòng trong file nhập.                                                                                               |
| `participant_role`           | `character varying(30)`    | Có        | Vai người lớn: giáo viên, giáo viên chủ nhiệm, phụ huynh đi cùng, hướng dẫn viên hoặc nhân viên y tế. |
| `full_name_encrypted`        | `character varying(512)`   | Có        | Họ tên đã mã hóa.                                                                                                   |
| `full_name_masked`           | `character varying(160)`   | Không     | Họ tên đã che bớt để hiển thị.                                                                                   |
| `phone_encrypted`            | `character varying(255)`   | Không     | Số điện thoại đã mã hóa.                                                                                          |
| `phone_masked`               | `character varying(20)`    | Không     | Số điện thoại đã che bớt để hiển thị.                                                                          |
| `phone_hash`                 | `character varying(128)`   | Không     | Hash điện thoại để tìm kiếm mà không lộ số gốc.                                                               |
| `accompanying_identity_hash` | `character varying(128)`   | Có        | Hash định danh người đi cùng, duy nhất trong các dòng đang hiệu lực của một kế hoạch.                     |
| `assigned_class_name`        | `character varying(80)`    | Không     | Lớp được phân công, nếu là giáo viên.                                                                           |
| `operation_vehicle_id`       | `uuid`                     | Không     | Xe được gán.                                                                                                          |
| `roster_status`              | `character varying(32)`    | Có        | Đang đi, đã rút, đã ẩn danh hoặc đã xóa.                                                                      |
| `account_provision_status`   | `character varying(30)`    | Có        | Tình trạng cấp tài khoản: chờ, đã cấp, gắn tài khoản có sẵn, lỗi hoặc không cần.                        |
| `retention_expires_at`       | `timestamp with time zone` | Có        | Hạn xóa hoặc ẩn danh dữ liệu cá nhân.                                                                             |
| `anonymized_at`              | `timestamp with time zone` | Không     | Thời điểm đã ẩn danh.                                                                                               |
| `account_id`                 | `uuid`                     | Không     | Tài khoản đăng nhập đã cấp cho người này.                                                                      |
| `user_profile_id`            | `uuid`                     | Không     | Hồ sơ nghiệp vụ đã liên kết.                                                                                      |
| `created_at`                 | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                                                               |
| `updated_at`                 | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                                                       |
| `email_encrypted`            | `character varying(512)`   | Không     | Email đã mã hóa.                                                                                                      |

### `booking_roster_students`

Học sinh trong roster của một kế hoạch vận hành. Thông tin cá nhân và phụ huynh được mã hóa.

Khóa chính: `id`.

| Thuộc tính                           | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                                           |
| -------------------------------------- | ---------------------------- | ---------- | ---------------------------------------------------------------------------------------------------- |
| `id`                                 | `uuid`                     | Có        | Khóa chính.                                                                                        |
| `school_id`                          | `uuid`                     | Có        | Trường của học sinh.                                                                             |
| `import_batch_id`                    | `uuid`                     | Có        | Lô nhập đã tạo dòng học sinh.                                                                 |
| `row_number`                         | `integer`                  | Có        | Số dòng trong file nhập.                                                                          |
| `full_name_encrypted`                | `character varying(512)`   | Có        | Họ tên đã mã hóa.                                                                              |
| `full_name_masked`                   | `character varying(160)`   | Không     | Họ tên đã che bớt để hiển thị.                                                              |
| `date_of_birth_encrypted`            | `character varying(255)`   | Không     | Ngày sinh đã mã hóa.                                                                            |
| `gender`                             | `character varying(20)`    | Không     | Giới tính học sinh.                                                                               |
| `student_code_hash`                  | `character varying(128)`   | Không     | Hash mã học sinh để đối soát, không lưu mã gốc.                                           |
| `roster_identity_hash`               | `character varying(128)`   | Có        | Hash định danh học sinh trong roster. Duy nhất với dòng đang hiệu lực của một kế hoạch. |
| `class_name`                         | `character varying(80)`    | Có        | Tên lớp gốc.                                                                                      |
| `normalized_class_name`              | `character varying(80)`    | Có        | Tên lớp đã chuẩn hóa để so khớp.                                                            |
| `parent_name_encrypted`              | `character varying(512)`   | Không     | Tên phụ huynh đã mã hóa.                                                                       |
| `parent_phone_encrypted`             | `character varying(255)`   | Không     | Điện thoại phụ huynh đã mã hóa.                                                              |
| `parent_phone_masked`                | `character varying(32)`    | Không     | Điện thoại phụ huynh đã che bớt để hiển thị.                                              |
| `notes_encrypted`                    | `character varying(1000)`  | Không     | Ghi chú đã mã hóa.                                                                              |
| `roster_status`                      | `character varying(32)`    | Có        | Đang hiệu lực, đã ẩn danh hoặc đã xóa.                                                     |
| `retention_expires_at`               | `timestamp with time zone` | Có        | Hạn lưu dữ liệu cá nhân.                                                                       |
| `anonymized_at`                      | `timestamp with time zone` | Không     | Thời điểm đã ẩn danh.                                                                          |
| `created_at`                         | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                                          |
| `updated_at`                         | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                                  |
| `student_id`                         | `uuid`                     | Không     | Định danh học sinh tương thích với dữ liệu cũ. Không có khóa ngoại.                    |
| `class_id`                           | `uuid`                     | Không     | Định danh lớp tương thích với dữ liệu cũ. Không có khóa ngoại.                         |
| `profile_image_url`                  | `text`                     | Không     | Đường dẫn ảnh chân dung.                                                                       |
| `profile_image_document_metadata_id` | `uuid`                     | Không     | File ảnh chân dung.                                                                                |
| `profile_image_uploaded_at`          | `timestamp with time zone` | Không     | Thời điểm tải ảnh chân dung.                                                                   |
| `parent_phone_hash`                  | `character varying(128)`   | Không     | Hash điện thoại phụ huynh để tìm kiếm.                                                       |
| `identity_number_hash`               | `character varying(128)`   | Không     | Hash số định danh, không lưu số gốc.                                                          |
| `fallback_key_hash`                  | `character varying(128)`   | Không     | Hash khóa dự phòng khi không có mã học sinh.                                                  |
| `operation_plan_id`                  | `uuid`                     | Có        | Kế hoạch chứa học sinh.                                                                          |
| `face_samples`                       | `jsonb`                    | Có        | Mẫu ảnh khuôn mặt đã thu.                                                                      |
| `parent_email_encrypted`             | `character varying(512)`   | Không     | Email phụ huynh đã mã hóa.                                                                      |
| `parent_email_hash`                  | `character varying(128)`   | Không     | Hash email phụ huynh để tìm kiếm.                                                               |

### `booking_transfer_histories`

Lịch sử mỗi lần chuyển người phụ trách sales của một booking.

Ghi chú trong database: Audit trail for every booking assignment change (auto-assign, sale decline, manager override).

Khóa chính: `id`.

| Thuộc tính                | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                    |
| --------------------------- | ---------------------------- | ---------- | ----------------------------------------------------------------------------- |
| `id`                      | `uuid`                     | Có        | Khóa chính.                                                                 |
| `booking_id`              | `uuid`                     | Có        | Booking bị chuyển người phụ trách.                                      |
| `from_sales_profile_id`   | `uuid`                     | Không     | Sales trước khi chuyển. Không có khóa ngoại.                           |
| `to_sales_profile_id`     | `uuid`                     | Không     | Sales sau khi chuyển. Không có khóa ngoại.                               |
| `assignment_type`         | `character varying(30)`    | Có        | Cách chuyển: gán tự động, sales từ chối, hoặc quản lý chuyển tay. |
| `triggered_by_account_id` | `uuid`                     | Không     | Tài khoản gây ra lần chuyển. Không có khóa ngoại.                    |
| `reason`                  | `character varying(1000)`  | Không     | Lý do chuyển người phụ trách.                                           |
| `created_at`              | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                   |

### `booking_versions`

Một phiên bản đề xuất giá, sĩ số, xe và lịch trình gửi cho nhà trường.

Khóa chính: `id`.

| Thuộc tính                 | Kiểu                           | Bắt buộc | Nhiệm vụ                                                                                  |
| ---------------------------- | ------------------------------- | ---------- | ------------------------------------------------------------------------------------------- |
| `id`                       | `uuid`                        | Có        | Khóa chính.                                                                               |
| `created_at`               | `timestamp(6) with time zone` | Có        | Thời điểm tạo bản ghi.                                                                 |
| `deposit_amount`           | `numeric(14,2)`               | Có        | Số tiền đặt cọc của phiên bản đề xuất.                                           |
| `number_of_students`       | `integer`                     | Có        | Sĩ số học sinh trên đề xuất.                                                         |
| `position_title`           | `character varying(100)`      | Không     | Chức danh người đại diện nhà trường trên đề xuất.                              |
| `price_per_student`        | `numeric(14,2)`               | Có        | Đơn giá mỗi học sinh.                                                                  |
| `representative_full_name` | `character varying(200)`      | Không     | Họ tên người đại diện trên đề xuất.                                              |
| `representative_gender`    | `character varying(20)`       | Không     | Giới tính người đại diện.                                                            |
| `status`                   | `character varying(40)`       | Có        | Đã gửi, nhà trường chấp nhận, hoặc phiên bản bị vô hiệu.                      |
| `updated_at`               | `timestamp(6) with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                         |
| `version_no`               | `integer`                     | Có        | Số thứ tự phiên bản đề xuất.                                                        |
| `booking_id`               | `uuid`                        | Có        | Booking của phiên bản đề xuất.                                                        |
| `deposit_percent`          | `numeric(5,2)`                | Không     | Tỷ lệ đặt cọc.                                                                         |
| `other_info`               | `character varying(2000)`     | Không     | Thông tin thêm trên đề xuất.                                                          |
| `decision_source`          | `character varying(30)`       | Không     | Nguồn quyết định chấp nhận hoặc từ chối.                                           |
| `decision_note`            | `character varying(1000)`     | Không     | Ghi chú quyết định.                                                                     |
| `decided_at`               | `timestamp with time zone`    | Không     | Thời điểm ra quyết định.                                                              |
| `vehicles`                 | `jsonb`                       | Có        | Danh sách loại xe và số lượng trên đề xuất.                                       |
| `additional_items`         | `jsonb`                       | Có        | Các hạng mục phát sinh ngoài giá cơ bản.                                            |
| `itinerary`                | `jsonb`                       | Có        | Lịch trình cụ thể của phiên bản đề xuất.                                          |
| `number_of_teachers`       | `integer`                     | Có        | Số giáo viên trên đề xuất.                                                           |
| `number_of_parents`        | `integer`                     | Có        | Số phụ huynh trên đề xuất.                                                            |
| `price_per_teacher`        | `numeric(14,2)`               | Có        | Đơn giá mỗi giáo viên trên đề xuất và hợp đồng. Giá 0 nghĩa là miễn phí. |
| `price_per_parent`         | `numeric(14,2)`               | Có        | Đơn giá mỗi phụ huynh trên đề xuất và hợp đồng. Giá 0 nghĩa là miễn phí.  |

### `bookings`

Yêu cầu đặt chuyến của nhà trường: gói tour, ngày đi, sĩ số dự kiến và vòng đời đến khi xác nhận.

Khóa chính: `id`.

| Thuộc tính                         | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                                                                                             |
| ------------------------------------ | ---------------------------- | ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `id`                               | `uuid`                     | Có        | Khóa chính.                                                                                                                                          |
| `confirmed_by_profile_id`          | `uuid`                     | Không     | Hồ sơ đã xác nhận booking. Không có khóa ngoại.                                                                                              |
| `status`                           | `character varying(40)`    | Có        | Vòng đời booking. Duyệt và ký hợp đồng nằm ở trạng thái hợp đồng. Booking chuyển từ đã chấp nhận sang đã xác nhận khi chốt. |
| `confirmed_at`                     | `timestamp with time zone` | Không     | Thời điểm booking được xác nhận.                                                                                                               |
| `created_at`                       | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                                                                                            |
| `updated_at`                       | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                                                                                    |
| `desired_tour_date`                | `date`                     | Có        | Ngày nhà trường muốn đi.                                                                                                                         |
| `expected_student_count`           | `integer`                  | Có        | Sĩ số học sinh dự kiến lúc đặt.                                                                                                                |
| `sales_staff_profile_id`           | `uuid`                     | Không     | Sales đang phụ trách. Không có khóa ngoại.                                                                                                      |
| `school_representative_profile_id` | `uuid`                     | Có        | Đại diện trường đặt chuyến. Không có khóa ngoại.                                                                                           |
| `special_requirements`             | `character varying(2000)`  | Không     | Yêu cầu riêng của nhà trường.                                                                                                                   |
| `target_grade`                     | `character varying(40)`    | Không     | Khối lớp của đoàn.                                                                                                                                |
| `tour_package_id`                  | `uuid`                     | Không     | Gói tour được đặt. Không có khóa ngoại trong dump này.                                                                                      |
| `version`                          | `bigint`                   | Có        | Số phiên bản khóa lạc quan của dòng booking.                                                                                                    |
| `academic_year`                    | `character varying(20)`    | Không     | Năm học.                                                                                                                                             |
| `school_id`                        | `uuid`                     | Không     | Trường đặt chuyến. Không có khóa ngoại trong dump này.                                                                                       |
| `tour_request_id`                  | `uuid`                     | Không     | Yêu cầu tour nguồn, nếu booking sinh từ một yêu cầu. Không có khóa ngoại.                                                                  |
| `channel`                          | `character varying(20)`    | Có        | Kênh đặt: trực tuyến hoặc ngoại tuyến.                                                                                                         |
| `expected_teacher_count`           | `integer`                  | Có        | Số giáo viên dự kiến.                                                                                                                             |
| `expected_parent_count`            | `integer`                  | Có        | Số phụ huynh dự kiến.                                                                                                                              |
| `declined_by_sales_ids`            | `jsonb`                    | Có        | Danh sách hồ sơ sales đã từ chối booking này. Gán tự động sẽ bỏ qua những người này.                                                 |
| `created_by_sales_profile_id`      | `uuid`                     | Không     | Sales tạo booking ngoại tuyến. Không có khóa ngoại.                                                                                             |

### `contract_templates`

Mẫu hợp đồng dùng lại, có số phiên bản và trạng thái.

Khóa chính: `id`.

| Thuộc tính   | Kiểu                        | Bắt buộc | Nhiệm vụ                                               |
| -------------- | ---------------------------- | ---------- | -------------------------------------------------------- |
| `id`         | `uuid`                     | Có        | Khóa chính.                                            |
| `content`    | `text`                     | Không     | Nội dung mẫu hợp đồng.                              |
| `name`       | `character varying(200)`   | Có        | Tên mẫu. Cùng tên và số phiên bản là duy nhất. |
| `version`    | `integer`                  | Có        | Số phiên bản mẫu.                                    |
| `status`     | `character varying(20)`    | Có        | Mẫu đang dùng hoặc ngừng dùng.                     |
| `created_at` | `timestamp with time zone` | Không     | Thời điểm tạo bản ghi.                              |
| `updated_at` | `timestamp with time zone` | Không     | Thời điểm cập nhật gần nhất.                      |

### `contracts`

Hợp đồng sinh từ một phiên bản đề xuất: duyệt, ký, số tiền sales chốt và thời điểm ghi nhận doanh thu.

Khóa chính: `id`.

| Thuộc tính                            | Kiểu                           | Bắt buộc | Nhiệm vụ                                                                                                                         |
| --------------------------------------- | ------------------------------- | ---------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| `id`                                  | `uuid`                        | Có        | Khóa chính.                                                                                                                      |
| `status`                              | `character varying(40)`       | Có        | Vòng đời hợp đồng: nháp, chờ duyệt, được ký, đã ký, chấm dứt hoặc từ chối.                                    |
| `signed_file_id`                      | `uuid`                        | Không     | Định danh file đã ký. Không có khóa ngoại.                                                                                |
| `signed_file_name`                    | `character varying(255)`      | Không     | Tên file đã ký.                                                                                                                |
| `signed_file_url`                     | `character varying(1000)`     | Không     | Đường dẫn file đã ký.                                                                                                       |
| `signed_at`                           | `timestamp with time zone`    | Không     | Thời điểm ký.                                                                                                                  |
| `created_at`                          | `timestamp with time zone`    | Có        | Thời điểm tạo bản ghi.                                                                                                        |
| `updated_at`                          | `timestamp with time zone`    | Có        | Thời điểm cập nhật gần nhất.                                                                                                |
| `content`                             | `text`                        | Không     | Nội dung hợp đồng đã điền.                                                                                                 |
| `rejection_reason`                    | `character varying(2000)`     | Không     | Lý do từ chối hợp đồng.                                                                                                      |
| `reviewed_at`                         | `timestamp(6) with time zone` | Không     | Thời điểm quản lý tour duyệt.                                                                                                |
| `reviewed_by_tour_manager_profile_id` | `uuid`                        | Không     | Hồ sơ quản lý tour đã duyệt. Không có khóa ngoại.                                                                       |
| `signed_document_id`                  | `uuid`                        | Không     | File hợp đồng đã ký trong kho tài liệu. Không có khóa ngoại.                                                           |
| `submitted_at`                        | `timestamp(6) with time zone` | Không     | Thời điểm nộp hợp đồng để duyệt.                                                                                         |
| `booking_version_id`                  | `uuid`                        | Có        | Phiên bản đề xuất mà hợp đồng dựa trên. Mỗi phiên bản chỉ có một hợp đồng đang hiệu lực.                    |
| `contract_template_id`                | `uuid`                        | Không     | Mẫu hợp đồng đã dùng.                                                                                                       |
| `template_version`                    | `integer`                     | Không     | Số phiên bản mẫu tại thời điểm tạo hợp đồng.                                                                           |
| `variables`                           | `jsonb`                       | Không     | Biến đã điền vào mẫu.                                                                                                       |
| `confirmed_total_amount`              | `numeric(14,2)`               | Không     | Tổng giá trị hợp đồng do sales chốt, là nguồn doanh thu chính thức. Có thể khác đề xuất hoặc số đọc từ file. |
| `confirmed_deposit_amount`            | `numeric(14,2)`               | Không     | Số tiền đặt cọc do sales chốt.                                                                                               |
| `confirmed_currency`                  | `character varying(8)`        | Không     | Tiền tệ sales chốt, mặc định VND.                                                                                            |
| `amounts_confirmed_at`                | `timestamp with time zone`    | Không     | Thời điểm sales xác nhận số tiền trước khi chốt hợp đồng.                                                             |
| `amounts_confirmed_by`                | `uuid`                        | Không     | Tài khoản sales chốt số tiền. Không có khóa ngoại.                                                                        |
| `revenue_recognized_at`               | `timestamp with time zone`    | Không     | Thời điểm ghi nhận doanh thu khi booking được xác nhận. Doanh thu bằng tổng tiền đã chốt.                           |
| `cancellation_policy_snapshot`        | `jsonb`                       | Không     | Ảnh chụp điều khoản hủy tại thời điểm lập hợp đồng.                                                                  |

### `data_anonymization_requests`

Yêu cầu ẩn danh dữ liệu cá nhân của một tài khoản, theo quy trình duyệt.

Khóa chính: `id`.

| Thuộc tính             | Kiểu                        | Bắt buộc | Nhiệm vụ                                                        |
| ------------------------ | ---------------------------- | ---------- | ----------------------------------------------------------------- |
| `id`                   | `uuid`                     | Có        | Khóa chính.                                                     |
| `requester_account_id` | `uuid`                     | Có        | Tài khoản gửi yêu cầu.                                       |
| `target_account_id`    | `uuid`                     | Có        | Tài khoản cần ẩn danh.                                        |
| `status`               | `character varying(40)`    | Có        | Đã yêu cầu, đã duyệt, đã hoàn tất hoặc bị từ chối. |
| `reason`               | `character varying(500)`   | Không     | Lý do yêu cầu ẩn danh.                                        |
| `resolved_by`          | `uuid`                     | Không     | Tài khoản xử lý yêu cầu. Không có khóa ngoại.           |
| `resolved_at`          | `timestamp with time zone` | Không     | Thời điểm xử lý xong.                                        |
| `created_at`           | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                       |

### `destinations`

Điểm đến trong catalog: địa chỉ, liên hệ, tọa độ và giá cập nhật gần nhất.

Khóa chính: `id`.

| Thuộc tính           | Kiểu                           | Bắt buộc | Nhiệm vụ                             |
| ---------------------- | ------------------------------- | ---------- | -------------------------------------- |
| `id`                 | `uuid`                        | Có        | Khóa chính.                          |
| `address`            | `character varying(500)`      | Không     | Địa chỉ điểm đến.               |
| `contact_full_name`  | `character varying(200)`      | Không     | Người liên hệ tại điểm đến.   |
| `created_at`         | `timestamp(6) with time zone` | Có        | Thời điểm tạo bản ghi.            |
| `email`              | `character varying(254)`      | Không     | Email liên hệ.                       |
| `last_updated_price` | `numeric(14,2)`               | Không     | Giá tham khảo cập nhật gần nhất. |
| `latitude`           | `double precision`            | Không     | Vĩ độ.                              |
| `longitude`          | `double precision`            | Không     | Kinh độ.                             |
| `destination_name`   | `character varying(200)`      | Có        | Tên điểm đến.                     |
| `phone`              | `character varying(20)`       | Không     | Điện thoại liên hệ.               |
| `status`             | `character varying(20)`       | Có        | Đang dùng hoặc ngừng dùng.        |
| `updated_at`         | `timestamp(6) with time zone` | Có        | Thời điểm cập nhật gần nhất.    |
| `name_i18n`          | `jsonb`                       | Không     | Tên theo từng ngôn ngữ.            |
| `address_i18n`       | `jsonb`                       | Không     | Địa chỉ theo từng ngôn ngữ.      |

### `device_tokens`

Token đẩy thông báo của thiết bị di động thuộc một tài khoản.

Khóa chính: `id`.

| Thuộc tính   | Kiểu                        | Bắt buộc | Nhiệm vụ                                  |
| -------------- | ---------------------------- | ---------- | ------------------------------------------- |
| `id`         | `uuid`                     | Có        | Khóa chính.                               |
| `account_id` | `uuid`                     | Có        | Tài khoản sở hữu thiết bị.            |
| `token`      | `character varying(512)`   | Có        | Token đẩy thông báo. Duy nhất.         |
| `platform`   | `character varying(20)`    | Có        | Nền tảng thiết bị, mặc định Android. |
| `device_id`  | `character varying(120)`   | Không     | Mã thiết bị phía máy khách.           |
| `created_at` | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                 |
| `updated_at` | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.         |

### `document_metadata`

Siêu dữ liệu file lưu trên object storage (khóa đối tượng, checksum, loại MIME, quyền xem).

Khóa chính: `id`.

| Thuộc tính          | Kiểu                           | Bắt buộc | Nhiệm vụ                                                 |
| --------------------- | ------------------------------- | ---------- | ---------------------------------------------------------- |
| `id`                | `uuid`                        | Có        | Khóa chính.                                              |
| `bucket_name`       | `character varying(255)`      | Có        | Bucket lưu file.                                          |
| `checksum_sha256`   | `character varying(64)`       | Không     | Checksum SHA-256 của file.                                |
| `created_at`        | `timestamp(6) with time zone` | Có        | Thời điểm tạo bản ghi.                                |
| `etag`              | `character varying(255)`      | Không     | ETag do kho đối tượng trả về.                        |
| `mime_type`         | `character varying(100)`      | Có        | Loại nội dung file.                                      |
| `object_key`        | `character varying(1024)`     | Có        | Khóa đối tượng trong kho.                             |
| `original_filename` | `character varying(255)`      | Không     | Tên file gốc lúc tải lên.                             |
| `size_bytes`        | `bigint`                      | Có        | Kích thước file theo byte.                              |
| `storage_provider`  | `character varying(50)`       | Có        | Nhà cung cấp lưu trữ.                                  |
| `version_id`        | `character varying(255)`      | Không     | Phiên bản đối tượng trên kho, nếu bật versioning. |
| `visibility`        | `character varying(20)`       | Có        | Mức công khai của file.                                 |

### `face_embedding`

Vector khuôn mặt của học sinh roster, theo nguồn mô hình và cờ mẫu chính.

Khóa chính: `id`.

| Thuộc tính          | Kiểu                           | Bắt buộc | Nhiệm vụ                                                            |
| --------------------- | ------------------------------- | ---------- | --------------------------------------------------------------------- |
| `id`                | `uuid`                        | Có        | Khóa chính.                                                         |
| `roster_student_id` | `uuid`                        | Có        | Học sinh sở hữu vector khuôn mặt.                                |
| `embedding`         | `extensions.vector(512)`      | Có        | Vector khuôn mặt 512 chiều.                                        |
| `quality_score`     | `numeric(5,4)`                | Không     | Điểm chất lượng mẫu.                                            |
| `is_primary`        | `boolean`                     | Có        | Mẫu chính của học sinh theo từng nguồn mô hình.               |
| `status`            | `character varying(30)`       | Có        | Mẫu đang dùng hoặc đã ngừng.                                   |
| `created_at`        | `timestamp without time zone` | Có        | Thời điểm tạo bản ghi.                                           |
| `model_name`        | `character varying(64)`       | Không     | Tên mô hình tạo vector.                                           |
| `model_version`     | `character varying(64)`       | Không     | Phiên bản mô hình.                                                |
| `embedding_source`  | `character varying(32)`       | Có        | Nguồn vector: nhận diện trên điện thoại hoặc trên máy chủ. |

### `incident_reports`

Báo cáo sự cố trên hiện trường. Bản ghi không bị xóa.

Ghi chú trong database: Incident reports created during field operations (Epic 17). Records are never deleted (BR-58).

Khóa chính: `id`.

| Thuộc tính                     | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                                                     |
| -------------------------------- | ---------------------------- | ---------- | -------------------------------------------------------------------------------------------------------------- |
| `id`                           | `uuid`                     | Có        | Khóa chính.                                                                                                  |
| `tour_id`                      | `uuid`                     | Có        | Booking của chuyến xảy ra sự cố.                                                                          |
| `tour_instance_id`             | `uuid`                     | Không     | Định danh phiên chạy cũ. Không có khóa ngoại.                                                         |
| `reporter_id`                  | `uuid`                     | Có        | Tài khoản người báo.                                                                                      |
| `reporter_role`                | `character varying(30)`    | Có        | Vai trò người báo cáo.                                                                                    |
| `incident_type`                | `character varying(30)`    | Có        | Loại sự cố.                                                                                                 |
| `severity`                     | `character varying(20)`    | Có        | Mức độ nghiêm trọng.                                                                                      |
| `status`                       | `character varying(20)`    | Có        | Đang mở hoặc các trạng thái xử lý tiếp theo, mặc định đang mở.                                   |
| `title`                        | `character varying(300)`   | Có        | Tiêu đề sự cố.                                                                                            |
| `description`                  | `text`                     | Không     | Mô tả diễn biến.                                                                                           |
| `incident_time`                | `timestamp with time zone` | Có        | Thời điểm xảy ra sự cố.                                                                                  |
| `location_text`                | `character varying(500)`   | Không     | Mô tả địa điểm bằng chữ.                                                                               |
| `latitude`                     | `double precision`         | Không     | Vĩ độ.                                                                                                      |
| `longitude`                    | `double precision`         | Không     | Kinh độ.                                                                                                     |
| `affected_student_ids`         | `text`                     | Không     | Danh sách định danh học sinh bị ảnh hưởng, lưu dạng chữ. Tham chiếu mềm, không có khóa ngoại. |
| `last_checkpoint_id`           | `uuid`                     | Không     | Checkpoint gần nhất lúc báo sự cố.                                                                       |
| `last_tracker_snapshot`        | `text`                     | Không     | Ảnh chụp telemetry gần nhất khi sự cố là học sinh thất lạc.                                          |
| `acknowledged_by`              | `uuid`                     | Không     | Tài khoản tiếp nhận sự cố.                                                                               |
| `acknowledged_at`              | `timestamp with time zone` | Không     | Thời điểm tiếp nhận.                                                                                      |
| `resolved_by`                  | `uuid`                     | Không     | Tài khoản xử lý xong sự cố.                                                                              |
| `resolved_at`                  | `timestamp with time zone` | Không     | Mốc thời gian của sự kiện tương ứng.                                                                   |
| `resolution_note`              | `text`                     | Không     | Ghi chú khi xử lý xong.                                                                                     |
| `is_offline_created`           | `boolean`                  | Có        | Đúng nếu báo cáo được tạo khi thiết bị ngoại tuyến, để kiểm tra độ trễ đồng bộ.          |
| `created_at`                   | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                                                    |
| `updated_at`                   | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                                            |
| `operation_plan_id`            | `uuid`                     | Không     | Kế hoạch vận hành của sự cố.                                                                            |
| `idempotency_key`              | `character varying(120)`   | Không     | Khóa chống gửi trùng khi đồng bộ. Duy nhất nếu có giá trị.                                         |
| `affected_roster_student_ids`  | `uuid[]`                   | Có        | Danh sách học sinh roster bị ảnh hưởng.                                                                  |
| `tracking_snapshots`           | `jsonb`                    | Có        | Các ảnh chụp vị trí kèm theo báo cáo.                                                                  |
| `evidences`                    | `jsonb`                    | Có        | Danh sách bằng chứng chỉ được thêm, lưu dạng JSON trên báo cáo.                                   |
| `operational_context_snapshot` | `jsonb`                    | Không     | Ảnh chụp ngữ cảnh tìm kiếm khi học sinh thất lạc. GPS xe tách biệt với GPS học sinh.              |

### `media_face_matches`

Khuôn mặt nhận ra trong một ảnh hoặc video tour, gắn học sinh roster khi khớp.

Khóa chính: `id`.

| Thuộc tính             | Kiểu                        | Bắt buộc | Nhiệm vụ                                                     |
| ------------------------ | ---------------------------- | ---------- | -------------------------------------------------------------- |
| `id`                   | `uuid`                     | Có        | Khóa chính.                                                  |
| `media_id`             | `uuid`                     | Có        | Ảnh hoặc video chứa khuôn mặt.                            |
| `student_id`           | `uuid`                     | Không     | Học sinh được khớp. Để trống nếu không nhận ra.     |
| `student_display_name` | `character varying(255)`   | Không     | Tên hiển thị lúc khớp, phòng khi hồ sơ sau này đổi. |
| `confidence`           | `numeric`                  | Không     | Độ tin cậy của lần khớp.                                 |
| `bounding_box`         | `text`                     | Không     | Khung khuôn mặt trên ảnh.                                  |
| `provider`             | `character varying(64)`    | Có        | Bộ nhận diện, mặc định InsightFace.                      |
| `provider_face_id`     | `character varying(255)`   | Không     | Mã khuôn mặt do bộ nhận diện trả về.                   |
| `match_status`         | `character varying(32)`    | Có        | Đã khớp, không nhận ra, hoặc độ tin cậy thấp.        |
| `created_at`           | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                    |

### `notification_recipients`

Người nhận của một thông báo: trạng thái gửi và thời điểm đã đọc.

Khóa chính: `id`.

| Thuộc tính        | Kiểu                        | Bắt buộc | Nhiệm vụ                                                   |
| ------------------- | ---------------------------- | ---------- | ------------------------------------------------------------ |
| `id`              | `uuid`                     | Có        | Khóa chính.                                                |
| `notification_id` | `uuid`                     | Có        | Thông báo được gửi.                                    |
| `account_id`      | `uuid`                     | Có        | Tài khoản người nhận.                                   |
| `delivery_status` | `character varying(20)`    | Có        | Trạng thái gửi tới người nhận, mặc định đã gửi. |
| `read_at`         | `timestamp with time zone` | Không     | Thời điểm người nhận đã đọc.                       |
| `delivered_at`    | `timestamp with time zone` | Không     | Thời điểm gửi tới người nhận.                        |
| `created_at`      | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                  |

### `notifications`

Nội dung thông báo hệ thống, kèm loại, mức ưu tiên và đối tượng nghiệp vụ liên quan.

Khóa chính: `id`.

| Thuộc tính       | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                           |
| ------------------ | ---------------------------- | ---------- | ------------------------------------------------------------------------------------ |
| `id`             | `uuid`                     | Có        | Khóa chính.                                                                        |
| `type`           | `character varying(40)`    | Có        | Mã loại thông báo.                                                               |
| `priority`       | `character varying(20)`    | Có        | Mức ưu tiên.                                                                      |
| `category`       | `character varying(20)`    | Có        | Nhóm thông báo.                                                                   |
| `title`          | `character varying(200)`   | Có        | Tiêu đề.                                                                          |
| `body`           | `text`                     | Có        | Nội dung.                                                                           |
| `reference_id`   | `uuid`                     | Không     | Đối tượng nghiệp vụ liên quan. Không có khóa ngoại vì trỏ nhiều bảng. |
| `reference_type` | `character varying(40)`    | Không     | Loại đối tượng trong reference_id.                                              |
| `payload`        | `jsonb`                    | Có        | Dữ liệu thêm cho máy khách.                                                     |
| `source_event`   | `character varying(80)`    | Không     | Sự kiện hệ thống đã sinh thông báo.                                          |
| `created_at`     | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                          |

### `operation_checkpoint_events`

Sự kiện đến, rời hoặc hoàn thành hoạt động tại một checkpoint trên hành trình xe.

Khóa chính: `id`.

| Thuộc tính           | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                    |
| ---------------------- | ---------------------------- | ---------- | ----------------------------------------------------------------------------- |
| `id`                 | `uuid`                     | Có        | Khóa chính.                                                                 |
| `journey_id`         | `uuid`                     | Có        | Hành trình xe phát sinh sự kiện.                                         |
| `checkpoint_id`      | `uuid`                     | Có        | Checkpoint của sự kiện.                                                    |
| `telemetry_event_id` | `uuid`                     | Không     | Điểm GPS đã kích hoạt sự kiện, nếu có.                              |
| `actor_account_id`   | `uuid`                     | Không     | Tài khoản xác nhận sự kiện.                                             |
| `event_type`         | `character varying(40)`    | Có        | Đến điểm, rời điểm, hoặc hoàn thành hoạt động.                   |
| `source`             | `character varying(20)`    | Có        | Nguồn: hướng dẫn viên, xác nhận tay, vùng địa lý hoặc hệ thống. |
| `idempotency_key`    | `character varying(120)`   | Không     | Khóa chống ghi trùng. Duy nhất nếu có giá trị.                        |
| `occurred_at`        | `timestamp with time zone` | Có        | Thời điểm sự kiện xảy ra.                                               |
| `created_at`         | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                   |
| `manual_reason`      | `text`                     | Không     | Lý do xác nhận tay. Bắt buộc khi nguồn là xác nhận tay.              |

### `operation_checkpoints`

Các điểm dừng của kế hoạch vận hành: đón, trả, ăn hoặc điểm tham quan, kèm tọa độ.

Khóa chính: `id`.

| Thuộc tính                  | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                                      |
| ----------------------------- | ---------------------------- | ---------- | ----------------------------------------------------------------------------------------------- |
| `id`                        | `uuid`                     | Có        | Khóa chính.                                                                                   |
| `operation_plan_id`         | `uuid`                     | Có        | Kế hoạch chứa điểm dừng.                                                                  |
| `sort_order`                | `integer`                  | Có        | Thứ tự điểm dừng trong kế hoạch.                                                         |
| `kind`                      | `character varying(20)`    | Có        | Điểm thường, đón, trả hoặc điểm ăn.                                                  |
| `activity_id`               | `uuid`                     | Không     | Hoạt động catalog của điểm dừng.                                                         |
| `name`                      | `character varying(200)`   | Có        | Tên điểm dừng.                                                                              |
| `description`               | `text`                     | Không     | Mô tả điểm dừng.                                                                           |
| `planned_start`             | `timestamp with time zone` | Không     | Giờ dự kiến đến.                                                                           |
| `latitude`                  | `double precision`         | Không     | Vĩ độ.                                                                                       |
| `longitude`                 | `double precision`         | Không     | Kinh độ.                                                                                      |
| `created_at`                | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                                     |
| `updated_at`                | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                             |
| `meal_allergy_confirmed_at` | `timestamp with time zone` | Không     | Thời điểm người vận hành xác nhận đã kiểm tra dị ứng thực phẩm tại điểm ăn. |
| `meal_allergy_confirmed_by` | `uuid`                     | Không     | Tài khoản xác nhận kiểm tra dị ứng. Không có khóa ngoại.                             |
| `destination_id`            | `uuid`                     | Không     | Điểm đến của chặng. Không có khóa ngoại.                                              |

### `operation_plan_items`

Hạng mục vận hành bám lịch trình: điểm danh, livestream, kiểm tra xe, sĩ số thực tế.

Ghi chú trong database: Plan-level operational items under itinerary spine: required boarding ATTENDANCE per transfer leg; optional LIVESTREAM under activity

Khóa chính: `id`.

| Thuộc tính                  | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                                                                                                            |
| ----------------------------- | ---------------------------- | ---------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `id`                        | `uuid`                     | Có        | Khóa chính.                                                                                                                                                         |
| `operation_plan_id`         | `uuid`                     | Có        | Kế hoạch chứa hạng mục.                                                                                                                                          |
| `item_kind`                 | `character varying(20)`    | Có        | Loại hạng mục: điểm danh, livestream, kiểm tra xe trước khi lên xe tại điểm đón, hoặc sĩ số thực tế.                                               |
| `anchor_checkpoint_id`      | `uuid`                     | Không     | Checkpoint mà hạng mục bám vào.                                                                                                                                  |
| `activity_id`               | `uuid`                     | Không     | Hoạt động catalog liên quan. Không có khóa ngoại.                                                                                                             |
| `required`                  | `boolean`                  | Có        | Hạng mục có bắt buộc trước khi sẵn sàng chạy hay không.                                                                                                    |
| `title`                     | `character varying(200)`   | Có        | Tên hạng mục.                                                                                                                                                      |
| `planned_start`             | `timestamp with time zone` | Không     | Giờ bắt đầu dự kiến.                                                                                                                                            |
| `planned_end`               | `timestamp with time zone` | Không     | Giờ kết thúc dự kiến.                                                                                                                                            |
| `sort_order`                | `integer`                  | Có        | Thứ tự hạng mục.                                                                                                                                                  |
| `created_at`                | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                                                                                                           |
| `updated_at`                | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                                                                                                   |
| `operation_vehicle_id`      | `uuid`                     | Không     | Xe của hạng mục livestream hoặc kiểm tra xe.                                                                                                                     |
| `attendance_config`         | `jsonb`                    | Có        | Cấu hình chỉ dùng cho điểm danh: theo xe, chặng đi hay về, chế độ điểm danh, có bắt buộc nhận diện khuôn mặt.                                    |
| `livestream_config`         | `jsonb`                    | Có        | Cấu hình chỉ dùng cho livestream: phạm vi khán giả và danh sách xe được xem.                                                                              |
| `vehicle_inspection_config` | `jsonb`                    | Có        | Cấu hình kiểm tra xe: theo xe, vai trò người kiểm, hướng dẫn viên có thấy không, danh mục kiểm và xác nhận.                                        |
| `actual_headcount_config`   | `jsonb`                    | Có        | Cấu hình sĩ số thực tế: theo xe, vai trò người đếm, mục đích, có tính học sinh, giáo viên, phụ huynh, có cần ảnh chữ ký và các xác nhận. |

### `operation_plans`

Kế hoạch vận hành của một booking: trạng thái, roster, bảo hiểm, đồng ý phụ huynh và checklist trước giờ đi.

Khóa chính: `id`.

| Thuộc tính                           | Kiểu                           | Bắt buộc | Nhiệm vụ                                                                                                                      |
| -------------------------------------- | ------------------------------- | ---------- | ------------------------------------------------------------------------------------------------------------------------------- |
| `id`                                 | `uuid`                        | Có        | Khóa chính.                                                                                                                   |
| `booking_id`                         | `uuid`                        | Có        | Booking nguồn. Mỗi booking có đúng một kế hoạch.                                                                        |
| `booking_version_id`                 | `uuid`                        | Không     | Phiên bản đề xuất đã chốt để lập kế hoạch.                                                                         |
| `created_at`                         | `timestamp(6) with time zone` | Có        | Thời điểm tạo bản ghi.                                                                                                     |
| `status`                             | `character varying(40)`       | Có        | Vòng đời kế hoạch: chờ lập, đang lập, chờ duyệt, đã duyệt, sẵn sàng, đang chạy, hoàn thành hoặc đã hủy. |
| `updated_at`                         | `timestamp(6) with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                                                             |
| `planned_date`                       | `date`                        | Không     | Ngày chạy dự kiến.                                                                                                          |
| `roster_locked_at`                   | `timestamp with time zone`    | Không     | Thời điểm khóa danh sách học sinh.                                                                                        |
| `lead_operator_staff_profile_id`     | `uuid`                        | Không     | Hồ sơ điều phối viên phụ trách. Không có khóa ngoại.                                                                |
| `tracking_policy`                    | `jsonb`                       | Không     | Chính sách theo dõi GPS của chuyến.                                                                                        |
| `prep_tasks`                         | `jsonb`                       | Có        | Danh sách việc chuẩn bị trước giờ đi.                                                                                   |
| `staff`                              | `jsonb`                       | Có        | Nhân sự vận hành được gán, lưu dạng JSON.                                                                             |
| `insurance_documents`                | `jsonb`                       | Có        | Hồ sơ bảo hiểm của chuyến, lưu dạng JSON.                                                                               |
| `school_roster_confirmed_at`         | `timestamp with time zone`    | Không     | Thời điểm sĩ số cuối được xác nhận, do đại diện trường trên web hoặc vận hành ghi nhận qua điện thoại.  |
| `school_roster_confirmed_by`         | `uuid`                        | Không     | Tài khoản xác nhận sĩ số cuối. Không có khóa ngoại.                                                                  |
| `school_roster_confirmation_channel` | `character varying(32)`       | Không     | Kênh xác nhận sĩ số: nhà trường trên web hoặc vận hành ghi nhận qua điện thoại.                                 |
| `school_roster_confirmation_note`    | `text`                        | Không     | Ghi chú khi xác nhận sĩ số.                                                                                                |
| `parent_consent_package`             | `jsonb`                       | Có        | Ảnh chụp thông báo, định nghĩa từng phạm vi đồng ý và hạn chót dành cho phụ huynh.                             |
| `pretrip_checklist_confirmed_at`     | `timestamp with time zone`    | Không     | Thời điểm xác nhận checklist trên điện thoại trước khi bắt đầu theo dõi lịch trình.                            |
| `pretrip_checklist_confirmed_by`     | `uuid`                        | Không     | Tài khoản xác nhận checklist trước giờ đi. Không có khóa ngoại.                                                     |

### `operation_vehicle_rosters`

Gán học sinh roster vào một xe của kế hoạch. Mỗi học sinh chỉ thuộc một xe đang hiệu lực.

Khóa chính: `id`.

| Thuộc tính               | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                                         |
| -------------------------- | ---------------------------- | ---------- | -------------------------------------------------------------------------------------------------- |
| `id`                     | `uuid`                     | Có        | Khóa chính.                                                                                      |
| `operation_plan_id`      | `uuid`                     | Có        | Kế hoạch của lần gán xe.                                                                      |
| `operation_vehicle_id`   | `uuid`                     | Có        | Xe học sinh được xếp. Không có khóa ngoại trong dump này.                                |
| `roster_student_id`      | `uuid`                     | Có        | Học sinh được xếp xe.                                                                         |
| `assigned_by_account_id` | `uuid`                     | Không     | Tài khoản thực hiện gán.                                                                      |
| `active`                 | `boolean`                  | Có        | Gán xe còn hiệu lực. Mỗi học sinh chỉ có một gán đang hiệu lực trên một kế hoạch. |
| `assigned_at`            | `timestamp with time zone` | Có        | Thời điểm gán vào xe.                                                                         |
| `unassigned_at`          | `timestamp with time zone` | Không     | Thời điểm gỡ khỏi xe.                                                                         |
| `created_at`             | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                                        |
| `updated_at`             | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                                |

### `operation_vehicles`

Xe được huy động cho một kế hoạch: loại xe, sức chứa, tài xế và hướng dẫn viên phụ trách.

Khóa chính: `id`.

| Thuộc tính              | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                             |
| ------------------------- | ---------------------------- | ---------- | -------------------------------------------------------------------------------------- |
| `id`                    | `uuid`                     | Có        | Khóa chính.                                                                          |
| `operation_plan_id`     | `uuid`                     | Có        | Kế hoạch huy động xe.                                                              |
| `vehicle_type`          | `character varying(100)`   | Có        | Loại xe.                                                                              |
| `seat_capacity`         | `integer`                  | Không     | Số chỗ.                                                                              |
| `plate_number`          | `character varying(20)`    | Không     | Biển số.                                                                             |
| `driver_name`           | `character varying(150)`   | Không     | Tên tài xế.                                                                         |
| `driver_phone`          | `character varying(20)`    | Không     | Điện thoại tài xế.                                                                |
| `created_at`            | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                            |
| `updated_at`            | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                    |
| `tour_guide_profile_id` | `uuid`                     | Không     | Hướng dẫn viên phụ trách xe.                                                     |
| `external_label`        | `character varying(80)`    | Không     | Nhãn xe nhà trường khi nhập roster, ví dụ Xe số N. Khác biển số đăng ký. |

### `parent_invitations`

Lời mời phụ huynh hoặc người lớn hiện trường kích hoạt tài khoản và vào chuyến.

Khóa chính: `id`.

| Thuộc tính              | Kiểu                        | Bắt buộc | Nhiệm vụ                                                        |
| ------------------------- | ---------------------------- | ---------- | ----------------------------------------------------------------- |
| `id`                    | `uuid`                     | Có        | Khóa chính.                                                     |
| `account_id`            | `uuid`                     | Có        | Tài khoản được mời.                                         |
| `parent_profile_id`     | `uuid`                     | Có        | Hồ sơ phụ huynh được mời.                                  |
| `operation_plan_id`     | `uuid`                     | Có        | Kế hoạch của lời mời.                                        |
| `invite_kind`           | `character varying(20)`    | Có        | Lời mời phụ huynh giám hộ hoặc người lớn hiện trường. |
| `token_hash`            | `character varying(128)`   | Có        | Hash token trong liên kết mời. Duy nhất.                      |
| `status`                | `character varying(32)`    | Có        | Đang chờ, đã chấp nhận, hết hạn hoặc đã thu hồi.      |
| `expires_at`            | `timestamp with time zone` | Có        | Hạn dùng của lời mời.                                        |
| `used_at`               | `timestamp with time zone` | Không     | Thời điểm lời mời được dùng.                             |
| `revoked_at`            | `timestamp with time zone` | Không     | Thời điểm thu hồi.                                            |
| `invited_by_account_id` | `uuid`                     | Có        | Tài khoản gửi lời mời.                                       |
| `last_sent_at`          | `timestamp with time zone` | Có        | Lần gửi gần nhất.                                             |
| `send_count`            | `integer`                  | Có        | Số lần đã gửi.                                               |
| `created_at`            | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                       |
| `updated_at`            | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                               |

### `parent_links`

Liên kết phụ huynh với con (CHILD) hoặc với chuyến (TRIP), gồm trạng thái và thời hạn.

Khóa chính: `id`.

| Thuộc tính               | Kiểu                        | Bắt buộc | Nhiệm vụ                                                         |
| -------------------------- | ---------------------------- | ---------- | ------------------------------------------------------------------ |
| `id`                     | `uuid`                     | Có        | Khóa chính.                                                      |
| `link_type`              | `character varying(20)`    | Có        | Liên kết con hoặc liên kết theo chuyến.                      |
| `parent_profile_id`      | `uuid`                     | Không     | Hồ sơ phụ huynh trong liên kết.                               |
| `parent_user_id`         | `uuid`                     | Không     | Định danh người dùng phụ huynh cũ. Không có khóa ngoại. |
| `student_id`             | `uuid`                     | Không     | Định danh học sinh cũ. Không có khóa ngoại.                |
| `roster_student_id`      | `uuid`                     | Không     | Học sinh roster trong liên kết. Không có khóa ngoại.        |
| `operation_plan_id`      | `uuid`                     | Không     | Kế hoạch khi liên kết theo chuyến. Không có khóa ngoại.   |
| `school_id`              | `uuid`                     | Không     | Trường của liên kết. Không có khóa ngoại.                 |
| `status`                 | `character varying(32)`    | Không     | Trạng thái liên kết theo kiểu dữ liệu cũ.                  |
| `link_status`            | `character varying(20)`    | Không     | Trạng thái liên kết theo kiểu dữ liệu mới.                 |
| `student_display_name`   | `character varying(150)`   | Không     | Tên học sinh hiển thị trên liên kết.                        |
| `guardian_name`          | `character varying(160)`   | Không     | Tên người giám hộ.                                            |
| `relationship`           | `character varying(80)`    | Không     | Quan hệ với học sinh.                                           |
| `contact_phone`          | `character varying(40)`    | Không     | Điện thoại liên hệ.                                           |
| `note`                   | `text`                     | Không     | Ghi chú.                                                          |
| `linked_at`              | `timestamp with time zone` | Không     | Thời điểm liên kết có hiệu lực.                            |
| `expires_at`             | `timestamp with time zone` | Không     | Thời điểm liên kết hết hạn.                                 |
| `revoked_at`             | `timestamp with time zone` | Không     | Thời điểm thu hồi.                                             |
| `revoked_reason`         | `text`                     | Không     | Lý do thu hồi.                                                   |
| `verified_by_system`     | `boolean`                  | Không     | Hệ thống đã xác minh liên kết hay chưa.                    |
| `attrs`                  | `jsonb`                    | Có        | Thuộc tính mở rộng.                                            |
| `created_at`             | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                        |
| `updated_at`             | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                |
| `roster_accompanying_id` | `uuid`                     | Không     | Người lớn đi cùng khi liên kết thuộc loại chuyến.        |

### `roles`

Vai trò hệ thống và danh sách quyền gắn với vai trò đó.

Khóa chính: `id`.

| Thuộc tính       | Kiểu                        | Bắt buộc | Nhiệm vụ                                                            |
| ------------------ | ---------------------------- | ---------- | --------------------------------------------------------------------- |
| `id`             | `uuid`                     | Có        | Khóa chính.                                                         |
| `code`           | `character varying(100)`   | Có        | Mã vai trò, duy nhất.                                              |
| `name`           | `character varying(150)`   | Có        | Tên vai trò.                                                        |
| `description`    | `character varying(500)`   | Không     | Mô tả vai trò.                                                     |
| `is_system_role` | `boolean`                  | Có        | Vai trò do hệ thống định nghĩa, không phải vai trò tự tạo. |
| `created_at`     | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                           |
| `updated_at`     | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                   |
| `permissions`    | `jsonb`                    | Có        | Danh sách quyền của vai trò.                                      |

### `roster_import_batches`

Một lần nhập file roster cho booking và trường: số dòng thành công, thất bại và hạn lưu trữ.

Khóa chính: `id`.

| Thuộc tính               | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                                         |
| -------------------------- | ---------------------------- | ---------- | -------------------------------------------------------------------------------------------------- |
| `id`                     | `uuid`                     | Có        | Khóa chính.                                                                                      |
| `booking_id`             | `uuid`                     | Có        | Booking được nhập roster.                                                                      |
| `school_id`              | `uuid`                     | Có        | Trường của file roster.                                                                         |
| `uploaded_by_account_id` | `uuid`                     | Không     | Tài khoản tải file lên.                                                                        |
| `file_name`              | `character varying(255)`   | Có        | Tên file đã nhập.                                                                              |
| `file_hash`              | `character varying(128)`   | Có        | Hash nội dung file. Cùng booking, trường và hash này chỉ nhập một lần.                   |
| `status`                 | `character varying(32)`    | Có        | Đang chạy, thành công, thành công một phần, thất bại, bị từ chối hoặc đã ẩn danh. |
| `total_rows`             | `integer`                  | Có        | Tổng số dòng trong file.                                                                        |
| `success_rows`           | `integer`                  | Có        | Số dòng nhập được.                                                                           |
| `failed_rows`            | `integer`                  | Có        | Số dòng lỗi.                                                                                    |
| `failure_code`           | `character varying(80)`    | Không     | Mã lỗi của cả lô, nếu lô thất bại.                                                        |
| `retention_expires_at`   | `timestamp with time zone` | Có        | Hạn lưu file và dữ liệu nhập.                                                                |
| `anonymized_at`          | `timestamp with time zone` | Không     | Thời điểm đã ẩn danh lô nhập.                                                              |
| `started_at`             | `timestamp with time zone` | Có        | Thời điểm bắt đầu nhập.                                                                     |
| `completed_at`           | `timestamp with time zone` | Không     | Thời điểm nhập xong.                                                                           |

### `roster_student_medical`

Hồ sơ y tế một-một của học sinh roster. Dị ứng và bệnh nền được mã hóa.

Ghi chú trong database: 1:1 medical profile for roster student; AES fields mirror roster PII pattern; G17 CRITICAL food allergy

Khóa chính: `roster_student_id`.

| Thuộc tính                       | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                                                    |
| ---------------------------------- | ---------------------------- | ---------- | ------------------------------------------------------------------------------------------------------------- |
| `roster_student_id`              | `uuid`                     | Có        | Học sinh sở hữu hồ sơ y tế. Đồng thời là khóa chính, nên mỗi học sinh có đúng một hồ sơ. |
| `has_medical_condition`          | `boolean`                  | Có        | Học sinh có vấn đề sức khỏe cần theo dõi hay không.                                                 |
| `severity`                       | `character varying(16)`    | Có        | Mức độ: không, thấp, trung bình hoặc nghiêm trọng.                                                   |
| `food_allergies_encrypted`       | `character varying(1000)`  | Không     | Dị ứng thực phẩm đã mã hóa.                                                                           |
| `other_allergies_encrypted`      | `character varying(1000)`  | Không     | Dị ứng khác đã mã hóa.                                                                                 |
| `chronic_conditions_encrypted`   | `character varying(1000)`  | Không     | Bệnh nền đã mã hóa.                                                                                     |
| `medications_encrypted`          | `character varying(1000)`  | Không     | Thuốc đang dùng đã mã hóa.                                                                             |
| `dietary_restrictions_encrypted` | `character varying(1000)`  | Không     | Chế độ ăn đã mã hóa.                                                                                  |
| `emergency_note_encrypted`       | `character varying(1000)`  | Không     | Ghi chú khẩn cấp đã mã hóa.                                                                            |
| `updated_at`                     | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                                           |
| `updated_by`                     | `uuid`                     | Không     | Tài khoản cập nhật hồ sơ y tế. Không có khóa ngoại.                                                |

### `school_representative_registration_requests`

Hồ sơ đăng ký đại diện nhà trường, chờ xác minh điện thoại hoặc đã duyệt.

Khóa chính: `id`.

| Thuộc tính   | Kiểu                           | Bắt buộc | Nhiệm vụ                                       |
| -------------- | ------------------------------- | ---------- | ------------------------------------------------ |
| `id`         | `uuid`                        | Có        | Khóa chính.                                    |
| `created_at` | `timestamp(6) with time zone` | Có        | Thời điểm tạo bản ghi.                      |
| `status`     | `character varying(50)`       | Có        | Chờ xác minh điện thoại hoặc đã duyệt.  |
| `updated_at` | `timestamp(6) with time zone` | Có        | Thời điểm cập nhật gần nhất.              |
| `version`    | `bigint`                      | Có        | Khóa lạc quan của hồ sơ đăng ký.         |
| `account_id` | `uuid`                        | Có        | Tài khoản đăng ký. Không có khóa ngoại. |
| `profile_id` | `uuid`                        | Có        | Hồ sơ đại diện trường vừa tạo.          |
| `school_id`  | `uuid`                        | Có        | Trường trong hồ sơ đăng ký.               |

### `schools`

Nhà trường đối tác: tên, mã, liên hệ, địa chỉ và tọa độ.

Khóa chính: `id`.

| Thuộc tính     | Kiểu                           | Bắt buộc | Nhiệm vụ                                                                     |
| ---------------- | ------------------------------- | ---------- | ------------------------------------------------------------------------------ |
| `id`           | `uuid`                        | Có        | Khóa chính.                                                                  |
| `address_line` | `character varying(500)`      | Có        | Địa chỉ trường.                                                           |
| `created_at`   | `timestamp(6) with time zone` | Có        | Thời điểm tạo bản ghi.                                                    |
| `email`        | `character varying(255)`      | Không     | Email trường.                                                                |
| `name`         | `character varying(255)`      | Có        | Tên trường.                                                                 |
| `phone`        | `character varying(30)`       | Có        | Điện thoại trường.                                                        |
| `status`       | `character varying(50)`       | Có        | Chờ xác minh, đang hoạt động, tạm khóa, ngừng hoặc đã gộp trùng. |
| `updated_at`   | `timestamp(6) with time zone` | Có        | Thời điểm cập nhật gần nhất.                                            |
| `website_url`  | `character varying(500)`      | Không     | Website trường.                                                              |
| `school_code`  | `character varying(64)`       | Không     | Mã trường. Duy nhất khi có giá trị.                                     |
| `latitude`     | `double precision`            | Không     | Vĩ độ.                                                                      |
| `longitude`    | `double precision`            | Không     | Kinh độ.                                                                     |

### `system_policies`

Tham số cấu hình hệ thống theo mã, lưu dạng chữ hoặc JSON.

Khóa chính: `id`.

| Thuộc tính    | Kiểu                           | Bắt buộc | Nhiệm vụ                                                         |
| --------------- | ------------------------------- | ---------- | ------------------------------------------------------------------ |
| `id`          | `uuid`                        | Có        | Khóa chính.                                                      |
| `category`    | `character varying(80)`       | Có        | Nhóm chính sách.                                                |
| `code`        | `character varying(80)`       | Có        | Mã chính sách, duy nhất.                                       |
| `created_at`  | `timestamp(6) with time zone` | Có        | Thời điểm tạo bản ghi.                                        |
| `description` | `character varying(500)`      | Không     | Mô tả chính sách.                                              |
| `name`        | `character varying(150)`      | Có        | Tên chính sách.                                                 |
| `updated_at`  | `timestamp(6) with time zone` | Có        | Thời điểm cập nhật gần nhất.                                |
| `updated_by`  | `uuid`                        | Không     | Tài khoản sửa chính sách gần nhất. Không có khóa ngoại. |
| `value_text`  | `character varying(500)`      | Có        | Giá trị dạng chữ.                                              |
| `value_jsonb` | `jsonb`                       | Không     | Giá trị dạng JSON khi chính sách có cấu trúc.              |

### `telemetry_events`

Điểm GPS hoặc nhịp tim thiết bị do hướng dẫn viên gửi lên cho một xe và một kế hoạch.

Khóa chính: `id`.

| Thuộc tính             | Kiểu                           | Bắt buộc | Nhiệm vụ                                                                                              |
| ------------------------ | ------------------------------- | ---------- | ------------------------------------------------------------------------------------------------------- |
| `id`                   | `uuid`                        | Có        | Khóa chính.                                                                                           |
| `accuracy_meters`      | `numeric(38,2)`               | Không     | Sai số vị trí, mét.                                                                                 |
| `battery_level`        | `integer`                     | Không     | Phần trăm pin điện thoại hướng dẫn viên.                                                       |
| `event_id`             | `uuid`                        | Không     | Mã sự kiện do máy khách sinh để chống gửi trùng. Không có ràng buộc duy nhất trong dump. |
| `ingestion_source`     | `character varying(10)`       | Có        | Cổng nhận, hiện chỉ nhận qua REST.                                                                 |
| `latitude`             | `numeric(9,6)`                | Không     | Vĩ độ.                                                                                               |
| `longitude`            | `numeric(9,6)`                | Không     | Kinh độ.                                                                                              |
| `received_at`          | `timestamp(6) with time zone` | Có        | Thời điểm máy chủ nhận.                                                                           |
| `recorded_at`          | `timestamp(6) with time zone` | Có        | Thời điểm thiết bị ghi vị trí.                                                                   |
| `source_type`          | `character varying(20)`       | Có        | Nguồn định vị: GPS hoặc định vị thô theo trạm.                                                |
| `event_type`           | `character varying(20)`       | Có        | Điểm vị trí hoặc nhịp sống. Điểm vị trí bắt buộc có tọa độ.                            |
| `filtered_latitude`    | `numeric(9,6)`                | Không     | Vĩ độ sau khi lọc nhiễu.                                                                           |
| `filtered_longitude`   | `numeric(9,6)`                | Không     | Kinh độ sau khi lọc nhiễu.                                                                          |
| `quality_status`       | `character varying(30)`       | Có        | Chưa xử lý, chấp nhận, suy giảm hoặc điểm lệch.                                               |
| `processed_at`         | `timestamp with time zone`    | Không     | Thời điểm xử lý xong điểm telemetry.                                                             |
| `tour_guide_id`        | `uuid`                        | Không     | Hồ sơ hướng dẫn viên gửi điểm. Không có khóa ngoại trong dump này.                        |
| `operation_plan_id`    | `uuid`                        | Không     | Kế hoạch của điểm GPS. Không có khóa ngoại trong dump này.                                    |
| `operation_vehicle_id` | `uuid`                        | Không     | Xe mà điểm GPS thuộc về.                                                                           |

### `tour_cancellations`

Hồ sơ hủy chuyến: căn cứ, chính sách hoàn tiền và số tiền hoàn thực tế.

Khóa chính: `id`.

| Thuộc tính                | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                                                                        |
| --------------------------- | ---------------------------- | ---------- | --------------------------------------------------------------------------------------------------------------------------------- |
| `id`                      | `uuid`                     | Có        | Khóa chính.                                                                                                                     |
| `booking_id`              | `uuid`                     | Có        | Booking bị yêu cầu hủy.                                                                                                       |
| `operation_plan_id`       | `uuid`                     | Không     | Kế hoạch của chuyến bị hủy.                                                                                                 |
| `contract_id`             | `uuid`                     | Không     | Hợp đồng áp dụng khi tính hoàn tiền.                                                                                      |
| `status`                  | `character varying(24)`    | Có        | Đã yêu cầu hoặc các bước xử lý sau. Mỗi booking chỉ có một yêu cầu đang mở và một lần hủy đã thực hiện. |
| `grounds`                 | `character varying(32)`    | Có        | Căn cứ hủy, mặc định từ phía nhà trường.                                                                               |
| `days_until_tour`         | `integer`                  | Không     | Số ngày còn lại đến ngày đi tại thời điểm hủy.                                                                       |
| `policy_band`             | `character varying(16)`    | Không     | Khung chính sách hoàn tiền áp dụng.                                                                                         |
| `policy_snapshot`         | `jsonb`                    | Có        | Ảnh chụp điều khoản hủy đã áp dụng.                                                                                     |
| `deposit_amount`          | `numeric(14,2)`            | Không     | Tiền cọc tại thời điểm hủy.                                                                                                |
| `amount_paid`             | `numeric(14,2)`            | Không     | Số tiền đã thanh toán.                                                                                                       |
| `fixed_fee`               | `numeric(14,2)`            | Có        | Phí cố định không hoàn.                                                                                                     |
| `non_refundable_cost`     | `numeric(14,2)`            | Có        | Chi phí đã phát sinh không hoàn.                                                                                            |
| `suggested_refund`        | `numeric(14,2)`            | Không     | Số hoàn hệ thống đề xuất.                                                                                                  |
| `actual_refund`           | `numeric(14,2)`            | Không     | Số hoàn thực tế.                                                                                                              |
| `reason`                  | `character varying(3000)`  | Không     | Lý do hủy.                                                                                                                      |
| `requested_by`            | `character varying(255)`   | Không     | Tên người yêu cầu hủy.                                                                                                      |
| `request_channel`         | `character varying(40)`    | Không     | Kênh gửi yêu cầu hủy.                                                                                                        |
| `requested_by_account_id` | `uuid`                     | Không     | Tài khoản gửi yêu cầu. Không có khóa ngoại.                                                                              |
| `executed_by_account_id`  | `uuid`                     | Không     | Tài khoản thực hiện hủy. Không có khóa ngoại.                                                                            |
| `rejected_by_account_id`  | `uuid`                     | Không     | Tài khoản từ chối hủy. Không có khóa ngoại.                                                                              |
| `rejection_reason`        | `character varying(2000)`  | Không     | Lý do từ chối yêu cầu hủy.                                                                                                  |
| `executed_at`             | `timestamp with time zone` | Không     | Thời điểm thực hiện hủy.                                                                                                    |
| `rejected_at`             | `timestamp with time zone` | Không     | Thời điểm từ chối.                                                                                                           |
| `created_at`              | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                                                                       |
| `updated_at`              | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                                                               |

### `tour_closing_checklists`

Checklist đóng chuyến, một bản cho mỗi kế hoạch. Trạng thái cổng nằm trong JSON, dữ liệu gốc vẫn ở điểm danh, tracking và sự cố.

Ghi chú trong database: WF5 Phase A end-tour checklist; gates JSON is orchestration state, source of truth stays in attendance/trackers/incidents

Khóa chính: `id`.

| Thuộc tính          | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                                                                                                                                        |
| --------------------- | ---------------------------- | ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `id`                | `uuid`                     | Có        | Khóa chính.                                                                                                                                                                                     |
| `operation_plan_id` | `uuid`                     | Có        | Kế hoạch được đóng. Duy nhất, nên mỗi kế hoạch có một checklist.                                                                                                                    |
| `status`            | `character varying(32)`    | Có        | Đang làm, đủ điều kiện hoàn thành, đã hoàn thành hoặc bị trả.                                                                                                                     |
| `gates`             | `jsonb`                    | Có        | Trạng thái các cổng đóng chuyến: điểm danh cuối, bàn giao, thiết bị, sự cố, báo cáo. Cổng bắt buộc không gồm báo cáo, vì báo cáo làm sau khi kế hoạch hoàn thành. |
| `report_snapshot`   | `jsonb`                    | Không     | Ảnh chụp báo cáo tạo sau khi kế hoạch hoàn thành.                                                                                                                                        |
| `feedbacks`         | `jsonb`                    | Có        | Danh sách phản hồi của đại diện trường và phụ huynh sau khi đóng chuyến.                                                                                                            |
| `completed_at`      | `timestamp with time zone` | Không     | Thời điểm đóng checklist.                                                                                                                                                                    |
| `completed_by`      | `uuid`                     | Không     | Tài khoản đóng checklist. Không có khóa ngoại.                                                                                                                                            |
| `created_at`        | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                                                                                                                                       |
| `updated_at`        | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                                                                                                                               |

### `tour_media`

Ảnh hoặc video của một chuyến, chờ duyệt, gắn file lưu trữ và có thể gắn xe hoặc sự cố.

Khóa chính: `id`.

| Thuộc tính               | Kiểu                           | Bắt buộc | Nhiệm vụ                                                                                |
| -------------------------- | ------------------------------- | ---------- | ----------------------------------------------------------------------------------------- |
| `id`                     | `uuid`                        | Có        | Khóa chính.                                                                             |
| `activity_id`            | `uuid`                        | Không     | Hoạt động gắn với media. Không có khóa ngoại.                                    |
| `caption`                | `character varying(500)`      | Không     | Chú thích ảnh hoặc video.                                                             |
| `captured_at`            | `timestamp(6) with time zone` | Không     | Thời điểm chụp hoặc quay.                                                            |
| `checkpoint_id`          | `uuid`                        | Không     | Checkpoint gắn với media. Không có khóa ngoại.                                      |
| `created_at`             | `timestamp(6) with time zone` | Có        | Thời điểm tạo bản ghi.                                                               |
| `document_metadata_id`   | `uuid`                        | Có        | File ảnh hoặc video. Không có khóa ngoại.                                           |
| `face_processing_error`  | `character varying(500)`      | Không     | Lỗi nhận diện khuôn mặt, nếu có.                                                   |
| `face_processing_status` | `character varying(32)`       | Có        | Không cần nhận diện, đang xử lý, xong hoặc lỗi.                                  |
| `media_type`             | `character varying(16)`       | Có        | Ảnh hoặc video.                                                                         |
| `rejection_reason`       | `character varying(500)`      | Không     | Lý do từ chối duyệt.                                                                  |
| `reviewed_at`            | `timestamp(6) with time zone` | Không     | Thời điểm duyệt.                                                                      |
| `reviewed_by_account_id` | `uuid`                        | Không     | Tài khoản duyệt media. Không có khóa ngoại.                                        |
| `status`                 | `character varying(32)`       | Có        | Chờ duyệt, đã duyệt, từ chối, ẩn hoặc đã xóa.                                 |
| `tour_id`                | `uuid`                        | Có        | Kế hoạch vận hành của media. Tên cột là tour_id nhưng trỏ tới operation_plans. |
| `updated_at`             | `timestamp(6) with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                       |
| `uploader_account_id`    | `uuid`                        | Có        | Tài khoản tải media lên. Không có khóa ngoại.                                     |
| `uploader_role`          | `character varying(64)`       | Có        | Vai trò người tải lên.                                                               |
| `face_matches`           | `jsonb`                       | Có        | Kết quả khớp khuôn mặt lưu kèm media.                                              |
| `operation_vehicle_id`   | `uuid`                        | Không     | Xe vận hành của media. Không có khóa ngoại.                                        |
| `group_id`               | `uuid`                        | Không     | Nhóm media cũ. Đã được thay bằng xe vận hành.                                   |
| `interactions`           | `jsonb`                       | Có        | Lượt thích và bình luận.                                                            |
| `incident_id`            | `uuid`                        | Không     | Sự cố gắn với media. Không có khóa ngoại.                                         |

### `tour_package_images`

Ảnh minh họa của một gói tour, trong đó một ảnh được đánh dấu là ảnh bìa.

Khóa chính: `id`.

| Thuộc tính              | Kiểu                        | Bắt buộc | Nhiệm vụ                                    |
| ------------------------- | ---------------------------- | ---------- | --------------------------------------------- |
| `id`                    | `uuid`                     | Có        | Khóa chính.                                 |
| `tour_package_id`       | `uuid`                     | Có        | Gói tour của ảnh.                          |
| `document_metadata_id`  | `uuid`                     | Có        | File ảnh.                                    |
| `caption`               | `character varying(500)`   | Không     | Chú thích ảnh gói tour.                   |
| `sort_order`            | `integer`                  | Có        | Thứ tự ảnh.                                |
| `is_cover`              | `boolean`                  | Có        | Ảnh bìa. Mỗi gói chỉ có một ảnh bìa. |
| `created_by_account_id` | `uuid`                     | Có        | Tài khoản tải ảnh gói tour.              |
| `created_at`            | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                   |
| `updated_at`            | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.           |

### `tour_package_itinerary_item`

Một chặng trong lịch trình mẫu của gói tour: ngày thứ N, giờ trong ngày, đón, trả hoặc hoạt động.

Khóa chính: `id`.

| Thuộc tính        | Kiểu                           | Bắt buộc | Nhiệm vụ                                                                                       |
| ------------------- | ------------------------------- | ---------- | ------------------------------------------------------------------------------------------------ |
| `id`              | `uuid`                        | Có        | Khóa chính.                                                                                    |
| `created_at`      | `timestamp(6) with time zone` | Có        | Thời điểm tạo bản ghi.                                                                      |
| `updated_at`      | `timestamp(6) with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                              |
| `activity_id`     | `uuid`                        | Không     | Hoạt động catalog của chặng thường.                                                       |
| `tour_package_id` | `uuid`                        | Có        | Gói tour của chặng.                                                                           |
| `kind`            | `character varying(20)`       | Có        | Chặng thường, điểm đón hoặc điểm trả. Chặng thường bắt buộc có hoạt động.    |
| `title`           | `character varying(200)`      | Không     | Tiêu đề chặng khi không lấy từ hoạt động catalog.                                      |
| `description`     | `text`                        | Không     | Mô tả chặng.                                                                                  |
| `sort_order`      | `integer`                     | Có        | Thứ tự trong ngày.                                                                            |
| `day_no`          | `integer`                     | Có        | Ngày thứ N trong gói, bắt đầu từ 1. Ghép với ngày trường muốn đi khi sinh booking. |
| `time_of_day`     | `time without time zone`      | Có        | Giờ trong ngày, không kèm ngày. Khi sinh lịch cụ thể thì tính theo giờ Việt Nam.     |

### `tour_packages`

Gói tour bán ra: giá, sức chứa, thời lượng, khối lớp và trạng thái xuất bản.

Khóa chính: `id`.

| Thuộc tính                    | Kiểu                           | Bắt buộc | Nhiệm vụ                                                         |
| ------------------------------- | ------------------------------- | ---------- | ------------------------------------------------------------------ |
| `id`                          | `uuid`                        | Có        | Khóa chính.                                                      |
| `base_price`                  | `numeric(14,2)`               | Không     | Giá cơ bản.                                                     |
| `created_at`                  | `timestamp(6) with time zone` | Có        | Thời điểm tạo bản ghi.                                        |
| `created_by_staff_profile_id` | `uuid`                        | Có        | Hồ sơ nhân viên tạo gói. Không có khóa ngoại.            |
| `description`                 | `text`                        | Không     | Mô tả gói.                                                      |
| `duration_days`               | `integer`                     | Không     | Số ngày của gói.                                               |
| `max_capacity`                | `integer`                     | Không     | Sức chứa tối đa.                                               |
| `min_capacity`                | `integer`                     | Không     | Sĩ số tối thiểu.                                               |
| `name`                        | `character varying(200)`      | Có        | Tên gói.                                                         |
| `status`                      | `character varying(20)`       | Có        | Nháp, đã xuất bản, lưu trữ hoặc ngừng.                    |
| `target_grade`                | `character varying(100)`      | Không     | Khối lớp phù hợp.                                              |
| `updated_at`                  | `timestamp(6) with time zone` | Có        | Thời điểm cập nhật gần nhất.                                |
| `updated_by_staff_profile_id` | `uuid`                        | Không     | Hồ sơ nhân viên sửa gói gần nhất. Không có khóa ngoại. |
| `tags`                        | `text[]`                      | Có        | Nhãn phân loại.                                                 |
| `name_i18n`                   | `jsonb`                       | Không     | Tên theo từng ngôn ngữ.                                        |
| `target_grade_i18n`           | `jsonb`                       | Không     | Khối lớp theo từng ngôn ngữ.                                  |
| `description_i18n`            | `jsonb`                       | Không     | Mô tả theo từng ngôn ngữ.                                     |

### `tour_settlements`

Quyết toán cuối chuyến, một bản cho mỗi kế hoạch: số hợp đồng, số thực tế và số xuất hóa đơn.

Khóa chính: `id`.

| Thuộc tính          | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                              |
| --------------------- | ---------------------------- | ---------- | --------------------------------------------------------------------------------------- |
| `id`                | `uuid`                     | Có        | Khóa chính.                                                                           |
| `operation_plan_id` | `uuid`                     | Có        | Kế hoạch được quyết toán. Duy nhất, nên mỗi kế hoạch có một quyết toán. |
| `booking_id`        | `uuid`                     | Có        | Booking của quyết toán.                                                              |
| `contract_id`       | `uuid`                     | Không     | Hợp đồng làm căn cứ quyết toán.                                                 |
| `contracted`        | `jsonb`                    | Có        | Số liệu theo hợp đồng.                                                             |
| `actual`            | `jsonb`                    | Có        | Số liệu thực tế sau chuyến.                                                        |
| `billed`            | `jsonb`                    | Có        | Số liệu xuất hóa đơn.                                                             |
| `status`            | `character varying(24)`    | Có        | Nháp hoặc các bước chốt quyết toán.                                             |
| `outcome`           | `character varying(32)`    | Có        | Kết quả đối chiếu, mặc định đang chờ.                                         |
| `note`              | `character varying(3000)`  | Không     | Ghi chú quyết toán.                                                                  |
| `confirmed_by`      | `uuid`                     | Không     | Tài khoản chốt quyết toán. Không có khóa ngoại.                                |
| `confirmed_at`      | `timestamp with time zone` | Không     | Thời điểm chốt.                                                                     |
| `created_at`        | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                             |
| `updated_at`        | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                     |
| `appendix_html`     | `text`                     | Không     | Phụ lục quyết toán dạng HTML.                                                      |

### `tracking_alerts`

Cảnh báo theo dõi live: mất GPS, pin yếu, ghi đè khoảng trống GPS, vào hoặc ra vùng checkpoint.

Khóa chính: `id`.

| Thuộc tính                   | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                                         |
| ------------------------------ | ---------------------------- | ---------- | -------------------------------------------------------------------------------------------------- |
| `id`                         | `uuid`                     | Có        | Khóa chính.                                                                                      |
| `operation_plan_id`          | `uuid`                     | Có        | Kế hoạch phát sinh cảnh báo.                                                                  |
| `alert_type`                 | `character varying(40)`    | Có        | Loại cảnh báo: pin yếu, mất GPS, ghi đè khoảng trống GPS, vào vùng hoặc ra vùng.      |
| `severity`                   | `character varying(20)`    | Có        | Mức thông tin, cảnh báo hoặc nghiêm trọng.                                                  |
| `status`                     | `character varying(20)`    | Có        | Đang mở, đã xác nhận, đã xử lý hoặc bị nén.                                           |
| `dedupe_key`                 | `character varying(240)`   | Có        | Khóa gộp cảnh báo trùng. Chỉ một cảnh báo đang mở hoặc đã xác nhận cho mỗi khóa. |
| `title`                      | `character varying(200)`   | Có        | Tiêu đề cảnh báo.                                                                             |
| `message`                    | `character varying(1000)`  | Có        | Nội dung cảnh báo.                                                                              |
| `evidence`                   | `jsonb`                    | Có        | Bằng chứng kèm cảnh báo.                                                                      |
| `first_occurred_at`          | `timestamp with time zone` | Có        | Lần đầu xảy ra.                                                                                |
| `last_occurred_at`           | `timestamp with time zone` | Có        | Lần xảy ra gần nhất.                                                                           |
| `acknowledged_by_account_id` | `uuid`                     | Không     | Tài khoản xác nhận đã thấy cảnh báo.                                                      |
| `acknowledged_at`            | `timestamp with time zone` | Không     | Thời điểm xác nhận đã thấy.                                                                |
| `resolved_by_account_id`     | `uuid`                     | Không     | Tài khoản đánh dấu đã xử lý.                                                              |
| `resolved_at`                | `timestamp with time zone` | Không     | Thời điểm xử lý xong.                                                                         |
| `resolution_note`            | `character varying(1000)`  | Không     | Ghi chú khi xử lý xong.                                                                         |
| `escalation_level`           | `integer`                  | Có        | Bậc leo thang hiện tại.                                                                         |
| `next_escalation_at`         | `timestamp with time zone` | Không     | Thời điểm leo thang tiếp theo.                                                                 |
| `created_at`                 | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                                        |
| `updated_at`                 | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                                |
| `tour_guide_id`              | `uuid`                     | Không     | Hướng dẫn viên liên quan. Không có khóa ngoại.                                            |

### `trip_field_grants`

Quyền hiện trường cấp cho người lớn đi cùng: phạm vi xe, năng lực thao tác và thời hạn.

Khóa chính: `id`.

| Thuộc tính             | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                                                     |
| ------------------------ | ---------------------------- | ---------- | -------------------------------------------------------------------------------------------------------------- |
| `id`                   | `uuid`                     | Có        | Khóa chính.                                                                                                  |
| `account_id`           | `uuid`                     | Có        | Tài khoản được cấp quyền hiện trường.                                                                |
| `operation_plan_id`    | `uuid`                     | Có        | Kế hoạch áp dụng quyền.                                                                                   |
| `accompanying_id`      | `uuid`                     | Có        | Người lớn đi cùng được cấp quyền.                                                                    |
| `participant_role`     | `character varying(40)`    | Có        | Vai trò người được cấp quyền trên chuyến.                                                            |
| `operation_vehicle_id` | `uuid`                     | Không     | Xe trong phạm vi quyền, nếu phạm vi là một xe.                                                           |
| `vehicle_scope`        | `character varying(20)`    | Có        | Chỉ xe được gán, hoặc toàn bộ kế hoạch.                                                              |
| `capabilities`         | `jsonb`                    | Có        | Các thao tác được phép.                                                                                  |
| `status`               | `character varying(20)`    | Có        | Đang hiệu lực, hết hạn hoặc đã thu hồi. Mỗi người đi cùng chỉ có một quyền đang hiệu lực. |
| `starts_at`            | `timestamp with time zone` | Có        | Thời điểm quyền bắt đầu.                                                                                |
| `expires_at`           | `timestamp with time zone` | Có        | Thời điểm quyền hết hạn.                                                                                 |
| `invitation_id`        | `uuid`                     | Không     | Lời mời đã dẫn tới quyền này.                                                                          |
| `created_at`           | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                                                    |
| `updated_at`           | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                                            |

### `user_profiles`

Hồ sơ nghiệp vụ của tài khoản theo từng vai trò (sales, đại diện trường, hướng dẫn viên, phụ huynh).

Khóa chính: `id`.

| Thuộc tính              | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                                              |
| ------------------------- | ---------------------------- | ---------- | ------------------------------------------------------------------------------------------------------- |
| `id`                    | `uuid`                     | Có        | Khóa chính.                                                                                           |
| `account_id`            | `uuid`                     | Không     | Tài khoản của hồ sơ. Có thể trống với hồ sơ chưa gắn đăng nhập.                         |
| `role_type`             | `character varying(40)`    | Có        | Loại hồ sơ nghiệp vụ. Một tài khoản chỉ có một hồ sơ cho mỗi loại.                       |
| `school_id`             | `uuid`                     | Không     | Trường của hồ sơ, với đại diện trường hoặc giáo viên.                                     |
| `contact_email`         | `character varying(254)`   | Không     | Email liên hệ của hồ sơ.                                                                           |
| `contact_phone`         | `character varying(20)`    | Không     | Điện thoại liên hệ của hồ sơ.                                                                   |
| `department`            | `character varying(150)`   | Không     | Phòng ban.                                                                                             |
| `full_name`             | `character varying(150)`   | Không     | Họ tên trên hồ sơ nghiệp vụ.                                                                     |
| `position_title`        | `character varying(150)`   | Không     | Chức danh.                                                                                             |
| `participation_reason`  | `character varying(1000)`  | Không     | Lý do tham gia, dùng cho một số vai trò.                                                           |
| `created_by_account_id` | `uuid`                     | Không     | Tài khoản tạo hồ sơ. Không có khóa ngoại.                                                      |
| `guide_code`            | `character varying(20)`    | Không     | Mã hướng dẫn viên. Duy nhất khi có giá trị. Sinh từ sequence tour_guide_code_seq.             |
| `license_url`           | `character varying(500)`   | Không     | Đường dẫn giấy phép hướng dẫn viên.                                                           |
| `status`                | `character varying(20)`    | Không     | Trạng thái hồ sơ.                                                                                   |
| `attrs`                 | `jsonb`                    | Có        | Thuộc tính mở rộng theo vai trò.                                                                   |
| `created_at`            | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                                             |
| `updated_at`            | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                                     |
| `last_assigned_at`      | `timestamp with time zone` | Không     | Lần gần nhất sales này được gán booking, dùng để chia đều khi nhiều người cùng lượt. |

### `vehicle_journeys`

Hành trình thực tế của một xe trong ngày chạy: rời bến, đến điểm và hoàn thành.

Khóa chính: `id`.

| Thuộc tính                | Kiểu                        | Bắt buộc | Nhiệm vụ                                                                                                                                                    |
| --------------------------- | ---------------------------- | ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `id`                      | `uuid`                     | Có        | Khóa chính.                                                                                                                                                 |
| `operation_plan_id`       | `uuid`                     | Có        | Kế hoạch của hành trình.                                                                                                                                 |
| `operation_vehicle_id`    | `uuid`                     | Có        | Xe đang chạy hành trình.                                                                                                                                  |
| `service_date`            | `date`                     | Có        | Ngày chạy của hành trình.                                                                                                                                |
| `status`                  | `character varying(30)`    | Có        | Sẵn sàng, đang lên xe, đang di chuyển, đang ở checkpoint, đã đến, hoàn thành hoặc hủy. Mỗi xe chỉ có một hành trình chưa hoàn thành. |
| `departed_at`             | `timestamp with time zone` | Không     | Thời điểm xuất phát.                                                                                                                                     |
| `arrived_at`              | `timestamp with time zone` | Không     | Thời điểm đến.                                                                                                                                           |
| `completed_at`            | `timestamp with time zone` | Không     | Thời điểm hoàn thành hành trình.                                                                                                                       |
| `started_by_account_id`   | `uuid`                     | Không     | Tài khoản bắt đầu hành trình.                                                                                                                          |
| `completed_by_account_id` | `uuid`                     | Không     | Tài khoản kết thúc hành trình.                                                                                                                          |
| `version`                 | `bigint`                   | Có        | Khóa lạc quan khi nhiều tiến trình cập nhật cùng hành trình.                                                                                        |
| `created_at`              | `timestamp with time zone` | Có        | Thời điểm tạo bản ghi.                                                                                                                                   |
| `updated_at`              | `timestamp with time zone` | Có        | Thời điểm cập nhật gần nhất.                                                                                                                           |

## Quan hệ

Chiều đọc: một bản ghi phía một gắn với số bản ghi phía nhiều. Khóa ngoại luôn nằm ở phía nhiều, trừ quan hệ một-một dùng chung khóa chính.

### Một-một

Một-một có điều kiện, không siết mọi dòng:

- `booking_versions` với `contracts`: chỉ một hợp đồng đang ở trạng thái nháp, chờ duyệt, được ký hoặc đã ký cho mỗi phiên bản đề xuất (`idx_contracts_one_active_per_version`).
- `booking_roster_accompanying` với `trip_field_grants`: mỗi người đi cùng chỉ có một quyền hiện trường đang hiệu lực (`uq_trip_field_grants_active_accompanying`).
- `bookings` với `tour_cancellations`: mỗi booking chỉ có một yêu cầu hủy đang mở và một lần hủy đã thực hiện.
- `operation_vehicles` với `vehicle_journeys`: mỗi xe chỉ có một hành trình chưa hoàn thành.
- `tour_packages` với `tour_package_images`: mỗi gói chỉ có một ảnh đang là ảnh bìa.
- `booking_roster_students` với `face_embedding`: mỗi học sinh chỉ có một vector chính đang hoạt động cho mỗi nguồn mô hình.

### Một-nhiều

Một bản ghi bảng cha có nhiều bản ghi bảng con. Cột khóa ngoại nằm ở bảng con. Hai dòng của một bảng nối nhiều-nhiều cũng xuất hiện ở đây, vì mỗi phía là một cha với nhiều dòng nối.

| Một                            | Nhiều                                          | Khóa ngoại                                                       | Khi xóa phía một |
| ------------------------------- | ----------------------------------------------- | ------------------------------------------------------------------ | ------------------- |
| `accounts`                    | `account_roles`                               | `account_id` → `accounts.id`                                  | CASCADE             |
| `roles`                       | `account_roles`                               | `role_id` → `roles.id`                                        | CASCADE             |
| `destinations`                | `activity_templates`                          | `destination_id` → `destinations.id`                          | NO ACTION           |
| `accounts`                    | `ai_conversation`                             | `account_id` → `accounts.id`                                  | SET NULL            |
| `document_metadata`           | `ai_knowledge_chunk`                          | `document_metadata_id` → `document_metadata.id`               | NO ACTION           |
| `ai_conversation`             | `ai_message`                                  | `conversation_id` → `ai_conversation.id`                      | CASCADE             |
| `accounts`                    | `attendance_records`                          | `overridden_by` → `accounts.id`                               | NO ACTION           |
| `attendance_sessions`         | `attendance_records`                          | `session_id` → `attendance_sessions.id`                       | CASCADE             |
| `operation_checkpoints`       | `attendance_records`                          | `checkpoint_id` → `operation_checkpoints.id`                  | SET NULL            |
| `accounts`                    | `attendance_sessions`                         | `closed_by` → `accounts.id`                                   | NO ACTION           |
| `operation_vehicles`          | `attendance_sessions`                         | `operation_vehicle_id` → `operation_vehicles.id`              | NO ACTION           |
| `accounts`                    | `attendance_sessions`                         | `started_by` → `accounts.id`                                  | NO ACTION           |
| `operation_checkpoints`       | `attendance_sessions`                         | `operation_checkpoint_id` → `operation_checkpoints.id`        | SET NULL            |
| `operation_plan_items`        | `attendance_sessions`                         | `operation_plan_item_id` → `operation_plan_items.id`          | RESTRICT            |
| `accounts`                    | `audit_logs`                                  | `actor_account_id` → `accounts.id`                            | SET NULL            |
| `operation_plans`             | `authorization_records`                       | `operation_plan_id` → `operation_plans.id`                    | CASCADE             |
| `booking_roster_students`     | `authorization_records`                       | `roster_student_id` → `booking_roster_students.id`            | CASCADE             |
| `accounts`                    | `blog_posts`                                  | `author_id` → `accounts.id`                                   | NO ACTION           |
| `accounts`                    | `booking_roster_accompanying`                 | `account_id` → `accounts.id`                                  | SET NULL            |
| `roster_import_batches`       | `booking_roster_accompanying`                 | `import_batch_id` → `roster_import_batches.id`                | NO ACTION           |
| `operation_plans`             | `booking_roster_accompanying`                 | `operation_plan_id` → `operation_plans.id`                    | CASCADE             |
| `schools`                     | `booking_roster_accompanying`                 | `school_id` → `schools.id`                                    | CASCADE             |
| `user_profiles`               | `booking_roster_accompanying`                 | `user_profile_id` → `user_profiles.id`                        | SET NULL            |
| `operation_vehicles`          | `booking_roster_accompanying`                 | `operation_vehicle_id` → `operation_vehicles.id`              | SET NULL            |
| `document_metadata`           | `booking_roster_students`                     | `profile_image_document_metadata_id` → `document_metadata.id` | NO ACTION           |
| `roster_import_batches`       | `booking_roster_students`                     | `import_batch_id` → `roster_import_batches.id`                | NO ACTION           |
| `operation_plans`             | `booking_roster_students`                     | `operation_plan_id` → `operation_plans.id`                    | CASCADE             |
| `schools`                     | `booking_roster_students`                     | `school_id` → `schools.id`                                    | NO ACTION           |
| `bookings`                    | `booking_versions`                            | `booking_id` → `bookings.id`                                  | NO ACTION           |
| `booking_versions`            | `contracts`                                   | `booking_version_id` → `booking_versions.id`                  | NO ACTION           |
| `contract_templates`          | `contracts`                                   | `contract_template_id` → `contract_templates.id`              | NO ACTION           |
| `accounts`                    | `data_anonymization_requests`                 | `requester_account_id` → `accounts.id`                        | NO ACTION           |
| `accounts`                    | `data_anonymization_requests`                 | `target_account_id` → `accounts.id`                           | NO ACTION           |
| `accounts`                    | `device_tokens`                               | `account_id` → `accounts.id`                                  | CASCADE             |
| `booking_roster_students`     | `face_embedding`                              | `roster_student_id` → `booking_roster_students.id`            | CASCADE             |
| `operation_plans`             | `incident_reports`                            | `operation_plan_id` → `operation_plans.id`                    | NO ACTION           |
| `accounts`                    | `incident_reports`                            | `acknowledged_by` → `accounts.id`                             | SET NULL            |
| `operation_checkpoints`       | `incident_reports`                            | `last_checkpoint_id` → `operation_checkpoints.id`             | SET NULL            |
| `accounts`                    | `incident_reports`                            | `reporter_id` → `accounts.id`                                 | SET NULL            |
| `accounts`                    | `incident_reports`                            | `resolved_by` → `accounts.id`                                 | SET NULL            |
| `bookings`                    | `incident_reports`                            | `tour_id` → `bookings.id`                                     | CASCADE             |
| `tour_media`                  | `media_face_matches`                          | `media_id` → `tour_media.id`                                  | CASCADE             |
| `booking_roster_students`     | `media_face_matches`                          | `student_id` → `booking_roster_students.id`                   | SET NULL            |
| `accounts`                    | `notification_recipients`                     | `account_id` → `accounts.id`                                  | CASCADE             |
| `notifications`               | `notification_recipients`                     | `notification_id` → `notifications.id`                        | CASCADE             |
| `accounts`                    | `operation_checkpoint_events`                 | `actor_account_id` → `accounts.id`                            | NO ACTION           |
| `operation_checkpoints`       | `operation_checkpoint_events`                 | `checkpoint_id` → `operation_checkpoints.id`                  | CASCADE             |
| `vehicle_journeys`            | `operation_checkpoint_events`                 | `journey_id` → `vehicle_journeys.id`                          | NO ACTION           |
| `telemetry_events`            | `operation_checkpoint_events`                 | `telemetry_event_id` → `telemetry_events.id`                  | NO ACTION           |
| `activity_templates`          | `operation_checkpoints`                       | `activity_id` → `activity_templates.id`                       | SET NULL            |
| `operation_plans`             | `operation_checkpoints`                       | `operation_plan_id` → `operation_plans.id`                    | CASCADE             |
| `operation_vehicles`          | `operation_plan_items`                        | `operation_vehicle_id` → `operation_vehicles.id`              | NO ACTION           |
| `operation_checkpoints`       | `operation_plan_items`                        | `anchor_checkpoint_id` → `operation_checkpoints.id`           | SET NULL            |
| `operation_plans`             | `operation_plan_items`                        | `operation_plan_id` → `operation_plans.id`                    | CASCADE             |
| `accounts`                    | `operation_vehicle_rosters`                   | `assigned_by_account_id` → `accounts.id`                      | NO ACTION           |
| `operation_plans`             | `operation_vehicle_rosters`                   | `operation_plan_id` → `operation_plans.id`                    | NO ACTION           |
| `booking_roster_students`     | `operation_vehicle_rosters`                   | `roster_student_id` → `booking_roster_students.id`            | NO ACTION           |
| `user_profiles`               | `operation_vehicles`                          | `tour_guide_profile_id` → `user_profiles.id`                  | SET NULL            |
| `operation_plans`             | `operation_vehicles`                          | `operation_plan_id` → `operation_plans.id`                    | CASCADE             |
| `accounts`                    | `parent_invitations`                          | `account_id` → `accounts.id`                                  | NO ACTION           |
| `accounts`                    | `parent_invitations`                          | `invited_by_account_id` → `accounts.id`                       | NO ACTION           |
| `operation_plans`             | `parent_invitations`                          | `operation_plan_id` → `operation_plans.id`                    | NO ACTION           |
| `user_profiles`               | `parent_invitations`                          | `parent_profile_id` → `user_profiles.id`                      | NO ACTION           |
| `booking_roster_accompanying` | `parent_links`                                | `roster_accompanying_id` → `booking_roster_accompanying.id`   | SET NULL            |
| `user_profiles`               | `parent_links`                                | `parent_profile_id` → `user_profiles.id`                      | CASCADE             |
| `bookings`                    | `roster_import_batches`                       | `booking_id` → `bookings.id`                                  | NO ACTION           |
| `schools`                     | `roster_import_batches`                       | `school_id` → `schools.id`                                    | NO ACTION           |
| `accounts`                    | `roster_import_batches`                       | `uploaded_by_account_id` → `accounts.id`                      | SET NULL            |
| `user_profiles`               | `school_representative_registration_requests` | `profile_id` → `user_profiles.id`                             | NO ACTION           |
| `schools`                     | `school_representative_registration_requests` | `school_id` → `schools.id`                                    | NO ACTION           |
| `accounts`                    | `school_representative_registration_requests` | `account_id` → `accounts.id`                                  | NO ACTION           |
| `operation_vehicles`          | `telemetry_events`                            | `operation_vehicle_id` → `operation_vehicles.id`              | SET NULL            |
| `bookings`                    | `tour_cancellations`                          | `booking_id` → `bookings.id`                                  | NO ACTION           |
| `contracts`                   | `tour_cancellations`                          | `contract_id` → `contracts.id`                                | NO ACTION           |
| `operation_plans`             | `tour_cancellations`                          | `operation_plan_id` → `operation_plans.id`                    | NO ACTION           |
| `operation_plans`             | `tour_media`                                  | `tour_id` → `operation_plans.id`                              | NO ACTION           |
| `accounts`                    | `tour_package_images`                         | `created_by_account_id` → `accounts.id`                       | NO ACTION           |
| `document_metadata`           | `tour_package_images`                         | `document_metadata_id` → `document_metadata.id`               | NO ACTION           |
| `tour_packages`               | `tour_package_images`                         | `tour_package_id` → `tour_packages.id`                        | CASCADE             |
| `activity_templates`          | `tour_package_itinerary_item`                 | `activity_id` → `activity_templates.id`                       | NO ACTION           |
| `tour_packages`               | `tour_package_itinerary_item`                 | `tour_package_id` → `tour_packages.id`                        | NO ACTION           |
| `accounts`                    | `tracking_alerts`                             | `acknowledged_by_account_id` → `accounts.id`                  | NO ACTION           |
| `operation_plans`             | `tracking_alerts`                             | `operation_plan_id` → `operation_plans.id`                    | NO ACTION           |
| `accounts`                    | `tracking_alerts`                             | `resolved_by_account_id` → `accounts.id`                      | NO ACTION           |
| `booking_roster_accompanying` | `trip_field_grants`                           | `accompanying_id` → `booking_roster_accompanying.id`          | NO ACTION           |
| `accounts`                    | `trip_field_grants`                           | `account_id` → `accounts.id`                                  | NO ACTION           |
| `parent_invitations`          | `trip_field_grants`                           | `invitation_id` → `parent_invitations.id`                     | NO ACTION           |
| `operation_plans`             | `trip_field_grants`                           | `operation_plan_id` → `operation_plans.id`                    | NO ACTION           |
| `operation_vehicles`          | `trip_field_grants`                           | `operation_vehicle_id` → `operation_vehicles.id`              | NO ACTION           |
| `accounts`                    | `user_profiles`                               | `account_id` → `accounts.id`                                  | NO ACTION           |
| `accounts`                    | `vehicle_journeys`                            | `completed_by_account_id` → `accounts.id`                     | NO ACTION           |
| `operation_plans`             | `vehicle_journeys`                            | `operation_plan_id` → `operation_plans.id`                    | NO ACTION           |
| `accounts`                    | `vehicle_journeys`                            | `started_by_account_id` → `accounts.id`                       | NO ACTION           |
| `operation_vehicles`          | `vehicle_journeys`                            | `operation_vehicle_id` → `operation_vehicles.id`              | CASCADE             |

### Nhiều-nhiều

| Thực thể                     | Thực thể                  | Bảng nối                  | Cách nhận biết                                                                                                                                                    |
| ------------------------------ | --------------------------- | --------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `accounts`                   | `roles`                   | `account_roles`           | Khóa chính gồm đúng hai khóa ngoại`account_id` và `role_id`.                                                                                             |
| `notifications`              | `accounts`                | `notification_recipients` | Có khóa chính riêng, kèm UNIQUE (`notification_id`, `account_id`) và trạng thái gửi, thời điểm đọc.                                                |
| `tour_media`                 | `booking_roster_students` | `media_face_matches`      | Một media khớp nhiều học sinh, một học sinh xuất hiện trong nhiều media.`student_id` được phép trống khi không nhận ra khuôn mặt.                |
| `user_profiles` (phụ huynh) | `booking_roster_students` | `parent_links`            | Với`link_type = CHILD`, một phụ huynh liên kết nhiều học sinh và một học sinh có nhiều phụ huynh. Bảng còn giữ liên kết theo chuyến (`TRIP`). |

`operation_vehicle_rosters` không phải nhiều-nhiều đồng thời: ràng buộc `uq_active_vehicle_roster_student` bảo đảm mỗi học sinh đang hiệu lực chỉ thuộc một xe của kế hoạch. Đó là quan hệ một xe — nhiều học sinh, có lịch sử gỡ gán.
