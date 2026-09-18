# KTBMS — Đối chiếu Pháp lý & Tuân thủ Hệ thống

> **Tên tài liệu:** Bản đối chiếu pháp lý (Legal Compliance Traceability)
> **Hệ thống:** VenTourKid — Nền tảng quản lý tour trải nghiệm/dã ngoại cho học sinh (KTBMS)
> **Phiên bản:** v1.1 — 2026-07-31
> **Trạng thái:** ✅ Đầy đủ vòng đời + **rà soát độ mới văn bản 2026** (bổ sung Luật 91/2025 & NĐ 356/2025 thay NĐ 13/2023)
> **Đã bao phủ:** Destination · Activity · Tour Package · Booking/Hợp đồng · Prep §5A–§5H · Vận hành §6A–§6G · Auth §7 · Kết luận §8
> **Có thể bổ sung sau:** Admin/Dashboard · AI-assistant · Blog · các workflow phụ

---

## 0. Mục đích & phạm vi

Tài liệu này **đối chiếu từng chức năng đã cài đặt trong code** (`05-Development/ventourkid-api`) với **quy định pháp luật Việt Nam** và **tiêu chuẩn quốc tế** có liên quan, nhằm:

1. Chứng minh mỗi chức năng có căn cứ pháp lý (traceability: điều luật → chức năng).
2. Chỉ ra khoảng trống tuân thủ (thiếu chức năng luật yêu cầu) và phần **làm vượt mức cần thiết** (thu thập/xử lý nhiều hơn luật đòi hỏi — rủi ro về dữ liệu cá nhân).
3. Cung cấp nguồn tra cứu để nhóm phát triển & hội đồng nghiệm thu kiểm chứng.

> ⚖️ **Lưu ý pháp lý:** Đây là tài liệu hỗ trợ kỹ thuật, **không phải tư vấn pháp lý chính thức**. Số hiệu văn bản là chỉ dẫn tra cứu chuẩn; hãy đối chiếu bản gốc trên Công báo (vanban.chinhphu.vn) trước khi ra quyết định thiết kế có tính ràng buộc. Một số văn bản có thể đã được sửa đổi/thay thế sau ngày ban hành tài liệu này.

### Ký hiệu nhận xét tuân thủ

| Ký hiệu | Ý nghĩa |
|---|---|
| ✅ **ĐỦ** | Hệ thống đã đáp ứng yêu cầu của điều luật. |
| ⚠️ **THIẾU** | Luật yêu cầu nhưng hệ thống chưa/ chưa đủ chức năng. Cần bổ sung. |
| 🔵 **VƯỢT MỨC** | Hệ thống làm nhiều hơn luật yêu cầu (thường là thu thập/lưu trữ dữ liệu dư) — cần rà soát tối thiểu hoá dữ liệu. |
| ❓ **CẦN LÀM RÕ** | Trách nhiệm pháp lý còn mơ hồ hoặc phụ thuộc cách vận hành; cần quyết định nghiệp vụ. |
| ⛔ **KHÔNG ÁP DỤNG TRỰC TIẾP** | Nghĩa vụ thuộc về đơn vị vận hành/lữ hành, không phải nghĩa vụ của phần mềm — nhưng phần mềm nên hỗ trợ. |

---

## Danh mục văn bản pháp lý tham chiếu

> **Mục đích mục này:** liệt kê văn bản tra cứu **và** ánh xạ sang các luồng nghiệp vụ mục tiêu trong `02-Requirement/businessflow/` (BF-01 → BF-07, xem [BF-000](businessflow/BF-000_Overview.md)). Mỗi BF trong businessflow có ghi chú pháp lý (⚖ / mã Lx); bảng dưới là **chỉ mục ngược** từ văn bản → workflow, giúp đối chiếu khi review requirement hoặc nghiệm thu.

### Bảng tra cứu văn bản (L1–L22, S1–S2)

| # | Số hiệu | Tên gọi | Cơ quan / hiệu lực | Áp dụng workflow (BF) | Nguồn tra cứu |
|---|---|---|---|---|
| L1 | 09/2017/QH14 | **Luật Du lịch 2017** (vẫn hiệu lực; sửa phân cấp hành chính bởi NĐ 137/2025 & 138/2025) | Quốc hội — hiệu lực 01/01/2018 | **BF-01** (hợp đồng lữ hành), **BF-02** (bảo hiểm, thẻ HDV, điều kiện vận hành), **BF-03** (thực hiện tour) | https://vanban.chinhphu.vn (tra "Luật Du lịch 2017") · https://thuvienphapluat.vn/van-ban/Van-hoa-Xa-hoi/Luat-du-lich-2017-322936.aspx |
| L2 | 168/2017/NĐ-CP | Nghị định quy định chi tiết một số điều của Luật Du lịch | Chính phủ — 31/12/2017 (được sửa bởi NĐ 142/2018, NĐ 94/2021) | **BF-02**, **BF-03** (chi tiết điều kiện kinh doanh lữ hành, hướng dẫn viên) | https://thuvienphapluat.vn (tra "168/2017/NĐ-CP") |
| L3 | 06/2017/TT-BVHTTDL | Thông tư quy định chi tiết một số điều của Luật Du lịch | Bộ VHTTDL | **BF-02**, **BF-03** (hồ sơ HDV, chương trình tour) | https://thuvienphapluat.vn (tra "06/2017/TT-BVHTTDL") |
| L4 | 102/2016/QH13 | **Luật Trẻ em 2016** (vẫn hiệu lực; bản hợp nhất **108/VBHN-VPQH 27/8/2025**, Đ.21 không đổi) | Quốc hội — hiệu lực 01/06/2017 | **BF-02** (tỷ lệ giám sát, dị ứng bữa ăn), **BF-03** (an toàn trên tour), **BF-04** (bí mật đời tư trẻ), **BF-05–BF-07** (bảo vệ trẻ trong mọi xử lý dữ liệu/ảnh) | https://thuvienphapluat.vn/van-ban/Giao-duc/Luat-tre-em-2016-303313.aspx |
| L5 | 56/2017/NĐ-CP | Nghị định quy định chi tiết một số điều của Luật Trẻ em | Chính phủ — 09/05/2017 | **BF-04**, **BF-07** (đồng ý sử dụng hình ảnh trẻ — Đ.36); **BF-03** (thông báo phụ huynh khi sự cố) | https://thuvienphapluat.vn (tra "56/2017/NĐ-CP") |
| L6 | 13/2023/NĐ-CP | Nghị định Bảo vệ dữ liệu cá nhân — ⚠️ **ĐÃ BỊ THAY THẾ từ 01/01/2026** bởi L21+L22 (đọc thay bằng Luật 91/2025 + NĐ 356/2025) | Chính phủ — hết hiệu lực 31/12/2025 | *(chỉ đối chiếu lịch sử; trong BF ghi **L6** = đọc thay **L21/L22**)* | *(chỉ để đối chiếu dữ liệu cũ)* |
| L7 | 19/2023/QH15 | **Luật Bảo vệ quyền lợi người tiêu dùng 2023** | Quốc hội — hiệu lực 01/07/2024 | **BF-01** (proposal phải nêu đặt cọc, hủy, hoàn tiền — đồng ý có thông tin) | https://thuvienphapluat.vn (tra "19/2023/QH15") |
| L8 | 16/2023/QH15 | **Luật Giá 2023** | Quốc hội — hiệu lực 01/07/2024 | **BF-01** (minh bạch giá trong proposal/hợp đồng) | https://thuvienphapluat.vn (tra "Luat Gia 2023") |
| L9 | 32/2018/TT-BGDĐT | Thông tư ban hành **Chương trình giáo dục phổ thông 2018** (có Hoạt động trải nghiệm) | Bộ GD&ĐT | **BF-02** (trường duyệt lịch trình hoạt động giáo dục trải nghiệm) | https://thuvienphapluat.vn (tra "32/2018/TT-BGDĐT") |
| L10 | 16/2012/QH13 | Luật Quảng cáo 2012 | Quốc hội | **BF-07** (ảnh/video tour trên kênh công khai — không quảng cáo sai, không lạm dụng hình ảnh trẻ) | https://thuvienphapluat.vn (tra "Luat Quang cao 2012") |
| L11 | 86/2015/QH13 | Luật An toàn thông tin mạng 2015 | Quốc hội | Nền tảng chung; **BF-04** (bảo vệ tài khoản, log truy cập dữ liệu trẻ) | https://thuvienphapluat.vn (tra "An toan thong tin mang 2015") |
| L12 | 20/2023/QH15 | **Luật Giao dịch điện tử 2023** | Quốc hội — hiệu lực 01/07/2024 | **BF-01** (ký/xem hợp đồng điện tử, xác nhận giao dịch) | https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Luat-Giao-dich-dien-tu-2023-20-2023-QH15-513347.aspx |
| L13 | 55/2024/NĐ-CP | Nghị định quy định chi tiết Luật BVQLNTD (hợp đồng theo mẫu, điều kiện giao dịch chung) | Chính phủ — 2024 | **BF-01** (điều khoản bắt buộc trong hợp đồng tiêu dùng với trường) | https://moit.gov.vn (tra "55/2024/NĐ-CP") |
| L14 | 91/2015/QH13 | Bộ luật Dân sự 2015 (giao kết & hiệu lực hợp đồng, đại diện) | Quốc hội — hiệu lực 01/01/2017 | **BF-01** (đại diện trường ký hợp đồng, hiệu lực chữ ký) | https://thuvienphapluat.vn (tra "Bo luat Dan su 2015") |
| L15 | 123/2020/NĐ-CP | Nghị định về hoá đơn, chứng từ (hoá đơn điện tử) | Chính phủ | **BF-01** (thanh toán, chứng từ sau hợp đồng — ngoài phạm vi phần mềm tour nhưng liên quan vòng đời thương mại) | https://thuvienphapluat.vn (tra "123/2020/NĐ-CP") |
| L16 | 36/2024/QH15 | **Luật Trật tự, an toàn giao thông đường bộ 2024** (Điều 46 — xe chở học sinh/trẻ mầm non) | Quốc hội — hiệu lực 01/01/2025 | **BF-02** (xe, GPLX, kiểm định, sức chứa), **BF-03** (điểm danh lên/xuống xe, không bỏ sót trẻ) | https://xaydungchinhsach.chinhphu.vn/nhung-diem-moi-cua-luat-trat-tu-an-toan-giao-thong-duong-bo-2024-119240816153152427.htm |
| L17 | 55/2010/QH12 | **Luật An toàn thực phẩm 2010** | Quốc hội — hiệu lực 01/07/2011 | **BF-02** (nhà cung cấp suất ăn, chứng nhận ATTP) | https://luatminhkhue.vn/van-ban/luat-an-toan-thuc-pham-nam-2010.aspx |
| L18 | 13/2016/TT-BYT | Thông tư quy định điều kiện an toàn thực phẩm trong trường học | Bộ Y tế | **BF-02** (bữa ăn trên tour cho học sinh — điều kiện vệ sinh, dị ứng G17) | https://thuvienphapluat.vn (tra "13/2016/TT-BYT") |
| L19 | 147/2024/NĐ-CP | Nghị định quản lý, cung cấp, sử dụng dịch vụ Internet và thông tin trên mạng (trách nhiệm nền tảng/người dùng) | Chính phủ — 2024 | **BF-07** (livestream, album ảnh — trách nhiệm nền tảng, kiểm duyệt nội dung) | https://thuvienphapluat.vn (tra "147/2024/NĐ-CP") |
| L20 | 24/2018/QH14 | Luật An ninh mạng 2018 | Quốc hội — hiệu lực 01/01/2019 | Nền tảng; **BF-06** (báo cáo sự cố nghiêm trọng), **BF-04** (dữ liệu trọng yếu) | https://thuvienphapluat.vn (tra "Luat An ninh mang 2018") |
| **L21** | **91/2025/QH15** | ⭐ **Luật Bảo vệ dữ liệu cá nhân 2025** (nâng NĐ 13/2023 lên cấp Luật; 5 chương 39 điều; Đ.2 định nghĩa dữ liệu nhạy cảm gồm sinh trắc học/vị trí/sức khỏe; có quy định dữ liệu trẻ em + rút đồng ý của cha mẹ) | Quốc hội — **hiệu lực 01/01/2026** | **BF-02** (roster, consent), **BF-04** *(xuyên suốt)*, **BF-05** (sinh trắc học), **BF-03** (định vị/GPS), **BF-06–BF-07** (media, telemetry) | https://chinhphu.vn/?pageid=27160&docid=214590 · https://thuvienphapluat.vn/van-ban/Bo-may-hanh-chinh/Luat-Bao-ve-du-lieu-ca-nhan-2025-so-91-2025-QH15-625628.aspx |
| **L22** | **356/2025/NĐ-CP** | ⭐ Nghị định quy định chi tiết Luật BVDLCN (**THAY NĐ 13/2023**; 5 chương 42 điều) | Chính phủ — **hiệu lực 01/01/2026** | Cùng phạm vi **L21**; quy trình đồng ý, DPIA, lưu trữ, xóa — gắn **BF-04** | https://vanban.chinhphu.vn/?pageid=27160&docid=216387 |
| S1 | ISO 21101:2014 | *Adventure tourism — Safety management systems — Requirements* | ISO (tiêu chuẩn quốc tế) | **BF-02** (checklist an toàn), **BF-03**, **BF-06** (quản lý rủi ro, sự cố) | https://www.iso.org/standard/54857.html |
| S2 | ISO 31000:2018 | *Risk management — Guidelines* | ISO | **BF-02**, **BF-06** (đánh giá rủi ro trước READY và khi sự cố) | https://www.iso.org/standard/65694.html |

### Tóm tắt nội dung từng văn bản (luật nói gì?)

> Mục này bổ sung **nội dung quy định** — không chỉ liệt kê số hiệu. Mỗi mục gồm: *đối tượng điều chỉnh*, *nghĩa vụ chính liên quan VentourKid*, *điều khoản then chốt*.

#### Nhóm du lịch & thương mại dịch vụ

| Mã | Văn bản nói gì (tóm tắt) | Điều khoản then chốt |
|---|---|---|
| **L1** | Quy định khung **kinh doanh du lịch**: định nghĩa dịch vụ lữ hành, điểm đến, hướng dẫn viên; **bắt buộc mua bảo hiểm** trách nhiệm dân sự; **hợp đồng lữ hành** phải ghi rõ chương trình, giá, điều kiện hủy; điều kiện **vận chuyển khách** và **thẻ hướng dẫn viên** hợp lệ. | Đ.3 (định nghĩa), Đ.37 (bảo hiểm), Đ.39 (nội dung HĐ lữ hành), Đ.45 (vận tải), Đ.58 (HDV) |
| **L2** | Chi tiết hóa Luật Du lịch: **điều kiện kinh doanh lữ hành** (vốn, nhân sự, thiết bị); quy trình **cấp/sử dụng thẻ HDV**; hồ sơ chương trình tour; trách nhiệm doanh nghiệp với khách. | Các chương về lữ hành nội địa, HDV — đối chiếu BF-02/03 |
| **L3** | Hướng dẫn kỹ thuật Bộ VHTTDL: **mẫu hồ sơ HDV**, nội dung chương trình, quy định nghiệp vụ hướng dẫn đoàn. | Thông tư chi tiết — bổ trợ L1/L2 |
| **L7** | Bảo vệ **người tiêu dùng** (trường là bên mua dịch vụ): phải cung cấp **đầy đủ, chính xác** thông tin về giá, điều kiện giao dịch; **quyền đổi/trả/hủy** theo cam kết; cấm giao dịch gây nhầm lẫn. | Đ.9 (thông tin), Đ.25–32 (quyền NTĐ), Đ.33 (hợp đồng mẫu) |
| **L8** | Quy định **kê khai, niêm yết giá** dịch vụ/sản phẩm; giá bán phải **công khai, trung thực**; cơ chế quản lý giá trong giao dịch thương mại. | Đ.11–12 (niêm yết), Đ.14 (giá dịch vụ) |
| **L12** | **Giao dịch điện tử** có giá trị pháp lý tương đương văn bản giấy; yêu cầu **xác thực danh tính**, lưu vết giao dịch, **xác nhận** trước khi ràng buộc các bên. | Đ.8–9 (hợp đồng ĐT), Đ.22 (chứng thực) |
| **L13** | Chi tiết Luật BVQLNTD: **điều khoản bắt buộc** trong hợp đồng tiêu dùng; quyền **một bên chấm dứt**; trách nhiệm bồi thường khi vi phạm. | Điều khoản HĐ theo mẫu — BF-01 |
| **L14** | **Giao kết hợp đồng**: đại diện theo pháp luật/ủy quyền; **hiệu lực** khi đủ điều kiện chấp thuận; hợp đồng điện tử tuân Bộ luật Dân sự. | Đ.385–425 (hợp đồng), Đ.140 (đại diện) |
| **L15** | **Hóa đơn điện tử** bắt buộc trong giao dịch; lưu trữ chứng từ; trách nhiệm kê khai thuế sau thanh toán tour. | Ngoài phạm vi phần mềm tour nhưng liên quan vòng đời thương mại |

#### Nhóm trẻ em & giáo dục

| Mã | Văn bản nói gì (tóm tắt) | Điều khoản then chốt |
|---|---|---|
| **L4** | **Quyền trẻ em** được bảo vệ toàn diện: môi trường **an toàn**, cấm hành vi gây hại; **bí mật đời tư**; khi sự cố — **ưu tiên cứu chữa**, thông báo gia đình/cơ quan; hạn chế lộ hình ảnh/dữ liệu nhận dạng trẻ. | Đ.5–6 (an toàn), Đ.21 (riêng tư), Đ.36–37 (hình ảnh), Đ.47–48 (sự cố) |
| **L5** | Chi tiết Luật Trẻ em: **đồng ý của cha mẹ** trước khi sử dụng hình ảnh trẻ em cho mục đích công khai; quy trình **bảo vệ trẻ** khi tham gia hoạt động ngoài gia đình/trường. | Đ.36 (hình ảnh trẻ), Đ.80 (trách nhiệm tổ chức) |
| **L9** | Chương trình GDPT 2018 có **hoạt động trải nghiệm, giáo dục ngoài lớp**; trường phải **phê duyệt** nội dung, đảm bảo mục tiêu giáo dục và an toàn học sinh. | Phần Hoạt động trải nghiệm — BF-02 |

#### Nhóm vận tải, ATTP, an ninh mạng

| Mã | Văn bản nói gì (tóm tắt) | Điều khoản then chốt |
|---|---|---|
| **L16** | **Xe chở học sinh/trẻ mầm non**: GPLX phù hợp, xe đạt **kiểm định**, **sức chứa** không vượt quy định; quy trình **đón/trả** an toàn — không bỏ sót trẻ trên xe. | **Đ.46** (xe chở HS) — BF-02/03 |
| **L17** | **An toàn thực phẩm**: cơ sở cung cấp suất ăn phải đạt điều kiện vệ sinh, **chứng nhận ATTP**; trách nhiệm khi gây ngộ độc. | Đ.12–13 (điều kiện cơ sở), Đ.55 (trách nhiệm) |
| **L18** | **ATTP trong trường học**: quy định bếp ăn, bảo quản, dị ứng thực phẩm; phối hợp ghi nhận **dị ứng** trên roster tour. | Toàn văn TT-BYT — BF-02 (G17 dị ứng) |
| **L10** | **Quảng cáo** phải trung thực; cấm lợi dụng hình ảnh trẻ em **trái phép** hoặc gây hiểu lầm về dịch vụ tour. | Đ.8 (cấm), Đ.21 (trẻ em trong QC) |
| **L11** | **An toàn thông tin**: bảo vệ hệ thống, tài khoản; phòng chống truy cập trái phép vào dữ liệu người dùng. | Đ.8–9 (bảo vệ hệ thống) |
| **L19** | **Dịch vụ Internet**: trách nhiệm của nền tảng cung cấp nội dung (livestream, album); **kiểm duyệt**, gỡ nội dung vi phạm. | Điều khoản về livestream/UGC — BF-07 |
| **L20** | **An ninh mạng**: bảo vệ dữ liệu trọng yếu; **báo cáo sự cố** an ninh mạng nghiêm trọng trong thời hạn quy định. | Đ.17 (báo cáo sự cố) — BF-06 |

#### Nhóm bảo vệ dữ liệu cá nhân (hiện hành từ 01/01/2026)

| Mã | Văn bản nói gì (tóm tắt) | Điều khoản then chốt |
|---|---|---|
| **L21** | **Luật BVDLCN** (cấp luật): định nghĩa DLCN, **dữ liệu nhạy cảm** (sinh trắc học, vị trí, sức khỏe); **nguyên tắc** xử lý (mục đích, tối thiểu, có thời hạn); **quyền chủ thể** (truy cập, sửa, xóa, **rút đồng ý**); **dữ liệu trẻ em** cần đồng ý cha mẹ (và trẻ ≥7 tuổi); xử lý khẩn cấp để **bảo vệ tính mạng**; chế tài nặng. | Đ.2, Đ.4, Đ.10, Đ.14, Đ.17, **Đ.24**, **Đ.31** |
| **L22** | **Nghị định chi tiết** Luật 91/2025: quy trình **thu thập đồng ý** (nội dung, hình thức); **đánh giá tác động** (DPIA) với dữ liệu nhạy cảm; **thời hạn lưu trữ**, xóa/hủy; biện pháp bảo vệ kỹ thuật & tổ chức; báo cáo vi phạm. | Thay toàn bộ NĐ 13/2023 — gắn BF-04 |
| **L6** *(lịch sử)* | NĐ 13/2023 (hết hiệu lực 31/12/2025): nội dung tương tự L21/L22 ở mức nghị định — **đọc lại qua bảng ánh xạ điều** ở cuối mục này. | Chỉ đối chiếu tài liệu cũ |

#### Tiêu chuẩn quốc tế (tham chiếu, không phải luật)

| Mã | Văn bản nói gì (tóm tắt) | Áp dụng |
|---|---|---|
| **S1** | Hệ thống quản lý **an toàn du lịch trải nghiệm**: đánh giá rủi ro hoạt động, kế hoạch ứng phó, đào tạo HDV, ghi nhận sự cố. | Checklist READY, BF-03/06 |
| **S2** | **Quản trị rủi ro**: nhận diện → đánh giá → xử lý → theo dõi; áp dụng trước khi tour READY và khi có sự cố. | BF-02/06 |

### Ma trận workflow nghiệp vụ ↔ căn cứ pháp lý (đồng bộ `businessflow/`)

Bảng này là **nội dung bổ sung** tương ứng từng file BF — dùng khi đọc diagram PlantUML hoặc `business-flow-summary.md`.

| BF | Tên luồng (file) | Giai đoạn vòng đời tour | Văn bản chính | Luật quy định gì / yêu cầu gì | Phần đối chiếu code |
|---|---|---|---|---|---|
| **BF-01** | [Booking → Contract](businessflow/BF-01_Booking_Contract.md) | Trường tìm tour → proposal → hợp đồng | **L1** Đ.39; **L7**; **L12**; **L13**; **L14** | **L1:** HĐ lữ hành phải ghi chương trình, giá, điều kiện hủy. **L7:** NTĐ được biết đặt cọc/hoàn tiền trước khi đồng ý. **L12/L14:** Ký điện tử có giá trị như văn bản giấy nếu đủ xác thực. | §4 Booking/Hợp đồng |
| **BF-02** | [Operation Prep → READY](businessflow/BF-02_Operation_Prep_Readiness.md) | Upload roster → chuẩn bị vận hành | **L4**, **L9**, **L16**, **L17**, **L18**, **L21/L22**, **L1** | **L1:** Bắt buộc bảo hiểm, HDV có thẻ, xe đạt điều kiện. **L16 Đ.46:** Xe HS đủ kiểm định/GPLX/sức chứa. **L21:** Roster là DLCN trẻ — thu thập tối thiểu, có đồng ý PH. **L17/L18:** Suất ăn đạt ATTP, ghi dị ứng. | §5 Prep §5A–§5H |
| **BF-03** | [Tour Execution](businessflow/BF-03_Tour_Execution.md) | Thực hiện tour ngoài hiện trường | **L16**, **L4**, **L21/L22**, **L5** | **L16:** Không bỏ sót trẻ khi lên/xuống xe. **L21:** GPS/vị trí chỉ trong thời gian tour và có consent. **L4:** Môi trường an toàn, bảo vệ riêng tư trên hiện trường. | §6 Vận hành §6A–§6G |
| **BF-04** | [Consent & Data Lifecycle](businessflow/BF-04_Consent_Data_Lifecycle.md) | Xuyên suốt (sau roster) | **L21/L22**, **L4**, **L5** | **L21 Đ.24:** DLCN trẻ cần đồng ý PH (và trẻ ≥7). **L21 Đ.10/14:** Rút đồng ý → ngừng xử lý, xóa/khử nhận dạng. **L22:** Quy trình thu thập, lưu trữ, DPIA cho dữ liệu nhạy cảm. | §7 Auth & consent |
| **BF-05** | [Face Enrollment](businessflow/BF-05_Face_Enrollment.md) | Tiền đề READY (song song BF-02) | **L21** Đ.2/24/31, **L4** | **L21 Đ.31:** Sinh trắc học (khuôn mặt) = dữ liệu nhạy cảm — bắt buộc đồng ý rõ ràng trước khi lưu embedding. **L4:** Không lộ nhận dạng trẻ ngoài mục đích đã đồng ý. | §6B, §5A |
| **BF-06** | [Incident / Emergency](businessflow/BF-06_Incident_Emergency.md) | Trong tour (nhánh BF-03) | **L4** Đ.47–48, **L21** Đ.17, **L16** | **L4:** Ưu tiên cứu chữa, thông báo gia đình khi sự cố. **L21 Đ.17:** Được xử lý DLCN khẩn cấp để bảo vệ tính mạng (không cần đồng ý trước). **L16:** Không kết thúc chuyến khi còn thiếu HS. | §6E |
| **BF-07** | [Media Upload & Sharing](businessflow/BF-07_Media_Upload.md) | Trong / sau tour | **L5** Đ.36, **L21**, **L4** Đ.21, **L19** | **L5 Đ.36:** Dùng hình ảnh trẻ công khai cần đồng ý PH. **L19:** Nền tảng chịu trách nhiệm kiểm duyệt livestream/UGC. **L21:** Chỉ chia sẻ media trong phạm vi consent scope. | §6G |

### Nội dung căn cứ theo từng bước trong `business-flow-summary.md`

Ánh xạ tóm tắt luồng trong [business-flow-summary.md](business-flow-summary.md) §1 với BF, văn bản **và nội dung luật yêu cầu**:

| Bước nghiệp vụ (summary) | BF | Văn bản | Luật nói gì (tóm tắt) |
|---|---|---|---|
| Trường gửi yêu cầu → Sales proposal → chấp nhận hợp đồng | **BF-01** | L1, L7, L8, L12, L14 | Phải công khai giá, điều kiện hủy/hoàn; HĐ lữ hành đủ nội dung; giao kết điện tử hợp lệ |
| Upload danh sách học sinh | **BF-02**, **BF-04** | L21, L22, L4 | DLCN trẻ chỉ thu tối thiểu; có căn cứ đồng ý PH; bảo vệ quyền riêng tư trẻ |
| Xác nhận phụ huynh, giấy phép, quyền riêng tư | **BF-04**, **BF-05** | L21 Đ.24, L5 Đ.36, L22 | Đồng ý theo từng mục đích (face/media/GPS); hình ảnh trẻ cần PH chấp thuận |
| Lập kế hoạch vận hành (xe, HDV, bảo hiểm, suất ăn) | **BF-02** | L1, L16, L17, L18, S1/S2 | Bảo hiểm bắt buộc; xe HS đạt chuẩn; suất ăn ATTP; đánh giá rủi ro trước READY |
| Thực hiện tour — điểm danh, GPS, sự cố, media | **BF-03**, **BF-06**, **BF-07** | L16, L21, L4, L5, L19 | Điểm danh/GPS trong consent; ưu tiên an toàn khi sự cố; media/livestream có kiểm duyệt |
| Kết thúc tour → báo cáo, lưu trữ, thanh toán | **BF-03**, **BF-04** | L21 Đ.14, L15 | Xóa/giảm dữ liệu hết hạn retention; chứng từ thanh toán nếu có |

> **Ghi chú đồng bộ mã L6 trong businessflow:** các file BF hiện ghi **L6** (NĐ 13/2023) trong note PlantUML. Từ 01/01/2026, khi đọc BF hãy **thay L6 → L21 + L22** theo bảng ánh xạ điều khoản ở mục dưới; nội dung nghĩa vụ (đồng ý, nhạy cảm, xóa, trẻ em) **không đổi**.

*(Bảng L1–L22 ở trên đã bao phủ đủ module vận tải, y tế roster, an toàn thực phẩm, dữ liệu sinh trắc học và media theo businessflow.)*

> ### ⏱️ CẬP NHẬT ĐỘ MỚI VĂN BẢN (rà soát 2026-07-31)
>
> **Thay đổi lớn — Bảo vệ dữ liệu cá nhân:** từ **01/01/2026**, khung pháp lý là **Luật 91/2025/QH15 (L21) + Nghị định 356/2025/NĐ-CP (L22)** — **NĐ 13/2023/NĐ-CP (L6) đã bị THAY THẾ**. Tài liệu này soạn khi L6 còn hiệu lực, nên **mọi trích dẫn "NĐ 13/2023 (L6) Điều X" trong các phần dưới nay phải đọc là Luật 91/2025 + NĐ 356/2025**.
>
> **Nguyên tắc GIỮ NGUYÊN giá trị** (Luật mới kế thừa & nâng cấp NĐ 13/2023): đồng ý theo mục đích, dữ liệu nhạy cảm, dữ liệu trẻ em cần đồng ý cha mẹ, quyền rút đồng ý & xóa, lưu trữ có thời hạn. **Chỉ khác:** căn cứ nay là **Luật (cấp cao hơn nghị định)** + NĐ 356/2025; số điều **đã ánh xạ** sang Luật 91/2025 — xem bảng dưới.
>
> **📌 Bảng ánh xạ số điều (NĐ 13/2023 → Luật 91/2025):**
>
> | Chủ đề trích trong tài liệu | Cũ — NĐ 13/2023 | **Mới — Luật 91/2025/QH15** |
> |---|---|---|
> | Dữ liệu cá nhân nhạy cảm (định nghĩa) | Đ.2 | **Đ.2** (giải thích) + **Đ.26** (sức khỏe) + **Đ.31** (vị trí & sinh trắc học) |
> | Quyền chủ thể / đồng ý | Đ.9, Đ.11 | **Đ.4** (quyền & nghĩa vụ chủ thể) + **Đ.10** (rút lại đồng ý, hạn chế xử lý) |
> | Quyền xóa dữ liệu | Đ.16 | **Đ.4** + **Đ.14** (xóa/hủy/khử nhận dạng) |
> | Dữ liệu trẻ em + đồng ý cha mẹ | Đ.20 | **Đ.24** (bảo vệ dữ liệu trẻ em; trẻ ≥7 tuổi cần đồng ý của **trẻ + người đại diện**; rút đồng ý tại **K.3**) |
> | Nguyên tắc (mục đích/tối thiểu/thời hạn) · biện pháp bảo vệ · xử lý để bảo vệ tính mạng | Đ.3 · Đ.26–28 · Đ.17 | Có điều tương ứng trong Luật 91/2025 + NĐ 356/2025 — **số điều cụ thể cần chốt từ bản PDF chính thức** |
>
> *Nguồn ánh xạ: đối chiếu nội dung Luật 91/2025 qua nguồn phụ (atld.vn bản VN-EN, luatvietnam); **nên xác nhận lần cuối với PDF chính thức** trên bocongan.gov.vn / chinhphu.vn (các cổng trả 403 khi tự động lấy toàn văn).*
>
> **Điểm mới của Luật 91/2025 CỦNG CỐ phân tích của tài liệu (không làm sai, mà làm mạnh hơn):**
> - **Điều 2** xác định dữ liệu nhạy cảm gồm **dữ liệu sinh trắc học · dữ liệu vị trí · dữ liệu sức khỏe** → củng cố trực tiếp §6B (khuôn mặt), §5H/§6C (định vị trẻ), §5A (y tế) — các phần này càng đúng hướng.
> - **Quyền rút đồng ý của cha/mẹ** cho dữ liệu trẻ được quy định **minh thị ở cấp Luật** → củng cố BF-04 (vòng đời đồng ý → rút → xóa).
> - **Chế tài mạnh:** phạt hành chính tới **10 lần** khoản thu từ mua bán dữ liệu trái phép → rủi ro tuân thủ tăng đáng kể, các GAP về consent-gate/scope (GAP-30/40/41/46/48/50) càng cấp thiết.
>
> **Currency các văn bản khác (đã rà 2026-07-31):**
> - Luật Du lịch 2017 (L1): **còn hiệu lực** — chưa có luật thay; chỉ sửa phân cấp hành chính bởi NĐ 137/2025 & 138/2025 (không đụng nội dung Đ.37/39/45/58 đã trích).
> - Luật Trẻ em 2016 (L4): **còn hiệu lực** — bản hợp nhất 108/VBHN-VPQH (27/8/2025); Điều 21 (bí mật đời tư) không đổi.
> - NĐ 56/2017 (L5), Luật ATTP 2010 (L17), Luật GTĐB 2024 (L16), BVQLNTD 2023 (L7), GDĐT 2023 (L12): **chưa thấy thay thế**.
> - **Khuyến nghị:** rà lại độ mới định kỳ (mỗi 6 tháng) — luật số hoá/dữ liệu đang thay đổi nhanh.

---

# PHẦN 1 — Module Destination (Điểm đến / Đối tác)

## 1.1. Chức năng hiện có (nguồn: code)

**Bảng dữ liệu `destinations`** lưu: `destination_name`, `contact_full_name`, `phone`, `email`, `address`, `last_updated_price` (giá **tham khảo**, không tự cộng vào booking), `latitude`/`longitude`, `status` (ACTIVE/INACTIVE), mốc thời gian tạo/sửa.

**Chức năng** (`DestinationController`): tạo · liệt kê (lọc theo trạng thái/từ khoá) · xem chi tiết · cập nhật · kích hoạt / ngừng kích hoạt. **Không có xoá cứng** (chỉ deactivate). Truy cập theo **quyền hạn** `DESTINATION_VIEW` / `DESTINATION_MANAGE` (`@PreAuthorize hasAuthority`).

**Đã biết còn thiếu (ghi trong code — ADR-06):** không có field `capacity` (sức chứa) và `safetyRules` (quy tắc an toàn).

## 1.2. Đối chiếu điều luật

### 1.2.1 — Điểm đến như một "điểm du lịch"

**Căn cứ — Luật Du lịch 2017 (L1), Điều 3 khoản 7:** *"Điểm du lịch là nơi có tài nguyên du lịch được đầu tư, khai thác phục vụ khách du lịch."*

**=> Hệ thống:** mô hình hoá điểm đến thành danh mục đối tác có toạ độ, địa chỉ, thông tin liên hệ — phục vụ ghép vào chương trình tour.

**Nhận xét: ✅ ĐỦ (ở mức danh mục thương mại).** Hệ thống biểu diễn điểm đến đủ để lập lịch trình. Toạ độ lat/long hỗ trợ định vị/bản đồ — phù hợp thực tiễn.

**Nguồn:** L1 Điều 3 — https://thuvienphapluat.vn/van-ban/Van-hoa-Xa-hoi/Luat-du-lich-2017-322936.aspx

---

### 1.2.2 — Điều kiện an toàn của điểm đến (đối tượng phục vụ là trẻ em)

**Căn cứ — Luật Du lịch 2017 (L1), Điều 26** (điều kiện công nhận điểm du lịch) yêu cầu điểm du lịch phải bảo đảm **an ninh, trật tự, an toàn xã hội, vệ sinh môi trường** và có các điều kiện phục vụ khách. **Kết hợp Luật Trẻ em 2016 (L4), Điều 5 & Điều 6** (bảo đảm môi trường an toàn cho trẻ em, nghiêm cấm hành vi gây tổn hại).

**=> Hệ thống hiện tại:** **KHÔNG** lưu bất kỳ thuộc tính an toàn nào của điểm đến — không có sức chứa tối đa, không có cảnh báo rủi ro (khu vực nước, độ cao…), không có quy tắc an toàn, không có tình trạng kiểm định.

**Nhận xét: ⚠️ THIẾU (mức độ ưu tiên cao vì đối tượng là trẻ em).** Code ghi rõ `capacity`/`safetyRules` bị loại bỏ có chủ đích (ADR-06). Với hệ thống chuyên phục vụ học sinh, nên bổ sung tối thiểu: **sức chứa an toàn**, **cờ cảnh báo rủi ro**, **ghi chú quy tắc an toàn/điều kiện phù hợp lứa tuổi**. Tham chiếu tiêu chuẩn **ISO 21101 (S1)** về quản lý an toàn trong du lịch trải nghiệm và **ISO 31000 (S2)** về quản trị rủi ro.

**Nguồn:** L1 Điều 26; L4 Điều 5, 6; ISO 21101:2014 — https://www.iso.org/standard/54857.html

---

### 1.2.3 — Dữ liệu cá nhân của người liên hệ đối tác

**Căn cứ — Nghị định 13/2023/NĐ-CP (L6), Điều 2 & Điều 3:** họ tên, số điện thoại, email của cá nhân (`contact_full_name`, `phone`, `email`) là **dữ liệu cá nhân**; việc xử lý phải có căn cứ (Điều 3 nguyên tắc, Điều 9–11 về sự đồng ý / các trường hợp xử lý không cần đồng ý như thực hiện hợp đồng) và **biện pháp bảo vệ**.

**=> Hệ thống:** lưu và cho phép truy vấn thông tin liên hệ của người đại diện điểm đến. Kiểm soát truy cập **theo quyền hạn** (`DESTINATION_VIEW`).

**Nhận xét: ✅ một phần / ❓ CẦN LÀM RÕ.** Phân quyền chi tiết `@PreAuthorize` là điểm cộng về bảo vệ dữ liệu (hạn chế truy cập). **Tuy nhiên** chưa thấy: (a) căn cứ pháp lý xử lý (đồng ý của người liên hệ hoặc điều khoản hợp đồng đối tác), (b) nhật ký truy cập DLCN, (c) chính sách lưu trữ/xoá. Vì đây là DLCN của **người trưởng thành đại diện đối tác** (không phải trẻ em), mức rủi ro trung bình — nhưng vẫn thuộc phạm vi NĐ 13/2023.

**Nguồn:** L6 Điều 2, 3, 9–11 — https://thuvienphapluat.vn (tra "13/2023/NĐ-CP")

---

### 1.2.4 — Giá tham khảo của điểm đến

**Căn cứ — Luật Giá 2023 (L8)** (niêm yết giá) và **Luật BVQLNTD 2023 (L7), Điều 9** (cung cấp thông tin chính xác về giá).

**=> Hệ thống:** `last_updated_price` được ghi chú rõ là **giá tham khảo nội bộ, không tự động cộng vào giá booking/tour**.

**Nhận xét: ✅ ĐỦ / 🔵 thiết kế thận trọng đúng.** Vì đây là giá đầu vào nội bộ (không phải giá niêm yết cho người tiêu dùng cuối), không phát sinh nghĩa vụ niêm yết công khai. Việc **tách biệt** giá tham khảo khỏi giá bán tránh rủi ro hiển thị sai giá cho khách — phù hợp tinh thần L7/L8.

**Nguồn:** L7 Điều 9; L8 — https://thuvienphapluat.vn (tra "19/2023/QH15", "Luat Gia 2023")

## 1.3. Tổng kết & khuyến nghị — Destination

| Hạng mục | Trạng thái | Khuyến nghị |
|---|---|---|
| Mô hình điểm đến phục vụ lịch trình | ✅ ĐỦ | Giữ nguyên |
| An toàn cho trẻ (sức chứa, rủi ro, quy tắc) | ⚠️ THIẾU | Bổ sung field `capacity`, `risk_flags`, `safety_notes`; đối chiếu ISO 21101 |
| Bảo vệ DLCN người liên hệ | ❓ CẦN LÀM RÕ | Ghi nhận căn cứ xử lý + nhật ký truy cập + chính sách lưu trữ |
| Giá tham khảo | ✅ ĐỦ | Giữ nguyên tách biệt giá tham khảo/giá bán |

---

# PHẦN 2 — Module Activity (Hoạt động)

## 2.1. Chức năng hiện có (nguồn: code)

**Bảng `activity_templates`** lưu: `name`, `detail` (văn bản tự do), `kind` (NORMAL — hoạt động danh mục / PICKUP–DROPOFF — điểm đón/trả tại trường), khoá ngoại `destination_id`, `status` (ACTIVE/INACTIVE). Hoạt động **gắn với đúng một điểm đến**.

**Chức năng** (`ActivityController`): tạo · liệt kê (lọc trạng thái/điểm đến/từ khoá) · xem · cập nhật · kích hoạt/ngừng · liệt kê theo điểm đến. Không xoá cứng. Quyền `ACTIVITY_VIEW` / `ACTIVITY_MANAGE`.

## 2.2. Đối chiếu điều luật

### 2.2.1 — Hoạt động là thành phần dịch vụ của chương trình du lịch

**Căn cứ — Luật Du lịch 2017 (L1), Điều 3 khoản 8:** chương trình du lịch gồm **lịch trình, dịch vụ** định trước. Hoạt động (activity) chính là "dịch vụ" cấu thành mỗi điểm dừng trong lịch trình.

**=> Hệ thống:** activity là đơn vị tái sử dụng, gắn điểm đến, được ghép vào itinerary của tour package.

**Nhận xét: ✅ ĐỦ.** Mô hình phản ánh đúng khái niệm "dịch vụ trong chương trình". Việc tách `PICKUP/DROPOFF` khỏi hoạt động thường (`NORMAL`) giúp biểu diễn khâu đưa/đón — phù hợp thực tế tour học sinh.

**Nguồn:** L1 Điều 3.8

---

### 2.2.2 — Hoạt động phù hợp lứa tuổi & mục tiêu giáo dục

**Căn cứ — Luật Trẻ em 2016 (L4), Điều 44–45** (quyền được giáo dục, học tập, vui chơi, giải trí **phù hợp lứa tuổi**) và **Thông tư 32/2018/TT-BGDĐT (L9)** — Chương trình GDPT 2018 quy định **Hoạt động trải nghiệm** phải gắn với mục tiêu, yêu cầu cần đạt theo cấp/lớp.

**=> Hệ thống hiện tại:** activity chỉ có `name` + `detail` (văn bản tự do). **Không** có trường: độ tuổi/khối lớp phù hợp, mục tiêu giáo dục, yêu cầu cần đạt.

**Nhận xét: ⚠️ THIẾU.** Với hệ thống phục vụ trường học, nên bổ sung metadata: `suitable_grade_range` (khối lớp phù hợp), `educational_objective` (mục tiêu giáo dục), để (a) khớp Chương trình GDPT 2018, (b) hỗ trợ nhà trường chọn hoạt động đúng lứa tuổi. Hiện `target_grade` chỉ tồn tại ở cấp **Tour Package** (§3), chưa xuống tới từng activity.

**Nguồn:** L4 Điều 44, 45; L9 (phần Hoạt động trải nghiệm)

---

### 2.2.3 — An toàn của hoạt động (rủi ro, giám sát)

**Căn cứ — Luật Trẻ em 2016 (L4), Điều 6** (nghiêm cấm hành vi gây tổn hại) và **Điều 47–48** (bảo vệ trẻ em, phòng ngừa nguy cơ); tiêu chuẩn **ISO 21101 (S1)** yêu cầu đánh giá rủi ro cho từng hoạt động trải nghiệm.

**=> Hệ thống:** không lưu mức độ rủi ro, yêu cầu giám sát, hay điều kiện an toàn của từng hoạt động. `detail` là văn bản tự do, không cấu trúc.

**Nhận xét: ⚠️ THIẾU (ưu tiên cao).** Hoạt động dã ngoại có thể gồm bơi, leo trèo, giao thông… Nên bổ sung: `risk_level`, `min_supervision_ratio` (tỷ lệ người lớn/trẻ tối thiểu), `safety_requirements`. Đây là nền tảng để module Incident/Operation Plan sau này ràng buộc an toàn.

**Nguồn:** L4 Điều 6, 47, 48; ISO 21101:2014

## 2.3. Tổng kết & khuyến nghị — Activity

| Hạng mục | Trạng thái | Khuyến nghị |
|---|---|---|
| Hoạt động là dịch vụ trong lịch trình | ✅ ĐỦ | Giữ nguyên |
| Phù hợp lứa tuổi & mục tiêu giáo dục | ⚠️ THIẾU | Thêm `suitable_grade_range`, `educational_objective` |
| An toàn & giám sát | ⚠️ THIẾU | Thêm `risk_level`, `min_supervision_ratio`, `safety_requirements` |

---

# PHẦN 3 — Module Tour Package (Chương trình tour)

## 3.1. Chức năng hiện có (nguồn: code)

**Bảng `tour_packages`** lưu: `name`, `target_grade` (khối lớp mục tiêu), `description`, `duration_days`, `min_capacity`/`max_capacity`, `base_price`, `status` (DRAFT → PUBLISHED → DEACTIVATED/ARCHIVED), người tạo/sửa, `tags[]`, danh sách **itinerary items** và **ảnh**.

**Itinerary item** (`tour_package_itinerary_item`): `day_no` (ngày thứ mấy), `time_of_day` (giờ), `title`, `description`, `sort_order`, `kind`, khoá ngoại `activity_id`. Lịch trình là **tương đối** (ngày-trong-tour + giờ), chỉ quy đổi sang ngày dương lịch tuyệt đối khi lập booking.

**Chức năng** (`TourPackageController`): tạo (kèm ảnh) · liệt kê/lọc · xem · cập nhật · **publish / deactivate / reactivate / archive** · CRUD itinerary item · CRUD ảnh (thêm, sắp xếp, đặt ảnh bìa, xoá) · gắn/gỡ tag. Quyền `TOURPACKAGE_VIEW` / `TOURPACKAGE_MANAGE`. Trang public riêng (`PublicTourPackageController`).

## 3.2. Đối chiếu điều luật

### 3.2.1 — Tour Package = "Chương trình du lịch" theo luật (ánh xạ cốt lõi)

**Căn cứ — Luật Du lịch 2017 (L1), Điều 3 khoản 8:** *"Chương trình du lịch là văn bản thể hiện **lịch trình, dịch vụ và giá bán được định trước** cho chuyến đi của khách du lịch từ điểm xuất phát đến điểm kết thúc chuyến đi."*

**=> Hệ thống:** ánh xạ trực tiếp và đầy đủ:
- **Lịch trình** ⇒ danh sách itinerary items (day_no + time_of_day + title/description + activity).
- **Dịch vụ** ⇒ các activity gắn trong itinerary (kèm điểm đến).
- **Giá bán định trước** ⇒ `base_price`.
- **Thời lượng** ⇒ `duration_days`; điểm xuất phát/kết thúc ⇒ mốc `PICKUP`/`DROPOFF`.

**Nhận xét: ✅ ĐỦ (ánh xạ rất khớp).** Đây là điểm mạnh nhất về tuân thủ: cấu trúc dữ liệu tour package phản ánh gần như trọn vẹn định nghĩa "chương trình du lịch". Vòng đời DRAFT→PUBLISHED cũng khớp yêu cầu chương trình phải được duyệt/công bố trước khi bán.

**Nguồn:** L1 Điều 3.8

---

### 3.2.2 — Công khai thông tin chương trình cho người tiêu dùng

**Căn cứ — Luật BVQLNTD 2023 (L7), Điều 9** (cung cấp thông tin chính xác, đầy đủ về hàng hoá/dịch vụ) và **Luật Du lịch 2017 (L1), Điều 37 khoản 1** (doanh nghiệp lữ hành phải **công khai, minh bạch** chương trình, thực hiện đúng chương trình đã bán); **Luật Giá 2023 (L8)** về niêm yết giá.

**=> Hệ thống:** trang public (`PublicTourPackageController`) hiển thị tour đã `PUBLISHED` kèm mô tả, ảnh, giá `base_price`, lịch trình.

**Nhận xét: ✅ ĐỦ.** Có kênh công khai riêng, chỉ phát hành tour đã publish, có giá + lịch trình + hình ảnh minh hoạ. Đáp ứng nghĩa vụ minh bạch thông tin & niêm yết giá.

**Nguồn:** L7 Điều 9; L1 Điều 37.1; L8

---

### 3.2.3 — Nội dung tối thiểu của chương trình du lịch

**Căn cứ — Luật Du lịch 2017 (L1), Điều 39** (hợp đồng lữ hành) & **Thông tư 06/2017/TT-BVHTTDL (L3)** hướng dẫn nội dung chương trình du lịch (mô tả tuyến hành trình, lịch trình chi tiết, dịch vụ cung cấp, giá và các khoản gồm/không gồm, điều kiện, quyền–nghĩa vụ…).

**=> Hệ thống có:** tên, mô tả, lịch trình chi tiết theo ngày/giờ, dịch vụ (activity), giá gốc, thời lượng, sức chứa.
**Hệ thống chưa có (ở cấp package):** phân tách "giá đã bao gồm / chưa bao gồm", điều kiện huỷ, quyền–nghĩa vụ, mua bảo hiểm khách.

**Nhận xét: ⚠️ THIẾU một phần (nhiều nội dung nằm ở module Booking/Hợp đồng, cần link chéo).** Ở cấp tour package, `base_price` là số đơn — chưa mô tả cấu phần giá (gồm/không gồm) mà L3 khuyến nghị công khai. Các nội dung hợp đồng (điều kiện huỷ, bảo hiểm) thuộc module **Booking/Contract** — sẽ đối chiếu ở phần sau; cần bảo đảm liên kết dữ liệu để chương trình đã bán khớp hợp đồng.

**Nguồn:** L1 Điều 39; L3 (nội dung chương trình du lịch)

---

### 3.2.4 — Bảo hiểm cho khách du lịch là trẻ em

**Căn cứ — Luật Du lịch 2017 (L1), Điều 37 khoản 1 điểm i** và **Điều 71** (doanh nghiệp lữ hành phải **mua bảo hiểm cho khách du lịch** trong thời gian thực hiện chương trình, trừ khi khách đã có bảo hiểm cho toàn tuyến).

**=> Hệ thống:** tour package **không** có trường bảo hiểm. (Trong dự án, "assurance/insurance" được xử lý ở **Operation Plan / Booking** — xem memory `businessflow`: assurance = bảo hiểm.)

**Nhận xét: ⛔ KHÔNG ÁP DỤNG TRỰC TIẾP tại package / ⚠️ cần đảm bảo ở tầng vận hành.** Nghĩa vụ bảo hiểm là bắt buộc theo luật với đối tượng trẻ em. Tour package là template nên không giữ bảo hiểm là hợp lý, **nhưng** cần ràng buộc: không thể vận hành một chuyến (operation plan) thiếu bảo hiểm. Ghi nhận để đối chiếu khi làm phần Operation Plan/Booking.

**Nguồn:** L1 Điều 37.1(i), Điều 71

---

### 3.2.5 — Sức chứa & tỷ lệ giám sát trẻ em

**Căn cứ — Luật Trẻ em 2016 (L4), Điều 5** (bảo đảm an toàn cho trẻ) và thực tiễn tổ chức hoạt động trải nghiệm (L9) đòi hỏi **tỷ lệ giáo viên/người phụ trách trên số học sinh** đủ để giám sát.

**=> Hệ thống:** có `min_capacity`/`max_capacity` (sức chứa đoàn) và `target_grade` (khối lớp). **Không** có ràng buộc tỷ lệ người lớn/trẻ hay số HDV tối thiểu.

**Nhận xét: ⚠️ THIẾU.** `max_capacity` mới kiểm soát quy mô đoàn, chưa kiểm soát **an toàn giám sát**. Nên bổ sung `min_supervision_ratio` (hoặc suy ra từ activity §2.2.3) để hệ thống cảnh báo khi số người lớn không đủ. `target_grade` là điểm cộng (✅) giúp khớp lứa tuổi.

**Nguồn:** L4 Điều 5; L9

---

### 3.2.6 — Hình ảnh & quảng bá không sai lệch

**Căn cứ — Luật Quảng cáo 2012 (L10), Điều 8** (cấm quảng cáo sai sự thật, gây nhầm lẫn) và **Luật BVQLNTD 2023 (L7)** (thông tin trung thực).

**=> Hệ thống:** quản lý ảnh tour (thêm/sắp xếp/ảnh bìa/xoá), caption.

**Nhận xét: ✅ ĐỦ về mặt kỹ thuật / ❓ phụ thuộc vận hành.** Chức năng ảnh là trung tính; nghĩa vụ "không sai lệch" thuộc về người nhập liệu. Nên cân nhắc quy trình duyệt nội dung trước khi `PUBLISHED` để giảm rủi ro quảng bá sai.

**Nguồn:** L10 Điều 8; L7

---

### 3.2.7 — Lưu vết người tạo/sửa (trách nhiệm giải trình)

**Căn cứ — Luật BVQLNTD 2023 (L7)** và nguyên tắc trách nhiệm giải trình trong **NĐ 13/2023 (L6), Điều 3**.

**=> Hệ thống:** lưu `created_by_staff_profile_id` / `updated_by_staff_profile_id` và mốc thời gian; hành động quản trị đi kèm phân quyền.

**Nhận xét: ✅ ĐỦ.** Có dấu vết chủ thể chịu trách nhiệm nội dung chương trình — hỗ trợ giải trình khi có khiếu nại của người tiêu dùng.

**Nguồn:** L7; L6 Điều 3

## 3.3. Tổng kết & khuyến nghị — Tour Package

| Hạng mục | Trạng thái | Khuyến nghị |
|---|---|---|
| Ánh xạ "chương trình du lịch" (lịch trình/dịch vụ/giá) | ✅ ĐỦ | Điểm mạnh — giữ nguyên |
| Công khai thông tin & niêm yết giá | ✅ ĐỦ | Giữ nguyên trang public |
| Nội dung tối thiểu (giá gồm/không gồm, điều kiện) | ⚠️ THIẾU | Bổ sung mô tả cấu phần giá; liên kết Booking/Contract |
| Bảo hiểm khách (trẻ em) | ⚠️ tầng vận hành | Ràng buộc ở Operation Plan — không cho vận hành nếu thiếu |
| Tỷ lệ giám sát an toàn | ⚠️ THIẾU | Thêm `min_supervision_ratio` |
| Quảng bá/hình ảnh trung thực | ✅ / ❓ | Cân nhắc bước duyệt nội dung trước publish |
| Lưu vết trách nhiệm | ✅ ĐỦ | Giữ nguyên |

---

# PHẦN 4 — Module Booking / Hợp đồng lữ hành

> **Điểm khác biệt cách đối chiếu:** phần này đối chiếu **cả LUỒNG nghiệp vụ**, không chỉ cấu trúc dữ liệu — vì mỗi bước trong quy trình (đề xuất, duyệt nội dung trước khi ký, chốt bản ký) đều tương ứng một nghĩa vụ pháp lý. Các trích dẫn điều luật ở phần này đã được xác thực qua tra cứu trực tuyến (xem link trong từng mục).

## 4.1. Luồng & chức năng hiện có (nguồn: code)

**Vòng đời Booking** (`BookingStateMachineImpl` — nơi DUY NHẤT được đổi trạng thái, gác theo vai trò):

```
DRAFT ──SUBMIT──▶ PENDING ──CLAIM(Sales)──▶ IN_CONSULTATION
   └─(tư vấn)─ PROPOSAL_CREATED ──▶ PROPOSAL_SENT
        ├─ PROPOSAL_ACCEPTED ─▶ ACCEPTED ──TOUR_CONFIRMED(Sales)──▶ CONFIRMED
        └─ PROPOSAL_REJECTED ─▶ IN_CONSULTATION (quay lại thương lượng)
CONFIRMED ──TOUR_STARTED(SYSTEM)──▶ ONGOING ──TOUR_COMPLETED(SYSTEM)──▶ COMPLETED
(DRAFT/PENDING/IN_CONSULTATION ──CANCEL──▶ CANCELLED)
```

**Vòng đời Hợp đồng** (`ContractStatus`, tách rời khỏi BookingStatus — ADR-ALT-02, **duyệt nội dung TRƯỚC khi ký**):

```
DRAFT ──submit-review──▶ PENDING_REVIEW ──(TM approve)──▶ APPROVED_FOR_SIGNING
      └─(auto-approve nếu khớp template chuẩn)─┘
APPROVED_FOR_SIGNING ──đính bản scan ký+dấu──▶ SIGNED ──finalize──▶ (Booking: ACCEPTED→CONFIRMED)
PENDING_REVIEW ──reject(reason)──▶ DRAFT (giữ lý do, không trạng thái cụt)
```

**Dữ liệu chính:** `Booking` (trường học đại diện, sĩ số dự kiến `expected_student_count`, khối lớp, ngày mong muốn, yêu cầu đặc biệt, kênh ONLINE/OFFLINE); `BookingVersion` (phiên bản đề xuất có giá/xe/lịch trình — cho phép thương lượng nhiều vòng); `Contract` gắn với **một BookingVersion** và lưu: `clauses` (snapshot điều khoản dạng JSONB, giữ nguyên `{{placeholder}}`), `template_version`, `variables` (giá trị merge: tên trường, đơn giá…), `signed_document_id` (trỏ tới file scan đã ký, URL S3 luôn tái tạo, không lưu cứng), `rejection_reason`, người/thời điểm duyệt. Hợp đồng bị từ chối **được giữ nguyên**, tái nộp tạo **bản Contract mới**.

**Kiểm soát truy cập:** state machine gác theo vai trò (`SCHOOL_REPRESENTATIVE`, `SALES_STAFF`, `TOUR_MANAGER`, `SYSTEM`); endpoint hợp đồng theo quyền `CONTRACT_MANAGE` (soạn/sửa/nộp/chốt) và `CONTRACT_APPROVE` (duyệt/từ chối — Tour Manager).

## 4.2. Đối chiếu điều luật (theo luồng)

### 4.2.1 — Vì sao có bước ĐỀ XUẤT (proposal) & tư vấn trước khi giao kết

**Căn cứ — Luật BVQLNTD 2023 (L7), Điều 9** (người tiêu dùng có quyền được cung cấp **thông tin chính xác, đầy đủ** về dịch vụ trước khi giao dịch) + **Luật Du lịch 2017 (L1), Điều 3 khoản 8** (chương trình du lịch là dịch vụ có **giá bán định trước**).

**=> Luồng hệ thống:** trước khi có bất kỳ ràng buộc hợp đồng nào, Sales phải lập **đề xuất** (`PROPOSAL_SENT`) — một `BookingVersion` có giá, xe, lịch trình cụ thể — để nhà trường xem và **chấp nhận tường minh** (`PROPOSAL_ACCEPTED`) hoặc từ chối để thương lượng lại. Mỗi vòng thương lượng là một version.

**Nhận xét: ✅ ĐỦ (luồng phản ánh đúng nguyên tắc "định giá & đồng thuận trước khi giao kết").** Việc tách version cho phép chứng minh nhà trường đã chấp nhận **đúng phiên bản** nào (giá/lịch trình nào) — bảo vệ cả hai bên khi tranh chấp. Đây là lý do pháp lý cốt lõi của bước đề xuất, không chỉ là bước nghiệp vụ.

**Nguồn:** L7 Điều 9 — https://thuvienphapluat.vn/chinh-sach-phap-luat-moi/vn/ho-tro-phap-luat/chinh-sach-moi/65066/nhung-dieu-khoan-khong-duoc-quy-dinh-trong-hop-dong-giao-ket-voi-nguoi-tieu-dung-tu-01-7-2024 · L1 Điều 3 — https://caselaw.vn/van-ban-phap-luat/314031-luat-du-lich-2017

---

### 4.2.2 — Hợp đồng lữ hành phải LẬP THÀNH VĂN BẢN

**Căn cứ — Luật Du lịch 2017 (L1), Điều 39 khoản 2:** *"Hợp đồng lữ hành phải được lập thành văn bản."*

**=> Hệ thống:** sinh hợp đồng từ template, xuất file `.doc` (`/contracts/{id}/export`), và **đính bản scan có chữ ký + đóng dấu** (`signed_document_id`) làm trạng thái cuối `SIGNED`.

**Nhận xét: ✅ ĐỦ.** Mô hình "văn bản giấy ký ướt + đóng dấu, số hoá bằng bản scan" đáp ứng yêu cầu "lập thành văn bản". Nếu về sau chuyển sang **ký điện tử**, phải tuân thủ **Luật Giao dịch điện tử 2023 (L12)** về chữ ký điện tử/chứng thư điện tử — hiện dùng scan là phương án an toàn, không phát sinh nghĩa vụ chữ ký số.

**Nguồn:** L1 Điều 39 — https://thuvienphapluat.vn/phap-luat/hop-dong-lu-hanh-can-phai-co-nhung-noi-dung-chinh-nao-khach-du-lich-mua-chuong-trinh-du-lich-thong--109011-35824.html · L12 — https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Luat-Giao-dich-dien-tu-2023-20-2023-QH15-513347.aspx

---

### 4.2.3 — NỘI DUNG BẮT BUỘC của hợp đồng lữ hành (5 nhóm a–e)

**Căn cứ — Luật Du lịch 2017 (L1), Điều 39 khoản 3** — hợp đồng lữ hành **phải có**:
- **(a)** số lượng, chất lượng, giá, thời gian, phương thức cung cấp dịch vụ trong chương trình;
- **(b)** giá trị hợp đồng và phương thức thanh toán;
- **(c)** điều khoản loại trừ trách nhiệm trong trường hợp bất khả kháng;
- **(d)** điều kiện và trách nhiệm tài chính khi thay đổi, bổ sung, huỷ bỏ hợp đồng;
- **(e)** điều khoản về bảo hiểm cho khách du lịch.

**=> Hệ thống có KHUNG chứa đủ:** `clauses` (snapshot điều khoản) + `variables` (đơn giá, sĩ số, ngày…) + liên kết `BookingVersion` (lịch trình/xe/giá). Nghĩa là cấu trúc kỹ thuật **đủ chỗ** cho cả 5 nhóm a–e.

> **⚠️ Phân lớp quan trọng — Proposal (báo giá) ≠ Hợp đồng.** 5 nhóm a–e là yêu cầu của **HỢP ĐỒNG** (Điều 39), **không phải của proposal**. Trong code, `BookingVersion` (proposal) chỉ là **lớp thương mại**: sĩ số, đơn giá, đặt cọc `depositPercent`, lịch trình, khoản phụ thu (`additionalItems`), ghi chú tự do `otherInfo` — comment code ghi rõ "xe/HDV/tracker xử lý sau ở operation plan". Các điều khoản pháp lý (c) bất khả kháng, (d) điều kiện huỷ/thay đổi, (e) bảo hiểm, trách nhiệm, giải quyết tranh chấp **chỉ nằm ở `Contract.clauses`** (snapshot từ template). Đây là **thiết kế đúng**: chấp nhận proposal (`ACCEPTED`) **chưa** tạo ràng buộc pháp lý — văn bản ràng buộc là hợp đồng ký sau (`SIGNED`→`finalize`). Do đó **không đòi hỏi** (c)/(d)/(e) nằm trong proposal. *Lưu ý duy nhất (L7 Điều 9 — quyền được thông tin trước khi cam kết):* proposal nên **tóm tắt** chính sách đặt cọc/huỷ/hoàn (đã có `depositPercent` + `otherInfo`) để nhà trường chấp nhận có hiểu biết; **toàn văn** điều khoản đặt ở hợp đồng.

**Nhận xét: ⚠️ THIẾU/❓ CẦN LÀM RÕ — phụ thuộc NỘI DUNG TEMPLATE (ở tầng hợp đồng, không phải proposal).** Việc hợp đồng có **thực sự đủ** 5 nhóm nội dung luật định hay không phụ thuộc vào **văn bản template**. Theo ghi nhận dự án, hiện chỉ có **một template do seeder tạo, không có CRUD quản trị** ([[project_contract_template_mgmt_gap]]). **Cần kiểm tra template seed** có đủ điều khoản (c) bất khả kháng, (d) điều kiện huỷ & trách nhiệm tài chính, (e) bảo hiểm — đây là những nhóm dễ thiếu nhất. **Đề nghị:** đưa checklist 5 nhóm a–e thành ràng buộc kiểm tra ở bước duyệt (§4.2.4).

**Nguồn:** L1 Điều 39 khoản 3 — https://thuvienphapluat.vn/phap-luat/hop-dong-lu-hanh-can-phai-co-nhung-noi-dung-chinh-nao-khach-du-lich-mua-chuong-trinh-du-lich-thong--109011-35824.html

---

### 4.2.4 — Vì sao có bước DUYỆT NỘI DUNG trước khi ký (PENDING_REVIEW → APPROVED_FOR_SIGNING)

**Căn cứ — Luật BVQLNTD 2023 (L7), Điều 23–28** (kiểm soát **hợp đồng theo mẫu / điều kiện giao dịch chung**: nội dung phải rõ ràng, không chứa điều khoản gây bất lợi/bị cấm cho người tiêu dùng) + **Nghị định 55/2024/NĐ-CP (L13)** + **Điều 39 Luật Du lịch (L1)** (nội dung bắt buộc). Hợp đồng bán tour cho trường là **hợp đồng theo mẫu** áp dụng cho nhiều khách — thuộc diện kiểm soát này.

**=> Luồng hệ thống:** hợp đồng **không thể chuyển thẳng sang ký**; phải qua `submit-review` → `PENDING_REVIEW`, nơi **Tour Manager** (quyền `CONTRACT_APPROVE`) rà soát nội dung, **approve** (→ `APPROVED_FOR_SIGNING`) hoặc **reject kèm lý do** (→ về `DRAFT`). Có cơ chế **auto-approve** khi hợp đồng khớp template chuẩn.

**Nhận xét: ✅ ĐỦ — đây là điểm mạnh tuân thủ (kiểm soát trước khi ràng buộc / control-before-commit).** Bước duyệt chính là chốt pháp lý bảo đảm hợp đồng không thiếu nội dung luật định và không chứa điều khoản trái luật trước khi phát sinh hiệu lực với nhà trường. **Lưu ý:** cơ chế auto-approve chỉ an toàn nếu **template chuẩn đã được thẩm định pháp lý** — vì hiện không có CRUD template, nên template seed cần được rà soát pháp lý một lần thật kỹ (gắn với §4.2.3).

**Nguồn:** L7 Điều 23–28 — https://tapchicongthuong.vn/hop-dong-theo-mau--dieu-kien-giao-dich-chung-theo-luat-bao-ve-quyen-loi-nguoi-tieu-dung-nam-2023-121016.htm · L13 (NĐ 55/2024) — https://moit.gov.vn/tin-tuc/bao-chi-voi-nguoi-dan/nhung-diem-moi-cua-nghi-dinh-so-55-2024-nd-cp-quy-dinh-chi-tiet-mot-so-dieu-cua-luat-bao-ve-quyen-loi-nguoi-tieu-dung-20.html

---

### 4.2.5 — Vì sao SNAPSHOT điều khoản bất biến + version template + giữ hợp đồng bị từ chối

**Căn cứ — Luật Giao dịch điện tử 2023 (L12)** (giá trị pháp lý & **tính toàn vẹn** của thông điệp dữ liệu) + **Luật BVQLNTD 2023 (L7)** (không được đơn phương thay đổi điều khoản đã giao kết bất lợi cho người tiêu dùng) + nguyên tắc chứng cứ.

**=> Hệ thống:** khi tạo hợp đồng, `clauses` được **chụp ảnh (snapshot) vào JSONB** kèm `template_version`; hợp đồng bị `reject` **không bị xoá/sửa** mà giữ lại, lần soạn mới tạo **bản Contract mới**. `variables` merge tách riêng khỏi phần diff.

**Nhận xét: ✅ ĐỦ — thiết kế bằng chứng tốt.** Snapshot bất biến + versioning + không ghi đè bản bị từ chối bảo toàn **bằng chứng nội dung đã thoả thuận tại từng thời điểm**, chống sửa lén sau giao kết và hỗ trợ giải quyết tranh chấp. Rất phù hợp tinh thần L12/L7.

**Nguồn:** L12 — https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Luat-Giao-dich-dien-tu-2023-20-2023-QH15-513347.aspx · L7 — https://tapchicongthuong.vn/hop-dong-theo-mau--dieu-kien-giao-dich-chung-theo-luat-bao-ve-quyen-loi-nguoi-tieu-dung-nam-2023-121016.htm

---

### 4.2.6 — Bảo hiểm cho khách du lịch là TRẺ EM (nghĩa vụ bắt buộc)

**Căn cứ — Luật Du lịch 2017 (L1), Điều 37 khoản 1 điểm đ:** doanh nghiệp kinh doanh dịch vụ lữ hành nội địa phải *"Mua bảo hiểm cho khách du lịch trong thời gian thực hiện chương trình du lịch, trừ trường hợp khách du lịch đã có bảo hiểm cho toàn bộ chương trình du lịch"* — **kết hợp Điều 39 khoản 3 điểm (e)** (điều khoản bảo hiểm phải nằm trong hợp đồng).

**=> Đây là HAI nghĩa vụ ở HAI thời điểm khác nhau — không được gộp:**

| Nghĩa vụ | Căn cứ | Thời điểm đúng | Bản chất |
|---|---|---|---|
| Hợp đồng phải **có điều khoản** bảo hiểm | Điều 39.3.e | Lúc soạn/ký hợp đồng | Chỉ là **văn bản cam kết** — không cần danh sách người tham gia |
| **Thực sự mua** bảo hiểm cho khách | Điều 37.1.đ ("trong thời gian thực hiện chương trình") | Trước khi chạy tour (Operation Plan) | Cần **roster thật** → chứng từ bảo hiểm đích danh |

**=> Hệ thống:** hợp đồng có **chỗ chứa** điều khoản bảo hiểm (clause); bảo hiểm thực tế ("assurance") được quản lý ở **Operation Plan** ([[project_businessflow_roadmap]] — assurance = bảo hiểm).

**Nhận xét: ⚠️ THIẾU (ưu tiên cao) — nhưng ràng buộc phải đặt ĐÚNG TẦNG.** Ở tầng **hợp đồng, KHÔNG** nên ép upload chứng từ bảo hiểm thật: lúc ký chưa có danh sách người tham gia thực tế (roster import diễn ra sau), nên không thể mua bảo hiểm đích danh ngay. Đúng ra là **mô hình 2 tầng**:
> 1. **Hợp đồng:** template **bắt buộc có điều khoản (e)** (chỉ là text cam kết), kiểm ở bước duyệt (§4.2.4). Rẻ, khả thi ngay.
> 2. **Operation Plan:** đặt **hard gate** — bắt buộc **upload chứng từ bảo hiểm** (gắn với roster thật) **trước khi START/vận hành** chuyến. Đây mới là nơi thoả mãn Điều 37.1.đ.

Ghi nhận để đối chiếu tiếp ở phần Operation Plan (nơi đặt gate bảo hiểm thực tế).

**Nguồn:** L1 Điều 37.1.đ & Điều 39.3.e — https://hethongphapluat.com/luat-du-lich-2017/dieu-37

---

### 4.2.7 — Thanh toán, giá trị hợp đồng & hoá đơn

**Căn cứ — Luật Du lịch 2017 (L1), Điều 39.3.b** (giá trị hợp đồng & phương thức thanh toán) + **Luật Giá 2023 (L8)** + **Nghị định 123/2020/NĐ-CP (L15)** (hoá đơn điện tử).

**=> Hệ thống:** lưu `Transaction`/`TransactionType` và `variables` (đơn giá) trong hợp đồng; giá trị hợp đồng suy từ đề xuất đã chấp nhận.

**Nhận xét: ✅ một phần / ❓ CẦN LÀM RÕ.** Giá trị & phương thức thanh toán được ghi nhận (đáp ứng 39.3.b). **Chưa rõ** hệ thống có phát hành **hoá đơn điện tử** theo NĐ 123/2020 hay để cho quy trình kế toán ngoài hệ thống — cần xác định phạm vi. Nếu ngoài phạm vi phần mềm thì ghi ⛔ (nghĩa vụ đơn vị vận hành), nhưng nên hỗ trợ xuất dữ liệu cho hoá đơn.

**Nguồn:** L1 Điều 39.3.b; L8; L15 — https://thuvienphapluat.vn (tra "123/2020/NĐ-CP")

---

### 4.2.8 — Ai giao kết hợp đồng thay cho trẻ em? (tư cách đại diện)

**Căn cứ — Luật Du lịch 2017 (L1), Điều 39 khoản 1** (hợp đồng lữ hành giao kết giữa doanh nghiệp với khách du lịch **hoặc người đại diện của khách du lịch**) + **Bộ luật Dân sự 2015 (L14)** (đại diện) + **Luật Trẻ em 2016 (L4)**.

**=> Hệ thống:** hợp đồng ký giữa doanh nghiệp và **nhà trường** (`school_representative_profile_id`) — nhà trường là bên tổ chức/đại diện cho đoàn học sinh. Không ký với từng phụ huynh.

**Nhận xét: ✅ ĐỦ ở tầng hợp đồng lữ hành / ❓ tách bạch với đồng ý của phụ huynh.** Việc nhà trường đại diện giao kết hợp đồng **dịch vụ** là hợp lệ theo Điều 39.1. **Tuy nhiên** đây KHÁC với **sự đồng ý của cha mẹ** cho việc (a) trẻ tham gia chuyến, (b) xử lý dữ liệu cá nhân/sinh trắc/hình ảnh của trẻ — thuộc Roster/Face/Livestream và **NĐ 13/2023 + Luật Trẻ em**. Sẽ đối chiếu ở các phần sau; cần bảo đảm hệ thống **không nhầm** "nhà trường ký hợp đồng" là đã có "đồng ý của phụ huynh về dữ liệu trẻ".

**Nguồn:** L1 Điều 39.1; L14; L4 — https://thuvienphapluat.vn/van-ban/Giao-duc/Luat-tre-em-2016-303313.aspx

---

### 4.2.9 — Kiểm soát truy cập & tách quyền (soạn ≠ duyệt)

**Căn cứ — nguyên tắc trách nhiệm giải trình (NĐ 13/2023 — L6, Điều 3)** và kiểm soát nội bộ.

**=> Hệ thống:** đổi trạng thái booking tập trung tại một state machine gác theo vai trò; soạn/chốt hợp đồng (`CONTRACT_MANAGE`) **tách khỏi** duyệt/từ chối (`CONTRACT_APPROVE`), và trạng thái do vận hành đặt (`ONGOING/COMPLETED`) gán actor `SYSTEM` (không cho sửa tay).

**Nhận xét: ✅ ĐỦ — tách quyền tốt (segregation of duties).** Người soạn không tự duyệt hợp đồng của mình; mọi thay đổi trạng thái có audit log (chủ thể, from/to, lý do). Hỗ trợ giải trình & chống gian lận.

**Nguồn:** L6 Điều 3

## 4.3. Tổng kết & khuyến nghị — Booking / Hợp đồng

| Hạng mục | Trạng thái | Khuyến nghị |
|---|---|---|
| Bước đề xuất & đồng thuận trước giao kết | ✅ ĐỦ | Giữ nguyên versioning đề xuất |
| Hợp đồng lập thành văn bản (scan ký+dấu) | ✅ ĐỦ | Nếu chuyển e-sign phải theo Luật GDĐT 2023 |
| Đủ 5 nhóm nội dung bắt buộc a–e (Đ.39.3, tầng HỢP ĐỒNG) | ⚠️ THIẾU/❓ | Rà soát template seed; checklist a–e ở bước duyệt |
| Proposal (báo giá) tách khỏi điều khoản pháp lý | ✅ ĐỦ | Đúng thiết kế — proposal chỉ tóm tắt cọc/huỷ, toàn văn ở hợp đồng |
| Duyệt nội dung trước khi ký | ✅ ĐỦ | Thẩm định pháp lý template chuẩn (do auto-approve) |
| Snapshot điều khoản bất biến / bằng chứng | ✅ ĐỦ | Giữ nguyên — điểm mạnh |
| Bảo hiểm khách trẻ em (Đ.37.1.đ, Đ.39.3.e) | ⚠️ THIẾU | **2 tầng:** clause (e) ở hợp đồng + hard-gate upload chứng từ ở Operation Plan (KHÔNG ép chứng từ lúc ký) |
| Hoá đơn điện tử (NĐ 123/2020) | ❓ CẦN LÀM RÕ | Xác định phạm vi; hỗ trợ xuất dữ liệu hoá đơn |
| Đại diện giao kết & đồng ý phụ huynh | ✅ / ❓ | Không nhầm hợp đồng trường = đồng ý dữ liệu trẻ |
| Tách quyền soạn/duyệt + audit | ✅ ĐỦ | Giữ nguyên |

---

# PHẦN 5 — CHUẨN BỊ CHUYẾN ĐI (Operation Plan / Giai đoạn Prep)

> **Bối cảnh:** sau khi booking `CONFIRMED`, hệ thống tạo **Operation Plan** — toàn bộ khâu chuẩn bị trước khi chạy tour. Vòng đời: `PENDING_PLANNING → PLANNING → IN_REVIEW → APPROVED → READY → IN_PROGRESS → COMPLETED/CANCELLED` (nơi DUY NHẤT đổi trạng thái là `OperationPlanStateMachine`).

## 5.0. Cách chia phần Prep (bản đồ tiểu mục)

Giai đoạn prep lớn và gồm nhiều thành phần với **mối quan tâm pháp lý khác nhau**, nên được chia thành 8 tiểu phần độc lập — mỗi tiểu phần đối chiếu một nhóm nghĩa vụ riêng:

| Tiểu phần | Nội dung | Nhóm nghĩa vụ pháp lý chính | Trạng thái |
|---|---|---|---|
| **5A** | **Danh sách người tham gia & dữ liệu trẻ em (Roster)** | Bảo vệ DLCN trẻ em, dữ liệu y tế nhạy cảm, đồng ý cha mẹ, mã hoá/lưu trữ/xoá | ✅ |
| 5B | Bảo hiểm chuyến đi (Insurance gate) | Bắt buộc mua bảo hiểm khách (thực tế, roster đã chốt) | ✅ |
| 5C | Phân xe, nhóm & tỷ lệ giám sát an toàn | An toàn trẻ, tỷ lệ người lớn/trẻ, xe chở học sinh | ✅ |
| 5D | Bố trí nguồn lực (HDV, tài xế, phương tiện, tracker) | Điều kiện hành nghề HDV, điều kiện phương tiện/tài xế | ✅ |
| 5E | Checklist chuẩn bị & cổng phê duyệt sẵn sàng (prep tasks, review→READY) | Kiểm soát an toàn trước khởi hành, trách nhiệm giải trình | ✅ |
| **5F** | **Hoàn thiện lịch trình vận hành** (checkpoint, chỉnh giờ, điểm danh/livestream preset) | Đúng chương trình đã bán, an toàn điều chỉnh, điểm danh không bỏ sót, trách nhiệm giáo dục của trường | ✅ **bổ sung sau rà soát** |
| **5G** | **Chuẩn bị nội dung & hậu cần** (bữa ăn, quà tặng/vật phẩm quảng bá, vé) | **An toàn thực phẩm**, xử lý dị ứng, an toàn vật phẩm cho trẻ | ✅ **bổ sung sau rà soát** |
| 5H | Chính sách theo dõi hành trình & thiết bị định vị (tracking policy) | Quyền riêng tư khi định vị trẻ (nối phần Tracking) | ⏳ Còn lại |

> **Ghi chú rà soát (2026-07-31):** bản đầu chỉ liệt kê 6 tiểu phần và gộp phần "nội dung/hậu cần" vào checklist §5E. Sau góp ý, tách rõ **5F (lịch trình vận hành)** và **5G (bữa ăn/quà/vé — an toàn thực phẩm & dị ứng)** vì hai nhóm này có **nghĩa vụ pháp lý riêng** (đặc biệt an toàn thực phẩm cho trẻ), không nên ẩn trong cơ chế checklist chung. §5E vẫn giữ vai trò *cơ chế* (checklist + cổng duyệt); 5F/5G là *nội dung* được chuẩn bị.

*Lý do chọn 5A trước:* đây là nơi hệ thống nắm giữ **dữ liệu cá nhân của trẻ em** (kể cả dữ liệu **y tế nhạy cảm**) ở khối lượng lớn nhất — rủi ro pháp lý cao nhất, và cũng là nền dữ liệu cho mọi tiểu phần sau (phân xe, điểm danh khuôn mặt, bảo hiểm đích danh).

---

## 5A — Danh sách người tham gia & Dữ liệu trẻ em (Roster)

### 5A.1. Chức năng & thiết kế bảo mật hiện có (nguồn: code)

**Nhập & phạm vi:** trường tải file danh sách (`POST /bookings/{bookingId}/rosters/import`), phân theo lớp/xe, có chế độ re-import (mode/scope), gắn `operation_plan_id`. Có `FileUploadSecurityValidator`, `RosterAuthorizationService` (giới hạn theo trường/plan), `RosterAuditService` (nhật ký thao tác).

**Dữ liệu lưu (`booking_roster_students`) — mức bảo vệ theo từng trường:**

| Trường | Cách lưu | Ghi chú |
|---|---|---|
| Họ tên học sinh | **Mã hoá AES-GCM** (`full_name_encrypted`) + **mask** hiển thị (`H***n`) | Không lưu plaintext |
| Ngày sinh | **Mã hoá AES-GCM** | |
| Giới tính, lớp | Plaintext (ít nhạy cảm) | |
| Tên phụ huynh | **Mã hoá AES-GCM** | |
| SĐT phụ huynh | **Mã hoá AES-GCM** + **mask** (`****1234`) + **hash** tra cứu | Không lưu plaintext để tra cứu |
| Số định danh (CMND/CCCD) | **Chỉ lưu HASH** (`identity_number_hash`) | Không lưu plaintext |
| Mã học sinh | Chỉ lưu hash | |
| Ghi chú | **Mã hoá AES-GCM** | |
| **Hồ sơ y tế** (`roster_student_medical`) | **Mã hoá AES-GCM** toàn bộ: dị ứng thức ăn, dị ứng khác, bệnh mạn tính, thuốc đang dùng, hạn chế ăn uống, ghi chú khẩn cấp; kèm `severity` NONE/LOW/MEDIUM/CRITICAL | Dữ liệu **nhạy cảm** |
| Mẫu khuôn mặt | `face_samples` JSONB | Sinh trắc — đối chiếu ở phần Face |

**Vòng đời dữ liệu:** mỗi dòng có `retention_expires_at` **bắt buộc** (cửa sổ lưu trữ theo booking) + `RosterRetentionService`; hỗ trợ **ẩn danh hoá** (`anonymize()` → xoá sạch PII, đặt `ANONYMIZED`) và **đánh dấu xoá** (`markDeleted()`). Khoá mã hoá lấy từ biến môi trường (`VENTOURKIDS_ROSTER_ENCRYPTION_KEY`), AES-128/192/256-GCM.

### 5A.2. Đối chiếu điều luật

#### 5A.2.1 — Thông tin roster là "bí mật đời sống riêng tư của trẻ em"

**Căn cứ — Luật Trẻ em 2016 (L4), Điều 21** (trẻ em có quyền **bất khả xâm phạm về đời sống riêng tư, bí mật cá nhân**) + **Nghị định 56/2017 (L5), Điều 33** — thông tin bí mật đời tư trẻ em gồm: **tên, tuổi; đặc điểm nhận dạng; tình trạng sức khỏe và đời tư trong bệnh án; thông tin thành viên gia đình/người chăm sóc; số điện thoại; nơi ở…**

**=> Đối chiếu:** các trường roster (họ tên, ngày sinh, y tế, tên/SĐT phụ huynh, lớp) **khớp gần trọn** danh mục Điều 33 — tức đây đúng là dữ liệu được luật bảo vệ ở mức cao nhất.

**Nhận xét: ✅ ĐỦ về biện pháp kỹ thuật.** Hệ thống nhận diện đúng tính nhạy cảm và áp **mã hoá AES-GCM + masking + hashing** cho đúng các trường Điều 33 liệt kê. Đây là mức bảo vệ vượt mặt bằng chung.

**Nguồn:** L4 Điều 21 — https://thuvienphapluat.vn/van-ban/Giao-duc/Luat-tre-em-2016-303313.aspx · L5 Điều 33 — https://thuvienphapluat.vn/van-ban/Giao-duc/Nghi-dinh-56-2017-ND-CP-huong-dan-Luat-tre-em-357981.aspx

---

#### 5A.2.2 — Dữ liệu y tế là DỮ LIỆU CÁ NHÂN NHẠY CẢM

**Căn cứ — Nghị định 13/2023 (L6), Điều 2 khoản 3:** dữ liệu cá nhân nhạy cảm bao gồm *"tình trạng sức khỏe và đời tư được ghi trong hồ sơ bệnh án"* — xử lý dữ liệu nhạy cảm phải áp dụng **biện pháp bảo vệ nâng cao** và **thông báo cho chủ thể dữ liệu** về việc dữ liệu được xử lý là nhạy cảm (Điều 13 & Điều 28).

**=> Hệ thống:** hồ sơ y tế (dị ứng, bệnh mạn tính, thuốc, ghi chú khẩn cấp) được **mã hoá toàn bộ** + phân mức `severity`.

**Nhận xét: ✅ biện pháp bảo vệ ĐỦ / ⚠️ thiếu lớp "thông báo & cơ sở pháp lý".** Mã hoá là điểm mạnh. Tuy nhiên cần bổ sung ở tầng quy trình: (1) **thông báo** rằng đang xử lý dữ liệu nhạy cảm về sức khỏe; (2) xác định **cơ sở pháp lý** — thu thập y tế nhằm **bảo vệ tính mạng/sức khỏe của trẻ trong chuyến đi** có thể viện dẫn **Điều 17 khoản (đ)** (xử lý không cần đồng ý khi để bảo vệ tính mạng, sức khỏe trong tình huống khẩn cấp) — nhưng nên vẫn có thông báo & thu thập tối thiểu.

**Nguồn:** L6 Điều 2, 13, 17, 28 — https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Nghi-dinh-13-2023-ND-CP-bao-ve-du-lieu-ca-nhan-465185.aspx

---

#### 5A.2.3 — Xử lý dữ liệu trẻ em phải có SỰ ĐỒNG Ý của cha mẹ (điểm mấu chốt)

**Căn cứ — Nghị định 13/2023 (L6), Điều 20:** xử lý dữ liệu cá nhân của trẻ em luôn theo nguyên tắc **vì lợi ích tốt nhất của trẻ**; **phải có sự đồng ý của cha mẹ/người giám hộ** (và của trẻ **từ đủ 7 tuổi** trở lên), trừ trường hợp Điều 17. **Kết hợp NĐ 56/2017 (L5), Điều 36** (đưa thông tin đời tư trẻ lên môi trường mạng phải có đồng ý của cha mẹ + trẻ ≥7 tuổi).

**=> Hệ thống:** roster được **nhập từ file do nhà trường cung cấp**; trong code **chưa thấy trường/cơ chế ghi nhận sự đồng ý (consent) của cha mẹ** cho việc xử lý dữ liệu trẻ trên hệ thống.

**Nhận xét: ⚠️ THIẾU (ưu tiên CAO — đây là khoảng trống pháp lý lớn nhất của module dù kỹ thuật rất tốt).** Bảo vệ kỹ thuật (mã hoá) **không thay thế** được **cơ sở pháp lý để xử lý**. Cần làm rõ mô hình:
> - **Ai là Bên Kiểm soát dữ liệu?** Nhiều khả năng **nhà trường** là bên kiểm soát (đã có quan hệ & đồng ý với phụ huynh), còn VenTourKid là **Bên xử lý/Bên kiểm soát-xử lý**. Nếu vậy cần **thoả thuận xử lý dữ liệu (DPA)** giữa VenTourKid và trường, trong đó trường cam kết đã có đồng ý hợp lệ của phụ huynh.
> - Hoặc hệ thống cần **ghi nhận bằng chứng đồng ý** (consent record) trước khi xử lý.
>
> **Đề nghị:** (1) bổ sung điều khoản DPA + cam kết "trường đã thu thập đồng ý phụ huynh" trong hợp đồng (nối §4); (2) cân nhắc trường `consent_reference`/mốc đồng ý ở cấp roster batch để có bằng chứng.

**Nguồn:** L6 Điều 20 — https://thuvienphapluat.vn/phap-luat/quy-dinh-moi-nhat-ve-xu-ly-du-lieu-ca-nhan-cua-tre-em-tu-ngay-172023-duoc-thuc-hien-nhu-the-nao-91845.html · L5 Điều 36 — https://thuvienphapluat.vn/van-ban/Giao-duc/Nghi-dinh-56-2017-ND-CP-huong-dan-Luat-tre-em-357981.aspx

---

#### 5A.2.4 — Biện pháp bảo vệ, mã hoá & an toàn thông tin

**Căn cứ — Nghị định 13/2023 (L6), Điều 26–28** (biện pháp bảo vệ DLCN, bảo vệ DLCN nhạy cảm) + **Luật An toàn thông tin mạng 2015 (L11), Điều 17** (tổ chức xử lý thông tin cá nhân phải áp dụng biện pháp quản lý, kỹ thuật để bảo vệ).

**=> Hệ thống:** AES-GCM at rest (khoá từ môi trường), masking hiển thị, hashing cho định danh (số CMND/CCCD **không** lưu plaintext), phân quyền truy cập theo phạm vi trường/plan, kiểm tra an toàn file upload, nhật ký audit.

**Nhận xét: ✅ ĐỦ / 🔵 mạnh hơn mặt bằng.** Bộ biện pháp kỹ thuật đầy đủ và đúng hướng NĐ 13/2023 + Luật ATTT mạng. *Khuyến nghị vận hành:* quản lý vòng đời **khoá mã hoá** (rotation, lưu trữ an toàn — KMS/secret manager), vì toàn bộ an toàn phụ thuộc khoá trong biến môi trường.

**Nguồn:** L6 Điều 26–28; L11 Điều 17 — https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Nghi-dinh-13-2023-ND-CP-bao-ve-du-lieu-ca-nhan-465185.aspx

---

#### 5A.2.5 — Tối thiểu hoá dữ liệu & lưu trữ có thời hạn / quyền xoá

**Căn cứ — Nghị định 13/2023 (L6), Điều 3** (nguyên tắc: chỉ xử lý đúng mục đích, **lưu trữ trong thời hạn phù hợp**) + **Điều 16** (quyền của chủ thể dữ liệu: yêu cầu **xoá** dữ liệu).

**=> Hệ thống:** `retention_expires_at` bắt buộc + `RosterRetentionService` (tự động hết hạn) + `anonymize()`/`markDeleted()` (ẩn danh/xoá).

**Nhận xét: ✅ ĐỦ — hiếm gặp và rất tốt.** Việc thiết kế sẵn **cửa sổ lưu trữ + ẩn danh hoá** đáp ứng nguyên tắc lưu trữ có thời hạn và quyền xoá. *Lưu ý:* cần bảo đảm retention window được cấu hình đúng theo mục đích (kết thúc tour + thời hạn giải quyết khiếu nại/nghĩa vụ kế toán), và có quy trình đáp ứng **yêu cầu xoá sớm** từ phụ huynh.

**Nguồn:** L6 Điều 3, 16

---

#### 5A.2.6 — Người đi kèm (giáo viên/phụ huynh tình nguyện) & liên kết phụ huynh

**Căn cứ — Nghị định 13/2023 (L6)** (người đi kèm là **người trưởng thành** → DLCN thông thường, vẫn cần cơ sở xử lý) + **Luật Trẻ em (L4)** (bảo đảm tỷ lệ giám sát — nối 5C).

**=> Hệ thống:** `booking_roster_accompanying` (người đi kèm, vai trò, trạng thái) và `parent_child_link` (liên kết phụ huynh–học sinh).

**Nhận xét: ✅ / ❓ CẦN LÀM RÕ.** Mô hình người đi kèm & liên kết phụ huynh hợp lý (phục vụ giám sát, liên hệ khẩn cấp). Cần: cơ sở xử lý DLCN người đi kèm (thường theo hợp đồng/đồng ý), và bảo đảm `parent_child_link` chỉ dùng đúng mục đích (liên hệ khẩn cấp/hiển thị cho đúng phụ huynh) — chống lộ chéo dữ liệu giữa các phụ huynh.

**Nguồn:** L6; L4

### 5A.3. Tổng kết & khuyến nghị — Roster (5A)

| Hạng mục | Trạng thái | Khuyến nghị |
|---|---|---|
| Mã hoá PII + y tế (AES-GCM), masking, hashing định danh | ✅ 🔵 mạnh | Giữ nguyên; quản lý vòng đời khoá (KMS/rotation) |
| Lưu trữ có thời hạn + ẩn danh/xoá | ✅ ĐỦ | Chuẩn hoá retention window theo mục đích; quy trình xoá sớm theo yêu cầu |
| An toàn file upload, phân quyền, audit | ✅ ĐỦ | Giữ nguyên |
| **Cơ sở pháp lý & đồng ý cha mẹ (Đ.20 NĐ13, Đ.36 NĐ56)** | ⚠️ **THIẾU (cao)** | DPA với trường + cam kết đồng ý phụ huynh (nối §4); cân nhắc consent record |
| Thông báo xử lý dữ liệu nhạy cảm (y tế) | ⚠️ THIẾU | Bổ sung thông báo + xác định cơ sở (Đ.17.đ bảo vệ tính mạng) |
| DLCN người đi kèm & liên kết phụ huynh | ✅ / ❓ | Xác định cơ sở xử lý; chống lộ chéo dữ liệu phụ huynh |

---

## 5B — Bảo hiểm chuyến đi (Insurance hard-gate)

> Nối tiếp **§4.2.6** (mô hình 2 tầng): hợp đồng chỉ giữ *điều khoản* bảo hiểm; **chứng từ bảo hiểm thực tế** (đích danh theo roster đã chốt) thuộc về đây — Operation Plan.

### 5B.1. Chức năng hiện có (nguồn: code)

**Luồng bảo hiểm (G16):** upload file scan/PDF (`POST /operation-plans/{planId}/insurances`) → trạng thái **PENDING** → **Tour Manager xác minh** (`PATCH /{docId}/verify`) → **VERIFIED**. Lưu dưới dạng JSONB `operation_plans.insurance_documents` (trỏ `documentId` tới DocumentMetadata, không lưu URL cứng). Upload: quyền `OPERATIONPLAN_MANAGE`/`OPERATIONPLAN_APPROVE`; xác minh: `OPERATIONPLAN_APPROVE` (TM). Lưu vết `uploadedBy/At`, `verifiedBy/At`.

**Cổng sẵn sàng (READY):** `OperationPlanReadyValidator` chạy 9 gate; **G16-insurance** yêu cầu *≥1 file bảo hiểm có trạng thái VERIFIED*. `ready = tất cả gate pass`.

> **⚠️ Điểm mấu chốt từ code:** gate G16 **mặc định TẮT** — `OperationReadyGateProperties.insuranceEnabled = false`. Khi tắt, `checkInsurance()` **trả về pass=true (bỏ qua)**. Nghĩa là **ở cấu hình mặc định, một plan có thể đạt READY và vận hành mà KHÔNG có bảo hiểm nào**.

### 5B.2. Đối chiếu điều luật

#### 5B.2.1 — Đặt bảo hiểm ĐÚNG TẦNG & đúng thời điểm

**Căn cứ — Luật Du lịch 2017 (L1), Điều 37 khoản 1 điểm đ:** phải *"mua bảo hiểm cho khách du lịch **trong thời gian thực hiện chương trình du lịch**"*.

**=> Hệ thống:** bảo hiểm được xử lý ở Operation Plan — sau khi roster đã chốt, đúng thời điểm chuẩn bị vận hành.

**Nhận xét: ✅ ĐỦ về thiết kế tầng.** Đặt chứng từ bảo hiểm ở đây (thay vì ép lúc ký hợp đồng khi chưa có danh sách người) là **đúng** — khớp phân tích 2 tầng §4.2.6. Cơ chế **upload → TM xác minh (VERIFIED)** là kiểm soát 2 bước tốt (không chỉ tin file tải lên).

**Nguồn:** L1 Điều 37.1.đ — https://hethongphapluat.com/luat-du-lich-2017/dieu-37

---

#### 5B.2.2 — Hard-gate hiện đang TẮT (rủi ro tuân thủ trực tiếp)

**Căn cứ — Luật Du lịch 2017 (L1), Điều 37.1.đ** (nghĩa vụ **bắt buộc**, đối tượng là **trẻ em**).

**=> Hệ thống:** gate G16 tồn tại nhưng `insuranceEnabled=false` mặc định → không chặn.

**Nhận xét: ⚠️ THIẾU (ưu tiên CAO — rủi ro pháp lý trực tiếp).** Bảo hiểm cho khách là **nghĩa vụ luật định**, không phải tuỳ chọn. Việc để gate tắt mặc định nghĩa là hệ thống **cho phép vận hành chuyến trẻ em không bảo hiểm** — vi phạm Điều 37.1.đ. **Khuyến nghị bắt buộc:** BẬT `insuranceEnabled=true` ở môi trường thật; coi G16 là gate **cứng** chặn `APPROVED→READY` (và do đó chặn START). Đây chính là hard-gate mà §4.2.6 đã chỉ định.

**Nguồn:** L1 Điều 37.1.đ

---

#### 5B.2.3 — Chỉ kiểm "có file VERIFIED", chưa kiểm NỘI DUNG phủ

**Căn cứ — Luật Du lịch 2017 (L1), Điều 37.1.đ & Điều 39.3.e** (bảo hiểm phải phủ **khách du lịch** — tức toàn bộ người tham gia — **trong thời gian** thực hiện chương trình).

**=> Hệ thống:** G16 chỉ kiểm *tồn tại ≥1 file VERIFIED*; việc file có phủ **đủ số người** (≥ sĩ số roster + người đi kèm) và **đúng thời hạn** (bao trùm ngày tour) phụ thuộc **TM xác minh thủ công**, không có kiểm máy.

**Nhận xét: ⚠️ THIẾU/❓ CẦN LÀM RÕ.** "Có file" ≠ "phủ đủ & còn hiệu lực". Nên bổ sung ở bước verify các trường có cấu trúc để đối chiếu: **số người được bảo hiểm** (so với roster đã chốt), **ngày hiệu lực/hết hạn** (bao ngày `planned_date`), **đơn vị bảo hiểm/số hợp đồng**. Đặc biệt cần bảo đảm phủ **cả người đi kèm** (giáo viên/phụ huynh tình nguyện — cũng là người tham gia chuyến).

**Nguồn:** L1 Điều 37.1.đ, Điều 39.3.e

---

#### 5B.2.4 — Tách quyền & lưu vết xác minh

**Căn cứ — trách nhiệm giải trình (NĐ 13/2023 — L6, Điều 3).**

**=> Hệ thống:** người upload (`OPERATIONPLAN_MANAGE`) tách khỏi người xác minh (`OPERATIONPLAN_APPROVE` — TM); lưu `verifiedBy/verifiedAt`.

**Nhận xét: ✅ ĐỦ.** Tách quyền upload/verify + lưu vết là kiểm soát nội bộ tốt, hỗ trợ giải trình khi có sự cố bảo hiểm.

**Nguồn:** L6 Điều 3

### 5B.3. Tổng kết & khuyến nghị — Bảo hiểm (5B)

| Hạng mục | Trạng thái | Khuyến nghị |
|---|---|---|
| Đặt bảo hiểm ở Operation Plan (đúng tầng/thời điểm) | ✅ ĐỦ | Giữ nguyên |
| Kiểm soát 2 bước upload → TM verify (VERIFIED) | ✅ ĐỦ | Giữ nguyên |
| **Hard-gate bắt buộc bảo hiểm mới cho READY/START** | ⚠️ **THIẾU (cao)** | **BẬT `insuranceEnabled=true`** ở môi trường thật — coi là gate cứng |
| Kiểm nội dung phủ (đủ người, đúng hạn) | ⚠️ THIẾU/❓ | Thêm trường verify: số người bảo hiểm, ngày hiệu lực, đơn vị BH; phủ cả người đi kèm |
| Tách quyền & lưu vết verify | ✅ ĐỦ | Giữ nguyên |

---

## 5C — Phân xe, nhóm & tỷ lệ giám sát an toàn

### 5C.1. Chức năng hiện có (nguồn: code)

**Đơn vị xe** (`operation_vehicles`): seed từ `booking_version_vehicles` (một dòng/xe), operator điền dần khi PLANNING. Lưu: `vehicle_type` (text), `vehicle_id` (FK registry R2 khi chọn xe thật, null lúc seed), `seat_capacity`, `plate_number`, `driver_name`, `driver_phone`, `tour_guide_profile_id` (HDV), `tracker_device_code`, `external_label` (nhãn "Xe số 01" từ roster).

**Xếp người lên xe** (`operation_vehicle_rosters`): mỗi học sinh ACTIVE gắn vào đúng một xe; người đi kèm cũng xếp vào xe.

**Các gate an toàn liên quan trong `OperationPlanReadyValidator`:**
- **G11-group (F2):** mọi học sinh ACTIVE phải được xếp vào một xe (không sót em nào).
- **G11-vehicle (BR-32):** `seat_capacity ≥ (số học sinh + người đi kèm)` trên mỗi xe.
- **G11-guide (BR-33):** mỗi xe **có chở học sinh** phải có **1 HDV** và HDV đó còn `ACTIVE` trong registry.

### 5C.2. Đối chiếu điều luật

#### 5C.2.1 — Không quá tải & không bỏ sót học sinh

**Căn cứ — Luật Trẻ em 2016 (L4), Điều 5** (bảo đảm an toàn cho trẻ) + **Luật TTATGTĐB 2024 (L16)** (không chở quá số người quy định).

**=> Hệ thống:** G11-vehicle chặn quá sức chứa; G11-group bảo đảm mọi em đều có chỗ trên một xe cụ thể.

**Nhận xét: ✅ ĐỦ.** Hai gate này khớp yêu cầu cơ bản: đúng số chỗ, mọi trẻ đều được phân xe (nền cho điểm danh & quản lý theo xe). Việc tính cả **người đi kèm** vào sức chứa là chính xác.

**Nguồn:** L4 Điều 5; L16 — https://xaydungchinhsach.chinhphu.vn/nhung-diem-moi-cua-luat-trat-tu-an-toan-giao-thong-duong-bo-2024-119240816153152427.htm

---

#### 5C.2.2 — Người quản lý/giám sát trên mỗi xe chở học sinh

**Căn cứ — Luật TTATGTĐB 2024 (L16), Điều 46:** khi chở trẻ mầm non/học sinh tiểu học, mỗi xe phải bố trí **tối thiểu một người quản lý** để hướng dẫn, giám sát, duy trì trật tự, bảo đảm an toàn **suốt hành trình**; người quản lý và lái xe phải **kiểm tra trẻ khi xuống xe**, không để sót trẻ trên xe.

**=> Hệ thống:** G11-guide bảo đảm mỗi xe chở học sinh có **1 HDV ACTIVE**.

**Nhận xét: ✅ một phần / ❓ CẦN LÀM RÕ.** Nếu HDV đóng vai "người quản lý" theo Điều 46 thì gate này đáp ứng yêu cầu "≥1 người quản lý/xe". **Tuy nhiên** cần làm rõ: (1) HDV có được coi là "người quản lý" hay cần **người quản lý riêng** (nhiều trường cử giáo viên); (2) hệ thống **chưa mô hình hoá quy trình "kiểm tra trẻ khi xuống xe / chống bỏ quên"** — đây là nghĩa vụ minh thị của Điều 46 (điểm danh xuống xe theo từng xe). Có thể nối với module điểm danh khuôn mặt nhưng cần một **checkpoint xuống xe bắt buộc**.

**Nguồn:** L16 Điều 46 — https://vietnamnet.vn/luat-trat-tu-an-toan-giao-thong-2024-siet-quy-dinh-doi-voi-xe-cho-hoc-sinh-2314036.html

---

#### 5C.2.3 — Tỷ lệ giám sát người lớn/trẻ (THIẾU)

**Căn cứ — Luật Trẻ em 2016 (L4), Điều 5** + thực tiễn tổ chức hoạt động trải nghiệm (**L9** — Chương trình GDPT 2018) đòi hỏi số người phụ trách đủ để giám sát an toàn.

**=> Hệ thống:** chỉ ràng buộc **1 HDV/xe** (G11-guide) và sức chứa (G11-vehicle). **Không** có ràng buộc **tỷ lệ tối thiểu người lớn (HDV + giáo viên + phụ huynh đi kèm) trên số học sinh**.

**Nhận xét: ⚠️ THIẾU (ưu tiên cao — lặp lại GAP-04/07).** 1 HDV cho một xe 45 học sinh tiểu học là không đủ giám sát an toàn. Nên bổ sung gate **tỷ lệ giám sát** (ví dụ cấu hình theo cấp học: mầm non/tiểu học chặt hơn), tính trên **tổng người lớn đi kèm** đã xếp mỗi xe, không chỉ đếm HDV.

**Nguồn:** L4 Điều 5; L9

---

#### 5C.2.4 — Điều kiện an toàn kỹ thuật của phương tiện

**Căn cứ — Luật TTATGTĐB 2024 (L16), Điều 46** (xe chở trẻ mầm non/học sinh: **niên hạn ≤ 20 năm**, **dây an toàn/ghế phù hợp lứa tuổi**, **thiết bị cảnh báo chống bỏ quên trẻ**, màu sơn theo quy định) + **Luật Du lịch 2017 (L1), Điều 45** (phương tiện vận tải khách du lịch phải đạt **tiêu chuẩn kỹ thuật, bảo vệ môi trường**; điều kiện người điều khiển, trang thiết bị theo quy định).

**=> Hệ thống:** `operation_vehicles` chỉ lưu loại xe, biển số, sức chứa, tài xế. **Không** ghi nhận: niên hạn/năm sản xuất, đăng kiểm còn hạn, dây an toàn phù hợp, thiết bị chống bỏ quên trẻ, điều kiện kinh doanh vận tải khách du lịch của xe.

**Nhận xét: ⚠️ THIẾU / ❓ có thể ở registry R2.** Các điều kiện an toàn kỹ thuật đặc thù cho xe chở trẻ (L16 Điều 46) và xe vận tải khách du lịch (L1 Điều 45) chưa được hệ thống ràng buộc ở tầng operation plan. Registry phương tiện (R2) có thể giữ một phần — **cần kiểm ở phần Resource Management** và ràng buộc: chỉ cho gán xe đủ điều kiện (đăng kiểm còn hạn, niên hạn hợp lệ). *Lưu ý phạm vi:* Điều 46 áp dụng rõ nhất cho **xe kinh doanh đưa đón** trẻ; với xe tour chở học sinh nên áp dụng **tinh thần an toàn tương đương** (dây an toàn, chống bỏ quên, người quản lý).

**Nguồn:** L16 Điều 46; L1 Điều 45 — https://thuvienphapluat.vn/phap-luat/de-duoc-kinh-doanh-phuong-tien-van-tai-khach-du-lich-can-dap-ung-dieu-kien-gi-quyen-va-nghia-vu-cua-30238.html

### 5C.3. Tổng kết & khuyến nghị — Phân xe & giám sát (5C)

| Hạng mục | Trạng thái | Khuyến nghị |
|---|---|---|
| Không quá sức chứa (tính cả người đi kèm) | ✅ ĐỦ | Giữ nguyên |
| Mọi học sinh được phân xe | ✅ ĐỦ | Giữ nguyên |
| ≥1 người quản lý/HDV mỗi xe chở HS | ✅ / ❓ | Làm rõ HDV = "người quản lý" (Đ.46); thêm quy trình kiểm tra trẻ khi xuống xe |
| Tỷ lệ giám sát người lớn/trẻ | ⚠️ THIẾU | Gate tỷ lệ theo cấp học, tính trên tổng người lớn đi kèm |
| Điều kiện an toàn kỹ thuật xe (niên hạn, dây an toàn, chống bỏ quên) | ⚠️ THIẾU | Ràng buộc qua registry R2; chỉ gán xe đủ điều kiện |

---

## 5D — Bố trí nguồn lực (HDV, tài xế, phương tiện, tracker)

### 5D.1. Chức năng hiện có (nguồn: code)

**HDV** (`user_profiles` role TOUR_GUIDE, "registry R1"): `guide_code` (TG-0001, bất biến), `license_url` (ảnh scan thẻ HDV), `status` (ACTIVE…), `attrs` jsonb (ngày sinh, số ĐDCN, ngôn ngữ, ghi chú — tự do). Gán vào xe qua `operation_vehicles.tour_guide_profile_id`; gate **G11-guide** kiểm HDV còn `ACTIVE` (theo comment code: **không** kiểm trùng lịch — backlog).

**Xe** (`vehicles`, "registry R2"): `plate_number` (unique), `type_name`, `seat_capacity`, `provider` (nhà xe), `status`. **Không** có tài xế (comment ghi rõ: tài xế là dữ liệu theo chuyến).

**Tài xế:** chỉ có `driver_name` + `driver_phone` trên `operation_vehicles` (nhập tay theo chuyến).

**Tracker** (`trackers`, "registry R3"): gán qua `tracker_device_code` (lookup device_code, không FK id). *(Khía cạnh riêng tư dữ liệu định vị → §5F.)*

### 5D.2. Đối chiếu điều luật

#### 5D.2.1 — Điều kiện hành nghề của Hướng dẫn viên

**Căn cứ — Luật Du lịch 2017 (L1), Điều 58:** HDV du lịch nội địa/quốc tế được hành nghề khi có đủ: (a) **thẻ hướng dẫn viên du lịch**; (b) **hợp đồng lao động** với doanh nghiệp lữ hành/doanh nghiệp cung cấp dịch vụ HDV; (c) hợp đồng hướng dẫn. **Thẻ HDV có thời hạn 5 năm** (Điều 59–62).

**=> Hệ thống:** lưu `license_url` (ảnh thẻ) + `status`; gate chỉ kiểm `status==ACTIVE`.

**Nhận xét: ✅ một phần / ⚠️ THIẾU kiểm chứng thẻ.** Có nền quản lý HDV (mã, ảnh thẻ, trạng thái). **Nhưng** không có: **số thẻ**, **loại thẻ** (nội địa/quốc tế/tại điểm), **ngày hết hạn thẻ** (thẻ hết hạn sau 5 năm) — nên `status=ACTIVE` là **thủ công**, không tự động chặn HDV có thẻ đã hết hạn. Đề nghị: thêm `license_number`/`license_type`/`license_expiry` và **gate hết hạn thẻ** khi gán/khi READY.

**Nguồn:** L1 Điều 58 — https://thuvienphapluat.vn/phap-luat/chi-can-co-the-huong-dan-vien-du-lich-thi-se-duoc-hanh-nghe-huong-dan-du-lich-dung-khong-huong-dan--412034-201352.html

---

#### 5D.2.2 — Điều kiện của TÀI XẾ xe chở học sinh (khoảng trống lớn)

**Căn cứ — Luật TTATGTĐB 2024 (L16):** người lái xe chở khách phải có **giấy phép lái xe đúng hạng** — **hạng D2** (xe 16–29 chỗ) / **hạng D** (>29 chỗ); ràng buộc **độ tuổi** (D2 ≥24, D ≥27; tuổi tối đa lái xe >29 chỗ: **nam 57, nữ 55**) và điều kiện sức khỏe. **Kết hợp Điều 46** (tài xế xe chở trẻ có trách nhiệm kiểm tra, không bỏ sót trẻ).

**=> Hệ thống:** chỉ lưu `driver_name` + `driver_phone`. **Không** ghi nhận hạng GPLX, hạn GPLX, tuổi, sức khỏe của tài xế.

**Nhận xét: ⚠️ THIẾU (ưu tiên CAO — an toàn tính mạng trẻ em).** Đây là khoảng trống điều kiện nguồn lực lớn nhất: hệ thống không có bất kỳ ràng buộc nào về tư cách pháp lý của người trực tiếp lái xe chở trẻ. Dù tài xế có thể do nhà xe (transport provider) quản lý, hệ thống nên **ghi nhận & ràng buộc tối thiểu**: hạng GPLX phù hợp số chỗ, GPLX còn hạn. Cân nhắc lưu bản scan GPLX như bảo hiểm.

**Nguồn:** L16 (GPLX hạng D2/D, độ tuổi) — https://xaydungchinhsach.chinhphu.vn/quy-dinh-do-tuoi-duoc-cap-giay-phep-lai-xe-tung-hang-11924081217510611.htm

---

#### 5D.2.3 — Điều kiện phương tiện (nối 5C) & xung đột lịch nguồn lực

**Căn cứ — Luật Du lịch 2017 (L1), Điều 45** + **Luật TTATGTĐB 2024 (L16), Điều 46** (đã nêu ở §5C.2.4).

**=> Hệ thống:** registry xe (`vehicles`) chỉ có biển số, loại, sức chứa, nhà xe, trạng thái — **không** có đăng kiểm/niên hạn/bảo hiểm xe. Gate HDV **không kiểm trùng lịch** (một HDV có thể bị gán 2 chuyến cùng ngày).

**Nhận xét: ⚠️ THIẾU (đã ghi GAP-19 cho xe).** Bổ sung: (1) điều kiện kỹ thuật xe ở registry R2 (đăng kiểm còn hạn, niên hạn); (2) **kiểm xung đột lịch** cho HDV/xe/tài xế (một nguồn lực không phục vụ 2 chuyến chồng giờ) — vừa là an toàn vừa là chất lượng dịch vụ (L7 BVQLNTD).

**Nguồn:** L1 Điều 45; L16 Điều 46; L7

---

#### 5D.2.4 — Người tiếp xúc trực tiếp với trẻ (khuyến nghị bảo vệ trẻ)

**Căn cứ — Luật Trẻ em 2016 (L4), Điều 5–6** (bảo đảm môi trường an toàn, vì lợi ích tốt nhất của trẻ).

**=> Hệ thống:** HDV/tài xế tiếp xúc trực tiếp với học sinh nhưng không có trường ghi nhận điều kiện phù hợp làm việc với trẻ.

**Nhận xét: ❓ CẦN LÀM RÕ (khuyến nghị, không bắt buộc theo luật hiện hành).** Pháp luật VN chưa bắt buộc "lý lịch tư pháp" phổ quát cho người làm việc với trẻ trong du lịch, nhưng theo nguyên tắc **vì lợi ích tốt nhất của trẻ**, nên cân nhắc quy trình sàng lọc/cam kết cho HDV & tài xế phục vụ đoàn học sinh (thực hành tốt, tham chiếu ISO 21101).

**Nguồn:** L4 Điều 5–6; ISO 21101 (S1)

### 5D.3. Tổng kết & khuyến nghị — Nguồn lực (5D)

| Hạng mục | Trạng thái | Khuyến nghị |
|---|---|---|
| Registry HDV + trạng thái ACTIVE | ✅ một phần | Thêm số thẻ/loại thẻ/hạn thẻ + gate hết hạn (thẻ 5 năm) |
| **Điều kiện tài xế (GPLX hạng D2/D, hạn, tuổi)** | ⚠️ **THIẾU (cao)** | Ghi nhận & ràng buộc GPLX phù hợp số chỗ; cân nhắc scan GPLX |
| Điều kiện kỹ thuật phương tiện | ⚠️ THIẾU | Nối registry R2 (đăng kiểm/niên hạn) — xem GAP-19 |
| Xung đột lịch nguồn lực (HDV/xe/tài xế) | ⚠️ THIẾU | Thêm kiểm trùng lịch khi gán |
| Sàng lọc người tiếp xúc trẻ | ❓ khuyến nghị | Quy trình cam kết/sàng lọc HDV & tài xế đoàn HS |

---

## 5E — Checklist chuẩn bị & Cổng phê duyệt sẵn sàng

### 5E.1. Chức năng hiện có (nguồn: code)

**Luồng phê duyệt** (`OperationPlanStateMachineImpl`):
```
PENDING_PLANNING ─CLAIM(operator tự nhận)→ PLANNING ─SUBMIT→ IN_REVIEW
IN_REVIEW ─(TM) APPROVE→ APPROVED ─LOCK→ READY ─START→ IN_PROGRESS ─COMPLETE→ COMPLETED
IN_REVIEW ─RETURN→ PLANNING   (trả lại chỉnh sửa)
```
- **Tách vai (maker-checker):** operator lập kế hoạch (`OPERATIONPLAN_MANAGE`) ≠ người **duyệt** (`review`/`assign` cần `OPERATIONPLAN_APPROVE` — Tour Manager).
- **Cổng READY là gate CỨNG:** `lockToReady()` chạy `readyValidator.check(plan)`; nếu chưa đạt → ném lỗi `OPPLAN_READY_PRECONDITION_FAILED` kèm danh sách gate thiếu. **Không thể START nếu chưa READY.**
- **Audit:** mọi chuyển trạng thái ghi `AuditLog` (actor, from→to, reason).

**Checklist chuẩn bị** (`prep_tasks` JSONB): mỗi task có `title`, `category` (MEAL/TICKET/GIFT/STAFF/MEDIA/EXPERIENCE/OTHER), `status` (TODO/IN_PROGRESS/DONE/NOT_APPLICABLE), `source` (SEEDED từ dịch vụ đã bán / MANUAL), `important`, người phụ trách. Gate **G-PREP:** task `important=true` phải DONE mới READY; task thường chưa DONE chỉ **cảnh báo**.

### 5E.2. Đối chiếu điều luật

#### 5E.2.1 — Cổng sẵn sàng như cơ chế bảo đảm an toàn trước khởi hành

**Căn cứ — Luật Trẻ em 2016 (L4), Điều 5** (bảo đảm an toàn cho trẻ) + **Luật TTATGTĐB 2024 (L16), Điều 46** (*"cơ sở giáo dục phải xây dựng **quy trình bảo đảm an toàn**"*) + tiêu chuẩn **ISO 21101 (S1)** (hệ thống quản lý an toàn: kiểm soát vận hành + **xác minh trước khi thực hiện**).

**=> Hệ thống:** không cho một chuyến trẻ em khởi hành trừ khi **tất cả gate** (roster chốt, phân xe, sức chứa, HDV, toạ độ, task quan trọng…) đều pass — kiểm cứng tại bước LOCK.

**Nhận xét: ✅ ĐỦ / 🔵 điểm mạnh nổi bật.** Cổng READY cứng là hiện thực đúng tinh thần "quy trình bảo đảm an toàn trước khởi hành" (Đ.46) và mô hình kiểm soát-rồi-xác minh của ISO 21101. Đây là một trong những điểm tuân thủ mạnh nhất của hệ thống.

**Nguồn:** L4 Điều 5; L16 Điều 46; ISO 21101:2014 (S1) — https://www.iso.org/standard/54857.html

---

#### 5E.2.2 — Tách vai lập / duyệt & trách nhiệm giải trình

**Căn cứ — nguyên tắc trách nhiệm giải trình (NĐ 13/2023 — L6, Điều 3)** + kiểm soát nội bộ.

**=> Hệ thống:** operator lập (`OPERATIONPLAN_MANAGE`) tách khỏi TM duyệt (`OPERATIONPLAN_APPROVE`); mọi bước ghi AuditLog đầy đủ.

**Nhận xét: ✅ ĐỦ.** Maker-checker + audit toàn trình cho phép truy vết ai chịu trách nhiệm phê duyệt một chuyến — quan trọng khi có sự cố liên quan trẻ em.

**Nguồn:** L6 Điều 3

---

#### 5E.2.3 — Độ mạnh của cổng phụ thuộc gate được BẬT

**Căn cứ — Luật Du lịch (L1), Điều 37.1.đ** (bảo hiểm) + **Luật Trẻ em (L4), Điều 5**.

**=> Hệ thống:** một số gate có cờ bật/tắt — đáng chú ý **G16-insurance mặc định TẮT** (§5B/GAP-15), G17/G-COORD cũng theo cờ.

**Nhận xét: ⚠️ THIẾU (liên đới GAP-15).** Cổng READY chỉ "cứng" tương ứng với **tập gate đang bật**. Nếu gate luật định (bảo hiểm) bị tắt, một chuyến vẫn có thể READY dù thiếu điều kiện bắt buộc → cổng tạo cảm giác an toàn giả. **Khuyến nghị:** khoá cứng (không cho tắt ở môi trường thật) các gate mang tính **nghĩa vụ luật định** — trước hết là bảo hiểm.

**Nguồn:** L1 Điều 37.1.đ; L4 Điều 5

---

#### 5E.2.4 — Thiếu bộ checklist an toàn tối thiểu & phương án ứng phó khẩn cấp

**Căn cứ — Luật TTATGTĐB 2024 (L16), Điều 46** (quy trình bảo đảm an toàn) + **Luật Trẻ em (L4), Điều 47–48** (phòng ngừa, xử lý khi trẻ gặp nguy cơ) + **ISO 21101 (S1)** (kế hoạch ứng phó khẩn cấp).

**=> Hệ thống:** checklist là **danh sách tự do** (title/description), cờ `important` do người lập đặt; **không** có bộ task an toàn **bắt buộc chuẩn hoá** (xác nhận bảo hiểm, phương án y tế/khẩn cấp, phương án khi tách đoàn/lạc trẻ, danh sách liên hệ khẩn cấp), và **không** có gate riêng cho **kế hoạch ứng phó cho học sinh có bệnh lý nặng** (dù roster có `severity=CRITICAL`).

**Nhận xét: ⚠️ THIẾU (ưu tiên cao).** Checklist linh hoạt là tốt, nhưng với đối tượng trẻ em cần **bộ mục an toàn tối thiểu bắt buộc** (system-seeded, không xoá được) và **gán mặc định `important=true`**, gồm: xác nhận bảo hiểm (nối 5B), phương án y tế/sơ cứu, phương án khẩn cấp/lạc trẻ, kế hoạch riêng cho HS `CRITICAL`. Tham chiếu ISO 21101 (emergency response plan).

**Nguồn:** L16 Điều 46; L4 Điều 47–48; ISO 21101 (S1)

### 5E.3. Tổng kết & khuyến nghị — Checklist & cổng sẵn sàng (5E)

| Hạng mục | Trạng thái | Khuyến nghị |
|---|---|---|
| Cổng READY cứng (chặn START nếu thiếu gate) | ✅ 🔵 mạnh | Giữ nguyên |
| Tách vai lập/duyệt (maker-checker) + audit | ✅ ĐỦ | Giữ nguyên |
| Độ mạnh cổng phụ thuộc gate bật | ⚠️ THIẾU | Khoá cứng gate luật định (bảo hiểm) ở môi trường thật |
| Bộ checklist an toàn tối thiểu bắt buộc | ⚠️ THIẾU | Seed các mục an toàn important, không xoá được |
| Kế hoạch ứng phó khẩn cấp / HS bệnh lý nặng | ⚠️ THIẾU | Gate kế hoạch y tế/khẩn cấp; liên kết roster CRITICAL |

---

## 5F — Hoàn thiện lịch trình vận hành

> **Vì sao có tiểu phần này:** lịch trình trong hợp đồng/đề xuất chỉ là **khung ban đầu**; khi vận hành cần tinh chỉnh (giờ giấc theo thời tiết/sự kiện, thêm mốc điểm danh bắt buộc…). Đây là công đoạn prep riêng, có ràng buộc pháp lý riêng.

### 5F.1. Chức năng hiện có (nguồn: code)

**Xương sống nội dung — `operation_checkpoints`:** seed từ `booking_itinerary_items` của bản đề xuất đã chấp nhận khi tạo plan, **rồi operator tinh chỉnh**. Mỗi checkpoint: `sort_order`, `kind` (NORMAL/PICKUP/DROPOFF/**MEAL**), `activity_id`, `name`, `description`, `planned_start` (**giờ có thể chỉnh**), `latitude`/`longitude`, và `meal_allergy_confirmed_at/by` (G17). Sửa qua `PATCH /operation-plans/{id}/checkpoints/{checkpointId}`.

**Lớp vận hành — `operation_plan_items`** (`POST/PATCH/DELETE /plan-items`): mục **ATTENDANCE** hoặc **LIVESTREAM** neo vào checkpoint, có cờ **`required`** (điểm danh **bắt buộc**), `planned_start/end`, `config` jsonb. Đây là "kế hoạch điểm danh preset bắt buộc" — có thể đặt trước các phiên điểm danh bắt buộc tại mốc quan trọng.

### 5F.2. Đối chiếu điều luật

#### 5F.2.1 — Điều chỉnh lịch trình nhưng vẫn "đúng chương trình đã bán"

**Căn cứ — Luật Du lịch 2017 (L1), Điều 37 khoản 1** (thực hiện **đúng** chương trình, dịch vụ đã thoả thuận) + **Luật BVQLNTD 2023 (L7)** (không thay đổi bất lợi cho người tiêu dùng).

**=> Hệ thống:** operator được tinh chỉnh checkpoint (giờ, mô tả, thêm/bớt mốc) sau khi seed từ hợp đồng.

**Nhận xét: ✅ / ⚠️ cần ranh giới.** Tinh chỉnh vận hành là cần thiết (thời tiết, thực tế di chuyển). **Nhưng** thay đổi **bản chất dịch vụ** (bỏ điểm đến/hoạt động đã bán) có thể vi phạm "đúng chương trình đã bán". Nên phân biệt: chỉnh **giờ/thứ tự** = OK; **thêm/bớt hoạt động đã cam kết** nên cần đồng thuận trường & lưu vết thay đổi so với bản hợp đồng. Hiện chưa thấy ràng buộc phân biệt hai loại thay đổi này.

**Nguồn:** L1 Điều 37; L7

---

#### 5F.2.2 — Điểm danh bắt buộc & không bỏ sót trẻ

**Căn cứ — Luật TTATGTĐB 2024 (L16), Điều 46** (kiểm tra, không để sót trẻ) + **Luật Trẻ em (L4), Điều 5** (an toàn).

**=> Hệ thống:** `operation_plan_items` kiểu ATTENDANCE với `required=true` cho phép **đặt trước phiên điểm danh bắt buộc** tại các mốc (lên/xuống xe, ra/vào điểm đến).

**Nhận xét: ✅ tốt (cơ chế đã có).** Có sẵn khung đặt điểm danh bắt buộc theo mốc — nền để thực thi "kiểm tra trẻ, không bỏ sót" của Đ.46. **Khuyến nghị:** seed **mặc định** một phiên điểm danh bắt buộc tại mốc PICKUP và DROPOFF (lên/xuống xe) cho mọi plan, thay vì để operator tự thêm — biến nghĩa vụ luật định thành preset không thể bỏ.

**Nguồn:** L16 Điều 46; L4 Điều 5

---

#### 5F.2.3 — Ai chủ trì lịch trình: lữ hành hay nhà trường? (vai trò & trách nhiệm)

**Căn cứ — Thông tư 32/2018/TT-BGDĐT (L9)** (Hoạt động trải nghiệm thuộc **kế hoạch giáo dục nhà trường**) + **Luật Du lịch (L1), Điều 3.8** (chương trình du lịch do doanh nghiệp lữ hành xây dựng).

**=> Thực tế pháp lý (đã tra cứu):** có **hai lớp lịch trình**:
> - **Công ty lữ hành** xây dựng **lịch trình gói tour "mẫu"** (chuyên môn tuyến/dịch vụ/thời gian/an toàn vận hành) — chính là "chương trình du lịch".
> - **Nhà trường** mới là bên **chủ trì kế hoạch hoạt động chi tiết & chịu trách nhiệm cuối**: dã ngoại phải nằm trong **kế hoạch giáo dục nhà trường** (đầu năm học), gắn môn Hoạt động trải nghiệm–hướng nghiệp (GDPT 2018), do hiệu trưởng duyệt, tham khảo Ban đại diện cha mẹ HS, thường báo cáo Phòng/Sở GD&ĐT; trách nhiệm an toàn thuộc nhà trường.

**=> Hệ thống:** lịch trình seed từ tour package (do lữ hành) → operator (lữ hành) tinh chỉnh checkpoint. **Nhà trường hầu như không tham gia** chỉnh/duyệt lịch trình hoạt động trong hệ thống.

**Nhận xét: ⚠️ THIẾU (khoảng trống vai trò).** Vì trách nhiệm giáo dục & phê duyệt kế hoạch hoạt động thuộc **nhà trường**, hệ thống nên cho School Rep **xem, góp ý và xác nhận** lịch trình hoạt động (không chỉ sĩ số ở BR-55). Điều này vừa đúng vai trò pháp lý, vừa tạo bằng chứng nhà trường đã duyệt nội dung — hỗ trợ cả vấn đề đồng ý ở §5A. *(Câu hỏi ngoài lề của người dùng đã được trả lời & note tại đây.)*

**Nguồn:** L9 (Hoạt động trải nghiệm) — https://thuvienphapluat.vn (tra "32/2018/TT-BGDĐT") · L1 Điều 3.8 — https://caselaw.vn/van-ban-phap-luat/314031-luat-du-lich-2017

### 5F.3. Tổng kết & khuyến nghị — Lịch trình vận hành (5F)

| Hạng mục | Trạng thái | Khuyến nghị |
|---|---|---|
| Tinh chỉnh giờ/mốc lịch trình khi vận hành | ✅ có | Phân biệt chỉnh-giờ vs bỏ-hoạt-động-đã-bán; lưu vết diff vs hợp đồng |
| Đặt điểm danh bắt buộc theo mốc (required) | ✅ tốt | Seed mặc định điểm danh bắt buộc tại PICKUP/DROPOFF |
| Nhà trường tham gia duyệt lịch trình hoạt động | ⚠️ THIẾU | Cho School Rep xem/góp ý/xác nhận lịch trình (đúng vai trò GDPT 2018) |

---

## 5G — Chuẩn bị nội dung & hậu cần (bữa ăn · quà tặng/vật phẩm · vé)

> Đây là phần "chuẩn bị nội dung" người dùng nêu: bữa sáng/suất ăn, mũ lưỡi trai/quạt cầm tay (vật phẩm đi kèm/quảng bá), vé vào cổng… §5E là **cơ chế** (checklist); mục này đối chiếu **nghĩa vụ pháp lý của chính nội dung**.

### 5G.1. Chức năng hiện có (nguồn: code)

- **Khoản mục dịch vụ** bán kèm: `booking_additional_items` (tên, số lượng, đơn giá) — khi `ops_relevant=true` được **seed thành prep task** (`source=SEEDED`) với `category` MEAL/TICKET/GIFT/… (§5E).
- **Bữa ăn trong lịch trình:** checkpoint `kind=MEAL`; **gate G17** yêu cầu **xác nhận đã kiểm tra dị ứng thực phẩm** tại mốc MEAL (`meal_allergy_confirmed_at/by`) — nối trực tiếp hồ sơ y tế roster (§5A, `food_allergies`, `severity`).
- **KHÔNG có entity nhà hàng/nhà ăn/cơ sở cung cấp suất ăn** — hệ thống chỉ có registry **nhà xe** (transport provider); thông tin nơi ăn nằm trong checkpoint/điểm đến dạng văn bản, không có hồ sơ pháp lý cơ sở.

### 5G.2. Đối chiếu điều luật

#### 5G.2.1 — An toàn thực phẩm cho bữa ăn của trẻ

**Căn cứ — Luật An toàn thực phẩm 2010 (L17)** + **Thông tư 13/2016/TT-BYT (L18):** cơ sở cung cấp suất ăn phải có **Giấy chứng nhận cơ sở đủ điều kiện an toàn thực phẩm**; nếu nhận **suất ăn sẵn**, bên tổ chức phải **ký hợp đồng với cơ sở có giấy chứng nhận**; chủ thể cung cấp thực phẩm chịu trách nhiệm về chất lượng.

**=> Hệ thống:** không mô hình hoá cơ sở cung cấp suất ăn, không lưu **giấy chứng nhận ATTP**, không ràng buộc hợp đồng với cơ sở đủ điều kiện. Bữa ăn chỉ là checkpoint MEAL + xác nhận dị ứng.

**Nhận xét: ⚠️ THIẾU (ưu tiên CAO — an toàn tính mạng trẻ, ngộ độc tập thể là rủi ro thực).** Nên bổ sung: **hồ sơ cơ sở cung cấp suất ăn** (tên, giấy chứng nhận ATTP + hạn), gắn vào checkpoint MEAL; và một mục checklist **bắt buộc** xác nhận cơ sở đủ điều kiện trước READY. Đây là song song với gate bảo hiểm — nghĩa vụ luật định cho đối tượng trẻ.

**Nguồn:** L17 — https://luatminhkhue.vn/van-ban/luat-an-toan-thuc-pham-nam-2010.aspx · L18 (TT 13/2016/TT-BYT)

---

#### 5G.2.2 — Xử lý dị ứng thực phẩm (liên kết dữ liệu y tế)

**Căn cứ — Luật Trẻ em (L4), Điều 5** (an toàn) + **Luật ATTP (L17)** (phòng ngừa ngộ độc) — kết hợp dữ liệu y tế nhạy cảm §5A.

**=> Hệ thống:** gate **G17** buộc xác nhận đã kiểm tra dị ứng tại mốc MEAL; dữ liệu dị ứng lấy từ `roster_student_medical` (đã mã hoá).

**Nhận xét: ✅ tốt (điểm sáng).** Việc có **gate dị ứng riêng** gắn bữa ăn với hồ sơ y tế trẻ là thiết kế đúng và hiếm gặp. **Khuyến nghị:** bảo đảm G17 bật ở môi trường thật; và khi có HS `severity=CRITICAL`/dị ứng, hiển thị cảnh báo cho người phụ trách bữa ăn (đúng mục đích, tối thiểu dữ liệu — §5A).

**Nguồn:** L4 Điều 5; L17

---

#### 5G.2.3 — Vật phẩm đi kèm/quảng bá cho trẻ (mũ, quạt, quà tặng)

**Căn cứ — Luật Trẻ em (L4), Điều 5–6** (sản phẩm cho trẻ phải an toàn) + **Luật Quảng cáo 2012 (L10)** (vật phẩm quảng bá không gây hiểu nhầm; nếu in hình ảnh trẻ cần tuân thủ §Livestream/hình ảnh sau).

**=> Hệ thống:** quà tặng/vật phẩm là prep task `category=GIFT` (tên/số lượng), không có thuộc tính an toàn.

**Nhận xét: 🔵 rủi ro thấp / ❓.** Vật phẩm quảng bá (mũ, quạt) rủi ro pháp lý thấp; chủ yếu là nghĩa vụ chọn vật phẩm an toàn cho trẻ (không cạnh sắc, vật liệu an toàn) — thuộc trách nhiệm vận hành, không cần mô hình hoá phức tạp. Chỉ lưu ý nếu vật phẩm **in hình học sinh** thì áp quy định hình ảnh trẻ em (đối chiếu ở phần Livestream/hình ảnh).

**Nguồn:** L4 Điều 5–6; L10

### 5G.3. Tổng kết & khuyến nghị — Nội dung & hậu cần (5G)

| Hạng mục | Trạng thái | Khuyến nghị |
|---|---|---|
| An toàn thực phẩm cơ sở cung cấp suất ăn | ⚠️ **THIẾU (cao)** | Thêm hồ sơ cơ sở + giấy chứng nhận ATTP; checklist bắt buộc trước READY |
| Gate xác nhận dị ứng tại bữa ăn (G17) | ✅ điểm sáng | Bật ở môi trường thật; cảnh báo cho người phụ trách bữa ăn |
| Vật phẩm quảng bá/quà tặng cho trẻ | 🔵 / ❓ | Chọn vật phẩm an toàn (vận hành); lưu ý nếu in hình HS |

---

## 5H — Chính sách theo dõi hành trình & thiết bị định vị (tracking policy)

> Tiểu mục **cấu hình** theo dõi ở giai đoạn prep. Phần vận hành thời gian thực, truy cập realtime và lưu trữ dữ liệu vị trí sẽ đối chiếu sâu ở **phần Tracking** riêng — mục này chỉ nêu các vấn đề pháp lý cốt lõi phát sinh ngay từ khâu cấu hình.

### 5H.1. Chức năng hiện có (nguồn: code)

- **Chính sách theo plan:** `operation_plans.tracking_policy` (JSONB), sửa qua `PUT /tracking/operations/{planId}/policy` (bật/tắt, phạm vi…).
- **Gán thiết bị:** `tracker_device_code` trên `operation_vehicles`; `TrackerAssignment.targetType` = **VEHICLE / SELECTED_STUDENT / GROUP** → **hỗ trợ cả theo xe lẫn theo từng học sinh** (`roster_student_id`).
- **Telemetry** (`telemetry_events`): lat/lng (raw + filtered), tốc độ, hướng, pin, loại sự kiện POSITION/HEARTBEAT/**SOS**; có **`nonce_hash` + `signature_hash`** (chống giả mạo) và `protocol_version`; nạp qua REST/MQTT.

### 5H.2. Đối chiếu điều luật

#### 5H.2.1 — Dữ liệu vị trí gắn trẻ em là DLCN cần cơ sở & thông báo

**Căn cứ — NĐ 13/2023 (L6), Điều 2 & 20** (dữ liệu định vị gắn cá nhân là DLCN; dữ liệu trẻ em cần **đồng ý cha mẹ**, vì lợi ích tốt nhất của trẻ) + **Luật Trẻ em (L4), Điều 21** (quyền riêng tư).

**=> Hệ thống:** mục đích theo dõi là **an toàn/giám sát chuyến đi** — cơ sở hợp pháp mạnh (bảo vệ trẻ). Mặc định gắn theo **xe** (ít xâm phạm hơn), nhưng **có tuỳ chọn theo từng học sinh** (`SELECTED_STUDENT`).

**Nhận xét: ✅ mục đích chính đáng / ⚠️ thiếu lớp đồng ý & thông báo.** Theo dõi vì an toàn trẻ là chính đáng, và **mặc định theo xe** là privacy-by-design tốt. **Nhưng:** (1) cần **thông báo & cơ sở pháp lý** (nối DPA/đồng ý cha mẹ §5A/GAP-12); (2) khi bật **theo từng học sinh** — mức xâm phạm cao hơn → cần **đồng ý riêng, rõ mục đích, có giới hạn**. Nên coi `SELECTED_STUDENT` là ngoại lệ có kiểm soát (ví dụ chỉ khi có lý do an toàn cụ thể).

**Nguồn:** L6 Điều 2, 20 — https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Nghi-dinh-13-2023-ND-CP-bao-ve-du-lieu-ca-nhan-465185.aspx · L4 Điều 21

---

#### 5H.2.2 — Kiểm soát truy cập cấu hình & dữ liệu theo dõi (cảnh báo)

**Căn cứ — NĐ 13/2023 (L6), Điều 26–27** (biện pháp bảo vệ, giới hạn truy cập DLCN) + **Luật ATTT mạng (L11)**.

**=> Hệ thống:** **toàn bộ 11 controller của phần tracking KHÔNG có `@PreAuthorize`** — trái ngược hẳn với phần còn lại của hệ thống (dùng `@PreAuthorize` dày đặc). Bao gồm cả `OperationTrackingPolicyController` (sửa chính sách), `TrackingRealtimeController`, `LocationSnapshotController`, `TrackingTrailController` (xem vị trí/lộ trình).

**Nhận xét: ⚠️ CẦN XÁC MINH GẤP (rủi ro cao nếu đúng).** Cần kiểm tra `SecurityConfig` xem có **URL-based security** (`requestMatchers(...).hasAuthority(...)`) bảo vệ nhóm URL `/api/v1/tracking/**` hay không. **Nếu không có**, đây là **lỗ hổng kiểm soát truy cập dữ liệu vị trí trẻ em** — bất kỳ người dùng đã đăng nhập nào cũng có thể xem vị trí/sửa chính sách. Đây là điểm cần kiểm tra ưu tiên số 1 khi làm sâu phần Tracking.

**Nguồn:** L6 Điều 26–27; L11

---

#### 5H.2.3 — Toàn vẹn dữ liệu & thời hạn lưu vị trí

**Căn cứ — NĐ 13/2023 (L6), Điều 3** (lưu trữ có thời hạn phù hợp mục đích) + **Luật GDĐT/ATTT** (toàn vẹn dữ liệu).

**=> Hệ thống:** telemetry có `nonce_hash` + `signature_hash` (**chống giả mạo — tốt**). **Chưa thấy** cơ chế **xoá/hết hạn telemetry** (`telemetry_events`) sau chuyến.

**Nhận xét: ✅ toàn vẹn / ❓ thời hạn lưu.** Chống giả mạo telemetry là điểm cộng (quan trọng cho bằng chứng khi có sự cố). **Nhưng** dữ liệu vị trí trẻ nên có **thời hạn lưu** và **xoá tự động** sau khi hết mục đích (kết thúc chuyến + thời hạn giải quyết sự cố) — cần xác nhận & bổ sung ở phần Tracking.

**Nguồn:** L6 Điều 3

### 5H.3. Tổng kết & khuyến nghị — Tracking policy (5H)

| Hạng mục | Trạng thái | Khuyến nghị |
|---|---|---|
| Mặc định theo xe (privacy-by-design) | ✅ ĐỦ | Giữ; coi theo-từng-HS là ngoại lệ có kiểm soát |
| Cơ sở pháp lý & thông báo theo dõi trẻ | ⚠️ THIẾU | Nối DPA/đồng ý cha mẹ (§5A); đồng ý riêng cho SELECTED_STUDENT |
| Kiểm soát truy cập cấu hình/dữ liệu tracking | ⚠️ **XÁC MINH GẤP** | Kiểm SecurityConfig; nếu thiếu → thêm quyền cho toàn bộ `/tracking/**` |
| Chống giả mạo telemetry | ✅ ĐỦ | Giữ nguyên |
| Thời hạn lưu/xoá dữ liệu vị trí | ❓ | Thêm retention + purge telemetry sau chuyến |

> **✅ Hoàn tất PHẦN 5 (Prep/Operation Plan) — 8/8 tiểu mục.** Các vấn đề theo dõi thời gian thực & truy cập realtime của phụ huynh sẽ được đối chiếu sâu hơn ở phần **Tracking** riêng.

---

# PHẦN 6 — GIAI ĐOẠN VẬN HÀNH (Execution / khi tour đang chạy)

> **Bối cảnh:** sau khi plan `READY`, HDV nhấn **START** → `IN_PROGRESS`. Giai đoạn này hệ thống thu thập/xử lý dữ liệu trẻ em ở mức **nhạy cảm nhất** (khuôn mặt, vị trí thời gian thực, hình ảnh/video, sự cố) — nên cũng chia thành các tiểu phần theo nhóm nghĩa vụ pháp lý, giống Prep.

## 6.0. Cách chia phần Vận hành (bản đồ tiểu mục)

| Tiểu phần | Nội dung | Nhóm nghĩa vụ pháp lý chính | Trạng thái |
|---|---|---|---|
| 6A | Bắt đầu/kết thúc chuyến & thực thi lịch trình (START/END, tick checkpoint, tracking auto start/stop, phạm vi HDV) | Đúng chương trình, phân quyền theo phân công, trách nhiệm giải trình | ⏳ |
| **6B** | **Điểm danh khuôn mặt / sinh trắc học (Face attendance)** | **Dữ liệu sinh trắc học trẻ em (nhạy cảm nhất)**, đồng ý cha mẹ, mục đích, bảo mật, lưu trữ | ✅ **Viết ở bản này** |
| 6C | Theo dõi thời gian thực & truy cập của phụ huynh (realtime tracking, SSE) | Riêng tư vị trí trẻ, quyền truy cập đúng phụ huynh | ⏳ |
| 6D | Livestream (phát trực tiếp hình ảnh trẻ) | Hình ảnh trẻ em lên mạng, đồng ý cha mẹ, lưu trữ video | ⏳ |
| 6E | Báo cáo sự cố (Incident) | Xử lý & thông báo sự cố liên quan trẻ, bằng chứng | ✅ |
| 6F | Thông báo (Notification) — **cross-cutting** (tạm xếp ở đây) | Thông tin đúng người, bảo mật kênh, thông báo kịp thời | ✅ |
| **6G** | **Media** (HDV/GV đăng ảnh/video, phụ huynh xem ảnh con nhóm theo khuôn mặt) | Hình ảnh trẻ, đồng ý cha mẹ, nhận diện khuôn mặt, kiểm duyệt, phạm vi phụ huynh | ✅ **bổ sung** |

> **Ghi chú về Notification (6F):** thực chất noti là **cross-cutting** — có ở cả Booking (thông báo 2 bên khi cập nhật), Prep, và Vận hành (attendance/incident/tracker/media/payment). Tạm xếp vào Vận hành để đối chiếu; khi noti bao phủ đầy đủ các luồng, phần này nên tách thành mục ngang cấp (§7 xuyên suốt) thay vì nằm trong Vận hành.

*Lý do chọn 6B trước:* **dữ liệu sinh trắc học (khuôn mặt) của trẻ em là loại dữ liệu nhạy cảm ở mức cao nhất** theo NĐ 13/2023 — rủi ro pháp lý lớn nhất của cả hệ thống; đồng thời nó minh hoạ một điểm **tương phản quan trọng** với §5A (roster) về sự đồng ý.

---

## 6A — Bắt đầu/kết thúc chuyến & thực thi lịch trình

### 6A.1. Chức năng hiện có (nguồn: code)

- **START** (`PATCH /operation-plans/{id}/start`) và **COMPLETE** (`/complete`): chuyển `READY→IN_PROGRESS→COMPLETED`; đồng bộ ngược Booking (`ONGOING`/`COMPLETED`); mọi bước ghi **AuditLog** (actor, from→to, reason).
- **Phân quyền:** START/COMPLETE/tick checkpoint đều yêu cầu `OPERATIONPLAN_MANAGE` **hoặc** `OPERATIONPLAN_APPROVE` — tức **operator/Tour Manager**, **không phải HDV**.
- **COMPLETE** có cờ `overrideRequiredItems` — cho phép hoàn tất **dù còn mục bắt buộc chưa xong** (ví dụ phiên điểm danh bắt buộc), kèm `reason`.
- **Tinh chỉnh checkpoint** (`PATCH /checkpoints/{checkpointId}`): sửa nội dung/giờ; **không có field `completed_at`/`completed_by`** → chưa mô hình hoá "tick hoàn thành checkpoint".
- **Sự kiện:** chỉ `Claimed` và `Ready` được publish; **START/COMPLETE KHÔNG publish event** → tracking/livestream/notification **không** tự khởi động/kết thúc theo vòng đời chuyến.

### 6A.2. Đối chiếu điều luật

#### 6A.2.1 — Thực hiện đúng chương trình & trách nhiệm giải trình

**Căn cứ — Luật Du lịch 2017 (L1), Điều 37** (thực hiện đúng chương trình) + trách nhiệm giải trình (**L6 Điều 3**).

**=> Hệ thống:** START/COMPLETE tập trung ở state machine, ghi AuditLog đầy đủ (ai bắt đầu/kết thúc, khi nào, lý do).

**Nhận xét: ✅ ĐỦ.** Vòng đời thực thi có kiểm soát & lưu vết — hỗ trợ chứng minh chuyến được vận hành đúng và truy trách nhiệm khi có sự cố.

**Nguồn:** L1 Điều 37; L6 Điều 3

---

#### 6A.2.2 — Phân quyền theo phân công (hiện an toàn nhưng chưa đạt mục tiêu vận hành)

**Căn cứ — NĐ 13/2023 (L6), Điều 26–27** (least-privilege) + nguyên tắc "đúng người được giao".

**=> Hệ thống:** hiện **chỉ operator/TM** được START/tick/COMPLETE; **HDV không thực hiện được từ hệ thống**.

**Nhận xét: ✅ an toàn về pháp lý / ⚠️ chưa đạt mục tiêu vận hành (HDV điều hành).** Trạng thái hiện tại **hạn chế** (chỉ operator/TM) là **an toàn** về kiểm soát truy cập. Tuy nhiên mục tiêu vận hành là **HDV nhấn Start & điều hành tại hiện trường**. **Khi bổ sung quyền cho HDV** (ví dụ `OPERATIONPLAN_OPERATE`), bắt buộc **giới hạn theo phân công**: HDV chỉ điều hành plan mình được giao (nhân bản mẫu `LivestreamAccessService.assertCanStartGuide` — so `guideProfile.id == vehicle.tourGuideProfileId`). Không được cấp quyền điều hành diện rộng.

**Nguồn:** L6 Điều 26–27

---

#### 6A.2.3 — Theo dõi phải gắn vòng đời chuyến (giới hạn mục đích & thời gian)

**Căn cứ — NĐ 13/2023 (L6), Điều 3** (xử lý **đúng mục đích**, trong **thời hạn** phù hợp) + **Điều 21 Luật Trẻ em (L4)**.

**=> Hệ thống:** START/COMPLETE **không publish event** → **tracking không tự khởi động khi bắt đầu và không tự dừng khi kết thúc** chuyến (tracking không lắng nghe vòng đời plan).

**Nhận xét: ⚠️ THIẾU (ưu tiên cao — rủi ro thu thập vượt mục đích).** Nếu theo dõi vị trí trẻ **không tự dừng** khi chuyến kết thúc, có nguy cơ **thu thập ngoài mục đích/thời gian** (trái Điều 3 NĐ 13/2023). Cần: START phát sự kiện **bật tracking**; COMPLETE phát sự kiện **dừng tracking + thu hồi thiết bị**. Đây cũng là điều kiện để "tracking khởi động ngay khi HDV nhấn bắt đầu, dừng khi kết thúc" như mục tiêu vận hành.

**Nguồn:** L6 Điều 3; L4 Điều 21

---

#### 6A.2.4 — Bằng chứng "không bỏ sót trẻ" tại mỗi mốc & override mục bắt buộc

**Căn cứ — Luật TTATGTĐB 2024 (L16), Điều 46** (kiểm tra, không để sót trẻ) + **Luật Trẻ em (L4), Điều 5**.

**=> Hệ thống:** checkpoint **không có** field hoàn thành/điểm danh theo mốc; COMPLETE cho phép **override** mục bắt buộc (kể cả điểm danh cuối) chỉ với `reason`.

**Nhận xét: ⚠️ THIẾU (ưu tiên cao).** Hai điểm cần siết: (1) mỗi mốc (đặc biệt lên/xuống xe, ra/vào điểm đến) nên có **tick hoàn thành + xác nhận đủ sĩ số** — tạo bằng chứng "không bỏ sót trẻ" (Đ.46), nối 5F/GAP-26; (2) `overrideRequiredItems` khi bỏ qua **mục an toàn** (điểm danh cuối) nên yêu cầu **lý do bắt buộc + cảnh báo/để lại vết mạnh**, không cho hoàn tất im lặng khi còn trẻ chưa được điểm danh về.

**Nguồn:** L16 Điều 46; L4 Điều 5

### 6A.3. Tổng kết & khuyến nghị — Thực thi lịch trình (6A)

| Hạng mục | Trạng thái | Khuyến nghị |
|---|---|---|
| Vòng đời START/COMPLETE + AuditLog | ✅ ĐỦ | Giữ nguyên |
| Phân quyền hiện tại (operator/TM) | ✅ an toàn | Khi thêm HDV: quyền `OPERATIONPLAN_OPERATE` **scoped theo phân công** |
| Tracking gắn vòng đời chuyến (auto start/stop) | ⚠️ THIẾU | START/COMPLETE phát event bật/dừng tracking + thu hồi thiết bị |
| Tick hoàn thành + sĩ số theo mốc | ⚠️ THIẾU | Thêm `completed_at`/xác nhận sĩ số mỗi checkpoint (bằng chứng Đ.46) |
| Override mục bắt buộc khi COMPLETE | ⚠️ siết | Bắt buộc lý do + cảnh báo mạnh khi override mục an toàn |

---

## 6B — Điểm danh khuôn mặt / Dữ liệu sinh trắc học trẻ em (Face attendance)

### 6B.1. Chức năng & thiết kế hiện có (nguồn: code)

- **Ghi danh khuôn mặt (enrollment):** `POST /api/v1/face/enrollments` (ảnh đơn / **multi-angle** center-right-left-up-down). Sinh **embedding 512 chiều** (InsightFace model `buffalo_l`), lưu ở bảng **`face_embedding`** (pgvector) — **không** phải lưu ảnh gốc làm dữ liệu chính; ảnh qua DocumentMetadata/S3.
- **Điểm danh (attendance):** phiên theo tour/checkpoint (`/attendance/sessions/start|close`), theo **lớp/xe**, có phiên bắt buộc & phát sinh; chụp khuôn mặt (`/face/attendance/captures`) → **so khớp vector** với embedding đã ghi danh; kết quả vào `attendance_records`; nhật ký vào `audit_logs` (domain=ATTENDANCE).
- **Cổng đồng ý (F3 consent gate):** `ConsentGateService.isAuthorized(operationPlanId, rosterStudentId, scope)` kiểm **bản ghi cho phép còn hiệu lực theo (plan × học sinh × phạm vi)**; enrollment/capture mang `consentRecordId`, `consentScope`.
- **Phân quyền:** `CAN_OPERATE_ATTENDANCE` = quyền `ATTENDANCE_OPERATE` **hoặc** các vai TOUR_GUIDE/TEACHER/TOUR_OPERATOR_STAFF/TOUR_MANAGER/ADMIN/SCHOOL_REPRESENTATIVE.

### 6B.2. Đối chiếu điều luật

#### 6B.2.1 — Khuôn mặt là DỮ LIỆU SINH TRẮC HỌC (nhạy cảm nhất)

**Căn cứ — NĐ 13/2023 (L6), Điều 2 khoản 3:** dữ liệu cá nhân nhạy cảm bao gồm *"thông tin về đặc điểm vật lý, **đặc điểm sinh học riêng** của cá nhân"* — dữ liệu khuôn mặt/sinh trắc thuộc nhóm này; xử lý phải áp **biện pháp bảo vệ cao nhất** + **thông báo dữ liệu nhạy cảm** (Điều 28).

**=> Hệ thống:** lưu **embedding toán học** (vector 512 chiều), không dùng ảnh gốc làm dữ liệu định danh chính.

**Nhận xét: ✅ ĐỦ / 🔵 thiết kế tốt.** Dùng embedding thay ảnh giảm khả năng khôi phục khuôn mặt gốc (khó đảo ngược hơn), phù hợp nguyên tắc bảo vệ dữ liệu sinh trắc. Cần bảo đảm bảng `face_embedding` được bảo vệ truy cập & mã hoá/tách khoá như PII roster.

**Nguồn:** L6 Điều 2, 28 — https://thuvienphapluat.vn/van-ban/Cong-nghe-thong-tin/Nghi-dinh-13-2023-ND-CP-bao-ve-du-lieu-ca-nhan-465185.aspx

---

#### 6B.2.2 — Sự đồng ý của cha mẹ cho dữ liệu sinh trắc (ĐIỂM SÁNG — tương phản §5A)

**Căn cứ — NĐ 13/2023 (L6), Điều 20** (dữ liệu trẻ em cần **đồng ý cha mẹ/người giám hộ**) + **Điều 11** (đồng ý xử lý dữ liệu nhạy cảm phải rõ ràng, đúng mục đích).

**=> Hệ thống:** có **cổng đồng ý F3** — mọi thao tác sinh trắc gắn `consentRecordId`/`consentScope`, kiểm `ConsentGateService.isAuthorized(plan × student × scope)` trước khi xử lý.

**Nhận xét: ✅ ĐỦ / 🔵 điểm sáng lớn nhất.** Đây là **tương phản quan trọng** với §5A (roster thiếu consent): với dữ liệu **nhạy cảm nhất** (sinh trắc), hệ thống **có** cơ chế đồng ý theo (plan × học sinh × phạm vi) — đúng tinh thần Điều 20/11. **Cần xác minh** (khuyến nghị kiểm khi làm sâu): (1) cổng consent được thực thi trên **mọi đường ghi/đọc sinh trắc** (enrollment, capture, search, media-match), không chỉ một nhánh; (2) mỗi **mục đích** (điểm danh vs gắn thẻ ảnh) có **scope đồng ý riêng** (Điều 11 — đồng ý theo từng mục đích).

> **⚠️ Bổ sung (2026-07-31) — khâu LẤY MẪU khuôn mặt thuộc PREP, không phải vận hành:** ghi danh (enrollment) phải xong **trước chuyến** để §6B chỉ *so khớp*. Theo thiết kế `face-filter/FACE-IMP-005` (UC-PAR-12), **phụ huynh tự upload ảnh con từ nhà (đường chính)**, **giáo viên lấy hộ khi bất khả kháng (đường phụ)** — nhưng **luôn cần đồng ý FACE của phụ huynh trước** (bất kể ai lấy mẫu). *Khoảng trống:* READY validator (§5E) **không có gate face-enrollment** → nên thêm gate/cảnh báo "đã lấy mẫu cho HS đồng ý". Xem luồng lý tưởng **BF-05** (businessflow). (GAP-51)

**Nguồn:** L6 Điều 20, 11; L5 Điều 36 (đưa hình ảnh trẻ); FACE-IMP-005 UC-PAR-05/12

---

#### 6B.2.3 — Phân quyền vận hành & giới hạn theo phân công

**Căn cứ — NĐ 13/2023 (L6), Điều 26–27** (giới hạn truy cập DLCN) + nguyên tắc **least-privilege**.

**=> Hệ thống:** `CAN_OPERATE_ATTENDANCE` cho **nhiều vai** (HDV/GV/Operator/TM/Admin/School Rep) hoặc quyền `ATTENDANCE_OPERATE`; phạm vi "chỉ tour của mình" phụ thuộc kiểm ở tầng service.

**Nhận xét: ⚠️ CẦN LÀM RÕ / có rủi ro phạm vi rộng.** Biểu thức quyền khá rộng và chủ yếu **role-based** (không phải permission thuần) — cần bảo đảm tầng service **giới hạn theo phân công**: HDV chỉ thao tác điểm danh **tour mình phụ trách**, giáo viên chỉ lớp/đoàn của trường mình. (Ghi chú tích hợp trước đây từng nêu hàng đợi điểm danh chưa siết theo HDV được phân công — cần kiểm & vá.) Nếu không, một HDV có thể truy cập dữ liệu sinh trắc trẻ ở tour khác.

**Nguồn:** L6 Điều 26–27

---

#### 6B.2.4 — Mục đích, tối thiểu hoá & thời hạn lưu dữ liệu sinh trắc

**Căn cứ — NĐ 13/2023 (L6), Điều 3** (đúng mục đích, tối thiểu, **lưu có thời hạn**) + **Điều 16** (quyền xoá).

**=> Hệ thống:** embedding ở `face_embedding`; ảnh điểm danh/ghi danh qua S3. `face_samples` trên roster student thừa hưởng `retention_expires_at` (§5A), **nhưng chưa rõ** bảng `face_embedding` có cơ chế **xoá theo thời hạn** sau khi tour/khoá học kết thúc.

**Nhận xét: ⚠️ THIẾU/❓ CẦN LÀM RÕ.** Dữ liệu sinh trắc **không nên lưu vô thời hạn**. Cần: (1) gắn thời hạn & **xoá embedding** khi hết mục đích (kết thúc chương trình/thu hồi đồng ý); (2) khi phụ huynh **rút đồng ý** (Điều 9/16), phải xoá embedding tương ứng. Nên đồng bộ retention của `face_embedding` với vòng đời roster/consent.

**Nguồn:** L6 Điều 3, 9, 16

### 6B.3. Tổng kết & khuyến nghị — Face attendance (6B)

| Hạng mục | Trạng thái | Khuyến nghị |
|---|---|---|
| Lưu embedding thay ảnh gốc (khó đảo ngược) | ✅ 🔵 tốt | Bảo vệ truy cập bảng `face_embedding` như PII |
| **Cổng đồng ý cha mẹ cho sinh trắc (F3)** | ✅ 🔵 điểm sáng | Xác minh consent phủ MỌI nhánh; scope riêng theo mục đích |
| Phân quyền theo phân công (HDV/GV) | ⚠️ CẦN LÀM RÕ | Siết service-layer: chỉ tour/đoàn được phân công |
| Thời hạn lưu & xoá embedding + rút đồng ý | ⚠️ THIẾU/❓ | Retention + xoá embedding khi hết mục đích/rút đồng ý |

> **Ghi nhận tương phản quan trọng:** §5A (roster) **thiếu** cơ chế đồng ý; §6B (sinh trắc) **có** cổng đồng ý F3. Khuyến nghị **mở rộng mô hình consent F3 xuống cả roster** để đồng bộ cơ sở pháp lý cho toàn bộ dữ liệu trẻ (giải quyết GAP-12).

---

## 6C — Theo dõi thời gian thực & truy cập của phụ huynh

> Giải quyết luôn phần **"xác minh gấp"** đã nêu ở §5H (GAP-29): đã kiểm `SecurityConfig`.

### 6C.1. Chức năng & kiểm soát truy cập hiện có (nguồn: code)

- **Nạp telemetry** (`/tracking/device-telemetry|telemetry|telemetry/batch`): `permitAll` ở JWT-filter nhưng thiết bị **xác thực bằng chữ ký HMAC** (không phải JWT) — hợp lý.
- **Luồng realtime (SSE)** (`GET /tracking/stream`): `permitAll` vì EventSource không gắn header Authorization — **authz bằng "vé realtime"**. Vé cấp qua `POST /tracking/realtime-tickets` (Redis, **TTL 60s, dùng-một-lần**, gắn `operationPlanId` + accountId + role).
- **Xem vị trí/lộ trình** (`/tracking/locations`, `/locations/{assignmentId}`, `/route`) và **chính sách** (`/tracking/operations/*/policy`): rơi vào rule **catch-all `/api/v1/tracking/** → authenticated()`** — **chỉ cần đăng nhập**, không kiểm authority/phạm vi ở tầng URL.
- Các endpoint quản trị (device/assignment/replace) **có** authority riêng: `GPS_DEVICE_MANAGE`, `TRACKING_ASSIGN`, `TRACKING_REPLACE`, `TRACKING_VIEW`.

### 6C.2. Đối chiếu điều luật

#### 6C.2.1 — Kết quả xác minh GAP-29: có bảo vệ, nhưng KHÔNG đồng đều

**Căn cứ — NĐ 13/2023 (L6), Điều 26–27** (giới hạn truy cập DLCN) + **Luật ATTT mạng (L11)**.

**=> Đã xác minh:** tracking **có** URL-based security (không phải "không bảo vệ" như lo ngại ban đầu). Telemetry ingest qua HMAC, quản trị thiết bị/gán qua authority riêng — **ổn**. **Nhưng** nhóm **xem vị trí** (`/locations`, `/route`) và **sửa chính sách** (`/operations/*/policy`) chỉ ở mức `authenticated()`.

**Nhận xét: ⚠️ THIẾU đồng đều (điều chỉnh GAP-29 — vẫn là rủi ro thật).** Endpoint nhạy cảm nhất (vị trí trẻ) lại **không có authority/scope ở tầng URL** — phụ thuộc hoàn toàn kiểm ở service. Cần: (1) gán authority tối thiểu (ví dụ `TRACKING_VIEW` hoặc quyền phụ huynh) cho `/locations`/`/route`; (2) authority quản trị cho `/policy` (không để mọi user sửa chính sách theo dõi).

**Nguồn:** L6 Điều 26–27; L11

---

#### 6C.2.2 — Phụ huynh chỉ được xem đúng con mình / đoàn của con

**Căn cứ — NĐ 13/2023 (L6), Điều 20 & 26** (bảo vệ dữ liệu trẻ, giới hạn truy cập) + **Luật Trẻ em (L4), Điều 21** (riêng tư).

**=> Hệ thống:** vé realtime **gắn `operationPlanId`** (tốt), nhưng khâu **cấp vé chỉ kiểm `isAuthenticated()`** — **không kiểm quan hệ người xin ↔ plan** (phụ huynh có con trong đoàn đó? HDV được phân công?). Có error code `LOCATION_SCOPE_DENIED` (ý định scope tồn tại) nhưng đường cấp vé chưa dùng.

**Nhận xét: ⚠️ THIẾU (ưu tiên CAO — rủi ro lộ vị trí trẻ diện rộng).** Nếu cấp vé không kiểm quan hệ, **bất kỳ tài khoản đăng nhập nào cũng có thể xin vé cho một `operationPlanId` bất kỳ** và xem vị trí trực tiếp của đoàn trẻ đó (kiểu IDOR). **Bắt buộc:** khi cấp vé và khi truy vấn `/locations`, kiểm **phụ huynh chỉ xem đoàn có con mình** (qua `parent_child_link` §5A) và **HDV/GV chỉ xem đoàn được phân công**. Cần xác minh có kiểm này ở service không — nếu không, đây là lỗ hổng nghiêm trọng.

**Nguồn:** L6 Điều 20, 26; L4 Điều 21

---

#### 6C.2.3 — Vé realtime & luồng SSE (điểm tốt)

**Căn cứ — NĐ 13/2023 (L6), Điều 27** (biện pháp kỹ thuật bảo vệ) + **Luật ATTT mạng (L11)**.

**=> Hệ thống:** vé **TTL 60s, dùng-một-lần, gắn plan**; telemetry có hash chống giả mạo (§5H).

**Nhận xét: ✅ ĐỦ (pattern tốt).** Cơ chế vé ngắn hạn/một-lần cho SSE là giải pháp đúng cho ràng buộc EventSource — giảm rủi ro rò rỉ token. Chỉ cần bổ sung **kiểm phạm vi lúc cấp vé** (6C.2.2) là đủ chặt.

**Nguồn:** L6 Điều 27; L11

### 6C.3. Tổng kết & khuyến nghị — Tracking thời gian thực (6C)

| Hạng mục | Trạng thái | Khuyến nghị |
|---|---|---|
| URL-based security tổng thể | ✅ có (đã xác minh GAP-29) | Giữ; vá phần không đồng đều |
| Authority cho `/locations`/`/route`/`/policy` | ⚠️ THIẾU | Gán authority/quyền phụ huynh; quản trị cho `/policy` |
| **Phụ huynh/HDV chỉ xem đúng con/đoàn được giao** | ⚠️ **THIẾU (cao)** | Kiểm quan hệ khi cấp vé & truy vấn (parent_child_link / phân công) |
| Vé realtime SSE (TTL/1-lần/plan-scoped) | ✅ tốt | Bổ sung kiểm phạm vi lúc cấp vé |

---

## 6D — Livestream (phát trực tiếp hình ảnh trẻ em)

### 6D.1. Chức năng & kiểm soát truy cập hiện có (nguồn: code)

- **Phiên** (`livestream_sessions`): gắn `tour_id`, `operation_vehicle_id`, `checkpoint_id`, `guide_id`, phòng LiveKit (`livekit_room_id`), **`audience_scope`** (VEHICLE / SELECTED_VEHICLES / TOUR), ghi hình qua **Egress → S3** (`egress_id`, `s3_url`, `thumbnail_url`); có **replay/xem lại**.
- **HDV bắt đầu phát:** `LivestreamAccessService.assertCanStartGuide` — so `guideProfile.id == vehicle.tourGuideProfileId` → **HDV chỉ phát xe mình phụ trách**.
- **Phụ huynh xem:** kiểm `hasActiveParentLink(account, tour)` + phạm vi: **VEHICLE** = chỉ phụ huynh có con trên xe đang phát; **SELECTED_VEHICLES** = các xe được chọn; **TOUR** = mọi phụ huynh liên kết tour.
- **Phân quyền URL** (SecurityConfig): `/livestreams/start|stop` → `LIVESTREAM_MANAGE`; `/livestreams/**` & `/parent/livestreams/**` → `LIVESTREAM_VIEW`.
- **⚠️ Consent gate đã GỠ:** không còn tham chiếu `ConsentGateService`/`LIVESTREAM_ACCESS` trong module livestream.

### 6D.2. Đối chiếu điều luật

#### 6D.2.1 — Đưa hình ảnh trẻ em lên mạng phải có ĐỒNG Ý cha mẹ (khoảng trống lớn nhất)

**Căn cứ — Nghị định 56/2017 (L5), Điều 36:** cơ quan/tổ chức/doanh nghiệp khi **đưa thông tin bí mật đời sống riêng tư của trẻ em (gồm hình ảnh cá nhân) lên mạng phải có sự đồng ý của cha, mẹ, người chăm sóc** và của trẻ **từ đủ 7 tuổi**. **Kết hợp Luật Trẻ em (L4), Điều 21** (riêng tư) + **NĐ 13/2023 (L6), Điều 20** (dữ liệu trẻ cần đồng ý cha mẹ).

**=> Hệ thống:** livestream truyền **hình ảnh/video trẻ qua mạng** nhưng **không còn cổng đồng ý** — chỉ kiểm ai được **xem** (audience scope), không kiểm trẻ **có được phép quay/phát** hay không.

**Nhận xét: ⚠️ THIẾU (ưu tiên CAO NHẤT của 6D).** Kiểm soát khán giả **không thay thế** được sự đồng ý cho việc **quay & phát**. Một trẻ trên xe mà **cha mẹ không đồng ý** vẫn bị quay và hiển thị cho **các phụ huynh khác** — đúng tình huống Điều 36 cấm. **Bắt buộc khôi phục cơ chế đồng ý livestream:** chỉ phát khi có đồng ý; hoặc che/loại khung hình trẻ không đồng ý; tối thiểu là một consent scope riêng cho "quay & phát hình ảnh" (khác consent điểm danh §6B).

**Nguồn:** L5 Điều 36 — https://thuvienphapluat.vn/van-ban/Giao-duc/Nghi-dinh-56-2017-ND-CP-huong-dan-Luat-tre-em-357981.aspx · L4 Điều 21; L6 Điều 20

> **💡 Ghi chú thiết kế — vì sao không thể "lách" như mạng xã hội, và cách để đồng ý KHÔNG làm vỡ tính năng:**
>
> *Vì sao mô hình MXH không áp dụng được:* nền tảng MXH được miễn trừ có điều kiện với tư cách **trung gian trung lập** (NĐ 147/2024/NĐ-CP, Luật An ninh mạng 2018; tương tự US §230/EU DSA), và ToS đẩy trách nhiệm nội dung về **người đăng**. KTBMS **không** ở vị thế đó: VenTourKid là **bên tổ chức + bên kiểm soát dữ liệu**, chủ động thiết kế tính năng quay trẻ trong tour của mình — **không có safe-harbor**, không thể dùng ToS đẩy trách nhiệm sang HDV. Người quay trẻ không xin phép trên MXH thực ra **vẫn vi phạm** Đ.36, chỉ là ít bị xử lý.
>
> *Cách giải bài toán "vài phụ huynh không đồng ý làm vỡ luồng" (tuân thủ, không lách):*
> 1. **Thu đồng ý TRƯỚC** (form media-consent lúc đăng ký tour, qua trường) — không xin lúc live.
> 2. **Loại trừ trẻ không đồng ý, không chặn cả luồng:** bố trí ngoài khung hình / không phát xe đó / **tự động blur khuôn mặt** trẻ không đồng ý — tận dụng chính nhận diện khuôn mặt §6B để blur đúng trẻ. Một phụ huynh từ chối → chỉ blur con họ.
> 3. **Khán giả đóng** (scope theo xe) **giảm** mức "đưa lên mạng" nhưng không xoá hẳn nghĩa vụ (trẻ không đồng ý vẫn lộ cho phụ huynh khác).
> 4. **DPA với trường** đặt việc thu đồng ý đúng chỗ — nhưng VenTourKid vẫn là controller, giảm rủi ro chứ không thoát hẳn.
>
> → Khuyến nghị kỹ thuật: gắn **consent-flag theo từng học sinh** cho mục đích "quay & phát", và **blur theo consent** ở tầng phát/ghi hình.

---

#### 6D.2.2 — Phân quyền phát & xem theo phân công (điểm mạnh)

**Căn cứ — NĐ 13/2023 (L6), Điều 26** (giới hạn truy cập) + least-privilege.

**=> Hệ thống:** HDV chỉ phát **xe mình** (`assertCanStartGuide`); phụ huynh chỉ xem theo **parent-link + audience scope** (VEHICLE = chỉ phụ huynh có con trên xe phát).

**Nhận xét: ✅ ĐỦ / 🔵 điểm sáng — tương phản với Tracking (6C).** Livestream **có** kiểm phạm vi phụ huynh↔con (điều mà tracking 6C còn thiếu). Đây là mẫu tốt nên **nhân bản cho tracking**. Việc HDV chỉ phát xe được phân công cũng đúng least-privilege.

**Nguồn:** L6 Điều 26

---

#### 6D.2.3 — Lưu trữ bản ghi hình (replay) hình ảnh trẻ

**Căn cứ — NĐ 13/2023 (L6), Điều 3 & 16** (lưu có thời hạn, quyền xoá) + **Luật Trẻ em (L4), Điều 21**.

**=> Hệ thống:** phiên phát ghi hình **Egress → S3** (`s3_url`), có **replay/xem lại**. Phòng LiveKit bị xoá khi dừng (`deleteRoom`), **nhưng bản ghi trên S3 chưa thấy chính sách xoá theo thời hạn** (`expiry` ở code là TTL của URL ký sẵn, không phải xoá file).

**Nhận xét: ⚠️ THIẾU (ưu tiên cao).** Bản ghi video trẻ em **không nên lưu vô thời hạn**. Cần chính sách **retention + xoá tự động** bản ghi S3 sau thời hạn hợp lý (kết thúc tour + thời hạn giải quyết khiếu nại), và **xoá khi cha mẹ rút đồng ý**. URL ký sẵn có TTL là tốt cho chống rò rỉ link, nhưng không thay cho xoá dữ liệu.

**Nguồn:** L6 Điều 3, 16; L4 Điều 21

### 6D.3. Tổng kết & khuyến nghị — Livestream (6D)

| Hạng mục | Trạng thái | Khuyến nghị |
|---|---|---|
| **Đồng ý cha mẹ cho quay & phát hình ảnh trẻ** | ⚠️ **THIẾU (cao nhất)** | Khôi phục consent livestream; che/loại trẻ không đồng ý; scope consent riêng |
| HDV chỉ phát xe được phân công | ✅ 🔵 tốt | Giữ nguyên (`assertCanStartGuide`) |
| Phụ huynh xem theo parent-link + scope | ✅ 🔵 tốt | Nhân bản mẫu này cho Tracking (6C) |
| Lưu trữ/xoá bản ghi replay S3 | ⚠️ THIẾU | Retention + xoá bản ghi; xoá khi rút đồng ý |

---

## 6E — Báo cáo sự cố (Incident)

### 6E.1. Chức năng hiện có (nguồn: code)

- **Báo cáo** (`incident_reports`): `incident_type` (MEDICAL/BEHAVIORAL/INJURY/**LOST_STUDENT**/DELAY/PROPERTY_DAMAGE), `severity` (LOW/MEDIUM/HIGH), `status` (OPEN→ACKNOWLEDGED→ESCALATED→RESOLVED), `reporter_role` (HDV/GV/Operator/TM), `affected_student_ids`, thời gian/vị trí (text + lat/lng), `evidences` (jsonb **append-only**: IMAGE/VIDEO/NOTE/TRACKER_SNAPSHOT/ATTENDANCE_SNAPSHOT).
- **Bản ghi không bao giờ xoá** — chỉ chuyển trạng thái (BR-58); evidence chỉ thêm (BR-59).
- **LOST_STUDENT:** tự động chụp **`last_checkpoint_id` + `last_tracker_snapshot`** (vị trí cuối) khi báo mất trẻ (UC-EMG-01).
- **Offline:** `is_offline_created` cho phép báo cáo tại hiện trường khi mất mạng, đồng bộ sau (audit riêng mốc gửi).
- **Phân quyền:** báo cáo hiện trường `FIELD_REPORT`; xử lý (acknowledge/escalate/resolve) `INCIDENT_MANAGE`; phụ huynh xem `/by-student/{studentId}` gác `INCIDENT_VIEW_CHILD`/`INCIDENT_MANAGE`.

### 6E.2. Đối chiếu điều luật

#### 6E.2.1 — Cơ chế can thiệp/xử lý khi trẻ gặp nguy cơ

**Căn cứ — Luật Trẻ em 2016 (L4), Điều 47–48** (bảo vệ trẻ em 3 cấp độ: **phòng ngừa, hỗ trợ, can thiệp**; xử lý kịp thời khi trẻ gặp nguy cơ/bị xâm hại) + **NĐ 13/2023 (L6), Điều 17** (xử lý dữ liệu không cần đồng ý khi **bảo vệ tính mạng, sức khỏe** trong tình huống khẩn cấp).

**=> Hệ thống:** luồng báo cáo → tiếp nhận → leo thang → giải quyết, với **auto-escalation**; LOST_STUDENT tự chụp vị trí cuối (checkpoint + tracker) để tìm trẻ.

**Nhận xét: ✅ ĐỦ / 🔵 điểm mạnh.** Đây là hiện thực đúng cơ chế **can thiệp khẩn cấp** (Đ.47–48). Việc auto-snapshot vị trí cuối cho trẻ mất tích là thiết kế an toàn xuất sắc, và có **cơ sở pháp lý mạnh** (Đ.17 NĐ 13/2023 — vì tính mạng trẻ, việc dùng dữ liệu vị trí ở tình huống này chính đáng ngay cả khi vượt phạm vi đồng ý thường).

**Nguồn:** L4 Điều 47–48; L6 Điều 17

---

#### 6E.2.2 — Bằng chứng bất biến & trách nhiệm giải trình

**Căn cứ — NĐ 13/2023 (L6), Điều 3** (trách nhiệm giải trình) + tính toàn vẹn bằng chứng.

**=> Hệ thống:** bản ghi **không xoá** (BR-58), evidence **append-only** (BR-59), lưu vết đầy đủ acknowledged/resolved by/at + resolutionNote; hỗ trợ offline có audit mốc gửi.

**Nhận xét: ✅ ĐỦ / 🔵 tốt.** Bất biến + append-only là thiết kế bằng chứng đúng — chống sửa/xoá sự cố, hỗ trợ điều tra & giải trình khi có tranh chấp/khiếu nại liên quan an toàn trẻ.

**Nguồn:** L6 Điều 3

---

#### 6E.2.3 — Phụ huynh chỉ được xem sự cố của CON MÌNH (chưa thực thi)

**Căn cứ — Luật Trẻ em (L4), Điều 21** (riêng tư) + **NĐ 13/2023 (L6), Điều 26** (giới hạn truy cập).

**=> Hệ thống:** endpoint `/by-student/{studentId}` (phụ huynh xem) gác **authority** `INCIDENT_VIEW_CHILD` **nhưng chưa kiểm quan hệ phụ huynh↔học sinh** — code ghi rõ `// TODO: validate that requestingParentId is actually linked to studentId (UC-PAR-09, BR-59)`.

**Nhận xét: ⚠️ THIẾU (ưu tiên cao — cùng lớp lỗi với Tracking §6C/GAP-40).** Một phụ huynh có quyền `INCIDENT_VIEW_CHILD` hiện có thể **xem sự cố của bất kỳ học sinh nào**, kể cả sự cố y tế/hành vi của con nhà khác — lộ dữ liệu nhạy cảm của trẻ khác. **Bắt buộc:** cài kiểm `parent_child_link` (BR-59) trước khi trả kết quả.

**Nguồn:** L4 Điều 21; L6 Điều 26

---

#### 6E.2.4 — Bằng chứng hình ảnh/video & dữ liệu y tế sự cố

**Căn cứ — NĐ 13/2023 (L6), Điều 2, 3, 16** (dữ liệu y tế/hình ảnh nhạy cảm, lưu có thời hạn, quyền xoá) + **Luật Trẻ em (L4), Điều 21**.

**=> Hệ thống:** evidence có thể là **IMAGE/VIDEO** (hình ảnh trẻ) và sự cố MEDICAL chứa chi tiết sức khỏe; lưu jsonb/S3.

**Nhận xét: ✅ cơ sở pháp lý mạnh (an toàn) / ⚠️ vẫn cần retention & siết truy cập.** Thu thập bằng chứng để xử lý sự cố an toàn là **chính đáng** (Đ.17). Nhưng: (1) hình ảnh/video & chi tiết y tế trong sự cố vẫn là **dữ liệu nhạy cảm** → cần **giới hạn truy cập chặt** (chỉ người xử lý + phụ huynh liên quan) và **thời hạn lưu**; (2) không dùng lại evidence cho mục đích khác (quảng bá…).

**Nguồn:** L6 Điều 2, 3, 16; L4 Điều 21

### 6E.3. Tổng kết & khuyến nghị — Incident (6E)

| Hạng mục | Trạng thái | Khuyến nghị |
|---|---|---|
| Cơ chế can thiệp khẩn cấp + LOST_STUDENT snapshot | ✅ 🔵 mạnh | Giữ nguyên |
| Bản ghi bất biến + evidence append-only + audit | ✅ 🔵 tốt | Giữ nguyên |
| Hỗ trợ offline có audit | ✅ ĐỦ | Giữ nguyên |
| **Phụ huynh chỉ xem sự cố con mình (BR-59)** | ⚠️ **THIẾU (TODO)** | Cài kiểm `parent_child_link` ở `/by-student` |
| Retention & truy cập evidence hình ảnh/y tế | ⚠️ THIẾU | Thời hạn lưu + giới hạn truy cập; cấm dùng lại |

---

## 6F — Thông báo (Notification) — *cross-cutting*

### 6F.1. Chức năng hiện có (nguồn: code)

- **Loại** (`NotificationType`): BOOKING_UPDATE, ATTENDANCE_ALERT, INCIDENT_ALERT, **MISSING_STUDENT**, TRACKER_ALERT, MEDIA_APPROVED, PAYMENT_UPDATE → **trải khắp Booking · Prep · Vận hành**.
- **Phân loại/độ ưu tiên:** `category` ACTIVITY/**SAFETY**; `priority` **CRITICAL**/HIGH/NORMAL.
- **Giao nhận** (`NotificationRecipient`, `DeliveryStatus` PENDING/DELIVERED/FAILED/**RETRYING**): in-app + **SSE stream**; đọc/đánh dấu đã đọc.

### 6F.2. Đối chiếu điều luật

#### 6F.2.1 — Thông báo kịp thời sự cố/an toàn cho phụ huynh & trường

**Căn cứ — Luật Trẻ em (L4), Điều 47–48** (kịp thời hỗ trợ/can thiệp khi trẻ gặp nguy cơ) + trách nhiệm thông tin của bên tổ chức.

**=> Hệ thống:** có `category=SAFETY` + `priority=CRITICAL` cho INCIDENT_ALERT/MISSING_STUDENT; `DeliveryStatus` có RETRYING (cố gắng giao lại).

**Nhận xét: ✅ ĐỦ.** Phân tầng ưu tiên + bảo đảm giao lại là thiết kế đúng cho cảnh báo an toàn trẻ — hỗ trợ nghĩa vụ thông báo kịp thời (Đ.47–48).

**Nguồn:** L4 Điều 47–48

---

#### 6F.2.2 — Đúng người nhận & tối thiểu dữ liệu trong thông báo

**Căn cứ — NĐ 13/2023 (L6), Điều 3 & 26** (đúng mục đích, tối thiểu, giới hạn truy cập) + **Luật Trẻ em (L4), Điều 21**.

**=> Hệ thống:** thông báo gắn `NotificationRecipient`; nội dung do bên phát tạo.

**Nhận xét: ⚠️ CẦN LÀM RÕ (rủi ro cross-cutting).** Vì noti trải khắp các luồng, cần bảo đảm: (1) thông báo về trẻ (attendance/incident) **chỉ đến đúng phụ huynh/người liên quan** (chống lộ chéo — cùng lớp với GAP-40/43); (2) **không nhồi dữ liệu nhạy cảm dư thừa** vào nội dung noti (ví dụ chi tiết y tế) — chỉ đủ để hành động, xem chi tiết khi vào hệ thống có kiểm soát.

**Nguồn:** L6 Điều 3, 26; L4 Điều 21

### 6F.3. Tổng kết — Notification (6F)

| Hạng mục | Trạng thái | Khuyến nghị |
|---|---|---|
| Thông báo kịp thời an toàn (SAFETY/CRITICAL/retry) | ✅ ĐỦ | Giữ nguyên |
| Đúng người nhận & tối thiểu dữ liệu | ⚠️ CẦN LÀM RÕ | Scope người nhận theo quan hệ; không đưa dữ liệu nhạy cảm dư vào noti |
| *Cross-cutting* | ℹ️ | Khi mở rộng, tách thành mục xuyên suốt (§7) |

---

## 6G — Media (đăng ảnh/video · phụ huynh xem ảnh con theo khuôn mặt)

### 6G.1. Chức năng hiện có (nguồn: code)

- **Đăng tải** (`tour_media`): HDV/GV (và **phụ huynh đi kèm** — `assertCanUploadAsAccompanyingParent`) upload ảnh (`media_type=IMAGE`), gắn tour/activity/checkpoint/group; file qua DocumentMetadata/S3.
- **Kiểm duyệt (moderation):** trạng thái khởi tạo **PENDING_REVIEW** → APPROVED/REJECTED/HIDDEN; cần quyền `MEDIA_MODERATE`. Có `delete-by-policy`, `hide`, `MediaAuditEvent`.
- **Nhóm theo khuôn mặt:** `face_processing_status` (PROCESSING→COMPLETED), `face_matches` (jsonb, MATCHED/UNKNOWN) — dùng InsightFace ghép ảnh với học sinh.
- **Phụ huynh xem ảnh con:** `assertCanViewChildMedia(actorId, tourId, studentId)` — bộ lọc "ảnh con tôi".

### 6G.2. Đối chiếu điều luật

#### 6G.2.1 — Hình ảnh trẻ chia sẻ tới phụ huynh phải có ĐỒNG Ý

**Căn cứ — NĐ 56/2017 (L5), Điều 36** (đưa hình ảnh trẻ lên mạng cần đồng ý cha mẹ) + **Luật Trẻ em (L4), Điều 21** + **NĐ 13/2023 (L6), Điều 20**.

**=> Hệ thống:** có **kiểm duyệt trước khi hiển thị** (PENDING_REVIEW) — tốt hơn livestream — nhưng **chưa thấy cổng đồng ý** cho việc đăng & chia sẻ hình ảnh trẻ.

**Nhận xét: ⚠️ THIẾU (cao) / ✅ moderation là điểm cộng.** Kiểm duyệt giúp chặn ảnh không phù hợp trước khi tới phụ huynh — điểm mạnh. **Nhưng** vẫn cần **đồng ý cha mẹ** cho việc chụp & chia sẻ hình ảnh con (Đ.36); và một ảnh có nhiều trẻ, trong đó có trẻ không đồng ý → cần che/loại (giống giải pháp livestream §6D — nhân bản consent + blur theo từng trẻ).

**Nguồn:** L5 Điều 36; L4 Điều 21; L6 Điều 20

---

#### 6G.2.2 — Nhóm ảnh theo khuôn mặt = xử lý DỮ LIỆU SINH TRẮC

**Căn cứ — NĐ 13/2023 (L6), Điều 2 & 11** (sinh trắc là dữ liệu nhạy cảm; đồng ý theo mục đích).

**=> Hệ thống:** `face_matches` dùng nhận diện khuôn mặt để ghép ảnh↔học sinh (mục đích **khác** điểm danh §6B).

**Nhận xét: ⚠️ THIẾU scope đồng ý riêng.** Đây là mục đích **thứ hai** của sinh trắc (gắn thẻ ảnh, khác điểm danh). Theo Đ.11 (đồng ý theo từng mục đích), cần **consent scope riêng cho "gắn thẻ ảnh theo khuôn mặt"** — không mặc nhiên suy từ đồng ý điểm danh. Nối cổng consent F3 §6B với một scope mục đích media.

**Nguồn:** L6 Điều 2, 11

---

#### 6G.2.3 — Phụ huynh chỉ xem ảnh CON MÌNH & sai-khớp khuôn mặt

**Căn cứ — Luật Trẻ em (L4), Điều 21** + **NĐ 13/2023 (L6), Điều 26**.

**=> Hệ thống:** `assertCanViewChildMedia(actorId, tourId, studentId)` — thiết kế cho bộ lọc ảnh con mình.

**Nhận xét: ✅ có thiết kế scope / ⚠️ cần xác minh 2 điểm.** (1) Xác minh `assertCanViewChildMedia` **thực sự kiểm `parent_child_link`** (actor là phụ huynh của studentId), không chỉ nhận studentId — tránh lỗi GAP-40/43; (2) **sai-khớp khuôn mặt** (`UNKNOWN`/nhầm trẻ) có thể cho phụ huynh xem nhầm ảnh trẻ khác → cần ngưỡng tin cậy + không tự lộ ảnh khi UNKNOWN, và quy trình sửa nhãn.

**Nguồn:** L4 Điều 21; L6 Điều 26

---

#### 6G.2.4 — Lưu trữ ảnh & tái sử dụng

**Căn cứ — NĐ 13/2023 (L6), Điều 3 & 16** (lưu có thời hạn, quyền xoá).

**=> Hệ thống:** ảnh lưu S3 (DocumentMetadata); có `hide`/`delete-by-policy`.

**Nhận xét: ✅ có gỡ theo chính sách / ⚠️ thiếu retention chủ động.** Có công cụ gỡ/ẩn ảnh (tốt), nhưng cần **thời hạn lưu & xoá tự động** ảnh trẻ sau khi hết mục đích, và **xoá khi rút đồng ý**; cấm tái sử dụng ảnh cho quảng bá nếu không có đồng ý riêng (nối §3.2.6 Tour Package).

**Nguồn:** L6 Điều 3, 16

### 6G.3. Tổng kết & khuyến nghị — Media (6G)

| Hạng mục | Trạng thái | Khuyến nghị |
|---|---|---|
| Kiểm duyệt trước khi hiển thị (moderation) | ✅ 🔵 điểm cộng | Giữ nguyên |
| Đồng ý cha mẹ cho đăng/chia sẻ ảnh trẻ | ⚠️ THIẾU | Consent + che/loại trẻ không đồng ý (như 6D) |
| Consent riêng cho nhóm-ảnh-theo-khuôn-mặt | ⚠️ THIẾU | Scope mục đích media trong consent F3 |
| Phụ huynh chỉ xem ảnh con mình | ✅/⚠️ xác minh | Kiểm `parent_child_link`; xử lý sai-khớp/UNKNOWN |
| Retention & cấm tái sử dụng ảnh | ⚠️ THIẾU | Thời hạn + xoá khi rút đồng ý; cấm dùng quảng bá |

> **✅ Hoàn tất PHẦN 6 (Vận hành) — 7 tiểu mục (6A–6G).**

---

# PHẦN 7 — Xác thực & Phân quyền (xuyên suốt / cross-cutting)

> Nền tảng bảo mật & kiểm soát truy cập áp cho **mọi** phần trên. Đặt ở cuối vì nó kết nối và giải thích nhiều khoảng trống "gác quyền nhưng chưa scope" đã gặp.

## 7.1. Chức năng hiện có (nguồn: code)

- **Xác thực** (`AuthController /api/v1/auth`): đăng ký qua **OTP**, **quên mật khẩu qua OTP**, đăng nhập, **Google OAuth**, phiên **JWT + refresh** (Redis), đăng xuất.
- **Biện pháp bảo mật:** OTP **băm + TTL + giới hạn số lần thử (khoá) + cooldown gửi lại** (`OtpService`, Redis); **`RateLimitService`** (chống dò); mật khẩu băm (BCrypt); refresh token trong Redis.
- **Vòng đời tài khoản** (`AccountStatus`): ACTIVE, LOCKED, SUSPENDED, DEACTIVATED, **ANONYMIZED**, PENDING_SCHOOL_REVIEW, PHONE_VERIFICATION_PENDING, ADMIN_APPROVAL_PENDING, REVISION_REQUIRED, FINAL_REJECTED.
- **Phân quyền:** quyền chi tiết (`AccountPermission`) + `@PreAuthorize hasAuthority(...)`; seed quyền qua `RbacBootstrapRunner`.
- **Xương sống ĐỒNG Ý (F3):** `AuthorizationRecord` per **plan × học sinh × scope**; **`AuthorizationScope` = { FACE_ATTENDANCE, MEDIA_VISIBILITY, LIVESTREAM_ACCESS, INDIVIDUAL_TRACKER }**; **nhà trường tạo** (`AuthorizationRecordController POST /school`, `SCHOOL_REPRESENTATIVE`).

## 7.2. Đối chiếu điều luật

### 7.2.1 — Biện pháp bảo vệ tài khoản & dữ liệu (mạnh)

**Căn cứ — NĐ 13/2023 (L6), Điều 26–27** (biện pháp kỹ thuật bảo vệ DLCN) + **Luật ATTT mạng (L11), Điều 17**.

**=> Hệ thống:** OTP băm/TTL/khoá, rate-limit, BCrypt, JWT/refresh Redis.

**Nhận xét: ✅ ĐỦ / 🔵 tốt.** Bộ biện pháp xác thực & chống dò đầy đủ, đúng hướng NĐ 13/2023 + Luật ATTT mạng — nền bảo mật vững cho toàn hệ thống chứa dữ liệu trẻ.

**Nguồn:** L6 Điều 26–27; L11 Điều 17

---

### 7.2.2 — Xương sống ĐỒNG Ý đã có đủ 4 scope, nhưng THỰC THI KHÔNG ĐỒNG ĐỀU (phát hiện hệ thống)

**Căn cứ — NĐ 13/2023 (L6), Điều 11 & 20** (đồng ý theo mục đích, dữ liệu trẻ cần đồng ý cha mẹ) + **NĐ 56/2017 (L5), Điều 36**.

**=> Hệ thống:** `AuthorizationRecord` (F3) được thiết kế phủ **đúng 4 mục đích nhạy cảm**, do **nhà trường** tạo theo (plan × HS × scope):

| Scope | Mục đích | Module | Thực thi gate? |
|---|---|---|---|
| FACE_ATTENDANCE | Điểm danh khuôn mặt | §6B | ✅ **có** (`ConsentGateService.isAuthorized`) |
| LIVESTREAM_ACCESS | Phát trực tiếp hình ảnh trẻ | §6D | ⚠️ **đã GỠ** khỏi luồng (GAP-41) |
| MEDIA_VISIBILITY | Chia sẻ ảnh trẻ | §6G | ⚠️ **chưa rõ nối** (GAP-46; BR-26 EDS yêu cầu) |
| INDIVIDUAL_TRACKER | Theo dõi vị trí từng HS | §5H/§6C | ⚠️ **chưa nối** (GAP-30) |

**Nhận xét: 🔵 thiết kế đúng / ⚠️ THIẾU nhất quán thực thi (ưu tiên CAO).** Đây là **phát hiện quan trọng nhất về đồng ý**: hệ thống **KHÔNG cần xây consent từ đầu** — cơ chế đã có, 4 scope khớp đúng 4 điểm nhạy cảm, do nhà trường tạo (đúng vai trò §5A/§6D). **Vấn đề là gate chỉ được thực thi ở FACE_ATTENDANCE.** Khuyến nghị: **nối lại/nối mới `ConsentGateService.isAuthorized(plan, student, scope)` cho livestream, media, tracking cá nhân** → giải quyết một loạt GAP-30/41/46/47 bằng chính hạ tầng sẵn có.

**Nguồn:** L6 Điều 11, 20; L5 Điều 36

---

### 7.2.3 — Phân quyền: authority KHÔNG thay cho scope-theo-quan-hệ (phát hiện hệ thống)

**Căn cứ — NĐ 13/2023 (L6), Điều 26** (giới hạn truy cập đúng người) + least-privilege.

**=> Hệ thống:** RBAC chi tiết gác **hành động** (`hasAuthority`), nhưng **giới hạn theo bản ghi/quan hệ** (phụ huynh↔con, HDV↔đoàn được giao) phải kiểm ở service — và **nhiều nơi chưa kiểm**.

**Nhận xét: ⚠️ THIẾU (chủ đề hệ thống — gom các GAP).** Đây là **mẫu lỗi lặp lại** xuyên suốt: quyền cho **làm gì** thì có, nhưng **trên bản ghi của ai** thì chưa siết — dẫn tới GAP-40 (tracking), GAP-43 (incident), GAP-48 (media), GAP-32 (face). Khuyến nghị: chuẩn hoá một lớp **kiểm scope hàng (row-level)**: phụ huynh chỉ dữ liệu con mình (`parent_child_link`), HDV/GV chỉ đoàn được phân công — áp đồng bộ cho tracking/incident/media/attendance.

**Nguồn:** L6 Điều 26

---

### 7.2.4 — Quyền xoá dữ liệu & vòng đời tài khoản; trẻ không có tài khoản

**Căn cứ — NĐ 13/2023 (L6), Điều 16** (quyền xoá) + nguyên tắc bảo vệ trẻ.

**=> Hệ thống:** `AccountStatus.ANONYMIZED` + luồng ẩn danh (privacy/anonymization-requests thấy ở SecurityConfig §6C); **trẻ em KHÔNG có tài khoản đăng nhập** — chỉ là bản ghi roster; phụ huynh/GV/nhân sự/trường mới có tài khoản.

**Nhận xét: ✅ ĐỦ / 🔵 tốt.** Có cơ chế ẩn danh (đáp ứng quyền xoá). Việc **trẻ không tự đăng nhập** giảm rủi ro lộ thông tin xác thực của trẻ — phù hợp bảo vệ trẻ. *Lưu ý:* trạng thái duyệt (PENDING_SCHOOL_REVIEW/ADMIN_APPROVAL_PENDING) tồn tại nhưng cần xác minh **luồng duyệt đăng ký** có thực thi (ghi nhận trước đây: đăng ký school-rep có thể auto-approve — cần kiểm).

**Nguồn:** L6 Điều 16

## 7.3. Tổng kết & khuyến nghị — Auth (Phần 7)

| Hạng mục | Trạng thái | Khuyến nghị |
|---|---|---|
| Bảo mật xác thực (OTP/rate-limit/BCrypt/JWT) | ✅ 🔵 mạnh | Giữ nguyên |
| **Xương sống consent F3 (4 scope)** | ✅ thiết kế đúng | **Nối gate cho livestream/media/tracker** (GAP-30/41/46/47) |
| **Scope theo quan hệ (row-level)** | ⚠️ THIẾU nhất quán | Lớp kiểm chung parent↔con / HDV↔đoàn (GAP-40/43/48/32) |
| Quyền xoá (ANONYMIZED) + trẻ không có TK | ✅ tốt | Xác minh luồng duyệt đăng ký thực thi |

---

## PHẦN 8 — Kết luận & phát hiện xuyên suốt

Sau khi đối chiếu toàn hệ thống (Danh mục catalog → Booking/Hợp đồng → Prep §5A–5H → Vận hành §6A–6G → Auth §7), nổi lên **3 chủ đề hệ thống**:

1. **Kỹ thuật bảo mật mạnh, nhưng cơ sở pháp lý (đồng ý) thực thi rời rạc.** Mã hoá/hash/audit/moderation rất tốt; hạ tầng đồng ý F3 (4 scope) đã có — nhưng **chỉ face thực thi**. → *Việc lớn nhất: nối gate consent F3 cho livestream/media/tracker + mở xuống roster.*
2. **"Gác quyền" ≠ "giới hạn theo quan hệ".** Nhiều API gác `hasAuthority` nhưng chưa kiểm phụ huynh↔con / HDV↔đoàn → rủi ro lộ dữ liệu trẻ (vị trí, sự cố, ảnh). → *Cần lớp kiểm scope hàng dùng chung.*
3. **Nghĩa vụ an toàn luật định chưa "cứng".** Bảo hiểm (gate tắt mặc định), điều kiện xe/tài xế, an toàn thực phẩm, tỷ lệ giám sát, chống-bỏ-quên-trẻ — phần lớn **chưa ràng buộc bắt buộc** ở cổng READY/vận hành. → *Khoá cứng các gate nghĩa vụ luật định cho đối tượng trẻ em.*

**Ưu tiên xử lý (theo rủi ro):** (1) nối consent F3 + scope hàng cho tracking/livestream/media/incident (bảo vệ dữ liệu trẻ); (2) bật hard-gate bảo hiểm + an toàn thực phẩm; (3) điều kiện xe/tài xế + chống bỏ quên trẻ; (4) đồng ý cha mẹ ở roster + retention dữ liệu sinh trắc/hình ảnh/vị trí.

---

## Phụ lục A — Bảng tổng hợp khoảng trống tuân thủ

| Mã | Module | Khoảng trống | Mức ưu tiên | Căn cứ |
|---|---|---|---|---|
| GAP-01 | Destination | Không có thuộc tính an toàn/sức chứa cho điểm đến phục vụ trẻ | Cao | L1 Đ.26; L4 Đ.5,6; ISO 21101 |
| GAP-02 | Destination | Chưa ghi nhận căn cứ xử lý & nhật ký DLCN người liên hệ | Trung bình | L6 |
| GAP-03 | Activity | Thiếu metadata lứa tuổi & mục tiêu giáo dục | Trung bình | L4 Đ.44,45; L9 |
| GAP-04 | Activity | Thiếu đánh giá rủi ro & tỷ lệ giám sát | Cao | L4 Đ.6,47,48; ISO 21101 |
| GAP-05 | Tour Package | Chưa tách cấu phần giá (gồm/không gồm), điều kiện | Trung bình | L1 Đ.39; L3 |
| GAP-06 | Tour Package | Chưa ràng buộc bảo hiểm khi vận hành (link Operation Plan) | Cao | L1 Đ.37,71 |
| GAP-07 | Tour Package | Chưa có tỷ lệ giám sát an toàn | Cao | L4 Đ.5; L9 |
| GAP-08 | Booking/Hợp đồng | Chưa bảo đảm hợp đồng đủ 5 nhóm nội dung a–e (đặc biệt (c) bất khả kháng, (d) điều kiện huỷ, (e) bảo hiểm) — phụ thuộc 1 template seed không có CRUD | Cao | L1 Đ.39.3; L7 |
| GAP-09 | Booking/Hợp đồng + Operation Plan | Bảo hiểm chưa ràng buộc theo **2 tầng**: (1) điều khoản (e) bắt buộc trong template hợp đồng; (2) hard-gate upload chứng từ bảo hiểm (roster thật) trước khi vận hành. KHÔNG ép chứng từ lúc ký vì chưa có danh sách người | Cao | L1 Đ.37.1.đ, Đ.39.3.e |
| GAP-10 | Booking/Hợp đồng | Chưa rõ phát hành hoá đơn điện tử (NĐ 123/2020) | Trung bình | L15 |
| GAP-11 | Booking/Hợp đồng | Cần tách bạch "hợp đồng nhà trường ký" ≠ "đồng ý của phụ huynh về dữ liệu trẻ" | Trung bình | L4; L6 |
| GAP-12 | Prep 5A Roster | **Chưa có cơ sở pháp lý/đồng ý cha mẹ** cho xử lý dữ liệu trẻ (dù mã hoá rất tốt) — cần DPA với trường + cam kết đồng ý phụ huynh, hoặc consent record | **Cao** | L6 Đ.20; L5 Đ.36 |
| GAP-13 | Prep 5A Roster | Chưa có lớp **thông báo** xử lý dữ liệu y tế nhạy cảm + xác định cơ sở (Đ.17.đ) | Trung bình | L6 Đ.2,13,17,28 |
| GAP-14 | Prep 5A Roster | Quản lý vòng đời **khoá mã hoá** (rotation/KMS) & quy trình đáp ứng yêu cầu xoá sớm chưa nêu | Trung bình | L6 Đ.3,16,26–28 |
| GAP-15 | Prep 5B Bảo hiểm | **Hard-gate G16 mặc định TẮT** (`insuranceEnabled=false`) → cho phép vận hành chuyến trẻ em **không bảo hiểm**. Phải BẬT ở môi trường thật | **Cao** | L1 Đ.37.1.đ |
| GAP-16 | Prep 5B Bảo hiểm | G16 chỉ kiểm "có file VERIFIED", chưa kiểm nội dung phủ (đủ người ≥ roster, đúng hạn ngày tour, phủ cả người đi kèm) | Trung bình | L1 Đ.37.1.đ, Đ.39.3.e |
| GAP-17 | Prep 5C Phân xe | Thiếu **quy trình kiểm tra trẻ khi xuống xe / chống bỏ quên** (Đ.46 minh thị) & làm rõ HDV có phải "người quản lý" | Cao | L16 Đ.46 |
| GAP-18 | Prep 5C Phân xe | Thiếu gate **tỷ lệ giám sát người lớn/trẻ** (chỉ 1 HDV/xe, không tính tổng người lớn theo cấp học) | Cao | L4 Đ.5; L9 |
| GAP-19 | Prep 5C Phân xe | Chưa ràng buộc **điều kiện an toàn kỹ thuật xe** (niên hạn ≤20 năm, dây an toàn/ghế phù hợp, thiết bị chống bỏ quên, đăng kiểm) — kiểm ở registry R2 | Cao | L16 Đ.46; L1 Đ.45 |
| GAP-20 | Prep 5D Nguồn lực | HDV: chưa lưu **số/loại/hạn thẻ HDV** (thẻ 5 năm) → status ACTIVE thủ công, không chặn thẻ hết hạn | Trung bình | L1 Đ.58–62 |
| GAP-21 | Prep 5D Nguồn lực | **Tài xế chỉ có tên+SĐT** — không GPLX hạng D2/D, hạn, tuổi (nam ≤57/nữ ≤55) | **Cao** | L16 |
| GAP-22 | Prep 5D Nguồn lực | Không **kiểm xung đột lịch** HDV/xe/tài xế (một nguồn lực có thể bị gán 2 chuyến chồng giờ) | Trung bình | L1 Đ.45; L7 |
| GAP-23 | Prep 5E Cổng sẵn sàng | Độ mạnh cổng READY phụ thuộc gate được BẬT — gate luật định (bảo hiểm) có thể bị tắt → an toàn giả. Cần khoá cứng gate nghĩa vụ luật định | Cao | L1 Đ.37.1.đ; L4 Đ.5 |
| GAP-24 | Prep 5E Cổng sẵn sàng | Thiếu **bộ checklist an toàn tối thiểu bắt buộc** + gate **kế hoạch ứng phó khẩn cấp/y tế** cho HS bệnh lý nặng (roster CRITICAL) | Cao | L16 Đ.46; L4 Đ.47–48; ISO 21101 |
| GAP-25 | Prep 5F Lịch trình | Chưa phân biệt **chỉnh giờ/thứ tự** (OK) vs **bỏ hoạt động đã bán** (cần đồng thuận + lưu diff vs hợp đồng) | Trung bình | L1 Đ.37; L7 |
| GAP-26 | Prep 5F Lịch trình | Chưa **seed mặc định điểm danh bắt buộc** tại PICKUP/DROPOFF (lên/xuống xe) — nên là preset không thể bỏ | Trung bình | L16 Đ.46 |
| GAP-27 | Prep 5F Lịch trình | **Nhà trường không tham gia duyệt lịch trình hoạt động** trong hệ thống (trách nhiệm giáo dục thuộc trường theo GDPT 2018) | Cao | L9 |
| GAP-28 | Prep 5G Bữa ăn | **Không có hồ sơ cơ sở cung cấp suất ăn + giấy chứng nhận ATTP**; không ràng buộc hợp đồng với cơ sở đủ điều kiện | **Cao** | L17; L18 |
| GAP-29 | Vận hành 6C Tracking | **(Đã xác minh §6C)** Tracking dùng URL-based security, nhưng `/locations`/`/route`/`/policy` chỉ ở mức `authenticated()` — thiếu authority/scope ở tầng URL cho chính dữ liệu vị trí trẻ | Cao | L6 Đ.26–27; L11 |
| GAP-30 | Prep 5H Tracking | Thiếu **cơ sở pháp lý/thông báo theo dõi vị trí trẻ**; theo-từng-HS (SELECTED_STUDENT) cần đồng ý riêng | Cao | L6 Đ.2,20; L4 Đ.21 |
| GAP-31 | Prep 5H Tracking | Chưa thấy **thời hạn lưu/xoá telemetry** vị trí sau chuyến | Trung bình | L6 Đ.3 |
| GAP-32 | Vận hành 6B Face | Phân quyền điểm danh **rộng & role-based**; cần siết service-layer để HDV/GV chỉ thao tác tour/đoàn được phân công | Cao | L6 Đ.26–27 |
| GAP-33 | Vận hành 6B Face | Chưa rõ **thời hạn lưu & xoá embedding** sinh trắc; cần xoá khi hết mục đích/**rút đồng ý** | Cao | L6 Đ.3,9,16 |
| GAP-34 | Vận hành 6B Face | Cần xác minh consent F3 phủ **mọi nhánh** sinh trắc (enroll/capture/search/media-match) & **scope riêng theo mục đích**; nên mở rộng consent xuống roster (GAP-12) | Trung bình | L6 Đ.11,20 |
| GAP-35 | Vận hành 6A Thực thi | **Tracking không gắn vòng đời chuyến** (START/COMPLETE không phát event) → không tự dừng khi kết thúc → **thu thập vị trí trẻ vượt mục đích/thời gian** | Cao | L6 Đ.3; L4 Đ.21 |
| GAP-36 | Vận hành 6A Thực thi | Checkpoint **không có tick hoàn thành + xác nhận sĩ số** theo mốc → thiếu bằng chứng "không bỏ sót trẻ" | Cao | L16 Đ.46; L4 Đ.5 |
| GAP-37 | Vận hành 6A Thực thi | COMPLETE cho `overrideRequiredItems` bỏ qua mục bắt buộc (kể cả điểm danh cuối) chỉ với reason — cần cảnh báo/escalation mạnh | Trung bình | L16 Đ.46 |
| GAP-38 | Vận hành 6A Thực thi | HDV chưa điều hành được từ hệ thống (START/tick chỉ operator/TM); khi thêm quyền HDV phải **scoped theo phân công** | Trung bình (mục tiêu vận hành) | L6 Đ.26–27 |
| GAP-39 | Vận hành 6C Tracking | **Cấp vé realtime chỉ kiểm `isAuthenticated()`**, không kiểm quan hệ người xin ↔ plan → bất kỳ ai đăng nhập xem được vị trí đoàn trẻ bất kỳ (IDOR) | **Cao** | L6 Đ.20,26; L4 Đ.21 |
| GAP-40 | Vận hành 6C Tracking | Chưa bảo đảm **phụ huynh chỉ xem con mình / HDV chỉ xem đoàn được giao** (parent_child_link / phân công) ở `/locations`/`/route` | **Cao** | L6 Đ.20,26; L4 Đ.21 |
| GAP-41 | Vận hành 6D Livestream | **Consent gate đã gỡ** → phát hình ảnh trẻ **không có đồng ý cha mẹ** (trẻ không đồng ý vẫn bị quay & hiển thị cho phụ huynh khác) | **Cao** | L5 Đ.36; L4 Đ.21; L6 Đ.20 |
| GAP-42 | Vận hành 6D Livestream | Bản ghi replay (video trẻ) trên **S3 chưa có chính sách xoá theo thời hạn** + xoá khi rút đồng ý | Cao | L6 Đ.3,16; L4 Đ.21 |
| GAP-43 | Vận hành 6E Incident | **BR-59 parent-link check là TODO** — phụ huynh xem được sự cố (kể cả y tế) của **trẻ khác** ở `/by-student` | **Cao** | L4 Đ.21; L6 Đ.26 |
| GAP-44 | Vận hành 6E Incident | Evidence hình ảnh/video trẻ + chi tiết y tế sự cố chưa có **retention & giới hạn truy cập** rõ | Trung bình | L6 Đ.2,3,16 |
| GAP-45 | Vận hành 6F Noti | Thông báo về trẻ cần **scope đúng người nhận** + **tối thiểu dữ liệu** (không nhồi chi tiết nhạy cảm vào noti) | Trung bình | L6 Đ.3,26; L4 Đ.21 |
| GAP-46 | Vận hành 6G Media | Thiếu **đồng ý cha mẹ** cho đăng/chia sẻ ảnh trẻ (moderation có, consent chưa) | **Cao** | L5 Đ.36; L4 Đ.21 |
| GAP-47 | Vận hành 6G Media | Nhóm-ảnh-theo-khuôn-mặt là sinh trắc → cần **consent scope riêng** cho mục đích media (Đ.11) | Cao | L6 Đ.2,11 |
| GAP-48 | Vận hành 6G Media | Xác minh `assertCanViewChildMedia` kiểm **parent_child_link**; xử lý **sai-khớp/UNKNOWN** để không lộ ảnh nhầm trẻ | Cao | L4 Đ.21; L6 Đ.26 |
| GAP-49 | Vận hành 6G Media | Thiếu **retention** ảnh trẻ + cấm tái sử dụng cho quảng bá không đồng ý | Trung bình | L6 Đ.3,16 |
| **GAP-50** | Auth §7 (hệ thống) | **Consent F3 (4 scope) đã có nhưng chỉ face thực thi** — nối gate cho livestream/media/tracker; và chuẩn hoá **scope theo quan hệ (row-level)** parent↔con / HDV↔đoàn (gom GAP-30/40/41/43/46/47/48) | **Cao (gốc rễ)** | L6 Đ.11,20,26 |



---

## Nhật ký cập nhật

| Ngày | Phiên bản | Nội dung |
|---|---|---|
| 2026-07-31 | v0.1 | Khởi tạo tài liệu; đối chiếu 3 module: Destination, Activity, Tour Package. |
| 2026-07-31 | v0.2 | Thêm PHẦN 4 — Booking/Hợp đồng lữ hành (đối chiếu theo LUỒNG: đề xuất, duyệt-trước-ký, snapshot điều khoản, bảo hiểm). Trích dẫn Điều 39/37 Luật Du lịch, Luật BVQLNTD 2023, Luật GDĐT 2023 đã **xác thực qua web** (kèm URL). Bổ sung văn bản L12–L15; GAP-08→11. |
| 2026-07-31 | v0.3 | Mở PHẦN 5 — Prep/Operation Plan, chia 6 tiểu phần (5A–5F). Viết **5A Roster** (dữ liệu trẻ em: mã hoá AES-GCM/masking/hash, retention/anonymize; đối chiếu NĐ 13/2023 Đ.2/17/20, Luật Trẻ em Đ.21, NĐ 56/2017 Đ.33/36, Luật ATTT mạng — **xác thực qua web**). Kỹ thuật rất mạnh nhưng **thiếu cơ sở pháp lý/đồng ý cha mẹ**. GAP-12→14. |
| 2026-07-31 | v0.4 | Viết **5B Bảo hiểm** (luồng upload→TM verify→VERIFIED, gate G16). Đối chiếu Đ.37.1.đ/39.3.e. Phát hiện **G16 mặc định TẮT** → phải bật; và chỉ kiểm "có file" chưa kiểm nội dung phủ. GAP-15,16. |
| 2026-07-31 | v0.5 | Viết **5C Phân xe & giám sát** (gate G11-group/vehicle/guide). Bổ sung văn bản **L16 — Luật TTATGTĐB 2024 Điều 46** (xe chở HS: người quản lý, chống bỏ quên, niên hạn, dây an toàn) + Luật DL Đ.45 — **xác thực qua web**. GAP-17→19 (kiểm tra xuống xe, tỷ lệ giám sát, an toàn kỹ thuật xe). |
| 2026-07-31 | v0.6 | Viết **5D Nguồn lực** (registry HDV/xe/tài xế/tracker). Đối chiếu Đ.58 Luật DL (thẻ HDV 5 năm) + Luật TTATGTĐB 2024 (GPLX D2/D, tuổi tài xế) — **xác thực qua web**. Phát hiện tài xế chỉ có tên+SĐT, HDV không kiểm hạn thẻ, thiếu kiểm trùng lịch. GAP-20→22. |
| 2026-07-31 | v0.7 | Viết **5E Checklist & cổng sẵn sàng** (state machine maker-checker, LOCK bắt buộc ready-check, AuditLog). Điểm mạnh: cổng READY cứng khớp ISO 21101 + Đ.46 "quy trình an toàn". Khoảng trống: cổng chỉ mạnh theo gate bật; thiếu checklist an toàn tối thiểu & kế hoạch khẩn cấp. GAP-23,24. |
| 2026-07-31 | v0.8 | **Sau góp ý rà soát:** tách thêm **5F Lịch trình vận hành** (checkpoint fine-tune, `operation_plan_items` ATTENDANCE/LIVESTREAM `required`, trả lời "ai làm lịch trình" — lữ hành làm mẫu, nhà trường chủ trì kế hoạch giáo dục) và **5G Nội dung & hậu cần** (bữa ăn/quà/vé — an toàn thực phẩm L17/L18, gate dị ứng G17, không có hồ sơ nhà ăn). Bổ sung L17/L18; GAP-25→28. |
| 2026-07-31 | v0.9 | Viết **5H Tracking policy** — hoàn tất Prep (8/8). Phát hiện: tracker hỗ trợ theo-xe & theo-từng-HS; telemetry chống giả mạo (hash); **11 controller tracking không có @PreAuthorize** (xác minh gấp); thiếu consent/retention vị trí trẻ. GAP-29→31. |
| 2026-07-31 | v0.10 | Mở **PHẦN 6 — Giai đoạn vận hành**, chia 6 tiểu mục (6A–6F). Viết **6B Điểm danh khuôn mặt/sinh trắc** (embedding 512-d pgvector, **cổng đồng ý F3** — điểm sáng tương phản §5A). Đối chiếu NĐ 13/2023 Đ.2/11/20/26–27/3/9/16. GAP-32→34. |
| 2026-07-31 | v0.11 | Viết **6A Thực thi lịch trình** (START/COMPLETE/tick). Phát hiện: START/COMPLETE không phát event → **tracking không auto start/stop** (thu thập vượt mục đích); checkpoint không có tick sĩ số; COMPLETE cho override mục bắt buộc; HDV chưa điều hành được (chỉ operator/TM). GAP-35→38. |
| 2026-07-31 | v0.12 | Viết **6C Tracking thời gian thực & phụ huynh**. **Xác minh GAP-29:** tracking CÓ URL-based security (HMAC/ticket/authority) nhưng `/locations`/`/route`/`/policy` chỉ `authenticated()`; **cấp vé realtime không kiểm quan hệ requester↔plan** (IDOR vị trí trẻ). Vé SSE TTL 60s/1-lần = tốt. GAP-39,40; cập nhật GAP-29. |
| 2026-07-31 | v0.13 | Viết **6D Livestream**. Điểm sáng: HDV chỉ phát xe mình (`assertCanStartGuide`), phụ huynh xem theo parent-link+scope (tương phản 6C). **Khoảng trống lớn: consent gate ĐÃ GỠ** → phát hình ảnh trẻ không đồng ý cha mẹ (NĐ 56/2017 Đ.36); replay S3 không có chính sách xoá. GAP-41,42. Thêm ghi chú thiết kế (MXH vs KTBMS) + L19/L20. |
| 2026-07-31 | v0.14 | Viết **6E Incident**. Điểm mạnh: bản ghi bất biến (BR-58), evidence append-only, LOST_STUDENT auto-snapshot vị trí (Đ.17 NĐ13 vì tính mạng trẻ), offline. Khoảng trống: **BR-59 parent-link check còn TODO** → phụ huynh xem sự cố trẻ khác; retention evidence. GAP-43,44. |
| 2026-07-31 | v0.15 | Viết **6F Notification** (cross-cutting — ghi chú tách §7 sau) + **6G Media** (upload→moderation→face-grouping→phụ huynh xem ảnh con). Media: moderation là điểm cộng nhưng thiếu consent ảnh trẻ + consent sinh trắc riêng + xác minh parent-link + retention. **Hoàn tất PHẦN 6 (6A–6G).** GAP-45→49. |
| 2026-07-31 | **v1.0** | Viết **PHẦN 7 Auth** (OTP/rate-limit/BCrypt/JWT mạnh; **consent F3 4 scope** đã có nhưng chỉ face thực thi; authority≠scope-hàng) + **PHẦN 8 Kết luận** (3 chủ đề hệ thống + ưu tiên). GAP-50 gốc rễ. Dọn header. **Hoàn tất bản đối chiếu đầy đủ vòng đời.** |
| 2026-07-31 | **v1.1** | **Rà soát độ mới văn bản (web-verify):** phát hiện **NĐ 13/2023 (L6) đã bị thay** từ 01/01/2026 bởi **Luật 91/2025/QH15 (L21) + NĐ 356/2025 (L22)**. Thêm L21/L22, đánh dấu L6 hết hiệu lực, cập nhật L1/L4, và thêm hộp **"Cập nhật độ mới văn bản"** (nguyên tắc giữ nguyên, số điều cần ánh xạ; Điều 2 Luật mới xác định sinh trắc/vị trí/sức khỏe là nhạy cảm — củng cố §6B/5H/6C). |