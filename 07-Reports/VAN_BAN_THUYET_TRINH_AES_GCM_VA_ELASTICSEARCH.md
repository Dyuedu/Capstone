# Văn bản thuyết trình

**Dùng kèm:** `SLIDE_AES_GCM.html` rồi `SLIDE_ELASTICSEARCH.html`  
**Cách dùng:** mỗi mục tương ứng một slide. Đọc đoạn in thường. Câu in đậm là câu nên nói chậm, để hội đồng kịp ghi.

Thời lượng gợi ý: AES-GCM khoảng 14–16 phút, Elasticsearch khoảng 6–7 phút.

Khi hội đồng hỏi “điều nào, khoản nào”, đọc đúng số hiệu bên dưới. Nguồn nội bộ: `KTBMS-LEGAL-001`, `KTBMS-LEGAL-002`. Từ **01/01/2026**, không trích NĐ 13/2023 như văn bản còn hiệu lực.

---

## Phần A — AES-GCM

### Slide 1 — Mở bài

Kính chào hội đồng. Em xin trình bày thuật toán **AES-GCM** mà VentourKids dùng để mã hóa và giải mã dữ liệu cá nhân của học sinh khi lưu trong database.

Bài này chỉ nói AES-GCM. Elasticsearch là bài riêng, em không gộp hai cơ chế vào cùng một luồng.

Mục tiêu của em là hội đồng theo được từng thuật ngữ, hiểu AES là gì, GCM là gì, đi hết flow mã hóa và giải mã, và thấy chức năng này **bám điều luật nào**.

### Slide 2 — Lộ trình

Em đi năm chương kỹ thuật, rồi khép bằng áp dụng trong VentourKids và căn cứ pháp lý.

Chương một thống nhất ngôn ngữ: plaintext, ciphertext, khóa, IV, tag.  
Chương hai giải thích AES.  
Chương ba giải thích GCM.  
Chương bốn và năm mới vào flow dự án: encryption khi ghi database, decryption khi đọc lại.

Một điểm em muốn nói trước: **VentourKids không tự viết AES.** Toán học do thư viện Java Cipher thực hiện. Phần dự án làm là chọn mode GCM, quản lý khóa, sinh IV, và gắn vào JPA trước khi ghi PostgreSQL.

### Slide 3 — Dữ liệu nào cần che

Trước thuật toán, em nêu bài toán.

VentourKids lưu danh sách học sinh của chuyến đi. Có họ tên, ngày sinh, thông tin phụ huynh, và hồ sơ y tế như dị ứng, bệnh nền, thuốc đang dùng. Đây là PII, với trẻ em còn là dữ liệu nhạy cảm.

PostgreSQL là nơi lưu lâu. Nếu ai đó copy backup, hoặc mở cột bằng SQL client, họ không được thấy chữ thường. AES-GCM giải đúng bài toán đó: **che dữ liệu lúc nó đang nằm trên đĩa.**

### Slide 4 — Em đã tham khảo những văn bản nào

Để làm chức năng mã hóa roster, em không chọn thuật toán rồi mới tìm luật. Em đối chiếu ngược: luật yêu cầu bảo vệ dữ liệu trẻ em và dữ liệu sức khỏe, rồi mới chọn AES-GCM.

Từ ngày **01 tháng 01 năm 2026**, khung chính là **Luật số 91/2025/QH15** về bảo vệ dữ liệu cá nhân, và **Nghị định 356/2025/NĐ-CP** hướng dẫn chi tiết. **Nghị định 13/2023/NĐ-CP đã được thay thế.** Nếu hội đồng quen số điều NĐ 13, em sẽ chỉ điều tương ứng trên Luật 91.

Còn hiệu lực và em vẫn dùng:

- **Luật Trẻ em 2016**, Điều 21 — bí mật đời tư, bí mật cá nhân của trẻ.  
- **Nghị định 56/2017/NĐ-CP**, Điều 33 và Điều 36 — danh mục thông tin đời tư trẻ, và đưa thông tin đó lên môi trường mạng.  
- **Luật An toàn thông tin mạng 2015**, Điều 17 — tổ chức xử lý thông tin cá nhân phải có biện pháp quản lý và kỹ thuật.

Nguồn đối chiếu nội bộ của nhóm: `KTBMS-LEGAL-001` mục 5A và `KTBMS-LEGAL-002`.

### Slide 5 — Luật 91 Điều 12: vì sao phải có mã hóa / giải mã

Căn cứ **trực tiếp** cho chức năng encrypt/decrypt là **Luật 91/2025/QH15, Điều 12**.

**Khoản 1** định nghĩa: mã hóa dữ liệu cá nhân là việc chuyển đổi dữ liệu sang dạng **không nhận biết được nếu không được giải mã**; đồng thời nói rõ dữ liệu sau khi mã hóa **vẫn là dữ liệu cá nhân**.

Câu này quan trọng. Ciphertext AES-GCM **không hết là PII**. Vẫn phải phân quyền, vẫn phải xóa khi hết hạn, vẫn không được log plaintext.

**Khoản 3:** cơ quan, tổ chức, cá nhân **quyết định việc mã hóa, giải mã** phù hợp với hoạt động xử lý. VentourKids quyết định mã hóa at-rest bằng AES-GCM cho roster, người đi kèm và hồ sơ y tế. Code: `AesStringConverter`. Ánh xạ này nằm ở LEGAL-002, mục Điều 12 khoản 1 và khoản 3.

### Slide 6 — Biện pháp kỹ thuật bắt buộc

Luật không dừng ở định nghĩa. **Điều 3 khoản 4 Luật 91** yêu cầu thực hiện đồng bộ các biện pháp, giải pháp về thể chế, **kỹ thuật**, con người để bảo vệ dữ liệu cá nhân.

**Luật An toàn thông tin mạng 2015, Điều 17:** tổ chức xử lý thông tin cá nhân phải áp dụng biện pháp **quản lý và kỹ thuật** để bảo vệ.

**Nghị định 356/2025, Điều 4 khoản 2:** trong quá trình xử lý dữ liệu cá nhân **nhạy cảm**, phải thiết lập phân quyền giới hạn truy cập, quy trình xử lý và các biện pháp bảo mật.

Bộ kỹ thuật roster của em: AES-GCM cộng masking cộng hashing cộng RBAC theo trường/plan cộng audit. AES là một lớp, không phải toàn bộ Điều 3 khoản 4.

### Slide 7 — Phân loại cơ bản và nhạy cảm

**Nghị định 356/2025, Điều 3** liệt kê dữ liệu cá nhân cơ bản. Em lấy bốn mục khớp roster: mục 1 họ tên; mục 2 ngày sinh; mục 7 số điện thoại; mục 9 thông tin mối quan hệ gia đình.

**Điều 4 khoản 1** là danh mục nhạy cảm. **Điểm d: tình trạng sức khỏe.** Đây là lý do hồ sơ y tế được mã hóa toàn bộ, không để plaintext. Luật 91 còn có **Điều 26** riêng cho thông tin sức khỏe: khoản 1 điểm a phải có sự đồng ý, trừ Điều 19; điểm b áp dụng đầy đủ quy định bảo vệ.

Sinh trắc học là Điều 4 khoản 1 điểm đ, vị trí là điểm h — thuộc face và GPS, không gộp vào bài AES-GCM này.

### Slide 8 — Luật Trẻ em Điều 21 và NĐ 56 Điều 33

**Luật Trẻ em 2016, Điều 21:** trẻ em có quyền bất khả xâm phạm về đời sống riêng tư, bí mật cá nhân.

**Nghị định 56/2017, Điều 33** liệt kê thông tin bí mật đời tư trẻ em, gồm: tên, tuổi; đặc điểm nhận dạng; tình trạng sức khỏe và đời tư trong bệnh án; thông tin thành viên gia đình, người chăm sóc; số điện thoại; nơi ở. Roster của em **khớp gần trọn** danh mục này. LEGAL-001 mục 5A.2.1 ghi nhận điều đó.

**Luật 91, Điều 24 khoản 2:** với trẻ em, người đại diện theo pháp luật thay mặt thực hiện quyền của chủ thể dữ liệu. Em nói thẳng: **AES-GCM đáp ứng biện pháp kỹ thuật, không thay thế sự đồng ý của cha mẹ.** Nếu hội đồng hỏi consent roster, em thừa nhận đây là lớp pháp lý/quy trình, không phải lớp cipher.

### Slide 9 — Đang truyền khác lúc đang lưu

Em phân biệt hai thời điểm, vì rất dễ nhầm.

Khi phụ huynh gửi form, HTTPS hay TLS bảo vệ đường truyền. Khi API đã ghi xong, dữ liệu nằm trong database: TLS không còn giúp nữa.

**AES-GCM bảo vệ at-rest.** Không nói AES thay TLS, cũng không nói TLS đã mã hóa cột PostgreSQL. Hai lớp, hai thời điểm.

### Slide 10 — Ba từ gốc

Ba từ gốc của mọi phép mã hóa.

**Plaintext**, bản rõ, là chữ người đọc được. Ví dụ họ tên Nguyễn Văn A đang nằm trong RAM API, sau khi request đã qua TLS.

**Ciphertext**, bản mã, là dãy byte sau AES. Nhìn như nhiễu. Decode Base64 cũng không ra tên.

**Key**, khóa AES, là bí mật dùng cả hai chiều. AES là mã hóa đối xứng nên khóa lúc mã hóa và lúc giải mã là một. Khóa không lưu trong cùng cột với dữ liệu. Mất khóa thì mất khả năng đọc PII đã lưu.

### Slide 11 — IV

IV, initialization vector, em gọi là **số phiên của một lần mã hóa**.

Hình dung khóa là chìa nhà dùng lâu dài. IV là số thứ tự mỗi lần khóa cửa. Cùng một tên, cùng một khóa, nhưng IV khác nhau thì ciphertext khác nhau. Người đọc database không biết hai hàng có cùng tên hay không.

IV không cần giấu. Attacker biết IV vẫn không đọc được nếu không có khóa. Nhưng với GCM có một quy tắc vàng: **không được tái sử dụng cùng IV với cùng khóa.** Reuse có thể lộ quan hệ plaintext và làm hỏng tính toàn vẹn. Code dự án sinh IV 12 byte bằng SecureRandom mỗi lần, không dùng timestamp, không hardcode.

### Slide 12 — Tag, Base64, AEAD

Ba thuật ngữ còn lại.

**Tag** là tem toàn vẹn do GCM sinh lúc mã hóa. 16 byte. Không phải password, không phải khóa AES, không phải chữ ký RSA. Sửa ciphertext, sửa IV, hoặc cắt tag thì giải mã thất bại.

**Base64** chỉ là cách viết bytes thành chữ để nhét vào cột text. Ai cũng decode Base64 được. Decode xong vẫn là nhiễu, chưa phải giải mã.

**AEAD** là authenticated encryption: một lần xử lý vừa che nội dung vừa kiểm tra có bị sửa hay không.

### Slide 13 — AES là mã hóa đối xứng

AES thuộc nhóm đối xứng: một khóa dùng hai chiều, khóa và mở.

Khác RSA hay ECDSA, dùng cặp khóa công khai và bí mật, thường cho chữ ký số. Vì vậy em không nói AES-GCM là chữ ký số. Không có non-repudiation theo nghĩa đó.

Hệ quả vận hành: **ai giữ roster AES key đều đọc được PII.** Khóa phải nằm secret manager, không commit Git, không đưa xuống trình duyệt.

### Slide 14 — AES là gì

AES là Advanced Encryption Standard, chuẩn NIST năm 2001, chọn từ thuật toán Rijndael.

AES là **block cipher**: luôn xử lý từng khối đúng 16 byte, tức 128 bit, dù khóa dài bao nhiêu.

Trong dự án, em không tự cài S-box. Code gọi `Cipher.getInstance("AES/GCM/NoPadding")`. Tuyên bố trung thực: dùng chuẩn, không tự invent cipher.

### Slide 15 — Khóa và số round

Block size luôn 128 bit. Cái đổi là độ dài khóa và số vòng lặp.

Khóa 16 byte là AES-128, 10 round.  
24 byte là AES-192, 12 round.  
32 byte là AES-256, 14 round.

Code VentourKids nhận cả ba, sau khi Base64-decode. Production nên dùng 32 byte. Lệnh tạo khóa là `openssl rand -base64 32`. Không lấy password tự gõ, JWT secret, hay HMAC GPS làm AES key.

### Slide 16 — Một khối 16 byte được xáo như thế nào

Ý tưởng một round AES gồm bốn phép.

AddRoundKey XOR khối với khóa vòng.  
SubBytes thay từng byte theo S-box.  
ShiftRows xoay các hàng.  
MixColumns trộn cột; round cuối bỏ bước này.

Lặp 10, 12 hoặc 14 round tùy khóa. Hội đồng không cần thuộc công thức. Điều cần nhớ: **AES xáo có kiểm soát từng khối 16 byte.** Dữ liệu dài hơn một khối thì phải có mode ở lớp trên. Toán do thư viện làm.

### Slide 17 — AES một mình chưa đủ

Họ tên học sinh, ghi chú y tế, dài hơn 16 byte. AES một mình không biết ghép các khối thành thông điệp dài.

Nếu cắt khối rồi mã độc lập kiểu ECB, khối giống nhau ra ciphertext giống nhau, lộ hình dạng dữ liệu. Vì vậy cần một **mode of operation**.

VentourKids chọn GCM. Tên đầy đủ trong code: `AES/GCM/NoPadding`. NoPadding vì GCM kiểu counter, không cần padding PKCS.

### Slide 18 — GCM là gì

GCM là Galois/Counter Mode. Chuẩn NIST SP 800-38D.

GCM **không phải cipher mới**. Vẫn dùng AES bên trong. GCM chỉ là kịch bản dùng máy AES cho dữ liệu dài, và làm thêm một việc: dán tem toàn vẹn.

Tên Galois lấy từ toán trên trường hữu hạn GF(2^128). Hội đồng chỉ cần nhớ: **một mode, hai việc.**

### Slide 19 — Một mode, hai nửa

Nửa Counter phụ trách **confidentiality**: che chữ. Công thức tư duy là ciphertext bằng plaintext XOR keystream.

Nửa Galois phụ trách **integrity**: dán tem. Tag 128 bit gắn với khóa, IV và ciphertext.

Hai nửa chạy trong cùng một lần encrypt. Lúc decrypt phải có đủ ciphertext và tag. Thiếu tag hoặc cắt tag là hỏng gói tin.

### Slide 20 — Counter Mode

Em đi chậm nửa Counter.

Lấy IV 12 byte, ghép bộ đếm, đưa vào AES cùng khóa, ra 16 byte **keystream**. XOR keystream với plaintext ra ciphertext. Tăng counter, lặp đến hết dữ liệu. Độ dài ciphertext xấp xỉ plaintext.

Decrypt không cần đảo ngược từng round AES theo nghĩa ECB. Chỉ cần sinh **lại đúng keystream** rồi XOR lần nữa: XOR hai lần ra plaintext gốc.

Đó là lý do IV phải unique. Trùng IV, trùng khóa thì trùng keystream, hai ciphertext XOR nhau ra quan hệ hai plaintext.

### Slide 21 — Tag sinh ra lúc mã hóa

Nửa Galois dùng GHASH để tóm tắt ciphertext thành một giá trị 128 bit, gắn với khóa và IV. Đổi bất kỳ một byte nào trong gói tin thì tóm tắt khác, tem không khớp.

Trong code, `TAG_BITS = 128`, tức 16 byte. Converter hiện **không dùng AAD**, additional authenticated data. Java `Cipher.doFinal` khi encrypt trả về ciphertext dính liền tag trong một mảng. Converter không tách tag ra cột riêng.

Công thức nhớ: encrypt ra ciphertext cộng tag. Decrypt nhận đủ bộ đó, trả plaintext hoặc lỗi xác thực. Không có trạng thái “ra chữ gần đúng”.

### Slide 22 — AEAD

AEAD là authenticated encryption with associated data.

Confidentiality: không có khóa thì không đọc được tên, SĐT, dị ứng.  
Integrity: bị sửa thì fail, không im lặng ra chữ rác.  
Associated data, nếu có, được xác thực nhưng không bị mã hóa, ví dụ mã trường hay mã bản ghi. Code roster hiện chưa truyền AAD. Đó là hướng nâng cấp, không phải trạng thái đang có.

Em cũng không bắt exception GCM rồi trả chuỗi rỗng như thể dữ liệu hợp lệ.

### Slide 23 — Bốn nguyên liệu

Tóm lại bốn nguyên liệu bắt buộc.

Khóa AES: bí mật, lấy từ môi trường, 16, 24 hoặc 32 byte.  
IV: 12 byte mới mỗi lần, không bí mật, cấm trùng với cùng khóa.  
Plaintext: PII UTF-8 trong RAM.  
Ra ciphertext và tag.

IV lưu cùng dữ liệu vì lúc đọc phải có lại đúng IV. Khóa không lưu cùng dữ liệu.

### Slide 24 — Khóa trong dự án

Khóa ưu tiên biến `VENTOURKIDS_ROSTER_ENCRYPTION_KEY`. Có fallback `APP_ENCRYPTION_KEY`. Giá trị là chuỗi Base64, decode ra đúng độ dài, rồi `SecretKeySpec` thuật toán AES.

Thiếu khóa thì không ghi PII được. Khóa cache trong process, không ghi xuống SQL, không log, không đưa vào client. Production lưu GitLab masked variable hoặc secret manager.

### Slide 25 — Mỗi lần mã hóa một IV mới

IV 12 byte vì đó là kích thước khuyến nghị của GCM, 96 bit. Code hằng số `IV_BYTES = 12`. Sinh trong `convertToDatabaseColumn` bằng `SecureRandom.nextBytes`.

Khi lưu, 12 byte IV đặt ở đầu payload. Khi đọc, cắt đúng 12 byte đầu. Không cần bảng IV riêng.

Cùng một tên học sinh, lưu hai lần, ra hai ciphertext khác nhau. **Đây là hành vi đúng**, không phải lỗi. Chính vì thế không so sánh equality trên cột đã mã hóa để biết hai người có cùng tên hay không.

### Slide 26 — Tag không phải chữ ký số

Em nhấn mạnh chỗ hay bị hỏi.

Chữ ký RSA dùng khóa riêng, đối phương verify bằng khóa công khai, có non-repudiation. Tag GCM thì khác: **mọi bên có cùng AES key đều tạo được tag hợp lệ.** Tag chỉ nói gói tin còn nguyên với khóa đó, không chứng minh “ai đó không chối được”.

Cắt tag, dán tag của record khác, hoặc sửa ciphertext: đều authentication failure.

### Slide 27 — Encryption, năm bước

Sang chương bốn, flow mã hóa. Đúng hàm `convertToDatabaseColumn`.

Một, lấy plaintext PII trong RAM.  
Hai, sinh IV 12 byte mới.  
Ba, khởi tạo AES-GCM, khóa môi trường, tag 128 bit.  
Bốn, ghép IV, ciphertext và tag.  
Năm, Base64 rồi ghi cột có hậu tố `_encrypted`.

Null hoặc chuỗi trống không mã hóa, trả null.

### Slide 28 — Ví dụ khóa họ tên

Ví dụ cụ thể. API đang có `fullName = "Nguyễn Văn A"`. TLS đã xong. JPA sắp INSERT.

JPA gọi converter. Converter lấy khóa từ env, không đưa khóa vào câu SQL. Sinh IV. `cipher.init(ENCRYPT_MODE, key, GCMParameterSpec(128, iv))`. `doFinal` trên bytes UTF-8.

PostgreSQL chỉ thấy chuỗi Base64 trong `full_name_encrypted`. Không có cột họ tên chữ thường. Chuỗi Base64 trên slide minh họa là ví dụ hình thức, không phải ciphertext thật của hệ thống.

### Slide 29 — Cột database trông như thế nào

Payload sau khi decode Base64 là một thanh bytes.

Mười hai byte đầu: IV.  
Giữa: ciphertext, dài xấp xỉ plaintext UTF-8.  
Mười sáu byte cuối: tag, Java dính sau ciphertext.

Người mở DBeaver, copy cột, decode Base64, vẫn chỉ thấy nhiễu. Muốn plaintext phải có khóa, đúng IV, tag còn nguyên, và đi qua decrypt.

Nhắc lại: **decode Base64 không phải decrypt.**

### Slide 30 — Decryption, năm bước

Chương năm, chiều đọc. Hàm `convertToEntityAttribute`.

Một, PostgreSQL trả Base64.  
Hai, decode ra bytes.  
Ba, tách 12 byte đầu làm IV.  
Bốn, GCM kiểm khóa, IV, ciphertext và tag.  
Năm, nếu khớp, ra plaintext UTF-8 trong RAM.

Không khớp thì `RosterEncryptionException`. Không trả tên giả.

Converter còn một đường legacy: chuỗi không giống payload Base64 mã hóa thì cho đi qua nguyên trạng. Việc này tránh vỡ dữ liệu cũ, **không chứng minh mọi hàng lịch sử đã được mã hóa.**

### Slide 31 — Ví dụ mở họ tên

SELECT trả Base64. Converter decode. Lấy `iv = raw[0..11]`, phần còn lại là ciphertext kèm tag. Init `DECRYPT_MODE` với cùng khóa lúc ghi.

Thư viện Java tự kiểm tag trước khi trả bytes. Khớp thì ra Nguyễn Văn A. Service nhìn thấy plaintext vì JPA đã convert.

Lưu ý: truy vấn JDBC thuần không chạy `@Convert`. Một số chỗ trong dự án phải gọi converter bằng tay. Authorization vẫn quyết định ai được gọi API đọc roster. AES không thay phân quyền.

### Slide 32 — Sửa một byte là hết plaintext

Ba case để thấy integrity.

Đổi một byte ciphertext, giữ nguyên IV và tag cũ: GHASH không khớp, fail.  
Dán tag của record khác vào: tag không được tính từ ciphertext này, fail.  
Sai AES key, kể cả IV đúng: fail. Đổi key rồi restart mà không re-encrypt thì dữ liệu cũ không mở được.

Hành vi đúng là ném exception. Không catch rồi return empty string. Trên production không thử corrupt dữ liệu thật.

Đây là lý do GCM hơn mode chỉ che chữ: **phát hiện can thiệp, không im lặng ra chữ rác.**

### Slide 33 — JPA converter

Gắn vào hệ thống bằng JPA `AttributeConverter`.

Khi ghi, `convertToDatabaseColumn` là encryption. Entity setter nhận String thường. Hibernate tự gọi encrypt trước INSERT hoặc UPDATE.

Khi đọc, `convertToEntityAttribute` là decryption. SELECT ra Base64, getter entity đã là plaintext.

File chứng minh: `AesStringConverter.java`. Cipher Java không thread-safe nên dùng `ThreadLocal`. Thiếu khóa hoặc GCM fail thì `RosterEncryptionException`.

### Slide 34 — Ba nhóm cột

Ba cách bảo vệ, không được gọi cùng một tên.

Cột `_encrypted`: AES-GCM. Họ tên, ngày sinh, SĐT, email, ghi chú, dị ứng, thuốc, bệnh nền.

Cột `_masked`: che hiển thị, ví dụ H***n hoặc ****1234. **Không phải mã hóa, không thay AES.**

Cột `_hash`: tra cứu một chiều, ví dụ SĐT phụ huynh. Hash không đảo ngược thành plaintext.

Encrypt, mask, hash là ba cơ chế khác nhau.

### Slide 35 — Ánh xạ điều luật → trường dữ liệu

Em chốt bằng một bảng nói miệng.

Họ tên, ngày sinh, SĐT phụ huynh: **NĐ 356 Điều 3** mục 1, 2, 7, 9, cộng **NĐ 56 Điều 33**, kỹ thuật AES-GCM kèm mask và hash SĐT.

Hồ sơ y tế: **NĐ 356 Điều 4 khoản 1 điểm d**, **Luật 91 Điều 26**, mã hóa toàn bộ cột medical.

Số định danh, mã học sinh: chỉ lưu hash, không plaintext — tinh thần **Luật 91 Điều 3 khoản 2**, chỉ xử lý đúng mục đích và phạm vi.

Nguồn đủ hơn nằm ở LEGAL-001 mục 5A.2.

### Slide 36 — AES-GCM không làm hộ lớp khác

HTTPS, TLS: đường truyền, không khóa cột PostgreSQL.  
HMAC-SHA256: ký telemetry GPS, không che tọa độ, không phải AES.  
BCrypt và SHA-256: mật khẩu và token, một chiều, không decrypt.  
RBAC và consent: ai được gọi API. AES không thay phân quyền.

Câu em muốn để lại: **HMAC không mã hóa GPS. Hash không phải mã hóa. Mask không phải mã hóa. AES-GCM mã hóa PII lúc lưu.**

### Slide 37 — Giới hạn

Em nói thẳng những gì AES-GCM không làm.

Không tìm được `WHERE full_name_encrypted = 'Nguyễn Văn A'`, vì IV làm ciphertext luôn khác.  
Không cứu được nếu khóa môi trường lộ, hoặc process API đang chạy bị chiếm.  
Đổi khóa tùy ý sẽ không mở được dữ liệu cũ. Rotation cần re-encrypt có kiểm soát. Converter hiện không lưu key version.  
Không thay **đồng ý của cha mẹ** theo Luật 91 Điều 24, cũng không thay quyền xóa theo Điều 14. **Mã hóa là biện pháp kỹ thuật, không phải cơ sở pháp lý để thu thập.**

Một khóa cho toàn bộ roster thì đơn giản, nhưng blast radius lớn. Đó là hướng nâng cấp, không phải trạng thái hiện có.

### Slide 38 — Bốn câu chốt

Em xin chốt bốn câu.

**AES** xáo từng khối 16 byte bằng một khóa dùng được cả hai chiều.  
**GCM** lấy AES để vừa che bằng Counter, vừa dán tem bằng Galois.  
**Encrypt:** IV ngẫu nhiên 12 byte, ra ciphertext cộng tag, Base64 vào PostgreSQL.  
**Decrypt:** tách IV, kiểm tag, chỉ trả plaintext khi gói tin còn nguyên và đúng khóa.

File chứng minh: `AesStringConverter.java`. Em xin chuyển sang bài Elasticsearch nếu hội đồng cho phép.

---

## Phần B — Elasticsearch

*Mở file `SLIDE_ELASTICSEARCH.html`. Đây là bài riêng, không đi lại encrypt/decrypt.*

### Slide 1 — Mở bài

Phần này em trình Elasticsearch trong VentourKids.

Elasticsearch là máy tìm chữ trên metadata. PostgreSQL vẫn là nguồn sự thật. Elasticsearch không phải kho PII, cũng không phải engine nhận diện khuôn mặt.

### Slide 2 — Elasticsearch là gì

Elasticsearch là search engine, không phải relational database.

Nó xây **inverted index**: tách văn bản thành token, từ token trỏ ngược tới danh sách document. Phù hợp gõ chữ, chịu lỗi chính tả nhẹ, lọc theo trường hay tour, xếp hạng relevance.

Nó không giữ ràng buộc, không thay PostgreSQL cho giao dịch. Mất Elasticsearch thì fallback database, dữ liệu gốc vẫn còn.

### Slide 3 — Ba cửa sổ tìm kiếm

Dự án dùng Elasticsearch cho ba việc.

Một, tìm học sinh theo tên, kèm trường, lớp, tour, trạng thái enrollment.  
Hai, tìm ảnh hoặc video đã duyệt theo tên học sinh được tag.  
Ba, lọc catalog gói tour công khai: keyword, điểm đến, giá, khối lớp, chỉ gói PUBLISHED.

Không lưu embedding, không điểm danh, không GPS.

### Slide 4 — Vì sao được phép có máy tìm kiếm

Em không làm Elasticsearch “cho có tính năng”. Căn cứ là nguyên tắc mục đích và biện pháp khi xử lý dữ liệu lớn.

**Luật 91/2025, Điều 3 khoản 2:** chỉ được thu thập, xử lý dữ liệu cá nhân đúng phạm vi, mục đích cụ thể, rõ ràng. Index của em chỉ phục vụ tìm học sinh, ảnh đã duyệt, catalog published. Không index hồ sơ y tế, không index embedding, không index ciphertext AES.

**Điều 3 khoản 4** lại yêu cầu biện pháp kỹ thuật. **Điều 30 khoản 1 và khoản 3:** dữ liệu cá nhân trong môi trường dữ liệu lớn, trí tuệ nhân tạo, điện toán đám mây phải xử lý đúng mục đích, giới hạn phạm vi cần thiết; hệ thống phải tích hợp bảo mật, xác thực, phân quyền truy cập.

**Nghị định 356/2025, Điều 9:** khi xử lý dữ liệu lớn, dùng phương thức xác thực phù hợp mức nhạy cảm, phân quyền để chỉ người có quyền mới truy cập. LEGAL-002 map Elasticsearch vào đúng cụm Điều 30 và NĐ 356 Điều 9, cùng JWT/RBAC. MFA toàn hệ thống em không tuyên bố đã đủ.

### Slide 5 — Không đưa đời tư trẻ lên chỉ mục tùy tiện

**Luật Trẻ em 2016, Điều 21** và **NĐ 56/2017, Điều 33** bảo vệ bí mật đời tư trẻ. **Điều 36 NĐ 56:** đưa thông tin đời tư trẻ lên môi trường mạng phải có đồng ý của cha mẹ và của trẻ từ đủ 7 tuổi. **Luật 91, Điều 24 khoản 2** cùng tinh thần.

**Luật 91, Điều 15 và Điều 16:** cung cấp, công khai dữ liệu cá nhân khi được đồng ý, phải kiểm soát mục đích và phạm vi.

Vì vậy Elasticsearch **không phải kho tên thật**: index học sinh dùng tên đã mask; media chỉ ảnh APPROVED; query có filter trường/tour. Catalog gói tour published không phải PII trẻ.

### Slide 6 — Index học sinh

Index `ventourkids-students`.

Document có id học sinh, trường, lớp, tour, tên, khối, trạng thái đăng ký khuôn mặt, URL ảnh.

Query là `multi_match` trên `fullName` điểm 3 và `displayName` điểm 2, operator AND, fuzziness AUTO.

Điểm em muốn nói rõ: **tên trong index là tên đã mask**, không phải họ tên plaintext lấy từ cột mã hóa. Đây là đánh đổi: tìm được gần đúng, không rải PII đầy đủ sang cụm tìm kiếm.

### Slide 7 — Index media

Index `ventourkids-media` chỉ nhận ảnh đã duyệt. Event `MEDIA_APPROVED` thì upsert. Ẩn, từ chối, hoặc xóa theo policy thì xóa document.

Tên học sinh trên ảnh lấy từ bảng `media_face_matches`: danh sách id và display name. Elasticsearch tìm theo chữ tag và caption, **không theo vector khuôn mặt**. File binary không nằm trong ES, chỉ URL và metadata.

### Slide 8 — Index gói tour

Index `ventourkids-tour-packages` chỉ giữ gói PUBLISHED. Đổi status khác thì xóa document, catalog không lộ bản nháp.

Elasticsearch trả danh sách UUID. API đọc chi tiết từ PostgreSQL. Elasticsearch lỗi thì service trả null và lọc bằng database.

### Slide 9 — Analyzer tiếng Việt

Pipeline phân tích: tokenizer cắt từ, lowercase, **asciifolding** bỏ dấu, rồi stopword tiếng Việt.

Asciifolding biến Nguyễn thành nguyen. Đó là lý do gõ không dấu vẫn ra có dấu. Mapping hiện tại không cài plugin analysis tiếng Việt riêng, dựa vào asciifolding trong `ElasticsearchIndexInitializer`.

### Slide 10 — Write path

Request nghiệp vụ không ghi Elasticsearch trực tiếp, để ES chậm không chặn người dùng.

Luồng: duyệt ảnh, import roster, hoặc publish tour → Kafka topic `elasticsearch.sync.events` → consumer nhóm `es-sync-group` → đọc lại PostgreSQL → index hoặc xóa document.

Bảng outbox cũ đã bỏ. Tắt `elasticsearch.enabled` thì bỏ qua im lặng.

### Slide 11 — Event nào thì ES đổi

Học sinh: lưu enrollment, import roster, rút consent khuôn mặt.  
Media: approved thì upsert; rejected, hidden, xóa policy thì delete.  
Gói tour: tạo, sửa, publish, đổi status.

Index `ventourkids-face-samples` được tạo lúc startup nhưng sync hiện **không đổ document**. Em không tuyên bố index đó đang phục vụ tìm kiếm.

### Slide 12 — Tìm học sinh

API `GET /api/v1/search/students/images`. Ưu tiên Elasticsearch. Không có hit, Elasticsearch tắt, hoặc lỗi thì fallback PostgreSQL.

Query kiểu bool: must là chữ, filter là schoolId, classId, tourId, có thể bắt enrollment ACTIVE. Sort theo score rồi tên.

Điểm danh khuôn mặt không đi qua API này.

### Slide 13 — Media và gói tour

Hai luồng không giống nhau.

Media ưu tiên query PostgreSQL. Không ra mới hỏi Elasticsearch theo `taggedStudentNames` và caption. Nếu đã có studentId thì chỉ dùng database.

Gói tour thì Elasticsearch lấy id, API hydrate từ bảng catalog. Fail thì lọc DB.

### Slide 14 — Không nhận diện khuôn mặt

Câu hay bị hỏi: Elasticsearch có nhận diện khuôn mặt không?

**Không.** PostgreSQL giữ giao dịch và dữ liệu gốc. Elasticsearch giữ chỉ mục chữ. **pgvector** mới so khớp embedding khi điểm danh. Ba hệ, ba việc.

### Slide 15 — Giới hạn

Tìm học sinh trên tên đã mask, không phải họ tên đầy đủ.  
Index face-samples chưa được sync.  
Kafka hoặc ES chậm có thể làm kết quả lệch tạm thời; có API reindex.  
Tắt cờ enabled thì hệ thống vẫn chạy bằng database.

### Slide 16 — Chốt Elasticsearch

Ba câu.

Elasticsearch là máy tìm chữ trên bản sao metadata; PostgreSQL mới là nguồn sự thật.  
Ba index đang dùng: students, media đã duyệt, tour published.  
Đồng bộ Kafka, query có filter phạm vi, lỗi thì về database.

Code: `ElasticsearchSyncService`, `StudentImageSearchService`, `TourPackageSearchService`.

Em xin hết phần trình bày. Em sẵn sàng trả lời câu hỏi của hội đồng.

---

## Câu hỏi có thể gặp — trả lời ngắn

**AES-GCM có phải chữ ký số không?**  
Không. Cùng một khóa đối xứng vừa tạo tag vừa kiểm tag. Không có non-repudiation như RSA.

**Biết IV rồi có đọc được tên học sinh không?**  
Không. IV không bí mật. Thiếu khóa AES thì không decrypt.

**Cùng một tên lưu hai lần, ciphertext khác nhau, có sai không?**  
Không. Mỗi lần một IV mới. Đó là hành vi đúng của GCM.

**HMAC có mã hóa GPS không?**  
Không. HMAC ký và xác thực. TLS mã hóa lúc truyền. AES-GCM mã hóa PII lúc lưu.

**Elasticsearch có chứa embedding khuôn mặt không?**  
Không. Matching mặt là pgvector. ES chỉ index metadata chữ.

**Tìm học sinh trên Elasticsearch có ra tên thật không?**  
Index đang dùng tên đã mask, không phải plaintext từ cột `full_name_encrypted`.

**Chức năng mã hóa bám luật nào?**  
Luật 91/2025/QH15 **Điều 12 khoản 1 và 3** (định nghĩa mã hóa/giải mã). **Điều 3 khoản 4** (biện pháp kỹ thuật). Luật ATTT mạng 2015 **Điều 17**. NĐ 356/2025 **Điều 4 khoản 2** khi xử lý dữ liệu nhạy cảm.

**Vì sao mã hóa cả tên lẫn hồ sơ y tế?**  
Tên, ngày sinh, SĐT: NĐ 356 **Điều 3** (dữ liệu cơ bản) và NĐ 56/2017 **Điều 33** (đời tư trẻ). Y tế: NĐ 356 **Điều 4 khoản 1 điểm d** và Luật 91 **Điều 26**.

**Mã hóa rồi có cần đồng ý cha mẹ nữa không?**  
Có. Luật 91 **Điều 24 khoản 2**: người đại diện thực hiện quyền của trẻ. AES không thay thế đồng ý.

**Dữ liệu đã mã hóa còn là dữ liệu cá nhân không?**  
Còn. Luật 91 **Điều 12 khoản 1** nói rõ: sau khi mã hóa vẫn là dữ liệu cá nhân.

**Elasticsearch bám luật nào?**  
Luật 91 **Điều 3 khoản 2** (đúng mục đích, phạm vi), **Điều 30 khoản 1 và 3** (dữ liệu lớn / cloud, bảo mật và phân quyền), NĐ 356 **Điều 9**. Tên mask và media đã duyệt: Luật Trẻ em **Điều 21**, NĐ 56 **Điều 33, 36**, Luật 91 **Điều 15–16, Điều 24**.

**Sao không trích Nghị định 13/2023?**  
Từ 01/01/2026 NĐ 13 đã được thay bằng Luật 91/2025 và NĐ 356/2025. Số điều cũ map sang Luật 91 trong LEGAL-001.
