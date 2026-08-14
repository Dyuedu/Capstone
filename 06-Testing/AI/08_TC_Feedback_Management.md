# 08 – Test Cases: Feedback Management

> **Module:** Feedback Management (Phản hồi & Báo cáo)  
> **Prefix:** FM  
> **Tổng Test Cases:** 26  
> **Vòng test:** 3 rounds  

---

## 📊 Thống kê module

| Vòng | Passed | Failed | Pending |
|------|--------|--------|---------|
| Round 1 | 26 | 0 | 0 |
| Round 2 | 26 | 0 | 0 |
| Round 3 | 26 | 0 | 0 |

---

> **📌 Ánh xạ dự án VentourKid:**  
> - "Report Shop" → Báo cáo Tour/School không đáng tin cậy  
> - "Report Product" → Báo cáo thông tin tour sai lệch  
> - "Report Blog" → Báo cáo bài viết vi phạm  
> - "Submit Feedback" → Đánh giá và phản hồi sau tour  

---

## 🚩 1. Create Complaint Shop (Báo cáo School/Tour)

**API:** `POST /api/v1/reports`  
**Pre-condition:** Đã đăng nhập, đã tham gia tour của school đó

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **FM01** | Báo cáo school thành công | schoolId hợp lệ, lý do hợp lệ, có ảnh minh chứng | ✅ Báo cáo được ghi nhận, Operator nhận thông báo | ✅ | ✅ | ✅ |
| **FM02** | Báo cáo school với lý do trống | reason: `""` | ❌ "Lý do báo cáo không được bỏ trống" | ✅ | ✅ | ✅ |
| **FM03** | Báo cáo school với schoolId không hợp lệ | schoolId: `0` | ❌ "School không tồn tại" | ✅ | ✅ | ✅ |
| **FM04** | Báo cáo school với ảnh không hợp lệ | image: file .doc | ❌ "Định dạng ảnh không hợp lệ" | ✅ | ✅ | ✅ |
| **FM05** | Báo cáo school không có ảnh | image: null | ✅ Báo cáo vẫn được ghi nhận (ảnh không bắt buộc) | ✅ | ✅ | ✅ |

**Postman Test:**
```http
POST {{BASE_URL}}/api/v1/reports
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "targetType": "SCHOOL",
  "targetId": "{{SCHOOL_ID}}",
  "reason": "Thông tin tour không đúng với thực tế",
  "description": "Tour quảng cáo 50 học sinh nhưng thực tế nhồi nhét 80 em",
  "evidenceUrls": ["https://storage.ventourkid.vn/evidence/img1.jpg"]
}
```

---

## 🚩 2. Create Complaint Product (Báo cáo thông tin Tour)

**API:** `POST /api/v1/reports`  
**Pre-condition:** Đã đăng nhập

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **FM06** | Báo cáo tour thành công | tourId hợp lệ, lý do hợp lệ | ✅ Báo cáo được ghi nhận | ✅ | ✅ | ✅ |
| **FM07** | Báo cáo tour với lý do trống | reason: `""` | ❌ "Lý do không được bỏ trống" | ✅ | ✅ | ✅ |
| **FM08** | tourId không hợp lệ | tourId: `invalid` | ❌ "Tour không tồn tại" | ✅ | ✅ | ✅ |
| **FM09** | Ảnh minh chứng không hợp lệ | image: .exe | ❌ "Định dạng file không hợp lệ" | ✅ | ✅ | ✅ |
| **FM10** | Báo cáo tour đã bị xóa | tourId đã deleted | ❌ "Tour không tồn tại" | ✅ | ✅ | ✅ |

---

## 🚩 3. Create Complaint Blog (Báo cáo Blog)

**API:** `POST /api/v1/reports`  
**Pre-condition:** Đã đăng nhập

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **FM11** | Báo cáo blog vi phạm | blogId hợp lệ, lý do rõ ràng | ✅ Báo cáo ghi nhận, blog được xem xét | ✅ | ✅ | ✅ |
| **FM12** | Lý do báo cáo trống | reason: `""` | ❌ "Lý do không được bỏ trống" | ✅ | ✅ | ✅ |
| **FM13** | blogId không hợp lệ | blogId: `0` | ❌ "Blog không tồn tại" | ✅ | ✅ | ✅ |
| **FM14** | Ảnh minh chứng không hợp lệ | image: .mp4 | ❌ "Định dạng ảnh không hợp lệ" | ✅ | ✅ | ✅ |
| **FM15** | Báo cáo blog đã bị xóa | blogId đã deleted | ❌ "Blog không tồn tại" | ✅ | ✅ | ✅ |

---

## 👀 4. View User Feedback (School/Operator View)

**API:** `GET /api/v1/reports?targetType=USER`  
**Pre-condition:** Đã đăng nhập với quyền School hoặc Operator

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **FM16** | Xem danh sách phản hồi của người dùng | ✅ Danh sách feedback với thông tin user và nội dung | ✅ | ✅ | ✅ |

---

## 📊 5. View School's Reports (School View)

**API:** `GET /api/v1/reports/my-school`  
**Pre-condition:** Đăng nhập với quyền School

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **FM17** | Xem báo cáo về trường mình | ✅ Danh sách báo cáo về school với trạng thái xử lý | ✅ | ✅ | ✅ |

---

## 🔍 6. View School's Report Detail

**API:** `GET /api/v1/reports/{id}`  
**Pre-condition:** Đăng nhập với quyền School

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **FM18** | Xem chi tiết báo cáo | ✅ Thông tin đầy đủ: người báo cáo, lý do, ảnh, ngày, trạng thái | ✅ | ✅ | ✅ |

---

## 📝 7. View Blog Reports

**API:** `GET /api/v1/reports?targetType=BLOG`  
**Pre-condition:** Đăng nhập với quyền Operator

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **FM19** | Xem danh sách báo cáo blog | ✅ Danh sách blog bị báo cáo với số lần báo cáo | ✅ | ✅ | ✅ |

---

## 🔍 8. View Blog Report Detail

**API:** `GET /api/v1/reports/{id}`  
**Pre-condition:** Đăng nhập với quyền Operator

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **FM20** | Xem chi tiết báo cáo blog | ✅ Thông tin chi tiết báo cáo và nội dung blog bị báo cáo | ✅ | ✅ | ✅ |

---

## 📋 9. View Feedback List (After Tour Reviews)

**API:** `GET /api/v1/tour-packages/{id}/feedback`  
**Pre-condition:** Tour đã hoàn thành

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **FM21** | Xem danh sách đánh giá tour | ✅ Danh sách đánh giá với sao, bình luận, tên người dùng | ✅ | ✅ | ✅ |

---

## 🔍 10. View Feedback Detail

**API:** `GET /api/v1/feedback/{id}`  
**Pre-condition:** Feedback tồn tại

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **FM22** | Xem chi tiết đánh giá | ✅ Thông tin đầy đủ: rating, comment, ảnh, ngày gửi, user | ✅ | ✅ | ✅ |

---

## ⭐ 11. Submit Feedback (Đánh giá sau Tour)

**API:** `POST /api/v1/feedback`  
**Pre-condition:** Đăng nhập, đã hoàn thành tour (booking status: COMPLETED)

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **FM23** | Gửi đánh giá thành công | rating: 5, comment: "Rất tốt!", bookingId valid | ✅ Đánh giá được lưu, rating tour cập nhật | ✅ | ✅ | ✅ |
| **FM24** | Rating trống/không chọn | rating: null | ❌ "Vui lòng chọn điểm đánh giá" | ✅ | ✅ | ✅ |
| **FM25** | Rating không hợp lệ | rating: 6 hoặc 0 | ❌ "Rating phải từ 1 đến 5 sao" | ✅ | ✅ | ✅ |
| **FM26** | Đánh giá tour chưa hoàn thành | bookingStatus: PENDING | ❌ "Chỉ có thể đánh giá tour đã hoàn thành" | ✅ | ✅ | ✅ |

**Postman Test:**
```http
POST {{BASE_URL}}/api/v1/feedback
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "bookingId": "{{BOOKING_ID}}",
  "tourPackageId": "{{TOUR_PACKAGE_ID}}",
  "rating": 5,
  "comment": "Tour rất tuyệt vời, con em rất thích! Hướng dẫn viên nhiệt tình.",
  "imageUrls": ["https://storage.ventourkid.vn/feedback/img1.jpg"]
}
```

---

## 🔗 Luồng tích hợp: Feedback & Reporting

```mermaid
sequenceDiagram
    participant Parent
    participant App
    participant API
    participant Operator
    
    Parent->>App: Báo cáo tour vi phạm
    App->>API: POST /reports {targetType: TOUR, targetId, reason}
    API->>API: Tạo báo cáo, gán status: PENDING
    API->>Operator: Push notification "Báo cáo mới cần xem xét"
    API-->>App: 201 Created
    App-->>Parent: "Báo cáo đã được gửi"
    
    Operator->>API: GET /reports (xem danh sách)
    API-->>Operator: Danh sách báo cáo PENDING
    Operator->>API: PATCH /reports/{id}/resolve {action: WARN}
    API->>Parent: Notification "Báo cáo của bạn đã được xử lý"
    
    Parent->>App: Đánh giá tour sau hoàn thành
    App->>API: POST /feedback {rating, comment}
    API->>API: Tính lại rating trung bình của tour
    API-->>App: 201 Created
```

---

## 📱 UI Test - Feedback Screens

### Màn hình Báo cáo

```
Test UI-FM-001: Form báo cáo
✅ Chọn loại vi phạm từ dropdown (Sai thông tin/Lừa đảo/Nội dung phản cảm/Khác)
✅ Nhập mô tả chi tiết (textarea)
✅ Upload ảnh minh chứng (tối đa 5 ảnh)
✅ Preview ảnh trước khi gửi
✅ Submit thành công → Thông báo "Báo cáo đã được gửi"
✅ Nút gửi disable trong khi đang upload
```

### Màn hình Đánh giá Tour

```
Test UI-FM-002: Form đánh giá
✅ Star rating 1-5 với animation
✅ Textarea nhập bình luận
✅ Upload ảnh kỷ niệm của tour
✅ Submit thành công → Rating hiển thị trên trang tour
✅ Chỉ hiển thị nút đánh giá khi tour COMPLETED
```
