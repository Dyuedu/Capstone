# KTBMS-TOURPACKAGE-EDS-003 — Frontend Specification (Public UI)

| Field                 | Value                                     |
| --------------------- | ----------------------------------------- |
| **Document ID** | `KTBMS-TOURPACKAGE-EDS-003`             |
| **Parent**      | `KTBMS-TOURPACKAGE-EDS-000_Overview.md` |
| **Version**     | `1.0`                                   |
| **Date**        | `2026-07-02`                            |
| **Status**      | Approved                                  |
| **Applies to**  | `05-Development/ventourkid-web`         |

> ⭐ **Route công khai thật sự — KHÔNG bọc trong `ProtectedRoute`/`DashboardLayout`.** Đây là điểm khác biệt quan trọng nhất so với UI prototype: `BrowseTourPackages.tsx`/`TourPackageDetail.tsx` (prototype) dựng bên trong dashboard đã đăng nhập của School Representative — vi phạm BR-69 ("Public-facing content... must not require authentication", đã tự xác minh trong `business_rule.md`). Tài liệu này thiết kế lại đúng: route nằm ngang hàng `/home`, `/login` trong `router.jsx` (children của `RootLayout`, KHÔNG phải children của `ProtectedRoute`), phục vụ Guest chưa đăng nhập lẫn user đã đăng nhập (School Rep có thể xem cùng trang, không cần route riêng).

---

## 1. Route Table

| Path                   | Component                       | Guard                                                                                                            |
| ---------------------- | ------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| `/tour-packages`     | `PublicTourPackageListPage`   | **Không có** — nằm trong `RootLayout` children, cùng cấp `/home` (KHÔNG qua `ProtectedRoute`) |
| `/tour-packages/:id` | `PublicTourPackageDetailPage` | **Không có** — tương tự                                                                              |

> **Vì sao không dùng `/tours`:** path này đã tồn tại trong `router.jsx` hiện có (`AccessRoute permissions={[PERMISSIONS.TOUR_VIEW]}`, nằm trong `ProtectedRoute`, thuộc `features/tour` — 1 feature khác, yêu cầu đăng nhập). Dùng `/tour-packages` để tránh đụng route, đồng thời đặt tên rõ ràng khớp entity `TourPackage`.

**Thay đổi cần làm ở code dùng chung:**

- `router.jsx` — thêm 2 route **vào children của `RootLayout`** (ngang hàng `/home`, `/login`, `/register`), KHÔNG thêm vào children của `ProtectedRoute`/`DashboardLayout`:
  ```jsx
  { path: '/tour-packages', element: <PublicTourPackageListPage /> },
  { path: '/tour-packages/:id', element: <PublicTourPackageDetailPage /> },
  ```
- `LandingPage` (`/home`) — thêm link/CTA "Xem gói tour" trỏ tới `/tour-packages` (điểm vào chính cho Guest, khớp `UC-PUB-01` liệt kê "featured tour packages" trên homepage).
- **KHÔNG dùng `AccessRoute`/`ProtectedRoute` ở bất kỳ đâu trong 2 route này** — đây là yêu cầu bắt buộc (BR-69), không phải tuỳ chọn.

## 2. Directory Structure

```
05-Development/ventourkid-web/src/features/tourpackage/
├── api/
│   └── publicTourPackageApi.js   ← gọi /api/v1/public/tour-packages, KHÔNG gắn Authorization header
├── components/
│   └── TourPackageCard.jsx       ← dùng chung layout với TourPackageStatusPill (ẩn — public luôn PUBLISHED, không cần hiện pill)
├── pages/
│   ├── PublicTourPackageListPage.jsx
│   └── PublicTourPackageDetailPage.jsx
```

> Dùng chung package `features/tourpackage` với phần Management (EDS-002) — tách theo thư mục con `pages/` (list/detail Management vs Public), KHÔNG tạo feature folder riêng, vì cùng domain entity.

## 3. Screen Specification

### 3.1. `PublicTourPackageListPage` (`/tour-packages`) — khớp UC-PUB-02, UC-PUB-03

- **Layout:** grid card (không dùng `DashboardLayout`/`PageHeader` nội bộ — dùng layout công khai riêng, có thể tái sử dụng `PublicLegalLayout` đã có sẵn trong `features/legal/components/` làm khung tham khảo, hoặc layout mới tối giản có header/footer công khai).
- **Filter bar (khớp `UC-PUB-03`):** khối lớp (`targetGrade`), số ngày (`durationDays`), điểm đến (`destinationName` — text input hoặc dropdown populate từ danh sách destination xuất hiện trong các gói đã publish), chủ đề (`tag`, multi-select chip), khoảng giá (`minPrice`/`maxPrice`).
- **Card hiển thị mỗi gói tour:** ảnh (nếu có — KHÔNG có field ảnh trong ERD/entity hiện tại, xem §4 Gaps), tên, danh sách destination (rút gọn, vd "Hà Nội, Ninh Bình" — join `destinationNames`), số ngày, khối lớp, giá.
- Click card → `/tour-packages/:id`.
- **KHÔNG gọi bất kỳ API nào cần JWT** — `publicTourPackageApi.js` dùng 1 axios instance riêng (hoặc `axiosClient` không đính kèm interceptor gắn token) để đảm bảo route này hoạt động kể cả khi user hoàn toàn chưa từng đăng nhập (không có `authStorage` token).

### 3.2. `PublicTourPackageDetailPage` (`/tour-packages/:id`) — khớp UC-PUB-04

- **Layout:** tương tự prototype `TourPackageDetail.tsx` (ảnh lớn, thông tin bên phải, lịch trình bên trái) nhưng đặt trong layout công khai, không phải `DashboardLayout` school-rep.
- **Thông tin hiển thị:** tên, mô tả, giá/học sinh (`basePrice`), thời lượng (`durationDays`), sức chứa (`minCapacity`–`maxCapacity`), danh sách destination (`destinationNames`), danh sách tag.
- **Lịch trình:** liệt kê `itineraryItems` theo thứ tự `startTime` — hiển thị tên Activity + tên Destination + thời điểm (KHÔNG hiển thị lại `activityDetail` đầy đủ nếu quá dài, có thể rút gọn/expand). **Khác prototype** (dùng text tự do `{day, plan}` giả lập) — dữ liệu thật lấy từ `GET /public/tour-packages/:id` (đã bao gồm itinerary trong response, xem EDS-001 §8.2 — cần bổ sung `itineraryItems` vào `PublicTourPackageResponse` nếu muốn hiện đầy đủ, xem §4 Gaps ghi chú bổ sung).
- **CTA "Gửi yêu cầu đặt tour":** nếu user đã đăng nhập với role `SCHOOL_REPRESENTATIVE` → điều hướng `/school-rep/tours/:packageId/book` (route đã tồn tại, `CreateBookingRequestPage`, xem `router.jsx` dòng 117). Nếu chưa đăng nhập → điều hướng `/login?redirect=/tour-packages/:id` (giữ nguyên trang hiện tại để quay lại sau khi login). Nếu đã đăng nhập nhưng role khác `SCHOOL_REPRESENTATIVE` → ẩn CTA, hiện dòng chú thích "Chỉ đại diện nhà trường mới có thể gửi yêu cầu đặt tour."
- **404 handling:** nếu API trả `PKG_TOURPACKAGE_NOT_FOUND` (bao gồm cả trường hợp package đang DRAFT — backend không phân biệt, xem EDS-001 §9.3) → hiển thị trang "Không tìm thấy gói tour" chung, KHÔNG có thông báo nào gợi ý "gói tour này tồn tại nhưng chưa publish."

## 4. Gaps / Ghi chú bổ sung

| #  | Vấn đề                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               | Quyết định                                                                                                                                                                                                                                                                                                                                          |
| -- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| G1 | Không có field ảnh (`imageUrl`) trong entity `TourPackage` (ERD không có, prototype có `tour.image` mock)                                                                                                                                                                                                                                                                                                                                                                                                                                   | Ngoài phạm vi tài liệu này — dùng ảnh placeholder mặc định theo`targetGrade`/tag cho MVP, không chặn implement. Ghi nhận là gap tương lai nếu cần ảnh thật (sẽ cần thêm cột + upload flow tương tự `Contract.signedDocumentId` pattern của Booking).                                                                  |
| G2 | `PublicTourPackageResponse` (EDS-001 §8.2) hiện chưa liệt kê `itineraryItems` đầy đủ trong response — chỉ có `destinationNames`/`tagNames`                                                                                                                                                                                                                                                                                                                                                                                          | Khi implement EDS-001, cần bổ sung`List<PublicItineraryItemResponse> itineraryItems` vào `PublicTourPackageResponse` để trang chi tiết hiển thị lịch trình thật (không dùng dữ liệu giả như prototype) — ghi chú amendment cho EDS-001 §8.2 tại đây thay vì sửa lại file đó, vì phát hiện lúc thiết kế frontend. |
| G3 | CTA đặt tour trỏ sang`/school-rep/tours/:packageId/book` — route này đã tồn tại (Booking, đã implement) nhưng theo `KTBMS-BOOKING-EDS-000` §1, `Booking.tourPackageId` hiện **optional** vì "Tour Package Management module chưa có UI hoàn chỉnh". Sau khi module này (Tour Package) hoàn thành, có thể cân nhắc bổ sung ADR/EDS amendment cho Booking để bắt buộc `tourPackageId` khi luồng bắt đầu từ trang public — **ngoài phạm vi tài liệu này**, chỉ ghi nhận điểm tích hợp. |                                                                                                                                                                                                                                                                                                                                                        |

---

*EDS-003 Frontend (Public) v1.0 — Tour Package Management, tạo 2026-07-02.*
