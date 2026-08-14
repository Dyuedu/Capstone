# Integration Test Plan — School Representative Registration (SCH-01…SCH-04)

> **Module:** Soft-onboard đăng ký Đại diện trường (Web)  
> **Route UI:** `/register/school` — trang **Đăng ký đại diện trường**  
> **API base:** `/api/v1/auth/school-representative-requests`  
> **Seed hỗ trợ (tuỳ chọn):** [`seed_school_rep_registration.sql`](./seed_school_rep_registration.sql)  
> **Tiếp theo:** [`Admin_Managed_School.md`](./Admin_Managed_School.md) (SCH-05…07 + Map4D) · [`School_Rep_Edge_Cases.md`](./School_Rep_Edge_Cases.md) (SCH-08 duplicate phone, SCH-09)  
> **Không cần login** trước khi test (public endpoints).

### Trạng thái thật trong DB (quan trọng)

| Thời điểm | `school_representative_registration_requests.status` | `accounts.status` |
|-----------|------------------------------------------------------|-------------------|
| Sau Submit (SCH-01) | `PENDING_PHONE_VERIFICATION` | `PHONE_VERIFICATION_PENDING` |
| Sau OTP đúng (SCH-02) | `APPROVED` | `ACTIVE` + role `SCHOOL_REPRESENTATIVE` |

> Expected cũ ghi “PENDING” → hiểu là **`PENDING_PHONE_VERIFICATION`**.

### Bộ dữ liệu test khuyến nghị

| Field | Giá trị gợi ý | Ghi chú |
|-------|----------------|---------|
| Họ tên | `Nguyễn SCH Tester` | Step Your Info |
| Email | `sch.rep.01@seed.vn` | Đổi suffix nếu trùng |
| SĐT cá nhân | `0931110001` → E.164 `+84931110001` | Không trùng account cũ |
| Mật khẩu | `SchTest@123` | Đủ rule UI (hoa/thường/số/ký tự đặc biệt) |
| SĐT trường (tạo mới) | `02438000099` | Khác SĐT cá nhân |
| Seed school | `Trường Tiểu học SCH Test` | Từ seed SQL |

### Lấy OTP khi test (SCH-02)

OTP lưu **hash trong Redis** (`auth:otp:+84…`), không đọc được plaintext từ SQL.

Cách lấy OTP:

1. **SMS thật** nếu gateway đã cấu hình, hoặc  
2. **Log API** lúc submit: tìm dòng gửi OTP / `SmsClient`, hoặc  
3. Dev: tạm log OTP trong `OtpService.createRegisterOtp` (chỉ môi trường test).

### Tiên quyết môi trường chung

| Hạng mục | Yêu cầu |
|----------|---------|
| Web | `http://localhost:18080` hoặc Vite `http://localhost:5173` |
| API | Đang chạy, CORS OK |
| Redis | Bật (OTP) |
| Map4D | `MAP4D_API_KEY` (bắt buộc cho SCH-03 / path “Tìm trên bản đồ”) |
| Seed | Chạy `seed_school_rep_registration.sql` nếu cần trường ACTIVE + cleanup |

---

## Ma trận test case

| Test Case ID | Test Case Description | Pre-conditions | Test Case Procedure (tóm tắt) | Expected Results |
|--------------|----------------------|----------------|-------------------------------|------------------|
| **SCH-01** | Submit school representative registration | Web/API up; phone/email chưa tồn tại; Map4D hoặc trường seed sẵn | Mở `/register/school` → điền Your Info → chọn/tạo School → Submit | Request `PENDING_PHONE_VERIFICATION`; OTP gửi; UI sang bước OTP |
| **SCH-02** | Verify phone OTP for school-rep request | Đã có request từ SCH-01; OTP còn hiệu lực | Nhập OTP 6 số → xác minh | Request `APPROVED`; account `ACTIVE`; đăng nhập được |
| **SCH-03** | Place autocomplete selects school address | `MAP4D_API_KEY` OK | Step School → **Tìm trên bản đồ** → gõ → chọn suggestion | Tên/địa chỉ/lat/lng đổ vào form; submit lưu school mới |
| **SCH-04** | Missing required fields rejected | Trang đăng ký mở được | Bỏ trống field bắt buộc / submit | Toast/validation client; server `400` nếu bypass UI |

---

## SCH-01 — Submit school representative registration

| Cột | Nội dung |
|-----|----------|
| **Test Case ID** | SCH-01 |
| **Test Case Description** | Đại diện trường gửi form đăng ký (account + trường) thành công; hệ thống tạo registration request chờ xác minh OTP. |
| **Pre-conditions** | 1. Web + API + Redis đang chạy.<br>2. Email/SĐT test **chưa** có trong `accounts` (hoặc đã chạy cleanup trong seed).<br>3. **Một trong hai:** Map4D key OK **hoặc** đã seed trường ACTIVE `Trường Tiểu học SCH Test`.<br>4. Không cần login. |
| **Test Case Procedure** | **A. Mở trang**<br>1. Browser → `http://localhost:18080/register/school` (hoặc `/register/school` trên Vite).<br>2. Thấy title **Đăng ký đại diện trường**, 3 bước: Your Info → School → OTP.<br><br>**B. Step 1 — Your Info**<br>3. Điền **Họ và tên \***: `Nguyễn SCH Tester`.<br>4. **Email \***: `sch.rep.01@seed.vn`.<br>5. **Số điện thoại \***: `0931110001`.<br>6. **Mật khẩu \***: `SchTest@123` — đủ 4 rule (xanh check).<br>7. Tick **Tôi đồng ý với điều khoản…**.<br>8. Bấm **Tiếp tục**.<br><br>**C. Step 2 — School (chọn 1 path)**<br><br>*Path C1 — Trường có sẵn (đơn giản hơn nếu seed đã chạy):*<br>9. Giữ tab **Trường có sẵn**.<br>10. Gõ `SCH Test` → chọn **Trường Tiểu học SCH Test**.<br>11. Bấm nút submit đăng ký (gửi form School — nút primary cuối form).<br><br>*Path C2 — Tạo trường mới qua Map4D (kết hợp SCH-03):*<br>9′. Tab **Tìm trên bản đồ** → làm SCH-03 rồi quay lại submit tại đây.<br>10′. Điền thêm **Số điện thoại cơ quan của trường** (bắt buộc khi tạo mới).<br>11′. Submit.<br><br>**D. Xác nhận sau submit**<br>12. Toast kiểu **Đã gửi mã OTP…**; UI chuyển bước **OTP**.<br>13. (Tuỳ chọn) SQL:<br>```sql<br>SELECT r.id, r.status, a.email, a.phone_number, a.status AS account_status, s.name<br>FROM school_representative_registration_requests r<br>JOIN accounts a ON a.id = r.account_id<br>JOIN schools s ON s.id = r.school_id<br>WHERE a.email = 'sch.rep.01@seed.vn'<br>ORDER BY r.created_at DESC LIMIT 1;<br>``` |
| **Expected Results** | 1. HTTP `201` từ `POST /api/v1/auth/school-representative-requests`.<br>2. Response có `requestId`, status **`PENDING_PHONE_VERIFICATION`**.<br>3. Account mới `PHONE_VERIFICATION_PENDING`.<br>4. Profile SCHOOL_REP gắn school.<br>5. OTP được tạo/gửi (SMS hoặc log).<br>6. UI ở bước OTP, chưa login được bằng mật khẩu cho đến khi SCH-02 xong. |

---

## SCH-02 — Verify phone OTP for school-rep request

| Cột | Nội dung |
|-----|----------|
| **Test Case ID** | SCH-02 |
| **Test Case Description** | Xác minh OTP điện thoại cho request đã tạo; kích hoạt account và duyệt request. |
| **Pre-conditions** | 1. **SCH-01 đã pass** (cùng session browser còn `requestId`, hoặc lấy `requestId` từ DB).<br>2. OTP còn hạn, chưa vượt số lần thử.<br>3. Biết mã OTP 6 số (SMS / log API).<br>4. Đang ở bước **OTP** trên UI, hoặc gọi API verify trực tiếp. |
| **Test Case Procedure** | **UI**<br>1. Tại bước OTP, nhập **mã OTP 6 số** vào ô OTP.<br>2. Bấm xác minh / submit OTP (nút primary bước OTP).<br>3. Kỳ vọng toast **Đăng ký thành công! Bạn có thể đăng nhập.** và redirect login.<br>4. Đăng nhập Web: email `sch.rep.01@seed.vn` / `SchTest@123` → vào dashboard School Rep.<br><br>**API (tuỳ chọn)**<br>```http<br>POST /api/v1/auth/school-representative-requests/phone-verification<br>Content-Type: application/json<br><br>{<br>  "requestId": "<uuid từ SCH-01>",<br>  "phone": "0931110001",<br>  "otpCode": "123456"<br>}<br>```<br><br>**SQL verify**<br>```sql<br>SELECT r.status, a.status AS account_status,<br>       EXISTS (<br>         SELECT 1 FROM account_roles ar<br>         JOIN roles rl ON rl.id = ar.role_id<br>         WHERE ar.account_id = a.id AND rl.code = 'SCHOOL_REPRESENTATIVE'<br>       ) AS has_school_rep_role<br>FROM school_representative_registration_requests r<br>JOIN accounts a ON a.id = r.account_id<br>WHERE a.email = 'sch.rep.01@seed.vn'<br>ORDER BY r.updated_at DESC LIMIT 1;<br>``` |
| **Expected Results** | 1. Request status → **`APPROVED`**.<br>2. Account status → **`ACTIVE`**.<br>3. Có role **`SCHOOL_REPRESENTATIVE`**.<br>4. Message kiểu *Phone verified — account is ready to sign in*.<br>5. Login thành công bằng email/phone + password vừa đăng ký.<br>6. OTP sai → lỗi client/API; status request **không** đổi sang `APPROVED`. |

---

## SCH-03 — Place autocomplete selects school address

| Cột | Nội dung |
|-----|----------|
| **Test Case ID** | SCH-03 |
| **Test Case Description** | Gõ địa chỉ/tên trường trên Map4D autocomplete, chọn suggestion → form nhận địa chỉ chuẩn hoá + toạ độ. |
| **Pre-conditions** | 1. `MAP4D_API_KEY` (hoặc `VITE_MAP4D_API_KEY` / env map4d) đã cấu hình, API Map4D reachable.<br>2. Đã mở `/register/school`, hoàn thành Step Your Info, đang ở Step **School**.<br>3. Rate-limit autocomplete chưa vượt (≤ 30 req/giờ/IP). |
| **Test Case Procedure** | 1. Ở Step School, bấm tab **Tìm trên bản đồ**.<br>2. Ô **Tìm trường trên Map4D \*** → gõ ≥ 2 ký tự, ví dụ: `THCS Nguyễn Du Hà Nội` hoặc `Bảo tàng Dân tộc học`.<br>3. Đợi dropdown suggestion (loading rồi hiện list có icon pin).<br>4. **Click 1 suggestion**.<br>5. Quan sát form: tên trường + địa chỉ được điền; có lat/lng (có thể hiện trong UI tóm tắt / payload network).<br>6. DevTools → Network: gọi<br>   - `GET .../school-representative-requests/place/autocomplete?input=...`<br>   - `GET .../school-representative-requests/place/details?place_id=...`<br>7. Điền **Số điện thoại cơ quan của trường** (bắt buộc khi tạo mới), ví dụ `02438000099`.<br>8. (Tuỳ chọn) Submit luôn để hoàn tất SCH-01 path Map4D — dùng email/SĐT **mới** nếu đã dùng ở lần trước. |
| **Expected Results** | 1. Autocomplete trả danh sách prediction (không rỗng với query hợp lệ).<br>2. Sau chọn place: `schoolName`, `schoolAddressLine` có giá trị; `schoolLatitude` / `schoolLongitude` là số.<br>3. Place details không thiếu toạ độ (nếu thiếu → toast lỗi, không nhận place).<br>4. Khi submit thành công: `schools` row mới với address + lat/lng đã lưu; request `PENDING_PHONE_VERIFICATION`. |

---

## SCH-04 — Missing required fields rejected

| Cột | Nội dung |
|-----|----------|
| **Test Case ID** | SCH-04 |
| **Test Case Description** | Thiếu field bắt buộc (tên/SĐT/email/mật khẩu/điều khoản/trường…) bị chặn ở client và/hoặc server. |
| **Pre-conditions** | 1. Trang `/register/school` mở được.<br>2. Không cần seed. |
| **Test Case Procedure** | **A. Client — Step Your Info**<br>1. Để trống **Họ và tên** (hoặc Email / SĐT) → bấm **Tiếp tục**.<br>2. Kỳ vọng toast **Vui lòng điền đầy đủ thông tin bắt buộc.** (hoặc lỗi field tương ứng).<br>3. Điền đủ nhưng **không tick** điều khoản → toast yêu cầu đồng ý điều khoản.<br>4. Password yếu (vd `123`) → toast **Mật khẩu chưa đủ điều kiện.** / rule đỏ.<br>5. SĐT sai format → toast **Số điện thoại không hợp lệ.**<br><br>**B. Client — Step School**<br>6. Your Info hợp lệ → sang School.<br>7. Không chọn trường (DB/map) → Submit → toast chọn trường / chọn Map4D.<br>8. Path Map: đã chọn place nhưng **trống SĐT cơ quan** → toast **Vui lòng nhập số điện thoại cơ quan của trường.**<br><br>**C. Server (bypass UI — tuỳ chọn)**<br>```http<br>POST /api/v1/auth/school-representative-requests<br>Content-Type: application/json<br><br>{ "fullName": "", "email": "bad", "phone": "", "password": "x", "agreeToTerms": false }<br>```<br>9. Kỳ vọng `400` validation (`@NotBlank` / `@Email` / `@AssertTrue` / `SCHOOL_REQUIRED` nếu thiếu school). |
| **Expected Results** | 1. Không tạo request mới khi thiếu field bắt buộc.<br>2. Client: toast / rule hiển thị rõ.<br>3. Server: `400 Bad Request` (hoặc `SCHOOL_REQUIRED` / `SCHOOL_PHONE_REQUIRED` khi thiếu school/phone trường).<br>4. DB: không có row `school_representative_registration_requests` mới cho payload invalid. |

---

## Thứ tự chạy khuyến nghị

```
seed_school_rep_registration.sql (cleanup + trường ACTIVE)
    → SCH-04 (validation, không làm bẩn data)
    → SCH-03 (Map4D autocomplete — có thể dừng ở chọn place)
    → SCH-01 (submit — dùng path DB hoặc tiếp SCH-03 rồi submit)
    → SCH-02 (OTP)
```

## Checklist môi trường trước khi Pass

- [ ] Web mở được `/register/school`
- [ ] Redis sống (OTP)
- [ ] Map4D key OK (SCH-03)
- [ ] Cleanup/seed đã chạy nếu email/phone test bị trùng
- [ ] Sau SCH-02: login School Rep thành công

## API tham chiếu nhanh

| Action | Method | Path |
|--------|--------|------|
| Submit đăng ký | `POST` | `/api/v1/auth/school-representative-requests` |
| Verify OTP | `POST` | `/api/v1/auth/school-representative-requests/phone-verification` |
| Status | `GET` | `/api/v1/auth/school-representative-requests/{requestId}/status` |
| Place autocomplete | `GET` | `/api/v1/auth/school-representative-requests/place/autocomplete?input=` |
| Place details | `GET` | `/api/v1/auth/school-representative-requests/place/details?place_id=` |
