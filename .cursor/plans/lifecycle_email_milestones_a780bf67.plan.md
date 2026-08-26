---
name: Lifecycle email milestones
overview: Bổ sung email đúng các mốc quyết định (không spam mọi status) cho Sales, trường, TO, TM, HDV và phụ huynh — tái sử dụng in-app/push hiện có, thêm một API mail generic và gắn vào listener đã có.
todos:
  - id: generic-mail
    content: Thêm EmailClient.sendLifecycleNotice + SmtpEmailClient + helper skip actor/blank email
    status: completed
  - id: booking-hooks
    content: Mail đề xuất / từ chối / chấp nhận / CONFIRMED / CANCEL trong BookingNotificationListener
    status: completed
  - id: contract-event
    content: Publish event từ ContractServiceImpl.submitReview (+ duyệt/trả nếu có) và mail TM/sale
    status: completed
  - id: opplan-incident
    content: Mail sĩ số, duyệt kế hoạch, READY/start/complete, sự cố
    status: completed
  - id: tests
    content: "SmtpEmailClientTest + listener tests cho reject\to→sale và CONFIRMED\to→ops"
    status: completed
isProject: false
---

# Mốc gửi mail từ đầu đến cuối

In-app + FCM đã có ở hầu hết mốc. Mail hiện chỉ: OTP, mời PH, consent, nhắc face, **gán booking cho sale**, **báo trường đổi sale**, **HDV khi plan READY**.

Lần này: **chỉ mốc quyết định**. Không mail toàn bộ sales khi booking vào hàng đợi. Không mail GPS lost (quá dày). Không gửi cho người vừa bấm hành động. Bỏ qua account không có email / trường OFFLINE không có tài khoản.

```mermaid
flowchart LR
  submit[Booking_submit]
  assign[Gan_sale]
  proposal[Gui_de_xuat]
  reject[Tu_choi]
  accept[Chap_nhan]
  contract[Duyet_HD]
  confirmed[CONFIRMED]
  roster[Si_so]
  review[Duyet_ke_hoach]
  ready[READY]
  live[Bat_dau_ket_thuc]
  incident[Su_co]
  submit --> assign --> proposal
  proposal --> reject
  proposal --> accept --> contract --> confirmed
  confirmed --> roster --> review --> ready --> live
  live --> incident
```

## Bảng mốc (mới vs đã có)

**Giữ nguyên (đã mail):** OTP; mời PH / người đi kèm; consent; nhắc face D-N; sale được gán booking; trường đổi sale; HDV khi READY / gán HDV khi plan đã READY.

**Không mail (cố ý):** hàng đợi booking chưa gán (in-app cả team Sales); mỗi heartbeat GPS; người vừa thực hiện thao tác.

**Thêm mail**

| Mốc | Sales | Trường | TO | TM | HDV | PH |
|---|---|---|---|---|---|---|
| Gửi đề xuất `PROPOSAL_SENT` | — | Có (ONLINE) | — | — | — | — |
| Từ chối đề xuất | Có | — | — | — | — | — |
| Chấp nhận đề xuất | Có | — | — | — | — | — |
| HĐ `PENDING_REVIEW` | — | — | — | Có | — | — |
| HĐ duyệt / trả (nếu có API duyệt) | Có | — | — | — | — | — |
| `CONFIRMED` | Có | Có | Có | Có | — | — |
| Hủy tour `CANCEL` | Có | Có | Có nếu đã có plan | Có nếu đã có plan | Có nếu đã gán | Có nếu đã link |
| Yêu cầu xác nhận sĩ số | — | Có | — | — | — | — |
| Trường xác nhận sĩ số | — | — | Có (lead, fallback team) | — | — | — |
| Gửi duyệt kế hoạch | — | — | — | Có | — | — |
| TM duyệt / trả kế hoạch | — | — | Có (lead) | — | — | — |
| Plan `READY` | Có | Có | — | — | Đã có | Có (đã link) |
| Tour bắt đầu / hoàn tất | Có | Có | — | — | Có | Có |
| Sự cố mới / HS thất lạc | — | — | Có | Có | Có (gán xe) | HS thất lạc: PH liên quan |

Copy: tour name, ngày đi, 1 câu lý do nếu có (từ chối đề xuất / trả kế hoạch), không đính file HĐ.

## Cách implement

Một method generic trên [`EmailClient`](05-Development/ventourkid-api/src/main/java/com/ventourkids/integration/email/EmailClient.java) + [`SmtpEmailClient`](05-Development/ventourkid-api/src/main/java/com/ventourkids/integration/email/SmtpEmailClient.java):

`sendLifecycleNotice(to, subject, heading, body)` — HTML cùng tone các mail booking hiện tại (không nhét OTP template).

Helper nhỏ (cùng package notification): resolve `accountId → email` qua `AccountRepository`, skip blank, skip `actorAccountId`, `try/catch` từng người như [`emailSchoolSalesChanged`](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/notification/event/BookingNotificationListener.java).

Gắn vào listener **đã có**, không tạo pipeline mới:

- [`BookingNotificationListener`](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/notification/event/BookingNotificationListener.java): `PROPOSAL_CREATED`/`PROPOSAL_SENT`, `PROPOSAL_REJECTED` (chỉ sale), `PROPOSAL_ACCEPTED` (chỉ sale), `CONFIRMED`, `CANCEL`.
- [`OperationPlanWorkflowNotificationListener`](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/notification/event/OperationPlanWorkflowNotificationListener.java): sĩ số + duyệt kế hoạch.
- [`OperationPlanReadyNotificationListener`](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/notification/event/OperationPlanReadyNotificationListener.java): READY (sale+trường+PH; HDV giữ mail cũ), STARTED/COMPLETED.
- [`IncidentNotificationListener`](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/notification/event/IncidentNotificationListener.java): cùng tập recipient in-app.

**Hợp đồng:** [`ContractServiceImpl.submitReview`](05-Development/ventourkid-api/src/main/java/com/ventourkids/features/booking/service/ContractServiceImpl.java) hiện **không publish event**. Thêm event sau commit (`PENDING_REVIEW` vs auto `APPROVED_FOR_SIGNING`) + listener mail TM / sale. Nếu có `approve`/`reject` review, mail sale tương ứng.

## Test

- `SmtpEmailClientTest`: subject/recipient của `sendLifecycleNotice`.
- Listener unit test (mock `EmailClient`): từ chối đề xuất gọi mail **sale**, không mail trường; CONFIRMED gọi TO+TM; skip email trống.

Không đổi schema. Restart không bắt buộc ngoài SMTP đã cấu hình.