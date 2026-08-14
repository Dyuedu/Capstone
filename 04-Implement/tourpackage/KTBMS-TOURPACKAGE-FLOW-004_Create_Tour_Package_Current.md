# KTBMS-TOURPACKAGE-FLOW-004 - Luồng tạo Tour Package hiện tại

## 1. Mục đích

Tài liệu này giải thích luồng tạo tour package đang có trong code hiện tại, đối chiếu với cấu trúc database trong `scripts/public_backup.sql`.

Phạm vi gồm:

- Tour Operator Staff hoặc user có quyền `TOURPACKAGE_MANAGE` tạo gói tour sẵn có.
- Tạo tour package dạng `DRAFT`.
- Chọn destination từ bảng `destinations`.
- Tạo hoặc chọn activity template tại destination.
- Tạo itinerary item cho package.
- Upload nhiều ảnh catalog/marketing lên S3 trong cùng request tạo package.

Không thuộc phạm vi:

- Booking cụ thể của một trường.
- Operation plan sau khi booking được xác nhận.
- Media phát sinh trong tour thực tế, vì phần đó dùng bảng khác, không dùng `tour_package_images`.

## 2. Vai trò và quyền

Theo API hiện tại:

| Hành động | Endpoint | Permission |
| --- | --- | --- |
| Xem danh sách/detail package | `GET /api/v1/tour-packages` | `TOURPACKAGE_VIEW` |
| Tạo package JSON | `POST /api/v1/tour-packages` | `TOURPACKAGE_MANAGE` |
| Tạo package kèm ảnh | `POST /api/v1/tour-packages/with-images` | `TOURPACKAGE_MANAGE` |
| Sửa thông tin package | `PATCH /api/v1/tour-packages/{id}` | `TOURPACKAGE_MANAGE` |
| Thêm itinerary item sau khi package đã tồn tại | `POST /api/v1/tour-packages/{id}/itinerary-items` | `TOURPACKAGE_MANAGE` |
| Publish/deactivate/reactivate/archive | `PATCH /api/v1/tour-packages/{id}/...` | `TOURPACKAGE_MANAGE` |

Code không hardcode role `TOUR_OPERATOR_STAFF`; hệ thống kiểm bằng permission. Vì vậy Tour Operator Staff tạo được package nếu account có `TOURPACKAGE_MANAGE`.

## 3. Các bảng liên quan trong `scripts/public_backup.sql`

### 3.1 `tour_packages`

Bảng chính lưu gói tour catalog.

Các cột quan trọng:

| Cột | Ý nghĩa |
| --- | --- |
| `id` | ID package |
| `name` | Tên gói tour |
| `target_grade` | Khối/lớp mục tiêu |
| `description` | Mô tả package |
| `duration_days` | Số ngày |
| `min_capacity`, `max_capacity` | Sức chứa |
| `base_price` | Giá cơ bản |
| `status` | `DRAFT`, `PUBLISHED`, `ARCHIVED`, `DEACTIVATED` |
| `created_by_staff_profile_id` | Staff tạo package |
| `updated_by_staff_profile_id` | Staff cập nhật gần nhất |

Khi tạo mới, service luôn set `status = DRAFT`.

### 3.2 `destinations`

Bảng lưu điểm đến catalog.

Các cột quan trọng:

| Cột | Ý nghĩa |
| --- | --- |
| `id` | ID destination |
| `destination_name` | Tên điểm đến |
| `address` | Địa chỉ |
| `latitude`, `longitude` | Tọa độ |
| `status` | `ACTIVE` hoặc `INACTIVE` |
| `last_updated_price` | Giá tham khảo mới nhất |

Trong luồng tạo package, UI load destination `ACTIVE` để operator chọn địa điểm.

### 3.3 `activity_templates`

Bảng lưu activity template dùng lại theo destination.

Các cột quan trọng:

| Cột | Ý nghĩa |
| --- | --- |
| `id` | ID activity template |
| `destination_id` | FK tới `destinations.id` |
| `name` | Tên activity |
| `detail` | Mô tả activity |
| `kind` | Mặc định `NORMAL` |
| `status` | `ACTIVE` hoặc `INACTIVE` |

Ý nghĩa nghiệp vụ:

- Một destination có nhiều activity template.
- Activity template là dữ liệu dùng lại giữa nhiều tour package.
- Khi tạo package, operator có thể chọn activity có sẵn hoặc tạo activity inline.

### 3.4 `tour_package_itinerary_item`

Bảng lưu lịch trình cụ thể của một tour package.

Các cột quan trọng:

| Cột | Ý nghĩa |
| --- | --- |
| `id` | ID itinerary item |
| `tour_package_id` | FK tới `tour_packages.id` |
| `activity_id` | FK tới `activity_templates.id`, chỉ có khi `kind = NORMAL` |
| `kind` | `NORMAL`, `PICKUP`, `DROPOFF` |
| `start_time` | Thời điểm tương đối/timeline của item |
| `title` | Tên bước lịch trình riêng trong package |
| `description` | Mô tả riêng của bước lịch trình |
| `sort_order` | Thứ tự hiển thị |

Ràng buộc quan trọng:

- `kind = NORMAL` thì bắt buộc có `activity_id`.
- `kind = PICKUP` hoặc `DROPOFF` thì `activity_id` phải null.
- Mỗi package chỉ nên có tối đa một `PICKUP` và một `DROPOFF`; service đang kiểm tra điều này.

### 3.5 `tour_package_images`

Bảng nối package với metadata ảnh catalog.

Các cột quan trọng:

| Cột | Ý nghĩa |
| --- | --- |
| `id` | ID ảnh trong gallery package |
| `tour_package_id` | FK tới `tour_packages.id`, `ON DELETE CASCADE` |
| `document_metadata_id` | FK tới `document_metadata.id` |
| `caption` | Chú thích ảnh |
| `sort_order` | Thứ tự ảnh |
| `is_cover` | Ảnh bìa |
| `created_by_account_id` | Account upload ảnh |

Index/ràng buộc:

- `idx_tour_package_images_package_sort` trên `(tour_package_id, sort_order)`.
- `ux_tour_package_images_one_cover`: mỗi package chỉ có một ảnh cover.

### 3.6 `document_metadata`

Bảng metadata file lưu trên S3.

Các cột quan trọng:

| Cột | Ý nghĩa |
| --- | --- |
| `bucket_name` | Bucket S3 |
| `object_key` | Key object trên S3 |
| `mime_type` | MIME type |
| `size_bytes` | Dung lượng |
| `checksum_sha256`, `etag`, `version_id` | Metadata kiểm tra/lưu trữ |
| `visibility` | Độ hiển thị |
| `storage_provider` | Provider lưu trữ |

URL ảnh không lưu cố định vào DB. Service sinh URL đọc ảnh khi trả response.

### 3.7 `tour_package_tags`

Bảng gắn tag cho package sau khi package đã tồn tại.

Luồng tạo package hiện tại không gắn tag trong request tạo mới; tag được attach/detach ở tab `Thẻ` sau khi package đã có `id`.

## 4. Mô hình dữ liệu nghiệp vụ

Quan hệ chính:

```text
destinations
└── activity_templates
    └── tour_package_itinerary_item
        └── tour_packages

tour_packages
├── tour_package_itinerary_item
├── tour_package_images
│   └── document_metadata
└── tour_package_tags
```

Cách hiểu:

- `destinations` là danh mục địa điểm.
- `activity_templates` là danh mục hoạt động tại địa điểm.
- `tour_package_itinerary_item` là lịch trình cụ thể của một package.
- `tour_package_images` là gallery/ảnh marketing của package.

Ví dụ:

```text
Destination: Côn Sơn - Kiếp Bạc
├── Activity template: Tham quan đền Kiếp Bạc
│   ├── Itinerary item trong package A: Dâng hương và nghe giới thiệu lịch sử
│   └── Itinerary item trong package B: Tìm hiểu nhân vật Trần Hưng Đạo
└── Activity template: Khám phá khu di tích Côn Sơn
    └── Itinerary item trong package A: Đi bộ tham quan chùa Côn Sơn
```

Activity template có thể được dùng lại. Itinerary item là phần package-specific.

## 5. Luồng UI hiện tại

Màn hình chính: `TourPackageDetailPage.jsx`.

### 5.1 Tab Thông tin chung

Operator nhập:

- Tên package.
- Khối lớp mục tiêu.
- Mô tả.
- Thời lượng.
- Giá cơ bản.
- Sức chứa.
- Ảnh package.

Ảnh được chọn nhiều file trên UI, có preview, caption và cover index.

Ở create mode, ảnh chưa upload ngay. File được giữ trong state `pendingImages` đến khi bấm tạo bản nháp.

### 5.2 Tab Lịch trình

UI load:

- `listDestinations({ status: 'ACTIVE' })` để chọn destination.
- Khi chọn destination, gọi `listActivities({ status: 'ACTIVE', destinationId })` để load activity template của destination đó.

Operator có thể:

- Chọn `NORMAL` để thêm điểm tham quan.
- Chọn `PICKUP` để thêm mốc đón học sinh.
- Chọn `DROPOFF` để thêm mốc trả học sinh.

Với `NORMAL`:

- Chọn destination.
- Xem danh sách activity templates tại destination.
- Nếu chưa có activity phù hợp, nhập activity mới.
- Nhập itinerary item theo activity.

Với `PICKUP` hoặc `DROPOFF`:

- Chỉ nhập thời điểm.
- Không gắn `activity_id`.
- Khi booking thật được tạo, hệ thống sẽ gắn mốc đón/trả với trường cụ thể.

### 5.3 Tạo bản nháp

Khi bấm `Lưu bản nháp` hoặc `Tạo gói tour (bản nháp)`, UI gom dữ liệu thành một payload:

```json
{
  "name": "Tour Côn Sơn - Kiếp Bạc",
  "targetGrade": "Khối 4 - 5",
  "description": "...",
  "durationDays": 1,
  "minCapacity": 30,
  "maxCapacity": 45,
  "basePrice": 250000,
  "activities": [
    {
      "clientKey": "tmp-act-...",
      "name": "Tham quan đền Kiếp Bạc",
      "detail": "Nghe giới thiệu lịch sử",
      "destinationId": "..."
    }
  ],
  "itinerary": [
    {
      "kind": "NORMAL",
      "startTime": "2026-07-15T02:00:00.000Z",
      "title": "Dâng hương và nghe thuyết minh",
      "description": "Hoạt động giáo dục lịch sử",
      "sortOrder": 0,
      "activityId": null,
      "activityClientKey": "tmp-act-..."
    },
    {
      "kind": "PICKUP",
      "startTime": "2026-07-15T00:30:00.000Z",
      "title": null,
      "description": null,
      "sortOrder": 1,
      "activityId": null,
      "activityClientKey": null
    }
  ]
}
```

Nếu có ảnh, UI gửi multipart:

```text
POST /api/v1/tour-packages/with-images
Content-Type: multipart/form-data

package: JSON CreateTourPackageRequest
images: MultipartFile[]
coverIndex: integer
captions: JSON string array
```

Nếu không xét ảnh, JSON endpoint cũ vẫn tồn tại:

```text
POST /api/v1/tour-packages
Content-Type: application/json
```

## 6. Luồng backend khi tạo package

Controller:

- `TourPackageController.create(...)`
- `TourPackageController.createWithImages(...)`

Service:

- `TourPackageServiceImpl.create(...)`
- `TourPackageServiceImpl.createWithImages(...)`

### 6.1 Tạo package row

Service tạo entity `TourPackage`:

1. Map các field cơ bản từ request.
2. Validate capacity range.
3. Set `status = DRAFT`.
4. Set `createdByStaffProfileId`.
5. Save vào `tour_packages`.

DB ghi:

```text
tour_packages
```

### 6.2 Tạo inline activity templates

Service gọi `persistInlineActivities(req.getActivities(), actorAccountId)`.

Với mỗi activity inline:

1. Kiểm tra `clientKey` không rỗng và không trùng.
2. Kiểm tra `name` và `destinationId`.
3. Load destination.
4. Destination phải `ACTIVE`.
5. Tạo `Activity` với `status = ACTIVE`.
6. Save vào `activity_templates`.
7. Publish `ActivityCreatedEvent`.
8. Lưu mapping `clientKey -> saved Activity`.

DB ghi:

```text
activity_templates
```

Lý do cần `clientKey`:

- Trước khi lưu DB, activity mới chưa có UUID thật.
- UI dùng `clientKey` tạm để itinerary item trỏ tới activity vừa tạo trong cùng request.
- Backend lưu activity trước, rồi thay `activityClientKey` bằng `activity_id` thật.

### 6.3 Tạo itinerary items

Service đọc `req.getItinerary()`.

Với mỗi line:

1. Nếu `kind` null thì mặc định `NORMAL`.
2. Nếu `kind` là `PICKUP` hoặc `DROPOFF`, kiểm tra trong cùng package chưa có loại đó.
3. Nếu `kind = NORMAL`:
   - Nếu có `activityId`, dùng activity có sẵn.
   - Nếu không có `activityId` nhưng có `activityClientKey`, resolve qua map inline activity.
   - Nếu không resolve được, lỗi `Inline activity template not found`.
4. Gọi `buildAndSaveItineraryLine(...)`.

DB ghi:

```text
tour_package_itinerary_item
```

### 6.4 Upload và lưu ảnh package

Chỉ xảy ra với endpoint:

```text
POST /api/v1/tour-packages/with-images
```

Service:

1. Validate file ảnh.
2. Upload từng file lên S3 qua storage service.
3. Tạo row metadata file trong `document_metadata`.
4. Tạo row gallery trong `tour_package_images`.
5. Set `is_cover = true` theo `coverIndex`, mặc định ảnh đầu tiên.

DB ghi:

```text
document_metadata
tour_package_images
```

Object S3 dùng prefix dạng:

```text
tour-packages/{packageId}/...
```

### 6.5 Transaction

`create(...)` và `createWithImages(...)` đang chạy trong `@Transactional`.

Ý nghĩa:

- Nếu lưu package thành công nhưng lưu activity/itinerary lỗi, transaction rollback phần DB.
- Nếu validate ảnh lỗi trước khi save, package không được tạo.
- Với upload S3, DB có transaction nhưng object đã upload lên S3 không tự rollback theo transaction database. Nếu cần bảo đảm cleanup vật lý, nên có cơ chế compensation riêng.

## 7. Luồng edit sau khi package đã tồn tại

Sau khi package đã có `id`, một số thao tác được thực hiện bằng endpoint riêng:

| Chức năng | Endpoint | Bảng tác động |
| --- | --- | --- |
| Sửa thông tin cơ bản | `PATCH /api/v1/tour-packages/{id}` | `tour_packages` |
| Thêm itinerary item | `POST /api/v1/tour-packages/{id}/itinerary-items` | `tour_package_itinerary_item` |
| Xóa itinerary item | `DELETE /api/v1/tour-packages/{id}/itinerary-items/{itemId}` | `tour_package_itinerary_item` |
| Thêm ảnh | `POST /api/v1/tour-packages/{id}/images` | `document_metadata`, `tour_package_images` |
| Đổi thứ tự ảnh | `PATCH /api/v1/tour-packages/{id}/images/reorder` | `tour_package_images` |
| Đặt ảnh bìa | `PATCH /api/v1/tour-packages/{id}/images/{imageId}/cover` | `tour_package_images` |
| Xóa ảnh | `DELETE /api/v1/tour-packages/{id}/images/{imageId}` | `tour_package_images` |
| Gắn/gỡ tag | `POST/DELETE /api/v1/tour-packages/{id}/tags/{tagId}` | `tour_package_tags` |

Trong edit mode, activity mới được tạo bằng API activity riêng:

```text
POST /api/v1/activities
```

Sau đó itinerary item trỏ trực tiếp bằng `activityId`.

## 8. Lifecycle package

Trạng thái package:

```text
DRAFT -> PUBLISHED
PUBLISHED -> DEACTIVATED
DEACTIVATED -> PUBLISHED
DRAFT/PUBLISHED/DEACTIVATED -> ARCHIVED
```

Service hiện tại không hard-require đủ itinerary, ảnh, duration hoặc price trước khi publish. Đây là chủ ý theo ADR hiện có: publish không bị chặn cứng bởi dữ liệu thiếu, UI chỉ cảnh báo mềm.

Public API chỉ nên hiển thị package `PUBLISHED`.

## 9. Phân biệt package template và booking thật

Tour package là gói tour sẵn có, mang tính template/catalog:

```text
tour_packages
tour_package_itinerary_item
activity_templates
destinations
```

Khi trường đặt tour, hệ thống không nên sửa trực tiếp template này. Booking/proposal/operation plan sẽ tạo dữ liệu cụ thể cho trường đó, ví dụ:

- Trường nào đi.
- Ngày đi thật.
- Số học sinh thật.
- Điểm đón/trả thật theo địa chỉ trường.
- Xe, hướng dẫn viên, thiết bị, roster.

Nói ngắn gọn:

- `tour_package_itinerary_item`: lịch trình mẫu của package.
- Booking itinerary/operation plan: lịch trình vận hành thật cho một trường cụ thể.

## 10. Các lỗi thường gặp trong luồng này

### 10.1 `Inline activity template not found`

Nguyên nhân:

- Một itinerary line gửi `activityClientKey`.
- Nhưng request `activities` không chứa activity inline có `clientKey` tương ứng.

Cách tránh:

- UI phải giữ activity inline trong state cho đến lúc submit.
- Khi gửi itinerary item trỏ bằng `activityClientKey`, payload phải gửi kèm activity inline tương ứng.

### 10.2 Destination không active

Backend sẽ reject khi tạo inline activity nếu destination không `ACTIVE`.

### 10.3 File ảnh không hợp lệ

Backend chỉ nhận ảnh hợp lệ theo validate hiện tại. File sai MIME type hoặc vượt giới hạn sẽ bị reject trước hoặc trong quá trình upload.

### 10.4 Trùng mốc pickup/dropoff

Mỗi package chỉ được có một `PICKUP` và một `DROPOFF`. Nếu gửi nhiều hơn một loại trong cùng request hoặc thêm sau đó, service trả lỗi conflict.

## 11. Tóm tắt theo thứ tự ghi database

Với request tạo package kèm ảnh:

```text
1. tour_packages
2. activity_templates, nếu request có inline activities
3. tour_package_itinerary_item, nếu request có itinerary
4. document_metadata, nếu có upload ảnh
5. tour_package_images, nếu có upload ảnh
```

Với request tạo package không ảnh:

```text
1. tour_packages
2. activity_templates, nếu request có inline activities
3. tour_package_itinerary_item, nếu request có itinerary
```

Tag không được tạo trong request đầu tiên. Tag được gắn sau khi package đã có `id`.

## 12. File code liên quan

Frontend:

- `05-Development/ventourkid-web/src/features/tourpackage/pages/TourPackageDetailPage.jsx`
- `05-Development/ventourkid-web/src/features/tourpackage/api/tourPackageApi.js`
- `05-Development/ventourkid-web/src/features/activity/api/activityApi.js`
- `05-Development/ventourkid-web/src/features/destination/api/destinationApi.js`

Backend:

- `05-Development/ventourkid-api/src/main/java/com/ventourkids/management/tourcatalog/controller/TourPackageController.java`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/management/tourcatalog/service/TourPackageServiceImpl.java`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/management/tourcatalog/dto/CreateTourPackageRequest.java`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/management/tourcatalog/entity/TourPackage.java`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/management/tourcatalog/entity/TourPackageItineraryItem.java`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/management/tourcatalog/entity/TourPackageImage.java`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/management/activity/entity/Activity.java`
- `05-Development/ventourkid-api/src/main/java/com/ventourkids/management/destination/entity/Destination.java`

Database reference:

- `scripts/public_backup.sql`
- `05-Development/ventourkid-api/database/sql-reference/V40__tour_package_images.sql`
- `05-Development/ventourkid-api/database/sql-reference/V41__tour_package_itinerary_item_details.sql`
