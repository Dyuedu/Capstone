# KTBMS-DESTINATION-EDS-002 — Frontend Specification (Management UI)

| Field                 | Value                                     |
| --------------------- | ----------------------------------------- |
| **Document ID** | `KTBMS-DESTINATION-EDS-002`             |
| **Parent**      | `KTBMS-DESTINATION-EDS-000_Overview.md` |
| **Version**     | `1.0`                                   |
| **Date**        | `2026-07-02`                            |
| **Status**      | Approved                                  |
| **Applies to**  | `05-Development/ventourkid-web`         |

> ⭐ **Khác với Booking (3 file frontend theo actor cố định — Sales/SchoolRep/TourManager), Destination chỉ có 1 file frontend duy nhất** vì đây là UI quản trị nội bộ dùng chung, gating theo **permission** (`DESTINATION_VIEW`/`DESTINATION_MANAGE`, ADR-05) chứ không cứng theo 1 role cụ thể — bất kỳ role nào Admin cấp quyền cũng thấy đúng 1 giao diện này. Đây KHÔNG phải suy đoán — đã xác nhận qua code hiện có: `ventourkid-web/src/features/auth/components/AccessRoute.jsx` + `accessControl.js` đã hỗ trợ sẵn cách gate 1 route chỉ bằng `permissions` (không kèm `roles`), dùng cho `/tours` và `/operations/live` hiện tại (`router.jsx` dòng 133-140, 180-187) — đây là pattern đúng cần theo, khác với helper `salesOnly`/`tourManagerOnly`/`adminOnly` (hardcode role) mà Booking đã dùng.

---

## 1. Scope theo Permission

> Không có khái niệm "theo Role" ở tài liệu này (khác Booking) — UI hiển thị/khoá theo 2 permission code đã định nghĩa tại `KTBMS-DESTINATION-EDS-000` §16:

| Permission             | UI nào bị/được gate                                                                                                                              |
| ---------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| `DESTINATION_VIEW`   | Truy cập route`/management/destinations` (list) và `/management/destinations/:id` (chi tiết, read-only nếu không có `DESTINATION_MANAGE`) |
| `DESTINATION_MANAGE` | Hiện nút "Thêm đối tác", cho phép submit form tạo/sửa, hiện nút "Kích hoạt"/"Ngừng hợp tác"                                           |

Mặc định lúc seed: `TOUR_MANAGER` và `ADMIN` có cả 2 permission (EDS-000 §16) — Admin có thể cấp thêm cho role khác qua `/management/roles` (hiện là `ModulePlaceholderPage`, chưa có backend CRUD — xem EDS-001 §11.1 Prerequisites).

## 2. Route Table

| Path                             | Component                 | Guard                                                                                                                                 |
| -------------------------------- | ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| `/management/destinations`     | `DestinationListPage`   | `<AccessRoute permissions={[PERMISSIONS.DESTINATION_VIEW]}>` (KHÔNG có `roles` — xem lưu ý đầu file)                       |
| `/management/destinations/new` | `DestinationDetailPage` | `<AccessRoute permissions={[PERMISSIONS.DESTINATION_MANAGE]}>`                                                                      |
| `/management/destinations/:id` | `DestinationDetailPage` | `<AccessRoute permissions={[PERMISSIONS.DESTINATION_VIEW]}>` — component tự ẩn nút sửa/lưu nếu thiếu `DESTINATION_MANAGE` |

**Thay đổi cần làm ở code dùng chung (không thuộc package `features/destination`, ghi chú để không quên):**

- `ventourkid-web/src/features/auth/accessControl.js` — bổ sung 2 permission mới vào `PERMISSIONS`: `DESTINATION_VIEW: 'DESTINATION_VIEW'`, `DESTINATION_MANAGE: 'DESTINATION_MANAGE'`.
- `ventourkid-web/src/app/menu/managementMenu.js` — thêm mục nav mới:
  ```js
  { label: 'Đối tác điểm đến', path: '/management/destinations', permission: 'DESTINATION_VIEW' }
  ```
- `ventourkid-web/src/app/router.jsx` — thêm 3 route (§2) theo đúng vị trí nhóm `/management/*` hiện có (sau dòng `/management/audit-logs`).

## 3. Directory Structure

> Theo scaffold sẵn có của các feature khác (`booking`, `consent`, `attendance`...) — tạo mới `features/destination` với đủ 7 thư mục con.

```
05-Development/ventourkid-web/src/features/destination/
├── api/
│   └── destinationApi.js       ← axiosClient wrapper: list/get/create/update/activate/deactivate
├── components/
│   └── DestinationStatusPill.jsx
├── hooks/
│   └── useDestinations.js      ← list + filter (status, keyword)
├── pages/
│   ├── DestinationListPage.jsx
│   └── DestinationDetailPage.jsx  ← dùng chung cho "new" và "edit" (khớp pattern ui_prototype DestinationPartnerDetail.tsx)
├── schemas/
│   └── destinationSchema.js    ← zod schema, khớp CreateDestinationRequest/UpdateDestinationRequest (EDS-001 §8.2)
├── store/
│   └── (không cần Zustand store riêng — dữ liệu list/detail fetch trực tiếp qua hook, theo pattern ToursPage đơn giản, KHÔNG theo pattern phức tạp của booking)
└── types/
    └── destination.types.js (JSDoc typedef nếu cần, dự án dùng JS thường không TS)
```

## 4. Screen Specification

### 4.1. `DestinationListPage` (`/management/destinations`)

> Tham khảo trực tiếp `03-Design/ui_prototype/src/routes/tour-manager/pages/DestinationPartnerList.tsx` — giữ nguyên bố cục (`PageHeader` + `FilterBar` + `DataTable`), đổi nguồn dữ liệu từ mock `destinationPartners` sang gọi API thật.

- **Header:** title "Đối tác điểm đến", nút "Thêm đối tác" (chỉ hiện nếu có `DESTINATION_MANAGE`) → điều hướng `/management/destinations/new`.
- **Filter bar:** ô tìm theo tên/địa chỉ (`keyword`, debounce gọi `GET /destinations?keyword=`), dropdown lọc trạng thái (`ACTIVE`/`INACTIVE`, tất cả).
- **Bảng (DataTable), cột:**| Cột                    | Nguồn dữ liệu                                                                 |
  | ----------------------- | -------------------------------------------------------------------------------- |
  | Đối tác điểm đến | `name`                                                                         |
  | Địa chỉ              | `address`                                                                      |
  | Liên hệ               | `contactFullName` + `phone` (2 dòng hoặc gộp `contactFullName (phone)`) |
  | Trạng thái            | `status` → `DestinationStatusPill` (2 màu: ACTIVE=xanh, INACTIVE=xám)     |
- Click 1 dòng → điều hướng `/management/destinations/:id`.
- **Khác với prototype:** bỏ cột "Tour đang hoạt động" (`activeTours`) — số liệu này phụ thuộc module Activity/Tour Package (chưa tồn tại, xem EDS-000 §Phạm vi); sẽ bổ sung lại khi Activity Management (ADR-08) hoàn thành và có API đếm.

### 4.2. `DestinationDetailPage` (`/management/destinations/new` | `/management/destinations/:id`)

> Tham khảo `DestinationPartnerDetail.tsx` — cùng bố cục `Card` + form 1 cột, đổi `useParams().id === 'new'` giữ nguyên logic phân biệt create/edit.

- **Form fields (react-hook-form + zod, khớp `CreateDestinationRequest`/`UpdateDestinationRequest` — EDS-001 §8.2):**
  | Field                                             | Input                                                                       | Validation                             | Bắt buộc                                                                                     |
  | ------------------------------------------------- | --------------------------------------------------------------------------- | -------------------------------------- | ---------------------------------------------------------------------------------------------- |
  | `name`                                          | text                                                                        | max 200 ký tự                        | Có                                                                                            |
  | `contactFullName`                               | text                                                                        | max 200 ký tự                        | Không                                                                                         |
  | `phone`                                         | text                                                                        | max 20 ký tự                         | Không —**bổ sung so với prototype**, xem §5 Gaps                                    |
  | `email`                                         | text                                                                        | định dạng email, max 254            | Không                                                                                         |
  | `address`                                       | textarea                                                                    | max 500 ký tự                        | Không                                                                                         |
  | `lastUpdatedPrice`, `latitude`, `longitude` | number, trong nhóm "Thông tin bổ sung" (collapsible, mặc định đóng) | số dương (giá), toạ độ hợp lệ | Không — Confidence Trung bình (EDS-001 §5.2), MVP có thể ẩn hoàn toàn nếu chưa cần |
- **Trạng thái:** hiển thị `DestinationStatusPill` ở header (KHÔNG có trong form khi tạo mới — mặc định `ACTIVE` phía backend); khi xem/sửa (không phải "new"), có 2 nút riêng biệt "Kích hoạt"/"Ngừng hợp tác" (gọi `PATCH /activate` hoặc `/deactivate`) thay vì dropdown chọn trạng thái tự do như prototype — khớp đúng thiết kế backend `activate()`/`deactivate()` tách biệt khỏi `update()` (EDS-001 §11.3 bước 2), tránh cho phép FE tự set status tuỳ ý qua form update chung.
- **Nút hành động:** "Lưu đối tác"/"Lưu thay đổi" (chỉ hiện nếu có `DESTINATION_MANAGE`, gọi `POST`/`PATCH`), "Huỷ" (quay lại list). Nếu người dùng chỉ có `DESTINATION_VIEW` (không có `DESTINATION_MANAGE`): toàn bộ input readonly/disabled, không hiện nút Lưu/Kích hoạt/Ngừng hợp tác.
- **Error handling:** `DST_VALIDATION_FAILED` → hiển thị lỗi field tương ứng (map theo `details[].field`, khớp pattern lỗi 400 chuẩn dự án); `DST_ALREADY_ACTIVE`/`DST_ALREADY_INACTIVE` → toast lỗi, không đổi UI trạng thái (đã đồng bộ sẵn); `DST_ACCESS_DENIED` → toast "Bạn không có quyền thực hiện thao tác này", không điều hướng.

## 5. Gaps vs Prototype

| #  | Prototype (`ui_prototype/.../DestinationPartner*.tsx`)                                                      | Quyết định cho`ventourkid-web`                                                                                    | Lý do                                                                                                                                                                                                                                                                     |
| -- | ------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| G1 | Route nằm dưới`/tour-manager/destination-partners/*`, layout `DashboardLayout` riêng cho Tour Manager | Đổi sang`/management/destinations/*`, dùng `DashboardLayout` dùng chung (đã có sẵn, không phải per-role) | Prototype là demo tĩnh dựng riêng từng actor;`ventourkid-web` thật đã có 1 `DashboardLayout` chung + nav lọc theo permission (`managementMenu.js`) — khớp đúng hướng phân quyền động (ADR-05), không nên tạo lại route theo actor cố định |
| G2 | Cột "Tour đang hoạt động" (`activeTours`) trong list                                                   | Bỏ ở phiên bản này                                                                                                | Phụ thuộc Activity/Tour Package chưa tồn tại — xem §4.1                                                                                                                                                                                                             |
| G3 | Dropdown`<select>` cho status ngay trong form (tự do chọn ACTIVE/INACTIVE)                                | Đổi thành 2 nút hành động rời`activate()`/`deactivate()`                                                   | Khớp thiết kế backend tách lifecycle khỏi CRUD field (EDS-001 §11.3) — tránh 1 field status tự do có thể bị submit sai giá trị qua form update chung                                                                                                         |
| G4 | Không có input`phone` riêng (chỉ có "Người liên hệ" gộp chung)                                    | Thêm input`phone` riêng                                                                                            | ERD (`destinations.phone`) có cột riêng — form nên khớp entity đầy đủ, tránh mất dữ liệu                                                                                                                                                                   |
| G5 | Không có field giá tham khảo/toạ độ                                                                    | Thêm nhóm "Thông tin bổ sung" (collapsible, optional)                                                              | ERD có`last_updated_price`/`latitude`/`longitude` — đưa vào nhưng không bắt buộc, Confidence Trung bình (EDS-001 §5.2)                                                                                                                                    |

---

*EDS-002 Frontend (Management) v1.0 — Destination Partner Management, tạo 2026-07-02.*
