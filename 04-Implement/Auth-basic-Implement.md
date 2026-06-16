# Auth Basic Implement - Register, Login, Refresh

| Field            | Value                                                      |
| ---------------- | ---------------------------------------------------------- |
| Document ID      | `KTBMS-AUTH-BASIC-IMP-001`                               |
| Version          | `1.0`                                                    |
| Date             | `2026-06-16`                                             |
| Status           | `Reviewed`                                                  |
| Scope            | `ventourkid-api` auth basic                              |
| Runtime          | `Java 17`, `Spring Boot 3.5.15`, `Spring Security 6` |
| Storage          | `PostgreSQL 16`, `Redis 7`                             |
| External Service | `Twilio SMS`                                             |

## 1. Scope

Tai lieu nay mo ta implementation co ban cho auth trong `ventourkid-api`, chi bao gom:

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- Swagger/OpenAPI config cho nhom API auth tren.
- OTP SMS qua Twilio.
- JWT access token, opaque refresh token.
- Redis cho OTP TTL, rate-limit, JWT blacklist va TTL.
- Docker compose tong de chay PostgreSQL 16 va Redis.

Ngoai pham vi:

- Forgot/reset password.
- Logout.
- OAuth Google/Facebook.
- Profile.
- Lock/unlock account.
- Full role/permission management, except default `PARENT` assignment for public registration.

## 2. Package Structure

Implementation nam trong cau truc da thiet ke cua `ventourkid-api`:

```text
src/main/java/com/ventourkids/
├── features/identity/
│   ├── controller/
│   ├── service/
│   ├── repository/
│   ├── entity/
│   ├── dto/
│   ├── mapper/
│   └── event/
├── security/
│   ├── jwt/
│   ├── currentuser/
│   ├── permission/
│   └── annotation/
├── common/
│   ├── api/
│   ├── exception/
│   ├── validation/
│   └── util/
├── config/
│   ├── security/
│   ├── openapi/
│   └── web/
└── integration/
    └── sms/
```

Quy uoc module:

- `features.identity.controller.AuthController`: REST endpoints.
- `features.identity.service.AuthService`: register, login, refresh orchestration.
- `features.identity.service.OtpService`: tao OTP, hash OTP, verify OTP, quan ly TTL trong Redis.
- `features.identity.service.RefreshTokenService`: tao, hash, luu, rotate refresh token.
- `features.identity.entity.Account`: user/account dang nhap bang phone.
- `features.identity.entity.RefreshSession`: refresh token session luu hash de audit va revoke.
- `security.jwt.JwtTokenProvider`: generate/validate access JWT.
- `security.jwt.JwtBlacklistService`: blacklist JWT ID trong Redis den het TTL.
- `security.jwt.JwtAuthenticationFilter`: verify bearer token va check blacklist.
- `common.validation.PhoneNumberValidator`: validate phone number E.164.
- `integration.sms.SmsClient`: interface gui SMS.
- `integration.sms.TwilioSmsClient`: Twilio implementation.
- `config.openapi.OpenApiConfig`: Swagger/OpenAPI config.

## 3. Dependencies

Them cac dependency sau vao `ventourkid-api/pom.xml` khi implement code:

```xml
<dependency>
  <groupId>org.springframework.boot</groupId>
  <artifactId>spring-boot-starter-data-redis</artifactId>
</dependency>
<dependency>
  <groupId>org.postgresql</groupId>
  <artifactId>postgresql</artifactId>
  <scope>runtime</scope>
</dependency>
<dependency>
  <groupId>io.jsonwebtoken</groupId>
  <artifactId>jjwt-api</artifactId>
  <version>0.12.6</version>
</dependency>
<dependency>
  <groupId>io.jsonwebtoken</groupId>
  <artifactId>jjwt-impl</artifactId>
  <version>0.12.6</version>
  <scope>runtime</scope>
</dependency>
<dependency>
  <groupId>io.jsonwebtoken</groupId>
  <artifactId>jjwt-jackson</artifactId>
  <version>0.12.6</version>
  <scope>runtime</scope>
</dependency>
<dependency>
  <groupId>com.twilio.sdk</groupId>
  <artifactId>twilio</artifactId>
  <version>10.7.1</version>
</dependency>
<dependency>
  <groupId>org.springdoc</groupId>
  <artifactId>springdoc-openapi-starter-webmvc-ui</artifactId>
  <version>2.8.5</version>
</dependency>
```

Neu `mysql-connector-j` dang ton tai tu scaffold cu, thay bang PostgreSQL driver vi database chinh cua SDD la PostgreSQL.

## 4. Environment Variables

Tat ca bien moi truong dat trong file `.env` o thu muc goc repo. File `.env` khong commit vi `.gitignore` da ignore.

```env
# PostgreSQL
POSTGRES_DB=ventourkid
POSTGRES_USER=ventourkid
POSTGRES_PASSWORD=change_me
POSTGRES_PORT=5432

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=change_me

# JWT
JWT_ACCESS_SECRET=change_me_at_least_32_chars
JWT_REFRESH_SECRET=change_me_at_least_32_chars
JWT_ACCESS_TTL_SECONDS=900
JWT_REFRESH_TTL_SECONDS=2592000

# OTP
OTP_TTL_SECONDS=300
OTP_MAX_ATTEMPTS=5
OTP_LENGTH=6

# Rate limit
AUTH_RATE_LIMIT_REGISTER=5
AUTH_RATE_LIMIT_LOGIN=10
AUTH_RATE_LIMIT_REFRESH=30
AUTH_RATE_LIMIT_WINDOW_SECONDS=60

# Twilio
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=change_me
TWILIO_PHONE_NUMBER=+10000000000

# Swagger
SWAGGER_ENABLED=true
```

`application.yml` nen doc cac bien tren:

```yaml
spring:
  datasource:
    url: jdbc:postgresql://localhost:${POSTGRES_PORT:5432}/${POSTGRES_DB:ventourkid}
    username: ${POSTGRES_USER:ventourkid}
    password: ${POSTGRES_PASSWORD}
  data:
    redis:
      host: ${REDIS_HOST:localhost}
      port: ${REDIS_PORT:6379}
      password: ${REDIS_PASSWORD:}

security:
  jwt:
    access-secret: ${JWT_ACCESS_SECRET}
    refresh-secret: ${JWT_REFRESH_SECRET}
    access-ttl-seconds: ${JWT_ACCESS_TTL_SECONDS:900}
    refresh-ttl-seconds: ${JWT_REFRESH_TTL_SECONDS:2592000}

auth:
  otp:
    ttl-seconds: ${OTP_TTL_SECONDS:300}
    max-attempts: ${OTP_MAX_ATTEMPTS:5}
    length: ${OTP_LENGTH:6}
  rate-limit:
    window-seconds: ${AUTH_RATE_LIMIT_WINDOW_SECONDS:60}
    register: ${AUTH_RATE_LIMIT_REGISTER:5}
    login: ${AUTH_RATE_LIMIT_LOGIN:10}
    refresh: ${AUTH_RATE_LIMIT_REFRESH:30}

twilio:
  account-sid: ${TWILIO_ACCOUNT_SID}
  auth-token: ${TWILIO_AUTH_TOKEN}
  phone-number: ${TWILIO_PHONE_NUMBER}

springdoc:
  swagger-ui:
    enabled: ${SWAGGER_ENABLED:true}
    path: /swagger-ui.html
  api-docs:
    enabled: ${SWAGGER_ENABLED:true}
    path: /v3/api-docs
```

## 5. Docker Compose

Tao file `docker-compose.yml` o thu muc goc repo voi 2 service:

- `postgres`: image `postgres:16`, port `${POSTGRES_PORT:-5432}:5432`, volume `ventourkid_postgres_data`.
- `redis`: image `redis:7-alpine`, port `${REDIS_PORT:-6379}:6379`, volume `ventourkid_redis_data`, bat `requirepass` neu `REDIS_PASSWORD` co gia tri.

Chay local:

```bash
docker compose up -d postgres redis
docker compose ps
docker compose logs -f postgres redis
```

Kiem tra syntax:

```bash
docker compose config
```

## 6. API Contract

### 6.1 Register

`POST /api/v1/auth/register`

Request:

```json
{
  "phoneNumber": "+84901234567",
  "password": "P@ssw0rd123",
  "fullName": "Nguyen Van A",
  "otpCode": "123456"
}
```

Client khong duoc gui `role` trong public register request. Neu request co field `role`, backend phai ignore hoac reject bang `AUTH_ROLE_NOT_ALLOWED`; khuyen nghi reject de tranh hieu nham security contract.

Response `201 Created`:

```json
{
  "success": true,
  "message": "Account registered successfully",
  "data": {
    "accountId": "uuid",
    "phoneNumber": "+84901234567",
    "role": "PARENT",
    "status": "ACTIVE"
  }
}
```

Validation:

- `phoneNumber` bat buoc, dung E.164, unique.
- `password` bat buoc, toi thieu 8 ky tu, co chu hoa, chu thuong, so va ky tu dac biet.
- `otpCode` bat buoc va phai khop OTP hash trong Redis.
- `role` khong duoc nhan tu client trong public register.
- OTP het han tra `AUTH_OTP_EXPIRED`.
- OTP sai qua `OTP_MAX_ATTEMPTS` tra `AUTH_OTP_LOCKED`.

Register role rules:

- Public register mac dinh gan role `PARENT`.
- Client khong duoc tu chon role `ADMIN`, `SALES_STAFF`, `TOUR_MANAGER`, `TOUR_OPERATOR_STAFF`, `TEACHER` hoac `TOUR_GUIDE`.
- Cac role noi bo chi duoc tao hoac gan qua Admin/Invite/Role-Permission Management flow rieng, nam ngoai scope auth basic.
- JWT `roles` claim sau login lay tu database/server-side role assignment, khong lay tu payload register.

Register OTP note:

- De giu dung scope 3 endpoint, tai lieu nay coi `register` la buoc verify OTP va tao account.
- OTP SMS duoc gui boi service rieng trong internal flow truoc khi submit register, hoac co the mo rong sau thanh `POST /api/v1/auth/register/otp` neu product chap nhan them endpoint.
- Neu implement chi dung 3 endpoint, FE/mobile phai co buoc nhan OTP tu man hinh dang ky do backend trigger theo command dang ky nhap phone lan dau; backend luu pending registration trong Redis den khi user submit lai kem `otpCode`.

### 6.2 Login

`POST /api/v1/auth/login`

Request:

```json
{
  "phoneNumber": "+84901234567",
  "password": "P@ssw0rd123",
  "deviceId": "web-chrome-01"
}
```

Response `200 OK`:

```json
{
  "success": true,
  "message": "Login successfully",
  "data": {
    "accessToken": "<jwt>",
    "refreshToken": "<opaque-refresh-token>",
    "tokenType": "Bearer",
    "expiresIn": 900
  }
}
```

Rules:

- Check rate limit theo key `rate:auth:login:{ip}:{phoneNumber}`.
- Sai credential tra cung message chung `Incorrect phone number or password`.
- Account khong `ACTIVE` bi reject.
- Refresh token chi tra plaintext mot lan cho client; database chi luu hash.
- Login thanh cong tao `RefreshSession` moi voi `deviceId`, `ipAddress`, `userAgent`, `expiresAt`.

### 6.3 Refresh

`POST /api/v1/auth/refresh`

Request:

```json
{
  "refreshToken": "<opaque-refresh-token>"
}
```

Response `200 OK`:

```json
{
  "success": true,
  "message": "Token refreshed successfully",
  "data": {
    "accessToken": "<new-jwt>",
    "refreshToken": "<new-opaque-refresh-token>",
    "tokenType": "Bearer",
    "expiresIn": 900
  }
}
```

Rules:

- Hash refresh token request roi tim session con hieu luc.
- Rotate refresh token: tao token moi, luu hash moi, revoke hash cu.
- Neu token cu bi reuse sau rotate, revoke toan bo session cua account va tra `AUTH_REFRESH_REUSE_DETECTED`.
- Neu request co access token cu trong header, blacklist JWT ID cu trong Redis den het TTL con lai.

## 7. Redis Key Design

| Purpose             | Key                                       | Value                | TTL                                |
| ------------------- | ----------------------------------------- | -------------------- | ---------------------------------- |
| OTP hash            | `auth:otp:{phoneNumber}`                | hash + metadata JSON | `OTP_TTL_SECONDS`                |
| OTP attempts        | `auth:otp:attempt:{phoneNumber}`        | integer              | `OTP_TTL_SECONDS`                |
| Pending register    | `auth:register:pending:{phoneNumber}`   | pending payload JSON | `OTP_TTL_SECONDS`                |
| Register rate limit | `rate:auth:register:{ip}:{phoneNumber}` | counter              | `AUTH_RATE_LIMIT_WINDOW_SECONDS` |
| Login rate limit    | `rate:auth:login:{ip}:{phoneNumber}`    | counter              | `AUTH_RATE_LIMIT_WINDOW_SECONDS` |
| Refresh rate limit  | `rate:auth:refresh:{sessionId}`         | counter              | `AUTH_RATE_LIMIT_WINDOW_SECONDS` |
| JWT blacklist       | `auth:jwt:blacklist:{jti}`              | `revoked`          | remaining access-token TTL         |

OTP va JWT blacklist khong duoc luu vinh vien. Moi key phai set TTL ngay khi ghi.

## 8. Database Model

Bang toi thieu cho auth basic:

```text
accounts
- id uuid pk
- phone_number varchar unique not null
- password_hash varchar not null
- full_name varchar
- role varchar not null default 'PARENT'
- status varchar not null default 'ACTIVE'
- created_at timestamptz not null
- updated_at timestamptz not null

refresh_sessions
- id uuid pk
- account_id uuid fk accounts(id)
- refresh_token_hash varchar unique not null
- device_id varchar
- ip_address varchar
- user_agent varchar
- revoked_at timestamptz
- expires_at timestamptz not null
- created_at timestamptz not null
- rotated_from_session_id uuid null
```

Khong luu plaintext OTP, password, refresh token.

Role storage note:

- Voi auth basic, `accounts.role` co the luu single default role `PARENT` de MVP don gian.
- Khi trien khai full RBAC, chuyen sang `account_roles` / `role_permissions`; public register van chi tao account voi role mac dinh `PARENT`.

## 9. Swagger/OpenAPI

Them dependency `springdoc-openapi-starter-webmvc-ui` va cau hinh:

- Swagger UI: `/swagger-ui.html`
- OpenAPI JSON: `/v3/api-docs`
- Group: `Auth`
- Tag: `Authentication`
- Bearer security scheme: `bearerAuth`
- Public endpoints trong Swagger:
  - `POST /api/v1/auth/register`
  - `POST /api/v1/auth/login`
  - `POST /api/v1/auth/refresh`

`OpenApiConfig` can khai bao:

```java
@Configuration
public class OpenApiConfig {
    @Bean
    public OpenAPI ventourKidsOpenAPI() {
        return new OpenAPI()
            .info(new Info()
                .title("VentourKids API")
                .version("v1")
                .description("VentourKids backend API"))
            .components(new Components()
                .addSecuritySchemes("bearerAuth",
                    new SecurityScheme()
                        .type(SecurityScheme.Type.HTTP)
                        .scheme("bearer")
                        .bearerFormat("JWT")));
    }
}
```

`AuthController` can duoc annotate:

```java
@Tag(name = "Authentication", description = "Register, login and refresh token APIs")
@RestController
@RequestMapping("/api/v1/auth")
public class AuthController {
}
```

Spring Security can permit swagger paths:

```text
/swagger-ui.html
/swagger-ui/**
/v3/api-docs
/v3/api-docs/**
```

## 10. Security Rules

- Password hash bang BCrypt.
- OTP hash bang HMAC/SHA-256 voi server-side secret hoac BCrypt.
- JWT access token co `sub`, `jti`, `phoneNumber`, `roles`, `iat`, `exp`.
- Access token TTL ngan: default 900 seconds.
- Refresh token la opaque random 256-bit, khong phai JWT.
- Refresh token TTL dai: default 30 ngay.
- Redis blacklist chi dung cho access token bi revoke/rotate/logout sau nay.
- Rate limit phai ap dung truoc khi xu ly password/OTP de giam brute force.
- Logs khong in OTP, password, refresh token, JWT full value.

## 11. Error Codes

| Code                            | HTTP | Meaning                            |
| ------------------------------- | ---- | ---------------------------------- |
| `AUTH_PHONE_INVALID`          | 400  | Phone number is not valid E.164    |
| `AUTH_PHONE_EXISTS`           | 409  | Phone number already registered    |
| `AUTH_ROLE_NOT_ALLOWED`       | 400  | Public register cannot assign role |
| `AUTH_OTP_REQUIRED`           | 400  | OTP is required                    |
| `AUTH_OTP_INVALID`            | 400  | OTP is incorrect                   |
| `AUTH_OTP_EXPIRED`            | 400  | OTP expired                        |
| `AUTH_OTP_LOCKED`             | 429  | Too many OTP attempts              |
| `AUTH_BAD_CREDENTIALS`        | 401  | Incorrect phone number or password |
| `AUTH_ACCOUNT_INACTIVE`       | 403  | Account is not active              |
| `AUTH_REFRESH_INVALID`        | 401  | Refresh token invalid or expired   |
| `AUTH_REFRESH_REUSE_DETECTED` | 401  | Refresh token reuse detected       |
| `AUTH_RATE_LIMITED`           | 429  | Too many requests                  |

## 12. Test Scenarios

Unit tests:

- Phone validator accepts valid E.164 and rejects invalid local formats.
- OTP service stores hash with TTL and never stores plaintext OTP.
- OTP verify succeeds once and fails for wrong/expired OTP.
- Rate limiter increments counter and returns blocked after configured threshold.
- JWT provider generates token with `jti` and validates expiry.
- Refresh service rotates token and rejects reused token.

Integration tests:

- `POST /auth/register` creates account after valid OTP.
- `POST /auth/register` rejects any client-supplied role and assigns default `PARENT`.
- Duplicate `phoneNumber` returns `AUTH_PHONE_EXISTS`.
- Login success returns access token and refresh token.
- Login bad password returns `AUTH_BAD_CREDENTIALS`.
- Login rate limit returns `AUTH_RATE_LIMITED`.
- Refresh success rotates token.
- Reusing an old refresh token returns `AUTH_REFRESH_REUSE_DETECTED`.
- Blacklisted JWT ID is rejected by auth filter.
- Swagger docs expose the Auth tag and 3 auth endpoints.

Docker checks:

```bash
docker compose config
docker compose up -d postgres redis
docker compose ps
```

## 13. Implementation Order

1. Add PostgreSQL, Redis, JWT, Twilio and springdoc dependencies.
2. Update `application.yml` to read `.env` variables.
3. Add Docker compose and confirm `postgres` + `redis` healthchecks.
4. Create Flyway migration for `accounts` and `refresh_sessions`.
5. Implement `SmsClient` and `TwilioSmsClient`.
6. Implement `OtpService` with Redis TTL and attempt tracking.
7. Implement `RateLimitService` using Redis counters and TTL.
8. Implement `JwtTokenProvider`, `JwtBlacklistService`, and security filter.
9. Implement `RefreshTokenService` with PostgreSQL hash storage and rotation.
10. Implement `AuthService` and `AuthController`.
11. Add Swagger/OpenAPI annotations and config.
12. Add unit and integration tests.
