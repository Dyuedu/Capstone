# KTBMS-ACTIVITY-EDS-002 — Frontend Specification (Management UI)

| Field                 | Value                                  |
| --------------------- | -------------------------------------- |
| **Document ID** | `KTBMS-ACTIVITY-EDS-002`             |
| **Parent**      | `KTBMS-ACTIVITY-EDS-000_Overview.md` |
| **Version**     | `1.0`                                |
| **Date**        | `2026-07-02`                         |
| **Status**      | Approved                               |
| **Applies to**  | `05-Development/ventourkid-web`      |

> ⭐ **Không có UI prototype tham khảo cho Activity** (đã xác nhận — không tìm thấy màn hình nào trong `03-Design/ui_prototype/`, xem ADR-08 §Context). Màn hình dưới đây thiết kế mới, bám theo pattern đã dùng ở Destination (`KTBMS-DESTINATION-EDS-002`) để nhất quán trải nghiệm trong cùng nhóm `/management/*`, gating theo permission (`ACTIVITY_VIEW`/`ACTIVITY_MANAGE`, ADR-05) — không cứng theo actor, dùng `<AccessRoute permissions={...}>` không kèm `roles`, giống Destination.

---

## 1. Scope theo Permission

| Permission          | UI nào bị/được gate                                                                                                              |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| `ACTIVITY_VIEW`   | Truy cập`/management/activities` (list), `/management/activities/:id` (chi tiết, read-only nếu không có `ACTIVITY_MANAGE`) |
| `ACTIVITY_MANAGE` | Hiện nút "Thêm hoạt động", cho phép submit form, hiện nút "Kích hoạt"/"Ngừng cung cấp"                                   |

Mặc định lúc seed: `TOUR_MANAGER`, `ADMIN` có cả 2 permission (EDS-000 §16).

## 2. Route Table

| Path                           | Component              | Guard                                                                                                                      |
| ------------------------------ | ---------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| `/management/activities`     | `ActivityListPage`   | `<AccessRoute permissions={[PERMISSIONS.ACTIVITY_VIEW]}>`                                                                |
| `/management/activities/new` | `ActivityDetailPage` | `<AccessRoute permissions={[PERMISSIONS.ACTIVITY_MANAGE]}>`                                                              |
| `/management/activities/:id` | `ActivityDetailPage` | `<AccessRoute permissions={[PERMISSIONS.ACTIVITY_VIEW]}>` — component tự ẩn nút sửa nếu thiếu `ACTIVITY_MANAGE` |

**Thay đổi cần làm ở code dùng chung:**

- `accessControl.js` — bổ sung `ACTIVITY_VIEW: 'ACTIVITY_VIEW'`, `ACTIVITY_MANAGE: 'ACTIVITY_MANAGE'` (cạnh `DESTINATION_VIEW`/`DESTINATION_MANAGE` đã thêm ở Destination — xem `KTBMS-DESTINATION-EDS-002` §2, làm 1 lần cho cả 2 nếu code chưa merge).
- `managementMenu.js` — thêm:
  ```js
  { label: 'Hoạt động trải nghiệm', path: '/management/activities', permission: 'ACTIVITY_VIEW' }
  ```
- `router.jsx` — thêm 3 route (§2), đặt cạnh nhóm route `/management/destinations/*`.

## 3. Directory Structure

```
05-Development/ventourkid-web/src/features/activity/
├── api/
│   └── activityApi.js          ← list/get/create/update/activate/deactivate + listByDestination
├── components/
│   └── ActivityStatusPill.jsx
├── hooks/
│   └── useActivities.js
├── pages/
│   ├── ActivityListPage.jsx
│   └── ActivityDetailPage.jsx  ← dùng chung "new"/"edit", theo pattern DestinationDetailPage
├── schemas/
│   └── activitySchema.js       ← zod, khớp CreateActivityRequest/UpdateActivityRequest (EDS-001 §8.2)
├── store/
└── types/
```

## 4. Screen Specification

### 4.1. `ActivityListPage` (`/management/activities`)

- **Header:** title "Hoạt động trải nghiệm", nút "Thêm hoạt động" (chỉ hiện nếu có `ACTIVITY_MANAGE`) → `/management/activities/new`.
- **Filter bar:** tìm theo tên (`keyword`), dropdown lọc theo `status`, dropdown lọc theo `destinationId` (populate từ `GET /destinations` — mọi trạng thái, để staff lọc xem cả activity thuộc destination đã INACTIVE).
- **Bảng, cột:**| Cột              | Nguồn dữ liệu                                                                                                                                   |
  | ----------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
  | Tên hoạt động | `name`                                                                                                                                           |
  | Điểm đến      | `destinationName` (denormalize từ `ActivityResponse`, EDS-001 §8.2) — click điều hướng sang `/management/destinations/:destinationId` |
  | Trạng thái      | `status` → `ActivityStatusPill`                                                                                                               |
- Click 1 dòng → `/management/activities/:id`.

### 4.2. `ActivityDetailPage` (`/management/activities/new` | `/management/activities/:id`)

- **Form fields:**
  | Field             | Input                                                                                                                                                                                                                                                   | Validation                     | Bắt buộc |
  | ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------ | ---------- |
  | `name`          | text                                                                                                                                                                                                                                                    | max 200 ký tự                | Có        |
  | `detail`        | textarea                                                                                                                                                                                                                                                | không giới hạn cứng (TEXT) | Không     |
  | `destinationId` | **select** — populate từ `GET /destinations?status=ACTIVE` (CHỈ destination ACTIVE, thực thi BR-54 ngay ở UI như 1 UX affordance — backend vẫn là nguồn xác thực cuối cùng qua `ACT_DESTINATION_NOT_ACTIVE`, xem EDS-001 §6.3) | Bắt buộc chọn 1             | Có        |
- **Trường hợp edit 1 activity mà `destinationId` hiện tại đang trỏ tới destination đã INACTIVE** (activity tạo từ trước khi destination bị deactivate — xem ADR-08 §Consequences gap đã biết): dropdown vẫn PHẢI hiển thị đúng destination hiện tại (dù INACTIVE) để không mất thông tin, kèm cảnh báo nhỏ "Điểm đến này hiện không hoạt động" — nhưng nếu user cố đổi sang 1 destination INACTIVE khác, submit sẽ bị chặn (`ACT_DESTINATION_NOT_ACTIVE`).
- **Trạng thái:** 2 nút hành động rời "Kích hoạt"/"Ngừng cung cấp" (không dùng dropdown tự do) — cùng lý do với Destination (EDS-002 Destination §4.2 Gap G3).
- **Nút hành động:** "Lưu hoạt động"/"Lưu thay đổi" (chỉ hiện nếu có `ACTIVITY_MANAGE`), "Huỷ".
- **Error handling:** `ACT_VALIDATION_FAILED` → lỗi theo field; `ACT_DESTINATION_NOT_ACTIVE` → lỗi hiển thị ngay dưới dropdown `destinationId` (không phải toast chung chung, vì user cần biết chính xác field nào sai); `ACT_ALREADY_ACTIVE`/`ACT_ALREADY_INACTIVE` → toast; `ACT_ACCESS_DENIED` → toast, không điều hướng.

## 5. Gaps vs Prototype

> N/A — không có prototype cho Activity (xem ghi chú đầu file). Bảng dưới liệt kê các điểm mà tài liệu này **chủ động khác** với pattern Destination, kèm lý do:

| #  | Điểm khác biệt so với Destination (`KTBMS-DESTINATION-EDS-002`)                                                                       | Lý do                                                                                                          |
| -- | -------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| G1 | Có thêm dropdown lọc theo`destinationId` ở list                                                                                        | Activity phụ thuộc Destination — cần cách lọc theo điểm đến cha, Destination không có nhu cầu này |
| G2 | Form dùng`<select>` cho `destinationId`, chỉ liệt kê destination ACTIVE (trừ khi đang edit activity có destination INACTIVE sẵn) | Thực thi BR-54 ngay ở UI, giảm tỉ lệ user gặp lỗi 409 muộn sau khi submit                               |

---

*EDS-002 Frontend (Management) v1.0 — Activity Catalog Management, tạo 2026-07-02.*
