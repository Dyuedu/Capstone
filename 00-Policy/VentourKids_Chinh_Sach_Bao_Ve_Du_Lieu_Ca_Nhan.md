# CHÍNH SÁCH BẢO VỆ DỮ LIỆU CÁ NHÂN
## VentourKids — Hệ thống đặt chỗ và giám sát tour học đường (KTBMS)

| Trường thông tin | Giá trị |
| --- | --- |
| Mã tài liệu | VK-PDP-001 |
| Phiên bản | 1.0 |
| Ngày ban hành | 15/08/2026 |
| Phạm vi | Nền tảng VentourKids (cổng web, dịch vụ máy chủ, ứng dụng hiện trường, thiết bị theo dõi được cấp phép) |
| Căn cứ pháp lý | Luật số 91/2025/QH15 về Bảo vệ dữ liệu cá nhân; Nghị định số 356/2025/NĐ-CP; Luật Trẻ em năm 2016; tham chiếu mô hình nội quy bảo vệ dữ liệu cá nhân của đối tác trường học |
| Tài liệu liên quan | Bản đối chiếu pháp lý KTBMS-LEGAL-001; luồng đồng ý và vòng đời dữ liệu trẻ em BF-04; các tác vụ giữ liệu sau tour trong hệ thống máy chủ |
| Trạng thái | Dự thảo vận hành dự án — **không thay thế tư vấn pháp lý chính thức** |

---

## CHƯƠNG I — QUY ĐỊNH CHUNG

### Điều 1. Mục đích và phạm vi

1. Chính sách này quy định nguyên tắc, mục đích, cách thức thu thập, xử lý, lưu trữ, chia sẻ, khử nhận dạng và xóa dữ liệu cá nhân trên hệ thống VentourKids phục vụ tổ chức, giám sát và vận hành **tour trải nghiệm học đường**.
2. Chính sách áp dụng cho toàn bộ đơn vị, thành viên tham gia vận hành nền tảng và các bên sử dụng dịch vụ (nhà trường, phụ huynh hoặc người giám hộ, nhân sự tour, đối tác kỹ thuật).
3. VentourKids xử lý dữ liệu **chỉ trong phạm vi mục đích đã công bố** và theo thỏa thuận với nhà trường hoặc đơn vị tổ chức tour (bên kiểm soát hoặc bên đồng kiểm soát dữ liệu, tùy hợp đồng cụ thể).

### Điều 2. Đối tượng áp dụng

1. **Đơn vị vận hành nền tảng:** nhóm phát triển và vận hành VentourKids, quản trị hệ thống, hỗ trợ kỹ thuật.
2. **Chủ thể dữ liệu** liên quan trực tiếp đến tour:
   - a) Người học (học sinh tham gia tour);
   - b) Cha mẹ, người giám hộ hợp pháp hoặc người bảo lãnh;
   - c) Đại diện nhà trường, giáo viên đi kèm;
   - d) Hướng dẫn viên, điều hành viên, nhân sự hiện trường và cộng tác viên;
   - e) Tài khoản quản trị hoặc hỗ trợ của đơn vị vận hành.
3. **Bên thứ ba xử lý dữ liệu:** nhà cung cấp hạ tầng lưu trữ, bản đồ và định vị, nhận diện khuôn mặt, dịch vụ gửi thông báo — chỉ theo hợp đồng và phụ lục bảo vệ dữ liệu.

### Điều 3. Dữ liệu cá nhân được thu thập

Trong quá trình cung cấp dịch vụ, hệ thống có thể xử lý các nhóm sau (chỉ ở mức tối thiểu theo nhu cầu nghiệp vụ):

| Nhóm | Ví dụ trên VentourKids | Phân loại |
| --- | --- | --- |
| Định danh và tài khoản | Họ tên, số điện thoại, thư điện tử, vai trò, trường gắn với tài khoản | Cơ bản |
| Danh sách học sinh theo chuyến | Họ tên, ngày sinh, giới tính, mã học sinh, lớp, thông tin liên hệ phụ huynh trên danh sách | Cơ bản; có thể nhạy cảm khi kết hợp nhiều trường |
| Y tế khẩn cấp | Dị ứng, bệnh nền, thuốc, ghi chú y tế trên danh sách hoặc hồ sơ sự cố | **Nhạy cảm** |
| Ủy quyền và đồng ý | Hồ sơ đồng ý theo từng mục đích: khuôn mặt, ảnh/video, phát sóng trực tiếp, thiết bị theo dõi cá nhân | Hồ sơ xử lý |
| Sinh trắc học | Ảnh đăng ký khuôn mặt, vector đặc trưng khuôn mặt, kết quả khớp khuôn mặt trên ảnh/video | **Nhạy cảm** |
| Vị trí | Tọa độ xe đoàn, dữ liệu đo vị trí; thiết bị theo dõi cá nhân (nếu được gán) | **Nhạy cảm** |
| Ảnh, video và phát sóng | Ảnh/video tour, bản ghi phát sóng trực tiếp, kết quả gắn khuôn mặt với ảnh | Cơ bản; nhạy cảm khi gắn nhận diện |
| Điểm danh và vận hành | Phiên điểm danh, bản ghi điểm danh, điểm kiểm tra, kế hoạch vận hành | Cơ bản |
| Sự cố | Báo cáo sự cố, học sinh liên quan, bằng chứng đính kèm | Có thể nhạy cảm |
| Nhật ký kỹ thuật | Nhật ký kiểm toán, nhật ký truy cập dịch vụ phục vụ an ninh và truy vết | Hỗ trợ bảo vệ |

**Nguồn dữ liệu:** nhà trường cung cấp (danh sách học sinh, ủy quyền giấy hoặc số hóa); phụ huynh nhập qua ứng dụng; nhân sự hiện trường ghi nhận; thiết bị định vị hoặc camera được cấp phép; và yêu cầu của cơ quan nhà nước khi có căn cứ pháp lý.

### Điều 4. Giải thích từ ngữ

1. **Khử nhận dạng:** quá trình loại bỏ hoặc làm mờ thông tin nhận dạng trên bản ghi để không còn xác định được cá nhân cụ thể trong điều kiện sử dụng bình thường, đồng thời **giữ cấu trúc vận hành** (ví dụ số lượng, liên kết định danh đã làm mờ). Trên hệ thống được thực hiện bởi dịch vụ giữ liệu danh sách học sinh.
2. **Xóa cứng:** xóa vĩnh viễn bản ghi và/hoặc tệp lưu trữ (vector khuôn mặt, tệp ảnh trên kho lưu trữ đối tượng) theo lịch giữ liệu sau tour.
3. **Xử lý tự động / trí tuệ nhân tạo:** dùng thuật toán (nhận diện khuôn mặt, gắn ảnh) để hỗ trợ điểm danh hoặc phân loại ảnh — **không thay thế** trách nhiệm giám sát của người lớn hiện trường.
4. **Đồng ý theo mục đích:** sự chấp thuận rõ ràng cho từng phạm vi: khuôn mặt; ảnh và video; phát sóng trực tiếp; thiết bị theo dõi cá nhân.
5. **Tạm giữ vì lý do pháp lý:** tạm dừng xóa theo lịch giữ liệu khi còn hồ sơ sự cố đang mở hoặc ảnh/video gắn bằng chứng sự cố.
6. **Đầu mối bảo vệ dữ liệu cá nhân:** người hoặc đơn vị được chỉ định phía nhà trường hoặc phía vận hành nền tảng để tiếp nhận yêu cầu của chủ thể và phối hợp cơ quan nhà nước.

---

## CHƯƠNG II — MỤC ĐÍCH, NGUYÊN TẮC VÀ CHIA SẺ

### Điều 5. Mục đích xử lý dữ liệu

VentourKids chỉ dùng dữ liệu cá nhân cho các mục đích sau:

1. **Cung cấp dịch vụ tour:** đặt chỗ, danh sách học sinh, kế hoạch vận hành, phân công hướng dẫn viên và xe, điểm danh.
2. **An toàn công cộng và bảo vệ tính mạng, sức khỏe:** theo dõi vị trí đoàn hoặc xe; hỗ trợ điểm danh bằng khuôn mặt; phát sóng và ảnh/video nội bộ phục vụ giám sát; dùng thông tin y tế khi xử lý sự cố khẩn cấp.
3. **Liên lạc và thông báo:** gửi cập nhật trạng thái tour, nhắc trước khi xóa ảnh/video, cảnh báo sự cố tới phụ huynh, nhà trường, điều hành trong phạm vi được phân quyền.
4. **Tuân thủ pháp luật và kiểm toán:** lưu hồ sơ bắt buộc, nhật ký kiểm toán, hỗ trợ yêu cầu cơ quan nhà nước có thẩm quyền.
5. **Cải thiện chất lượng vận hành:** thống kê ẩn danh hoặc đã khử nhận dạng; **không** dùng dữ liệu trẻ em để quảng cáo cho bên thứ ba.
6. **Không thương mại hóa:** không bán dữ liệu cá nhân.

Mọi mục đích mới phải được thông báo và có căn cứ đồng ý hoặc căn cứ hợp pháp trước khi triển khai.

### Điều 6. Nguyên tắc xử lý

1. **Hợp pháp, minh bạch:** công bố chính sách; đồng ý rõ ràng (tích chọn trên phần mềm, mã xác thực một lần, hoặc xác nhận khác); im lặng không được coi là đồng ý.
2. **Giới hạn mục đích và tối thiểu hóa:** chỉ thu thập trường cần cho tour và an toàn.
3. **Giới hạn thời gian lưu trữ:** theo Chương V; hết mục đích thì khử nhận dạng hoặc xóa cứng theo lịch giữ liệu.
4. **Bảo mật và phân quyền tối thiểu:** phân quyền theo vai trò; đại diện trường chỉ thấy tour thuộc trường mình; sinh trắc học, vị trí, y tế giới hạn cho vai trò hiện trường và điều hành.
5. **Trách nhiệm giải trình:** lưu nhật ký kiểm toán; có thể truy vết thao tác nhạy cảm.
6. **Bảo vệ trẻ em được ưu tiên:** đồng ý của phụ huynh là điều kiện mặc định với tour phổ thông; xử lý hình ảnh, phát sóng trực tiếp, thiết bị theo dõi cá nhân theo từng mục đích đồng ý.

### Điều 7. Chia sẻ dữ liệu và bên thứ ba

1. Dữ liệu được chia sẻ **chỉ** để thực hiện dịch vụ tour và bảo đảm an toàn học sinh với:
   - Nhà trường và nhân sự được phân công;
   - Đơn vị tổ chức hoặc lữ hành, hướng dẫn viên hiện trường;
   - Phụ huynh hoặc người giám hộ đúng liên kết chuyến và phạm vi được phép;
   - Nhà cung cấp hạ tầng kỹ thuật (lưu trữ tệp, bản đồ, nhận diện khuôn mặt, gửi thông báo) theo hợp đồng.
2. Mọi bên nhận phải cam kết bảo vệ dữ liệu tương đương và **không dùng lại** cho mục đích ngoài thỏa thuận.
3. Chuyển dữ liệu ra ngoài lãnh thổ Việt Nam (nếu dùng máy chủ đám mây ở nước ngoài) phải đánh giá tác động, mã hóa trên đường truyền, và thực hiện nghĩa vụ theo Luật số 91/2025/QH15 và Nghị định số 356/2025/NĐ-CP trước khi đưa vào vận hành chính thức.

---

## CHƯƠNG III — ĐỒNG Ý, QUYỀN CỦA CHỦ THỂ VÀ TRẺ EM

### Điều 8. Đồng ý theo mục đích

1. Các phạm vi nhạy cảm được tách riêng:

| Phạm vi đồng ý | Mục đích | Ghi chú vận hành |
| --- | --- | --- |
| Khuôn mặt | Đăng ký khuôn mặt, hỗ trợ điểm danh | Bắt buộc kiểm tra đồng ý trước khi xử lý |
| Ảnh và video | Xuất hiện hoặc gắn nhận diện trên ảnh, video tour | Mục tiêu kiểm tra đồng ý đầy đủ theo luồng BF-04 |
| Phát sóng trực tiếp | Xuất hiện trên phát sóng nội bộ phục vụ giám sát | Mục tiêu kiểm tra đồng ý đầy đủ theo luồng BF-04 |
| Thiết bị theo dõi cá nhân | Gán thiết bị theo dõi cho học sinh được chọn lọc | Mục tiêu kiểm tra đồng ý đầy đủ theo luồng BF-04 |

2. **Rút đồng ý:** chủ thể có quyền rút bất kỳ lúc nào qua kênh chính thức. Việc rút **không làm vô hiệu** xử lý hợp pháp đã thực hiện trước đó, nhưng hệ thống phải **ngừng xử lý mới** và xóa hoặc ẩn dữ liệu dẫn xuất trong phạm vi kỹ thuật cho phép (vector khuôn mặt, kết quả khớp, quyền xem).
3. Định vị xe đoàn và ảnh/video hoặc phát sóng **nội bộ phục vụ giám sát an toàn** được thông báo trong điều khoản chuyến; phạm vi công khai phục vụ quảng cáo **không** thuộc mặc định của nền tảng.

### Điều 9. Đồng ý đối với trẻ em

Áp dụng nguyên tắc phù hợp Luật Bảo vệ dữ liệu cá nhân và thông lệ trường học:

| Độ tuổi người học | Đồng ý xử lý dữ liệu trên nền tảng |
| --- | --- |
| Dưới 7 tuổi | Chỉ cha mẹ hoặc người giám hộ |
| Từ 7 tuổi đến dưới 16 tuổi | Cần đồng ý của người học **và** cha mẹ hoặc người giám hộ khi hệ thống thu thập trực tiếp từ người học |
| Từ 16 tuổi trở lên | Người học tự quyết định; với tour do trường tổ chức, hệ thống vẫn có thể yêu cầu xác nhận phụ huynh cho mục đích tài chính hoặc ủy quyền tham gia |

Với phiên bản hiện tại phục vụ tour tiểu học và trung học cơ sở: **ủy quyền hoặc đồng ý của phụ huynh là điều kiện mặc định** trước khi bật khuôn mặt, ảnh/video, phát sóng trực tiếp hoặc thiết bị theo dõi cá nhân.

Hình thức đồng ý hợp lệ: văn bản, tích chọn trên phần mềm, tin nhắn mã xác thực, thư điện tử xác nhận — **không** dùng mặc định im lặng.

### Điều 10. Quyền của chủ thể dữ liệu

Chủ thể (hoặc phụ huynh, người giám hộ hợp pháp của trẻ) có quyền:

1. Được biết về hoạt động xử lý và mục đích;
2. Đồng ý, không đồng ý hoặc rút đồng ý theo từng mục đích;
3. Truy cập, xem, yêu cầu chỉnh sửa dữ liệu tài khoản và hồ sơ được phép;
4. Yêu cầu hạn chế xử lý hoặc phản đối trong phạm vi luật cho phép;
5. Yêu cầu xóa hoặc khử nhận dạng — đơn vị vận hành có thể **từ chối một phần** nếu dữ liệu phải lưu theo nghĩa vụ pháp lý, hồ sơ sự cố, kiểm toán hoặc tranh chấp;
6. Khiếu nại qua đầu mối bảo vệ dữ liệu cá nhân (Điều 18).

**Cam kết thời hạn xử lý yêu cầu** (bám Nghị định số 356/2025/NĐ-CP; điều chỉnh theo quy trình nội bộ khi vận hành chính thức):

| Loại yêu cầu | Mục tiêu xử lý |
| --- | --- |
| Xác nhận đã nhận hoặc hướng dẫn thủ tục | Không quá 02 ngày làm việc |
| Rút đồng ý, hạn chế hoặc phản đối | Không quá 12 ngày (không quá 18 ngày nếu liên quan bên thứ ba) |
| Truy cập, xem hoặc chỉnh sửa | Không quá 08 ngày (không quá 12 ngày nếu liên quan bên thứ ba) |
| Xóa hoặc khử nhận dạng theo yêu cầu | Không quá 18 ngày (không quá 25 ngày nếu liên quan bên thứ ba) |

### Điều 11. Liên kết phụ huynh với học sinh theo chuyến

1. Mô hình vận hành của VentourKids là **liên kết theo chuyến**: phụ huynh xác thực với một học sinh trên **một kế hoạch vận hành và một dòng danh sách học sinh** cụ thể (xác thực bằng mã gửi tới số điện thoại trên danh sách, chọn ứng viên theo chuyến), **không** duy trì hồ sơ “quan hệ bố mẹ–con vĩnh viễn” độc lập ngoài tour.
2. Quyền xem theo dõi vị trí, ảnh/video, đồng ý khuôn mặt / ảnh / phát sóng / thiết bị theo dõi gắn với **liên kết chuyến đang hiệu lực** (và thời điểm hết hạn của chuyến, nếu có). Khi tour kết thúc hoặc liên kết hết hạn, quyền truy cập dữ liệu chuyến chấm dứt theo cửa sổ kỹ thuật; bản ghi liên kết có thể còn trong cơ sở dữ liệu để kiểm toán trong thời hạn lưu trữ.
3. Hủy tài khoản phụ huynh hoặc hết liên kết chuyến **không** tự động xóa danh sách học sinh thuộc quản lý nhà trường hay hồ sơ bắt buộc lưu vì an toàn và kiểm toán.
4. *(Ghi chú kỹ thuật)* Một số giao diện lập trình cũ còn kiểu liên kết “con” trên bảng liên kết phụ huynh; **không** được hiểu là chính sách sản phẩm “liên kết dài hạn”. Luồng cổng web và ứng dụng di động hiện hành dùng liên kết theo chuyến.

---

## CHƯƠNG IV — TRÍ TUỆ NHÂN TẠO, DỮ LIỆU NHẠY CẢM VÀ ĐÁNH GIÁ TÁC ĐỘNG

### Điều 12. Xử lý bằng trí tuệ nhân tạo và nhận diện khuôn mặt

1. Hệ thống thông báo cho phụ huynh rằng thuật toán nhận diện khuôn mặt được dùng để **hỗ trợ** điểm danh và/hoặc gắn ảnh, video với học sinh đã đăng ký khuôn mặt.
2. Phụ huynh được quyền **từ chối** bằng cách không đồng ý hoặc rút đồng ý phạm vi khuôn mặt hoặc ảnh và video.
3. Kết quả thuật toán **không thay thế** điểm danh thủ công hoặc đếm sĩ số bắt buộc của nhân sự hiện trường.
4. Đơn vị vận hành thực hiện rà soát tuân thủ trí tuệ nhân tạo và an ninh định kỳ (mục tiêu: ít nhất mỗi năm một lần khi vận hành chính thức).

### Điều 13. Đánh giá tác động xử lý dữ liệu cá nhân

Trước khi mở rộng hoặc đưa vào vận hành chính thức các hạng mục sau, phải hoàn thành đánh giá tác động và được đầu mối bảo vệ dữ liệu thẩm định:

- Xử lý sinh trắc học quy mô lớn (đăng ký khuôn mặt toàn đoàn);
- Theo dõi vị trí (định vị xe, thiết bị theo dõi cá nhân);
- Phát sóng trực tiếp hoặc lưu bản ghi hình ảnh trẻ em;
- Chuyển dữ liệu ra nước ngoài hoặc đổi nhà cung cấp trí tuệ nhân tạo / máy chủ đám mây.

### Điều 14. Sự cố mất mát hoặc lộ dữ liệu cá nhân

1. Mọi dấu hiệu lộ lọt (đặc biệt **sinh trắc học** và **vị trí**) phải được báo nội bộ cho đầu mối bảo vệ dữ liệu và cấp quản lý trong **02 giờ** kể từ khi phát hiện.
2. Sau khi xác nhận sự cố, thông báo cơ quan có thẩm quyền (theo Nghị định số 356/2025/NĐ-CP) và chủ thể bị ảnh hưởng trong **72 giờ**, kèm biện pháp khắc phục.
3. Sự cố an toàn học sinh trên tour (đi lạc, y tế…) xử lý theo quy trình sự cố vận hành; nếu kèm lộ dữ liệu thì áp dụng đồng thời khoản 1 và khoản 2.

---

## CHƯƠNG V — LƯU TRỮ, KHỬ NHẬN DẠNG VÀ XÓA

### Điều 15. Thời hạn lưu trữ theo mục đích

Sau khi kế hoạch vận hành tour chuyển sang trạng thái **đã hoàn thành**, hệ thống **không xóa ngay** toàn bộ dữ liệu. Các tác vụ giữ liệu chạy theo cửa sổ sau (có thể cấu hình trong chính sách hệ thống và số ngày giữ danh sách học sinh):

| Hạng mục | Hành động | Cửa sổ mặc định |
| --- | --- | --- |
| Đăng ký khuôn mặt, vector đặc trưng, ảnh đăng ký | Xóa cứng | Khoảng **24 giờ** sau khi tour hoàn thành |
| Ảnh/video tour và kết quả khớp khuôn mặt (không gắn sự cố) | Xóa cứng | Khoảng **30 ngày** sau khi tour hoàn thành |
| Dữ liệu đo vị trí / sự kiện định vị | Xóa cứng | Khoảng **30 ngày** sau khi tour hoàn thành |
| Bản ghi phát sóng trực tiếp trên kho lưu trữ | Xóa cứng | Khoảng **30 ngày** (hoặc hạn riêng trên bản ghi) |
| Thông tin cá nhân trên danh sách học sinh, người lớn đi kèm và y tế gắn danh sách | Khử nhận dạng | Thời điểm hết hạn giữ liệu ≈ **ngày tour + 30 ngày** |
| Hồ sơ sự cố và bằng chứng gắn sự cố | Giữ; ảnh/video gắn sự cố **không** xóa theo lịch ảnh/video thông thường | Mục tiêu lưu trữ dài (khoảng 3 năm lưu trữ dạng lưu trữ — tác vụ lưu trữ có thể bổ sung) |
| Lịch sử tour, đặt chỗ, nhật ký kiểm toán | Giữ phục vụ kiểm toán | Mục tiêu lưu trữ dài hạn (khoảng 5 năm theo chính sách) |

**Tạm giữ vì lý do pháp lý:** nếu còn sự cố đang **mở**, bỏ qua xóa khuôn mặt, ảnh/video, dữ liệu vị trí và bản ghi phát sóng của kế hoạch liên quan.

### Điều 16. Nội dung khử nhận dạng danh sách học sinh

Khi đến hạn, với mỗi dòng danh sách còn trạng thái đang hiệu lực:

1. **Học sinh:** ghi đè tên thành trạng thái đã khử nhận dạng; xóa ngày sinh, giới tính, mã băm mã học sinh, thông tin phụ huynh trên danh sách, mã băm căn cước hoặc khóa dự phòng, ghi chú; trạng thái chuyển thành đã khử nhận dạng.
2. **Y tế gắn danh sách:** xóa nội dung dị ứng, bệnh, thuốc, ghi chú khẩn cấp.
3. **Người lớn đi kèm:** khử tên, số điện thoại, thư điện tử; trạng thái chuyển thành đã khử nhận dạng.
4. **Giữ lại:** mã định danh bản ghi, liên kết kế hoạch vận hành / trường / lớp, một số mã băm kỹ thuật nội bộ, quan hệ điểm danh và lịch sử dưới dạng định danh đã làm mờ — phục vụ thống kê và kiểm toán không định danh cá nhân.

### Điều 17. Cookie và dữ liệu phiên

Cổng web chỉ dùng cookie hoặc phiên cần thiết cho đăng nhập và bảo vệ tài khoản. Cookie không thiết yếu (nếu có) phải có thông báo và lựa chọn phù hợp.

---

## CHƯƠNG VI — TỔ CHỨC THỰC HIỆN

### Điều 18. Đầu mối bảo vệ dữ liệu

1. Đơn vị vận hành chỉ định đầu mối bảo vệ dữ liệu cá nhân hoặc bảo mật dữ liệu để tiếp nhận yêu cầu chủ thể và phối hợp nhà trường.
2. Mỗi đối tác trường nên chỉ định đầu mối tương ứng (cán bộ bảo vệ dữ liệu hoặc người được ủy quyền) khi ký phụ lục bảo vệ dữ liệu.
3. Thông tin liên hệ công khai (cập nhật trước phát hành chính thức):
   - Thư điện tử: privacy@ventourkids.vn
   - Kênh trong ứng dụng hoặc hỗ trợ tài khoản (khi bật)

### Điều 19. Trách nhiệm các bên

| Bên | Trách nhiệm chính |
| --- | --- |
| Nhà trường | Cung cấp danh sách học sinh và ủy quyền hợp pháp; thông báo phụ huynh; phối hợp yêu cầu chủ thể; đánh giá tác động phía tổ chức giáo dục |
| Phụ huynh hoặc người giám hộ | Cung cấp thông tin trung thực; quản lý đồng ý; bảo vệ tài khoản và mã xác thực |
| Đơn vị vận hành VentourKids | Thiết kế bảo vệ riêng tư ngay từ đầu; giữ liệu theo lịch; phân quyền; xử lý sự cố kỹ thuật; không bán dữ liệu |
| Hướng dẫn viên hoặc nhân sự hiện trường | Chỉ truy cập dữ liệu cần thiết; không sao chép trái phép ra ngoài hệ thống |
| Nhà cung cấp kỹ thuật | Xử lý theo hợp đồng; mã hóa; không dùng lại dữ liệu |

### Điều 20. Sửa đổi chính sách

1. Chính sách được rà soát khi có thay đổi luật, thay đổi phạm vi sản phẩm, hoặc sau sự cố nghiêm trọng.
2. Thay đổi trọng yếu được thông báo trên cổng web hoặc ứng dụng trước khi có hiệu lực; việc tiếp tục sử dụng dịch vụ sau thời hạn thông báo được coi là chấp nhận bản cập nhật, trừ khi luật yêu cầu đồng ý lại.

### Điều 21. Hiệu lực

Chính sách phiên bản 1.0 có hiệu lực áp dụng nội bộ dự án kể từ ngày ban hành nêu trên và là cơ sở để hoàn thiện điều khoản công khai trên trang chính sách bảo mật, hợp đồng với trường, và danh mục kiểm tra nghiệm thu tuân thủ (đối chiếu bản pháp lý KTBMS-LEGAL-001 và luồng BF-04).

---

## Phụ lục A — Ánh xạ điều chính sách sang thành phần hệ thống

| Điều | Thành phần hệ thống (mô tả tiếng Việt) |
| --- | --- |
| 3, 5 | Danh sách học sinh, y tế, đặt chỗ, kế hoạch vận hành, điểm danh, sự cố, ảnh/video, phát sóng, theo dõi vị trí |
| 8 | Hồ sơ ủy quyền đồng ý; cổng kiểm tra đồng ý theo bốn phạm vi |
| 11 | Liên kết phụ huynh theo chuyến (luồng chính) |
| 12 | Nhận diện khuôn mặt; đăng ký khuôn mặt; khớp khuôn mặt trên ảnh/video |
| 14 | Quy trình sự cố bảo mật và dịch vụ sự cố an toàn tour |
| 15–16 | Tác vụ giữ liệu sau tour: khuôn mặt, ảnh/video, vị trí, phát sóng, khử nhận dạng danh sách học sinh; chính sách giữ liệu hệ thống |
| 7 | Kiểm soát truy cập tour theo trường; phân quyền theo vai trò |

## Phụ lục B — Việc cần hoàn thiện trước khi vận hành chính thức

- [ ] Kiểm tra đồng ý đủ bốn phạm vi (không chỉ khuôn mặt) theo luồng BF-04
- [ ] Giao diện giải thích trí tuệ nhân tạo và cho phép từ chối rõ ràng với phụ huynh
- [ ] Quy trình tiếp nhận yêu cầu chủ thể đúng thời hạn Điều 10
- [ ] Đánh giá tác động trước khi mở rộng sinh trắc học, định vị, phát sóng hoặc máy chủ nước ngoài
- [ ] Phụ lục bảo vệ dữ liệu với từng trường và từng nhà cung cấp (lưu trữ tệp, bản đồ, nhận diện khuôn mặt)
- [ ] Sổ tay ứng phó sự cố lộ dữ liệu trong 2 giờ / 72 giờ
- [ ] Xác nhận khu vực lưu trữ và nghĩa vụ chuyển dữ liệu ra nước ngoài
- [ ] Tác vụ lưu trữ dài hạn cho lịch sử tour và hồ sơ sự cố nếu cam kết thời hạn dài

---

*Tài liệu này phục vụ tuân thủ và bảo vệ đồ án hoặc vận hành VentourKids. Mọi quyết định ràng buộc pháp lý với đối tác trường phải được bộ phận pháp chế hoặc đầu mối bảo vệ dữ liệu rà soát trên văn bản gốc Luật số 91/2025/QH15 và Nghị định số 356/2025/NĐ-CP.*
