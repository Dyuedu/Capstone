# KTBMS-TOURPACKAGE-EDS-002 — Frontend Specification (Management UI)

| Field                 | Value                                     |
| --------------------- | ----------------------------------------- |
| **Document ID** | `KTBMS-TOURPACKAGE-EDS-002`             |
| **Parent**      | `KTBMS-TOURPACKAGE-EDS-000_Overview.md` |
| **Version**     | `1.0`                                   |
| **Date**        | `2026-07-02`                            |
| **Status**      | Approved                                  |
| **Applies to**  | `05-Development/ventourkid-web`         |

> Tham khảo `03-Design/ui_prototype/src/routes/tour-operator/pages/TourPackageManagement.tsx` (Tour Operator Staff CRUD, thật) — giữ bố cục `PageHeader` + `FilterBar` + `DataTable`, đổi mock data sang API thật, bổ sung màn hình chi tiết (prototype không có, chỉ có list + icon Edit/Delete chưa nối route) và các nút publish/deactivate/archive/quản lý itinerary/tag.

---

## 1. Scope theo Permission

| Permission             | UI nào bị/được gate                                                                                                                       |
| ---------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| `TOURPACKAGE_VIEW`   | Truy cập`/management/tour-packages` (list), `/management/tour-packages/:id` (chi tiết, read-only nếu không có `TOURPACKAGE_MANAGE`) |
| `TOURPACKAGE_MANAGE` | Hiện nút "Thêm gói tour", submit form, nút publish/deactivate/reactivate/archive, thêm/xoá itinerary item, gắn/gỡ tag                 |

Mặc định lúc seed: `TOUR_OPERATOR_STAFF`, `ADMIN` có cả 2 permission (EDS-000 §16) — **khác Destination/Activity (mặc định `TOUR_MANAGER`)**, theo đúng `UC-OPS-15` (đáng tin hơn `FR-05` tổng hợp mâu thuẫn, xem ADR-09 §Context).

## 2. Route Table

| Path                              | Component                 | Guard                                                                                                               |
| --------------------------------- | ------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| `/management/tour-packages`     | `TourPackageListPage`   | `<AccessRoute permissions={[PERMISSIONS.TOURPACKAGE_VIEW]}>`                                                      |
| `/management/tour-packages/new` | `TourPackageDetailPage` | `<AccessRoute permissions={[PERMISSIONS.TOURPACKAGE_MANAGE]}>`                                                    |
| `/management/tour-packages/:id` | `TourPackageDetailPage` | `<AccessRoute permissions={[PERMISSIONS.TOURPACKAGE_VIEW]}>` — tự ẩn action nếu thiếu `TOURPACKAGE_MANAGE` |

**Thay đổi cần làm ở code dùng chung:**

- `accessControl.js` — bổ sung `TOURPACKAGE_VIEW`, `TOURPACKAGE_MANAGE`.
- `managementMenu.js` — thêm `{ label: 'Gói tour', path: '/management/tour-packages', permission: 'TOURPACKAGE_VIEW' }`.
- `router.jsx` — thêm 3 route (§2), đặt cạnh nhóm route `/management/activities/*`.

## 3. Directory Structure

```
05-Development/ventourkid-web/src/features/tourpackage/
├── api/
│   └── tourPackageApi.js    ← staff CRUD + itinerary/tag management
├── components/
│   ├── TourPackageStatusPill.jsx
│   └── ItineraryItemForm.jsx     ← form nhỏ thêm 1 dòng itinerary (chọn activity + startTime)
├── hooks/
│   └── useTourPackages.js
├── pages/
│   ├── TourPackageListPage.jsx
│   └── TourPackageDetailPage.jsx  ← có tab con: Thông tin chung / Lịch trình (itinerary) / Thẻ (tags)
├── schemas/
│   └── tourPackageSchema.js
├── store/
└── types/
```

## 4. Screen Specification

### 4.1. `TourPackageListPage` (`/management/tour-packages`)

- **Header:** title "Gói tour", nút "Thêm gói tour" (chỉ hiện nếu có `TOURPACKAGE_MANAGE`).
- **Filter bar:** tìm theo tên (`keyword`), dropdown lọc `status` (4 giá trị).
- **Bảng, cột:**| Cột           | Nguồn dữ liệu                                 |
  | -------------- | ------------------------------------------------ |
  | Tên gói tour | `name`                                         |
  | Khối lớp     | `targetGrade`                                  |
  | Thời lượng  | `durationDays` ngày                           |
  | Giá           | `basePrice` (định dạng tiền VNĐ)          |
  | Trạng thái   | `status` → `TourPackageStatusPill` (4 màu) |
- **Khác với prototype:** cột `destination` (string đơn trong mock data prototype) đổi thành không hiển thị ở list (chỉ hiện ở detail, vì destination giờ là danh sách derived, có thể dài) — thay bằng cột "Số điểm dừng" (đếm `itineraryItems.length`) để staff ước lượng độ phức tạp lịch trình mà không cần vào chi tiết.
- Click 1 dòng → `/management/tour-packages/:id`.

### 4.2. `TourPackageDetailPage` (`/management/tour-packages/new` | `/management/tour-packages/:id`) — 3 tab

#### Tab "Thông tin chung"

| Field                           | Input                       | Validation                | Bắt buộc                                                                                            |
| ------------------------------- | --------------------------- | ------------------------- | ----------------------------------------------------------------------------------------------------- |
| `name`                        | text                        | max 200                   | Có                                                                                                   |
| `targetGrade`                 | text/select                 | max 100                   | Có                                                                                                   |
| `description`                 | textarea                    | —                        | Không                                                                                                |
| `durationDays`                | number                      | > 0                       | Không (Confidence Trung bình — xem ADR-09, form không chặn publish nếu thiếu, chỉ cảnh báo) |
| `minCapacity`/`maxCapacity` | number                      | ≥ 0 / > 0,`max ≥ min` | Không                                                                                                |
| `basePrice`                   | number (định dạng tiền) | > 0                       | Không                                                                                                |

- **Trạng thái:** nút hành động theo state machine (§4.2 dưới) thay vì dropdown tự do — cùng lý do Destination/Activity.
- **Nút publish có cảnh báo mềm** (không chặn) nếu `durationDays`/`basePrice` chưa nhập: *"Gói tour chưa có thời lượng/giá — Guest sẽ khó đánh giá khi xem công khai. Vẫn muốn publish?"* — vì ADR-09 không có ràng buộc cứng, chỉ khuyến nghị UX.

**Nút hành động theo trạng thái hiện tại:**

| Trạng thái hiện tại | Nút hiển thị                                               |
| ----------------------- | ------------------------------------------------------------- |
| `DRAFT`               | "Publish", "Lưu bản nháp", "Huỷ bản nháp (Archive)"     |
| `PUBLISHED`           | "Ngừng cung cấp (Deactivate)", "Lưu trữ (Archive)"        |
| `DEACTIVATED`         | "Kích hoạt lại (Reactivate)", "Lưu trữ (Archive)"        |
| `ARCHIVED`            | *(không có nút hành động nào — terminal, chỉ xem)* |

#### Tab "Lịch trình" (itinerary)

- Danh sách `TourPackageItineraryItem` sắp xếp theo `startTime`, mỗi dòng hiện: thời điểm, tên Activity, tên Destination (join qua `activity.destination`).
- Nút "Thêm điểm dừng" → mở `ItineraryItemForm`: chọn `startTime` (datetime picker) + chọn `activityId` (dropdown, populate từ `GET /activities?status=ACTIVE` — chỉ Activity ACTIVE, UX affordance giống Destination dropdown ở Activity feature; backend vẫn validate lại `PKG_ACTIVITY_NOT_USABLE`).
- Mỗi dòng có nút xoá (gọi `DELETE .../itinerary-items/:itemId` — đây là DELETE thật, không phải soft-delete, vì itinerary item không phải "master data" mà chỉ là dòng lắp ráp, xem EDS-001 §9.1 ghi chú).

#### Tab "Thẻ" (tags)

- Multi-select chip từ danh sách Tag có sẵn (`GET /tags` — endpoint đơn giản, không có trong §Phạm vi tài liệu backend chi tiết vì Tag CRUD ngoài phạm vi, nhưng list Tag hiện có vẫn cần API tối thiểu).
- Gắn/gỡ gọi `POST`/`DELETE /tour-packages/:id/tags/:tagId` tương ứng mỗi lần chọn/bỏ chọn chip (không có nút "Lưu" riêng cho tab này, lưu ngay khi thao tác — giống pattern chip-toggle thông dụng).

**Error handling chung:** `PKG_VALIDATION_FAILED` → lỗi theo field; `PKG_ACTIVITY_NOT_USABLE` → lỗi hiển thị ngay dưới dropdown activity trong `ItineraryItemForm`; `PKG_INVALID_STATUS_TRANSITION` → toast (hiếm khi xảy ra vì UI đã ẩn nút không hợp lệ theo state, nhưng vẫn cần xử lý phòng trường hợp 2 tab cùng mở race condition); `PKG_ACCESS_DENIED` → toast, không điều hướng.

## 5. Gaps vs Prototype

| #  | Prototype (`TourPackageManagement.tsx`)          | Quyết định                                                                      | Lý do                                                                                                                               |
| -- | -------------------------------------------------- | ---------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| G1 | Cột`destination` string đơn                   | Bỏ khỏi list, hiển thị đầy đủ (danh sách) ở tab Lịch trình của detail | ERD xác nhận 1 gói tour có thể nhiều destination (qua nhiều Activity) — string đơn là đơn giản hoá sai của prototype |
| G2 | Nút Delete (icon`Trash2`) xoá thẳng gói tour | Đổi thành "Lưu trữ (Archive)" — không có hard-delete                       | Nhất quán nguyên tắc soft-delete toàn bộ 3 module catalog                                                                      |
| G3 | Không có màn hình chi tiết/lịch trình nào  | Thiết kế mới hoàn toàn (3 tab)                                                | Prototype chỉ có list, cần bổ sung để phục vụ`UC-OPS-15` đầy đủ (create/update/publish/deactivate + lắp itinerary)    |

---

*EDS-002 Frontend (Management) v1.0 — Tour Package Management, tạo 2026-07-02.*
