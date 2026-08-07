# Ánh xạ Luật 91/2025/QH15 & NĐ 356/2025/NĐ-CP → codebase VentourKids

> **Hệ thống:** VenTourKid (KTBMS)  
> **Nguồn:** toàn văn Luật 91/2025/QH15 và Nghị định 356/2025/NĐ-CP (hiệu lực 01/01/2026)  
> **Xuất từ:** canvas pdpa-91-356-code-mapping.canvas.tsx  
> **Ngày xuất:** 2026-08-07  
> **Lưu ý:** Traceability kỹ thuật — không phải tư vấn pháp lý chính thức. Đối chiếu với bản gốc trên Công báo trước khi ra quyết định ràng buộc.

## Tóm tắt

| Chỉ số | Số lượng |
|---|---|
| Tổng điều khoản đã map | 48 |
| Mapped (có đối ứng code rõ) | 15 |
| Partial (một phần / lệch mục đích) | 20 |
| Gap (luật yêu cầu, chưa có) | 7 |
| Ops (nghĩa vụ tổ chức/hợp đồng ngoài phần mềm) | 6 |

**Chú thích trạng thái**

- **Mapped** — có đối ứng code rõ
- **Partial** — có một phần hoặc thiết kế lệch mục đích
- **Gap** — luật yêu cầu nhưng code/quy trình chưa có
- **Ops** — nghĩa vụ tổ chức/hợp đồng ngoài phần mềm

**Gap ưu tiên cao**

1. Đ.21 Luật + NĐ Đ.19 (DPIA)
2. Đ.20 Luật + NĐ Đ.17–18 (xuyên biên giới)
3. Đ.24 K.2 câu 2 (đồng ý trẻ ≥7 khi công bố đời tư)
4. NĐ Đ.5 (SLA quyền chủ thể)
5. Đ.23 (thông báo vi phạm 72 giờ)
6. NĐ Đ.13–14 (nhân sự BVDLCN)

Xem thêm đối chiếu pháp lý rộng: [KTBMS-LEGAL-001_Doi_Chieu_Phap_Ly.md](./KTBMS-LEGAL-001_Doi_Chieu_Phap_Ly.md)

---

## Phần A — Luật 91/2025/QH15

### Đ.1 K.1–2 — Phạm vi điều chỉnh và đối tượng áp dụng

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Phân loại DLCN  
**Trạng thái:** Mapped

#### Nội dung điều khoản

> K.1. Luật này quy định về dữ liệu cá nhân, bảo vệ dữ liệu cá nhân và quyền, nghĩa vụ, trách nhiệm của cơ quan, tổ chức, cá nhân có liên quan.
> 
> K.2. Luật này áp dụng đối với:
> a) Cơ quan, tổ chức, cá nhân Việt Nam;
> b) Cơ quan, tổ chức, cá nhân nước ngoài tại Việt Nam;
> c) Cơ quan, tổ chức, cá nhân nước ngoài trực tiếp tham gia hoặc có liên quan đến hoạt động xử lý dữ liệu cá nhân của công dân Việt Nam và người gốc Việt Nam chưa xác định được quốc tịch đang sinh sống tại Việt Nam đã được cấp giấy chứng nhận căn cước.

#### Phần codebase liên quan

Toàn hệ thống VentourKids (API / mobile / web) là tổ chức VN xử lý DLCN công dân VN (học sinh, phụ huynh, nhân sự).

---

### Đ.2 K.1 — Giải thích từ ngữ — Dữ liệu cá nhân

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Phân loại DLCN  
**Trạng thái:** Mapped

#### Nội dung điều khoản

> K.1. Dữ liệu cá nhân là dữ liệu số hoặc thông tin dưới dạng khác xác định hoặc giúp xác định một con người cụ thể, bao gồm: dữ liệu cá nhân cơ bản và dữ liệu cá nhân nhạy cảm. Dữ liệu cá nhân sau khi khử nhận dạng không còn là dữ liệu cá nhân.

#### Phần codebase liên quan

Entity chứa PII: Account, BookingRosterStudent, ParentChildLink, AuthorizationRecord, TourMedia, TelemetryEvent.

---

### Đ.2 K.2 — Dữ liệu cá nhân cơ bản

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Phân loại DLCN  
**Trạng thái:** Mapped

#### Nội dung điều khoản

> K.2. Dữ liệu cá nhân cơ bản là dữ liệu cá nhân phản ánh các yếu tố nhân thân, lai lịch phổ biến, thường xuyên sử dụng trong các giao dịch, quan hệ xã hội, thuộc danh mục do Chính phủ ban hành.
> 
> → Danh mục chi tiết tại NĐ 356/2025 Điều 3.

#### Phần codebase liên quan

Roster/Account: họ tên, DOB, giới tính, SĐT/email PH, quan hệ gia đình (parent_child_link).

---

### Đ.2 K.3 — Dữ liệu cá nhân nhạy cảm

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Phân loại DLCN  
**Trạng thái:** Mapped

#### Nội dung điều khoản

> K.3. Dữ liệu cá nhân nhạy cảm là dữ liệu cá nhân gắn liền với quyền riêng tư của cá nhân, khi bị xâm phạm sẽ gây ảnh hưởng trực tiếp đến quyền, lợi ích hợp pháp của cơ quan, tổ chức, cá nhân, thuộc danh mục do Chính phủ ban hành.
> 
> → Danh mục chi tiết tại NĐ 356/2025 Điều 4 (sinh trắc, vị trí, sức khỏe, mật khẩu…).

#### Phần codebase liên quan

face_embedding + ảnh enroll; TelemetryEvent lat/lng; RosterStudentMedical; Account.passwordHash.

---

### Đ.2 K.6–9,11 — Xử lý DLCN; bên KS / XL / KS&XL; khử nhận dạng

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Phân loại DLCN  
**Trạng thái:** Mapped

#### Nội dung điều khoản

> K.6. Xử lý dữ liệu cá nhân là hoạt động tác động đến dữ liệu cá nhân, bao gồm một hoặc nhiều hoạt động như sau: thu thập, phân tích, tổng hợp, mã hóa, giải mã, chỉnh sửa, xóa, hủy, khử nhận dạng, cung cấp, công khai, chuyển giao dữ liệu cá nhân và hoạt động khác tác động đến dữ liệu cá nhân.
> 
> K.7. Bên kiểm soát dữ liệu cá nhân là cơ quan, tổ chức, cá nhân quyết định mục đích và phương tiện xử lý dữ liệu cá nhân.
> 
> K.8. Bên xử lý dữ liệu cá nhân là cơ quan, tổ chức, cá nhân thực hiện việc xử lý dữ liệu cá nhân theo yêu cầu của bên kiểm soát dữ liệu cá nhân hoặc bên kiểm soát và xử lý dữ liệu cá nhân thông qua hợp đồng.
> 
> K.9. Bên kiểm soát và xử lý dữ liệu cá nhân là cơ quan, tổ chức, cá nhân quyết định mục đích, phương tiện và trực tiếp xử lý dữ liệu cá nhân.
> 
> K.11. Khử nhận dạng dữ liệu cá nhân là quá trình thay đổi hoặc xóa thông tin để tạo ra dữ liệu mới không thể xác định hoặc không thể giúp xác định được một con người cụ thể.

#### Phần codebase liên quan

VentourKids ≈ bên KS&XL; InsightFace/cloud ≈ bên XL theo hợp đồng. Khử nhận dạng: RosterRetentionService.anonymize(), Account ANONYMIZED, AnonymizationController.

---

### Đ.3 K.2–4 — Nguyên tắc bảo vệ dữ liệu cá nhân

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Đồng ý / quyền chủ thể  
**Trạng thái:** Partial

#### Nội dung điều khoản

> K.2. Chỉ được thu thập, xử lý dữ liệu cá nhân đúng phạm vi, mục đích cụ thể, rõ ràng, bảo đảm tuân thủ quy định của pháp luật.
> 
> K.3. Bảo đảm tính chính xác của dữ liệu cá nhân và được chỉnh sửa, cập nhật, bổ sung khi cần thiết; được lưu trữ trong khoảng thời gian phù hợp với mục đích xử lý dữ liệu cá nhân, trừ trường hợp pháp luật có quy định khác.
> 
> K.4. Thực hiện đồng bộ có hiệu quả các biện pháp, giải pháp về thể chế, kỹ thuật, con người phù hợp để bảo vệ dữ liệu cá nhân.

#### Phần codebase liên quan

K.2 → AuthorizationScope + AI Knowledge Base cấm GPS/biometrics/health trong prompt. K.3 → RetentionCategory + V87 policies + *RetentionService. K.4 → JWT/RBAC, AES-GCM, audit (DPO = ngoài code).

---

### Đ.4 K.1 — Quyền của chủ thể dữ liệu cá nhân

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Đồng ý / quyền chủ thể  
**Trạng thái:** Partial

#### Nội dung điều khoản

> K.1. Quyền của chủ thể dữ liệu cá nhân bao gồm:
> a) Được biết về hoạt động xử lý dữ liệu cá nhân;
> b) Đồng ý hoặc không đồng ý, yêu cầu rút lại sự đồng ý cho phép xử lý dữ liệu cá nhân;
> c) Xem, chỉnh sửa hoặc yêu cầu chỉnh sửa dữ liệu cá nhân;
> d) Yêu cầu cung cấp, xóa, hạn chế xử lý dữ liệu cá nhân; gửi yêu cầu phản đối xử lý dữ liệu cá nhân;
> đ) Khiếu nại, tố cáo, khởi kiện, yêu cầu bồi thường thiệt hại theo quy định của pháp luật;
> e) Yêu cầu cơ quan có thẩm quyền hoặc cơ quan, tổ chức, cá nhân liên quan đến xử lý dữ liệu cá nhân thực hiện các biện pháp, giải pháp bảo vệ dữ liệu cá nhân của mình theo quy định của pháp luật.

#### Phần codebase liên quan

a) PrivacyPolicyPage / Terms / consent package. b) ParentConsentController + PublicConsentSubmit + ConsentGate. c–d) roster update + POST /api/v1/privacy/anonymization-requests (chưa portal DSAR đầy đủ).

---

### Đ.4 K.5 — Thời hạn thực hiện quyền chủ thể

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Lưu trữ / xóa / ẩn danh  
**Trạng thái:** Partial

#### Nội dung điều khoản

> K.5. Khi nhận được yêu cầu của chủ thể dữ liệu cá nhân để thực hiện quyền của chủ thể dữ liệu cá nhân quy định tại khoản 1 Điều này, bên kiểm soát dữ liệu cá nhân, bên kiểm soát và xử lý dữ liệu cá nhân phải kịp thời thực hiện trong thời hạn theo quy định của pháp luật.
> 
> Chính phủ quy định chi tiết khoản này.
> 
> → Chi tiết thời hạn tại NĐ 356/2025 Điều 5.

#### Phần codebase liên quan

Anonymization API tồn tại; chưa enforce SLA phản hồi/xử lý theo NĐ Đ.5.

---

### Đ.8 K.3–5 — Xử lý vi phạm — mức phạt

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Vận hành / tổ chức  
**Trạng thái:** Ops

#### Nội dung điều khoản

> K.3. Mức phạt tiền tối đa trong xử phạt vi phạm hành chính đối với hành vi mua, bán dữ liệu cá nhân là 10 lần khoản thu có được từ hành vi vi phạm; trường hợp không có khoản thu từ hành vi vi phạm hoặc mức phạt tính theo khoản thu có được từ hành vi vi phạm thấp hơn mức phạt tiền tối đa quy định tại khoản 5 Điều này thì áp dụng mức phạt tiền theo quy định tại khoản 5 Điều này.
> 
> K.4. Mức phạt tiền tối đa trong xử phạt vi phạm hành chính đối với tổ chức có hành vi vi phạm quy định chuyển dữ liệu cá nhân xuyên biên giới là 5% doanh thu của năm trước liền kề của tổ chức đó; … thì áp dụng mức phạt tiền theo quy định tại khoản 5 Điều này.
> 
> K.5. Mức phạt tiền tối đa trong xử phạt vi phạm hành chính đối với các hành vi vi phạm khác trong lĩnh vực bảo vệ dữ liệu cá nhân là 03 tỷ đồng.

#### Phần codebase liên quan

Không map code — khung rủi ro tuân thủ; ưu tiên vá GAP consent / DPIA / xuyên biên giới.

---

### Đ.9 K.1–3 — Sự đồng ý — định nghĩa, hiệu lực, hình thức

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Đồng ý / quyền chủ thể  
**Trạng thái:** Mapped

#### Nội dung điều khoản

> K.1. Sự đồng ý của chủ thể dữ liệu cá nhân là việc chủ thể dữ liệu cá nhân cho phép xử lý dữ liệu cá nhân của mình, trừ trường hợp pháp luật có quy định khác.
> 
> K.2. Sự đồng ý của chủ thể dữ liệu cá nhân chỉ có hiệu lực khi dựa trên sự tự nguyện và biết rõ các thông tin sau đây:
> a) Loại dữ liệu cá nhân được xử lý, mục đích xử lý dữ liệu cá nhân;
> b) Bên kiểm soát dữ liệu cá nhân hoặc bên kiểm soát và xử lý dữ liệu cá nhân;
> c) Các quyền, nghĩa vụ của chủ thể dữ liệu cá nhân.
> 
> K.3. Sự đồng ý của chủ thể dữ liệu cá nhân được thể hiện bằng phương thức rõ ràng, cụ thể, có thể in, sao chép bằng văn bản, bao gồm cả dưới dạng điện tử hoặc định dạng kiểm chứng được.

#### Phần codebase liên quan

ParentConsentInvitationService: link công khai + OTP; authorization_records.consent_proof (JSONB) lưu bằng chứng đồng ý điện tử.

---

### Đ.9 K.4 — Nguyên tắc của sự đồng ý

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Đồng ý / quyền chủ thể  
**Trạng thái:** Partial

#### Nội dung điều khoản

> K.4. Sự đồng ý của chủ thể dữ liệu cá nhân phải bảo đảm các nguyên tắc sau đây:
> a) Thể hiện sự đồng ý đối với từng mục đích;
> b) Không được kèm theo điều kiện bắt buộc phải đồng ý với các mục đích khác với nội dung thỏa thuận;
> c) Sự đồng ý có hiệu lực cho đến khi chủ thể dữ liệu cá nhân thay đổi sự đồng ý đó hoặc theo quy định của pháp luật;
> d) Sự im lặng hoặc không phản hồi không được coi là sự đồng ý.

#### Phần codebase liên quan

a) AuthorizationScope (FACE/GPS/MEDIA/LIVE) — gate chỉ siết FACE. b) GPS/media/live = điều khoản tour bắt buộc (product decision). d) FaceConsentDeadlineJob → default-deny FACE khi hết deadlineAt (im lặng ≠ đồng ý).

---

### Đ.10 K.1–4 — Rút lại sự đồng ý, hạn chế xử lý

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Đồng ý / quyền chủ thể  
**Trạng thái:** Partial

#### Nội dung điều khoản

> K.1. Chủ thể dữ liệu cá nhân có quyền yêu cầu rút lại sự đồng ý cho phép xử lý dữ liệu cá nhân, yêu cầu hạn chế xử lý dữ liệu cá nhân của mình khi có nghi ngờ phạm vi, mục đích xử lý dữ liệu cá nhân hoặc tính chính xác của dữ liệu cá nhân, trừ trường hợp quy định tại Điều 19 của Luật này hoặc trường hợp pháp luật có quy định khác.
> 
> K.2. Yêu cầu … phải được thể hiện bằng văn bản, bao gồm cả dạng điện tử hoặc định dạng kiểm chứng được và được gửi cho bên kiểm soát dữ liệu cá nhân, bên kiểm soát và xử lý dữ liệu cá nhân.
> 
> K.3. Bên kiểm soát … tiếp nhận, thực hiện và yêu cầu bên xử lý dữ liệu cá nhân thực hiện yêu cầu rút lại sự đồng ý, hạn chế xử lý … trong thời gian theo quy định của pháp luật.
> 
> K.4. Việc thực hiện yêu cầu rút lại sự đồng ý, yêu cầu hạn chế xử lý dữ liệu cá nhân không áp dụng đối với hoạt động xử lý dữ liệu cá nhân trước thời điểm chủ thể dữ liệu cá nhân yêu cầu…

#### Phần codebase liên quan

Submit authorized=false / isFaceDeclined() → ConsentGate chặn enroll/attendance FACE. Media/GPS không ngừng theo từng HS khi rút.

---

### Đ.11 K.1 — Thu thập dữ liệu cá nhân

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Đồng ý / quyền chủ thể  
**Trạng thái:** Partial

#### Nội dung điều khoản

> K.1. Dữ liệu cá nhân được thu thập phải được sự đồng ý của chủ thể dữ liệu cá nhân trước khi thu thập, trừ trường hợp pháp luật có quy định khác.

#### Phần codebase liên quan

FACE enroll gated. Roster import do trường upload — thiếu consent PH riêng cho roster (GAP-12).

---

### Đ.12 K.1,3 — Mã hóa, giải mã dữ liệu cá nhân

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Bảo mật kỹ thuật  
**Trạng thái:** Mapped

#### Nội dung điều khoản

> K.1. Mã hóa dữ liệu cá nhân là việc chuyển đổi dữ liệu cá nhân sang dạng không nhận biết được dữ liệu cá nhân nếu không được giải mã; dữ liệu cá nhân sau khi được mã hóa vẫn là dữ liệu cá nhân.
> 
> K.3. Cơ quan, tổ chức, cá nhân quyết định việc mã hóa, giải mã dữ liệu cá nhân phù hợp với hoạt động xử lý dữ liệu cá nhân.

#### Phần codebase liên quan

AesStringConverter (roster/medical/accompanying, AES-GCM); DeviceCredentialCryptoService (bí mật thiết bị GPS).

---

### Đ.13 K.1–2 — Chỉnh sửa dữ liệu cá nhân

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Lưu trữ / xóa / ẩn danh  
**Trạng thái:** Mapped

#### Nội dung điều khoản

> K.1. Chủ thể dữ liệu cá nhân được tự mình chỉnh sửa dữ liệu cá nhân của mình đối với một số loại dữ liệu cá nhân theo thỏa thuận với bên kiểm soát dữ liệu cá nhân, bên kiểm soát và xử lý dữ liệu cá nhân; đề nghị bên kiểm soát dữ liệu cá nhân, bên kiểm soát và xử lý dữ liệu cá nhân chỉnh sửa dữ liệu cá nhân của mình.
> 
> K.2. Bên kiểm soát dữ liệu cá nhân, bên kiểm soát và xử lý dữ liệu cá nhân chỉnh sửa dữ liệu cá nhân sau khi chủ thể dữ liệu cá nhân yêu cầu hoặc chỉnh sửa dữ liệu cá nhân theo quy định của pháp luật; yêu cầu bên xử lý dữ liệu cá nhân, bên thứ ba chỉnh sửa dữ liệu cá nhân của chủ thể dữ liệu cá nhân.

#### Phần codebase liên quan

BookingRosterService update; Account/profile update APIs.

---

### Đ.14 K.1,3,5–6 — Xóa, hủy, khử nhận dạng dữ liệu cá nhân

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Lưu trữ / xóa / ẩn danh  
**Trạng thái:** Mapped

#### Nội dung điều khoản

> K.1. Việc xóa, hủy dữ liệu cá nhân được thực hiện trong các trường hợp sau đây:
> a) Chủ thể dữ liệu cá nhân có yêu cầu và chấp nhận các rủi ro, thiệt hại có thể xảy ra đối với mình…;
> b) Đã hoàn thành mục đích xử lý dữ liệu cá nhân;
> c) Hết thời hạn lưu trữ theo quy định của pháp luật;
> d) Thực hiện theo quyết định của cơ quan nhà nước có thẩm quyền;
> đ) Thực hiện theo thỏa thuận;
> e) Trường hợp khác theo quy định của pháp luật.
> 
> K.3. … Việc xóa, hủy dữ liệu cá nhân phải được thực hiện bằng các biện pháp an toàn; ngăn chặn hoạt động xâm nhập và khôi phục trái phép dữ liệu cá nhân đã bị xóa, hủy.
> 
> K.5. … Trường hợp không thể xóa, hủy … vì lý do chính đáng … phải thông báo để chủ thể dữ liệu cá nhân biết.
> 
> K.6. Việc khử nhận dạng…: kiểm soát chặt chẽ; không được tái nhận dạng sau khi đã khử nhận dạng, trừ trường hợp pháp luật có quy định khác.

#### Phần codebase liên quan

PostTourRetentionJob; Face/Media/Telemetry/LivestreamRetentionService; RosterRetentionService.anonymize(); RetentionLegalHoldService (giữ khi incident mở).

---

### Đ.15–16 — Cung cấp và công khai dữ liệu cá nhân

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Media / livestream  
**Trạng thái:** Partial

#### Nội dung điều khoản

> Đ.15 (trích): Cung cấp cho cơ quan, tổ chức, cá nhân khác khi được chủ thể dữ liệu cá nhân đồng ý, trừ trường hợp pháp luật có quy định khác.
> 
> Đ.16 (trích): Công khai khi có sự đồng ý của chủ thể dữ liệu cá nhân; … phải kiểm soát và giám sát chặt chẽ việc công khai … để bảo đảm tuân thủ đúng mục đích, phạm vi…

#### Phần codebase liên quan

Media access / assertCanViewChildMedia; LivestreamAccessService; MediaFaceMatch masked names. Consent MEDIA/LIVE = always-pass (điều khoản tour).

---

### Đ.19 K.1a,d — Xử lý không cần sự đồng ý

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Vận hành / tổ chức  
**Trạng thái:** Mapped

#### Nội dung điều khoản

> K.1. Các trường hợp xử lý dữ liệu cá nhân không cần sự đồng ý của chủ thể dữ liệu cá nhân bao gồm:
> a) Để bảo vệ tính mạng, sức khỏe, danh dự, nhân phẩm, quyền, lợi ích hợp pháp của chủ thể dữ liệu cá nhân hoặc người khác trong trường hợp cấp bách; bảo vệ quyền hoặc lợi ích chính đáng của mình, của người khác hoặc lợi ích của Nhà nước, của cơ quan tổ chức một cách cần thiết trước hành vi xâm phạm lợi ích nói trên. Bên kiểm soát … có trách nhiệm chứng minh trường hợp này;
> …
> d) Thực hiện thỏa thuận của chủ thể dữ liệu cá nhân với cơ quan, tổ chức, cá nhân có liên quan theo quy định của pháp luật;
> đ) Trường hợp khác theo quy định của pháp luật.

#### Phần codebase liên quan

a) features/incident — báo sự cố khẩn, evidence, thông báo PH. d) Có thể viện dẫn điều khoản tour bắt buộc cho GPS/media/live (cần chứng minh thỏa thuận hợp lệ).

---

### Đ.20 K.1–2 — Chuyển dữ liệu cá nhân xuyên biên giới

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Vận hành / tổ chức  
**Trạng thái:** Gap

#### Nội dung điều khoản

> K.1. Các trường hợp chuyển dữ liệu cá nhân xuyên biên giới bao gồm:
> a) Chuyển dữ liệu cá nhân đang lưu trữ tại Việt Nam đến hệ thống lưu trữ dữ liệu đặt ngoài lãnh thổ nước Cộng hòa xã hội chủ nghĩa Việt Nam;
> b) Cơ quan, tổ chức, cá nhân tại Việt Nam chuyển dữ liệu cá nhân cho tổ chức, cá nhân ở nước ngoài;
> c) Cơ quan, tổ chức, cá nhân tại Việt Nam hoặc ở nước ngoài sử dụng nền tảng ở ngoài lãnh thổ nước Cộng hòa xã hội chủ nghĩa Việt Nam để xử lý dữ liệu cá nhân được thu thập tại Việt Nam.
> 
> K.2. … phải lập hồ sơ đánh giá tác động chuyển dữ liệu cá nhân xuyên biên giới và gửi 01 bản chính cho cơ quan chuyên trách bảo vệ dữ liệu cá nhân trong thời gian 60 ngày kể từ ngày đầu tiên chuyển…

#### Phần codebase liên quan

Phụ thuộc hosting (Supabase / S3 / Cloudinary / LiveKit). Không có module hồ sơ đánh giá xuyên biên giới trong code.

---

### Đ.21 K.1,7 — Đánh giá tác động xử lý dữ liệu cá nhân (DPIA)

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Vận hành / tổ chức  
**Trạng thái:** Gap

#### Nội dung điều khoản

> K.1. Bên kiểm soát dữ liệu cá nhân, bên kiểm soát và xử lý dữ liệu cá nhân lập, lưu trữ hồ sơ đánh giá tác động xử lý dữ liệu cá nhân và gửi 01 bản chính cho cơ quan chuyên trách bảo vệ dữ liệu cá nhân trong thời gian 60 ngày kể từ ngày đầu tiên xử lý dữ liệu cá nhân, trừ trường hợp quy định tại khoản 6 Điều này.
> 
> K.7. Chính phủ quy định thành phần hồ sơ, điều kiện, trình tự, thủ tục đánh giá tác động xử lý dữ liệu cá nhân.
> 
> → Chi tiết tại NĐ 356/2025 Điều 19–20.

#### Phần codebase liên quan

KTBMS-LEGAL-001 là đối chiếu nội bộ — chưa phải hồ sơ DPIA nộp cơ quan. Không có artifact DPIA trong repo.

---

### Đ.22 K.1–2 — Cập nhật hồ sơ đánh giá tác động

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Vận hành / tổ chức  
**Trạng thái:** Gap

#### Nội dung điều khoản

> K.1. Hồ sơ đánh giá tác động xử lý dữ liệu cá nhân và hồ sơ đánh giá tác động chuyển dữ liệu cá nhân xuyên biên giới được cập nhật định kỳ 06 tháng khi có sự thay đổi hoặc cập nhật ngay trong các trường hợp quy định tại khoản 2 Điều này.
> 
> K.2. Các trường hợp thay đổi cần cập nhật ngay bao gồm:
> a) Khi cơ quan, tổ chức, đơn vị được tổ chức lại, chấm dứt hoạt động, giải thể, phá sản…;
> b) Khi có sự thay đổi thông tin về tổ chức, cá nhân cung cấp dịch vụ bảo vệ dữ liệu cá nhân;
> c) Khi phát sinh hoặc thay đổi ngành, nghề, dịch vụ kinh doanh liên quan đến xử lý dữ liệu cá nhân đã đăng ký…

#### Phần codebase liên quan

Chưa có quy trình cập nhật hồ sơ DPIA trong hệ thống/vận hành sản phẩm.

---

### Đ.23 K.1–2 — Thông báo vi phạm quy định về bảo vệ dữ liệu cá nhân

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Thiếu trong hệ thống  
**Trạng thái:** Gap

#### Nội dung điều khoản

> K.1. Bên kiểm soát dữ liệu cá nhân, bên kiểm soát và xử lý dữ liệu cá nhân, bên thứ ba phát hiện vi phạm quy định về bảo vệ dữ liệu cá nhân có thể gây tổn hại đến quốc phòng, an ninh quốc gia, trật tự, an toàn xã hội hoặc xâm phạm đến tính mạng, sức khỏe, danh dự, nhân phẩm, tài sản của chủ thể dữ liệu cá nhân thì phải thông báo cho cơ quan chuyên trách bảo vệ dữ liệu cá nhân chậm nhất là 72 giờ kể từ khi phát hiện hành vi vi phạm. Trường hợp bên xử lý dữ liệu cá nhân phát hiện hành vi vi phạm phải thông báo kịp thời cho bên kiểm soát…
> 
> K.2. … phải lập biên bản xác nhận về việc xảy ra hành vi vi phạm…, phối hợp với cơ quan chuyên trách…

#### Phần codebase liên quan

Chưa có workflow breach notification / SLA 72 giờ trong hệ thống.

---

### Đ.24 K.2 — Bảo vệ DLCN của trẻ em — đại diện & đồng ý

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Đồng ý / quyền chủ thể  
**Trạng thái:** Partial

#### Nội dung điều khoản

> K.2. Đối với trẻ em, người bị mất hoặc hạn chế năng lực hành vi dân sự hoặc người có khó khăn trong nhận thức, làm chủ hành vi thì người đại diện theo pháp luật thay mặt thực hiện các quyền của chủ thể dữ liệu cá nhân, trừ các trường hợp quy định tại khoản 1 Điều 19 của Luật này. Việc xử lý dữ liệu cá nhân của trẻ em nhằm công bố, tiết lộ thông tin về đời sống riêng tư, bí mật cá nhân của trẻ em từ đủ 07 tuổi trở lên thì phải có sự đồng ý của trẻ em và người đại diện theo pháp luật.

#### Phần codebase liên quan

Câu 1: Parent consent / ParentChildLink — PH thay mặt HS cho FACE. Câu 2: media/livestream chưa thu đồng ý trẻ ≥7 khi công bố đời tư → Gap.

---

### Đ.24 K.3 — Ngừng xử lý DLCN trẻ em

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Đồng ý / quyền chủ thể  
**Trạng thái:** Partial

#### Nội dung điều khoản

> K.3. Ngừng xử lý dữ liệu cá nhân của trẻ em… trong trường hợp sau đây:
> a) Người đã đồng ý quy định tại khoản 2 Điều này rút lại sự đồng ý cho phép xử lý dữ liệu cá nhân của trẻ em…, trừ trường hợp pháp luật có quy định khác;
> b) Theo yêu cầu của cơ quan có thẩm quyền khi có đủ căn cứ chứng minh việc xử lý dữ liệu cá nhân có thể xâm phạm đến quyền, lợi ích hợp pháp của trẻ em…, trừ trường hợp pháp luật có quy định khác.

#### Phần codebase liên quan

Rút FACE → ConsentGate chặn. Media/GPS không ngừng theo từng học sinh khi PH rút. Legal hold / admin can can thiệp.

---

### Đ.26 K.1a,3 — Bảo vệ DLCN đối với thông tin sức khỏe

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Sức khỏe  
**Trạng thái:** Partial

#### Nội dung điều khoản

> K.1. Việc bảo vệ dữ liệu cá nhân đối với các thông tin sức khỏe và trong hoạt động kinh doanh bảo hiểm được quy định như sau:
> a) Phải có sự đồng ý của chủ thể dữ liệu cá nhân trong quá trình thu thập, xử lý dữ liệu cá nhân, trừ trường hợp quy định tại khoản 1 Điều 19 của Luật này;
> b) Áp dụng đầy đủ quy định về bảo vệ dữ liệu cá nhân, quy định khác của pháp luật có liên quan.
> 
> K.3. Tổ chức, cá nhân phát triển ứng dụng về y tế, ứng dụng về kinh doanh bảo hiểm phải tuân thủ đầy đủ quy định về bảo vệ dữ liệu cá nhân.

#### Phần codebase liên quan

RosterStudentMedical (allergies, conditions, meds — AES); gate G17 meal allergy. Consent y tế riêng còn mỏng so roster.

---

### Đ.30 K.1–4 — BVDLCN trong big data, AI, cloud

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** AI / big data  
**Trạng thái:** Partial

#### Nội dung điều khoản

> K.1. Dữ liệu cá nhân trong môi trường dữ liệu lớn, trí tuệ nhân tạo, chuỗi khối, vũ trụ ảo và điện toán đám mây phải được xử lý đúng mục đích và giới hạn trong phạm vi cần thiết, bảo đảm quyền, lợi ích hợp pháp của chủ thể dữ liệu cá nhân.
> 
> K.2. Việc xử lý … phải tuân thủ quy định của Luật này và quy định khác của pháp luật có liên quan…
> 
> K.3. Hệ thống và dịch vụ … phải được tích hợp các biện pháp bảo mật dữ liệu cá nhân phù hợp; phải sử dụng phương thức xác thực, định danh phù hợp và phân quyền truy cập để xử lý dữ liệu cá nhân.
> 
> K.4. Việc xử lý dữ liệu cá nhân bằng trí tuệ nhân tạo phải thực hiện phân loại theo mức độ rủi ro để có biện pháp bảo vệ dữ liệu cá nhân phù hợp.

#### Phần codebase liên quan

features/aiassistant + Knowledge Base; InsightFace; Elasticsearch; cloud object storage. MFA chưa bắt buộc toàn hệ thống.

---

### Đ.31 K.1–3 — Dữ liệu vị trí cá nhân

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Định vị (GPS)  
**Trạng thái:** Partial

#### Nội dung điều khoản

> K.1. Dữ liệu vị trí cá nhân là dữ liệu được xác định thông qua công nghệ định vị để biết vị trí và giúp xác định con người cụ thể.
> 
> K.3. Việc bảo vệ dữ liệu cá nhân đối với dữ liệu vị trí cá nhân được quy định như sau:
> a) Không áp dụng việc theo dõi định vị qua thẻ nhận dạng tần số vô tuyến và các công nghệ khác, trừ trường hợp có sự đồng ý của chủ thể dữ liệu cá nhân hoặc trường hợp có yêu cầu của cơ quan có thẩm quyền theo quy định của pháp luật hoặc trường hợp pháp luật có quy định khác;
> b) Tổ chức, cá nhân cung cấp nền tảng ứng dụng di động phải thông báo cho người sử dụng về việc sử dụng dữ liệu vị trí cá nhân; có biện pháp ngăn chặn việc thu thập dữ liệu vị trí cá nhân của tổ chức, cá nhân không liên quan; cung cấp cho người sử dụng các tùy chọn theo dõi vị trí cá nhân.

#### Phần codebase liên quan

features/tracking: TelemetryEvent, TelemetryIngestService, MQTT GPS devices. ConsentGate GPS always-pass. SELECTED_STUDENT thiếu opt-in riêng.

---

### Đ.31 K.2,4 — Dữ liệu sinh trắc học

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Sinh trắc (FACE)  
**Trạng thái:** Mapped

#### Nội dung điều khoản

> K.2. Dữ liệu sinh trắc học là dữ liệu về thuộc tính vật lý, đặc điểm sinh học cá biệt và ổn định của một người để xác định người đó.
> 
> K.4. Việc bảo vệ dữ liệu sinh trắc học quy định như sau:
> a) Cơ quan, tổ chức, cá nhân thu thập và xử lý dữ liệu sinh trắc học phải có biện pháp bảo mật vật lý đối với thiết bị lưu trữ và truyền tải dữ liệu sinh trắc học của mình; hạn chế quyền truy cập vào dữ liệu sinh trắc học; có hệ thống theo dõi để phòng ngừa, phát hiện hành vi xâm phạm dữ liệu sinh trắc học; tuân thủ quy định của pháp luật và tiêu chuẩn quốc tế có liên quan;
> b) Trường hợp xử lý dữ liệu sinh trắc học gây thiệt hại cho chủ thể dữ liệu cá nhân thì tổ chức, cá nhân thu thập và xử lý dữ liệu sinh trắc học phải thông báo cho chủ thể dữ liệu cá nhân đó theo quy định của Chính phủ.

#### Phần codebase liên quan

FaceVectorService/Controller; InsightFace + ONNX mobile; face_embedding; FaceAttendanceMatchLog; ConsentGate FACE_ATTENDANCE; FaceRetentionService.

---

### Đ.32 K.1–4 — Ghi âm, ghi hình tại nơi công cộng / hoạt động công cộng

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Media / livestream  
**Trạng thái:** Partial

#### Nội dung điều khoản

> K.1. … được ghi âm, ghi hình và xử lý dữ liệu cá nhân thu được … mà không cần có sự đồng ý … trong các trường hợp: a) nhiệm vụ quốc phòng, an ninh…; b) âm thanh, hình ảnh… thu được từ các hoạt động công cộng… mà không làm tổn hại đến danh dự, nhân phẩm, uy tín…; c) trường hợp khác theo quy định của pháp luật.
> 
> K.2. … có trách nhiệm thông báo hoặc bằng hình thức thông tin khác để chủ thể dữ liệu cá nhân biết được mình đang bị ghi âm, ghi hình…
> 
> K.3. Dữ liệu cá nhân thu được chỉ được xử lý, sử dụng phù hợp với mục đích xử lý…
> 
> K.4. … chỉ được lưu trữ trong khoảng thời gian cần thiết để phục vụ mục đích thu thập… Khi hết thời hạn lưu trữ, dữ liệu cá nhân phải được xóa, hủy…

#### Phần codebase liên quan

LivestreamService + TourMedia (tour ≠ “nơi công cộng” thuần túy — cần căn cứ đồng ý/thỏa thuận). Retention media/livestream ~30 ngày sau COMPLETED (V87).

---

### Đ.33 K.2 — Lực lượng bảo vệ dữ liệu cá nhân

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Vận hành / tổ chức  
**Trạng thái:** Ops

#### Nội dung điều khoản

> K.2. Cơ quan, tổ chức có trách nhiệm chỉ định bộ phận, nhân sự đủ điều kiện năng lực bảo vệ dữ liệu cá nhân hoặc thuê tổ chức, cá nhân cung cấp dịch vụ bảo vệ dữ liệu cá nhân.
> 
> → Chi tiết điều kiện/nhiệm vụ tại NĐ 356/2025 Điều 13–14.

#### Phần codebase liên quan

Nghĩa vụ tổ chức vận hành — không có entity/role DPO trong code.

---

### Đ.37 K.1–3 — Trách nhiệm bên KS / XL / KS&XL

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Vận hành / tổ chức  
**Trạng thái:** Ops

#### Nội dung điều khoản

> K.1 (trích trách nhiệm bên kiểm soát): nêu rõ trách nhiệm trong thỏa thuận/hợp đồng; quyết định mục đích và phương tiện xử lý; biện pháp quản lý–kỹ thuật; thông báo vi phạm (Đ.23); lựa chọn bên xử lý phù hợp; bảo đảm quyền chủ thể (Đ.4); chịu trách nhiệm thiệt hại; ngăn thu thập trái phép; phối hợp Bộ Công an…
> 
> K.2 (trích bên xử lý): chỉ tiếp nhận sau thỏa thuận/hợp đồng; xử lý đúng thỏa thuận; biện pháp bảo vệ; chịu trách nhiệm trước bên KS…
> 
> K.3. Bên kiểm soát và xử lý dữ liệu cá nhân có trách nhiệm thực hiện đầy đủ các quy định tại khoản 1 và khoản 2 Điều này.

#### Phần codebase liên quan

VentourKids = KS&XL; InsightFace/cloud = bên XL. PrivacyPolicy + Terms; DPA vendor ngoài code.

---

### Đ.38 K.2–3 — Hiệu lực — miễn/giảm DPIA–DPO cho DNNVV

**Văn bản:** Luật 91/2025/QH15  
**Nhóm:** Vận hành / tổ chức  
**Trạng thái:** Ops

#### Nội dung điều khoản

> K.2. Doanh nghiệp nhỏ, doanh nghiệp khởi nghiệp được quyền lựa chọn thực hiện hoặc không thực hiện quy định tại Điều 21, Điều 22 và khoản 2 Điều 33 của Luật này trong thời gian 05 năm kể từ ngày Luật này có hiệu lực thi hành, trừ doanh nghiệp nhỏ, doanh nghiệp khởi nghiệp kinh doanh dịch vụ xử lý dữ liệu cá nhân, trực tiếp xử lý dữ liệu cá nhân nhạy cảm hoặc xử lý dữ liệu cá nhân của số lượng lớn chủ thể dữ liệu cá nhân.
> 
> K.3. Hộ kinh doanh, doanh nghiệp siêu nhỏ không phải thực hiện quy định tại Điều 21, Điều 22 và khoản 2 Điều 33…, trừ … kinh doanh dịch vụ xử lý dữ liệu cá nhân, trực tiếp xử lý dữ liệu cá nhân nhạy cảm hoặc xử lý dữ liệu cá nhân của số lượng lớn chủ thể dữ liệu cá nhân.

#### Phần codebase liên quan

VentourKids xử lý sinh trắc + vị trí + sức khỏe trẻ hàng loạt → khả năng KHÔNG được miễn Đ.21/22/33.2.

---

## Phần B — Nghị định 356/2025/NĐ-CP

### Đ.3 mục 1–11 — Danh mục dữ liệu cá nhân cơ bản

**Văn bản:** NĐ 356/2025/NĐ-CP  
**Nhóm:** Phân loại DLCN  
**Trạng thái:** Mapped

#### Nội dung điều khoản

> Dữ liệu cá nhân cơ bản bao gồm:
> 1. Họ, chữ đệm và tên khai sinh, tên gọi khác (nếu có);
> 2. Ngày, tháng, năm sinh; ngày, tháng, năm chết hoặc mất tích;
> 3. Giới tính;
> 4. Nơi sinh, nơi đăng ký khai sinh, nơi đăng ký thường trú, nơi đăng ký tạm trú, nơi ở hiện tại, quê quán, địa chỉ liên hệ;
> 5. Quốc tịch;
> 6. Hình ảnh của cá nhân;
> 7. Số điện thoại, số định danh cá nhân, số hộ chiếu, số giấy phép lái xe, số biển số xe;
> 8. Tình trạng hôn nhân;
> 9. Thông tin về mối quan hệ gia đình (cha mẹ, con, vợ, chồng);
> 10. Thông tin về tài khoản số của cá nhân;
> 11. Các thông tin khác gắn liền với một con người cụ thể hoặc giúp xác định một con người cụ thể không thuộc quy định tại Điều 4 Nghị định này.

#### Phần codebase liên quan

BookingRosterStudent (họ tên, DOB, giới tính, SĐT/email PH); ParentChildLink (quan hệ); TourMedia (hình ảnh); Account.

---

### Đ.4 K.1 — Danh mục dữ liệu cá nhân nhạy cảm

**Văn bản:** NĐ 356/2025/NĐ-CP  
**Nhóm:** Phân loại DLCN  
**Trạng thái:** Mapped

#### Nội dung điều khoản

> K.1. Dữ liệu cá nhân nhạy cảm bao gồm:
> a) Dữ liệu tiết lộ nguồn gốc chủng tộc, nguồn gốc dân tộc;
> b) Quan điểm về chính trị, tôn giáo, tín ngưỡng;
> c) Thông tin về đời sống riêng tư, bí mật cá nhân, bí mật gia đình;
> d) Tình trạng sức khỏe;
> đ) Dữ liệu sinh trắc học, đặc điểm di truyền;
> e) Dữ liệu tiết lộ đời sống tình dục, xu hướng tình dục của cá nhân;
> g) Dữ liệu về tội phạm, vi phạm pháp luật được thu thập, lưu trữ bởi các cơ quan thực thi pháp luật;
> h) Vị trí của cá nhân được xác định qua dịch vụ định vị;
> i) Thông tin tên đăng nhập và mật khẩu truy cập tài khoản định danh điện tử của cá nhân; hình ảnh thẻ căn cước, thẻ căn cước công dân, chứng minh nhân dân;
> k) … thông tin tài chính, tín dụng…;
> l) Dữ liệu theo dõi hành vi, hoạt động sử dụng dịch vụ viễn thông, mạng xã hội, dịch vụ truyền thông trực tuyến…;
> m) Dữ liệu cá nhân khác được pháp luật quy định cần giữ bí mật hoặc cần có biện pháp bảo mật chặt chẽ.

#### Phần codebase liên quan

d → RosterStudentMedical; đ → face_embedding; h → TelemetryEvent; i → passwordHash; l → có thể liên quan livestream/media analytics.

---

### Đ.4 K.2 — Biện pháp khi xử lý DLCN nhạy cảm

**Văn bản:** NĐ 356/2025/NĐ-CP  
**Nhóm:** Bảo mật kỹ thuật  
**Trạng thái:** Partial

#### Nội dung điều khoản

> K.2. Trong quá trình xử lý dữ liệu cá nhân nhạy cảm, cơ quan, tổ chức phải thiết lập quy định phân quyền giới hạn truy cập, quy trình xử lý và các biện pháp bảo mật.

#### Phần codebase liên quan

RBAC @PreAuthorize; ConsentGate FACE; TripFieldGrant. Cần siết row-level parent↔child (GAP-40/43).

---

### Đ.5 K.2 — Thời hạn — rút đồng ý / hạn chế / phản đối

**Văn bản:** NĐ 356/2025/NĐ-CP  
**Nhóm:** Đồng ý / quyền chủ thể  
**Trạng thái:** Partial

#### Nội dung điều khoản

> K.2. Khi nhận được yêu cầu rút lại sự đồng ý cho phép xử lý dữ liệu cá nhân, hạn chế xử lý dữ liệu cá nhân, phản đối xử lý dữ liệu cá nhân theo đúng thủ tục của chủ thể dữ liệu cá nhân, bên kiểm soát dữ liệu cá nhân, bên kiểm soát và xử lý dữ liệu cá nhân phải phản hồi trong thời hạn 02 ngày làm việc, cung cấp đầy đủ thông tin cho chủ thể dữ liệu cá nhân về thủ tục ngừng xử lý dữ liệu cá nhân và thực hiện trong thời hạn 15 ngày, trừ trường hợp xử lý dữ liệu cá nhân không cần sự đồng ý … theo Điều 19 Luật. Trường hợp cần yêu cầu bên xử lý … ngừng xử lý … thì thực hiện trong thời hạn 20 ngày.
> 
> … gia hạn tối đa 01 lần … không quá 15 ngày…

#### Phần codebase liên quan

Gate FACE gần realtime khi rút. Chưa có ticket/SLA tracking theo 2/15/20 ngày.

---

### Đ.5 K.3 — Thời hạn — xem / chỉnh sửa / cung cấp

**Văn bản:** NĐ 356/2025/NĐ-CP  
**Nhóm:** Lưu trữ / xóa / ẩn danh  
**Trạng thái:** Partial

#### Nội dung điều khoản

> K.3. Khi nhận được yêu cầu xem, chỉnh sửa hoặc yêu cầu chỉnh sửa dữ liệu cá nhân, cung cấp dữ liệu cá nhân theo đúng thủ tục … phải phản hồi trong thời hạn 02 ngày làm việc … và thực hiện trong thời hạn 10 ngày. Trường hợp cần yêu cầu bên xử lý … thì thực hiện trong thời hạn 15 ngày.
> 
> … gia hạn tối đa 01 lần … không quá 10 ngày…

#### Phần codebase liên quan

Roster/Account update có; chưa workflow SLA 2/10 ngày.

---

### Đ.5 K.4 — Thời hạn — xóa dữ liệu cá nhân

**Văn bản:** NĐ 356/2025/NĐ-CP  
**Nhóm:** Lưu trữ / xóa / ẩn danh  
**Trạng thái:** Partial

#### Nội dung điều khoản

> K.4. Khi nhận được yêu cầu xóa dữ liệu cá nhân theo đúng thủ tục … phải phản hồi trong thời hạn 02 ngày làm việc … và thực hiện trong thời hạn 20 ngày. Trường hợp cần yêu cầu bên xử lý … cung cấp, xóa, hạn chế xử lý … thì thực hiện trong thời hạn 30 ngày.
> 
> … gia hạn tối đa 01 lần … không quá 20 ngày…

#### Phần codebase liên quan

POST /api/v1/privacy/anonymization-requests + retention jobs. Chưa enforce deadline NĐ.

---

### Đ.6 K.1–4 — Phương thức thể hiện sự đồng ý

**Văn bản:** NĐ 356/2025/NĐ-CP  
**Nhóm:** Đồng ý / quyền chủ thể  
**Trạng thái:** Partial

#### Nội dung điều khoản

> K.1. Các phương thức xin sự đồng ý … phải bảo đảm khả năng kiểm chứng được về việc xác định chủ thể dữ liệu cá nhân đã thực hiện sự đồng ý, thời điểm và nội dung được đồng ý, bao gồm:
> … c) Cú pháp đồng ý qua tin nhắn điện thoại;
> d) Qua thư điện tử, trên trang thông tin điện tử, nền tảng, ứng dụng có thiết lập kỹ thuật xin sự đồng ý;
> …
> 
> K.2. Bên kiểm soát … phải lưu trữ sự đồng ý của chủ thể dữ liệu. Trong trường hợp có tranh chấp, trách nhiệm chứng minh sự đồng ý … thuộc về bên kiểm soát…
> 
> K.3. … không được thiết lập phương thức mặc định đồng ý hoặc tạo ra các chỉ dẫn không rõ ràng, gây hiểu lầm giữa đồng ý và không đồng ý…
> 
> K.4. Đối với việc xin sự đồng ý xử lý dữ liệu cá nhân nhạy cảm, chủ thể dữ liệu phải được thông báo rằng dữ liệu cần xử lý là dữ liệu cá nhân nhạy cảm.

#### Phần codebase liên quan

Public consent link + OTP + consent_proof. FACE default-deny. Copy consent package cần nêu rõ FACE = sinh trắc nhạy cảm (Đ.6 K.4).

---

### Đ.9 (trích) — Bảo vệ DLCN trong xử lý dữ liệu lớn

**Văn bản:** NĐ 356/2025/NĐ-CP  
**Nhóm:** Bảo mật kỹ thuật  
**Trạng thái:** Partial

#### Nội dung điều khoản

> NĐ quy định biện pháp bảo vệ khi xử lý dữ liệu lớn, trong đó (trích tinh thần Đ.9): sử dụng phương thức xác thực mạnh, yêu cầu tối thiểu xác thực đa yếu tố … phù hợp với mức độ nhạy cảm của dữ liệu cá nhân; phân quyền truy cập để đảm bảo chỉ những người có quyền mới có thể truy cập dữ liệu cá nhân.

#### Phần codebase liên quan

Elasticsearch search; JWT auth; phân quyền RBAC. MFA chưa bắt buộc toàn hệ thống.

---

### Đ.10 (trích) — Bảo vệ DLCN trong hệ thống trí tuệ nhân tạo

**Văn bản:** NĐ 356/2025/NĐ-CP  
**Nhóm:** AI / big data  
**Trạng thái:** Partial

#### Nội dung điều khoản

> NĐ quy định chi tiết Luật Đ.30 về BVDLCN trong AI: xử lý đúng mục đích, biện pháp bảo mật, kiểm soát rủi ro khi dùng AI xử lý DLCN.

#### Phần codebase liên quan

features/aiassistant — policy không đưa GPS / biometrics / health / chi tiết incident vào prompt.

---

### Đ.12 (trích) — Bảo vệ DLCN trong điện toán đám mây

**Văn bản:** NĐ 356/2025/NĐ-CP  
**Nhóm:** Vận hành / tổ chức  
**Trạng thái:** Ops

#### Nội dung điều khoản

> Khi dùng dịch vụ điện toán đám mây: nêu rõ trong hợp đồng việc chấp hành pháp luật VN về BVDLCN; cung cấp thông tin bộ phận/nhân sự BVDLCN; tuân thủ thời hạn xử lý, yêu cầu xóa/hủy DLCN; chấp hành thủ tục hành chính liên quan.

#### Phần codebase liên quan

S3 / Cloudinary / Supabase / LiveKit — điều khoản vendor & DPA ngoài codebase.

---

### Đ.13–14 — Điều kiện & nhiệm vụ nhân sự / bộ phận BVDLCN

**Văn bản:** NĐ 356/2025/NĐ-CP  
**Nhóm:** Vận hành / tổ chức  
**Trạng thái:** Gap

#### Nội dung điều khoản

> Đ.13 K.1. Việc chỉ định nhân sự bảo vệ dữ liệu cá nhân hoặc bộ phận bảo vệ dữ liệu cá nhân phải được thực hiện bằng văn bản chính thức của cơ quan, tổ chức đó; thể hiện việc phân công, chức năng nhiệm vụ, quyền hạn…
> 
> Đ.14 (trích nhiệm vụ): … thực hiện lập hồ sơ đánh giá tác động chuyển dữ liệu cá nhân xuyên biên giới, hồ sơ đánh giá tác động xử lý dữ liệu cá nhân, tiếp nhận và báo cáo vi phạm về bảo vệ dữ liệu cá nhân…

#### Phần codebase liên quan

Chưa có role/module DPO trong hệ thống.

---

### Đ.17–18 — Chi tiết chuyển DLCN xuyên biên giới & hồ sơ

**Văn bản:** NĐ 356/2025/NĐ-CP  
**Nhóm:** Vận hành / tổ chức  
**Trạng thái:** Gap

#### Nội dung điều khoản

> Đ.17: quy định các trường hợp chuyển xuyên biên giới và trường hợp không phải đánh giá tác động (bổ sung Luật Đ.20 K.6).
> 
> Đ.18: Hồ sơ đánh giá tác động chuyển DLCN xuyên biên giới gồm Báo cáo theo Mẫu số 09, bản sao hợp đồng/văn bản chuyển giao, chính sách/quy trình BVDLCN; nộp trong 60 ngày kể từ ngày tiến hành chuyển.

#### Phần codebase liên quan

Không có module hồ sơ Mẫu 09; phụ thuộc kiến trúc hosting có ra nước ngoài hay không.

---

### Đ.19–20 — Hồ sơ DPIA xử lý DLCN & cập nhật

**Văn bản:** NĐ 356/2025/NĐ-CP  
**Nhóm:** Vận hành / tổ chức  
**Trạng thái:** Gap

#### Nội dung điều khoản

> Đ.19: Hồ sơ gồm Báo cáo theo Mẫu số 10, bản sao hợp đồng/thỏa thuận xử lý DLCN, chính sách/quy trình BVDLCN; nộp trong 60 ngày kể từ ngày tiến hành xử lý.
> 
> Đ.20: Cập nhật định kỳ 06 tháng khi phát sinh mục đích/bên xử lý mới; cập nhật ngay trong 10 ngày khi tổ chức lại/đổi dịch vụ BVDLCN/đổi ngành nghề…

#### Phần codebase liên quan

Gap vận hành. KTBMS-LEGAL-001 hỗ trợ nội dung phân tích nhưng không thay hồ sơ nộp.

---

### Đ.21 K.5 — Dịch vụ xử lý DLCN — phần mềm giáo dục giám sát

**Văn bản:** NĐ 356/2025/NĐ-CP  
**Nhóm:** Phân loại DLCN  
**Trạng thái:** Mapped

#### Nội dung điều khoản

> K.5. Dịch vụ thu thập, xử lý dữ liệu cá nhân qua ứng dụng, phần mềm giáo dục có yếu tố giám sát như điểm danh, ghi hình, chấm điểm hành vi, nhận diện cảm xúc.

#### Phần codebase liên quan

Định danh sản phẩm: attendance + face recognition + livestream + GPS giám sát tour học sinh → thuộc loại Đ.21 K.5.

---

### Đ.21 K.9 — Dịch vụ nền tảng cung cấp dữ liệu vị trí cá nhân

**Văn bản:** NĐ 356/2025/NĐ-CP  
**Nhóm:** Định vị (GPS)  
**Trạng thái:** Mapped

#### Nội dung điều khoản

> K.9. Dịch vụ nền tảng ứng dụng cung cấp dữ liệu vị trí cá nhân.

#### Phần codebase liên quan

Tracking MQTT ingest + location APIs cho operation plan / tour.

---

### Đ.22–23 — Điều kiện & trách nhiệm tổ chức kinh doanh dịch vụ XL DLCN

**Văn bản:** NĐ 356/2025/NĐ-CP  
**Nhóm:** Vận hành / tổ chức  
**Trạng thái:** Ops

#### Nội dung điều khoản

> Đ.22: Điều kiện thành lập theo pháp luật VN; nhân sự (người đứng đầu chuyên môn là công dân VN thường trú tại VN; tối thiểu 03 nhân sự đủ điều kiện Đ.13 K.2); hạ tầng phù hợp; hồ sơ DPIA/xuyên biên giới đạt yêu cầu nếu có.
> 
> Đ.23: Trách nhiệm của tổ chức kinh doanh dịch vụ xử lý dữ liệu cá nhân (tuân thủ BVDLCN, hợp đồng với bên KS, biện pháp bảo mật…).

#### Phần codebase liên quan

Nếu VentourKids cung cấp dịch vụ XL DLCN cho trường/lữ hành → nghĩa vụ tổ chức theo Đ.22–23 (ngoài code).

---

