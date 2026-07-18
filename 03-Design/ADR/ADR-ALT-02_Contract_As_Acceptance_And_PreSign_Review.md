# ADR-ALT-02 — Hợp đồng ký = chấp nhận đề xuất (kênh OFFLINE) & chuyển duyệt hợp đồng lên TRƯỚC khi ký

**Status:** `Proposed`
**Date:** 2026-07-09
**Deciders:** GiapPQ (chờ review), Claude (AI-assisted)
**Context tags:** #booking #offline-channel #contract #state-machine #approval-workflow
**US References:** *(phát sinh từ thảo luận stakeholder 2026-07-09 — 2 câu hỏi: (1) trường offline chấp nhận đề xuất bằng cách nào; (2) "buoc duyet hop dong nay nen de truoc khi ki voi nha truong co hop ly hon khong")*
**BR References:** `BR-08`, `BR-10`, `BR-110`, `BR-112` (vòng đời proposal), `BR-11`, `BR-12`, `BR-13` (hợp đồng/duyệt/confirm) — cần amendment, xem §Consequences

---

## Context — Bối cảnh

Hai vấn đề độc lập nhưng giao nhau tại vòng đời Contract:

**(1) Trường offline không thể bấm chấp nhận/từ chối đề xuất.** State machine hiện tại gate `PROPOSAL_ACCEPTED`/`PROPOSAL_REJECTED` vào đúng vai `SCHOOL_REPRESENTATIVE`. Với kênh OFFLINE (ADR-ALT-01), quyết định của trường được đưa ra qua điện thoại/email — cần một cách ghi nhận vào hệ thống có kiểm soát.

**(2) Duyệt hợp đồng hiện tại đặt SAU khi trường đã ký — ngược thực tế doanh nghiệp.** Luồng hiện tại (ADR-04 + Amendment 2): sale tạo draft → đính bản scan **đã ký** → (Tour Manager duyệt — *đang bị skip tạm thời theo quyết định stakeholder 2026-07-06*) → CONFIRMED. Nếu manager từ chối ở thời điểm đó, công ty phải quay lại đàm phán một văn bản trường đã đặt bút ký — rủi ro pháp lý và uy tín. Cái manager cần duyệt là **nội dung/điều khoản/giá trước khi in ra ký**; sau khi ký chỉ còn là kiểm tra hình thức (verification), không phải approval.

**Trạng thái hiện tại của Contract (đã xác minh):** `DRAFT → SUBMITTED → APPROVED/REJECTED`, file scan đính lúc còn DRAFT (`attachSignedFile` yêu cầu `status == DRAFT`), `finalizeSignedContract` (đường skip-TM) auto-APPROVED + booking `ACCEPTED → CONFIRMED` bằng rule TOUR_CONFIRMED/SALES_STAFF tạm thời trong `BookingStateMachineImpl`.

## Options Considered — Các lựa chọn đã xem xét

### Câu hỏi 1 — Trường offline chấp nhận đề xuất bằng cách nào?

| Option | Mô tả | Pros | Cons |
|---|---|---|---|
| 1A | Sale bấm "ghi nhận trường đồng ý" hộ, kèm ghi chú/bằng chứng tự khai (ảnh email/tin nhắn) | Đơn giản, tức thời | Xung đột lợi ích: sale tự đề xuất tự chấp nhận; bằng chứng tự khai yếu |
| 1B | **Không có bước accept riêng — bản hợp đồng có chữ ký + đóng dấu của trường CHÍNH LÀ sự chấp nhận.** Khi bản scan ký được đính kèm và finalize, version → ACCEPTED và booking đi tiếp | Bằng chứng pháp lý mạnh nhất (không giả mạo được chữ ký + dấu); luồng offline thực tế kiểu gì cũng kết thúc bằng hợp đồng giấy → bỏ được 1 bước thừa; ít màn hình hơn | Trạng thái ACCEPTED của version đến muộn hơn (lúc ký) — báo cáo pipeline giai đoạn "trường đã gật đầu miệng" không có mốc riêng |
| 1C | Guest link có token (trường bấm đồng ý qua link, không cần tài khoản, OTP) | Audit mạnh, trường chủ động | Tốn công (token, trang public, bảo mật, OTP) — không phù hợp Phase 1 |

### Câu hỏi 2 — Duyệt hợp đồng đặt ở đâu, tần suất nào?

| Option | Mô tả | Pros | Cons |
|---|---|---|---|
| 2A | Giữ nguyên: duyệt sau khi trường ký (hiện đang skip hẳn) | 0 công sức | Ngược nghiệp vụ thực tế; manager từ chối sau ký = thảm hoạ đàm phán; đang skip nghĩa là không có kiểm soát nào |
| 2B | Duyệt TRƯỚC khi ký, **mọi** hợp đồng | Kiểm soát chặt | Nghẽn cổ chai TM khi volume tăng; vô nghĩa với hợp đồng sinh nguyên vẹn từ template đã duyệt |
| 2C | **Duyệt TRƯỚC khi ký, CÓ ĐIỀU KIỆN (conditional routing):** hợp đồng khớp 100% template chuẩn → tự động approve-for-signing; bắt buộc TM duyệt khi (a) có điều khoản bị sửa/thêm/xoá so với template (cơ chế so sánh: ADR-ALT-03), (b) giá trị vượt ngưỡng cấu hình, hoặc (c) booking kênh OFFLINE | Đúng thực tế doanh nghiệp; không nghẽn sale với hợp đồng chuẩn; kiểm soát tập trung đúng chỗ rủi ro; màn duyệt TM chỉ highlight điều khoản lệch → TM cũng nhanh | Cần template có cấu trúc để diff (phụ thuộc ADR-ALT-03); thêm 2 trạng thái Contract |

## Decision — Quyết định

Chọn **1B + 2C**, với 1A giữ lại **chỉ cho chiều TỪ CHỐI** (từ chối không sinh ra giấy tờ nên vẫn cần ghi nhận hộ, bắt buộc lý do). 1C đưa vào Phase 2 roadmap.

**Vòng đời Contract mới:**

```
DRAFT ──(submit review; auto nếu khớp template & dưới ngưỡng & kênh ONLINE)──► PENDING_REVIEW
DRAFT ──(auto-approve khi đủ điều kiện)────────────────────────────────────► APPROVED_FOR_SIGNING
PENDING_REVIEW ──(TM duyệt)──► APPROVED_FOR_SIGNING      PENDING_REVIEW ──(TM từ chối + lý do)──► DRAFT (sửa tiếp)
APPROVED_FOR_SIGNING ──(sale xuất Word bản ĐÃ DUYỆT, in, ký + đóng dấu với trường, đính scan)──► SIGNED
SIGNED ──(finalize)──► booking chuyển trạng thái (bên dưới)
```

**Booking state machine — amendment theo kênh:**

| Kênh | Transition | Actor/guard |
|---|---|---|
| OFFLINE | `PROPOSAL_SENT → ACCEPTED` (event `PROPOSAL_ACCEPTED`, `decision_source = CONTRACT_SIGNED`) **rồi** `ACCEPTED → CONFIRMED` (event `TOUR_CONFIRMED`) — 2 transition tuần tự trong 1 lệnh `finalize`, mỗi transition vẫn ghi history riêng | `SALES_STAFF`, service guard `booking.channel == OFFLINE && contract.status == SIGNED` |
| OFFLINE | `PROPOSAL_SENT → IN_CONSULTATION` (event `PROPOSAL_REJECTED`, version → VOID) — "ghi nhận trường từ chối", **lý do bắt buộc** | `SALES_STAFF`, guard `channel == OFFLINE` |
| ONLINE | Giữ nguyên hành vi hiện tại (trường tự accept/reject) | `SCHOOL_REPRESENTATIVE` |

**Số phận đường "skip TM" hiện tại:** rule tạm `ACCEPTED → CONFIRMED (TOUR_CONFIRMED, SALES_STAFF)` thêm ngày 2026-07-06 **được thay thế** bởi mô hình 2C — không còn là "skip vô điều kiện" mà là "auto-approve có điều kiện + duyệt trước ký khi lệch chuẩn". Với kênh ONLINE, khi implement ADR này, hợp đồng khớp template vẫn đi thẳng (không chậm hơn hiện tại), hợp đồng bị sửa tay mới cần TM.

## Rationale — Lý do

- Duyệt-trước-ký là chuẩn phổ quát của quy trình hợp đồng doanh nghiệp (legal/manager review bản draft → hai bên ký → lưu trữ bản đối ứng). Thiết kế hiện tại đảo ngược thứ tự vì kế thừa giả định "upload bản đã ký là đầu vào" từ prototype.
- Conditional routing giải quyết đúng câu hỏi tần suất của stakeholder: hợp đồng sinh từ template chuẩn chỉ merge số liệu (đúng cơ chế `generateContentFromBooking` hiện có) thì template đã được duyệt **một lần** rồi — duyệt lại từng bản là lãng phí; cái cần soi là phần lệch chuẩn, và ADR-ALT-03 làm cho phần lệch đó **máy phát hiện được**.
- Kênh OFFLINE bắt buộc duyệt vì thiếu trường đối chứng trong hệ thống — TM là con mắt thứ hai thay cho trường (kiểm soát bù trừ cho xung đột lợi ích của 1B ở chiều rejection và của toàn luồng proxy).

## Consequences — Hệ quả

- `ContractStatus`: thêm `PENDING_REVIEW`, `APPROVED_FOR_SIGNING`, `SIGNED`; ánh xạ trạng thái cũ: `SUBMITTED → PENDING_REVIEW`, `APPROVED → SIGNED` (dữ liệu cũ migrate theo bảng ánh xạ tại EDS-001 §5). `attachSignedFile` đổi tiền điều kiện `DRAFT` → `APPROVED_FOR_SIGNING`.
- `booking_versions` thêm `decision_source` (`SCHOOL_ONLINE` / `SALES_RECORDED` / `CONTRACT_SIGNED`), `decision_note`, `decided_at` — audit mọi quyết định ghi nhận hộ.
- BR amendment đề xuất: `BR-ALT-04` (kênh OFFLINE: chấp nhận đề xuất chỉ qua hợp đồng ký; từ chối ghi nhận hộ bắt buộc lý do); `BR-ALT-05` (hợp đồng chỉ được in/ký từ bản APPROVED_FOR_SIGNING); `BR-ALT-06` (điều kiện route duyệt: lệch template ∨ vượt ngưỡng ∨ kênh OFFLINE).
- Màn hình TM "Hợp đồng chờ duyệt" đổi ngữ nghĩa: duyệt **nội dung trước ký** (highlight điều khoản lệch), không phải duyệt bản scan.
- **Phụ thuộc:** cơ chế diff điều khoản của ADR-ALT-03 (2C không tự động hoá được nếu template phẳng); cột `channel` của ADR-ALT-01.

**Câu hỏi mở cho stakeholder:** giá trị ngưỡng bắt buộc duyệt (đề xuất khởi điểm: tổng giá trị > 100.000.000 VNĐ — cần xác nhận); kênh ONLINE có cần mốc "trường đồng ý miệng" trước hợp đồng không (hiện: không).

**Confidence:** Cao cho vị trí duyệt-trước-ký (chuẩn ngành); Trung bình cho ngưỡng/điều kiện routing (chờ số liệu thực tế).
