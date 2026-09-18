# Business Rules Map — reverse-engineered from code

> **Nguồn:** `05-Development/ventourkid-api` (Java), `ventourkid-web`, `ventourkid-mobile`  
> **Đồng bộ với:** `02-Requirement/uc-catalog-from-code.md` (UC catalog)  
> **Cập nhật:** 2026-08-28  
> **Nguyên tắc:** Mỗi rule ghi **điều kiện → hành động → mã lỗi (nếu có) → file nguồn**. Không suy diễn ngoài code.

## Cách đọc

| Cột / ký hiệu | Ý nghĩa |
|---------------|---------|
| **Rule ID** | Mã tham chiếu ổn định trong tài liệu |
| **Source** | Class/method trong `ventourkid-api` |
| **HTTP** | Mã trả về từ `AppException` (mặc định) |
| **Enum** | Giá trị chính xác trong code |

**Config mặc định** lấy từ `src/main/resources/application.yml` trừ khi ghi env override.

---

## 1. State machine — Booking

**Sole mutator:** `BookingStateMachineImpl.transition()` — mọi thay đổi `bookings.status` phải qua đây.

**Enums:** `BookingStatus`: `DRAFT`, `PENDING`, `IN_CONSULTATION`, `PROPOSAL_SENT`, `ACCEPTED`, `CONFIRMED`, `ONGOING`, `CANCELLED`, `COMPLETED`  
`BookingTransitionEvent`: `SUBMIT`, `CLAIM`, `PROPOSAL_CREATED`, `PROPOSAL_ACCEPTED`, `PROPOSAL_REJECTED`, `PROPOSAL_EXPIRED`, `TOUR_CONFIRMED`, `TOUR_STARTED`, `TOUR_COMPLETED`, `CANCEL`, `TOUR_CANCELLED`

| Rule ID | From | Event | To | Allowed roles | Source |
|---------|------|-------|-----|---------------|--------|
| BKG-SM-01 | DRAFT | SUBMIT | PENDING | SCHOOL_REPRESENTATIVE, SALES_STAFF | `BookingStateMachineImpl` |
| BKG-SM-02 | PENDING | CLAIM | IN_CONSULTATION | SALES_STAFF, TOUR_MANAGER, ADMIN, SYSTEM | same |
| BKG-SM-03 | IN_CONSULTATION | PROPOSAL_CREATED | PROPOSAL_SENT | SALES_STAFF | same |
| BKG-SM-04 | PROPOSAL_SENT | PROPOSAL_ACCEPTED | ACCEPTED | SCHOOL_REPRESENTATIVE, SALES_STAFF | same |
| BKG-SM-05 | PROPOSAL_SENT | PROPOSAL_REJECTED | IN_CONSULTATION | SALES_STAFF, SCHOOL_REPRESENTATIVE | same |
| BKG-SM-06 | PROPOSAL_SENT | PROPOSAL_EXPIRED | IN_CONSULTATION | SYSTEM | same |
| BKG-SM-07 | ACCEPTED | TOUR_CONFIRMED | CONFIRMED | SALES_STAFF | same |
| BKG-SM-08 | CONFIRMED | TOUR_STARTED | ONGOING | SYSTEM | same |
| BKG-SM-09 | ONGOING | TOUR_COMPLETED | COMPLETED | SYSTEM | same |
| BKG-SM-10 | DRAFT | CANCEL | CANCELLED | SCHOOL_REPRESENTATIVE, SALES_STAFF, TOUR_MANAGER | same |
| BKG-SM-11 | PENDING | CANCEL | CANCELLED | same as BKG-SM-10 | same |
| BKG-SM-12 | IN_CONSULTATION | CANCEL | CANCELLED | same as BKG-SM-10 | same |
| BKG-SM-13 | ACCEPTED | TOUR_CANCELLED | CANCELLED | TOUR_MANAGER, ADMIN | same |
| BKG-SM-14 | CONFIRMED | TOUR_CANCELLED | CANCELLED | TOUR_MANAGER, ADMIN | same |

**Lỗi:** `BKG_INVALID_STATUS_TRANSITION`, `BKG_ACCESS_DENIED`  
**Side effect:** audit `BOOKING`/`STATUS_CHANGE`, publish `BookingStatusChangedEvent`

**Không có rule:** `CANCEL` từ `PROPOSAL_SENT`/`ACCEPTED`; hủy muộn dùng `TOUR_CANCELLED`. Không transition thủ công tới `ONGOING`/`COMPLETED`.

---

## 2. State machine — Operation plan

**Mutator:** `OperationPlanStateMachineImpl` (không check role trong SM; caller authorize trước).

**Enums:** `OperationPlanStatus`: `PENDING_PLANNING`, `PLANNING`, `IN_REVIEW`, `APPROVED`, `READY`, `IN_PROGRESS`, `COMPLETED`, `CANCELLED`  
`OperationPlanTransitionEvent`: `CLAIM`, `SUBMIT`, `RETURN`, `APPROVE`, `LOCK`, `START`, `COMPLETE`, `CANCEL`

| Rule ID | From | Event | To |
|---------|------|-------|-----|
| OP-SM-01 | PENDING_PLANNING | CLAIM | PLANNING |
| OP-SM-02 | PLANNING | SUBMIT | IN_REVIEW |
| OP-SM-03 | IN_REVIEW | RETURN | PLANNING |
| OP-SM-04 | IN_REVIEW | APPROVE | APPROVED |
| OP-SM-05 | APPROVED | LOCK | READY |
| OP-SM-06 | READY | START | IN_PROGRESS |
| OP-SM-07 | IN_PROGRESS | COMPLETE | COMPLETED |
| OP-SM-08..12 | PENDING_PLANNING..READY | CANCEL | CANCELLED |

**Không có `CANCEL` từ:** `IN_PROGRESS`, `COMPLETED` (chặn ở `OperationPlanServiceImpl.cancel`).

### Side effects (`OperationPlanStateMachineImpl`)

| Rule ID | Trigger | Action |
|---------|---------|--------|
| OP-FX-01 | APPROVE | Insurance docs `PENDING` → `VERIFIED` |
| OP-FX-02 | START | Booking `TOUR_STARTED` (SYSTEM); `OperationPlanEvents.Started` |
| OP-FX-03 | COMPLETE | Booking `TOUR_COMPLETED` (SYSTEM); heal CONFIRMED→ONGOING nếu cần |
| OP-FX-04 | COMPLETE / CANCELLED | `tripFieldGrantService.expireAllForPlan` |

### Authorization (`OperationPlanServiceImpl`)

| Rule ID | Event | Who | Extra |
|---------|-------|-----|-------|
| OP-AUTH-01 | CLAIM | `OPERATIONPLAN_MANAGE`; self-claim | Chưa có lead; không COMPLETED/CANCELLED |
| OP-AUTH-02 | SUBMIT | Lead hoặc TM/Admin | Ready-check pass |
| OP-AUTH-03 | APPROVE / RETURN | TM (`OPERATIONPLAN_APPROVE`) | APPROVE: validate resources |
| OP-AUTH-04 | LOCK | Lead hoặc TM/Admin | Ready-check + resources |
| OP-AUTH-05 | START | Lead hoặc TM/Admin | — |
| OP-AUTH-06 | COMPLETE | Lead hoặc TM/Admin | Attendance complete hoặc TM override + reason |
| OP-AUTH-08 | CANCEL | TM/Admin only | Plan không IN_PROGRESS/COMPLETED |

**HTTP:** Không có endpoint cancel trên `OperationPlanController`; cancel plan qua `TourCancellationService.execute`.

### Ready-check gates (`OperationPlanReadyValidator`)

| Gate ID | Điều kiện pass (tóm tắt) |
|---------|---------------------------|
| `G11-roster` | `school_roster_confirmed_at` **và** `roster_locked_at` đều not null |
| `G11-group` | Mọi HS ACTIVE đã xếp xe |
| `G11-vehicle` | Có xe; không vượt `seat_capacity` (HS + người đi kèm) |
| `G-PREP` | Prep tasks bắt buộc DONE (task không quan trọng → warning) |
| `G11-guide` | Guide assignment coverage |
| `G-COORD` | Checkpoint có tọa độ (skip nếu `gateProperties` tắt) |
| `G16-insurance` | Submit review: chỉ cần upload; LOCK/READY: verified |
| `G17-meal` | Meal/allergy gate (skip nếu tắt) |
| `G-EXECUTION-ITEMS` | Có execution items hợp lệ |
| `G-CONSENT` | Mọi HS ACTIVE có phản hồi FACE (grant/decline) hoặc deadline consent đã qua |

**Soft signal (không chặn READY):** `FACE_ENROLLMENT` — HS thiếu embedding khuôn mặt.

**Complete plan:** `completeManually` — TM có thể override attendance incomplete với reason; `completeFromClosingChecklist` — không override.

**Lỗi mẫu:** `OPPLAN_REQUIRED_ATTENDANCE_INCOMPLETE`, `OPPLAN_*` từ `OperationPlanServiceImpl`

---

## 3. Tour cancellation (hủy muộn)

**Service:** `TourCancellationService`  
**Row status:** `REQUESTED` → `EXECUTED` | `REJECTED` (không có bước `APPROVED`)

| Rule ID | Rule | Source |
|---------|------|--------|
| TC-01 | Chỉ booking `ACCEPTED` hoặc `CONFIRMED` | `assertCancellableStatus` |
| TC-02 | Requester: `SCHOOL_REPRESENTATIVE`, `SALES_STAFF`, `TOUR_MANAGER`, `ADMIN` | `assertCanRequest` |
| TC-03 | School rep + kênh `OFFLINE`: không được request (chỉ Sales/TM/Admin) | `BKG_CHANNEL_INVALID` |
| TC-04 | Sales/TM/Admin request hộ: bắt buộc `requestedBy` + `requestChannel` | `BKG_CANCELLATION_REQUEST_REQUIRED` |
| TC-05 | Tối đa một request `REQUESTED` / booking | `BKG_TOUR_CANCEL_REQUEST_EXISTS` |
| TC-06 | Đã `EXECUTED` → không request/execute lại | `BKG_TOUR_ALREADY_CANCELLED` |
| TC-07 | `daysUntilTour` = `ChronoUnit.DAYS.between(today VN, desiredTourDate)` | `daysUntilTour()` |
| TC-08 | `OPERATOR_FAULT` / `FORCE_MAJEURE` → band `FULL_REFUND` | `TourCancellationPolicyCalculator` |
| TC-09 | days ≥14 → `GTE14`; ≥7 → `D7_13`; ≥3 → `D3_6`; else `LT3` | same |
| TC-10 | Reject / Execute: chỉ `TOUR_MANAGER`, `ADMIN` | `assertManager` |
| TC-11 | Execute: plan `IN_PROGRESS`/`COMPLETED` → chặn | `BKG_TOUR_CANCEL_PLAN_IN_PROGRESS` |
| TC-12 | Execute có thể không cần request trước (TM tạo row mới) | `execute()` |
| TC-13 | Refund thực tế ≠ gợi ý → bắt buộc `overrideNote` | `BKG_TOUR_CANCEL_OVERRIDE_NOTE_REQUIRED` |
| TC-14 | Quote/execute chỉ gợi ý số tiền; không tự động hoàn tiền | service comment |

### Refund formula (`TourCancellationPolicyCalculator.quote`)

| Band | Công thức (paid = số đã thu, deposit = cọc) |
|------|---------------------------------------------|
| FULL_REFUND | `max(paid - nonRefundableCost, 0)` |
| GTE14 | `max(paid - fixedFee, 0)` |
| D7_13 | `max(paid - deposit×0.5, 0)` — giữ 50% cọc |
| D3_6 | `max(paid - deposit, 0)` — giữ 100% cọc |
| LT3 | `0` — giữ toàn bộ paid |

**Lỗi:** `BKG_TOUR_CANCEL_INVALID_STATUS`, `BKG_ACCESS_DENIED`, `BKG_TOUR_CANCEL_REQUEST_EXISTS`, `BKG_TOUR_CANCEL_REQUEST_NOT_FOUND`, `BKG_TOUR_CANCEL_REASON_REQUIRED`

---

## 4. Authentication & session

**Service:** `AuthService`, `JwtTokenProvider`, `RefreshTokenService`, `SecurityConfig`

| Rule ID | Rule | Source |
|---------|------|--------|
| AUTH-01 | Login: email hoặc phone + password; sau verify password phải `ACTIVE` | `AuthService.login` |
| AUTH-02 | Account không `ACTIVE` khi login → `AUTH_ACCOUNT_INACTIVE` (gồm school reg `PHONE_VERIFICATION_PENDING`) | `AuthService.login` |
| AUTH-03 | Sai password / không tìm thấy → `AUTH_INVALID_CREDENTIALS` (badCredentials) | same |
| AUTH-04 | `mustChangePassword` → `AUTH_MUST_ACTIVATE_INVITATION` | same |
| AUTH-05 | Refresh token rotation; logout revoke | `AuthService.refresh` / `logout` |
| AUTH-06 | Parent: `sendRegisterOtp` → `register` verify OTP → account `ACTIVE` ngay (role PARENT) | `AuthService` |
| AUTH-07 | Parent password qua `PasswordValidator` đầy đủ | `register()` |
| AUTH-08 | Parent resend OTP: gọi lại `sendRegisterOtp` (email chưa tồn tại) | `sendRegisterOtp` |

### Rate limit — auth endpoints (`RateLimitService` + `application.yml`)

| Key pattern (Redis) | Default limit | Window |
|-------------------|---------------|--------|
| `rate:auth:register:{ip}:{email}` | 5 | 60s |
| `rate:auth:login:{ip}:{identifier}` | 10 | 60s |
| `rate:auth:password-reset:{ip}:{email}` | 5 | 60s |

**Lỗi chung:** `AUTH_RATE_LIMITED` → "Quá nhiều yêu cầu, vui lòng thử lại sau"

### OTP core (`OtpService`)

| Rule ID | Rule | Default |
|---------|------|---------|
| OTP-01 | TTL Redis | 300s (`OTP_TTL_SECONDS`) |
| OTP-02 | Resend cooldown | 60s |
| OTP-03 | Max verify attempts | 5 → `AUTH_OTP_MAX_ATTEMPTS` |
| OTP-04 | Length | 6 digits |
| OTP-05 | Stored as SHA-256 hash | `HashUtils.sha256` |

**Lỗi:** `AUTH_OTP_INVALID`, `AUTH_OTP_EXPIRED`, `AUTH_OTP_MAX_ATTEMPTS`, `AUTH_OTP_COOLDOWN`

---

## 5. School representative registration

**Service:** `SchoolRepresentativeRegistrationService`  
**Controller:** `SchoolRepresentativeRegistrationController`  
**Base path:** `/api/v1/auth/school-representative-requests` (permitAll — `SecurityConfig`)

| Rule ID | Rule | Source |
|---------|------|--------|
| SREG-01 | Submit tạo account `PHONE_VERIFICATION_PENDING` + request `PENDING_PHONE_VERIFICATION` | `submitRequest` |
| SREG-02 | OTP gửi qua **email** (`otpService.createRegisterOtp` + `emailClient.sendOtp`) | `sendRegistrationOtp` |
| SREG-03 | Verify: `POST .../email-verification` → `verifyPhoneOtp` verify OTP email → account `ACTIVE`, request `APPROVED`, gán role `SCHOOL_REPRESENTATIVE` | misleading endpoint name |
| SREG-04 | **Không** có bước OTP SMS riêng — phone chỉ lưu profile, verify qua email OTP | code |
| SREG-05 | Resume: submit lại email đang `PHONE_VERIFICATION_PENDING` → cập nhật profile/school, gửi OTP mới | `resumePendingRegistration` |
| SREG-06 | Resend: `POST .../email-verification/resend` + rate limit IP | `resendEmailOtp` |
| SREG-07 | School mới: dedupe `SchoolDedupeService`; hard match → `IAM_SCHOOL_DUPLICATE` | `resolveSchool` |
| SREG-08 | School mới: `SchoolStatus.ACTIVE` ngay (soft-onboard, không admin duyệt) | same |
| SREG-09 | Password DTO: `@Size(min=8)` — **không** `PasswordValidator` | DTO |
| SREG-10 | Map4D autocomplete/details: rate limit 30/IP/hour | controller |

### `RegistrationRequestStatus` enum

Chỉ hai giá trị: `PENDING_PHONE_VERIFICATION`, `APPROVED`.

### Rate limit — school registration (hardcoded)

| Key | Limit | Window |
|-----|-------|--------|
| `submit_registration_ip` | 5 | 3600s |
| `submit_registration_phone` | 3 | 3600s |
| `resend_reg_otp_email` | 5 | 3600s |
| `resend_reg_otp_request` | 5 | 3600s |
| `resend_reg_otp_ip` | 10 | 3600s |
| `reg_map4d_autocomplete` | 30 | 3600s |
| `reg_map4d_details` | 30 | 3600s |

**Lỗi:** `IAM_SCHOOL_DUPLICATE`, `SCHOOL_NOT_FOUND`, `SCHOOL_SELECTION_CONFLICT`, `REGISTRATION_INCOMPLETE`, `INVALID_STATE`, `REQUEST_NOT_FOUND`

**DB:** PostgreSQL extension `unaccent` (`V115__enable_unaccent_extension.sql`).

---

## 6. Contract lifecycle

**Service:** `ContractServiceImpl`  
**Status enum:** `DRAFT`, `PENDING_REVIEW`, `APPROVED_FOR_SIGNING`, `SIGNED`, (+ legacy states nếu có dữ liệu cũ)

| Rule ID | Rule |
|---------|------|
| CTR-01 | `submitReview`: chỉ `DRAFT`; publish `ContractReviewSubmittedEvent` |
| CTR-02 | Auto-route: `totalValue > reviewThreshold` **hoặc** booking `OFFLINE` → `PENDING_REVIEW`; ngược lại → `APPROVED_FOR_SIGNING` |
| CTR-03 | `attachSignedFile`: PDF ≤10MB; status `APPROVED_FOR_SIGNING` / `DRAFT` / `PENDING_REVIEW` → `SIGNED` |
| CTR-04 | `confirmAmounts`: chỉ khi `SIGNED` + có `signedDocumentId`; không đổi sau `revenueRecognizedAt` |
| CTR-05 | `finalizeSignedContract`: `SIGNED` → booking transition (ONLINE: `TOUR_CONFIRMED`; OFFLINE+PROPOSAL_SENT: `PROPOSAL_ACCEPTED` rồi `TOUR_CONFIRMED`) |
| CTR-06 | Duyệt nội dung hợp đồng trên `contracts.status`, không còn booking status `CONTRACT_*` |

**Lỗi:** `BKG_CONTRACT_NOT_DRAFT`, `BKG_CONTRACT_NOT_APPROVED_FOR_SIGNING`, `BKG_CONTRACT_NOT_SIGNED`, `BKG_CONTRACT_REVENUE_LOCKED`, `BKG_CONTRACT_INVALID_FILE_TYPE`

---

## 7. Roster & consent

### Roster (`BookingRosterService`, import)

| Rule ID | Rule |
|---------|------|
| RST-01 | Import chỉ khi booking không `CANCELLED`/`COMPLETED` |
| RST-02 | Lock roster: school rep hoặc sales; set `roster_locked_at` |
| RST-03 | Sau lock: không sửa/xóa HS (trừ TM override nếu có) |
| RST-04 | HS `active=false` excluded khỏi consent gate |

### Parent consent — internal (`ParentConsentInvitationService`)

| Rule ID | Rule |
|---------|------|
| CNS-01 | Dispatch: plan phải tồn tại; tạo public link per active student |
| CNS-02 | `deadlineAt` trong snapshot — quá hạn → `CONSENT_LINK_EXPIRED` (HTTP 410) |
| CNS-03 | Token invalid → `CONSENT_LINK_INVALID` (404) |

### Public consent (`ParentConsentController` + `submit`)

| Rule ID | Rule | Ghi chú |
|---------|------|---------|
| CNS-PUB-01 | `GET /public/consents/{token}` — open, mark opened | |
| CNS-PUB-02 | `POST .../otp` — gửi OTP email roster parent | |
| CNS-PUB-03 | `POST .../submit` — **không verify OTP** | Chỉ `acceptedMandatoryTerms` + scopes; xóa OTP key Redis |
| CNS-PUB-04 | `acceptedMandatoryTerms` bắt buộc true | `CONSENT_TERMS_REQUIRED` |
| CNS-PUB-05 | Scopes validate qua `validateOptInScopes` | |
| CNS-PUB-06 | Proof method `PUBLIC_LINK_TOKEN` | Không `OTP_VERIFIED` |

**Asymmetry:** UI có flow OTP nhưng backend submit không bắt OTP — đây là hành vi code hiện tại.

---

## 8. Attendance & face

**Services:** `AttendanceSessionService`, `FaceVectorService`

| Rule ID | Rule |
|---------|------|
| ATT-01 | Một session active per plan; status `OPEN` → `COMPLETED` |
| ATT-02 | Capture face: cần consent `FACE_ATTENDANCE` (`ConsentGateService`) |
| ATT-03 | Face match threshold từ config / embedding cosine |
| ATT-04 | `FaceVectorController` — endpoint capture attendance (không phải `AttendanceSessionController`) |
| ATT-05 | Mobile field grants: `tripFieldGrantService` expire khi plan complete/cancel |

**Lỗi:** `ATT_SESSION_*`, `ATT_CONSENT_REQUIRED`, `FACE_*`

---

## 9. Incident

**Service:** `IncidentService` / `IncidentWorkflowService`

| Rule ID | Rule |
|---------|------|
| INC-01 | Create: operator/TM khi plan `IN_PROGRESS` |
| INC-02 | Status flow: `OPEN` → `IN_PROGRESS` → `RESOLVED` / `CLOSED` |
| INC-03 | Severity levels theo enum entity |
| INC-04 | Notification qua `IncidentNotificationListener` |

---

## 10. Tour closing

**Service:** `TourClosingService`

| Rule ID | Rule |
|---------|------|
| TCL-01 | Chỉ plan `COMPLETED` |
| TCL-02 | Checklist items: attendance, incidents resolved, feedback, etc. |
| TCL-03 | Close tạo audit + notification |

---

## 11. School deduplication

**Service:** `SchoolDedupeService`

| Rule ID | Rule |
|---------|------|
| DED-01 | Normalize: lowercase, trim, collapse spaces |
| DED-02 | SQL: `unaccent(lower(name))` + `province_code` |
| DED-03 | Match existing → block registration / merge suggestion |

**Phụ thuộc DB:** extension `unaccent`.

---

## 12. RBAC bootstrap

**Runners:** `RbacBootstrapRunner`, `SystemPolicyBootstrapRunner`

| Rule ID | Rule |
|---------|------|
| RBAC-01 | Permissions seed idempotent on startup |
| RBAC-02 | Role-permission map: `SALES_STAFF`, `TOUR_MANAGER`, `SCHOOL_REPRESENTATIVE`, `ADMIN`, `PARENT`, `FIELD_OPERATOR` |
| RBAC-03 | `HOMEROOM_TEACHER` là `AccompanyingParticipantRole` (roster), không phải `AccountRole`; `@PreAuthorize("hasRole('HOMEROOM_TEACHER')")` trên `TourClosingController` không map account role bootstrap |

**Permission examples:** `BOOKING_*`, `OPERATIONPLAN_*`, `CONTRACT_*`, `ROSTER_*`, `ATTENDANCE_*`

---

## 13. Retention & system policy

**Config:** `application.yml` → `retention.*`

| Rule ID | Policy | Default |
|---------|--------|---------|
| RET-01 | Roster retention days | 30 (`ROSTER_RETENTION_DAYS`) |
| RET-02 | Cleanup mode | `ANONYMIZE` |
| RET-03 | Face vector retention | policy runner / scheduled job |

---

## 14. Booking notifications (email)

**Listener:** `BookingNotificationListener`, `OperationPlanNotificationListener`, `ContractNotificationListener`, `IncidentNotificationListener`

| Rule ID | Trigger | Recipients |
|---------|---------|------------|
| NTF-01 | Proposal sent/rejected/accepted | School rep, sales |
| NTF-02 | Booking CONFIRMED | Ops/TM |
| NTF-03 | Plan approved/READY/started/completed | Operators, school |
| NTF-04 | Contract submitted | TM, sales |
| NTF-05 | Incident created/updated | TM, stakeholders |

**Skip:** blank email, actor self-notification (`EmailClient` helpers).

---

## 15. API security summary

| Path prefix | Auth |
|-------------|------|
| `/api/v1/public/**` | permitAll (school reg, consent, OTP) |
| `/api/v1/auth/**` | permitAll (login, register, refresh) |
| `/api/v1/**` | JWT bearer + method security `@PreAuthorize` |
| Actuator health | permitAll (subset) |

---

## 16. Known asymmetries & doc gaps

| ID | Mô tả | Nơi quan sát |
|----|-------|--------------|
| GAP-01 | Public consent submit không verify OTP | `ParentConsentInvitationService.submit` |
| GAP-02 | School reg password chỉ `@Size(min=8)` | DTO vs `PasswordValidator` parent |
| GAP-03 | `HOMEROOM_TEACHER` trong PreAuthorize nhưng không trong `AccountRole` | Controllers |
| GAP-04 | TM/Admin/Sales có thể `request` tour cancellation; school rep bị chặn nếu booking OFFLINE | `TourCancellationService.assertCanRequest` |
| GAP-05 | FLD-02 trong UC catalog: capture attendance ở `FaceVectorController` | `FaceVectorController` |
| GAP-06 | Schema SQL trong `database/` — **không** Flyway runtime; apply manual Supabase | `src/main/resources/db/README.md` |

---

## 17. File index (primary sources)

| Domain | Primary classes |
|--------|-----------------|
| Booking SM | `BookingStateMachineImpl`, `BookingServiceImpl` |
| Operation plan | `OperationPlanStateMachineImpl`, `OperationPlanServiceImpl`, `OperationPlanReadyValidator` |
| Tour cancel | `TourCancellationService`, `TourCancellationPolicyCalculator` |
| Auth | `AuthService`, `OtpService`, `RateLimitService`, `JwtService` |
| School reg | `SchoolRepresentativeRegistrationService` |
| Contract | `ContractServiceImpl` |
| Roster | `BookingRosterService`, `RosterImportService` |
| Consent | `ParentConsentInvitationService`, `AuthorizationService` |
| Attendance | `AttendanceSessionService`, `FaceVectorService` |
| Incident | `IncidentService` |
| Closing | `TourClosingService` |
| Dedupe | `SchoolDedupeService` |
| RBAC | `RbacBootstrapRunner` |
| Notifications | `*NotificationListener`, `SmtpEmailClient` |

---

*Tài liệu này reverse-engineer từ codebase tại thời điểm cập nhật. Khi đổi business logic, cập nhật file này cùng commit.*
