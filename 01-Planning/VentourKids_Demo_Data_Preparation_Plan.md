# Kế hoạch chuẩn bị Data mẫu — Demo luồng chính (Thầy / Cô)

**Mục tiêu:** Có bộ data sẵn để demo **8–12 phút** đúng screen map trong  
`01-Planning/VentourKids_Presentation_Outline_BaiToan_Workflow_Design.md`  
(không tạo booking dài trên sân khấu).

**Nguyên tắc**
- Seed trước ngày demo ≥ 1 ngày; rehearsal tối thiểu 1 lần full path.
- Password mọi account seed: `123456`.
- Không commit IP máy local / `.env` secrets vào repo.

---

## 1. Câu chuyện demo (1 tour = 1 mạch)

| Scene | Ai thao tác | Cần thấy gì | Tour / data cần |
|-------|-------------|-------------|-----------------|
| **S0** Mở cảnh | Narrator | Tour đang chạy, đa bên đồng bộ | Tour **IN_PROGRESS** |
| **S1** Guide điểm danh | Guide mobile | Checkpoint attendance | Tour L hoặc Tour A đã START |
| **S2** Parent thấy cập nhật | Parent web/mobile | Dashboard active / trạng thái con | Parent link **ACTIVE** cùng tour |
| **S3a** Livestream | Guide start → Parent watch | Live đúng quyền xe | Tour L + item LIVESTREAM mở |
| **S3b** VOD / Replay | Parent | List VOD click được (có `s3_url`) | Session ENDED + recording sẵn |
| **S4** *(optional)* Incident | Guide tạo → Parent/Ops thấy | Thông báo / chi tiết sự cố | Tour IN_PROGRESS + seed incident hoặc tạo live |
| **S5** *(optional)* Lịch sử + media | Parent | Tour COMPLETED + ảnh đã duyệt | Seed history/media |

**Đề xuất demo “an toàn” (ít phụ thuộc mạng nhất):**  
S1 → S2 → S3b (VOD đã có file) → S4 ngắn.  
Live (S3a) chỉ làm nếu LiveKit/AWS ổn; có video backup.

---

## 2. Bộ account dùng trên sân khấu

Chi tiết đầy đủ: `06-Testing/seed_data_example/ACCOUNTS.md`.

| Vai trò sân khấu | Email | Dùng cho scene |
|------------------|-------|----------------|
| **Guide chính** | `guide1.seed@seed.vn` | S1, S3a, S4 |
| **Parent chính** | `parent.demo@seed.vn` | S2, S3a/b, S5 |
| **Tour Manager / Ops** *(nếu cần)* | `tm.seed@seed.vn` / `ops.seed@seed.vn` | Mở web ops, READY/monitor |
| **Parent phụ** *(face enroll live)* | `parent.me@seed.vn` | Chỉ khi demo enroll face Tour A |
| School / Sale | `schoolrep.seed@seed.vn` / `sale.seed@seed.vn` | Không bắt buộc trên sân (đã seed) |

**Thiết bị đề xuất**
- Laptop 1: Web Ops / Parent portal (Chrome đã login sẵn 2 profile).
- Điện thoại 1: Guide app (`guide1`).
- Điện thoại 2 hoặc tab ẩn danh: Parent (`parent.demo`).

---

## 3. Các “cụm” data cần có (trạng thái DB)

### Cụm A — Accounts + roles + school/package
**Mục đích:** Login được mọi role.  
**Nguồn:** `06-Testing/seed_data_example/seed_data.sql`  
(hoặc `seed_accounts_roles.sql` + livestream seed nếu DB đã có schema từ `scripts/public_backup.sql`).

**Kiểm tra nhanh**
```sql
SELECT email, status FROM accounts
WHERE email LIKE '%@seed.vn' ORDER BY email;
```

---

### Cụm B — Tour Execution (IN_PROGRESS) — **bắt buộc**
**Mục đích:** Guide điểm danh + Parent thấy tour active.  
**Nguồn ưu tiên:** `06-Testing/seed_data_example/seed_livestream_tour_guide.sql` → **Tour L**

| Key | Value |
|-----|--------|
| `tourId` | `a11e5000-0000-4000-8000-000000000004` |
| `vehicleId` | `a11e5000-0000-4000-8000-000000000005` |
| LIVESTREAM item (Bảo tàng) | `a11e5000-0000-4000-8000-000000000022` |
| Plan status | `IN_PROGRESS` |
| Parent | `parent.demo@seed.vn` |
| Guide | `guide1.seed@seed.vn` |

**Điều kiện livestream start (API)**
- Plan `IN_PROGRESS`
- Có plan item `LIVESTREAM` + `livestream_config`
- Guide được gán xe / grant publish
- Checkpoint chưa bị khóa action

**Kiểm tra nhanh**
```sql
SELECT id, status, planned_date
FROM operation_plans
WHERE id = 'a11e5000-0000-4000-8000-000000000004';

SELECT id, status, link_type, expires_at
FROM parent_links
WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004';
```

---

### Cụm C — VOD Replay xem được — **bắt buộc nếu demo Replay**
**Mục đích:** Parent mở VOD **không** bị “Đang xử lý / Không có bản ghi”.

`s3_url` trong `livestream_sessions` phải **NOT NULL** (object key, không phải full URL), ví dụ:
```text
recordings/{tourId}/{vehicleId}/{checkpointId}/{epoch}.mp4
```

**Cách chuẩn bị (chọn 1)**
1. **Live trước demo:** Guide start → stop livestream trên Tour L; đợi egress COMPLETE; verify `s3_url`.  
2. **Backfill tay** nếu file đã có trên S3 nhưng DB NULL (đã gặp trên môi trường local).  
3. Rehearsal: Parent → VOD → thấy nút play.

**Kiểm tra nhanh**
```sql
SELECT id, status, egress_id, s3_url, ended_at
FROM livestream_sessions
WHERE tour_id = 'a11e5000-0000-4000-8000-000000000004'
ORDER BY ended_at DESC NULLS LAST
LIMIT 10;
```

**Lưu ý vận hành**
- LiveKit Cloud webhook thường **không** gọi được `localhost` → ưu tiên poll/reconcile hoặc backfill trước giờ demo.
- AWS: bucket `amzn-s3-ventourkids-bucket`, region `ap-southeast-1`, prefix `recordings/`.

---

### Cụm D — Tour history + media (COMPLETED) — **optional S5**
**Mục đích:** Parent xem lịch sử chuyến + media đã duyệt.  
**Nguồn:** `06-Testing/integration/invite activate/seed_invite_history_media.sql`

| Key | Value |
|-----|--------|
| Tour history id | `b11e6000-0000-4000-8000-000000000004` |
| Parent | `parent.demo@seed.vn` |
| Student media | Nguyễn History An |

Không đụng Tour L `a11e5000-…0004`.

---

### Cụm E — Incident — **optional S4**
**Cách A (ổn định):** seed fixture  
`scripts/seed_missing_student_incident_test.sql` + hướng dẫn `scripts/TEST_MISSING_STUDENT_INCIDENT.md`.

**Cách B (live):** Guide tạo sự cố ngắn trên tour IN_PROGRESS; Parent/Ops thấy thông báo.

Chọn **một** cách trước rehearsal; đừng mix mid-demo.

---

### Cụm F — GPS / Tracking map — **optional tăng độ “wow”**
- Cần tracker gắn xe + MQTT/emulator (`05-Development/gpsemulator`).
- Nếu mạng lab kém: **bỏ scene map**, chỉ nói hybrid monitoring; dùng screenshot backup.

---

## 4. Thứ tự nạp data (ngày T−1)

Làm trên **DB demo ổn định** (Supabase/test), không đụng DB đang debug lung tung.

```text
1) Schema / baseline
   scripts/public_backup.sql   (hoặc migration Flyway đã chạy đủ)

2) Accounts + Tour A/B (nếu cần READY / near-end)
   06-Testing/seed_data_example/seed_data.sql

3) Tour L — Execution + Livestream prep
   06-Testing/seed_data_example/seed_livestream_tour_guide.sql

4) History + media (nếu demo S5)
   06-Testing/integration/invite activate/seed_invite_history_media.sql

5) Incident fixture (nếu demo S4 bằng seed)
   scripts/seed_missing_student_incident_test.sql

6) Tạo / backfill ít nhất 1 VOD có s3_url (Cụm C)

7) Smoke login tất cả account sân khấu
```

Sau mỗi bước: ghi **PASS/FAIL** vào checklist mục 7.

---

## 5. Map scene → tài khoản → màn hình

| # | Narrator nói | Operator làm | Login | Màn hình |
|---|--------------|--------------|-------|----------|
| 1 | “Đang ở Execution” | Mở Guide | `guide1` | Tour L active / itinerary |
| 2 | “Điểm danh checkpoint” | Điểm danh 1 HS hoặc mark present | `guide1` | Attendance |
| 3 | “Phụ huynh thấy cập nhật” | Mở Parent dashboard | `parent.demo` | Parent web/mobile |
| 4a | “Livestream có kiểm soát quyền” | Start live → Parent xem | guide + parent | Live |
| 4b | “Xem lại sau tour / sau phiên” | Mở VOD list → play | `parent.demo` | Replay |
| 5 | “Sự cố có truy vết” | Tạo/mở incident | guide → parent/ops | Incident + noti |

Giữ **một** trong 4a/4b làm chính; cái còn lại là backup.

---

## 6. Môi trường & dịch vụ phụ thuộc

| Thành phần | Cần cho | Trước demo kiểm |
|------------|---------|-----------------|
| API + DB | Tất cả | Health `/actuator/health`, login OK |
| Mobile API URL | Guide/Parent app | Đúng IP/tunnel (không commit) |
| LiveKit | S3a Live | Room tạo được, egress start `EG_…` |
| AWS S3 | VOD | Object tồn tại + `s3_url` DB khớp |
| FCM/SSE noti | S2/S4 | Badge/list cập nhật (có thể chấp nhận refresh tay) |
| Map4D / MQTT | Map | Optional |

**Backup khi lỗi mạng**
- Video quay sẵn: điểm danh → parent dashboard → VOD play.
- Screenshot slide 14 screen map.

---

## 7. Checklist ngày demo (T−0)

### Sáng / trước giờ
- [ ] API chạy, DB đúng instance đã seed
- [ ] Login `guide1` / `parent.demo` / `tm.seed` OK
- [ ] Tour L vẫn `IN_PROGRESS` (nếu seed bị “già”, re-run phần UPDATE thời gian trong livestream seed)
- [ ] Parent thấy tour active trên dashboard
- [ ] ≥ 1 session VOD `s3_url IS NOT NULL` và Parent play được
- [ ] (Nếu Live) Guide start/stop thử 1 lần ngắn thành công
- [ ] (Nếu Incident seed) Mở được chi tiết sự cố
- [ ] Tab/profile trình duyệt tách Guide≠Parent
- [ ] Pin điện thoại + hotspot dự phòng
- [ ] Video/screenshot backup trong thư mục nhóm

### Trong phòng
- [ ] Tắt thông báo máy cá nhân / chỉ để app demo
- [ ] Zoom font / brightness đủ nhìn từ xa
- [ ] Người D (operator) và E (narrator) đứng rõ vai

### Sau demo (nếu cần reset)
- [ ] Re-run seed livestream (idempotent) hoặc ghi note session mới tạo
- [ ] Không để `app_config` IP local lọt commit

---

## 8. Rủi ro data thường gặp → xử lý

| Hiện tượng | Nguyên nhân hay gặp | Xử lý nhanh |
|------------|---------------------|-------------|
| Parent không thấy tour | Link hết hạn / sai account | Đổi `parent.demo`; check `parent_links` ACTIVE |
| VOD “Đang xử lý” | `s3_url` NULL | Backfill key từ S3/LiveKit; đừng demo Live mới nếu thiếu thời gian |
| Guide không start live | Plan không `IN_PROGRESS` / thiếu item | Re-run `seed_livestream_tour_guide.sql` |
| Live có, Parent không xem | Audience/xe không khớp | Dùng item `audienceScope=VEHICLE` đúng xe parent |
| Face điểm danh fail | Vector placeholder | Demo manual attendance hoặc chỉ 1 HS đã enroll thật |
| Noti không về | SSE/FCM | Refresh list thông báo; vẫn kể được story |

---

## 9. Phân công chuẩn bị data

| Việc | Owner | Deadline |
|------|-------|----------|
| Nạp schema + seed A/B/L | ________ | T−1 |
| Tạo/backfill VOD playable | ________ | T−1 tối |
| Seed history/media (nếu cần) | ________ | T−1 |
| Seed/verify incident | ________ | T−1 |
| Cấu hình thiết bị + login sẵn | Demo Operator (D) | T−0 sáng |
| Rehearsal full 1 lần | D + E | T−1 hoặc sáng T−0 |
| Video backup | ________ | T−1 |

---

## 10. Tài liệu / script tham chiếu

| File | Dùng để |
|------|---------|
| `01-Planning/VentourKids_Presentation_Outline_BaiToan_Workflow_Design.md` | Screen map + kịch bản nói |
| `06-Testing/seed_data_example/ACCOUNTS.md` | Bảng account |
| `06-Testing/seed_data_example/seed_data.sql` | Tour A READY + Tour B near-end |
| `06-Testing/seed_data_example/seed_livestream_tour_guide.sql` | Tour L execution + live |
| `06-Testing/integration/invite activate/seed_invite_history_media.sql` | History + media |
| `scripts/seed_missing_student_incident_test.sql` | Incident fixture |
| `scripts/TEST_MISSING_STUDENT_INCIDENT.md` | Cách verify incident |
| `scripts/public_backup.sql` | Baseline schema/data lớn |

---

## 11. Definition of Ready (được phép lên sân)

Demo **Ready** khi đồng thời:
1. `guide1` + `parent.demo` login được.  
2. Có **một** tour `IN_PROGRESS` Parent nhìn thấy.  
3. Guide làm được **một** thao tác hiện trường (điểm danh hoặc start live).  
4. Parent làm được **một** thao tác minh bạch (dashboard cập nhật **hoặc** VOD play được).  
5. Có backup video cho đúng 2 thao tác trên.

Nếu thiếu (3) hoặc (4) → **không** demo live; chuyển sang video + giải thích kiến trúc.
