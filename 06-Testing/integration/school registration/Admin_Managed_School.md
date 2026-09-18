# Integration Test Plan — Admin & Managed School (SCH-05…SCH-07 + Map4D)

> **Module:** Admin xem trường đăng ký + Sales tạo **managed school** (booking OFFLINE) + public school search + Map4D  
> **Liên quan:** [`School_Rep_Registration.md`](./School_Rep_Registration.md) (SCH-01…04) · [`School_Rep_Edge_Cases.md`](./School_Rep_Edge_Cases.md) (SCH-08 duplicate phone, SCH-09)  
> **Seed hỗ trợ:** [`seed_school_rep_registration.sql`](./seed_school_rep_registration.sql) (trường ACTIVE cho SCH-07)  
> **Accounts:** xem `06-Testing/seed_data_example/ACCOUNTS.md` — mật khẩu chung `123456`

| Role | Email | Dùng cho |
|------|-------|----------|
| ADMIN | `admin.demo@seed.vn` | SCH-05 (list schools) |
| SALES_STAFF | `sale.seed@seed.vn` | SCH-06 (managed school) |
| Public (không login) | — | SCH-07, SCH-08 (Map4D) |

### API / UI tham chiếu

| Case | UI | API |
|------|----|-----|
| SCH-05 | `/management/schools` — **Registered Schools** | `GET /api/v1/admin/schools` |
| SCH-06 | `/sales/bookings/new` — **Tạo booking offline** | `POST /api/v1/managed-schools`, `POST .../duplicates` |
| SCH-07 | `/register/school` tab **Trường có sẵn** | `GET /api/v1/auth/schools/search?keyword=` |
| SCH-08 (Map4D)* | `/register/school` tab **Tìm trên bản đồ** | `GET .../place/autocomplete` + `.../place/details` |

\* Matrix gốc cũng dùng **SCH-08** cho *duplicate phone* — xem [`School_Rep_Edge_Cases.md`](./School_Rep_Edge_Cases.md). Case Map4D dưới đây gọi là **SCH-08 (Map4D)**.

### Lưu ý quan trọng — SCH-05

Soft-onboard hiện tại (**không** có admin duyệt hồ sơ đại diện trường):

- Sau OTP (SCH-02): request → `APPROVED`, account → `ACTIVE` + role `SCHOOL_REPRESENTATIVE` **ngay**.
- **Không có** endpoint `/api/v1/admin/school-registrations/*/approve|reject`.
- Admin chỉ **xem** danh sách trường (`SCHOOL_MANAGE`), không Approve/Reject + reason trên UI.
- Thiết kế cũ: `04-Implement/admin/KTBMS-IAM-EDS-002_admin_school_representative_approval.md` (status: chưa implement).

→ SCH-05 trong file này = **kiểm tra hành vi hiện tại** + ghi **Blocked / N/A** cho Approve/Reject đúng matrix gốc.

---

## Ma trận test case

| Test Case ID | Test Case Description | Pre-conditions | Expected Results (tóm tắt) | Trạng thái build |
|--------------|----------------------|----------------|----------------------------|------------------|
| **SCH-05** | Admin approve/reject school request | Admin login; có trường/request trong DB | **Hiện tại:** Admin xem list; **không** approve/reject. Soft-onboard: OTP tự grant School Rep. | Partial / N/A approve-reject |
| **SCH-06** | Create managed school + duplicate check | Sales login (`BOOKING_MANAGE`) | Lần 1 tạo OK (`PENDING_VERIFICATION`); lần 2 trùng → `IAM_SCHOOL_DUPLICATE` | Implemented |
| **SCH-07** | Public school search | Có ≥1 trường `ACTIVE` | Search theo tên trả matching schools | Implemented |
| **SCH-08 (Map4D)** | Map4D place autocomplete (registration) | `MAP4D_API_KEY` OK | Autocomplete + details thành công | Implemented |

---

## SCH-05 — Admin approve/reject school request

| Cột | Nội dung |
|-----|----------|
| **Test Case ID** | SCH-05 |
| **Test Case Description** | (Matrix gốc) Admin mở pending school-rep request, Approve hoặc Reject kèm lý do → cập nhật status applicant; Approve cấp quyền School Rep. **(Build hiện tại)** Soft-onboard bỏ bước admin — chỉ xác minh Admin xem được trường đã đăng ký / đã OTP-approve. |
| **Pre-conditions** | 1. Web + API chạy.<br>2. Login Admin: `admin.demo@seed.vn` / `123456` (cần quyền `SCHOOL_MANAGE`).<br>3. Có ít nhất 1 trường trong DB (sau SCH-01…02 hoặc seed `Trường Tiểu học SCH Test`).<br>4. *(Tuỳ chọn)* Đã hoàn thành SCH-02 với account School Rep để verify access. |
| **Test Case Procedure** | **A. Admin — Registered Schools (có thể chạy ngay)**<br>1. Login Admin.<br>2. Mở `/management/schools` (menu Registered Schools).<br>3. Filter **Status** = `ACTIVE` hoặc `PENDING_VERIFICATION` → bấm **Tìm**.<br>4. Gõ Keyword `SCH Test` (hoặc tên trường vừa đăng ký) → **Tìm**.<br>5. Xác nhận row hiện: name, contact, address, status chip, updated date.<br>6. Quan sát UI: **không** có nút Approve / Reject / nhập reason.<br><br>**B. Soft-onboard substitute (thay cho Approve)**<br>7. Nếu có School Rep vừa OTP (SCH-02): login bằng email đó → vào được khu vực School Rep (dashboard / tour request).<br>8. SQL xác nhận (không cần admin action):<br>```sql<br>SELECT r.status AS request_status, a.status AS account_status, a.email,<br>       rl.code AS role_code<br>FROM school_representative_registration_requests r<br>JOIN accounts a ON a.id = r.account_id<br>LEFT JOIN account_roles ar ON ar.account_id = a.id<br>LEFT JOIN roles rl ON rl.id = ar.role_id<br>WHERE a.email = 'sch.rep.01@seed.vn';  -- đổi email test<br>ORDER BY r.updated_at DESC;<br>```<br><br>**C. Matrix gốc Approve/Reject — ghi N/A**<br>9. Thử tìm UI/API approve/reject registration → **không tồn tại**.<br>10. Ghi kết quả test: **Blocked / Not implemented** (không Fail product bug trừ khi sprint yêu cầu đã ship EDS-002). |
| **Expected Results** | **Hiện tại (Pass nếu khớp soft-onboard):**<br>1. Admin list schools thành công (`GET /api/v1/admin/schools`).<br>2. Không có Approve/Reject + reason trên UI/API registration.<br>3. School Rep access được grant **sau OTP** (SCH-02), không sau admin approve.<br><br>**Khi EDS-002 được implement (future Pass criteria):**<br>1. Admin mở pending request → Approve → account ACTIVE + School Rep role.<br>2. Reject kèm reason → status rejected; applicant không login School Rep.<br>3. Applicant status cập nhật đúng state machine thiết kế. |

---

## SCH-06 — Create managed school + duplicate check

| Cột | Nội dung |
|-----|----------|
| **Test Case ID** | SCH-06 |
| **Test Case Description** | Sales tạo **managed school** (trường chưa dùng hệ thống + người liên hệ không account) cho booking OFFLINE; lần tạo trùng identity bị chặn. |
| **Pre-conditions** | 1. Login Sales: `sale.seed@seed.vn` / `123456` (authority `BOOKING_MANAGE`).<br>2. Web mở được `/sales/bookings/new`.<br>3. Tên/SĐT trường test **chưa** trùng HARD với trường ACTIVE/PENDING sẵn có (hoặc dùng bộ riêng bên dưới).<br>4. *(Tuỳ chọn)* Map4D key nếu muốn điền địa chỉ qua place picker trên form tạo trường. |
| **Test Case Procedure** | **A. Mở màn tạo booking offline**<br>1. Login Sales → `/sales/bookings/new`.<br>2. Step chọn trường: tìm kiếm trước — gõ tên không tồn tại → không chọn được → mở form **tạo trường mới**.<br><br>**B. Lần 1 — Create succeeds**<br>3. Điền (bộ gợi ý — đổi nếu trùng):<br><br>| Field | Giá trị |<br>|-------|---------|<br>| Tên trường | `THCS Managed SCH-06` |<br>| Địa chỉ | `25 Lý Thường Kiệt, Hoàn Kiếm, Hà Nội` |<br>| SĐT trường | `02438000606` |<br>| Họ tên liên hệ | `Nguyễn Liên Hệ SCH` |<br>| SĐT liên hệ | `0912345606` |<br>| Chức vụ | `Hiệu phó` (optional) |<br><br>4. Bấm tạo trường / lưu managed school.<br>5. Toast kiểu **Đã tạo trường "…" cùng người liên hệ.**; trường được chọn sẵn trên form.<br>6. SQL:<br>```sql<br>SELECT id, name, phone, status, address_line<br>FROM schools<br>WHERE name ILIKE '%Managed SCH-06%'<br>ORDER BY created_at DESC LIMIT 1;<br>-- status kỳ vọng: PENDING_VERIFICATION<br><br>SELECT full_name, contact_phone, account_id, created_by_account_id<br>FROM user_profiles<br>WHERE role_type = 'SCHOOL_REP'<br>  AND school_id = '<school_id_vừa_tạo>';<br>-- account_id IS NULL (managed)<br>```<br><br>**C. Lần 2 — Duplicate blocked**<br>7. Mở lại form tạo trường mới với **cùng** tên + địa chỉ + SĐT trường (cùng identity HARD).<br>8. Submit lần 2.<br>9. Kỳ vọng toast/error trùng (`Trường "…" đã tồn tại`) — không tạo row school thứ hai.<br>10. Network: `POST /api/v1/managed-schools` → **409** `IAM_SCHOOL_DUPLICATE` (hoặc FE chặn sớm sau `POST .../duplicates` thấy `matchStrength=HARD`).<br>11. UI gợi ý chọn trường có sẵn từ kết quả search. |
| **Expected Results** | 1. Lần 1: HTTP `201`; school `PENDING_VERIFICATION`; profile `SCHOOL_REP` với `account_id = null`, `created_by_account_id` = Sales.<br>2. Lần 2: bị chặn; không insert school trùng HARD.<br>3. Message rõ ràng hướng user chọn trường có sẵn. |

---

## SCH-07 — Public school search

| Cột | Nội dung |
|-----|----------|
| **Test Case ID** | SCH-07 |
| **Test Case Description** | Search trường ACTIVE theo tên (public) — phục vụ picker đăng ký School Rep / chọn trường có sẵn. |
| **Pre-conditions** | 1. Có ≥1 trường `status = ACTIVE` (chạy seed hoặc dùng data sẵn).<br>2. Không cần login.<br>3. API public: `/api/v1/auth/schools/search`. |
| **Test Case Procedure** | **A. UI — Registration picker**<br>1. Mở `/register/school` → hoàn thành Step Your Info (có thể dùng data dummy chưa submit).<br>2. Step School → tab **Trường có sẵn**.<br>3. Gõ keyword `SCH Test` (hoặc một phần tên trường ACTIVE đã biết).<br>4. Đợi dropdown: hiện tên + địa chỉ matching.<br>5. Chọn 1 suggestion → form nhận school đã chọn.<br><br>**B. API trực tiếp**<br>```http<br>GET /api/v1/auth/schools/search?keyword=SCH%20Test&page=0&size=10<br>```<br>6. Response `200` page content: `id`, `name`, `addressLine`, …<br>7. Keyword không khớp → content rỗng / không có trường sai status.<br>8. SQL đối chiếu:<br>```sql<br>SELECT id, name, status FROM schools<br>WHERE status = 'ACTIVE' AND name ILIKE '%SCH Test%';<br>``` |
| **Expected Results** | 1. Chỉ trả trường **`ACTIVE`** (không trả `PENDING_VERIFICATION` / `SUSPENDED` / …).<br>2. Matching theo tên (case-insensitive).<br>3. UI picker hiển thị đủ để chọn booking/registration school. |

---

## SCH-08 (Map4D) — Map4D place autocomplete used by registration

| Cột                            | Nội dung                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| ------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Test Case ID**          | SCH-08 (Map4D) — *không nhầm Edge SCH-08 duplicate phone*                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
## Thứ tự chạy khuyến nghị

```
seed_school_rep_registration.sql          (ACTIVE school cho SCH-07)
    → SCH-07 (public search — không login)
    → SCH-08 (Map4D — không cần submit)
    → SCH-06 (Sales managed school + duplicate)
    → SCH-05 (Admin list + ghi N/A approve/reject)
```

Nếu chạy cả chuỗi registration: SCH-01…04 trước → SCH-05 phần soft-onboard verify dễ hơn.

## Checklist Pass / Block

- [ ] SCH-05: Admin list OK; **Approve/Reject ghi N/A** (không Fail trừ khi sprint yêu cầu EDS-002)
- [ ] SCH-06: Create OK + duplicate 409/HARD block
- [ ] SCH-07: ACTIVE schools returned by keyword
- [ ] SCH-08 (Map4D): autocomplete + details Map4D OK

## Cleanup sau SCH-06 (tuỳ chọn)

```sql
-- Chỉ xoá nếu chắc là data test managed
DELETE FROM user_profiles
WHERE role_type = 'SCHOOL_REP'
  AND account_id IS NULL
  AND full_name = 'Nguyễn Liên Hệ SCH';

DELETE FROM schools
WHERE name = 'THCS Managed SCH-06'
  AND status = 'PENDING_VERIFICATION';
```
