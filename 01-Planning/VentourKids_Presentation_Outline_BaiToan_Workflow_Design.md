# VentourKids — Outline thuyết trình trước Demo

**Mục tiêu:** 15–20 phút (bài toán → workflow → thiết kế tổng quan) để thầy cô hiểu mạch, rồi chuyển demo sản phẩm.  
**Độ dài đề xuất:** ~18 phút nói + chuyển người gọn.  
**Số slide:** 16 (+ 1 title / 1 Q&A tùy chọn).

---

## Phân công nói (5 người)

| Role | Người (điền tên) | Phần phụ trách |
|------|------------------|----------------|
| **A – Problem Lead** | ________________ | Mở đầu, bài toán, định vị |
| **B – Workflow Lead** | ________________ | Vòng đời tour + 2–3 luồng chính |
| **C – Design Lead** | ________________ | Actors, kiến trúc, screen map, cầu nối demo |
| **D – Demo Operator** | ________________ | Điều khiển web/mobile khi demo |
| **E – Demo Narrator** | ________________ | Narrate demo + hỗ trợ Q&A kỹ thuật |

> Phần trước demo: A → B → C. Phần demo: D điều khiển, E nói. A/B/C hỗ trợ trả lời đúng phần mình.

---

## Timeline tổng (~18 phút)

| Block | Người | Thời gian |
|-------|-------|-----------|
| Title + bài toán | A | 0:00 – 5:30 |
| Main workflow | B | 5:30 – 12:30 |
| Thiết kế tổng quan + bridge demo | C | 12:30 – 18:00 |
| Demo sản phẩm | D + E | (phần sau, ngoài block này) |

---

## SLIDE-BY-SLIDE

### Slide 0 — Title
**Trên slide**
- VentourKids — Kids' Tour Booking and Monitoring System (KTBMS)
- Capstone SEP490 — Group 70
- Buổi thuyết trình: Bài toán · Workflow · Thiết kế · Demo

**Nói (~30s) — A**
- Giới thiệu nhóm, tên đề tài, cấu trúc buổi: hiểu bài toán → luồng chính → thiết kế bao quát → demo theo đúng luồng đó.

---

### Slide 1 — Agenda
**Trên slide**
1. Bài toán & định vị sản phẩm  
2. Main workflow (vòng đời tour)  
3. Thiết kế tổng quan (roles, architecture, màn hình)  
4. Demo theo luồng đã trình bày  

**Nói (~30s) — A**
- Nhấn: phần thiết kế chỉ ở mức giúp hiểu demo, không đi sâu class/API.

---

## BLOCK 1 — BÀI TOÁN (A, ~5 phút)

### Slide 2 — Bối cảnh
**Trên slide**
- Hoạt động trải nghiệm / tour học sinh ngày càng phổ biến  
- Vận hành phức tạp: nhiều lớp · nhiều xe · nhiều điểm đến · nhiều bên tham gia  
- Kỳ vọng tăng: trường chịu trách nhiệm an toàn, phụ huynh muốn minh bạch real-time  

**Nói (~1 phút) — A**
- Không mở bằng công nghệ. Mở bằng áp lực vận hành thật của trường và đơn vị tổ chức tour.

---

### Slide 3 — Hiện trạng vận hành (AS-IS)
**Trên slide**
- Công cụ rời rạc: Excel, giấy tờ, Zalo, gọi điện  
- Thông tin không đồng bộ giữa Trường – DN tour – Phụ huynh – Guide  
- Khi có sự cố: khó trả lời nhanh “trẻ ở đâu / điểm danh lần cuối / đã báo ai”  

**Nói (~1 phút) — A**
- Pain chính là **điểm mù thông tin**, không chỉ là “chưa có app”.

---

### Slide 4 — Pain theo 3 bên
**Trên slide (3 cột)**

| Nhà trường | Doanh nghiệp tour | Phụ huynh |
|------------|-------------------|-----------|
| Trách nhiệm an toàn & hồ sơ | Khó scale khi nhiều tour đồng thời | Thiếu kênh chính thống |
| Khó kiểm soát checklist trước xuất phát | Sai sót điểm danh / đổi xe / đổi nhóm | Muốn biết: lên xe? tới nơi? có sự cố? |
| Khó chứng minh quy trình khi sự cố | CSKH thủ công qua Zalo | Cần yên tâm có kiểm chứng, không cần GPS từng giây |

**Nói (~1.5 phút) — A**
- Chốt: phụ huynh cần **sự yên tâm có kiểm chứng**, DN/trường cần **single source of truth**.

---

### Slide 5 — Vấn đề cốt lõi + định vị
**Trên slide**
- **Vấn đề cốt lõi:** Thiếu một hệ thống thống nhất để quản lý an toàn, điểm danh, lịch trình, truyền thông và truy vết trách nhiệm trong tour học sinh.  
- **VentourKids không phải:** app theo dõi GPS từng trẻ 24/7  
- **VentourKids là:** nền tảng B2B/B2B2C — booking → vận hành → giám sát hybrid → truyền thông phụ huynh  

**Nói (~1 phút) — A**
- Chốt câu định vị trước khi B sang workflow.  
- Gợi ý câu kết block: *“Vậy hệ thống cần bao phủ cả vòng đời tour — không chỉ lúc đặt chỗ.”*

---

## BLOCK 2 — MAIN WORKFLOW (B, ~7 phút)

### Slide 6 — Vòng đời tour (END-TO-END)
**Trên slide (pipeline ngang)**

```text
1. Booking & Contract
2. Roster · Consent · Face (prep)
3. Operation Prep → READY
4. Tour Execution (live)
5. End · Report · Retention
```

**Actors gọi tên nhanh:** School Rep · Sales · Tour Manager/Operator · Guide · Parent · Teacher  

**Nói (~1.5 phút) — B**
- Đây là “bản đồ” cả hệ thống. Demo sau sẽ neo vào bước 3–4 (và có thể 1 nếu có thời gian).  
- Mỗi giai đoạn có cổng kiểm soát (đặc biệt READY trước khi chạy tour).

---

### Slide 7 — Flow 1: Booking → Contract (BF-01) — tóm tắt
**Trên slide**
1. School Rep tạo yêu cầu đặt tour  
2. Sales tư vấn / proposal  
3. Trường chấp nhận → hợp đồng  
4. Upload roster học sinh + trạng thái ủy quyền/consent  

**Nói (~1 phút) — B**
- Chỉ cần thầy cô hiểu “tour hợp lệ mới vào chuẩn bị vận hành”.  
- Nếu demo không có booking: nói “phần này đã seed sẵn để demo execution”.

---

### Slide 8 — Flow 2: Prep → READY (BF-02) — hard gate
**Trên slide**
- Operator phân bổ: xe · guide · checkpoint · tracker (nếu cần)  
- Checklist an toàn / sẵn sàng vận hành  
- **Hard gate:** chưa READY → chưa cho START tour  

**Nói (~1 phút) — B**
- Đây là điểm thiết kế quan trọng: hệ thống hỗ trợ kỷ luật vận hành, không chỉ lưu dữ liệu.

---

### Slide 9 — Flow 3: Tour Execution (BF-03) — LUỒNG DEMO CHÍNH
**Trên slide (swimlane rút gọn)**

| Guide / Field | System | Parent |
|---------------|--------|--------|
| START tour | Bật tracking xe, timeline | Nhận thông báo trạng thái |
| Điểm danh (face / manual) theo checkpoint | Ghi attendance + audit | Thấy con đã điểm danh (nếu được phép) |
| Cập nhật hoạt động / media / livestream | Lưu & phân quyền xem | Xem tiến trình, media, live/replay |
| END tour | Dừng tracking, retention | Tóm tắt chuyến đi |

**Nói (~2 phút) — B**
- Đây là trái tim sản phẩm.  
- Mô hình giám sát: **GPS/LBS theo xe (mặc định)** + **điểm danh checkpoint** + **tracker cá nhân chỉ khi cần giám sát cao**.  
- Parent không thấy dữ liệu trẻ khác.

---

### Slide 10 — Flow phụ trợ sẽ chạm trong demo (chọn 1–2)
**Trên slide**
- **Incident / Emergency (BF-06):** Guide báo cáo → thông báo đúng người → lưu vết xử lý  
- **Media / Livestream / Replay:** Upload hoặc live có kiểm soát quyền xem; phụ huynh xem lại sau tour  
- **Consent / child data (nhắc nhẹ):** dữ liệu nhạy cảm (face, vị trí, sức khỏe) có vòng đời & phạm vi xem  

**Nói (~1.5 phút) — B**
- Không đọc hết. Chỉ nói: *“Trong demo chúng tôi sẽ đi theo Execution, và chạm Incident hoặc Livestream/Replay để thấy vòng an toàn–minh bạch.”*

---

## BLOCK 3 — THIẾT KẾ TỔNG QUAN (C, ~5 phút)

### Slide 11 — Actors & giá trị
**Trên slide (bảng ngắn)**

| Actor | Việc chính trên hệ thống |
|-------|--------------------------|
| School Rep | Đặt tour, roster, theo dõi tour trường |
| Parent | Theo dõi con, thông báo, media/live (đúng quyền) |
| Tour Guide | Điểm danh, cập nhật hiện trường, sự cố |
| Operator / Tour Manager | Lập kế hoạch, READY, giám sát vận hành |
| Sales / Admin | Proposal–hợp đồng / tài khoản–phân quyền |

**Nói (~1 phút) — C**
- Mỗi role một job; demo sẽ chuyển đúng dual-client: Web (ops/parent portal) + Mobile (parent/guide).

---

### Slide 12 — Architecture (1 slide)
**Trên slide**
- **Clients:** Web (React) · Mobile (Flutter)  
- **Backend:** Spring Boot API · PostgreSQL · Redis  
- **Tích hợp chính:** MQTT/GPS · LiveKit · Face attendance · FCM · S3 · Map  

**Nói (~1 phút) — C**
- Mục tiêu slide: thầy cô thấy đây là hệ thống tích hợp vận hành thật, không phải CRUD đơn.  
- Không giải thích từng service trừ khi bị hỏi.

---

### Slide 13 — Quyết định thiết kế then chốt (trước demo)
**Trên slide**
1. **Hybrid monitoring:** xe + checkpoint attendance + tracker chọn lọc  
2. **Role-based + row-level scope:** parent chỉ thấy con; guide chỉ nhóm được giao  
3. **Operational gates:** READY trước START; audit khi điểm danh / sự cố / kết thúc  
4. **Sensitive data lifecycle:** bật theo tour, tắt/retention sau END  

**Nói (~1.5 phút) — C**
- Đây là “vì sao demo nhìn như vậy”.  
- Liên hệ pháp lý/an toàn chỉ 1 câu: trẻ em là nhóm nhạy cảm → thiết kế theo phạm vi & trách nhiệm, không theo dõi tối đa.

---

### Slide 14 — Screen map = lộ trình demo
**Trên slide**
**Demo path đề xuất**
1. **Ops/Guide:** Tour đang chạy → điểm danh / trạng thái checkpoint  
2. **Parent mobile/web:** Dashboard tour active → tiến trình / thông báo  
3. **Livestream hoặc Replay:** xem trực tiếp / xem lại đúng quyền  
4. *(Optional)* **Incident:** tạo sự cố → thấy thông báo / trạng thái xử lý  

**Nói (~1 phút) — C**
- Chỉ rõ: “Thầy cô sẽ thấy đúng các màn thuộc Execution + Parent visibility.”  
- Nhờ D/E sẵn sàng chuyển app.

---

### Slide 15 — Bridge to Demo
**Trên slide**
- Đã nắm: **bài toán → vòng đời → cổng READY → execution hybrid → parent visibility**  
- Tiếp theo: **Demo live theo screen map**  
- Tài khoản/role dùng demo: Parent · Guide · (Operator nếu cần)  

**Nói (~30–45s) — C**
- Chuyển micro cho E (narrator) / D (operator).  
- Câu chốt: *“Phần demo sẽ chứng minh các điểm mù thông tin ban đầu đã được khép lại như thế nào.”*

---

## GỢI Ý KỊCH BẢN DEMO (D + E) — ngoài 18 phút

Giữ **8–12 phút**, đúng 1 câu chuyện:

1. **E:** Nhắc lại đang ở giai đoạn Execution.  
2. **D:** Mở Guide — tour ACTIVE — điểm danh 1 checkpoint.  
3. **D:** Chuyển Parent — thấy cập nhật / trạng thái con.  
4. **D:** Mở Live hoặc Replay (đúng tour).  
5. **Optional:** Guide tạo incident ngắn → Parent/Operator nhận tín hiệu.  
6. **E:** Chốt 3 ý: đồng bộ đa bên · giám sát thực tế · truy vết được.

**Nguyên tắc demo**
- Seed data sẵn; tránh tạo booking dài trên sân khấu.  
- Có backup video/screenshot nếu mạng/LiveKit lỗi.  
- Mỗi bước E nói *“điều này giải quyết pain X ở slide 4”*.

---

## SLIDE PHỤ (nếu bị hỏi / dư thời gian)

### Appendix A — Đối thủ ngắn
- Apperone / Sentryp / TripPA: đã có school-trip safety trên thế giới  
- Gap VN: gắn trường–DN tour, Zalo/giấy ủy quyền, mô hình tracking thực tế chi phí thấp hơn “GPS từng trẻ”

### Appendix B — Ngoài scope MVP (1 dòng)
- Không thay thế giám sát người thật của giáo viên/guide  
- Không cam kết theo dõi vị trí cá nhân mọi học sinh mọi lúc  

---

## Checklist tổng duyệt trước giờ thuyết trình

- [ ] Điền tên A/B/C/D/E  
- [ ] Chọn chắc demo path: Execution + Parent + (Live/Replay hoặc Incident)  
- [ ] Slide 6 và 14 in hoặc để speaker view — hay bị hỏi lại  
- [ ] Mỗi người biết câu chốt 15 giây của block mình  
- [ ] Không đưa ERD / sequence dày vào bộ slide chính  
- [ ] Rehearsal chuyển người < 5 giây/lần  

---

## Câu chốt gợi ý theo người

- **A:** “Bài toán không phải thiếu app đặt tour, mà thiếu nguồn sự thật duy nhất cho an toàn và vận hành tour học sinh.”  
- **B:** “VentourKids bao phủ cả vòng đời; trái tim là Execution với giám sát hybrid và cổng READY.”  
- **C:** “Thiết kế bám role, phạm vi dữ liệu trẻ em, và màn hình demo sắp xem đúng các quyết định đó.”  
- **E (sau demo):** “Các điểm mù Excel/Zalo đã được khép bằng điểm danh–trạng thái–thông báo–truy vết trên cùng một hệ thống.”
