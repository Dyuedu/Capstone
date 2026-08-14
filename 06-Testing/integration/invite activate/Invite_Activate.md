# Integration Test Plan — Invite & Activate (INV-01…INV-09)

> **Module:** Kích hoạt invite + link con + lịch sử tour + field invite (evidence **UI**)  
> **QA tham chiếu:** `05-Development/ventourkid-api/docs/parent-invitation-qa.md`  
> **Seeds:**  
> - [`seed_invite_activate.sql`](./seed_invite_activate.sql) — người đi kèm mới (INV-05)  
> - [`seed_invite_history_media.sql`](./seed_invite_history_media.sql) — tour COMPLETED + media APPROVED (INV-04 / INV-08 / INV-09)  
> - `06-Testing/seed_data_example/seed_livestream_tour_guide.sql` (+ heal nếu cần) — `parent.demo` + tour live  
> **Password seed:** `123456`

| Role | Email / SĐT | Dùng cho |
|------|-------------|----------|
| Ops | `ops.seed@seed.vn` | INV-05 gửi field invite |
| Field adult / INV-03 OTP | Account **`0869005193`** (sau INV-05) + HS `Nguyễn OTP Liên Kết` | INV-05→01/07; **INV-03 OTP về máy** |
| Parent đã active | `parent.demo@seed.vn` | INV-04, 06 (face), 08, 09 |

### Ghi chú build hiện tại

| Hạng mục | Thực tế |
|----------|---------|
| Set password invite | **Mobile** (`/invite/:token` → set-password). Web `/invite/:token` chỉ landing APK / deep-link — **không** form đặt MK. |
| Lấy raw token | SMS/email hoặc log API sau INV-05 (DB chỉ lưu hash). |
| Bulk mời PH roster | UI nút **Mời phụ huynh** chưa gắn route — **không** còn trong bộ INV này. |

### Activate (chung field / guardian)

| Bước | Client | Path |
|------|--------|------|
| Landing HTTPS | Web | `/invite/:token` — mở app / tải APK |
| Accept + set password | **Mobile** | `/invite/:token` → `/invite/set-password` |
| API (tuỳ chọn) | Public | `POST /api/v1/auth/invitations/accept` → `POST .../set-password` + `X-Device-Id` |

Link: `{PARENT_INVITE_PUBLIC_BASE_URL}/invite/{rawToken}` (TTL ~72h).

---

## Ma trận

| ID | Description | UI chính | Seed / Pre-cond |
|----|-------------|----------|-----------------|
| **INV-01** | Accept invitation and set password | Mobile accept + set MK + login | Token hợp lệ (sau INV-05) |
| **INV-02** | Used/expired invite token rejected | Mobile lỗi thân thiện | Token đã dùng / hết hạn |
| **INV-03** | Link-child / trip-link OTP verify | Parent Web/Mobile OTP | Parent + HS khớp SĐT, ideally chưa link |
| **INV-04** | Parent tour history detail + media (Web) | Web history | `seed_invite_history_media.sql` |
| **INV-05** | Field invitation send/resend/accept | Op-plan **Người đi kèm** + Mobile activate | `seed_invite_activate.sql` |
| **INV-06** | Link-child prerequisites + face sample | Parent link-child + face enroll | `parent.demo` + trip link |
| **INV-07** | Accept invitation screens on Mobile | Deep link / app screens | Valid invite (cùng INV-01) |
| **INV-08** | Tour list Web vs Mobile parity | Parent dashboard cả 2 | parent.demo + ≥1–2 tours |
| **INV-09** | Tour history + media on Mobile | Mobile history → lightbox | `seed_invite_history_media.sql` |

---

## Thứ tự chạy khuyến nghị

```
seed livestream (+ heal parent.demo nếu cần)
  → seed_invite_activate.sql
  → seed_invite_history_media.sql

Nhánh A — Invite / activate (UI):
  INV-05 (Ops Mời cài app + resend)
  → INV-01 + INV-07 (Mobile accept / set MK / home)   // chạy cùng một lần
  → INV-02 (reuse / expire token)

Nhánh B — Parent đã active (parent.demo):
  INV-06 → INV-03 → INV-08 → INV-04 → INV-09
```

---

## INV-01 — Accept invitation and set password

| Cột | Nội dung |
|-----|----------|
| **Test Case ID** | INV-01 |
| **Description** | Mở invite link → đặt mật khẩu → login; account kích hoạt (field adult sau INV-05, hoặc guardian nếu có token). |
| **Pre-conditions** | 1. Có **raw invite token** `PENDING` (làm INV-05 trước). 2. Mobile app cài được / deep link `ventourkids://invite/{token}`. 3. SMS gateway hoặc lấy token từ log. |
| **Procedure** | 1. Mobile mở link invite (SMS / deep link / paste `/invite/{token}`). 2. Accept → màn **Set password**. 3. Đặt MK hợp lệ (vd `Parent@123`) + confirm. 4. Vào session / home. 5. Logout → login lại SĐT/email + MK vừa đặt. |
| **Expected** | Invite `ACCEPTED`; account `ACTIVE`, `must_change_password=false`; login OK. |
| **Evidence UI** | Accept → set password → home / login lại. |

> **INV-07** chụp cùng flow (deep link + home reachable) — không cần chạy riêng nếu đã đủ ảnh.

---

## INV-02 — Used/expired invite token rejected

| Cột | Nội dung |
|-----|----------|
| **Test Case ID** | INV-02 |
| **Description** | Token đã dùng / hết hạn / revoked không cho đặt mật khẩu; hiện lỗi thân thiện. |
| **Pre-conditions** | Vừa xong INV-01 (token T1 đã dùng); hoặc invite `expires_at` quá hạn / đã resend (token cũ `REVOKED`). |
| **Procedure** | **Used:** mở lại T1 trên Mobile → accept. **Expired:** SQL `UPDATE parent_invitations SET expires_at = NOW() - INTERVAL '1 hour' WHERE id = … AND status = 'PENDING'` rồi accept. **Revoked:** sau Resend INV-05, mở token cũ. |
| **Expected** | Không set password; lỗi `AUTH_INVITE_USED` / `EXPIRED` / `REVOKED` (hoặc message UI tương đương). |
| **Evidence UI** | Màn lỗi Mobile (không crash). |

---

## INV-03 — Link-child / trip-link OTP verify

| Cột | Nội dung |
|-----|----------|
| **Test Case ID** | INV-03 |
| **Description** | Parent tự ghép con bằng OTP trip-link → thấy tour. |
| **Pre-conditions** | 1. Chạy lại `seed_invite_activate.sql` (có HS `…000096` SĐT QA). 2. Login Mobile **`0869005193`** + MK đã set ở INV-01. 3. Plan livestream chưa COMPLETED. 4. Chưa có `parent_links` ACTIVE cho HS này (seed xoá link mỗi lần chạy). |
| **Procedure** | 1. Login `0869005193`. 2. **Liên kết con** → chọn activity. 3. Mã định danh: **`INV03OTP096`** (hoặc fallback: họ tên **Nguyễn OTP Liên Kết** + DOB **2016-03-20**). 4. Gửi OTP → SMS máy → Verify. 5. Dashboard thấy con / tour. |
| **Expected** | `parent_links` `ACTIVE` `TRIP`; OTP về `0869005193`; parent thấy tour. |
| **Evidence UI** | Activity list → form HS → OTP → dashboard sau link. |

> `parent.demo` đã link sẵn → **không** dùng cho OTP. INV-03 dùng account QA + HS `…000096`.

---

## INV-04 — Parent tour history detail without duplicates (+ media) — Web

| Cột | Nội dung |
|-----|----------|
| **Test Case ID** | INV-04 |
| **Description** | Web: lịch sử tour 1 dòng / plan; media chỉ `APPROVED` + face match. |
| **Pre-conditions** | Chạy [`seed_invite_history_media.sql`](./seed_invite_history_media.sql). Login `parent.demo@seed.vn`. |
| **Procedure** | 1. Parent Web → lịch sử / mở detail. 2. Tour id: `b11e6000-0000-4000-8000-000000000004`, child: `…000031` (Nguyễn History An). 3. URL gợi ý: `/parent/tours/b11e6000-0000-4000-8000-000000000004/history?child=b11e6000-0000-4000-8000-000000000031`. 4. Đếm dòng tour cùng `tourId` = **1**. 5. Tab media: **2** ảnh APPROVED; **không** thấy caption REJECTED. |
| **Expected** | Không duplicate rows; chỉ media duyệt; count đúng. |
| **Evidence UI** | List history (1 row) + detail + gallery (2 media). |

---

## INV-05 — Accompanying field invitation send / resend / accept

| Cột | Nội dung |
|-----|----------|
| **Test Case ID** | INV-05 |
| **Description** | Ops mời / gửi lại người đi kèm; người đó accept + set MK; field grant ACTIVE. |
| **Pre-conditions** | 1. `seed_invite_activate.sql` — accompanying `…000093` / **`0869005193`**. 2. Login `ops.seed@seed.vn`. 3. Plan livestream `a11e5000-…0004`. 4. SMS gateway OK (SMS về đúng SĐT này). 5. SĐT chưa có account ACTIVE trùng (nếu đã có → invite có thể skip / gắn account cũ). |
| **Procedure** | **Send:** Op-plan → tab **Người đi kèm** → chọn **Lê PH Đi Kèm Invite** → **Mời cài app** → toast / badge Đã mời. **Resend:** đợi ~60s → **Gửi lại**. **Accept:** Mobile dùng token mới → set MK (chụp chung INV-01/07). |
| **Expected** | `INVITED` / `RESENT`; `trip_field_grants` ACTIVE; token cũ sau resend không dùng được (INV-02). |
| **Evidence UI** | Tab Người đi kèm + dialog/toast mời + (Mobile) activate. |

---

## INV-06 — Parent link-child prerequisites and face sample path

| Cột | Nội dung |
|-----|----------|
| **Test Case ID** | INV-06 |
| **Description** | Kiểm prereq (profile / SĐT) trước link-child; hoàn tất link + enroll face nếu yêu cầu. |
| **Pre-conditions** | `parent.demo@seed.vn` có PARENT profile + SĐT + (happy path) trip link từ livestream seed. |
| **Procedure** | 1. Login parent → mở Link child. 2. Quan sát prereq / `profileGate` (đủ điều kiện thì qua). 3. Negative (tuỳ chọn): account thiếu SĐT → message chặn. 4. Face enroll: Web `FaceEnrollmentDialog` hoặc Mobile face enroll page. |
| **Expected** | Message prereq đúng; khi đủ ĐK link/face được; không enroll nếu thiếu active trip link. |
| **Evidence UI** | Prereq / gate + màn enroll face. |

---

## INV-07 — Accept invitation screens on Mobile

| Cột | Nội dung |
|-----|----------|
| **Test Case ID** | INV-07 |
| **Description** | Deep link / màn invite Mobile → set password → Parent/field home reachable. |
| **Pre-conditions** | Valid invite token (sau INV-05). App nhận `ventourkids://invite/{token}`. |
| **Procedure** | 1. Mở deep link hoặc HTTPS landing rồi mở app. 2. AcceptInvitation → SetPassword. 3. Vào home. |
| **Expected** | Home reachable sau activate (cùng kết quả INV-01). |
| **Evidence UI** | Deep link / accept / set password / home. |

---

## INV-08 — Parent dashboard tour list Web vs Mobile parity

| Cột | Nội dung |
|-----|----------|
| **Test Case ID** | INV-08 |
| **Description** | So danh sách tour Parent Web vs Mobile: cùng số / status, không trùng dòng. |
| **Pre-conditions** | `parent.demo` có ≥1 tour (livestream IN_PROGRESS và/hoặc history COMPLETED từ `seed_invite_history_media.sql`). |
| **Procedure** | 1. Login cùng account trên Web Parent dashboard. 2. Login Mobile Parent dashboard. 3. So count + status từng tour / từng con. |
| **Expected** | Cùng tours; không duplicate rows. |
| **Evidence UI** | Screenshot Web + Mobile cạnh nhau. |

---

## INV-09 — Parent tour history detail + media on Mobile

| Cột | Nội dung |
|-----|----------|
| **Test Case ID** | INV-09 |
| **Description** | Mobile: history → detail → media lightbox; chỉ media APPROVED của con mình. |
| **Pre-conditions** | [`seed_invite_history_media.sql`](./seed_invite_history_media.sql); child `…000031`. |
| **Procedure** | 1. Mobile Parent → lịch sử / post-tour history. 2. Mở tour `b11e6000-…0004` + child History An. 3. Mở media lightbox. |
| **Expected** | 2 media APPROVED; không thấy REJECTED; đúng con. |
| **Evidence UI** | History list → detail → lightbox. |

---

## Checklist môi trường

- [ ] SMS/email invitation (INV-05 → token)
- [ ] `PARENT_INVITE_PUBLIC_BASE_URL` + Mobile APK / deep link
- [ ] `seed_invite_activate.sql` (field adult)
- [ ] `seed_invite_history_media.sql` (INV-04 / 08 / 09)
- [ ] Livestream seed / heal cho `parent.demo` (INV-03 / 06 / 08)

## API cheat sheet (tham khảo)

| Action | Method | Path |
|--------|--------|------|
| Field invite | `POST` | `/api/v1/operation-plans/{id}/field-invitations` |
| Field resend | `POST` | `.../field-invitations/resend` |
| Accept invite | `POST` | `/api/v1/auth/invitations/accept` |
| Set password | `POST` | `/api/v1/auth/invitations/set-password` |
| Link prereq | `GET` | `/api/v1/parents/link-child/prerequisites` |
| Trip OTP | `POST` | `/api/v1/parents/trip-links/activities/{planId}/otp` |
| Verify OTP | `POST` | `/api/v1/parents/trip-links/{rosterStudentId}/verify` |
| Tour history | `GET` | `/api/v1/parents/children/{id}/tours/history` |
| Media | `GET` | `/api/v1/parents/children/{id}/media?tourId=` |
