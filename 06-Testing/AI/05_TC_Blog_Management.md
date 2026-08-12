# 05 – Test Cases: Blog Management

> **Module:** Blog Management  
> **Prefix:** BM  
> **Tổng Test Cases:** 12  
> **Vòng test:** 3 rounds  

---

## 📊 Thống kê module

| Vòng | Passed | Failed | Pending | N/A |
|------|--------|--------|---------|-----|
| Round 1 | 12 | 0 | 0 | 0 |
| Round 2 | 12 | 0 | 0 | 0 |
| Round 3 | 12 | 0 | 0 | 0 |

---

## 📋 1. View Blog List

**API:** `GET /api/v1/public/blogs`  
**Pre-condition:** Truy cập ứng dụng

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **BM01** | Xem danh sách blog | ✅ Danh sách blog hiển thị đúng, có phân trang | ✅ | ✅ | ✅ |

**Postman Test:**
```http
GET {{BASE_URL}}/api/v1/public/blogs?page=0&size=10
```

**Expected Response:**
```json
{
  "status": 200,
  "data": {
    "content": [
      {
        "id": "uuid",
        "title": "Tour Đà Lạt 2025",
        "summary": "...",
        "author": { "id": "uuid", "name": "Nguyễn Văn A" },
        "publishedAt": "2025-03-15T10:00:00Z",
        "status": "PUBLISHED"
      }
    ],
    "totalElements": 25,
    "totalPages": 3,
    "currentPage": 0
  }
}
```

---

## 📖 2. View Blog Detail

**API:** `GET /api/v1/public/blogs/{id}`  
**Pre-condition:** Blog đã được đăng (PUBLISHED)

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **BM02** | Xem chi tiết bài blog | ✅ Hiển thị đầy đủ nội dung, tác giả, ngày đăng, ảnh | ✅ | ✅ | ✅ |

```http
GET {{BASE_URL}}/api/v1/public/blogs/{{BLOG_ID}}
```

---

## ✍️ 3. Add Blog Post

**API:** `POST /api/v1/blogs`  
**Pre-condition:** Đã đăng nhập (có quyền tạo blog)

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **BM03** | Tạo blog với dữ liệu hợp lệ | title, content đầy đủ, status: PUBLISHED | ✅ Blog được tạo thành công, ID được trả về | ✅ | ✅ | ✅ |
| **BM04** | Tạo blog thiếu thông tin bắt buộc | title: `""` hoặc content: `""` | ❌ Lỗi validation "Trường không được bỏ trống" | ✅ | ✅ | ✅ |

**Postman Test:**
```http
POST {{BASE_URL}}/api/v1/blogs
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "title": "Kinh nghiệm tổ chức tour học sinh 2025",
  "content": "Nội dung bài viết đầy đủ...",
  "summary": "Tóm tắt ngắn gọn",
  "status": "PUBLISHED",
  "coverImageUrl": "https://storage.ventourkid.vn/blogs/cover.jpg"
}
```

---

## ✏️ 4. Edit Blog Post

**API:** `PUT /api/v1/blogs/{id}` hoặc `PATCH /api/v1/blogs/{id}`  
**Pre-condition:** Đã đăng nhập, là tác giả blog

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **BM05** | Chỉnh sửa blog thành công | Dữ liệu hợp lệ, là tác giả | ✅ Nội dung được cập nhật | ✅ | ✅ | ✅ |
| **BM06** | Chỉnh sửa blog của người khác | userId ≠ authorId | ❌ 403 Forbidden "Không có quyền chỉnh sửa" | ✅ | ✅ | ✅ |

---

## 🗑️ 5. Delete Blog Post

**API:** `DELETE /api/v1/blogs/{id}`  
**Pre-condition:** Đã đăng nhập, là tác giả hoặc Operator

| TC ID | Mô tả | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|----|----|-----|
| **BM07** | Xóa blog thành công | ✅ Blog bị xóa (soft delete), không còn hiển thị | ✅ | ✅ | ✅ |

---

## 💬 6. Comment/Reply on Blog

**API:** `POST /api/v1/blogs/{id}/interactions`  
**Pre-condition:** Đã đăng nhập

| TC ID | Mô tả | Dữ liệu đầu vào | Kết quả kỳ vọng | R1 | R2 | R3 |
|-------|-------|-----------------|-----------------|----|----|-----|
| **BM08** | Bình luận trên blog thành công | content: "Bình luận hợp lệ" | ✅ Bình luận được lưu và hiển thị | ✅ | ✅ | ✅ |
| **BM09** | Reply bình luận | parentInteractionId: ID bình luận cha | ✅ Reply được lưu dưới bình luận gốc | ✅ | ✅ | ✅ |
| **BM10** | Bình luận rỗng | content: `""` | ❌ "Nội dung bình luận không được bỏ trống" | ✅ | ✅ | ✅ |
| **BM11** | Bình luận quá dài | content: > 1000 ký tự | ❌ "Bình luận quá dài (tối đa 1000 ký tự)" | ✅ | ✅ | ✅ |
| **BM12** | Like blog | type: LIKE | ✅ Lượt like tăng 1 | ✅ | ✅ | ✅ |

**Postman Test - Bình luận:**
```http
POST {{BASE_URL}}/api/v1/blogs/{{BLOG_ID}}/interactions
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "type": "COMMENT",
  "content": "Bài viết rất hữu ích, cảm ơn tác giả!",
  "parentInteractionId": null
}
```

**Postman Test - Reply:**
```http
POST {{BASE_URL}}/api/v1/blogs/{{BLOG_ID}}/interactions
Authorization: Bearer {{ACCESS_TOKEN}}
Content-Type: application/json

{
  "type": "COMMENT",
  "content": "Tôi đồng ý với bình luận này!",
  "parentInteractionId": "{{PARENT_COMMENT_ID}}"
}
```

---

## 🔗 Luồng tích hợp: Blog Management

```mermaid
sequenceDiagram
    participant User
    participant App
    participant API
    participant DB

    User->>App: Xem danh sách blog
    App->>API: GET /public/blogs
    API->>DB: Query blogs (PUBLISHED)
    DB-->>API: Danh sách blog
    API-->>App: 200 OK + blog list
    
    User->>App: Tạo blog mới
    App->>API: POST /blogs {title, content, ...}
    API->>DB: Insert blog record
    DB-->>API: Blog created
    API-->>App: 201 Created + blog data
    
    User->>App: Bình luận blog
    App->>API: POST /blogs/{id}/interactions
    API->>DB: Insert interaction
    DB-->>API: Comment saved
    API-->>App: 201 Created
```

---

## 📱 UI Test - Blog Screens

### Màn hình Danh sách Blog

```
Test UI-BM-001:
✅ Danh sách blog load và hiển thị đúng
✅ Ảnh thumbnail hiển thị (lazy loading)
✅ Tên tác giả, ngày đăng hiển thị
✅ Pull-to-refresh hoạt động
✅ Infinite scroll hoặc nút "Xem thêm"
✅ Tìm kiếm blog theo từ khóa

Test UI-BM-002: Trống (empty state)
✅ Hiển thị icon và text "Chưa có bài viết nào"
```

### Màn hình Chi tiết Blog

```
Test UI-BM-003:
✅ Ảnh banner hiển thị đúng
✅ Content render đúng (HTML/Markdown)
✅ Phần bình luận hiển thị
✅ Nút Like, Comment, Share hoạt động
✅ Tap vào tên tác giả → xem hồ sơ
✅ Nút Back hoạt động
```

### Màn hình Tạo/Sửa Blog

```
Test UI-BM-004:
✅ Rich text editor hoạt động
✅ Upload ảnh từ gallery hoạt động
✅ Preview bài viết trước khi đăng
✅ Lưu nháp hoạt động
✅ Publish blog thành công
```
