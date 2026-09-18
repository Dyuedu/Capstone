# CAPSTONE PROJECT REPORT

# Report 4 - Software Design Specification

## VentourKids - Kids' Tour Booking and Monitoring System (KTBMS)

**Group:** SU26-SEP490_G70  
**Document:** Software Design Specification (SDS)  
**Hanoi, August 2026**

---

# Table of Contents

- [Record of Changes](#record-of-changes)
- [1. High Level Design](#1-high-level-design)
  - [1.1 Architecture](#11-architecture)
  - [1.2 Package Diagrams](#12-package-diagrams)
  - [1.3 Database Design](#13-database-design)
- [2. Detailed Design](#2-detailed-design)
  - [2.1 Login](#21-login)
  - [2.2 Register](#22-register)
  - [2.3 Google Login](#23-google-login)
  - [2.4 Refresh Session](#24-refresh-session)
  - [2.5 Logout](#25-logout)
  - [2.6 Reset Password](#26-reset-password)
  - [2.7 Update Profile](#27-update-profile)
  - [2.8 Request Account Anonymization](#28-request-account-anonymization)
  - [2.9 Approve Anonymization Request](#29-approve-anonymization-request)
  - [2.10 Search Public Schools](#210-search-public-schools)
  - [2.11 Submit School Representative Registration](#211-submit-school-representative-registration)
  - [2.12 Verify School Representative Phone](#212-verify-school-representative-phone)
  - [2.13 Create Booking](#213-create-booking)
  - [2.14 Claim Booking](#214-claim-booking)
  - [2.15 Decline Booking](#215-decline-booking)
  - [2.16 Cancel Booking](#216-cancel-booking)
  - [2.17 Create Booking Version Proposal](#217-create-booking-version-proposal)
  - [2.18 Accept Booking Version](#218-accept-booking-version)
  - [2.19 Reject Booking Version](#219-reject-booking-version)
  - [2.20 Create Contract](#220-create-contract)
  - [2.21 Upload Signed Contract](#221-upload-signed-contract)
  - [2.22 Extract Contract Amounts](#222-extract-contract-amounts)
  - [2.23 Finalize Contract](#223-finalize-contract)
  - [2.24 Import Roster Spreadsheet](#224-import-roster-spreadsheet)
  - [2.25 Add Roster Student](#225-add-roster-student)
  - [2.26 Update Roster Student Medical Info](#226-update-roster-student-medical-info)
  - [2.27 Manage Accompanying Staff](#227-manage-accompanying-staff)
  - [2.28 Confirm Operation Plan Roster](#228-confirm-operation-plan-roster)
  - [2.29 Dispatch Parent Consent Package](#229-dispatch-parent-consent-package)
  - [2.30 Submit Public Parent Consent](#230-submit-public-parent-consent)
  - [2.31 Face Consent Deadline Auto-Decline](#231-face-consent-deadline-auto-decline)
  - [2.32 Claim Operation Plan](#232-claim-operation-plan)
  - [2.33 Submit Operation Plan for Review](#233-submit-operation-plan-for-review)
  - [2.34 Review Operation Plan](#234-review-operation-plan)
  - [2.35 Lock Operation Plan to READY](#235-lock-operation-plan-to-ready)
  - [2.36 Start Operation Plan](#236-start-operation-plan)
  - [2.37 Complete Operation Plan](#237-complete-operation-plan)
  - [2.38 Assign Student to Vehicle](#238-assign-student-to-vehicle)
  - [2.39 Assign Tour Guide to Vehicle](#239-assign-tour-guide-to-vehicle)
  - [2.40 Upload Operation Plan Insurance](#240-upload-operation-plan-insurance)
  - [2.41 Manage Operation Prep Tasks](#241-manage-operation-prep-tasks)
  - [2.42 Dispatch Parent Invitations](#242-dispatch-parent-invitations)
  - [2.43 Accept Parent Invitation](#243-accept-parent-invitation)
  - [2.44 Link Parent to Child](#244-link-parent-to-child)
  - [2.45 Verify Parent Trip Link](#245-verify-parent-trip-link)
  - [2.46 Dispatch Accompanying Field Invitations](#246-dispatch-accompanying-field-invitations)
  - [2.47 Start Attendance Session](#247-start-attendance-session)
  - [2.48 Capture Face Attendance](#248-capture-face-attendance)
  - [2.49 Override Attendance Record](#249-override-attendance-record)
  - [2.50 Close Attendance Session](#250-close-attendance-session)
  - [2.51 Confirm Vehicle Inspection](#251-confirm-vehicle-inspection)
  - [2.52 Enroll Student Face Vectors](#252-enroll-student-face-vectors)
  - [2.53 Assign Tracking Device to Operation](#253-assign-tracking-device-to-operation)
  - [2.54 Ingest Telemetry](#254-ingest-telemetry)
  - [2.55 Stream Realtime Tracking](#255-stream-realtime-tracking)
  - [2.56 Record Vehicle Departure Journey](#256-record-vehicle-departure-journey)
  - [2.57 Record Vehicle Arrival Journey](#257-record-vehicle-arrival-journey)
  - [2.58 Replace Tracker by QR Scan](#258-replace-tracker-by-qr-scan)
  - [2.59 Upload Tour Media](#259-upload-tour-media)
  - [2.60 Moderate Tour Media](#260-moderate-tour-media)
  - [2.61 Start Livestream](#261-start-livestream)
  - [2.62 Watch Livestream](#262-watch-livestream)
  - [2.63 Stop Livestream](#263-stop-livestream)
  - [2.64 Report Incident](#264-report-incident)
  - [2.65 Report Missing Student](#265-report-missing-student)
  - [2.66 Escalate Resolve Incident](#266-escalate-resolve-incident)
  - [2.67 List Notifications](#267-list-notifications)
  - [2.68 Mark Notification Read](#268-mark-notification-read)
  - [2.69 Publish Blog Post](#269-publish-blog-post)
  - [2.70 Tour Closing Complete](#270-tour-closing-complete)
  - [2.71 AI Chat Query](#271-ai-chat-query)
  - [2.72 Manage AI Knowledge Base](#272-manage-ai-knowledge-base)
  - [2.73 View Analytics Dashboard](#273-view-analytics-dashboard)
  - [2.74 Publish Tour Package](#274-publish-tour-package)
  - [2.75 Manage Destination](#275-manage-destination)
  - [2.76 Manage Activity Template](#276-manage-activity-template)
  - [2.77 Offline Field Sync](#277-offline-field-sync)
  - [2.78 Tour Closing Confirm Handover](#278-tour-closing-confirm-handover)
  - [2.79 Acknowledge Tracking Alert](#279-acknowledge-tracking-alert)
  - [2.80 Send Field SOS](#280-send-field-sos)
  - [2.81 Create Staff Account](#281-create-staff-account)
  - [2.82 Update Role Permissions](#282-update-role-permissions)
  - [2.83 Parent Current Tour Dashboard](#283-parent-current-tour-dashboard)
  - [2.84 Verify Operation Plan Insurance](#284-verify-operation-plan-insurance)
  - [2.85 Lock Operation Plan Roster](#285-lock-operation-plan-roster)
  - [2.86 Register GPS Tracking Device](#286-register-gps-tracking-device)
  - [2.87 Manage Transport Provider](#287-manage-transport-provider)
  - [2.88 Manage Vehicle Fleet](#288-manage-vehicle-fleet)
  - [2.89 Register Tour Guide](#289-register-tour-guide)
  - [2.90 Manage Managed School](#290-manage-managed-school)
  - [2.91 Confirm Contract Amounts](#291-confirm-contract-amounts)
  - [2.92 Submit Contract for Review](#292-submit-contract-for-review)
  - [2.93 Record School Booking Rejection](#293-record-school-booking-rejection)
  - [2.94 Record Staff Authorization](#294-record-staff-authorization)
  - [2.95 Parent Submit Trip Consents](#295-parent-submit-trip-consents)
  - [2.96 Parent Enroll Linked Student Face](#296-parent-enroll-linked-student-face)
  - [2.97 Tour Closing Return Devices](#297-tour-closing-return-devices)
  - [2.98 Tour Closing Generate Report](#298-tour-closing-generate-report)
  - [2.99 Tour Closing Submit Feedback](#299-tour-closing-submit-feedback)
  - [2.100 Complete Attendance Checkpoint](#2100-complete-attendance-checkpoint)
  - [2.101 Update Pre Trip Checklist](#2101-update-pre-trip-checklist)
  - [2.102 Like Tour Media](#2102-like-tour-media)
  - [2.103 Get Livestream Replay](#2103-get-livestream-replay)
  - [2.104 Search Students And Media](#2104-search-students-and-media)
  - [2.105 Register Notification Device Token](#2105-register-notification-device-token)
  - [2.106 View Public Blog Post](#2106-view-public-blog-post)
  - [2.107 Configure Contact Site](#2107-configure-contact-site)
  - [2.108 Get App Distribution Config](#2108-get-app-distribution-config)
  - [2.109 Parent Invitation Expiry Job](#2109-parent-invitation-expiry-job)
  - [2.110 Face Enrollment Reminder Job](#2110-face-enrollment-reminder-job)
  - [2.111 Post Tour Retention Job](#2111-post-tour-retention-job)
  - [2.112 Update Tracking Policy](#2112-update-tracking-policy)
  - [2.113 View Tracking Trail Snapshot](#2113-view-tracking-trail-snapshot)
  - [2.114 Assign Operation Plan](#2114-assign-operation-plan)
- [3. Class Specifications](#3-class-specifications)
  - [3.1 Controllers](#31-controllers)
  - [3.2 Services](#32-services)
- [4. Integrations and Algorithms](#4-integrations-and-algorithms)
  - [4.1 Integrations](#41-integrations)
  - [4.2 Algorithms](#42-algorithms)

---

# Record of Changes

| Date | A, M, D | In charge | Change Description |
|---|---|---|---|
| 07/08/2026 | A | G70 | Create complete Report 4 Software Design Specification (SDS) markdown: HLD architecture/packages/DB (58 tables), detailed design for 70 features with class & sequence diagrams, class specifications, integrations and algorithms. |
| 07/08/2026 | M | G70 | Upgrade SDS diagrams (v2): service interfaces/impl, DTO/entity stereotypes, richer PlantUML relations, activate/deactivate sequences with alt/else and opt for all 70 features. |
| 07/08/2026 | M | G70 | Deepen all 70 sequence diagrams to SDS-reference depth: 8–13 lifelines, nested alt/opt/loop, validators/state machines/events/integrations; hand-written flows for auth, booking, READY lock, consent, face, telemetry (`sds_rich_sequences.py`). |
| 08/08/2026 | A | G70 | Add 18 SDS detailed-design features (2.71–2.88): AI chat/knowledge, analytics, tour catalog, offline sync, tour closing handover, tracking alert/SOS, admin RBAC, parent dashboard, insurance verify, roster lock, GPS device/fleet resources. |
| 08/08/2026 | A | G70 | Add 26 SDS detailed-design features (2.89–2.114): tour guide/school master, contract amounts/review, school rejection, staff auth, parent consent/face-link, tour closing devices/report/feedback, attendance checkpoint/pretrip, media like, livestream replay, search, notify tokens, public blog/contact/app distribution, retention/expiry jobs, tracking policy/trail, assign op-plan. |

*A - Added; M - Modified; D - Deleted*

---

# 1. High Level Design

This section describes the VentourKids high-level architecture, package structure across API/Web/Mobile, and the relational database design derived from `scripts/public_backup.sql`.

## 1.1 Architecture

VentourKids is a multi-client system: a **React** web portal, a **Flutter** mobile app, and a **Spring Boot** API backed by **PostgreSQL** and **Redis**, with integrations for **MQTT** telemetry, **AWS S3**, **LiveKit**, **InsightFace**, **FCM**, **Map4D**, **OpenAI**, and **SMTP/SMS**.

**Figure 1.1 — System Architecture**

```plantuml
@startuml
title VentourKids System Architecture
skinparam componentStyle rectangle
skinparam shadowing false

actor Parent
actor "School Rep / Sales / Ops / Admin" as WebUser
actor "Guide / Teacher" as FieldUser
node "GPS/LBS Device" as Device

rectangle "VentourKids Web\n(React / Vite)" as Web
rectangle "VentourKids Mobile\n(Flutter)" as Mobile
rectangle "Spring Boot API\n(com.ventourkids)" as API

database "PostgreSQL" as PG
database "Redis" as Redis
queue "Kafka" as Kafka
queue "MQTT Broker" as MQTT

rectangle "AWS S3" as S3
rectangle "LiveKit" as LiveKit
rectangle "InsightFace" as InsightFace
rectangle "FCM" as FCM
rectangle "Map4D" as Map4D
rectangle "OpenAI / Gemini" as AI
rectangle "SMTP / SMS" as Notify
rectangle "VietOCR" as VietOCR

WebUser --> Web
Parent --> Mobile
Parent --> Web : public consent page
FieldUser --> Mobile
Mobile --> API
Web --> API
Device --> API : HTTPS telemetry
Device --> MQTT : optional MQTT telemetry
MQTT --> API

API --> PG
API --> Redis
API --> Kafka
API --> S3
API --> LiveKit
API --> InsightFace
API --> FCM
API --> Map4D
API --> AI
API --> Notify
API --> VietOCR

note right of API
Web React + Mobile Flutter clients
call Spring Boot REST/SSE APIs.
Integrations: Postgres, Redis, MQTT,
S3, LiveKit, InsightFace, FCM,
Map4D, OpenAI, SMTP/SMS, VietOCR, Kafka.
end note
@enduml
```

## 1.2 Package Diagrams

### 1.2.1 API (`com.ventourkids`)

```plantuml
@startuml
title ventourkid-api Package Diagram (com.ventourkids)
skinparam packageStyle rectangle
skinparam shadowing false
left to right direction
component "VentourKidsApplication" as App
package "com.ventourkids" {
  package "features" as F {
    component "aiassistant" as F_aiassistant
    component "analytics" as F_analytics
    component "appdistribution" as F_appdistribution
    component "attendance" as F_attendance
    component "authorization" as F_authorization
    component "booking" as F_booking
    component "consent" as F_consent
    component "contact" as F_contact
    component "document" as F_document
    component "facevector" as F_facevector
    component "identity" as F_identity
    component "incident" as F_incident
    component "livestream" as F_livestream
    component "media" as F_media
    component "notification" as F_notification
    component "offline" as F_offline
    component "parent" as F_parent
    component "profile" as F_profile
    component "retention" as F_retention
    component "roster" as F_roster
    component "schoolregistration" as F_schoolregistration
    component "search" as F_search
    component "tour" as F_tour
    component "tourclosing" as F_tourclosing
    component "tracking" as F_tracking
  }
  package "management" as M {
    component "account" as M_account
    component "activity" as M_activity
    component "admin" as M_admin
    component "auditlog" as M_auditlog
    component "blog" as M_blog
    component "contract" as M_contract
    component "destination" as M_destination
    component "gpsdevice" as M_gpsdevice
    component "incidentreview" as M_incidentreview
    component "invoice" as M_invoice
    component "mediareview" as M_mediareview
    component "operationplan" as M_operationplan
    component "report" as M_report
    component "rolepermission" as M_rolepermission
    component "sales" as M_sales
    component "school" as M_school
    component "systemconfig" as M_systemconfig
    component "tourcatalog" as M_tourcatalog
    component "tourguide" as M_tourguide
    component "transportsupplier" as M_transportsupplier
  }
  package "integration" as I {
    component "email" as I_email
    component "face" as I_face
    component "gemini" as I_gemini
    component "insightface" as I_insightface
    component "kafka" as I_kafka
    component "livestream" as I_livestream
    component "mail" as I_mail
    component "map" as I_map
    component "map4d" as I_map4d
    component "oauth" as I_oauth
    component "openai" as I_openai
    component "search" as I_search
    component "sms" as I_sms
    component "storage" as I_storage
    component "vietocr" as I_vietocr
  }
  package "common" as C {
    component "api"
    component "dto"
    component "exception"
    component "pagination"
    component "util"
    component "validation"
  }
  package "config" as CFG {
    component "openapi"
    component "scheduler"
    component "security"
    component "storage"
    component "web"
  }
  package "security" as SEC {
    component "annotation"
    component "currentuser"
    component "jwt"
    component "permission"
  }
}
App --> CFG
App --> C
App --> SEC
App --> F
App --> M
App --> I
F ..> C
F ..> SEC
F ..> I
M ..> C
M ..> SEC
M ..> I
@enduml
```

**Table 1.2.1a — `features` packages**

| No | Package | Description |
|---:|---|---|
| 1 | `aiassistant` | AI chatbot conversations and admin knowledge tools |
| 2 | `analytics` | Operational analytics endpoints |
| 3 | `appdistribution` | Public mobile app distribution links |
| 4 | `attendance` | Attendance sessions, checklist, vehicle inspection |
| 5 | `authorization` | Authorization records and parent FACE consent |
| 6 | `booking` | Bookings, versions, and contracts |
| 7 | `consent` | Consent-related helpers |
| 8 | `contact` | Public/admin contact configuration |
| 9 | `document` | Document metadata handling |
| 10 | `facevector` | Face enrollment and face attendance capture |
| 11 | `identity` | Auth, profile, anonymization, managed schools |
| 12 | `incident` | Field incident reporting |
| 13 | `livestream` | LiveKit livestream sessions |
| 14 | `media` | Tour media upload and moderation hooks |
| 15 | `notification` | In-app notifications and device tokens |
| 16 | `offline` | Offline sync endpoints |
| 17 | `parent` | Parent invitations, child links, field invitations |
| 18 | `profile` | User profile feature glue |
| 19 | `retention` | Data retention policies |
| 20 | `roster` | Roster import and student/accompanying management |
| 21 | `schoolregistration` | Public school search and representative registration |
| 22 | `search` | Search integrations |
| 23 | `tour` | Tour-facing feature helpers |
| 24 | `tourclosing` | Tour closing checklist and completion |
| 25 | `tracking` | Telemetry, journeys, realtime tracking |

**Table 1.2.1b — `management` packages**

| No | Package | Description |
|---:|---|---|
| 1 | `account` | Account administration |
| 2 | `activity` | Activity templates |
| 3 | `admin` | Admin management and S3 admin tools |
| 4 | `auditlog` | Audit log management |
| 5 | `blog` | Blog posts and public blog APIs |
| 6 | `contract` | Contract management helpers (management layer) |
| 7 | `destination` | Destination catalog |
| 8 | `gpsdevice` | GPS tracker inventory (TrackerController) |
| 9 | `incidentreview` | Incident management/review queue |
| 10 | `invoice` | Invoice management |
| 11 | `mediareview` | Media review queue |
| 12 | `operationplan` | Operation plans, vehicles, insurance, prep tasks |
| 13 | `report` | Operational reports |
| 14 | `rolepermission` | Roles and permissions |
| 15 | `sales` | Sales management views |
| 16 | `school` | School management |
| 17 | `systemconfig` | System configuration |
| 18 | `tourcatalog` | Tour packages catalog |
| 19 | `tourguide` | Tour guide management |
| 20 | `transportsupplier` | Transport providers and vehicles |

**Table 1.2.1c — `integration` packages**

| No | Package | Description |
|---:|---|---|
| 1 | `email` | Email sending adapters |
| 2 | `face` | Face recognition client facades |
| 3 | `gemini` | Gemini AI client |
| 4 | `insightface` | InsightFace service client |
| 5 | `kafka` | Kafka producers/consumers |
| 6 | `livestream` | LiveKit integration |
| 7 | `mail` | Mail templates/transport |
| 8 | `map` | Map provider abstractions |
| 9 | `map4d` | Map4D places/geocoding |
| 10 | `oauth` | OAuth/Google token verification |
| 11 | `openai` | OpenAI client |
| 12 | `search` | Search engine integration |
| 13 | `sms` | SMS gateway |
| 14 | `storage` | S3/object storage |
| 15 | `vietocr` | VietOCR contract amount extraction |

Shared foundation packages: `common` (api, dto, exception, pagination, util, validation), `config` (openapi, scheduler, security, storage, web), and `security` (annotation, currentuser, jwt, permission).

### 1.2.2 Web (`src/features/*`)

```plantuml
@startuml
title ventourkid-web Package Diagram (src/features)
skinparam packageStyle rectangle
skinparam shadowing false
package "src" {
  package "features" as WF {
    component "activity" as W_activity
    component "ai-assistant" as W_ai_assistant
    component "analytics" as W_analytics
    component "attendance" as W_attendance
    component "auth" as W_auth
    component "blog" as W_blog
    component "booking" as W_booking
    component "consent" as W_consent
    component "dashboard" as W_dashboard
    component "destination" as W_destination
    component "document" as W_document
    component "face-ops" as W_face_ops
    component "identity" as W_identity
    component "incident" as W_incident
    component "legal" as W_legal
    component "livestream" as W_livestream
    component "marketing" as W_marketing
    component "media" as W_media
    component "notification" as W_notification
    component "operation-plan" as W_operation_plan
    component "profile" as W_profile
    component "resource" as W_resource
    component "roster" as W_roster
    component "school" as W_school
    component "tourpackage" as W_tourpackage
    component "tracking" as W_tracking
  }
  package "shared" as WS
  package "app" as WA
}
WA --> WF
WF ..> WS
@enduml
```

**Table 1.2.2 — Web feature packages**

| No | Package | Description |
|---:|---|---|
| 1 | `activity` | Activity management UI |
| 2 | `ai-assistant` | AI assistant chat UI |
| 3 | `analytics` | Analytics dashboards |
| 4 | `attendance` | Attendance monitoring (web) |
| 5 | `auth` | Login/register/session UI |
| 6 | `blog` | Blog authoring and public pages |
| 7 | `booking` | School booking and sales workflows |
| 8 | `consent` | Consent status and dispatch UI |
| 9 | `dashboard` | Role dashboards |
| 10 | `destination` | Destination catalog UI |
| 11 | `document` | Document management UI |
| 12 | `face-ops` | Face operations console |
| 13 | `identity` | Identity/account admin UI |
| 14 | `incident` | Incident review UI |
| 15 | `legal` | Legal pages |
| 16 | `livestream` | Livestream ops UI |
| 17 | `marketing` | Marketing landing content |
| 18 | `media` | Media moderation UI |
| 19 | `notification` | Notification center |
| 20 | `operation-plan` | Operation plan workspace |
| 21 | `profile` | User profile settings |
| 22 | `resource` | Shared resource screens |
| 23 | `roster` | Roster import/edit UI |
| 24 | `school` | School management UI |
| 25 | `tourpackage` | Tour package catalog UI |
| 26 | `tracking` | Realtime tracking map UI |

### 1.2.3 Mobile (`lib/features/*`)

```plantuml
@startuml
title ventourkid-mobile Package Diagram (lib/features)
skinparam packageStyle rectangle
skinparam shadowing false
package "lib" {
  package "features" as MF {
    component "ai_assistant" as M_ai_assistant
    component "attendance" as M_attendance
    component "auth" as M_auth
    component "child-linking" as M_child_linking
    component "consent" as M_consent
    component "document" as M_document
    component "face_attendance" as M_face_attendance
    component "guide" as M_guide
    component "identity" as M_identity
    component "incident" as M_incident
    component "livestream" as M_livestream
    component "media" as M_media
    component "newsfeed" as M_newsfeed
    component "notification" as M_notification
    component "offline_sync" as M_offline_sync
    component "parent" as M_parent
    component "profile" as M_profile
    component "teacher" as M_teacher
    component "tour" as M_tour
    component "tour_closing" as M_tour_closing
    component "tracking" as M_tracking
    component "vehicle_inspection" as M_vehicle_inspection
  }
  package "core" as MC
  package "shared" as MS
}
MF ..> MC
MF ..> MS
@enduml
```

**Table 1.2.3 — Mobile feature packages**

| No | Package | Description |
|---:|---|---|
| 1 | `ai_assistant` | In-app AI assistant |
| 2 | `attendance` | Guide/teacher attendance flows |
| 3 | `auth` | Mobile authentication |
| 4 | `child-linking` | Parent-child linking |
| 5 | `consent` | Consent-related mobile screens |
| 6 | `document` | Document viewing |
| 7 | `face_attendance` | Face capture attendance |
| 8 | `guide` | Tour guide home/tools |
| 9 | `identity` | Identity/profile glue |
| 10 | `incident` | Field incident reporting |
| 11 | `livestream` | Start/watch livestream |
| 12 | `media` | Tour media capture/upload |
| 13 | `newsfeed` | News/blog feed |
| 14 | `notification` | Push/in-app notifications |
| 15 | `offline_sync` | Offline sync |
| 16 | `parent` | Parent home and trip views |
| 17 | `profile` | Profile settings |
| 18 | `teacher` | Teacher tools |
| 19 | `tour` | Tour detail screens |
| 20 | `tour_closing` | Tour closing mobile steps |
| 21 | `tracking` | Field tracking / QR replace |
| 22 | `vehicle_inspection` | Vehicle inspection checklist |

## 1.3 Database Design

The database design below is generated from the PostgreSQL schema dump `scripts/public_backup.sql` and covers **58** application tables in the `public` schema. Each subsection lists columns with PK/FK/UN/NN markers.

### 1.3.1 `account_roles`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | account_id | Y | accounts.id |  | Y | Foreign key to accounts |
| 2 | role_id | Y | roles.id |  | Y | Foreign key to roles |
| 3 | assigned_at |  |  |  | Y | Assigned timestamp |

### 1.3.2 `accounts`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | phone_number |  |  | Y |  | Phone Number |
| 3 | password_hash |  |  |  |  | Password hash |
| 4 | full_name |  |  |  |  | Full Name |
| 5 | status |  |  |  | Y | Status |
| 6 | created_at |  |  |  | Y | Created timestamp |
| 7 | updated_at |  |  |  | Y | Updated timestamp |
| 8 | username |  |  | Y |  | Username |
| 9 | email |  |  |  |  | Email |
| 10 | terms_accepted_at |  |  |  |  | Terms Accepted timestamp |
| 11 | terms_version |  |  |  |  | Terms Version |
| 12 | auth_provider |  |  |  | Y | Auth Provider |
| 13 | must_change_password |  |  |  | Y | Must Change Password |
| 14 | invitation_activated_at |  |  |  |  | Invitation Activated timestamp |

### 1.3.3 `activity_templates`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | created_at |  |  |  | Y | Created timestamp |
| 3 | detail |  |  |  |  | Detail |
| 4 | name |  |  |  | Y | Name |
| 5 | status |  |  |  | Y | Status |
| 6 | updated_at |  |  |  | Y | Updated timestamp |
| 7 | destination_id |  | destinations.id |  | Y | Foreign key to destinations |
| 8 | kind |  |  |  | Y | Kind |
| 9 | name_i18n |  |  |  |  | Name I18n |
| 10 | description_i18n |  |  |  |  | Description I18n |
| 11 | learning_objective_i18n |  |  |  |  | Learning Objective I18n |

### 1.3.4 `ai_conversation`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | account_id |  | accounts.id |  |  | Foreign key to accounts |
| 3 | created_at |  |  |  | Y | Created timestamp |
| 4 | session_id |  |  | Y | Y | Session ID |
| 5 | status |  |  |  | Y | Status |
| 6 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.5 `ai_knowledge_chunk`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | answer |  |  |  | Y | Answer |
| 3 | audience |  |  |  | Y | Audience |
| 4 | chunk_key |  |  | Y | Y | Chunk Key |
| 5 | created_at |  |  |  | Y | Created timestamp |
| 6 | enabled |  |  |  | Y | Enabled |
| 7 | placeholder |  |  |  | Y | Placeholder |
| 8 | question |  |  |  | Y | Question |
| 9 | section |  |  |  | Y | Section |
| 10 | sort_order |  |  |  | Y | Sort Order |
| 11 | source_ref |  |  |  |  | Source Ref |
| 12 | source_type |  |  |  | Y | Source Type |
| 13 | updated_at |  |  |  | Y | Updated timestamp |
| 14 | updated_by |  | accounts.id |  |  | Foreign key to accounts |
| 15 | embedding |  |  |  |  | Embedding |
| 16 | embedding_model |  |  |  |  | Embedding Model |
| 17 | embedding_content_hash |  |  |  |  | Embedding Content hash |
| 18 | document_metadata_id |  | document_metadata.id |  |  | Foreign key to document_metadata |

### 1.3.6 `ai_message`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | content |  |  |  | Y | Content |
| 3 | conversation_id |  | ai_conversation.id |  | Y | Foreign key to ai_conversation |
| 4 | created_at |  |  |  | Y | Created timestamp |
| 5 | grounded |  |  |  |  | Grounded |
| 6 | response_type |  |  |  |  | Response Type |
| 7 | role |  |  |  | Y | Role |

### 1.3.7 `attendance_records`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | session_id |  | attendance_sessions.id | Y | Y | Foreign key to attendance_sessions |
| 3 | student_id |  |  | Y | Y | Student ID |
| 4 | final_status |  |  |  | Y | Status |
| 5 | method |  |  |  | Y | Method |
| 6 | confidence |  |  |  |  | Confidence |
| 7 | source_match_log_id |  |  |  |  | Source Match Log ID |
| 8 | override_reason |  |  |  |  | Override Reason |
| 9 | overridden_by |  | accounts.id |  |  | Foreign key to accounts |
| 10 | overridden_at |  |  |  |  | Overridden timestamp |
| 11 | recorded_at |  |  |  |  | Recorded timestamp |
| 12 | created_at |  |  |  | Y | Created timestamp |
| 13 | updated_at |  |  |  | Y | Updated timestamp |
| 14 | checkpoint_id |  | operation_checkpoints.id | Y |  | Foreign key to operation_checkpoints |

### 1.3.8 `attendance_sessions`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | tour_id |  |  | Y | Y | Tour ID |
| 3 | school_id |  |  |  |  | School ID |
| 4 | session_type |  |  |  | Y | Session Type |
| 5 | status |  |  |  | Y | Status |
| 6 | started_by |  | accounts.id |  | Y | Foreign key to accounts |
| 7 | closed_by |  | accounts.id |  |  | Foreign key to accounts |
| 8 | started_at |  |  |  | Y | Started timestamp |
| 9 | closed_at |  |  |  |  | Closed timestamp |
| 10 | summary |  |  |  |  | Summary |
| 11 | created_at |  |  |  | Y | Created timestamp |
| 12 | updated_at |  |  |  | Y | Updated timestamp |
| 13 | operation_checkpoint_id |  | operation_checkpoints.id | Y |  | Foreign key to operation_checkpoints |
| 14 | operation_vehicle_id |  | operation_vehicles.id | Y |  | Foreign key to operation_vehicles |
| 15 | operation_plan_item_id |  | operation_plan_items.id |  |  | Foreign key to operation_plan_items |
| 16 | session_name |  |  |  |  | Session Name |

### 1.3.9 `audit_logs`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | domain |  |  |  | Y | Domain |
| 3 | action |  |  |  | Y | Action |
| 4 | actor_account_id |  | accounts.id |  |  | Foreign key to accounts |
| 5 | target_id |  |  |  |  | Target ID |
| 6 | target_type |  |  |  |  | Target Type |
| 7 | from_status |  |  |  |  | Status |
| 8 | to_status |  |  |  |  | Status |
| 9 | reason |  |  |  |  | Reason |
| 10 | payload |  |  |  |  | Payload |
| 11 | created_at |  |  |  | Y | Created timestamp |

### 1.3.10 `authorization_records`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | operation_plan_id |  | operation_plans.id |  | Y | Foreign key to operation_plans |
| 3 | roster_student_id |  | booking_roster_students.id |  | Y | Foreign key to booking_roster_students |
| 4 | scope |  |  |  | Y | Scope |
| 5 | authorized |  |  |  | Y | Authorized |
| 6 | confirmation_channel |  |  |  | Y | Confirmation Channel |
| 7 | confirmation_note |  |  |  |  | Confirmation Note |
| 8 | reason |  |  |  |  | Reason |
| 9 | evidence_document_id |  |  |  |  | Evidence Document ID |
| 10 | confirmed_by |  |  |  |  | Confirmed By |
| 11 | confirmed_at |  |  |  | Y | Confirmed timestamp |
| 12 | superseded_at |  |  |  |  | Superseded timestamp |
| 13 | created_at |  |  |  | Y | Created timestamp |
| 14 | consent_proof |  |  |  | Y | Consent Proof |

### 1.3.11 `blog_posts`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | author_id |  | accounts.id |  | Y | Foreign key to accounts |
| 3 | author_name |  |  |  | Y | Author Name |
| 4 | category |  |  |  | Y | Category |
| 5 | content |  |  |  | Y | Content |
| 6 | cover_image_url |  |  |  |  | Cover Image URL |
| 7 | created_at |  |  |  | Y | Created timestamp |
| 8 | excerpt |  |  |  | Y | Excerpt |
| 9 | published_at |  |  |  |  | Published timestamp |
| 10 | slug |  |  | Y | Y | Slug |
| 11 | status |  |  |  | Y | Status |
| 12 | title |  |  |  | Y | Title |
| 13 | updated_at |  |  |  | Y | Updated timestamp |
| 14 | media |  |  |  | Y | Media |
| 15 | interactions |  |  |  | Y | Interactions |
| 16 | title_i18n |  |  |  |  | Title I18n |
| 17 | excerpt_i18n |  |  |  |  | Excerpt I18n |
| 18 | content_i18n |  |  |  |  | Content I18n |

### 1.3.12 `booking_roster_accompanying`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | school_id |  | schools.id |  | Y | Foreign key to schools |
| 3 | import_batch_id |  | roster_import_batches.id |  |  | Foreign key to roster_import_batches |
| 4 | operation_plan_id |  | operation_plans.id | Y | Y | Foreign key to operation_plans |
| 5 | row_number |  |  |  |  | Row Number |
| 6 | participant_role |  |  |  | Y | Participant Role |
| 7 | full_name_encrypted |  |  |  | Y | Full Name Encrypted |
| 8 | full_name_masked |  |  |  |  | Full Name Masked |
| 9 | phone_encrypted |  |  |  |  | Phone Encrypted |
| 10 | phone_masked |  |  |  |  | Phone Masked |
| 11 | phone_hash |  |  |  |  | Phone hash |
| 12 | accompanying_identity_hash |  |  | Y | Y | Accompanying Identity hash |
| 13 | assigned_class_name |  |  |  |  | Assigned Class Name |
| 14 | operation_vehicle_id |  | operation_vehicles.id |  |  | Foreign key to operation_vehicles |
| 15 | roster_status |  |  |  | Y | Status |
| 16 | account_provision_status |  |  |  | Y | Status |
| 17 | retention_expires_at |  |  |  | Y | Retention Expires timestamp |
| 18 | anonymized_at |  |  |  |  | Anonymized timestamp |
| 19 | account_id |  | accounts.id |  |  | Foreign key to accounts |
| 20 | user_profile_id |  | user_profiles.id |  |  | Foreign key to user_profiles |
| 21 | created_at |  |  |  | Y | Created timestamp |
| 22 | updated_at |  |  |  | Y | Updated timestamp |
| 23 | email_encrypted |  |  |  |  | Email Encrypted |

### 1.3.13 `booking_roster_students`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | school_id |  | schools.id |  | Y | Foreign key to schools |
| 3 | import_batch_id |  | roster_import_batches.id |  | Y | Foreign key to roster_import_batches |
| 4 | row_number |  |  |  | Y | Row Number |
| 5 | full_name_encrypted |  |  |  | Y | Full Name Encrypted |
| 6 | full_name_masked |  |  |  |  | Full Name Masked |
| 7 | date_of_birth_encrypted |  |  |  |  | Date Of Birth Encrypted |
| 8 | gender |  |  |  |  | Gender |
| 9 | student_code_hash |  |  | Y |  | Student Code hash |
| 10 | roster_identity_hash |  |  | Y | Y | Roster Identity hash |
| 11 | class_name |  |  |  | Y | Class Name |
| 12 | normalized_class_name |  |  |  | Y | Normalized Class Name |
| 13 | parent_name_encrypted |  |  |  |  | Parent Name Encrypted |
| 14 | parent_phone_encrypted |  |  |  |  | Parent Phone Encrypted |
| 15 | parent_phone_masked |  |  |  |  | Parent Phone Masked |
| 16 | notes_encrypted |  |  |  |  | Notes Encrypted |
| 17 | roster_status |  |  |  | Y | Status |
| 18 | retention_expires_at |  |  |  | Y | Retention Expires timestamp |
| 19 | anonymized_at |  |  |  |  | Anonymized timestamp |
| 20 | created_at |  |  |  | Y | Created timestamp |
| 21 | updated_at |  |  |  | Y | Updated timestamp |
| 22 | student_id |  |  | Y |  | Student ID |
| 23 | class_id |  |  |  |  | Class ID |
| 24 | profile_image_url |  |  |  |  | Profile Image URL |
| 25 | profile_image_document_metadata_id |  | document_metadata.id |  |  | Foreign key to document_metadata |
| 26 | profile_image_uploaded_at |  |  |  |  | Profile Image Uploaded timestamp |
| 27 | parent_phone_hash |  |  |  |  | Parent Phone hash |
| 28 | identity_number_hash |  |  |  |  | Identity Number hash |
| 29 | fallback_key_hash |  |  |  |  | Fallback Key hash |
| 30 | operation_plan_id |  | operation_plans.id | Y | Y | Foreign key to operation_plans |
| 31 | face_samples |  |  |  | Y | Face Samples |
| 32 | parent_email_encrypted |  |  |  |  | Parent Email Encrypted |

### 1.3.14 `booking_versions`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | created_at |  |  |  | Y | Created timestamp |
| 3 | deposit_amount |  |  |  | Y | Deposit Amount |
| 4 | number_of_students |  |  |  | Y | Number Of Students |
| 5 | number_of_tour_guides |  |  |  |  | Number Of Tour Guides |
| 6 | number_of_trackers |  |  |  |  | Number Of Trackers |
| 7 | position_title |  |  |  |  | Position Title |
| 8 | price_per_student |  |  |  | Y | Price Per Student |
| 9 | representative_full_name |  |  |  |  | Representative Full Name |
| 10 | representative_gender |  |  |  |  | Representative Gender |
| 11 | status |  |  |  | Y | Status |
| 12 | updated_at |  |  |  | Y | Updated timestamp |
| 13 | version_no |  |  |  | Y | Version No |
| 14 | booking_id |  | bookings.id |  | Y | Foreign key to bookings |
| 15 | deposit_percent |  |  |  |  | Deposit Percent |
| 16 | number_of_vehicles |  |  |  | Y | Number Of Vehicles |
| 17 | other_info |  |  |  |  | Other Info |
| 18 | vehicle_type |  |  |  |  | Vehicle Type |
| 19 | decision_source |  |  |  |  | Decision Source |
| 20 | decision_note |  |  |  |  | Decision Note |
| 21 | decided_at |  |  |  |  | Decided timestamp |
| 22 | vehicles |  |  |  | Y | Vehicles |
| 23 | additional_items |  |  |  | Y | Additional Items |
| 24 | itinerary |  |  |  | Y | Itinerary |

### 1.3.15 `bookings`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | confirmed_by_profile_id |  |  |  |  | Confirmed By Profile ID |
| 3 | status |  |  |  | Y | Status |
| 4 | confirmed_at |  |  |  |  | Confirmed timestamp |
| 5 | created_at |  |  |  | Y | Created timestamp |
| 6 | updated_at |  |  |  | Y | Updated timestamp |
| 7 | desired_tour_date |  |  |  | Y | Desired Tour Date |
| 8 | expected_student_count |  |  |  | Y | Expected Student count |
| 9 | sales_staff_profile_id |  |  |  |  | Sales Staff Profile ID |
| 10 | school_representative_profile_id |  |  |  | Y | School Representative Profile ID |
| 11 | special_requirements |  |  |  |  | Special Requirements |
| 12 | target_grade |  |  |  |  | Target Grade |
| 13 | tour_package_id |  |  |  |  | Tour Package ID |
| 14 | version |  |  |  | Y | Version |
| 15 | academic_year |  |  |  |  | Academic Year |
| 16 | school_id |  |  |  |  | School ID |
| 17 | tour_request_id |  |  |  |  | Tour Request ID |
| 18 | channel |  |  |  | Y | Channel |

### 1.3.16 `contract_templates`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | content |  |  |  |  | Content |
| 3 | name |  |  | Y | Y | Name |
| 4 | version |  |  | Y | Y | Version |
| 5 | status |  |  |  | Y | Status |
| 6 | created_at |  |  |  |  | Created timestamp |
| 7 | updated_at |  |  |  |  | Updated timestamp |
| 8 | clauses |  |  |  | Y | Clauses |

### 1.3.17 `contracts`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | status |  |  |  | Y | Status |
| 3 | signed_file_id |  |  |  |  | Signed File ID |
| 4 | signed_file_name |  |  |  |  | Signed File Name |
| 5 | signed_file_url |  |  |  |  | Signed File URL |
| 6 | signed_at |  |  |  |  | Signed timestamp |
| 7 | created_at |  |  |  | Y | Created timestamp |
| 8 | updated_at |  |  |  | Y | Updated timestamp |
| 9 | content |  |  |  |  | Content |
| 10 | rejection_reason |  |  |  |  | Rejection Reason |
| 11 | reviewed_at |  |  |  |  | Reviewed timestamp |
| 12 | reviewed_by_tour_manager_profile_id |  |  |  |  | Reviewed By Tour Manager Profile ID |
| 13 | signed_document_id |  |  |  |  | Signed Document ID |
| 14 | submitted_at |  |  |  |  | Submitted timestamp |
| 15 | booking_version_id |  | booking_versions.id | Y | Y | Foreign key to booking_versions |
| 16 | contract_template_id |  | contract_templates.id |  |  | Foreign key to contract_templates |
| 17 | template_version |  |  |  |  | Template Version |
| 18 | clauses |  |  |  |  | Clauses |
| 19 | variables |  |  |  |  | Variables |
| 20 | ocr_total_amount |  |  |  |  | Ocr Total Amount |
| 21 | ocr_deposit_amount |  |  |  |  | Ocr Deposit Amount |
| 22 | ocr_currency |  |  |  |  | Ocr Currency |
| 23 | ocr_confidence |  |  |  |  | Ocr Confidence |
| 24 | ocr_raw_json |  |  |  |  | Ocr Raw Json |
| 25 | ocr_extracted_at |  |  |  |  | Ocr Extracted timestamp |
| 26 | confirmed_total_amount |  |  |  |  | Confirmed Total Amount |
| 27 | confirmed_deposit_amount |  |  |  |  | Confirmed Deposit Amount |
| 28 | confirmed_currency |  |  |  |  | Confirmed Currency |
| 29 | amounts_confirmed_at |  |  |  |  | Amounts Confirmed timestamp |
| 30 | amounts_confirmed_by |  |  |  |  | Amounts Confirmed By |
| 31 | revenue_recognized_at |  |  |  |  | Revenue Recognized timestamp |

### 1.3.18 `data_anonymization_requests`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | requester_account_id |  | accounts.id |  | Y | Foreign key to accounts |
| 3 | target_account_id |  | accounts.id |  | Y | Foreign key to accounts |
| 4 | status |  |  |  | Y | Status |
| 5 | reason |  |  |  |  | Reason |
| 6 | resolved_by |  |  |  |  | Resolved By |
| 7 | resolved_at |  |  |  |  | Resolved timestamp |
| 8 | created_at |  |  |  | Y | Created timestamp |

### 1.3.19 `destinations`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | address |  |  |  |  | Address |
| 3 | contact_full_name |  |  |  |  | Contact Full Name |
| 4 | created_at |  |  |  | Y | Created timestamp |
| 5 | email |  |  |  |  | Email |
| 6 | last_updated_price |  |  |  |  | Last Updated Price |
| 7 | latitude |  |  |  |  | Latitude |
| 8 | longitude |  |  |  |  | Longitude |
| 9 | destination_name |  |  |  | Y | Destination Name |
| 10 | phone |  |  |  |  | Phone |
| 11 | status |  |  |  | Y | Status |
| 12 | updated_at |  |  |  | Y | Updated timestamp |
| 13 | name_i18n |  |  |  |  | Name I18n |
| 14 | address_i18n |  |  |  |  | Address I18n |

### 1.3.20 `device_tokens`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | account_id |  | accounts.id |  | Y | Foreign key to accounts |
| 3 | token |  |  | Y | Y | Token |
| 4 | platform |  |  |  | Y | Platform |
| 5 | device_id |  |  |  |  | Device ID |
| 6 | created_at |  |  |  | Y | Created timestamp |
| 7 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.21 `document_metadata`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | bucket_name |  |  |  | Y | Bucket Name |
| 3 | checksum_sha256 |  |  |  |  | Checksum Sha256 |
| 4 | created_at |  |  |  | Y | Created timestamp |
| 5 | etag |  |  |  |  | Etag |
| 6 | mime_type |  |  |  | Y | Mime Type |
| 7 | object_key |  |  |  | Y | Object Key |
| 8 | original_filename |  |  |  |  | Original Filename |
| 9 | size_bytes |  |  |  | Y | Size Bytes |
| 10 | storage_provider |  |  |  | Y | Storage Provider |
| 11 | version_id |  |  |  |  | Version ID |
| 12 | visibility |  |  |  | Y | Visibility |

### 1.3.22 `face_embedding`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | roster_student_id |  | booking_roster_students.id |  | Y | Foreign key to booking_roster_students |
| 3 | embedding |  |  |  | Y | Embedding |
| 4 | quality_score |  |  |  |  | Quality Score |
| 5 | is_primary |  |  |  | Y | Is Primary |
| 6 | status |  |  |  | Y | Status |
| 7 | created_at |  |  |  | Y | Created timestamp |

### 1.3.23 `gps_device_credentials`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | device_id |  | gps_devices.id | Y | Y | Foreign key to gps_devices |
| 3 | credential_ref |  |  | Y | Y | Credential Ref |
| 4 | encrypted_secret |  |  |  | Y | Encrypted Secret |
| 5 | secret_hash |  |  |  | Y | Secret hash |
| 6 | status |  |  |  | Y | Status |
| 7 | created_at |  |  |  | Y | Created timestamp |
| 8 | rotated_at |  |  |  |  | Rotated timestamp |
| 9 | revoked_at |  |  |  |  | Revoked timestamp |
| 10 | protocol_version |  |  |  | Y | Protocol Version |
| 11 | key_version |  |  |  | Y | Key Version |
| 12 | mqtt_client_id |  |  | Y |  | Mqtt Client ID |
| 13 | mqtt_username |  |  | Y |  | Mqtt Username |
| 14 | encrypted_mqtt_password |  |  |  |  | Encrypted Mqtt Password |
| 15 | mqtt_password_hash |  |  |  |  | Mqtt Password hash |
| 16 | broker_sync_status |  |  |  | Y | Status |
| 17 | broker_sync_attempts |  |  |  | Y | Broker Sync Attempts |
| 18 | broker_sync_next_attempt_at |  |  |  |  | Broker Sync Next Attempt timestamp |
| 19 | broker_synced_at |  |  |  |  | Broker Synced timestamp |
| 20 | grace_expires_at |  |  |  |  | Grace Expires timestamp |
| 21 | revealed_at |  |  |  |  | Revealed timestamp |

### 1.3.24 `gps_devices`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | created_at |  |  |  |  | Created timestamp |
| 3 | credential_ref |  |  |  | Y | Credential Ref |
| 4 | credential_status |  |  |  | Y | Status |
| 5 | device_code |  |  | Y | Y | Device code |
| 6 | last_authenticated_at |  |  |  |  | Last Authenticated timestamp |
| 7 | last_seen_at |  |  |  |  | Last Seen timestamp |
| 8 | signal_status |  |  |  | Y | Status |
| 9 | updated_at |  |  |  |  | Updated timestamp |
| 10 | provisioning_status |  |  |  | Y | Status |
| 11 | broker_sync_error |  |  |  |  | Broker Sync Error |
| 12 | last_message_received_at |  |  |  |  | Last Message Received timestamp |
| 13 | last_position_recorded_at |  |  |  |  | Last Position Recorded timestamp |
| 14 | last_heartbeat_at |  |  |  |  | Last Heartbeat timestamp |
| 15 | battery_level |  |  |  |  | Battery Level |
| 16 | signal_quality |  |  |  |  | Signal Quality |
| 17 | ingestion_boot_id |  |  |  |  | Ingestion Boot ID |
| 18 | ingestion_highest_sequence_no |  |  |  |  | Ingestion Highest Sequence No |
| 19 | ingestion_highest_recorded_at |  |  |  |  | Ingestion Highest Recorded timestamp |
| 20 | ingestion_last_received_at |  |  |  |  | Ingestion Last Received timestamp |
| 21 | ingestion_firmware_version |  |  |  |  | Ingestion Firmware Version |
| 22 | ingestion_sequence_gap_count |  |  |  |  | Ingestion Sequence Gap count |
| 23 | device_status |  |  |  | Y | Status |

### 1.3.25 `incident_reports`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | tour_id |  | bookings.id |  | Y | Foreign key to bookings |
| 3 | tour_instance_id |  |  |  |  | Tour Instance ID |
| 4 | reporter_id |  | accounts.id |  | Y | Foreign key to accounts |
| 5 | reporter_role |  |  |  | Y | Reporter Role |
| 6 | incident_type |  |  |  | Y | Incident Type |
| 7 | severity |  |  |  | Y | Severity |
| 8 | status |  |  |  | Y | Status |
| 9 | title |  |  |  | Y | Title |
| 10 | description |  |  |  |  | Description |
| 11 | incident_time |  |  |  | Y | Incident Time |
| 12 | location_text |  |  |  |  | Location Text |
| 13 | latitude |  |  |  |  | Latitude |
| 14 | longitude |  |  |  |  | Longitude |
| 15 | affected_student_ids |  |  |  |  | Affected Student Ids |
| 16 | last_checkpoint_id |  | operation_checkpoints.id |  |  | Foreign key to operation_checkpoints |
| 17 | last_tracker_snapshot |  |  |  |  | Last Tracker Snapshot |
| 18 | acknowledged_by |  | accounts.id |  |  | Foreign key to accounts |
| 19 | acknowledged_at |  |  |  |  | Acknowledged timestamp |
| 20 | resolved_by |  | accounts.id |  |  | Foreign key to accounts |
| 21 | resolved_at |  |  |  |  | Resolved timestamp |
| 22 | resolution_note |  |  |  |  | Resolution Note |
| 23 | is_offline_created |  |  |  | Y | Is Offline Created |
| 24 | created_at |  |  |  | Y | Created timestamp |
| 25 | updated_at |  |  |  | Y | Updated timestamp |
| 26 | operation_plan_id |  | operation_plans.id |  |  | Foreign key to operation_plans |
| 27 | idempotency_key |  |  | Y |  | Idempotency Key |
| 28 | affected_roster_student_ids |  |  |  | Y | Affected Roster Student Ids |
| 29 | tracking_snapshots |  |  |  | Y | Tracking Snapshots |
| 30 | evidences |  |  |  | Y | Evidences |

### 1.3.26 `livestream_session_audiences`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | session_id |  | livestream_sessions.id | Y | Y | Foreign key to livestream_sessions |
| 3 | operation_vehicle_id |  | operation_vehicles.id | Y | Y | Foreign key to operation_vehicles |
| 4 | created_at |  |  |  | Y | Created timestamp |

### 1.3.27 `livestream_sessions`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | tour_id |  |  | Y | Y | Tour ID |
| 3 | guide_id |  | accounts.id |  | Y | Foreign key to accounts |
| 4 | livekit_room_id |  |  | Y | Y | Livekit Room ID |
| 5 | egress_id |  |  |  |  | Egress ID |
| 6 | status |  |  |  | Y | Status |
| 7 | s3_url |  |  |  |  | S3 URL |
| 8 | viewer_count |  |  |  | Y | Viewer count |
| 9 | started_at |  |  |  |  | Started timestamp |
| 10 | ended_at |  |  |  |  | Ended timestamp |
| 11 | created_at |  |  |  | Y | Created timestamp |
| 12 | updated_at |  |  |  | Y | Updated timestamp |
| 13 | title |  |  |  |  | Title |
| 14 | description |  |  |  |  | Description |
| 15 | thumbnail_url |  |  |  |  | Thumbnail URL |
| 16 | interactions |  |  |  | Y | Interactions |
| 17 | operation_vehicle_id |  | operation_vehicles.id | Y |  | Foreign key to operation_vehicles |
| 18 | checkpoint_id |  | operation_checkpoints.id |  |  | Foreign key to operation_checkpoints |
| 19 | audience_scope |  |  |  | Y | Audience Scope |
| 20 | operation_plan_item_id |  | operation_plan_items.id |  |  | Foreign key to operation_plan_items |
| 21 | recording_ready_at |  |  |  |  | Recording Ready timestamp |
| 22 | recording_retention_expires_at |  |  |  |  | Recording Retention Expires timestamp |
| 23 | recording_retention_days |  |  |  |  | Recording Retention Days |
| 24 | recording_retention_policy |  |  |  |  | Recording Retention Policy |

### 1.3.28 `media_face_matches`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | media_id |  | tour_media.id |  | Y | Foreign key to tour_media |
| 3 | student_id |  | booking_roster_students.id |  |  | Foreign key to booking_roster_students |
| 4 | student_display_name |  |  |  |  | Student Display Name |
| 5 | confidence |  |  |  |  | Confidence |
| 6 | bounding_box |  |  |  |  | Bounding Box |
| 7 | provider |  |  |  | Y | Provider |
| 8 | provider_face_id |  |  |  |  | Provider Face ID |
| 9 | match_status |  |  |  | Y | Status |
| 10 | created_at |  |  |  | Y | Created timestamp |

### 1.3.29 `notification_recipients`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | notification_id |  | notifications.id | Y | Y | Foreign key to notifications |
| 3 | account_id |  | accounts.id | Y | Y | Foreign key to accounts |
| 4 | delivery_status |  |  |  | Y | Status |
| 5 | read_at |  |  |  |  | Read timestamp |
| 6 | delivered_at |  |  |  |  | Delivered timestamp |
| 7 | created_at |  |  |  | Y | Created timestamp |

### 1.3.30 `notifications`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | type |  |  |  | Y | Type |
| 3 | priority |  |  |  | Y | Priority |
| 4 | category |  |  |  | Y | Category |
| 5 | title |  |  |  | Y | Title |
| 6 | body |  |  |  | Y | Body |
| 7 | reference_id |  |  |  |  | Reference ID |
| 8 | reference_type |  |  |  |  | Reference Type |
| 9 | payload |  |  |  | Y | Payload |
| 10 | source_event |  |  |  |  | Source Event |
| 11 | created_at |  |  |  | Y | Created timestamp |

### 1.3.31 `operation_checkpoint_events`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | journey_id |  | vehicle_journeys.id |  | Y | Foreign key to vehicle_journeys |
| 3 | checkpoint_id |  | operation_checkpoints.id |  | Y | Foreign key to operation_checkpoints |
| 4 | telemetry_event_id |  | telemetry_events.id |  |  | Foreign key to telemetry_events |
| 5 | actor_account_id |  | accounts.id |  |  | Foreign key to accounts |
| 6 | event_type |  |  |  | Y | Event Type |
| 7 | source |  |  |  | Y | Source |
| 8 | idempotency_key |  |  | Y |  | Idempotency Key |
| 9 | occurred_at |  |  |  | Y | Occurred timestamp |
| 10 | created_at |  |  |  | Y | Created timestamp |

### 1.3.32 `operation_checkpoints`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | operation_plan_id |  | operation_plans.id |  | Y | Foreign key to operation_plans |
| 3 | sort_order |  |  |  | Y | Sort Order |
| 4 | kind |  |  |  | Y | Kind |
| 5 | activity_id |  | activity_templates.id |  |  | Foreign key to activity_templates |
| 6 | name |  |  |  | Y | Name |
| 7 | description |  |  |  |  | Description |
| 8 | planned_start |  |  |  |  | Planned Start |
| 9 | latitude |  |  |  |  | Latitude |
| 10 | longitude |  |  |  |  | Longitude |
| 11 | created_at |  |  |  | Y | Created timestamp |
| 12 | updated_at |  |  |  | Y | Updated timestamp |
| 13 | meal_allergy_confirmed_at |  |  |  |  | Meal Allergy Confirmed timestamp |
| 14 | meal_allergy_confirmed_by |  |  |  |  | Meal Allergy Confirmed By |

### 1.3.33 `operation_plan_items`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | operation_plan_id |  | operation_plans.id |  | Y | Foreign key to operation_plans |
| 3 | item_kind |  |  |  | Y | Item Kind |
| 4 | anchor_checkpoint_id |  | operation_checkpoints.id |  |  | Foreign key to operation_checkpoints |
| 5 | activity_id |  |  |  |  | Activity ID |
| 6 | required |  |  |  | Y | Required |
| 7 | title |  |  |  | Y | Title |
| 8 | planned_start |  |  |  |  | Planned Start |
| 9 | planned_end |  |  |  |  | Planned End |
| 10 | sort_order |  |  |  | Y | Sort Order |
| 11 | created_at |  |  |  | Y | Created timestamp |
| 12 | updated_at |  |  |  | Y | Updated timestamp |
| 13 | operation_vehicle_id |  | operation_vehicles.id |  |  | Foreign key to operation_vehicles |
| 14 | attendance_config |  |  |  | Y | Attendance Config |
| 15 | livestream_config |  |  |  | Y | Livestream Config |
| 16 | vehicle_inspection_config |  |  |  | Y | Vehicle Inspection Config |

### 1.3.34 `operation_plans`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | booking_id |  |  | Y | Y | Booking ID |
| 3 | booking_version_id |  |  |  |  | Booking Version ID |
| 4 | created_at |  |  |  | Y | Created timestamp |
| 5 | status |  |  |  | Y | Status |
| 6 | updated_at |  |  |  | Y | Updated timestamp |
| 7 | planned_date |  |  |  |  | Planned Date |
| 8 | roster_locked_at |  |  |  |  | Roster Locked timestamp |
| 9 | lead_operator_staff_profile_id |  |  |  |  | Lead Operator Staff Profile ID |
| 10 | tracking_policy |  |  |  |  | Tracking Policy |
| 11 | prep_tasks |  |  |  | Y | Prep Tasks |
| 12 | staff |  |  |  | Y | Staff |
| 13 | insurance_documents |  |  |  | Y | Insurance Documents |
| 14 | school_roster_confirmed_at |  |  |  |  | School Roster Confirmed timestamp |
| 15 | school_roster_confirmed_by |  |  |  |  | School Roster Confirmed By |
| 16 | school_roster_confirmation_channel |  |  |  |  | School Roster Confirmation Channel |
| 17 | school_roster_confirmation_note |  |  |  |  | School Roster Confirmation Note |
| 18 | parent_consent_package |  |  |  | Y | Parent Consent Package |
| 19 | pretrip_checklist_confirmed_at |  |  |  |  | Pretrip Checklist Confirmed timestamp |
| 20 | pretrip_checklist_confirmed_by |  |  |  |  | Pretrip Checklist Confirmed By |

### 1.3.35 `operation_vehicle_rosters`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | operation_plan_id |  | operation_plans.id | Y | Y | Foreign key to operation_plans |
| 3 | operation_vehicle_id |  |  |  | Y | Operation Vehicle ID |
| 4 | roster_student_id |  | booking_roster_students.id | Y | Y | Foreign key to booking_roster_students |
| 5 | assigned_by_account_id |  | accounts.id |  |  | Foreign key to accounts |
| 6 | active |  |  |  | Y | Active |
| 7 | assigned_at |  |  |  | Y | Assigned timestamp |
| 8 | unassigned_at |  |  |  |  | Unassigned timestamp |
| 9 | created_at |  |  |  | Y | Created timestamp |
| 10 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.36 `operation_vehicles`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | operation_plan_id |  | operation_plans.id | Y | Y | Foreign key to operation_plans |
| 3 | vehicle_type |  |  |  | Y | Vehicle Type |
| 4 | vehicle_id |  | vehicles.id | Y |  | Foreign key to vehicles |
| 5 | seat_capacity |  |  |  |  | Seat Capacity |
| 6 | plate_number |  |  |  |  | Plate Number |
| 7 | driver_name |  |  |  |  | Driver Name |
| 8 | driver_phone |  |  |  |  | Driver Phone |
| 9 | created_at |  |  |  | Y | Created timestamp |
| 10 | updated_at |  |  |  | Y | Updated timestamp |
| 11 | tour_guide_profile_id |  | user_profiles.id |  |  | Foreign key to user_profiles |
| 12 | tracker_device_code |  |  |  |  | Tracker Device code |
| 13 | external_label |  |  |  |  | External Label |

### 1.3.37 `parent_invitations`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | account_id |  | accounts.id | Y | Y | Foreign key to accounts |
| 3 | parent_profile_id |  | user_profiles.id |  | Y | Foreign key to user_profiles |
| 4 | operation_plan_id |  | operation_plans.id | Y | Y | Foreign key to operation_plans |
| 5 | invite_kind |  |  | Y | Y | Invite Kind |
| 6 | token_hash |  |  | Y | Y | Token hash |
| 7 | status |  |  |  | Y | Status |
| 8 | expires_at |  |  |  | Y | Expires timestamp |
| 9 | used_at |  |  |  |  | Used timestamp |
| 10 | revoked_at |  |  |  |  | Revoked timestamp |
| 11 | invited_by_account_id |  | accounts.id |  | Y | Foreign key to accounts |
| 12 | last_sent_at |  |  |  | Y | Last Sent timestamp |
| 13 | send_count |  |  |  | Y | Send count |
| 14 | created_at |  |  |  | Y | Created timestamp |
| 15 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.38 `parent_links`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | link_type |  |  |  | Y | Link Type |
| 3 | parent_profile_id |  | user_profiles.id |  |  | Foreign key to user_profiles |
| 4 | parent_user_id |  |  |  |  | Parent User ID |
| 5 | student_id |  |  |  |  | Student ID |
| 6 | roster_student_id |  |  |  |  | Roster Student ID |
| 7 | operation_plan_id |  |  |  |  | Operation Plan ID |
| 8 | school_id |  |  |  |  | School ID |
| 9 | status |  |  |  |  | Status |
| 10 | link_status |  |  |  |  | Status |
| 11 | student_display_name |  |  |  |  | Student Display Name |
| 12 | guardian_name |  |  |  |  | Guardian Name |
| 13 | relationship |  |  |  |  | Relationship |
| 14 | contact_phone |  |  |  |  | Contact Phone |
| 15 | note |  |  |  |  | Note |
| 16 | linked_at |  |  |  |  | Linked timestamp |
| 17 | expires_at |  |  |  |  | Expires timestamp |
| 18 | revoked_at |  |  |  |  | Revoked timestamp |
| 19 | revoked_reason |  |  |  |  | Revoked Reason |
| 20 | verified_by_system |  |  |  |  | Verified By System |
| 21 | attrs |  |  |  | Y | Attrs |
| 22 | created_at |  |  |  | Y | Created timestamp |
| 23 | updated_at |  |  |  | Y | Updated timestamp |
| 24 | roster_accompanying_id |  | booking_roster_accompanying.id |  |  | Foreign key to booking_roster_accompanying |

### 1.3.39 `roles`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | code |  |  | Y | Y | Code |
| 3 | name |  |  |  | Y | Name |
| 4 | description |  |  |  |  | Description |
| 5 | is_system_role |  |  |  | Y | Is System Role |
| 6 | created_at |  |  |  | Y | Created timestamp |
| 7 | updated_at |  |  |  | Y | Updated timestamp |
| 8 | permissions |  |  |  | Y | Permissions |

### 1.3.40 `roster_import_batches`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | booking_id |  | bookings.id | Y | Y | Foreign key to bookings |
| 3 | school_id |  | schools.id | Y | Y | Foreign key to schools |
| 4 | uploaded_by_account_id |  | accounts.id |  |  | Foreign key to accounts |
| 5 | file_name |  |  |  | Y | File Name |
| 6 | file_hash |  |  | Y | Y | File hash |
| 7 | status |  |  |  | Y | Status |
| 8 | total_rows |  |  |  | Y | Total Rows |
| 9 | success_rows |  |  |  | Y | Success Rows |
| 10 | failed_rows |  |  |  | Y | Failed Rows |
| 11 | failure_code |  |  |  |  | Failure code |
| 12 | retention_expires_at |  |  |  | Y | Retention Expires timestamp |
| 13 | anonymized_at |  |  |  |  | Anonymized timestamp |
| 14 | started_at |  |  |  | Y | Started timestamp |
| 15 | completed_at |  |  |  |  | Completed timestamp |

### 1.3.41 `roster_student_medical`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | roster_student_id | Y | booking_roster_students.id |  | Y | Foreign key to booking_roster_students |
| 2 | has_medical_condition |  |  |  | Y | Has Medical Condition |
| 3 | severity |  |  |  | Y | Severity |
| 4 | food_allergies_encrypted |  |  |  |  | Food Allergies Encrypted |
| 5 | other_allergies_encrypted |  |  |  |  | Other Allergies Encrypted |
| 6 | chronic_conditions_encrypted |  |  |  |  | Chronic Conditions Encrypted |
| 7 | medications_encrypted |  |  |  |  | Medications Encrypted |
| 8 | dietary_restrictions_encrypted |  |  |  |  | Dietary Restrictions Encrypted |
| 9 | emergency_note_encrypted |  |  |  |  | Emergency Note Encrypted |
| 10 | updated_at |  |  |  | Y | Updated timestamp |
| 11 | updated_by |  |  |  |  | Updated By |

### 1.3.42 `school_representative_registration_requests`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | created_at |  |  |  | Y | Created timestamp |
| 3 | status |  |  |  | Y | Status |
| 4 | updated_at |  |  |  | Y | Updated timestamp |
| 5 | version |  |  |  | Y | Version |
| 6 | account_id |  | accounts.id |  | Y | Foreign key to accounts |
| 7 | profile_id |  | user_profiles.id |  | Y | Foreign key to user_profiles |
| 8 | school_id |  | schools.id |  | Y | Foreign key to schools |

### 1.3.43 `schools`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | address_line |  |  |  | Y | Address Line |
| 3 | created_at |  |  |  | Y | Created timestamp |
| 4 | email |  |  |  |  | Email |
| 5 | name |  |  |  | Y | Name |
| 6 | phone |  |  |  | Y | Phone |
| 7 | status |  |  |  | Y | Status |
| 8 | updated_at |  |  |  | Y | Updated timestamp |
| 9 | website_url |  |  |  |  | Website URL |
| 10 | school_code |  |  | Y |  | School code |
| 11 | latitude |  |  |  |  | Latitude |
| 12 | longitude |  |  |  |  | Longitude |

### 1.3.44 `system_policies`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | category |  |  |  | Y | Category |
| 3 | code |  |  | Y | Y | Code |
| 4 | created_at |  |  |  | Y | Created timestamp |
| 5 | description |  |  |  |  | Description |
| 6 | name |  |  |  | Y | Name |
| 7 | updated_at |  |  |  | Y | Updated timestamp |
| 8 | updated_by |  | accounts.id |  |  | Foreign key to accounts |
| 9 | value_text |  |  |  | Y | Value Text |
| 10 | value_jsonb |  |  |  |  | Value Jsonb |

### 1.3.45 `telemetry_events`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | accuracy_meters |  |  |  |  | Accuracy Meters |
| 3 | assignment_id |  | tracker_assignments.id |  |  | Foreign key to tracker_assignments |
| 4 | battery_level |  |  |  |  | Battery Level |
| 5 | event_id |  |  | Y |  | Event ID |
| 6 | ingestion_source |  |  |  | Y | Ingestion Source |
| 7 | latitude |  |  |  |  | Latitude |
| 8 | longitude |  |  |  |  | Longitude |
| 9 | nonce_hash |  |  | Y | Y | Nonce hash |
| 10 | received_at |  |  |  | Y | Received timestamp |
| 11 | recorded_at |  |  | Y | Y | Recorded timestamp |
| 12 | sequence_no |  |  | Y |  | Sequence No |
| 13 | signal_quality |  |  |  |  | Signal Quality |
| 14 | signature_hash |  |  |  | Y | Signature hash |
| 15 | source_type |  |  |  | Y | Source Type |
| 16 | device_id |  | gps_devices.id | Y | Y | Foreign key to gps_devices |
| 17 | protocol_version |  |  |  | Y | Protocol Version |
| 18 | credential_id |  | gps_device_credentials.id |  |  | Foreign key to gps_device_credentials |
| 19 | boot_id |  |  | Y |  | Boot ID |
| 20 | event_type |  |  |  | Y | Event Type |
| 21 | heading_degrees |  |  |  |  | Heading Degrees |
| 22 | altitude_meters |  |  |  |  | Altitude Meters |
| 23 | firmware_version |  |  |  |  | Firmware Version |
| 24 | buffered |  |  |  | Y | Buffered |
| 25 | filtered_latitude |  |  |  |  | Filtered Latitude |
| 26 | filtered_longitude |  |  |  |  | Filtered Longitude |
| 27 | quality_status |  |  |  | Y | Status |
| 28 | quality_flags |  |  |  | Y | Quality Flags |
| 29 | processed_at |  |  |  |  | Processed timestamp |

### 1.3.46 `tour_closing_checklists`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | operation_plan_id |  | operation_plans.id | Y | Y | Foreign key to operation_plans |
| 3 | status |  |  |  | Y | Status |
| 4 | gates |  |  |  | Y | Gates |
| 5 | report_snapshot |  |  |  |  | Report Snapshot |
| 6 | feedbacks |  |  |  | Y | Feedbacks |
| 7 | completed_at |  |  |  |  | Completed timestamp |
| 8 | completed_by |  |  |  |  | Completed By |
| 9 | created_at |  |  |  | Y | Created timestamp |
| 10 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.47 `tour_media`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | activity_id |  |  |  |  | Activity ID |
| 3 | caption |  |  |  |  | Caption |
| 4 | captured_at |  |  |  |  | Captured timestamp |
| 5 | checkpoint_id |  |  |  |  | Checkpoint ID |
| 6 | created_at |  |  |  | Y | Created timestamp |
| 7 | document_metadata_id |  |  |  | Y | Document Metadata ID |
| 8 | face_processing_error |  |  |  |  | Face Processing Error |
| 9 | face_processing_status |  |  |  | Y | Status |
| 10 | media_type |  |  |  | Y | Media Type |
| 11 | rejection_reason |  |  |  |  | Rejection Reason |
| 12 | reviewed_at |  |  |  |  | Reviewed timestamp |
| 13 | reviewed_by_account_id |  |  |  |  | Reviewed By Account ID |
| 14 | status |  |  |  | Y | Status |
| 15 | tour_id |  | operation_plans.id |  | Y | Foreign key to operation_plans |
| 16 | updated_at |  |  |  | Y | Updated timestamp |
| 17 | uploader_account_id |  |  |  | Y | Uploader Account ID |
| 18 | uploader_role |  |  |  | Y | Uploader Role |
| 19 | face_matches |  |  |  | Y | Face Matches |
| 20 | operation_vehicle_id |  |  |  |  | Operation Vehicle ID |
| 21 | group_id |  |  |  |  | Group ID |
| 22 | interactions |  |  |  | Y | Interactions |
| 23 | incident_id |  |  |  |  | Incident ID |

### 1.3.48 `tour_package_images`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | tour_package_id |  | tour_packages.id | Y | Y | Foreign key to tour_packages |
| 3 | document_metadata_id |  | document_metadata.id |  | Y | Foreign key to document_metadata |
| 4 | caption |  |  |  |  | Caption |
| 5 | sort_order |  |  |  | Y | Sort Order |
| 6 | is_cover |  |  |  | Y | Is Cover |
| 7 | created_by_account_id |  | accounts.id |  | Y | Foreign key to accounts |
| 8 | created_at |  |  |  | Y | Created timestamp |
| 9 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.49 `tour_package_itinerary_item`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | created_at |  |  |  | Y | Created timestamp |
| 3 | updated_at |  |  |  | Y | Updated timestamp |
| 4 | activity_id |  | activity_templates.id |  |  | Foreign key to activity_templates |
| 5 | tour_package_id |  | tour_packages.id |  | Y | Foreign key to tour_packages |
| 6 | kind |  |  |  | Y | Kind |
| 7 | title |  |  |  |  | Title |
| 8 | description |  |  |  |  | Description |
| 9 | sort_order |  |  |  | Y | Sort Order |
| 10 | day_no |  |  |  | Y | Day No |
| 11 | time_of_day |  |  |  | Y | Time Of Day |

### 1.3.50 `tour_packages`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | base_price |  |  |  |  | Base Price |
| 3 | created_at |  |  |  | Y | Created timestamp |
| 4 | created_by_staff_profile_id |  |  |  | Y | Created By Staff Profile ID |
| 5 | description |  |  |  |  | Description |
| 6 | duration_days |  |  |  |  | Duration Days |
| 7 | max_capacity |  |  |  |  | Max Capacity |
| 8 | min_capacity |  |  |  |  | Min Capacity |
| 9 | name |  |  |  | Y | Name |
| 10 | status |  |  |  | Y | Status |
| 11 | target_grade |  |  |  |  | Target Grade |
| 12 | updated_at |  |  |  | Y | Updated timestamp |
| 13 | updated_by_staff_profile_id |  |  |  |  | Updated By Staff Profile ID |
| 14 | tags |  |  |  | Y | Tags |
| 15 | name_i18n |  |  |  |  | Name I18n |
| 16 | target_grade_i18n |  |  |  |  | Target Grade I18n |
| 17 | description_i18n |  |  |  |  | Description I18n |

### 1.3.51 `tracker_assignments`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | active |  |  |  | Y | Active |
| 3 | assigned_at |  |  |  |  | Assigned timestamp |
| 4 | created_at |  |  |  |  | Created timestamp |
| 5 | operation_plan_id |  | operation_plans.id |  |  | Foreign key to operation_plans |
| 6 | replaced |  |  |  | Y | Replaced |
| 7 | replaced_at |  |  |  |  | Replaced timestamp |
| 8 | selected_tracker_reason |  |  |  |  | Selected Tracker Reason |
| 9 | target_type |  |  |  | Y | Target Type |
| 10 | updated_at |  |  |  |  | Updated timestamp |
| 11 | device_id |  | gps_devices.id | Y | Y | Foreign key to gps_devices |
| 12 | operation_vehicle_id |  |  | Y |  | Operation Vehicle ID |
| 13 | roster_student_id |  | booking_roster_students.id | Y |  | Foreign key to booking_roster_students |
| 14 | assigned_by_account_id |  | accounts.id |  |  | Foreign key to accounts |
| 15 | version |  |  |  | Y | Version |
| 16 | target_id |  |  |  |  | Target ID |
| 17 | school_confirmed_authorization |  |  |  |  | School Confirmed Authorization |
| 18 | eta_by_checkpoint |  |  |  | Y | Eta By Checkpoint |
| 19 | geofence_states |  |  |  | Y | Geofence States |
| 20 | last_location |  |  |  |  | Last Location |

### 1.3.52 `tracking_alerts`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | operation_plan_id |  | operation_plans.id |  | Y | Foreign key to operation_plans |
| 3 | assignment_id |  | tracker_assignments.id |  |  | Foreign key to tracker_assignments |
| 4 | device_id |  | gps_devices.id |  |  | Foreign key to gps_devices |
| 5 | alert_type |  |  |  | Y | Alert Type |
| 6 | severity |  |  |  | Y | Severity |
| 7 | status |  |  |  | Y | Status |
| 8 | dedupe_key |  |  | Y | Y | Dedupe Key |
| 9 | title |  |  |  | Y | Title |
| 10 | message |  |  |  | Y | Message |
| 11 | evidence |  |  |  | Y | Evidence |
| 12 | first_occurred_at |  |  |  | Y | First Occurred timestamp |
| 13 | last_occurred_at |  |  |  | Y | Last Occurred timestamp |
| 14 | acknowledged_by_account_id |  | accounts.id |  |  | Foreign key to accounts |
| 15 | acknowledged_at |  |  |  |  | Acknowledged timestamp |
| 16 | resolved_by_account_id |  | accounts.id |  |  | Foreign key to accounts |
| 17 | resolved_at |  |  |  |  | Resolved timestamp |
| 18 | resolution_note |  |  |  |  | Resolution Note |
| 19 | escalation_level |  |  |  | Y | Escalation Level |
| 20 | next_escalation_at |  |  |  |  | Next Escalation timestamp |
| 21 | created_at |  |  |  | Y | Created timestamp |
| 22 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.53 `transactions`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | amount |  |  |  | Y | Amount |
| 3 | created_at |  |  |  | Y | Created timestamp |
| 4 | type |  |  |  | Y | Type |
| 5 | contract_id |  | contracts.id |  | Y | Foreign key to contracts |

### 1.3.54 `transport_providers`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | name |  |  |  | Y | Name |
| 3 | contact_person_full_name |  |  |  |  | Contact Person Full Name |
| 4 | contact_person_gender |  |  |  |  | Contact Person Gender |
| 5 | contact |  |  |  |  | Contact |
| 6 | address |  |  |  |  | Address |
| 7 | status |  |  |  | Y | Status |
| 8 | created_at |  |  |  | Y | Created timestamp |
| 9 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.55 `trip_field_grants`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | account_id |  | accounts.id |  | Y | Foreign key to accounts |
| 3 | operation_plan_id |  | operation_plans.id |  | Y | Foreign key to operation_plans |
| 4 | accompanying_id |  | booking_roster_accompanying.id | Y | Y | Foreign key to booking_roster_accompanying |
| 5 | participant_role |  |  |  | Y | Participant Role |
| 6 | operation_vehicle_id |  | operation_vehicles.id |  |  | Foreign key to operation_vehicles |
| 7 | vehicle_scope |  |  |  | Y | Vehicle Scope |
| 8 | capabilities |  |  |  | Y | Capabilities |
| 9 | status |  |  |  | Y | Status |
| 10 | starts_at |  |  |  | Y | Starts timestamp |
| 11 | expires_at |  |  |  | Y | Expires timestamp |
| 12 | invitation_id |  | parent_invitations.id |  |  | Foreign key to parent_invitations |
| 13 | created_at |  |  |  | Y | Created timestamp |
| 14 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.56 `user_profiles`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | account_id |  | accounts.id | Y |  | Foreign key to accounts |
| 3 | role_type |  |  | Y | Y | Role Type |
| 4 | school_id |  |  |  |  | School ID |
| 5 | contact_email |  |  |  |  | Contact Email |
| 6 | contact_phone |  |  |  |  | Contact Phone |
| 7 | department |  |  |  |  | Department |
| 8 | full_name |  |  |  |  | Full Name |
| 9 | position_title |  |  |  |  | Position Title |
| 10 | participation_reason |  |  |  |  | Participation Reason |
| 11 | created_by_account_id |  |  |  |  | Created By Account ID |
| 12 | guide_code |  |  | Y |  | Guide code |
| 13 | license_url |  |  |  |  | License URL |
| 14 | status |  |  |  |  | Status |
| 15 | attrs |  |  |  | Y | Attrs |
| 16 | created_at |  |  |  | Y | Created timestamp |
| 17 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.57 `vehicle_journeys`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | operation_plan_id |  | operation_plans.id |  | Y | Foreign key to operation_plans |
| 3 | operation_vehicle_id |  | operation_vehicles.id | Y | Y | Foreign key to operation_vehicles |
| 4 | service_date |  |  |  | Y | Service Date |
| 5 | status |  |  |  | Y | Status |
| 6 | departed_at |  |  |  |  | Departed timestamp |
| 7 | arrived_at |  |  |  |  | Arrived timestamp |
| 8 | completed_at |  |  |  |  | Completed timestamp |
| 9 | started_by_account_id |  | accounts.id |  |  | Foreign key to accounts |
| 10 | completed_by_account_id |  | accounts.id |  |  | Foreign key to accounts |
| 11 | version |  |  |  | Y | Version |
| 12 | created_at |  |  |  | Y | Created timestamp |
| 13 | updated_at |  |  |  | Y | Updated timestamp |

### 1.3.58 `vehicles`

| No | Field | PK | FK | UN | NN | Description |
|---:|---|---|---|---|---|---|
| 1 | id | Y |  |  | Y | Primary key |
| 2 | plate_number |  |  | Y | Y | Plate Number |
| 3 | provider_id |  | transport_providers.id |  | Y | Foreign key to transport_providers |
| 4 | status |  |  |  | Y | Status |
| 5 | created_at |  |  |  | Y | Created timestamp |
| 6 | updated_at |  |  |  | Y | Updated timestamp |
| 7 | type_name |  |  |  |  | Type Name |
| 8 | seat_capacity |  |  |  |  | Seat Capacity |
| 9 | last_updated_price |  |  |  |  | Last Updated Price |

---

# 2. Detailed Design

This section provides class and sequence diagrams for each primary feature flow. Class diagrams include service interfaces and implementations, repositories, DTOs/entities, and key validators. Sequence diagrams use activate/deactivate lifelines with nested alt/else/opt/loop fragments, SecurityFilter (when protected), collaborators (validators, state machines, encoders, external clients), PostgreSQL, and ApplicationEventPublisher/NotificationService side effects where applicable. Controllers and public methods align with `ventourkid-api`; UI participants are WebApp, MobileApp, or Mosquitto according to the primary client for that flow.

### 2.1 Login

#### 2.1.1 Class Diagram

```plantuml
@startuml
title Login Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AuthController << (C,#C8E6C9) controller >> {
  -authService: AuthService
  -cookieSecure: boolean
  -refreshCookieMaxAgeSeconds: long
  --
  +sendRegisterOtp(SendOtpRequest): ApiResponse~Void~
  +sendPasswordResetOtp(SendOtpRequest): ApiResponse~Void~
  +register(RegisterRequest): ApiResponse~AccountResponse~
  +resetPassword(ResetPasswordRequest): ApiResponse~Void~
  +login(LoginRequest, HttpServletResponse): ApiResponse~AuthTokensResponse~
  +googleLogin(GoogleLoginRequest, HttpServletResponse): ApiResponse~AuthTokensResponse~
  +session(Authentication): ApiResponse~AuthSessionResponse~
  +refresh(HttpServletRequest, HttpServletResponse): ApiResponse~AuthTokensResponse~
  +logout(HttpServletRequest, HttpServletResponse): ApiResponse~Void~
}
class AuthService << (C,#FFF9C4) service >> {
  -accountRepository: AccountRepository
  -passwordEncoder: PasswordEncoder
  -jwtService: JwtService
  -refreshTokenStore: RefreshTokenStore
  --
  +login(username, password): AuthTokensResponse
  +googleLogin(idToken): AuthTokensResponse
  +refresh(refreshToken): AuthTokensResponse
  +logout(refreshToken): void
  +session(accountId): AuthSessionResponse
  +register(...): AccountResponse
  +resetPassword(...): void
  +sendRegisterOtp(...): void
  +sendPasswordResetOtp(...): void
}
class AccountRepository << (C,#FFE0B2) repository >> {
  +findByUsername(String)
  +findByEmail(String)
  +save(Account)
}
class AuthRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AuthResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class Account << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AuthController --> AuthService
AuthService --> AccountRepository
AuthService ..> Account : persists
AccountRepository ..> Account : maps
AuthController ..> AuthRequest : uses
AuthService ..> AuthResponse : returns
@enduml
```

#### 2.1.2 Sequence Diagram

```plantuml
@startuml
title Login Sequence Diagram
skinparam shadowing false
actor "User" as Actor
participant "WebApp" as UI
participant "AuthController" as Ctrl
participant "AuthService" as Svc
participant "RateLimitService" as RL
participant "PasswordEncoder" as Enc
participant "JwtTokenProvider" as Jwt
participant "RefreshTokenService" as RT
participant "AccountRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: submit username/email + password
activate UI
UI -> Ctrl: POST /api/v1/auth/login
activate Ctrl
Ctrl -> Ctrl: validate LoginRequest (@Valid)
Ctrl -> Svc: login(loginRequest)
activate Svc
Svc -> RL: check(loginIdentifier, clientIp)
activate RL
alt under rate limit
  RL --> Svc: OK
  deactivate RL
  Svc -> Repo: findByLoginIdentifier(identifier)
  activate Repo
  Repo -> DB: SELECT account WHERE email/username
  DB --> Repo: Account?
  Repo --> Svc: Optional<Account>
  deactivate Repo
  alt account present
    Svc -> Enc: matches(rawPassword, passwordHash)
    activate Enc
    Enc --> Svc: boolean
    deactivate Enc
    alt password matches AND status == ACTIVE AND NOT mustChangePassword
      Svc -> Jwt: generateAccessToken(account)
      activate Jwt
      Jwt --> Svc: accessJwt
      deactivate Jwt
      Svc -> RT: create(accountId, deviceMeta)
      activate RT
      RT -> DB: INSERT refresh_token
      DB --> RT: ok
      RT --> Svc: refreshToken + jti
      deactivate RT
      Svc -> Events: publish(UserLoggedInEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc --> Ctrl: AuthTokensResponse
      Ctrl --> UI: 200 + Set-Cookie refresh
    else mustChangePassword (invitation not activated)
      Svc --> Ctrl: 403 AUTH_MUST_ACTIVATE_INVITATION
      Ctrl --> UI: 403 ProblemDetail
    else bad password OR status != ACTIVE
      Svc -> RL: recordFailure(identifier)
      Svc --> Ctrl: 401 AUTH_INVALID_CREDENTIALS
      Ctrl --> UI: 401
    end
  else account missing
    Svc -> RL: recordFailure(identifier)
    Svc --> Ctrl: 401 AUTH_INVALID_CREDENTIALS
    Ctrl --> UI: 401
  end
else rate limited
  RL --> Svc: 429 AUTH_RATE_LIMITED
  deactivate RL
  Svc --> Ctrl: 429 AUTH_RATE_LIMITED
  Ctrl --> UI: 429
end
deactivate Svc
deactivate Ctrl
UI --> Actor: redirect home / show error
deactivate UI
@enduml
```


### 2.2 Register

#### 2.2.1 Class Diagram

```plantuml
@startuml
title Register Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AuthController << (C,#C8E6C9) controller >> {
  -authService: AuthService
  --
  +sendRegisterOtp(SendOtpRequest): ApiResponse~Void~
  +sendPasswordResetOtp(SendOtpRequest): ApiResponse~Void~
  +register(RegisterRequest): ApiResponse~AccountResponse~
  +resetPassword(ResetPasswordRequest): ApiResponse~Void~
  +login(LoginRequest, HttpServletResponse): ApiResponse~AuthTokensResponse~
  +googleLogin(GoogleLoginRequest, HttpServletResponse): ApiResponse~AuthTokensResponse~
  +session(Authentication): ApiResponse~AuthSessionResponse~
  +refresh(HttpServletRequest, HttpServletResponse): ApiResponse~AuthTokensResponse~
  +logout(HttpServletRequest, HttpServletResponse): ApiResponse~Void~
}
class AuthService << (C,#FFF9C4) service >> {
  +sendRegisterOtp(phoneOrEmail): void
  +register(RegisterRequest): AccountResponse
}
class AccountRepository << (C,#FFE0B2) repository >> {
  +existsByUsername
  +existsByEmail
  +save(Account)
}
class AuthRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AuthResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class Account << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AuthController --> AuthService
AuthService --> AccountRepository
AuthService ..> Account : persists
AccountRepository ..> Account : maps
AuthController ..> AuthRequest : uses
AuthService ..> AuthResponse : returns
@enduml
```

#### 2.2.2 Sequence Diagram

```plantuml
@startuml
title Register Sequence Diagram
skinparam shadowing false
actor "Guest" as Actor
participant "WebApp" as UI
participant "AuthController" as Ctrl
participant "AuthService" as Svc
participant "OtpService" as Otp
participant "PasswordEncoder" as Enc
participant "RoleAssignmentService" as Roles
participant "AccountRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: submit registration + OTP
activate UI
UI -> Ctrl: POST /api/v1/auth/register
activate Ctrl
Ctrl -> Ctrl: validate RegisterRequest
Ctrl -> Svc: register(registerRequest)
activate Svc
Svc -> Otp: verify(phoneOrEmail, otpCode)
activate Otp
alt OTP valid
  Otp --> Svc: OK
  deactivate Otp
  Svc -> Repo: existsByEmail / existsByUsername
  activate Repo
  Repo -> DB: SELECT EXISTS ...
  DB --> Repo: false/true
  Repo --> Svc: uniqueness flags
  deactivate Repo
  alt identifiers free
    Svc -> Enc: encode(rawPassword)
    activate Enc
    Enc --> Svc: passwordHash
    deactivate Enc
    Svc -> Repo: save(new Account ACTIVE)
    activate Repo
    Repo -> DB: INSERT account
    DB --> Repo: id
    Repo --> Svc: Account
    deactivate Repo
    Svc -> Roles: assignDefaultParentRole(accountId)
    activate Roles
    Roles --> Svc: role linked
    deactivate Roles
    Svc -> Events: publish(AccountRegisteredEvent)
    activate Events
    Events --> Svc: published
    deactivate Events
    opt welcome notification
      Svc -> Notify: sendWelcome(account)
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc --> Ctrl: AccountResponse
    Ctrl --> UI: 201 ApiResponse
  else email/username taken
    Svc --> Ctrl: 409 AUTH_ACCOUNT_EXISTS
    Ctrl --> UI: 409
  end
else OTP invalid or expired
  Otp --> Svc: AUTH_OTP_INVALID
  deactivate Otp
  Svc --> Ctrl: 400 AUTH_OTP_INVALID
  Ctrl --> UI: 400
end
deactivate Svc
deactivate Ctrl
UI --> Actor: show created account / error
deactivate UI
@enduml
```


### 2.3 Google Login

#### 2.3.1 Class Diagram

```plantuml
@startuml
title Google Login Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AuthController << (C,#C8E6C9) controller >> {
  -authService: AuthService
  --
  +sendRegisterOtp(SendOtpRequest): ApiResponse~Void~
  +sendPasswordResetOtp(SendOtpRequest): ApiResponse~Void~
  +register(RegisterRequest): ApiResponse~AccountResponse~
  +resetPassword(ResetPasswordRequest): ApiResponse~Void~
  +login(LoginRequest, HttpServletResponse): ApiResponse~AuthTokensResponse~
  +googleLogin(GoogleLoginRequest, HttpServletResponse): ApiResponse~AuthTokensResponse~
  +session(Authentication): ApiResponse~AuthSessionResponse~
  +refresh(HttpServletRequest, HttpServletResponse): ApiResponse~AuthTokensResponse~
  +logout(HttpServletRequest, HttpServletResponse): ApiResponse~Void~
}
class AuthService << (C,#FFF9C4) service >> {
  +googleLogin(idToken): AuthTokensResponse
}
class GoogleTokenVerifier << (C,#B2EBF2) integration >> {
  +verify(idToken): GoogleProfile
}
class AccountRepository << (C,#FFE0B2) repository >> {
  +findByEmail
  +save
}
class AuthRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AuthResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class Account << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AuthController --> AuthService
AuthService --> AccountRepository
AuthService ..> Account : persists
AccountRepository ..> Account : maps
AuthController ..> AuthRequest : uses
AuthService ..> AuthResponse : returns
@enduml
```

#### 2.3.2 Sequence Diagram

```plantuml
@startuml
title Google Login Sequence Diagram
skinparam shadowing false
actor "User" as Actor
participant "WebApp" as UI
participant "AuthController" as Ctrl
participant "AuthService" as Svc
participant "GoogleTokenProvider" as Ggl
participant "RoleAssignmentService" as Roles
participant "JwtTokenProvider" as Jwt
participant "RefreshTokenService" as RT
participant "AccountRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: Google Sign-In ID token
activate UI
UI -> Ctrl: POST /api/v1/auth/google
activate Ctrl
Ctrl -> Svc: googleLogin(googleLoginRequest)
activate Svc
Svc -> Ggl: verify(idToken)
activate Ggl
alt ID token signature + audience valid
  Ggl --> Svc: GoogleProfile(email, sub, name)
  deactivate Ggl
  Svc -> Repo: findByEmail(email)
  activate Repo
  Repo -> DB: SELECT account
  DB --> Repo: Account?
  Repo --> Svc: Optional<Account>
  deactivate Repo
  alt account exists
    opt status != ACTIVE
      Svc --> Ctrl: 403 AUTH_ACCOUNT_DISABLED
      Ctrl --> UI: 403
    else active
      Svc -> Svc: use existing account
    end
  else new Google user
    Svc -> Repo: save(new Account from GoogleProfile)
    activate Repo
    Repo -> DB: INSERT account
    DB --> Repo: Account
    Repo --> Svc: Account
    deactivate Repo
    Svc -> Roles: assign(PARENT)
    activate Roles
    Roles --> Svc: role linked
    deactivate Roles
  end
  Svc -> Jwt: generateAccessToken(account)
  activate Jwt
  Jwt --> Svc: accessJwt
  deactivate Jwt
  Svc -> RT: create(accountId)
  activate RT
  RT --> Svc: refreshToken
  deactivate RT
  Svc -> Events: publish(UserLoggedInEvent)
  activate Events
  Events --> Svc: published
  deactivate Events
  Svc --> Ctrl: AuthTokensResponse
  Ctrl --> UI: 200 + Set-Cookie
else Google token invalid
  Ggl --> Svc: AUTH_GOOGLE_TOKEN_INVALID
  deactivate Ggl
  Svc --> Ctrl: 401 AUTH_GOOGLE_TOKEN_INVALID
  Ctrl --> UI: 401
end
deactivate Svc
deactivate Ctrl
UI --> Actor: session established / error
deactivate UI
@enduml
```


### 2.4 Refresh Session

#### 2.4.1 Class Diagram

```plantuml
@startuml
title Refresh Session Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AuthController << (C,#C8E6C9) controller >> {
  -authService: AuthService
  --
  +sendRegisterOtp(SendOtpRequest): ApiResponse~Void~
  +sendPasswordResetOtp(SendOtpRequest): ApiResponse~Void~
  +register(RegisterRequest): ApiResponse~AccountResponse~
  +resetPassword(ResetPasswordRequest): ApiResponse~Void~
  +login(LoginRequest, HttpServletResponse): ApiResponse~AuthTokensResponse~
  +googleLogin(GoogleLoginRequest, HttpServletResponse): ApiResponse~AuthTokensResponse~
  +session(Authentication): ApiResponse~AuthSessionResponse~
  +refresh(HttpServletRequest, HttpServletResponse): ApiResponse~AuthTokensResponse~
  +logout(HttpServletRequest, HttpServletResponse): ApiResponse~Void~
}
class AuthService << (C,#FFF9C4) service >> {
  +refresh(refreshToken): AuthTokensResponse
  +session(accountId): AuthSessionResponse
}
class RefreshTokenStore << (C,#F5F5F5) component >> {
  +validate(token)
  +rotate(token)
}
class AuthRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AuthResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class AuthEntity << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AuthController --> AuthService
AuthService --> RefreshTokenStore
AuthService ..> AuthEntity : persists
RefreshTokenStore ..> AuthEntity : maps
AuthController ..> AuthRequest : uses
AuthService ..> AuthResponse : returns
@enduml
```

#### 2.4.2 Sequence Diagram

```plantuml
@startuml
title Refresh Session Sequence Diagram
skinparam shadowing false
actor "User" as Actor
participant "WebApp" as UI
participant "AuthController" as Ctrl
participant "AuthService" as Svc
participant "RateLimitService" as RL
participant "RefreshTokenService" as RT
participant "JwtTokenProvider" as Jwt
participant "TokenBlacklistService" as BL
participant "RefreshTokenStore" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: session nearing expiry / silent refresh
activate UI
UI -> Ctrl: POST /api/v1/auth/refresh (cookie)
activate Ctrl
Ctrl -> Svc: refresh(refreshToken)
activate Svc
Svc -> RL: check(refreshIpKey)
activate RL
alt under rate limit
  RL --> Svc: OK
  deactivate RL
  Svc -> RT: rotate(refreshToken)
  activate RT
  RT -> Repo: findByTokenHash
  activate Repo
  Repo -> DB: SELECT refresh_token
  DB --> Repo: row?
  Repo --> RT: RefreshToken?
  deactivate Repo
  alt token valid and not revoked
    RT -> BL: blacklist(oldJti)
    activate BL
    BL --> RT: blacklisted
    deactivate BL
    RT -> Repo: save(newRefresh) + revoke(old)
    activate Repo
    Repo -> DB: UPDATE/INSERT
    DB --> Repo: ok
    Repo --> RT: rotated
    deactivate Repo
    RT --> Svc: newRefreshToken + accountId
    deactivate RT
    Svc -> Jwt: generateAccessToken(accountId)
    activate Jwt
    Jwt --> Svc: accessJwt
    deactivate Jwt
    Svc -> Events: publish(TokenRotatedEvent)
    activate Events
    Events --> Svc: published
    deactivate Events
    Svc --> Ctrl: AuthTokensResponse
    Ctrl --> UI: 200 + rotated Set-Cookie
  else missing / revoked / blacklisted
    RT --> Svc: AUTH_REFRESH_INVALID
    deactivate RT
    Svc --> Ctrl: 401 AUTH_REFRESH_INVALID
    Ctrl --> UI: 401 clear cookie
  end
else rate limited
  RL --> Svc: 429 AUTH_RATE_LIMITED
  deactivate RL
  Svc --> Ctrl: 429
  Ctrl --> UI: 429
end
deactivate Svc
deactivate Ctrl
UI --> Actor: continue session / force re-login
deactivate UI
@enduml
```


### 2.5 Logout

#### 2.5.1 Class Diagram

```plantuml
@startuml
title Logout Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AuthController << (C,#C8E6C9) controller >> {
  -authService: AuthService
  --
  +sendRegisterOtp(SendOtpRequest): ApiResponse~Void~
  +sendPasswordResetOtp(SendOtpRequest): ApiResponse~Void~
  +register(RegisterRequest): ApiResponse~AccountResponse~
  +resetPassword(ResetPasswordRequest): ApiResponse~Void~
  +login(LoginRequest, HttpServletResponse): ApiResponse~AuthTokensResponse~
  +googleLogin(GoogleLoginRequest, HttpServletResponse): ApiResponse~AuthTokensResponse~
  +session(Authentication): ApiResponse~AuthSessionResponse~
  +refresh(HttpServletRequest, HttpServletResponse): ApiResponse~AuthTokensResponse~
  +logout(HttpServletRequest, HttpServletResponse): ApiResponse~Void~
}
class AuthService << (C,#FFF9C4) service >> {
  +logout(refreshToken): void
}
class RefreshTokenStore << (C,#F5F5F5) component >> {
  +revoke(token)
}
class AuthRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AuthResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class AuthEntity << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AuthController --> AuthService
AuthService --> RefreshTokenStore
AuthService ..> AuthEntity : persists
RefreshTokenStore ..> AuthEntity : maps
AuthController ..> AuthRequest : uses
AuthService ..> AuthResponse : returns
@enduml
```

#### 2.5.2 Sequence Diagram

```plantuml
@startuml
title Logout Sequence Diagram
skinparam shadowing false
actor "User" as Actor
participant "WebApp" as UI
participant "AuthController" as Ctrl
participant "AuthService" as Svc
participant "RefreshTokenService" as RT
participant "TokenBlacklistService" as BL
participant "RefreshTokenStore" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: click Logout
activate UI
UI -> Ctrl: POST /api/v1/auth/logout
activate Ctrl
Ctrl -> Svc: logout(refreshTokenFromCookie)
activate Svc
alt refresh cookie present
  Svc -> RT: revoke(refreshToken)
  activate RT
  RT -> Repo: findByTokenHash
  activate Repo
  Repo -> DB: SELECT
  DB --> Repo: row?
  Repo --> RT: Optional
  deactivate Repo
  opt token found
    RT -> BL: blacklist(jti)
    activate BL
    BL --> RT: ok
    deactivate BL
    RT -> Repo: markRevoked
    activate Repo
    Repo -> DB: UPDATE revoked_at
    DB --> Repo: ok
    Repo --> RT: revoked
    deactivate Repo
  end
  RT --> Svc: done (idempotent)
  deactivate RT
  Svc -> Events: publish(UserLoggedOutEvent)
  activate Events
  Events --> Svc: published
  deactivate Events
  Svc --> Ctrl: void
  Ctrl --> UI: 200 + clear refresh cookie
else no cookie
  Svc --> Ctrl: void (idempotent)
  Ctrl --> UI: 200 already cleared
end
deactivate Svc
deactivate Ctrl
UI --> Actor: redirect login
deactivate UI
@enduml
```


### 2.6 Reset Password

#### 2.6.1 Class Diagram

```plantuml
@startuml
title Reset Password Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AuthController << (C,#C8E6C9) controller >> {
  -authService: AuthService
  --
  +sendRegisterOtp(SendOtpRequest): ApiResponse~Void~
  +sendPasswordResetOtp(SendOtpRequest): ApiResponse~Void~
  +register(RegisterRequest): ApiResponse~AccountResponse~
  +resetPassword(ResetPasswordRequest): ApiResponse~Void~
  +login(LoginRequest, HttpServletResponse): ApiResponse~AuthTokensResponse~
  +googleLogin(GoogleLoginRequest, HttpServletResponse): ApiResponse~AuthTokensResponse~
  +session(Authentication): ApiResponse~AuthSessionResponse~
  +refresh(HttpServletRequest, HttpServletResponse): ApiResponse~AuthTokensResponse~
  +logout(HttpServletRequest, HttpServletResponse): ApiResponse~Void~
}
class AuthService << (C,#FFF9C4) service >> {
  +sendPasswordResetOtp(...)
  +resetPassword(...)
}
class AccountRepository << (C,#FFE0B2) repository >> {
  +findByEmail
  +save
}
class AuthRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AuthResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class Account << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AuthController --> AuthService
AuthService --> AccountRepository
AuthService ..> Account : persists
AccountRepository ..> Account : maps
AuthController ..> AuthRequest : uses
AuthService ..> AuthResponse : returns
@enduml
```

#### 2.6.2 Sequence Diagram

```plantuml
@startuml
title Reset Password Sequence Diagram
skinparam shadowing false
actor "User" as Actor
participant "WebApp" as UI
participant "AuthController" as Ctrl
participant "AuthService" as Svc
participant "OtpService" as Otp
participant "PasswordEncoder" as Enc
participant "RefreshTokenService" as RT
participant "AccountRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: submit OTP + new password
activate UI
UI -> Ctrl: POST /api/v1/auth/reset-password
activate Ctrl
Ctrl -> Svc: resetPassword(resetPasswordRequest)
activate Svc
Svc -> Otp: verify(email, otpCode, RESET_PASSWORD)
activate Otp
alt OTP valid
  Otp --> Svc: OK
  deactivate Otp
  Svc -> Repo: findByEmail(email)
  activate Repo
  Repo -> DB: SELECT account
  DB --> Repo: Account?
  Repo --> Svc: Optional<Account>
  deactivate Repo
  alt account found
    Svc -> Enc: encode(newPassword)
    activate Enc
    Enc --> Svc: passwordHash
    deactivate Enc
    Svc -> Repo: save(updated password_hash)
    activate Repo
    Repo -> DB: UPDATE account
    DB --> Repo: ok
    Repo --> Svc: Account
    deactivate Repo
    Svc -> RT: revokeAllForAccount(accountId)
    activate RT
    RT --> Svc: sessions cleared
    deactivate RT
    Svc -> Events: publish(PasswordResetEvent)
    activate Events
    Events --> Svc: published
    deactivate Events
    Svc -> Notify: sendPasswordChangedNotice
    activate Notify
    Notify --> Svc: queued
    deactivate Notify
    Svc --> Ctrl: void
    Ctrl --> UI: 200
  else account missing
    Svc --> Ctrl: 404 AUTH_ACCOUNT_NOT_FOUND
    Ctrl --> UI: 404
  end
else OTP invalid
  Otp --> Svc: AUTH_OTP_INVALID
  deactivate Otp
  Svc --> Ctrl: 400 AUTH_OTP_INVALID
  Ctrl --> UI: 400
end
deactivate Svc
deactivate Ctrl
UI --> Actor: success / error
deactivate UI
@enduml
```


### 2.7 Update Profile

#### 2.7.1 Class Diagram

```plantuml
@startuml
title Update Profile Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class ProfileController << (C,#C8E6C9) controller >> {
  -profileService: ProfileService
  --
  +getOwnProfile(Authentication): ApiResponse~AccountResponse~
  +updateOwnProfile(...): ApiResponse~AccountResponse~
}
class ProfileService << (C,#FFF9C4) service >> {
  +getOwnProfile(accountId)
  +updateOwnProfile(accountId, request)
}
class AccountRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class ProfileRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class ProfileResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class Account << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
ProfileController --> ProfileService
ProfileService --> AccountRepository
ProfileService ..> Account : persists
AccountRepository ..> Account : maps
ProfileController ..> ProfileRequest : uses
ProfileService ..> ProfileResponse : returns
@enduml
```

#### 2.7.2 Sequence Diagram

```plantuml
@startuml
title Update Profile Sequence Diagram
skinparam shadowing false
actor "User" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "ProfileController" as Ctrl
participant "ProfileService" as Svc
participant "ProfileValidator" as Val
participant "AccountRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: update profile fields
activate UI
UI -> Ctrl: PUT /api/v1/accounts/me
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: updateOwnProfile(accountId, request)
  activate Svc
  Svc -> Repo: find / load aggregate for Update Profile
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Val: check preconditions / collaborate
  activate Val
  Val --> Svc: precondition result
  deactivate Val
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(UpdateProfileEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: AccountResponse
    Ctrl --> UI: 200 ApiResponse
  else validation fail
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  else phone already used
    Svc --> Ctrl: 409 PROFILE_PHONE_CONFLICT
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.8 Request Account Anonymization

#### 2.8.1 Class Diagram

```plantuml
@startuml
title Request Account Anonymization Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AnonymizationController << (C,#C8E6C9) controller >> {
  -anonymizationService: AnonymizationService
  --
  +requestOwnAnonymization(...): ApiResponse~AnonymizationRequestResponse~
  +approve(...): ApiResponse~AnonymizationRequestResponse~
}
class AnonymizationService << (C,#FFF9C4) service >> {
  +requestOwnAnonymization(accountId)
  +approve(requestId, adminId)
}
class DataAnonymizationRequestRepository << (C,#FFE0B2) repository >> {
  +save
  +findById
}
class AnonymizationRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AnonymizationResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class DataAnonymizationRequest << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AnonymizationController --> AnonymizationService
AnonymizationService --> DataAnonymizationRequestRepository
AnonymizationService ..> DataAnonymizationRequest : persists
DataAnonymizationRequestRepository ..> DataAnonymizationRequest : maps
AnonymizationController ..> AnonymizationRequest : uses
AnonymizationService ..> AnonymizationResponse : returns
@enduml
```

#### 2.8.2 Sequence Diagram

```plantuml
@startuml
title Request Account Anonymization Sequence Diagram
skinparam shadowing false
actor "User" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "AnonymizationController" as Ctrl
participant "AnonymizationService" as Svc
participant "AuditLogService" as Audit
participant "DataAnonymizationRequestRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: request anonymization
activate UI
UI -> Ctrl: POST /api/v1/accounts/me/anonymization-requests
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: requestOwnAnonymization(accountId)
  activate Svc
  Svc -> Repo: find / load aggregate for Request Account Anonymization
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Audit: check preconditions / collaborate
  activate Audit
  Audit --> Svc: precondition result
  deactivate Audit
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(RequestAccountAnonymizationEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: AnonymizationRequestResponse PENDING
    Ctrl --> UI: 200 ApiResponse
  else pending request already exists
    Svc --> Ctrl: 409 ANON_REQUEST_EXISTS
    Ctrl --> UI: error status + ProblemDetail
  else account already anonymized
    Svc --> Ctrl: 409 ANON_ALREADY_DONE
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.9 Approve Anonymization Request

#### 2.9.1 Class Diagram

```plantuml
@startuml
title Approve Anonymization Request Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AnonymizationController << (C,#C8E6C9) controller >> {
  -anonymizationService: AnonymizationService
  --
  +approve(...): ApiResponse~AnonymizationRequestResponse~
}
class AnonymizationService << (C,#FFF9C4) service >> {
  +approve(requestId, adminId)
}
class DataAnonymizationRequestRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class AnonymizationRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AnonymizationResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class DataAnonymizationRequest << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AnonymizationController --> AnonymizationService
AnonymizationService --> DataAnonymizationRequestRepository
AnonymizationService ..> DataAnonymizationRequest : persists
DataAnonymizationRequestRepository ..> DataAnonymizationRequest : maps
AnonymizationController ..> AnonymizationRequest : uses
AnonymizationService ..> AnonymizationResponse : returns
@enduml
```

#### 2.9.2 Sequence Diagram

```plantuml
@startuml
title Approve Anonymization Request Sequence Diagram
skinparam shadowing false
actor "Admin" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "AnonymizationController" as Ctrl
participant "AnonymizationService" as Svc
participant "PiiScrubberService" as Scrub
participant "AuditLogService" as Audit
participant "DataAnonymizationRequestRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: approve anonymization request
activate UI
UI -> Ctrl: POST /api/v1/admin/anonymization-requests/{id}/approve
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: approve(requestId, adminId)
  activate Svc
  Svc -> Repo: find / load aggregate for Approve Anonymization Request
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Scrub: check preconditions / collaborate
  activate Scrub
  Scrub --> Svc: precondition result
  deactivate Scrub
  Svc -> Audit: support step
  activate Audit
  Audit --> Svc: OK / data
  deactivate Audit
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ApproveAnonymizationRequestEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: account PII scrubbed + APPROVED
    Ctrl --> UI: 200 ApiResponse
  else request not PENDING
    Svc --> Ctrl: 409 ANON_INVALID_STATE
    Ctrl --> UI: error status + ProblemDetail
  else admin not authorized
    Svc --> Ctrl: 403 FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.10 Search Public Schools

#### 2.10.1 Class Diagram

```plantuml
@startuml
title Search Public Schools Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class PublicSchoolController << (C,#C8E6C9) controller >> {
  -schoolSearchService: PublicSchoolSearchService
  --
  +searchSchools(...): ResponseEntity~Page~PublicSchoolSearchResponse~~
}
class PublicSchoolSearchService << (C,#FFF9C4) service >> {
  +search(query, pageable): Page~...~
}
class SchoolRepository << (C,#FFE0B2) repository >> {
  +searchByName(String, Pageable)
}
class PublicSchoolSearchRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class PublicSchoolSearchResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class School << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
PublicSchoolController --> PublicSchoolSearchService
PublicSchoolSearchService --> SchoolRepository
PublicSchoolSearchService ..> School : persists
SchoolRepository ..> School : maps
PublicSchoolController ..> PublicSchoolSearchRequest : uses
PublicSchoolSearchService ..> PublicSchoolSearchResponse : returns
@enduml
```

#### 2.10.2 Sequence Diagram

```plantuml
@startuml
title Search Public Schools Sequence Diagram
skinparam shadowing false
actor "Guest" as Actor
participant "WebApp" as UI
participant "PublicSchoolController" as Ctrl
participant "PublicSchoolSearchService" as Svc
participant "SchoolSearchCache" as Cache
participant "SchoolRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: search schools by keyword
activate UI
UI -> Ctrl: GET /api/v1/public/schools?q=
activate Ctrl
note right of Ctrl: public endpoint — skip bearer auth
Ctrl -> Ctrl: validate request DTO (@Valid)
Ctrl -> Svc: search(query, pageable)
activate Svc
Svc -> Repo: find / load aggregate for Search Public Schools
activate Repo
Repo -> DB: SELECT ...
DB --> Repo: rowset
Repo --> Svc: entity / Optional
deactivate Repo
Svc -> Cache: check preconditions / collaborate
activate Cache
Cache --> Svc: precondition result
deactivate Cache
alt preconditions satisfied
  Svc -> Svc: apply domain rules
  Svc -> Repo: save(entity)
  activate Repo
  Repo -> DB: INSERT/UPDATE ...
  DB --> Repo: ok
  Repo --> Svc: persisted entity
  deactivate Repo
  opt side effects
    Svc -> Events: publish(SearchPublicSchoolsEvent)
    activate Events
    Events --> Svc: published
    deactivate Events
  end
  Svc -> Svc: map entity -> response DTO
  Svc --> Ctrl: Page<PublicSchoolSearchResponse>
  Ctrl --> UI: 200 ApiResponse
else query too short
  Svc --> Ctrl: 400 VALIDATION_ERROR
  Ctrl --> UI: error status + ProblemDetail
else page size exceeds limit
  Svc --> Ctrl: 400 PAGE_SIZE_INVALID
  Ctrl --> UI: error status + ProblemDetail
end
deactivate Svc
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.11 Submit School Representative Registration

#### 2.11.1 Class Diagram

```plantuml
@startuml
title Submit School Representative Registration Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class SchoolRepresentativeRegistrationController << (C,#C8E6C9) controller >> {
  -registrationService: SchoolRepresentativeRegistrationService
  -map4dClient: Map4dClient
  -rateLimitService: RateLimitService
  --
  +submitRegistration(...)
  +verifyPhoneOtp(...)
  +getStatus(requestId)
  +autocompletePlace(...)
  +placeDetails(...)
}
class SchoolRepresentativeRegistrationService << (C,#FFF9C4) service >> {
  +submitRegistration(request)
  +verifyPhoneOtp(requestId, otp)
  +getStatus(requestId)
}
class SchoolRepresentativeRegistrationRequestRepository << (C,#FFE0B2) repository >> {
  +save
  +findById
}
class SchoolRepresentativeRegistrationRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class SchoolRepresentativeRegistrationResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
SchoolRepresentativeRegistrationController --> SchoolRepresentativeRegistrationService
SchoolRepresentativeRegistrationService --> SchoolRepresentativeRegistrationRequestRepository
SchoolRepresentativeRegistrationController ..> SchoolRepresentativeRegistrationRequest : uses
SchoolRepresentativeRegistrationService ..> SchoolRepresentativeRegistrationResponse : returns
@enduml
```

#### 2.11.2 Sequence Diagram

```plantuml
@startuml
title Submit School Representative Registration Sequence Diagram
skinparam shadowing false
actor "School Representative" as Actor
participant "WebApp" as UI
participant "SchoolRepresentativeRegistrationController" as Ctrl
participant "SchoolRepresentativeRegistrationService" as Svc
participant "Map4DPlaceClient" as Map
participant "OtpService" as Otp
participant "SchoolRepresentativeRegistrationRequestRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: submit school registration form
activate UI
UI -> Ctrl: POST /api/v1/public/school-representative-registrations
activate Ctrl
note right of Ctrl: public endpoint — skip bearer auth
Ctrl -> Ctrl: validate request DTO (@Valid)
Ctrl -> Svc: submit(request)
activate Svc
Svc -> Repo: find / load aggregate for Submit School Representative Registration
activate Repo
Repo -> DB: SELECT ...
DB --> Repo: rowset
Repo --> Svc: entity / Optional
deactivate Repo
Svc -> Map: check preconditions / collaborate
activate Map
Map --> Svc: precondition result
deactivate Map
Svc -> Otp: support step
activate Otp
Otp --> Svc: OK / data
deactivate Otp
alt preconditions satisfied
  Svc -> Svc: apply domain rules
  Svc -> Repo: save(entity)
  activate Repo
  Repo -> DB: INSERT/UPDATE ...
  DB --> Repo: ok
  Repo --> Svc: persisted entity
  deactivate Repo
  opt side effects
    Svc -> Events: publish(SubmitSchoolRepresentativeRegistrationEvent)
    activate Events
    Events --> Svc: published
    deactivate Events
    Svc -> Notify: enqueue user/ops notification
    activate Notify
    Notify --> Svc: queued
    deactivate Notify
  end
  Svc -> Svc: map entity -> response DTO
  Svc --> Ctrl: registration PENDING
  Ctrl --> UI: 200 ApiResponse
else duplicate phone/email
  Svc --> Ctrl: 409 REGISTRATION_CONFLICT
  Ctrl --> UI: error status + ProblemDetail
else Map4D place invalid
  Svc --> Ctrl: 422 PLACE_INVALID
  Ctrl --> UI: error status + ProblemDetail
end
deactivate Svc
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.12 Verify School Representative Phone

#### 2.12.1 Class Diagram

```plantuml
@startuml
title Verify School Representative Phone Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class SchoolRepresentativeRegistrationController << (C,#C8E6C9) controller >> {
  -registrationService: SchoolRepresentativeRegistrationService
  --
  +verifyPhoneOtp(...)
}
class SchoolRepresentativeRegistrationService << (C,#FFF9C4) service >> {
  +verifyPhoneOtp(requestId, otp)
}
class SchoolRepresentativeRegistrationRequestRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class SchoolRepresentativeRegistrationRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class SchoolRepresentativeRegistrationResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
SchoolRepresentativeRegistrationController --> SchoolRepresentativeRegistrationService
SchoolRepresentativeRegistrationService --> SchoolRepresentativeRegistrationRequestRepository
SchoolRepresentativeRegistrationController ..> SchoolRepresentativeRegistrationRequest : uses
SchoolRepresentativeRegistrationService ..> SchoolRepresentativeRegistrationResponse : returns
@enduml
```

#### 2.12.2 Sequence Diagram

```plantuml
@startuml
title Verify School Representative Phone Sequence Diagram
skinparam shadowing false
actor "School Representative" as Actor
participant "WebApp" as UI
participant "SchoolRepresentativeRegistrationController" as Ctrl
participant "SchoolRepresentativeRegistrationService" as Svc
participant "OtpService" as Otp
participant "SchoolRepresentativeRegistrationRequestRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: submit phone OTP
activate UI
UI -> Ctrl: POST /api/v1/public/school-representative-registrations/verify-phone
activate Ctrl
note right of Ctrl: public endpoint — skip bearer auth
Ctrl -> Ctrl: validate request DTO (@Valid)
Ctrl -> Svc: verifyPhone(request)
activate Svc
Svc -> Repo: find / load aggregate for Verify School Representative Phone
activate Repo
Repo -> DB: SELECT ...
DB --> Repo: rowset
Repo --> Svc: entity / Optional
deactivate Repo
Svc -> Otp: check preconditions / collaborate
activate Otp
Otp --> Svc: precondition result
deactivate Otp
alt preconditions satisfied
  Svc -> Svc: apply domain rules
  Svc -> Repo: save(entity)
  activate Repo
  Repo -> DB: INSERT/UPDATE ...
  DB --> Repo: ok
  Repo --> Svc: persisted entity
  deactivate Repo
  opt side effects
    Svc -> Events: publish(VerifySchoolRepresentativePhoneEvent)
    activate Events
    Events --> Svc: published
    deactivate Events
  end
  Svc -> Svc: map entity -> response DTO
  Svc --> Ctrl: phoneVerified=true
  Ctrl --> UI: 200 ApiResponse
else OTP mismatch
  Svc --> Ctrl: 400 AUTH_OTP_INVALID
  Ctrl --> UI: error status + ProblemDetail
else registration not found
  Svc --> Ctrl: 404 REGISTRATION_NOT_FOUND
  Ctrl --> UI: error status + ProblemDetail
end
deactivate Svc
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.13 Create Booking

#### 2.13.1 Class Diagram

```plantuml
@startuml
title Create Booking Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class BookingController << (C,#C8E6C9) controller >> {
  -bookingService: BookingService
  -actorResolver: BookingActorResolver
  --
  +create(CreateBookingRequest): ResponseEntity~ApiResponse~BookingResponse~~
  +findAll(): ResponseEntity~ApiResponse~List~BookingResponse~~~
  +findById(UUID id): ResponseEntity~ApiResponse~BookingResponse~~
  +findHistory(UUID id): ResponseEntity~ApiResponse~List~BookingStatusHistoryResponse~~~
  +claim(UUID id): ResponseEntity~ApiResponse~BookingResponse~~
  +decline(UUID id, DeclineBookingRequest): ResponseEntity~ApiResponse~BookingResponse~~
  +recordRejection(UUID id, RejectBookingRequest): ResponseEntity~ApiResponse~BookingResponse~~
  +cancel(UUID id, CancelBookingRequest): ResponseEntity~ApiResponse~BookingResponse~~
}
interface BookingService << (I,#B3E5FC) >> {
  +create(req, actor)
  +findAll(actor)
  +findById
  +findHistory
  +claim
  +decline
  +recordRejection
  +cancel
}
class BookingServiceImpl << (C,#FFF9C4) service >> {
  -repository: BookingRepository
  --
  +create(req, actor)
  +findAll(actor)
  +findById
  +findHistory
  +claim
  +decline
  +recordRejection
  +cancel
}
class BookingRepository << (C,#FFE0B2) repository >> {
  +save
  +findById
  +findAllForActor
}
class BookingRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class BookingResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class Booking << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
BookingServiceImpl ..|> BookingService
BookingController --> BookingService
BookingServiceImpl --> BookingRepository
BookingServiceImpl ..> Booking : persists
BookingRepository ..> Booking : maps
BookingController ..> BookingRequest : uses
BookingServiceImpl ..> BookingResponse : returns
@enduml
```

#### 2.13.2 Sequence Diagram

```plantuml
@startuml
title Create Booking Sequence Diagram
skinparam shadowing false
actor "School Representative" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "BookingController" as Ctrl
participant "BookingService" as Svc
participant "BookingStateMachine" as SM
participant "TourPackageService" as Pkg
participant "SchoolAuthorizationService" as School
participant "BookingRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: create booking form submit
activate UI
UI -> Ctrl: POST /api/v1/bookings
activate Ctrl
Ctrl -> Sec: authenticate + authorize SCHOOL_REP
activate Sec
alt authorized
  Sec --> Ctrl: principal
  deactivate Sec
  Ctrl -> Ctrl: validate CreateBookingRequest
  Ctrl -> Svc: create(request, actor)
  activate Svc
  Svc -> School: assertRepOfSchool(actor, schoolId)
  activate School
  alt school membership OK
    School --> Svc: OK
    deactivate School
    Svc -> Pkg: getActivePackage(packageId)
    activate Pkg
    Pkg --> Svc: TourPackage
    deactivate Pkg
    alt package/dates valid
      Svc -> SM: transition(null, CREATE)
      activate SM
      SM --> Svc: DRAFT/SUBMITTED
      deactivate SM
      Svc -> Repo: save(Booking)
      activate Repo
      Repo -> DB: INSERT booking
      DB --> Repo: id
      Repo --> Svc: Booking
      deactivate Repo
      Svc -> Events: publish(BookingCreatedEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: notifySalesQueue(booking)
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
      Svc --> Ctrl: BookingResponse
      Ctrl --> UI: 201 ApiResponse
    else invalid package/dates
      Svc --> Ctrl: 400 BOOKING_VALIDATION_FAILED
      Ctrl --> UI: 400
    end
  else not school rep
    School --> Svc: BOOKING_FORBIDDEN
    deactivate School
    Svc --> Ctrl: 403 BOOKING_FORBIDDEN
    Ctrl --> UI: 403
  end
  deactivate Svc
else auth failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401/403
end
deactivate Ctrl
UI --> Actor: show booking / error
deactivate UI
@enduml
```


### 2.14 Claim Booking

#### 2.14.1 Class Diagram

```plantuml
@startuml
title Claim Booking Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
interface BookingService << (I,#B3E5FC) >> {
  +claim(...)
}
class BookingController << (C,#C8E6C9) controller >> {
  -bookingService: BookingService
  --
  +create(CreateBookingRequest): ResponseEntity~ApiResponse~BookingResponse~~
  +findAll(): ResponseEntity~ApiResponse~List~BookingResponse~~~
  +findById(UUID id): ResponseEntity~ApiResponse~BookingResponse~~
  +findHistory(UUID id): ResponseEntity~ApiResponse~List~BookingStatusHistoryResponse~~~
  +claim(UUID id): ResponseEntity~ApiResponse~BookingResponse~~
  +decline(UUID id, DeclineBookingRequest): ResponseEntity~ApiResponse~BookingResponse~~
  +recordRejection(UUID id, RejectBookingRequest): ResponseEntity~ApiResponse~BookingResponse~~
  +cancel(UUID id, CancelBookingRequest): ResponseEntity~ApiResponse~BookingResponse~~
}
class BookingServiceImpl << (C,#FFF9C4) service >> {
  +claim(id, actor)
}
class BookingRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class BookingRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class BookingResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class Booking << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
BookingServiceImpl ..|> BookingService
BookingController --> BookingService
BookingServiceImpl --> BookingRepository
BookingServiceImpl ..> Booking : persists
BookingRepository ..> Booking : maps
BookingController ..> BookingRequest : uses
BookingServiceImpl ..> BookingResponse : returns
@enduml
```

#### 2.14.2 Sequence Diagram

```plantuml
@startuml
title Claim Booking Sequence Diagram
skinparam shadowing false
actor "Sales Staff" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "BookingController" as Ctrl
participant "BookingService" as Svc
participant "BookingStateMachine" as SM
participant "OptimisticLockHelper" as Lock
participant "BookingRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: claim booking from queue
activate UI
UI -> Ctrl: POST /api/v1/bookings/{id}/claim
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt authorized
  Sec --> Ctrl: principal
  deactivate Sec
  Ctrl -> Svc: claim(id, salesActor)
  activate Svc
  Svc -> Repo: findByIdForUpdate(bookingId)
  activate Repo
  Repo -> DB: SELECT ... FOR UPDATE
  DB --> Repo: Booking
  Repo --> Svc: Booking
  deactivate Repo
  Svc -> Lock: assertVersion(booking)
  activate Lock
  Lock --> Svc: OK / OptimisticLockException
  deactivate Lock
  Svc -> SM: canTransition(status, CLAIM)
  activate SM
  alt transition allowed
    SM --> Svc: nextStatus
    deactivate SM
    Svc -> SM: transition(CLAIM)
    activate SM
    SM --> Svc: updated status
    deactivate SM
    Svc -> Repo: save(Booking)
    activate Repo
    Repo -> DB: UPDATE booking
    DB --> Repo: ok
    Repo --> Svc: Booking
    deactivate Repo
    Svc -> Events: publish(BookingClaimEvent)
    activate Events
    Events --> Svc: published
    deactivate Events
    Svc -> Notify: notifySchoolRep(claimed)
    activate Notify
    Notify --> Svc: queued
    deactivate Notify
    Svc --> Ctrl: BookingResponse CLAIMED
    Ctrl --> UI: 200 ApiResponse
  else already claimed
    SM --> Svc: 409 BOOKING_ALREADY_CLAIMED
    deactivate SM
    Svc --> Ctrl: 409 BOOKING_ALREADY_CLAIMED
    Ctrl --> UI: error
  end
  opt secondary guard failed (wrong status for claim)
    Svc --> Ctrl: 409 BOOKING_INVALID_STATE
    Ctrl --> UI: error
  end
  deactivate Svc
else auth failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401/403
end
deactivate Ctrl
UI --> Actor: render result
deactivate UI
@enduml
```


### 2.15 Decline Booking

#### 2.15.1 Class Diagram

```plantuml
@startuml
title Decline Booking Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
interface BookingService << (I,#B3E5FC) >> {
  +decline(...)
  +recordRejection(...)
}
class BookingController << (C,#C8E6C9) controller >> {
  -bookingService: BookingService
  --
  +create(CreateBookingRequest): ResponseEntity~ApiResponse~BookingResponse~~
  +findAll(): ResponseEntity~ApiResponse~List~BookingResponse~~~
  +findById(UUID id): ResponseEntity~ApiResponse~BookingResponse~~
  +findHistory(UUID id): ResponseEntity~ApiResponse~List~BookingStatusHistoryResponse~~~
  +claim(UUID id): ResponseEntity~ApiResponse~BookingResponse~~
  +decline(UUID id, DeclineBookingRequest): ResponseEntity~ApiResponse~BookingResponse~~
  +recordRejection(UUID id, RejectBookingRequest): ResponseEntity~ApiResponse~BookingResponse~~
  +cancel(UUID id, CancelBookingRequest): ResponseEntity~ApiResponse~BookingResponse~~
}
class BookingServiceImpl << (C,#FFF9C4) service >> {
  +decline(id, actor)
  +recordRejection(id, reason, actor)
}
class BookingRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class BookingRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class BookingResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class Booking << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
BookingServiceImpl ..|> BookingService
BookingController --> BookingService
BookingServiceImpl --> BookingRepository
BookingServiceImpl ..> Booking : persists
BookingRepository ..> Booking : maps
BookingController ..> BookingRequest : uses
BookingServiceImpl ..> BookingResponse : returns
@enduml
```

#### 2.15.2 Sequence Diagram

```plantuml
@startuml
title Decline Booking Sequence Diagram
skinparam shadowing false
actor "Sales Staff" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "BookingController" as Ctrl
participant "BookingService" as Svc
participant "BookingStateMachine" as SM
participant "OptimisticLockHelper" as Lock
participant "BookingRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: decline booking
activate UI
UI -> Ctrl: POST /api/v1/bookings/{id}/decline
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt authorized
  Sec --> Ctrl: principal
  deactivate Sec
  Ctrl -> Svc: decline(id, request, actor)
  activate Svc
  Svc -> Repo: findByIdForUpdate(bookingId)
  activate Repo
  Repo -> DB: SELECT ... FOR UPDATE
  DB --> Repo: Booking
  Repo --> Svc: Booking
  deactivate Repo
  Svc -> Lock: assertVersion(booking)
  activate Lock
  Lock --> Svc: OK / OptimisticLockException
  deactivate Lock
  Svc -> SM: canTransition(status, DECLINE)
  activate SM
  alt transition allowed
    SM --> Svc: nextStatus
    deactivate SM
    Svc -> SM: transition(DECLINE)
    activate SM
    SM --> Svc: updated status
    deactivate SM
    Svc -> Repo: save(Booking)
    activate Repo
    Repo -> DB: UPDATE booking
    DB --> Repo: ok
    Repo --> Svc: Booking
    deactivate Repo
    Svc -> Events: publish(BookingDeclineEvent)
    activate Events
    Events --> Svc: published
    deactivate Events
    Svc -> Notify: notifySchoolRep(declined)
    activate Notify
    Notify --> Svc: queued
    deactivate Notify
    Svc --> Ctrl: BookingResponse DECLINED
    Ctrl --> UI: 200 ApiResponse
  else not claimable by actor
    SM --> Svc: 403 BOOKING_FORBIDDEN
    deactivate SM
    Svc --> Ctrl: 403 BOOKING_FORBIDDEN
    Ctrl --> UI: error
  end
  opt secondary guard failed (invalid decline state)
    Svc --> Ctrl: 409 BOOKING_INVALID_STATE
    Ctrl --> UI: error
  end
  deactivate Svc
else auth failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401/403
end
deactivate Ctrl
UI --> Actor: render result
deactivate UI
@enduml
```


### 2.16 Cancel Booking

#### 2.16.1 Class Diagram

```plantuml
@startuml
title Cancel Booking Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
interface BookingService << (I,#B3E5FC) >> {
  +cancel(...)
}
class BookingController << (C,#C8E6C9) controller >> {
  -bookingService: BookingService
  --
  +create(CreateBookingRequest): ResponseEntity~ApiResponse~BookingResponse~~
  +findAll(): ResponseEntity~ApiResponse~List~BookingResponse~~~
  +findById(UUID id): ResponseEntity~ApiResponse~BookingResponse~~
  +findHistory(UUID id): ResponseEntity~ApiResponse~List~BookingStatusHistoryResponse~~~
  +claim(UUID id): ResponseEntity~ApiResponse~BookingResponse~~
  +decline(UUID id, DeclineBookingRequest): ResponseEntity~ApiResponse~BookingResponse~~
  +recordRejection(UUID id, RejectBookingRequest): ResponseEntity~ApiResponse~BookingResponse~~
  +cancel(UUID id, CancelBookingRequest): ResponseEntity~ApiResponse~BookingResponse~~
}
class BookingServiceImpl << (C,#FFF9C4) service >> {
  +cancel(id, reason, actor)
}
class BookingRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class BookingRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class BookingResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class Booking << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
BookingServiceImpl ..|> BookingService
BookingController --> BookingService
BookingServiceImpl --> BookingRepository
BookingServiceImpl ..> Booking : persists
BookingRepository ..> Booking : maps
BookingController ..> BookingRequest : uses
BookingServiceImpl ..> BookingResponse : returns
@enduml
```

#### 2.16.2 Sequence Diagram

```plantuml
@startuml
title Cancel Booking Sequence Diagram
skinparam shadowing false
actor "School Representative" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "BookingController" as Ctrl
participant "BookingService" as Svc
participant "BookingStateMachine" as SM
participant "OptimisticLockHelper" as Lock
participant "BookingRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: cancel booking with reason
activate UI
UI -> Ctrl: POST /api/v1/bookings/{id}/cancel
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt authorized
  Sec --> Ctrl: principal
  deactivate Sec
  Ctrl -> Svc: cancel(id, request, actor)
  activate Svc
  Svc -> Repo: findByIdForUpdate(bookingId)
  activate Repo
  Repo -> DB: SELECT ... FOR UPDATE
  DB --> Repo: Booking
  Repo --> Svc: Booking
  deactivate Repo
  Svc -> Lock: assertVersion(booking)
  activate Lock
  Lock --> Svc: OK / OptimisticLockException
  deactivate Lock
  Svc -> SM: canTransition(status, CANCEL)
  activate SM
  alt transition allowed
    SM --> Svc: nextStatus
    deactivate SM
    Svc -> SM: transition(CANCEL)
    activate SM
    SM --> Svc: updated status
    deactivate SM
    Svc -> Repo: save(Booking)
    activate Repo
    Repo -> DB: UPDATE booking
    DB --> Repo: ok
    Repo --> Svc: Booking
    deactivate Repo
    Svc -> Events: publish(BookingCancelEvent)
    activate Events
    Events --> Svc: published
    deactivate Events
    Svc -> Notify: notifyParties(cancelled)
    activate Notify
    Notify --> Svc: queued
    deactivate Notify
    Svc --> Ctrl: BookingResponse CANCELLED
    Ctrl --> UI: 200 ApiResponse
  else cancel not allowed in status
    SM --> Svc: 409 BOOKING_INVALID_STATE
    deactivate SM
    Svc --> Ctrl: 409 BOOKING_INVALID_STATE
    Ctrl --> UI: error
  end
  opt secondary guard failed (contract already FINALIZED)
    Svc --> Ctrl: 409 BOOKING_CANCEL_BLOCKED
    Ctrl --> UI: error
  end
  deactivate Svc
else auth failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401/403
end
deactivate Ctrl
UI --> Actor: render result
deactivate UI
@enduml
```


### 2.17 Create Booking Version Proposal

#### 2.17.1 Class Diagram

```plantuml
@startuml
title Create Booking Version Proposal Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class BookingVersionController << (C,#C8E6C9) controller >> {
  -bookingVersionService: BookingVersionService
  -actorResolver: BookingActorResolver
  --
  +findActiveOrLatest
  +findAllVersions
  +getProposalTemplate
  +createProposal
  +accept
  +reject
}
interface BookingVersionService << (I,#B3E5FC) >> {
  +createProposal(bookingId, request, actor)
  +accept(id, actor)
  +reject(id, reason, actor)
}
class BookingVersionRepository << (C,#FFE0B2) repository >> {
  +save
  +findById
  +findByBookingId
}
class BookingVersionServiceImpl << (C,#FFF9C4) service >> {
  -repository: BookingVersionRepository
  --
  +createProposal(bookingId, request, actor)
  +accept(id, actor)
  +reject(id, reason, actor)
}
class BookingVersionRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class BookingVersionResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class BookingVersion << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
BookingVersionServiceImpl ..|> BookingVersionService
BookingVersionController --> BookingVersionService
BookingVersionServiceImpl --> BookingVersionRepository
BookingVersionServiceImpl ..> BookingVersion : persists
BookingVersionRepository ..> BookingVersion : maps
BookingVersionController ..> BookingVersionRequest : uses
BookingVersionServiceImpl ..> BookingVersionResponse : returns
@enduml
```

#### 2.17.2 Sequence Diagram

```plantuml
@startuml
title Create Booking Version Proposal Sequence Diagram
skinparam shadowing false
actor "Sales Staff" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "BookingVersionController" as Ctrl
participant "BookingVersionService" as Svc
participant "BookingStateMachine" as SM
participant "BookingVersionService" as Ver
participant "BookingVersionRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: create version proposal
activate UI
UI -> Ctrl: POST /api/v1/bookings/{id}/versions
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: createProposal(bookingId, request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Create Booking Version Proposal
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> SM: check preconditions / collaborate
  activate SM
  SM --> Svc: precondition result
  deactivate SM
  Svc -> Ver: support step
  activate Ver
  Ver --> Svc: OK / data
  deactivate Ver
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(CreateBookingVersionProposalEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: BookingVersionResponse PROPOSED
    Ctrl --> UI: 200 ApiResponse
  else booking not negotiable
    Svc --> Ctrl: 409 BOOKING_VERSION_INVALID_STATE
    Ctrl --> UI: error status + ProblemDetail
  else price/date validation fail
    Svc --> Ctrl: 400 VERSION_VALIDATION_FAILED
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.18 Accept Booking Version

#### 2.18.1 Class Diagram

```plantuml
@startuml
title Accept Booking Version Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class BookingVersionController << (C,#C8E6C9) controller >> {
  -bookingVersionService: BookingVersionService
  --
  +accept(id)
}
interface BookingVersionService << (I,#B3E5FC) >> {
  +accept(id, actor)
}
class BookingVersionRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class BookingVersionServiceImpl << (C,#FFF9C4) service >> {
  -repository: BookingVersionRepository
  --
  +accept(id, actor)
}
class BookingVersionRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class BookingVersionResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class BookingVersion << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
BookingVersionServiceImpl ..|> BookingVersionService
BookingVersionController --> BookingVersionService
BookingVersionServiceImpl --> BookingVersionRepository
BookingVersionServiceImpl ..> BookingVersion : persists
BookingVersionRepository ..> BookingVersion : maps
BookingVersionController ..> BookingVersionRequest : uses
BookingVersionServiceImpl ..> BookingVersionResponse : returns
@enduml
```

#### 2.18.2 Sequence Diagram

```plantuml
@startuml
title Accept Booking Version Sequence Diagram
skinparam shadowing false
actor "School Representative" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "BookingVersionController" as Ctrl
participant "BookingVersionService" as Svc
participant "BookingStateMachine" as SM
participant "BookingVersionService" as Ver
participant "BookingVersionRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: accept proposed version
activate UI
UI -> Ctrl: POST /api/v1/bookings/{id}/versions/{vid}/accept
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: accept(versionId, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Accept Booking Version
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> SM: check preconditions / collaborate
  activate SM
  SM --> Svc: precondition result
  deactivate SM
  Svc -> Ver: support step
  activate Ver
  Ver --> Svc: OK / data
  deactivate Ver
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(AcceptBookingVersionEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: version ACCEPTED + booking updated
    Ctrl --> UI: 200 ApiResponse
  else not school actor
    Svc --> Ctrl: 403 BOOKING_FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  else version not PROPOSED
    Svc --> Ctrl: 409 BOOKING_VERSION_INVALID_STATE
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.19 Reject Booking Version

#### 2.19.1 Class Diagram

```plantuml
@startuml
title Reject Booking Version Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class BookingVersionController << (C,#C8E6C9) controller >> {
  -bookingVersionService: BookingVersionService
  --
  +reject(id, RejectRequest)
}
interface BookingVersionService << (I,#B3E5FC) >> {
  +reject(id, reason, actor)
}
class BookingVersionRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class BookingVersionServiceImpl << (C,#FFF9C4) service >> {
  -repository: BookingVersionRepository
  --
  +reject(id, reason, actor)
}
class BookingVersionRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class BookingVersionResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class BookingVersion << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
BookingVersionServiceImpl ..|> BookingVersionService
BookingVersionController --> BookingVersionService
BookingVersionServiceImpl --> BookingVersionRepository
BookingVersionServiceImpl ..> BookingVersion : persists
BookingVersionRepository ..> BookingVersion : maps
BookingVersionController ..> BookingVersionRequest : uses
BookingVersionServiceImpl ..> BookingVersionResponse : returns
@enduml
```

#### 2.19.2 Sequence Diagram

```plantuml
@startuml
title Reject Booking Version Sequence Diagram
skinparam shadowing false
actor "School Representative" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "BookingVersionController" as Ctrl
participant "BookingVersionService" as Svc
participant "BookingVersionService" as Ver
participant "BookingVersionRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: reject proposed version
activate UI
UI -> Ctrl: POST /api/v1/bookings/{id}/versions/{vid}/reject
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: reject(versionId, request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Reject Booking Version
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Ver: check preconditions / collaborate
  activate Ver
  Ver --> Svc: precondition result
  deactivate Ver
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(RejectBookingVersionEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: version REJECTED
    Ctrl --> UI: 200 ApiResponse
  else version not PROPOSED
    Svc --> Ctrl: 409 BOOKING_VERSION_INVALID_STATE
    Ctrl --> UI: error status + ProblemDetail
  else reason required
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.20 Create Contract

#### 2.20.1 Class Diagram

```plantuml
@startuml
title Create Contract Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
interface ContractService << (I,#B3E5FC) >> {
  +createDraft(...)
  +attachSignedFile
  +extractAmounts
  +confirmAmounts
  +finalizeSignedContract
  +submitReview
}
class ContractController << (C,#C8E6C9) controller >> {
  -contractService: ContractService
  -actorResolver: BookingActorResolver
  --
  +create(CreateContractRequest): ResponseEntity~ApiResponse~ContractResponse~~
  +findById(UUID id): ResponseEntity~ApiResponse~ContractResponse~~
  +findByBooking(UUID bookingId): ResponseEntity~ApiResponse~ContractResponse~~
  +uploadSigned(UUID id, MultipartFile file): ResponseEntity~ApiResponse~ContractResponse~~
  +extractAmounts(UUID id): ResponseEntity~ApiResponse~ContractResponse~~
  +review(UUID id, ReviewContractRequest): ResponseEntity~ApiResponse~ContractResponse~~
  +finalize(UUID id): ResponseEntity~ApiResponse~ContractResponse~~
}
class ContractServiceImpl << (C,#FFF9C4) service >> {
  +createDraft(bookingVersionId, actor)
  +attachSignedFile
  +extractAmounts
  +confirmAmounts
  +finalizeSignedContract
  +submitReview
}
class ContractRepository << (C,#FFE0B2) repository >> {
  +save
  +findById
  +findActiveByBookingVersion
}
class ContractRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class ContractResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class Contract << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
ContractServiceImpl ..|> ContractService
ContractController --> ContractService
ContractServiceImpl --> ContractRepository
ContractServiceImpl ..> Contract : persists
ContractRepository ..> Contract : maps
ContractController ..> ContractRequest : uses
ContractServiceImpl ..> ContractResponse : returns
@enduml
```

#### 2.20.2 Sequence Diagram

```plantuml
@startuml
title Create Contract Sequence Diagram
skinparam shadowing false
actor "Sales Staff" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "ContractController" as Ctrl
participant "ContractService" as Svc
participant "BookingService" as Bkg
participant "ContractStateMachine" as SM
participant "ContractRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: create contract draft
activate UI
UI -> Ctrl: POST /api/v1/contracts
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: create(request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Create Contract
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Bkg: check preconditions / collaborate
  activate Bkg
  Bkg --> Svc: precondition result
  deactivate Bkg
  Svc -> SM: support step
  activate SM
  SM --> Svc: OK / data
  deactivate SM
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(CreateContractEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: ContractResponse DRAFT
    Ctrl --> UI: 200 ApiResponse
  else booking not accepted
    Svc --> Ctrl: 409 CONTRACT_PRECONDITION_FAILED
    Ctrl --> UI: error status + ProblemDetail
  else contract already exists
    Svc --> Ctrl: 409 CONTRACT_EXISTS
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.21 Upload Signed Contract

#### 2.21.1 Class Diagram

```plantuml
@startuml
title Upload Signed Contract Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
interface ContractService << (I,#B3E5FC) >> {
  +attachSignedFile(...)
}
class ContractController << (C,#C8E6C9) controller >> {
  -contractService: ContractService
  --
  +create(CreateContractRequest): ResponseEntity~ApiResponse~ContractResponse~~
  +findById(UUID id): ResponseEntity~ApiResponse~ContractResponse~~
  +findByBooking(UUID bookingId): ResponseEntity~ApiResponse~ContractResponse~~
  +uploadSigned(UUID id, MultipartFile file): ResponseEntity~ApiResponse~ContractResponse~~
  +extractAmounts(UUID id): ResponseEntity~ApiResponse~ContractResponse~~
  +review(UUID id, ReviewContractRequest): ResponseEntity~ApiResponse~ContractResponse~~
  +finalize(UUID id): ResponseEntity~ApiResponse~ContractResponse~~
}
class ContractServiceImpl << (C,#FFF9C4) service >> {
  +attachSignedFile(id, file, actor)
}
class StorageClient << (C,#B2EBF2) integration >> {
  +upload(file): objectKey
}
class ContractRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class ContractRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class ContractResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class Contract << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
ContractServiceImpl ..|> ContractService
ContractController --> ContractService
ContractServiceImpl --> ContractRepository
ContractServiceImpl ..> Contract : persists
ContractRepository ..> Contract : maps
ContractController ..> ContractRequest : uses
ContractServiceImpl ..> ContractResponse : returns
@enduml
```

#### 2.21.2 Sequence Diagram

```plantuml
@startuml
title Upload Signed Contract Sequence Diagram
skinparam shadowing false
actor "Sales Staff" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "ContractController" as Ctrl
participant "ContractService" as Svc
participant "ContractStorageService" as S3
participant "ContractStateMachine" as SM
participant "ContractRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: upload signed contract PDF
activate UI
UI -> Ctrl: POST /api/v1/contracts/{id}/upload-signed (multipart)
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt authorized
  Sec --> Ctrl: principal
  deactivate Sec
  Ctrl -> Ctrl: validate file type/size
  Ctrl -> Svc: uploadSigned(id, file, actor)
  activate Svc
  Svc -> Repo: findById(contractId)
  activate Repo
  Repo -> DB: SELECT contract
  DB --> Repo: Contract
  Repo --> Svc: Contract
  deactivate Repo
  alt contract state allows upload
    Svc -> S3: putObject(key, bytes)
    activate S3
    alt S3 OK
      S3 --> Svc: objectKey + etag
      deactivate S3
      Svc -> SM: transition(UPLOAD_SIGNED)
      activate SM
      SM --> Svc: SIGNED_UPLOADED
      deactivate SM
      Svc -> Repo: save(metadata)
      activate Repo
      Repo -> DB: UPDATE contract file fields
      DB --> Repo: ok
      Repo --> Svc: Contract
      deactivate Repo
      Svc -> Events: publish(ContractSignedUploadedEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc --> Ctrl: file stored + metadata
      Ctrl --> UI: 200
    else storage failure
      S3 --> Svc: STORAGE_ERROR
      deactivate S3
      Svc --> Ctrl: 502 STORAGE_ERROR
      Ctrl --> UI: 502
    end
  else invalid state / bad file
    Svc --> Ctrl: 400/409 CONTRACT_FILE_INVALID
    Ctrl --> UI: 400/409
  end
  deactivate Svc
else auth failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401/403
end
deactivate Ctrl
UI --> Actor: upload result
deactivate UI
@enduml
```


### 2.22 Extract Contract Amounts

#### 2.22.1 Class Diagram

```plantuml
@startuml
title Extract Contract Amounts Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
interface ContractService << (I,#B3E5FC) >> {
  +extractAmounts(...)
  +confirmAmounts(...)
}
class ContractController << (C,#C8E6C9) controller >> {
  -contractService: ContractService
  --
  +create(CreateContractRequest): ResponseEntity~ApiResponse~ContractResponse~~
  +findById(UUID id): ResponseEntity~ApiResponse~ContractResponse~~
  +findByBooking(UUID bookingId): ResponseEntity~ApiResponse~ContractResponse~~
  +uploadSigned(UUID id, MultipartFile file): ResponseEntity~ApiResponse~ContractResponse~~
  +extractAmounts(UUID id): ResponseEntity~ApiResponse~ContractResponse~~
  +review(UUID id, ReviewContractRequest): ResponseEntity~ApiResponse~ContractResponse~~
  +finalize(UUID id): ResponseEntity~ApiResponse~ContractResponse~~
}
class ContractServiceImpl << (C,#FFF9C4) service >> {
  +extractAmounts(id, actor)
  +confirmAmounts(id, amounts, actor)
}
class VietOcrClient << (C,#B2EBF2) integration >> {
  +extractAmounts(documentBytes)
}
class ContractRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class ContractRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class ContractResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class Contract << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
ContractServiceImpl ..|> ContractService
ContractController --> ContractService
ContractServiceImpl --> ContractRepository
ContractServiceImpl ..> Contract : persists
ContractRepository ..> Contract : maps
ContractController ..> ContractRequest : uses
ContractServiceImpl ..> ContractResponse : returns
@enduml
```

#### 2.22.2 Sequence Diagram

```plantuml
@startuml
title Extract Contract Amounts Sequence Diagram
skinparam shadowing false
actor "Sales Staff" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "ContractController" as Ctrl
participant "ContractService" as Svc
participant "ContractStorageService" as S3
participant "VietOCRClient" as OCR
participant "ContractRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: extract contract amounts
activate UI
UI -> Ctrl: POST /api/v1/contracts/{id}/extract-amounts
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt authorized
  Sec --> Ctrl: principal
  deactivate Sec
  Ctrl -> Svc: extractAmounts(id, actor)
  activate Svc
  Svc -> Repo: findById(contractId)
  activate Repo
  Repo -> DB: SELECT
  DB --> Repo: Contract
  Repo --> Svc: Contract
  deactivate Repo
  alt signed file present
    Svc -> S3: getObject(signedKey)
    activate S3
    S3 --> Svc: pdfBytes
    deactivate S3
    Svc -> OCR: extract(pdfBytes)
    activate OCR
    alt OCR success
      OCR --> Svc: amounts DTO
      deactivate OCR
      Svc -> Repo: save(extracted amounts)
      activate Repo
      Repo -> DB: UPDATE amounts
      DB --> Repo: ok
      Repo --> Svc: Contract
      deactivate Repo
      Svc -> Events: publish(ContractAmountsExtractedEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc --> Ctrl: OCR amounts filled
      Ctrl --> UI: 200
    else OCR failure
      OCR --> Svc: OCR_FAILED
      deactivate OCR
      Svc --> Ctrl: 422 OCR_FAILED
      Ctrl --> UI: 422
    end
  else no signed file
    Svc --> Ctrl: 409 CONTRACT_NO_SIGNED_FILE
    Ctrl --> UI: 409
  end
  deactivate Svc
else auth failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401/403
end
deactivate Ctrl
UI --> Actor: show amounts / error
deactivate UI
@enduml
```


### 2.23 Finalize Contract

#### 2.23.1 Class Diagram

```plantuml
@startuml
title Finalize Contract Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
interface ContractService << (I,#B3E5FC) >> {
  +submitReview(...)
  +finalizeSignedContract(...)
}
class ContractController << (C,#C8E6C9) controller >> {
  -contractService: ContractService
  --
  +create(CreateContractRequest): ResponseEntity~ApiResponse~ContractResponse~~
  +findById(UUID id): ResponseEntity~ApiResponse~ContractResponse~~
  +findByBooking(UUID bookingId): ResponseEntity~ApiResponse~ContractResponse~~
  +uploadSigned(UUID id, MultipartFile file): ResponseEntity~ApiResponse~ContractResponse~~
  +extractAmounts(UUID id): ResponseEntity~ApiResponse~ContractResponse~~
  +review(UUID id, ReviewContractRequest): ResponseEntity~ApiResponse~ContractResponse~~
  +finalize(UUID id): ResponseEntity~ApiResponse~ContractResponse~~
}
class ContractServiceImpl << (C,#FFF9C4) service >> {
  +submitReview(id, actor)
  +finalizeSignedContract(id, actor)
}
class ContractRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class OperationPlanRepository << (C,#FFE0B2) repository >> {
  +save(initial plan)
}
class ContractRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class ContractResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class Contract << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
ContractServiceImpl ..|> ContractService
ContractController --> ContractService
ContractServiceImpl --> ContractRepository
ContractServiceImpl --> OperationPlanRepository
ContractServiceImpl ..> Contract : persists
ContractRepository ..> Contract : maps
ContractController ..> ContractRequest : uses
ContractServiceImpl ..> ContractResponse : returns
@enduml
```

#### 2.23.2 Sequence Diagram

```plantuml
@startuml
title Finalize Contract Sequence Diagram
skinparam shadowing false
actor "Tour Manager" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "ContractController" as Ctrl
participant "ContractService" as Svc
participant "ContractStateMachine" as SM
participant "OperationPlanService" as Op
participant "ContractRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: finalize signed contract
activate UI
UI -> Ctrl: POST /api/v1/contracts/{id}/finalize
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: finalize(id, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Finalize Contract
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> SM: check preconditions / collaborate
  activate SM
  SM --> Svc: precondition result
  deactivate SM
  Svc -> Op: support step
  activate Op
  Op --> Svc: OK / data
  deactivate Op
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(FinalizeContractEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: Contract FINALIZED + op plan seed
    Ctrl --> UI: 200 ApiResponse
  else amounts incomplete
    Svc --> Ctrl: 409 CONTRACT_NOT_READY
    Ctrl --> UI: error status + ProblemDetail
  else review still pending
    Svc --> Ctrl: 409 CONTRACT_REVIEW_PENDING
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.24 Import Roster Spreadsheet

#### 2.24.1 Class Diagram

```plantuml
@startuml
title Import Roster Spreadsheet Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class RosterController << (C,#C8E6C9) controller >> {
  -rosterImportService: RosterImportService
  -rosterStudentCommandService: RosterStudentCommandService
  -medicalService: RosterStudentMedicalService
  --
  +importRoster
  +getImportStatus
  +listStudents
  +createStudent
  +updateStudent
  +deleteStudent
  +upsertStudentMedical
  +listAccompanying
  +createAccompanying
  +updateAccompanying
  +deleteAccompanying
  +downloadTemplate
}
class RosterImportService << (C,#FFF9C4) service >> {
  +importRoster(bookingId, file, actor)
  +getImportStatus(batchId)
}
class RosterImportBatchRepository << (C,#FFE0B2) repository >> {
  +save
  +findById
}
class BookingRosterStudentRepository << (C,#FFE0B2) repository >> {
  +saveAll
  +findByBookingId
}
class RosterImportRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class RosterImportResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class BookingRosterStudent << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
RosterController --> RosterImportService
RosterImportService --> BookingRosterStudentRepository
RosterImportService --> RosterImportBatchRepository
RosterImportService ..> BookingRosterStudent : persists
BookingRosterStudentRepository ..> BookingRosterStudent : maps
RosterController ..> RosterImportRequest : uses
RosterImportService ..> RosterImportResponse : returns
@enduml
```

#### 2.24.2 Sequence Diagram

```plantuml
@startuml
title Import Roster Spreadsheet Sequence Diagram
skinparam shadowing false
actor "School Representative" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "RosterController" as Ctrl
participant "RosterImportService" as Svc
participant "RosterSpreadsheetParser" as Xlsx
participant "RosterRowValidator" as Val
participant "BookingRosterStudentRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: upload roster spreadsheet
activate UI
UI -> Ctrl: POST /api/v1/rosters/{planId}/import
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: importSpreadsheet(planId, file, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Import Roster Spreadsheet
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Xlsx: check preconditions / collaborate
  activate Xlsx
  Xlsx --> Svc: precondition result
  deactivate Xlsx
  Svc -> Val: support step
  activate Val
  Val --> Svc: OK / data
  deactivate Val
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ImportRosterSpreadsheetEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: imported student rows + report
    Ctrl --> UI: 200 ApiResponse
  else schema validation errors
    Svc --> Ctrl: 400 ROSTER_IMPORT_INVALID
    Ctrl --> UI: error status + ProblemDetail
  else roster locked
    Svc --> Ctrl: 409 ROSTER_LOCKED
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.25 Add Roster Student

#### 2.25.1 Class Diagram

```plantuml
@startuml
title Add Roster Student Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class RosterController << (C,#C8E6C9) controller >> {
  -rosterStudentCommandService: RosterStudentCommandService
  --
  +createStudent
  +updateStudent
  +deleteStudent
}
class RosterStudentCommandService << (C,#FFF9C4) service >> {
  +createStudent
  +updateStudent
  +deleteStudent
}
class BookingRosterStudentRepository << (C,#FFE0B2) repository >> {
  +save
  +findById
  +delete
}
class RosterStudentCommandRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class RosterStudentCommandResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class BookingRosterStudent << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
RosterController --> RosterStudentCommandService
RosterStudentCommandService --> BookingRosterStudentRepository
RosterStudentCommandService ..> BookingRosterStudent : persists
BookingRosterStudentRepository ..> BookingRosterStudent : maps
RosterController ..> RosterStudentCommandRequest : uses
RosterStudentCommandService ..> RosterStudentCommandResponse : returns
@enduml
```

#### 2.25.2 Sequence Diagram

```plantuml
@startuml
title Add Roster Student Sequence Diagram
skinparam shadowing false
actor "School Representative" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "RosterController" as Ctrl
participant "RosterStudentCommandService" as Svc
participant "RosterStudentValidator" as Val
participant "BookingRosterStudentRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: add student to roster
activate UI
UI -> Ctrl: POST /api/v1/rosters/{planId}/students
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: addStudent(planId, request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Add Roster Student
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Val: check preconditions / collaborate
  activate Val
  Val --> Svc: precondition result
  deactivate Val
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(AddRosterStudentEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: RosterStudentResponse
    Ctrl --> UI: 200 ApiResponse
  else roster locked
    Svc --> Ctrl: 409 ROSTER_LOCKED
    Ctrl --> UI: error status + ProblemDetail
  else duplicate student code
    Svc --> Ctrl: 409 STUDENT_DUPLICATE
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.26 Update Roster Student Medical Info

#### 2.26.1 Class Diagram

```plantuml
@startuml
title Update Roster Student Medical Info Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class RosterController << (C,#C8E6C9) controller >> {
  -medicalService: RosterStudentMedicalService
  --
  +listStudentMedical
  +upsertStudentMedical
}
class RosterStudentMedicalService << (C,#FFF9C4) service >> {
  +list
  +upsert
}
class RosterStudentMedicalRepository << (C,#FFE0B2) repository >> {
  +findByStudentId
  +save
}
class RosterStudentMedicalRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class RosterStudentMedicalResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class RosterStudentMedical << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
RosterController --> RosterStudentMedicalService
RosterStudentMedicalService --> RosterStudentMedicalRepository
RosterStudentMedicalService ..> RosterStudentMedical : persists
RosterStudentMedicalRepository ..> RosterStudentMedical : maps
RosterController ..> RosterStudentMedicalRequest : uses
RosterStudentMedicalService ..> RosterStudentMedicalResponse : returns
@enduml
```

#### 2.26.2 Sequence Diagram

```plantuml
@startuml
title Update Roster Student Medical Info Sequence Diagram
skinparam shadowing false
actor "School Representative" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "RosterController" as Ctrl
participant "RosterStudentMedicalService" as Svc
participant "AuditLogService" as Audit
participant "RosterStudentMedicalRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: upsert medical info
activate UI
UI -> Ctrl: PATCH /api/v1/rosters/students/{id}/medical
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: updateMedical(id, request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Update Roster Student Medical Info
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Audit: check preconditions / collaborate
  activate Audit
  Audit --> Svc: precondition result
  deactivate Audit
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(UpdateRosterStudentMedicalInfoEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: updated medical fields
    Ctrl --> UI: 200 ApiResponse
  else student not found
    Svc --> Ctrl: 404 STUDENT_NOT_FOUND
    Ctrl --> UI: error status + ProblemDetail
  else roster locked / plan READY+
    Svc --> Ctrl: 409 ROSTER_LOCKED
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.27 Manage Accompanying Staff

#### 2.27.1 Class Diagram

```plantuml
@startuml
title Manage Accompanying Staff Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class RosterController << (C,#C8E6C9) controller >> {
  -accompanyingService: BookingRosterAccompanyingService
  --
  +listAccompanying
  +createAccompanying
  +updateAccompanying
  +deleteAccompanying
}
class BookingRosterAccompanyingService << (C,#FFF9C4) service >> {
  +list
  +create
  +update
  +delete
}
class BookingRosterAccompanyingRepository << (C,#FFE0B2) repository >> {
  +save
  +findByBookingId
  +delete
}
class BookingRosterAccompanyingRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class BookingRosterAccompanyingResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class BookingRosterAccompanying << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
RosterController --> BookingRosterAccompanyingService
BookingRosterAccompanyingService --> BookingRosterAccompanyingRepository
BookingRosterAccompanyingService ..> BookingRosterAccompanying : persists
BookingRosterAccompanyingRepository ..> BookingRosterAccompanying : maps
RosterController ..> BookingRosterAccompanyingRequest : uses
BookingRosterAccompanyingService ..> BookingRosterAccompanyingResponse : returns
@enduml
```

#### 2.27.2 Sequence Diagram

```plantuml
@startuml
title Manage Accompanying Staff Sequence Diagram
skinparam shadowing false
actor "School Representative" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "RosterController" as Ctrl
participant "BookingRosterAccompanyingService" as Svc
participant "AccompanyingStaffValidator" as Val
participant "BookingRosterAccompanyingRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: manage accompanying adults
activate UI
UI -> Ctrl: POST /api/v1/rosters/{planId}/accompanying
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: upsertAccompanying(planId, request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Manage Accompanying Staff
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Val: check preconditions / collaborate
  activate Val
  Val --> Svc: precondition result
  deactivate Val
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ManageAccompanyingStaffEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: AccompanyingStaffResponse
    Ctrl --> UI: 200 ApiResponse
  else roster locked
    Svc --> Ctrl: 409 ROSTER_LOCKED
    Ctrl --> UI: error status + ProblemDetail
  else phone invalid
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.28 Confirm Operation Plan Roster

#### 2.28.1 Class Diagram

```plantuml
@startuml
title Confirm Operation Plan Roster Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
interface OperationPlanService << (I,#B3E5FC) >> {
  +lockRoster(...)
  +confirmRoster(...)
}
class OperationPlanController << (C,#C8E6C9) controller >> {
  -operationPlanService: OperationPlanService
  --
  +findAll(): ResponseEntity~ApiResponse~List~OperationPlanResponse~~~
  +findById(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +claim(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +submitForReview(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +review(UUID id, ReviewDecisionRequest): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +readyCheck(UUID id): ResponseEntity~ApiResponse~ReadyCheckResponse~~
  +lock(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +start(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +complete(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +confirmRoster(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +lockRoster(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +assignStudentVehicle(...): ResponseEntity~ApiResponse~?~~
  +assignAccompanyingVehicle(...): ResponseEntity~ApiResponse~?~~
  +uploadInsurance(...): ResponseEntity~ApiResponse~?~~
  +managePrepTasks(...): ResponseEntity~ApiResponse~?~~
}
class OperationPlanServiceImpl << (C,#FFF9C4) service >> {
  +lockRoster(id, actor)
  +confirmRoster(id, actor)
}
class OperationPlanRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class OperationPlanRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class OperationPlanResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class OperationPlan << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
OperationPlanServiceImpl ..|> OperationPlanService
OperationPlanController --> OperationPlanService
OperationPlanServiceImpl --> OperationPlanRepository
OperationPlanServiceImpl ..> OperationPlan : persists
OperationPlanRepository ..> OperationPlan : maps
OperationPlanController ..> OperationPlanRequest : uses
OperationPlanServiceImpl ..> OperationPlanResponse : returns
@enduml
```

#### 2.28.2 Sequence Diagram

```plantuml
@startuml
title Confirm Operation Plan Roster Sequence Diagram
skinparam shadowing false
actor "Tour Operator Staff" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "OperationPlanController" as Ctrl
participant "OperationPlanService" as Svc
participant "SchoolAuthorizationService" as School
participant "PhoneAttestationService" as Attest
participant "RosterConfirmValidator" as Val
participant "OperationPlanRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: confirm operation plan roster
activate UI
UI -> Ctrl: POST /api/v1/operation-plans/{id}/confirm-roster
activate Ctrl
Ctrl -> Sec: authenticate
activate Sec
alt authenticated
  Sec --> Ctrl: principal
  deactivate Sec
  Ctrl -> Svc: confirmRoster(id, actor)
  activate Svc
  Svc -> Repo: getOrThrow(planId)
  activate Repo
  Repo -> DB: SELECT plan + roster
  DB --> Repo: aggregate
  Repo --> Svc: OperationPlan
  deactivate Repo
  alt ONLINE school-rep path
    Svc -> School: assertRepOfSchool(actor, schoolId)
    activate School
    School --> Svc: OK / FORBIDDEN
    deactivate School
  else OFFLINE phone attestation path
    Svc -> Attest: verifyPhoneAttestation(actor, plan)
    activate Attest
    Attest --> Svc: OK / FORBIDDEN
    deactivate Attest
  end
  Svc -> Val: validateRosterConfirmable(plan)
  activate Val
  alt roster complete (students + medical)
    Val --> Svc: OK
    deactivate Val
    Svc -> Repo: save(rosterConfirmed=true)
    activate Repo
    Repo -> DB: UPDATE
    DB --> Repo: ok
    Repo --> Svc: OperationPlan
    deactivate Repo
    Svc -> Events: publish(RosterConfirmedEvent)
    activate Events
    Events --> Svc: published
    deactivate Events
    Svc -> Notify: notifyOps(rosterConfirmed)
    activate Notify
    Notify --> Svc: queued
    deactivate Notify
    Svc --> Ctrl: rosterConfirmed=true
    Ctrl --> UI: 200
  else empty/incomplete roster
    Val --> Svc: ROSTER_NOT_CONFIRMABLE
    deactivate Val
    Svc --> Ctrl: 409 ROSTER_NOT_CONFIRMABLE
    Ctrl --> UI: 409
  end
  opt auth/attestation failed
    Svc --> Ctrl: 403 ROSTER_CONFIRM_FORBIDDEN
    Ctrl --> UI: 403
  end
  deactivate Svc
else auth failed
  Sec --> Ctrl: 401
  deactivate Sec
  Ctrl --> UI: 401
end
deactivate Ctrl
UI --> Actor: confirmed / error
deactivate UI
@enduml
```


### 2.29 Dispatch Parent Consent Package

#### 2.29.1 Class Diagram

```plantuml
@startuml
title Dispatch Parent Consent Package Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class ParentConsentController << (C,#C8E6C9) controller >> {
  -service: ParentConsentInvitationService
  -bookingActorResolver: BookingActorResolver
  --
  +dispatch(UUID bookingId, DispatchConsentRequest): ResponseEntity~ApiResponse~?~~
  +statuses(UUID bookingId): ResponseEntity~ApiResponse~?~~
  +schoolStatuses(UUID bookingId): ResponseEntity~ApiResponse~?~~
  +open(String token): ResponseEntity~ApiResponse~?~~
  +sendOtp(String token, SendOtpRequest): ResponseEntity~ApiResponse~Void~~
  +submit(String token, SubmitConsentRequest): ResponseEntity~ApiResponse~?~~
  +resend(UUID invitationId): ResponseEntity~ApiResponse~?~~
}
class ParentConsentInvitationService << (C,#FFF9C4) service >> {
  +dispatch(planId, actor)
  +statuses(planId)
  +open(token)
  +sendOtp(token)
  +submit(token, otp, choices)
}
class AuthorizationRecordRepository << (C,#FFE0B2) repository >> {
  +saveAll
  +findByPlanId
}
class NotificationService << (C,#FFF9C4) service >> {
  +sendConsentInvite(parent)
}
class ParentConsentInvitationRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class ParentConsentInvitationResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class AuthorizationRecord << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
ParentConsentController --> ParentConsentInvitationService
ParentConsentInvitationService --> AuthorizationRecordRepository
ParentConsentInvitationService ..> AuthorizationRecord : persists
AuthorizationRecordRepository ..> AuthorizationRecord : maps
ParentConsentController ..> ParentConsentInvitationRequest : uses
ParentConsentInvitationService ..> ParentConsentInvitationResponse : returns
@enduml
```

#### 2.29.2 Sequence Diagram

```plantuml
@startuml
title Dispatch Parent Consent Package Sequence Diagram
skinparam shadowing false
actor "School Representative" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "ParentConsentController" as Ctrl
participant "ParentConsentInvitationService" as Svc
participant "ConsentTokenService" as Tok
participant "SmsSender" as SMS
participant "EmailSender" as Mail
participant "AuthorizationRecordRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: dispatch parent consent package
activate UI
UI -> Ctrl: POST /api/v1/parent-consents/dispatch
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt authorized
  Sec --> Ctrl: principal
  deactivate Sec
  Ctrl -> Svc: dispatch(bookingId, request, actor)
  activate Svc
  Svc -> Repo: load booking + confirmed roster contacts
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: aggregate
  Repo --> Svc: roster + parents
  deactivate Repo
  alt rosterConfirmed && contacts present
    loop each parent contact
      Svc -> Tok: issueConsentToken(studentId, parentContact)
      activate Tok
      Tok --> Svc: token + deadlineAt
      deactivate Tok
      Svc -> Repo: save(ConsentInvitation PENDING)
      activate Repo
      Repo -> DB: INSERT
      DB --> Repo: ok
      Repo --> Svc: invitation
      deactivate Repo
      opt SMS channel
        Svc -> SMS: send(consentLink)
        activate SMS
        SMS --> Svc: accepted
        deactivate SMS
      end
      opt email channel
        Svc -> Mail: send(consentLink)
        activate Mail
        Mail --> Svc: accepted
        deactivate Mail
      end
    end
    Svc -> Events: publish(ConsentPackageDispatchedEvent)
    activate Events
    Events --> Svc: published
    deactivate Events
    Svc -> Notify: summarizeDispatch(count)
    activate Notify
    Notify --> Svc: queued
    deactivate Notify
    Svc --> Ctrl: invitations created
    Ctrl --> UI: 200
  else roster not confirmed / no contacts
    Svc --> Ctrl: 409 CONSENT_PRECONDITION_FAILED
    Ctrl --> UI: 409
  end
  deactivate Svc
else auth failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401/403
end
deactivate Ctrl
UI --> Actor: dispatch summary / error
deactivate UI
@enduml
```


### 2.30 Submit Public Parent Consent

#### 2.30.1 Class Diagram

```plantuml
@startuml
title Submit Public Parent Consent Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class ParentConsentController << (C,#C8E6C9) controller >> {
  -service: ParentConsentInvitationService
  --
  +dispatch(UUID bookingId, DispatchConsentRequest): ResponseEntity~ApiResponse~?~~
  +statuses(UUID bookingId): ResponseEntity~ApiResponse~?~~
  +schoolStatuses(UUID bookingId): ResponseEntity~ApiResponse~?~~
  +open(String token): ResponseEntity~ApiResponse~?~~
  +sendOtp(String token, SendOtpRequest): ResponseEntity~ApiResponse~Void~~
  +submit(String token, SubmitConsentRequest): ResponseEntity~ApiResponse~?~~
  +resend(UUID invitationId): ResponseEntity~ApiResponse~?~~
}
class ParentConsentInvitationService << (C,#FFF9C4) service >> {
  +open
  +sendOtp
  +submit
}
class ConsentGateService << (C,#FFF9C4) service >> {
  +assertConsentOpen(token)
  +recordDecision(...)
}
class AuthorizationRecordRepository << (C,#FFE0B2) repository >> {
  +findByToken
  +save
}
class ParentConsentInvitationRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class ParentConsentInvitationResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class AuthorizationRecord << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
ParentConsentController --> ParentConsentInvitationService
ParentConsentInvitationService --> AuthorizationRecordRepository
ParentConsentInvitationService --> ConsentGateService
ParentConsentInvitationService ..> AuthorizationRecord : persists
AuthorizationRecordRepository ..> AuthorizationRecord : maps
ParentConsentController ..> ParentConsentInvitationRequest : uses
ParentConsentInvitationService ..> ParentConsentInvitationResponse : returns
@enduml
```

#### 2.30.2 Sequence Diagram

```plantuml
@startuml
title Submit Public Parent Consent Sequence Diagram
skinparam shadowing false
actor "Parent" as Actor
participant "WebApp PublicConsentPage" as UI
participant "ParentConsentController" as Ctrl
participant "ParentConsentInvitationService" as Svc
participant "ConsentTokenService" as Tok
participant "OtpService" as Otp
participant "AuthorizationRecordService" as Authz
participant "AuthorizationRecordRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: open consent link + submit decision
activate UI
UI -> Ctrl: POST /api/v1/public/parent-consents/{token}/submit
activate Ctrl
note right of Ctrl: public endpoint
Ctrl -> Svc: submit(token, request)
activate Svc
Svc -> Tok: resolve(token)
activate Tok
alt token valid and not expired
  Tok --> Svc: ConsentInvitation
  deactivate Tok
  Svc -> Otp: verify(parentPhone, otp)
  activate Otp
  alt OTP OK
    Otp --> Svc: OK
    deactivate Otp
    Svc -> Authz: upsertFaceAttendance(studentId, GRANTED|DENIED)
    activate Authz
    Authz -> Repo: save(AuthorizationRecord)
    activate Repo
    Repo -> DB: UPSERT authorization_records
    DB --> Repo: ok
    Repo --> Authz: record
    deactivate Repo
    Authz --> Svc: FACE_ATTENDANCE decision
    deactivate Authz
    Svc -> Events: publish(ParentConsentSubmittedEvent)
    activate Events
    Events --> Svc: published
    deactivate Events
    Svc -> Notify: ackParent(decision)
    activate Notify
    Notify --> Svc: queued
    deactivate Notify
    Svc --> Ctrl: FACE_ATTENDANCE GRANTED/DENIED
    Ctrl --> UI: 200
  else OTP invalid
    Otp --> Svc: AUTH_OTP_INVALID
    deactivate Otp
    Svc --> Ctrl: 400 AUTH_OTP_INVALID
    Ctrl --> UI: 400
  end
else token invalid/expired
  Tok --> Svc: CONSENT_TOKEN_INVALID
  deactivate Tok
  Svc --> Ctrl: 401 CONSENT_TOKEN_INVALID
  Ctrl --> UI: 401
end
deactivate Svc
deactivate Ctrl
UI --> Actor: confirmation page / error
deactivate UI
@enduml
```


### 2.31 Face Consent Deadline Auto-Decline

#### 2.31.1 Class Diagram

```plantuml
@startuml
title Face Consent Deadline Auto-Decline Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class FaceConsentDeadlineJob << (C,#F5F5F5) scheduler >> {
  -faceConsentDeadlineService: FaceConsentDeadlineService
  --
  +run(): void
}
class FaceConsentDeadlineService << (C,#FFF9C4) service >> {
  +autoDeclineExpired(): int
}
class AuthorizationRecordRepository << (C,#FFE0B2) repository >> {
  +findExpiredPendingFace()
  +saveAll
}
class FaceConsentDeadlineRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class FaceConsentDeadlineResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class AuthorizationRecord << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
FaceConsentDeadlineJob --> FaceConsentDeadlineService
FaceConsentDeadlineService --> AuthorizationRecordRepository
FaceConsentDeadlineService ..> AuthorizationRecord : persists
AuthorizationRecordRepository ..> AuthorizationRecord : maps
FaceConsentDeadlineJob ..> FaceConsentDeadlineRequest : uses
FaceConsentDeadlineService ..> FaceConsentDeadlineResponse : returns
@enduml
```

#### 2.31.2 Sequence Diagram

```plantuml
@startuml
title Face Consent Deadline Auto-Decline Sequence Diagram
skinparam shadowing false
actor "Scheduler" as Actor
participant "FaceConsentDeadlineJob" as Job
participant "FaceConsentDeadlineService" as Svc
participant "AuthorizationRecordRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB
participant "AuditLogService" as Audit

Actor -> Job: cron trigger (scheduled)
activate Job
Job -> Svc: autoDeclineExpired()
activate Svc
Svc -> Repo: findExpiredPendingFace(now)
activate Repo
Repo -> DB: SELECT authorization_records WHERE FACE_ATTENDANCE PENDING AND deadline_at < now
DB --> Repo: pending rows
Repo --> Svc: List<AuthorizationRecord>
deactivate Repo
alt expired PENDING FACE rows exist
  loop each expired authorization_record
    Svc -> Svc: mark DENIED (default-deny)
    Svc -> Repo: save(record status=DENIED)
    activate Repo
    Repo -> DB: UPDATE status=DENIED, decided_at
    DB --> Repo: ok
    Repo --> Svc: updated
    deactivate Repo
    opt notify parent contact
      Svc -> Notify: consentAutoDeclined(record)
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
  end
  Svc -> Repo: saveAll batch flush
  activate Repo
  Repo --> Svc: declinedCount
  deactivate Repo
  Svc -> Events: publish(FaceConsentAutoDeclinedEvent)
  activate Events
  Events --> Svc: published
  deactivate Events
  Svc -> Audit: writeJobResult(declinedCount)
  activate Audit
  Audit --> Svc: logged
  deactivate Audit
  Svc --> Job: declinedCount > 0
else no expired rows
  Svc --> Job: declinedCount = 0 (no-op)
end
deactivate Svc
Job --> Actor: job finished
deactivate Job
@enduml
```


### 2.32 Claim Operation Plan

#### 2.32.1 Class Diagram

```plantuml
@startuml
title Claim Operation Plan Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
interface OperationPlanService << (I,#B3E5FC) >> {
  +claim
  +assign
  +submit
  +review
  +lock
  +start
  +complete
  +readyCheck
}
class OperationPlanController << (C,#C8E6C9) controller >> {
  -operationPlanService: OperationPlanService
  -operationVehicleService: OperationVehicleService
  -guideAssignmentBoardService: GuideAssignmentBoardService
  -actorResolver: OperationPlanActorResolver
  --
  +findAll(): ResponseEntity~ApiResponse~List~OperationPlanResponse~~~
  +findById(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +claim(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +submitForReview(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +review(UUID id, ReviewDecisionRequest): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +readyCheck(UUID id): ResponseEntity~ApiResponse~ReadyCheckResponse~~
  +lock(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +start(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +complete(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +confirmRoster(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +lockRoster(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +assignStudentVehicle(...): ResponseEntity~ApiResponse~?~~
  +assignAccompanyingVehicle(...): ResponseEntity~ApiResponse~?~~
  +uploadInsurance(...): ResponseEntity~ApiResponse~?~~
  +managePrepTasks(...): ResponseEntity~ApiResponse~?~~
}
class OperationPlanServiceImpl << (C,#FFF9C4) service >> {
  +claim
  +assign
  +submit
  +review
  +lock
  +start
  +complete
  +readyCheck
}
class OperationPlanRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
  +findQueue
}
class OperationPlanRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class OperationPlanResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class OperationPlan << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
OperationPlanServiceImpl ..|> OperationPlanService
OperationPlanController --> OperationPlanService
OperationPlanServiceImpl --> OperationPlanRepository
OperationPlanServiceImpl ..> OperationPlan : persists
OperationPlanRepository ..> OperationPlan : maps
OperationPlanController ..> OperationPlanRequest : uses
OperationPlanServiceImpl ..> OperationPlanResponse : returns
@enduml
```

#### 2.32.2 Sequence Diagram

```plantuml
@startuml
title Claim Operation Plan Sequence Diagram
skinparam shadowing false
actor "Tour Operator Staff" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "OperationPlanController" as Ctrl
participant "OperationPlanService" as Svc
participant "OperationPlanStateMachine" as SM
participant "OperationPlanRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: claim operation plan
activate UI
UI -> Ctrl: POST /api/v1/operation-plans/{id}/claim
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: claim(id, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Claim Operation Plan
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> SM: check preconditions / collaborate
  activate SM
  SM --> Svc: precondition result
  deactivate SM
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ClaimOperationPlanEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: plan CLAIMED
    Ctrl --> UI: 200 ApiResponse
  else already claimed
    Svc --> Ctrl: 409 OPPLAN_ALREADY_CLAIMED
    Ctrl --> UI: error status + ProblemDetail
  else wrong status
    Svc --> Ctrl: 409 OPPLAN_INVALID_STATE
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.33 Submit Operation Plan for Review

#### 2.33.1 Class Diagram

```plantuml
@startuml
title Submit Operation Plan for Review Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
interface OperationPlanService << (I,#B3E5FC) >> {
  +submit(...)
}
class OperationPlanController << (C,#C8E6C9) controller >> {
  -operationPlanService: OperationPlanService
  --
  +findAll(): ResponseEntity~ApiResponse~List~OperationPlanResponse~~~
  +findById(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +claim(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +submitForReview(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +review(UUID id, ReviewDecisionRequest): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +readyCheck(UUID id): ResponseEntity~ApiResponse~ReadyCheckResponse~~
  +lock(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +start(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +complete(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +confirmRoster(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +lockRoster(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +assignStudentVehicle(...): ResponseEntity~ApiResponse~?~~
  +assignAccompanyingVehicle(...): ResponseEntity~ApiResponse~?~~
  +uploadInsurance(...): ResponseEntity~ApiResponse~?~~
  +managePrepTasks(...): ResponseEntity~ApiResponse~?~~
}
class OperationPlanServiceImpl << (C,#FFF9C4) service >> {
  +submit(id, actor)
}
class OperationPlanReadyValidator << (C,#F5F5F5) component >> {
  +validateForSubmit(plan)
}
class OperationPlanRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class OperationPlanRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class OperationPlanResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class OperationPlan << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
OperationPlanServiceImpl ..|> OperationPlanService
OperationPlanController --> OperationPlanService
OperationPlanServiceImpl --> OperationPlanRepository
OperationPlanServiceImpl --> OperationPlanReadyValidator
OperationPlanServiceImpl ..> OperationPlan : persists
OperationPlanRepository ..> OperationPlan : maps
OperationPlanController ..> OperationPlanRequest : uses
OperationPlanServiceImpl ..> OperationPlanResponse : returns
@enduml
```

#### 2.33.2 Sequence Diagram

```plantuml
@startuml
title Submit Operation Plan for Review Sequence Diagram
skinparam shadowing false
actor "Tour Operator Staff" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "OperationPlanController" as Ctrl
participant "OperationPlanService" as Svc
participant "OperationPlanStateMachine" as SM
participant "OperationPrepTaskService" as Prep
participant "OperationPlanRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: submit plan for review
activate UI
UI -> Ctrl: POST /api/v1/operation-plans/{id}/submit-review
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: submitForReview(id, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Submit Operation Plan for Review
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> SM: check preconditions / collaborate
  activate SM
  SM --> Svc: precondition result
  deactivate SM
  Svc -> Prep: support step
  activate Prep
  Prep --> Svc: OK / data
  deactivate Prep
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(SubmitOperationPlanforReviewEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: status IN_REVIEW
    Ctrl --> UI: 200 ApiResponse
  else incomplete prep
    Svc --> Ctrl: 409 OPPLAN_NOT_SUBMITTABLE
    Ctrl --> UI: error status + ProblemDetail
  else not lead/manager
    Svc --> Ctrl: 403 OPPLAN_FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.34 Review Operation Plan

#### 2.34.1 Class Diagram

```plantuml
@startuml
title Review Operation Plan Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
interface OperationPlanService << (I,#B3E5FC) >> {
  +review(...)
}
class OperationPlanController << (C,#C8E6C9) controller >> {
  -operationPlanService: OperationPlanService
  --
  +findAll(): ResponseEntity~ApiResponse~List~OperationPlanResponse~~~
  +findById(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +claim(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +submitForReview(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +review(UUID id, ReviewDecisionRequest): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +readyCheck(UUID id): ResponseEntity~ApiResponse~ReadyCheckResponse~~
  +lock(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +start(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +complete(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +confirmRoster(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +lockRoster(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +assignStudentVehicle(...): ResponseEntity~ApiResponse~?~~
  +assignAccompanyingVehicle(...): ResponseEntity~ApiResponse~?~~
  +uploadInsurance(...): ResponseEntity~ApiResponse~?~~
  +managePrepTasks(...): ResponseEntity~ApiResponse~?~~
}
class OperationPlanServiceImpl << (C,#FFF9C4) service >> {
  +review(id, decision, actor)
}
class OperationPlanRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class OperationPlanRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class OperationPlanResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class OperationPlan << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
OperationPlanServiceImpl ..|> OperationPlanService
OperationPlanController --> OperationPlanService
OperationPlanServiceImpl --> OperationPlanRepository
OperationPlanServiceImpl ..> OperationPlan : persists
OperationPlanRepository ..> OperationPlan : maps
OperationPlanController ..> OperationPlanRequest : uses
OperationPlanServiceImpl ..> OperationPlanResponse : returns
@enduml
```

#### 2.34.2 Sequence Diagram

```plantuml
@startuml
title Review Operation Plan Sequence Diagram
skinparam shadowing false
actor "Tour Manager" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "OperationPlanController" as Ctrl
participant "OperationPlanService" as Svc
participant "OperationPlanStateMachine" as SM
participant "OperationPlanRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: approve or request changes
activate UI
UI -> Ctrl: POST /api/v1/operation-plans/{id}/review
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: review(id, decision, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Review Operation Plan
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> SM: check preconditions / collaborate
  activate SM
  SM --> Svc: precondition result
  deactivate SM
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ReviewOperationPlanEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: APPROVED or CHANGES_REQUESTED
    Ctrl --> UI: 200 ApiResponse
  else not IN_REVIEW
    Svc --> Ctrl: 409 OPPLAN_INVALID_STATE
    Ctrl --> UI: error status + ProblemDetail
  else reviewer unauthorized
    Svc --> Ctrl: 403 OPPLAN_FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.35 Lock Operation Plan to READY

#### 2.35.1 Class Diagram

```plantuml
@startuml
title Lock Operation Plan to READY Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
interface OperationPlanService << (I,#B3E5FC) >> {
  +lock(...)
  +readyCheck(...)
}
class OperationPlanController << (C,#C8E6C9) controller >> {
  -operationPlanService: OperationPlanService
  --
  +findAll(): ResponseEntity~ApiResponse~List~OperationPlanResponse~~~
  +findById(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +claim(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +submitForReview(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +review(UUID id, ReviewDecisionRequest): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +readyCheck(UUID id): ResponseEntity~ApiResponse~ReadyCheckResponse~~
  +lock(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +start(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +complete(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +confirmRoster(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +lockRoster(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +assignStudentVehicle(...): ResponseEntity~ApiResponse~?~~
  +assignAccompanyingVehicle(...): ResponseEntity~ApiResponse~?~~
  +uploadInsurance(...): ResponseEntity~ApiResponse~?~~
  +managePrepTasks(...): ResponseEntity~ApiResponse~?~~
}
class OperationPlanServiceImpl << (C,#FFF9C4) service >> {
  +lock(id, actor)
  +readyCheck(id)
}
class OperationPlanReadyValidator << (C,#F5F5F5) component >> {
  +validateReadyGates(plan): ReadyCheckResponse
}
class OperationPlanRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class OperationPlanRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class OperationPlanResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class OperationPlan << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
OperationPlanServiceImpl ..|> OperationPlanService
OperationPlanController --> OperationPlanService
OperationPlanServiceImpl --> OperationPlanRepository
OperationPlanServiceImpl --> OperationPlanReadyValidator
OperationPlanServiceImpl ..> OperationPlan : persists
OperationPlanRepository ..> OperationPlan : maps
OperationPlanController ..> OperationPlanRequest : uses
OperationPlanServiceImpl ..> OperationPlanResponse : returns
@enduml
```

#### 2.35.2 Sequence Diagram

```plantuml
@startuml
title Lock Operation Plan to READY Sequence Diagram
skinparam shadowing false
actor "Tour Manager" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "OperationPlanController" as Ctrl
participant "OperationPlanService" as Svc
participant "OperationPlanReadyValidator" as Val
participant "ResourceAvailabilityService" as Res
participant "OperationPlanStateMachine" as SM
participant "OperationVehicleService" as Veh
participant "OperationPlanRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: lock operation plan to READY
activate UI
UI -> Ctrl: POST /api/v1/operation-plans/{id}/lock
activate Ctrl
Ctrl -> Sec: authenticate + authorize LEAD/MANAGER
activate Sec
alt authorized
  Sec --> Ctrl: principal
  deactivate Sec
  Ctrl -> Svc: lock(id, actor)
  activate Svc
  Svc -> Repo: getOrThrow(id)
  activate Repo
  Repo -> DB: SELECT operation_plan
  DB --> Repo: OperationPlan
  Repo --> Svc: OperationPlan
  deactivate Repo
  Svc -> Svc: requireLeadOrManager(actor, plan)
  Svc -> Val: check(plan)
  activate Val
  Val --> Svc: ReadyCheckResponse
  deactivate Val
  alt readyCheck.ready == true
    Svc -> Res: validatePlanResources(plan)
    activate Res
    alt resources available
      Res --> Svc: OK
      deactivate Res
      Svc -> SM: transition(LOCK)
      activate SM
      SM --> Svc: status=READY
      deactivate SM
      Svc -> Repo: save(plan)
      activate Repo
      Repo -> DB: UPDATE status=READY, locked_at
      DB --> Repo: ok
      Repo --> Svc: OperationPlan
      deactivate Repo
      opt reserved trackers exist
        Svc -> Veh: activateReservedTrackers(planId)
        activate Veh
        Veh --> Svc: activated devices
        deactivate Veh
      end
      Svc -> Events: publish(OperationPlanReadyEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: notifyOpsReady(plan)
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
      Svc --> Ctrl: OperationPlanResponse READY
      Ctrl --> UI: 200 ApiResponse
    else resource conflict
      Res --> Svc: OPPLAN_RESOURCES_UNAVAILABLE
      deactivate Res
      Svc --> Ctrl: 409 OPPLAN_RESOURCES_UNAVAILABLE
      Ctrl --> UI: 409
    end
  else hard gate failed
    Svc --> Ctrl: 409 OPPLAN_READY_PRECONDITION_FAILED
    Ctrl --> UI: 409 + gate details
  end
  deactivate Svc
else auth failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401/403
end
deactivate Ctrl
UI --> Actor: show READY or gate errors
deactivate UI
@enduml
```


### 2.36 Start Operation Plan

#### 2.36.1 Class Diagram

```plantuml
@startuml
title Start Operation Plan Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
interface OperationPlanService << (I,#B3E5FC) >> {
  +start(...)
}
class OperationPlanController << (C,#C8E6C9) controller >> {
  -operationPlanService: OperationPlanService
  --
  +findAll(): ResponseEntity~ApiResponse~List~OperationPlanResponse~~~
  +findById(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +claim(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +submitForReview(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +review(UUID id, ReviewDecisionRequest): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +readyCheck(UUID id): ResponseEntity~ApiResponse~ReadyCheckResponse~~
  +lock(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +start(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +complete(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +confirmRoster(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +lockRoster(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +assignStudentVehicle(...): ResponseEntity~ApiResponse~?~~
  +assignAccompanyingVehicle(...): ResponseEntity~ApiResponse~?~~
  +uploadInsurance(...): ResponseEntity~ApiResponse~?~~
  +managePrepTasks(...): ResponseEntity~ApiResponse~?~~
}
class OperationPlanServiceImpl << (C,#FFF9C4) service >> {
  +start(id, actor)
}
class OperationPlanRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class OperationPlanRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class OperationPlanResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class OperationPlan << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
OperationPlanServiceImpl ..|> OperationPlanService
OperationPlanController --> OperationPlanService
OperationPlanServiceImpl --> OperationPlanRepository
OperationPlanServiceImpl ..> OperationPlan : persists
OperationPlanRepository ..> OperationPlan : maps
OperationPlanController ..> OperationPlanRequest : uses
OperationPlanServiceImpl ..> OperationPlanResponse : returns
@enduml
```

#### 2.36.2 Sequence Diagram

```plantuml
@startuml
title Start Operation Plan Sequence Diagram
skinparam shadowing false
actor "Tour Operator Staff" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "OperationPlanController" as Ctrl
participant "OperationPlanService" as Svc
participant "OperationPlanStateMachine" as SM
participant "OperationPlanRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: start operation
activate UI
UI -> Ctrl: POST /api/v1/operation-plans/{id}/start
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: start(id, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Start Operation Plan
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> SM: check preconditions / collaborate
  activate SM
  SM --> Svc: precondition result
  deactivate SM
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(StartOperationPlanEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: status IN_PROGRESS
    Ctrl --> UI: 200 ApiResponse
  else plan not READY
    Svc --> Ctrl: 409 OPPLAN_INVALID_STATE
    Ctrl --> UI: error status + ProblemDetail
  else start window not open
    Svc --> Ctrl: 409 OPPLAN_START_WINDOW
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.37 Complete Operation Plan

#### 2.37.1 Class Diagram

```plantuml
@startuml
title Complete Operation Plan Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
interface OperationPlanService << (I,#B3E5FC) >> {
  +complete(...)
}
class OperationPlanController << (C,#C8E6C9) controller >> {
  -operationPlanService: OperationPlanService
  --
  +findAll(): ResponseEntity~ApiResponse~List~OperationPlanResponse~~~
  +findById(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +claim(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +submitForReview(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +review(UUID id, ReviewDecisionRequest): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +readyCheck(UUID id): ResponseEntity~ApiResponse~ReadyCheckResponse~~
  +lock(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +start(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +complete(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +confirmRoster(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +lockRoster(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +assignStudentVehicle(...): ResponseEntity~ApiResponse~?~~
  +assignAccompanyingVehicle(...): ResponseEntity~ApiResponse~?~~
  +uploadInsurance(...): ResponseEntity~ApiResponse~?~~
  +managePrepTasks(...): ResponseEntity~ApiResponse~?~~
}
class OperationPlanServiceImpl << (C,#FFF9C4) service >> {
  +complete(id, actor)
}
class OperationPlanRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class OperationPlanRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class OperationPlanResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class OperationPlan << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
OperationPlanServiceImpl ..|> OperationPlanService
OperationPlanController --> OperationPlanService
OperationPlanServiceImpl --> OperationPlanRepository
OperationPlanServiceImpl ..> OperationPlan : persists
OperationPlanRepository ..> OperationPlan : maps
OperationPlanController ..> OperationPlanRequest : uses
OperationPlanServiceImpl ..> OperationPlanResponse : returns
@enduml
```

#### 2.37.2 Sequence Diagram

```plantuml
@startuml
title Complete Operation Plan Sequence Diagram
skinparam shadowing false
actor "Tour Operator Staff" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "OperationPlanController" as Ctrl
participant "OperationPlanService" as Svc
participant "OperationPlanStateMachine" as SM
participant "IncidentService" as Inc
participant "OperationPlanRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: complete operation
activate UI
UI -> Ctrl: POST /api/v1/operation-plans/{id}/complete
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: complete(id, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Complete Operation Plan
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> SM: check preconditions / collaborate
  activate SM
  SM --> Svc: precondition result
  deactivate SM
  Svc -> Inc: support step
  activate Inc
  Inc --> Svc: OK / data
  deactivate Inc
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(CompleteOperationPlanEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: status COMPLETED
    Ctrl --> UI: 200 ApiResponse
  else open incidents
    Svc --> Ctrl: 409 OPPLAN_COMPLETE_BLOCKED
    Ctrl --> UI: error status + ProblemDetail
  else attendance incomplete
    Svc --> Ctrl: 409 OPPLAN_ATTENDANCE_OPEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.38 Assign Student to Vehicle

#### 2.38.1 Class Diagram

```plantuml
@startuml
title Assign Student to Vehicle Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class OperationPlanController << (C,#C8E6C9) controller >> {
  -operationVehicleService: OperationVehicleService
  --
  +findAll(): ResponseEntity~ApiResponse~List~OperationPlanResponse~~~
  +findById(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +claim(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +submitForReview(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +review(UUID id, ReviewDecisionRequest): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +readyCheck(UUID id): ResponseEntity~ApiResponse~ReadyCheckResponse~~
  +lock(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +start(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +complete(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +confirmRoster(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +lockRoster(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +assignStudentVehicle(...): ResponseEntity~ApiResponse~?~~
  +assignAccompanyingVehicle(...): ResponseEntity~ApiResponse~?~~
  +uploadInsurance(...): ResponseEntity~ApiResponse~?~~
  +managePrepTasks(...): ResponseEntity~ApiResponse~?~~
}
class OperationVehicleController << (C,#C8E6C9) controller >> {
  -vehicleService: OperationVehicleService
  --
  +findAll
  +create
  +update
  +delete
  +link
  +assignGuide
  +placeGuide
  +clearGuidePlacement
  +assignTracker
}
interface OperationVehicleService << (I,#B3E5FC) >> {
  +assignStudentVehicle
  +assignAccompanyingVehicle
  +assignGuide
  +assignTracker
}
class OperationVehicleRosterRepository << (C,#FFE0B2) repository >> {
  +save
  +findByPlanId
}
class OperationVehicleServiceImpl << (C,#FFF9C4) service >> {
  -repository: OperationVehicleRosterRepository
  --
  +assignStudentVehicle
  +assignAccompanyingVehicle
  +assignGuide
  +assignTracker
}
class OperationVehicleRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class OperationVehicleResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class OperationVehicleRoster << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
OperationVehicleServiceImpl ..|> OperationVehicleService
OperationPlanController --> OperationVehicleService
OperationVehicleServiceImpl --> OperationVehicleRosterRepository
OperationVehicleServiceImpl ..> OperationVehicleRoster : persists
OperationVehicleRosterRepository ..> OperationVehicleRoster : maps
OperationPlanController ..> OperationVehicleRequest : uses
OperationVehicleServiceImpl ..> OperationVehicleResponse : returns
@enduml
```

#### 2.38.2 Sequence Diagram

```plantuml
@startuml
title Assign Student to Vehicle Sequence Diagram
skinparam shadowing false
actor "Tour Operator Staff" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "OperationPlanController" as Ctrl
participant "OperationVehicleService" as Svc
participant "VehicleCapacityService" as Cap
participant "OperationVehicleService" as Veh
participant "OperationVehicleRosterRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: assign student to vehicle
activate UI
UI -> Ctrl: POST /api/v1/operation-plans/{id}/assign-student-vehicle
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: assignStudentVehicle(...)
  activate Svc
  Svc -> Repo: find / load aggregate for Assign Student to Vehicle
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Cap: check preconditions / collaborate
  activate Cap
  Cap --> Svc: precondition result
  deactivate Cap
  Svc -> Veh: support step
  activate Veh
  Veh --> Svc: OK / data
  deactivate Veh
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(AssignStudenttoVehicleEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: roster vehicle assignment saved
    Ctrl --> UI: 200 ApiResponse
  else capacity exceeded
    Svc --> Ctrl: 409 VEHICLE_CAPACITY_EXCEEDED
    Ctrl --> UI: error status + ProblemDetail
  else plan locked READY+
    Svc --> Ctrl: 409 VEHICLE_ASSIGN_FAILED
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.39 Assign Tour Guide to Vehicle

#### 2.39.1 Class Diagram

```plantuml
@startuml
title Assign Tour Guide to Vehicle Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class OperationVehicleController << (C,#C8E6C9) controller >> {
  -vehicleService: OperationVehicleService
  --
  +assignGuide
  +placeGuide
  +clearGuidePlacement
}
interface OperationVehicleService << (I,#B3E5FC) >> {
  +assignGuide
  +placeGuide
  +clearGuidePlacement
}
class GuideAssignmentBoardService << (C,#FFF9C4) service >> {
  +board(planId)
}
class OperationVehicleRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class OperationVehicleServiceImpl << (C,#FFF9C4) service >> {
  -repository: OperationVehicleRepository
  --
  +assignGuide
  +placeGuide
  +clearGuidePlacement
}
class OperationVehicleRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class OperationVehicleResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class OperationVehicle << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
OperationVehicleServiceImpl ..|> OperationVehicleService
OperationVehicleController --> OperationVehicleService
OperationVehicleServiceImpl --> OperationVehicleRepository
OperationVehicleServiceImpl ..> OperationVehicle : persists
OperationVehicleRepository ..> OperationVehicle : maps
OperationVehicleController ..> OperationVehicleRequest : uses
OperationVehicleServiceImpl ..> OperationVehicleResponse : returns
@enduml
```

#### 2.39.2 Sequence Diagram

```plantuml
@startuml
title Assign Tour Guide to Vehicle Sequence Diagram
skinparam shadowing false
actor "Tour Operator Staff" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "OperationVehicleController" as Ctrl
participant "OperationVehicleService" as Svc
participant "GuideAssignmentBoardService" as Board
participant "OperationVehicleRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: assign guide to vehicle
activate UI
UI -> Ctrl: POST /api/v1/operation-vehicles/{id}/assign-guide
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: assignGuide(vehicleId, guideId)
  activate Svc
  Svc -> Repo: find / load aggregate for Assign Tour Guide to Vehicle
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Board: check preconditions / collaborate
  activate Board
  Board --> Svc: precondition result
  deactivate Board
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(AssignTourGuidetoVehicleEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: guide placed on vehicle
    Ctrl --> UI: 200 ApiResponse
  else guide already assigned elsewhere
    Svc --> Ctrl: 409 GUIDE_CONFLICT
    Ctrl --> UI: error status + ProblemDetail
  else vehicle not on plan
    Svc --> Ctrl: 404 VEHICLE_NOT_FOUND
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.40 Upload Operation Plan Insurance

#### 2.40.1 Class Diagram

```plantuml
@startuml
title Upload Operation Plan Insurance Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class OperationPlanInsuranceController << (C,#C8E6C9) controller >> {
  -insuranceService: OperationPlanInsuranceService
  -actorResolver: OperationPlanActorResolver
  --
  +findAll
  +upload
  +verify
  +delete
}
interface OperationPlanInsuranceService << (I,#B3E5FC) >> {
  +findAll
  +upload
  +verify
  +delete
}
class DocumentMetadataRepository << (C,#FFE0B2) repository >> {
  +save
  +findByPlanId
  +delete
}
class OperationPlanInsuranceServiceImpl << (C,#FFF9C4) service >> {
  -repository: DocumentMetadataRepository
  --
  +findAll
  +upload
  +verify
  +delete
}
class OperationPlanInsuranceRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class OperationPlanInsuranceResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class DocumentMetadata << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
OperationPlanInsuranceServiceImpl ..|> OperationPlanInsuranceService
OperationPlanInsuranceController --> OperationPlanInsuranceService
OperationPlanInsuranceServiceImpl --> DocumentMetadataRepository
OperationPlanInsuranceServiceImpl ..> DocumentMetadata : persists
DocumentMetadataRepository ..> DocumentMetadata : maps
OperationPlanInsuranceController ..> OperationPlanInsuranceRequest : uses
OperationPlanInsuranceServiceImpl ..> OperationPlanInsuranceResponse : returns
@enduml
```

#### 2.40.2 Sequence Diagram

```plantuml
@startuml
title Upload Operation Plan Insurance Sequence Diagram
skinparam shadowing false
actor "Tour Operator Staff" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "OperationPlanInsuranceController" as Ctrl
participant "OperationPlanInsuranceService" as Svc
participant "OperationPlanDocumentStorageService" as S3
participant "DocumentMetadataRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: upload insurance document
activate UI
UI -> Ctrl: POST /api/v1/operation-plans/{id}/insurance
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: uploadInsurance(id, file, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Upload Operation Plan Insurance
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> S3: check preconditions / collaborate
  activate S3
  S3 --> Svc: precondition result
  deactivate S3
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(UploadOperationPlanInsuranceEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: insurance document linked
    Ctrl --> UI: 200 ApiResponse
  else invalid file
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  else plan not editable
    Svc --> Ctrl: 409 OPPLAN_INVALID_STATE
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.41 Manage Operation Prep Tasks

#### 2.41.1 Class Diagram

```plantuml
@startuml
title Manage Operation Prep Tasks Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class OperationPrepTaskController << (C,#C8E6C9) controller >> {
  -prepTaskService: OperationPrepTaskService
  --
  +findAll
  +create
  +updateStatus
}
interface OperationPrepTaskService << (I,#B3E5FC) >> {
  +findAll
  +create
  +updateStatus
}
class OperationPlanItemRepository << (C,#FFE0B2) repository >> {
  +save
  +findByPlanId
}
class OperationPrepTaskServiceImpl << (C,#FFF9C4) service >> {
  -repository: OperationPlanItemRepository
  --
  +findAll
  +create
  +updateStatus
}
class OperationPrepTaskRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class OperationPrepTaskResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class OperationPlanItem << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
OperationPrepTaskServiceImpl ..|> OperationPrepTaskService
OperationPrepTaskController --> OperationPrepTaskService
OperationPrepTaskServiceImpl --> OperationPlanItemRepository
OperationPrepTaskServiceImpl ..> OperationPlanItem : persists
OperationPlanItemRepository ..> OperationPlanItem : maps
OperationPrepTaskController ..> OperationPrepTaskRequest : uses
OperationPrepTaskServiceImpl ..> OperationPrepTaskResponse : returns
@enduml
```

#### 2.41.2 Sequence Diagram

```plantuml
@startuml
title Manage Operation Prep Tasks Sequence Diagram
skinparam shadowing false
actor "Tour Operator Staff" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "OperationPrepTaskController" as Ctrl
participant "OperationPrepTaskService" as Svc
participant "OperationPrepTaskService" as Prep
participant "OperationPlanItemRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: create/update prep task
activate UI
UI -> Ctrl: PUT /api/v1/operation-plans/{id}/prep-tasks
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: updatePrepTasks(id, tasks, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Manage Operation Prep Tasks
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Prep: check preconditions / collaborate
  activate Prep
  Prep --> Svc: precondition result
  deactivate Prep
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ManageOperationPrepTasksEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: prep checklist updated
    Ctrl --> UI: 200 ApiResponse
  else unknown task code
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  else plan not editable
    Svc --> Ctrl: 409 OPPLAN_INVALID_STATE
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.42 Dispatch Parent Invitations

#### 2.42.1 Class Diagram

```plantuml
@startuml
title Dispatch Parent Invitations Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class ParentInvitationController << (C,#C8E6C9) controller >> {
  -parentInvitationService: ParentInvitationService
  --
  +invite
  +resend
  +list
}
class ParentInvitationService << (C,#FFF9C4) service >> {
  +invite(batch)
  +resend
  +list
}
class ParentInvitationRepository << (C,#FFE0B2) repository >> {
  +saveAll
  +findByBookingId
}
class NotificationService << (C,#FFF9C4) service >> {
  +sendInvitationSmsEmail
}
class ParentInvitationRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class ParentInvitationResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class ParentInvitation << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
ParentInvitationController --> ParentInvitationService
ParentInvitationService --> ParentInvitationRepository
ParentInvitationService ..> ParentInvitation : persists
ParentInvitationRepository ..> ParentInvitation : maps
ParentInvitationController ..> ParentInvitationRequest : uses
ParentInvitationService ..> ParentInvitationResponse : returns
@enduml
```

#### 2.42.2 Sequence Diagram

```plantuml
@startuml
title Dispatch Parent Invitations Sequence Diagram
skinparam shadowing false
actor "School Representative" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "ParentInvitationController" as Ctrl
participant "ParentInvitationService" as Svc
participant "InvitationTokenService" as Tok
participant "SmsSender" as SMS
participant "EmailSender" as Mail
participant "ParentInvitationRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: dispatch parent invitations
activate UI
UI -> Ctrl: POST /api/v1/parent-invitations/dispatch
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: dispatch(planId, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Dispatch Parent Invitations
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Tok: check preconditions / collaborate
  activate Tok
  Tok --> Svc: precondition result
  deactivate Tok
  Svc -> SMS: support step
  activate SMS
  SMS --> Svc: OK / data
  deactivate SMS
  Svc -> Mail: support step
  activate Mail
  Mail --> Svc: OK / data
  deactivate Mail
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(DispatchParentInvitationsEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: invitations sent
    Ctrl --> UI: 200 ApiResponse
  else missing parent contacts
    Svc --> Ctrl: 409 INVITE_PRECONDITION_FAILED
    Ctrl --> UI: error status + ProblemDetail
  else roster not confirmed
    Svc --> Ctrl: 409 INVITE_ROSTER_NOT_CONFIRMED
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.43 Accept Parent Invitation

#### 2.43.1 Class Diagram

```plantuml
@startuml
title Accept Parent Invitation Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class InvitationActivationController << (C,#C8E6C9) controller >> {
  -activationService: InvitationActivationService
  --
  +accept
  +setPassword
}
class InvitationActivationService << (C,#FFF9C4) service >> {
  +accept(token)
  +setPassword(token, password)
}
class ParentInvitationRepository << (C,#FFE0B2) repository >> {
  +findByToken
  +save
}
class AccountRepository << (C,#FFE0B2) repository >> {
  +save
}
class InvitationActivationRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class InvitationActivationResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class ParentInvitation << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
InvitationActivationController --> InvitationActivationService
InvitationActivationService --> ParentInvitationRepository
InvitationActivationService --> AccountRepository
InvitationActivationService ..> ParentInvitation : persists
ParentInvitationRepository ..> ParentInvitation : maps
InvitationActivationController ..> InvitationActivationRequest : uses
InvitationActivationService ..> InvitationActivationResponse : returns
@enduml
```

#### 2.43.2 Sequence Diagram

```plantuml
@startuml
title Accept Parent Invitation Sequence Diagram
skinparam shadowing false
actor "Parent" as Actor
participant "MobileApp" as UI
participant "InvitationActivationController" as Ctrl
participant "InvitationActivationService" as Svc
participant "InvitationTokenService" as Tok
participant "AuthService" as Auth
participant "ParentInvitationRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: accept invitation token
activate UI
UI -> Ctrl: POST /api/v1/public/parent-invitations/{token}/accept
activate Ctrl
note right of Ctrl: public endpoint — skip bearer auth
Ctrl -> Ctrl: validate request DTO (@Valid)
Ctrl -> Svc: accept(token, request)
activate Svc
Svc -> Repo: find / load aggregate for Accept Parent Invitation
activate Repo
Repo -> DB: SELECT ...
DB --> Repo: rowset
Repo --> Svc: entity / Optional
deactivate Repo
Svc -> Tok: check preconditions / collaborate
activate Tok
Tok --> Svc: precondition result
deactivate Tok
Svc -> Auth: support step
activate Auth
Auth --> Svc: OK / data
deactivate Auth
alt preconditions satisfied
  Svc -> Svc: apply domain rules
  Svc -> Repo: save(entity)
  activate Repo
  Repo -> DB: INSERT/UPDATE ...
  DB --> Repo: ok
  Repo --> Svc: persisted entity
  deactivate Repo
  opt side effects
    Svc -> Events: publish(AcceptParentInvitationEvent)
    activate Events
    Events --> Svc: published
    deactivate Events
  end
  Svc -> Svc: map entity -> response DTO
  Svc --> Ctrl: parent account linked
  Ctrl --> UI: 200 ApiResponse
else token expired
  Svc --> Ctrl: 401 INVITE_TOKEN_INVALID
  Ctrl --> UI: error status + ProblemDetail
else account create conflict
  Svc --> Ctrl: 409 ACCOUNT_EXISTS
  Ctrl --> UI: error status + ProblemDetail
end
deactivate Svc
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.44 Link Parent to Child

#### 2.44.1 Class Diagram

```plantuml
@startuml
title Link Parent to Child Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class ParentChildController << (C,#C8E6C9) controller >> {
  -parentChildService: ParentChildService
  -parentTripLinkService: ParentTripLinkService
  --
  +linkChild
  +searchChildren
  +getLinkPrerequisites
  +linkChildByStudentId
  +createParentTripLink
  +verifyTripLinkOtp
  +getLinkedChildren
}
class ParentChildService << (C,#FFF9C4) service >> {
  +linkChild
  +linkChildByStudentId
  +getLinkedChildren
}
class ParentLinkRepository << (C,#FFE0B2) repository >> {
  +save
  +findByParentId
}
class ParentChildRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class ParentChildResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class ParentLink << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
ParentChildController --> ParentChildService
ParentChildService --> ParentLinkRepository
ParentChildService ..> ParentLink : persists
ParentLinkRepository ..> ParentLink : maps
ParentChildController ..> ParentChildRequest : uses
ParentChildService ..> ParentChildResponse : returns
@enduml
```

#### 2.44.2 Sequence Diagram

```plantuml
@startuml
title Link Parent to Child Sequence Diagram
skinparam shadowing false
actor "Parent" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "ParentChildController" as Ctrl
participant "ParentChildService" as Svc
participant "ParentChildVerificationService" as Ver
participant "ParentLinkRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: link parent to child
activate UI
UI -> Ctrl: POST /api/v1/parent-child-links
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: link(request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Link Parent to Child
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Ver: check preconditions / collaborate
  activate Ver
  Ver --> Svc: precondition result
  deactivate Ver
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(LinkParenttoChildEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: ParentChildLink created
    Ctrl --> UI: 200 ApiResponse
  else duplicate link
    Svc --> Ctrl: 409 LINK_EXISTS
    Ctrl --> UI: error status + ProblemDetail
  else verification required
    Svc --> Ctrl: 422 LINK_VERIFY_REQUIRED
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.45 Verify Parent Trip Link

#### 2.45.1 Class Diagram

```plantuml
@startuml
title Verify Parent Trip Link Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class ParentChildController << (C,#C8E6C9) controller >> {
  -parentTripLinkService: ParentTripLinkService
  --
  +createParentTripLink
  +sendTripLinkOtp
  +verifyTripLinkOtp
  +listTripLinkCandidates
}
class ParentTripLinkService << (C,#FFF9C4) service >> {
  +createParentTripLink
  +sendTripLinkOtp
  +verifyTripLinkOtp
}
class ParentLinkRepository << (C,#FFE0B2) repository >> {
  +save
  +findPending
}
class ParentTripLinkRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class ParentTripLinkResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class ParentLink << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
ParentChildController --> ParentTripLinkService
ParentTripLinkService --> ParentLinkRepository
ParentTripLinkService ..> ParentLink : persists
ParentLinkRepository ..> ParentLink : maps
ParentChildController ..> ParentTripLinkRequest : uses
ParentTripLinkService ..> ParentTripLinkResponse : returns
@enduml
```

#### 2.45.2 Sequence Diagram

```plantuml
@startuml
title Verify Parent Trip Link Sequence Diagram
skinparam shadowing false
actor "Parent" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "ParentChildController" as Ctrl
participant "ParentTripLinkService" as Svc
participant "TripLinkTokenService" as Tok
participant "ParentLinkRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: verify trip link OTP
activate UI
UI -> Ctrl: POST /api/v1/parent-trip-links/verify
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: verify(request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Verify Parent Trip Link
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Tok: check preconditions / collaborate
  activate Tok
  Tok --> Svc: precondition result
  deactivate Tok
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(VerifyParentTripLinkEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: trip link VERIFIED
    Ctrl --> UI: 200 ApiResponse
  else code mismatch
    Svc --> Ctrl: 400 VERIFY_FAILED
    Ctrl --> UI: error status + ProblemDetail
  else link expired
    Svc --> Ctrl: 401 TRIP_LINK_EXPIRED
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.46 Dispatch Accompanying Field Invitations

#### 2.46.1 Class Diagram

```plantuml
@startuml
title Dispatch Accompanying Field Invitations Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AccompanyingFieldInvitationController << (C,#C8E6C9) controller >> {
  -fieldInvitationService: AccompanyingFieldInvitationService
  --
  +invite
  +resend
  +list
}
class AccompanyingFieldInvitationService << (C,#FFF9C4) service >> {
  +invite
  +resend
  +list
}
class TripFieldGrantRepository << (C,#FFE0B2) repository >> {
  +saveAll
  +findByPlanId
}
class AccompanyingFieldInvitationRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AccompanyingFieldInvitationResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class TripFieldGrant << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AccompanyingFieldInvitationController --> AccompanyingFieldInvitationService
AccompanyingFieldInvitationService --> TripFieldGrantRepository
AccompanyingFieldInvitationService ..> TripFieldGrant : persists
TripFieldGrantRepository ..> TripFieldGrant : maps
AccompanyingFieldInvitationController ..> AccompanyingFieldInvitationRequest : uses
AccompanyingFieldInvitationService ..> AccompanyingFieldInvitationResponse : returns
@enduml
```

#### 2.46.2 Sequence Diagram

```plantuml
@startuml
title Dispatch Accompanying Field Invitations Sequence Diagram
skinparam shadowing false
actor "School Representative" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "AccompanyingFieldInvitationController" as Ctrl
participant "AccompanyingFieldInvitationService" as Svc
participant "InvitationTokenService" as Tok
participant "SmsSender" as SMS
participant "TripFieldGrantRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: invite accompanying field staff
activate UI
UI -> Ctrl: POST /api/v1/field-invitations/accompanying/dispatch
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: dispatchAccompanying(planId, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Dispatch Accompanying Field Invitations
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Tok: check preconditions / collaborate
  activate Tok
  Tok --> Svc: precondition result
  deactivate Tok
  Svc -> SMS: support step
  activate SMS
  SMS --> Svc: OK / data
  deactivate SMS
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(DispatchAccompanyingFieldInvitationsEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: field invites sent
    Ctrl --> UI: 200 ApiResponse
  else staff list empty
    Svc --> Ctrl: 409 INVITE_PRECONDITION_FAILED
    Ctrl --> UI: error status + ProblemDetail
  else plan not claimable stage
    Svc --> Ctrl: 409 OPPLAN_INVALID_STATE
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.47 Start Attendance Session

#### 2.47.1 Class Diagram

```plantuml
@startuml
title Start Attendance Session Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AttendanceSessionController << (C,#C8E6C9) controller >> {
  -attendanceSessionService: AttendanceSessionService
  -vehicleInspectionService: VehicleInspectionService
  --
  +start(StartAttendanceSessionRequest): ResponseEntity~ApiResponse~AttendanceSessionResponse~~
  +findById(UUID id): ResponseEntity~ApiResponse~AttendanceSessionResponse~~
  +captureFace(UUID id, CaptureFaceRequest): ResponseEntity~ApiResponse~?~~
  +overrideRecord(UUID id, OverrideAttendanceRequest): ResponseEntity~ApiResponse~?~~
  +close(UUID id): ResponseEntity~ApiResponse~AttendanceSessionResponse~~
  +checklist(UUID id): ResponseEntity~ApiResponse~?~~
}
class AttendanceSessionService << (C,#FFF9C4) service >> {
  +startSession
  +getResults
  +overrideRecord
  +closeSession
  +listActiveTours
}
class AttendanceSessionRepository << (C,#FFE0B2) repository >> {
  +save
  +findById
  +findActiveByTour
}
class AttendanceSessionRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AttendanceSessionResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class AttendanceSession << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AttendanceSessionController --> AttendanceSessionService
AttendanceSessionService --> AttendanceSessionRepository
AttendanceSessionService ..> AttendanceSession : persists
AttendanceSessionRepository ..> AttendanceSession : maps
AttendanceSessionController ..> AttendanceSessionRequest : uses
AttendanceSessionService ..> AttendanceSessionResponse : returns
@enduml
```

#### 2.47.2 Sequence Diagram

```plantuml
@startuml
title Start Attendance Session Sequence Diagram
skinparam shadowing false
actor "Tour Guide" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "AttendanceSessionController" as Ctrl
participant "AttendanceSessionService" as Svc
participant "OperationPlanService" as Op
participant "AttendanceSessionRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: start attendance session
activate UI
UI -> Ctrl: POST /api/v1/attendance-sessions
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: start(request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Start Attendance Session
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Op: check preconditions / collaborate
  activate Op
  Op --> Svc: precondition result
  deactivate Op
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(StartAttendanceSessionEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: AttendanceSession OPEN
    Ctrl --> UI: 200 ApiResponse
  else plan not IN_PROGRESS
    Svc --> Ctrl: 409 ATTENDANCE_SESSION_INVALID
    Ctrl --> UI: error status + ProblemDetail
  else duplicate open session
    Svc --> Ctrl: 409 ATTENDANCE_SESSION_OPEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.48 Capture Face Attendance

#### 2.48.1 Class Diagram

```plantuml
@startuml
title Capture Face Attendance Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class FaceVectorController << (C,#C8E6C9) controller >> {
  -faceVectorService: FaceVectorService
  --
  +getStatus
  +enroll
  +enrollImage
  +enrollMultiAngle
  +updateMultiAngle
  +search
  +listStudentsNeedingFaceEnroll
  +listOfflineTemplates
  +captureAttendance
  +captureAttendanceImage
}
class FaceVectorService << (C,#FFF9C4) service >> {
  +captureAttendance
  +captureAttendanceImage
  +enroll
  +search
  +enrollMultiAngle
}
class ConsentGateService << (C,#FFF9C4) service >> {
  +assertFaceGranted(studentId, planId)
}
class InsightFaceClient << (C,#B2EBF2) integration >> {
  +match(embedding)
}
class AttendanceRecordRepository << (C,#FFE0B2) repository >> {
  +save
}
class FaceVectorRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class FaceVectorResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class AttendanceRecord << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
FaceVectorController --> FaceVectorService
FaceVectorService --> AttendanceRecordRepository
FaceVectorService --> ConsentGateService
FaceVectorService ..> AttendanceRecord : persists
AttendanceRecordRepository ..> AttendanceRecord : maps
FaceVectorController ..> FaceVectorRequest : uses
FaceVectorService ..> FaceVectorResponse : returns
@enduml
```

#### 2.48.2 Sequence Diagram

```plantuml
@startuml
title Capture Face Attendance Sequence Diagram
skinparam shadowing false
actor "Tour Guide" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "FaceVectorController" as Ctrl
participant "FaceVectorService" as Svc
participant "ConsentGateService" as Gate
participant "InsightFaceClient" as Face
participant "AttendanceSessionGuard" as Sess
participant "AttendanceRecordRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: capture attendance face frame
activate UI
UI -> Ctrl: POST /api/v1/attendance-sessions/{id}/capture-face
activate Ctrl
Ctrl -> Sec: authenticate field staff
activate Sec
alt authorized
  Sec --> Ctrl: principal
  deactivate Sec
  Ctrl -> Svc: captureFace(sessionId, request, actor)
  activate Svc
  Svc -> Sess: assertSessionOpen(sessionId)
  activate Sess
  Sess --> Svc: AttendanceSession OPEN
  deactivate Sess
  Svc -> Gate: assertFaceGranted(studentId)
  activate Gate
  alt FACE consent GRANTED
    Gate --> Svc: OK
    deactivate Gate
    Svc -> Face: match(embedding, rosterGallery)
    activate Face
    Face --> Svc: matchScore + studentCandidate
    deactivate Face
    alt matchScore >= threshold
      Svc -> Repo: mark PRESENT (AttendanceRecord)
      activate Repo
      Repo -> DB: UPSERT attendance_record
      DB --> Repo: ok
      Repo --> Svc: AttendanceRecord
      deactivate Repo
      Svc -> Events: publish(AttendanceMarkedEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc --> Ctrl: capture success DTO
      Ctrl --> UI: 200
    else low score / no match
      Svc --> Ctrl: 422 FACE_NO_MATCH
      Ctrl --> UI: 422
    end
  else consent missing or DENIED
    Gate --> Svc: CONSENT_DENIED
    deactivate Gate
    Svc --> Ctrl: 403 CONSENT_DENIED
    Ctrl --> UI: 403
  end
  deactivate Svc
else auth failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401/403
end
deactivate Ctrl
UI --> Actor: show mark / error
deactivate UI
@enduml
```


### 2.49 Override Attendance Record

#### 2.49.1 Class Diagram

```plantuml
@startuml
title Override Attendance Record Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AttendanceSessionController << (C,#C8E6C9) controller >> {
  -attendanceSessionService: AttendanceSessionService
  --
  +start(StartAttendanceSessionRequest): ResponseEntity~ApiResponse~AttendanceSessionResponse~~
  +findById(UUID id): ResponseEntity~ApiResponse~AttendanceSessionResponse~~
  +captureFace(UUID id, CaptureFaceRequest): ResponseEntity~ApiResponse~?~~
  +overrideRecord(UUID id, OverrideAttendanceRequest): ResponseEntity~ApiResponse~?~~
  +close(UUID id): ResponseEntity~ApiResponse~AttendanceSessionResponse~~
  +checklist(UUID id): ResponseEntity~ApiResponse~?~~
}
class AttendanceSessionService << (C,#FFF9C4) service >> {
  +overrideRecord(sessionId, studentId, status, reason)
}
class AttendanceRecordRepository << (C,#FFE0B2) repository >> {
  +findBySessionAndStudent
  +save
}
class AttendanceSessionRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AttendanceSessionResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class AttendanceRecord << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AttendanceSessionController --> AttendanceSessionService
AttendanceSessionService --> AttendanceRecordRepository
AttendanceSessionService ..> AttendanceRecord : persists
AttendanceRecordRepository ..> AttendanceRecord : maps
AttendanceSessionController ..> AttendanceSessionRequest : uses
AttendanceSessionService ..> AttendanceSessionResponse : returns
@enduml
```

#### 2.49.2 Sequence Diagram

```plantuml
@startuml
title Override Attendance Record Sequence Diagram
skinparam shadowing false
actor "Tour Guide" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "AttendanceSessionController" as Ctrl
participant "AttendanceSessionService" as Svc
participant "AuditLogService" as Audit
participant "AttendanceRecordRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: manual override attendance
activate UI
UI -> Ctrl: POST /api/v1/attendance-sessions/{id}/override
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: override(sessionId, request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Override Attendance Record
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Audit: check preconditions / collaborate
  activate Audit
  Audit --> Svc: precondition result
  deactivate Audit
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(OverrideAttendanceRecordEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: manual status + audit
    Ctrl --> UI: 200 ApiResponse
  else session closed
    Svc --> Ctrl: 409 ATTENDANCE_SESSION_CLOSED
    Ctrl --> UI: error status + ProblemDetail
  else unauthorized role
    Svc --> Ctrl: 403 ATTENDANCE_OVERRIDE_FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.50 Close Attendance Session

#### 2.50.1 Class Diagram

```plantuml
@startuml
title Close Attendance Session Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AttendanceSessionController << (C,#C8E6C9) controller >> {
  -attendanceSessionService: AttendanceSessionService
  --
  +start(StartAttendanceSessionRequest): ResponseEntity~ApiResponse~AttendanceSessionResponse~~
  +findById(UUID id): ResponseEntity~ApiResponse~AttendanceSessionResponse~~
  +captureFace(UUID id, CaptureFaceRequest): ResponseEntity~ApiResponse~?~~
  +overrideRecord(UUID id, OverrideAttendanceRequest): ResponseEntity~ApiResponse~?~~
  +close(UUID id): ResponseEntity~ApiResponse~AttendanceSessionResponse~~
  +checklist(UUID id): ResponseEntity~ApiResponse~?~~
}
class AttendanceSessionService << (C,#FFF9C4) service >> {
  +closeSession(sessionId)
}
class AttendanceSessionRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class AttendanceSessionRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AttendanceSessionResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class AttendanceSession << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AttendanceSessionController --> AttendanceSessionService
AttendanceSessionService --> AttendanceSessionRepository
AttendanceSessionService ..> AttendanceSession : persists
AttendanceSessionRepository ..> AttendanceSession : maps
AttendanceSessionController ..> AttendanceSessionRequest : uses
AttendanceSessionService ..> AttendanceSessionResponse : returns
@enduml
```

#### 2.50.2 Sequence Diagram

```plantuml
@startuml
title Close Attendance Session Sequence Diagram
skinparam shadowing false
actor "Tour Guide" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "AttendanceSessionController" as Ctrl
participant "AttendanceSessionService" as Svc
participant "AttendanceSummaryService" as Sum
participant "AttendanceSessionRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: close attendance session
activate UI
UI -> Ctrl: POST /api/v1/attendance-sessions/{id}/close
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: close(sessionId, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Close Attendance Session
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Sum: check preconditions / collaborate
  activate Sum
  Sum --> Svc: precondition result
  deactivate Sum
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(CloseAttendanceSessionEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: session CLOSED
    Ctrl --> UI: 200 ApiResponse
  else already closed
    Svc --> Ctrl: 409 ATTENDANCE_SESSION_CLOSED
    Ctrl --> UI: error status + ProblemDetail
  else unmarked critical students
    Svc --> Ctrl: 409 ATTENDANCE_INCOMPLETE
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.51 Confirm Vehicle Inspection

#### 2.51.1 Class Diagram

```plantuml
@startuml
title Confirm Vehicle Inspection Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AttendanceSessionController << (C,#C8E6C9) controller >> {
  -vehicleInspectionService: VehicleInspectionService
  --
  +start(StartAttendanceSessionRequest): ResponseEntity~ApiResponse~AttendanceSessionResponse~~
  +findById(UUID id): ResponseEntity~ApiResponse~AttendanceSessionResponse~~
  +captureFace(UUID id, CaptureFaceRequest): ResponseEntity~ApiResponse~?~~
  +overrideRecord(UUID id, OverrideAttendanceRequest): ResponseEntity~ApiResponse~?~~
  +close(UUID id): ResponseEntity~ApiResponse~AttendanceSessionResponse~~
  +checklist(UUID id): ResponseEntity~ApiResponse~?~~
}
class VehicleInspectionService << (C,#FFF9C4) service >> {
  +sendOtp
  +confirm(planId, vehicleId, otp, checklist)
}
class OperationPlanRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class VehicleInspectionRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class VehicleInspectionResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class OperationPlan << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AttendanceSessionController --> VehicleInspectionService
VehicleInspectionService --> OperationPlanRepository
VehicleInspectionService ..> OperationPlan : persists
OperationPlanRepository ..> OperationPlan : maps
AttendanceSessionController ..> VehicleInspectionRequest : uses
VehicleInspectionService ..> VehicleInspectionResponse : returns
@enduml
```

#### 2.51.2 Sequence Diagram

```plantuml
@startuml
title Confirm Vehicle Inspection Sequence Diagram
skinparam shadowing false
actor "Tour Guide" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "AttendanceSessionController" as Ctrl
participant "VehicleInspectionService" as Svc
participant "InspectionChecklistService" as Chk
participant "OperationPlanRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: confirm vehicle inspection with OTP
activate UI
UI -> Ctrl: POST /api/v1/vehicle-inspections/{id}/confirm
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: confirm(inspectionId, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Confirm Vehicle Inspection
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Chk: check preconditions / collaborate
  activate Chk
  Chk --> Svc: precondition result
  deactivate Chk
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ConfirmVehicleInspectionEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: inspection CONFIRMED
    Ctrl --> UI: 200 ApiResponse
  else checklist incomplete
    Svc --> Ctrl: 409 INSPECTION_INCOMPLETE
    Ctrl --> UI: error status + ProblemDetail
  else not assigned driver/guide
    Svc --> Ctrl: 403 INSPECTION_FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.52 Enroll Student Face Vectors

#### 2.52.1 Class Diagram

```plantuml
@startuml
title Enroll Student Face Vectors Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class FaceVectorController << (C,#C8E6C9) controller >> {
  -faceVectorService: FaceVectorService
  --
  +enroll
  +enrollImage
  +enrollMultiAngle
  +updateMultiAngle
  +getStatus
  +listStudentsNeedingFaceEnroll
}
class FaceVectorService << (C,#FFF9C4) service >> {
  +enroll
  +enrollMultiAngle
  +getStatus
}
class ConsentGateService << (C,#FFF9C4) service >> {
  +assertFaceGranted
}
class InsightFaceClient << (C,#B2EBF2) integration >> {
  +embed(image)
}
class FaceEmbeddingRepository << (C,#FFE0B2) repository >> {
  +save
  +findByStudentId
}
class FaceVectorRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class FaceVectorResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class FaceEmbedding << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
FaceVectorController --> FaceVectorService
FaceVectorService --> FaceEmbeddingRepository
FaceVectorService --> ConsentGateService
FaceVectorService ..> FaceEmbedding : persists
FaceEmbeddingRepository ..> FaceEmbedding : maps
FaceVectorController ..> FaceVectorRequest : uses
FaceVectorService ..> FaceVectorResponse : returns
@enduml
```

#### 2.52.2 Sequence Diagram

```plantuml
@startuml
title Enroll Student Face Vectors Sequence Diagram
skinparam shadowing false
actor "Teacher" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "FaceVectorController" as Ctrl
participant "FaceVectorService" as Svc
participant "ConsentGateService" as Gate
participant "InsightFaceClient" as Face
participant "MediaStorageService" as S3
participant "FaceEmbeddingRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: enroll student face images
activate UI
UI -> Ctrl: POST /api/v1/face-vectors/enroll
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt authorized
  Sec --> Ctrl: principal
  deactivate Sec
  Ctrl -> Svc: enroll(request, actor)
  activate Svc
  Svc -> Gate: assertFaceGranted(studentId)
  activate Gate
  alt FACE GRANTED
    Gate --> Svc: OK
    deactivate Gate
    Svc -> Face: embed(images)
    activate Face
    alt quality OK
      Face --> Svc: vectors
      deactivate Face
      opt store source images
        Svc -> S3: putObject(enrollImages)
        activate S3
        S3 --> Svc: keys
        deactivate S3
      end
      Svc -> Repo: save(FaceVector set)
      activate Repo
      Repo -> DB: INSERT face_vectors
      DB --> Repo: ok
      Repo --> Svc: stored
      deactivate Repo
      Svc -> Events: publish(FaceVectorsEnrolledEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc --> Ctrl: vectors stored
      Ctrl --> UI: 200
    else embedding quality too low
      Face --> Svc: FACE_QUALITY_LOW
      deactivate Face
      Svc --> Ctrl: 422 FACE_QUALITY_LOW
      Ctrl --> UI: 422
    end
  else consent denied
    Gate --> Svc: CONSENT_DENIED
    deactivate Gate
    Svc --> Ctrl: 403 CONSENT_DENIED
    Ctrl --> UI: 403
  end
  deactivate Svc
else auth failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401/403
end
deactivate Ctrl
UI --> Actor: enroll result
deactivate UI
@enduml
```


### 2.53 Assign Tracking Device to Operation

#### 2.53.1 Class Diagram

```plantuml
@startuml
title Assign Tracking Device to Operation Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class TrackingOperationController << (C,#C8E6C9) controller >> {
  -trackingSnapshotService: TrackingSnapshotService
  -trackingStaffService: TrackingStaffService
  -trackingOperationQueryService: TrackingOperationQueryService
  --
  +snapshot
  +operations
  +claim
  +staff
}
class TrackerController << (C,#C8E6C9) controller >> {
  -service: TrackerService
  --
  +register
  +findAll
  +findById
  +findByCode
  +changeStatus
}
class OperationVehicleController << (C,#C8E6C9) controller >> {
  -vehicleService: OperationVehicleService
  --
  +assignTracker
}
class TrackerAssignmentService << (C,#FFF9C4) service >> {
  +assign(planId, deviceId, target)
  +replaceByQr
}
class TrackerAssignmentRepository << (C,#FFE0B2) repository >> {
  +save
  +findActiveByPlan
}
class TrackerAssignmentRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class TrackerAssignmentResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class TrackerAssignment << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
TrackingOperationController --> TrackerAssignmentService
TrackerAssignmentService --> TrackerAssignmentRepository
TrackerAssignmentService ..> TrackerAssignment : persists
TrackerAssignmentRepository ..> TrackerAssignment : maps
TrackingOperationController ..> TrackerAssignmentRequest : uses
TrackerAssignmentService ..> TrackerAssignmentResponse : returns
OperationVehicleController --> OperationVehicleService
@enduml
```

#### 2.53.2 Sequence Diagram

```plantuml
@startuml
title Assign Tracking Device to Operation Sequence Diagram
skinparam shadowing false
actor "Tour Operator Staff" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "TrackingOperationController" as Ctrl
participant "TrackerAssignmentService" as Svc
participant "DeviceRegistryService" as Reg
participant "TrackerAssignmentService" as Asg
participant "TrackerAssignmentRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: assign tracker to vehicle/student
activate UI
UI -> Ctrl: POST /api/v1/tracking/operations/{planId}/devices
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: assignDevice(planId, request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Assign Tracking Device to Operation
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Reg: check preconditions / collaborate
  activate Reg
  Reg --> Svc: precondition result
  deactivate Reg
  Svc -> Asg: support step
  activate Asg
  Asg --> Svc: OK / data
  deactivate Asg
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(AssignTrackingDevicetoOperationEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: device reserved/assigned
    Ctrl --> UI: 200 ApiResponse
  else device not AVAILABLE
    Svc --> Ctrl: 409 DEVICE_NOT_AVAILABLE
    Ctrl --> UI: error status + ProblemDetail
  else plan not editable
    Svc --> Ctrl: 409 OPPLAN_INVALID_STATE
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.54 Ingest Telemetry

#### 2.54.1 Class Diagram

```plantuml
@startuml
title Ingest Telemetry Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class TelemetryController << (C,#C8E6C9) controller >> {
  -telemetryIngestService: TelemetryIngestService
  --
  +ingest(TelemetryIngestRequest): ResponseEntity~ApiResponse~?~~
  +ingestBatch(List~TelemetryIngestRequest~): ResponseEntity~ApiResponse~?~~
  +health(): ResponseEntity~ApiResponse~?~~
}
class TelemetryIngestService << (C,#FFF9C4) service >> {
  +ingest
  +ingestBatch
  +verifyHmacV2
}
class DeviceRegistryService << (C,#FFF9C4) service >> {
  +resolveCredential(credentialRef)
}
class TelemetryEventRepository << (C,#FFE0B2) repository >> {
  +save
  +saveAll
}
class TelemetryIngestRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class TelemetryIngestResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class TelemetryEvent << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
TelemetryController --> TelemetryIngestService
TelemetryIngestService --> TelemetryEventRepository
TelemetryIngestService ..> TelemetryEvent : persists
TelemetryEventRepository ..> TelemetryEvent : maps
TelemetryController ..> TelemetryIngestRequest : uses
TelemetryIngestService ..> TelemetryIngestResponse : returns
@enduml
```

#### 2.54.2 Sequence Diagram

```plantuml
@startuml
title Ingest Telemetry Sequence Diagram
skinparam shadowing false
actor "GPS/LBS Device" as Actor
participant "Mosquitto" as UI
participant "TelemetryController" as Ctrl
participant "TelemetryIngestService" as Svc
participant "DeviceRegistryService" as Reg
participant "HmacV2Verifier" as Hmac
participant "TelemetryEventRepository" as Repo
participant "TrackingRealtimePublisher" as RT
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: publish telemetry payload (MQTT topic)
activate UI
UI -> Ctrl: POST /api/v1/telemetry/ingest  OR  MQTT bridge
activate Ctrl
Ctrl -> Svc: ingest(payload)
activate Svc
Svc -> Reg: resolveCredential(credentialRef)
activate Reg
alt device credential found
  Reg --> Svc: deviceSecret + deviceMeta
  deactivate Reg
  Svc -> Hmac: verifyV2(payload, signature, secret)
  activate Hmac
  alt HMAC v2 valid
    Hmac --> Svc: OK
    deactivate Hmac
    Svc -> Repo: save(TelemetryEvent)
    activate Repo
    Repo -> DB: INSERT telemetry_event
    DB --> Repo: id
    Repo --> Svc: TelemetryEvent
    deactivate Repo
    Svc -> Events: publish(TelemetryIngestedEvent)
    activate Events
    Events --> Svc: published
    deactivate Events
    opt realtime subscribers connected
      Svc -> RT: publishPositionUpdate(planId, lat, lng, ts)
      activate RT
      RT --> Svc: fan-out OK
      deactivate RT
    end
    Svc --> Ctrl: ingest OK
    Ctrl --> UI: 202 Accepted / MQTT ack
  else HMAC verification failed
    Hmac --> Svc: TELEMETRY_HMAC_INVALID
    deactivate Hmac
    Svc --> Ctrl: 401 TELEMETRY_HMAC_INVALID
    Ctrl --> UI: 401 / drop message
  end
else credential unknown
  Reg --> Svc: TELEMETRY_DEVICE_UNKNOWN
  deactivate Reg
  Svc --> Ctrl: 401 TELEMETRY_DEVICE_UNKNOWN
  Ctrl --> UI: 401
end
deactivate Svc
deactivate Ctrl
UI --> Actor: ack / error
deactivate UI
@enduml
```


### 2.55 Stream Realtime Tracking

#### 2.55.1 Class Diagram

```plantuml
@startuml
title Stream Realtime Tracking Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class TrackingRealtimeController << (C,#C8E6C9) controller >> {
  -ticketService: TrackingRealtimeTicketService
  -trackingSseService: TrackingSseService
  --
  +createTicket
  +stream(ticket)
}
class TrackingRealtimeTicketService << (C,#FFF9C4) service >> {
  +createTicket(planId, actor)
}
class TrackingSseService << (C,#FFF9C4) service >> {
  +stream(ticket): SseEmitter
}
class TrackingSnapshotService << (C,#FFF9C4) service >> {
  +latestSnapshot(planId)
}
class TrackingSseRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class TrackingSseResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class TrackingSseEntity << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
TrackingRealtimeController --> TrackingSseService
TrackingSseService --> TrackingSnapshotService
TrackingSseService ..> TrackingSseEntity : persists
TrackingSnapshotService ..> TrackingSseEntity : maps
TrackingRealtimeController ..> TrackingSseRequest : uses
TrackingSseService ..> TrackingSseResponse : returns
TrackingRealtimeController --> TrackingRealtimeTicketService
@enduml
```

#### 2.55.2 Sequence Diagram

```plantuml
@startuml
title Stream Realtime Tracking Sequence Diagram
skinparam shadowing false
actor "Tour Operator Staff" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "TrackingRealtimeController" as Ctrl
participant "TrackingSseService" as Svc
participant "TrackingRealtimeTicketService" as Tkt
participant "TrackingSnapshotService" as Snap
participant "TrackingSnapshotService" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: open realtime tracking stream
activate UI
UI -> Ctrl: GET /api/v1/tracking/stream?ticket=
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: openSseStream(ticket)
  activate Svc
  Svc -> Repo: find / load aggregate for Stream Realtime Tracking
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Tkt: check preconditions / collaborate
  activate Tkt
  Tkt --> Svc: precondition result
  deactivate Tkt
  Svc -> Snap: support step
  activate Snap
  Snap --> Svc: OK / data
  deactivate Snap
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(StreamRealtimeTrackingEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: SSE position events
    Ctrl --> UI: 200 ApiResponse
  else ticket expired
    Svc --> Ctrl: 401 TRACKING_TICKET_INVALID
    Ctrl --> UI: error status + ProblemDetail
  else unauthorized for plan
    Svc --> Ctrl: 403 TRACKING_FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.56 Record Vehicle Departure Journey

#### 2.56.1 Class Diagram

```plantuml
@startuml
title Record Vehicle Departure Journey Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class VehicleJourneyController << (C,#C8E6C9) controller >> {
  -vehicleJourneyService: VehicleJourneyService
  --
  +startJourney
  +updateJourneyStatus
  +getJourneys
  +confirmDeparture
  +confirmArrival
}
class VehicleJourneyService << (C,#FFF9C4) service >> {
  +startJourney
  +confirmDeparture
  +confirmArrival
  +updateJourneyStatus
}
class VehicleJourneyRepository << (C,#FFE0B2) repository >> {
  +save
  +findByOperationPlanId
}
class VehicleJourneyRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class VehicleJourneyResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class VehicleJourney << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
VehicleJourneyController --> VehicleJourneyService
VehicleJourneyService --> VehicleJourneyRepository
VehicleJourneyService ..> VehicleJourney : persists
VehicleJourneyRepository ..> VehicleJourney : maps
VehicleJourneyController ..> VehicleJourneyRequest : uses
VehicleJourneyService ..> VehicleJourneyResponse : returns
@enduml
```

#### 2.56.2 Sequence Diagram

```plantuml
@startuml
title Record Vehicle Departure Journey Sequence Diagram
skinparam shadowing false
actor "Tour Guide" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "VehicleJourneyController" as Ctrl
participant "VehicleJourneyService" as Svc
participant "VehicleInspectionService" as Insp
participant "JourneyStateMachine" as SM
participant "VehicleJourneyRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: confirm vehicle departure
activate UI
UI -> Ctrl: POST /api/v1/vehicle-journeys/{id}/depart
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: recordDeparture(id, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Record Vehicle Departure Journey
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Insp: check preconditions / collaborate
  activate Insp
  Insp --> Svc: precondition result
  deactivate Insp
  Svc -> SM: support step
  activate SM
  SM --> Svc: OK / data
  deactivate SM
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(RecordVehicleDepartureJourneyEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: journey DEPARTED
    Ctrl --> UI: 200 ApiResponse
  else inspection not confirmed
    Svc --> Ctrl: 409 JOURNEY_PRECONDITION_FAILED
    Ctrl --> UI: error status + ProblemDetail
  else already departed
    Svc --> Ctrl: 409 JOURNEY_INVALID_STATE
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.57 Record Vehicle Arrival Journey

#### 2.57.1 Class Diagram

```plantuml
@startuml
title Record Vehicle Arrival Journey Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class VehicleJourneyController << (C,#C8E6C9) controller >> {
  -vehicleJourneyService: VehicleJourneyService
  --
  +confirmArrival
  +updateJourneyStatus
}
class VehicleJourneyService << (C,#FFF9C4) service >> {
  +confirmArrival
}
class VehicleJourneyRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class VehicleJourneyRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class VehicleJourneyResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class VehicleJourney << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
VehicleJourneyController --> VehicleJourneyService
VehicleJourneyService --> VehicleJourneyRepository
VehicleJourneyService ..> VehicleJourney : persists
VehicleJourneyRepository ..> VehicleJourney : maps
VehicleJourneyController ..> VehicleJourneyRequest : uses
VehicleJourneyService ..> VehicleJourneyResponse : returns
@enduml
```

#### 2.57.2 Sequence Diagram

```plantuml
@startuml
title Record Vehicle Arrival Journey Sequence Diagram
skinparam shadowing false
actor "Tour Guide" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "VehicleJourneyController" as Ctrl
participant "VehicleJourneyService" as Svc
participant "JourneyStateMachine" as SM
participant "GeofenceService" as Geo
participant "VehicleJourneyRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: confirm vehicle arrival
activate UI
UI -> Ctrl: POST /api/v1/vehicle-journeys/{id}/arrive
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: recordArrival(id, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Record Vehicle Arrival Journey
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> SM: check preconditions / collaborate
  activate SM
  SM --> Svc: precondition result
  deactivate SM
  Svc -> Geo: support step
  activate Geo
  Geo --> Svc: OK / data
  deactivate Geo
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(RecordVehicleArrivalJourneyEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: journey ARRIVED
    Ctrl --> UI: 200 ApiResponse
  else not departed
    Svc --> Ctrl: 409 JOURNEY_INVALID_STATE
    Ctrl --> UI: error status + ProblemDetail
  else geofence mismatch (soft)
    Svc --> Ctrl: 422 JOURNEY_GEOFENCE_WARN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.58 Replace Tracker by QR Scan

#### 2.58.1 Class Diagram

```plantuml
@startuml
title Replace Tracker by QR Scan Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class TrackerController << (C,#C8E6C9) controller >> {
  -service: TrackerService
  --
  +findByCode
  +changeStatus
}
class TrackerAssignmentService << (C,#FFF9C4) service >> {
  +replaceByQr(planId, oldCode, newCode, actor)
}
class DeviceRegistryService << (C,#FFF9C4) service >> {
  +resolveByQr(code)
}
class TrackerAssignmentRepository << (C,#FFE0B2) repository >> {
  +findActive
  +save
}
class TrackerAssignmentRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class TrackerAssignmentResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class TrackerAssignment << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
TrackerController --> TrackerAssignmentService
TrackerAssignmentService --> TrackerAssignmentRepository
TrackerAssignmentService ..> TrackerAssignment : persists
TrackerAssignmentRepository ..> TrackerAssignment : maps
TrackerController ..> TrackerAssignmentRequest : uses
TrackerAssignmentService ..> TrackerAssignmentResponse : returns
@enduml
```

#### 2.58.2 Sequence Diagram

```plantuml
@startuml
title Replace Tracker by QR Scan Sequence Diagram
skinparam shadowing false
actor "Tour Guide" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "TrackerController" as Ctrl
participant "TrackerAssignmentService" as Svc
participant "DeviceRegistryService" as Reg
participant "TrackerAssignmentService" as Asg
participant "TrackerAssignmentRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: scan QR to replace tracker
activate UI
UI -> Ctrl: POST /api/v1/tracking/replace-by-qr
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: replaceByQr(request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Replace Tracker by QR Scan
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Reg: check preconditions / collaborate
  activate Reg
  Reg --> Svc: precondition result
  deactivate Reg
  Svc -> Asg: support step
  activate Asg
  Asg --> Svc: OK / data
  deactivate Asg
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ReplaceTrackerbyQRScanEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: old device released, new assigned
    Ctrl --> UI: 200 ApiResponse
  else QR unknown
    Svc --> Ctrl: 404 DEVICE_QR_UNKNOWN
    Ctrl --> UI: error status + ProblemDetail
  else new device busy
    Svc --> Ctrl: 409 DEVICE_REPLACE_FAILED
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.59 Upload Tour Media

#### 2.59.1 Class Diagram

```plantuml
@startuml
title Upload Tour Media Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class TourMediaController << (C,#C8E6C9) controller >> {
  -tourMediaService: TourMediaService
  --
  +uploadAsAccompanyingParent
  +uploadBatch
  +getTourTimeline
  +getMedia
  +moderate
  +retryFaceProcessing
  +hideByPolicy
  +deleteByPolicy
}
class TourMediaService << (C,#FFF9C4) service >> {
  +uploadBatch
  +getTourTimeline
  +moderate
  +retryFaceProcessing
}
class StorageClient << (C,#B2EBF2) integration >> {
  +upload
}
class TourMediaRepository << (C,#FFE0B2) repository >> {
  +save
  +findByTourId
}
class TourMediaRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class TourMediaResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class TourMedia << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
TourMediaController --> TourMediaService
TourMediaService --> TourMediaRepository
TourMediaService ..> TourMedia : persists
TourMediaRepository ..> TourMedia : maps
TourMediaController ..> TourMediaRequest : uses
TourMediaService ..> TourMediaResponse : returns
@enduml
```

#### 2.59.2 Sequence Diagram

```plantuml
@startuml
title Upload Tour Media Sequence Diagram
skinparam shadowing false
actor "Tour Guide" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "TourMediaController" as Ctrl
participant "TourMediaService" as Svc
participant "MediaStorageService" as S3
participant "TourMediaRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: upload tour photo/video
activate UI
UI -> Ctrl: POST /api/v1/tour-media
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: upload(request, file, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Upload Tour Media
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> S3: check preconditions / collaborate
  activate S3
  S3 --> Svc: precondition result
  deactivate S3
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(UploadTourMediaEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: media PENDING_MODERATION
    Ctrl --> UI: 200 ApiResponse
  else file too large / wrong type
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  else plan not IN_PROGRESS
    Svc --> Ctrl: 409 MEDIA_PRECONDITION_FAILED
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.60 Moderate Tour Media

#### 2.60.1 Class Diagram

```plantuml
@startuml
title Moderate Tour Media Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class TourMediaController << (C,#C8E6C9) controller >> {
  -tourMediaService: TourMediaService
  --
  +getReviewQueue
  +moderate
  +retryFaceProcessing
  +hideByPolicy
  +deleteByPolicy
}
class TourMediaService << (C,#FFF9C4) service >> {
  +moderate(mediaId, decision)
  +hideByPolicy
  +deleteByPolicy
}
class TourMediaRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class TourMediaRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class TourMediaResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class TourMedia << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
TourMediaController --> TourMediaService
TourMediaService --> TourMediaRepository
TourMediaService ..> TourMedia : persists
TourMediaRepository ..> TourMedia : maps
TourMediaController ..> TourMediaRequest : uses
TourMediaService ..> TourMediaResponse : returns
@enduml
```

#### 2.60.2 Sequence Diagram

```plantuml
@startuml
title Moderate Tour Media Sequence Diagram
skinparam shadowing false
actor "Tour Manager" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "TourMediaController" as Ctrl
participant "TourMediaService" as Svc
participant "AuditLogService" as Audit
participant "TourMediaRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: approve/hide/delete media
activate UI
UI -> Ctrl: POST /api/v1/tour-media/{id}/moderate
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: moderate(id, decision, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Moderate Tour Media
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Audit: check preconditions / collaborate
  activate Audit
  Audit --> Svc: precondition result
  deactivate Audit
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ModerateTourMediaEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: APPROVED or REJECTED
    Ctrl --> UI: 200 ApiResponse
  else already moderated
    Svc --> Ctrl: 409 MEDIA_INVALID_STATE
    Ctrl --> UI: error status + ProblemDetail
  else moderator unauthorized
    Svc --> Ctrl: 403 MEDIA_FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.61 Start Livestream

#### 2.61.1 Class Diagram

```plantuml
@startuml
title Start Livestream Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class LivestreamController << (C,#C8E6C9) controller >> {
  -livestreamService: LivestreamService
  --
  +getGuideSetupOptions
  +startLivestream
  +stopLivestream
  +watchLivestream
  +getActiveLivestreamSessions
  +getSessionInfo
  +sendInteraction
  +getInteractions
  +getRecentReplays
  +getReplaySessions
  +getReplayPresignedUrl
}
class LivestreamService << (C,#FFF9C4) service >> {
  +startLivestream
  +stopLivestream
  +watchLivestream
}
class LiveKitClient << (C,#B2EBF2) integration >> {
  +createRoom
  +issueToken
}
class LivestreamSessionRepository << (C,#FFE0B2) repository >> {
  +save
  +findActive
}
class LivestreamRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class LivestreamResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class LivestreamSession << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
LivestreamController --> LivestreamService
LivestreamService --> LivestreamSessionRepository
LivestreamService ..> LivestreamSession : persists
LivestreamSessionRepository ..> LivestreamSession : maps
LivestreamController ..> LivestreamRequest : uses
LivestreamService ..> LivestreamResponse : returns
@enduml
```

#### 2.61.2 Sequence Diagram

```plantuml
@startuml
title Start Livestream Sequence Diagram
skinparam shadowing false
actor "Tour Guide" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "LivestreamController" as Ctrl
participant "LivestreamService" as Svc
participant "LiveKitClient" as LK
participant "LivestreamSessionRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: start livestream
activate UI
UI -> Ctrl: POST /api/v1/livestreams
activate Ctrl
Ctrl -> Sec: authenticate field publisher
activate Sec
alt authorized
  Sec --> Ctrl: principal
  deactivate Sec
  Ctrl -> Svc: start(request, actor)
  activate Svc
  Svc -> Repo: load OperationPlan
  activate Repo
  Repo -> DB: SELECT
  DB --> Repo: plan
  Repo --> Svc: OperationPlan
  deactivate Repo
  alt plan IN_PROGRESS and no active stream
    Svc -> LK: createRoom(planId)
    activate LK
    LK --> Svc: roomName
    deactivate LK
    Svc -> LK: issuePublisherToken(actor, room)
    activate LK
    LK --> Svc: publisherJwt
    deactivate LK
    Svc -> Repo: save(Livestream LIVE)
    activate Repo
    Repo -> DB: INSERT livestream
    DB --> Repo: Livestream
    Repo --> Svc: Livestream
    deactivate Repo
    Svc -> Events: publish(LivestreamStartedEvent)
    activate Events
    Events --> Svc: published
    deactivate Events
    Svc -> Notify: notifyParentsStreamLive
    activate Notify
    Notify --> Svc: queued
    deactivate Notify
    Svc --> Ctrl: room + publisher token
    Ctrl --> UI: 200
  else precondition failed
    Svc --> Ctrl: 409 LIVESTREAM_PRECONDITION_FAILED
    Ctrl --> UI: 409
  end
  deactivate Svc
else auth failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401/403
end
deactivate Ctrl
UI --> Actor: join as publisher / error
deactivate UI
@enduml
```


### 2.62 Watch Livestream

#### 2.62.1 Class Diagram

```plantuml
@startuml
title Watch Livestream Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class LivestreamController << (C,#C8E6C9) controller >> {
  -livestreamService: LivestreamService
  --
  +watchLivestream
  +getActiveLivestreamSessions
  +sendInteraction
}
class LivestreamService << (C,#FFF9C4) service >> {
  +watchLivestream(sessionId, parentId)
}
class LiveKitClient << (C,#B2EBF2) integration >> {
  +issueViewerToken
}
class LivestreamSessionRepository << (C,#FFE0B2) repository >> {
  +findById
}
class LivestreamRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class LivestreamResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class LivestreamSession << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
LivestreamController --> LivestreamService
LivestreamService --> LivestreamSessionRepository
LivestreamService ..> LivestreamSession : persists
LivestreamSessionRepository ..> LivestreamSession : maps
LivestreamController ..> LivestreamRequest : uses
LivestreamService ..> LivestreamResponse : returns
@enduml
```

#### 2.62.2 Sequence Diagram

```plantuml
@startuml
title Watch Livestream Sequence Diagram
skinparam shadowing false
actor "Parent" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "LivestreamController" as Ctrl
participant "LivestreamService" as Svc
participant "LiveKitClient" as LK
participant "ParentTripLinkService" as Link
participant "LivestreamSessionRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: watch active livestream
activate UI
UI -> Ctrl: POST /api/v1/livestreams/{id}/viewer-token
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: issueViewerToken(id, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Watch Livestream
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> LK: check preconditions / collaborate
  activate LK
  LK --> Svc: precondition result
  deactivate LK
  Svc -> Link: support step
  activate Link
  Link --> Svc: OK / data
  deactivate Link
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(WatchLivestreamEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: viewer JWT
    Ctrl --> UI: 200 ApiResponse
  else stream not live
    Svc --> Ctrl: 404 LIVESTREAM_NOT_FOUND
    Ctrl --> UI: error status + ProblemDetail
  else unauthorized parent
    Svc --> Ctrl: 403 LIVESTREAM_FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.63 Stop Livestream

#### 2.63.1 Class Diagram

```plantuml
@startuml
title Stop Livestream Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class LivestreamController << (C,#C8E6C9) controller >> {
  -livestreamService: LivestreamService
  --
  +stopLivestream
}
class LivestreamService << (C,#FFF9C4) service >> {
  +stopLivestream(sessionId)
}
class LiveKitClient << (C,#B2EBF2) integration >> {
  +closeRoom
}
class LivestreamSessionRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class LivestreamRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class LivestreamResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class LivestreamSession << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
LivestreamController --> LivestreamService
LivestreamService --> LivestreamSessionRepository
LivestreamService ..> LivestreamSession : persists
LivestreamSessionRepository ..> LivestreamSession : maps
LivestreamController ..> LivestreamRequest : uses
LivestreamService ..> LivestreamResponse : returns
@enduml
```

#### 2.63.2 Sequence Diagram

```plantuml
@startuml
title Stop Livestream Sequence Diagram
skinparam shadowing false
actor "Tour Guide" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "LivestreamController" as Ctrl
participant "LivestreamService" as Svc
participant "LiveKitClient" as LK
participant "LivestreamSessionRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: stop livestream
activate UI
UI -> Ctrl: POST /api/v1/livestreams/{id}/stop
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: stop(id, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Stop Livestream
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> LK: check preconditions / collaborate
  activate LK
  LK --> Svc: precondition result
  deactivate LK
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(StopLivestreamEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: room closed
    Ctrl --> UI: 200 ApiResponse
  else stream already stopped
    Svc --> Ctrl: 409 LIVESTREAM_NOT_ACTIVE
    Ctrl --> UI: error status + ProblemDetail
  else not stream owner
    Svc --> Ctrl: 403 LIVESTREAM_FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.64 Report Incident

#### 2.64.1 Class Diagram

```plantuml
@startuml
title Report Incident Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
interface IncidentService << (I,#B3E5FC) >> {
  +create
  +attachEvidence
  +missingStudent
  +escalate
  +resolve
}
class IncidentController << (C,#C8E6C9) controller >> {
  -incidentService: IncidentService
  --
  +create
  +attachEvidence
  +uploadEvidenceFile
  +missingStudent
  +findById
  +listByTour
  +listMine
  +listByStudent
}
class IncidentServiceImpl << (C,#FFF9C4) service >> {
  +create
  +attachEvidence
  +missingStudent
  +escalate
  +resolve
}
class IncidentReportRepository << (C,#FFE0B2) repository >> {
  +save
  +findById
  +findByTourId
}
class IncidentRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class IncidentResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class IncidentReport << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
IncidentServiceImpl ..|> IncidentService
IncidentController --> IncidentService
IncidentServiceImpl --> IncidentReportRepository
IncidentServiceImpl ..> IncidentReport : persists
IncidentReportRepository ..> IncidentReport : maps
IncidentController ..> IncidentRequest : uses
IncidentServiceImpl ..> IncidentResponse : returns
@enduml
```

#### 2.64.2 Sequence Diagram

```plantuml
@startuml
title Report Incident Sequence Diagram
skinparam shadowing false
actor "Tour Guide" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "IncidentController" as Ctrl
participant "IncidentService" as Svc
participant "IncidentStateMachine" as SM
participant "IncidentReportRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: report incident
activate UI
UI -> Ctrl: POST /api/v1/incidents
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: report(request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Report Incident
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> SM: check preconditions / collaborate
  activate SM
  SM --> Svc: precondition result
  deactivate SM
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ReportIncidentEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: IncidentReport OPEN
    Ctrl --> UI: 200 ApiResponse
  else validation fail
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  else plan not active
    Svc --> Ctrl: 409 INCIDENT_PRECONDITION_FAILED
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.65 Report Missing Student

#### 2.65.1 Class Diagram

```plantuml
@startuml
title Report Missing Student Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
interface IncidentService << (I,#B3E5FC) >> {
  +missingStudent(...)
}
class IncidentController << (C,#C8E6C9) controller >> {
  -incidentService: IncidentService
  --
  +missingStudent
}
class IncidentServiceImpl << (C,#FFF9C4) service >> {
  +missingStudent(tourId, studentId, details)
}
class NotificationService << (C,#FFF9C4) service >> {
  +notifyOpsAndParents
}
class IncidentReportRepository << (C,#FFE0B2) repository >> {
  +save
}
class IncidentRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class IncidentResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class IncidentReport << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
IncidentServiceImpl ..|> IncidentService
IncidentController --> IncidentService
IncidentServiceImpl --> IncidentReportRepository
IncidentServiceImpl ..> IncidentReport : persists
IncidentReportRepository ..> IncidentReport : maps
IncidentController ..> IncidentRequest : uses
IncidentServiceImpl ..> IncidentResponse : returns
@enduml
```

#### 2.65.2 Sequence Diagram

```plantuml
@startuml
title Report Missing Student Sequence Diagram
skinparam shadowing false
actor "Tour Guide" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "IncidentController" as Ctrl
participant "IncidentService" as Svc
participant "IncidentStateMachine" as SM
participant "AttendanceSessionService" as Att
participant "IncidentReportRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: report missing student
activate UI
UI -> Ctrl: POST /api/v1/incidents/missing-student
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: reportMissing(request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Report Missing Student
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> SM: check preconditions / collaborate
  activate SM
  SM --> Svc: precondition result
  deactivate SM
  Svc -> Att: support step
  activate Att
  Att --> Svc: OK / data
  deactivate Att
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ReportMissingStudentEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: MISSING_STUDENT incident OPEN
    Ctrl --> UI: 200 ApiResponse
  else student not on roster
    Svc --> Ctrl: 404 STUDENT_NOT_ON_ROSTER
    Ctrl --> UI: error status + ProblemDetail
  else duplicate open missing case
    Svc --> Ctrl: 409 INCIDENT_DUPLICATE
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.66 Escalate Resolve Incident

#### 2.66.1 Class Diagram

```plantuml
@startuml
title Escalate Resolve Incident Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
interface IncidentService << (I,#B3E5FC) >> {
  +escalate(...)
  +resolve(...)
}
class IncidentManagementController << (C,#C8E6C9) controller >> {
  -incidentService: IncidentService
  --
  +escalate
  +resolve
  +listQueue
}
class IncidentServiceImpl << (C,#FFF9C4) service >> {
  +escalate(id, level)
  +resolve(id, resolution)
}
class IncidentReportRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class IncidentRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class IncidentResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class IncidentReport << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
IncidentServiceImpl ..|> IncidentService
IncidentManagementController --> IncidentService
IncidentServiceImpl --> IncidentReportRepository
IncidentServiceImpl ..> IncidentReport : persists
IncidentReportRepository ..> IncidentReport : maps
IncidentManagementController ..> IncidentRequest : uses
IncidentServiceImpl ..> IncidentResponse : returns
@enduml
```

#### 2.66.2 Sequence Diagram

```plantuml
@startuml
title Escalate Resolve Incident Sequence Diagram
skinparam shadowing false
actor "Tour Manager" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "IncidentManagementController" as Ctrl
participant "IncidentService" as Svc
participant "IncidentStateMachine" as SM
participant "AuditLogService" as Audit
participant "IncidentReportRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: escalate or resolve incident
activate UI
UI -> Ctrl: POST /api/v1/incidents/{id}/escalate-or-resolve
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: escalateOrResolve(id, request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Escalate Resolve Incident
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> SM: check preconditions / collaborate
  activate SM
  SM --> Svc: precondition result
  deactivate SM
  Svc -> Audit: support step
  activate Audit
  Audit --> Svc: OK / data
  deactivate Audit
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(EscalateResolveIncidentEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: ESCALATED or RESOLVED
    Ctrl --> UI: 200 ApiResponse
  else incident already closed
    Svc --> Ctrl: 409 INCIDENT_INVALID_STATE
    Ctrl --> UI: error status + ProblemDetail
  else unauthorized
    Svc --> Ctrl: 403 INCIDENT_FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.67 List Notifications

#### 2.67.1 Class Diagram

```plantuml
@startuml
title List Notifications Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class NotificationController << (C,#C8E6C9) controller >> {
  -notificationService: NotificationService
  -realtimePublisher: NotificationRealtimePublisher
  -deviceTokenService: DeviceTokenService
  --
  +list
  +unreadCount
  +stream
  +markRead
  +markAllRead
  +registerDeviceToken
  +unregisterDeviceToken
}
class NotificationService << (C,#FFF9C4) service >> {
  +list
  +unreadCount
  +markRead
  +markAllRead
  +create
}
class NotificationRecipientRepository << (C,#FFE0B2) repository >> {
  +findByAccountId
  +save
}
class NotificationRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class NotificationResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class NotificationRecipient << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
NotificationController --> NotificationService
NotificationService --> NotificationRecipientRepository
NotificationService ..> NotificationRecipient : persists
NotificationRecipientRepository ..> NotificationRecipient : maps
NotificationController ..> NotificationRequest : uses
NotificationService ..> NotificationResponse : returns
@enduml
```

#### 2.67.2 Sequence Diagram

```plantuml
@startuml
title List Notifications Sequence Diagram
skinparam shadowing false
actor "User" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "NotificationController" as Ctrl
participant "NotificationService" as Svc
participant "NotificationPreferenceService" as Pref
participant "NotificationRecipientRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: list notifications
activate UI
UI -> Ctrl: GET /api/v1/notifications
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: listForUser(actor, page)
  activate Svc
  Svc -> Repo: find / load aggregate for List Notifications
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Pref: check preconditions / collaborate
  activate Pref
  Pref --> Svc: precondition result
  deactivate Pref
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ListNotificationsEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: paged NotificationResponse
    Ctrl --> UI: 200 ApiResponse
  else unauthorized
    Svc --> Ctrl: 401 UNAUTHORIZED
    Ctrl --> UI: error status + ProblemDetail
  else invalid page params
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.68 Mark Notification Read

#### 2.68.1 Class Diagram

```plantuml
@startuml
title Mark Notification Read Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class NotificationController << (C,#C8E6C9) controller >> {
  -notificationService: NotificationService
  --
  +markRead
  +markAllRead
}
class NotificationService << (C,#FFF9C4) service >> {
  +markRead(recipientId)
  +markAllRead(accountId)
}
class NotificationRecipientRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class NotificationRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class NotificationResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class NotificationRecipient << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
NotificationController --> NotificationService
NotificationService --> NotificationRecipientRepository
NotificationService ..> NotificationRecipient : persists
NotificationRecipientRepository ..> NotificationRecipient : maps
NotificationController ..> NotificationRequest : uses
NotificationService ..> NotificationResponse : returns
@enduml
```

#### 2.68.2 Sequence Diagram

```plantuml
@startuml
title Mark Notification Read Sequence Diagram
skinparam shadowing false
actor "User" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "NotificationController" as Ctrl
participant "NotificationService" as Svc
participant "NotificationRecipientRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: mark notification read
activate UI
UI -> Ctrl: POST /api/v1/notifications/{id}/read
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: markRead(id, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Mark Notification Read
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(MarkNotificationReadEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: readAt set
    Ctrl --> UI: 200 ApiResponse
  else notification not owned
    Svc --> Ctrl: 404 NOTIFICATION_NOT_FOUND
    Ctrl --> UI: error status + ProblemDetail
  else already read (idempotent)
    Svc --> Ctrl: 200 already read
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.69 Publish Blog Post

#### 2.69.1 Class Diagram

```plantuml
@startuml
title Publish Blog Post Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class BlogPostController << (C,#C8E6C9) controller >> {
  -blogPostService: BlogPostService
  --
  +create
  +findAll
  +findById
  +update
  +publish
  +archive
}
interface BlogPostService << (I,#B3E5FC) >> {
  +create
  +update
  +publish
  +archive
  +findAll
}
class BlogPostRepository << (C,#FFE0B2) repository >> {
  +save
  +findById
  +findAll
}
class BlogPostServiceImpl << (C,#FFF9C4) service >> {
  -repository: BlogPostRepository
  --
  +create
  +update
  +publish
  +archive
  +findAll
}
class BlogPostRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class BlogPostResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class BlogPost << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
BlogPostServiceImpl ..|> BlogPostService
BlogPostController --> BlogPostService
BlogPostServiceImpl --> BlogPostRepository
BlogPostServiceImpl ..> BlogPost : persists
BlogPostRepository ..> BlogPost : maps
BlogPostController ..> BlogPostRequest : uses
BlogPostServiceImpl ..> BlogPostResponse : returns
@enduml
```

#### 2.69.2 Sequence Diagram

```plantuml
@startuml
title Publish Blog Post Sequence Diagram
skinparam shadowing false
actor "Admin" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "BlogPostController" as Ctrl
participant "BlogPostService" as Svc
participant "BlogPostStateMachine" as SM
participant "SlugService" as Slug
participant "BlogPostRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: publish blog post
activate UI
UI -> Ctrl: POST /api/v1/blog-posts/{id}/publish
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: publish(id, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Publish Blog Post
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> SM: check preconditions / collaborate
  activate SM
  SM --> Svc: precondition result
  deactivate SM
  Svc -> Slug: support step
  activate Slug
  Slug --> Svc: OK / data
  deactivate Slug
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(PublishBlogPostEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: status PUBLISHED
    Ctrl --> UI: 200 ApiResponse
  else missing content
    Svc --> Ctrl: 400 BLOG_CONTENT_REQUIRED
    Ctrl --> UI: error status + ProblemDetail
  else unauthorized editor
    Svc --> Ctrl: 403 BLOG_FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.70 Tour Closing Complete

#### 2.70.1 Class Diagram

```plantuml
@startuml
title Tour Closing Complete Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class TourClosingController << (C,#C8E6C9) controller >> {
  -tourClosingService: TourClosingService
  -operationPlanActorResolver: OperationPlanActorResolver
  --
  +getChecklist
  +readyCheck
  +confirmFinalAttendance
  +confirmHandover
  +returnDevices
  +inspectDevices
  +refreshIncidents
  +completeTour
  +generateReport
  +exportReport
  +approveReport
  +rejectReport
  +submitFeedback
}
class TourClosingService << (C,#FFF9C4) service >> {
  +getChecklist
  +readyCheck
  +completeTour
  +generateReport
  +approveReport
}
class TourClosingChecklistRepository << (C,#FFE0B2) repository >> {
  +findByPlanId
  +save
}
class OperationPlanRepository << (C,#FFE0B2) repository >> {
  +save
}
class TourClosingRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class TourClosingResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class TourClosingChecklist << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
TourClosingController --> TourClosingService
TourClosingService --> TourClosingChecklistRepository
TourClosingService --> OperationPlanRepository
TourClosingService ..> TourClosingChecklist : persists
TourClosingChecklistRepository ..> TourClosingChecklist : maps
TourClosingController ..> TourClosingRequest : uses
TourClosingService ..> TourClosingResponse : returns
@enduml
```

#### 2.70.2 Sequence Diagram

```plantuml
@startuml
title Tour Closing Complete Sequence Diagram
skinparam shadowing false
actor "Tour Manager" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "TourClosingController" as Ctrl
participant "TourClosingService" as Svc
participant "TourClosingChecklistService" as Chk
participant "OperationPlanStateMachine" as SM
participant "TourClosingChecklistRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: complete tour closing checklist
activate UI
UI -> Ctrl: POST /api/v1/tour-closing/{planId}/complete
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: completeTour(planId, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Tour Closing Complete
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Chk: check preconditions / collaborate
  activate Chk
  Chk --> Svc: precondition result
  deactivate Chk
  Svc -> SM: support step
  activate SM
  SM --> Svc: OK / data
  deactivate SM
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(TourClosingCompleteEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: checklist complete + plan closed
    Ctrl --> UI: 200 ApiResponse
  else closing gates fail
    Svc --> Ctrl: 409 TOUR_CLOSING_NOT_READY
    Ctrl --> UI: error status + ProblemDetail
  else open incidents remain
    Svc --> Ctrl: 409 TOUR_CLOSING_INCIDENTS_OPEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.71 AI Chat Query

#### 2.71.1 Class Diagram

```plantuml
@startuml
title AI Chat Query Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AiQueryController << (C,#C8E6C9) controller >> {
  -aiAssistantService: AiAssistantService
  --
  +query(AiQueryRequest): ApiResponse~AiQueryResponse~
}
class AiConversationController << (C,#C8E6C9) controller >> {
  +streamMessage(...)
  +listConversations
  +getConversation
}
class AiAssistantService << (C,#FFF9C4) service >> {
  +query(request, actor)
  +stream(request, actor)
}
class AiConversationRepository << (C,#FFE0B2) repository >> {
  +save
  +findById
  +findByAccount
}
class OpenAiClient << (C,#B2EBF2) integration >> {
  +chatCompletion
  +embed
}
class AiAssistantRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AiAssistantResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class AiConversation << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AiQueryController --> AiAssistantService
AiAssistantService --> AiConversationRepository
AiAssistantService ..> AiConversation : persists
AiConversationRepository ..> AiConversation : maps
AiQueryController ..> AiAssistantRequest : uses
AiAssistantService ..> AiAssistantResponse : returns
@enduml
```

#### 2.71.2 Sequence Diagram

```plantuml
@startuml
title AI Chat Query Sequence Diagram
skinparam shadowing false
actor "User" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "AiQueryController" as Ctrl
participant "AiAssistantService" as Svc
participant "OpenAiClient" as LLM
participant "AiKnowledgeService" as KB
participant "AiConversationRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: ask AI assistant a question
activate UI
UI -> Ctrl: POST /api/v1/ai/query
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: query(request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for AI Chat Query
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> LLM: check preconditions / collaborate
  activate LLM
  LLM --> Svc: precondition result
  deactivate LLM
  Svc -> KB: support step
  activate KB
  KB --> Svc: OK / data
  deactivate KB
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(AIChatQueryEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: AiQueryResponse
    Ctrl --> UI: 200 ApiResponse
  else empty prompt
    Svc --> Ctrl: 400 AI_PROMPT_REQUIRED
    Ctrl --> UI: error status + ProblemDetail
  else provider timeout/error
    Svc --> Ctrl: 502 AI_PROVIDER_ERROR
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.72 Manage AI Knowledge Base

#### 2.72.1 Class Diagram

```plantuml
@startuml
title Manage AI Knowledge Base Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AiChatbotAdminController << (C,#C8E6C9) controller >> {
  -aiKnowledgeService: AiKnowledgeService
  --
  +listChunks
  +createChunk
  +updateChunk
  +reindexEmbeddings
}
class AiKnowledgeService << (C,#FFF9C4) service >> {
  +upsertChunk
  +reindex
  +searchSimilar
}
class AiKnowledgeChunkRepository << (C,#FFE0B2) repository >> {
  +save
  +findAll
  +findByEnabled
}
class AiKnowledgeRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AiKnowledgeResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class AiKnowledgeChunk << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AiChatbotAdminController --> AiKnowledgeService
AiKnowledgeService --> AiKnowledgeChunkRepository
AiKnowledgeService ..> AiKnowledgeChunk : persists
AiKnowledgeChunkRepository ..> AiKnowledgeChunk : maps
AiChatbotAdminController ..> AiKnowledgeRequest : uses
AiKnowledgeService ..> AiKnowledgeResponse : returns
@enduml
```

#### 2.72.2 Sequence Diagram

```plantuml
@startuml
title Manage AI Knowledge Base Sequence Diagram
skinparam shadowing false
actor "Admin" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "AiChatbotAdminController" as Ctrl
participant "AiKnowledgeService" as Svc
participant "EmbeddingClient" as Emb
participant "AiKnowledgeChunkRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: upsert FAQ / knowledge chunk
activate UI
UI -> Ctrl: POST /api/v1/admin/ai/knowledge-chunks
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: upsertChunk(request, admin)
  activate Svc
  Svc -> Repo: find / load aggregate for Manage AI Knowledge Base
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Emb: check preconditions / collaborate
  activate Emb
  Emb --> Svc: precondition result
  deactivate Emb
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ManageAIKnowledgeBaseEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: AiKnowledgeChunk saved
    Ctrl --> UI: 200 ApiResponse
  else validation fail
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  else embedding failed
    Svc --> Ctrl: 502 EMBEDDING_FAILED
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.73 View Analytics Dashboard

#### 2.73.1 Class Diagram

```plantuml
@startuml
title View Analytics Dashboard Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AnalyticsController << (C,#C8E6C9) controller >> {
  -analyticsService: AnalyticsService
  --
  +overview
  +monthlyRevenue
  +tourStatus
  +feedback
  +tourManagerDailyOps
}
class AnalyticsService << (C,#FFF9C4) service >> {
  +overview(range)
  +monthlyRevenue
  +tourStatus
  +feedbackSummary
  +dailyOps
}
class AnalyticsQueryRepository << (C,#FFE0B2) repository >> {
  +aggregateRevenue
  +countToursByStatus
}
class AnalyticsRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AnalyticsResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class AnalyticsQuery << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AnalyticsController --> AnalyticsService
AnalyticsService --> AnalyticsQueryRepository
AnalyticsService ..> AnalyticsQuery : persists
AnalyticsQueryRepository ..> AnalyticsQuery : maps
AnalyticsController ..> AnalyticsRequest : uses
AnalyticsService ..> AnalyticsResponse : returns
@enduml
```

#### 2.73.2 Sequence Diagram

```plantuml
@startuml
title View Analytics Dashboard Sequence Diagram
skinparam shadowing false
actor "Manager" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "AnalyticsController" as Ctrl
participant "AnalyticsService" as Svc
participant "AnalyticsQueryRepository" as Q
participant "AnalyticsQueryRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: open analytics dashboard
activate UI
UI -> Ctrl: GET /api/v1/analytics/overview
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: overview(dateRange)
  activate Svc
  Svc -> Repo: find / load aggregate for View Analytics Dashboard
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Q: check preconditions / collaborate
  activate Q
  Q --> Svc: precondition result
  deactivate Q
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ViewAnalyticsDashboardEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: AnalyticsOverviewResponse
    Ctrl --> UI: 200 ApiResponse
  else forbidden role
    Svc --> Ctrl: 403 FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  else invalid date range
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.74 Publish Tour Package

#### 2.74.1 Class Diagram

```plantuml
@startuml
title Publish Tour Package Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class TourPackageController << (C,#C8E6C9) controller >> {
  -tourPackageService: TourPackageService
  --
  +create
  +update
  +publish
  +unpublish
  +addItineraryItem
  +uploadImage
}
interface TourPackageService << (I,#B3E5FC) >> {
  +create
  +update
  +publish
  +unpublish
}
class TourPackageServiceImpl << (C,#FFF9C4) service >> {
  +create
  +update
  +publish
}
class TourPackageRepository << (C,#FFE0B2) repository >> {
  +save
  +findById
}
class PublicTourPackageController << (C,#C8E6C9) controller >> {
  +search
  +getBySlug
}
class TourPackageRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class TourPackageResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class TourPackage << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
TourPackageServiceImpl ..|> TourPackageService
TourPackageController --> TourPackageService
TourPackageServiceImpl --> TourPackageRepository
TourPackageServiceImpl ..> TourPackage : persists
TourPackageRepository ..> TourPackage : maps
TourPackageController ..> TourPackageRequest : uses
TourPackageServiceImpl ..> TourPackageResponse : returns
@enduml
```

#### 2.74.2 Sequence Diagram

```plantuml
@startuml
title Publish Tour Package Sequence Diagram
skinparam shadowing false
actor "Admin" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "TourPackageController" as Ctrl
participant "TourPackageService" as Svc
participant "TourPackageStateMachine" as SM
participant "TourPackageRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: publish tour package to catalog
activate UI
UI -> Ctrl: POST /api/v1/tour-packages/{id}/publish
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: publish(packageId, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Publish Tour Package
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> SM: check preconditions / collaborate
  activate SM
  SM --> Svc: precondition result
  deactivate SM
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(PublishTourPackageEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: PUBLISHED
    Ctrl --> UI: 200 ApiResponse
  else incomplete package
    Svc --> Ctrl: 409 PACKAGE_NOT_PUBLISHABLE
    Ctrl --> UI: error status + ProblemDetail
  else unauthorized
    Svc --> Ctrl: 403 FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.75 Manage Destination

#### 2.75.1 Class Diagram

```plantuml
@startuml
title Manage Destination Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class DestinationController << (C,#C8E6C9) controller >> {
  -destinationService: DestinationService
  --
  +create
  +update
  +activate
  +deactivate
  +findAll
}
interface DestinationService << (I,#B3E5FC) >> {
  +create
  +update
  +activate
}
class DestinationServiceImpl << (C,#FFF9C4) service >> {
  +create
  +update
  +activate
}
class DestinationRepository << (C,#FFE0B2) repository >> {
  +save
  +findById
  +findAll
}
class DestinationRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class DestinationResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class Destination << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
DestinationServiceImpl ..|> DestinationService
DestinationController --> DestinationService
DestinationServiceImpl --> DestinationRepository
DestinationServiceImpl ..> Destination : persists
DestinationRepository ..> Destination : maps
DestinationController ..> DestinationRequest : uses
DestinationServiceImpl ..> DestinationResponse : returns
@enduml
```

#### 2.75.2 Sequence Diagram

```plantuml
@startuml
title Manage Destination Sequence Diagram
skinparam shadowing false
actor "Admin" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "DestinationController" as Ctrl
participant "DestinationService" as Svc
participant "DestinationRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: create or activate destination
activate UI
UI -> Ctrl: POST /api/v1/destinations
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: create(request)
  activate Svc
  Svc -> Repo: find / load aggregate for Manage Destination
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ManageDestinationEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: DestinationResponse
    Ctrl --> UI: 200 ApiResponse
  else duplicate
    Svc --> Ctrl: 409 DESTINATION_CONFLICT
    Ctrl --> UI: error status + ProblemDetail
  else validation
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.76 Manage Activity Template

#### 2.76.1 Class Diagram

```plantuml
@startuml
title Manage Activity Template Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class ActivityController << (C,#C8E6C9) controller >> {
  -activityService: ActivityService
  --
  +create
  +update
  +activate
  +findAll
}
interface ActivityService << (I,#B3E5FC) >> {
  +create
  +update
  +activate
}
class ActivityServiceImpl << (C,#FFF9C4) service >> {
  +create
  +update
  +activate
}
class ActivityTemplateRepository << (C,#FFE0B2) repository >> {
  +save
  +findByDestination
}
class ActivityRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class ActivityResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class ActivityTemplate << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
ActivityServiceImpl ..|> ActivityService
ActivityController --> ActivityService
ActivityServiceImpl --> ActivityTemplateRepository
ActivityServiceImpl ..> ActivityTemplate : persists
ActivityTemplateRepository ..> ActivityTemplate : maps
ActivityController ..> ActivityRequest : uses
ActivityServiceImpl ..> ActivityResponse : returns
@enduml
```

#### 2.76.2 Sequence Diagram

```plantuml
@startuml
title Manage Activity Template Sequence Diagram
skinparam shadowing false
actor "Admin" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "ActivityController" as Ctrl
participant "ActivityService" as Svc
participant "DestinationRepository" as Dest
participant "ActivityTemplateRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: create activity template for destination
activate UI
UI -> Ctrl: POST /api/v1/activities
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: create(request)
  activate Svc
  Svc -> Repo: find / load aggregate for Manage Activity Template
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Dest: check preconditions / collaborate
  activate Dest
  Dest --> Svc: precondition result
  deactivate Dest
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ManageActivityTemplateEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: ActivityTemplateResponse
    Ctrl --> UI: 200 ApiResponse
  else destination missing
    Svc --> Ctrl: 404 DESTINATION_NOT_FOUND
    Ctrl --> UI: error status + ProblemDetail
  else validation
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.77 Offline Field Sync

#### 2.77.1 Class Diagram

```plantuml
@startuml
title Offline Field Sync Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class OfflineSyncController << (C,#C8E6C9) controller >> {
  -offlineSyncService: OfflineSyncService
  --
  +syncOffline(OfflineSyncRequest): ApiResponse~OfflineSyncResponse~
}
class OfflineSyncService << (C,#FFF9C4) service >> {
  +sync(batch, actor)
  +applyAttendanceEvents
  +applyIncidentEvents
}
class AttendanceRecordRepository << (C,#FFE0B2) repository >> {
  +saveAll
}
class FaceVectorController << (C,#C8E6C9) controller >> {
  +listOfflineTemplates
}
class OfflineSyncRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class OfflineSyncResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class AttendanceRecord << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
OfflineSyncController --> OfflineSyncService
OfflineSyncService --> AttendanceRecordRepository
OfflineSyncService ..> AttendanceRecord : persists
AttendanceRecordRepository ..> AttendanceRecord : maps
OfflineSyncController ..> OfflineSyncRequest : uses
OfflineSyncService ..> OfflineSyncResponse : returns
@enduml
```

#### 2.77.2 Sequence Diagram

```plantuml
@startuml
title Offline Field Sync Sequence Diagram
skinparam shadowing false
actor "Guide" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "OfflineSyncController" as Ctrl
participant "OfflineSyncService" as Svc
participant "AttendanceSessionService" as Att
participant "IdempotencyStore" as Idem
participant "AttendanceRecordRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: upload offline attendance / field batch
activate UI
UI -> Ctrl: POST /api/v1/offline/sync
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: sync(batch, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Offline Field Sync
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Att: check preconditions / collaborate
  activate Att
  Att --> Svc: precondition result
  deactivate Att
  Svc -> Idem: support step
  activate Idem
  Idem --> Svc: OK / data
  deactivate Idem
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(OfflineFieldSyncEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: sync accepted counts
    Ctrl --> UI: 200 ApiResponse
  else invalid batch schema
    Svc --> Ctrl: 400 OFFLINE_SYNC_INVALID
    Ctrl --> UI: error status + ProblemDetail
  else idempotency conflict
    Svc --> Ctrl: 409 OFFLINE_SYNC_CONFLICT
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.78 Tour Closing Confirm Handover

#### 2.78.1 Class Diagram

```plantuml
@startuml
title Tour Closing Confirm Handover Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class TourClosingController << (C,#C8E6C9) controller >> {
  -tourClosingService: TourClosingService
  --
  +confirmHandover
  +returnDevices
  +generateReport
  +approveReport
  +submitFeedback
}
class TourClosingService << (C,#FFF9C4) service >> {
  +confirmHandover
  +returnDevices
  +generateReport
  +approveReport
}
class TourClosingChecklistRepository << (C,#FFE0B2) repository >> {
  +findByPlanId
  +save
}
class TourClosingRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class TourClosingResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class TourClosingChecklist << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
TourClosingController --> TourClosingService
TourClosingService --> TourClosingChecklistRepository
TourClosingService ..> TourClosingChecklist : persists
TourClosingChecklistRepository ..> TourClosingChecklist : maps
TourClosingController ..> TourClosingRequest : uses
TourClosingService ..> TourClosingResponse : returns
@enduml
```

#### 2.78.2 Sequence Diagram

```plantuml
@startuml
title Tour Closing Confirm Handover Sequence Diagram
skinparam shadowing false
actor "Tour Manager" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "TourClosingController" as Ctrl
participant "TourClosingService" as Svc
participant "TourClosingChecklistService" as Chk
participant "TourClosingChecklistRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: confirm student handover at closing
activate UI
UI -> Ctrl: POST /api/v1/tour-closing/{planId}/handover
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: confirmHandover(planId, request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Tour Closing Confirm Handover
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Chk: check preconditions / collaborate
  activate Chk
  Chk --> Svc: precondition result
  deactivate Chk
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(TourClosingConfirmHandoverEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: handover confirmed
    Ctrl --> UI: 200 ApiResponse
  else attendance incomplete
    Svc --> Ctrl: 409 TOUR_CLOSING_HANDOVER_BLOCKED
    Ctrl --> UI: error status + ProblemDetail
  else unauthorized
    Svc --> Ctrl: 403 FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.79 Acknowledge Tracking Alert

#### 2.79.1 Class Diagram

```plantuml
@startuml
title Acknowledge Tracking Alert Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class TrackingAlertController << (C,#C8E6C9) controller >> {
  -trackingAlertService: TrackingAlertService
  --
  +listAlerts
  +acknowledgeAlert
  +resolveAlert
}
class TrackingAlertService << (C,#FFF9C4) service >> {
  +acknowledge
  +resolve
  +listOpen
}
class TrackingAlertRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
  +findOpenByPlan
}
class TrackingAlertRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class TrackingAlertResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class TrackingAlert << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
TrackingAlertController --> TrackingAlertService
TrackingAlertService --> TrackingAlertRepository
TrackingAlertService ..> TrackingAlert : persists
TrackingAlertRepository ..> TrackingAlert : maps
TrackingAlertController ..> TrackingAlertRequest : uses
TrackingAlertService ..> TrackingAlertResponse : returns
@enduml
```

#### 2.79.2 Sequence Diagram

```plantuml
@startuml
title Acknowledge Tracking Alert Sequence Diagram
skinparam shadowing false
actor "Ops Lead" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "TrackingAlertController" as Ctrl
participant "TrackingAlertService" as Svc
participant "TrackingAlertRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: acknowledge open tracking alert
activate UI
UI -> Ctrl: POST /api/v1/tracking/alerts/{id}/acknowledge
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: acknowledge(alertId, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Acknowledge Tracking Alert
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(AcknowledgeTrackingAlertEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: ACKNOWLEDGED
    Ctrl --> UI: 200 ApiResponse
  else not found
    Svc --> Ctrl: 404 ALERT_NOT_FOUND
    Ctrl --> UI: error status + ProblemDetail
  else already resolved
    Svc --> Ctrl: 409 ALERT_INVALID_STATE
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.80 Send Field SOS

#### 2.80.1 Class Diagram

```plantuml
@startuml
title Send Field SOS Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class TrackingIncidentController << (C,#C8E6C9) controller >> {
  -trackingIncidentService: TrackingIncidentService
  --
  +sendSos(SosRequest): ApiResponse~IncidentResponse~
}
class TrackingIncidentService << (C,#FFF9C4) service >> {
  +sendSos(request, actor)
  +attachTrackerSnapshot
}
class IncidentReportRepository << (C,#FFE0B2) repository >> {
  +save
}
class NotificationService << (C,#FFF9C4) service >> {
  +notifyOpsEscalation
}
class TrackingIncidentRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class TrackingIncidentResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class IncidentReport << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
TrackingIncidentController --> TrackingIncidentService
TrackingIncidentService --> IncidentReportRepository
TrackingIncidentService ..> IncidentReport : persists
IncidentReportRepository ..> IncidentReport : maps
TrackingIncidentController ..> TrackingIncidentRequest : uses
TrackingIncidentService ..> TrackingIncidentResponse : returns
@enduml
```

#### 2.80.2 Sequence Diagram

```plantuml
@startuml
title Send Field SOS Sequence Diagram
skinparam shadowing false
actor "Guide" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "TrackingIncidentController" as Ctrl
participant "TrackingIncidentService" as Svc
participant "TrackingSnapshotService" as Snap
participant "IncidentService" as Inc
participant "IncidentReportRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: press SOS on field app
activate UI
UI -> Ctrl: POST /api/v1/tracking/incidents/sos
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: sendSos(request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Send Field SOS
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Snap: check preconditions / collaborate
  activate Snap
  Snap --> Svc: precondition result
  deactivate Snap
  Svc -> Inc: support step
  activate Inc
  Inc --> Svc: OK / data
  deactivate Inc
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(SendFieldSOSEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: SOS incident created
    Ctrl --> UI: 200 ApiResponse
  else plan not IN_PROGRESS
    Svc --> Ctrl: 409 SOS_PRECONDITION_FAILED
    Ctrl --> UI: error status + ProblemDetail
  else unauthorized guide
    Svc --> Ctrl: 403 FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.81 Create Staff Account

#### 2.81.1 Class Diagram

```plantuml
@startuml
title Create Staff Account Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AccountAdminController << (C,#C8E6C9) controller >> {
  -accountAdminService: AccountAdminService
  --
  +createStaffAccount
  +lockAccount
  +unlockAccount
  +changeRole
}
class AccountAdminService << (C,#FFF9C4) service >> {
  +createStaff
  +lock
  +changeRole
}
class AccountRepository << (C,#FFE0B2) repository >> {
  +save
  +findByEmail
}
class RoleRepository << (C,#FFE0B2) repository >> {
  +findByCode
}
class AccountAdminRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AccountAdminResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class Account << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AccountAdminController --> AccountAdminService
AccountAdminService --> AccountRepository
AccountAdminService --> RoleRepository
AccountAdminService ..> Account : persists
AccountRepository ..> Account : maps
AccountAdminController ..> AccountAdminRequest : uses
AccountAdminService ..> AccountAdminResponse : returns
@enduml
```

#### 2.81.2 Sequence Diagram

```plantuml
@startuml
title Create Staff Account Sequence Diagram
skinparam shadowing false
actor "Admin" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "AccountAdminController" as Ctrl
participant "AccountAdminService" as Svc
participant "PasswordEncoder" as Enc
participant "RoleRepository" as Role
participant "AccountRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: provision staff account with role
activate UI
UI -> Ctrl: POST /api/v1/admin/accounts/staff
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: createStaff(request, admin)
  activate Svc
  Svc -> Repo: find / load aggregate for Create Staff Account
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Enc: check preconditions / collaborate
  activate Enc
  Enc --> Svc: precondition result
  deactivate Enc
  Svc -> Role: support step
  activate Role
  Role --> Svc: OK / data
  deactivate Role
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(CreateStaffAccountEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: staff Account created
    Ctrl --> UI: 200 ApiResponse
  else email exists
    Svc --> Ctrl: 409 ACCOUNT_EMAIL_EXISTS
    Ctrl --> UI: error status + ProblemDetail
  else role invalid
    Svc --> Ctrl: 400 ROLE_INVALID
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.82 Update Role Permissions

#### 2.82.1 Class Diagram

```plantuml
@startuml
title Update Role Permissions Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AdminManagementController << (C,#C8E6C9) controller >> {
  -adminManagementService: AdminManagementService
  --
  +updateRolePermissions
  +updateSystemPolicy
  +updateRetentionPolicy
  +revokeSession
}
class AdminManagementService << (C,#FFF9C4) service >> {
  +updateRolePermissions
  +updateSystemPolicy
  +revokeSession
}
class RoleRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class SystemPolicyRepository << (C,#FFE0B2) repository >> {
  +save
}
class AdminManagementRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AdminManagementResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class Role << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AdminManagementController --> AdminManagementService
AdminManagementService --> RoleRepository
AdminManagementService --> SystemPolicyRepository
AdminManagementService ..> Role : persists
RoleRepository ..> Role : maps
AdminManagementController ..> AdminManagementRequest : uses
AdminManagementService ..> AdminManagementResponse : returns
@enduml
```

#### 2.82.2 Sequence Diagram

```plantuml
@startuml
title Update Role Permissions Sequence Diagram
skinparam shadowing false
actor "Admin" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "AdminManagementController" as Ctrl
participant "AdminManagementService" as Svc
participant "AuditLogService" as Audit
participant "RoleRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: edit RBAC permissions JSON for role
activate UI
UI -> Ctrl: PUT /api/v1/admin/roles/{id}/permissions
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: updateRolePermissions(roleId, permissions, admin)
  activate Svc
  Svc -> Repo: find / load aggregate for Update Role Permissions
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Audit: check preconditions / collaborate
  activate Audit
  Audit --> Svc: precondition result
  deactivate Audit
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(UpdateRolePermissionsEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: permissions saved
    Ctrl --> UI: 200 ApiResponse
  else system role locked
    Svc --> Ctrl: 409 ROLE_PERMISSIONS_LOCKED
    Ctrl --> UI: error status + ProblemDetail
  else role not found
    Svc --> Ctrl: 404 ROLE_NOT_FOUND
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.83 Parent Current Tour Dashboard

#### 2.83.1 Class Diagram

```plantuml
@startuml
title Parent Current Tour Dashboard Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class ParentChildController << (C,#C8E6C9) controller >> {
  -parentTourDashboardService: ParentTourDashboardService
  --
  +getCurrentTour
  +getTourHistory
  +getApprovedMedia
  +submitTripConsents
  +submitFaceSample
  +uploadFaceSample
  +authorizeFaceAttendance
}
class ParentTourDashboardService << (C,#FFF9C4) service >> {
  +currentTour(parentId)
  +tourHistory
  +approvedMedia
}
class ParentLinkRepository << (C,#FFE0B2) repository >> {
  +findByParentProfile
}
class OperationPlanRepository << (C,#FFE0B2) repository >> {
  +findActiveForStudent
}
class ParentTourDashboardRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class ParentTourDashboardResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class ParentLink << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
ParentChildController --> ParentTourDashboardService
ParentTourDashboardService --> ParentLinkRepository
ParentTourDashboardService --> OperationPlanRepository
ParentTourDashboardService ..> ParentLink : persists
ParentLinkRepository ..> ParentLink : maps
ParentChildController ..> ParentTourDashboardRequest : uses
ParentTourDashboardService ..> ParentTourDashboardResponse : returns
@enduml
```

#### 2.83.2 Sequence Diagram

```plantuml
@startuml
title Parent Current Tour Dashboard Sequence Diagram
skinparam shadowing false
actor "Parent" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "ParentChildController" as Ctrl
participant "ParentTourDashboardService" as Svc
participant "ParentLinkRepository" as Link
participant "OperationPlanRepository" as Plan
participant "ParentLinkRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: open parent current tour screen
activate UI
UI -> Ctrl: GET /api/v1/parent/children/current-tour
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: currentTour(parentProfileId)
  activate Svc
  Svc -> Repo: find / load aggregate for Parent Current Tour Dashboard
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Link: check preconditions / collaborate
  activate Link
  Link --> Svc: precondition result
  deactivate Link
  Svc -> Plan: support step
  activate Plan
  Plan --> Svc: OK / data
  deactivate Plan
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ParentCurrentTourDashboardEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: ParentCurrentTourResponse
    Ctrl --> UI: 200 ApiResponse
  else no linked child
    Svc --> Ctrl: 404 PARENT_CHILD_NOT_LINKED
    Ctrl --> UI: error status + ProblemDetail
  else no active tour
    Svc --> Ctrl: 404 PARENT_NO_ACTIVE_TOUR
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.84 Verify Operation Plan Insurance

#### 2.84.1 Class Diagram

```plantuml
@startuml
title Verify Operation Plan Insurance Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class OperationPlanInsuranceController << (C,#C8E6C9) controller >> {
  -operationPlanInsuranceService: OperationPlanInsuranceService
  --
  +upload
  +verify
  +getInsurance
}
interface OperationPlanInsuranceService << (I,#B3E5FC) >> {
  +upload
  +verify
}
class OperationPlanInsuranceServiceImpl << (C,#FFF9C4) service >> {
  +upload
  +verify
}
class OperationPlanRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class OperationPlanInsuranceRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class OperationPlanInsuranceResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class OperationPlan << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
OperationPlanInsuranceServiceImpl ..|> OperationPlanInsuranceService
OperationPlanInsuranceController --> OperationPlanInsuranceService
OperationPlanInsuranceServiceImpl --> OperationPlanRepository
OperationPlanInsuranceServiceImpl ..> OperationPlan : persists
OperationPlanRepository ..> OperationPlan : maps
OperationPlanInsuranceController ..> OperationPlanInsuranceRequest : uses
OperationPlanInsuranceServiceImpl ..> OperationPlanInsuranceResponse : returns
@enduml
```

#### 2.84.2 Sequence Diagram

```plantuml
@startuml
title Verify Operation Plan Insurance Sequence Diagram
skinparam shadowing false
actor "Tour Manager" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "OperationPlanInsuranceController" as Ctrl
participant "OperationPlanInsuranceService" as Svc
participant "OperationPlanRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: verify uploaded insurance document
activate UI
UI -> Ctrl: POST /api/v1/operation-plans/{id}/insurance/verify
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: verify(planId, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Verify Operation Plan Insurance
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(VerifyOperationPlanInsuranceEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: insurance verified
    Ctrl --> UI: 200 ApiResponse
  else file missing
    Svc --> Ctrl: 409 INSURANCE_MISSING
    Ctrl --> UI: error status + ProblemDetail
  else already verified
    Svc --> Ctrl: 409 INSURANCE_ALREADY_VERIFIED
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.85 Lock Operation Plan Roster

#### 2.85.1 Class Diagram

```plantuml
@startuml
title Lock Operation Plan Roster Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class OperationPlanController << (C,#C8E6C9) controller >> {
  -operationPlanService: OperationPlanService
  --
  +findAll(): ResponseEntity~ApiResponse~List~OperationPlanResponse~~~
  +findById(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +claim(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +submitForReview(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +review(UUID id, ReviewDecisionRequest): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +readyCheck(UUID id): ResponseEntity~ApiResponse~ReadyCheckResponse~~
  +lock(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +start(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +complete(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +confirmRoster(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +lockRoster(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +assignStudentVehicle(...): ResponseEntity~ApiResponse~?~~
  +assignAccompanyingVehicle(...): ResponseEntity~ApiResponse~?~~
  +uploadInsurance(...): ResponseEntity~ApiResponse~?~~
  +managePrepTasks(...): ResponseEntity~ApiResponse~?~~
}
interface OperationPlanService << (I,#B3E5FC) >> {
  +lockRoster(planId, actor, request)
}
class OperationPlanServiceImpl << (C,#FFF9C4) service >> {
  +lockRoster
}
class OperationPlanStateMachine << (C,#F5F5F5) component >> {
  +recordRosterLock
}
class OperationPlanRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class OperationPlanRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class OperationPlanResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class OperationPlan << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
OperationPlanServiceImpl ..|> OperationPlanService
OperationPlanController --> OperationPlanService
OperationPlanServiceImpl --> OperationPlanRepository
OperationPlanServiceImpl --> OperationPlanStateMachine
OperationPlanServiceImpl ..> OperationPlan : persists
OperationPlanRepository ..> OperationPlan : maps
OperationPlanController ..> OperationPlanRequest : uses
OperationPlanServiceImpl ..> OperationPlanResponse : returns
@enduml
```

#### 2.85.2 Sequence Diagram

```plantuml
@startuml
title Lock Operation Plan Roster Sequence Diagram
skinparam shadowing false
actor "Ops Lead" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "OperationPlanController" as Ctrl
participant "OperationPlanService" as Svc
participant "OperationPlanStateMachine" as SM
participant "BookingRosterStudentRepository" as Roster
participant "OperationPlanRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: lock roster after school confirmation
activate UI
UI -> Ctrl: POST /api/v1/operation-plans/{id}/lock-roster
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: lockRoster(planId, actor, request)
  activate Svc
  Svc -> Repo: find / load aggregate for Lock Operation Plan Roster
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> SM: check preconditions / collaborate
  activate SM
  SM --> Svc: precondition result
  deactivate SM
  Svc -> Roster: support step
  activate Roster
  Roster --> Svc: OK / data
  deactivate Roster
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(LockOperationPlanRosterEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: rosterLockedAt set
    Ctrl --> UI: 200 ApiResponse
  else empty roster
    Svc --> Ctrl: 409 OPPLAN_ROSTER_EMPTY
    Ctrl --> UI: error status + ProblemDetail
  else school not confirmed / phone attestation required
    Svc --> Ctrl: 409 OPPLAN_ROSTER_NOT_CONFIRMED
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.86 Register GPS Tracking Device

#### 2.86.1 Class Diagram

```plantuml
@startuml
title Register GPS Tracking Device Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class TrackerController << (C,#C8E6C9) controller >> {
  -trackerService: TrackerService
  --
  +register
  +findAll
  +activate
  +deactivate
}
class TrackingDeviceAdminController << (C,#C8E6C9) controller >> {
  +registerDevice
  +revokeCredential
}
interface TrackerService << (I,#B3E5FC) >> {
  +register
  +activate
}
class TrackerServiceImpl << (C,#FFF9C4) service >> {
  +register
  +activate
}
class GpsDeviceRepository << (C,#FFE0B2) repository >> {
  +save
  +findByImei
}
class DeviceRegistryService << (C,#FFF9C4) service >> {
  +provisionCredential
}
class TrackerRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class TrackerResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class GpsDevice << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
TrackerServiceImpl ..|> TrackerService
TrackerController --> TrackerService
TrackerServiceImpl --> GpsDeviceRepository
TrackerServiceImpl ..> GpsDevice : persists
GpsDeviceRepository ..> GpsDevice : maps
TrackerController ..> TrackerRequest : uses
TrackerServiceImpl ..> TrackerResponse : returns
TrackingDeviceAdminController --> DeviceRegistryService
@enduml
```

#### 2.86.2 Sequence Diagram

```plantuml
@startuml
title Register GPS Tracking Device Sequence Diagram
skinparam shadowing false
actor "Admin" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "TrackerController" as Ctrl
participant "TrackerService" as Svc
participant "DeviceRegistryService" as Reg
participant "GpsDeviceRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: register GPS device into inventory
activate UI
UI -> Ctrl: POST /api/v1/trackers
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: register(request, admin)
  activate Svc
  Svc -> Repo: find / load aggregate for Register GPS Tracking Device
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Reg: check preconditions / collaborate
  activate Reg
  Reg --> Svc: precondition result
  deactivate Reg
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(RegisterGPSTrackingDeviceEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: GpsDevice AVAILABLE
    Ctrl --> UI: 200 ApiResponse
  else IMEI duplicate
    Svc --> Ctrl: 409 DEVICE_IMEI_EXISTS
    Ctrl --> UI: error status + ProblemDetail
  else validation
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.87 Manage Transport Provider

#### 2.87.1 Class Diagram

```plantuml
@startuml
title Manage Transport Provider Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class TransportProviderController << (C,#C8E6C9) controller >> {
  -transportProviderService: TransportProviderService
  --
  +create
  +update
  +activate
  +findAll
}
interface TransportProviderService << (I,#B3E5FC) >> {
  +create
  +update
  +activate
}
class TransportProviderServiceImpl << (C,#FFF9C4) service >> {
  +create
  +update
  +activate
}
class TransportProviderRepository << (C,#FFE0B2) repository >> {
  +save
  +findAll
}
class TransportProviderRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class TransportProviderResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class TransportProvider << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
TransportProviderServiceImpl ..|> TransportProviderService
TransportProviderController --> TransportProviderService
TransportProviderServiceImpl --> TransportProviderRepository
TransportProviderServiceImpl ..> TransportProvider : persists
TransportProviderRepository ..> TransportProvider : maps
TransportProviderController ..> TransportProviderRequest : uses
TransportProviderServiceImpl ..> TransportProviderResponse : returns
@enduml
```

#### 2.87.2 Sequence Diagram

```plantuml
@startuml
title Manage Transport Provider Sequence Diagram
skinparam shadowing false
actor "Admin" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "TransportProviderController" as Ctrl
participant "TransportProviderService" as Svc
participant "TransportProviderRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: create transport provider
activate UI
UI -> Ctrl: POST /api/v1/transport-providers
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: create(request)
  activate Svc
  Svc -> Repo: find / load aggregate for Manage Transport Provider
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ManageTransportProviderEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: TransportProviderResponse
    Ctrl --> UI: 200 ApiResponse
  else validation
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  else duplicate tax code
    Svc --> Ctrl: 409 PROVIDER_CONFLICT
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.88 Manage Vehicle Fleet

#### 2.88.1 Class Diagram

```plantuml
@startuml
title Manage Vehicle Fleet Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class VehicleController << (C,#C8E6C9) controller >> {
  -vehicleService: VehicleService
  --
  +create
  +update
  +activate
  +findAll
}
interface VehicleService << (I,#B3E5FC) >> {
  +create
  +update
  +activate
}
class VehicleServiceImpl << (C,#FFF9C4) service >> {
  +create
  +update
  +activate
}
class VehicleRepository << (C,#FFE0B2) repository >> {
  +save
  +findByProvider
}
class VehicleRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class VehicleResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class Vehicle << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
VehicleServiceImpl ..|> VehicleService
VehicleController --> VehicleService
VehicleServiceImpl --> VehicleRepository
VehicleServiceImpl ..> Vehicle : persists
VehicleRepository ..> Vehicle : maps
VehicleController ..> VehicleRequest : uses
VehicleServiceImpl ..> VehicleResponse : returns
@enduml
```

#### 2.88.2 Sequence Diagram

```plantuml
@startuml
title Manage Vehicle Fleet Sequence Diagram
skinparam shadowing false
actor "Admin" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "VehicleController" as Ctrl
participant "VehicleService" as Svc
participant "TransportProviderRepository" as Prov
participant "VehicleRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: register vehicle under provider
activate UI
UI -> Ctrl: POST /api/v1/vehicles
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: create(request)
  activate Svc
  Svc -> Repo: find / load aggregate for Manage Vehicle Fleet
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Prov: check preconditions / collaborate
  activate Prov
  Prov --> Svc: precondition result
  deactivate Prov
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ManageVehicleFleetEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: VehicleResponse
    Ctrl --> UI: 200 ApiResponse
  else provider missing
    Svc --> Ctrl: 404 PROVIDER_NOT_FOUND
    Ctrl --> UI: error status + ProblemDetail
  else plate duplicate
    Svc --> Ctrl: 409 VEHICLE_PLATE_EXISTS
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.89 Register Tour Guide

#### 2.89.1 Class Diagram

```plantuml
@startuml
title Register Tour Guide Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class TourGuideController << (C,#C8E6C9) controller >> {
  -tourGuideService: TourGuideService
  --
  +register
  +quickAdd
  +activate
  +deactivate
  +findAll
}
interface TourGuideService << (I,#B3E5FC) >> {
  +register
  +quickAdd
  +activate
}
class TourGuideServiceImpl << (C,#FFF9C4) service >> {
  +register
  +quickAdd
  +activate
}
class UserProfileRepository << (C,#FFE0B2) repository >> {
  +save
  +findByGuideCode
}
class TourGuideRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class TourGuideResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class UserProfile << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
TourGuideServiceImpl ..|> TourGuideService
TourGuideController --> TourGuideService
TourGuideServiceImpl --> UserProfileRepository
TourGuideServiceImpl ..> UserProfile : persists
UserProfileRepository ..> UserProfile : maps
TourGuideController ..> TourGuideRequest : uses
TourGuideServiceImpl ..> TourGuideResponse : returns
@enduml
```

#### 2.89.2 Sequence Diagram

```plantuml
@startuml
title Register Tour Guide Sequence Diagram
skinparam shadowing false
actor "Admin" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "TourGuideController" as Ctrl
participant "TourGuideService" as Svc
participant "UserProfileRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: register tour guide profile
activate UI
UI -> Ctrl: POST /api/v1/tour-guides
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: register(request, admin)
  activate Svc
  Svc -> Repo: find / load aggregate for Register Tour Guide
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(RegisterTourGuideEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: TourGuide profile created
    Ctrl --> UI: 200 ApiResponse
  else guide code duplicate
    Svc --> Ctrl: 409 GUIDE_CODE_EXISTS
    Ctrl --> UI: error status + ProblemDetail
  else validation
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.90 Manage Managed School

#### 2.90.1 Class Diagram

```plantuml
@startuml
title Manage Managed School Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class ManagedSchoolController << (C,#C8E6C9) controller >> {
  -managedSchoolService: ManagedSchoolService
  --
  +create
  +update
  +search
  +findById
}
class ManagedSchoolService << (C,#FFF9C4) service >> {
  +create
  +update
  +search
}
class SchoolRepository << (C,#FFE0B2) repository >> {
  +save
  +findById
  +search
}
class ManagedSchoolRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class ManagedSchoolResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class School << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
ManagedSchoolController --> ManagedSchoolService
ManagedSchoolService --> SchoolRepository
ManagedSchoolService ..> School : persists
SchoolRepository ..> School : maps
ManagedSchoolController ..> ManagedSchoolRequest : uses
ManagedSchoolService ..> ManagedSchoolResponse : returns
@enduml
```

#### 2.90.2 Sequence Diagram

```plantuml
@startuml
title Manage Managed School Sequence Diagram
skinparam shadowing false
actor "Admin" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "ManagedSchoolController" as Ctrl
participant "ManagedSchoolService" as Svc
participant "SchoolRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: create managed school master record
activate UI
UI -> Ctrl: POST /api/v1/admin/managed-schools
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: create(request, admin)
  activate Svc
  Svc -> Repo: find / load aggregate for Manage Managed School
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ManageManagedSchoolEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: School created
    Ctrl --> UI: 200 ApiResponse
  else duplicate school
    Svc --> Ctrl: 409 SCHOOL_EXISTS
    Ctrl --> UI: error status + ProblemDetail
  else validation
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.91 Confirm Contract Amounts

#### 2.91.1 Class Diagram

```plantuml
@startuml
title Confirm Contract Amounts Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class ContractController << (C,#C8E6C9) controller >> {
  -contractService: ContractService
  --
  +create(CreateContractRequest): ResponseEntity~ApiResponse~ContractResponse~~
  +findById(UUID id): ResponseEntity~ApiResponse~ContractResponse~~
  +findByBooking(UUID bookingId): ResponseEntity~ApiResponse~ContractResponse~~
  +uploadSigned(UUID id, MultipartFile file): ResponseEntity~ApiResponse~ContractResponse~~
  +extractAmounts(UUID id): ResponseEntity~ApiResponse~ContractResponse~~
  +review(UUID id, ReviewContractRequest): ResponseEntity~ApiResponse~ContractResponse~~
  +finalize(UUID id): ResponseEntity~ApiResponse~ContractResponse~~
}
interface ContractService << (I,#B3E5FC) >> {
  +confirmAmounts
  +submitReview
  +export
}
class ContractServiceImpl << (C,#FFF9C4) service >> {
  +confirmAmounts
  +submitReview
}
class ContractRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class ContractRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class ContractResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class Contract << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
ContractServiceImpl ..|> ContractService
ContractController --> ContractService
ContractServiceImpl --> ContractRepository
ContractServiceImpl ..> Contract : persists
ContractRepository ..> Contract : maps
ContractController ..> ContractRequest : uses
ContractServiceImpl ..> ContractResponse : returns
@enduml
```

#### 2.91.2 Sequence Diagram

```plantuml
@startuml
title Confirm Contract Amounts Sequence Diagram
skinparam shadowing false
actor "Sales Staff" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "ContractController" as Ctrl
participant "ContractService" as Svc
participant "ContractRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: confirm OCR/proposal commercial amounts
activate UI
UI -> Ctrl: POST /api/v1/contracts/{id}/confirm-amounts
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: confirmAmounts(id, amounts, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Confirm Contract Amounts
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ConfirmContractAmountsEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: confirmed amounts saved
    Ctrl --> UI: 200 ApiResponse
  else contract wrong state
    Svc --> Ctrl: 409 CONTRACT_INVALID_STATE
    Ctrl --> UI: error status + ProblemDetail
  else amounts incomplete
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.92 Submit Contract for Review

#### 2.92.1 Class Diagram

```plantuml
@startuml
title Submit Contract for Review Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class ContractController << (C,#C8E6C9) controller >> {
  -contractService: ContractService
  --
  +create(CreateContractRequest): ResponseEntity~ApiResponse~ContractResponse~~
  +findById(UUID id): ResponseEntity~ApiResponse~ContractResponse~~
  +findByBooking(UUID bookingId): ResponseEntity~ApiResponse~ContractResponse~~
  +uploadSigned(UUID id, MultipartFile file): ResponseEntity~ApiResponse~ContractResponse~~
  +extractAmounts(UUID id): ResponseEntity~ApiResponse~ContractResponse~~
  +review(UUID id, ReviewContractRequest): ResponseEntity~ApiResponse~ContractResponse~~
  +finalize(UUID id): ResponseEntity~ApiResponse~ContractResponse~~
}
interface ContractService << (I,#B3E5FC) >> {
  +submitReview
}
class ContractServiceImpl << (C,#FFF9C4) service >> {
  +submitReview
}
class ContractRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class ContractRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class ContractResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class Contract << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
ContractServiceImpl ..|> ContractService
ContractController --> ContractService
ContractServiceImpl --> ContractRepository
ContractServiceImpl ..> Contract : persists
ContractRepository ..> Contract : maps
ContractController ..> ContractRequest : uses
ContractServiceImpl ..> ContractResponse : returns
@enduml
```

#### 2.92.2 Sequence Diagram

```plantuml
@startuml
title Submit Contract for Review Sequence Diagram
skinparam shadowing false
actor "Sales Staff" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "ContractController" as Ctrl
participant "ContractService" as Svc
participant "ContractStateMachine" as SM
participant "ContractRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: submit signed contract for TM review
activate UI
UI -> Ctrl: POST /api/v1/contracts/{id}/submit-review
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: submitReview(id, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Submit Contract for Review
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> SM: check preconditions / collaborate
  activate SM
  SM --> Svc: precondition result
  deactivate SM
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(SubmitContractforReviewEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: IN_REVIEW
    Ctrl --> UI: 200 ApiResponse
  else amounts not confirmed
    Svc --> Ctrl: 409 CONTRACT_AMOUNTS_REQUIRED
    Ctrl --> UI: error status + ProblemDetail
  else signed file missing
    Svc --> Ctrl: 409 CONTRACT_SIGNED_MISSING
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.93 Record School Booking Rejection

#### 2.93.1 Class Diagram

```plantuml
@startuml
title Record School Booking Rejection Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class BookingController << (C,#C8E6C9) controller >> {
  -bookingService: BookingService
  --
  +create(CreateBookingRequest): ResponseEntity~ApiResponse~BookingResponse~~
  +findAll(): ResponseEntity~ApiResponse~List~BookingResponse~~~
  +findById(UUID id): ResponseEntity~ApiResponse~BookingResponse~~
  +findHistory(UUID id): ResponseEntity~ApiResponse~List~BookingStatusHistoryResponse~~~
  +claim(UUID id): ResponseEntity~ApiResponse~BookingResponse~~
  +decline(UUID id, DeclineBookingRequest): ResponseEntity~ApiResponse~BookingResponse~~
  +recordRejection(UUID id, RejectBookingRequest): ResponseEntity~ApiResponse~BookingResponse~~
  +cancel(UUID id, CancelBookingRequest): ResponseEntity~ApiResponse~BookingResponse~~
}
interface BookingService << (I,#B3E5FC) >> {
  +recordRejection
}
class BookingServiceImpl << (C,#FFF9C4) service >> {
  +recordRejection
}
class BookingStateMachine << (C,#F5F5F5) component >> {
  +transition
}
class BookingRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class BookingRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class BookingResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class Booking << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
BookingServiceImpl ..|> BookingService
BookingController --> BookingService
BookingServiceImpl --> BookingRepository
BookingServiceImpl --> BookingStateMachine
BookingServiceImpl ..> Booking : persists
BookingRepository ..> Booking : maps
BookingController ..> BookingRequest : uses
BookingServiceImpl ..> BookingResponse : returns
@enduml
```

#### 2.93.2 Sequence Diagram

```plantuml
@startuml
title Record School Booking Rejection Sequence Diagram
skinparam shadowing false
actor "School Representative" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "BookingController" as Ctrl
participant "BookingService" as Svc
participant "BookingStateMachine" as SM
participant "BookingRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: school records rejection of booking/proposal
activate UI
UI -> Ctrl: POST /api/v1/bookings/{id}/record-rejection
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: recordRejection(id, request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Record School Booking Rejection
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> SM: check preconditions / collaborate
  activate SM
  SM --> Svc: precondition result
  deactivate SM
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(RecordSchoolBookingRejectionEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: booking REJECTED
    Ctrl --> UI: 200 ApiResponse
  else not school actor
    Svc --> Ctrl: 403 FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  else invalid status
    Svc --> Ctrl: 409 BOOKING_INVALID_STATE
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.94 Record Staff Authorization

#### 2.94.1 Class Diagram

```plantuml
@startuml
title Record Staff Authorization Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AuthorizationRecordController << (C,#C8E6C9) controller >> {
  -authorizationRecordService: AuthorizationRecordService
  --
  +recordByStaff
  +recordBySchool
  +listByPlan
}
class AuthorizationRecordService << (C,#FFF9C4) service >> {
  +recordByStaff
  +recordBySchool
}
class AuthorizationRecordRepository << (C,#FFE0B2) repository >> {
  +save
  +findByPlanAndStudent
}
class AuthorizationRecordRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AuthorizationRecordResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class AuthorizationRecord << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AuthorizationRecordController --> AuthorizationRecordService
AuthorizationRecordService --> AuthorizationRecordRepository
AuthorizationRecordService ..> AuthorizationRecord : persists
AuthorizationRecordRepository ..> AuthorizationRecord : maps
AuthorizationRecordController ..> AuthorizationRecordRequest : uses
AuthorizationRecordService ..> AuthorizationRecordResponse : returns
@enduml
```

#### 2.94.2 Sequence Diagram

```plantuml
@startuml
title Record Staff Authorization Sequence Diagram
skinparam shadowing false
actor "Ops Lead" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "AuthorizationRecordController" as Ctrl
participant "AuthorizationRecordService" as Svc
participant "AuthorizationRecordRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: staff records paper/phone authorization for student scope
activate UI
UI -> Ctrl: POST /api/v1/authorization-records/staff
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: recordByStaff(request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Record Staff Authorization
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(RecordStaffAuthorizationEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: AuthorizationRecord created
    Ctrl --> UI: 200 ApiResponse
  else student not on roster
    Svc --> Ctrl: 404 STUDENT_NOT_ON_ROSTER
    Ctrl --> UI: error status + ProblemDetail
  else scope invalid
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.95 Parent Submit Trip Consents

#### 2.95.1 Class Diagram

```plantuml
@startuml
title Parent Submit Trip Consents Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class ParentChildController << (C,#C8E6C9) controller >> {
  -parentConsentService: ParentConsentService
  --
  +submitTripConsents
  +authorizeFaceAttendance
}
class ParentConsentService << (C,#FFF9C4) service >> {
  +submitTripConsents
  +authorizeFaceAttendance
}
class AuthorizationRecordRepository << (C,#FFE0B2) repository >> {
  +save
}
class ParentLinkRepository << (C,#FFE0B2) repository >> {
  +findByParentAndStudent
}
class ParentConsentRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class ParentConsentResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class AuthorizationRecord << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
ParentChildController --> ParentConsentService
ParentConsentService --> AuthorizationRecordRepository
ParentConsentService --> ParentLinkRepository
ParentConsentService ..> AuthorizationRecord : persists
AuthorizationRecordRepository ..> AuthorizationRecord : maps
ParentChildController ..> ParentConsentRequest : uses
ParentConsentService ..> ParentConsentResponse : returns
@enduml
```

#### 2.95.2 Sequence Diagram

```plantuml
@startuml
title Parent Submit Trip Consents Sequence Diagram
skinparam shadowing false
actor "Parent" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "ParentChildController" as Ctrl
participant "ParentConsentService" as Svc
participant "ParentLinkRepository" as Link
participant "AuthorizationRecordRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: parent submits trip consent scopes in-app
activate UI
UI -> Ctrl: POST /api/v1/parent/trip-consents
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: submitTripConsents(request, parent)
  activate Svc
  Svc -> Repo: find / load aggregate for Parent Submit Trip Consents
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Link: check preconditions / collaborate
  activate Link
  Link --> Svc: precondition result
  deactivate Link
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ParentSubmitTripConsentsEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: scopes GRANTED/DENIED
    Ctrl --> UI: 200 ApiResponse
  else child not linked
    Svc --> Ctrl: 403 PARENT_CHILD_NOT_LINKED
    Ctrl --> UI: error status + ProblemDetail
  else tour not eligible
    Svc --> Ctrl: 409 CONSENT_PRECONDITION_FAILED
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.96 Parent Enroll Linked Student Face

#### 2.96.1 Class Diagram

```plantuml
@startuml
title Parent Enroll Linked Student Face Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class ParentChildController << (C,#C8E6C9) controller >> {
  -parentChildService: ParentChildService
  --
  +submitFaceSample
  +uploadFaceSample
}
class ParentChildService << (C,#FFF9C4) service >> {
  -faceVectorService: FaceVectorService
  --
  +submitFaceSample
  +uploadFaceSample
}
class FaceVectorService << (C,#FFF9C4) service >> {
  +enroll
  +uploadEnrollmentImage
}
class InsightFaceClient << (C,#B2EBF2) integration >> {
  +embed
}
class FaceEmbeddingRepository << (C,#FFE0B2) repository >> {
  +save
  +findActiveByStudent
}
class ParentFaceSampleRequest << (C,#E1BEE7) dto >> {
  +imageUrl
  +capturedAt
}
class ParentFaceSampleResponse << (C,#E1BEE7) dto >> {
  +submissionId
  +studentId
  +rosterStudentId
  +embeddingId
  +status
}
class FaceEmbedding << (C,#BBDEFB) entity >> {
  +id
  +studentId
  +status
  +provider
  +model
}
ParentChildController --> ParentChildService
ParentChildService --> FaceVectorService
FaceVectorService --> InsightFaceClient
FaceVectorService --> FaceEmbeddingRepository
FaceEmbeddingRepository ..> FaceEmbedding : maps
ParentChildController ..> ParentFaceSampleRequest : uses
ParentChildService ..> ParentFaceSampleResponse : returns
@enduml
```

#### 2.96.2 Sequence Diagram

```plantuml
@startuml
title Parent Enroll Linked Student Face Sequence Diagram
skinparam shadowing false
actor "Parent" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "ParentChildController" as Ctrl
participant "ParentChildService" as Svc
participant "FaceVectorService" as FaceSvc
participant "InsightFaceClient" as Face
participant "MediaStorageService" as S3
participant "FaceEmbeddingRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: open ParentFaceEnroll for linked child
activate UI
UI -> Ctrl: POST /api/v1/parents/children/{studentId}/face/samples/upload
activate Ctrl
Ctrl -> Sec: authenticate Parent JWT
activate Sec
alt JWT valid and Parent role
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Svc: uploadFaceSample(parentId, studentId, file)
  activate Svc
  Svc -> Svc: assertActiveTripLink(parentId, studentId)
  alt active ParentTripLink exists
    Svc -> FaceSvc: uploadEnrollmentImage(studentId, file)
    activate FaceSvc
    FaceSvc -> S3: putObject(face sample)
    activate S3
    S3 --> FaceSvc: imageUrl + documentMetadataId
    deactivate S3
    FaceSvc --> Svc: FaceImageUploadResponse
    deactivate FaceSvc
    Svc -> FaceSvc: enroll(parentId, FaceEnrollmentRequest)
    activate FaceSvc
    FaceSvc -> Face: embed(image / on-device vector)
    activate Face
    alt embedding quality OK
      Face --> FaceSvc: embedding
      deactivate Face
      FaceSvc -> Repo: save(FaceEmbedding ACTIVE)
      activate Repo
      Repo -> DB: INSERT face_embedding / face_enrollment_capture
      DB --> Repo: ok
      Repo --> FaceSvc: FaceEmbedding
      deactivate Repo
      FaceSvc --> Svc: FaceEnrollmentResponse
      deactivate FaceSvc
      Svc -> DB: INSERT face_sample_submissions(status=ENROLLING)
      Svc -> Events: publish(FACE_ENROLLMENT_SAVED)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc --> Ctrl: ParentFaceSampleResponse
      Ctrl --> UI: 200 ApiResponse
    else embedding quality too low
      Face --> FaceSvc: FACE_QUALITY_LOW
      deactivate Face
      FaceSvc --> Svc: 422 FACE_QUALITY_LOW
      deactivate FaceSvc
      Svc --> Ctrl: 422 FACE_QUALITY_LOW
      Ctrl --> UI: error status + ProblemDetail
    end
  else no active trip link
    Svc --> Ctrl: 403 PARENT_TRIP_LINK_REQUIRED
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: show enroll success / retry guidance
deactivate UI
@enduml
```


### 2.97 Tour Closing Return Devices

#### 2.97.1 Class Diagram

```plantuml
@startuml
title Tour Closing Return Devices Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class TourClosingController << (C,#C8E6C9) controller >> {
  -tourClosingService: TourClosingService
  --
  +returnDevices
  +inspectDevices
}
class TourClosingService << (C,#FFF9C4) service >> {
  +returnDevices
  +inspectDevices
}
class TourClosingChecklistRepository << (C,#FFE0B2) repository >> {
  +findByPlanId
  +save
}
class TrackerAssignmentService << (C,#FFF9C4) service >> {
  +releaseDevices
}
class TourClosingRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class TourClosingResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class TourClosingChecklist << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
TourClosingController --> TourClosingService
TourClosingService --> TourClosingChecklistRepository
TourClosingService ..> TourClosingChecklist : persists
TourClosingChecklistRepository ..> TourClosingChecklist : maps
TourClosingController ..> TourClosingRequest : uses
TourClosingService ..> TourClosingResponse : returns
@enduml
```

#### 2.97.2 Sequence Diagram

```plantuml
@startuml
title Tour Closing Return Devices Sequence Diagram
skinparam shadowing false
actor "Tour Manager" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "TourClosingController" as Ctrl
participant "TourClosingService" as Svc
participant "TrackerAssignmentService" as Trk
participant "TourClosingChecklistRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: return GPS devices at tour closing
activate UI
UI -> Ctrl: POST /api/v1/tour-closing/{planId}/return-devices
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: returnDevices(planId, request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Tour Closing Return Devices
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Trk: check preconditions / collaborate
  activate Trk
  Trk --> Svc: precondition result
  deactivate Trk
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(TourClosingReturnDevicesEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: devices returned
    Ctrl --> UI: 200 ApiResponse
  else devices still assigned
    Svc --> Ctrl: 409 DEVICES_STILL_ASSIGNED
    Ctrl --> UI: error status + ProblemDetail
  else unauthorized
    Svc --> Ctrl: 403 FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.98 Tour Closing Generate Report

#### 2.98.1 Class Diagram

```plantuml
@startuml
title Tour Closing Generate Report Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class TourClosingController << (C,#C8E6C9) controller >> {
  -tourClosingService: TourClosingService
  --
  +generateReport
  +approveReport
  +rejectReport
  +exportReport
}
class TourClosingService << (C,#FFF9C4) service >> {
  +generateReport
  +approveReport
  +rejectReport
}
class TourClosingChecklistRepository << (C,#FFE0B2) repository >> {
  +findByPlanId
  +save
}
class DocumentStorageService << (C,#B2EBF2) integration >> {
  +putObject
}
class TourClosingRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class TourClosingResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class TourClosingChecklist << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
TourClosingController --> TourClosingService
TourClosingService --> TourClosingChecklistRepository
TourClosingService ..> TourClosingChecklist : persists
TourClosingChecklistRepository ..> TourClosingChecklist : maps
TourClosingController ..> TourClosingRequest : uses
TourClosingService ..> TourClosingResponse : returns
@enduml
```

#### 2.98.2 Sequence Diagram

```plantuml
@startuml
title Tour Closing Generate Report Sequence Diagram
skinparam shadowing false
actor "Tour Manager" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "TourClosingController" as Ctrl
participant "TourClosingService" as Svc
participant "DocumentStorageService" as S3
participant "TourClosingChecklistRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: generate tour closing report
activate UI
UI -> Ctrl: POST /api/v1/tour-closing/{planId}/report
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: generateReport(planId, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Tour Closing Generate Report
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> S3: check preconditions / collaborate
  activate S3
  S3 --> Svc: precondition result
  deactivate S3
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(TourClosingGenerateReportEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: report document ready
    Ctrl --> UI: 200 ApiResponse
  else checklist incomplete
    Svc --> Ctrl: 409 TOUR_CLOSING_NOT_READY
    Ctrl --> UI: error status + ProblemDetail
  else storage failure
    Svc --> Ctrl: 502 STORAGE_ERROR
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.99 Tour Closing Submit Feedback

#### 2.99.1 Class Diagram

```plantuml
@startuml
title Tour Closing Submit Feedback Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class TourClosingController << (C,#C8E6C9) controller >> {
  -tourClosingService: TourClosingService
  --
  +submitFeedback
}
class TourClosingService << (C,#FFF9C4) service >> {
  +submitFeedback
}
class TourClosingChecklistRepository << (C,#FFE0B2) repository >> {
  +findByPlanId
  +save
}
class TourClosingRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class TourClosingResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class TourClosingChecklist << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
TourClosingController --> TourClosingService
TourClosingService --> TourClosingChecklistRepository
TourClosingService ..> TourClosingChecklist : persists
TourClosingChecklistRepository ..> TourClosingChecklist : maps
TourClosingController ..> TourClosingRequest : uses
TourClosingService ..> TourClosingResponse : returns
@enduml
```

#### 2.99.2 Sequence Diagram

```plantuml
@startuml
title Tour Closing Submit Feedback Sequence Diagram
skinparam shadowing false
actor "School Representative" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "TourClosingController" as Ctrl
participant "TourClosingService" as Svc
participant "TourClosingChecklistRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: submit post-tour feedback
activate UI
UI -> Ctrl: POST /api/v1/tour-closing/{planId}/feedback
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: submitFeedback(planId, request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Tour Closing Submit Feedback
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(TourClosingSubmitFeedbackEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: feedback stored
    Ctrl --> UI: 200 ApiResponse
  else tour not closable
    Svc --> Ctrl: 409 TOUR_CLOSING_INVALID
    Ctrl --> UI: error status + ProblemDetail
  else validation
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.100 Complete Attendance Checkpoint

#### 2.100.1 Class Diagram

```plantuml
@startuml
title Complete Attendance Checkpoint Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AttendanceSessionController << (C,#C8E6C9) controller >> {
  -attendanceSessionService: AttendanceSessionService
  --
  +start(StartAttendanceSessionRequest): ResponseEntity~ApiResponse~AttendanceSessionResponse~~
  +findById(UUID id): ResponseEntity~ApiResponse~AttendanceSessionResponse~~
  +captureFace(UUID id, CaptureFaceRequest): ResponseEntity~ApiResponse~?~~
  +overrideRecord(UUID id, OverrideAttendanceRequest): ResponseEntity~ApiResponse~?~~
  +close(UUID id): ResponseEntity~ApiResponse~AttendanceSessionResponse~~
  +checklist(UUID id): ResponseEntity~ApiResponse~?~~
}
class AttendanceSessionService << (C,#FFF9C4) service >> {
  +completeCheckpoint
  +updatePreTripChecklist
}
class OperationCheckpointRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class AttendanceSessionRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AttendanceSessionResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class OperationCheckpoint << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AttendanceSessionController --> AttendanceSessionService
AttendanceSessionService --> OperationCheckpointRepository
AttendanceSessionService ..> OperationCheckpoint : persists
OperationCheckpointRepository ..> OperationCheckpoint : maps
AttendanceSessionController ..> AttendanceSessionRequest : uses
AttendanceSessionService ..> AttendanceSessionResponse : returns
@enduml
```

#### 2.100.2 Sequence Diagram

```plantuml
@startuml
title Complete Attendance Checkpoint Sequence Diagram
skinparam shadowing false
actor "Guide" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "AttendanceSessionController" as Ctrl
participant "AttendanceSessionService" as Svc
participant "OperationCheckpointRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: mark itinerary checkpoint completed
activate UI
UI -> Ctrl: POST /api/v1/attendance/checkpoints/{id}/complete
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: completeCheckpoint(checkpointId, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Complete Attendance Checkpoint
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(CompleteAttendanceCheckpointEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: checkpoint COMPLETED
    Ctrl --> UI: 200 ApiResponse
  else attendance incomplete
    Svc --> Ctrl: 409 CHECKPOINT_BLOCKED
    Ctrl --> UI: error status + ProblemDetail
  else wrong plan state
    Svc --> Ctrl: 409 OPPLAN_INVALID_STATE
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.101 Update Pre Trip Checklist

#### 2.101.1 Class Diagram

```plantuml
@startuml
title Update Pre Trip Checklist Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AttendanceSessionController << (C,#C8E6C9) controller >> {
  -attendanceSessionService: AttendanceSessionService
  --
  +start(StartAttendanceSessionRequest): ResponseEntity~ApiResponse~AttendanceSessionResponse~~
  +findById(UUID id): ResponseEntity~ApiResponse~AttendanceSessionResponse~~
  +captureFace(UUID id, CaptureFaceRequest): ResponseEntity~ApiResponse~?~~
  +overrideRecord(UUID id, OverrideAttendanceRequest): ResponseEntity~ApiResponse~?~~
  +close(UUID id): ResponseEntity~ApiResponse~AttendanceSessionResponse~~
  +checklist(UUID id): ResponseEntity~ApiResponse~?~~
}
class AttendanceSessionService << (C,#FFF9C4) service >> {
  +updatePreTripChecklist
}
class OperationVehicleRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class AttendanceSessionRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AttendanceSessionResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class OperationVehicle << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AttendanceSessionController --> AttendanceSessionService
AttendanceSessionService --> OperationVehicleRepository
AttendanceSessionService ..> OperationVehicle : persists
OperationVehicleRepository ..> OperationVehicle : maps
AttendanceSessionController ..> AttendanceSessionRequest : uses
AttendanceSessionService ..> AttendanceSessionResponse : returns
@enduml
```

#### 2.101.2 Sequence Diagram

```plantuml
@startuml
title Update Pre Trip Checklist Sequence Diagram
skinparam shadowing false
actor "Guide" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "AttendanceSessionController" as Ctrl
participant "AttendanceSessionService" as Svc
participant "OperationVehicleRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: update pre-trip vehicle checklist
activate UI
UI -> Ctrl: PUT /api/v1/attendance/vehicles/{id}/pretrip-checklist
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: updatePreTripChecklist(vehicleId, items, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Update Pre Trip Checklist
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(UpdatePreTripChecklistEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: checklist saved
    Ctrl --> UI: 200 ApiResponse
  else vehicle not on plan
    Svc --> Ctrl: 404 VEHICLE_NOT_FOUND
    Ctrl --> UI: error status + ProblemDetail
  else validation
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.102 Like Tour Media

#### 2.102.1 Class Diagram

```plantuml
@startuml
title Like Tour Media Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class TourMediaController << (C,#C8E6C9) controller >> {
  -tourMediaService: TourMediaService
  --
  +toggleLike
  +addComment
  +hideByPolicy
}
class TourMediaService << (C,#FFF9C4) service >> {
  +toggleLike
  +addComment
  +hideByPolicy
}
class TourMediaRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class TourMediaRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class TourMediaResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class TourMedia << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
TourMediaController --> TourMediaService
TourMediaService --> TourMediaRepository
TourMediaService ..> TourMedia : persists
TourMediaRepository ..> TourMedia : maps
TourMediaController ..> TourMediaRequest : uses
TourMediaService ..> TourMediaResponse : returns
@enduml
```

#### 2.102.2 Sequence Diagram

```plantuml
@startuml
title Like Tour Media Sequence Diagram
skinparam shadowing false
actor "Parent" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "TourMediaController" as Ctrl
participant "TourMediaService" as Svc
participant "TourMediaRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: like an approved tour media item
activate UI
UI -> Ctrl: POST /api/v1/tour-media/{id}/like
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: toggleLike(mediaId, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Like Tour Media
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(LikeTourMediaEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: liked=true/false
    Ctrl --> UI: 200 ApiResponse
  else media not approved
    Svc --> Ctrl: 409 MEDIA_NOT_APPROVED
    Ctrl --> UI: error status + ProblemDetail
  else unauthorized parent
    Svc --> Ctrl: 403 FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.103 Get Livestream Replay

#### 2.103.1 Class Diagram

```plantuml
@startuml
title Get Livestream Replay Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class LivestreamController << (C,#C8E6C9) controller >> {
  -livestreamService: LivestreamService
  --
  +getReplaySessions
  +getReplayPresignedUrl
}
class ParentLivestreamController << (C,#C8E6C9) controller >> {
  +listActiveForParent
}
class LivestreamService << (C,#FFF9C4) service >> {
  +listReplays
  +presignReplay
}
class LivestreamSessionRepository << (C,#FFE0B2) repository >> {
  +findReplaysByPlan
}
class S3StorageClient << (C,#B2EBF2) integration >> {
  +presignGet
}
class LivestreamRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class LivestreamResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class LivestreamSession << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
LivestreamController --> LivestreamService
LivestreamService --> LivestreamSessionRepository
LivestreamService ..> LivestreamSession : persists
LivestreamSessionRepository ..> LivestreamSession : maps
LivestreamController ..> LivestreamRequest : uses
LivestreamService ..> LivestreamResponse : returns
@enduml
```

#### 2.103.2 Sequence Diagram

```plantuml
@startuml
title Get Livestream Replay Sequence Diagram
skinparam shadowing false
actor "Parent" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "LivestreamController" as Ctrl
participant "LivestreamService" as Svc
participant "S3StorageClient" as S3
participant "LivestreamSessionRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: open livestream replay URL
activate UI
UI -> Ctrl: GET /api/v1/livestreams/{id}/replay-url
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: presignReplay(sessionId, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Get Livestream Replay
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> S3: check preconditions / collaborate
  activate S3
  S3 --> Svc: precondition result
  deactivate S3
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(GetLivestreamReplayEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: presigned replay URL
    Ctrl --> UI: 200 ApiResponse
  else recording not ready
    Svc --> Ctrl: 409 REPLAY_NOT_READY
    Ctrl --> UI: error status + ProblemDetail
  else retention expired
    Svc --> Ctrl: 410 REPLAY_EXPIRED
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.104 Search Students And Media

#### 2.104.1 Class Diagram

```plantuml
@startuml
title Search Students And Media Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class SearchController << (C,#C8E6C9) controller >> {
  -searchService: SearchService
  --
  +searchStudents
  +searchMedia
}
class SearchService << (C,#FFF9C4) service >> {
  +searchStudents
  +searchMedia
}
class ElasticsearchClient << (C,#B2EBF2) integration >> {
  +search
}
class SearchRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class SearchResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class SearchEntity << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
SearchController --> SearchService
SearchService --> ElasticsearchClient
SearchService ..> SearchEntity : persists
ElasticsearchClient ..> SearchEntity : maps
SearchController ..> SearchRequest : uses
SearchService ..> SearchResponse : returns
@enduml
```

#### 2.104.2 Sequence Diagram

```plantuml
@startuml
title Search Students And Media Sequence Diagram
skinparam shadowing false
actor "Ops Lead" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "SearchController" as Ctrl
participant "SearchService" as Svc
participant "ElasticsearchClient" as ES
participant "ElasticsearchClient" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: search students or tour media
activate UI
UI -> Ctrl: GET /api/v1/search/students?q=
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: searchStudents(q)
  activate Svc
  Svc -> Repo: find / load aggregate for Search Students And Media
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> ES: check preconditions / collaborate
  activate ES
  ES --> Svc: precondition result
  deactivate ES
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(SearchStudentsAndMediaEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: paged search hits
    Ctrl --> UI: 200 ApiResponse
  else query too short
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  else search backend down
    Svc --> Ctrl: 502 SEARCH_UNAVAILABLE
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.105 Register Notification Device Token

#### 2.105.1 Class Diagram

```plantuml
@startuml
title Register Notification Device Token Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class NotificationController << (C,#C8E6C9) controller >> {
  -notificationService: NotificationService
  --
  +registerDeviceToken
  +stream
  +unreadCount
}
class NotificationService << (C,#FFF9C4) service >> {
  +registerDeviceToken
  +openSseStream
}
class DeviceTokenRepository << (C,#FFE0B2) repository >> {
  +save
  +findByAccount
}
class FcmClient << (C,#B2EBF2) integration >> {
  +send
}
class NotificationRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class NotificationResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class DeviceToken << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
NotificationController --> NotificationService
NotificationService --> DeviceTokenRepository
NotificationService ..> DeviceToken : persists
DeviceTokenRepository ..> DeviceToken : maps
NotificationController ..> NotificationRequest : uses
NotificationService ..> NotificationResponse : returns
@enduml
```

#### 2.105.2 Sequence Diagram

```plantuml
@startuml
title Register Notification Device Token Sequence Diagram
skinparam shadowing false
actor "User" as Actor
participant "MobileApp" as UI
participant "SecurityFilter" as Sec
participant "NotificationController" as Ctrl
participant "NotificationService" as Svc
participant "DeviceTokenRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: register FCM/APNs device token
activate UI
UI -> Ctrl: POST /api/v1/notifications/device-tokens
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: registerDeviceToken(request, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Register Notification Device Token
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(RegisterNotificationDeviceTokenEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: token registered
    Ctrl --> UI: 200 ApiResponse
  else invalid token
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  else unauthorized
    Svc --> Ctrl: 401 UNAUTHORIZED
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.106 View Public Blog Post

#### 2.106.1 Class Diagram

```plantuml
@startuml
title View Public Blog Post Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class PublicBlogController << (C,#C8E6C9) controller >> {
  -blogPostService: BlogPostService
  --
  +listPublished
  +getBySlug
}
class BlogInteractionController << (C,#C8E6C9) controller >> {
  +like
  +comment
}
interface BlogPostService << (I,#B3E5FC) >> {
  +listPublished
  +getBySlug
}
class BlogPostServiceImpl << (C,#FFF9C4) service >> {
  +listPublished
  +getBySlug
}
class BlogPostRepository << (C,#FFE0B2) repository >> {
  +findBySlug
  +findPublished
}
class BlogPostRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class BlogPostResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class BlogPost << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
BlogPostServiceImpl ..|> BlogPostService
PublicBlogController --> BlogPostService
BlogPostServiceImpl --> BlogPostRepository
BlogPostServiceImpl ..> BlogPost : persists
BlogPostRepository ..> BlogPost : maps
PublicBlogController ..> BlogPostRequest : uses
BlogPostServiceImpl ..> BlogPostResponse : returns
@enduml
```

#### 2.106.2 Sequence Diagram

```plantuml
@startuml
title View Public Blog Post Sequence Diagram
skinparam shadowing false
actor "Guest" as Actor
participant "WebApp" as UI
participant "PublicBlogController" as Ctrl
participant "BlogPostService" as Svc
participant "BlogPostRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: open public blog by slug
activate UI
UI -> Ctrl: GET /api/v1/public/blog/{slug}
activate Ctrl
note right of Ctrl: public endpoint — skip bearer auth
Ctrl -> Ctrl: validate request DTO (@Valid)
Ctrl -> Svc: getBySlug(slug)
activate Svc
Svc -> Repo: find / load aggregate for View Public Blog Post
activate Repo
Repo -> DB: SELECT ...
DB --> Repo: rowset
Repo --> Svc: entity / Optional
deactivate Repo
alt preconditions satisfied
  Svc -> Svc: apply domain rules
  Svc -> Repo: save(entity)
  activate Repo
  Repo -> DB: INSERT/UPDATE ...
  DB --> Repo: ok
  Repo --> Svc: persisted entity
  deactivate Repo
  opt side effects
    Svc -> Events: publish(ViewPublicBlogPostEvent)
    activate Events
    Events --> Svc: published
    deactivate Events
  end
  Svc -> Svc: map entity -> response DTO
  Svc --> Ctrl: BlogPostResponse
  Ctrl --> UI: 200 ApiResponse
else not published
  Svc --> Ctrl: 404 BLOG_NOT_FOUND
  Ctrl --> UI: error status + ProblemDetail
else slug invalid
  Svc --> Ctrl: 400 VALIDATION_ERROR
  Ctrl --> UI: error status + ProblemDetail
end
deactivate Svc
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.107 Configure Contact Site

#### 2.107.1 Class Diagram

```plantuml
@startuml
title Configure Contact Site Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class AdminContactConfigController << (C,#C8E6C9) controller >> {
  -contactConfigService: ContactConfigService
  --
  +getConfig
  +updateConfig
}
class PublicContactController << (C,#C8E6C9) controller >> {
  +getPublicConfig
  +submitInquiry
}
class ContactConfigService << (C,#FFF9C4) service >> {
  +get
  +update
  +submitInquiry
}
class SystemPolicyRepository << (C,#FFE0B2) repository >> {
  +findByKey
  +save
}
class ContactConfigRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class ContactConfigResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class SystemPolicy << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
AdminContactConfigController --> ContactConfigService
ContactConfigService --> SystemPolicyRepository
ContactConfigService ..> SystemPolicy : persists
SystemPolicyRepository ..> SystemPolicy : maps
AdminContactConfigController ..> ContactConfigRequest : uses
ContactConfigService ..> ContactConfigResponse : returns
@enduml
```

#### 2.107.2 Sequence Diagram

```plantuml
@startuml
title Configure Contact Site Sequence Diagram
skinparam shadowing false
actor "Admin" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "AdminContactConfigController" as Ctrl
participant "ContactConfigService" as Svc
participant "SystemPolicyRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: update public contact page config
activate UI
UI -> Ctrl: PUT /api/v1/admin/contact-config
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: update(config, admin)
  activate Svc
  Svc -> Repo: find / load aggregate for Configure Contact Site
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ConfigureContactSiteEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: contact config saved
    Ctrl --> UI: 200 ApiResponse
  else validation
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  else forbidden
    Svc --> Ctrl: 403 FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.108 Get App Distribution Config

#### 2.108.1 Class Diagram

```plantuml
@startuml
title Get App Distribution Config Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class PublicAppDistributionController << (C,#C8E6C9) controller >> {
  -appDistributionService: AppDistributionService
  --
  +getConfiguration
}
class AppDistributionService << (C,#FFF9C4) service >> {
  +getConfiguration
}
class SystemPolicyRepository << (C,#FFE0B2) repository >> {
  +findByKey
}
class AppDistributionRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class AppDistributionResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class SystemPolicy << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
PublicAppDistributionController --> AppDistributionService
AppDistributionService --> SystemPolicyRepository
AppDistributionService ..> SystemPolicy : persists
SystemPolicyRepository ..> SystemPolicy : maps
PublicAppDistributionController ..> AppDistributionRequest : uses
AppDistributionService ..> AppDistributionResponse : returns
@enduml
```

#### 2.108.2 Sequence Diagram

```plantuml
@startuml
title Get App Distribution Config Sequence Diagram
skinparam shadowing false
actor "Guest" as Actor
participant "MobileApp" as UI
participant "PublicAppDistributionController" as Ctrl
participant "AppDistributionService" as Svc
participant "SystemPolicyRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: fetch Android/iOS download links
activate UI
UI -> Ctrl: GET /api/v1/public/app-distribution
activate Ctrl
note right of Ctrl: public endpoint — skip bearer auth
Ctrl -> Ctrl: validate request DTO (@Valid)
Ctrl -> Svc: getConfiguration()
activate Svc
Svc -> Repo: find / load aggregate for Get App Distribution Config
activate Repo
Repo -> DB: SELECT ...
DB --> Repo: rowset
Repo --> Svc: entity / Optional
deactivate Repo
alt preconditions satisfied
  Svc -> Svc: apply domain rules
  Svc -> Repo: save(entity)
  activate Repo
  Repo -> DB: INSERT/UPDATE ...
  DB --> Repo: ok
  Repo --> Svc: persisted entity
  deactivate Repo
  opt side effects
    Svc -> Events: publish(GetAppDistributionConfigEvent)
    activate Events
    Events --> Svc: published
    deactivate Events
  end
  Svc -> Svc: map entity -> response DTO
  Svc --> Ctrl: store/APK links
  Ctrl --> UI: 200 ApiResponse
else config missing
  Svc --> Ctrl: 404 APP_DISTRIBUTION_MISSING
  Ctrl --> UI: error status + ProblemDetail
else misconfigured
  Svc --> Ctrl: 500 APP_DISTRIBUTION_INVALID
  Ctrl --> UI: error status + ProblemDetail
end
deactivate Svc
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.109 Parent Invitation Expiry Job

#### 2.109.1 Class Diagram

```plantuml
@startuml
title Parent Invitation Expiry Job Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class InvitationExpiryJob << (C,#F5F5F5) scheduler >> {
  -parentInvitationService: ParentInvitationService
  --
  +run()
}
class ParentInvitationService << (C,#FFF9C4) service >> {
  +expireOverdue()
}
class ParentInvitationRepository << (C,#FFE0B2) repository >> {
  +findExpiredPending
  +saveAll
}
class ParentInvitationRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class ParentInvitationResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class ParentInvitation << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
InvitationExpiryJob --> ParentInvitationService
ParentInvitationService --> ParentInvitationRepository
ParentInvitationService ..> ParentInvitation : persists
ParentInvitationRepository ..> ParentInvitation : maps
InvitationExpiryJob ..> ParentInvitationRequest : uses
ParentInvitationService ..> ParentInvitationResponse : returns
@enduml
```

#### 2.109.2 Sequence Diagram

```plantuml
@startuml
title Parent Invitation Expiry Job Sequence Diagram
skinparam shadowing false
actor "Scheduler" as Actor
participant "WebApp" as UI
participant "InvitationExpiryJob" as Ctrl
participant "ParentInvitationService" as Svc
participant "ParentInvitationRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: cron expire overdue parent invitations
activate UI
UI -> Ctrl: InvitationExpiryJob.run()
activate Ctrl
note right of Ctrl: public endpoint — skip bearer auth
Ctrl -> Ctrl: validate request DTO (@Valid)
Ctrl -> Svc: expireOverdue()
activate Svc
Svc -> Repo: find / load aggregate for Parent Invitation Expiry Job
activate Repo
Repo -> DB: SELECT ...
DB --> Repo: rowset
Repo --> Svc: entity / Optional
deactivate Repo
alt preconditions satisfied
  Svc -> Svc: apply domain rules
  Svc -> Repo: save(entity)
  activate Repo
  Repo -> DB: INSERT/UPDATE ...
  DB --> Repo: ok
  Repo --> Svc: persisted entity
  deactivate Repo
  opt side effects
    Svc -> Events: publish(ParentInvitationExpiryJobEvent)
    activate Events
    Events --> Svc: published
    deactivate Events
  end
  Svc -> Svc: map entity -> response DTO
  Svc --> Ctrl: expiredCount
  Ctrl --> UI: 200 ApiResponse
else no overdue rows
  Svc --> Ctrl: 0 expired (no-op)
  Ctrl --> UI: error status + ProblemDetail
else DB error
  Svc --> Ctrl: 500
  Ctrl --> UI: error status + ProblemDetail
end
deactivate Svc
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.110 Face Enrollment Reminder Job

#### 2.110.1 Class Diagram

```plantuml
@startuml
title Face Enrollment Reminder Job Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class FaceEnrollmentReminderJob << (C,#F5F5F5) scheduler >> {
  -faceEnrollmentReminderService: FaceEnrollmentReminderService
  --
  +run()
}
class FaceEnrollmentReminderService << (C,#FFF9C4) service >> {
  +remindMissingEnrollments()
}
class NotificationService << (C,#FFF9C4) service >> {
  +notifyParents
}
class AuthorizationRecordRepository << (C,#FFE0B2) repository >> {
  +findGrantedWithoutEmbedding
}
class FaceEnrollmentReminderRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class FaceEnrollmentReminderResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class AuthorizationRecord << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
FaceEnrollmentReminderJob --> FaceEnrollmentReminderService
FaceEnrollmentReminderService --> AuthorizationRecordRepository
FaceEnrollmentReminderService ..> AuthorizationRecord : persists
AuthorizationRecordRepository ..> AuthorizationRecord : maps
FaceEnrollmentReminderJob ..> FaceEnrollmentReminderRequest : uses
FaceEnrollmentReminderService ..> FaceEnrollmentReminderResponse : returns
@enduml
```

#### 2.110.2 Sequence Diagram

```plantuml
@startuml
title Face Enrollment Reminder Job Sequence Diagram
skinparam shadowing false
actor "Scheduler" as Actor
participant "WebApp" as UI
participant "FaceEnrollmentReminderJob" as Ctrl
participant "FaceEnrollmentReminderService" as Svc
participant "NotificationService" as Notify
participant "AuthorizationRecordRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: cron remind parents to enroll face
activate UI
UI -> Ctrl: FaceEnrollmentReminderJob.run()
activate Ctrl
note right of Ctrl: public endpoint — skip bearer auth
Ctrl -> Ctrl: validate request DTO (@Valid)
Ctrl -> Svc: remindMissingEnrollments()
activate Svc
Svc -> Repo: find / load aggregate for Face Enrollment Reminder Job
activate Repo
Repo -> DB: SELECT ...
DB --> Repo: rowset
Repo --> Svc: entity / Optional
deactivate Repo
Svc -> Notify: check preconditions / collaborate
activate Notify
Notify --> Svc: precondition result
deactivate Notify
alt preconditions satisfied
  Svc -> Svc: apply domain rules
  Svc -> Repo: save(entity)
  activate Repo
  Repo -> DB: INSERT/UPDATE ...
  DB --> Repo: ok
  Repo --> Svc: persisted entity
  deactivate Repo
  opt side effects
    Svc -> Events: publish(FaceEnrollmentReminderJobEvent)
    activate Events
    Events --> Svc: published
    deactivate Events
    Svc -> Notify: enqueue user/ops notification
    activate Notify
    Notify --> Svc: queued
    deactivate Notify
  end
  Svc -> Svc: map entity -> response DTO
  Svc --> Ctrl: reminders queued
  Ctrl --> UI: 200 ApiResponse
else none missing
  Svc --> Ctrl: 0 reminders
  Ctrl --> UI: error status + ProblemDetail
else notify failure
  Svc --> Ctrl: 502 NOTIFY_FAILED
  Ctrl --> UI: error status + ProblemDetail
end
deactivate Svc
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.111 Post Tour Retention Job

#### 2.111.1 Class Diagram

```plantuml
@startuml
title Post Tour Retention Job Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class PostTourRetentionJob << (C,#F5F5F5) scheduler >> {
  -retentionService: RetentionService
  --
  +run()
}
class RetentionService << (C,#FFF9C4) service >> {
  +purgeExpiredFaceAndMedia()
}
class FaceEmbeddingRepository << (C,#FFE0B2) repository >> {
  +deleteExpired
}
class TourMediaRepository << (C,#FFE0B2) repository >> {
  +markExpiredHidden
}
class RetentionRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class RetentionResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class FaceEmbedding << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
PostTourRetentionJob --> RetentionService
RetentionService --> FaceEmbeddingRepository
RetentionService --> TourMediaRepository
RetentionService ..> FaceEmbedding : persists
FaceEmbeddingRepository ..> FaceEmbedding : maps
PostTourRetentionJob ..> RetentionRequest : uses
RetentionService ..> RetentionResponse : returns
@enduml
```

#### 2.111.2 Sequence Diagram

```plantuml
@startuml
title Post Tour Retention Job Sequence Diagram
skinparam shadowing false
actor "Scheduler" as Actor
participant "WebApp" as UI
participant "PostTourRetentionJob" as Ctrl
participant "RetentionService" as Svc
participant "FaceEmbeddingRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: cron purge post-tour retained PII/media
activate UI
UI -> Ctrl: PostTourRetentionJob.run()
activate Ctrl
note right of Ctrl: public endpoint — skip bearer auth
Ctrl -> Ctrl: validate request DTO (@Valid)
Ctrl -> Svc: purgeExpiredFaceAndMedia()
activate Svc
Svc -> Repo: find / load aggregate for Post Tour Retention Job
activate Repo
Repo -> DB: SELECT ...
DB --> Repo: rowset
Repo --> Svc: entity / Optional
deactivate Repo
alt preconditions satisfied
  Svc -> Svc: apply domain rules
  Svc -> Repo: save(entity)
  activate Repo
  Repo -> DB: INSERT/UPDATE ...
  DB --> Repo: ok
  Repo --> Svc: persisted entity
  deactivate Repo
  opt side effects
    Svc -> Events: publish(PostTourRetentionJobEvent)
    activate Events
    Events --> Svc: published
    deactivate Events
  end
  Svc -> Svc: map entity -> response DTO
  Svc --> Ctrl: purged counts
  Ctrl --> UI: 200 ApiResponse
else nothing expired
  Svc --> Ctrl: 0 purged
  Ctrl --> UI: error status + ProblemDetail
else storage delete fail
  Svc --> Ctrl: 502 STORAGE_ERROR
  Ctrl --> UI: error status + ProblemDetail
end
deactivate Svc
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.112 Update Tracking Policy

#### 2.112.1 Class Diagram

```plantuml
@startuml
title Update Tracking Policy Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class OperationTrackingPolicyController << (C,#C8E6C9) controller >> {
  -trackingPolicyService: TrackingPolicyService
  --
  +getPolicy
  +updatePolicy
}
class TrackingPolicyService << (C,#FFF9C4) service >> {
  +getPolicy
  +updatePolicy
}
class OperationPlanRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class TrackingPolicyRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class TrackingPolicyResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class OperationPlan << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
OperationTrackingPolicyController --> TrackingPolicyService
TrackingPolicyService --> OperationPlanRepository
TrackingPolicyService ..> OperationPlan : persists
OperationPlanRepository ..> OperationPlan : maps
OperationTrackingPolicyController ..> TrackingPolicyRequest : uses
TrackingPolicyService ..> TrackingPolicyResponse : returns
@enduml
```

#### 2.112.2 Sequence Diagram

```plantuml
@startuml
title Update Tracking Policy Sequence Diagram
skinparam shadowing false
actor "Tour Manager" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "OperationTrackingPolicyController" as Ctrl
participant "TrackingPolicyService" as Svc
participant "OperationPlanRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: update per-tour tracking policy
activate UI
UI -> Ctrl: PUT /api/v1/operation-plans/{id}/tracking-policy
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: updatePolicy(planId, policy, actor)
  activate Svc
  Svc -> Repo: find / load aggregate for Update Tracking Policy
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(UpdateTrackingPolicyEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: policy saved
    Ctrl --> UI: 200 ApiResponse
  else plan locked
    Svc --> Ctrl: 409 OPPLAN_INVALID_STATE
    Ctrl --> UI: error status + ProblemDetail
  else validation
    Svc --> Ctrl: 400 VALIDATION_ERROR
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.113 View Tracking Trail Snapshot

#### 2.113.1 Class Diagram

```plantuml
@startuml
title View Tracking Trail Snapshot Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class TrackingTrailController << (C,#C8E6C9) controller >> {
  -trackingSnapshotService: TrackingSnapshotService
  --
  +getTrail
}
class TrackingOperationController << (C,#C8E6C9) controller >> {
  +snapshot
}
class LocationSnapshotController << (C,#C8E6C9) controller >> {
  +route
}
class TrackingSnapshotService << (C,#FFF9C4) service >> {
  +trail
  +snapshot
  +eta
}
class TelemetryEventRepository << (C,#FFE0B2) repository >> {
  +findByDeviceAndRange
}
class TrackingSnapshotRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class TrackingSnapshotResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class TelemetryEvent << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
TrackingTrailController --> TrackingSnapshotService
TrackingSnapshotService --> TelemetryEventRepository
TrackingSnapshotService ..> TelemetryEvent : persists
TelemetryEventRepository ..> TelemetryEvent : maps
TrackingTrailController ..> TrackingSnapshotRequest : uses
TrackingSnapshotService ..> TrackingSnapshotResponse : returns
@enduml
```

#### 2.113.2 Sequence Diagram

```plantuml
@startuml
title View Tracking Trail Snapshot Sequence Diagram
skinparam shadowing false
actor "Parent" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "TrackingTrailController" as Ctrl
participant "TrackingSnapshotService" as Svc
participant "TelemetryEventRepository" as Tel
participant "TelemetryEventRepository" as Repo
participant "ApplicationEventPublisher" as Events
database "PostgreSQL" as DB

Actor -> UI: load vehicle trail / live snapshot
activate UI
UI -> Ctrl: GET /api/v1/tracking/trails
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: trail(planId, vehicleId, range)
  activate Svc
  Svc -> Repo: find / load aggregate for View Tracking Trail Snapshot
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  Svc -> Tel: check preconditions / collaborate
  activate Tel
  Tel --> Svc: precondition result
  deactivate Tel
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(ViewTrackingTrailSnapshotEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: GeoJSON / point list
    Ctrl --> UI: 200 ApiResponse
  else no telemetry
    Svc --> Ctrl: 404 TRAIL_EMPTY
    Ctrl --> UI: error status + ProblemDetail
  else unauthorized viewer
    Svc --> Ctrl: 403 FORBIDDEN
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


### 2.114 Assign Operation Plan

#### 2.114.1 Class Diagram

```plantuml
@startuml
title Assign Operation Plan Class Diagram
skinparam linetype ortho
skinparam nodesep 120
skinparam ranksep 140
skinparam classAttributeIconSize 0
skinparam shadowing false
skinparam classFontStyle bold
class OperationPlanController << (C,#C8E6C9) controller >> {
  -operationPlanService: OperationPlanService
  --
  +findAll(): ResponseEntity~ApiResponse~List~OperationPlanResponse~~~
  +findById(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +claim(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +submitForReview(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +review(UUID id, ReviewDecisionRequest): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +readyCheck(UUID id): ResponseEntity~ApiResponse~ReadyCheckResponse~~
  +lock(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +start(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +complete(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +confirmRoster(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +lockRoster(UUID id): ResponseEntity~ApiResponse~OperationPlanResponse~~
  +assignStudentVehicle(...): ResponseEntity~ApiResponse~?~~
  +assignAccompanyingVehicle(...): ResponseEntity~ApiResponse~?~~
  +uploadInsurance(...): ResponseEntity~ApiResponse~?~~
  +managePrepTasks(...): ResponseEntity~ApiResponse~?~~
}
interface OperationPlanService << (I,#B3E5FC) >> {
  +assign
}
class OperationPlanServiceImpl << (C,#FFF9C4) service >> {
  +assign
}
class OperationPlanRepository << (C,#FFE0B2) repository >> {
  +findById
  +save
}
class OperationPlanRequest << (C,#E1BEE7) dto >> {
  +payload fields...
}
class OperationPlanResponse << (C,#E1BEE7) dto >> {
  +id: UUID
  +status: String
}
class OperationPlan << (C,#BBDEFB) entity >> {
  +id: UUID
  +status: String
}
OperationPlanServiceImpl ..|> OperationPlanService
OperationPlanController --> OperationPlanService
OperationPlanServiceImpl --> OperationPlanRepository
OperationPlanServiceImpl ..> OperationPlan : persists
OperationPlanRepository ..> OperationPlan : maps
OperationPlanController ..> OperationPlanRequest : uses
OperationPlanServiceImpl ..> OperationPlanResponse : returns
@enduml
```

#### 2.114.2 Sequence Diagram

```plantuml
@startuml
title Assign Operation Plan Sequence Diagram
skinparam shadowing false
actor "Admin" as Actor
participant "WebApp" as UI
participant "SecurityFilter" as Sec
participant "OperationPlanController" as Ctrl
participant "OperationPlanService" as Svc
participant "OperationPlanRepository" as Repo
participant "ApplicationEventPublisher" as Events
participant "NotificationService" as Notify
database "PostgreSQL" as DB

Actor -> UI: admin assigns lead operator to plan
activate UI
UI -> Ctrl: POST /api/v1/operation-plans/{id}/assign
activate Ctrl
Ctrl -> Sec: authenticate + authorize
activate Sec
alt JWT valid and role permitted
  Sec --> Ctrl: Authentication principal
  deactivate Sec
  Ctrl -> Ctrl: validate request DTO (@Valid)
  Ctrl -> Svc: assign(planId, operatorId, admin)
  activate Svc
  Svc -> Repo: find / load aggregate for Assign Operation Plan
  activate Repo
  Repo -> DB: SELECT ...
  DB --> Repo: rowset
  Repo --> Svc: entity / Optional
  deactivate Repo
  alt preconditions satisfied
    Svc -> Svc: apply domain rules
    Svc -> Repo: save(entity)
    activate Repo
    Repo -> DB: INSERT/UPDATE ...
    DB --> Repo: ok
    Repo --> Svc: persisted entity
    deactivate Repo
    opt side effects
      Svc -> Events: publish(AssignOperationPlanEvent)
      activate Events
      Events --> Svc: published
      deactivate Events
      Svc -> Notify: enqueue notification
      activate Notify
      Notify --> Svc: queued
      deactivate Notify
    end
    Svc -> Svc: map entity -> response DTO
    Svc --> Ctrl: lead assigned
    Ctrl --> UI: 200 ApiResponse
  else already assigned
    Svc --> Ctrl: 409 OPPLAN_ALREADY_ASSIGNED
    Ctrl --> UI: error status + ProblemDetail
  else operator not found
    Svc --> Ctrl: 404 OPERATOR_NOT_FOUND
    Ctrl --> UI: error status + ProblemDetail
  end
  deactivate Svc
else authentication/authorization failed
  Sec --> Ctrl: 401/403
  deactivate Sec
  Ctrl --> UI: 401 UNAUTHORIZED / 403 FORBIDDEN
end
deactivate Ctrl
UI --> Actor: render success / error toast
deactivate UI
@enduml
```


---

# 3. Class Specifications

## 3.1 Controllers

### AuthController

Exposes authentication endpoints for OTP, register, login, Google OAuth, session, refresh, and logout.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | authService | Visibility: private / Type: AuthService / Purpose: Injected authentication application service |
| 2 | cookieSecure | Visibility: private / Type: boolean / Purpose: Whether refresh cookie uses Secure flag |
| 3 | refreshCookieMaxAgeSeconds | Visibility: private / Type: long / Purpose: Refresh cookie max-age |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | sendRegisterOtp | Visibility: public / Type: ApiResponse<Void> / Purpose: Send registration OTP |
| 2 | sendPasswordResetOtp | Visibility: public / Type: ApiResponse<Void> / Purpose: Send password-reset OTP |
| 3 | register | Visibility: public / Type: ApiResponse<AccountResponse> / Purpose: Register account after OTP |
| 4 | resetPassword | Visibility: public / Type: ApiResponse<Void> / Purpose: Reset password with OTP |
| 5 | login | Visibility: public / Type: ApiResponse<AuthTokensResponse> / Purpose: Password login |
| 6 | googleLogin | Visibility: public / Type: ApiResponse<AuthTokensResponse> / Purpose: Google ID-token login |
| 7 | session | Visibility: public / Type: ApiResponse<AuthSessionResponse> / Purpose: Current session snapshot |
| 8 | refresh | Visibility: public / Type: ApiResponse<AuthTokensResponse> / Purpose: Rotate access/refresh tokens |
| 9 | logout | Visibility: public / Type: ApiResponse<Void> / Purpose: Revoke refresh token and clear cookie |

### BookingController

Manages school booking lifecycle: create, query, claim, decline, reject, and cancel.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | bookingService | Visibility: private / Type: BookingService / Purpose: Booking domain service |
| 2 | actorResolver | Visibility: private / Type: BookingActorResolver / Purpose: Resolves booking actor from security context |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | create | Visibility: public / Type: ResponseEntity<ApiResponse<BookingResponse>> / Purpose: Create booking |
| 2 | findAll | Visibility: public / Type: ResponseEntity<ApiResponse<List<BookingResponse>>> / Purpose: List bookings for actor |
| 3 | findById | Visibility: public / Type: ResponseEntity<ApiResponse<BookingResponse>> / Purpose: Get booking detail |
| 4 | findHistory | Visibility: public / Type: ResponseEntity<ApiResponse<List<BookingStatusHistoryResponse>>> / Purpose: Status history |
| 5 | claim | Visibility: public / Type: ResponseEntity<ApiResponse<BookingResponse>> / Purpose: Sales claims booking |
| 6 | decline | Visibility: public / Type: ResponseEntity<ApiResponse<BookingResponse>> / Purpose: Decline booking |
| 7 | recordRejection | Visibility: public / Type: ResponseEntity<ApiResponse<BookingResponse>> / Purpose: Record rejection reason |
| 8 | cancel | Visibility: public / Type: ResponseEntity<ApiResponse<BookingResponse>> / Purpose: Cancel booking |

### BookingVersionController

Handles booking version proposals and school accept/reject decisions.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | bookingVersionService | Visibility: private / Type: BookingVersionService / Purpose: Version workflow service |
| 2 | actorResolver | Visibility: private / Type: BookingActorResolver / Purpose: Actor resolution |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | findActiveOrLatest | Visibility: public / Type: ResponseEntity<ApiResponse<BookingVersionResponse>> / Purpose: Active/latest version |
| 2 | findAllVersions | Visibility: public / Type: ResponseEntity<ApiResponse<List<BookingVersionResponse>>> / Purpose: All versions |
| 3 | getProposalTemplate | Visibility: public / Type: ResponseEntity<ApiResponse<ProposalTemplateResponse>> / Purpose: Proposal template |
| 4 | createProposal | Visibility: public / Type: ResponseEntity<ApiResponse<BookingVersionResponse>> / Purpose: Create proposal |
| 5 | accept | Visibility: public / Type: ResponseEntity<ApiResponse<BookingVersionResponse>> / Purpose: Accept version |
| 6 | reject | Visibility: public / Type: ResponseEntity<ApiResponse<BookingVersionResponse>> / Purpose: Reject version |

### ContractController

Creates drafts, attaches signed files, OCR-extracts amounts, reviews, and finalizes contracts.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | contractService | Visibility: private / Type: ContractService / Purpose: Contract workflow service |
| 2 | actorResolver | Visibility: private / Type: BookingActorResolver / Purpose: Actor resolution |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | createDraft | Visibility: public / Type: ResponseEntity<ApiResponse<ContractResponse>> / Purpose: Create draft contract |
| 2 | attachSignedFile | Visibility: public / Type: ResponseEntity<ApiResponse<ContractResponse>> / Purpose: Upload signed file |
| 3 | extractAmounts | Visibility: public / Type: ResponseEntity<ApiResponse<ContractResponse>> / Purpose: OCR extract amounts |
| 4 | confirmAmounts | Visibility: public / Type: ResponseEntity<ApiResponse<ContractResponse>> / Purpose: Confirm amounts |
| 5 | listRevenue | Visibility: public / Type: ResponseEntity<ApiResponse<List<ContractRevenueItemResponse>>> / Purpose: Revenue list |
| 6 | submitReview | Visibility: public / Type: ResponseEntity<ApiResponse<ContractResponse>> / Purpose: Submit for TM review |
| 7 | finalizeSignedContract | Visibility: public / Type: ResponseEntity<ApiResponse<ContractResponse>> / Purpose: Finalize contract |
| 8 | updateClauses | Visibility: public / Type: ResponseEntity<ApiResponse<ContractResponse>> / Purpose: Update clauses |
| 9 | export | Visibility: public / Type: ResponseEntity<byte[]> / Purpose: Export contract bytes |
| 10 | findById | Visibility: public / Type: ResponseEntity<ApiResponse<ContractResponse>> / Purpose: Get by id |
| 11 | findActiveByBookingVersion | Visibility: public / Type: ResponseEntity<ApiResponse<ContractResponse>> / Purpose: Active by version |

### ParentConsentController

Dispatches parent FACE consent packages and accepts public OTP-verified submissions.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | service | Visibility: private / Type: ParentConsentInvitationService / Purpose: Consent invitation orchestration |
| 2 | bookingActorResolver | Visibility: private / Type: BookingActorResolver / Purpose: Actor checks for school/ops |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | dispatch | Visibility: public / Type: ResponseEntity<ApiResponse<Map<String,Object>>> / Purpose: Dispatch consent links |
| 2 | statuses | Visibility: public / Type: ResponseEntity<ApiResponse<List<Map<String,Object>>>> / Purpose: Ops consent statuses |
| 3 | schoolStatuses | Visibility: public / Type: ResponseEntity<ApiResponse<List<Map<String,Object>>>> / Purpose: School consent statuses |
| 4 | open | Visibility: public / Type: ApiResponse<Map<String,Object>> / Purpose: Open public invitation |
| 5 | sendOtp | Visibility: public / Type: ApiResponse<Map<String,Object>> / Purpose: Send consent OTP |
| 6 | submit | Visibility: public / Type: ApiResponse<List<AuthorizationRecordResponse>> / Purpose: Submit consent decisions |

### OperationPlanController

Drives operation-plan queue, claim, review, READY lock, start/complete, and vehicle roster assignment.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | operationPlanService | Visibility: private / Type: OperationPlanService / Purpose: Plan state machine |
| 2 | operationVehicleService | Visibility: private / Type: OperationVehicleService / Purpose: Vehicle roster ops |
| 3 | guideAssignmentBoardService | Visibility: private / Type: GuideAssignmentBoardService / Purpose: Guide board projection |
| 4 | actorResolver | Visibility: private / Type: OperationPlanActorResolver / Purpose: Ops actor resolution |
| 5 | bookingActorResolver | Visibility: private / Type: BookingActorResolver / Purpose: Booking-side actor resolution |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | findQueue | Visibility: public / Type: ResponseEntity<ApiResponse<List<OperationPlanSummaryResponse>>> / Purpose: Ops queue |
| 2 | getById | Visibility: public / Type: ResponseEntity<ApiResponse<OperationPlanDetailResponse>> / Purpose: Plan detail |
| 3 | getByBooking | Visibility: public / Type: ResponseEntity<ApiResponse<OperationPlanDetailResponse>> / Purpose: By booking |
| 4 | claim | Visibility: public / Type: ResponseEntity<ApiResponse<OperationPlanDetailResponse>> / Purpose: Claim plan |
| 5 | assign | Visibility: public / Type: ResponseEntity<ApiResponse<OperationPlanDetailResponse>> / Purpose: Assign owner |
| 6 | submit | Visibility: public / Type: ResponseEntity<ApiResponse<OperationPlanDetailResponse>> / Purpose: Submit for review |
| 7 | review | Visibility: public / Type: ResponseEntity<ApiResponse<OperationPlanDetailResponse>> / Purpose: Review decision |
| 8 | lock | Visibility: public / Type: ResponseEntity<ApiResponse<OperationPlanDetailResponse>> / Purpose: Lock to READY |
| 9 | lockRoster | Visibility: public / Type: ResponseEntity<ApiResponse<OperationPlanDetailResponse>> / Purpose: Lock roster |
| 10 | confirmRoster | Visibility: public / Type: ResponseEntity<ApiResponse<OperationPlanDetailResponse>> / Purpose: Confirm roster |
| 11 | start | Visibility: public / Type: ResponseEntity<ApiResponse<OperationPlanDetailResponse>> / Purpose: Start plan |
| 12 | complete | Visibility: public / Type: ResponseEntity<ApiResponse<OperationPlanDetailResponse>> / Purpose: Complete plan |
| 13 | readyCheck | Visibility: public / Type: ResponseEntity<ApiResponse<ReadyCheckResponse>> / Purpose: READY gates check |
| 14 | guideAssignmentBoard | Visibility: public / Type: ResponseEntity<ApiResponse<GuideAssignmentBoardResponse>> / Purpose: Guide board |
| 15 | assignStudentVehicle | Visibility: public / Type: ResponseEntity<ApiResponse<Void>> / Purpose: Assign student vehicle |
| 16 | assignAccompanyingVehicle | Visibility: public / Type: ResponseEntity<ApiResponse<Void>> / Purpose: Assign accompanying vehicle |
| 17 | updateCheckpoint | Visibility: public / Type: ResponseEntity<ApiResponse<OperationCheckpointResponse>> / Purpose: Update checkpoint |

### OperationVehicleController

CRUD for operation vehicles and guide/tracker placement on a plan.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | vehicleService | Visibility: private / Type: OperationVehicleService / Purpose: Vehicle operations |
| 2 | actorResolver | Visibility: private / Type: OperationPlanActorResolver / Purpose: Actor resolution |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | findAll | Visibility: public / Type: ResponseEntity<ApiResponse<List<OperationVehicleResponse>>> / Purpose: List vehicles |
| 2 | create | Visibility: public / Type: ResponseEntity<ApiResponse<OperationVehicleResponse>> / Purpose: Create vehicle row |
| 3 | update | Visibility: public / Type: ResponseEntity<ApiResponse<OperationVehicleResponse>> / Purpose: Update vehicle row |
| 4 | delete | Visibility: public / Type: ResponseEntity<ApiResponse<Void>> / Purpose: Delete vehicle row |
| 5 | link | Visibility: public / Type: ResponseEntity<ApiResponse<OperationVehicleResponse>> / Purpose: Link catalog vehicle |
| 6 | assignGuide | Visibility: public / Type: ResponseEntity<ApiResponse<OperationVehicleResponse>> / Purpose: Assign guide |
| 7 | placeGuide | Visibility: public / Type: ResponseEntity<ApiResponse<OperationVehicleResponse>> / Purpose: Place guide |
| 8 | clearGuidePlacement | Visibility: public / Type: ResponseEntity<ApiResponse<OperationVehicleResponse>> / Purpose: Clear guide |
| 9 | assignTracker | Visibility: public / Type: ResponseEntity<ApiResponse<OperationVehicleResponse>> / Purpose: Assign tracker |

### RosterController

Imports and maintains booking roster students, medical data, and accompanying adults.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | rosterImportService | Visibility: private / Type: RosterImportService / Purpose: Spreadsheet import |
| 2 | rosterStudentQueryService | Visibility: private / Type: RosterStudentQueryService / Purpose: Student queries |
| 3 | rosterStudentCommandService | Visibility: private / Type: RosterStudentCommandService / Purpose: Student commands |
| 4 | accompanyingQueryService | Visibility: private / Type: AccompanyingQueryService / Purpose: Accompanying queries |
| 5 | accompanyingService | Visibility: private / Type: BookingRosterAccompanyingService / Purpose: Accompanying commands |
| 6 | authorizationService | Visibility: private / Type: RosterAuthorizationService / Purpose: Roster authz |
| 7 | bookingRepository | Visibility: private / Type: BookingRepository / Purpose: Booking lookup |
| 8 | operationPlanRepository | Visibility: private / Type: OperationPlanRepository / Purpose: Plan lookup |
| 9 | medicalService | Visibility: private / Type: RosterStudentMedicalService / Purpose: Medical upsert |
| 10 | templateDownloadService | Visibility: private / Type: RosterTemplateDownloadService / Purpose: Template download |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | importRoster | Visibility: public / Type: ResponseEntity<ApiResponse<RosterImportResponse>> / Purpose: Import spreadsheet |
| 2 | getImportStatus | Visibility: public / Type: ResponseEntity<ApiResponse<RosterImportResponse>> / Purpose: Import batch status |
| 3 | listStudents | Visibility: public / Type: ResponseEntity<ApiResponse<RosterStudentPageResponse>> / Purpose: Page students |
| 4 | createStudent | Visibility: public / Type: ResponseEntity<ApiResponse<RosterStudentResponse>> / Purpose: Add student |
| 5 | updateStudent | Visibility: public / Type: ResponseEntity<ApiResponse<RosterStudentResponse>> / Purpose: Update student |
| 6 | deleteStudent | Visibility: public / Type: ResponseEntity<ApiResponse<Void>> / Purpose: Delete student |
| 7 | upsertStudentMedical | Visibility: public / Type: ResponseEntity<ApiResponse<RosterStudentMedicalResponse>> / Purpose: Upsert medical |
| 8 | listAccompanying | Visibility: public / Type: ResponseEntity<ApiResponse<List<AccompanyingAdultResponse>>> / Purpose: List accompanying |
| 9 | createAccompanying | Visibility: public / Type: ResponseEntity<ApiResponse<AccompanyingAdultResponse>> / Purpose: Add accompanying |
| 10 | downloadTemplate | Visibility: public / Type: ResponseEntity<byte[]> / Purpose: Download import template |

### AttendanceSessionController

Field attendance sessions, pre-trip checklist, vehicle inspection OTP, overrides, and close.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | attendanceSessionService | Visibility: private / Type: AttendanceSessionService / Purpose: Session lifecycle |
| 2 | vehicleInspectionService | Visibility: private / Type: VehicleInspectionService / Purpose: Vehicle inspection OTP/confirm |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | listActiveTours | Visibility: public / Type: ApiResponse<List<ActiveAttendanceTourResponse>> / Purpose: Active tours |
| 2 | listUpcomingTours | Visibility: public / Type: ApiResponse<List<ActiveAttendanceTourResponse>> / Purpose: Upcoming tours |
| 3 | listTourHistory | Visibility: public / Type: ApiResponse<List<ActiveAttendanceTourResponse>> / Purpose: Tour history |
| 4 | listActiveTourStudents | Visibility: public / Type: ApiResponse<List<ActiveAttendanceStudentResponse>> / Purpose: Tour students |
| 5 | listActiveTourCheckpoints | Visibility: public / Type: ApiResponse<List<ActiveAttendanceCheckpointResponse>> / Purpose: Checkpoints |
| 6 | getActiveTourItinerary | Visibility: public / Type: ApiResponse<ActiveAttendanceItineraryResponse> / Purpose: Itinerary |
| 7 | getPreTripChecklist | Visibility: public / Type: ApiResponse<PreTripChecklistResponse> / Purpose: Pre-trip checklist |
| 8 | updatePreTripChecklist | Visibility: public / Type: ApiResponse<PreTripChecklistResponse> / Purpose: Update checklist |
| 9 | completeCheckpoint | Visibility: public / Type: ApiResponse<CompleteCheckpointResponse> / Purpose: Complete checkpoint |
| 10 | sendVehicleInspectionOtp | Visibility: public / Type: ApiResponse<VehicleInspectionOtpResponse> / Purpose: Send inspection OTP |
| 11 | confirmVehicleInspection | Visibility: public / Type: ApiResponse<VehicleInspectionConfirmResponse> / Purpose: Confirm inspection |
| 12 | listActiveTourSessions | Visibility: public / Type: ApiResponse<List<ActiveAttendanceSessionResponse>> / Purpose: Active sessions |
| 13 | startSession | Visibility: public / Type: ApiResponse<StartAttendanceSessionResponse> / Purpose: Start session |
| 14 | getResults | Visibility: public / Type: ApiResponse<AttendanceSessionResultsResponse> / Purpose: Session results |
| 15 | overrideRecord | Visibility: public / Type: ApiResponse<AttendanceRecordResponse> / Purpose: Override record |
| 16 | closeSession | Visibility: public / Type: ApiResponse<CloseAttendanceSessionResponse> / Purpose: Close session |

### FaceVectorController

Face enrollment, search, offline templates, and face-attendance capture gated by FACE consent.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | faceVectorService | Visibility: private / Type: FaceVectorService / Purpose: Face vector application service |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | getStatus | Visibility: public / Type: ApiResponse<FaceStatusResponse> / Purpose: Enrollment status |
| 2 | enroll | Visibility: public / Type: ApiResponse<FaceEnrollmentResponse> / Purpose: Enroll embedding |
| 3 | enrollImage | Visibility: public / Type: ApiResponse<FaceEnrollmentResponse> / Purpose: Enroll from image |
| 4 | enrollMultiAngle | Visibility: public / Type: ApiResponse<MultiAngleFaceEnrollmentResponse> / Purpose: Multi-angle enroll |
| 5 | updateMultiAngle | Visibility: public / Type: ApiResponse<MultiAngleFaceEnrollmentResponse> / Purpose: Update multi-angle |
| 6 | search | Visibility: public / Type: ApiResponse<List<FaceSearchResult>> / Purpose: Search by face |
| 7 | listStudentsNeedingFaceEnroll | Visibility: public / Type: ApiResponse<List<FaceNeedsEnrollStudentResponse>> / Purpose: Needs enroll |
| 8 | listOfflineTemplates | Visibility: public / Type: ApiResponse<List<OfflineFaceTemplateResponse>> / Purpose: Offline templates |
| 9 | captureAttendance | Visibility: public / Type: ApiResponse<FaceAttendanceCaptureResponse> / Purpose: Capture attendance |
| 10 | captureAttendanceImage | Visibility: public / Type: ApiResponse<FaceAttendanceCaptureResponse> / Purpose: Capture from image |

### TourMediaController

Uploads tour media to object storage and supports moderation / face-processing hooks.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | tourMediaService | Visibility: private / Type: TourMediaService / Purpose: Media service |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | uploadAsAccompanyingParent | Visibility: public / Type: ApiResponse<MediaUploadResponse> / Purpose: Upload as accompanying parent |
| 2 | uploadBatch | Visibility: public / Type: ApiResponse<List<MediaUploadResponse>> / Purpose: Batch upload media |
| 3 | getTourTimeline | Visibility: public / Type: ApiResponse<Page<MediaItemResponse>> / Purpose: Tour media timeline |
| 4 | getMedia | Visibility: public / Type: ApiResponse<MediaItemResponse> / Purpose: Get media item |
| 5 | updateMedia | Visibility: public / Type: ApiResponse<MediaItemResponse> / Purpose: Update media metadata |
| 6 | toggleLike | Visibility: public / Type: ApiResponse<MediaItemResponse> / Purpose: Toggle like |
| 7 | addComment | Visibility: public / Type: ApiResponse<MediaItemResponse> / Purpose: Add comment |
| 8 | getReviewQueue | Visibility: public / Type: ApiResponse<Page<MediaItemResponse>> / Purpose: Moderation queue |
| 9 | moderate | Visibility: public / Type: ApiResponse<MediaItemResponse> / Purpose: Moderate media |
| 10 | retryFaceProcessing | Visibility: public / Type: ApiResponse<MediaItemResponse> / Purpose: Retry face processing |
| 11 | hideByPolicy | Visibility: public / Type: ApiResponse<MediaItemResponse> / Purpose: Hide by policy |
| 12 | deleteByPolicy | Visibility: public / Type: ApiResponse<MediaItemResponse> / Purpose: Delete by policy |

### LivestreamController

Starts/stops LiveKit livestreams and issues guide/viewer tokens plus replay URLs.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | livestreamService | Visibility: private / Type: LivestreamService / Purpose: Livestream orchestration |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | getGuideSetupOptions | Visibility: public / Type: ApiResponse<GuideLivestreamSetupOptionsResponse> / Purpose: Guide setup |
| 2 | startLivestream | Visibility: public / Type: ApiResponse<LivestreamTokenResponse> / Purpose: Start stream |
| 3 | stopLivestream | Visibility: public / Type: ApiResponse<Void> / Purpose: Stop stream |
| 4 | watchLivestream | Visibility: public / Type: ApiResponse<LivestreamTokenResponse> / Purpose: Viewer token |
| 5 | getActiveLivestreamSessions | Visibility: public / Type: ApiResponse<List<LivestreamSessionResponse>> / Purpose: Active sessions |
| 6 | getSessionInfo | Visibility: public / Type: ApiResponse<LivestreamSessionResponse> / Purpose: Session info |
| 7 | sendInteraction | Visibility: public / Type: ApiResponse<LivestreamInteractionResponse> / Purpose: Send interaction |
| 8 | getInteractions | Visibility: public / Type: ApiResponse<Page<LivestreamInteractionResponse>> / Purpose: List interactions |
| 9 | getRecentReplays | Visibility: public / Type: ApiResponse<List<ReplaySessionResponse>> / Purpose: Recent replays |
| 10 | getReplaySessions | Visibility: public / Type: ApiResponse<List<ReplaySessionResponse>> / Purpose: Replay sessions |
| 11 | getReplayPresignedUrl | Visibility: public / Type: ApiResponse<ReplayUrlResponse> / Purpose: Replay URL |

### IncidentController

Field incident reporting including missing-student fast path and evidence attachment.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | incidentService | Visibility: private / Type: IncidentService / Purpose: Incident domain service |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | create | Visibility: public / Type: ResponseEntity<ApiResponse<IncidentReportResponse>> / Purpose: Create incident |
| 2 | attachEvidence | Visibility: public / Type: ResponseEntity<ApiResponse<IncidentEvidenceResponse>> / Purpose: Attach evidence meta |
| 3 | uploadEvidenceFile | Visibility: public / Type: ResponseEntity<ApiResponse<IncidentEvidenceFileResponse>> / Purpose: Upload evidence file |
| 4 | missingStudent | Visibility: public / Type: ResponseEntity<ApiResponse<IncidentReportResponse>> / Purpose: Missing student |
| 5 | findById | Visibility: public / Type: ResponseEntity<ApiResponse<IncidentReportResponse>> / Purpose: Get incident |
| 6 | listByTour | Visibility: public / Type: ResponseEntity<ApiResponse<List<IncidentSummaryResponse>>> / Purpose: List by tour |
| 7 | listMine | Visibility: public / Type: ResponseEntity<ApiResponse<List<IncidentSummaryResponse>>> / Purpose: List mine |
| 8 | listByStudent | Visibility: public / Type: ResponseEntity<ApiResponse<List<IncidentSummaryResponse>>> / Purpose: List by student |

### NotificationController

Lists notifications, SSE stream, mark-read, and FCM device token registration.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | notificationService | Visibility: private / Type: NotificationService / Purpose: Notification queries/commands |
| 2 | realtimePublisher | Visibility: private / Type: NotificationRealtimePublisher / Purpose: SSE/realtime fan-out |
| 3 | deviceTokenService | Visibility: private / Type: DeviceTokenService / Purpose: FCM device tokens |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | list | Visibility: public / Type: ApiResponse<NotificationPageResponse> / Purpose: Paged list |
| 2 | unreadCount | Visibility: public / Type: ApiResponse<UnreadCountResponse> / Purpose: Unread count |
| 3 | stream | Visibility: public / Type: SseEmitter / Purpose: SSE stream |
| 4 | markRead | Visibility: public / Type: ApiResponse<NotificationResponse> / Purpose: Mark one read |
| 5 | markAllRead | Visibility: public / Type: ApiResponse<Map<String, Long>> / Purpose: Mark all read |
| 6 | registerDeviceToken | Visibility: public / Type: ApiResponse<Map<String, Object>> / Purpose: Register FCM token |
| 7 | unregisterDeviceToken | Visibility: public / Type: ApiResponse<Map<String, Object>> / Purpose: Unregister token |

### TelemetryController

Ingests GPS/LBS telemetry (single, batch, legacy) with device credential verification.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | telemetryIngestService | Visibility: private / Type: TelemetryIngestService / Purpose: Ingest + HMAC verification |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | ingestTelemetry | Visibility: public / Type: ApiResponse<TelemetryIngestResponse> / Purpose: Ingest v2 telemetry |
| 2 | ingestBatch | Visibility: public / Type: ApiResponse<List<TelemetryIngestResponse>> / Purpose: Batch ingest |
| 3 | ingestLegacy | Visibility: public / Type: ApiResponse<TelemetryIngestResponse> / Purpose: Legacy ingest |

### TrackingOperationController

Operation-centric tracking snapshots, staff claim, and operations listing for ops console.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | trackingSnapshotService | Visibility: private / Type: TrackingSnapshotService / Purpose: Latest positions |
| 2 | trackingStaffService | Visibility: private / Type: TrackingStaffService / Purpose: Staff claim |
| 3 | trackingOperationQueryService | Visibility: private / Type: TrackingOperationQueryService / Purpose: Operations query |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | snapshot | Visibility: public / Type: ApiResponse<TrackingSnapshotResponse> / Purpose: Snapshot |
| 2 | operations | Visibility: public / Type: ApiResponse<Map<String, Object>> / Purpose: List operations |
| 3 | claim | Visibility: public / Type: ApiResponse<StaffClaimResponse> / Purpose: Staff claim |
| 4 | staff | Visibility: public / Type: ApiResponse<String> / Purpose: Staff listing |

### VehicleJourneyController

Records vehicle journey start, departure, arrival, and status updates for an operation.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | vehicleJourneyService | Visibility: private / Type: VehicleJourneyService / Purpose: Journey lifecycle |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | startJourney | Visibility: public / Type: ApiResponse<VehicleJourney> / Purpose: Start journey |
| 2 | updateJourneyStatus | Visibility: public / Type: ApiResponse<VehicleJourney> / Purpose: Update status |
| 3 | getJourneys | Visibility: public / Type: ApiResponse<List<VehicleJourney>> / Purpose: List journeys |
| 4 | confirmDeparture | Visibility: public / Type: ApiResponse<VehicleJourney> / Purpose: Confirm departure |
| 5 | confirmArrival | Visibility: public / Type: ApiResponse<VehicleJourney> / Purpose: Confirm arrival |

### SchoolRepresentativeRegistrationController

Public school-representative registration with phone OTP and Map4D place helpers.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | registrationService | Visibility: private / Type: SchoolRepresentativeRegistrationService / Purpose: Registration workflow |
| 2 | map4dClient | Visibility: private / Type: Map4dClient / Purpose: Map4D place APIs |
| 3 | rateLimitService | Visibility: private / Type: RateLimitService / Purpose: Abuse rate limiting |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | submitRegistration | Visibility: public / Type: ResponseEntity<RegistrationRequestResponse> / Purpose: Submit registration |
| 2 | verifyPhoneOtp | Visibility: public / Type: ResponseEntity<RegistrationRequestResponse> / Purpose: Verify phone OTP |
| 3 | getStatus | Visibility: public / Type: ResponseEntity<RegistrationStatusResponse> / Purpose: Registration status |
| 4 | autocompletePlace | Visibility: public / Type: ResponseEntity<ApiResponse<Map<String, Object>>> / Purpose: Place autocomplete |
| 5 | placeDetails | Visibility: public / Type: ResponseEntity<ApiResponse<Map<String, Object>>> / Purpose: Place details |

### BlogPostController

Admin CRUD and publish/archive lifecycle for marketing blog posts.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | blogPostService | Visibility: private / Type: BlogPostService / Purpose: Blog post service |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | create | Visibility: public / Type: ResponseEntity<ApiResponse<BlogPostResponse>> / Purpose: Create post |
| 2 | findAll | Visibility: public / Type: ApiResponse<List<BlogPostResponse>> / Purpose: List posts |
| 3 | findById | Visibility: public / Type: ApiResponse<BlogPostResponse> / Purpose: Get post |
| 4 | update | Visibility: public / Type: ApiResponse<BlogPostResponse> / Purpose: Update post |
| 5 | publish | Visibility: public / Type: ApiResponse<BlogPostResponse> / Purpose: Publish post |
| 6 | archive | Visibility: public / Type: ApiResponse<BlogPostResponse> / Purpose: Archive post |

### TourClosingController

Tour-closing checklist, device return/inspect, report generation, and complete-tour.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | tourClosingService | Visibility: private / Type: TourClosingService / Purpose: Closing workflow |
| 2 | operationPlanActorResolver | Visibility: private / Type: OperationPlanActorResolver / Purpose: Actor resolution |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | getChecklist | Visibility: public / Type: ResponseEntity<ApiResponse<TourClosingChecklistResponse>> / Purpose: Get checklist |
| 2 | readyCheck | Visibility: public / Type: ResponseEntity<ApiResponse<ClosingReadyCheckResponse>> / Purpose: Closing ready check |
| 3 | confirmFinalAttendance | Visibility: public / Type: ResponseEntity<ApiResponse<TourClosingChecklistResponse>> / Purpose: Final attendance |
| 4 | confirmHandover | Visibility: public / Type: ResponseEntity<ApiResponse<TourClosingChecklistResponse>> / Purpose: Confirm handover |
| 5 | returnDevices | Visibility: public / Type: ResponseEntity<ApiResponse<TourClosingChecklistResponse>> / Purpose: Return devices |
| 6 | inspectDevices | Visibility: public / Type: ResponseEntity<ApiResponse<TourClosingChecklistResponse>> / Purpose: Inspect devices |
| 7 | refreshIncidents | Visibility: public / Type: ResponseEntity<ApiResponse<TourClosingChecklistResponse>> / Purpose: Refresh incidents |
| 8 | completeTour | Visibility: public / Type: ResponseEntity<ApiResponse<CompleteTourResponse>> / Purpose: Complete tour |
| 9 | generateReport | Visibility: public / Type: ResponseEntity<ApiResponse<TourClosingChecklistResponse>> / Purpose: Generate report |
| 10 | exportReport | Visibility: public / Type: ResponseEntity<byte[]> / Purpose: Export report |
| 11 | approveReport | Visibility: public / Type: ResponseEntity<ApiResponse<TourClosingChecklistResponse>> / Purpose: Approve report |
| 12 | rejectReport | Visibility: public / Type: ResponseEntity<ApiResponse<TourClosingChecklistResponse>> / Purpose: Reject report |
| 13 | submitFeedback | Visibility: public / Type: ResponseEntity<ApiResponse<TourClosingChecklistResponse>> / Purpose: Submit feedback |

### TourPackageController

Tour catalog package CRUD, publish lifecycle, itinerary items, images, and tags.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | tourPackageService | Visibility: private / Type: TourPackageService / Purpose: Catalog service |
| 2 | actorResolver | Visibility: private / Type: TourCatalogActorResolver / Purpose: Catalog actor |
| 3 | objectMapper | Visibility: private / Type: ObjectMapper / Purpose: JSON mapping for multipart |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | create | Visibility: public / Type: ResponseEntity<ApiResponse<TourPackageResponse>> / Purpose: Create package |
| 2 | createWithImages | Visibility: public / Type: ResponseEntity<ApiResponse<TourPackageResponse>> / Purpose: Create with images |
| 3 | findAll | Visibility: public / Type: ResponseEntity<ApiResponse<List<TourPackageResponse>>> / Purpose: List packages |
| 4 | findById | Visibility: public / Type: ResponseEntity<ApiResponse<TourPackageResponse>> / Purpose: Get package |
| 5 | update | Visibility: public / Type: ResponseEntity<ApiResponse<TourPackageResponse>> / Purpose: Update package |
| 6 | publish | Visibility: public / Type: ResponseEntity<ApiResponse<TourPackageResponse>> / Purpose: Publish |
| 7 | deactivate | Visibility: public / Type: ResponseEntity<ApiResponse<TourPackageResponse>> / Purpose: Deactivate |
| 8 | reactivate | Visibility: public / Type: ResponseEntity<ApiResponse<TourPackageResponse>> / Purpose: Reactivate |
| 9 | archive | Visibility: public / Type: ResponseEntity<ApiResponse<TourPackageResponse>> / Purpose: Archive |
| 10 | addItineraryItem | Visibility: public / Type: ResponseEntity<ApiResponse<TourPackageItineraryItemResponse>> / Purpose: Add itinerary |
| 11 | findImages | Visibility: public / Type: ResponseEntity<ApiResponse<List<TourPackageImageResponse>>> / Purpose: List images |
| 12 | addImages | Visibility: public / Type: ResponseEntity<ApiResponse<List<TourPackageImageResponse>>> / Purpose: Add images |

### TrackerController

Registers and manages GPS/LBS tracker inventory (code lookup and status changes).

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | service | Visibility: private / Type: TrackerService / Purpose: Tracker inventory service |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | register | Visibility: public / Type: ResponseEntity<ApiResponse<TrackerResponse>> / Purpose: Register device |
| 2 | findAll | Visibility: public / Type: ResponseEntity<ApiResponse<List<TrackerResponse>>> / Purpose: List devices |
| 3 | findById | Visibility: public / Type: ResponseEntity<ApiResponse<TrackerResponse>> / Purpose: Get by id |
| 4 | findByCode | Visibility: public / Type: ResponseEntity<ApiResponse<TrackerResponse>> / Purpose: Get by device code/QR |
| 5 | changeStatus | Visibility: public / Type: ResponseEntity<ApiResponse<TrackerResponse>> / Purpose: Change status |

### ProfileController

Returns and updates the authenticated user's own profile.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | profileService | Visibility: private / Type: ProfileService / Purpose: Profile service |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | getOwnProfile | Visibility: public / Type: ApiResponse<AccountResponse> / Purpose: Get own profile |
| 2 | updateOwnProfile | Visibility: public / Type: ApiResponse<AccountResponse> / Purpose: Update own profile |

### AuthorizationRecordController

Lists authorization records and supports restricted staff/school paper paths where still enabled.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | authorizationRecordService | Visibility: private / Type: AuthorizationRecordService / Purpose: Authorization records |
| 2 | bookingActorResolver | Visibility: private / Type: BookingActorResolver / Purpose: Actor resolution |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | list | Visibility: public / Type: ResponseEntity<ApiResponse<List<AuthorizationRecordResponse>>> / Purpose: List records |
| 2 | recordByStaff | Visibility: public / Type: ResponseEntity<ApiResponse<List<AuthorizationRecordResponse>>> / Purpose: Staff record path |
| 3 | recordBySchool | Visibility: public / Type: ResponseEntity<ApiResponse<List<AuthorizationRecordResponse>>> / Purpose: School record path |

### TrackingRealtimeController

Issues short-lived realtime tickets and streams tracking updates over SSE.

**Attributes**

| No | Name | Description |
|---:|---|---|
| 1 | ticketService | Visibility: private / Type: TrackingRealtimeTicketService / Purpose: Ticket issuer |
| 2 | trackingSseService | Visibility: private / Type: TrackingSseService / Purpose: SSE stream service |

**Methods**

| No | Name | Description |
|---:|---|---|
| 1 | createTicket | Visibility: public / Type: ApiResponse<RealtimeTicketResponse> / Purpose: Create stream ticket |
| 2 | stream | Visibility: public / Type: SseEmitter / Purpose: Open SSE stream |

## 3.2 Services

### AuthService

Implements credential and OAuth login, token refresh/logout, registration and password reset.

**Key Methods**

| No | Name | Description |
|---:|---|---|
| 1 | login | Visibility: public / Purpose: Authenticate username/password and issue tokens |
| 2 | googleLogin | Visibility: public / Purpose: Verify Google ID token and issue tokens |
| 3 | refresh | Visibility: public / Purpose: Rotate refresh/access tokens |
| 4 | logout | Visibility: public / Purpose: Revoke refresh token |
| 5 | session | Visibility: public / Purpose: Build session DTO for current account |
| 6 | register | Visibility: public / Purpose: Create account after OTP verification |
| 7 | resetPassword | Visibility: public / Purpose: Set new password after OTP |
| 8 | sendRegisterOtp | Visibility: public / Purpose: Send registration OTP |
| 9 | sendPasswordResetOtp | Visibility: public / Purpose: Send reset OTP |

### BookingServiceImpl

Implements booking create/claim/decline/cancel transitions and history queries.

**Key Methods**

| No | Name | Description |
|---:|---|---|
| 1 | create | Visibility: public / Purpose: Create booking and initial version |
| 2 | claim | Visibility: public / Purpose: Assign sales owner |
| 3 | decline | Visibility: public / Purpose: Decline booking |
| 4 | recordRejection | Visibility: public / Purpose: Store rejection reason |
| 5 | cancel | Visibility: public / Purpose: Cancel booking with reason |
| 6 | findAll | Visibility: public / Purpose: List for actor |
| 7 | findById | Visibility: public / Purpose: Detail with authorization |
| 8 | findHistory | Visibility: public / Purpose: Status history |

### ContractServiceImpl

Contract draft, signed upload, VietOCR amount extraction, review, and finalize creating operation plan.

**Key Methods**

| No | Name | Description |
|---:|---|---|
| 1 | createDraft | Visibility: public / Purpose: Create draft from booking version |
| 2 | attachSignedFile | Visibility: public / Purpose: Store signed PDF in S3 |
| 3 | extractAmounts | Visibility: public / Purpose: OCR extract commercial amounts |
| 4 | confirmAmounts | Visibility: public / Purpose: Confirm extracted amounts |
| 5 | submitReview | Visibility: public / Purpose: Submit to tour manager |
| 6 | finalizeSignedContract | Visibility: public / Purpose: Finalize and spawn operation plan |
| 7 | updateClauses | Visibility: public / Purpose: Update contract clauses |
| 8 | export | Visibility: public / Purpose: Export contract document |

### OperationPlanServiceImpl

Operation-plan state machine including READY gates, roster confirm, start and complete.

**Key Methods**

| No | Name | Description |
|---:|---|---|
| 1 | claim | Visibility: public / Purpose: Claim plan from queue |
| 2 | submit | Visibility: public / Purpose: Submit for review |
| 3 | review | Visibility: public / Purpose: Manager review decision |
| 4 | lock | Visibility: public / Purpose: Lock to READY after gate validation |
| 5 | readyCheck | Visibility: public / Purpose: Evaluate READY gates |
| 6 | confirmRoster | Visibility: public / Purpose: Confirm roster |
| 7 | start | Visibility: public / Purpose: Start IN_PROGRESS |
| 8 | complete | Visibility: public / Purpose: Complete plan |

### ParentConsentInvitationService

Dispatches consent packages and processes public OTP-gated FACE consent submissions.

**Key Methods**

| No | Name | Description |
|---:|---|---|
| 1 | dispatch | Visibility: public / Purpose: Create invitations and notify parents |
| 2 | statuses | Visibility: public / Purpose: Aggregate consent statuses |
| 3 | open | Visibility: public / Purpose: Open invitation by token |
| 4 | sendOtp | Visibility: public / Purpose: Send OTP for public submit |
| 5 | submit | Visibility: public / Purpose: Verify OTP and persist decisions |

### TelemetryIngestService

Verifies device credentials (HMAC v2) and persists telemetry events for tracking.

**Key Methods**

| No | Name | Description |
|---:|---|---|
| 1 | ingest | Visibility: public / Purpose: Ingest single telemetry payload |
| 2 | ingestBatch | Visibility: public / Purpose: Ingest batch payloads |
| 3 | verifyHmacV2 | Visibility: public / Purpose: Validate HMAC signature and credentialRef |

### AttendanceSessionService

Starts/closes attendance sessions and applies manual overrides to records.

**Key Methods**

| No | Name | Description |
|---:|---|---|
| 1 | startSession | Visibility: public / Purpose: Open attendance session |
| 2 | getResults | Visibility: public / Purpose: Session results |
| 3 | overrideRecord | Visibility: public / Purpose: Manual override |
| 4 | closeSession | Visibility: public / Purpose: Close session |
| 5 | listActiveTours | Visibility: public / Purpose: Tours available for attendance |

### FaceVectorService

Enrolls embeddings via InsightFace and captures face attendance under ConsentGateService.

**Key Methods**

| No | Name | Description |
|---:|---|---|
| 1 | enroll | Visibility: public / Purpose: Enroll embedding |
| 2 | enrollMultiAngle | Visibility: public / Purpose: Multi-angle enrollment |
| 3 | captureAttendance | Visibility: public / Purpose: Match face into attendance record |
| 4 | search | Visibility: public / Purpose: 1:N face search |
| 5 | getStatus | Visibility: public / Purpose: Enrollment status |

### ConsentGateService

Enforces FACE_ATTENDANCE authorization before enrollment or face capture.

**Key Methods**

| No | Name | Description |
|---:|---|---|
| 1 | assertFaceGranted | Visibility: public / Purpose: Throw if FACE not GRANTED |
| 2 | assertConsentOpen | Visibility: public / Purpose: Validate invitation still open |

### FaceConsentDeadlineService

Auto-declines pending FACE consent rows whose package deadlineAt has passed.

**Key Methods**

| No | Name | Description |
|---:|---|---|
| 1 | autoDeclineExpired | Visibility: public / Purpose: Find expired PENDING FACE and mark DENIED |

### OperationPlanReadyValidator

Evaluates READY gates (consent, roster, vehicles, insurance, trackers, etc.) before lock.

**Key Methods**

| No | Name | Description |
|---:|---|---|
| 1 | validateReadyGates | Visibility: public / Purpose: Return ReadyCheckResponse with per-gate results |
| 2 | validateForSubmit | Visibility: public / Purpose: Lighter checks before submit |

### TourMediaService

Uploads media to S3, triggers optional face tagging, and applies moderation policies.

**Key Methods**

| No | Name | Description |
|---:|---|---|
| 1 | upload | Visibility: public / Purpose: Store media + metadata |
| 2 | listByTour | Visibility: public / Purpose: List media for tour |
| 3 | requestFaceProcessing | Visibility: public / Purpose: Queue face matching |
| 4 | hideByPolicy | Visibility: public / Purpose: Hide media |
| 5 | deleteByPolicy | Visibility: public / Purpose: Delete media |

### IncidentServiceImpl

Creates field incidents, missing-student alerts, escalation and resolution.

**Key Methods**

| No | Name | Description |
|---:|---|---|
| 1 | create | Visibility: public / Purpose: Create incident |
| 2 | missingStudent | Visibility: public / Purpose: Fast-path missing student |
| 3 | attachEvidence | Visibility: public / Purpose: Attach evidence |
| 4 | escalate | Visibility: public / Purpose: Escalate severity/owner |
| 5 | resolve | Visibility: public / Purpose: Resolve incident |

### NotificationService

Creates notifications, queries recipient inboxes, and marks read state.

**Key Methods**

| No | Name | Description |
|---:|---|---|
| 1 | create | Visibility: public / Purpose: Create notification + recipients |
| 2 | list | Visibility: public / Purpose: Paged inbox |
| 3 | unreadCount | Visibility: public / Purpose: Unread counter |
| 4 | markRead | Visibility: public / Purpose: Mark one read |
| 5 | markAllRead | Visibility: public / Purpose: Mark all read |

### DeviceRegistryService

Resolves GPS device credentials by credentialRef/QR for telemetry and assignment.

**Key Methods**

| No | Name | Description |
|---:|---|---|
| 1 | resolveCredential | Visibility: public / Purpose: Resolve credentialRef to device secret |
| 2 | resolveByQr | Visibility: public / Purpose: Resolve device by QR/code |

### TrackerAssignmentService

Assigns trackers to operation targets and supports QR-based field replacement.

**Key Methods**

| No | Name | Description |
|---:|---|---|
| 1 | assign | Visibility: public / Purpose: Create active assignment |
| 2 | replaceByQr | Visibility: public / Purpose: Replace device via QR scan |
| 3 | release | Visibility: public / Purpose: Release assignment |

---

# 4. Integrations and Algorithms

## 4.1 Integrations

### AWS S3

- **Description / Purpose:** Object storage for contracts, media, insurance, evidence, and replays.
- **Integration Method:** Spring `StorageClient` / AWS SDK via `integration.storage` and admin S3 controllers; multipart uploads return object keys stored in DB metadata.

### MQTT

- **Description / Purpose:** Optional device telemetry transport alongside HTTPS ingest.
- **Integration Method:** Devices publish to MQTT broker; API bridge or device gateway forwards payloads into `TelemetryController` / ingest pipeline.

### LiveKit

- **Description / Purpose:** Realtime audio/video rooms for tour livestream.
- **Integration Method:** `integration.livestream` issues room create/close and participant tokens used by `LivestreamService`.

### InsightFace

- **Description / Purpose:** Face embedding and 1:N matching for enrollment/attendance.
- **Integration Method:** HTTP client under `integration.insightface` / face adapters invoked by `FaceVectorService`.

### FCM

- **Description / Purpose:** Push notifications to mobile devices.
- **Integration Method:** `DeviceTokenService` stores tokens; notification dispatch uses FCM when pushing to registered devices.

### SMTP

- **Description / Purpose:** Transactional email (invites, OTP, consent links).
- **Integration Method:** `integration.email` / `mail` senders used by identity, parent invitation, and consent flows.

### Map4D

- **Description / Purpose:** Places autocomplete/geocoding for school registration and maps.
- **Integration Method:** `Map4dClient` (`integration.map4d`) called from school registration and map features.

### OpenAI

- **Description / Purpose:** AI assistant completions (with Gemini as alternate provider).
- **Integration Method:** `integration.openai` / `gemini` clients used by AI assistant feature modules.

### VietOCR

- **Description / Purpose:** OCR extraction of commercial amounts from signed contracts.
- **Integration Method:** `VietOcrClient` called from `ContractServiceImpl.extractAmounts`.

### SMS

- **Description / Purpose:** OTP and invitation SMS to parents/staff.
- **Integration Method:** `integration.sms` gateway invoked for OTP and invitation dispatch.

### Redis

- **Description / Purpose:** Cache, rate limits, refresh-token/session auxiliaries, short-lived tickets.
- **Integration Method:** Spring Data Redis / custom stores (e.g. rate limit, realtime tickets).

### Kafka

- **Description / Purpose:** Async event streaming between modules where configured.
- **Integration Method:** `integration.kafka` producers/consumers for decoupled processing.

### PostgreSQL

- **Description / Purpose:** System of record for all 58 domain tables.
- **Integration Method:** Spring Data JPA repositories against `public` schema from `public_backup.sql`.

## 4.2 Algorithms

### 4.2.1 READY gates validation

`OperationPlanReadyValidator.validateReadyGates(plan)` aggregates boolean gates required before `OperationPlanService.lock` can move a plan to READY. Typical gates include roster confirmation, parent FACE consent coverage (G-CONSENT), vehicle/guide assignment, insurance documents, tracker assignment where required, and other ops checklist items (including G16-style field readiness). `readyCheck` returns a structured `ReadyCheckResponse`; lock fails if any mandatory gate is false.

### 4.2.2 FACE consent deadline auto-decline

`FaceConsentDeadlineJob` periodically invokes `FaceConsentDeadlineService.autoDeclineExpired()`. The service queries `authorization_records` (FACE_ATTENDANCE) that remain PENDING past the consent package `deadlineAt`, then persists DENIED (default-deny). Subsequent face enroll/capture calls fail `ConsentGateService.assertFaceGranted`.

### 4.2.3 Telemetry HMAC v2 verification

`TelemetryIngestService` resolves `credentialRef` via `DeviceRegistryService`, recomputes an HMAC over the canonical v2 payload fields with the device secret, and compares it to the provided signature. On success the event is stored in `telemetry_events` and published to realtime tracking consumers; on failure the ingest is rejected without persisting position data.

---

# End of Report 4 - Software Design Specification
