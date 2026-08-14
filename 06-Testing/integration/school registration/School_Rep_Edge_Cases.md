# Integration Test Plan — School Rep Edge Cases (SCH-08…SCH-09)

> **Module:** Edge cases đăng ký Đại diện trường  
> **Liên quan:**  
> - [`School_Rep_Registration.md`](./School_Rep_Registration.md) (SCH-01…04)  
> - [`Admin_Managed_School.md`](./Admin_Managed_School.md) (SCH-05…07 + Map4D)  
> **Seed / cleanup:** [`seed_school_rep_registration.sql`](./seed_school_rep_registration.sql)

### Trùng ID trong matrix gốc

Trong sheet test, **SCH-08** xuất hiện 2 lần:

| Nơi | Ý nghĩa | File |
|-----|---------|------|
| Admin & Managed School | Map4D autocomplete/details | `Admin_Managed_School.md` |
| Edge cases (file này) | Submit lần 2 cùng SĐT khi còn pending | **file này** |

Khi báo cáo kết quả, ghi rõ: **SCH-08 (duplicate phone)** vs **SCH-08 (Map4D)**.

---

## Ma trận

| Test Case ID | Test Case Description | Pre-conditions | Expected (matrix gốc) | Hành vi build hiện tại |
|--------------|----------------------|----------------|----------------------|------------------------|
| **SCH-08** | Duplicate school-rep request same phone | Có request pending (đã submit, chưa OTP) | Rejected hoặc merged theo rule | **Rejected** — `409 AUTH_PHONE_EXISTS` (không merge) |
| **SCH-09** | Status page after admin reject shows reason | Pending request; admin reject + reason | `REJECTED` + reason hiện trên status | **N/A** — không có admin reject; status API chỉ `PENDING_PHONE_VERIFICATION` \| `APPROVED`, không có reason |

### Rule soft-onboard liên quan

| Hạng mục | Chi tiết |
|----------|----------|
| Submit tạo account ngay | SĐT lưu vào `accounts` với `PHONE_VERIFICATION_PENDING` |
| Check trùng | `existsByPhoneNumber` → `AUTH_PHONE_EXISTS` |
| Rate limit | ≤ 3 submit / giờ / SĐT; ≤ 5 / giờ / IP |
| Status enum request | Chỉ `PENDING_PHONE_VERIFICATION`, `APPROVED` |
| Status API | `GET .../school-representative-requests/{requestId}/status` → `{ requestId, status }` — **không** có `reason` |
| Admin reject | Chưa implement (EDS-002); FE approvals gọi `/v1/admin/school-registrations/*` nhưng **không** gắn router + API backend thiếu |

---

## SCH-08 — Duplicate school-rep request same phone

| Cột | Nội dung |
|-----|----------|
| **Test Case ID** | SCH-08 *(Edge — duplicate phone; không nhầm Map4D)* |
| **Test Case Description** | Trong lúc request vẫn pending OTP, submit đăng ký lần 2 với **cùng số điện thoại** → hệ thống từ chối (hoặc merge theo rule nghiệp vụ). |
| **Pre-conditions** | 1. Web + API + Redis chạy.<br>2. **Chạy cleanup** seed nếu SĐT test còn trong DB.<br>3. Đã có **một** request pending: hoàn thành SCH-01 với SĐT `0931110008` / email `sch.rep.08a@seed.vn` — **đừng** nhập OTP (dừng ở bước OTP).<br>4. Account tương ứng: `phone_number=+84931110008`, `status=PHONE_VERIFICATION_PENDING`. |
| **Test Case Procedure** | **A. Chuẩn bị pending (nếu chưa có)**<br>1. `/register/school` → Submit SCH-01 với:<br><br>| Field | Giá trị |<br>|-------|---------|<br>| Họ tên | `Nguyễn SCH Edge 08` |<br>| Email | `sch.rep.08a@seed.vn` |<br>| SĐT | `0931110008` |<br>| Mật khẩu | `SchTest@123` |<br>| Trường | Chọn seed `Trường Tiểu học SCH Test` |<br><br>2. Xác nhận UI sang bước OTP; **không** verify OTP.<br>3. SQL:<br>```sql<br>SELECT a.id, a.email, a.phone_number, a.status AS account_status, r.status AS request_status<br>FROM accounts a<br>JOIN school_representative_registration_requests r ON r.account_id = a.id<br>WHERE a.phone_number = '+84931110008';<br>-- Kỳ vọng: 1 row, request = PENDING_PHONE_VERIFICATION<br>```<br><br>**B. Submit lần 2 — cùng SĐT, email khác**<br>4. Tab/cửa sổ mới (hoặc logout session) → lại `/register/school`.<br>5. Điền form mới:<br><br>| Field | Giá trị |<br>|-------|---------|<br>| Email | `sch.rep.08b@seed.vn` *(khác lần 1)* |<br>| SĐT | `0931110008` *(giống lần 1)* |<br>| Các field khác | hợp lệ |<br><br>6. Submit đến cuối Step School.<br>7. Quan sát toast/error + Network `POST /api/v1/auth/school-representative-requests`.<br><br>**C. SQL sau lần 2**<br>```sql<br>SELECT count(*) FROM accounts WHERE phone_number = '+84931110008';<br>-- Kỳ vọng vẫn = 1 (không tạo account thứ hai)<br><br>SELECT count(*) FROM school_representative_registration_requests r<br>JOIN accounts a ON a.id = r.account_id<br>WHERE a.phone_number = '+84931110008';<br>-- Kỳ vọng vẫn = 1 (không merge thành request mới)<br>``` |
| **Expected Results** | **Build hiện tại (Pass nếu khớp):**<br>1. Lần 2 bị **từ chối** — HTTP **409** `AUTH_PHONE_EXISTS` (*Phone number already registered*).<br>2. **Không merge** request; không tạo account/request thứ hai cùng SĐT.<br>3. Request lần 1 vẫn `PENDING_PHONE_VERIFICATION`.<br>4. UI hiện lỗi rõ, không sang bước OTP lần 2.<br><br>*(Matrix gốc cho phép “Rejected **or** merged” — hiện tại = Rejected only.)* |

---

## SCH-09 — Status page after admin reject shows reason

| Cột | Nội dung |
|-----|----------|
| **Test Case ID** | SCH-09 |
| **Test Case Description** | (Matrix gốc) Admin reject kèm lý do → applicant mở trang status thấy `REJECTED` + reason. |
| **Pre-conditions** | Matrix: pending request tồn tại.<br>**Build hiện tại:** không đủ điều kiện vì thiếu admin reject + thiếu status page hiển thị reason. |
| **Test Case Procedure** | **A. Xác minh gap (chạy được ngay — kết quả N/A / Blocked)**<br>1. Tạo request pending (giống SCH-08 bước A) hoặc dùng request đã có → lấy `requestId`.<br>2. Gọi status API:<br>```http<br>GET /api/v1/auth/school-representative-requests/{requestId}/status<br>```<br>3. Body chỉ có `requestId` + `status` (`PENDING_PHONE_VERIFICATION` hoặc `APPROVED` sau OTP).<br>4. Tìm UI applicant “status / lý do từ chối” sau đăng ký → **không có** trang hiển thị `REJECTED` + reason (flow dừng ở OTP hoặc login sau APPROVED).<br>5. Thử API admin reject:<br>```http<br>POST /api/v1/admin/school-registrations/{id}/reject<br>{ "reason": "Hồ sơ không hợp lệ" }<br>```<br>→ **404 / không tồn tại** (backend chưa ship).<br>6. FE `AdminSchoolRegistrationPage` + `schoolRegistrationApprovalApi.js` còn code cũ nhưng **không** gắn trong `router.jsx` → không test được qua menu Admin.<br><br>**B. Future (khi EDS-002 + status page ship)**<br>7. Admin mở pending → Reject + nhập reason.<br>8. Applicant mở status (link/email/`GET .../status` mở rộng).<br>9. Thấy status rejected + reason. |
| **Expected Results** | **Hiện tại — ghi Blocked / Not implemented (không Fail soft-onboard):**<br>1. Không có admin reject + reason.<br>2. `RegistrationRequestStatus` không có `REJECTED` / `FINAL_REJECTED`.<br>3. `RegistrationStatusResponse` không có field `reason`.<br><br>**Khi implement (future Pass):**<br>1. Sau reject: status rejected (theo enum thiết kế).<br>2. Applicant status page hiện **REJECTED** + **reason** admin đã nhập. |

---

## Thứ tự chạy

```
cleanup seed (SĐT +84931110008 / sch.rep.08*)
  → SCH-08 (duplicate phone)     ← có thể Pass ngay
  → SCH-09 (admin reject status) ← Blocked / N/A trên build soft-onboard
```

## Cleanup nhanh sau SCH-08

Chạy lại [`seed_school_rep_registration.sql`](./seed_school_rep_registration.sql) (đã cleanup `sch.rep.%@seed.vn` và `+84931110001…004`) **hoặc** mở rộng cleanup thêm:

```sql
-- Thêm vào cleanup nếu dùng bộ 08
-- phone +84931110008 ; emails sch.rep.08a@seed.vn, sch.rep.08b@seed.vn
```

Cập nhật seed cleanup (khuyến nghị) — thêm `+84931110008` vào list phone trong file seed nếu cần chạy lặp nhiều lần.
