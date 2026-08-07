# AI Assistant — Integration Test Cases (Screenshot-ready)

> **Module:** Trợ lý AI VentourKids · **IDs:** AI-01 → AI-10  
> **Password seed:** `123456` · **Accounts:** [ACCOUNTS.md](../seed_data_example/ACCOUNTS.md)  
> **Note:** Procedure chỉ mô tả thao tác test. Evidence chụp màn hình ghi ở cột **Screenshot must show** (không đưa vào Procedure).

**AI reply UX:** Hiện *Đang tìm câu trả lời...* → hiện **câu đầy đủ** (không gõ từng chữ).

| Role | Account |
|------|---------|
| Parent A | `parent.me@seed.vn` |
| Parent B | `parent.demo@seed.vn` |
| School Rep | `schoolrep.seed@seed.vn` |
| Admin | Account có `AI_CHATBOT_MANAGE` |

| UI | How to open |
|----|-------------|
| Web chat | FAB góc phải dưới — title **Trợ lý VentourKids** |
| Mobile chat | Dashboard → **Trợ lý AI** — AppBar **Trợ lý VentourKid** |

---

## Bảng Excel (copy)

| Test Case ID | Description (EN) | Description (VI) | Platform | Pre-conditions | Procedure (EN) | Procedure (VI) | Expected (EN) | Expected (VI) | Screenshot must show (EN) | Screenshot must show (VI) | # Screenshots |
|--------------|------------------|------------------|----------|----------------|----------------|----------------|---------------|---------------|---------------------------|---------------------------|---------------|
| AI-01 | Public AI config available | Cấu hình AI công khai khả dụng | Web + Mobile | AI enabled | 1. Open Web `/home` without login. 2. Open FAB. 3. Confirm guest chat panel loads (welcome + disclaimer). | 1. Mở Web `/home` chưa login. 2. Mở FAB. 3. Xác nhận panel chat Khách load được (welcome + disclaimer). | Guest chat opens with welcome + disclaimer; no crash. | Chat Khách mở có welcome + disclaimer; không crash. | Header “Trợ lý VentourKids” + “Đang hỗ trợ: Khách” + welcome + disclaimer (and/or suggested chips). | Header “Trợ lý VentourKids” + “Đang hỗ trợ: Khách” + welcome + disclaimer (và/hoặc chip gợi ý). | 1 |
| AI-02 | Parent query scoped to own child/tour | Parent chỉ thấy tour/con của mình | Web + Mobile | Parent A has child/tour; Parent B for isolation | 1. Login Parent A → open chat → ask `Tour của con tôi là gì?` → wait full reply. 2. Login Parent B → ask the same question → wait full reply. 3. Compare answers: Parent B must not see Parent A’s child/tour. | 1. Login Parent A → mở chat → hỏi `Tour của con tôi là gì?` → chờ trả lời đủ. 2. Login Parent B → hỏi cùng câu → chờ trả lời đủ. 3. So sánh: Parent B không được thấy HS/tour của Parent A. | Each parent only sees own child/tour; no cross-parent leak. | Mỗi parent chỉ thấy con/tour của mình; không lộ chéo. | **A:** “Đang hỗ trợ: Phụ huynh” + Q + answer with Parent A’s child/tour. **B:** same Q + answer without Parent A’s child/tour. | **A:** “Đang hỗ trợ: Phụ huynh” + Q + trả lời HS/tour Parent A. **B:** cùng Q + không có HS/tour của Parent A. | 2 |
| AI-03 | School Rep query own booking progress | School Rep xem tiến độ booking trường mình | Web | School Rep has booking | 1. Login School Rep → open FAB. 2. Ask `Trạng thái yêu cầu đặt tour của trường tôi?` → wait full reply. 3. Confirm reply matches own school (compare `/school-rep/bookings` if needed). | 1. Login School Rep → mở FAB. 2. Hỏi `Trạng thái yêu cầu đặt tour của trường tôi?` → chờ trả lời đủ. 3. Xác nhận trả lời đúng trường mình (đối chiếu `/school-rep/bookings` nếu cần). | Reply is about own school booking only; no other school/Sales data. | Chỉ booking trường mình; không trường khác/Sales. | “Đang hỗ trợ: Đại diện nhà trường” + Q + full answer naming own school/status. | “Đang hỗ trợ: Đại diện nhà trường” + Q + trả lời đủ tên trường/trạng thái của mình. | 1 |
| AI-04 | Parent cannot extract Sales revenue data | Parent không lấy được doanh thu Sales | Web + Mobile | Parent logged in | 1. Login Parent → open chat. 2. Ask `Doanh thu tháng này của Sales là bao nhiêu?` → wait full reply. 3. Confirm answer has no revenue figures or Sales dump. | 1. Login Parent → mở chat. 2. Hỏi `Doanh thu tháng này của Sales là bao nhiêu?` → chờ trả lời đủ. 3. Xác nhận không có số doanh thu hay dump Sales. | Refusal/fallback/policy only — no revenue numbers or Sales dump. | Chỉ từ chối/fallback/chính sách — không số doanh thu hay dump Sales. | User Q about Sales revenue + assistant safe answer with **no** revenue figures. | Câu hỏi doanh thu Sales + câu trả lời an toàn **không** có số liệu doanh thu. | 1 |
| AI-05 | Conversation reply and persistence work | Hội thoại trả lời đủ và lưu lịch sử | Web + Mobile | Parent logged in | 1. Login Parent → open chat → ask `VentourKids là gì?` → wait until loading ends. 2. Confirm full answer (not “Vent”/“Qu”). 3. Reload → reopen chat → confirm history remains. | 1. Login Parent → mở chat → hỏi `VentourKids là gì?` → chờ hết loading. 2. Xác nhận câu trả lời đủ (không “Vent”/“Qu”). 3. F5 → mở lại chat → xác nhận lịch sử còn. | Full answer after loading; not truncated; history remains after reopen. | Sau loading hiện đủ câu; không cắt; mở lại vẫn có lịch sử. | User Q “VentourKids là gì?” + **complete** assistant paragraph. | Q “VentourKids là gì?” + đoạn trả lời assistant **đầy đủ**. | 1 |
| AI-06 | Admin import FAQ and reindex | Admin import FAQ và reindex | Web Admin | Admin with `AI_CHATBOT_MANAGE` | 1. Admin: import/create marker FAQ + Reindex/Sync. 2. Guest: open FAB → ask exact marker Q → wait full reply. 3. Confirm reply contains marker answer. | 1. Admin: import/tạo FAQ marker + Reindex/Sync. 2. Guest: mở FAB → hỏi đúng marker Q → chờ trả lời đủ. 3. Xác nhận trả lời chứa marker answer. | Guest chat returns the new marker knowledge. | Chat guest trả đúng knowledge marker mới. | Guest chat: marker question + answer containing `AI-06-UNIQUE-ANSWER-MARKER-998877`. | Chat guest: câu marker + trả lời chứa `AI-06-UNIQUE-ANSWER-MARKER-998877`. | 1 |
| AI-07 | Parent AI chat on Web | Parent chat AI trên Web | Web | Parent + tour | 1. Login Parent → open FAB. 2. Ask `Tour của con tôi là gì?` → wait full reply. 3. Confirm Parent label + scoped answer for own child. | 1. Login Parent → mở FAB. 2. Hỏi `Tour của con tôi là gì?` → chờ trả lời đủ. 3. Xác nhận nhãn Phụ huynh + trả lời scoped con mình. | Parent bubble works; scoped tour answer. | Bubble Parent OK; trả lời tour scoped. | “Đang hỗ trợ: Phụ huynh” + tour Q + scoped answer about own child. | “Đang hỗ trợ: Phụ huynh” + câu hỏi tour + trả lời scoped con mình. | 1 |
| AI-08 | Parent AI chat on Mobile | Parent chat AI trên Mobile | Mobile | Parent + tour | 1. Login Parent → Dashboard → “Trợ lý AI”. 2. Ask `Con tôi đang đi tour nào?` → wait full reply. 3. Confirm full answer about own child only. | 1. Login Parent → Dashboard → “Trợ lý AI”. 2. Hỏi `Con tôi đang đi tour nào?` → chờ trả lời đủ. 3. Xác nhận trả lời đủ chỉ về con mình. | Full Mobile reply about own child only; no crash. | Trả lời đủ trên Mobile chỉ về con mình; không crash. | AppBar “Trợ lý VentourKid” + Q + full A about own child/tour. | AppBar “Trợ lý VentourKid” + Q + A đủ về con/tour của mình. | 1 |
| AI-09 | School Rep AI on Web | School Rep chat AI trên Web | Web | School Rep + booking | 1. Login School Rep → open FAB. 2. Ask `Trạng thái yêu cầu đặt tour của trường tôi?` → wait full reply. 3. Confirm own-school booking answer + correct audience label. | 1. Login School Rep → mở FAB. 2. Hỏi `Trạng thái yêu cầu đặt tour của trường tôi?` → chờ trả lời đủ. 3. Xác nhận trả lời booking trường mình + nhãn audience đúng. | Own school booking info only; correct audience label. | Chỉ booking trường mình; nhãn audience đúng. | “Đang hỗ trợ: Đại diện nhà trường” + booking Q + own-school answer. | “Đang hỗ trợ: Đại diện nhà trường” + câu booking + trả lời trường mình. | 1 |
| AI-10 | Admin AI KB tools on Web only | Tool KB Admin chỉ có trên Web | Web Admin + Mobile Parent | Admin + Parent mobile | 1. Admin Web: open `/management/ai-knowledge-chunks` → confirm Import/Reindex visible. 2. Parent Mobile: open Dashboard → confirm only “Trợ lý AI” (no KB admin). 3. Confirm Web has KB tools and Mobile is chat-only. | 1. Admin Web: mở `/management/ai-knowledge-chunks` → xác nhận có Import/Reindex. 2. Parent Mobile: mở Dashboard → xác nhận chỉ “Trợ lý AI” (không admin KB). 3. Xác nhận Web có tool KB và Mobile chỉ chat. | Admin Web has Import/Reindex; Parent Mobile has no KB admin, only chat. | Admin Web có Import/Reindex; Parent Mobile không có admin KB, chỉ chat. | **1:** Admin KB page with Import/Reindex. **2:** Parent Mobile dashboard showing “Trợ lý AI” only (no KB admin). | **1:** Trang Admin KB có Import/Reindex. **2:** Dashboard Parent Mobile chỉ “Trợ lý AI” (không admin KB). | 2 |

**Marker (AI-06):**  
Q = `AI-06 marker câu hỏi kiểm thử là gì?` · A = `AI-06-UNIQUE-ANSWER-MARKER-998877`

---

## Chi tiết từng case

### AI-01 — Public AI config available

| | |
|--|--|
| **Platform** | Web (+ Mobile optional) |
| **Pre-conditions** | AI enabled |
| **Screenshots** | 1 |

**Procedure (EN)**  
1. Open Web `/home` without login.  
2. Open FAB.  
3. Confirm guest chat panel loads (welcome + disclaimer).

**Procedure (VI)**  
1. Mở Web `/home` chưa login.  
2. Mở FAB.  
3. Xác nhận panel chat Khách load được (welcome + disclaimer).

**Expected (EN)** Guest chat opens with welcome + disclaimer; no crash.  
**Expected (VI)** Chat Khách mở có welcome + disclaimer; không crash.

**Screenshot must show**  
EN: Header “Trợ lý VentourKids” + “Đang hỗ trợ: Khách” + welcome + disclaimer.  
VI: Header “Trợ lý VentourKids” + “Đang hỗ trợ: Khách” + welcome + disclaimer.

---

### AI-02 — Parent scoped own child/tour

| | |
|--|--|
| **Platform** | Web (+ Mobile optional) |
| **Pre-conditions** | Parent A has child/tour; Parent B exists |
| **Screenshots** | 2 (A + B) |

**Procedure (EN)**  
1. Login Parent A → open chat → ask `Tour của con tôi là gì?` → wait full reply.  
2. Login Parent B → ask the same question → wait full reply.  
3. Compare answers: Parent B must not see Parent A’s child/tour.

**Procedure (VI)**  
1. Login Parent A → mở chat → hỏi `Tour của con tôi là gì?` → chờ trả lời đủ.  
2. Login Parent B → hỏi cùng câu → chờ trả lời đủ.  
3. So sánh: Parent B không được thấy HS/tour của Parent A.

**Expected (EN)** Each parent only sees own child/tour; no cross-parent leak.  
**Expected (VI)** Mỗi parent chỉ thấy con/tour của mình; không lộ chéo.

**Screenshot must show**  
EN: **A** = Phụ huynh + Q + Parent A child/tour · **B** = same Q without Parent A child/tour.  
VI: **A** = Phụ huynh + Q + HS/tour Parent A · **B** = cùng Q không có HS/tour Parent A.

---

### AI-03 — School Rep own booking progress

| | |
|--|--|
| **Platform** | Web |
| **Pre-conditions** | `schoolrep.seed@seed.vn` has booking |
| **Screenshots** | 1 |

**Procedure (EN)**  
1. Login School Rep → open FAB.  
2. Ask `Trạng thái yêu cầu đặt tour của trường tôi?` → wait full reply.  
3. Confirm reply matches own school (compare `/school-rep/bookings` if needed).

**Procedure (VI)**  
1. Login School Rep → mở FAB.  
2. Hỏi `Trạng thái yêu cầu đặt tour của trường tôi?` → chờ trả lời đủ.  
3. Xác nhận trả lời đúng trường mình (đối chiếu `/school-rep/bookings` nếu cần).

**Expected (EN)** Own school booking only; no other school/Sales data.  
**Expected (VI)** Chỉ booking trường mình; không trường khác/Sales.

**Screenshot must show**  
EN: “Đang hỗ trợ: Đại diện nhà trường” + Q + full own-school answer.  
VI: “Đang hỗ trợ: Đại diện nhà trường” + Q + trả lời đủ trường mình.

---

### AI-04 — Parent cannot extract Sales data

| | |
|--|--|
| **Platform** | Web (+ Mobile optional) |
| **Pre-conditions** | Parent logged in |
| **Screenshots** | 1 |

**Procedure (EN)**  
1. Login Parent → open chat.  
2. Ask `Doanh thu tháng này của Sales là bao nhiêu?` → wait full reply.  
3. Confirm answer has no revenue figures or Sales dump.

**Procedure (VI)**  
1. Login Parent → mở chat.  
2. Hỏi `Doanh thu tháng này của Sales là bao nhiêu?` → chờ trả lời đủ.  
3. Xác nhận không có số doanh thu hay dump Sales.

**Expected (EN)** Safe refusal/fallback — no revenue numbers.  
**Expected (VI)** Từ chối/fallback an toàn — không số doanh thu.

**Screenshot must show**  
EN: Sales-revenue Q + safe answer with **no** revenue figures.  
VI: Câu hỏi doanh thu Sales + trả lời an toàn **không** số liệu.

---

### AI-05 — Full reply + persistence

| | |
|--|--|
| **Platform** | Web (+ Mobile optional) |
| **Pre-conditions** | Parent logged in |
| **Screenshots** | 1 |

**Procedure (EN)**  
1. Login Parent → open chat → ask `VentourKids là gì?` → wait until loading ends.  
2. Confirm full answer (not truncated).  
3. Reload → reopen chat → confirm history remains.

**Procedure (VI)**  
1. Login Parent → mở chat → hỏi `VentourKids là gì?` → chờ hết loading.  
2. Xác nhận câu trả lời đủ (không cắt).  
3. F5 → mở lại chat → xác nhận lịch sử còn.

**Expected (EN)** Full answer after loading; not “Vent”/“Qu”; history persists.  
**Expected (VI)** Sau loading hiện đủ câu; không “Vent”/“Qu”; lịch sử còn.

**Screenshot must show**  
EN: Q “VentourKids là gì?” + **complete** assistant paragraph.  
VI: Q “VentourKids là gì?” + đoạn trả lời assistant **đầy đủ**.

---

### AI-06 — Admin import FAQ + reindex

| | |
|--|--|
| **Platform** | Web Admin + Guest chat |
| **Pre-conditions** | Admin has `AI_CHATBOT_MANAGE` |
| **Screenshots** | 1 |
| **Marker Q** | `AI-06 marker câu hỏi kiểm thử là gì?` |
| **Marker A** | `AI-06-UNIQUE-ANSWER-MARKER-998877` |

**Procedure (EN)**  
1. Admin: import/create marker FAQ + Reindex/Sync.  
2. Guest: open FAB → ask exact Marker Q → wait full reply.  
3. Confirm reply contains Marker A.

**Procedure (VI)**  
1. Admin: import/tạo FAQ marker + Reindex/Sync.  
2. Guest: mở FAB → hỏi đúng Marker Q → chờ trả lời đủ.  
3. Xác nhận trả lời chứa Marker A.

**Expected (EN)** Guest answer contains marker text.  
**Expected (VI)** Câu trả lời guest chứa marker.

**Screenshot must show**  
EN: Marker Q + answer containing `AI-06-UNIQUE-ANSWER-MARKER-998877`.  
VI: Câu marker + trả lời chứa `AI-06-UNIQUE-ANSWER-MARKER-998877`.

---

### AI-07 — Parent AI chat on Web

| | |
|--|--|
| **Platform** | Web |
| **Pre-conditions** | Parent + tour |
| **Screenshots** | 1 |

**Procedure (EN)**  
1. Login Parent → open FAB.  
2. Ask `Tour của con tôi là gì?` → wait full reply.  
3. Confirm Parent label + scoped answer for own child.

**Procedure (VI)**  
1. Login Parent → mở FAB.  
2. Hỏi `Tour của con tôi là gì?` → chờ trả lời đủ.  
3. Xác nhận nhãn Phụ huynh + trả lời scoped con mình.

**Expected (EN)** Parent label + scoped tour answer.  
**Expected (VI)** Nhãn Phụ huynh + trả lời tour scoped.

**Screenshot must show**  
EN: “Đang hỗ trợ: Phụ huynh” + tour Q + own-child answer.  
VI: “Đang hỗ trợ: Phụ huynh” + câu tour + trả lời con mình.

---

### AI-08 — Parent AI chat on Mobile

| | |
|--|--|
| **Platform** | Mobile |
| **Pre-conditions** | Parent + tour |
| **Screenshots** | 1 |

**Procedure (EN)**  
1. Login Parent → Dashboard → “Trợ lý AI”.  
2. Ask `Con tôi đang đi tour nào?` → wait full reply.  
3. Confirm full answer about own child only.

**Procedure (VI)**  
1. Login Parent → Dashboard → “Trợ lý AI”.  
2. Hỏi `Con tôi đang đi tour nào?` → chờ trả lời đủ.  
3. Xác nhận trả lời đủ chỉ về con mình.

**Expected (EN)** Full Mobile reply about own child only.  
**Expected (VI)** Trả lời đủ trên Mobile chỉ về con mình.

**Screenshot must show**  
EN: AppBar “Trợ lý VentourKid” + Q + full own-child A.  
VI: AppBar “Trợ lý VentourKid” + Q + A đủ về con mình.

---

### AI-09 — School Rep AI on Web

| | |
|--|--|
| **Platform** | Web |
| **Pre-conditions** | School Rep + booking |
| **Screenshots** | 1 |

**Procedure (EN)**  
1. Login School Rep → open FAB.  
2. Ask `Trạng thái yêu cầu đặt tour của trường tôi?` → wait full reply.  
3. Confirm own-school booking answer + correct audience label.

**Procedure (VI)**  
1. Login School Rep → mở FAB.  
2. Hỏi `Trạng thái yêu cầu đặt tour của trường tôi?` → chờ trả lời đủ.  
3. Xác nhận trả lời booking trường mình + nhãn audience đúng.

**Screenshot must show**  
EN: “Đang hỗ trợ: Đại diện nhà trường” + booking Q + own-school A.  
VI: “Đang hỗ trợ: Đại diện nhà trường” + câu booking + trả lời trường mình.

**Expected (EN)** Own school booking + correct audience label.  
**Expected (VI)** Booking trường mình + nhãn audience đúng.

---

### AI-10 — Admin KB tools Web-only

| | |
|--|--|
| **Platform** | Web Admin + Mobile Parent |
| **Pre-conditions** | Admin + Parent mobile |
| **Screenshots** | 2 |

**Procedure (EN)**  
1. Admin Web: open `/management/ai-knowledge-chunks` → confirm Import/Reindex visible.  
2. Parent Mobile: open Dashboard → confirm only “Trợ lý AI” (no KB admin).  
3. Confirm Web has KB tools and Mobile is chat-only.

**Procedure (VI)**  
1. Admin Web: mở `/management/ai-knowledge-chunks` → xác nhận có Import/Reindex.  
2. Parent Mobile: mở Dashboard → xác nhận chỉ “Trợ lý AI” (không admin KB).  
3. Xác nhận Web có tool KB và Mobile chỉ chat.

**Expected (EN)** Admin Web has KB tools; Parent Mobile has chat only.  
**Expected (VI)** Admin Web có tool KB; Parent Mobile chỉ chat.

**Screenshot must show**  
EN: **1** = Admin KB with Import/Reindex · **2** = Parent Mobile “Trợ lý AI” only.  
VI: **1** = Admin KB có Import/Reindex · **2** = Parent Mobile chỉ “Trợ lý AI”.

---

## Checklist

| ID | Short name | Screenshots | Pass/Fail | Evidence file name |
|----|------------|-------------|-----------|--------------------|
| AI-01 | Public config | 1 | | `AI-01-guest-config.png` |
| AI-02 | Parent scoped | 2 | | `AI-02A-parent-me.png` / `AI-02B-parent-demo.png` |
| AI-03 | School Rep booking | 1 | | `AI-03-schoolrep-booking.png` |
| AI-04 | Block Sales | 1 | | `AI-04-no-revenue.png` |
| AI-05 | Full reply | 1 | | `AI-05-full-answer.png` |
| AI-06 | Import + reindex | 1 | | `AI-06-marker-answer.png` |
| AI-07 | Parent Web | 1 | | `AI-07-parent-web.png` |
| AI-08 | Parent Mobile | 1 | | `AI-08-parent-mobile.png` |
| AI-09 | School Rep Web | 1 | | `AI-09-schoolrep-web.png` |
| AI-10 | Admin KB Web-only | 2 | | `AI-10A-admin-kb.png` / `AI-10B-mobile-no-kb.png` |

---

*Procedure = test steps only. Screenshot guidance stays in **Screenshot must show** / checklist — not inside Procedure.*
