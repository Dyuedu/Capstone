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
