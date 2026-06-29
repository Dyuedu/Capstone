# Auth End-to-End Test Guide

## 1. Scope

Tai lieu nay dung de test end-to-end cho auth workflow cua VentourKids API:

- `REGISTER`: validate, hash password, save DB, verify email/OTP, active user.
- `LOGIN`: check user, check password/provider, get role/permission, create access token, create refresh token, save refresh token Redis, return token.
- `REQUEST API`: verify access token, check blacklist Redis, check role, check permission, check resource ownership, allow/deny.
- `REFRESH`: verify refresh token, check Redis, rotate token, return new access token.
- `LOGOUT`: blacklist access token, delete refresh token, clear cookie.

## 2. Test Environment

Required services:

- API: `http://localhost:8080/api`
- Web dev: `http://localhost:5173`
- Redis: `localhost:6379`
- PostgreSQL/Supabase configured by root `.env`: `D:\Ky9\su26-sep490_g70\.env`

Use one shared env file only:

```text
D:\Ky9\su26-sep490_g70\.env
```

Useful variables:

```bash
BASE_URL=http://localhost:8080/api
EMAIL=qa.auth.parent.001@example.test
PHONE=+84901234001
PASSWORD='StrongPass123!'
DEVICE_ID=qa-device-web-001
```

Redis key patterns:

```text
auth:refresh:token:{sha256(refreshToken)}
auth:refresh:account:{accountId}
auth:jwt:blacklist:{jti}
auth:otp:{identifier}
auth:otp:cooldown:{identifier}
auth:otp:attempt:{identifier}
rate:auth:*
```

## 3. Pre-Test Checklist

1. API starts without datasource or Redis errors.
2. Redis responds:

```bash
docker exec ventourkid-redis-local redis-cli ping
```

Expected:

```text
PONG
```

3. Root `.env` has valid values for:

```text
JWT_ACCESS_SECRET
JWT_REFRESH_SECRET
REDIS_HOST=localhost
REDIS_PORT=6379
AUTH_COOKIE_SECURE=false
VITE_GOOGLE_CLIENT_ID
GOOGLE_CLIENT_ID
```

4. Google OAuth client has these Authorized JavaScript origins for local web:

```text
http://localhost:5173
http://127.0.0.1:5173
```

## 4. REGISTER Test Cases

### REG-001 - Send Register OTP

Goal:

- Validate identifier.
- Check duplicate email/phone.
- Create OTP in Redis.
- Send email/SMS OTP.

Request:

```bash
curl -i -X POST "$BASE_URL/v1/auth/register/otp/send" \
  -H "Content-Type: application/json" \
  -d "{\"identifier\":\"$EMAIL\"}"
```

Expected:

- HTTP `200`.
- Response message: `OTP sent successfully`.
- Redis has OTP/cooldown/attempt or pending registration keys for the identifier.
- Duplicate identifier returns `409 AUTH_EMAIL_EXISTS` or `409 AUTH_PHONE_EXISTS`.
- Invalid identifier returns `400 VALIDATION_FAILED`.

Redis check:

```bash
docker exec ventourkid-redis-local redis-cli KEYS "auth:otp*"
docker exec ventourkid-redis-local redis-cli KEYS "auth:register*"
```

### REG-002 - Register With Valid OTP

Goal:

- Validate input.
- Verify OTP before account creation.
- Hash password.
- Save account.
- Save `auth_provider=LOCAL`.
- Save default role `PARENT`.
- Set `status=ACTIVE`.

Request:

```bash
OTP_CODE=123456

curl -i -X POST "$BASE_URL/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d "{
    \"identifier\":\"$EMAIL\",
    \"fullName\":\"QA Parent 001\",
    \"password\":\"$PASSWORD\",
    \"otpCode\":\"$OTP_CODE\",
    \"termsAccepted\":true
  }"
```

Expected:

- HTTP `201`.
- Account response includes `email`, `fullName`, `role=PARENT`, `status=ACTIVE`.
- Password is not returned.
- OTP Redis keys are cleared after successful register.

DB verification:

```sql
SELECT id, email, phone_number, full_name, password_hash, auth_provider, role, status, terms_accepted_at
FROM accounts
WHERE lower(email) = lower('qa.auth.parent.001@example.test');
```

Expected DB assertions:

- `password_hash` is not null.
- `password_hash` is not equal to plaintext password.
- `password_hash` starts with BCrypt marker such as `$2a$`, `$2b$`, or `$2y$`.
- `auth_provider = 'LOCAL'`.
- `role = 'PARENT'`.
- `status = 'ACTIVE'`.
- `terms_accepted_at` is not null.

### REG-003 - Register Negative Cases

| Case | Request change | Expected |
|---|---|---|
| Invalid email/phone | `identifier=abc` | `400 VALIDATION_FAILED` |
| Missing full name | `fullName=""` | `400 VALIDATION_FAILED` |
| Weak password | `password=123` | `400 VALIDATION_FAILED` |
| Missing terms | `termsAccepted=false` | `400 VALIDATION_FAILED` |
| Wrong OTP | invalid `otpCode` | `400 AUTH_OTP_INVALID` or equivalent |
| Expired OTP | wait past OTP TTL | `400 AUTH_OTP_EXPIRED` |
| Duplicate register | same identifier | `409 AUTH_EMAIL_EXISTS` or `409 AUTH_PHONE_EXISTS` |
| Client role injection | add `"role":"ADMIN"` | `400 AUTH_ROLE_NOT_ALLOWED` |

## 5. LOGIN Test Cases

### LOG-001 - Login With Local Account

Goal:

- Check user exists.
- Check account provider is `LOCAL`.
- Check password.
- Check `status=ACTIVE`.
- Load role and permissions.
- Create access token.
- Create refresh token.
- Save refresh token Redis.
- Return token and set cookies.

Request:

```bash
curl -i -X POST "$BASE_URL/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d "{
    \"identifier\":\"$EMAIL\",
    \"password\":\"$PASSWORD\",
    \"deviceId\":\"$DEVICE_ID\"
  }"
```

Expected:

- HTTP `200`.
- Response body contains:
  - `accessToken`
  - `refreshToken`
  - `tokenType=Bearer`
  - `expiresIn`
- Response headers include `Set-Cookie` for:
  - `accessToken`
  - `refreshToken`
- Access token claims include:
  - `sub = accountId`
  - `jti`
  - `roles`
  - `permissions`
  - `exp`
- Redis contains refresh token session.

Save tokens:

```bash
ACCESS_TOKEN=<copy_from_response>
REFRESH_TOKEN=<copy_from_response>
```

Redis verification:

```bash
docker exec ventourkid-redis-local redis-cli KEYS "auth:refresh:token:*"
docker exec ventourkid-redis-local redis-cli KEYS "auth:refresh:account:*"
```

### LOG-002 - Login Negative Cases

| Case | Request change | Expected |
|---|---|---|
| Unknown user | unused email/phone | `401 AUTH_BAD_CREDENTIALS` |
| Wrong password | invalid password | `401 AUTH_BAD_CREDENTIALS` |
| Google account uses password login | account `auth_provider=GOOGLE` | `401 AUTH_BAD_CREDENTIALS` |
| Inactive account | `status != ACTIVE` | `403 AUTH_ACCOUNT_INACTIVE` |
| Rate limit | repeat failed logins | `429 AUTH_RATE_LIMITED` or equivalent |

### LOG-003 - Google Login

Goal:

- Client obtains Google access token.
- Backend verifies Google token with Google userinfo endpoint.
- Email is present and verified.
- Existing LOCAL account with same email is rejected.
- New GOOGLE account is created as ACTIVE PARENT.
- Tokens are issued and refresh token is saved in Redis.

Request shape:

```bash
curl -i -X POST "$BASE_URL/v1/auth/google-login" \
  -H "Content-Type: application/json" \
  -d "{
    \"googleToken\":\"<google_access_token>\",
    \"deviceId\":\"$DEVICE_ID\"
  }"
```

Expected:

- HTTP `200` for valid Google token.
- `auth_provider=GOOGLE`.
- `password_hash IS NULL`.
- Existing LOCAL email returns `409 AUTH_PROVIDER_MISMATCH`.
- Unverified provider email returns `401 AUTH_PROVIDER_EMAIL_UNVERIFIED`.

## 6. REQUEST API Test Cases

### API-001 - Access Token Verification

Goal:

- API extracts token from `Authorization: Bearer` or `accessToken` cookie.
- API validates signature and expiry.
- API rejects malformed/expired token.

Request:

```bash
curl -i -X GET "$BASE_URL/v1/auth/session" \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

Expected:

- HTTP `200`.
- Response includes account id, role, permissions.

Negative:

```bash
curl -i -X GET "$BASE_URL/v1/auth/session" \
  -H "Authorization: Bearer invalid.token.value"
```

Expected:

- HTTP `401`.

### API-002 - Blacklist Check

Goal:

- A blacklisted access token is rejected.

Steps:

1. Login and save `ACCESS_TOKEN`.
2. Logout with the same `ACCESS_TOKEN`.
3. Retry a protected API using the old `ACCESS_TOKEN`.

Expected:

- Redis has key `auth:jwt:blacklist:{jti}`.
- Protected API returns `401`.

### API-003 - Role And Permission Check

Goal:

- Security config enforces permission authorities.

Endpoints to test:

| Endpoint | Required authority | Expected without permission |
|---|---|---|
| `GET /api/v1/me/profile` | `PROFILE_READ` | `403` |
| `PATCH /api/v1/me/profile` | `PROFILE_UPDATE` | `403` |
| `/api/v1/admin/accounts/**` | `ACCOUNT_MANAGE` | `403` |
| `POST /api/v1/privacy/anonymization-requests` | `DATA_ANONYMIZATION_REQUEST` | `403` |
| `POST /api/v1/privacy/anonymization-requests/*/approve` | `DATA_ANONYMIZATION_APPROVE` | `403` |

Positive example:

```bash
curl -i -X GET "$BASE_URL/v1/me/profile" \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

Expected:

- `200` only if token contains `PROFILE_READ`.
- `403` if authenticated but missing permission.
- `401` if unauthenticated.

### API-004 - Resource Ownership

Goal:

- Users can access only resources they own, unless they have an admin/operator permission explicitly allowing broader access.

Current auth-level ownership baseline:

- `/api/v1/me/profile` must always resolve the profile from token subject, not from client-supplied `accountId`.
- A user must not be able to read or update another user's `/me/profile`.

Generic ownership test pattern for feature APIs:

1. Create account A and account B.
2. Create resource owned by account A.
3. Request resource as account A.
4. Request same resource as account B.
5. Request same resource as admin/operator with required permission.

Expected:

| Actor | Expected |
|---|---|
| Owner account A | `200` or allowed mutation |
| Non-owner account B | `403` or `404` to avoid leaking existence |
| Admin/operator with permission | Allowed only if business rule permits |
| Unauthenticated | `401` |

Minimum assertions:

- Ownership decision uses server-side token subject, not request body.
- Client cannot override owner with `accountId`, `parentId`, `schoolId`, or similar fields.
- Audit/logging does not expose plaintext token or sensitive PII.

## 7. REFRESH Test Cases

### REF-001 - Refresh Valid Token

Goal:

- Verify refresh token.
- Check Redis active session.
- Rotate refresh token.
- Return new access token and new refresh token.
- Blacklist old access token if supplied.

Request:

```bash
curl -i -X POST "$BASE_URL/v1/auth/refresh" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -d "{\"refreshToken\":\"$REFRESH_TOKEN\"}"
```

Expected:

- HTTP `200`.
- Response contains new `accessToken` and new `refreshToken`.
- New refresh token is different from old refresh token.
- Old refresh token Redis hash status becomes `REVOKED` until expiry.
- New refresh token Redis hash status is `ACTIVE`.
- Old access token JTI is blacklisted if old access token was supplied.

### REF-002 - Reuse Old Refresh Token

Goal:

- Detect refresh token replay.
- Revoke all sessions for account on reuse.

Steps:

1. Call refresh successfully with `REFRESH_TOKEN`.
2. Call refresh again with the same old `REFRESH_TOKEN`.

Expected:

- Second request returns `401 AUTH_REFRESH_REUSE_DETECTED`.
- Redis account refresh index is cleared or all sessions for account are revoked/deleted.

### REF-003 - Refresh Negative Cases

| Case | Request change | Expected |
|---|---|---|
| Missing refresh token | empty body and no cookie | `400 AUTH_REFRESH_MISSING` |
| Random refresh token | invalid token | `401 AUTH_REFRESH_INVALID` |
| Expired refresh token | wait past TTL or delete Redis key | `401 AUTH_REFRESH_INVALID` |
| Inactive account | set account inactive | `403 AUTH_ACCOUNT_INACTIVE` and sessions revoked |

## 8. LOGOUT Test Cases

### OUT-001 - Logout With Tokens

Goal:

- Blacklist access token.
- Delete refresh token.
- Clear cookies.

Request:

```bash
curl -i -X POST "$BASE_URL/v1/auth/logout" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -d "{\"refreshToken\":\"$REFRESH_TOKEN\"}"
```

Expected:

- HTTP `200`.
- Response message: `Logged out successfully`.
- Redis has `auth:jwt:blacklist:{jti}` for access token.
- Redis no longer has the refresh token session key.
- Response headers clear cookies:
  - `accessToken=; Max-Age=0`
  - `refreshToken=; Max-Age=0`

Post-logout checks:

```bash
curl -i -X GET "$BASE_URL/v1/auth/session" \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

Expected:

- HTTP `401`.

Refresh after logout:

```bash
curl -i -X POST "$BASE_URL/v1/auth/refresh" \
  -H "Content-Type: application/json" \
  -d "{\"refreshToken\":\"$REFRESH_TOKEN\"}"
```

Expected:

- HTTP `401 AUTH_REFRESH_INVALID`.

## 9. Cookie-Based Browser Session Tests

Login from browser should set cookies:

- `accessToken`
- `refreshToken`

Expected cookie attributes in local dev:

- `HttpOnly`
- `SameSite=Strict`
- `Path=/`
- `Secure=false` when `AUTH_COOKIE_SECURE=false`

Browser checks:

1. Login from web.
2. Open DevTools > Application > Cookies.
3. Verify cookies exist.
4. Reload page.
5. Web calls `/api/v1/auth/session`.
6. Expected authenticated session is restored.

## 10. Manual Test Matrix

| Flow | Positive | Negative | DB check | Redis check | Cookie check |
|---|---:|---:|---:|---:|---:|
| Register OTP | Yes | Yes | No | Yes | No |
| Register | Yes | Yes | Yes | Yes | No |
| Local login | Yes | Yes | Optional | Yes | Yes |
| Google login | Yes | Yes | Yes | Yes | Yes |
| Request API | Yes | Yes | Optional | Blacklist case | Optional |
| Refresh | Yes | Yes | Optional | Yes | Yes |
| Logout | Yes | Yes | No | Yes | Yes |

## 11. Pass Criteria

The auth workflow passes when:

1. Register creates only validated, OTP-verified, ACTIVE users.
2. Passwords are stored only as BCrypt hashes.
3. Local login rejects non-LOCAL providers and bad credentials.
4. Google login rejects provider mismatch and unverified email.
5. Access tokens contain role and permissions from DB.
6. Refresh tokens are opaque and stored only as SHA-256 keyed Redis sessions.
7. Refresh token rotation invalidates old refresh tokens.
8. Refresh token reuse is detected and account sessions are revoked.
9. Logout blacklists access token JTI and deletes refresh session.
10. Protected APIs enforce authentication, blacklist, permission, and ownership rules.
11. No plaintext password, OTP, access token, refresh token, or sensitive PII is logged.

## 12. Common Failures

| Symptom | Likely cause | Fix |
|---|---|---|
| `/auth/google-login` returns `500` | API cannot connect Redis | Start Redis on `localhost:6379` |
| Google `origin_mismatch` | Missing JS origin | Add `http://localhost:5173` to Google OAuth client |
| Google `invalid_client` | Wrong/missing client ID | Set `GOOGLE_CLIENT_ID` and `VITE_GOOGLE_CLIENT_ID` in root `.env` |
| `/auth/session` returns `401` before login | No access token yet | Expected |
| Login succeeds but protected API returns `403` | Missing permission in token | Check role-permission seed and account role assignment |
| Refresh returns `AUTH_REFRESH_INVALID` | Redis key missing/expired/deleted | Check Redis TTL and token rotation |
| Cookie not set in browser | Secure cookie on HTTP local | Set `AUTH_COOKIE_SECURE=false` for local dev |
