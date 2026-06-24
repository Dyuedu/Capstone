# AUTH_RBAC_IMPLEMENTATION_COMPLIANCE_REVIEW

## 1. Executive Summary

Báo cáo này đánh giá mức độ tuân thủ của bản hiện thực mã nguồn (implementation) đối với các module Authentication & RBAC (AUTH-001, AUTH-002, AUTH-003) so với tài liệu hợp đồng EDS và Test Spec đã được phê duyệt.
Hiện tại, mã nguồn đang ở trạng thái trộn lẫn giữa việc đã hiện thực (như Register, Google Login, Profile) và đang chờ Red Gate (các stub cho Login, Refresh, Session, Lock/Unlock). Mã nguồn kiến trúc bảo mật cốt lõi (SecurityConfig, JWT Filter, RBAC mapping) đã được thiết lập đúng chuẩn. Tuy nhiên, vẫn còn một số lỗ hổng liên quan đến Audit Logging và validation cho Lock/Unlock chưa được hiện thực đầy đủ.

## 2. Verdict
**Verdict:** **PARTIALLY_COMPLIANT**

## 3. Per-story verdict
- **AUTH-001 (Auth/session lifecycle):** **PARTIALLY_COMPLIANT** (Các endpoint đã có mặt, tuy nhiên tính năng Login/Refresh/Session đang là stub chờ Red Gate. Đang thiếu audit log cho hành vi login và logout).
- **AUTH-002 (RBAC guard):** **COMPLIANT** (Cấu hình bảo mật JWT và Security filter chain đã hoạt động đúng theo EDS).
- **AUTH-003 (Account lock/unlock):** **PARTIALLY_COMPLIANT** (Các endpoint đã có stub, nhưng logic trong `AccountManagementService` thiếu kiểm tra ràng buộc không được khóa chính mình và không được khóa/mở khóa Admin khác theo yêu cầu EDS §19).

## 4. Endpoint compliance table

| Endpoint | Method | Trạng thái | Ghi chú |
|---|---|---|---|
| `/api/v1/auth/register/otp/send` | POST | Hiện thực đầy đủ | Tuân thủ DTO, không có stub |
| `/api/v1/auth/register` | POST | Hiện thực đầy đủ | Tuân thủ DTO, gọi AuthService |
| `/api/v1/auth/login` | POST | Chờ Red Gate | Đang ném `UnsupportedOperationException` |
| `/api/v1/auth/google-login` | POST | Hiện thực đầy đủ | Xử lý token Google, cấp JWT hợp lệ |
| `/api/v1/auth/session` | GET | Chờ Red Gate | Đang ném `UnsupportedOperationException` |
| `/api/v1/auth/refresh` | POST | Chờ Red Gate | Đang ném `UnsupportedOperationException` |
| `/api/v1/auth/logout` | POST | Hiện thực đầy đủ | Đã xóa cookie và blacklist JWT |
| `/api/v1/me/profile` | GET / PATCH | Hiện thực đầy đủ | Nằm trong `ProfileController` |
| `/api/v1/admin/accounts/{id}/lock` | POST | Chờ Red Gate / Thiếu logic | Endpoint bị stub. Service thiếu check self-lock & target role |
| `/api/v1/admin/accounts/{id}/unlock`| POST | Chờ Red Gate / Thiếu logic | Endpoint bị stub. Service thiếu check target role |

## 5. DTO compliance table

| DTO | Trạng thái | Ghi chú |
|---|---|---|
| `RegisterRequest` | Tuân thủ | Đã có trường identifier, password, termsAccepted, otpCode |
| `LoginRequest` | Tuân thủ | Đã có identifier, password |
| `AuthTokensResponse` | Tuân thủ | Trả về accessToken, refreshToken, expiresIn |
| `AccountResponse` | Tuân thủ | Chứa accountId, status, roles... |
| `AccountStatusChangeRequest`| Tuân thủ | Dùng cho Lock/Unlock với thuộc tính reason |

## 6. Role/permission compliance table

| Role / Permission | Trạng thái | Ghi chú |
|---|---|---|
| Admin Endpoint Protection | Tuân thủ | `/api/v1/admin/accounts/**` yêu cầu `ACCOUNT_MANAGE` |
| Profile Protection | Tuân thủ | `/api/v1/me/profile` yêu cầu `PROFILE_READ` / `PROFILE_UPDATE` |
| RBAC Mapping | Tuân thủ | `RolePermissionService` resolve quyền từ cơ sở dữ liệu |

## 7. Security configuration findings
- `SecurityConfig` được cấu hình Stateless (`SessionCreationPolicy.STATELESS`).
- `JwtAuthenticationFilter` được thêm vào đúng vị trí trước `UsernamePasswordAuthenticationFilter`.
- `AccountStatusFilter` được thêm vào sau JWT để kiểm tra trạng thái tài khoản.
- Không có lỗi quá mở quyền (`permitAll` chỉ áp dụng cho `/api/v1/auth/**` và swagger).

## 8. JWT/session findings
- Access token expiry và Refresh token rotation đã có cấu trúc trong code.
- Blacklist JWT khi logout đã được thực hiện bằng `JwtBlacklistService`.
- Refresh session lưu dưới dạng Hash để bảo vệ dữ liệu.

## 9. Error code findings
- Lỗi chung: Các lỗi như `AUTH_ACCOUNT_INACTIVE`, `AUTH_EMAIL_EXISTS`, `AUTH_PHONE_EXISTS` được map chính xác.
- **Lỗ hổng:** Thiếu việc ném lỗi `AUTH_SELF_LOCK_FORBIDDEN` và `AUTH_TARGET_ROLE_PROTECTED` trong `AccountManagementService.java`.

## 10. Audit logging findings
- `ProfileService`: Ghi log chính xác sự kiện `PROFILE_UPDATED`.
- `AccountManagementService`: Ghi log `ACCOUNT_LOCKED` và `ACCOUNT_UNLOCKED`.
- **Lỗ hổng:** Thiếu ghi log cho sự kiện đăng nhập (thành công/thất bại) và đăng xuất trong `AuthService`. (Vi phạm EDS §21).

## 11. Data protection findings
- Mật khẩu được hash an toàn sử dụng `BCryptPasswordEncoder`.
- Refresh token được băm trước khi lưu.
- Không tìm thấy việc log raw password/token ra file log.

## 12. DB/entity/migration findings
- Hệ thống thực thể: `Account`, `AccountRole`, `AccountRoleAssignment`, `AccountAuditEvent` đáp ứng mô hình yêu cầu trong EDS.
- Trạng thái khóa tài khoản sử dụng enum `AccountStatus.LOCKED`.

## 13. Test Spec coverage readiness
- Code hiện tại đang có các stub `UnsupportedOperationException("Not implemented - Red Phase stub")` ở đúng các vị trí yêu cầu trong Test Spec. Hoàn toàn sẵn sàng cho quá trình Red Gate.
- Lỗ hổng logic trong Service có thể được bao phủ nếu Red Gate chạy các test case tương ứng (như `AUTH-TC-LOCK-003`).

## 14. Existing code that already satisfies the contract
- `SecurityConfig` và RBAC endpoint protection (`@EnableWebSecurity`).
- `Register` / `Google Login` / `Profile` API endpoints.
- DB Entities mapping.

## 15. Gaps that must be fixed later
1. Hiện thực logic check `actorAccountId != targetAccountId` trong `AccountManagementService.lockAccount`. (Lỗi thiếu ném mã `AUTH_SELF_LOCK_FORBIDDEN`).
2. Hiện thực logic cấm khóa/mở khóa Admin khác (Lỗi thiếu ném mã `AUTH_TARGET_ROLE_PROTECTED`).
3. Thêm gọi `auditEventService` cho sự kiện đăng nhập thành công/thất bại và đăng xuất vào `AuthService`.
4. Bỏ các stub Red Phase sau khi quá trình Red Gate hoàn tất.

## 16. Potential undocumented behavior
- `/api/v1/auth/google-login` không có mặt trong danh sách endpoint Red Gate Protocol của `AUTHENTICATION_RBAC_TEST_SPEC.md` nhưng lại được định nghĩa là một phần của MVP Contract (EDS §13) và đã được code.

## 17. Hallucinated or out-of-contract implementation, if any
Không tìm thấy endpoint hoặc hành vi nào hoàn toàn nằm ngoài tài liệu contract (như endpoint `GET /api/v1/me/permissions` chưa được triển khai - đúng với yêu cầu không tự thêm).

## 18. Risk level for each gap
- Thiếu `AUTH_SELF_LOCK_FORBIDDEN` check: **MEDIUM** (Admin có thể tự khóa chính mình).
- Thiếu `AUTH_TARGET_ROLE_PROTECTED` check: **HIGH** (Admin có thể khóa các Admin khác gây tê liệt hệ thống).
- Thiếu Audit Log cho Auth: **HIGH** (Thiếu dấu vết truy cập nhạy cảm).
- Stub endpoints: **LOW** (Mong đợi bởi quy trình Red Gate, không phải lỗi).

## 19. Recommended next action
- **Patch implementation later**
*(Cần thực hiện Red Gate cho các hàm bị stub trước, sau đó vá các lỗ hổng Audit Log và Security validation khi Dev Agent thực hiện bước Green Phase).*

## 20. Explicit statement
**This review does not authorize implementation changes.**
