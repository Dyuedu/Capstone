# Mobile Test Checklist - VentourKids

## Thông Tin Chung

- [ ] Build đúng môi trường test/staging, API base URL trỏ đúng backend.
- [ ] Test trên Android thật.
- [ ] Test trên iOS thật hoặc simulator iOS nếu chưa có thiết bị.
- [ ] Test ít nhất 3 vai trò: Phụ huynh, Giáo viên, Hướng dẫn viên.
- [ ] Test trạng thái mạng: online, mất mạng, mạng chập chờn, token hết hạn.
- [ ] Kiểm tra không lộ token, mật khẩu, dữ liệu nhạy cảm trong log.

## Xác Thực Và Tài Khoản

- [ ] Đăng nhập thành công bằng email/số điện thoại hợp lệ.
- [ ] Đăng nhập thất bại hiển thị lỗi đúng khi sai mật khẩu.
- [ ] Token hết hạn tự refresh hoặc điều hướng đăng nhập đúng.
- [ ] Đăng xuất xóa session local và quay về màn login.
- [ ] Đăng ký phụ huynh mới thành công.
- [ ] Quên mật khẩu gửi OTP thành công.
- [ ] Xác thực OTP đúng điều hướng sang bước tiếp theo.
- [ ] OTP sai/hết hạn hiển thị lỗi dễ hiểu.
- [ ] Link mời `/invite/:token` mở đúng màn nhận lời mời.
- [ ] Set password từ invite thành công.
- [ ] Hồ sơ cá nhân tải đúng thông tin người dùng.

## Đa Ngôn Ngữ

- [ ] Header/mobile có bộ chuyển đổi tiếng Việt, tiếng Anh, tiếng Hàn.
- [ ] Đổi ngôn ngữ cập nhật `Accept-Language` cho API request mới.
- [ ] Ngôn ngữ đã chọn được lưu lại sau khi tắt/mở app.
- [ ] Không còn chuỗi tiếng Việt mojibake, không dấu sai, hoặc lỗi chính tả rõ ràng.
- [ ] Màn login, dashboard, notification, incident, media, newsfeed hiển thị đúng theo ngôn ngữ đã chọn.

## Dashboard Phụ Huynh

- [ ] Dashboard tải được danh sách con và tour đang diễn ra.
- [ ] Khi không có tour active, hiển thị empty state đúng.
- [ ] Bấm xem ảnh/video của con điều hướng đúng newsfeed/media timeline.
- [ ] Bấm báo sự cố điều hướng đúng màn tạo incident.
- [ ] Các thẻ trạng thái GPS, đồng ý hình ảnh, livestream hiển thị đúng dữ liệu.
- [ ] Pull-to-refresh cập nhật dữ liệu mới.

## Dashboard Hướng Dẫn Viên

- [ ] Dashboard tải đúng tour được phân công.
- [ ] Mở lịch trình/checkpoint đúng tour.
- [ ] Mở điểm danh offline đúng tour.
- [ ] Mở tracking đúng operation plan.
- [ ] Mở livestream setup đúng tour/checkpoint.
- [ ] Mở media timeline/newsfeed đúng tour.

## Dashboard Giáo Viên

- [ ] Dashboard tải đúng tour/lớp liên quan.
- [ ] Xem danh sách học sinh đúng quyền.
- [ ] Mở newsfeed/media theo tour đúng.
- [ ] Không thấy chức năng ngoài quyền của giáo viên.

## Checklist Giáo Viên Trước Khi Bắt Đầu Chuyến Đi

- [ ] Giáo viên/GVCN thấy đúng tour sắp diễn ra của lớp mình.
- [ ] Thông tin tour trước giờ khởi hành hiển thị đúng: tên tour, ngày giờ, điểm tập trung, xe/nhóm nếu có.
- [ ] Danh sách học sinh tham gia tour tải đầy đủ và đúng lớp.
- [ ] Học sinh không tham gia/vắng mặt/đã hủy không bị lẫn vào danh sách đi tour.
- [ ] Mỗi học sinh hiển thị thông tin cần thiết: tên, lớp, mã học sinh, phụ huynh/người liên hệ nếu backend có trả.
- [ ] Trạng thái consent của từng học sinh hiển thị đúng: hình ảnh, face attendance, livestream/GPS nếu áp dụng.
- [ ] Học sinh thiếu consent quan trọng được cảnh báo rõ trước khi bắt đầu chuyến đi.
- [ ] Giáo viên xem được ghi chú sức khỏe/dị ứng/yêu cầu đặc biệt nếu có quyền.
- [ ] Không hiển thị ghi chú nhạy cảm cho tài khoản không đủ quyền.
- [ ] Giáo viên kiểm tra được danh sách phụ huynh liên hệ khẩn cấp.
- [ ] Bấm gọi/nhắn tin phụ huynh không làm crash app khi thiết bị không hỗ trợ.
- [ ] Dữ liệu roster/checklist được cache để dùng khi mất mạng tại điểm tập trung.
- [ ] Pull-to-refresh trước giờ khởi hành cập nhật roster/consent mới nhất.
- [ ] Mở màn điểm danh offline từ checklist đúng tour/checkpoint đầu tiên.
- [ ] Điểm danh thử một học sinh và quay lại checklist không mất trạng thái.
- [ ] Nếu tour chưa đến giờ hoặc chưa được phân công, giáo viên không mở nhầm checklist của tour khác.
- [ ] Nếu checklist chưa sẵn sàng do backend thiếu dữ liệu, app hiển thị lý do và nút thử lại.
- [ ] Sau khi hoàn tất kiểm tra, giáo viên có đường dẫn tiếp tục sang điểm danh/lịch trình/newsfeed phù hợp.

## Tour Và Lịch Trình

- [ ] Danh sách tour tải thành công.
- [ ] Chi tiết tour hiển thị đúng tên, thời gian, địa điểm.
- [ ] Lịch trình hiển thị checkpoint theo thứ tự đúng.
- [ ] Checkpoint đã hoàn thành/đang diễn ra/chưa đến có trạng thái đúng.
- [ ] Khi offline, dùng cache nếu có và hiển thị cảnh báo phù hợp.

## Tracking GPS

- [ ] Màn tracking tải đúng vị trí xe/thiết bị.
- [ ] Vị trí mới cập nhật trên bản đồ/danh sách.
- [ ] Mất tín hiệu GPS hiển thị trạng thái đúng.
- [ ] Sự cố tracking hiển thị đúng danh sách và chi tiết.
- [ ] Thay thế thiết bị bằng scanner hoạt động đúng.
- [ ] Dữ liệu offline outbox được lưu khi mất mạng.
- [ ] Khi có mạng lại, outbox sync thành công và không gửi trùng.

## Điểm Danh Offline

- [ ] Tải danh sách checkpoint và roster khi online.
- [ ] Mở màn điểm danh khi offline vẫn dùng cache.
- [ ] Đánh dấu có mặt/vắng mặt/lý do thành công.
- [ ] Chỉnh sửa điểm danh trước khi sync hoạt động đúng.
- [ ] Sync điểm danh lên server thành công khi có mạng.
- [ ] Sync lỗi hiển thị rõ bản ghi lỗi.
- [ ] Không tạo bản ghi trùng khi sync lại nhiều lần.
- [ ] Test API offline sync controller với dữ liệu hợp lệ.

## Điểm Danh Khuôn Mặt

- [ ] Mở camera thành công và xin quyền camera đúng.
- [ ] Từ chối quyền camera hiển thị hướng dẫn cấp quyền.
- [ ] Chụp/scan khuôn mặt gửi lên server thành công.
- [ ] Match đúng học sinh hiển thị tên và độ tin cậy.
- [ ] Không match hoặc confidence thấp hiển thị trạng thái phù hợp.
- [ ] Phụ huynh enroll khuôn mặt cho con thành công.
- [ ] Upload ảnh enroll lỗi mạng có thông báo đúng.

## Media Timeline

- [ ] Tải danh sách ảnh/video theo tour thành công.
- [ ] Lọc media theo học sinh hoạt động đúng theo quyền.
- [ ] Lọc theo checkpoint/hoạt động hoạt động đúng.
- [ ] Upload ảnh thành công.
- [ ] Upload video thành công.
- [ ] Upload nhiều file không vượt giới hạn.
- [ ] File quá lớn/sai định dạng hiển thị lỗi đúng.
- [ ] Ảnh có face match hiển thị tên học sinh và confidence.
- [ ] Video hiển thị placeholder hoặc thumbnail đúng.

## Newsfeed Và Blog

- [ ] Newsfeed tải được cả media tour và blog đã xuất bản.
- [ ] Lọc tab tất cả/media/blog hoạt động đúng.
- [ ] Blog có ảnh bìa cũ vẫn hiển thị bình thường.
- [ ] Blog có nhiều `media` hiển thị gallery nhiều ảnh/video.
- [ ] Từng ảnh trong bài viết hiển thị học sinh được gắn và face match.
- [ ] Bấm ảnh mở toàn màn hình trên Flutter.
- [ ] Màn hình ảnh toàn màn hình zoom/pan được.
- [ ] Nút back/close từ ảnh toàn màn hình hoạt động đúng.
- [ ] Video trong gallery có biểu tượng play/placeholder, không bị render lỗi như ảnh.
- [ ] Like bài viết/media cập nhật count và trạng thái liked.
- [ ] Comment bài viết/media gửi thành công và cập nhật danh sách.
- [ ] Share bài viết/media chứa đúng tiêu đề, nội dung và URL media.

## Incident

- [ ] Danh sách sự cố tải thành công.
- [ ] Tạo sự cố mới với nội dung bắt buộc thành công.
- [ ] Thiếu trường bắt buộc hiển thị validation đúng.
- [ ] Tạo sự cố mất học sinh điều hướng đúng màn chuyên biệt.
- [ ] Đính kèm ảnh/video bằng picker hoạt động đúng.
- [ ] Upload evidence vào incident có sẵn thành công.
- [ ] File evidence sai định dạng/quá lớn hiển thị lỗi đúng.
- [ ] Chi tiết incident hiển thị trạng thái, mô tả, evidence, timeline đúng.
- [ ] Phụ huynh chỉ thấy incident trong phạm vi được phép.

## Livestream

- [ ] Hướng dẫn viên tạo livestream setup thành công.
- [ ] Màn active stream mở camera/micro theo quyền.
- [ ] Từ chối quyền camera/micro hiển thị hướng dẫn đúng.
- [ ] Phụ huynh mở màn watch xem được stream đang hoạt động.
- [ ] Stream kết thúc điều hướng sang summary/replay phù hợp.
- [ ] Replay tải được session đã kết thúc.
- [ ] Mạng yếu hiển thị trạng thái reconnect hoặc lỗi phù hợp.

## Notification

- [ ] Danh sách thông báo tải thành công.
- [ ] Thông báo chưa đọc/đã đọc hiển thị đúng.
- [ ] Bấm thông báo điều hướng đúng màn liên quan.
- [ ] Pull-to-refresh cập nhật thông báo mới.
- [ ] Push token/FCM device token được đăng ký sau login.
- [ ] Đăng xuất không còn nhận dữ liệu session cũ.

## AI Assistant

- [ ] Mở AI Assistant thành công.
- [ ] Gửi câu hỏi và nhận streaming response.
- [ ] Mất mạng khi đang stream hiển thị lỗi đúng.
- [ ] Không gửi trùng request khi bấm nhiều lần.
- [ ] Nội dung phản hồi không làm vỡ layout mobile.

## Consent Và Liên Kết Con

- [ ] Mở link consent `/consent/:token` đúng màn.
- [ ] Đồng ý/từ chối consent thành công.
- [ ] Token consent sai/hết hạn hiển thị lỗi đúng.
- [ ] Luồng liên kết con cho phụ huynh hoạt động đúng.
- [ ] Phụ huynh có nhiều con chọn đúng child trước khi xem ảnh/newsfeed.

## Dữ Liệu Test Nghiệp Vụ Bắt Buộc

- [ ] Có ít nhất 1 trường học active, 1 lớp, 1 giáo viên/GVCN và danh sách học sinh thuộc đúng lớp.
- [ ] Có phụ huynh đã liên kết 1 con và phụ huynh đã liên kết nhiều con để test chọn child.
- [ ] Có phụ huynh chưa liên kết con để test empty state và luồng nhập/mở invite.
- [ ] Có học sinh đủ consent, thiếu consent hình ảnh, thiếu consent face attendance, thiếu consent GPS/livestream nếu áp dụng.
- [ ] Có học sinh có ghi chú sức khỏe/dị ứng/yêu cầu đặc biệt và học sinh không có ghi chú.
- [ ] Có tour ở các trạng thái: sắp diễn ra, đang diễn ra, đã hoàn thành, đã hủy.
- [ ] Có operation plan đã phân công đủ xe, hướng dẫn viên, tracker, checkpoint, roster.
- [ ] Có operation plan chưa ready hoặc thiếu dữ liệu để test cảnh báo không cho bắt đầu sai.
- [ ] Có tour nhiều xe/nhóm để test lọc roster, attendance, GPS, media và livestream theo đúng phạm vi.
- [ ] Có checkpoint đầu tour, checkpoint giữa tour và checkpoint cuối tour với thời gian/thứ tự rõ ràng.
- [ ] Có tracker đang hoạt động, tracker mất tín hiệu và tracker thay thế để test tracking.
- [ ] Có media đã duyệt, media chờ duyệt, media bị ẩn/từ chối và media có face match.
- [ ] Có livestream đang live, livestream đã kết thúc có replay và tour không có livestream.
- [ ] Có incident mức nhẹ, nghiêm trọng, mất học sinh, đã xử lý và chưa xử lý.
- [ ] Có notification chưa đọc, đã đọc, notification dẫn tới tour, incident, media, livestream và attendance.
- [ ] Có dữ liệu offline pending cho attendance, incident, checkpoint complete và tracker replacement.

## Luồng Nghiệp Vụ End-To-End

- [ ] Phụ huynh nhận invite/liên kết con -> xem tour sắp diễn ra -> kiểm tra consent -> xem dashboard active tour.
- [ ] Giáo viên xem tour lớp mình -> kiểm tra roster/consent/ghi chú sức khỏe -> mở điểm danh trước khởi hành.
- [ ] Hướng dẫn viên xem tour được phân công -> mở lịch trình -> điểm danh checkpoint đầu -> bắt đầu tracking.
- [ ] Hướng dẫn viên hoàn thành checkpoint -> upload media -> phụ huynh thấy media/newsfeed đúng con sau khi được phép.
- [ ] Hướng dẫn viên tạo incident -> phụ huynh/giáo viên liên quan nhận notification -> mở đúng chi tiết incident.
- [ ] Mất học sinh -> tạo incident chuyên biệt -> xem vị trí GPS gần nhất -> cập nhật bằng chứng -> đóng incident khi xử lý xong.
- [ ] Mất mạng trong tour -> thao tác attendance/incident/checkpoint/replacement lưu outbox -> có mạng lại sync không trùng.
- [ ] Kết thúc tour -> chốt attendance cuối -> kiểm tra bàn giao học sinh -> trả tracker -> mở closing summary.
- [ ] Tour hoàn thành -> phụ huynh vẫn xem được media/replay trong phạm vi cho phép nhưng không còn xem live tracking đang chạy.
- [ ] User đăng xuất giữa luồng -> đăng nhập lại đúng vai trò vẫn tiếp tục được luồng nghiệp vụ hợp lệ.

## Nghiệp Vụ Trước Tour

- [ ] Tour chưa đến ngày khởi hành không hiển thị như active tour cho phụ huynh.
- [ ] Tour đã hủy hiển thị trạng thái hủy và không cho mở attendance/tracking/livestream active.
- [ ] Roster trước tour khớp số lượng học sinh trong operation plan.
- [ ] Học sinh mới được thêm vào roster trước khi lock xuất hiện trên mobile sau pull-to-refresh.
- [ ] Học sinh bị loại khỏi roster trước khi lock không còn xuất hiện trong danh sách điểm danh.
- [ ] Sau khi roster bị lock, mobile hiển thị dữ liệu ổn định và không tự trộn bản nháp chưa duyệt.
- [ ] Consent thay đổi trước giờ khởi hành cập nhật đúng trên dashboard phụ huynh, teacher checklist và guide checklist.
- [ ] Học sinh thiếu consent bắt buộc không bị đưa vào tính năng không được phép, ví dụ media face tag/livestream nếu rule chặn.
- [ ] Giáo viên chỉ thấy tour/lớp được phân công, không thấy tour của lớp khác cùng trường.
- [ ] Hướng dẫn viên chỉ thấy tour/xe/nhóm được phân công, không thấy roster của xe khác nếu không có quyền.
- [ ] Checklist trước tour cảnh báo thiếu xe, tracker, guide, checkpoint hoặc roster nếu operation plan chưa ready.
- [ ] Khi backend trả tour ready muộn, mobile refresh và mở được luồng tour mà không cần cài lại app.

## Nghiệp Vụ Trong Tour

- [ ] Khi tour chuyển sang active, parent dashboard hiển thị đúng trạng thái đang diễn ra.
- [ ] Checkpoint hiện tại được xác định đúng theo operation plan, không nhảy sai thứ tự.
- [ ] Hướng dẫn viên không thể hoàn thành checkpoint sau nếu checkpoint trước chưa được xử lý nếu nghiệp vụ yêu cầu tuần tự.
- [ ] Điểm danh checkpoint đầu tạo đúng session/record cho từng học sinh thuộc roster.
- [ ] Học sinh vắng mặt ở checkpoint đầu được giữ trạng thái phù hợp ở checkpoint sau, không tự chuyển thành có mặt.
- [ ] Học sinh được override attendance phải có lý do và người thao tác/audit đúng.
- [ ] Session điểm danh đã đóng không cho sửa trực tiếp ngoài luồng override được phép.
- [ ] Giáo viên xem được kết quả điểm danh trong phạm vi lớp mình.
- [ ] Phụ huynh chỉ xem được trạng thái của con mình, không thấy danh sách toàn bộ học sinh nếu không được phép.
- [ ] Tracking hiển thị đúng xe/nhóm của child đã chọn khi tour có nhiều xe.
- [ ] Tracker mất tín hiệu tạo cảnh báo đúng nhưng không làm mất dữ liệu vị trí cuối cùng.
- [ ] Thay tracker trong tour cập nhật thiết bị mới cho tracking tiếp theo và giữ lịch sử thiết bị cũ.
- [ ] Media upload trong checkpoint được gắn đúng tour, checkpoint, uploader và timestamp.
- [ ] Media có học sinh thiếu consent hình ảnh không hiển thị cho phụ huynh khác ngoài phạm vi được phép.
- [ ] Livestream chỉ mở cho phụ huynh/teacher/guide thuộc tour active và đúng phạm vi xe/nhóm nếu có.
- [ ] Khi livestream kết thúc, trạng thái watch chuyển từ live sang ended/replay rõ ràng.

## Nghiệp Vụ Sự Cố Và An Toàn

- [ ] Tạo incident thường yêu cầu đúng các trường bắt buộc: tour, loại sự cố, mô tả, mức độ, người báo cáo.
- [ ] Tạo incident mất học sinh yêu cầu chọn học sinh cụ thể và gắn vị trí/thời điểm gần nhất nếu có.
- [ ] Incident mất học sinh hiển thị liên hệ khẩn cấp của phụ huynh/người giám hộ đúng quyền.
- [ ] Incident nghiêm trọng tạo notification ưu tiên cao cho đúng nhóm nhận.
- [ ] Cập nhật trạng thái incident từ mới -> đang xử lý -> đã xử lý hiển thị nhất quán ở list/detail.
- [ ] Incident đã đóng không cho thêm/sửa nội dung ngoài bằng chứng hoặc ghi chú được rule cho phép.
- [ ] Upload evidence nhiều lần không làm mất evidence cũ.
- [ ] Evidence thuộc incident này không xuất hiện ở incident/tour khác.
- [ ] Phụ huynh không liên quan không mở được incident bằng deep link hoặc ID cũ.
- [ ] Khi tạo incident offline, app hiển thị pending rõ ràng và sync lên đúng incident khi có mạng.
- [ ] Sync incident offline bằng cùng idempotency key không tạo trùng bản ghi.
- [ ] Notification incident mở đúng detail ngay cả khi app đang background/killed.

## Nghiệp Vụ Media, Newsfeed Và Quyền Riêng Tư

- [ ] Phụ huynh chỉ thấy media của con mình hoặc media chung được phép xem theo rule.
- [ ] Phụ huynh có nhiều con đổi child thì media/newsfeed đổi đúng phạm vi.
- [ ] Media bị ẩn/từ chối không còn hiển thị trên parent newsfeed sau refresh.
- [ ] Media chờ duyệt không hiển thị như media đã duyệt cho phụ huynh nếu nghiệp vụ yêu cầu duyệt trước.
- [ ] Face tag sai học sinh được cập nhật/ẩn khỏi hiển thị sau khi backend điều chỉnh.
- [ ] Ảnh/video bị xóa hoặc URL hết hạn hiển thị fallback, không crash và không lộ link nhạy cảm.
- [ ] Blog public trong newsfeed không lẫn media riêng tư của học sinh khác.
- [ ] Like/comment/share tôn trọng quyền xem bài viết; user không có quyền không thao tác được qua deep link.
- [ ] Nội dung comment rỗng/quá dài/ký tự đặc biệt được validate đúng.
- [ ] Sau khi tour kết thúc, media vẫn tuân thủ thời hạn lưu trữ/quyền truy cập sau tour.

## Nghiệp Vụ Closing Sau Tour

- [ ] Hướng dẫn viên mở được checklist kết thúc tour đúng tour đang active/vừa kết thúc.
- [ ] Checklist closing hiển thị đủ các bước: điểm danh cuối, bàn giao học sinh, trả thiết bị, sự cố còn mở, ghi chú.
- [ ] Không cho hoàn tất closing khi attendance cuối chưa chốt nếu rule yêu cầu.
- [ ] Không cho hoàn tất closing khi còn incident nghiêm trọng chưa xử lý nếu rule yêu cầu.
- [ ] Trả tracker bằng scanner/manual đúng thiết bị đã gán cho tour.
- [ ] Tracker bị hỏng/mất được ghi nhận trạng thái và ghi chú, không đánh dấu trả bình thường.
- [ ] Bàn giao học sinh cho phụ huynh/người được ủy quyền cập nhật đúng trạng thái.
- [ ] Học sinh chưa bàn giao được cảnh báo rõ trước khi hoàn tất tour.
- [ ] Sau closing, parent dashboard chuyển từ active tour sang history/summary đúng.
- [ ] Replay livestream và media sau tour mở được nếu còn trong phạm vi quyền truy cập.
- [ ] Feedback sau tour của phụ huynh gửi thành công và không gửi trùng khi bấm nhiều lần.
- [ ] Báo cáo closing/tổng kết hiển thị số liệu attendance, incident, tracking, media khớp dữ liệu trong tour.

## Phân Quyền Và Bảo Mật Nghiệp Vụ

- [ ] Parent A không truy cập được child/tour/media/incident của Parent B bằng deep link, notification cũ hoặc sửa ID.
- [ ] Giáo viên trường/lớp khác không truy cập được roster, attendance, media và incident ngoài phạm vi.
- [ ] Hướng dẫn viên không được phân công không mở được tour active, attendance, tracking hoặc livestream setup.
- [ ] Tài khoản hết quyền/bị khóa trong lúc đang dùng app bị chặn ở request tiếp theo và điều hướng phù hợp.
- [ ] Dữ liệu sức khỏe, số điện thoại phụ huynh và thông tin khẩn cấp chỉ hiện cho vai trò có quyền.
- [ ] Ảnh/video riêng tư không bị cache hiển thị lại sau khi user đăng xuất và user khác đăng nhập cùng thiết bị.
- [ ] Notification không hiển thị nội dung nhạy cảm trên lock screen nếu policy yêu cầu ẩn.
- [ ] App không ghi token, OTP, signed URL media, thông tin sức khỏe hoặc số điện thoại vào log debug/release.
- [ ] API trả 403/404 cho dữ liệu ngoài quyền được app hiển thị thành thông báo hợp lý, không coi như app lỗi.

## Nghiệp Vụ Offline Và Đồng Bộ

- [ ] Offline trước khi mở tour: app hiển thị dữ liệu cache gần nhất và cảnh báo dữ liệu có thể chưa mới.
- [ ] Offline sau khi đã tải roster: attendance vẫn thao tác được theo roster cache đúng tour.
- [ ] Offline không có cache: app chặn thao tác nghiệp vụ cần dữ liệu gốc và hướng dẫn kết nối mạng.
- [ ] Outbox hiển thị số lượng tác vụ pending/error/synced rõ ràng.
- [ ] Sync attendance bị conflict do server có bản mới hơn hiển thị màn/lỗi conflict dễ xử lý.
- [ ] Sync checkpoint complete nhiều lần không làm tăng tiến độ quá một lần.
- [ ] Sync tracker replacement nhiều lần không gán trùng thiết bị hoặc mất lịch sử.
- [ ] Sync incident/evidence thất bại do file quá lớn giữ lại bản pending/error để người dùng thử lại/xóa.
- [ ] App retry sync theo thứ tự hợp lý: dữ liệu nền trước, file/evidence sau nếu nghiệp vụ yêu cầu.
- [ ] Đổi tài khoản khi còn outbox pending không sync nhầm dữ liệu của user cũ sang user mới.
- [ ] App bị kill trong lúc sync mở lại vẫn giữ trạng thái outbox nhất quán.
- [ ] Múi giờ/thời gian thiết bị sai không làm checkpoint/attendance bị ghi sai ngày tour nếu backend có thời gian chuẩn.

## Nghiệp Vụ Notification Và Điều Hướng

- [ ] Operation plan ready gửi notification đúng cho guide/teacher liên quan.
- [ ] Tour bắt đầu/gần đến giờ gửi notification đúng phụ huynh, giáo viên, hướng dẫn viên nếu có cấu hình.
- [ ] Attendance vắng mặt gửi notification đúng phụ huynh của học sinh đó, không gửi nhầm phụ huynh khác.
- [ ] Incident nghiêm trọng gửi notification đúng vai trò và mở đúng detail khi bấm.
- [ ] Media mới được duyệt gửi notification đúng phụ huynh có quyền xem.
- [ ] Livestream bắt đầu gửi notification đúng phạm vi tour/xe/nhóm.
- [ ] Closing hoàn tất gửi notification/tóm tắt sau tour đúng người nhận.
- [ ] Notification trùng event không tạo nhiều item giống nhau nếu backend dùng dedupe.
- [ ] Bấm notification khi chưa đăng nhập đưa về login rồi quay lại màn đích sau đăng nhập nếu còn quyền.
- [ ] Bấm notification khi item đã bị xóa/hết quyền hiển thị trạng thái không còn truy cập được.

## Biên Và Ngoại Lệ Nghiệp Vụ

- [ ] Tour có 0 media, 0 incident, 0 livestream vẫn hiển thị trạng thái bình thường.
- [ ] Tour có số lượng học sinh lớn tải roster/newsfeed/attendance không lag nghiêm trọng và không vỡ layout.
- [ ] Học sinh trùng tên vẫn phân biệt được bằng lớp/mã học sinh/ảnh nếu có.
- [ ] Phụ huynh đổi số điện thoại/email sau khi đã liên kết con không làm mất liên kết.
- [ ] Child bị unlink/relink cập nhật đúng dashboard và cache cũ bị loại bỏ.
- [ ] Tour bị đổi lịch sát giờ khởi hành cập nhật đúng notification, dashboard, checkpoint và cache.
- [ ] Operation plan đổi xe/guide/tracker trước giờ khởi hành cập nhật đúng mobile sau refresh.
- [ ] Token invite/consent đã dùng rồi không dùng lại được.
- [ ] Thiết bị mobile thiếu camera/GPS/micro hiển thị fallback đúng cho face attendance, tracking, livestream.
- [ ] App chạy background lâu quay lại không dùng dữ liệu active tour quá cũ mà không refresh.
- [ ] API chậm hoặc timeout trong thao tác quan trọng không để user bấm tạo nhiều bản ghi trùng.
- [ ] Dữ liệu backend trả null/thiếu field nghiệp vụ quan trọng có fallback rõ và không che mất lỗi cần báo QA.

## Kiểm Thử UI/UX Chung

- [ ] Không có text overflow trên màn nhỏ.
- [ ] Không có widget overlap khi bật font size lớn.
- [ ] Loading state hiển thị khi gọi API lâu.
- [ ] Empty state rõ ràng khi không có dữ liệu.
- [ ] Error state có nút thử lại ở các màn chính.
- [ ] Pull-to-refresh không gây duplicate item.
- [ ] Back navigation đúng trên tất cả màn sâu.
- [ ] App không crash khi API trả null hoặc mảng rỗng.
- [ ] App không crash khi ảnh/video URL lỗi.

## Regression Tối Thiểu Trước Release

- [ ] Login -> dashboard đúng vai trò.
- [ ] Parent xem dashboard -> newsfeed -> ảnh toàn màn hình.
- [ ] Guide mở itinerary -> attendance offline -> sync.
- [ ] Guide upload media -> media timeline/newsfeed hiển thị.
- [ ] Teacher/guide face attendance scan thành công.
- [ ] Parent tạo incident có evidence.
- [ ] Notification điều hướng đúng detail.
- [ ] Đổi ngôn ngữ và restart app vẫn giữ lựa chọn.
