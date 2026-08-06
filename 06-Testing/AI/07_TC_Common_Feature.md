# 07 – Test Cases: Common Feature

> **Module:** Common Feature (Tính năng chung)  
> **Prefix:** CF  
> **Tổng Test Cases:** 34  
> **Vòng test:** 3 rounds  

---

## 📊 Thống kê module

| Vòng | Passed | Failed | Pending |
|------|--------|--------|---------|
| Round 1 | 34 | 0 | 0 |
| Round 2 | 34 | 0 | 0 |
| Round 3 | 34 | 0 | 0 |

---

## 🏠 1. View Banner Homepage

**API:** `GET /api/v1/public/banners`  
**Pre-condition:** Truy cập ứng dụng

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **CF01** | Xem banner trang chủ | ✅ Danh sách banner ACTIVE hiển thị với ảnh và link | ✅ | ✅ | ✅ |

```http
GET {{BASE_URL}}/api/v1/public/banners
```

---

## 📂 2. View Categories Homepage

**API:** `GET /api/v1/public/categories`  
**Pre-condition:** Truy cập ứng dụng

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **CF02** | Xem danh mục trên trang chủ | ✅ Danh sách danh mục với ảnh và tên hiển thị | ✅ | ✅ | ✅ |

---

## ⭐ 3. View Popular Tours

**API:** `GET /api/v1/public/tour-packages/popular`  
**Pre-condition:** Truy cập ứng dụng

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **CF03** | Xem tour nổi bật | ✅ Top N tour được booking nhiều nhất hiển thị | ✅ | ✅ | ✅ |

---

## 🎯 4. View Recommendation Tours

**API:** `GET /api/v1/tour-packages/recommendations`  
**Pre-condition:** Đã đăng nhập (hoặc public với recommendation mặc định)

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **CF04** | Xem tour được gợi ý | ✅ Tour gợi ý dựa trên lịch sử xem/đặt của user | ✅ | ✅ | ✅ |

---

## 🔍 5. Filter Tours by Category

**API:** `GET /api/v1/public/tour-packages?categoryId={id}`  
**Pre-condition:** Truy cập ứng dụng

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **CF05** | Lọc tour theo danh mục hợp lệ | categoryId: valid UUID | ✅ Chỉ hiển thị tour thuộc danh mục đó | ✅ | ✅ | ✅ |
| **CF06** | Lọc với danh mục không tồn tại | categoryId: `non-existent-id` | ❌ 404 "Danh mục không tồn tại" | ✅ | ✅ | ✅ |
| **CF07** | Lọc với nhiều tiêu chí kết hợp | categoryId + minPrice + maxPrice + duration | ✅ Kết quả đáp ứng tất cả điều kiện lọc | ✅ | ✅ | ✅ |
| **CF08** | Sắp xếp kết quả lọc | sort: `price_asc` / `price_desc` / `rating` | ✅ Kết quả được sắp xếp đúng | ✅ | ✅ | ✅ |
| **CF09** | Phân trang kết quả lọc | page: 2, size: 5 | ✅ Trang 2 với 5 phần tử/trang | ✅ | ✅ | ✅ |

```http
GET {{BASE_URL}}/api/v1/public/tour-packages?categoryId={{CATEGORY_ID}}&page=0&size=10&sort=price_asc
```

---

## 🗺️ 6. Get Location from Google Maps

**API:** Map4D / Google Maps integration  
**Pre-condition:** API Key hợp lệ, có kết nối internet

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **CF10** | Tìm kiếm địa chỉ hợp lệ | query: `"Đà Lạt, Lâm Đồng"` | ✅ Trả về tọa độ và thông tin địa điểm | ✅ | ✅ | ✅ |
| **CF11** | Tìm kiếm địa chỉ rỗng | query: `""` | ❌ 400 "Từ khóa tìm kiếm không được bỏ trống" | ✅ | ✅ | ✅ |
| **CF12** | Reverse geocoding (tọa độ → địa chỉ) | lat: 11.9464, lng: 108.4419 | ✅ Trả về địa chỉ tương ứng với tọa độ | ✅ | ✅ | ✅ |
| **CF13** | Địa chỉ không tồn tại trên map | query: `"xyzxyzxyz không tồn tại"` | ❌ Trả về danh sách rỗng | ✅ | ✅ | ✅ |
| **CF14** | Tọa độ ngoài phạm vi Việt Nam | lat: 100, lng: 200 | ❌ "Tọa độ không hợp lệ" | ✅ | ✅ | ✅ |
| **CF15** | Lấy route giữa 2 điểm | origin + destination | ✅ Trả về route với khoảng cách và thời gian | ✅ | ✅ | ✅ |
| **CF16** | Tìm điểm tham quan gần đây | lat, lng, radius: 5km | ✅ Danh sách điểm tham quan trong bán kính | ✅ | ✅ | ✅ |
| **CF17** | Nhiều điểm dừng trong tour | waypoints: [...] | ✅ Route tối ưu qua tất cả điểm dừng | ✅ | ✅ | ✅ |

```http
GET {{BASE_URL}}/api/v1/map4d/search?query=Đà Lạt, Lâm Đồng
Authorization: Bearer {{ACCESS_TOKEN}}
```

---

## ⭐ 7. Auto Count Rating for Tour/Shop

**API:** `GET /api/v1/public/tour-packages/{id}/rating`  
**Pre-condition:** Tour đã có feedback với rating

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **CF18** | Tính rating trung bình tour | Tour có 5 feedback với rating 4,5,3,5,4 | ✅ Rating = 4.2, hiển thị sao đúng | ✅ | ✅ | ✅ |
| **CF19** | Rating khi chưa có feedback | Tour mới tạo | ✅ Rating = 0 hoặc "Chưa có đánh giá" | ✅ | ✅ | ✅ |
| **CF20** | Rating cập nhật sau khi thêm feedback | Submit feedback mới | ✅ Rating tự động cập nhật | ✅ | ✅ | ✅ |
| **CF21** | Rating với rating = 0 | feedback rating: 0 | ❌ "Rating phải từ 1-5" | ✅ | ✅ | ✅ |
| **CF22** | Rating với rating > 5 | feedback rating: 6 | ❌ "Rating phải từ 1-5" | ✅ | ✅ | ✅ |
| **CF23** | Phân phối rating (histogram) | Tour có nhiều feedback | ✅ Hiển thị số lượng từng mức sao | ✅ | ✅ | ✅ |

---

## 📡 8. Get Location GPS (Real-time Tracking)

**API:** `POST /api/v1/telemetry` (Tour Guide gửi) / `GET /api/v1/tracking/realtime` (Parent xem)  
**Pre-condition:** Tour đang diễn ra, Tour Guide đã đăng nhập

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **CF24** | Gửi tọa độ GPS hợp lệ | lat: 11.9464, lng: 108.4419 | ✅ Vị trí lưu thành công, phụ huynh nhận realtime | ✅ | ✅ | ✅ |
| **CF25** | Gửi GPS với lat không hợp lệ | lat: 200 | ❌ "Latitude phải từ -90 đến 90" | ✅ | ✅ | ✅ |
| **CF26** | Gửi GPS với lng không hợp lệ | lng: 200 | ❌ "Longitude phải từ -180 đến 180" | ✅ | ✅ | ✅ |
| **CF27** | Gửi GPS không có operationId | operationId: null | ❌ "Operation ID không được bỏ trống" | ✅ | ✅ | ✅ |
| **CF28** | Phụ huynh xem realtime | Nhận cập nhật < 5 giây | ✅ Vị trí hiển thị trên bản đồ realtime | ✅ | ✅ | ✅ |
| **CF29** | GPS khi offline (Tour Guide) | Mất kết nối internet | ✅ Cache local, gửi khi có mạng | ✅ | ✅ | ✅ |

---

## 🤖 9. AI Recommend Tours by Type

**API:** `GET /api/v1/ai/recommendations`  
**Pre-condition:** Đã đăng nhập

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **CF30** | Gợi ý tour theo lịch sử đặt | Có booking history | ✅ Tour gợi ý phù hợp sở thích | ✅ | ✅ | ✅ |
| **CF31** | Gợi ý tour cho user mới | Chưa có booking history | ✅ Gợi ý tour phổ biến nhất | ✅ | ✅ | ✅ |
| **CF32** | Chatbot tư vấn tour | message: "Tour nào phù hợp với học sinh lớp 5?" | ✅ AI trả lời và gợi ý tour phù hợp | ✅ | ✅ | ✅ |

---

## 🔍 10. Semantic Search for Tours

**API:** `GET /api/v1/search/tours?q=...`  
**Pre-condition:** Truy cập ứng dụng

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **CF33** | Tìm kiếm ngữ nghĩa | query: `"tour biển phù hợp trẻ em"` | ✅ Kết quả liên quan (dù không khớp từ khóa chính xác) | ✅ | ✅ | ✅ |

---

## 🔤 11. Elastic Search for Tours

**API:** `GET /api/v1/search/tours/elastic?q=...`  
**Pre-condition:** Truy cập ứng dụng

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **CF34** | Tìm kiếm toàn văn (full-text) | query: `"Đà Lạt"` | ✅ Kết quả chính xác, nhanh < 500ms | ✅ | ✅ | ✅ |

---

## 📱 UI Test - Common Features

### Màn hình Trang chủ

```
Test UI-CF-001: Kiểm tra banner
✅ Banner slideshow tự động chạy mỗi 3 giây
✅ Dot indicator hiển thị trang hiện tại
✅ Swipe trái/phải để chuyển banner
✅ Click banner → mở link đúng

Test UI-CF-002: Kiểm tra danh mục
✅ Icons/ảnh danh mục hiển thị rõ
✅ Tên danh mục hiển thị đủ (không bị cắt)
✅ Click danh mục → filter tour đúng
```

### Màn hình Tìm kiếm

```
Test UI-CF-003: Thanh tìm kiếm
✅ Focus vào thanh tìm kiếm → keyboard hiện
✅ Gợi ý tìm kiếm xuất hiện khi gõ
✅ Clear button xuất hiện khi có text
✅ Kết quả tìm kiếm hiển thị tức thì (debounce 300ms)
✅ Empty state khi không có kết quả
✅ Recent searches được lưu
```

### Màn hình Bản đồ Tracking

```
Test UI-CF-004: Bản đồ realtime
✅ Bản đồ load và hiển thị đúng
✅ Vị trí Tour Guide cập nhật real-time
✅ Icon xe bus di chuyển mượt mà
✅ Có thể zoom in/out bản đồ
✅ Nút "Về vị trí hiện tại" hoạt động
✅ Hiển thị tên điểm dừng tiếp theo
```
