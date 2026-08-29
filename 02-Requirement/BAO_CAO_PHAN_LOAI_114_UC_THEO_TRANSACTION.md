# Báo cáo phân loại Use Case theo transaction

Cập nhật từ code `05-Development` sau pull `a30cb8b6` (email async, hủy chuyến muộn, gỡ tag gói tour, GPS điện thoại HDV).

## Kết luận

Một UC = một mục tiêu người dùng trên web hoặc mobile đang chạy. Web + mobile cùng một việc chỉ đếm **một lần**. Transaction = bấm/nhập trên màn hoặc persist/return — **không** dùng template SRS 4 bước.

Ngưỡng: Simple = 1–2 tx; Medium = 3–7; Complex ≥ 8.

| Loại | Ngưỡng | Số UC | Tỷ lệ |
|---|---:|---:|---:|
| **Simple** | 1–2 | **26** | 23% |
| **Medium** | 3–7 | **88** | 77% |
| **Complex** | ≥ 8 | **0** | 0% |
| **Tổng UC đang chạy** |  | **114** | **100%** |

Không có Complex vì luồng dài đã tách theo tab/màn và chuyển trạng thái. Sát ngưỡng Medium (6–7 tx): OPS-02 soạn kế hoạch, OPS-12 roster, OPS-14 đóng tour, CAT-03 gói tour, FLD-02 điểm danh, PUB-06 đăng ký trường, PUB-08 consent.

Catalog reverse-engineer trong `uc-catalog-from-code.md` có **118** ID. Bản này lấy **114** sau khi loại 4 ID không phải UC người dùng đang chạy: PAR-06 (consent in-app chưa gắn router), PAR-09 (màn sự cố theo con TODO), PAR-11 (trùng TRK-01), SYS-02 (cascade hệ thống).

Job cron **không** nằm trong 114. Nếu rubric bắt đếm: +3 Simple + 2 Medium → **119**, Complex vẫn 0.

## 26 Simple

AUTH-04 Đăng xuất; AUTH-06 Hộp thư thông báo; PUB-01 Landing/liên hệ/điều khoản; PUB-02 Tìm gói tour; PUB-03 Chi tiết gói; PUB-04 Đọc blog; PUB-07 Cổng tải app; SCH-02 Theo dõi booking; SCH-06 Xem kế hoạch vận hành; SCH-08 Trạng thái consent; SCH-09 Xem media; SCH-10 Xem sự cố; SAL-10 Doanh thu hợp đồng; SAL-11 Analytics sales; TM-04 Workload sales (đọc); TM-09 Analytics TM; TM-11 Xem báo cáo đóng tour; ADM-03 Audit log; ADM-05 Danh sách trường; PAR-03 Dashboard/lịch sử PH; PAR-08 Media đã duyệt; FLD-01 Dashboard/lịch trình hiện trường; FLD-06 Cảnh báo dị ứng; INC-01 Hàng đợi sự cố (đọc); MED-01 Media staff (đọc); SYS-01 HDV phát GPS điện thoại.

## 88 Medium (theo domain)

| Nhóm | Số | Ghi chú |
|---|---:|---|
| AUTH | 4 | Đăng ký OTP, login, reset mật khẩu, sửa profile |
| PUB | 3 | AI chat, đăng ký trường, consent public OTP |
| SCH | 7 | Tạo booking, accept/reject proposal, hủy sớm, confirm roster, feedback, xin hủy muộn |
| SAL | 11 | Offline booking, claim/decline, proposal, hợp đồng, hủy sớm/muộn |
| TM | 9 | Reassign/assign sale, template HĐ, gán operator, duyệt/trả plan, BH, duyệt báo cáo, duyệt hủy muộn |
| OPS | 14 | Claim → soạn → HDV → seating → BH → submit/lock/start/close, roster, mời PH/accompanying, consent |
| CAT | 5 | Điểm đến (kèm check trùng), activity, gói tour (không tag), HDV, blog |
| ADM | 9 | User/role/session, policy, contact CMS, AI KB, S3, duyệt media, retention |
| PAR | 7 | Invite set password, OTP liên kết con, y tế, FACE grant, enroll face, feedback, upload media đi kèm |
| FLD | 10 | Điểm danh, headcount, kiểm xe OTP, checkpoint/đến tay, sự cố, media, đóng tour, feedback GV |
| INC | 3 | Ack / escalate / resolve back-office |
| MED | 2 | Ẩn/xóa media; search HS/ảnh |
| TRK | 4 | Bản đồ realtime, claim ca, xử lý alert, báo GPS gap |

## GPS / livestream

- Livestream: **0 UC**
- GPS còn: 1 Simple (SYS-01 ingest điện thoại HDV) + 4 Medium (TRK-01 bản đồ, TRK-02 claim, TRK-03 alert, TRK-04 GPS gap). FLD-05 đến thủ công là Medium hiện trường, không phải ingest.

## Quy tắc đếm

- Nguồn: `ventourkid-web` router, `ventourkid-mobile` router, REST controller còn gọi được.
- 1 actor + 1 mục tiêu = 1 UC. GET list/detail, OTP helper, autocomplete không tách UC.
- CRUD cùng tài nguyên + activate/deactivate = “quản lý”. Chuyển trạng thái (claim/approve/lock/resolve/hủy…) tách UC.
- Không đếm: DevTools, Map4D helper, reindex, demo notification, job cron, API chết, màn chưa gắn route.

## Danh mục 114 UC

| ID | Actor | Use case | Tx | Loại | Transaction được tính |
|---|---|---|---:|---|---|
| AUTH-01 | Guest / Parent | Đăng ký phụ huynh bằng OTP | 5 | Medium | Mở form → điền → gửi OTP → nhập OTP → persist tài khoản |
| AUTH-02 | User | Đăng nhập (mật khẩu hoặc Google) | 3 | Medium | Mở login → credential / Google token → persist phiên |
| AUTH-03 | User | Đặt lại mật khẩu bằng OTP | 5 | Medium | Mở forgot → gửi OTP → nhập OTP → mật khẩu mới → persist |
| AUTH-04 | User | Đăng xuất / kết thúc phiên | 2 | Simple | Bấm đăng xuất → revoke refresh token |
| AUTH-05 | User | Xem và cập nhật hồ sơ | 3 | Medium | Mở profile → sửa trường → PATCH persist |
| AUTH-06 | User | Hộp thư thông báo in-app | 2 | Simple | Mở danh sách → xem |
| PUB-01 | Guest | Xem landing, liên hệ, điều khoản, privacy | 2 | Simple | Mở trang → đọc CMS (contact không gửi form) |
| PUB-02 | Guest | Tìm / lọc gói tour đã publish | 2 | Simple | Mở catalog → lọc/tìm |
| PUB-03 | Guest | Xem chi tiết gói tour | 2 | Simple | Mở detail → đọc |
| PUB-04 | Guest | Đọc blog đã publish | 2 | Simple | Mở list → mở bài |
| PUB-05 | Guest | Chat trợ lý AI (public) | 4 | Medium | Mở chat → nhập câu hỏi → gửi → nhận câu trả lời RAG |
| PUB-06 | Guest | Đăng ký đại diện trường | 6 | Medium | Mở form → điền → autocomplete trường → OTP email → xác minh → persist |
| PUB-07 | Guest | Cổng tải app mobile | 2 | Simple | Mở portal → lấy link APK/store |
| PUB-08 | Parent (token) | Ký consent công khai bằng OTP | 6 | Medium | Mở link → OTP → chấp nhận GPS/media → FACE tùy chọn → submit |
| SCH-01 | School Rep | Tạo yêu cầu đặt tour | 5 | Medium | Chọn gói → điền ngày/sĩ số → submit → persist |
| SCH-02 | School Rep | Theo dõi danh sách / chi tiết booking | 2 | Simple | Mở list → mở detail |
| SCH-03 | School Rep | Chấp nhận đề xuất | 4 | Medium | Mở proposal → rà soát → accept → persist ACCEPTED |
| SCH-04 | School Rep | Từ chối đề xuất | 4 | Medium | Mở proposal → lý do → reject → persist |
| SCH-05 | School Rep | Hủy booking sớm | 4 | Medium | Mở detail → lý do → cancel → persist CANCELLED |
| SCH-06 | School Rep | Xem kế hoạch vận hành | 2 | Simple | Mở plan → đọc (read-only) |
| SCH-07 | School Rep | Xác nhận roster | 4 | Medium | Mở roster → đối chiếu sĩ số → confirm → persist |
| SCH-08 | School Rep | Theo dõi trạng thái consent | 2 | Simple | Mở màn consent → đọc |
| SCH-09 | School Rep | Xem media tour của trường | 2 | Simple | Mở gallery → xem |
| SCH-10 | School Rep | Xem sự cố tour của trường | 2 | Simple | Mở list sự cố → xem |
| SCH-11 | School Rep | Gửi đánh giá sau tour | 4 | Medium | Mở form → chấm/điền → submit → persist |
| SCH-12 | School Rep | Xin hủy chuyến đã chốt | 5 | Medium | Mở panel → xem quote → lý do → gửi request → persist REQUESTED |
| SAL-01 | Sales | Tạo booking offline (+ trường quản lý) | 6 | Medium | Mở form → tạo/chọn trường → điền tour → submit → persist |
| SAL-02 | Sales | Nhận (claim) booking | 3 | Medium | Mở queue → claim → persist IN_CONSULTATION |
| SAL-03 | Sales | Từ chối nhận booking | 4 | Medium | Mở detail → lý do → decline → persist |
| SAL-04 | Sales | Ghi nhận trường từ chối đề xuất (offline) | 4 | Medium | Mở detail → lý do → recordRejection → persist |
| SAL-05 | Sales | Soạn và gửi đề xuất | 6 | Medium | Mở form → điền giá/điều khoản → gửi → persist PROPOSAL_SENT |
| SAL-06 | Sales | Soạn hợp đồng, đính file đã ký, chốt số tiền | 6 | Medium | Tạo draft → upload PDF → xác nhận số tiền → persist |
| SAL-07 | Sales | Gửi hợp đồng đi duyệt | 3 | Medium | Mở hợp đồng → submit review → persist PENDING_REVIEW |
| SAL-08 | Sales | Hoàn tất hợp đồng đã ký (confirm tour) | 3 | Medium | Mở hợp đồng → finalize → persist SIGNED + CONFIRMED |
| SAL-09 | Sales | Tái tạo hợp đồng từ template / xuất file | 3 | Medium | Chọn template hoặc export → generate → tải file |
| SAL-10 | Sales | Xem doanh thu hợp đồng | 2 | Simple | Mở revenue → đọc (gồm hủy muộn) |
| SAL-11 | Sales | Xem analytics kinh doanh | 2 | Simple | Mở dashboard → đọc |
| SAL-12 | Sales | Hủy booking sớm hộ trường | 4 | Medium | Mở detail → lý do → cancel → persist |
| SAL-13 | Sales | Xin hủy chuyến đã chốt hộ trường | 5 | Medium | Xem quote → lý do → gửi request → persist REQUESTED |
| TM-01 | Tour Manager | Chuyển booking sang sale khác | 4 | Medium | Mở workload → chọn booking → chọn sale → reassign |
| TM-02 | Tour Manager | Gán sale cho booking | 4 | Medium | Mở queue → chọn sale → assign → persist |
| TM-03 | Tour Manager | Xuất bản template hợp đồng | 4 | Medium | Mở editor → soạn → publish version immut. → persist |
| TM-04 | Tour Manager | Xem khối lượng việc sales | 2 | Simple | Mở workload → đọc |
| TM-05 | Tour Manager | Gán operator cho kế hoạch vận hành | 4 | Medium | Mở plan → chọn operator → assign → persist |
| TM-06 | Tour Manager | Duyệt kế hoạch vận hành | 5 | Medium | Mở review → rà soát tab → approve → persist APPROVED |
| TM-07 | Tour Manager | Trả kế hoạch về operator | 4 | Medium | Mở review → ghi chú → return → persist PLANNING |
| TM-08 | Tour Manager | Xác minh chứng từ bảo hiểm | 3 | Medium | Mở chứng từ → verify → persist |
| TM-09 | Tour Manager | Xem analytics vận hành | 2 | Simple | Mở dashboard TM → đọc |
| TM-10 | Tour Manager | Duyệt báo cáo sau tour | 4 | Medium | Mở báo cáo → approve hoặc reject+note → persist |
| TM-11 | Tour Manager | Xem chi tiết / xuất báo cáo đóng tour | 2 | Simple | Mở detail → đọc hoặc export |
| TM-12 | TM / Admin | Duyệt hàng đợi hủy chuyến đã chốt | 5 | Medium | Mở queue → xem quote → reject hoặc execute → persist |
| OPS-01 | Operator | Claim kế hoạch vận hành | 3 | Medium | Mở queue → claim → persist PLANNING |
| OPS-02 | Operator | Soạn kế hoạch (hạng mục, xe, checkpoint, prep) | 6 | Medium | Mở workspace → xe → checkpoint → hạng mục → prep → persist |
| OPS-03 | Operator | Gán HDV / bảng phân công | 5 | Medium | Mở board → tìm HDV rảnh → gán xe → place/clear → persist |
| OPS-04 | Operator | Phân học sinh và người đi kèm vào xe | 5 | Medium | Mở seating → chọn HS/accompanying → gán xe → persist |
| OPS-05 | Operator | Upload chứng từ bảo hiểm | 4 | Medium | Mở tab BH → chọn file → upload → persist |
| OPS-06 | Operator | Gửi kế hoạch đi duyệt | 3 | Medium | Ready-check → submit → persist IN_REVIEW |
| OPS-07 | Operator / TM | Khóa kế hoạch (READY) | 3 | Medium | Ready-check → lock → persist READY |
| OPS-08 | Operator / TM | Khóa roster | 3 | Medium | Xác nhận điều kiện → lockRoster → persist |
| OPS-09 | Operator / TM | Phát gói consent | 4 | Medium | Mở roster → dispatch → persist lời mời consent |
| OPS-10 | Operator / School | Mời phụ huynh | 4 | Medium | Chọn phụ huynh → invite/resend → persist |
| OPS-11 | Operator | Mời người lớn đi kèm hiện trường | 4 | Medium | Chọn accompanying → invite → persist |
| OPS-12 | Operator / School | Import và CRUD roster | 6 | Medium | Mở roster → import Excel hoặc CRUD HS → y tế → accompanying → persist |
| OPS-13 | Operator / TM | Bắt đầu tour | 3 | Medium | Confirm start → persist IN_PROGRESS → cascade ONGOING |
| OPS-14 | Operator / TM | Đóng tour (điểm danh cuối, báo cáo, quyết toán) | 6 | Medium | Điểm danh cuối → checklist → complete → báo cáo → settlement → persist |
| CAT-01 | Staff | Quản lý điểm đến | 5 | Medium | Mở form → điền → check trùng → lưu → activate/deactivate |
| CAT-02 | Staff | Quản lý hoạt động | 4 | Medium | Mở form → gắn destination → lưu → activate |
| CAT-03 | Staff | Quản lý gói tour (CRUD, lịch trình, ảnh, publish) | 7 | Medium | Info → itinerary → ảnh → publish/archive (không còn tag UI) |
| CAT-04 | Staff | Quản lý danh mục hướng dẫn viên | 4 | Medium | Đăng ký từ account → giấy phép → activate |
| CAT-05 | Staff | Quản lý bài blog | 5 | Medium | Soạn → cover → publish/archive → persist |
| ADM-01 | Admin | Tạo / khóa / mở / đổi role tài khoản | 5 | Medium | Mở users → tạo hoặc chọn → đổi role/lock → persist |
| ADM-02 | Admin | Phân quyền theo role | 4 | Medium | Mở role → sửa permission → lưu → persist |
| ADM-03 | Admin | Xem audit log | 2 | Simple | Mở log → lọc/đọc |
| ADM-04 | Admin | Xem và thu hồi phiên đăng nhập | 3 | Medium | Mở sessions → chọn → revoke |
| ADM-05 | Admin | Xem trường đã đăng ký | 2 | Simple | Mở list → lọc/đọc |
| ADM-06 | Admin | Sửa chính sách hệ thống | 4 | Medium | Mở policy → sửa (gồm TOUR_CANCELLATION) → lưu |
| ADM-07 | Admin | Cấu hình trang liên hệ | 4 | Medium | Mở form CMS → sửa → PUT persist |
| ADM-08 | Admin | Quản lý chatbot AI | 6 | Medium | Config → FAQ → knowledge chunk → reindex |
| ADM-09 | Admin | Quản lý kho media S3 | 4 | Medium | Upload hoặc xóa object → persist |
| ADM-10 | Admin | Kiểm duyệt media | 4 | Medium | Mở queue → approve/hide/delete → persist |
| ADM-11 | Admin | Quản lý chính sách lưu trữ | 4 | Medium | Mở retention → sửa → lưu |
| PAR-01 | Guest (invite) | Nhận lời mời và đặt mật khẩu | 4 | Medium | Mở token → accept → set password → persist |
| PAR-02 | Parent | Liên kết con với chuyến đi (OTP) | 5 | Medium | Chọn ứng viên → gửi OTP → nhập OTP → persist trip-link |
| PAR-03 | Parent | Xem danh sách con, tour hiện tại, lịch sử | 2 | Simple | Mở dashboard → đọc |
| PAR-04 | Parent | Cập nhật ghi chú y tế của con | 3 | Medium | Mở form → sửa → upsert |
| PAR-05 | Parent | Ủy quyền điểm danh khuôn mặt | 3 | Medium | Mở grant → xác nhận → persist FACE |
| PAR-07 | Parent | Đăng ký / cập nhật mẫu khuôn mặt | 5 | Medium | Mở enroll → chụp → upload → embedding → persist |
| PAR-08 | Parent | Xem media đã duyệt của con | 2 | Simple | Mở timeline/newsfeed → xem |
| PAR-10 | Parent | Gửi đánh giá sau tour | 4 | Medium | Mở form → điền → submit → persist |
| PAR-12 | Parent đi kèm | Upload media tour | 4 | Medium | Mở timeline → chọn file → upload → persist |
| FLD-01 | Guide / Teacher | Xem dashboard và lịch trình hiện trường | 2 | Simple | Mở dashboard/itinerary → đọc |
| FLD-02 | Guide / Teacher | Điểm danh (mặt / thủ công, online / offline) | 6 | Medium | Mở → start → chấm mặt hoặc tay → override nếu cần → close → sync |
| FLD-03 | Guide / Teacher | Ghi nhận sĩ số thực tế | 4 | Medium | Mở headcount → nhập/chụp → submit → persist |
| FLD-04 | Teacher | Xác nhận kiểm xe bằng OTP | 5 | Medium | Mở checklist → điền → gửi OTP → nhập OTP → persist |
| FLD-05 | Guide / Teacher | Hoàn thành checkpoint / xác nhận tới nơi | 5 | Medium | Mở lịch trình → chọn mốc → complete hoặc lý do đến tay → persist |
| FLD-06 | Guide / Teacher | Xem cảnh báo dị ứng thực phẩm | 2 | Simple | Mở list → đọc |
| FLD-07 | Guide / Teacher | Báo cáo sự cố + đính kèm bằng chứng | 5 | Medium | Mở form → điền → submit → đính file |
| FLD-08 | Guide / Teacher | Báo học sinh thất lạc và bản đồ tìm kiếm | 5 | Medium | Mở missing → chọn HS → submit → mở search-map |
| FLD-09 | Guide / Teacher | Resolve sự cố tại hiện trường | 3 | Medium | Mở detail → resolve → persist |
| FLD-10 | Guide / Teacher | Upload / like / comment media | 5 | Medium | Mở timeline → upload → like hoặc comment → persist |
| FLD-11 | Guide / Teacher | Tham gia đóng tour | 4 | Medium | Mở closing → checklist / điểm danh cuối → confirm |
| FLD-12 | Teacher | Gửi đánh giá sau tour | 4 | Medium | Mở form → điền → submit → persist |
| INC-01 | TM / Ops / Admin | Xem hàng đợi sự cố | 2 | Simple | Mở queue → đọc |
| INC-02 | Tour Manager | Acknowledge sự cố | 3 | Medium | Chọn sự cố → ack → persist ACKNOWLEDGED |
| INC-03 | Tour Manager | Escalate sự cố | 3 | Medium | Chọn sự cố → escalate → persist ESCALATED |
| INC-04 | Tour Manager | Resolve sự cố back-office | 4 | Medium | Mở detail → ghi chú → resolve → persist |
| MED-01 | Staff | Xem media tour phía staff | 2 | Simple | Mở gallery → xem |
| MED-02 | Staff | Ẩn / xóa media theo policy; retry face | 4 | Medium | Chọn item → hide/delete/retry → persist |
| MED-03 | Staff | Tìm ảnh học sinh / media | 4 | Medium | Mở search → nhập query → xem kết quả → mở item |
| TRK-01 | Staff / Guide / Parent | Xem tour đang chạy và snapshot vị trí | 5 | Medium | Mở Theo dõi → chọn chuyến → snapshot → SSE → chọn HDV/xe |
| TRK-02 | Staff | Claim ca giám sát tracking | 3 | Medium | Mở tracking → claim → persist |
| TRK-03 | Staff | Acknowledge / resolve cảnh báo GPS | 5 | Medium | Xem alert → chọn → ack hoặc resolve+note → persist |
| TRK-04 | Guide / Staff | Báo cáo mất tín hiệu GPS | 3 | Medium | GPS gate chặn → chọn lý do → POST gps-gap-reports |
| SYS-01 | Guide (device) | HDV phát telemetry GPS điện thoại | 2 | Simple | Cho quyền GPS máy → POST /telemetry chạy nền |

## Không đưa vào 114

| ID / hạng mục | Lý do |
|---|---|
| PAR-06 Consent in-app OTP | File `TripConsentPage` có, **chưa gắn router**; luồng live là PUB-08 |
| PAR-09 Xem sự cố theo con | API `by-student` có; màn mobile TODO |
| PAR-11 Xem GPS của con | Trùng TRK-01 |
| SYS-02 Cascade booking khi start/complete plan | Hệ thống, không UI |
| Job cron | Hết hạn invite, nhắc face, auto-decline FACE, retention, GPS watch |
| DevTools / reindex / demo | Không phải UC nghiệp vụ |
| Anonymization, livestream, GPS hardware, pre-trip checklist, confirm handover, tracking policy, kho xe/nhà xe, tag gói tour (UI) | Đã gỡ hoặc không còn màn người dùng |

## Thay đổi so với bản đếm 103 (18 Simple / 85 Medium)

- **+ hủy chuyến muộn:** SCH-12, SAL-13, TM-12
- **+ GPS gap:** TRK-04
- Tách thêm các màn **chỉ đọc** thành Simple (booking list, plan view, media, sự cố, analytics, audit…)
- Loại khỏi đếm: anonymization, pre-trip, handover, transport provider, vehicle fleet master, paper consent ghi, like/mark-read/tìm trường như UC riêng (gộp vào UC cha hoặc helper)

Bảng UC-01…UC-114 kiểu SRS **không dùng** để phân loại. ID chuẩn theo code: AUTH/PUB/SCH/SAL/TM/OPS/CAT/ADM/PAR/FLD/INC/MED/TRK/SYS trong `02-Requirement/uc-catalog-from-code.md`.
