# Security Testing Checklist

## Authentication and JWT

- [ ] `/api/v1/auth/session` returns 401/403 without a token.
- [ ] Malformed JWTs are rejected without stack traces.
- [ ] Expired JWTs are rejected.
- [ ] Logout blacklists the access token and rotates/invalidates refresh token state.
- [ ] Login accepts `identifier`, `password`, and optional `deviceId` only.

## Rate Limiting

- [ ] Repeated failed login attempts eventually return HTTP 429.
- [ ] OTP send endpoints are rate limited by IP and identifier.
- [ ] Refresh token endpoint is rate limited.

## Headers and Transport

- [ ] Nginx sends security headers: `X-Content-Type-Options`, `X-Frame-Options`, and a sane `Referrer-Policy`.
- [ ] CORS allows only approved origins.
- [ ] Cookies are `HttpOnly`, `SameSite=Strict`, and `Secure` outside local development.

## Access Control

- [ ] `/api/v1/admin/**` endpoints require the expected authorities.
- [ ] `/api/v1/tracking/**` protected endpoints reject anonymous requests.
- [ ] Public endpoints under `/api/v1/public/**` do not leak private fields.

## Automated Commands

```bash
BASE_URL=http://localhost:18080 ./06-Testing/non-functional/security/jwt-security-test.sh
BASE_URL=http://localhost:18080 ATTEMPTS=25 ./06-Testing/non-functional/security/rate-limit-test.sh
TARGET=http://host.docker.internal:18080 ./06-Testing/non-functional/security/zap-scan.sh
```
