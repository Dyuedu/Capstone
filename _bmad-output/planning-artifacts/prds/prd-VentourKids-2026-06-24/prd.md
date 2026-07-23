---
title: VentourKids - Kids' Tour Booking and Monitoring System (KTBMS)
created: 2026-06-24
updated: 2026-06-24
status: draft
---
# PRD: VentourKids (KTBMS)

## 0. Mục đích Tài liệu

Tài liệu PRD này dành cho Product Manager, kiến trúc sư hệ thống, UX, và đội phát triển AI Agent. Nó mô tả yêu cầu nghiệp vụ cho một hệ thống đặt tour và giám sát tour trẻ em theo mô hình school-led, với trọng tâm là an toàn vận hành, khả năng quan sát của phụ huynh, và khả năng điều phối của đội tour.

PRD này ưu tiên:

1. Làm rõ MVP khả thi cho capstone implementation.
2. Khóa business rule và quyền truy cập cho dữ liệu nhạy cảm.
3. Mô tả hệ thống như một công cụ hỗ trợ vận hành an toàn, không thay thế quyết định của con người hoặc dịch vụ khẩn cấp.

---

## 1. Tầm nhìn (Vision)

VentourKids là hệ thống school-led kids' tour booking and monitoring, nơi trường học là bên khởi tạo và xác nhận nhu cầu tour, công ty tour là bên vận hành, và phụ huynh là bên theo dõi read-only đối với hành trình của con mình.

Hệ thống giải quyết ba vấn đề cốt lõi:

1. Đảm bảo an toàn cho học sinh thông qua điểm danh bằng khuôn mặt, headcount thủ công, theo dõi vị trí phương tiện, và quy trình xử lý sự cố.
2. Minh bạch hóa thông tin cho phụ huynh bằng trạng thái tour, checkpoint, media đã được duyệt, và cảnh báo liên quan.
3. Giảm ma sát vận hành cho công ty tour từ lúc nhận booking từ trường, quản lý roster, lập operation plan, đến đóng tour và lưu trữ hồ sơ.

VentourKids không phải marketplace công khai cho phụ huynh mua từng chỗ. School Representative là người đại diện trường xác nhận booking. Hệ thống hỗ trợ safety operations nhưng không thay thế headcount của con người, quyết định tại hiện trường, hoặc dịch vụ cấp cứu/chính quyền.

---

## 2. Đối tượng người dùng

### 2.1 Jobs To Be Done

- **Phụ huynh:** Muốn biết con mình đang ở đâu ở cấp độ phù hợp, đã được điểm danh chưa, có sự cố gì không, và có media nào được phép xem.
- **Giáo viên / School Supervisor:** Muốn giám sát học sinh thuộc lớp/nhóm phụ trách, hỗ trợ face enrollment, xác nhận headcount, và nhận thông tin sự cố liên quan.
- **School Representative:** Muốn tạo và xác nhận booking ở cấp trường, quản lý roster, nộp/xem tài liệu liên quan, và yêu cầu rà soát media khi cần.
- **Sales Staff:** Muốn tiếp nhận nhu cầu, lập proposal, theo dõi hợp đồng và tình trạng thanh toán nội bộ để chốt booking.
- **Tour Operator Staff:** Muốn lập operation plan, phân xe, gán tracker, phân công guide, chuẩn bị checklist và policy-ready tour.
- **Tour Guide:** Muốn điểm danh nhanh, thay tracker khi cần, cập nhật checkpoint, báo cáo sự cố, và làm việc được trong điều kiện mạng yếu.
- **Tour Manager:** Muốn theo dõi tour đang hoạt động, xử lý escalation, xác nhận thay tracker, quyết định liên quan tới livestream/media nhạy cảm, và đóng tour.
- **Admin:** Muốn quản lý tài khoản, phân quyền, policy, data governance, audit log, và cấu hình ngưỡng vận hành.

### 2.2 Non-Users (v1)

- Phụ huynh không thể tự mua tour cá nhân hoặc đặt từng suất tour.
- Guest chỉ xem thông tin công khai, không tạo booking.
- GPS/LBS không theo dõi toàn bộ nhóm học sinh như một thực thể riêng; lớp theo dõi mặc định là phương tiện.

### 2.3 Key User Journeys

- **UJ-1. Chị Lan đặt tour cho trường mẫu giáo Hoa Sen.**
  - **Persona + context:** Chị Lan là School Representative, cần tổ chức chuyến tham quan cho 120 học sinh.
  - **Entry state:** Đã đăng nhập web portal.
  - **Path:** Tạo booking request → Nhận proposal từ Sales → Xác nhận điều kiện thương mại → Upload roster → Kiểm tra authorization records → Duyệt operation plan.
  - **Climax:** Trường xác nhận operation plan đầy đủ xe, guide, checkpoint, và tài liệu liên quan.
  - **Resolution:** Booking được khóa ở trạng thái ready-for-tour; giáo viên và guide nhận được thông tin tour cần thiết.

- **UJ-2. Anh Minh, hướng dẫn viên, điểm danh học sinh tại checkpoint Bảo tàng Lịch sử.**
  - **Persona + context:** Anh Minh phụ trách một tour group gồm 30 học sinh.
  - **Entry state:** Đã đăng nhập mobile app, tour đang active, checkpoint hiện tại đã mở.
  - **Path:** Mở attendance session → Chụp khuôn mặt nhóm → Xem kết quả match → Xác nhận face attendance → Bổ sung headcount thủ công → Override các trường hợp cần chỉnh.
  - **Climax:** Checkpoint chỉ hoàn tất khi attendance và manual headcount đã được xác nhận.
  - **Resolution:** Kết quả được lưu tại thiết bị hoặc đồng bộ lên server, phụ huynh thấy trạng thái cập nhật sau khi sync thành công.

- **UJ-3. Chị Hà, phụ huynh, theo dõi con trong suốt chuyến đi.**
  - **Persona + context:** Chị Hà ở nhà, con trai đang tham gia tour do trường tổ chức.
  - **Entry state:** Đã link tài khoản với hồ sơ con.
  - **Path:** Mở parent app → Xem checkpoint gần nhất → Xem vị trí phương tiện → Xem attendance status → Xem media đã duyệt → Xem livestream nếu tour được bật.
  - **Climax:** Chị Hà thấy con đã được ghi nhận an toàn tại checkpoint gần nhất, kèm thời điểm cập nhật cụ thể.
  - **Resolution:** Sau tour, chị Hà chỉ xem lại dữ liệu còn trong retention window và được phép theo authorization.

- **UJ-4. Anh Quang, Tour Manager, xử lý escalation học sinh mất liên lạc.**
  - **Persona + context:** Anh Quang đang trực vận hành nhiều tour cùng lúc.
  - **Entry state:** Nhận incident severity cao từ guide.
  - **Path:** Mở incident center → Xem last checkpoint, attendance status, vị trí tracker/xe gần nhất, danh sách người liên quan → Liên hệ guide/teacher → Cập nhật escalation state → Quyết định tiếp tục xử lý nội bộ hay liên hệ lực lượng hỗ trợ ngoài hệ thống.
  - **Climax:** Anh Quang xác nhận hướng xử lý và ghi lại quyết định vận hành vào incident log.
  - **Resolution:** Incident được resolve hoặc chuyển sang xử lý ngoài hệ thống; VentourKids giữ vai trò ghi nhận và điều phối thông tin.

- **UJ-5. Anh Minh thay tracker ngoài hiện trường.**
  - **Persona + context:** Tracker của xe hoặc selected student bị hết pin hoặc mất tín hiệu.
  - **Entry state:** Guide đang ở hiện trường, mạng có thể yếu.
  - **Path:** Scan QR tracker mới → Chọn target thay thế → Nhập lý do replacement → Chụp evidence nếu cần → Lưu cục bộ nếu offline → Gửi Tour Manager xác nhận khi có kết nối.
  - **Climax:** Hệ thống đánh dấu tracker cũ là `Replaced`, tracker mới là `Active`, và giữ `Last Known Location` của thiết bị cũ.
  - **Resolution:** Assignment history được lưu đầy đủ; parent chỉ thấy location hợp lệ sau khi assignment mới có hiệu lực.

- **UJ-6. Chị Lan yêu cầu rà soát và gỡ media nhóm.**
  - **Persona + context:** School Representative nhận được phản hồi từ phụ huynh về một ảnh nhóm.
  - **Entry state:** Đã đăng nhập web portal, có quyền trên booking liên quan.
  - **Path:** Mở media review request → Chọn ảnh/video → Nêu lý do → Gửi yêu cầu rà soát/gỡ → Theo dõi trạng thái xử lý.
  - **Climax:** Tour Manager hoặc Admin quyết định giữ, ẩn tạm, che mờ, hoặc gỡ media theo policy.
  - **Resolution:** Hệ thống lưu audit log và cập nhật visibility của media.

- **UJ-7. Anh Tùng, phụ huynh, yêu cầu rà soát media nhóm có con mình.**
  - **Persona + context:** Anh Tùng thấy ảnh nhóm đã được duyệt nhưng muốn rà soát thêm.
  - **Entry state:** Đã đăng nhập parent app và truy cập media hợp lệ.
  - **Path:** Chọn media → Gửi request review → Chờ phản hồi từ trường/đơn vị vận hành.
  - **Climax:** Request được ghi nhận nhưng không tự động gỡ media ngay; quyết định thuộc Tour Manager/Admin theo policy.
  - **Resolution:** Parent thấy trạng thái yêu cầu và kết quả xử lý.

- **UJ-8. Chị Mai, Admin, kiểm tra policy và audit log.**
  - **Persona + context:** Có nghi vấn truy cập dữ liệu nhạy cảm không đúng phạm vi.
  - **Entry state:** Đã đăng nhập admin console.
  - **Path:** Mở audit log → Lọc theo actor/resource/time → Xem access trail → Kiểm tra policy hiện hành → Điều chỉnh cấu hình retention hoặc quyền nếu cần.
  - **Climax:** Admin xác định được hành vi truy cập và lưu lại quyết định xử lý.
  - **Resolution:** Policy mới có hiệu lực cho các lượt truy cập tiếp theo; dữ liệu lịch sử vẫn giữ nguyên trail.

- **UJ-9. Anh Quang đóng tour và lưu trữ hồ sơ.**
  - **Persona + context:** Tour đã kết thúc, cần kết thúc tracking và chuyển dữ liệu sang trạng thái lưu trữ.
  - **Entry state:** Tất cả checkpoint đã hoàn thành hoặc được đánh dấu kết thúc.
  - **Path:** Xác nhận close tour → Kiểm tra outstanding incidents → Kiểm tra tracker assignments → Unassign tracker → Chốt trạng thái media/livestream → Archive records theo retention policy.
  - **Climax:** Tour chuyển sang `Closed`, không còn telemetry active gắn với tour.
  - **Resolution:** Chỉ dữ liệu trong retention window còn hiển thị cho các role được phép.

---

## 3. Glossary

- **Tour Package** — Gói tour mẫu gồm điểm đến, hoạt động, thời lượng, đối tượng.
- **Tour Request** — Yêu cầu tour do School Representative hoặc Sales khởi tạo trước khi xác nhận.
- **Booking** — Tour Request đã được xác nhận bởi trường và đủ điều kiện thương mại nội bộ.
- **Operation Plan** — Kế hoạch vận hành cho một booking: lộ trình, phương tiện, guide, tracker, checklist, checkpoint.
- **Tour Group** — Nhóm học sinh vận hành trong tour, thường gắn với một xe hoặc một guide.
- **Tour Participant** — Học sinh tham gia một operation plan cụ thể.
- **Student Tour Authorization** — Bản ghi ủy quyền do trường xác nhận cho participation, face, media, livestream, selected tracker.
- **Face Enrollment** — Bộ ảnh khuôn mặt và embedding được tạo cho học sinh đã có xác nhận phù hợp.
- **Checkpoint** — Điểm trong lộ trình nơi cập nhật attendance, trạng thái tour, hoặc incident.
- **Vehicle Tracker** — Thiết bị GPS/LBS gắn cho xe, là lớp theo dõi mặc định của hệ thống.
- **Selected Individual Tracker** — Thiết bị GPS/LBS gán cho học sinh cần giám sát cao hơn với lý do vận hành hợp lệ và consent tương ứng.
- **QR Code (Device)** — Mã QR của tracker dùng để gán hoặc thay thế thiết bị, không dùng cho attendance.
- **Incident** — Sự cố liên quan đến vận hành tour hoặc an toàn học sinh.
- **Last Known Location** — Vị trí telemetry hợp lệ gần nhất được hệ thống lưu khi tracker chuyển sang `Stale`, `Offline`, hoặc `Replaced`.

---

## 4. Features

### 4.1 Public Website & Tour Discovery

**Mô tả:** Trang công khai giới thiệu dịch vụ, gói tour, và kênh liên hệ. Không xử lý đặt chỗ cá nhân. Realizes UJ-1.

**Functional Requirements:**

#### FR-1: Xem trang chủ và thông tin dịch vụ

Guest có thể xem trang chủ, dịch vụ nổi bật, gói tour tiêu biểu, tin tức, và thông tin liên hệ.

#### FR-2: Tìm kiếm và lọc gói tour

Guest có thể tìm kiếm gói tour theo điểm đến, khối lớp, thời lượng, chủ đề, và sức chứa.

#### FR-3: Xem chi tiết gói tour

Guest có thể xem lộ trình dự kiến, hoạt động, đối tượng phù hợp, và lưu ý an toàn ở mức công khai.

---

### 4.2 Authentication, Profile & Privacy

**Mô tả:** Xác thực đa vai trò cho web và mobile, quản lý profile, và bảo vệ dữ liệu nhạy cảm. Realizes UJ-1, UJ-2, UJ-3.

**Functional Requirements:**

#### FR-4: Đăng ký tài khoản bằng OTP SMS

Guest đăng ký bằng số điện thoại + OTP SMS. Mặc định gán role `PARENT`; client không được tự chỉ định role khác. [ASSUMPTION: SMS gateway qua Termux + Cloudflare Tunnel là phương thức duy nhất trong phase hiện tại]

#### FR-5: Đăng nhập đa phương thức

User đăng nhập bằng phone/email + password hoặc Google OAuth. Web nhận HttpOnly cookie; mobile nhận access token + refresh token theo session policy.

#### FR-6: Session và token lifecycle

Access token JWT có TTL ngắn; refresh token rotation bắt buộc; reuse detection phải vô hiệu hóa session tương ứng. Redis blacklist chỉ dùng cho revoke/session control, không lưu PII ngoài định danh cần thiết.

#### FR-7: Profile, masking, và anonymization

User xem/sửa profile trong phạm vi role. Dữ liệu nhạy cảm như CCCD, ngày sinh, số điện thoại, face artifacts, telemetry, media, livestream, incident evidence phải tuân theo masking, retention, export restriction, và audit log như quy định ở `## 6`.

---

### 4.3 School Booking, Roster & Operation Planning

**Mô tả:** Quy trình booking do trường dẫn dắt, roster management, và operation planning trước tour. Realizes UJ-1.

**Functional Requirements:**

#### FR-8: Tạo và quản lý booking request

School Representative tạo booking request; Sales Staff có thể tạo thay từ quá trình tư vấn. Chỉ School Representative hoặc Sales được phép đưa booking sang trạng thái chờ xác nhận; chỉ School Representative mới xác nhận chính thức ở phía trường.

#### FR-9: Import và cập nhật student roster

School Representative import roster theo template chuẩn gồm định danh học sinh, lớp/nhóm, liên hệ phụ huynh, và trạng thái tài liệu liên quan. Hệ thống phải:

- phát hiện duplicate theo rule cấu hình,
- chặn import hoàn tất nếu thiếu dữ liệu tối thiểu cho tour,
- lưu audit cho mọi lần import/update hàng loạt.

#### FR-10: Lập operation plan

Tour Operator Staff tạo operation plan gồm lộ trình, phương tiện, tour group, guide, checkpoint, tracker plan, và checklist. Tour Manager phê duyệt hoặc trả về sửa.

**Consequences (testable):**

- Operation plan không được phê duyệt nếu chưa có vehicle assignment cho mỗi tour group.
- Operation plan không được lock nếu còn incident plan hoặc authorization status chưa đủ cho selected tracker/livestream đã bật.

#### FR-11: Lock kế hoạch trước tour

Operation plan được lock trước ngày tour. Mọi thay đổi sau lock phải được ghi thành change record gồm actor, thời điểm, lý do, và mức ảnh hưởng.

---

### 4.4 School-Managed Authorization

**Mô tả:** Trường xác nhận các trạng thái ủy quyền bằng quy trình giấy hoặc hồ sơ của trường; VentourKids chỉ ghi nhận và kiểm soát vận hành theo bản xác nhận đó. **KHÔNG** triển khai dynamic parent consent. Realizes UJ-1, UJ-3.

**Functional Requirements:**

#### FR-12: Ghi nhận trạng thái authorization từ trường

School Representative hoặc School Supervisor ghi nhận trạng thái authorization cho từng Tour Participant theo các mục:

- participation,
- face enrollment/attendance,
- media visibility,
- livestream visibility,
- selected individual tracker.

Evidence file có thể được đính kèm khi trường cung cấp.

#### FR-13: Hiển thị trạng thái authorization theo đúng vai trò

Parent chỉ xem read-only authorization của con mình. Guide, Teacher, và Tour Operator chỉ thấy các trường authorization cần cho vận hành; không xem tài liệu gốc ngoài khi được phân quyền rõ.

---

### 4.5 Face Recognition & Attendance

**Mô tả:** Attendance được hỗ trợ bởi face attendance và manual headcount confirmation. QR attendance nằm ngoài phạm vi hiện tại. Realizes UJ-2.

**Functional Requirements:**

#### FR-14: Đăng ký khuôn mặt học sinh (Face Enrollment)

Teacher/School Supervisor hoặc Parent được ủy quyền capture khuôn mặt học sinh qua mobile theo flow mẫu tối thiểu 5 sample. Hệ thống phải từ chối enrollment nếu chưa có school-confirmed face authorization.

**Consequences (testable):**

- Mỗi enrollment thành công phải gắn với student ID, actor, timestamp, và authorization snapshot.
- Raw face image và face embedding phải được tách chính sách retention theo `## 6`.

#### FR-15: Điểm danh bằng khuôn mặt tại checkpoint

Teacher/Tour Guide mở attendance session → capture face → mobile TFLite 192D match với gallery → hiển thị confidence → người dùng xác nhận attendance và manual headcount.

**Consequences (testable):**

- Attendance checkpoint không được đánh dấu `Complete` nếu chưa có manual headcount confirmation.
- Mọi attendance override/correction phải ghi actor, lý do, timestamp, và bản ghi trước/sau sửa.
- Nếu offline, hệ thống phải hiển thị trạng thái `Saved locally - not yet synced`.

#### FR-16: Hỗ trợ nhận diện ảnh nhóm và review media

Server-side InsightFace 512D có thể hỗ trợ auto-tag hoặc suggest-tag cho ảnh nhóm như một tính năng hỗ trợ review, nhưng bản ghi hiển thị cho phụ huynh chỉ được tạo sau khi media pass qua quy trình kiểm tra consent và duyệt hiển thị. Auto-tag không tự động cấp quyền xem media.

---

### 4.6 GPS/LBS Tracking & Device Management

**Mô tả:** Lớp theo dõi mặc định là group/vehicle tracking. Selected individual tracker chỉ dùng cho trẻ cần giám sát cao hơn, với lý do vận hành hợp lệ và consent tương ứng. Realizes UJ-3, UJ-5, UJ-9.

**Functional Requirements:**

#### FR-17: Đăng ký và quản lý thiết bị GPS/LBS

Admin hoặc Tour Manager đăng ký tracker gồm device code, QR code value, hardware ID, firmware, SIM, authentication secret, và trạng thái vận hành.

Tracker phải hỗ trợ tối thiểu các trạng thái:

- `Unassigned`
- `Active`
- `Stale`
- `Offline`
- `Low Battery`
- `Replaced`
- `Last Known Location`

#### FR-18: Gán tracker cho vehicle hoặc selected student

Tour Operator Staff gán vehicle tracker trong operation plan. Tour Guide chỉ được xác nhận assignment tại hiện trường trong phạm vi tour đã phân công. Selected individual tracker chỉ được gán khi:

- học sinh đã có selected-tracker authorization,
- có lý do vận hành hợp lệ được lưu,
- Tour Manager hoặc Tour Operator đã cấu hình target cụ thể.

**Consequences (testable):**

- Hệ thống không hỗ trợ tracking theo student group như một target telemetry riêng.
- Parent mặc định chỉ xem vehicle/group layer; selected-student location chỉ hiển thị cho role và trường hợp được phép.

#### FR-19: Thu nhận telemetry và xác định trạng thái tracker

GPS/LBS Device gửi payload gồm device ID, timestamp thiết bị, thời điểm nhận server, vị trí GPS/LBS, battery, signal, movement status, và source confidence.

**Consequences (testable):**

- `Stale` khi quá 5 phút không có heartbeat hợp lệ.
- `Offline` khi quá 15 phút không có heartbeat hợp lệ.
- `Low Battery` khi pin dưới 20%.
- Mọi trạng thái không còn `Active` phải hiển thị `Last Known Location` thay vì giả vờ đang realtime.

#### FR-20: Thay thế tracker tại thực địa bằng QR

Tour Guide scan QR tracker mới để thay thế thiết bị hỏng/mất tín hiệu, nhập lý do thay thế, và lưu evidence nếu cần. Assignment mới chỉ có hiệu lực hoàn toàn sau khi Tour Manager xác nhận hoặc policy auto-confirm thỏa điều kiện cấu hình.

**Consequences (testable):**

- Tracker cũ chuyển sang `Replaced`, tracker mới chuyển sang `Active`, và lịch sử thay thế phải được lưu.
- Nếu offline, replacement được lưu cục bộ với trạng thái `Pending manager confirmation`.
- Khi tour đóng, mọi tracker assignment phải được unassign hoặc chuyển trạng thái archive.

---

### 4.7 Parent Portal & Observer Monitoring

**Mô tả:** Parent/Observer theo dõi child progress, location layer phù hợp, media đã được duyệt, và các tín hiệu an toàn. Realizes UJ-3.

**Functional Requirements:**

#### FR-21: Liên kết phụ huynh-học sinh

Parent link với child bằng tổ hợp fallback identifier gồm CCCD hoặc mã học sinh nội bộ, ngày sinh, và số điện thoại phụ huynh đã đăng ký. Các định danh này phải được mask trong UI và log theo `## 6`.

#### FR-22: Xem tiến trình tour realtime có điều kiện

Parent/Observer xem checkpoint status, attendance summary, notification sự cố liên quan, và vị trí vehicle/group nếu tour đang active. Nếu tracker là `Stale`, `Offline`, hoặc `Low Battery`, parent phải thấy trạng thái đó thay vì coi như dữ liệu realtime.

#### FR-23: Xem media và livestream theo consent

Parent/Observer chỉ xem ảnh/video đã được duyệt hiển thị và livestream đang hoạt động nếu child của họ có authorization phù hợp. Group media chứa học sinh không consent phải bị chặn, che mờ, crop lại, hoặc loại bỏ trước khi hiển thị.

---

### 4.8 Incident & Emergency Management

**Mô tả:** Hỗ trợ ghi nhận, điều phối, và escalation sự cố. Hệ thống không thay thế quyết định hiện trường hoặc dịch vụ khẩn cấp. Realizes UJ-4.

**Functional Requirements:**

#### FR-24: Tạo, cập nhật, và resolve incident

Teacher/Tour Guide tạo incident draft hoặc incident chính thức với loại, mức độ, thời gian, vị trí, học sinh liên quan, và evidence. Tour Manager acknowledge, update, escalate, hoặc resolve.

**Consequences (testable):**

- Incident severity cao phải được đưa vào queue ưu tiên của Tour Manager.
- Mọi thay đổi trạng thái incident phải ghi actor, timestamp, lý do, và previous state.
- Evidence incident là dữ liệu nhạy cảm, không hiển thị cho Parent trừ khi policy cho phép trường hợp rất cụ thể.

#### FR-25: Quy trình missing student và degraded-mode emergency

Khi đánh dấu `missing student`, hệ thống phải attach last checkpoint, attendance/headcount status, vehicle tracker state, selected tracker state nếu có, và số liên hệ nội bộ liên quan.

**Consequences (testable):**

- Auto-escalate nội bộ sau ngưỡng cấu hình nếu chưa acknowledge.
- Không có automated dispatch tới dịch vụ khẩn cấp trong MVP.
- Nếu mất mạng, guide vẫn có thể tạo incident draft và xem last known local snapshot, nhưng HQ chỉ thấy bản ghi sau khi sync thành công.

---

### 4.9 Media Review & Livestream

**Mô tả:** Media và livestream phục vụ minh bạch hóa tour nhưng chịu kiểm soát chặt về consent, visibility, và retention. Realizes UJ-6, UJ-7.

**Functional Requirements:**

#### FR-26: Upload, review, và remove media

Teacher, Tour Guide, hoặc nhân sự được phân công upload media từ mobile/web trong phạm vi tour. Default visibility của mọi media mới upload là `Hidden - Pending Review`.

**Consequences (testable):**

- Media chỉ sang `Approved` sau khi check consent và được người có quyền duyệt.
- Group media chứa non-consenting student phải bị reject, blurred/cropped, hoặc chuyển về hidden theo policy.
- Parent có thể gửi request review; School Representative có thể gửi request review/remove; quyết định cuối thuộc Tour Manager/Admin.

#### FR-27: Livestream host control và recording policy

Livestream là capability giới hạn của MVP: một host/session theo tour hoặc checkpoint được chỉ định, có quyền start/stop bởi Teacher/Tour Guide được chỉ định; Tour Manager có quyền force stop.

**Consequences (testable):**

- Livestream chỉ hiển thị cho viewer hợp lệ theo authorization.
- Recording mặc định `OFF`; nếu bật recording thì phải theo policy retention riêng.
- Replay access, nếu có, chỉ dành cho role được phép và chỉ trong retention window.

---

### 4.10 Sales & Internal Billing Tracking

**Mô tả:** Hỗ trợ pipeline thương mại nội bộ và theo dõi trạng thái hợp đồng/thanh toán, không tích hợp cổng thanh toán trực tiếp.

**Functional Requirements:**

#### FR-28: Quản lý proposal, hợp đồng, và xác nhận thương mại

Sales Staff tạo proposal, lưu hợp đồng, và theo dõi trạng thái thương mại của booking. School Representative xem và xác nhận các phần phía trường cần chấp thuận.

#### FR-29: Theo dõi thanh toán nội bộ

Hệ thống chỉ ghi nhận trạng thái thanh toán nội bộ như `Pending`, `Partially Paid`, `Paid`, `Waived`, `Disputed`. Không xử lý charge card, ví điện tử, hoặc payment gateway trong MVP.

---

### 4.11 Notifications & Escalation Signals

**Mô tả:** Gửi thông báo về booking, attendance, incident, tracker state, media review, và các cập nhật liên quan.

**Functional Requirements:**

#### FR-30: Gửi và theo dõi thông báo

Hệ thống gửi thông báo qua FCM/email/in-app theo loại sự kiện và role. Parent chỉ nhận thông báo liên quan tới child đã link; Tour Manager nhận escalation signal theo policy. Notification log phải giữ delivery status và actor/source của sự kiện phát sinh.

---

### 4.12 AI Assistant (Post-MVP)

**Mô tả:** Khả năng trợ lý AI cho nhân viên vận hành là ý tưởng dài hạn, không phải phần build-ready của MVP capstone.

**Functional Requirements:**

#### FR-31: Trợ lý AI cho tìm kiếm/hỏi đáp nghiệp vụ

Capability này được giữ ở mức Post-MVP placeholder. Không là dependency để nghiệm thu MVP; không được dùng để thay thế policy, approval, hoặc quyết định safety-critical.

---

### 4.13 Admin, Security Policy & Data Governance

**Mô tả:** Quản trị vai trò, policy, và audit cho toàn hệ thống. Realizes UJ-8.

**Functional Requirements:**

#### FR-32: Quản lý vai trò và quyền

Admin quản lý role, scope, và policy bindings. Tour Manager có quyền vận hành trong phạm vi tour nhưng không được thay đổi system-wide policy trừ khi được Admin ủy quyền.

#### FR-33: Audit log và data access trail

Hệ thống phải ghi audit cho:

- login/logout,
- access dữ liệu nhạy cảm,
- import/export/download,
- attendance override,
- tracker replacement,
- incident update,
- media/livestream approval hoặc removal,
- policy change.

#### FR-34: Cấu hình policy vận hành

Admin cấu hình retention windows, stale/offline thresholds, notification policy, livestream recording policy, và visibility policy. Các thay đổi policy không hồi tố lên audit log quá khứ.

---

### 4.14 Offline Field Operations

**Mô tả:** Mobile field operations phải hoạt động được khi mất mạng có kiểm soát, với trạng thái hiển thị minh bạch và ưu tiên sync rõ ràng. Realizes UJ-2, UJ-5.

**Functional Requirements:**

#### FR-35: Lưu, hiển thị trạng thái, và đồng bộ dữ liệu offline

Teacher/Tour Guide được phép thao tác offline đối với:

- manual attendance/headcount confirmation,
- incident report draft,
- tracker replacement request,
- checkpoint/status update.

**Consequences (testable):**

- Mỗi bản ghi offline phải có local UUID, actor, device time, và first-saved time.
- Sync priority phải theo thứ tự: incident severity cao → tracker replacement → attendance/headcount → checkpoint update.
- HQ/Tour Manager không được coi dữ liệu là chính thức trước khi sync thành công; UI phải hiển thị rõ `Pending Sync`.

---

## 5. Role Permission Matrix

**Legend:** `C` create/update, `R` read, `A` approve/resolve/force action, `L` limited own-scope read, `N` no access, `SYS` system-only, `DEV` device-only submit.

### 5.1 Booking, Identity, và Authorization

| Action | Parent | Teacher / School Supervisor | School Representative | Sales Staff | Tour Operator Staff | Tour Guide | Tour Manager | Admin | System | GPS/LBS Device |
|---|---|---|---|---|---|---|---|---|---|---|
| Create booking request | N | N | C | C | N | N | N | N | SYS | N |
| Confirm school-led booking | N | N | A | C | N | N | N | N | SYS | N |
| Import/update roster | N | C (assigned school scope) | A/C | N | R | N | R | R | SYS | N |
| View CCCD/fallback identifiers | L (own child, masked) | L (assigned student, masked) | R (masked; full only when required) | N | N | N | L (masked) | A/R | SYS | N |
| Submit/review documents | L (own submissions only, if any) | C (assigned school scope) | A/C | R | R | N | R | A/R | SYS | N |
| Manage consent/authorization records | N | C (draft/update within school scope) | A/C | N | R | R | R | A/R | SYS | N |
| Perform face enrollment | C (own child when allowed) | C | R | N | N | N | R | A/R | SYS | N |

### 5.2 Attendance, Tracking, và Safety Operations

| Action | Parent | Teacher / School Supervisor | School Representative | Sales Staff | Tour Operator Staff | Tour Guide | Tour Manager | Admin | System | GPS/LBS Device |
|---|---|---|---|---|---|---|---|---|---|---|
| Confirm manual attendance/headcount | N | C | N | N | N | C | R | R | SYS | N |
| Override/correct attendance | N | C (assigned group) | N | N | N | C (assigned group) | A/R | A/R | SYS | N |
| Assign group/vehicle tracker | N | N | N | N | C | C (field confirm only) | A/R | A/R | SYS | N |
| Assign selected individual tracker | N | N | N | N | C | C (field confirm only) | A | A/R | SYS | N |
| Replace/swap tracker in field | N | N | N | N | R | C | A | A/R | SYS | N |
| View group/vehicle location | L (linked child tour only) | L (assigned tour only) | R (school scope) | N | R | R | A/R | A/R | SYS | DEV |
| View selected-student location | L (only if child is authorized target) | L (assigned student and need-to-know) | R (school scope, authorized cases only) | N | R (need-to-know) | L (assigned tour and authorized case only) | A/R | A/R | SYS | DEV |
| Report/update incident | N | C | N | N | N | C | A/C | A/R | SYS | N |
| Resolve incident | N | N | N | N | N | N | A | A/R | SYS | N |

### 5.3 Media, Livestream, Audit, và Policy

| Action | Parent | Teacher / School Supervisor | School Representative | Sales Staff | Tour Operator Staff | Tour Guide | Tour Manager | Admin | System | GPS/LBS Device |
|---|---|---|---|---|---|---|---|---|---|---|
| Upload media | N | C | N | N | N | C | R | A/R | SYS | N |
| Approve/remove media | N | R | C (request review/remove only) | N | R | N | A | A | SYS | N |
| Start/stop livestream | N | C (if designated host) | N | N | N | C (if designated host) | A | A/R | SYS | N |
| View audit logs | N | N | N | N | N | N | L (tour scope only) | A/R | SYS | N |
| Configure policies | N | N | N | N | N | N | N | A/C | SYS | N |

**Business rule:** Parent never có quyền tự thay đổi consent, attendance record, tracker assignment, hoặc incident state. GPS/LBS Device không "xem" dữ liệu; chỉ gửi telemetry và nhận device-level assignment directives qua hệ thống.

---

## 6. Sensitive Data Governance

| Data class | Owner / controller | Allowed viewers | Retention rule | Masking rule | Export / download restriction | Deletion / anonymization | Audit requirement |
|---|---|---|---|---|---|---|---|
| Account / profile data | Tour company system operator | User self, Admin, limited support roles | Active account + 24 months sau deactivation | Email/phone mask với non-owner roles | Chỉ Admin hoặc user self export profile của chính mình | Xóa hoặc ẩn danh theo yêu cầu hợp lệ sau khi hết nghĩa vụ vận hành | Log mọi view/update/export của Admin |
| Student roster identifiers | Tour company; school là nguồn xác thực | School Representative, Teacher/School Supervisor trong scope, Tour Manager/Admin khi cần | 12 tháng sau khi tour cuối cùng liên quan đóng | Học sinh ngoài scope không hiển thị; danh tính tối thiểu theo role | Export chỉ cho school scope hoặc Admin | Ẩn danh sau retention hoặc theo yêu cầu hợp lệ của controller | Log import, bulk update, export |
| CCCD / fallback linking data | Tour company; school/parent là nguồn | Parent self, School Representative/Admin; các role khác chỉ masked need-to-know | Đến khi hoàn tất linking + 90 ngày cho đối soát, tối đa 12 tháng nếu còn dispute | Luôn mask một phần trong UI; cấm log plain text | Không cho download đại trà; chỉ case-by-case với Admin | Xóa sớm khi link hoàn tất và không còn lý do đối soát | Log mọi view/download |
| Parent documents | Tour company; school/parent là nguồn | School Representative, Admin, Tour Manager khi cần xử lý case | 180 ngày sau khi case liên quan đóng, trừ khi policy yêu cầu lâu hơn | Thumbnail/metadata masked với non-reviewer roles | Không cho download hàng loạt | Xóa khi hết retention hoặc theo quyết định controller hợp lệ | Log upload/view/download/remove |
| Consent records | School xác nhận; tour company lưu vận hành | Parent self (child scope), School roles, Tour Manager, Admin, Guide/Teacher chỉ các cờ cần dùng | 24 tháng sau khi tour liên quan đóng | Chỉ hiển thị cờ cần thiết cho field roles | Export giới hạn theo school scope hoặc Admin | Không xóa giữa tour active; sau retention có thể ẩn danh linkage nhưng giữ decision trail | Log create/update/view |
| Face images / face embeddings | Tour company; school authorization là điều kiện xử lý | Teacher/School Supervisor, Tour Manager, Admin; parent không xem embeddings | Raw images: 30 ngày sau enrollment thành công; embeddings: 12 tháng sau tour cuối hoặc đến khi consent bị thu hồi | Không hiển thị raw face trong UI trừ enrollment review screen; embeddings không hiển thị trực tiếp | Cấm export embeddings; raw image export chỉ Admin case-by-case | Thu hồi consent phải khóa dùng mới và xóa theo queue policy | Log enrollment, re-enrollment, delete |
| Attendance / headcount records | Tour company | Parent (child summary only), Teacher/Guide/Tour Manager/Admin theo scope | 24 tháng sau tour đóng | Parent chỉ thấy status liên quan child; không thấy toàn bộ roster nếu không cần | Export theo tour scope cho trường hoặc Admin | Sau retention giữ aggregate ẩn danh nếu cần metric | Log create/override/correct/export |
| GPS/LBS telemetry | Tour company | Parent limited, school roles scoped, Tour Ops, Tour Manager, Admin | Raw telemetry 180 ngày; summarized route/event 12 tháng | Parent chỉ thấy vehicle/group layer mặc định; selected-student layer chỉ khi authorized | Không cho export raw telemetry cho Parent | Sau retention giữ aggregate không định danh nếu cần | Log view selected-student location và export |
| Selected tracker assignment history | Tour company | Tour Operator, Tour Manager, Admin; school roles theo case | 24 tháng sau tour đóng | Ẩn student linkage với roles không đủ quyền | Export chỉ Admin/Tour Manager theo case | Không xóa giữa case/incident còn mở | Log assign/replace/unassign |
| Media files | Tour company; uploader là nguồn tạo | Parent authorized viewers, School Representative (school scope), Tour Manager, Admin | Approved media: 180 ngày sau tour đóng; rejected/hidden: 30 ngày trừ khi đang review | Group media phải blur/crop/reject nếu chứa non-consenting student | Parent không tải bản gốc nếu policy không cho; bulk export chỉ Admin/school scope | Request remove tạo review workflow; xóa hoặc ẩn theo quyết định policy | Log upload/approve/view/remove/download |
| Livestream metadata / recordings | Tour company | Authorized viewers, Tour Manager, Admin | Metadata: 180 ngày; recording mặc định OFF; nếu recording ON thì giữ tối đa 30 ngày trừ policy khác | Viewer list và session token không hiển thị rộng rãi | Không có public replay; download recording chỉ Admin/Tour Manager nếu policy cho phép | Recording hết retention phải purge | Log start/stop/view/replay/download |
| Incident evidence | Tour company | Tour Manager, Admin, limited field actors theo incident scope | 36 tháng hoặc lâu hơn nếu policy incident yêu cầu | Parent không xem mặc định; preview masked với non-owner roles | Download giới hạn cho investigation roles | Chỉ xóa khi không còn nghĩa vụ điều tra/lưu trữ | Log mọi view/download/update |
| Audit logs | Tour company | Admin; Tour Manager chỉ tour-scoped subset | 24 tháng tối thiểu | Không sửa log history; dữ liệu nhạy cảm trong log phải mask | Không export đại trà cho non-Admin | Không xóa chọn lọc từng dòng trong retention window | Log cả thao tác xem/export audit log |

**Business rule:** Mọi export/download liên quan face, telemetry, media, livestream recording, incident evidence, CCCD/fallback identifiers phải có actor trace và lý do truy cập nếu policy yêu cầu.

---

## 7. MVP Release Boundary

### 7.1 MVP Must-Have

- Authentication cơ bản cho web/mobile và session lifecycle.
- Public website giới thiệu tour package.
- School-led booking request, roster import/update, operation planning, và lock plan.
- School-managed authorization records.
- Face enrollment và face attendance tại checkpoint.
- Manual headcount confirmation và attendance override có audit.
- Vehicle/group GPS/LBS tracking là lớp mặc định.
- Selected individual tracker ở phạm vi giới hạn, chỉ cho case có lý do vận hành và consent.
- Incident reporting, escalation nội bộ, missing-student workflow nội bộ.
- Parent portal với checkpoint status, attendance summary, vehicle/group location, media đã duyệt.
- Admin RBAC cơ bản, audit log, retention/config cơ bản.
- Offline field operations cho attendance/headcount, incident draft, tracker replacement, checkpoint update.

### 7.2 MVP Should-Have / Demo-Limited

- Media upload và review queue cơ bản với approve/reject/remove.
- Livestream giới hạn một host/session theo tour hoặc checkpoint, không cần tính năng production broadcast phức tạp.
- Suggest-tag/auto-tag ảnh nhóm như tính năng hỗ trợ review, không là gate nghiệm thu bắt buộc.
- Internal billing status tracking ở mức manual status, không có reconciliation tự động.

### 7.3 Post-MVP

- AI Assistant cho hỏi đáp/tìm kiếm nghiệp vụ.
- Full media moderation workflow nhiều cấp, bulk moderation tooling, advanced search lớn.
- Advanced analytics/dashboards beyond core operations metrics.
- Production-grade replay library cho livestream recordings.
- Tự động hóa phân tích media ở mức sâu hơn hoặc recommendation engine.

### 7.4 Explicit Out-of-Scope

- Parent trực tiếp đặt hoặc mua từng chỗ tour.
- QR attendance.
- Group-level student GPS target độc lập với vehicle layer.
- Universal selected individual tracking cho tất cả học sinh.
- Payment gateway, ví điện tử, charge card.
- Automated emergency dispatch tới công an, bệnh viện, hoặc lực lượng ngoài hệ thống.
- CCTV realtime face recognition và campus-wide surveillance.
- Liveness/anti-spoofing production-grade trong MVP capstone.

---

## 8. Non-Goals (Explicit)

- **KHÔNG** thay thế quyết định của Tour Guide, Teacher, Tour Manager trong tình huống thực địa.
- **KHÔNG** coi telemetry hoặc face attendance là nguồn sự thật duy nhất nếu manual headcount hoặc đánh giá hiện trường mâu thuẫn.
- **KHÔNG** dùng dynamic parent consent trên app để ghi đè xác nhận của trường trong MVP.
- **KHÔNG** hiển thị dữ liệu nhạy cảm cho vai trò không có nhu cầu vận hành hợp lệ.
- **KHÔNG** tối ưu cho entertainment/social feed; media và livestream chỉ là lớp minh bạch hóa phụ trợ.

---

## 9. Offline & Emergency Operating Rules

### 9.1 Allowed Offline Actions

| Field action | Allowed offline | Local saved state | Sync priority | Conflict resolution | Duplicate prevention | Timestamp rule | HQ / Tour Manager sees before sync |
|---|---|---|---|---|---|---|---|
| Manual attendance / headcount | Yes | `Saved locally`, `Pending Sync`, `Sync Failed`, `Synced` | 3 | Bản sync sau cùng không được tự ghi đè override có timestamp server mới hơn; cần review nếu khác actor/same checkpoint | Local UUID + checkpoint + student/headcount key | Lưu device time và server receive time khi sync | Không thấy record chính thức; chỉ thấy `No synced update yet` |
| Incident report draft | Yes | `Draft local`, `Queued`, `Synced` | 1 nếu severity cao, 2 nếu thường | Nếu HQ đã có incident cùng local correlation key thì merge vào thread; nếu khác key thì tạo duplicate review queue | Correlation key theo tour + checkpoint + actor + create window | Giữ device time ban đầu, thêm sync time riêng | Không thấy hoặc chỉ thấy pending badge nếu hệ thống có upstream heartbeat từ thiết bị |
| Tracker replacement | Yes | `Pending manager confirmation`, `Queued`, `Confirmed`, `Rejected` | 2 | Nếu assignment server đã đổi trước đó, Tour Manager phải quyết định bản nào hợp lệ | QR device ID + target + local UUID | Device time + confirmation time | Chưa coi assignment mới là active cho viewer cho tới khi xác nhận/sync |
| Checkpoint / status update | Yes | `Saved locally`, `Queued`, `Synced` | 4 | Nếu checkpoint đã đóng trên server, local update chuyển sang exception review | Checkpoint ID + local UUID | Device time + sync time | HQ thấy checkpoint cũ cho tới khi sync |

### 9.2 User-Visible Status Rules

- Mobile phải hiển thị trạng thái rõ: `Online`, `Offline`, `Pending Sync`, `Sync Failed`, `Last synced at <time>`.
- Parent không được thấy một bản ghi offline như thể đã chính thức lên HQ.
- Tour Manager dashboard phải phân biệt `No update received` với `Last known update pending local sync`.

### 9.3 Degraded-Mode Rules

| Condition | System behavior | User-facing treatment | Business rule |
|---|---|---|---|
| Loss of network | Cho phép các action offline hợp lệ, chặn các action cần HQ confirmation tức thì | Banner cố định `Offline - data saved on this device only` | Guide/Teacher vẫn phải tiếp tục manual safety process |
| Loss of GPS signal | Tracker có thể còn `Active` nếu heartbeat còn tới nhưng source confidence thấp | Hiển thị `Signal degraded` + `Last Known Location` | Không suy diễn realtime location khi source không đáng tin |
| Stale GPS | Sau 5 phút không heartbeat hợp lệ, trạng thái `Stale` | Hiển thị `Last update <time>` | Parent và HQ đều thấy dữ liệu không còn realtime |
| Offline tracker | Sau 15 phút không heartbeat hợp lệ, trạng thái `Offline` | Hiển thị `Tracker offline` | Guide/Tour Manager cân nhắc headcount/manual follow-up, không phụ thuộc thiết bị |
| Low battery | Pin dưới 20% | Hiển thị `Low battery` | Có thể kích hoạt thay tracker hoặc chuẩn bị thay |
| Missing tracker signal during selected-student supervision | Raise operational warning | Hiển thị alert ưu tiên cho Tour Manager và guide liên quan | Không tự động dispatch emergency; con người quyết định bước tiếp theo |

### 9.4 Emergency Guardrails

- VentourKids hỗ trợ thu thập và điều phối thông tin; không thay thế cuộc gọi cấp cứu hoặc quyết định hiện trường.
- Khi incident severity cao hoặc `missing student`, manual headcount và xác minh con người có ưu tiên cao hơn telemetry đơn thuần.
- Nếu cả network và GPS cùng lỗi, system phải giữ `Last Known Location` và hướng user quay về quy trình safety offline.

---

## 10. Success Metrics

**Primary**

- **SM-1:** Tỷ lệ checkpoint attendance hoàn tất với cả face attendance và manual headcount confirmation ≥ 95%. Validates FR-15.
- **SM-2:** Thời gian từ booking request đến operation plan approved ≤ 5 ngày làm việc. Validates FR-8, FR-10.
- **SM-3:** Tỷ lệ incident severity cao được Tour Manager acknowledge trong vòng 15 phút kể từ khi sync lên HQ ≥ 95%. Validates FR-24, FR-25.

**Secondary**

- **SM-4:** Tỷ lệ phụ huynh active theo dõi trạng thái tour ≥ 60% trên các tour có parent onboarding. Validates FR-22, FR-23.
- **SM-5:** Tỷ lệ tracker active giữ freshness trong ngưỡng `Stale < 5 phút` ≥ 90% khi tour đang vận hành. Validates FR-19.
- **SM-6:** Tỷ lệ bản ghi offline sync thành công trong vòng 10 phút sau khi kết nối hồi phục ≥ 95%. Validates FR-35.

**Counter-metrics (do not optimize)**

- **SM-C1:** Không tăng tỷ lệ face attendance bằng cách hạ threshold quá mức gây false positive.
- **SM-C2:** Không tăng media availability bằng cách bỏ qua consent check hoặc default visibility review.
- **SM-C3:** Không dùng selected individual tracking như mặc định cho mọi học sinh chỉ để cải thiện observability metric.

---

## 11. Key Risks

1. **License / model risk:** InsightFace pretrained model cần rà soát quyền sử dụng thực tế cho môi trường không chỉ research/internal.
2. **Operational privacy risk:** Nếu role permission hoặc masking bị triển khai sai, dữ liệu face/location/media có thể lộ ngoài phạm vi.
3. **Infrastructure risk:** SMS gateway tự host và livestream infra có thể không đủ ổn định cho production-like demo nếu không giới hạn phạm vi MVP.
4. **Human process risk:** Trường có thể cung cấp authorization không đồng đều; hệ thống phải chịu được dữ liệu giấy tờ không hoàn hảo mà không vượt quyền diễn giải.

---

## 12. Open Questions

1. Có cần thay InsightFace buffalo_l bằng model khác để tránh rủi ro license trước khi triển khai public demo không?
2. SMS gateway tự host có đủ cho capstone demo, hay cần thay bằng provider bên ngoài trước giai đoạn UAT?
3. Livestream recording có nên bật cho bất kỳ tour nào trong MVP, hay chỉ dùng demo-limited trên vài tour được chọn?
4. Trường hợp phụ huynh không có CCCD hoặc không muốn dùng CCCD, thứ tự ưu tiên fallback identifier cuối cùng là gì ở từng trường đối tác?

---

## 13. Assumptions Index

- [ASSUMPTION §4.2] SMS gateway qua Termux + Cloudflare Tunnel là phương thức OTP hiện tại.
- [ASSUMPTION §4.5] InsightFace model hiện dùng được cho nghiên cứu/nội bộ, cần review thêm trước phạm vi rộng hơn.
- [ASSUMPTION §4.6] MQTT là giao thức telemetry chính cho GPS/LBS device, với HTTPS là fallback nếu cần.
- [ASSUMPTION §4.9] Livestream của MVP chỉ cần một host/session hoạt động ổn định, không tối ưu cho broadcast lớn.

---

## 14. Cross-Cutting NFRs

- **Performance:** API response p95 ≤ 500ms cho đa số thao tác CRUD; mobile local save cho attendance/incident phải phản hồi ngay cả khi offline.
- **Security:** Không log OTP, password, token, CCCD, raw face image, raw telemetry, hoặc incident evidence theo dạng plain text. Session storage tuân thủ nền tảng.
- **Privacy:** Face, GPS/LBS, media, livestream, incident evidence, CCCD/date of birth/phone là dữ liệu nhạy cảm; mọi truy cập/duyệt/export phải có policy và audit tương ứng.
- **Reliability:** Offline-first có kiểm soát cho field operations; UI phải hiển thị đúng state đồng bộ và freshness của dữ liệu.
- **Observability:** Tracker state, notification delivery, sync queue state, incident SLA, và access trail phải đo được.
- **Scalability:** AI worker và telemetry ingestion có thể scale riêng; retention policy phải ngăn lưu trữ vô hạn.

---

## 15. Constraints and Guardrails

### Safety

- Attendance được hỗ trợ bởi face + manual headcount; face attendance không đủ để tự khẳng định an toàn khi headcount còn thiếu.
- Hệ thống không tự gọi dịch vụ khẩn cấp hoặc thay thế quyết định của người điều hành tour.
- Last Known Location chỉ là dữ liệu hỗ trợ; không được coi là bằng chứng duy nhất khi xử lý tình huống khẩn cấp.

### Privacy

- Selected individual tracker chỉ dùng cho case giám sát cao hơn có lý do vận hành và consent hợp lệ.
- Parent chỉ xem dữ liệu của child đã link và trong phạm vi authorization.
- Media/livestream phải pass consent check trước khi hiển thị, không chỉ trước khi upload.

### Scope Discipline

- Không kéo AI Assistant, advanced analytics, payment gateway, hay full moderation workflow thành dependency của MVP.
- Không mở rộng selected tracker thành lớp tracking mặc định cho toàn bộ học sinh.

### Cost

- TFLite on-device giúp giảm tải server cho attendance.
- Recording livestream mặc định tắt để giảm chi phí lưu trữ và rủi ro dữ liệu.

---

## 16. Usage Guidelines

**For AI Agents:**

- Read this file before implementing features, UX, or architecture.
- Follow FRs, permission rules, and governance rules exactly as documented.
- Do not "simplify away" masking, retention, or sync-state requirements.

**For Humans:**

- Dùng tài liệu này làm nguồn sự thật cho scope MVP.
- Mọi thay đổi làm nới quyền truy cập hoặc mở rộng selected tracking phải được review như thay đổi scope, không chỉ là task kỹ thuật.

