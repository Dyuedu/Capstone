# Tóm tắt các luồng nghiệp vụ quan trọng

Tài liệu này tóm gọn các luồng nghiệp vụ chính dựa trên:

- `Report3_Software_Requirement_Specification.docx.md`
- `business_rule.md`
- `traceability_matrix.md`

Mục tiêu là diễn giải lại các luồng quan trọng theo cách dễ hiểu, dễ dùng cho review requirement, thuyết trình, thiết kế màn hình và kiểm thử.

## 1. Tổng quan hệ thống

Hệ thống hỗ trợ quản lý tour học sinh theo toàn bộ vòng đời:

```text
Trường tìm tour
-> gửi yêu cầu đặt tour
-> Sales tư vấn và gửi proposal
-> Trường chấp nhận và xử lý hợp đồng
-> Upload danh sách học sinh
-> Xác nhận phụ huynh, giấy phép và quyền riêng tư
-> Lập kế hoạch vận hành
-> Thực hiện tour ngoài hiện trường
-> Điểm danh, theo dõi GPS, xử lý sự cố, media/livestream
-> Kết thúc tour
-> Báo cáo, lưu trữ, thanh toán
```

Các vai trò chính:

- `School Representative`: đại diện trường, tạo booking, upload danh sách học sinh, theo dõi tour của trường.
- `Parent`: xem thông tin con, trạng thái tour, thông báo, media/livestream nếu được phép.
- `Teacher`: giám sát học sinh, điểm danh, hỗ trợ xác nhận an toàn.
- `Tour Guide`: điều phối hiện trường, điểm danh, cập nhật hoạt động, báo cáo sự cố.
- `Sales Staff`: tiếp nhận booking, tư vấn, lập proposal, theo dõi hợp đồng.
- `Tour Operator Staff`: lập kế hoạch vận hành, phân bổ xe, hướng dẫn viên, tracker, checkpoint.
- `Tour Manager`: duyệt hợp đồng, duyệt kế hoạch, giám sát vận hành, xem báo cáo.
- `Admin`: quản trị tài khoản, phân quyền, chính sách hệ thống và audit log.

## 2. Luồng khám phá tour và đăng nhập

Người dùng chưa đăng nhập có thể xem website công khai, bao gồm danh sách tour, gói tour, chi tiết lịch trình, tin tức và thông tin liên hệ. Đây là điểm vào để trường học hoặc phụ huynh tìm hiểu dịch vụ.

Khi cần thực hiện các nghiệp vụ như đặt tour, xem thông tin con, quản lý danh sách học sinh, lập kế hoạch, điểm danh hoặc theo dõi tour, người dùng phải đăng nhập. Hệ thống phân quyền theo vai trò, nên mỗi người chỉ thấy dữ liệu và chức năng đúng với trách nhiệm của mình.

Điểm kiểm soát quan trọng:

- Nội dung công khai không cần đăng nhập.
- Các nghiệp vụ nội bộ bắt buộc đăng nhập.
- Không cho truy cập chéo dữ liệu giữa các vai trò.
- Phiên đăng nhập hết hạn theo chính sách bảo mật.

## 3. Luồng đặt tour, proposal và hợp đồng

Luồng này bắt đầu khi đại diện trường gửi yêu cầu đặt tour. Yêu cầu gồm ngày dự kiến, điểm đến, số lượng học sinh, nhu cầu đặc biệt và ghi chú.

Các bước chính:

1. `School Representative` tạo yêu cầu đặt tour.
2. Hệ thống ghi nhận yêu cầu ở trạng thái chờ xử lý.
3. `Sales Staff` kiểm tra tính khả thi: thông tin đã đủ chưa, lịch có phù hợp không, sức chứa có đáp ứng không.
4. Nếu yêu cầu không hợp lệ, Sales từ chối và ghi lý do.
5. Nếu hợp lệ, Sales tạo proposal gồm lịch trình, chi phí và điều kiện dịch vụ.
6. Trường xem proposal.
7. Nếu trường chưa đồng ý, Sales chỉnh sửa và gửi lại.
8. Nếu trường đồng ý, hệ thống tạo booking chính thức.
9. Trường và Sales xử lý hợp đồng.
10. `Tour Manager` duyệt hợp đồng.
11. Booking được xác nhận và chuyển sang giai đoạn vận hành.

Điểm kiểm soát quan trọng:

- Trạng thái booking phải đi đúng thứ tự, không được nhảy trạng thái tùy tiện.
- Một booking chỉ nên có một proposal đang hiệu lực tại một thời điểm.
- Booking chỉ được `confirmed` khi hợp đồng đã được upload và duyệt.
- Các hành động như từ chối, sửa proposal, duyệt hợp đồng cần được ghi log.

## 4. Luồng upload danh sách học sinh và liên kết phụ huynh

Sau khi booking đã được chấp nhận, trường upload danh sách học sinh bằng file roster. File này thường là CSV hoặc Excel và phải theo mẫu hệ thống quy định.

Các bước chính:

1. `School Representative` upload roster cho tour.
2. Hệ thống kiểm tra định dạng, cột bắt buộc, mã học sinh và dữ liệu trùng lặp.
3. Nếu file lỗi, hệ thống báo chi tiết để trường sửa.
4. Nếu hợp lệ, hệ thống lưu roster và gán học sinh vào tour.
5. Phụ huynh liên kết với con dựa trên dữ liệu roster.
6. Trường hoặc giáo viên xác nhận các thông tin cần thiết nếu có.

Điểm kiểm soát quan trọng:

- Roster là nguồn dữ liệu gốc để biết học sinh nào thuộc tour nào.
- Không nên cho phụ huynh tự nhập tên con rồi tự liên kết nếu chưa có đối chiếu với roster.
- Dữ liệu sức khỏe, dị ứng, ghi chú y tế là dữ liệu nhạy cảm.
- Phụ huynh chỉ xem được thông tin của con mình.

## 5. Luồng hồ sơ, ủy quyền và quyền riêng tư

Trước khi tour diễn ra, hệ thống cần biết học sinh nào được phép tham gia các hoạt động xử lý dữ liệu nhạy cảm như chụp ảnh, nhận diện khuôn mặt, livestream, theo dõi vị trí hoặc xử lý thông tin cá nhân.

Trong phạm vi MVP, trạng thái ủy quyền chính thức chủ yếu dựa trên xác nhận của trường hoặc giáo viên được ủy quyền theo giấy tờ ngoài hệ thống. Phụ huynh có thể xem trạng thái, nhưng không nhất thiết là người trực tiếp phê duyệt số hóa trong app.

Các bước chính:

1. Trường thu thập hoặc xác nhận giấy phép từ phụ huynh theo quy trình thực tế.
2. `School Representative` hoặc `Teacher` cập nhật trạng thái ủy quyền vào hệ thống.
3. Hệ thống gán trạng thái ủy quyền với từng học sinh và từng loại quyền.
4. Các tính năng như face attendance, media, livestream, tracker kiểm tra quyền trước khi cho sử dụng.

Điểm kiểm soát quan trọng:

- Không có ủy quyền hợp lệ thì không được dùng nhận diện khuôn mặt.
- Không có quyền media/livestream thì không được hiển thị học sinh trong nội dung chia sẻ.
- Thay đổi ủy quyền cần tạo bản ghi mới hoặc có lịch sử, không được sửa âm thầm.
- Đây là nhóm nghiệp vụ liên quan trực tiếp đến bảo mật và quyền riêng tư.

## 6. Luồng đăng ký khuôn mặt và sinh trắc học

Nếu học sinh đã có ủy quyền sử dụng nhận diện khuôn mặt, giáo viên hoặc người có quyền có thể thực hiện đăng ký khuôn mặt.

Các bước chính:

1. `Teacher` chọn học sinh cần đăng ký khuôn mặt.
2. Hệ thống kiểm tra học sinh có ủy quyền hợp lệ hay không.
3. Teacher chụp mẫu khuôn mặt.
4. Hệ thống gửi mẫu sang dịch vụ nhận diện, ví dụ `CompreFace`.
5. Dịch vụ kiểm tra chất lượng ảnh, tính hợp lệ và dữ liệu trùng lặp.
6. Nếu mẫu không đạt, Teacher chụp lại.
7. Nếu mẫu đạt, hệ thống lưu embedding đã mã hóa.
8. Học sinh sẵn sàng được điểm danh bằng nhận diện khuôn mặt.

Điểm kiểm soát quan trọng:

- Nhận diện khuôn mặt chỉ là công cụ hỗ trợ điểm danh.
- Kết quả nhận diện cần được Teacher hoặc Tour Guide xác nhận.
- Dữ liệu sinh trắc học phải được mã hóa và giới hạn quyền truy cập.
- Chỉ thực hiện đăng ký khi có ủy quyền hợp lệ.

## 7. Luồng lập kế hoạch vận hành

Sau khi booking đã được xác nhận, bộ phận vận hành tạo `Operation Plan`. Đây là kế hoạch chi tiết để đưa tour từ trạng thái đã bán sang trạng thái sẵn sàng thực hiện.

Các bước chính:

1. `Tour Operator Staff` tạo operation plan từ booking đã confirmed.
2. Phân chia nhóm học sinh, giáo viên phụ trách và hướng dẫn viên.
3. Gán xe, tài xế, thiết bị tracker nếu có.
4. Tạo lịch trình chi tiết và các checkpoint.
5. Bổ sung danh sách điểm danh, liên hệ khẩn cấp và ghi chú an toàn.
6. Hệ thống kiểm tra ràng buộc về sức chứa, lịch làm việc, số lượng người và tài nguyên.
7. `Tour Manager` xem và duyệt kế hoạch.
8. Nếu bị từ chối, kế hoạch quay lại để sửa.
9. Nếu được duyệt, kế hoạch được khóa.
10. Hệ thống publish kế hoạch xuống app cho các vai trò hiện trường.

Điểm kiểm soát quan trọng:

- Chỉ booking đã confirmed mới được lập operation plan.
- Kế hoạch phải có checkpoint, xe, hướng dẫn viên, danh sách học sinh và liên hệ khẩn cấp.
- Không được vượt sức chứa xe.
- Hướng dẫn viên, Teacher, xe và tracker không được trùng lịch bất hợp lý.
- Sau khi khóa, việc thay đổi phải có quyền và lý do rõ ràng.

## 8. Luồng thực hiện tour và điểm danh

Khi tour bắt đầu, `Tour Guide` và `Teacher` sử dụng mobile app để vận hành ngoài hiện trường. Trong từng checkpoint, họ thực hiện điểm danh và cập nhật trạng thái.

Các bước chính:

1. Tour Guide bắt đầu tour hoặc bắt đầu một phase/checkpoint.
2. Teacher hoặc Tour Guide thực hiện điểm danh.
3. Điểm danh có thể bằng nhận diện khuôn mặt hoặc thủ công.
4. Hệ thống so sánh số học sinh đã điểm danh với roster.
5. Nếu đủ số lượng, dashboard cập nhật trạng thái an toàn.
6. Nếu thiếu học sinh, người phụ trách kiểm tra thủ công.
7. Nếu vẫn thiếu, hệ thống tạo cảnh báo missing student.
8. Tour Guide cập nhật tiến độ, ghi chú, hình ảnh hoặc sự cố nếu có.

Điểm kiểm soát quan trọng:

- Điểm danh phải gắn với checkpoint hoặc hoạt động cụ thể.
- Face attendance không thay thế hoàn toàn xác nhận của con người.
- Điểm danh thủ công hoặc override cần ghi lý do.
- Nếu lệch số lượng học sinh, hệ thống phải cảnh báo sớm.

## 9. Luồng GPS, tracker và hiển thị cho phụ huynh

Hệ thống hỗ trợ theo dõi vị trí xe, nhóm hoặc một số học sinh cần giám sát đặc biệt bằng tracker. Dữ liệu này dùng để hỗ trợ an toàn và giám sát vận hành.

Các bước chính:

1. Operation Plan gán tracker cho xe, nhóm hoặc đối tượng cần theo dõi.
2. Khi tour diễn ra, tracker gửi vị trí về hệ thống.
3. Dashboard nội bộ hiển thị trạng thái di chuyển.
4. Phụ huynh nhận thông tin đã được xử lý phù hợp với quyền của mình.
5. Khi tour kết thúc, hệ thống dừng realtime tracking và thu hồi hoặc unpair tracker.

Điểm kiểm soát quan trọng:

- Phụ huynh không nhất thiết được xem raw GPS chi tiết.
- Phụ huynh chỉ thấy thông tin liên quan đến con mình và tour được phép.
- Tracking phải bị tắt sau khi tour đóng.
- Tracker cần được thu hồi, unpair và đánh dấu khả dụng lại.

## 10. Luồng sự cố, khẩn cấp và missing student

Đây là nhóm nghiệp vụ quan trọng nhất về an toàn. Sự cố có thể là học sinh bị thương, lạc đoàn, mất liên lạc, vấn đề xe, thời tiết, địa điểm hoặc tình huống khẩn cấp khác.

Các bước chính:

1. Teacher hoặc Tour Guide phát hiện sự cố.
2. Tạo incident trên mobile app.
3. Nhập loại sự cố, mức độ ưu tiên, mô tả, địa điểm, thời gian và học sinh liên quan.
4. Hệ thống gửi thông báo đến Tour Manager và các vai trò liên quan.
5. Người phụ trách cập nhật tiến trình xử lý.
6. Nếu là missing student, hệ thống kích hoạt cảnh báo nghiêm trọng hơn.
7. Khi sự cố được xử lý, người có quyền đóng incident.
8. Incident được lưu lại để báo cáo sau tour.

Điểm kiểm soát quan trọng:

- Missing student phải được ưu tiên cao.
- Mỗi thay đổi trạng thái incident cần có log.
- Incident chưa xử lý xong cần được đưa vào báo cáo hậu kiểm.
- Hệ thống thông báo theo mức độ ưu tiên, không chỉ gửi thông báo thông thường.

## 11. Luồng media và livestream

Trong tour, Tour Guide có thể upload ảnh/video hoặc bắt đầu livestream để phụ huynh theo dõi. Tuy nhiên, đây là nghiệp vụ bị ràng buộc mạnh bởi quyền riêng tư.

Các bước chính:

1. Tour Guide chọn hoạt động hoặc checkpoint.
2. Tour Guide upload media hoặc yêu cầu bắt đầu livestream.
3. Hệ thống kiểm tra quyền media/livestream của học sinh liên quan.
4. Nếu không hợp lệ, hệ thống từ chối và hiển thị lý do.
5. Nếu hợp lệ, hệ thống tạo phiên livestream bảo mật hoặc lưu media.
6. Media có thể cần kiểm duyệt trước khi hiển thị.
7. Phụ huynh nhận thông báo và xem nội dung nếu có quyền.
8. Sau tour, livestream dừng và quyền truy cập bị giới hạn theo chính sách lưu trữ.

Điểm kiểm soát quan trọng:

- Chỉ học sinh có quyền media/livestream mới được xuất hiện trong nội dung được chia sẻ.
- Phụ huynh chỉ xem nội dung liên quan đến tour hoặc con mình.
- Livestream chỉ nên hoạt động khi tour đang live.
- Media cần có kiểm duyệt và chính sách retention.

## 12. Luồng kết thúc tour và báo cáo sau tour

Khi tour kết thúc, Tour Guide thực hiện đóng tour. Hệ thống không nên cho đóng tour nếu các bước an toàn cuối chưa hoàn thành.

Các bước chính:

1. Tour Guide chọn `End Tour`.
2. Hệ thống kiểm tra checklist kết thúc.
3. Checklist gồm điểm danh cuối, bàn giao học sinh, trạng thái incident, xác nhận điểm đến hoặc cuối hành trình và tracker.
4. Nếu checklist chưa đạt, hệ thống yêu cầu hoàn tất trước khi đóng tour.
5. Nếu đạt, hệ thống freeze dữ liệu điểm danh.
6. Hệ thống đóng realtime tracking và livestream.
7. Incident còn mở được chuyển sang xử lý sau tour.
8. Hệ thống tạo báo cáo vận hành.
9. Tour Manager xem lịch sử, xuất báo cáo và đánh giá tour.

Điểm kiểm soát quan trọng:

- Không đóng tour khi điểm danh cuối chưa hoàn tất.
- Dữ liệu điểm danh sau khi freeze không nên sửa tùy tiện.
- Realtime location và livestream phải ngừng sau khi tour kết thúc.
- Báo cáo chỉ nên tạo khi các session điểm danh đã đóng.

## 13. Luồng thanh toán, hóa đơn và hoàn tiền

Nghiệp vụ tài chính gắn với booking, proposal và hợp đồng. Sau khi tour được chấp nhận, hệ thống có thể phát sinh invoice, ghi nhận thanh toán và xử lý hoàn tiền nếu có thay đổi hoặc hủy tour.

Các bước chính:

1. Hệ thống tạo invoice dựa trên booking/proposal đã chấp nhận.
2. Trường hoặc bên liên quan thực hiện thanh toán.
3. Hệ thống ghi nhận trạng thái payment.
4. Nếu có hủy tour hoặc điều chỉnh, hệ thống xử lý refund theo quy định.
5. Sales, Tour Manager hoặc Admin theo dõi lịch sử tài chính.

Điểm kiểm soát quan trọng:

- Payment phải gắn với booking rõ ràng.
- Refund cần có lý do, trạng thái và lịch sử xử lý.
- Dữ liệu tài chính cần được phân quyền chặt chẽ.

## 14. Luồng thông báo

Thông báo xuất hiện ở nhiều nghiệp vụ: booking, proposal, hợp đồng, roster, authorization, operation plan, điểm danh, missing student, incident, media và kết thúc tour.

Các bước chính:

1. Một sự kiện nghiệp vụ xảy ra.
2. Hệ thống xác định người cần nhận thông báo.
3. Hệ thống xác định mức độ ưu tiên.
4. Gửi thông báo qua app hoặc kênh được cấu hình.
5. Người dùng xem chi tiết và thực hiện hành động nếu cần.

Điểm kiểm soát quan trọng:

- Sự cố an toàn và missing student phải có độ ưu tiên cao.
- Phụ huynh chỉ nhận thông báo liên quan đến con mình.
- Thông báo nên có liên kết đến màn hình xử lý tương ứng.

## 15. Luồng quản trị, bảo mật và audit

Admin quản lý tài khoản, vai trò, phân quyền, chính sách riêng tư, thời hạn lưu trữ dữ liệu và cấu hình hệ thống.

Các hành động quan trọng cần audit:

- Đăng nhập và truy cập dữ liệu nhạy cảm.
- Tạo, sửa, từ chối booking.
- Gửi và duyệt proposal.
- Upload và duyệt hợp đồng.
- Upload roster.
- Cập nhật authorization.
- Đăng ký khuôn mặt.
- Override điểm danh.
- Tạo và đóng incident.
- Khóa hoặc sửa operation plan.
- Xử lý payment/refund.

Điểm kiểm soát quan trọng:

- Audit log không nên bị sửa hoặc xóa tùy tiện.
- Phân quyền phải dựa trên vai trò và phạm vi dữ liệu.
- Dữ liệu cá nhân cần có retention/anonymization theo chính sách.

## 16. Tóm tắt các luồng cốt lõi

Nếu cần nhìn nhanh, có thể gom hệ thống thành 7 luồng lớn:

1. **Sales và Booking**: trường gửi yêu cầu, Sales tư vấn, proposal, hợp đồng, confirmed booking.
2. **Student và Parent Data**: upload roster, liên kết phụ huynh, quản lý thông tin học sinh.
3. **Authorization và Privacy**: xác nhận quyền sử dụng ảnh, face, livestream, tracker và dữ liệu cá nhân.
4. **Operation Planning**: lập kế hoạch tour, gán xe, hướng dẫn viên, giáo viên, tracker, checkpoint và khóa kế hoạch.
5. **Field Execution**: bắt đầu tour, điểm danh, cập nhật tiến độ, theo dõi an toàn.
6. **Safety và Incident**: missing student, sự cố, khẩn cấp, thông báo ưu tiên, log xử lý.
7. **Post-Tour Governance**: đóng tour, freeze dữ liệu, báo cáo, lưu trữ, thanh toán và audit.

Trong đó, mục tiêu nghiệp vụ trung tâm không chỉ là bán tour, mà là đảm bảo an toàn học sinh và kiểm soát dữ liệu trong toàn bộ vòng đời tour: trước tour, trong tour và sau tour.
