# Integration Test — Livestream (Guide + Parent)

> **Module:** Livestream (Mobile + Web)  
> **Seed khuyến nghị:** [`seed_livestream_tour_guide.sql`](../seed_data_example/seed_livestream_tour_guide.sql) + [`ACCOUNTS.md`](../seed_data_example/ACCOUNTS.md)  
> **Password mọi account:** `123456`  
> **LiveKit:** đã cấu hình (`LIVEKIT_SERVER_URL` / API key / secret)  
> **`[Both]`** = chạy trên **Mobile app** và **Web** (nơi có UI tương ứng)

### Tài khoản dùng nhanh

| Vai trò | Email | Ghi chú |
|--------|--------|---------|
| Tour Guide (phát) | `guide1.seed@seed.vn` | Tour L — `IN_PROGRESS` |
| Parent được xem | `parent.demo@seed.vn` | Con trên **cùng xe** livestream |
| Parent tester | `parent.me@seed.vn` | Con khác trên cùng tour (vẫn cùng xe seed) |
| Ops / TM (web staff) | `ops.seed@seed.vn` / `tm.seed@seed.vn` | Xem Live Operations, replay staff |

### ID Tour L (seed livestream)

| Key | Value |
|-----|--------|
| `tourId` | `a11e5000-0000-4000-8000-000000000004` |
| `vehicleId` | `a11e5000-0000-4000-8000-000000000005` |
| Plan item LIVESTREAM (Bảo tàng) | `a11e5000-0000-4000-8000-000000000022` |

### Quy tắc truy cập parent (quan trọng)

Hiện tại **không còn gate consent `LIVESTREAM_ACCESS`**. Parent được xem khi:

1. Có `parent_links` ACTIVE với học sinh trên tour, **và**
2. Học sinh thuộc **audience** của phiên (`VEHICLE` / `SELECTED_VEHICLES` / `TOUR`).

- **LIVE-02 (GRANT / được xem):** parent có con trên xe đang phát (audience khớp).  
- **LIVE-03 (DENY / bị chặn):** parent **không** thuộc audience (ví dụ con trên xe khác, hoặc không có `parent_link`) → API `403` / UI khóa.

---

## LIVE-01 — [Both] Guide starts livestream

**Mục tiêu:** HDV bắt đầu live trên tour `IN_PROGRESS` → session `LIVE`; parent đủ điều kiện thấy phiên đang phát.

**Tiên quyết**

- Seed Tour L đã chạy; LiveKit OK.
- `operation_plans.status = IN_PROGRESS`.
- Camera / micro đã cho phép trên thiết bị HDV (Mobile).

### Procedure — Mobile (HDV)

1. Mở app → đăng nhập `guide1.seed@seed.vn` / `123456`.
2. Vào **Dashboard HDV** → chọn tour **Tour Bảo tàng…** (Tour L, trạng thái đang diễn ra).
3. Chạm **Quản lý lịch trình**.
4. Trong timeline, tìm mốc hoạt động **Bảo tàng Dân tộc học** → item **Livestream tham quan Bảo tàng**.
5. Chạm nút **Bắt đầu phát sóng** (nếu đang resume: **Tiếp tục phát sóng**).
6. Màn **Chuẩn bị Livestream**:
   - Cho phép Camera + Micro nếu hệ thống hỏi.
   - Kiểm tra dropdown mốc livestream đã chọn đúng **Livestream tham quan Bảo tàng**.
   - (Tuỳ chọn) sửa **Tiêu đề** / mô tả / thumbnail.
7. Chạm **Bắt đầu phát** (nút đỏ/full-width dưới cùng).
8. Kỳ vọng: chuyển sang màn phát sóng đang chạy (preview camera + timer + badge live).

### Procedure — Web (xác nhận phiên LIVE — staff/parent)

1. Đăng nhập Web `parent.demo@seed.vn` (hoặc `ops.seed@seed.vn`).
2. **Parent:** Dashboard → card tour đang active → khu vực **Livestream** → thấy chip **LIVE** / text **Đang có phiên phát sóng**.  
   **Staff:** Sidebar **Livestream** (`/operations/live`) → danh sách có 1 phiên **LIVE** của Tour L.
3. (Tuỳ chọn) SQL check:
   ```sql
   SELECT id, status, tour_id, operation_vehicle_id
   FROM livestream_sessions
   WHERE tour_id = 'a11e5000-0000-4000-8000-000000000004'
   ORDER BY started_at DESC LIMIT 1;
   -- Kỳ vọng: status = 'LIVE'
   ```

**Expected**

- Session `LIVE`.
- Parent đủ audience thấy “đang phát”; HDV đang ở màn active stream.

---

## LIVE-02 — [Both] Parent watches (được phép xem)

**Mục tiêu:** Parent mở viewer → stream phát được.

**Tiên quyết:** LIVE-01 đã xong (session `LIVE`). Parent `parent.demo@seed.vn` có con trên xe đang phát.

### Procedure — Mobile (Parent)

1. Đăng nhập `parent.demo@seed.vn` / `123456`.
2. Dashboard Parent → mở panel / card **Thông tin chuyến đi** (hoặc shortcut Livestream trên dashboard).
3. Chạm **Xem livestream đang phát**.
4. Nếu có nhiều phiên → chọn phiên Tour L trong picker.
5. Màn viewer: chờ kết nối LiveKit → video HDV hiện, không báo lỗi quyền.

### Procedure — Web (Parent)

1. Đăng nhập `parent.demo@seed.vn` tại Web.
2. **Parent Dashboard** → card tour đang active → nút **Xem live** (màu đỏ, có chip **LIVE**).
3. Nếu nhiều phiên → dialog **Có N livestream đang diễn ra** → chọn đúng session → **Xem**.
4. Vào `/tours/{tourId}/livestream?sessionId=…` → player status **live**, video chạy (có thể unmute bằng icon loa).

**Expected**

- Video phát được; không hiện màn khóa / `Không có quyền xem`.

---

## LIVE-03 — [Both] Parent blocked (không được xem)

**Mục tiêu:** Parent ngoài audience / không có quyền → bị chặn (blur / lock / 403).

**Tiên quyết:** Session vẫn `LIVE`. Chuẩn bị 1 trong 2 cách:

**Cách A (khuyến nghị — audience):**  
Tạo/dùng parent **không** có học sinh trên xe đang phát (xe khác hoặc tour khác). Ví dụ tạm SQL: gỡ `parent_links` ACTIVE của tester khỏi Tour L, hoặc phát live với `audienceScope=VEHICLE` trong khi parent chỉ gắn xe khác.

**Cách B (gọi thẳng URL):**  
Parent không có quyền vẫn mở `/tours/{tourId}/livestream` của Tour L.

### Procedure — Mobile (Parent bị chặn)

1. Đăng nhập account parent **không** thuộc audience.
2. Dashboard → thử **Xem livestream đang phát**.
3. Kỳ vọng:
   - Toast kiểu không có phiên được phép xem, **hoặc**
   - Vào viewer nhưng hiện **Không có quyền xem** / không play được.

### Procedure — Web (Parent bị chặn)

1. Đăng nhập parent bị chặn.
2. Thử **Xem live** trên dashboard **hoặc** mở trực tiếp `/tours/a11e5000-0000-4000-8000-000000000004/livestream`.
3. Kỳ vọng: màn **Quyền truy cập bị từ chối** (`NoConsentPlaceholder` — icon khóa), **không** có video live.

**Expected**

- HTTP `403` (`LIV-006`); UI khóa / không play.

---

## LIVE-04 — [Both] Stop livestream + webhook ends session

**Mục tiêu:** Dừng live → session `ENDED`; replay sẵn sàng nếu egress/S3 đã cấu hình.

**Tiên quyết:** Session `LIVE` (sau LIVE-01).

### Procedure — Mobile (HDV dừng)

1. Trên màn phát sóng active của Guide.
2. Chạm nút **Kết thúc** / stop (thường góc dưới hoặc control bar).
3. Dialog **Kết thúc phát sóng?** → chọn **Kết thúc** (đỏ). Không chọn **Hủy**.
4. Kỳ vọng: màn **Đã kết thúc Livestream** (summary: thời lượng, viewer…).

### Procedure — Web (xác nhận ENDED + replay)

1. Staff: `/operations/live` → phiên biến mất khỏi “đang LIVE” (sau refresh).
2. Mở `/tours/{tourId}/livestream` (session vừa dừng) → status **ENDED**.
3. Chạm **Xem lại** / vào **History** nếu UI có → hoặc `/tours/{tourId}/livestream/history`.
4. Đợi webhook egress (vài giây–vài phút tùy LiveKit/S3):
   ```sql
   SELECT id, status, s3_url, ended_at, recording_ready_at
   FROM livestream_sessions
   WHERE tour_id = 'a11e5000-0000-4000-8000-000000000004'
   ORDER BY ended_at DESC NULLS LAST LIMIT 1;
   -- Kỳ vọng: status = 'ENDED'; s3_url NOT NULL nếu recording bật
   ```

**Expected**

- `status = ENDED`; có `s3_url` / replay URL khi recording + webhook OK.

---

## LIVE-05 — [Both] Parent replay history only own tours

**Mục tiêu:** Parent chỉ thấy VOD của tour **có con**; không thấy tour người khác.

**Tiên quyết:** Í-04 đã có ít nhất 1 session `ENDED` + `s3_url` trên Tour L. (Tuỳ chọn: có thêm replay tour khác để chứng minh filter.)

### Procedure — Mobile (Parent)

1. Đăng nhập `parent.demo@seed.vn`.
2. Dashboard → **Thông tin chuyến đi** → **Xem lại livestream (VOD)**.
3. Danh sách chỉ các session thuộc tour của con.
4. Chạm 1 session → player phát được (presigned URL).

### Procedure — Web (Parent / Staff đối chiếu)

1. Parent: từ viewer đã ENDED → **Xem lại** / history của **đúng** `tourId` con mình (`/tours/{ownTourId}/livestream/history`).
2. Thử mở history tour **không** phải của mình (đổi `tourId` trên URL):
   - Kỳ vọng: danh sách rỗng / 403 / không có session lạ.
3. Staff (`tm`/`ops`) trên `/operations/live` có thể thấy recent replays rộng hơn — **không** dùng làm expected của parent.

**Expected**

- Parent chỉ list/play replay tour của con mình.

---

## LIVE-06 — [Both] Cannot start live on completed tour

**Mục tiêu:** Không cho bắt đầu livestream khi plan `COMPLETED`.

**Tiên quyết:** Có tour `COMPLETED` gán cho guide (vd. Tour B sau khi complete, hoặc SQL):

```sql
-- Chỉ dùng trên môi trường test
UPDATE operation_plans
SET status = 'COMPLETED', updated_at = NOW()
WHERE id = 'a11e5000-0000-4000-8000-000000000004';
-- Nhớ revert về IN_PROGRESS sau khi test xong nếu còn dùng Tour L
```

### Procedure — Mobile (HDV)

1. Đăng nhập `guide1.seed@seed.vn`.
2. Dashboard → chọn tour **đã hoàn tất** (tab lịch sử / completed).
3. **Quản lý lịch trình** → kỳ vọng thao tác livestream **khóa**  
   **hoặc** vẫn thấy item nhưng khi chạm **Bắt đầu phát sóng** / **Bắt đầu phát** → lỗi.
4. Kỳ vọng message kiểu tour phải `IN_PROGRESS` / `LIV-011` / conflict — **không** vào màn active LIVE mới.

### Procedure — Web

1. Staff không “start publish” từ web HDV (publish chủ yếu Mobile).  
2. Verify bằng API (cả hai phía backend):
   ```bash
   # Sau khi login lấy Bearer token của guide1
   curl -s -X POST "http://localhost:18080/api/v1/livestreams/start" \
     -H "Authorization: Bearer <token>" \
     -H "Content-Type: application/json" \
     -d '{"planItemId":"a11e5000-0000-4000-8000-000000000022","tourId":"a11e5000-0000-4000-8000-000000000004",...}'
   # Kỳ vọng: 409 + LIV-011
   ```

**Expected**

- Rejected (`LIV-011` / UI khóa). Không tạo session `LIVE` mới.

---

## LIVE-07 — [Both] Livestream interactions during live

**Mục tiêu:** Chat / reaction trong phiên LIVE được gửi và hiển thị theo rule.

**Tiên quyết:** Session `LIVE`; Guide (Mobile) + Parent (Mobile hoặc Web) cùng phòng.

### Procedure — Web Parent (chat + reaction)

1. Parent mở viewer LIVE (như LIVE-02 Web).
2. Panel chat bên phải:
   - Gõ tin nhắn → nút **Gửi** (aria: Gửi tin nhắn).
   - Chạm reaction: ❤️ / 😮 / 👏 / 😄 / 👍.
3. Kỳ vọng: tin hiện trong panel; reaction float trên video.

### Procedure — Mobile Guide (nhận / gửi)

1. Trên màn active stream HDV, mở panel chat (nút chat nổi / kéo được).
2. Gửi 1 tin từ Guide; Parent thấy tin Guide trên Web/Mobile.
3. Parent gửi reaction → Guide thấy hiệu ứng (nếu UI Guide hỗ trợ floating reaction).

### Verify DB (tuỳ chọn)

```sql
SELECT id, jsonb_array_length(interactions) AS n
FROM livestream_sessions
WHERE status = 'LIVE'
ORDER BY started_at DESC LIMIT 1;
-- Kỳ vọng: n tăng sau khi gửi chat/reaction (nếu API persist interactions)
```

**Expected**

- Interaction hiện realtime; được persist nếu API `/interactions` bật.

---

## LIVE-08 — [Both] LiveKit webhook handling

**Mục tiêu:** Webhook LiveKit cập nhật session; chữ ký sai bị từ chối.

**Tiên quyết:** Webhook URL trỏ đúng API (vd. `/api/v1/livestreams/webhook` hoặc path project đang dùng); secret khớp LiveKit dashboard.

### Procedure — Happy path (stop room / egress ended)

1. Làm LIVE-04 (Guide stop) **hoặc** end room từ LiveKit Cloud dashboard.
2. Theo dõi log API: nhận `egress_ended` / room finished.
3. DB:
   ```sql
   SELECT status, egress_id, s3_url, ended_at, recording_ready_at
   FROM livestream_sessions
   WHERE id = '<sessionId>';
   -- Kỳ vọng: ENDED; s3_url cập nhật khi có recording
   ```

### Procedure — Invalid signature

1. Gửi POST giả tới webhook endpoint với body hợp lệ JSON nhưng **sai** header chữ ký LiveKit:
   ```bash
   curl -s -o /dev/null -w "%{http_code}" -X POST \
     "http://localhost:18080/api/v1/livestreams/webhook" \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer totally-invalid" \
     -d '{"event":"egress_ended","egressInfo":{}}'
   ```
2. Kỳ vọng: **401/403** (hoặc 4xx); **không** đổi `livestream_sessions` thành ENDED nhầm.

**Expected**

- Event hợp lệ → backend cập nhật session.  
- Signature invalid → reject, DB không đổi sai.

---

## Ma trận nhanh

| ID | Actor chính | Entry UI chính | Pass khi |
|----|-------------|----------------|----------|
| LIVE-01 | Guide Mobile (+ verify Web) | Lịch trình → **Bắt đầu phát sóng** → **Bắt đầu phát** | `LIVE` |
| LIVE-02 | Parent Both | **Xem livestream đang phát** / **Xem live** | Video play |
| LIVE-03 | Parent Both | Cùng entry nhưng account ngoài audience | 403 / khóa |
| LIVE-04 | Guide stop + webhook | **Kết thúc** → confirm | `ENDED` (+ replay) |
| LIVE-05 | Parent Both | **Xem lại livestream (VOD)** / history | Chỉ tour của con |
| LIVE-06 | Guide Mobile (+ API) | Tour `COMPLETED` → start | `LIV-011` / khóa |
| LIVE-07 | Parent Web + Guide Mobile | Chat panel / reaction | Hiện + (tuỳ) persist |
| LIVE-08 | Ops / API | Webhook LiveKit | Update OK; bad sig reject |

---

## Gợi ý thứ tự chạy

1. Seed Tour L → **LIVE-01** → **LIVE-02** → **LIVE-07** → **LIVE-03** → **LIVE-04** → **LIVE-05** → **LIVE-08**.  
2. **LIVE-06** chạy riêng (đổi status `COMPLETED`) rồi **revert** Tour L về `IN_PROGRESS` nếu còn test tiếp.
