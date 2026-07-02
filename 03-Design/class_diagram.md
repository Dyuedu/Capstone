# Class Diagram — VentourKids (KTBMS)

**Project:** VentourKids – Kids' Tour Booking and Monitoring System
**Project Code:** KTBMS | **Group:** SEP490-G70
**Version:** 2.0 | **Date:** 26/06/2026
**Standard:** UML 2.5.1 — PlantUML
**Source:** Report 1 – Project Introduction (Rev.), Report 3 – SRS

---

## PlantUML Notation Guide (UML 2.5.1)

| PlantUML Syntax     | Relationship Type                      | Meaning                            |
| :------------------ | :------------------------------------- | :--------------------------------- |
| `A --> B`         | **Association**                  | A uses or references B             |
| `A o-- B`         | **Aggregation**                  | A has B; B can exist without A     |
| `A *-- B`         | **Composition**                  | A owns B; B cannot exist without A |
| `A <\|-- B`        | **Generalization**               | B extends A (B is-a A)             |
| `A <\|.. B`        | **Realization**                  | B implements interface A           |
| `A ..> B`         | **Dependency**                   | A temporarily uses B               |
| `A "1" --> "*" B` | Association with**Multiplicity** |                                    |

---

## Table of Contents

1. [Overview — Full System Class Diagram](#1-overview--full-system-class-diagram)
2. [Sub-Diagram 1 — Identity &amp; Access Management (MF01)](#2-sub-diagram-1--identity--access-management-mf01)
3. [Sub-Diagram 2 — Sales, Booking &amp; Contract Management (MF02)](#3-sub-diagram-2--sales-booking--contract-management-mf02)
4. [Sub-Diagram 3 — Student, Parent &amp; School Management (MF03)](#4-sub-diagram-3--student-parent--school-management-mf03)
5. [Sub-Diagram 4 — Document &amp; Authorization Record Management (MF04)](#5-sub-diagram-4--document--authorization-record-management-mf04)
6. [Sub-Diagram 5 — Tour Operations &amp; Resource Management (MF05)](#6-sub-diagram-5--tour-operations--resource-management-mf05)
7. [Sub-Diagram 6 — Attendance &amp; Safety Management (MF06)](#7-sub-diagram-6--attendance--safety-management-mf06)
8. [Sub-Diagram 7 — Tracking, Communication &amp; Parent Visibility (MF07)](#8-sub-diagram-7--tracking-communication--parent-visibility-mf07)
9. [Sub-Diagram 8 — Reporting, Governance &amp; Platform Services (MF08)](#9-sub-diagram-8--reporting-governance--platform-services-mf08)

---

## 1. Overview — Full System Class Diagram

> Diagram tổng thể toàn hệ thống, thể hiện các class chính và mối quan hệ liên module. Chi tiết attribute/method được trình bày trong từng sub-diagram.

```plantuml
@startuml KTBMS_Overview
skinparam classAttributeIconSize 0
skinparam classFontSize 13
skinparam classFontStyle bold
skinparam classBackgroundColor #F0F8FF
skinparam classBorderColor #2C6EAB
skinparam arrowColor #2C6EAB
skinparam packageBackgroundColor #EFF7FF
skinparam packageBorderColor #4A90D9
skinparam linetype ortho
hide empty members

title VentourKids (KTBMS) — System Overview Class Diagram (UML 2.5.1)

'==================== MF01: IAM ====================
package "MF01 · Identity & Access Management" #EBF5FB {
    class User
    class Role
    class Permission
    class UserRole
    class AuditLog
    class Session
}

'==================== MF02: Sales & Booking ====================
package "MF02 · Sales, Booking & Contract" #EBF5EB {
    class School
    class BookingRequest
    class Proposal
    class Contract
    class TourInstance
    class TourPackage
    class Invoice
    class Payment
}

'==================== MF03: Student & People ====================
package "MF03 · Student, Parent & School" #FEF9E7 {
    class Student
    class Parent
    class ParentChildLink
    class Teacher
    class SchoolRepresentative
    class Class
    class StudentMedical
}

'==================== MF04: Authorization ====================
package "MF04 · Document & Authorization" #FDF2F8 {
    class AuthorizationRecord
    class FaceEnrollment
    class ParticipationDocument
}

'==================== MF05: Operations ====================
package "MF05 · Tour Operations & Resources" #F9EBEA {
    class OperationPlan
    class Itinerary
    class Checkpoint
    class Destination
    class VehicleAssignment
    class Vehicle
    class TransportProvider
    class GuideAssignment
    class OperationChecklist
}

'==================== MF06: Attendance & Safety ====================
package "MF06 · Attendance & Safety" #FDFEFE {
    class AttendanceSession
    class AttendanceRecord
    class IncidentReport
    class IncidentEvidence
    class MissingStudentEscalation
    class OfflineOperation
}

'==================== MF07: Tracking & Media ====================
package "MF07 · Tracking, Communication & Parent" #F0FFF0 {
    class TrackerDevice
    class TrackerAssignment
    class TelemetryRecord
    class MediaItem
    class LivestreamSession
    class Notification
    class NotificationPolicy
}

'==================== MF08: Governance ====================
package "MF08 · Reporting & Governance" #FFF8F0 {
    class OperationReport
    class TourFeedback
    class AIConversation
    class DataRetentionPolicy
    class SystemConfiguration
}

'==================== ROLE GENERALIZATION ====================
User <|-- Parent
User <|-- Teacher
User <|-- SchoolRepresentative
User <|-- TourGuide
User <|-- TourManager
User <|-- TourOperatorStaff
User <|-- Admin

class TourGuide
class TourManager
class TourOperatorStaff
class Admin

'==================== IAM RELATIONSHIPS ====================
User "1" --> "*" UserRole
Role "1" --> "*" UserRole
Role *-- "*" Permission
User "1" *-- "*" Session
User "1" --> "*" AuditLog

'==================== BOOKING FLOW ====================
School "1" --> "*" BookingRequest
BookingRequest "1" *-- "*" BookingStatusHistory
class BookingStatusHistory
BookingRequest "1" --> "0..1" Proposal
BookingRequest "1" --> "0..1" Contract
BookingRequest "1" --> "0..1" TourInstance
TourPackage "1" --> "*" BookingRequest
TourInstance "1" --> "0..1" Invoice
Invoice "1" *-- "*" Payment

'==================== PEOPLE & SCHOOL ====================
Student "1" --> "1" School
Student "1" --> "1" Class
Class "*" --> "1" School
Student "1" *-- "0..1" StudentMedical
Student "1" --> "0..2" ParentChildLink
Parent "1" --> "*" ParentChildLink
Teacher "*" --> "1" School
SchoolRepresentative "1" --> "1" School

'==================== AUTHORIZATION ====================
Student "1" --> "*" AuthorizationRecord
Student "1" --> "0..1" FaceEnrollment
Student "1" --> "*" ParticipationDocument
TourInstance "1" --> "*" AuthorizationRecord
TourInstance "1" --> "*" ParticipationDocument

'==================== OPERATIONS ====================
TourInstance "1" *-- "1" OperationPlan
OperationPlan "1" *-- "1" Itinerary
Itinerary "1" *-- "1..*" Checkpoint
Checkpoint "*" --> "1" Destination
OperationPlan "1" *-- "1..*" VehicleAssignment
VehicleAssignment "*" --> "1" Vehicle
Vehicle "*" --> "1" TransportProvider
OperationPlan "1" *-- "1..*" GuideAssignment
GuideAssignment "*" --> "1" TourGuide
OperationPlan "1" *-- "*" OperationChecklist

'==================== ATTENDANCE & SAFETY ====================
Checkpoint "1" --> "*" AttendanceSession
AttendanceSession "1" *-- "*" AttendanceRecord
AttendanceRecord "*" --> "1" Student
TourInstance "1" --> "*" IncidentReport
IncidentReport "1" *-- "*" IncidentEvidence
IncidentReport "1" --> "0..1" MissingStudentEscalation
MissingStudentEscalation "*" --> "1" Student

'==================== TRACKING & MEDIA ====================
TrackerDevice "1" --> "*" TrackerAssignment
TrackerDevice "1" *-- "*" TelemetryRecord
TourInstance "1" --> "*" MediaItem
TourInstance "1" --> "*" LivestreamSession
TourInstance "1" --> "*" Notification
NotificationPolicy ..> Notification : governs

'==================== REPORTING ====================
TourInstance "1" --> "0..1" OperationReport
TourInstance "1" --> "0..1" TourFeedback
User "1" --> "*" AIConversation
DataRetentionPolicy ..> MediaItem : governs
DataRetentionPolicy ..> TelemetryRecord : governs
DataRetentionPolicy ..> AuditLog : governs
DataRetentionPolicy ..> LivestreamSession : governs

@enduml
```

---

## 2. Sub-Diagram 1 — Identity & Access Management (MF01)

> Quản lý xác thực, phân quyền, phiên làm việc và audit log. Là nền tảng bảo mật xuyên suốt hệ thống.

```plantuml
@startuml MF01_IAM
skinparam classAttributeIconSize 0
skinparam classFontSize 12
skinparam classBackgroundColor #EBF5FB
skinparam classBorderColor #2C6EAB
skinparam arrowColor #2C6EAB
skinparam linetype ortho
hide empty members

title MF01 — Identity & Access Management (UML 2.5.1)

'==================== CLASSES ====================

class User {
    - userId : String {id}
    - email : String
    - passwordHash : String
    - phoneNumber : String
    - status : UserStatus
    - createdAt : DateTime
    - lastLoginAt : DateTime
    + login() : Boolean
    + logout() : void
    + resetPassword(otp: String) : void
    + requestAnonymization() : void
}

enum UserStatus {
    ACTIVE
    LOCKED
    DEACTIVATED
    PENDING_VERIFICATION
}

class Role {
    - roleId : String {id}
    - roleName : String
    - description : String
    + assignPermission(p: Permission) : void
    + revokePermission(p: Permission) : void
}

class Permission {
    - permissionId : String {id}
    - featureCode : String
    - action : String
    - scope : String
}

class UserRole {
    - userId : String
    - roleId : String
    - assignedAt : DateTime
    - assignedBy : String
}

class Session {
    - sessionId : String {id}
    - userId : String
    - tokenHash : String
    - expiresAt : DateTime
    - deviceInfo : String
    - isActive : Boolean
    + invalidate() : void
    + refresh() : Boolean
}

class AuditLog {
    - logId : String {id}
    - actorId : String
    - action : String
    - targetEntity : String
    - targetId : String
    - changedFields : JsonObject
    - timestamp : DateTime
    - ipAddress : String
}

'-- Role specializations --
class Parent extends User
class Teacher extends User
class SchoolRepresentative extends User
class TourGuide extends User
class TourManager extends User
class TourOperatorStaff extends User
class Admin extends User

User <|-- Parent
User <|-- Teacher
User <|-- SchoolRepresentative
User <|-- TourGuide
User <|-- TourManager
User <|-- TourOperatorStaff
User <|-- Admin

'==================== RELATIONSHIPS ====================
User "1" --> "*" UserRole       : is assigned
Role  "1" --> "*" UserRole      : defines
Role  "1" *-- "*" Permission    : contains
User  "1" *-- "*" Session       : has active
User  "1" --> "*" AuditLog      : generates
User  ..  UserStatus            : has status

note right of User
  BR-01: Role-based access.
  BR-65: All sensitive actions
  must be logged in AuditLog.
  BR-109: Session expires after
  idle timeout.
end note

note bottom of AuditLog
  BR-66: AuditLog is immutable.
  Cannot be modified or deleted
  through normal operations.
end note

@enduml
```

---

## 3. Sub-Diagram 2 — Sales, Booking & Contract Management (MF02)

> Quản lý toàn bộ luồng thương mại: từ yêu cầu đặt tour → báo giá → hợp đồng → xác nhận tour → thanh toán.

```plantuml
@startuml MF02_SalesBooking
skinparam classAttributeIconSize 0
skinparam classFontSize 12
skinparam classBackgroundColor #EBF5EB
skinparam classBorderColor #27AE60
skinparam arrowColor #27AE60
skinparam linetype ortho
hide empty members

title MF02 — Sales, Booking & Contract Management (UML 2.5.1)

'==================== CLASSES ====================

class School {
    - schoolId : String {id}
    - schoolName : String
    - address : String
    - contactEmail : String
    - contactPhone : String
    - status : SchoolStatus
}

enum SchoolStatus {
    ACTIVE
    INACTIVE
    SUSPENDED
}

class BookingRequest {
    - bookingId : String {id}
    - schoolId : String
    - schoolRepId : String
    - salesStaffId : String
    - status : BookingStatus
    - estimatedStudentCount : Integer
    - expectedTourDate : Date
    - targetGrade : String
    - packageId : String
    - specialRequirements : String
    - createdAt : DateTime
    - updatedAt : DateTime
    + submit() : void
    + cancel() : void
    + assignSalesStaff(staffId: String) : void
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
}

class BookingStatusHistory {
    - historyId : String {id}
    - bookingId : String
    - fromStatus : BookingStatus
    - toStatus : BookingStatus
    - actorId : String
    - changedAt : DateTime
    - note : String
}

class TourPackage {
    - packageId : String {id}
    - packageName : String
    - description : String
    - durationDays : Integer
    - targetGrade : String
    - maxCapacity : Integer
    - basePrice : Decimal
    - status : PackageStatus
    - destinationIds : List<String>
    + publish() : void
    + deactivate() : void
    + archive() : void
}

enum PackageStatus {
    DRAFT
    PUBLISHED
    ARCHIVED
    DEACTIVATED
}

class Proposal {
    - proposalId : String {id}
    - bookingId : String
    - salesStaffId : String
    - status : ProposalStatus
    - estimatedPrice : Decimal
    - depositAmount : Decimal
    - paymentDueDate : Date
    - paymentTerms : String
    - validUntil : Date
    - createdAt : DateTime
    + accept() : void
    + reject(reason: String) : void
    + voidProposal() : void
}

enum ProposalStatus {
    DRAFT
    SENT
    ACCEPTED
    REJECTED
    VOID
    EXPIRED
}

class Contract {
    - contractId : String {id}
    - bookingId : String
    - proposalId : String
    - fileUrl : String
    - status : ContractStatus
    - uploadedBy : String
    - uploadedAt : DateTime
    - approvedBy : String
    - approvedAt : DateTime
    + upload(file: File) : void
    + submitForApproval() : void
    + approve(approver: String) : void
}

enum ContractStatus {
    UPLOADED
    PENDING_APPROVAL
    APPROVED
    REJECTED
}

class TourInstance {
    - tourInstanceId : String {id}
    - bookingId : String
    - packageId : String
    - confirmedBy : String
    - status : TourStatus
    - tourDate : Date
    - confirmedAt : DateTime
    + confirm() : void
    + complete() : void
    + cancel() : void
}

enum TourStatus {
    CONFIRMED
    PLANNING
    READY
    LIVE
    COMPLETED
    CANCELLED
}

class Invoice {
    - invoiceId : String {id}
    - tourInstanceId : String
    - bookingId : String
    - totalAmount : Decimal
    - depositAmount : Decimal
    - paidAmount : Decimal
    - balanceDue : Decimal
    - dueDate : Date
    - status : InvoiceStatus
    - createdAt : DateTime
    + createInvoice() : void
    + updateStatus() : void
}

enum InvoiceStatus {
    DRAFT
    ISSUED
    PARTIALLY_PAID
    PAID
    OVERDUE
    VOID
}

class Payment {
    - paymentId : String {id}
    - invoiceId : String
    - amount : Decimal
    - paymentDate : Date
    - paymentMethod : String
    - evidenceFileUrl : String
    - recordedBy : String
    - type : PaymentType
    - refundReason : String
}

enum PaymentType {
    DEPOSIT
    FULL_PAYMENT
    PARTIAL_PAYMENT
    REFUND
    ADJUSTMENT
}

'==================== RELATIONSHIPS ====================
School         "1" --> "*"   BookingRequest      : submits
TourPackage    "1" --> "*"   BookingRequest      : referenced in
BookingRequest "1" *--  "*"  BookingStatusHistory : records
BookingRequest "1" --> "0..1" Proposal           : has
BookingRequest "1" --> "0..1" Contract           : has
BookingRequest "1" --> "0..1" TourInstance       : produces
TourInstance   "1" --> "0..1" Invoice            : billed by
Invoice        "1" *-- "*"   Payment             : contains

BookingRequest .. BookingStatus : tracks
Proposal       .. ProposalStatus
Contract       .. ContractStatus
TourInstance   .. TourStatus
Invoice        .. InvoiceStatus
Payment        .. PaymentType
School         .. SchoolStatus
TourPackage    .. PackageStatus

note right of BookingRequest
  BR-117: Status must progress
  sequentially. Out-of-order
  transitions are rejected.
  BR-118: Status history is
  always logged.
end note

note right of Proposal
  BR-10: Only one active
  proposal per BookingRequest.
  BR-112: Accepted proposals
  are immutable.
end note

note right of Contract
  BR-12: Contract must be
  approved by Tour Manager.
  Sales Staff cannot self-approve.
end note

note bottom of Invoice
  BR-74: Invoice can only be
  created for CONFIRMED or
  later TourInstance.
end note

@enduml
```

---

## 4. Sub-Diagram 3 — Student, Parent & School Management (MF03)

> Quản lý thông tin tham gia: học sinh, phụ huynh, giáo viên, lớp học, trường và liên kết phụ huynh-con.

```plantuml
@startuml MF03_StudentParent
skinparam classAttributeIconSize 0
skinparam classFontSize 12
skinparam classBackgroundColor #FEF9E7
skinparam classBorderColor #D4AC0D
skinparam arrowColor #D4AC0D
skinparam linetype ortho
hide empty members

title MF03 — Student, Parent & School Management (UML 2.5.1)

'==================== CLASSES ====================

class School {
    - schoolId : String {id}
    - schoolName : String
    - address : String
    - contactEmail : String
    - contactPhone : String
    - status : SchoolStatus
}

class Class {
    - classId : String {id}
    - className : String
    - grade : String
    - schoolId : String
    - studentCount : Integer
}

class Student {
    - studentId : String {id}
    - firstName : String
    - lastName : String
    - dateOfBirth : Date
    - cccdNumber : String
    - schoolInternalCode : String
    - schoolId : String
    - classId : String
    - grade : String
    - status : StudentStatus
}

enum StudentStatus {
    ACTIVE
    INACTIVE
    WITHDRAWN
}

class StudentMedical {
    - medicalId : String {id}
    - studentId : String
    - allergies : List<String>
    - bloodType : String
    - healthConditions : String
    - medicationNotes : String
    - emergencyInstructions : String
    - updatedBy : String
    - updatedAt : DateTime
}

class Parent {
    - parentId : String {id}
    - userId : String
    - fullName : String
    - phoneNumber : String
    - email : String
}

class ParentChildLink {
    - linkId : String {id}
    - parentId : String
    - studentId : String
    - verificationMethod : String
    - status : LinkStatus
    - linkedAt : DateTime
    + verify() : Boolean
    + unlink() : void
}

enum LinkStatus {
    PENDING_VERIFICATION
    VERIFIED
    REJECTED
    UNLINKED
}

class Teacher {
    - teacherId : String {id}
    - userId : String
    - fullName : String
    - schoolId : String
    - phoneNumber : String
    - email : String
    - assignedClass : String
}

class SchoolRepresentative {
    - repId : String {id}
    - userId : String
    - schoolId : String
    - fullName : String
    - position : String
    - email : String
}

'==================== RELATIONSHIPS ====================
School            "1"    *--  "*"    Class               : has
Class             "*"    -->  "1"    School              : belongsTo
Student           "*"    -->  "1"    School              : enrolledIn
Student           "*"    -->  "1"    Class               : assignedTo
Student           "1"    *--  "0..1" StudentMedical      : has
Student           "1"    -->  "0..2" ParentChildLink     : linkedVia
Parent            "1"    -->  "*"    ParentChildLink     : manages
Teacher           "*"    -->  "1"    School              : worksAt
SchoolRepresentative "1" -->  "1"    School              : represents

Student           ..     StudentStatus
ParentChildLink   ..     LinkStatus

note right of ParentChildLink
  BR-16: Link via CCCD or
  student code + DOB + phone.
  BR-17: Max 2 parents per child.
  BR-18: Must match roster.
end note

note right of StudentMedical
  BR-20: Medical data visible
  only to authorized staff
  during active tour window.
  BR-84: Governed by retention
  policy post-tour.
end note

note right of Teacher
  BR-14: Account created only
  by School Representative.
  BR-15: Must be linked to
  school and class.
end note

@enduml
```

---

## 5. Sub-Diagram 4 — Document & Authorization Record Management (MF04)

> Quản lý hồ sơ giấy tờ và trạng thái uỷ quyền do nhà trường xác nhận: điểm danh khuôn mặt, media, livestream, tracker.

```plantuml
@startuml MF04_Authorization
skinparam classAttributeIconSize 0
skinparam classFontSize 12
skinparam classBackgroundColor #FDF2F8
skinparam classBorderColor #884EA0
skinparam arrowColor #884EA0
skinparam linetype ortho
hide empty members

title MF04 — Document & Authorization Record Management (UML 2.5.1)

'==================== CLASSES ====================

class Student {
    - studentId : String {id}
    - fullName : String
}

class TourInstance {
    - tourInstanceId : String {id}
    - tourDate : Date
    - status : TourStatus
}

class AuthorizationRecord {
    - authRecordId : String {id}
    - studentId : String
    - tourInstanceId : String
    - type : AuthorizationType
    - authorized : Boolean
    - confirmedBy : String
    - confirmedAt : DateTime
    - reason : String
    - schoolId : String
    + confirm(actor: String) : void
}

enum AuthorizationType {
    FACE_ATTENDANCE
    MEDIA_VISIBILITY
    LIVESTREAM_ACCESS
    INDIVIDUAL_TRACKER
}

class FaceEnrollment {
    - enrollmentId : String {id}
    - studentId : String
    - faceEmbeddingRef : String
    - sampleImageUrls : List<String>
    - status : FaceEnrollmentStatus
    - qualityScore : Float
    - enrolledBy : String
    - enrolledAt : DateTime
    + enroll(images: List<File>) : void
    + validate() : Boolean
}

enum FaceEnrollmentStatus {
    NOT_ENROLLED
    ENROLLED
    EXPIRED
    REJECTED
}

class ParticipationDocument {
    - docId : String {id}
    - studentId : String
    - tourInstanceId : String
    - docType : DocumentType
    - status : DocumentStatus
    - confirmedBySchool : String
    - confirmedAt : DateTime
    - notes : String
}

enum DocumentType {
    CONSENT_FORM
    COMMITMENT_FORM
    MEDICAL_DISCLOSURE
    EMERGENCY_CONTACT
}

enum DocumentStatus {
    NOT_COLLECTED
    COLLECTED
    INCOMPLETE
    WAIVED
}

'==================== RELATIONSHIPS ====================
Student      "1" --> "*"   AuthorizationRecord  : hasAuthFor
Student      "1" --> "0..1" FaceEnrollment      : enrolledAs
Student      "1" --> "*"   ParticipationDocument : hasDocFor
TourInstance "1" --> "*"   AuthorizationRecord  : governs
TourInstance "1" --> "*"   ParticipationDocument : requires

AuthorizationRecord ..  AuthorizationType
AuthorizationRecord ..  FaceEnrollment       : checked before enrollment
FaceEnrollment      ..  FaceEnrollmentStatus
ParticipationDocument .. DocumentType
ParticipationDocument .. DocumentStatus

note right of AuthorizationRecord
  BR-23: School manages paper docs.
  System stores confirmed status only.
  BR-24: Parent can ONLY VIEW status.
  BR-29: Records are immutable once
  confirmed. Changes need new record.
end note

note right of FaceEnrollment
  BR-25: Face attendance requires
  school-confirmed FACE_ATTENDANCE
  authorization.
  BR-62: Images must pass quality
  threshold before embedding.
end note

note bottom of ParticipationDocument
  BR-26: Media requires school-confirmed
  MEDIA_VISIBILITY authorization.
  BR-27: Livestream requires
  LIVESTREAM_ACCESS authorization
  AND tour in LIVE status.
  BR-28: Individual tracker requires
  INDIVIDUAL_TRACKER authorization +
  operational reason + TM approval.
end note

@enduml
```

---

## 6. Sub-Diagram 5 — Tour Operations & Resource Management (MF05)

> Lập kế hoạch vận hành: lịch trình, điểm đến, xe, tài xế, hướng dẫn viên, thiết bị GPS, checklist.

```plantuml
@startuml MF05_Operations
skinparam classAttributeIconSize 0
skinparam classFontSize 12
skinparam classBackgroundColor #F9EBEA
skinparam classBorderColor #CB4335
skinparam arrowColor #CB4335
skinparam linetype ortho
hide empty members

title MF05 — Tour Operations & Resource Management (UML 2.5.1)

'==================== CLASSES ====================

class TourInstance {
    - tourInstanceId : String {id}
    - bookingId : String
    - status : TourStatus
    - tourDate : Date
}

class OperationPlan {
    - planId : String {id}
    - tourInstanceId : String
    - createdBy : String
    - status : PlanStatus
    - isLocked : Boolean
    - lockedAt : DateTime
    - lockedBy : String
    - submittedAt : DateTime
    - approvedAt : DateTime
    - approvedBy : String
    - revisionNote : String
    + create() : void
    + submit() : void
    + approve(actor: String) : void
    + returnForRevision(note: String) : void
    + lock(actor: String) : void
}

enum PlanStatus {
    DRAFT
    SUBMITTED
    APPROVED
    REVISION_REQUESTED
    LOCKED
}

class Itinerary {
    - itineraryId : String {id}
    - planId : String
    - startTime : DateTime
    - endTime : DateTime
}

class Checkpoint {
    - checkpointId : String {id}
    - itineraryId : String
    - destinationId : String
    - sequence : Integer
    - expectedArrival : DateTime
    - expectedDeparture : DateTime
    - activityDescription : String
    - type : CheckpointType
}

enum CheckpointType {
    DEPARTURE
    DESTINATION_ARRIVAL
    ACTIVITY
    MEAL
    REST
    RETURN
    HANDOVER
}

class Destination {
    - destinationId : String {id}
    - partnerName : String
    - address : String
    - contactPhone : String
    - capacity : Integer
    - safetyRules : String
    - status : PartnerStatus
}

enum PartnerStatus {
    ACTIVE
    INACTIVE
    SUSPENDED
}

class VehicleAssignment {
    - assignmentId : String {id}
    - planId : String
    - vehicleId : String
    - driverId : String
    - groupName : String
    - studentCount : Integer
    - studentIds : List<String>
}

class Vehicle {
    - vehicleId : String {id}
    - providerId : String
    - licensePlate : String
    - vehicleType : String
    - capacity : Integer
    - status : VehicleStatus
}

enum VehicleStatus {
    AVAILABLE
    IN_USE
    MAINTENANCE
    RETIRED
}

class TransportProvider {
    - providerId : String {id}
    - providerName : String
    - contactInfo : String
    - licenseNumber : String
    - insuranceInfo : String
    - status : ProviderStatus
}

class Driver {
    - driverId : String {id}
    - providerId : String
    - fullName : String
    - licenseNumber : String
    - phoneNumber : String
    - status : DriverStatus
}

class GuideAssignment {
    - assignmentId : String {id}
    - planId : String
    - guideId : String
    - vehicleAssignmentId : String
    - assignedAt : DateTime
}

class TourGuide {
    - guideId : String {id}
    - userId : String
    - fullName : String
    - phoneNumber : String
    - status : GuideStatus
}

class OperationChecklist {
    - checklistId : String {id}
    - planId : String
    - type : ChecklistType
    - completed : Boolean
    - completedAt : DateTime
    - completedBy : String
}

enum ChecklistType {
    PRE_DEPARTURE
    END_TOUR
    HANDOVER
}

class ChecklistItem {
    - itemId : String {id}
    - checklistId : String
    - description : String
    - checked : Boolean
    - checkedBy : String
    - checkedAt : DateTime
}

'==================== RELATIONSHIPS ====================
TourInstance      "1" *-- "1"    OperationPlan       : has
OperationPlan     "1" *-- "1"    Itinerary           : contains
Itinerary         "1" *-- "1..*" Checkpoint          : orderedBy
Checkpoint        "*" -->  "1"   Destination         : locatedAt
OperationPlan     "1" *-- "1..*" VehicleAssignment   : includes
VehicleAssignment "*" -->  "1"   Vehicle             : uses
VehicleAssignment "*" -->  "1"   Driver              : drivenBy
Vehicle           "*" -->  "1"   TransportProvider   : ownedBy
Driver            "*" -->  "1"   TransportProvider   : employedBy
OperationPlan     "1" *-- "1..*" GuideAssignment     : assigns
GuideAssignment   "*" -->  "1"   TourGuide           : designates
GuideAssignment   "*" -->  "0..1" VehicleAssignment  : linkedTo
OperationPlan     "1" *-- "*"   OperationChecklist   : includes
OperationChecklist "1" *-- "*"  ChecklistItem        : contains

OperationPlan    .. PlanStatus
Checkpoint       .. CheckpointType
Vehicle          .. VehicleStatus
Destination      .. PartnerStatus
OperationChecklist .. ChecklistType

note right of OperationPlan
  BR-30: Created only for CONFIRMED TourInstance.
  BR-31: Must include itinerary, vehicle, guide,
  attendance list, emergency contacts.
  BR-36: Locked before execution; changes after
  lock require Tour Manager authorization.
  BR-37: Must be approved by Tour Manager.
end note

note right of VehicleAssignment
  BR-32: Vehicle capacity must be >=
  assigned student count.
  BR-55: School Representative must
  confirm final student count
  before plan is locked.
end note

note right of GuideAssignment
  BR-33: Guide must be available
  and have no conflicting assignments.
end note

@enduml
```

---

## 7. Sub-Diagram 6 — Attendance & Safety Management (MF06)

> Quản lý điểm danh (khuôn mặt + thủ công), báo cáo sự cố, leo thang khẩn cấp và thao tác offline.

```plantuml
@startuml MF06_AttendanceSafety
skinparam classAttributeIconSize 0
skinparam classFontSize 12
skinparam classBackgroundColor #F0FFF0
skinparam classBorderColor #1E8449
skinparam arrowColor #1E8449
skinparam linetype ortho
hide empty members

title MF06 — Attendance & Safety Management (UML 2.5.1)

'==================== CLASSES ====================

class Checkpoint {
    - checkpointId : String {id}
    - sequence : Integer
    - expectedArrival : DateTime
}

class TourInstance {
    - tourInstanceId : String {id}
    - status : TourStatus
}

class Student {
    - studentId : String {id}
    - fullName : String
}

class AttendanceSession {
    - sessionId : String {id}
    - checkpointId : String
    - planId : String
    - vehicleAssignmentId : String
    - status : SessionStatus
    - startedBy : String
    - startedAt : DateTime
    - closedBy : String
    - closedAt : DateTime
    + start(actor: String) : void
    + close(actor: String) : void
}

enum SessionStatus {
    OPEN
    CLOSED
}

class AttendanceRecord {
    - recordId : String {id}
    - sessionId : String
    - studentId : String
    - status : AttendanceStatus
    - method : AttendanceMethod
    - confidenceScore : Float
    - confirmedBy : String
    - confirmedAt : DateTime
    - isOverridden : Boolean
    - overrideReason : String
    + override(actor: String, reason: String) : void
}

enum AttendanceStatus {
    PRESENT
    ABSENT
    LATE
    EXCUSED
    UNVERIFIED
}

enum AttendanceMethod {
    FACE_RECOGNITION
    MANUAL
    OVERRIDE
}

class IncidentReport {
    - incidentId : String {id}
    - tourInstanceId : String
    - reportedBy : String
    - type : IncidentType
    - severity : SeverityLevel
    - incidentTime : DateTime
    - location : String
    - description : String
    - affectedStudentIds : List<String>
    - status : IncidentStatus
    - acknowledgedBy : String
    - acknowledgedAt : DateTime
    - resolvedBy : String
    - resolvedAt : DateTime
    - resolutionSummary : String
    + report(actor: String) : void
    + acknowledge(actor: String) : void
    + escalate() : void
    + resolve(actor: String, summary: String) : void
}

enum IncidentType {
    MEDICAL
    MISSING_STUDENT
    ACCIDENT
    BEHAVIORAL
    EQUIPMENT_FAILURE
    WEATHER
    OTHER
}

enum SeverityLevel {
    LOW
    MEDIUM
    HIGH
    CRITICAL
}

enum IncidentStatus {
    PENDING
    ACKNOWLEDGED
    IN_PROGRESS
    ESCALATED
    RESOLVED
}

class IncidentEvidence {
    - evidenceId : String {id}
    - incidentId : String
    - fileUrl : String
    - type : EvidenceType
    - uploadedBy : String
    - uploadedAt : DateTime
}

enum EvidenceType {
    IMAGE
    VIDEO
    DOCUMENT
    TRACKER_LOG
    ATTENDANCE_LOG
    NOTE
}

class MissingStudentEscalation {
    - escalationId : String {id}
    - incidentId : String
    - studentId : String
    - lastCheckpointId : String
    - lastKnownTrackerId : String
    - status : EscalationStatus
    - currentSeverity : SeverityLevel
    - triggeredAt : DateTime
    - resolvedAt : DateTime
    + escalateSeverity() : void
    + markFound(actor: String) : void
}

enum EscalationStatus {
    ACTIVE
    FOUND
    RESOLVED
}

class OfflineOperation {
    - offlineOpId : String {id}
    - deviceId : String
    - actorId : String
    - type : OfflineOpType
    - payload : JsonObject
    - capturedAt : DateTime
    - synced : Boolean
    - syncedAt : DateTime
    + sync() : void
}

enum OfflineOpType {
    ATTENDANCE
    INCIDENT_REPORT
    CHECKPOINT_UPDATE
    TRACKER_REPLACEMENT
}

'==================== RELATIONSHIPS ====================
Checkpoint        "1" -->  "*"   AttendanceSession       : triggers
AttendanceSession "1" *--  "*"   AttendanceRecord        : produces
AttendanceRecord  "*" -->  "1"   Student                 : records presence of
TourInstance      "1" -->  "*"   IncidentReport          : reportedIn
IncidentReport    "1" *--  "*"   IncidentEvidence        : contains
IncidentReport    "1" -->  "0..1" MissingStudentEscalation : triggers
MissingStudentEscalation "*" --> "1" Student             : concerns

AttendanceSession  .. SessionStatus
AttendanceRecord   .. AttendanceStatus
AttendanceRecord   .. AttendanceMethod
IncidentReport     .. IncidentType
IncidentReport     .. SeverityLevel
IncidentReport     .. IncidentStatus
IncidentEvidence   .. EvidenceType
MissingStudentEscalation .. EscalationStatus
OfflineOperation   .. OfflineOpType

note right of AttendanceSession
  BR-38: Session must reference
  a valid checkpoint in plan.
  BR-42: Must be formally closed
  before records are finalized.
end note

note right of AttendanceRecord
  BR-39: Face attendance produces
  suggestions only. Manual confirmation
  is always required.
  BR-40: Face attendance only for
  students with FACE_ATTENDANCE
  authorization AND enrollment.
  BR-41: Override requires mandatory
  reason + audit log.
end note

note right of IncidentReport
  BR-44: Must include type, severity,
  time, location, description, actor.
  BR-45: Must be acknowledged by TM
  or Ops Staff. Triggers re-notification
  if unacknowledged.
  BR-46: RESOLVED only when TM
  provides resolution summary.
end note

note right of MissingStudentEscalation
  BR-43: Triggers immediate notification
  to Tour Manager and all Guides.
  Auto-escalates severity if unresolved
  after configured timer.
end note

note bottom of OfflineOperation
  BR-67: System must support offline
  capture for attendance, incidents,
  checkpoints, tracker replacement.
  Synced when network restored.
end note

@enduml
```

---

## 8. Sub-Diagram 7 — Tracking, Communication & Parent Visibility (MF07)

> GPS/LBS tracker, telemetry, media, livestream, thông báo. Là kênh hiển thị thời gian thực cho phụ huynh và giám sát.

```plantuml
@startuml MF07_TrackingMedia
skinparam classAttributeIconSize 0
skinparam classFontSize 12
skinparam classBackgroundColor #EBF5FB
skinparam classBorderColor #1A5276
skinparam arrowColor #1A5276
skinparam linetype ortho
hide empty members

title MF07 — Tracking, Communication & Parent Visibility (UML 2.5.1)

'==================== CLASSES ====================

class TourInstance {
    - tourInstanceId : String {id}
    - status : TourStatus
}

class TrackerDevice {
    - deviceId : String {id}
    - deviceCode : String
    - qrCode : String
    - hardwareId : String
    - firmwareVersion : String
    - simInfo : String
    - status : TrackerStatus
    - type : TrackerType
    - registeredAt : DateTime
    - registeredBy : String
    + register(actor: String) : void
    + deactivate(actor: String) : void
    + retire(actor: String) : void
}

enum TrackerStatus {
    AVAILABLE
    ASSIGNED
    OFFLINE
    LOST
    DAMAGED
    RETIRED
    MAINTENANCE
}

enum TrackerType {
    VEHICLE_TRACKER
    INDIVIDUAL_TRACKER
}

class TrackerAssignment {
    - assignmentId : String {id}
    - deviceId : String
    - targetType : TargetType
    - targetId : String
    - planId : String
    - assignedAt : DateTime
    - assignedBy : String
    - isActive : Boolean
    - replacedByDeviceId : String
    - replacementReason : String
    - replacedAt : DateTime
    - replacedBy : String
    + replace(newDeviceId: String, actor: String, reason: String) : void
}

enum TargetType {
    VEHICLE
    SELECTED_STUDENT
}

class TelemetryRecord {
    - telemetryId : String {id}
    - deviceId : String
    - timestamp : DateTime
    - latitude : Double
    - longitude : Double
    - cellData : String
    - batteryLevel : Integer
    - signalQuality : Integer
    - movementStatus : String
    - isValid : Boolean
}

class MediaItem {
    - mediaId : String {id}
    - tourInstanceId : String
    - uploadedBy : String
    - uploaderRole : String
    - type : MediaType
    - fileUrl : String
    - status : MediaStatus
    - moderatedBy : String
    - moderatedAt : DateTime
    - rejectionReason : String
    - uploadedAt : DateTime
    + upload(file: File) : void
    + approve(moderatorId: String) : void
    + reject(moderatorId: String, reason: String) : void
    + delete() : void
}

enum MediaType {
    IMAGE
    VIDEO
}

enum MediaStatus {
    PENDING_REVIEW
    APPROVED
    REJECTED
    DELETED
}

class LivestreamSession {
    - sessionId : String {id}
    - tourInstanceId : String
    - startedBy : String
    - streamerRole : String
    - status : LivestreamStatus
    - startedAt : DateTime
    - endedAt : DateTime
    - isRecorded : Boolean
    - recordingUrl : String
    - recordingRetentionEnd : Date
    + start() : void
    + stop(actor: String) : void
}

enum LivestreamStatus {
    ACTIVE
    ENDED
    TERMINATED
}

class Notification {
    - notificationId : String {id}
    - recipientId : String
    - type : NotificationType
    - priority : NotificationPriority
    - title : String
    - body : String
    - referenceId : String
    - referenceType : String
    - isRead : Boolean
    - sentAt : DateTime
    - readAt : DateTime
    - deliveryStatus : DeliveryStatus
    + markAsRead() : void
}

enum NotificationType {
    BOOKING_UPDATE
    ATTENDANCE_ALERT
    INCIDENT_ALERT
    MISSING_STUDENT
    TRACKER_ALERT
    MEDIA_APPROVED
    PAYMENT_UPDATE
    SYSTEM
}

enum NotificationPriority {
    CRITICAL
    HIGH
    NORMAL
    LOW
}

enum DeliveryStatus {
    PENDING
    DELIVERED
    FAILED
    RETRYING
    ESCALATED
}

class NotificationPolicy {
    - policyId : String {id}
    - eventType : NotificationType
    - priority : NotificationPriority
    - channels : List<String>
    - retryLimit : Integer
    - escalationTimerSeconds : Integer
    - fallbackEmail : Boolean
    - fallbackSms : Boolean
}

'==================== RELATIONSHIPS ====================
TrackerDevice      "1"   -->  "*"    TrackerAssignment   : assignedVia
TrackerDevice      "1"   *--  "*"    TelemetryRecord     : generates
TourInstance       "1"   -->  "*"    MediaItem           : contains
TourInstance       "1"   -->  "*"    LivestreamSession   : hosts
TourInstance       "1"   -->  "*"    Notification        : triggers
NotificationPolicy "1"   ..>  "*"    Notification        : governs

TrackerDevice      ..    TrackerStatus
TrackerDevice      ..    TrackerType
TrackerAssignment  ..    TargetType
MediaItem          ..    MediaType
MediaItem          ..    MediaStatus
LivestreamSession  ..    LivestreamStatus
Notification       ..    NotificationType
Notification       ..    NotificationPriority
Notification       ..    DeliveryStatus
NotificationPolicy ..    NotificationType

note right of TrackerDevice
  BR-34: Device must be registered
  with unique deviceCode and qrCode.
  BR-35: One device per active target.
  BR-47: Vehicle tracker is default.
  Individual tracker for selected
  students only (BR-28).
end note

note right of TrackerAssignment
  BR-48: Field replacement via QR scan.
  Records old/new device, actor,
  timestamp, reason.
end note

note right of TelemetryRecord
  BR-52: Must include deviceId,
  timestamp, GPS/cell data,
  battery, signal quality.
end note

note right of MediaItem
  BR-58: Must pass moderation before
  visible to Parent/Observer.
  BR-26: Requires MEDIA_VISIBILITY
  authorization per student.
end note

note right of LivestreamSession
  BR-59: Only authorized Teacher or
  Accompanying Parent can start stream.
  BR-60: Recordings follow retention
  policy. Auto-deleted post-expiry.
  BR-27: Viewer needs LIVESTREAM_ACCESS
  authorization.
end note

note bottom of NotificationPolicy
  BR-53: CRITICAL uses push +
  fallback email/SMS.
  Configurable retry and escalation.
end note

@enduml
```

---

## 9. Sub-Diagram 8 — Reporting, Governance & Platform Services (MF08)

> Báo cáo vận hành, phản hồi, AI assistant, chính sách lưu trữ dữ liệu và cấu hình hệ thống.

```plantuml
@startuml MF08_Governance
skinparam classAttributeIconSize 0
skinparam classFontSize 12
skinparam classBackgroundColor #FFF8F0
skinparam classBorderColor #D35400
skinparam arrowColor #D35400
skinparam linetype ortho
hide empty members

title MF08 — Reporting, Governance & Platform Services (UML 2.5.1)

'==================== CLASSES ====================

class TourInstance {
    - tourInstanceId : String {id}
    - status : TourStatus
    - tourDate : Date
}

class User {
    - userId : String {id}
    - email : String
    - role : String
}

class OperationReport {
    - reportId : String {id}
    - tourInstanceId : String
    - generatedBy : String
    - generatedAt : DateTime
    - fileUrl : String
    - attendanceSummary : JsonObject
    - incidentSummary : JsonObject
    - trackerSummary : JsonObject
    - mediaNotes : String
    - checklistResults : JsonObject
    - handoverConfirmed : Boolean
    + generate(actor: String) : void
    + export() : File
}

class TourFeedback {
    - feedbackId : String {id}
    - tourInstanceId : String
    - submittedBy : String
    - overallRating : Integer
    - transportRating : Integer
    - safetyRating : Integer
    - guideRating : Integer
    - destinationRating : Integer
    - comments : String
    - submittedAt : DateTime
    + submit(actor: String) : void
}

class AIConversation {
    - conversationId : String {id}
    - userId : String
    - sessionId : String
    - startedAt : DateTime
    - contextScope : String
}

class AIMessage {
    - messageId : String {id}
    - conversationId : String
    - role : MessageRole
    - content : String
    - sourceContext : String
    - timestamp : DateTime
    - wasRedirected : Boolean
    - redirectTarget : String
}

enum MessageRole {
    USER
    ASSISTANT
    SYSTEM
}

class DataRetentionPolicy {
    - policyId : String {id}
    - dataCategory : DataCategory
    - retentionDays : Integer
    - deletionAction : DeletionAction
    - lastUpdatedAt : DateTime
    - updatedBy : String
    + apply() : void
}

enum DataCategory {
    TOUR_HISTORY
    LOCATION_TELEMETRY
    LIVESTREAM_RECORDING
    MEDIA_FILES
    INCIDENT_RECORDS
    AUDIT_LOGS
    FACE_ENROLLMENT
}

enum DeletionAction {
    HARD_DELETE
    ANONYMIZE
    ARCHIVE
}

class SystemConfiguration {
    - configId : String {id}
    - configKey : String
    - configValue : String
    - description : String
    - updatedBy : String
    - updatedAt : DateTime
    + update(actor: String, value: String) : void
}

class AuditLog {
    - logId : String {id}
    - actorId : String
    - action : String
    - targetEntity : String
    - targetId : String
    - timestamp : DateTime
}

interface IDataEntity {
    + getId() : String
    + getCategory() : DataCategory
}

class MediaItem implements IDataEntity {
    - mediaId : String {id}
}

class TelemetryRecord implements IDataEntity {
    - telemetryId : String {id}
}

class LivestreamSession implements IDataEntity {
    - sessionId : String {id}
}

'==================== RELATIONSHIPS ====================
TourInstance        "1" -->  "0..1" OperationReport    : summarizedIn
TourInstance        "1" -->  "0..1" TourFeedback       : ratedBy
User                "1" -->  "*"    AIConversation     : initiates
AIConversation      "1" *--  "*"    AIMessage          : contains
DataRetentionPolicy "1" ..>  "*"    IDataEntity        : governs
DataRetentionPolicy ..>              AuditLog           : governs
DataRetentionPolicy ..>              MediaItem          : governs
DataRetentionPolicy ..>              TelemetryRecord    : governs
DataRetentionPolicy ..>              LivestreamSession  : governs

IDataEntity <|..    MediaItem
IDataEntity <|..    TelemetryRecord
IDataEntity <|..    LivestreamSession

AIMessage   ..      MessageRole
DataRetentionPolicy .. DataCategory
DataRetentionPolicy .. DeletionAction

note right of OperationReport
  BR-73: Must include attendance
  summary, incident log, tracker
  summary, media notes, checklist
  outcomes, handover confirmation.
  BR-105: Can only be generated
  after TourInstance = COMPLETED
  and all attendance sessions closed.
end note

note right of TourFeedback
  BR-107: Can only be submitted
  after TourInstance = COMPLETED.
end note

note right of AIConversation
  BR-63: AI must only answer from
  approved sources and authorized
  user context.
  BR-64: If confidence insufficient,
  must redirect to human contact.
end note

note right of DataRetentionPolicy
  BR-68: Configurable per data
  category. Records beyond retention
  period auto-scheduled for deletion
  or anonymization.
  BR-70: Parent erasure applies to
  parent account and child-link only.
  BR-71: Policies only modifiable
  by Admin or authorized TM.
end note

note right of SystemConfiguration
  BR-71: System policies configurable
  only by Admin or authorized TM.
  Covers: tracking, authorization,
  notification, AI boundary, media,
  livestream, retention, security.
end note

note bottom of AuditLog
  BR-66: AuditLog is immutable.
  Once written, cannot be modified
  or deleted through normal operations.
end note

@enduml
```

---

## Summary of Classes

| Sub-Diagram     | Feature Module               | Classes                                                                                                                                                                                                                 |
| :-------------- | :--------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **MF01**  | Identity & Access Management | `User`, `Role`, `Permission`, `UserRole`, `AuditLog`, `Session` + 7 role subtypes                                                                                                                           |
| **MF02**  | Sales, Booking & Contract    | `School`, `BookingRequest`, `BookingStatusHistory`, `Proposal`, `Contract`, `TourInstance`, `TourPackage`, `Invoice`, `Payment`                                                                       |
| **MF03**  | Student, Parent & School     | `Student`, `StudentMedical`, `Parent`, `ParentChildLink`, `Teacher`, `SchoolRepresentative`, `Class`                                                                                                      |
| **MF04**  | Document & Authorization     | `AuthorizationRecord`, `FaceEnrollment`, `ParticipationDocument`                                                                                                                                                  |
| **MF05**  | Tour Operations & Resources  | `OperationPlan`, `Itinerary`, `Checkpoint`, `Destination`, `VehicleAssignment`, `Vehicle`, `Driver`, `TransportProvider`, `GuideAssignment`, `TourGuide`, `OperationChecklist`, `ChecklistItem` |
| **MF06**  | Attendance & Safety          | `AttendanceSession`, `AttendanceRecord`, `IncidentReport`, `IncidentEvidence`, `MissingStudentEscalation`, `OfflineOperation`                                                                               |
| **MF07**  | Tracking & Communication     | `TrackerDevice`, `TrackerAssignment`, `TelemetryRecord`, `MediaItem`, `LivestreamSession`, `Notification`, `NotificationPolicy`                                                                           |
| **MF08**  | Reporting & Governance       | `OperationReport`, `TourFeedback`, `AIConversation`, `AIMessage`, `DataRetentionPolicy`, `SystemConfiguration`, `IDataEntity`                                                                             |
| **Total** | **8 Feature Groups**   | **~55 classes + 7 subtypes + 1 interface**                                                                                                                                                                        |

---

## Key Relationship Summary (UML 2.5.1)

| Relationship Type                   | Examples                                                                                                                                                                                                       |
| :---------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Composition (`*--`)**     | `TourInstance *-- OperationPlan`, `Itinerary *-- Checkpoint`, `Invoice *-- Payment`, `AttendanceSession *-- AttendanceRecord`, `TrackerDevice *-- TelemetryRecord`, `AIConversation *-- AIMessage` |
| **Aggregation (`o--`)**     | `School o-- Class` (class can be reassigned), `OperationPlan o-- GuideAssignment` conceptually                                                                                                             |
| **Association (`-->`)**     | `BookingRequest --> Proposal`, `Student --> AuthorizationRecord`, `VehicleAssignment --> Vehicle`, `TourInstance --> IncidentReport`                                                                   |
| **Generalization (`<\|--`)** | All role types (`Parent`, `Teacher`, `TourGuide`, `TourManager`, `TourOperatorStaff`, `Admin`) generalize from `User`                                                                            |
| **Realization (`<\|..`)**    | `MediaItem`, `TelemetryRecord`, `LivestreamSession` implement `IDataEntity` interface                                                                                                                  |
| **Dependency (`..>`)**      | `DataRetentionPolicy ..> MediaItem`, `NotificationPolicy ..> Notification`                                                                                                                                 |

---

*Generated from: Report1_Project_Introduction_revised.docx.md + Report3_Software_Requirement_Specification.docx.md*
*See also: [business_rule.md](../02-Requirement/business_rule.md) | [traceability_matrix.md](../02-Requirement/traceability_matrix.md)*
