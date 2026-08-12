# Traceability Matrix — Epic → UC → Code

| Epic | UC ID | Feature | Actor | UI | Controller | Status |
|---|---|---|---|---|---|---|
| EP02 | UC-01 | Login | User | WebApp | AuthController | Implemented |
| EP02 | UC-02 | Register | Guest | WebApp | AuthController | Implemented |
| EP02 | UC-03 | Google Login | User | WebApp | AuthController | Implemented |
| EP02 | UC-04 | Refresh Session | User | WebApp | AuthController | Implemented |
| EP02 | UC-05 | Logout | User | WebApp | AuthController | Implemented |
| EP02 | UC-06 | Reset Password | User | WebApp | AuthController | Implemented |
| EP02 | UC-07 | Update Profile | User | WebApp | ProfileController | Implemented |
| EP02 | UC-08 | Request Account Anonymization | User | WebApp | AnonymizationController | Implemented |
| EP02 | UC-09 | Approve Anonymization Request | Admin | WebApp | AnonymizationController | Implemented |
| EP02 | UC-10 | Search Public Schools | Guest | WebApp | PublicSchoolController | Implemented |
| EP02 | UC-11 | Submit School Representative Registration | School Representative | WebApp | SchoolRepresentativeRegistrationController | Implemented |
| EP02 | UC-12 | Verify School Representative Phone | School Representative | WebApp | SchoolRepresentativeRegistrationController | Implemented |
| EP03 | UC-13 | Create Booking | School Representative | WebApp | BookingController | Implemented |
| EP03 | UC-14 | Claim Booking | Sales Staff | WebApp | BookingController | Implemented |
| EP03 | UC-15 | Decline Booking | Sales Staff | WebApp | BookingController | Implemented |
| EP03 | UC-16 | Cancel Booking | School Representative | WebApp | BookingController | Implemented |
| EP03 | UC-17 | Create Booking Version Proposal | Sales Staff | WebApp | BookingVersionController | Implemented |
| EP03 | UC-18 | Accept Booking Version | School Representative | WebApp | BookingVersionController | Implemented |
| EP03 | UC-19 | Reject Booking Version | School Representative | WebApp | BookingVersionController | Implemented |
| EP03 | UC-20 | Create Contract | Sales Staff | WebApp | ContractController | Implemented |
| EP03 | UC-21 | Upload Signed Contract | Sales Staff | WebApp | ContractController | Implemented |
| EP03 | UC-22 | Extract Contract Amounts | Sales Staff | WebApp | ContractController | Implemented |
| EP03 | UC-23 | Finalize Contract | Tour Manager | WebApp | ContractController | Implemented |
| EP04 | UC-24 | Import Roster Spreadsheet | School Representative | WebApp | RosterController | Implemented |
| EP04 | UC-25 | Add Roster Student | School Representative | WebApp | RosterController | Implemented |
| EP04 | UC-26 | Update Roster Student Medical Info | School Representative | WebApp | RosterController | Implemented |
| EP04 | UC-27 | Manage Accompanying Staff | School Representative | WebApp | RosterController | Implemented |
| EP04 | UC-28 | Confirm Operation Plan Roster | Tour Operator Staff | WebApp | OperationPlanController | Implemented |
| EP04 | UC-29 | Dispatch Parent Consent Package | School Representative | WebApp | ParentConsentController | Implemented |
| EP04 | UC-30 | Submit Public Parent Consent | Parent | WebApp PublicConsentPage | ParentConsentController | Implemented |
| EP04 | UC-31 | Face Consent Deadline Auto-Decline | System | Scheduler | FaceConsentDeadlineJob | Implemented |
| EP05 | UC-32 | Claim Operation Plan | Tour Operator Staff | WebApp | OperationPlanController | Implemented |
| EP05 | UC-33 | Submit Operation Plan for Review | Tour Operator Staff | WebApp | OperationPlanController | Implemented |
| EP05 | UC-34 | Review Operation Plan | Tour Manager | WebApp | OperationPlanController | Implemented |
| EP05 | UC-35 | Lock Operation Plan to READY | Tour Manager | WebApp | OperationPlanController | Implemented |
| EP05 | UC-36 | Start Operation Plan | Tour Operator Staff | WebApp | OperationPlanController | Implemented |
| EP05 | UC-37 | Complete Operation Plan | Tour Operator Staff | WebApp | OperationPlanController | Implemented |
| EP05 | UC-38 | Assign Student to Vehicle | Tour Operator Staff | WebApp | OperationPlanController | Implemented |
| EP05 | UC-39 | Assign Tour Guide to Vehicle | Tour Operator Staff | WebApp | OperationVehicleController | Implemented |
| EP05 | UC-40 | Upload Operation Plan Insurance | Tour Operator Staff | WebApp | OperationPlanInsuranceController | Implemented |
| EP05 | UC-41 | Manage Operation Prep Tasks | Tour Operator Staff | WebApp | OperationPrepTaskController | Implemented |
| EP04 | UC-42 | Dispatch Parent Invitations | School Representative | WebApp | ParentInvitationController | Implemented |
| EP04 | UC-43 | Accept Parent Invitation | Parent | MobileApp | InvitationActivationController | Implemented |
| EP04 | UC-44 | Link Parent to Child | Parent | MobileApp | ParentChildController | Implemented |
| EP04 | UC-45 | Verify Parent Trip Link | Parent | MobileApp | ParentChildController | Implemented |
| EP04 | UC-46 | Dispatch Accompanying Field Invitations | School Representative | WebApp | AccompanyingFieldInvitationController | Implemented |
| EP07 | UC-47 | Start Attendance Session | Tour Guide | MobileApp | AttendanceSessionController | Implemented |
| EP07 | UC-48 | Capture Face Attendance | Tour Guide | MobileApp | FaceVectorController | Implemented |
| EP07 | UC-49 | Override Attendance Record | Tour Guide | MobileApp | AttendanceSessionController | Implemented |
| EP07 | UC-50 | Close Attendance Session | Tour Guide | MobileApp | AttendanceSessionController | Implemented |
| EP07 | UC-51 | Confirm Vehicle Inspection | Tour Guide | MobileApp | AttendanceSessionController | Implemented |
| EP07 | UC-52 | Enroll Student Face Vectors | Teacher | MobileApp | FaceVectorController | Implemented |
| EP08 | UC-53 | Assign Tracking Device to Operation | Tour Operator Staff | WebApp | TrackingOperationController | Implemented |
| EP08 | UC-54 | Ingest Telemetry | GPS/LBS Device | GPS Device Gateway | TelemetryController | Implemented |
| EP08 | UC-55 | Stream Realtime Tracking | Tour Operator Staff | WebApp | TrackingRealtimeController | Implemented |
| EP08 | UC-56 | Record Vehicle Departure Journey | Tour Guide | MobileApp | VehicleJourneyController | Implemented |
| EP08 | UC-57 | Record Vehicle Arrival Journey | Tour Guide | MobileApp | VehicleJourneyController | Implemented |
| EP08 | UC-58 | Replace Tracker by QR Scan | Tour Guide | MobileApp | TrackerController | Implemented |
| EP10 | UC-59 | Upload Tour Media | Tour Guide | MobileApp | TourMediaController | Implemented |
| EP10 | UC-60 | Moderate Tour Media | Tour Manager | WebApp | TourMediaController | Implemented |
| EP10 | UC-61 | Start Livestream | Tour Guide | MobileApp | LivestreamController | Implemented |
| EP10 | UC-62 | Watch Livestream | Parent | MobileApp | LivestreamController | Implemented |
| EP10 | UC-63 | Stop Livestream | Tour Guide | MobileApp | LivestreamController | Implemented |
| EP09 | UC-64 | Report Incident | Tour Guide | MobileApp | IncidentController | Implemented |
| EP09 | UC-65 | Report Missing Student | Tour Guide | MobileApp | IncidentController | Implemented |
| EP09 | UC-66 | Escalate Resolve Incident | Tour Manager | WebApp | IncidentManagementController | Implemented |
| EP13 | UC-67 | List Notifications | User | MobileApp | NotificationController | Implemented |
| EP13 | UC-68 | Mark Notification Read | User | MobileApp | NotificationController | Implemented |
| EP01 | UC-69 | Publish Blog Post | Admin | WebApp | BlogPostController | Implemented |
| EP12 | UC-70 | Tour Closing Complete | Tour Manager | WebApp | TourClosingController | Implemented |
| EP14 | UC-71 | AI Chat Query | User | WebApp | AiQueryController | Implemented |
| EP14 | UC-72 | Manage AI Knowledge Base | Admin | WebApp | AiChatbotAdminController | Implemented |
| EP15 | UC-73 | View Analytics Dashboard | Manager | WebApp | AnalyticsController | Implemented |
| EP01 | UC-74 | Publish Tour Package | Admin | WebApp | TourPackageController | Implemented |
| EP01 | UC-75 | Manage Destination | Admin | WebApp | DestinationController | Implemented |
| EP01 | UC-76 | Manage Activity Template | Admin | WebApp | ActivityController | Implemented |
| EP11 | UC-77 | Offline Field Sync | Guide | MobileApp | OfflineSyncController | Implemented |
| EP12 | UC-78 | Tour Closing Confirm Handover | Tour Manager | WebApp | TourClosingController | Implemented |
| EP08 | UC-79 | Acknowledge Tracking Alert | Ops Lead | WebApp | TrackingAlertController | Implemented |
| EP08 | UC-80 | Send Field SOS | Guide | MobileApp | TrackingIncidentController | Implemented |
| EP15 | UC-81 | Create Staff Account | Admin | WebApp | AccountAdminController | Implemented |
| EP15 | UC-82 | Update Role Permissions | Admin | WebApp | AdminManagementController | Implemented |
| EP06 | UC-83 | Parent Current Tour Dashboard | Parent | MobileApp | ParentChildController | Implemented |
| EP05 | UC-84 | Verify Operation Plan Insurance | Tour Manager | WebApp | OperationPlanInsuranceController | Implemented |
| EP05 | UC-85 | Lock Operation Plan Roster | Ops Lead | WebApp | OperationPlanController | Implemented |
| EP05 | UC-86 | Register GPS Tracking Device | Admin | WebApp | TrackerController | Implemented |
| EP05 | UC-87 | Manage Transport Provider | Admin | WebApp | TransportProviderController | Implemented |
| EP05 | UC-88 | Manage Vehicle Fleet | Admin | WebApp | VehicleController | Implemented |
| EP05 | UC-89 | Register Tour Guide | Admin | WebApp | TourGuideController | Implemented |
| EP15 | UC-90 | Manage Managed School | Admin | WebApp | ManagedSchoolController | Implemented |
| EP03 | UC-91 | Confirm Contract Amounts | Sales Staff | WebApp | ContractController | Implemented |
| EP03 | UC-92 | Submit Contract for Review | Sales Staff | WebApp | ContractController | Implemented |
| EP03 | UC-93 | Record School Booking Rejection | School Representative | WebApp | BookingController | Implemented |
| EP04 | UC-94 | Record Staff Authorization | Ops Lead | WebApp | AuthorizationRecordController | Implemented |
| EP06 | UC-95 | Parent Submit Trip Consents | Parent | MobileApp | ParentChildController | Implemented |
| EP06 | UC-96 | Parent Enroll Linked Student Face | Parent | MobileApp | ParentChildController | Implemented |
| EP12 | UC-97 | Tour Closing Return Devices | Tour Manager | WebApp | TourClosingController | Implemented |
| EP12 | UC-98 | Tour Closing Generate Report | Tour Manager | WebApp | TourClosingController | Implemented |
| EP12 | UC-99 | Tour Closing Submit Feedback | School Representative | WebApp | TourClosingController | Implemented |
| EP07 | UC-100 | Complete Attendance Checkpoint | Guide | MobileApp | AttendanceSessionController | Implemented |
| EP07 | UC-101 | Update Pre Trip Checklist | Guide | MobileApp | AttendanceSessionController | Implemented |
| EP10 | UC-102 | Like Tour Media | Parent | MobileApp | TourMediaController | Implemented |
| EP10 | UC-103 | Get Livestream Replay | Parent | MobileApp | LivestreamController | Implemented |
| EP15 | UC-104 | Search Students And Media | Ops Lead | WebApp | SearchController | Implemented |
| EP13 | UC-105 | Register Notification Device Token | User | MobileApp | NotificationController | Implemented |
| EP01 | UC-106 | View Public Blog Post | Guest | WebApp | PublicBlogController | Implemented |
| EP01 | UC-107 | Configure Contact Site | Admin | WebApp | AdminContactConfigController | Implemented |
| EP01 | UC-108 | Get App Distribution Config | Guest | MobileApp | PublicAppDistributionController | Implemented |
| EP04 | UC-109 | Parent Invitation Expiry Job | Scheduler | WebApp | InvitationExpiryJob | Implemented |
| EP04 | UC-110 | Face Enrollment Reminder Job | Scheduler | WebApp | FaceEnrollmentReminderJob | Implemented |
| EP15 | UC-111 | Post Tour Retention Job | Scheduler | WebApp | PostTourRetentionJob | Implemented |
| EP08 | UC-112 | Update Tracking Policy | Tour Manager | WebApp | OperationTrackingPolicyController | Implemented |
| EP08 | UC-113 | View Tracking Trail Snapshot | Parent | WebApp | TrackingTrailController | Implemented |
| EP05 | UC-114 | Assign Operation Plan | Admin | WebApp | OperationPlanController | Implemented |

## Explicitly removed / out of scope

| Item | Status | Notes |
|---|---|---|
| Observer role & UC-OBS-* | Removed | Use Tour Guide / Teacher |
| Invoice / Payment UC-PAY-* | Out of scope | No invoice module |
| Document portal | Deferred | Consent/authorization records instead |
| Notification email/SMS fallback | Deferred | In-app + FCM only |
