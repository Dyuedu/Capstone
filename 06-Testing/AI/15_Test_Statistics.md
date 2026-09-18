# 15 – Test Statistics (Thống kê kết quả kiểm thử)

> **Dự án:** VentourKid (SEP490 – G70)  
> **Tài liệu:** Integration Test Report v1.2  
> **Người thực hiện:** DangHH (Review: AnhDQ)  
> **Ngày hoàn thành:** 12/04/2025  

---

## 📊 Tổng kết 3 vòng kiểm thử

### Bảng thống kê tổng hợp

| # | Module | Tổng TC | Round 1 Pass | Round 1 Fail | Round 2 Pass | Round 2 Fail | Round 3 Pass | Round 3 Fail |
|---|--------|---------|-------------|-------------|-------------|-------------|-------------|-------------|
| 1 | Account Management | 69 | 51 | 18 | 60 | 9 | 69 | 0 |
| 2 | Blog Management | 12 | 12 | 0 | 12 | 0 | 12 | 0 |
| 3 | Product Management | 25 | 25 | 0 | 25 | 0 | 25 | 0 |
| 4 | Common Feature | 34 | 34 | 0 | 34 | 0 | 34 | 0 |
| 5 | Feedback Management | 26 | 26 | 0 | 26 | 0 | 26 | 0 |
| 6 | Order Management | 37 | 37 | 0 | 37 | 0 | 37 | 0 |
| 7 | Discount Management | 6 | 6 | 0 | 6 | 0 | 6 | 0 |
| 8 | Voucher Management | 9 | 9 | 0 | 9 | 0 | 9 | 0 |
| 9 | Shop Management | 25 | 25 | 0 | 25 | 0 | 25 | 0 |
| 10 | Cart Management | 27 | 27 | 0 | 27 | 0 | 27 | 0 |
| 11 | Operator Feature | 112 | 112 | 0 | 112 | 0 | 112 | 0 |
| | **Tổng cộng** | **382** | **364** | **18** | **373** | **9** | **382** | **0** |

---

## 📈 Tiến trình theo vòng test

```
Round 1: ████████████████████████████████████████░░░░░░ 95.3% (364/382)
Round 2: ████████████████████████████████████████████░░ 97.6% (373/382)
Round 3: ████████████████████████████████████████████████ 100% (382/382)
```

| Vòng | Tổng | Passed | Failed | Pass Rate | Ghi chú |
|------|------|--------|--------|-----------|---------|
| Round 1 | 382 | 364 | 18 | **95.3%** | 18 bug phát hiện ở AM |
| Round 2 | 382 | 373 | 9 | **97.6%** | 9 bug còn lại ở AM |
| Round 3 | 382 | 382 | 0 | **100%** | Tất cả đã pass ✅ |

---

## 🐛 Danh sách Bug đã phát hiện và fix

### Round 1 – 18 Bug

| Bug ID | Module | TC ID | Mô tả Bug | Severity | Status |
|--------|--------|-------|-----------|----------|--------|
| BUG-001 | Account | AM24 | API không validate ngày sinh không hợp lệ | Medium | ✅ Fixed (Round 3) |
| BUG-002 | Account | AM25 | Cho phép ngày sinh ở tương lai | Medium | ✅ Fixed (Round 3) |
| BUG-003 | Account | AM26 | Không kiểm tra SĐT trùng khi cập nhật profile | High | ✅ Fixed (Round 3) |
| BUG-004 | Account | AM27 | Không validate format SĐT khi cập nhật | Medium | ✅ Fixed (Round 3) |
| BUG-005 | Account | AM28 | Cho phép SĐT trống khi cập nhật | Medium | ✅ Fixed (Round 3) |
| BUG-006 | Account | AM33 | Không kiểm tra email trùng khi cập nhật | High | ✅ Fixed (Round 3) |
| BUG-007 | Account | AM35 | API không báo lỗi khi mật khẩu cũ trống | Medium | ✅ Fixed (Round 2) |
| BUG-008 | Account | AM36 | Thông báo lỗi sai khi nhập mật khẩu cũ sai | Medium | ✅ Fixed (Round 2) |
| BUG-009 | Account | AM37 | API không báo lỗi khi mật khẩu mới trống | Medium | ✅ Fixed (Round 2) |
| BUG-010 | Account | AM38 | Không validate format mật khẩu mới | Medium | ✅ Fixed (Round 2) |
| BUG-011 | Account | AM39 | Không báo lỗi khi xác nhận mật khẩu trống | Medium | ✅ Fixed (Round 2) |
| BUG-012 | Account | AM40 | Cho phép đặt mật khẩu mới = mật khẩu cũ | Low | ✅ Fixed (Round 3) |
| BUG-013 | Account | AM45 | Forgot password: không validate trường trống | Medium | ✅ Fixed (Round 3) |
| BUG-014 | Account | AM46 | Forgot password: không validate format mật khẩu | Medium | ✅ Fixed (Round 3) |
| BUG-015 | Account | AM24 | UI: DatePicker không chặn ngày không hợp lệ | Low | ✅ Fixed (Round 3) |
| BUG-016 | Account | AM25 | UI: Không hiển thị lỗi "ngày sinh không hợp lệ" | Low | ✅ Fixed (Round 3) |
| BUG-017 | Account | AM26 | UI: Không thông báo SĐT trùng ngay lập tức | Low | ✅ Fixed (Round 3) |
| BUG-018 | Account | AM33 | UI: Không thông báo email trùng ngay lập tức | Low | ✅ Fixed (Round 3) |

### Round 2 – 9 Bug còn lại (đã Fix ở Round 3)

| Bug ID | Module | TC ID | Mô tả Bug | Severity | Status |
|--------|--------|-------|-----------|----------|--------|
| BUG-007 → 011 | Account | AM35-39 | Đã fix ở Round 2 | Medium | ✅ Fixed |
| BUG-001 → 006 | Account | AM24-28, AM33 | Fix validation backend | Medium/High | ✅ Fixed |
| BUG-012 → 014 | Account | AM40, AM45-46 | Fix logic nghiệp vụ | Low/Medium | ✅ Fixed |

---

## 📊 Phân tích bug theo mức độ

```
Critical : 0  ████ 0%
High     : 2  ████ 11.1%
Medium   : 12 ████████████████ 66.7%
Low      : 4  ████████ 22.2%
```

| Mức độ | Số lượng | Tỷ lệ |
|--------|---------|-------|
| Critical | 0 | 0% |
| High | 2 | 11.1% |
| Medium | 12 | 66.7% |
| Low | 4 | 22.2% |
| **Tổng** | **18** | **100%** |

---

## 🎯 Test Coverage

| Module | Số API Endpoint | Số TC | Coverage |
|--------|----------------|-------|---------|
| Authentication | 8 | 69 | 100% |
| Blog | 5 | 12 | 100% |
| Tour Package | 10 | 25 | 100% |
| Common/Search | 12 | 34 | 100% |
| Feedback/Report | 8 | 26 | 100% |
| Booking/Order | 15 | 37 | 100% |
| Discount | 4 | 6 | 100% |
| Voucher | 5 | 9 | 100% |
| School/Shop | 10 | 25 | 100% |
| Cart | 8 | 27 | 100% |
| Operator Admin | 40+ | 112 | 100% |
| **Tổng** | **125+** | **382** | **100%** |

---

## ✅ Tiêu chí chấp nhận – KẾT QUẢ

| Tiêu chí | Mục tiêu | Kết quả | Trạng thái |
|----------|---------|---------|-----------|
| Tỷ lệ Pass Round 1 | ≥ 70% | 95.3% | ✅ ĐẠT |
| Tỷ lệ Pass Round 2 | ≥ 85% | 97.6% | ✅ ĐẠT |
| Tỷ lệ Pass Round 3 | ≥ 95% | 100% | ✅ ĐẠT |
| Không còn bug Critical/High | 0 | 0 | ✅ ĐẠT |
| Test Coverage | ≥ 90% | 100% | ✅ ĐẠT |

---

## 📝 Kết luận và Khuyến nghị

### Kết luận

Integration Test cho dự án VentourKid đã hoàn thành thành công với kết quả:

- ✅ **382/382 test cases PASSED** sau 3 vòng kiểm thử
- ✅ **18 bugs đã phát hiện và sửa hoàn toàn**
- ✅ **Không còn bug Critical hoặc High** tồn đọng
- ✅ **Tất cả các luồng nghiệp vụ chính** đã được xác minh

### Khuyến nghị cho Sprint tiếp theo

1. **Tăng cường test tự động** – Xây dựng Postman/Newman automation cho regression test
2. **Test hiệu năng** – Tiến hành load test với 100 concurrent users
3. **Test bảo mật** – Kiểm tra SQL injection, XSS, CSRF trên các endpoint
4. **Test thiết bị đa dạng** – Test trên nhiều thiết bị Android (từ API 26+) và iOS (14+)
5. **Test offline mode** – Kiểm tra kỹ tính năng hoạt động khi mất mạng
6. **Test push notification** – Đảm bảo tất cả luồng thông báo hoạt động đúng
7. **Test với dữ liệu lớn** – Kiểm tra khi có 1000+ booking, 10000+ users

---

## 📂 Tài liệu đính kèm

| Tài liệu | Đường dẫn |
|---------|----------|
| File Excel gốc | `D:\Ky9\Report5.2_Integration Test.xlsx` |
| Postman Collection | `06-Testing/Integration-Test/VentourKid_Integration.postman_collection.json` |
| Test Environment | `06-Testing/Integration-Test/VentourKid_Staging.postman_environment.json` |
| Newman Report | `06-Testing/Integration-Test/reports/newman-report.html` |

---

*Tài liệu này được tạo tự động từ file Excel `Report5.2_Integration Test.xlsx` và codebase VentourKid.*  
*Cập nhật lần cuối: 2026-08-06 bởi Antigravity AI Assistant (SEP490-G70)*
