# 3. Detailed Design — VentourKids (KTBMS)

> **Nguồn tham chiếu:** EDS v2.0 (`00-Policy/PHASE-3_EDS.md`), class diagram (`03-Design/class_diagram.md`), ERD (`03-Design/Report4_Software_Design_Document.md §2`), và các EDS feature file trong `04-Implement/`.
>
> **Quy ước:** Tất cả diagram được viết bằng PlantUML (UML 2.5.1). Mỗi feature bao gồm: Class Diagram → Class Specifications → Sequence Diagram(s). Các feature có cùng cấu trúc class/sequence thì chỉ vẽ một lần, feature khác tham chiếu lại.

---

## Overall Class Diagram

> Diagram tổng quan toàn hệ thống — xem [`class_diagram.md §1`](./class_diagram.md) để có đầy đủ chi tiết attribute/method theo từng sub-diagram MF01–MF08.

```plantuml
@startuml KTBMS_Overview_SDD
skinparam classAttributeIconSize 0
skinparam classFontSize 12
skinparam classFontStyle bold
skinparam classBackgroundColor #F0F8FF
skinparam classBorderColor #2C6EAB
skinparam arrowColor #2C6EAB
skinparam packageBackgroundColor #EFF7FF
skinparam packageBorderColor #4A90D9
skinparam linetype ortho
hide empty members

title VentourKids (KTBMS) — System Overview Class Diagram

package "MF01: Identity & Access Management" #EBF5FB {
    class User
    class Role
    class Permission
    class Session
    class AuditLog
    class Registration
}

package "MF02: Sales, Booking & Contract" #EBF5EB {
    class School
    class BookingRequest
    class BookingVersion
    class Contract
    class TourInstance
    class Invoice
    class Payment
}

package "MF03: Student, Parent & School" #FEF9E7 {
    class Student
    class Parent
    class ParentChildLink
    class Teacher
    class SchoolRepresentative
}

package "MF04: Document & Authorization" #FDF2F8 {
    class StudentTourAuthorization
    class AuthorizationHistory
    class FaceEnrollment
    class TourParticipant
}

package "MF05: Tour Operations & Resources" #F9EBEA {
    class OperationPlan
    class ItineraryItem
    class TourGroup
    class VehicleAssignment
    class Vehicle
    class GuideAssignment
}

package "MF06: Attendance & Safety" #EAFAF1 {
    class AttendanceSession
    class AttendanceRecord
    class Incident
    class IncidentUpdate
}

package "MF07: Tracking, Media & Communication" #F0FFF0 {
    class GpsDevice
    class TrackerAssignment
    class TelemetryEvent
    class MediaItem
    class LivestreamSession
    class Notification
    class NotificationRecipient
}

' Role Generalization
User <|-- Parent
User <|-- Teacher
User <|-- SchoolRepresentative

' Booking flow
School "1" --> "*" BookingRequest
BookingRequest "1" --> "*" BookingVersion
BookingRequest "1" --> "0..1" Contract
BookingRequest "1" --> "0..1" TourInstance
TourInstance "1" *-- "1" OperationPlan
TourInstance "1" --> "0..1" Invoice
Invoice "1" *-- "*" Payment

' Operations
OperationPlan "1" *-- "*" ItineraryItem
OperationPlan "1" *-- "*" TourGroup
OperationPlan "1" *-- "*" VehicleAssignment
OperationPlan "1" *-- "*" GuideAssignment
VehicleAssignment "*" --> "1" Vehicle
OperationPlan "1" *-- "*" TourParticipant

' Authorization
Student "1" --> "*" TourParticipant
TourParticipant "1" --> "0..1" StudentTourAuthorization
StudentTourAuthorization "1" --> "*" AuthorizationHistory
Student "1" --> "0..1" FaceEnrollment

' Attendance & Safety
TourGroup "1" --> "*" AttendanceSession
AttendanceSession "1" *-- "*" AttendanceRecord
AttendanceRecord "*" --> "1" TourParticipant
OperationPlan "1" --> "*" Incident
Incident "1" *-- "*" IncidentUpdate

' Tracking & Media
GpsDevice "1" --> "*" TrackerAssignment
TrackerAssignment "1" *-- "*" TelemetryEvent
OperationPlan "1" --> "*" MediaItem
MediaItem --> "*" Notification
Notification "1" *-- "*" NotificationRecipient

@enduml
```

---

## 3.1 Authentication and Account Management

> **EDS Reference:** [`04-Implement/authentication/KTBMS-IAM-EDS-001`](../04-Implement/authentication/KTBMS-IAM-EDS-001_school_representative_registration.md)
>
> Quản lý login, JWT, RBAC, session, OTP, và luồng School Representative tự đăng ký → Admin duyệt tài khoản.

### 3.1.1 Class Diagram

**Figure 3.1: Authentication and Account Management Class Diagram**

```plantuml
@startuml MF01_IAM_Detailed
skinparam classAttributeIconSize 0
skinparam classFontSize 11
skinparam classBackgroundColor #EBF5FB
skinparam classBorderColor #2C6EAB
skinparam arrowColor #2C6EAB
skinparam linetype ortho
hide empty members

title MF01 - Authentication & Account Management

class AuthController <<Controller>> {
    + login(req: LoginRequest): LoginResponse
    + logout(token: String): void
    + refreshToken(token: String): TokenResponse
    + verifyOtp(req: OtpRequest): void
    + resendOtp(phone: String): void
}

class AccountController <<Controller>> {
    + getProfile(accountId: UUID): AccountProfileResponse
    + updateProfile(accountId: UUID, req: UpdateProfileRequest): void
    + changePassword(req: ChangePasswordRequest): void
    + listPendingRegistrations(): List<RegistrationSummary>
    + approveRegistration(id: UUID): void
    + rejectRegistration(id: UUID, reason: String): void
    + requestRevision(id: UUID, note: String): void
}

class RegistrationController <<Controller>> {
    + submitSchoolRepRegistration(req: RegistrationRequest): void
    + continueRegistration(token: String, otp: String): void
    + uploadProofDocument(id: UUID, file: MultipartFile): void
}

class AuthService <<Service>> {
    - accountRepository: AccountRepository
    - tokenProvider: JwtTokenProvider
    - passwordEncoder: PasswordEncoder
    - rolePermissionService: RolePermissionService
    - auditLogService: AuditLogService
    + authenticate(email: String, password: String): LoginResponse
    + generateToken(account: Account): TokenPair
    + validateToken(token: String): Claims
    + refreshAccessToken(refreshToken: String): TokenResponse
    + logout(accountId: UUID, tokenHash: String): void
}

class OtpService <<Service>> {
    - redisCache: RedisCache
    - notificationService: NotificationService
    + generateOtp(phone: String, purpose: String): void
    + verifyOtp(phone: String, otp: String, purpose: String): Boolean
    + enforceResendCooldown(phone: String): void
    + enforceMaxFailedAttempts(phone: String): void
}

class RegistrationService <<Service>> {
    - accountRepository: AccountRepository
    - registrationRepository: RegistrationRepository
    - otpService: OtpService
    - fileStorageService: FileStorageService
    - auditLogService: AuditLogService
    - notificationService: NotificationService
    + submitRegistration(req: RegistrationRequest): Registration
    + verifyPhone(phone: String, otp: String): void
    + uploadProof(id: UUID, file: File): void
    + approveRegistration(id: UUID, adminId: UUID): Account
    + requestRevision(id: UUID, note: String): void
    + finalReject(id: UUID, reason: String): void
}

class RolePermissionService <<Service>> {
    - roleRepository: RoleRepository
    - permissionRepository: PermissionRepository
    + loadRolesForAccount(accountId: UUID): Set<Role>
    + assignRole(accountId: UUID, roleCode: String): void
    + hasPermission(accountId: UUID, featureCode: String, action: String): Boolean
}

class JwtTokenProvider <<Component>> {
    - secret: String
    - accessTokenTtl: Duration
    + generateAccessToken(account: Account, roles: Set<Role>): String
    + generateRefreshToken(accountId: UUID): String
    + validateToken(token: String): Claims
}

class AuditLogService <<Service>> {
    - auditLogRepository: AuditLogRepository
    + record(actorId: UUID, action: String, targetType: String, targetId: UUID): void
}

class Account <<Entity>> {
    - id: UUID
    - email: String
    - passwordHash: String
    - fullName: String
    - phone: String
    - status: AccountStatus
    - lastLoginAt: DateTime
}

enum AccountStatus {
    ACTIVE
    LOCKED
    DEACTIVATED
    PENDING_VERIFICATION
}

class Registration <<Entity>> {
    - id: UUID
    - email: String
    - phoneHash: String
    - schoolName: String
    - proofFileId: UUID
    - status: RegistrationStatus
    - revisionCount: Integer
    - expiresAt: DateTime
}

enum RegistrationStatus {
    SUBMITTED
    PHONE_VERIFIED
    UNDER_REVIEW
    REVISION_REQUIRED
    APPROVED
    FINAL_REJECTED
    EXPIRED
}

class AuditLog <<Entity>> {
    - id: UUID
    - actorAccountId: UUID
    - action: String
    - targetType: String
    - targetId: UUID
    - ipAddress: String
    - createdAt: DateTime
}

interface AccountRepository <<Repository>> {
    + findByEmail(email: String): Optional<Account>
    + save(account: Account): Account
}

interface RegistrationRepository <<Repository>> {
    + findByEmailOrPhone(email: String, phone: String): Optional<Registration>
    + findByStatus(status: RegistrationStatus): List<Registration>
}

AuthController --> AuthService
AccountController --> RegistrationService
AccountController --> RolePermissionService
RegistrationController --> RegistrationService
AuthService --> JwtTokenProvider
AuthService --> AccountRepository
AuthService --> RolePermissionService
AuthService --> AuditLogService
RegistrationService --> OtpService
RegistrationService --> RegistrationRepository
RegistrationService --> AccountRepository
RegistrationService --> AuditLogService
Account .. AccountStatus
Registration .. RegistrationStatus

note right of Registration
  BR-SR-002: Role SCHOOL_REPRESENTATIVE
  chi duoc gan sau khi Admin APPROVED.
  BR-SR-003: OTP phai xac minh truoc khi
  Admin co the duyet.
  BR-SR-009: Password & proof file bytes
  TUYET DOI khong duoc log.
end note

note right of JwtTokenProvider
  BR-SR-011: OTP hash, khong plaintext.
  BR-SR-012: Cooldown + max failed attempts.
  BR-SR-013: AWS credentials KHONG
  duoc gui sang React/Flutter.
end note

@enduml
```

### 3.1.2 Class Specifications

| Class                      | Responsibility                                                                              |
| -------------------------- | ------------------------------------------------------------------------------------------- |
| `AuthController`         | Nhận login, logout, refresh token, verify OTP.                                             |
| `AccountController`      | Quản lý profile, Admin duyệt/từ chối đăng ký.                                       |
| `RegistrationController` | Luồng School Representative tự đăng ký và upload minh chứng.                         |
| `AuthService`            | Xác thực tài khoản, kiểm tra trạng thái, tạo token JWT.                             |
| `OtpService`             | Tạo, xác minh OTP, enforce cooldown và max failed attempts.                              |
| `RegistrationService`    | Điều phối toàn bộ luồng: submit → verify phone → review → approve/reject/revision. |
| `RolePermissionService`  | Load roles/permissions cho RBAC, gán role sau khi duyệt.                                  |
| `JwtTokenProvider`       | Tạo và validate access token + refresh token.                                             |
| `AuditLogService`        | Ghi lại mọi thao tác nhạy cảm (login, approve, reject, password change).               |
| `Account`                | Entity tài khoản hệ thống.                                                              |
| `Registration`           | Entity yêu cầu đăng ký School Representative đang chờ duyệt.                        |
| `AuditLog`               | Entity bất biến (immutable) ghi lại hành động của actor.                             |

### 3.1.3 Login Sequence Diagram

**Figure 3.2: Login — Happy Path**

```plantuml
@startuml Auth_Login_HappyPath
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

title MF01 - Login (Happy Path)

actor "User (Any Role)" as User
participant "AuthController" as C
participant "AuthService" as S
participant "AccountRepository" as R
participant "PasswordEncoder" as PE
participant "JwtTokenProvider" as JWT
participant "AuditLogService" as Audit
database "PostgreSQL" as DB
database "Redis" as Redis

User -> C : POST /api/v1/auth/login\n{email, password}
activate C

C -> S : authenticate(email, password)
activate S

S -> R : findByEmail(email)
activate R
R -> DB : SELECT FROM account WHERE email = ?
DB --> R : account row
R --> S : Optional<Account>
deactivate R

S -> S : check account.status == ACTIVE
S -> PE : matches(rawPassword, account.passwordHash)
PE --> S : true

S -> JWT : generateAccessToken(account, roles)
JWT --> S : accessToken (JWT)

S -> JWT : generateRefreshToken(account.id)
JWT --> S : refreshToken

S -> Redis : store refresh token hash (TTL)
S -> Audit : record(account.id, LOGIN_SUCCESS, ...)
S --> C : LoginResponse{accessToken, refreshToken, roles}
deactivate S

C --> User : HTTP 200 {accessToken, refreshToken, roles, expiresIn}
deactivate C

@enduml
```

### 3.1.4 School Representative Registration Sequence Diagram

**Figure 3.3: School Representative Registration & Admin Approval**

```plantuml
@startuml Auth_SchoolRep_Registration
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

title MF01 - School Representative Registration & Admin Approval

actor "School Rep" as SchoolRep
actor "Admin" as Admin
participant "RegistrationController" as RC
participant "RegistrationService" as RS
participant "OtpService" as OTP
participant "FileStorageService" as FS
participant "RegistrationRepository" as RR
participant "AccountRepository" as AR
participant "RolePermissionService" as RBAC
participant "NotificationService" as NS
participant "AuditLogService" as Audit
database "PostgreSQL" as DB
database "S3 (Private)" as S3

== Step 1: Submit Registration ==
SchoolRep -> RC : POST /api/v1/registrations\n{email, phone, schoolName, password, ...}
activate RC
RC -> RS : submitRegistration(request)
RS -> RR : findByEmailOrPhone(email, phone)
RR --> RS : empty (no duplicate)
RS -> RS : hash password
RS -> RR : save(Registration{status=SUBMITTED})
RS -> OTP : generateOtp(phone, "SCHOOL_REP_REGISTRATION")
OTP -> NS : send OTP via SMS
RS --> RC : registrationId
RC --> SchoolRep : HTTP 201 {registrationId}
deactivate RC

== Step 2: Verify Phone OTP ==
SchoolRep -> RC : POST /api/v1/registrations/{id}/verify-phone {otp}
RC -> RS : verifyPhone(registrationId, otp)
RS -> OTP : verifyOtp(phone, otp, purpose)
OTP --> RS : verified
RS -> RR : update(status=PHONE_VERIFIED)
RC --> SchoolRep : HTTP 200

== Step 3: Upload Proof Document ==
SchoolRep -> RC : POST /api/v1/registrations/{id}/proof {file: multipart}
activate RC
RC -> RS : uploadProof(registrationId, file)
RS -> FS : upload(file) to S3 private bucket
S3 --> FS : fileKey
FS --> RS : FileResource
RS -> RR : update(proofFileId, status=UNDER_REVIEW)
RS -> NS : notifyAdmin("New registration pending review")
RC --> SchoolRep : HTTP 200
deactivate RC

== Step 4: Admin Reviews & Approves ==
Admin -> RC : GET /api/v1/admin/registrations (list pending)
RC --> Admin : registrations list

Admin -> RC : GET /api/v1/admin/registrations/{id}/proof-url
note right: Short-lived Presigned GET URL\nS3 credentials NEVER to client

Admin -> RC : POST /api/v1/admin/registrations/{id}/approve
activate RC
RC -> RS : approveRegistration(registrationId, adminId)
RS -> AR : create Account{status=ACTIVE}
RS -> RBAC : assignRole(accountId, "SCHOOL_REPRESENTATIVE")
RS -> RR : update(status=APPROVED)
RS -> NS : notifySchoolRep("Registration approved")
RS -> Audit : record(adminId, APPROVE_REGISTRATION, ...)
RC --> Admin : HTTP 200
deactivate RC

@enduml
```

### 3.1.5 Registration Status State Machine

**Figure 3.4: Registration Status State Machine**

```plantuml
@startuml Auth_Registration_StateMachine
skinparam backgroundColor #FAFAFA
skinparam StateBackgroundColor #D5E8F0
skinparam StateBorderColor #2E75B6

title MF01 - Registration Status State Machine

[*] --> SUBMITTED : Guest submits form

SUBMITTED --> PHONE_VERIFIED : OTP verified (BR-SR-003)
SUBMITTED --> FINAL_REJECTED : Max OTP attempts exceeded
SUBMITTED --> EXPIRED : TTL reached

PHONE_VERIFIED --> UNDER_REVIEW : Proof document uploaded
PHONE_VERIFIED --> EXPIRED : TTL reached

UNDER_REVIEW --> APPROVED : Admin approves (BR-SR-005)
UNDER_REVIEW --> REVISION_REQUIRED : Admin requests revision
UNDER_REVIEW --> FINAL_REJECTED : Admin final rejects

REVISION_REQUIRED --> UNDER_REVIEW : Resubmit via revision token + OTP
REVISION_REQUIRED --> FINAL_REJECTED : Max revision count exceeded
REVISION_REQUIRED --> EXPIRED : TTL reached

APPROVED --> [*] : Account activated, role SCHOOL_REPRESENTATIVE assigned
FINAL_REJECTED --> [*]
EXPIRED --> [*]

note right of APPROVED
  BR-SR-005: Assign exactly 1 role
  SCHOOL_REPRESENTATIVE on approval.
  Account status set to ACTIVE.
end note

note right of FINAL_REJECTED
  Cleanup/anonymization applied
  after retention period.
end note

@enduml
```

---

## 3.2 School Booking and Operation Planning

> **EDS Reference:** [`04-Implement/booking/KTBMS-BOOKING-EDS-000_Overview.md`](../04-Implement/booking/KTBMS-BOOKING-EDS-000_Overview.md), [`KTBMS-BOOKING-EDS-001_Backend.md`](../04-Implement/booking/KTBMS-BOOKING-EDS-001_Backend.md)
>
> Quản lý vòng đời thương mại: Booking Request → Proposal → Contract approval → CONFIRMED → Operation Plan (lịch trình, xe, hướng dẫn viên, nhóm, checklist).

### 3.2.1 Class Diagram

**Figure 3.5: Booking and Operation Planning Class Diagram**

```plantuml
@startuml MF02_05_BookingOperation
skinparam classAttributeIconSize 0
skinparam classFontSize 11
skinparam classBackgroundColor #EBF5EB
skinparam classBorderColor #27AE60
skinparam arrowColor #27AE60
skinparam linetype ortho
hide empty members

title MF02+MF05 - Booking & Operation Planning

class BookingController <<Controller>> {
    + createBooking(req: CreateBookingRequest): BookingResponse
    + getBooking(bookingId: UUID): BookingDetailResponse
    + listBookings(filter: BookingFilter): Page<BookingSummary>
    + claimBooking(bookingId: UUID): void
    + cancelBooking(bookingId: UUID, reason: String): void
}

class BookingVersionController <<Controller>> {
    + createVersion(bookingId: UUID, req: ProposalRequest): BookingVersionResponse
    + acceptVersion(versionId: UUID): void
    + rejectVersion(versionId: UUID, reason: String): void
}

class ContractController <<Controller>> {
    + uploadContract(versionId: UUID, file: MultipartFile): ContractResponse
    + submitContract(contractId: UUID): void
    + approveContract(contractId: UUID): void
    + rejectContract(contractId: UUID, note: String): void
}

class OperationPlanController <<Controller>> {
    + createPlan(bookingId: UUID, req: CreatePlanRequest): PlanResponse
    + updatePlan(planId: UUID, req: UpdatePlanRequest): PlanResponse
    + submitPlan(planId: UUID): void
    + approvePlan(planId: UUID): void
    + lockPlan(planId: UUID): void
}

class BookingService <<Service>> {
    - bookingRepository: BookingRepository
    - auditLogService: AuditLogService
    - notificationService: NotificationService
    + createBooking(req: CreateBookingRequest, actorId: UUID): Booking
    + claimBooking(bookingId: UUID, salesStaffId: UUID): void
    + transitionStatus(bookingId: UUID, newStatus: BookingStatus): void
}

class BookingVersionService <<Service>> {
    - bookingVersionRepository: BookingVersionRepository
    - notificationService: NotificationService
    + createProposal(bookingId: UUID, req: ProposalRequest, salesId: UUID): BookingVersion
    + acceptVersion(versionId: UUID, schoolRepId: UUID): void
    + rejectVersion(versionId: UUID, reason: String): void
}

class ContractService <<Service>> {
    - contractRepository: ContractRepository
    - fileStorageService: FileStorageService
    - notificationService: NotificationService
    - auditLogService: AuditLogService
    + uploadContract(versionId: UUID, file: File, salesId: UUID): Contract
    + submitForApproval(contractId: UUID): void
    + approveContract(contractId: UUID, managerId: UUID): void
    + rejectContract(contractId: UUID, note: String): void
}

class OperationPlanService <<Service>> {
    - planRepository: OperationPlanRepository
    - vehicleAssignmentService: VehicleAssignmentService
    - guideAssignmentService: GuideAssignmentService
    - planLockService: PlanLockService
    - notificationService: NotificationService
    + createPlan(bookingId: UUID, req: CreatePlanRequest, operatorId: UUID): OperationPlan
    + submitForApproval(planId: UUID): void
    + approvePlan(planId: UUID, managerId: UUID): void
    + lockPlan(planId: UUID, actorId: UUID): void
}

class VehicleAssignmentService <<Service>> {
    - vehicleRepository: VehicleRepository
    + validateCapacity(vehicleId: UUID, studentCount: Integer): void
    + assignVehicleToGroup(vehicleId: UUID, groupId: UUID): VehicleAssignment
    + checkVehicleAvailability(vehicleId: UUID, date: Date): Boolean
}

class GuideAssignmentService <<Service>> {
    - guideProfileRepository: TourGuideProfileRepository
    + assignGuideToGroup(guideId: UUID, groupId: UUID): GuideAssignment
    + checkGuideAvailability(guideId: UUID, date: Date): Boolean
}

class PlanLockService <<Service>> {
    - planRepository: OperationPlanRepository
    - auditLogService: AuditLogService
    + lock(planId: UUID, actorId: UUID): void
    + guardAgainstLockedPlan(planId: UUID): void
    + unlockForEmergency(planId: UUID, managerId: UUID, reason: String): void
}

class Booking <<Entity>> {
    - id: UUID
    - tourRequestId: UUID
    - confirmedByProfileId: UUID
    - status: BookingStatus
    - confirmedAt: DateTime
}

enum BookingStatus {
    DRAFT
    PENDING
    IN_CONSULTATION
    PROPOSAL_SENT
    ACCEPTED
    CONTRACT_UPLOADED
    CONTRACT_APPROVED
    CONFIRMED
    CANCELLED
    COMPLETED
}

class BookingVersion <<Entity>> {
    - id: UUID
    - bookingId: UUID
    - versionNo: Integer
    - salesStaffProfileId: UUID
    - estimatedPrice: Decimal
    - depositAmount: Decimal
    - validUntil: Date
    - status: VersionStatus
}

class Contract <<Entity>> {
    - id: UUID
    - bookingId: UUID
    - fileId: UUID
    - contractNo: String
    - status: ContractStatus
    - uploadedBySalesProfileId: UUID
    - approvedByManagerProfileId: UUID
}

class OperationPlan <<Entity>> {
    - id: UUID
    - bookingId: UUID
    - preparedByOperatorProfileId: UUID
    - approvedByManagerProfileId: UUID
    - status: PlanStatus
    - frozenAt: DateTime
}

enum PlanStatus {
    DRAFT
    SUBMITTED
    APPROVED
    REVISION_REQUESTED
    LOCKED
}

class TourGroup <<Entity>> {
    - id: UUID
    - operationPlanId: UUID
    - name: String
    - guideProfileId: UUID
    - teacherProfileId: UUID
    - vehicleId: UUID
    - status: GroupStatus
}

BookingController --> BookingService
BookingVersionController --> BookingVersionService
ContractController --> ContractService
OperationPlanController --> OperationPlanService
BookingService --> BookingVersionService
OperationPlanService --> VehicleAssignmentService
OperationPlanService --> GuideAssignmentService
OperationPlanService --> PlanLockService

Booking .. BookingStatus
OperationPlan .. PlanStatus

Booking "1" --> "*" BookingVersion : has versions
Booking "1" --> "0..1" Contract
Booking "1" *-- "0..1" OperationPlan
OperationPlan "1" *-- "*" TourGroup

note right of Booking
  BR-117: Status chuyen tiep tuan tu.
  BR-118: Moi thay doi status duoc log.
  ADR-02: Booking + BookingVersion model.
  ADR-03: State machine (8 trang thai).
end note

note right of OperationPlan
  BR-30: Chi tao cho Booking CONFIRMED.
  BR-36: LOCKED -> thay doi can TM authz.
  BR-37: Phai duoc Tour Manager approve.
end note

note right of Contract
  BR-12: Chi Tour Manager duoc approve.
  ADR-04: Contract Approval Workflow.
end note

@enduml
```

### 3.2.2 Class Specifications

| Class                        | Responsibility                                                                                 |
| ---------------------------- | ---------------------------------------------------------------------------------------------- |
| `BookingService`           | Quản lý trạng thái Booking, claim booking, validate business rules (ADR-03).               |
| `BookingVersionService`    | Tạo và quản lý các phiên bản báo giá. Chỉ 1 version ACCEPTED tại một thời điểm. |
| `ContractService`          | Upload contract, submit for approval, enforce Tour Manager approval gate.                      |
| `OperationPlanService`     | Điều phối tạo/cập nhật operation plan, submit, approve, và lock.                        |
| `VehicleAssignmentService` | Validate vehicle capacity >= student count (BR-32). Kiểm tra availability.                    |
| `GuideAssignmentService`   | Assign guide, kiểm tra conflicts (BR-33).                                                     |
| `PlanLockService`          | Lock plan trước execution. Chặn mọi thay đổi sau khi LOCKED (BR-36).                     |

### 3.2.3 Create Booking Sequence Diagram

**Figure 3.6: Create Booking Request**

```plantuml
@startuml Booking_Create_Sequence
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

title MF02 - Create Booking Request (School Representative)

actor "School Rep" as SchoolRep
participant "BookingController" as C
participant "BookingService" as S
participant "TourPackageRepository" as PKG
participant "BookingRepository" as R
participant "NotificationService" as N
participant "AuditLogService" as Audit
database "PostgreSQL" as DB

SchoolRep -> C : POST /api/v1/bookings\n{packageId, desiredDate, studentCount, ...}
activate C

C -> S : createBooking(request, schoolRepId)
activate S

S -> PKG : findById(packageId)
PKG --> S : TourPackage

S -> R : save(Booking{status=PENDING})
R -> DB : INSERT INTO bookings
DB --> R : booking

S -> N : notifySalesTeam("New booking pending")
S -> Audit : record(schoolRepId, CREATE_BOOKING, bookingId)

S --> C : BookingResponse{bookingId, status=PENDING}
deactivate S

C --> SchoolRep : HTTP 201 {bookingId, status}
deactivate C

@enduml
```

### 3.2.4 Booking Status State Machine

**Figure 3.7: Booking Status State Machine (ADR-03)**

```plantuml
@startuml Booking_StateMachine
skinparam backgroundColor #FAFAFA
skinparam StateBackgroundColor #D5E8F0
skinparam StateBorderColor #2E75B6

title MF02 - Booking Status State Machine (ADR-03)

[*] --> DRAFT : SchoolRep/Sales creates

DRAFT --> PENDING : Submit
PENDING --> IN_CONSULTATION : Sales Staff claims (UC-SAL-03)
IN_CONSULTATION --> PROPOSAL_SENT : Sales sends proposal (UC-SAL-04)
PROPOSAL_SENT --> ACCEPTED : SchoolRep accepts (UC-SCH-04)
PROPOSAL_SENT --> IN_CONSULTATION : SchoolRep rejects -> revision
ACCEPTED --> CONTRACT_UPLOADED : Sales uploads contract (UC-SAL-05)
CONTRACT_UPLOADED --> CONTRACT_APPROVED : Tour Manager approves (UC-TM-07)
CONTRACT_UPLOADED --> ACCEPTED : Tour Manager rejects contract
CONTRACT_APPROVED --> CONFIRMED : System confirms\n(BR-30: OperationPlan can be created)
CONFIRMED --> COMPLETED : Tour completed
CONFIRMED --> CANCELLED : Cancel with reason
PENDING --> CANCELLED
IN_CONSULTATION --> CANCELLED
ACCEPTED --> CANCELLED

note right of CONFIRMED
  Operation Plan can only be created
  after Booking = CONFIRMED (BR-30).
end note

note right of CONTRACT_APPROVED
  ADR-04: Contract Approval Workflow.
  Only Tour Manager can approve (BR-12).
end note

@enduml
```

### 3.2.5 Create and Approve Operation Plan Sequence Diagram

**Figure 3.8: Create & Approve Operation Plan**

```plantuml
@startuml OperationPlan_Create_Sequence
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

title MF05 - Create Operation Plan & Tour Manager Approval

actor "Tour Operator\nStaff" as Operator
actor "Tour Manager" as Manager
participant "OperationPlanController" as C
participant "OperationPlanService" as S
participant "BookingRepository" as B
participant "VehicleAssignmentService" as VA
participant "GuideAssignmentService" as GA
participant "OperationPlanRepository" as R
participant "NotificationService" as N
database "PostgreSQL" as DB

== Step 1: Create Plan ==
Operator -> C : POST /api/v1/operation-plans\n{bookingId, itinerary, vehicles, guides, ...}
activate C
C -> S : createPlan(bookingId, request, operatorId)
activate S
S -> B : findConfirmedBooking(bookingId)
B --> S : Booking{status=CONFIRMED}
S -> VA : validateCapacity(vehicleIds, studentCount)
VA --> S : validated
S -> GA : checkGuideAvailability(guideIds, tourDate)
GA --> S : available
S -> R : save(OperationPlan{status=DRAFT})
R -> DB : INSERT
S -> N : notifyOperatorCreated(planId)
S --> C : PlanDetailResponse
deactivate S
C --> Operator : HTTP 201 {planId, status=DRAFT}
deactivate C

== Step 2: Submit for Approval ==
Operator -> C : PATCH /api/v1/operation-plans/{id}/submit
C -> S : submitForApproval(planId)
S -> R : update(status=SUBMITTED)
S -> N : notifyTourManager("Plan ready for review")
C --> Operator : HTTP 200

== Step 3: Tour Manager Approves ==
Manager -> C : PATCH /api/v1/operation-plans/{id}/approve
activate C
C -> S : approvePlan(planId, managerId)
activate S
S -> R : update(status=APPROVED, approvedBy=managerId)
S -> N : notifyOperator("Plan approved")
S -> N : notifySchoolRep("Tour plan confirmed")
S --> C : success
deactivate S
C --> Manager : HTTP 200
deactivate C

== Step 4: Lock Plan Before Execution ==
Operator -> C : PATCH /api/v1/operation-plans/{id}/lock
C -> S : lockPlan(planId, operatorId)
S -> S : guardAgainstLockedPlan (idempotent check)
S -> R : update(status=LOCKED, frozenAt=now())
C --> Operator : HTTP 200

@enduml
```

---

## 3.3 Roster and School-Managed Authorization

> **EDS Reference:** ERD §2.3 (`student_tour_authorizations`, `authorization_history`, `face_enrollments`)
>
> Thay thế dynamic parent consent. Nhà trường thu thập giấy tờ vật lý bên ngoài hệ thống. Hệ thống lưu trạng thái uỷ quyền đã xác nhận và dùng cho face attendance, media, livestream, individual tracker.

### 3.3.1 Class Diagram

**Figure 3.9: Roster and School-Managed Authorization Class Diagram**

```plantuml
@startuml MF03_04_RosterAuth
skinparam classAttributeIconSize 0
skinparam classFontSize 11
skinparam classBackgroundColor #FDF2F8
skinparam classBorderColor #884EA0
skinparam arrowColor #884EA0
skinparam linetype ortho
hide empty members

title MF03+MF04 - Roster & School-Managed Authorization

class RosterController <<Controller>> {
    + importRoster(schoolId: UUID, file: MultipartFile): ImportResult
    + listStudents(schoolId: UUID, filter: StudentFilter): Page<StudentSummary>
    + linkParent(studentId: UUID, req: ParentLinkRequest): void
}

class AuthorizationController <<Controller>> {
    + confirmAuthorization(req: ConfirmAuthzRequest): AuthzResponse
    + getAuthorizationStatus(tourParticipantId: UUID): AuthzStatus
    + getAuthorizationHistory(authorizationId: UUID): List<AuthzHistory>
}

class FaceEnrollmentController <<Controller>> {
    + startEnrollment(studentId: UUID): EnrollmentResponse
    + uploadSamples(enrollmentId: UUID, images: List<MultipartFile>): SampleResult
    + completeEnrollment(enrollmentId: UUID): void
}

class RosterImportService <<Service>> {
    - studentService: StudentService
    - tourParticipantService: TourParticipantService
    + parseAndImport(schoolId: UUID, file: File): ImportResult
    + validateRow(row: CsvRow): ValidationResult
    + createOrUpdateStudent(row: CsvRow, schoolId: UUID): Student
}

class StudentService <<Service>> {
    - studentRepository: StudentRepository
    - parentChildLinkRepository: ParentChildLinkRepository
    + createStudent(data: StudentData): Student
    + linkParent(studentId: UUID, parentProfileId: UUID, method: String): ParentChildLink
    + verifyParentLink(linkId: UUID): void
}

class TourParticipantService <<Service>> {
    - tourParticipantRepository: TourParticipantRepository
    + createParticipant(planId: UUID, studentId: UUID): TourParticipant
    + updateBoardingStatus(participantId: UUID, status: BoardingStatus): void
}

class AuthorizationService <<Service>> {
    - authorizationRepository: AuthorizationRepository
    - authorizationHistoryRepository: AuthorizationHistoryRepository
    - fileStorageService: FileStorageService
    - auditLogService: AuditLogService
    + confirmAuthorization(req: ConfirmAuthzRequest, actorId: UUID): TourAuthorization
    + isAllowed(tourParticipantId: UUID, type: AuthorizationType): Boolean
    + recordHistory(authorizationId: UUID, change: AuthzChange): void
}

class FaceEnrollmentService <<Service>> {
    - faceEnrollmentRepository: FaceEnrollmentRepository
    - compreFaceClient: CompreFaceClient
    - authorizationService: AuthorizationService
    + startEnrollment(studentId: UUID, actorId: UUID): FaceEnrollment
    + uploadSample(enrollmentId: UUID, image: File): FaceSample
    + completeEnrollment(enrollmentId: UUID): void
    + validateQualityScore(sample: FaceSample): Boolean
}

class Student <<Entity>> {
    - id: UUID
    - fullName: String
    - personalIdentifierHash: String
    - personalIdentifierLast4: String
    - schoolInternalCode: String
    - dateOfBirth: Date
    - gender: Gender
    - status: StudentStatus
}

class TourParticipant <<Entity>> {
    - id: UUID
    - operationPlanId: UUID
    - studentId: UUID
    - participantCode: String
    - participationStatus: ParticipationStatus
    - boardingStatus: BoardingStatus
}

class StudentTourAuthorization <<Entity>> {
    - id: UUID
    - tourParticipantId: UUID
    - participationAuthorized: Boolean
    - faceAttendanceAllowed: Boolean
    - mediaAllowed: Boolean
    - livestreamAllowed: Boolean
    - selectedTrackerAllowed: Boolean
    - confirmedByAccountId: UUID
    - confirmedAt: DateTime
    - evidenceFileId: UUID
    - status: AuthzStatus
}

enum AuthorizationType {
    FACE_ATTENDANCE
    MEDIA_VISIBILITY
    LIVESTREAM_ACCESS
    INDIVIDUAL_TRACKER
}

class AuthorizationHistory <<Entity>> {
    - id: UUID
    - authorizationId: UUID
    - changedByAccountId: UUID
    - previousStatus: AuthzStatus
    - newStatus: AuthzStatus
    - changeReason: String
    - changedAt: DateTime
}

class FaceEnrollment <<Entity>> {
    - id: UUID
    - studentId: UUID
    - createdByAccountId: UUID
    - status: FaceEnrollmentStatus
    - sampleCount: Integer
    - enrolledAt: DateTime
}

enum FaceEnrollmentStatus {
    NOT_ENROLLED
    ENROLLED
    EXPIRED
    REJECTED
}

RosterController --> RosterImportService
AuthorizationController --> AuthorizationService
FaceEnrollmentController --> FaceEnrollmentService
RosterImportService --> StudentService
RosterImportService --> TourParticipantService
FaceEnrollmentService --> AuthorizationService
AuthorizationService --> AuthorizationHistory : appends

Student "1" --> "*" TourParticipant
TourParticipant "1" --> "0..1" StudentTourAuthorization
StudentTourAuthorization "1" --> "*" AuthorizationHistory
Student "1" --> "0..1" FaceEnrollment
FaceEnrollment .. FaceEnrollmentStatus
StudentTourAuthorization .. AuthorizationType

note right of StudentTourAuthorization
  BR-23: Nha truong quan ly giay to.
  He thong chi luu trang thai da xac nhan.
  BR-24: Parent chi duoc VIEW status.
  BR-29: Records IMMUTABLE sau confirmed.
  Thay doi tao record moi + history log.
end note

note right of FaceEnrollment
  BR-25: Face attendance yeu cau
  face_attendance_allowed = true.
  BR-62: Images phai pass quality
  threshold truoc khi embedding.
end note

@enduml
```

### 3.3.2 Class Specifications

| Class                      | Responsibility                                                                                      |
| -------------------------- | --------------------------------------------------------------------------------------------------- |
| `RosterImportService`    | Parse CSV roster, validate dữ liệu, tạo/cập nhật Student records. Kiểm tra duplicate.         |
| `StudentService`         | CRUD student, link parent, verify parent-child relationship.                                        |
| `TourParticipantService` | Tạo tour-specific student participation records cho mỗi operation plan.                           |
| `AuthorizationService`   | Ghi nhận trạng thái uỷ quyền do nhà trường xác nhận. Records immutable sau khi confirmed. |
| `FaceEnrollmentService`  | Quản lý enrollment session, upload face samples, call CompreFace, validate quality score.         |

### 3.3.3 Confirm Paper Authorization Sequence Diagram

**Figure 3.10: Confirm School-Managed Paper Authorization**

```plantuml
@startuml Auth_ConfirmAuthorization
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

title MF04 - Confirm School-Managed Paper Authorization

actor "School Rep" as SchoolRep
participant "AuthorizationController" as C
participant "AuthorizationService" as S
participant "TourParticipantRepository" as TP
participant "AuthorizationRepository" as R
participant "AuthzHistoryRepository" as H
participant "FileStorageService" as FS
participant "AuditLogService" as Audit
participant "NotificationService" as N
database "PostgreSQL" as DB

SchoolRep -> C : POST /api/v1/authorizations/confirm\n{tourParticipantId, faceAttendanceAllowed,\n mediaAllowed, livestreamAllowed,\n selectedTrackerAllowed, evidenceFile?}
activate C

C -> S : confirmAuthorization(request, schoolRepId)
activate S

S -> TP : findById(tourParticipantId)
TP --> S : TourParticipant

alt Evidence file provided
    S -> FS : upload(evidenceFile) to S3
    FS --> S : FileResource{fileId}
end

S -> R : findByTourParticipantId(tourParticipantId)
R --> S : existing or null

alt First authorization
    S -> R : save(StudentTourAuthorization{new})
else Update (immutable policy - create new)
    S -> R : markOldAsSuperseded()
    S -> R : save(StudentTourAuthorization{new})
    S -> H : save(AuthorizationHistory{prev->new, reason, changedBy})
end

S -> Audit : record(schoolRepId, CONFIRM_AUTHORIZATION, participantId)
S -> N : notifyGuideAndTeacher(tourParticipantId, authzSummary)
S --> C : AuthzResponse{authorizationId, flags}
deactivate S

C --> SchoolRep : HTTP 200 {authorizationId}
deactivate C

@enduml
```

---

## 3.4 Vehicle Tracking and QR-based Device Replacement

> **EDS Reference:** ERD §2 (Figure 2.4: Vehicle and Selected Student Tracking ERD)
>
> Quản lý kho GPS/LBS device, gán thiết bị cho xe hoặc học sinh được chọn, tiếp nhận telemetry, thay thế thiết bị tại thực địa bằng QR scan.

### 3.4.1 Class Diagram

**Figure 3.11: Vehicle Tracking and QR Device Replacement Class Diagram**

```plantuml
@startuml MF07_Tracking
skinparam classAttributeIconSize 0
skinparam classFontSize 11
skinparam classBackgroundColor #F0FFF0
skinparam classBorderColor #1E8449
skinparam arrowColor #1E8449
skinparam linetype ortho
hide empty members

title MF07 - Vehicle Tracking & QR Device Replacement

class TrackerController <<Controller>> {
    + listDevices(filter: DeviceFilter): Page<DeviceSummary>
    + assignDevice(req: AssignDeviceRequest): AssignmentResponse
    + replaceDevice(req: ReplaceDeviceRequest): ReplacementResponse
    + getActiveAssignment(target: TrackingTarget): AssignmentDetail
    + resolveQrCode(qrCodeValue: String): DeviceResponse
}

class TelemetryController <<Controller>> {
    + ingestTelemetry(deviceCode: String, payload: TelemetryPayload): void
    + getLatestLocation(assignmentId: UUID): LocationResponse
    + getLocationHistory(assignmentId: UUID, from: DateTime, to: DateTime): List<Location>
}

class TrackingAlertController <<Controller>> {
    + listAlerts(planId: UUID): List<TrackingAlert>
    + resolveAlert(alertId: UUID, note: String): void
}

class DeviceRegistryService <<Service>> {
    - gpsDeviceRepository: GpsDeviceRepository
    + registerDevice(req: RegisterDeviceRequest): GpsDevice
    + updateDeviceStatus(deviceId: UUID, status: DeviceStatus): void
    + listAvailableDevices(): List<GpsDevice>
}

class QRDeviceService <<Service>> {
    - gpsDeviceRepository: GpsDeviceRepository
    + resolveByQrCode(qrCodeValue: String): GpsDevice
    + validateDeviceAvailable(device: GpsDevice): void
}

class TrackerAssignmentService <<Service>> {
    - trackerAssignmentRepository: TrackerAssignmentRepository
    - deviceReplacementLogRepository: DeviceReplacementLogRepository
    - authorizationService: AuthorizationService
    - notificationService: NotificationService
    - auditLogService: AuditLogService
    + assignToVehicle(deviceId: UUID, vehicleId: UUID, planId: UUID, actorId: UUID): TrackerAssignment
    + assignToStudent(deviceId: UUID, participantId: UUID, planId: UUID, reason: String): TrackerAssignment
    + replaceDevice(req: ReplaceDeviceRequest, actorId: UUID): DeviceReplacementLog
    + closeAssignment(assignmentId: UUID): void
}

class TelemetryService <<Service>> {
    - gpsDeviceRepository: GpsDeviceRepository
    - trackerAssignmentRepository: TrackerAssignmentRepository
    - telemetryRepository: TelemetryRepository
    - trackingAlertService: TrackingAlertService
    - realtimeGateway: RealtimeGateway
    + ingest(deviceCode: String, payload: TelemetryPayload): void
    + validateDevice(deviceCode: String): GpsDevice
    + publishLocationUpdate(assignment: TrackerAssignment, telemetry: TelemetryEvent): void
}

class TrackingAlertService <<Service>> {
    - trackingAlertRepository: TrackingAlertRepository
    - notificationService: NotificationService
    + evaluate(telemetry: TelemetryEvent, assignment: TrackerAssignment): void
    + generateBatteryAlert(assignment: TrackerAssignment, level: Integer): void
    + generateOfflineAlert(assignment: TrackerAssignment): void
}

class RealtimeGateway <<Component>> {
    + publishToWebSocket(topic: String, payload: Object): void
    + publishToParentChannel(parentId: UUID, payload: Object): void
}

class GpsDevice <<Entity>> {
    - id: UUID
    - deviceCode: String
    - qrCodeValue: String
    - imei: String
    - simNumber: String
    - deviceType: DeviceType
    - status: DeviceStatus
    - batteryLevel: Integer
    - lastSeenAt: DateTime
}

enum TargetType {
    VEHICLE
    SELECTED_STUDENT
}

class TrackerAssignment <<Entity>> {
    - id: UUID
    - deviceId: UUID
    - operationPlanId: UUID
    - targetType: TargetType
    - vehicleId: UUID
    - tourParticipantId: UUID
    - assignedByAccountId: UUID
    - reason: String
    - assignedAt: DateTime
    - unassignedAt: DateTime
    - status: AssignmentStatus
}

class DeviceReplacementLog <<Entity>> {
    - id: UUID
    - operationPlanId: UUID
    - targetAssignmentId: UUID
    - oldDeviceId: UUID
    - newDeviceId: UUID
    - replacedByAccountId: UUID
    - replacementReason: ReplacementReason
    - syncStatus: SyncStatus
    - replacedAt: DateTime
}

class TelemetryEvent <<Entity>> {
    - id: UUID
    - deviceId: UUID
    - assignmentId: UUID
    - latitude: Decimal
    - longitude: Decimal
    - accuracyMeters: Decimal
    - sourceType: SourceType
    - batteryLevel: Integer
    - recordedAt: DateTime
}

class TrackingAlert <<Entity>> {
    - id: UUID
    - assignmentId: UUID
    - alertType: AlertType
    - severity: Severity
    - message: String
    - status: AlertStatus
    - createdAt: DateTime
    - resolvedAt: DateTime
}

TrackerController --> TrackerAssignmentService
TrackerController --> QRDeviceService
TelemetryController --> TelemetryService
TrackingAlertController --> TrackingAlertService
TrackerAssignmentService --> QRDeviceService
TrackerAssignmentService --> DeviceRegistryService
TelemetryService --> TrackingAlertService
TelemetryService --> RealtimeGateway

GpsDevice "1" --> "*" TrackerAssignment
TrackerAssignment "1" *-- "*" TelemetryEvent
TrackerAssignment "1" --> "*" DeviceReplacementLog
TrackerAssignment "1" *-- "*" TrackingAlert
TrackerAssignment .. TargetType

note right of TrackerAssignment
  target_type chi la VEHICLE hoac
  SELECTED_STUDENT. Student group
  KHONG phai GPS tracking target.
  BR-28: Individual tracker can
  INDIVIDUAL_TRACKER authz + TM approval.
end note

note right of DeviceReplacementLog
  QR scan tren thiet bi du phong de
  thay the thiet bi cu trong thuc dia.
  sync_status theo doi offline sync.
end note

@enduml
```

### 3.4.2 Class Specifications

| Class                        | Responsibility                                                                                                                                          |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `DeviceRegistryService`    | Đăng ký và quản lý kho GPS/LBS device.                                                                                                            |
| `QRDeviceService`          | Resolve QR code sang GpsDevice hợp lệ, kiểm tra device AVAILABLE.                                                                                    |
| `TrackerAssignmentService` | Gán device cho VEHICLE hoặc SELECTED_STUDENT, thực hiện thay thế và log. Kiểm tra INDIVIDUAL_TRACKER authorization trước khi gán cho student. |
| `TelemetryService`         | Tiếp nhận telemetry, validate device, lưu TelemetryEvent, trigger alert evaluation, publish realtime update.                                         |
| `TrackingAlertService`     | Đánh giá battery level, offline timeout, geofence. Tạo alert và notify Tour Manager.                                                               |
| `RealtimeGateway`          | Publish location updates qua WebSocket đến Parent và Tour Manager.                                                                                   |

### 3.4.3 Replace Tracker by QR Scan Sequence Diagram

**Figure 3.12: Replace GPS Tracker by QR Scan (Field Operation)**

```plantuml
@startuml Tracking_QR_Replace
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

title MF07 - Replace GPS Tracker by QR Scan

actor "Tour Guide" as Guide
participant "Mobile App" as App
participant "TrackerController" as C
participant "QRDeviceService" as QR
participant "TrackerAssignmentService" as S
participant "GpsDeviceRepository" as D
participant "TrackerAssignmentRepository" as A
participant "DeviceReplacementLogRepository" as L
participant "NotificationService" as N
participant "AuditLogService" as Audit
database "PostgreSQL" as DB

Guide -> App : Scan QR on spare device
App -> C : POST /api/v1/trackers/replace\n{targetAssignmentId, qrCodeValue, replacementReason, note?}
activate C

C -> QR : resolveByQrCode(qrCodeValue)
activate QR
QR -> D : findByQrCodeValue(qrCodeValue)
D --> QR : GpsDevice
QR -> QR : validateDeviceAvailable(device)
QR --> C : GpsDevice{id, status=AVAILABLE}
deactivate QR

C -> S : replaceDevice(request, guideId)
activate S

S -> A : findActiveAssignment(targetAssignmentId)
A --> S : oldAssignment{deviceId=OLD, status=ACTIVE}

S -> A : update(oldAssignment.status=CLOSED, unassignedAt=now())
S -> A : save(TrackerAssignment{newDeviceId, ACTIVE})
S -> L : save(DeviceReplacementLog{oldDeviceId, newDeviceId, reason, guideId})
S -> D : update(oldDevice.status=AVAILABLE)
S -> D : update(newDevice.status=ASSIGNED)
S -> N : notifyTourManager("Device replaced", planId)
S -> Audit : record(guideId, REPLACE_TRACKER, replacementLogId)

S --> C : DeviceReplacementLog
deactivate S

C --> App : HTTP 200 {replacementLogId, newAssignmentId}
App --> Guide : Tracker replaced successfully

@enduml
```

### 3.4.4 Telemetry Ingestion Sequence Diagram

**Figure 3.13: Telemetry Ingestion & Realtime Publish**

```plantuml
@startuml Tracking_Telemetry_Ingestion
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

title MF07 - Telemetry Ingestion & Realtime Location Publish

participant "GPS/LBS Device" as Device
participant "TelemetryController" as C
participant "TelemetryService" as S
participant "GpsDeviceRepository" as D
participant "TrackerAssignmentRepository" as A
participant "TelemetryRepository" as T
participant "TrackingAlertService" as Alert
participant "RealtimeGateway" as RT
database "PostgreSQL" as DB
participant "WebSocket Clients" as WS

Device -> C : POST /api/v1/telemetry\n{deviceCode, lat, lng, accuracy, battery, signal, recordedAt}
activate C

C -> S : ingest(deviceCode, payload)
activate S

S -> D : findByDeviceCode(deviceCode)
D --> S : GpsDevice{id, status=ASSIGNED}

S -> A : findActiveAssignment(deviceId)
A --> S : TrackerAssignment{targetType, vehicleId/participantId}

S -> T : save(TelemetryEvent{deviceId, assignmentId, lat, lng, ...})
T -> DB : INSERT INTO telemetry_events

S -> Alert : evaluate(telemetry, assignment)
Alert -> Alert : check batteryLevel < 20% -> LOW_BATTERY alert
Alert -> Alert : check signalQuality < threshold -> LOW_SIGNAL alert

S -> RT : publishLocationUpdate(assignment, telemetry)
RT -> WS : broadcast to subscribed Tour Manager + Parents

S --> C : accepted
deactivate S

C --> Device : HTTP 200 OK
deactivate C

@enduml
```

---

## 3.5 Attendance and Field Execution

> **EDS Reference:** ERD §2 (Figure 2.3: Authorization, Attendance and Face Data ERD)
>
> Quản lý điểm danh (face recognition + thủ công), review và override kết quả, offline operation sync. Face attendance phụ thuộc vào authorization status.

### 3.5.1 Class Diagram

**Figure 3.14: Attendance and Field Execution Class Diagram**

```plantuml
@startuml MF06_Attendance
skinparam classAttributeIconSize 0
skinparam classFontSize 11
skinparam classBackgroundColor #FDFEFE
skinparam classBorderColor #5D6D7E
skinparam arrowColor #5D6D7E
skinparam linetype ortho
hide empty members

title MF06 - Attendance & Field Execution

class AttendanceController <<Controller>> {
    + createSession(req: CreateSessionRequest): SessionResponse
    + closeSession(sessionId: UUID): void
    + getSession(sessionId: UUID): SessionDetailResponse
    + manualMarkAttendance(sessionId: UUID, studentId: UUID, status: AttendanceStatus): void
    + overrideAttendance(recordId: UUID, req: OverrideRequest): void
}

class FaceAttendanceController <<Controller>> {
    + processFaceAttendance(sessionId: UUID, images: List<MultipartFile>): FaceAttendanceResult
    + confirmFaceSuggestions(sessionId: UUID, confirmations: List<Confirmation>): void
}

class OfflineController <<Controller>> {
    + syncOfflineOperations(operations: List<OfflineOp>): SyncResult
}

class AttendanceService <<Service>> {
    - sessionRepository: AttendanceSessionRepository
    - recordRepository: AttendanceRecordRepository
    - tourParticipantRepository: TourParticipantRepository
    - authzValidationService: AuthorizationValidationService
    - auditLogService: AuditLogService
    + createSession(planId: UUID, itineraryItemId: UUID, groupId: UUID, actorId: UUID): AttendanceSession
    + closeSession(sessionId: UUID, actorId: UUID): void
    + markPresent(sessionId: UUID, participantId: UUID, method: AttendanceMethod): AttendanceRecord
    + overrideRecord(recordId: UUID, newStatus: AttendanceStatus, reason: String, actorId: UUID): void
    + getSummary(sessionId: UUID): AttendanceSummary
}

class FaceRecognitionService <<Service>> {
    - faceEnrollmentRepository: FaceEnrollmentRepository
    - compreFaceClient: CompreFaceClient
    - authzValidationService: AuthorizationValidationService
    + processBatch(sessionId: UUID, images: List<File>): List<FaceMatchResult>
    + matchFace(image: File, allowedParticipants: List<TourParticipant>): FaceMatchResult
}

class AuthorizationValidationService <<Service>> {
    - authorizationRepository: AuthorizationRepository
    + checkFaceAttendanceAllowed(tourParticipantId: UUID): Boolean
    + checkMediaAllowed(tourParticipantId: UUID): Boolean
    + checkLivestreamAllowed(tourParticipantId: UUID): Boolean
    + filterAllowedParticipants(participantIds: List<UUID>, type: AuthorizationType): List<UUID>
}

class ManualOverrideService <<Service>> {
    - recordRepository: AttendanceRecordRepository
    - auditLogService: AuditLogService
    + override(recordId: UUID, newStatus: AttendanceStatus, reason: String, actorId: UUID): void
    + validateOverridePermission(actorId: UUID, record: AttendanceRecord): void
}

class OfflineSyncService <<Service>> {
    - offlineOperationRepository: OfflineOperationRepository
    - attendanceService: AttendanceService
    + syncBatch(operations: List<OfflineOp>, actorId: UUID): SyncResult
    + replayOperation(op: OfflineOp): void
    + handleConflict(op: OfflineOp, existing: AttendanceRecord): ConflictResolution
}

class AttendanceSession <<Entity>> {
    - id: UUID
    - operationPlanId: UUID
    - itineraryItemId: UUID
    - tourGroupId: UUID
    - checkpointName: String
    - sessionType: SessionType
    - createdByAccountId: UUID
    - createdAt: DateTime
    - closedAt: DateTime
}

enum SessionType {
    DEPARTURE
    ARRIVAL
    HEADCOUNT
    RETURN
}

class AttendanceRecord <<Entity>> {
    - id: UUID
    - sessionId: UUID
    - tourParticipantId: UUID
    - studentId: UUID
    - status: AttendanceStatus
    - method: AttendanceMethod
    - confidenceScore: Decimal
    - confirmedByAccountId: UUID
    - note: String
    - createdAt: DateTime
}

enum AttendanceStatus {
    PRESENT
    ABSENT
    UNKNOWN
    MANUAL_OVERRIDE
}

enum AttendanceMethod {
    FACE_RECOGNITION
    MANUAL
    OVERRIDE
}

class OfflineOperation <<Entity>> {
    - id: UUID
    - actorAccountId: UUID
    - operationPlanId: UUID
    - operationType: OperationType
    - payloadJson: String
    - syncStatus: SyncStatus
    - createdAt: DateTime
    - syncedAt: DateTime
}

AttendanceController --> AttendanceService
FaceAttendanceController --> FaceRecognitionService
FaceAttendanceController --> AttendanceService
OfflineController --> OfflineSyncService
AttendanceService --> AuthorizationValidationService
AttendanceService --> ManualOverrideService
FaceRecognitionService --> AuthorizationValidationService

AttendanceSession "1" *-- "*" AttendanceRecord
AttendanceRecord .. AttendanceStatus
AttendanceRecord .. AttendanceMethod

note right of AttendanceService
  BR-25: Face attendance yeu cau
  face_attendance_allowed = true.
  BR-50: Teacher xac nhan sau khi
  xem ket qua face recognition.
  BR-51: Manual override can ly do
  va duoc AuditLog.
end note

note right of FaceRecognitionService
  Goi CompreFace API.
  Chi match voi enrolled students
  CO face_attendance_allowed = true.
  Ket qua la goi y - Teacher confirm.
end note

@enduml
```

### 3.5.2 Class Specifications

| Class                              | Responsibility                                                                                 |
| ---------------------------------- | ---------------------------------------------------------------------------------------------- |
| `AttendanceService`              | Tạo session, đóng session, lưu attendance records (manual + face), tính summary.          |
| `FaceRecognitionService`         | Gọi CompreFace, filter học sinh được phép, trả kết quả gợi ý với confidence score. |
| `AuthorizationValidationService` | Kiểm tra trạng thái authorization cho từng loại: face, media, livestream, tracker.        |
| `ManualOverrideService`          | Xử lý manual correction với lý do và audit log.                                           |
| `OfflineSyncService`             | Replay offline operations, resolve conflicts, mark synced.                                     |

### 3.5.3 Face Attendance Sequence Diagram

**Figure 3.15: Face Attendance — Happy Path**

```plantuml
@startuml Attendance_Face_Sequence
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

title MF06 - Face Attendance (Happy Path)

actor Teacher
participant "Mobile App" as App
participant "FaceAttendanceController" as C
participant "FaceRecognitionService" as FR
participant "AuthzValidationService" as AV
participant "CompreFace Client" as CF
participant "AttendanceService" as S
participant "AttendanceRepository" as R
participant "AuditLogService" as Audit
database "PostgreSQL" as DB

Teacher -> App : Start face attendance session
App -> C : POST /api/v1/attendance/sessions\n{planId, itineraryItemId, groupId}
C -> S : createSession(request, teacherId)
S -> R : save(AttendanceSession{status=OPEN})
C --> App : {sessionId}

Teacher -> App : Capture group photo
App -> C : POST /api/v1/attendance/sessions/{id}/face\n{images: [file1, file2, ...]}
activate C

C -> FR : processBatch(sessionId, images)
activate FR

FR -> AV : filterAllowedParticipants(groupParticipantIds, FACE_ATTENDANCE)
AV --> FR : allowedParticipantIds (only face_attendance_allowed=true)

loop for each image
    FR -> CF : POST /api/v1/recognize {image, subjectIds}
    CF --> FR : {subject: studentId, similarity: 0.95}
end

FR --> C : List<FaceMatchResult>\n[{studentId, confidence, suggested=PRESENT}]
deactivate FR

C --> App : HTTP 200 {suggestions: [{studentId, fullName, confidence}]}

== Teacher Reviews & Confirms ==
Teacher -> App : Confirm/reject each suggestion
App -> C : POST /api/v1/attendance/sessions/{id}/face/confirm\n{confirmations: [{recordId, actualStatus}]}
activate C
C -> S : confirmFaceSuggestions(sessionId, confirmations)
loop for each confirmation
    S -> R : save(AttendanceRecord{status, method=FACE_RECOGNITION})
    R -> DB : INSERT INTO attendance_records
end
S -> Audit : record(teacherId, FACE_ATTENDANCE_CONFIRMED, sessionId)
S --> C : AttendanceSummary
deactivate C
C --> App : HTTP 200 {summary: {present: 28, absent: 2}}
App --> Teacher : Attendance recorded

@enduml
```

### 3.5.4 Manual Override Sequence Diagram

**Figure 3.16: Manual Attendance Override**

```plantuml
@startuml Attendance_Override_Sequence
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

title MF06 - Manual Attendance Override

actor Teacher
participant "AttendanceController" as C
participant "ManualOverrideService" as MO
participant "AttendanceRecordRepository" as R
participant "AuditLogService" as Audit
database "PostgreSQL" as DB

Teacher -> C : PATCH /api/v1/attendance/records/{id}/override\n{newStatus: PRESENT,\n reason: "Student present, face angle blocked"}
activate C

C -> MO : override(recordId, PRESENT, reason, teacherId)
activate MO

MO -> MO : validateOverridePermission(teacherId, record)
note right: Only Teacher of group or Tour Guide

MO -> R : findById(recordId)
R --> MO : AttendanceRecord{status=UNKNOWN}

MO -> R : update(status=MANUAL_OVERRIDE, confirmedBy=teacherId)
R -> DB : UPDATE attendance_records

MO -> Audit : record(teacherId, ATTENDANCE_OVERRIDE, recordId,\n{from: UNKNOWN, to: PRESENT, reason})

MO --> C : updated record
deactivate MO

C --> Teacher : HTTP 200 {status: MANUAL_OVERRIDE}
deactivate C

@enduml
```

---

## 3.6 Media, Livestream, Incident and Notification

> **EDS Reference:** [`04-Implement/KTBMS-MEDIA-IMP-001_Media_LiveStream_Workflow.md`](../04-Implement/KTBMS-MEDIA-IMP-001_Media_LiveStream_Workflow.md), ERD §2 (Figure 2.5)
>
> Quản lý media upload và moderation, livestream session, incident reporting, escalation, missing student support, và notification delivery. Visibility kiểm soát theo role, linked child, tour assignment, và authorization records.

### 3.6.1 Class Diagram

**Figure 3.17: Media, Livestream, Incident and Notification Class Diagram**

```plantuml
@startuml MF06_07_MediaIncident
skinparam classAttributeIconSize 0
skinparam classFontSize 11
skinparam classBackgroundColor #FFF8E7
skinparam classBorderColor #D4AC0D
skinparam arrowColor #D4AC0D
skinparam linetype ortho
hide empty members

title MF06+MF07 - Media, Livestream, Incident & Notification

class MediaController <<Controller>> {
    + uploadMedia(planId: UUID, groupId: UUID, file: MultipartFile): MediaResponse
    + listMedia(planId: UUID, filter: MediaFilter): Page<MediaItem>
    + listVisibleMediaForParent(planId: UUID): List<MediaItem>
    + tagStudent(mediaId: UUID, participantId: UUID): void
    + approveMedia(mediaId: UUID): void
    + rejectMedia(mediaId: UUID, reason: String): void
}

class LivestreamController <<Controller>> {
    + startSession(planId: UUID, groupId: UUID): LivestreamSessionResponse
    + endSession(sessionId: UUID): void
    + getToken(sessionId: UUID, viewerId: UUID): LivekitTokenResponse
}

class IncidentController <<Controller>> {
    + reportIncident(req: IncidentRequest): IncidentResponse
    + updateIncident(incidentId: UUID, note: String): void
    + resolveIncident(incidentId: UUID, resolution: String): void
    + reportMissingStudent(studentId: UUID, planId: UUID): MissingStudentResponse
}

class NotificationController <<Controller>> {
    + getMyNotifications(): List<NotificationSummary>
    + markAsRead(notificationId: UUID): void
}

class MediaService <<Service>> {
    - mediaRepository: MediaRepository
    - fileStorageService: FileStorageService
    - authzValidationService: AuthorizationValidationService
    - parentChildLinkRepository: ParentChildLinkRepository
    - notificationService: NotificationService
    + uploadMedia(planId: UUID, groupId: UUID, file: File, actorId: UUID): MediaItem
    + listVisibleForParent(parentId: UUID, planId: UUID): List<MediaItem>
    + tagStudent(mediaId: UUID, participantId: UUID, actorId: UUID): void
    + reviewMedia(mediaId: UUID, approved: Boolean, reason: String): void
}

class LivestreamService <<Service>> {
    - sessionRepository: LivestreamSessionRepository
    - liveKitClient: LiveKitClient
    - authzValidationService: AuthorizationValidationService
    + startSession(planId: UUID, groupId: UUID, guideId: UUID): LivestreamSession
    + endSession(sessionId: UUID): void
    + generateViewerToken(sessionId: UUID, viewerId: UUID): String
    + checkViewerAccess(sessionId: UUID, parentId: UUID): Boolean
}

class IncidentService <<Service>> {
    - incidentRepository: IncidentRepository
    - incidentUpdateRepository: IncidentUpdateRepository
    - attendanceService: AttendanceService
    - telemetryService: TelemetryService
    - notificationService: NotificationService
    - auditLogService: AuditLogService
    + createIncident(req: IncidentRequest, reporterId: UUID): Incident
    + updateIncident(incidentId: UUID, note: String, actorId: UUID): IncidentUpdate
    + resolveIncident(incidentId: UUID, resolution: String): void
    + handleMissingStudent(studentId: UUID, planId: UUID): MissingStudentContext
}

class NotificationService <<Service>> {
    - notificationRepository: NotificationRepository
    - recipientRepository: NotificationRecipientRepository
    - templateRepository: NotificationTemplateRepository
    - fcmClient: FCMClient
    - emailClient: EmailClient
    + send(type: NotificationType, recipients: List<UUID>, payload: Map): void
    + sendWithPriority(notification: Notification, priority: Priority): void
    + markDelivered(notificationId: UUID, accountId: UUID): void
    + retry(recipientId: UUID): void
}

class MediaItem <<Entity>> {
    - id: UUID
    - operationPlanId: UUID
    - tourGroupId: UUID
    - uploadedByAccountId: UUID
    - fileUrl: String
    - mediaType: MediaType
    - visibilityStatus: VisibilityStatus
    - reviewStatus: ReviewStatus
    - createdAt: DateTime
}

enum ReviewStatus {
    PENDING_REVIEW
    APPROVED
    REJECTED
}

class MediaStudentTag <<Entity>> {
    - id: UUID
    - mediaItemId: UUID
    - tourParticipantId: UUID
    - tagStatus: TagStatus
    - taggedByAccountId: UUID
}

class LivestreamSession <<Entity>> {
    - id: UUID
    - operationPlanId: UUID
    - tourGroupId: UUID
    - startedByAccountId: UUID
    - livekitRoomId: String
    - status: SessionStatus
    - startedAt: DateTime
    - endedAt: DateTime
    - recordingUrl: String
}

class Incident <<Entity>> {
    - id: UUID
    - operationPlanId: UUID
    - tourGroupId: UUID
    - tourParticipantId: UUID
    - reportedByAccountId: UUID
    - severity: Severity
    - incidentType: IncidentType
    - description: String
    - status: IncidentStatus
}

enum IncidentType {
    MEDICAL
    MISSING_STUDENT
    ACCIDENT
    BEHAVIORAL
    OTHER
}

enum Severity {
    LOW
    MEDIUM
    HIGH
    CRITICAL
}

class Notification <<Entity>> {
    - id: UUID
    - type: NotificationType
    - title: String
    - content: String
    - priority: Priority
    - createdAt: DateTime
}

class NotificationRecipient <<Entity>> {
    - id: UUID
    - notificationId: UUID
    - recipientAccountId: UUID
    - channel: NotificationChannel
    - deliveryStatus: DeliveryStatus
    - readAt: DateTime
    - sentAt: DateTime
}

MediaController --> MediaService
LivestreamController --> LivestreamService
IncidentController --> IncidentService
NotificationController --> NotificationService
MediaService --> NotificationService
LivestreamService --> NotificationService
IncidentService --> NotificationService
IncidentService --> AttendanceService
IncidentService --> TelemetryService

MediaItem "1" --> "*" MediaStudentTag
Notification "1" *-- "*" NotificationRecipient
Incident .. IncidentType
Incident .. Severity
MediaItem .. ReviewStatus

note right of MediaService
  BR-26: Media chi visible sau approval
  VA parent co media_allowed = true
  cho linked child.
  BR-27: Livestream yeu cau
  livestream_allowed = true.
end note

note right of IncidentService
  MISSING_STUDENT: Combine latest
  attendance + last vehicle location
  + selected tracker data (if any).
  Notify TM + Teacher + SchoolRep.
end note

note right of NotificationService
  Critical alerts: priority HIGH/CRITICAL.
  Per-recipient delivery tracked in
  notification_recipients.
  Fallback: email neu push fail.
end note

@enduml
```

### 3.6.2 Class Specifications

| Class                   | Responsibility                                                                                                                             |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| `MediaService`        | Upload media, kiểm tra visibility theo authorization, moderation. Parent chỉ thấy media của con đã approved với media_allowed=true. |
| `LivestreamService`   | Tạo LiveKit room, generate viewer token, kiểm tra livestream_allowed authorization.                                                      |
| `IncidentService`     | Báo cáo sự cố, update timeline, escalate, resolve. Hỗ trợ missing student tổng hợp attendance + tracking data.                     |
| `NotificationService` | Gửi push (FCM) + email, track per-recipient delivery status, retry logic.                                                                 |

### 3.6.3 Incident Reporting and Escalation Sequence Diagram

**Figure 3.18: Incident Reporting & Escalation — Missing Student**

```plantuml
@startuml Incident_Report_Sequence
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

title MF06 - Incident: Missing Student Reporting & Escalation

actor "Tour Guide" as Guide
participant "Mobile App" as App
participant "IncidentController" as C
participant "IncidentService" as IS
participant "AttendanceService" as AS
participant "TelemetryService" as TS
participant "IncidentRepository" as R
participant "NotificationService" as N
participant "AuditLogService" as Audit
database "PostgreSQL" as DB

Guide -> App : Report missing student
App -> C : POST /api/v1/incidents/missing-student\n{studentId, planId, groupId, description}
activate C

C -> IS : handleMissingStudent(studentId, planId, guideId)
activate IS

IS -> AS : getLatestAttendanceStatus(studentId, planId)
AS --> IS : AttendanceSummary{status, lastChecked}

IS -> TS : getLastKnownVehicleLocation(groupId)
TS --> IS : TelemetryEvent{lat, lng, recordedAt}

IS -> TS : getSelectedStudentTrackerLocation(studentId)
TS --> IS : Optional<TelemetryEvent> (if tracker assigned)

IS -> R : save(Incident{\n  type=MISSING_STUDENT, severity=CRITICAL,\n  status=ESCALATED,\n  context: {attendance, vehicleLocation, trackerLocation}\n})
R -> DB : INSERT INTO incidents

IS -> N : sendUrgent([tourManagerId, teacherId, schoolRepId],\n"MISSING_STUDENT_ALERT", {student, location, plan})
note right: Priority = CRITICAL\nChannel = PUSH + EMAIL\nAll notified simultaneously

IS -> Audit : record(guideId, REPORT_MISSING_STUDENT, incidentId)
IS --> C : MissingStudentContext{incidentId, lastKnownLocation}
deactivate IS

C --> App : HTTP 201 {incidentId, severity=CRITICAL}
App --> Guide : Incident reported. Tour Manager notified.
deactivate C

@enduml
```

### 3.6.4 Media Visibility Validation Sequence Diagram

**Figure 3.19: Media Upload & Parent Visibility Validation**

```plantuml
@startuml Media_Visibility_Sequence
skinparam sequenceArrowThickness 2
skinparam roundcorner 10
skinparam backgroundColor #FAFAFA

title MF07 - Media Upload & Parent Visibility Validation

actor "Tour Guide" as Guide
actor Parent
participant "MediaController" as C
participant "MediaService" as S
participant "FileStorageService" as FS
participant "AuthzValidationService" as AV
participant "ParentChildLinkRepository" as PCL
participant "MediaRepository" as R
database "PostgreSQL" as DB
database "Cloudinary/S3" as Storage

== Upload (Tour Guide) ==
Guide -> C : POST /api/v1/media\n{planId, groupId, file, mediaType}
activate C
C -> S : uploadMedia(planId, groupId, file, guideId)
S -> FS : upload(file) to Cloudinary/S3
FS -> Storage : store
Storage --> FS : fileUrl
S -> R : save(MediaItem{fileUrl, reviewStatus=PENDING_REVIEW, visibilityStatus=PRIVATE})
R -> DB : INSERT INTO media_items
C --> Guide : HTTP 201 {mediaId, status=PENDING_REVIEW}
deactivate C

== Review (Tour Manager) ==
C -> S : approveMedia(mediaId, managerId)
S -> R : update(reviewStatus=APPROVED, visibilityStatus=PUBLIC)

== Parent Views Media ==
Parent -> C : GET /api/v1/media/timeline?planId=...\n(JWT: parent role)
activate C
C -> S : listVisibleForParent(parentId, planId)
activate S

S -> PCL : findLinkedStudents(parentId)
PCL --> S : [studentA_id, studentB_id]

S -> AV : filterAllowedParticipants(participants, MEDIA_VISIBILITY)
note right: Filter: media_allowed = true\nin student_tour_authorizations
AV --> S : allowedParticipantIds

S -> R : findApprovedMediaForParticipants(planId, allowedParticipantIds)
note right: JOIN media_student_tags\nWHERE tour_participant_id IN allowed\nAND review_status = 'APPROVED'
R --> S : List<MediaItem>

S --> C : visible media only
deactivate S
C --> Parent : HTTP 200 {media: [{id, fileUrl, mediaType, createdAt}]}
deactivate C

@enduml
```

### 3.6.5 Design Notes

| Area                              | Design Note                                                                                                                                                                       |
| --------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Media evidence**          | Ảnh, video, snapshot điểm danh và tracking references được lưu vào`file_resources` và linked với incident records.                                                   |
| **Missing student support** | Hệ thống tổng hợp: (1) trạng thái điểm danh gần nhất, (2) vị trí xe cuối cùng, (3) dữ liệu selected tracker nếu có. Notify đồng thời với priority CRITICAL. |
| **Media visibility**        | Media chỉ visible sau khi APPROVED và chỉ cho parent có linked child với`media_allowed = true`.                                                                            |
| **Livestream access**       | Viewer token sinh bởi backend. Parent xem được nếu có`livestream_allowed = true` cho linked child.                                                                        |
| **Notification fallback**   | Critical alerts: push FCM + email đồng thời. Per-recipient delivery state lưu trong`notification_recipients`. Retry nếu push fail.                                         |
| **Offline operation**       | Attendance records tạo offline trên Mobile App, sync khi có connectivity qua`offline_operations` table.                                                                      |

---

## 3.7 Summary — Feature-to-Module Mapping

|  No | Feature                                    | Module (MF) | Key Classes                                                                                                            | Key Sequences                                                |
| --: | ------------------------------------------ | ----------- | ---------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------ |
| 3.1 | Authentication & Account Management        | MF01        | `AuthService`, `RegistrationService`, `OtpService`, `JwtTokenProvider`                                         | Login, School Rep Registration, Registration State Machine   |
| 3.2 | School Booking & Operation Planning        | MF02, MF05  | `BookingService`, `BookingVersionService`, `ContractService`, `OperationPlanService`, `PlanLockService`      | Create Booking, Booking State Machine, Create & Approve Plan |
| 3.3 | Roster & School-Managed Authorization      | MF03, MF04  | `RosterImportService`, `AuthorizationService`, `FaceEnrollmentService`                                           | Confirm Authorization                                        |
| 3.4 | Vehicle Tracking & QR Device Replacement   | MF07        | `TrackerAssignmentService`, `QRDeviceService`, `TelemetryService`, `TrackingAlertService`, `RealtimeGateway` | QR Replace, Telemetry Ingestion                              |
| 3.5 | Attendance & Field Execution               | MF06        | `AttendanceService`, `FaceRecognitionService`, `AuthorizationValidationService`, `ManualOverrideService`       | Face Attendance, Manual Override                             |
| 3.6 | Media, Livestream, Incident & Notification | MF06, MF07  | `MediaService`, `LivestreamService`, `IncidentService`, `NotificationService`                                  | Missing Student Incident, Media Visibility                   |
