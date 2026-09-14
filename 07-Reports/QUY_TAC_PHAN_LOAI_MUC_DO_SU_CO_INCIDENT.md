# Quy tắc phân loại mức độ sự cố (Incident Severity)

**Ngày tạo:** 12/09/2026  
**Dự án:** VentourKids / KTBMS — SU26-SEP490-G70  
**Phạm vi:** Báo cáo sự cố hiện trường (UC-INC-01, UC-GUI-03, UC-EMG-01)  
**Mục đích:** Cung cấp business rule khách quan để HDV/GV/TM chọn `IncidentSeverity`, tránh đánh giá cảm tính.

> **Vấn đề cần giải:** Hệ thống đã có 4 mức độ (`LOW` / `MEDIUM` / `HIGH` / `CRITICAL`) và 7 loại sự cố, nhưng mới gán **mức mặc định theo loại**. Cùng một loại (ví dụ chấn thương) có thể là trầy gối hoặc nghi gãy xương — nếu không có tiêu chí, mỗi người chấm một kiểu.

---

## 1. Đối chiếu hiện trạng hệ thống

| Thành phần | Giá trị hiện có | Nơi hiện thực |
|---|---|---|
| Enum mức độ | `LOW`, `MEDIUM`, `HIGH`, `CRITICAL` | `IncidentSeverity.java`, `incident_severity.dart` |
| Enum loại | `MEDICAL`, `BEHAVIORAL`, `INJURY`, `LOST_STUDENT`, `DELAY`, `PROPERTY_DAMAGE`, `OTHER` | `IncidentType.java`, `incident_type.dart` |
| Mặc định theo loại | MEDICAL/INJURY → HIGH; BEHAVIORAL/PROPERTY_DAMAGE → MEDIUM; DELAY/OTHER → LOW | `IncidentSeverity.defaultForType` |
| Form tạo thường | Chỉ chọn LOW / MEDIUM / HIGH; không chọn CRITICAL | Mobile `CreateIncidentScreen` |
| Mất học sinh | Luôn `LOST_STUDENT` + `CRITICAL` | `POST /incidents/missing-student` |
| Leo thang | Chỉ được tăng mức; giảm phải có lý do TM | BR-101, `IncidentReviewServiceImpl.escalateIncident` |
| Auto-escalate | OPEN quá 30 phút chưa acknowledge → tăng 1 bậc | BR-102, `autoEscalateStaleIncidents` |
| Thông báo | Priority map: CRITICAL→CRITICAL, HIGH→HIGH, MEDIUM→NORMAL, LOW→LOW | `IncidentNotificationListener.mapPriority` |

Mức mặc định theo loại **chỉ là gợi ý lúc chọn loại**. HDV/GV vẫn phải điều chỉnh theo quy tắc ở mục 3–5.

---

## 2. Hai trục không được lẫn

| Trục | Trường hệ thống | Ý nghĩa | Ví dụ |
|---|---|---|---|
| **Loại** | `incidentType` | Sự việc là gì | Y tế, chấn thương, hành vi, trễ lịch, hư tài sản |
| **Mức độ** | `severity` | Cần can thiệp đến đâu | 1 HS đau đầu vs cả đoàn phải vào viện |

Loại **không** quyết định mức độ. Cùng loại `INJURY` có thể là LOW hoặc HIGH tùy tác động quan sát được.

---

## 3. Định nghĩa vận hành từng mức độ

Chấm mức độ = trả lời: *ai phải vào cuộc, trong bao lâu, có cần lực lượng ngoài đoàn không.*

| Mức | Nhãn UI | Định nghĩa vận hành | Ai xử lý | Phụ huynh |
|---|---|---|---|---|
| `LOW` | Thấp | Xử lý tại chỗ, không lệch tour, không rủi ro an toàn tiếp diễn | HDV + GV | Chỉ báo nếu có HS liên quan |
| `MEDIUM` | Trung bình | Cần TM biết và điều phối; có thể lệch 1 chặng; cần theo dõi | HDV/GV + TM | Báo nếu có HS liên quan |
| `HIGH` | Cao | An toàn HS bị đe dọa hoặc tour không thể tiếp tục bình thường; có thể cần viện / công an / đón HS về | TM vào cuộc ngay | Ưu tiên cao |
| `CRITICAL` | Khẩn cấp | Tính mạng / mất tích HS. **HDV không chọn mức này trên form thường** | Toàn bộ kênh khẩn | Ưu tiên khẩn |

### Ràng buộc hệ thống (không được phá)

1. `CRITICAL` trên `POST /incidents` **bị khóa**. Mất HS đi luồng `POST /incidents/missing-student`.
2. Sự cố đe dọa tính mạng **không phải mất HS** (dị ứng nặng, co giật, chấn thương đầu): HDV chọn **HIGH** (mức cao nhất trên form) và gọi TM ngay. TM được leo thang lên `CRITICAL`.
3. Severity chỉ **tăng** trong vòng đời (BR-101). Giảm chỉ khi TM ghi lý do.
4. Sự cố `OPEN` quá **30 phút** chưa tiếp nhận: hệ thống tự tăng 1 bậc (BR-102): LOW → MEDIUM → HIGH → CRITICAL.

---

## 4. Quy tắc chấm: 5 câu hỏi, lấy mức cao nhất

Không trung bình. Không “cảm thấy không nghiêm trọng”.

**Severity = max(A, B, C, D, E)**

Khi phân vân giữa 2 mức → chọn mức **cao hơn** (đối tượng là trẻ em).

### A. An toàn người (học sinh / GV / HDV)

| Quan sát | Mức tối thiểu |
|---|---|
| Khó chịu nhẹ, sơ cứu xong, tiếp tục tour | LOW |
| Cần theo dõi, nghỉ 1 chặng, thuốc/sơ cứu nâng cao, hồ sơ y tế MEDIUM | MEDIUM |
| Cần cơ sở y tế, chấn thương đầu, chảy máu nhiều, dị ứng nặng, EpiPen / hồ sơ y tế CRITICAL, không thể tiếp tục tour | HIGH |
| Mất liên lạc / không xác định được vị trí HS | CRITICAL (luồng mất HS) |

### B. Phạm vi

| Quan sát | Mức tối thiểu |
|---|---|
| 1 HS, không lan nhóm | LOW |
| 1 nhóm / 1 xe | MEDIUM |
| Cả đoàn, nhiều xe, hoặc nhiều HS cùng lúc | HIGH |

### C. Khả năng xử lý tại chỗ

| Quan sát | Mức tối thiểu |
|---|---|
| HDV + GV tự xử, không cần TM quyết | LOW |
| Cần TM duyệt / đổi lịch / gọi trường | MEDIUM |
| Cần bệnh viện, công an, cứu hộ, phụ huynh đón gấp, hoặc TM phải có mặt chỉ đạo | HIGH |

### D. Lịch trình

| Quan sát | Mức tối thiểu |
|---|---|
| Trễ dưới 15 phút, không mất điểm | LOW |
| Mất / dời 1 điểm, ăn trễ, cần chỉnh itinerary | MEDIUM |
| Xe không chạy được, hủy điểm chính, kẹt ngoài trời kéo dài, không về đúng cửa sổ an toàn (đêm muộn / thời tiết xấu) | HIGH |

### E. Cần báo phụ huynh / nhà trường ngay

| Quan sát | Mức tối thiểu |
|---|---|
| Không, hoặc chỉ ghi nhận nội bộ | LOW |
| Cần báo sau khi đã ổn định | MEDIUM |
| Phải báo ngay (y tế, bạo lực, đón về, mất HS) | HIGH (mất HS → CRITICAL) |

---

## 5. Bảng ví dụ theo loại sự cố

Mức mặc định trong ngoặc là gợi ý hệ thống khi HDV chọn loại. Người báo cáo **được hạ hoặc nâng** theo 5 câu A–E.

### 5.1. Y tế — `MEDICAL` (mặc định HIGH)

| Mức | Được chọn khi | Ví dụ |
|---|---|---|
| LOW | Triệu chứng nhẹ, hết sau sơ cứu, HS vui vẻ tiếp tục | Đau bụng nhẹ sau ăn; say xe nôn 1 lần rồi ổn; sốt nhẹ dưới 38°C không mệt |
| MEDIUM | Cần theo dõi / thuốc / nghỉ chặng; HS còn tham gia được | Sốt 38–39°C; hen nhẹ có thuốc mang theo và đáp ứng; đau đầu kéo dài |
| HIGH | Cần cơ sở y tế hoặc không tiếp tục tour được | Co giật; khó thở không đỡ; dị ứng nặng; sốt cao + li bì; đau ngực; tiểu đường mất kiểm soát |

### 5.2. Chấn thương — `INJURY` (mặc định HIGH)

| Mức | Được chọn khi | Ví dụ |
|---|---|---|
| LOW | Xây xát / bầm nhẹ, sơ cứu xong, đi lại bình thường | Trượt ngã trầy gối; bầm tay |
| MEDIUM | Sưng, hạn chế vận động, cần đá lạnh/băng, theo dõi | Bong gân cổ chân; cắt nông cần băng nhiều lớp |
| HIGH | Chấn thương đầu, gãy/trật, chảy máu không cầm, mất ý thức thoáng qua | Đập đầu; nghi gãy xương; vết thương sâu |

Ví dụ áp dụng công thức: 1 HS ngã, trầy gối, đi tiếp được → loại `INJURY` (mặc định HIGH) nhưng A=LOW, B=LOW, C=LOW, D=LOW, E=LOW → **hạ xuống LOW**. Cùng loại nhưng nghi chấn thương đầu → giữ **HIGH**.

### 5.3. Hành vi — `BEHAVIORAL` (mặc định MEDIUM)

| Mức | Được chọn khi | Ví dụ |
|---|---|---|
| LOW | Nhắc nhở là xong, không ảnh hưởng nhóm | Cãi nhau nhỏ; không tuân thủ 1 lần |
| MEDIUM | Gây rối nhóm, phải tách HS, GV can thiệp liên tục | Đánh nhau không thương tích; bỏ nhóm nhưng **đã tìm thấy ngay trong tầm mắt** |
| HIGH | Bạo lực có thương tích, tự hại, đe dọa, cần đón về / công an | Đánh đến chảy máu; dọa bỏ chạy khỏi khu vực an toàn |

Nếu **không xác định được vị trí HS** → dừng form thường, mở luồng mất học sinh (`CRITICAL`). Không ghi “hành vi HIGH”.

### 5.4. Trễ lịch — `DELAY` (mặc định LOW)

| Mức | Được chọn khi | Ví dụ |
|---|---|---|
| LOW | Trễ ngắn, bù được | Kẹt xe 10–15 phút |
| MEDIUM | Mất/dời 1 điểm, cần TM chỉnh giờ | Ăn trưa trễ 45 phút; bỏ 1 điểm phụ |
| HIGH | Mất khả năng di chuyển hoặc cửa sổ an toàn | Xe hỏng giữa đường; tài xế không tiếp tục được; đoàn kẹt tối muộn |

### 5.5. Hư tài sản — `PROPERTY_DAMAGE` (mặc định MEDIUM)

| Mức | Được chọn khi | Ví dụ |
|---|---|---|
| LOW | Hư nhỏ, không ảnh hưởng an toàn/lịch | Ghế xe rách; đồ dùng cá nhân vỡ |
| MEDIUM | Thiệt hại rõ, cần bồi thường / báo đối tác | Kính xe nứt; thiết bị thuê hỏng |
| HIGH | Ảnh hưởng an toàn hoặc không vận hành tiếp được | Nổ lốp / hỏng phanh; cháy thiết bị; cửa xe không đóng |

### 5.6. Khác — `OTHER` (mặc định LOW)

Dùng 5 câu hỏi A–E. Không nhét vào `OTHER` nếu đã khớp Y tế / Chấn thương / Hành vi / Trễ / Hư tài sản / Mất HS.

### 5.7. Mất học sinh — `LOST_STUDENT` (luôn CRITICAL)

Không phân LOW–HIGH. Điều kiện kích hoạt luồng khẩn:

- Điểm danh thiếu HS **và** không nhìn thấy trong phạm vi kiểm soát; hoặc
- HS tách đoàn / ra khỏi khu vực an toàn và **không xác định được vị trí**.

Luôn `CRITICAL`. Không chờ “cảm thấy nghiêm trọng”.

---

## 6. Quy trình báo cáo (HDV / GV)

```text
1. Chọn ĐÚNG loại (bản chất sự việc)
2. Hệ thống gợi ý mức mặc định theo loại
3. Trả lời 5 câu A–E bằng quan sát
   (thương tích? mấy HS? tự xử được? lệch tour? báo PH ngay?)
4. Lấy mức cao nhất; phân vân thì chọn cao hơn
5. Nếu không tìm thấy HS → hủy form thường, vào luồng mất học sinh
6. Mức Khẩn cấp: không tự chọn trên form thường;
   TM leo thang hoặc hệ thống auto-escalate (BR-102)
```

```mermaid
flowchart TD
  start[Xảy ra sự việc] --> lost{Tìm thấy HS?}
  lost -->|Không| missing[Luồng mất học sinh<br/>LOST_STUDENT + CRITICAL]
  lost -->|Có / không liên quan HS| type[Chọn IncidentType]
  type --> hint[Hệ thống gợi ý mức mặc định]
  hint --> score[Chấm max A B C D E]
  score --> doubt{Phân vân 2 mức?}
  doubt -->|Có| up[Chọn mức cao hơn]
  doubt -->|Không| pick[Gán severity]
  up --> pick
  pick --> submit[POST /incidents]
```

---

## 7. Quy trình đánh giá lại (Tour Manager)

| Việc TM làm | Quy tắc |
|---|---|
| Acknowledge | Tiếp nhận sự cố; không hạ mức chỉ vì “đã ổn” |
| Escalate | Khi thông tin mới làm A–E tăng. Chỉ tăng (BR-101). HIGH → CRITICAL khi vào cấp cứu hoặc phát sinh mất HS |
| Resolve | Mọi mức đều resolve được khi có `resolutionNote` hợp lệ |
| Giảm mức | Chỉ khi chấm nhầm lúc đầu **và** có lý do ghi nhận |

---

## 8. Ma trận tóm tắt (dùng khi huấn luyện / nghiệm thu)

| Loại | LOW | MEDIUM | HIGH | CRITICAL |
|---|---|---|---|---|
| MEDICAL | Sơ cứu xong, tiếp tục tour | Theo dõi / nghỉ chặng | Cần viện hoặc không tiếp tục được | Không chọn trên form; TM escalate nếu đe dọa tính mạng |
| INJURY | Trầy/bầm, đi lại được | Bong gân / cắt nông cần theo dõi | Chấn thương đầu, nghi gãy, chảy máu không cầm | Như trên |
| BEHAVIORAL | Nhắc nhở xong | Gây rối nhóm, tách HS | Bạo lực / tự hại / cần đón về | Nếu mất vị trí HS → luồng mất HS |
| DELAY | Trễ dưới 15 phút | Mất/dời 1 điểm | Xe không chạy / cửa sổ an toàn | Auto-escalate nếu TM không tiếp nhận |
| PROPERTY_DAMAGE | Hư nhỏ | Bồi thường / báo đối tác | Ảnh hưởng an toàn vận hành | Auto-escalate nếu TM không tiếp nhận |
| OTHER | Theo A–E | Theo A–E | Theo A–E | Không chọn trên form |
| LOST_STUDENT | — | — | — | Bắt buộc, luồng riêng |

---

## 9. Truy vết

| ID | Vai trò trong tài liệu này |
|---|---|
| UC-INC-01 / UC-GUI-03 | Tạo sự cố hiện trường; áp dụng mục 5–6 |
| UC-INC-04 | TM escalate theo mục 7 |
| UC-EMG-01 | Mất học sinh = CRITICAL |
| BR-44 | Bắt buộc có type + severity khi tạo |
| BR-45 | Vòng đời OPEN → ACKNOWLEDGED → ESCALATED → RESOLVED → CLOSED |
| BR-101 | CRITICAL dành cho mất HS và sự cố đã leo thang; chỉ tăng mức |
| BR-102 | Auto-escalate sau 30 phút chưa acknowledge |
| BR-103 | Mất HS cảnh báo toàn nhóm ngay |
| FR-24 | Priority thông báo theo severity |

---

## 10. Ghi chú triển khai (ngoài phạm vi file này)

Tài liệu này là **quy tắc nghiệp vụ để đánh giá**. Chưa thay đổi code. Nếu đưa vào sản phẩm:

1. Ghi BR mới (ví dụ BR-110) vào `business-rule/business_rule.md`.
2. Hiện hint 5 câu A–E trên form tạo sự cố mobile khi HDV chọn mức độ.
3. Giữ nguyên default-by-type hiện có; không hard-lock severity theo type vì cùng loại có thể khác mức.
