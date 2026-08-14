# SRS UC Catalog

| UC ID | Title | Actor | UI | Controller | Epic |
|---|---|---|---|---|---|
| UC-01 | Login | User | WebApp | AuthController | EP02 |
| UC-02 | Register | Guest | WebApp | AuthController | EP02 |
| UC-03 | Google Login | User | WebApp | AuthController | EP02 |
| UC-04 | Refresh Session | User | WebApp | AuthController | EP02 |
| UC-05 | Logout | User | WebApp | AuthController | EP02 |
| UC-06 | Reset Password | User | WebApp | AuthController | EP02 |
| UC-07 | Update Profile | User | WebApp | ProfileController | EP02 |
| UC-08 | Request Account Anonymization | User | WebApp | AnonymizationController | EP02 |
| UC-09 | Approve Anonymization Request | Admin | WebApp | AnonymizationController | EP02 |
| UC-10 | Search Public Schools | Guest | WebApp | PublicSchoolController | EP02 |
| UC-11 | Submit School Representative Registration | School Representative | WebApp | SchoolRepresentativeRegistrationController | EP02 |
| UC-12 | Verify School Representative Phone | School Representative | WebApp | SchoolRepresentativeRegistrationController | EP02 |
| UC-13 | Create Booking | School Representative | WebApp | BookingController | EP03 |
| UC-14 | Claim Booking | Sales Staff | WebApp | BookingController | EP03 |
| UC-15 | Decline Booking | Sales Staff | WebApp | BookingController | EP03 |
| UC-16 | Cancel Booking | School Representative | WebApp | BookingController | EP03 |
| UC-17 | Create Booking Version Proposal | Sales Staff | WebApp | BookingVersionController | EP03 |
| UC-18 | Accept Booking Version | School Representative | WebApp | BookingVersionController | EP03 |
| UC-19 | Reject Booking Version | School Representative | WebApp | BookingVersionController | EP03 |
| UC-20 | Create Contract | Sales Staff | WebApp | ContractController | EP03 |
| UC-21 | Upload Signed Contract | Sales Staff | WebApp | ContractController | EP03 |
| UC-22 | Extract Contract Amounts | Sales Staff | WebApp | ContractController | EP03 |
| UC-23 | Finalize Contract | Tour Manager | WebApp | ContractController | EP03 |
| UC-24 | Import Roster Spreadsheet | School Representative | WebApp | RosterController | EP04 |
| UC-25 | Add Roster Student | School Representative | WebApp | RosterController | EP04 |
| UC-26 | Update Roster Student Medical Info | School Representative | WebApp | RosterController | EP04 |
| UC-27 | Manage Accompanying Staff | School Representative | WebApp | RosterController | EP04 |
| UC-28 | Confirm Operation Plan Roster | Tour Operator Staff | WebApp | OperationPlanController | EP04 |
| UC-29 | Dispatch Parent Consent Package | School Representative | WebApp | ParentConsentController | EP04 |
| UC-30 | Submit Public Parent Consent | Parent | WebApp PublicConsentPage | ParentConsentController | EP04 |
| UC-31 | Face Consent Deadline Auto-Decline | System | Scheduler | FaceConsentDeadlineJob | EP04 |
| UC-32 | Claim Operation Plan | Tour Operator Staff | WebApp | OperationPlanController | EP05 |
| UC-33 | Submit Operation Plan for Review | Tour Operator Staff | WebApp | OperationPlanController | EP05 |
| UC-34 | Review Operation Plan | Tour Manager | WebApp | OperationPlanController | EP05 |
| UC-35 | Lock Operation Plan to READY | Tour Manager | WebApp | OperationPlanController | EP05 |
| UC-36 | Start Operation Plan | Tour Operator Staff | WebApp | OperationPlanController | EP05 |
| UC-37 | Complete Operation Plan | Tour Operator Staff | WebApp | OperationPlanController | EP05 |
| UC-38 | Assign Student to Vehicle | Tour Operator Staff | WebApp | OperationPlanController | EP05 |
| UC-39 | Assign Tour Guide to Vehicle | Tour Operator Staff | WebApp | OperationVehicleController | EP05 |
| UC-40 | Upload Operation Plan Insurance | Tour Operator Staff | WebApp | OperationPlanInsuranceController | EP05 |
| UC-41 | Manage Operation Prep Tasks | Tour Operator Staff | WebApp | OperationPrepTaskController | EP05 |
| UC-42 | Dispatch Parent Invitations | School Representative | WebApp | ParentInvitationController | EP04 |
| UC-43 | Accept Parent Invitation | Parent | MobileApp | InvitationActivationController | EP04 |
| UC-44 | Link Parent to Child | Parent | MobileApp | ParentChildController | EP04 |
| UC-45 | Verify Parent Trip Link | Parent | MobileApp | ParentChildController | EP04 |
| UC-46 | Dispatch Accompanying Field Invitations | School Representative | WebApp | AccompanyingFieldInvitationController | EP04 |
| UC-47 | Start Attendance Session | Tour Guide | MobileApp | AttendanceSessionController | EP07 |
| UC-48 | Capture Face Attendance | Tour Guide | MobileApp | FaceVectorController | EP07 |
| UC-49 | Override Attendance Record | Tour Guide | MobileApp | AttendanceSessionController | EP07 |
| UC-50 | Close Attendance Session | Tour Guide | MobileApp | AttendanceSessionController | EP07 |
| UC-51 | Confirm Vehicle Inspection | Tour Guide | MobileApp | AttendanceSessionController | EP07 |
| UC-52 | Enroll Student Face Vectors | Teacher | MobileApp | FaceVectorController | EP07 |
| UC-53 | Assign Tracking Device to Operation | Tour Operator Staff | WebApp | TrackingOperationController | EP08 |
| UC-54 | Ingest Telemetry | GPS/LBS Device | GPS Device Gateway | TelemetryController | EP08 |
| UC-55 | Stream Realtime Tracking | Tour Operator Staff | WebApp | TrackingRealtimeController | EP08 |
| UC-56 | Record Vehicle Departure Journey | Tour Guide | MobileApp | VehicleJourneyController | EP08 |
| UC-57 | Record Vehicle Arrival Journey | Tour Guide | MobileApp | VehicleJourneyController | EP08 |
| UC-58 | Replace Tracker by QR Scan | Tour Guide | MobileApp | TrackerController | EP08 |
| UC-59 | Upload Tour Media | Tour Guide | MobileApp | TourMediaController | EP10 |
| UC-60 | Moderate Tour Media | Tour Manager | WebApp | TourMediaController | EP10 |
| UC-61 | Start Livestream | Tour Guide | MobileApp | LivestreamController | EP10 |
| UC-62 | Watch Livestream | Parent | MobileApp | LivestreamController | EP10 |
| UC-63 | Stop Livestream | Tour Guide | MobileApp | LivestreamController | EP10 |
| UC-64 | Report Incident | Tour Guide | MobileApp | IncidentController | EP09 |
| UC-65 | Report Missing Student | Tour Guide | MobileApp | IncidentController | EP09 |
| UC-66 | Escalate Resolve Incident | Tour Manager | WebApp | IncidentManagementController | EP09 |
| UC-67 | List Notifications | User | MobileApp | NotificationController | EP13 |
| UC-68 | Mark Notification Read | User | MobileApp | NotificationController | EP13 |
| UC-69 | Publish Blog Post | Admin | WebApp | BlogPostController | EP01 |
| UC-70 | Tour Closing Complete | Tour Manager | WebApp | TourClosingController | EP12 |
| UC-71 | AI Chat Query | User | WebApp | AiQueryController | EP14 |
| UC-72 | Manage AI Knowledge Base | Admin | WebApp | AiChatbotAdminController | EP14 |
| UC-73 | View Analytics Dashboard | Manager | WebApp | AnalyticsController | EP15 |
| UC-74 | Publish Tour Package | Admin | WebApp | TourPackageController | EP01 |
| UC-75 | Manage Destination | Admin | WebApp | DestinationController | EP01 |
| UC-76 | Manage Activity Template | Admin | WebApp | ActivityController | EP01 |
| UC-77 | Offline Field Sync | Guide | MobileApp | OfflineSyncController | EP11 |
| UC-78 | Tour Closing Confirm Handover | Tour Manager | WebApp | TourClosingController | EP12 |
| UC-79 | Acknowledge Tracking Alert | Ops Lead | WebApp | TrackingAlertController | EP08 |
| UC-80 | Send Field SOS | Guide | MobileApp | TrackingIncidentController | EP08 |
| UC-81 | Create Staff Account | Admin | WebApp | AccountAdminController | EP15 |
| UC-82 | Update Role Permissions | Admin | WebApp | AdminManagementController | EP15 |
| UC-83 | Parent Current Tour Dashboard | Parent | MobileApp | ParentChildController | EP06 |
| UC-84 | Verify Operation Plan Insurance | Tour Manager | WebApp | OperationPlanInsuranceController | EP05 |
| UC-85 | Lock Operation Plan Roster | Ops Lead | WebApp | OperationPlanController | EP05 |
| UC-86 | Register GPS Tracking Device | Admin | WebApp | TrackerController | EP05 |
| UC-87 | Manage Transport Provider | Admin | WebApp | TransportProviderController | EP05 |
| UC-88 | Manage Vehicle Fleet | Admin | WebApp | VehicleController | EP05 |
| UC-89 | Register Tour Guide | Admin | WebApp | TourGuideController | EP05 |
| UC-90 | Manage Managed School | Admin | WebApp | ManagedSchoolController | EP15 |
| UC-91 | Confirm Contract Amounts | Sales Staff | WebApp | ContractController | EP03 |
| UC-92 | Submit Contract for Review | Sales Staff | WebApp | ContractController | EP03 |
| UC-93 | Record School Booking Rejection | School Representative | WebApp | BookingController | EP03 |
| UC-94 | Record Staff Authorization | Ops Lead | WebApp | AuthorizationRecordController | EP04 |
| UC-95 | Parent Submit Trip Consents | Parent | MobileApp | ParentChildController | EP06 |
| UC-96 | Parent Enroll Linked Student Face | Parent | MobileApp | ParentChildController | EP06 |
| UC-97 | Tour Closing Return Devices | Tour Manager | WebApp | TourClosingController | EP12 |
| UC-98 | Tour Closing Generate Report | Tour Manager | WebApp | TourClosingController | EP12 |
| UC-99 | Tour Closing Submit Feedback | School Representative | WebApp | TourClosingController | EP12 |
| UC-100 | Complete Attendance Checkpoint | Guide | MobileApp | AttendanceSessionController | EP07 |
| UC-101 | Update Pre Trip Checklist | Guide | MobileApp | AttendanceSessionController | EP07 |
| UC-102 | Like Tour Media | Parent | MobileApp | TourMediaController | EP10 |
| UC-103 | Get Livestream Replay | Parent | MobileApp | LivestreamController | EP10 |
| UC-104 | Search Students And Media | Ops Lead | WebApp | SearchController | EP15 |
| UC-105 | Register Notification Device Token | User | MobileApp | NotificationController | EP13 |
| UC-106 | View Public Blog Post | Guest | WebApp | PublicBlogController | EP01 |
| UC-107 | Configure Contact Site | Admin | WebApp | AdminContactConfigController | EP01 |
| UC-108 | Get App Distribution Config | Guest | MobileApp | PublicAppDistributionController | EP01 |
| UC-109 | Parent Invitation Expiry Job | Scheduler | WebApp | InvitationExpiryJob | EP04 |
| UC-110 | Face Enrollment Reminder Job | Scheduler | WebApp | FaceEnrollmentReminderJob | EP04 |
| UC-111 | Post Tour Retention Job | Scheduler | WebApp | PostTourRetentionJob | EP15 |
| UC-112 | Update Tracking Policy | Tour Manager | WebApp | OperationTrackingPolicyController | EP08 |
| UC-113 | View Tracking Trail Snapshot | Parent | WebApp | TrackingTrailController | EP08 |
| UC-114 | Assign Operation Plan | Admin | WebApp | OperationPlanController | EP05 |

## Legacy UC map

| Legacy UC | New UC / Status | Notes |
|---|---|---|
| UC-AUTH-01 | UC-02 | Register |
| UC-AUTH-02 | UC-01 | Login |
| UC-AUTH-03 | UC-06 | Reset Password |
| UC-ACC-01/02 | UC-07 | Update Profile (view+update) |
| UC-ACC-03 | UC-08 / UC-09 | Anonymization |
| UC-AI-01..03 | UC-71 / UC-72 | AI |
| UC-NOT-01..02 | UC-67 / UC-68 | Notifications |
| UC-NOT-03..04 | Removed / Deferred | Email/SMS fallback & policy engine deferred |
| UC-PUB-* | UC-74–UC-76, UC-106–UC-108 | Public catalog/blog/contact |
| UC-SCH-* | UC-13–UC-28, UC-93 | School booking/roster |
| UC-SAL-* | UC-13–UC-23, UC-91–UC-92 | Sales booking/contract |
| UC-PAY-01..04 | Removed | Payment/invoice out of scope |
| UC-OBS-01..05 | Removed | Observer role removed; use Guide/Teacher |
| UC-PAR-* | UC-29–UC-31, UC-42–UC-46, UC-83, UC-95–UC-96 | Parent flows |
| UC-TEA-* | UC-47–UC-66, EP07–EP10 | Teacher shares field UCs with Guide |
| UC-OPS-* / UC-TM-* | UC-32–UC-41, UC-70, UC-78, UC-97–UC-99 | Ops / closing |
| UC-TRK-* | UC-53–UC-58, UC-79–UC-80, UC-86 | Tracking |
| UC-INC-* | UC-64–UC-66 | Incidents |
| UC-MED-* / UC-LIV-* | UC-59–UC-63, UC-102–UC-103 | Media/livestream |

## Epic → UC lists

### EP01 — Public Website & Catalog Discovery
- **WF / scope:** Cross / pre-WF1
- **Primary actors:** Guest, Admin, Ops
- **UCs (7):** UC-69, UC-74, UC-75, UC-76, UC-106, UC-107, UC-108

### EP02 — Authentication, Profile & Privacy
- **WF / scope:** Cross-cutting
- **Primary actors:** All authenticated users
- **UCs (12):** UC-01, UC-02, UC-03, UC-04, UC-05, UC-06, UC-07, UC-08, UC-09, UC-10, UC-11, UC-12

### EP03 — School & Sales Booking / Proposal / Contract
- **WF / scope:** WF1
- **Primary actors:** School Representative, Sales Staff, Tour Manager
- **UCs (14):** UC-13, UC-14, UC-15, UC-16, UC-17, UC-18, UC-19, UC-20, UC-21, UC-22, UC-23, UC-91, UC-92, UC-93

### EP04 — Roster, Consent, Invitation & Parent Linking
- **WF / scope:** WF2
- **Primary actors:** Ops, School, Parent, System
- **UCs (16):** UC-24, UC-25, UC-26, UC-27, UC-28, UC-29, UC-30, UC-31, UC-42, UC-43, UC-44, UC-45, UC-46, UC-94, UC-109, UC-110

### EP05 — Operation Planning & Resource Assignment
- **WF / scope:** WF2
- **Primary actors:** Tour Operator Staff, Tour Manager, Admin
- **UCs (17):** UC-32, UC-33, UC-34, UC-35, UC-36, UC-37, UC-38, UC-39, UC-40, UC-41, UC-84, UC-85, UC-86, UC-87, UC-88, UC-89, UC-114

### EP06 — Parent Trip Experience
- **WF / scope:** WF2–WF5
- **Primary actors:** Parent
- **UCs (3):** UC-83, UC-95, UC-96

### EP07 — Field Attendance & Face
- **WF / scope:** WF3
- **Primary actors:** Tour Guide, Teacher
- **UCs (8):** UC-47, UC-48, UC-49, UC-50, UC-51, UC-52, UC-100, UC-101

### EP08 — GPS Tracking, Alerts & SOS
- **WF / scope:** WF3–WF4
- **Primary actors:** Tour Guide, Teacher, Ops, System
- **UCs (10):** UC-53, UC-54, UC-55, UC-56, UC-57, UC-58, UC-79, UC-80, UC-112, UC-113

### EP09 — Incident & Missing Student
- **WF / scope:** WF4
- **Primary actors:** Tour Guide, Teacher, Tour Manager
- **UCs (3):** UC-64, UC-65, UC-66

### EP10 — Media, Livestream & Replay
- **WF / scope:** WF3–WF4
- **Primary actors:** Tour Guide, Teacher, Parent, Ops
- **UCs (7):** UC-59, UC-60, UC-61, UC-62, UC-63, UC-102, UC-103

### EP11 — Offline Field Sync
- **WF / scope:** WF3–WF4
- **Primary actors:** Tour Guide, Teacher
- **UCs (1):** UC-77

### EP12 — Tour Closing & Evaluation
- **WF / scope:** WF5
- **Primary actors:** Tour Guide, Teacher, Ops, Tour Manager, School, Parent
- **UCs (5):** UC-70, UC-78, UC-97, UC-98, UC-99

### EP13 — Notification Delivery
- **WF / scope:** Cross-cutting
- **Primary actors:** All users
- **UCs (3):** UC-67, UC-68, UC-105

### EP14 — AI Assistant & Knowledge
- **WF / scope:** Cross-cutting
- **Primary actors:** Guest, User, Admin
- **UCs (2):** UC-71, UC-72

### EP15 — Admin, RBAC, Analytics & Jobs
- **WF / scope:** Cross-cutting
- **Primary actors:** Admin, Tour Manager, Sales, System
- **UCs (6):** UC-73, UC-81, UC-82, UC-90, UC-104, UC-111
