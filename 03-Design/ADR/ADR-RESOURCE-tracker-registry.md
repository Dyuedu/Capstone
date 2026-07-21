# ADR-RESOURCE-04 — Tracker Registry: danh bạ thiết bị GPS/LBS tối giản theo ERD v1, trạng thái IN_USE là suy diễn

**Status:** `Proposed`
**Date:** 2026-07-18
**Deciders:** GiapPQ (chờ review), Claude (AI-assisted)
**Context tags:** #resource-management #tracker #gpsdevice #data-model #lifecycle #qr
**US References:** `UC-TRK-01` (Register Tracker Device), `UC-TRK-06` (Deactivate or Retire Tracker); downstream: `UC-TRK-02` (Pair), `UC-OPS-06/07` (assignment plan), `UC-GUI-06` (swap QR hiện trường) ⭐ *CASE 2.0*
**BR References:** `BR-47` (vehicle-first tracking), `BR-28` (tracker cá nhân cần ủy quyền + TM duyệt — thuộc assignment), `BR-65` (audit); businessflow G10 ("thiết bị AVAILABLE" là điều kiện gán) ⭐ *CASE 2.0*

---

## Context — Bối cảnh

Tracker (thiết bị GPS/LBS gắn xe, và có điều kiện gắn học sinh được chọn — ADR-01, Q16 businessflow) cần một **registry thiết bị** trước khi các module sau có thể chạy: gán tracker cho xe (`vehicle_tracker_assignments` — ERD v1), tracker cá nhân (`student_tracker_assignment`), swap QR hiện trường (UC-GUI-06), telemetry ingest (UC-TRK-03). Package scaffold: `com.ventourkids.management.gpsdevice` (rỗng); `features/tracking` (telemetry — cũng rỗng).

Nguồn mâu thuẫn về độ "dày" của model:

1. **ERD v1 (mới nhất)** — box `trackers` **tối giản**: `id, device_code, status, created_at, updated_at`.
2. **SRS UC-TRK-01** (văn xuôi): "device code, QR code value, hardware identifier, firmware version, SIM/network information, status, and secure authentication secret or credential" — 7+ trường, không có trong ERD.
3. **businessflow.md** §3.5/G10: điều kiện gán tracker cá nhân gồm "thiết bị **AVAILABLE**"; GĐ4: thay tracker qua QR + log; GĐ5: "tracker thu hồi/unpair" là điều kiện đóng tour. §11.3 đánh dấu "Tracker registry + assignment 🔶" — phần assignment/telemetry chưa có, registry là mảnh phải làm trước.
4. **UC-TRK-06**: deactivate/retire/lost/damaged/maintenance "while preserving historical assignment and telemetry audit records".

Câu hỏi thiết kế trung tâm: (a) registry mỏng theo ERD hay dày theo SRS; (b) `status` mang những giá trị nào — đặc biệt có lưu "đang được gán" (IN_USE) trong registry không, khi bảng assignment (`vehicle_tracker_assignments.returned_at`) đã tự biết điều đó.

## Options Considered — Các lựa chọn đã xem xét

| Option | Mô tả | Pros | Cons |
|--------|-------|------|------|
| A | Model đầy đủ UC-TRK-01 (firmware, SIM, auth secret…) ngay | "Đủ" cho telemetry sau này | Không có cột nào trong ERD v1 xác nhận; auth secret thuộc bài toán telemetry ingest (features/tracking) chưa thiết kế — model trước là đoán; vi phạm nguyên tắc không suy diễn field |
| B | ERD-minimal + status 2 giá trị ACTIVE/INACTIVE như các registry khác | Nhất quán pattern | Không diễn đạt được nghiệp vụ thiết bị thật: LOST (mất — có thể tìm lại), MAINTENANCE (sửa), RETIRED (thanh lý — vĩnh viễn) là các lý-do-không-gán-được khác nhau, UC-TRK-06 yêu cầu phân biệt |
| C | ERD-minimal + `status` 4 giá trị vòng đời thiết bị (AVAILABLE/MAINTENANCE/LOST/RETIRED); **IN_USE không lưu trong registry** — suy diễn từ bảng assignment; QR value ≡ `device_code` | Khớp ERD (vẫn chỉ 1 cột status); phủ đúng UC-TRK-06; không dual-write trạng thái giữa 2 bounded context | Trả lời "tracker nào đang rảnh" cần join với assignment (khi module đó ra đời) — chấp nhận, xem Rationale |

## Decision — Quyết định

Chọn **Option C**.

- **Bảng `trackers`**: `id UUID PK`, `device_code VARCHAR(50) UNIQUE NOT NULL` (mã in trên thiết bị), `status VARCHAR(20) NOT NULL DEFAULT 'AVAILABLE'`, `created_at`, `updated_at`. Đúng ERD v1, không thêm cột phần cứng.
- **QR code ≡ `device_code`**: QR dán trên thiết bị encode chính `device_code` — không có cột `qr_code_value` riêng. Scan QR (UC-TRK-02/UC-GUI-06) = lookup theo `device_code`.
- **State machine registry** (chỉ tình trạng vật lý của thiết bị, không phải tình trạng sử dụng):

  `AVAILABLE ⇄ MAINTENANCE` · `AVAILABLE/MAINTENANCE → LOST` · `LOST → AVAILABLE` (tìm lại được) · `AVAILABLE/MAINTENANCE/LOST → RETIRED` (**terminal** — không có đường ra).
  Chuyển sang `LOST`/`RETIRED` bắt buộc kèm `reason` (audit BR-65). Không có DELETE — lịch sử assignment/telemetry phải giữ (UC-TRK-06).
- **IN_USE là trạng thái suy diễn**: "tracker đang gắn xe/học sinh" đọc từ bảng assignment (`vehicle_tracker_assignments`/`student_tracker_assignment` với `returned_at IS NULL`) — thuộc Operation/Tracking context, KHÔNG lưu trong `trackers.status`. Gate gán (G10, businessflow): module assignment check `status = AVAILABLE` **và** không có assignment đang mở, tại thời điểm gán.
- **Ngoài phạm vi registry** (ghi nhận tường minh, chờ thiết kế telemetry): hardware identifier, firmware, SIM, authentication secret cho telemetry ingest (UC-TRK-03), battery/last-seen (UC-TRK-04 — dữ liệu telemetry, không phải master data).

## Rationale — Lý do

Registry chỉ nên chứa những gì bất biến theo thiết bị và cần trước-khi-gán; mọi thứ khác hoặc là dữ liệu telemetry sống (pin, tín hiệu, last seen — sẽ do `features/tracking` sở hữu khi thiết kế UC-TRK-03), hoặc là credential của bài toán ingest chưa được thiết kế. ERD v1 tối giản chính là tín hiệu rằng team đã chọn hướng này. Không lưu IN_USE trong registry vì đó là **fact của quan hệ assignment**, không phải của thiết bị — lưu cả hai nơi tạo dual-write xuyên bounded context, đúng loại lỗi mà nguyên tắc F1 của businessflow §11.2 cảnh báo (2 module cùng ghi 1 state machine). Giá phải trả (join để biết "đang rảnh") nhỏ và chỉ phát sinh khi module assignment ra đời — lúc đó join là 1 query có index.

## Consequences — Hệ quả

**Positive:**
- UC-TRK-01/06 chạy được ngay, không chờ thiết kế telemetry.
- Interface đóng băng cho assignment/tracking: `trackers.id` + `device_code` (QR) + enum 4 giá trị + rule "chỉ gán khi AVAILABLE và không có assignment mở".
- Swap QR hiện trường (UC-GUI-06) chỉ cần lookup `device_code` — không phụ thuộc cột mới.

**Negative (trade-offs accepted):**
- Chưa có secure authentication cho telemetry — khi làm UC-TRK-03 sẽ cần ADR riêng (có thể thêm bảng `tracker_credentials` tách riêng thay vì cột trên registry).
- Màn "Available Pool / Device Types" (screen 09 §Tracker Planning) phân loại lanyard/beacon — **không có cột `device_type`** trong ERD v1; gap đã biết, cần BA xác nhận trước khi thêm.
- Battery/signal/last-seen (UC-TRK-04) không trả lời được từ registry — thuộc telemetry, đúng thiết kế.

**Risks:**
- Nếu thiết bị thật cần phân biệt loại (xe vs đeo cá nhân) ngay trong MVP để chặn gán sai loại, sẽ cần amendment thêm `device_type` — theo dõi khi Operation Plan core làm phần gán.

**Compliance Impact:** ⭐ *CASE 2.0*
- Registry không chứa PII. Lưu ý dây chuyền: tracker **cá nhân** gắn học sinh là dữ liệu vị trí trẻ em — kiểm soát ở tầng assignment/consent (BR-28, scope INDIVIDUAL_TRACKER — F3), không phải tầng registry này.

**Decisions unlocked:**
- Operation Plan core: `vehicle_tracker_assignments.tracker_id → trackers.id`; `student_tracker_assignment.tracker_id → trackers.id` (+ gate G10/F3).
- Thiết kế telemetry ingest (features/tracking): thêm credential + trạng thái online/battery ngoài registry.

---

## §AI Prompt Constraint ⭐ CASE 2.0 — BẮT BUỘC

```
Theo ADR-RESOURCE-04:
1. Bảng trackers đúng 5 cột ERD v1 (id, device_code, status, created_at, updated_at) — KHÔNG thêm firmware/SIM/hardware_id/auth_secret/battery/device_type khi chưa có ADR bổ sung.
2. status CHỈ có AVAILABLE/MAINTENANCE/LOST/RETIRED; RETIRED là terminal; transition ngoài bảng ở §Decision → lỗi TRK_INVALID_STATUS_TRANSITION 409; chuyển LOST/RETIRED bắt buộc reason.
3. KHÔNG lưu IN_USE/ASSIGNED trong trackers.status — tình trạng gán là suy diễn từ bảng assignment (module khác sở hữu).
4. QR value ≡ device_code — KHÔNG tạo cột qr_code_value riêng; device_code UNIQUE, trùng → TRK_DEVICE_CODE_DUPLICATE 409.
5. KHÔNG có endpoint DELETE; mọi thay đổi status publish TrackerStatusChangedEvent (kèm reason) qua ApplicationEventPublisher.
6. Registry KHÔNG kiểm tra assignment đang mở khi đổi status — gate "chỉ gán khi AVAILABLE + không có assignment mở" thuộc module assignment (pattern ADR-06).
7. Phân quyền theo ADR-RESOURCE-00: hasAuthority('TRACKER_VIEW'/'TRACKER_MANAGE'), seed grant chỉ cho ADMIN.
```

---
*Template version 2.0 — PrivacyOps Architecture Team — Tích hợp CASE 2.0*
*Section đánh dấu ⭐ là bổ sung mới từ CASE 2.0 methodology.*
