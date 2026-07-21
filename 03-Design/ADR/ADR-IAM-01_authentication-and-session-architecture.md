# ADR-IAM-01 — Kiến trúc Authentication và Session đa nền tảng

**Status:** `Accepted`
**Date:** 2026-07-16
**Deciders:** Tech Lead, Backend Owner, Web Owner, Mobile Owner
**Context tags:** #authentication #jwt #refresh-token #redis #rbac #oauth #otp
**US References:** `US-AUTH-001`, `US-AUTH-002`, `US-AUTH-003`, `US-AUTH-004`
**BR References:** `BR-AUTH-001` → `BR-AUTH-012`

---

## Context — Bối cảnh

VentourKids có ba client chính: Web React, Mobile Flutter và các REST client. Hệ thống cần hỗ trợ đăng ký Parent bằng email hoặc số điện thoại có OTP, đăng nhập local, đăng nhập Google, xác minh phiên hiện tại, refresh token và logout. Quyền truy cập được quản lý động qua các bảng RBAC.

Tech stack hiện tại:

- Backend: Java 17, Spring Boot 3.5.15, Spring Security 6, Spring Data JPA, JJWT 0.12.6.
- Dữ liệu bền vững: PostgreSQL cho account, role và permission.
- Dữ liệu ngắn hạn: Redis 7 cho OTP, rate limit, refresh session và JWT blacklist.
- Web: React 19, Vite 8, Axios; token được backend đặt trong cookie `HttpOnly`, `Secure`, `SameSite=Strict`.
- Mobile: Flutter/Dart, Dio, Riverpod, `flutter_secure_storage`; token được gửi qua `Authorization: Bearer`.
- Federation: Google Sign-In ở client; backend xác minh Google access token qua Google UserInfo endpoint.

Các ràng buộc chính:

- API nghiệp vụ phải stateless ở Spring Security; không tạo `HttpSession`.
- Access token phải sống ngắn, có chữ ký và chứa `sub`, `jti`, `roles`, `permissions`, `iat`, `exp`.
- Refresh token phải có thể revoke/rotate và phát hiện replay; không dùng JWT refresh token tự chứa trạng thái.
- Public registration không được nhận role từ client và luôn gán role hệ thống `PARENT`.
- OTP, password, JWT, refresh token và provider credential không được ghi log.
- Web và Mobile cần cùng API contract nhưng có cơ chế lưu token phù hợp nền tảng.

## Options Considered — Các lựa chọn đã xem xét

| Option | Mô tả | Pros | Cons |
|--------|-------|------|------|
| A | Stateful server session trong PostgreSQL/Redis | Revoke đơn giản, token không lộ claim | Tăng coupling session store; không phù hợp Bearer client hiện tại |
| B | JWT access + JWT refresh hoàn toàn stateless | Dễ scale ngang; ít lookup | Khó revoke, khó rotation/replay detection an toàn |
| C | JWT access ngắn hạn + opaque refresh token có trạng thái trong Redis | Stateless cho request thường; revoke, rotation và replay detection rõ ràng | Redis trở thành dependency bắt buộc cho auth lifecycle |
| D | Giao toàn bộ authentication cho IdP bên ngoài | Giảm code credential nội bộ | Chi phí/migration lớn; không khớp local OTP/password và RBAC hiện tại |

## Decision — Quyết định

Chọn **Option C** và chuẩn hóa theo implementation hiện tại:

1. Spring Security dùng `SessionCreationPolicy.STATELESS`.
2. Local credential nằm trong PostgreSQL; password được hash bằng BCrypt.
3. OTP đăng ký được tạo bằng `SecureRandom`, chỉ lưu SHA-256 hash kèm identifier đã normalize trong Redis, có TTL/cooldown/max-attempt.
4. Access token là HMAC-signed JWT, mặc định 3.600 giây theo `JWT_ACCESS_TTL_SECONDS`.
5. Refresh token là 32-byte random opaque token. Redis chỉ lưu SHA-256 hash và metadata; token được rotate một lần ở mỗi refresh. Replay một token đã rotate/revoked làm revoke toàn bộ refresh session của account.
6. Logout blacklist `jti` access token trong Redis đến hết TTL và revoke refresh token tương ứng.
7. Roles/permissions được đọc từ PostgreSQL khi issue token và khi gọi `/auth/session`; filter chỉ tạo authorities từ claims đã xác minh.
8. Web ưu tiên cookie do backend đặt; không lưu raw token vào `localStorage`. Mobile lưu token bằng `flutter_secure_storage` và gửi Bearer header.
9. Google account chỉ được tạo/đăng nhập sau khi backend gọi Google UserInfo, nhận email hợp lệ và `email_verified` không phải `false`; email đã thuộc provider khác trả `AUTH_PROVIDER_MISMATCH`.

## Rationale — Lý do

Option C cân bằng hiệu năng và khả năng kiểm soát phiên. Request nghiệp vụ chỉ cần xác minh JWT cục bộ, trong khi các thao tác ít thường xuyên hơn như refresh/logout dùng Redis để bảo đảm rotation và revoke. Thiết kế này cũng hỗ trợ đồng thời cookie browser và Bearer mobile mà không tách API contract.

## Consequences — Hệ quả

**Positive:**

- API stateless và có thể scale ngang nếu các instance dùng chung PostgreSQL, Redis và JWT secret.
- Refresh token replay được phát hiện; logout có hiệu lực trước khi access token tự hết hạn.
- Role public registration không thể bị privilege escalation từ request payload.
- Web không cần đọc token bằng JavaScript; mobile dùng secure storage của nền tảng.
- Quyền thay đổi trong DB có hiệu lực khi issue token kế tiếp; `/auth/session` luôn trả quyền server-side hiện tại.

**Negative (trade-offs accepted):**

- Redis outage làm gián đoạn OTP, login rate limit, refresh, logout blacklist và kiểm tra blacklist.
- Quyền đã nhúng trong access token có thể cũ tối đa bằng access-token TTL.
- Cookie authentication với CSRF disabled chỉ an toàn khi duy trì `SameSite=Strict`, CORS allowlist chặt và không mở rộng cross-site flow mà không bổ sung CSRF protection.
- Response login/refresh hiện vẫn chứa token trong JSON để phục vụ Mobile, dù Web chỉ cần cookie.

**Risks:**

- Default JWT secret trong `application.yml` chỉ dùng local; production phải fail-fast nếu secret yếu/mặc định.
- `GoogleTokenProvider` hiện phụ thuộc network call đến UserInfo và chưa ràng buộc client audience/issuer như ID-token verification; phải harden trước production federation quy mô lớn.
- SQL/entity `refresh_sessions` là di sản; source of truth runtime hiện là Redis. Dùng song song hai store sẽ gây revoke không nhất quán.
- Refresh cookie và Redis refresh session phải dùng cùng `security.jwt.refresh-ttl-seconds`; constraint này được khóa bằng `AuthControllerTest` từ 2026-07-16.
- Rotation hiện gồm nhiều Redis operations, chưa dùng Lua/transaction/CAS; concurrency integration test phải xác minh và harden atomic single-use trước production.
- `X-Forwarded-For` chỉ đáng tin khi reverse proxy đã xóa/ghi đè header từ internet.

**Compliance Impact:**

- Email, phone, full name, IP address và user agent là PII/Internal metadata; cần data minimization, retention và access control phù hợp chính sách dự án.
- Password, OTP và token là secret; không được đưa vào audit payload hoặc application log.
- Tài liệu này không tự khẳng định tuân thủ một điều luật cụ thể; DPO phải xác nhận legal basis và retention trước production.

**Decisions unlocked (ADR tiếp theo có thể viết):**

- `ADR-IAM-02`: Production secret management và JWT key rotation.
- `ADR-IAM-03`: Google ID-token verification, issuer/audience allowlist và account linking.
- `ADR-IAM-04`: CSRF strategy nếu cookie auth cần `SameSite=None` hoặc cross-site deployment.

---

## §AI Prompt Constraint ⭐ CASE 2.0 — BẮT BUỘC

```text
Theo ADR-IAM-01:
1. PHẢI giữ Spring Security stateless; không tạo HttpSession để lưu authentication.
2. PHẢI tạo access JWT bằng JwtTokenProvider từ accountId và roles/permissions đọc qua repository; KHÔNG nhận role/permission từ payload public register hoặc client state.
3. PHẢI quản lý OTP, rate limit, refresh-token hash và access-token blacklist bằng Redis với TTL; KHÔNG lưu plaintext OTP/refresh token.
4. PHẢI rotate refresh token một lần cho mỗi refresh và revoke toàn bộ refresh sessions của account khi phát hiện reuse token đã revoked.
5. PHẢI lấy identity của protected request từ Authentication/JWT subject do JwtAuthenticationFilter thiết lập; controller không được tin accountId do client gửi.
6. Web PHẢI dùng HttpOnly cookie do server đặt và không ghi raw token vào localStorage; Mobile PHẢI dùng flutter_secure_storage và Authorization Bearer.
7. AuthController chỉ xử lý HTTP/cookie mapping; AuthService điều phối use case; OtpService, RefreshTokenService, JwtTokenProvider và repositories chịu trách nhiệm chuyên biệt.
8. KHÔNG log password, OTP, access token, refresh token, Google token, JWT secret hoặc provider credential ở bất kỳ layer nào.
```

---

*Template source: `00-Policy/PHASE-2_ADR.md` — CASE 2.0.*
