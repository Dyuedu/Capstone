# CAPSTONE PROJECT REPORT

# Report 4 - Software Design Document

## VentourKids - Kids' Tour Booking and Monitoring System (KTBMS)

**Hanoi, August 2026**

---

# Table of Contents

- [I. Record of Changes](#i-record-of-changes)
- [II. Software Design Document](#ii-software-design-document)
  - [1. System Design](#1-system-design)
    - [1.1 System Architecture](#11-system-architecture)
    - [1.2 Package Diagram](#12-package-diagram)
  - [2. Database Design](#2-database-design)
  - [3. Detailed Design](#3-detailed-design)
    - [3.1 Authentication and Account Management](#31-authentication-and-account-management)
    - [3.2 School Booking, Contract and Operation Planning](#32-school-booking-contract-and-operation-planning)
    - [3.3 Roster and Parent FACE Consent](#33-roster-and-parent-face-consent)
    - [3.4 Vehicle Tracking and QR-based Device Replacement](#34-vehicle-tracking-and-qr-based-device-replacement)
    - [3.5 Attendance and Field Execution](#35-attendance-and-field-execution)
    - [3.6 Media, Livestream, Incident and Notification](#36-media-livestream-incident-and-notification)
    - [3.7 Blog, News and Announcements](#37-blog-news-and-announcements)

---

# I. Record of Changes

| Date | A, M, D | In charge | Change Description |
|---|---|---|---|
| 24/06/2026 | A | DuyHV | Create Report 4 Software Design Document in Markdown format. |
| 24/06/2026 | M | DuyHV | Align software design with revised scope: school-managed authorization, vehicle-based tracking, selected individual trackers, and QR-based tracker assignment/replacement. |
| 24/06/2026 | M | DuyHV | Revise ERD to remove group-level GPS tracking target, add tour participants, authorization records, device replacement logs, file resources, notification recipients, and media student tags. |
| 06/08/2026 | M | G70 | Align SDD with current codebase: parent FACE consent (link/OTP + deadline auto-decline), ONLINE/OFFLINE booking + TM contract review, operation-plan state machine and READY gates (G-CONSENT, G16), MQTT/REST telemetry v2 with credentialRef, mandatory GPS/media/livestream tour terms; retire paper-auth-as-primary MVP claim. |
| 06/08/2026 | M | G70 | Rewrite §3 class diagrams: add attributes + methods; show `extends` / `implements` / association / dependency; align names with `ventourkid-api`; add Media/Incident/Notification class diagram in §3.6. |

*A - Added M - Modified D - Deleted*

---

# II. Software Design Document

# 1. System Design

This document describes the technical design of VentourKids as implemented in the current codebase (`ventourkid-api`, `ventourkid-web`, `ventourkid-mobile`). The main design decisions are:

- Parent consent is collected through a **public consent link + OTP**. Only **FACE_ATTENDANCE** is parental opt-in. If the package `deadlineAt` passes with no response, the system **auto-declines** FACE (default-deny). Paper/staff write APIs for FACE are disabled (`AUTHZ_PAPER_DISABLED`).
- **GPS tracking, media, and livestream** are **mandatory tour terms** acknowledged in the consent package; they are not gated by separate MEDIA/LIVESTREAM authorization rows.
- Student group GPS tracking is not implemented. Groups remain operational units for supervision, attendance, and media grouping only.
- Vehicle GPS/LBS tracking is the default location layer. Selected individual trackers (`SELECTED_STUDENT`) may be assigned when Ops requires higher supervision (with school confirmation flag on the assignment).
- QR codes on physical GPS/LBS devices are used for device assignment and field replacement.
- The operational tour identity is **`operation_plans.id`**. Legacy API fields named `tourInstanceId` store that same id (no separate `TourInstance` entity).

## 1.1 System Architecture

The overall architecture is organized around a Spring Boot backend API, a React/Vite web portal, a Flutter mobile application, a relational database, storage services, map services, face recognition, livestream, notification, and AI integrations.

**Figure 1.1: System Architecture**

```plantuml
@startuml
title VentourKids System Architecture
skinparam componentStyle rectangle
skinparam linetype ortho

actor Guest
actor Parent
actor "School Representative" as SchoolRep
actor Teacher
actor "Sales Staff" as Sales
actor "Tour Operator Staff" as Operator
actor "Tour Guide" as Guide
actor "Tour Manager" as Manager
actor Admin
node "GPS/LBS Device" as Device

rectangle "VentourKids Web App\n(React/Vite)" as Web
rectangle "VentourKids Mobile App\n(Flutter)" as Mobile
rectangle "API Gateway / Spring Boot API" as API
database "Relational Database" as DB
database "Redis Cache" as Redis
queue "Notification Queue" as Queue
rectangle "Object Storage\n(Cloudinary/S3)" as Storage
rectangle "Map Provider\n(TrackAsia)" as Map
rectangle "Face Recognition\n(CompreFace)" as Face
rectangle "Livestream Service\n(LiveKit)" as Live
rectangle "Email/Push Service\n(Gmail/FCM)" as Notify
rectangle "AI Assistant\n(Gemini)" as AI

Guest --> Web
SchoolRep --> Web
Sales --> Web
Operator --> Web
Manager --> Web
Admin --> Web

Parent --> Mobile
Teacher --> Mobile
Guide --> Mobile
Mobile --> API
Web --> API

Device --> API : telemetry / HTTPS-MQTT

API --> DB
API --> Redis
API --> Queue
API --> Storage
API --> Map
API --> Face
API --> Live
API --> AI
Queue --> Notify

note right of API
Scope decisions:
- Parent FACE consent via link/OTP; deadline auto-decline.
- GPS/media/livestream = mandatory tour terms.
- GPS/LBS tracking targets vehicles by default.
- Optional SELECTED_STUDENT trackers.
- QR code identifies devices during assignment/replacement.
- operation_plans.id is the tour id.
end note
@enduml
```

### Component Explanation

| No | Component | Description |
|---:|---|---|
| 01 | VentourKids Web App | Web application for Admin, Sales Staff, School Representative, Tour Operator Staff, and Tour Manager. |
| 02 | VentourKids Mobile App | Mobile application for Parent, Teacher, Tour Guide, and authorized Observer. |
| 03 | Spring Boot API | Central backend service that exposes REST APIs, authentication, business workflows, and integrations. |
| 04 | Relational Database | Stores transactional data including accounts, bookings, operation plans, roster, authorization, attendance, tracking, incidents, media, and audit logs. |
| 05 | Redis Cache | Supports OTP, short-lived session/cache data, rate limiting, and realtime state where needed. |
| 06 | Object Storage | Stores uploaded files such as contracts, insurance scans, face samples, media, and incident evidence. |
| 07 | Map Provider | Provides map rendering and route/location visualization. |
| 08 | CompreFace | Processes face embeddings and face matching for attendance support. |
| 09 | LiveKit | Provides livestream session infrastructure. |
| 10 | Notification Service | Sends push/email notifications and fallback alerts. |
| 11 | GPS/LBS Device | Sends telemetry for vehicle tracking or selected student tracking. |

## 1.2 Package Diagram

**Figure 1.2: Backend Package Diagram**

```plantuml
@startuml
title VentourKids Backend Package Diagram
skinparam packageStyle rectangle
skinparam linetype ortho

package "ventourkids-api" {
  package "config" as config
  package "common" as common
  package "identity" as identity
  package "school" as school
  package "booking" as booking
  package "operation" as operation
  package "attendance" as attendance
  package "tracking" as tracking
  package "media" as media
  package "incident" as incident
  package "notification" as notification
  package "report" as report
  package "integration" as integration
}

identity ..> common
school ..> identity
booking ..> school
operation ..> booking
operation ..> school
attendance ..> operation
attendance ..> school
tracking ..> operation
tracking ..> school
media ..> operation
media ..> school
incident ..> attendance
incident ..> tracking
notification ..> incident
notification ..> operation
report ..> operation
report ..> attendance
report ..> incident
integration ..> common

database "Database" as DB
rectangle "External Services" as EXT
config ..> DB
integration ..> EXT
@enduml
```

### Package Descriptions

| No | Package | Description |
|---:|---|---|
| 01 | `ventourkids-api.config` | Spring configuration, security filter chain, OpenAPI, CORS, scheduler, WebSocket, and external client configuration. |
| 02 | `ventourkids-api.common` | Shared constants, base response wrapper, exception handling, audit utilities, validation utilities, and common enums. |
| 03 | `ventourkids-api.identity` | Authentication, account, role, permission, profile, OTP, OAuth, and RBAC services. |
| 04 | `ventourkids-api.school` / roster / authorization | School profiles, roster import (`booking_roster_students`), parent trip links, and FACE consent (`authorization_records`, consent package dispatch). |
| 05 | `ventourkids-api.booking` | Tour request, proposal, booking (ONLINE/OFFLINE), contract (TM review / signed upload), invoice, payment, and refund tracking. |
| 06 | `ventourkids-api.operation` / management.operationplan | Operation plan state machine, checkpoints, vehicles/guides/trackers, prep tasks, insurance (G16), READY gates, and lock-to-READY. |
| 07 | `ventourkids-api.attendance` | Attendance session lifecycle, face attendance integration, manual headcount, override, and attendance summaries. |
| 08 | `ventourkids-api.tracking` | GPS/LBS device inventory, QR-based assignment/replacement, telemetry ingestion, vehicle tracking, selected student tracking, and tracking alerts. |
| 09 | `ventourkids-api.media` | Media upload, moderation, student tagging, visibility filtering, livestream session metadata, and retention handling. |
| 10 | `ventourkids-api.incident` | Incident reporting, evidence handling, escalation, resolution, and missing-student emergency workflow. |
| 11 | `ventourkids-api.notification` | Notification template, policy, priority, recipient delivery status, fallback, and retry handling. |
| 12 | `ventourkids-api.report` | Post-tour reports, analytics, export jobs, and feedback summaries. |
| 13 | `ventourkids-web` | React/Vite web application for Admin, Sales Staff, School Representative, Tour Operator Staff, and Tour Manager. |
| 14 | `ventourkids-mobile` | Flutter mobile application for Parent, Teacher, Tour Guide, and authorized Observer. |

---

# 2. Database Design

The database is designed around bounded contexts: identity and RBAC, school/student roster, booking and operation planning, parent FACE consent (`authorization_records`), attendance, vehicle tracking, selected student tracking, media/livestream, incident, notification, and audit/reporting.

## 2.1 Revised ERD Scope

The ERD has been revised according to the current project scope:

| No | Change Area | Design Decision |
|---:|---|---|
| 01 | Consent / Authorization | Parental opt-in is modeled as `authorization_records` with scope `FACE_ATTENDANCE`. Consent package metadata (including `deadlineAt`) is stored on `operation_plans.parent_consent_package`. GPS/media/livestream are mandatory tour terms, not separate authorization scopes. |
| 02 | Student grouping | `students.tour_group_id` is removed. Student grouping is now tour-specific through roster / group membership on the operation plan. |
| 03 | GPS tracking | `tracker_assignments` supports `VEHICLE` and `SELECTED_STUDENT` targets only. Student groups are not GPS tracking targets. |
| 04 | Device QR | `gps_devices.qr_code_value` identifies physical devices during assignment and replacement. |
| 05 | Device replacement | `device_replacement_logs` records old/new devices, reason, actor, timestamp, and sync status. |
| 06 | Notifications | `notification_recipients` stores per-recipient delivery/read status instead of duplicating status in the notification master record. |
| 07 | Media visibility | `media_student_tags` supports face-tagged media visibility; access is role/assignment/parent-link based (not MEDIA consent rows). |
| 08 | Tour identity | `operation_plans.id` is the tour id. Legacy columns/API fields named `tour_instance_id` / `tourInstanceId` reference the same value. |

## 2.2 Entity Relationship Diagrams

**Figure 2.1: Identity, School and Student ERD**

```plantuml
@startuml
title Identity, School and Student ERD
hide circle
skinparam linetype ortho
skinparam classAttributeIconSize 0

entity "account" as account {
  *id : UUID <<PK>>
  email : varchar <<UK>>
  password_hash : varchar
  full_name : varchar
  phone : varchar
  avatar_url : varchar
  status : enum
  provider : varchar
  provider_user_id : varchar
  last_login_at : timestamp
  created_at : timestamp
  updated_at : timestamp
}

entity "roles" as roles {
  *id : UUID <<PK>>
  code : varchar <<UK>>
  name : varchar
  description : text
  created_at : timestamp
  updated_at : timestamp
}

entity "permissions" as permissions {
  *id : UUID <<PK>>
  code : varchar <<UK>>
  name : varchar
  description : text
  created_at : timestamp
  updated_at : timestamp
}

entity "account_roles" as account_roles {
  *account_id : UUID <<PK>> <<FK>>
  *role_id : UUID <<PK>> <<FK>>
  assigned_at : timestamp
  assigned_by_account_id : UUID <<FK>>
}

entity "role_permissions" as role_permissions {
  *role_id : UUID <<PK>> <<FK>>
  *permission_id : UUID <<PK>> <<FK>>
  granted_at : timestamp
}

entity "parent_profiles" as parent_profiles {
  *id : UUID <<PK>>
  account_id : UUID <<FK>> <<UK>>
  identity_no_masked : varchar
  relation_note : varchar
  emergency_phone : varchar
  verified_at : timestamp
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "teacher_profiles" as teacher_profiles {
  *id : UUID <<PK>>
  account_id : UUID <<FK>> <<UK>>
  school_id : UUID <<FK>>
  employee_code : varchar
  department : varchar
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "school_representative_profiles" as school_representative_profiles {
  *id : UUID <<PK>>
  account_id : UUID <<FK>> <<UK>>
  school_id : UUID <<FK>>
  title : varchar
  verified_at : timestamp
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "sales_staff_profiles" as sales_staff_profiles {
  *id : UUID <<PK>>
  account_id : UUID <<FK>> <<UK>>
  staff_code : varchar
  department : varchar
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "tour_operator_profiles" as tour_operator_profiles {
  *id : UUID <<PK>>
  account_id : UUID <<FK>> <<UK>>
  staff_code : varchar
  department : varchar
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "tour_guide_profiles" as tour_guide_profiles {
  *id : UUID <<PK>>
  account_id : UUID <<FK>> <<UK>>
  guide_code : varchar
  license_no : varchar
  experience_years : int
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "tour_manager_profiles" as tour_manager_profiles {
  *id : UUID <<PK>>
  account_id : UUID <<FK>> <<UK>>
  staff_code : varchar
  department : varchar
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "admin_profiles" as admin_profiles {
  *id : UUID <<PK>>
  account_id : UUID <<FK>> <<UK>>
  admin_level : varchar
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "schools" as schools {
  *id : UUID <<PK>>
  name : varchar
  address : text
  contact_phone : varchar
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "classes" as classes {
  *id : UUID <<PK>>
  school_id : UUID <<FK>>
  name : varchar
  grade_level : varchar
  academic_year : varchar
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "students" as students {
  *id : UUID <<PK>>
  full_name : varchar
  personal_identifier_hash : varchar
  personal_identifier_last4 : varchar
  school_internal_code : varchar
  date_of_birth : date
  gender : enum
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "student_class_enrollments" as student_class_enrollments {
  *id : UUID <<PK>>
  student_id : UUID <<FK>>
  class_id : UUID <<FK>>
  academic_year : varchar
  created_at : timestamp
  updated_at : timestamp
}

entity "parent_child_links" as parent_child_links {
  *id : UUID <<PK>>
  parent_profile_id : UUID <<FK>>
  student_id : UUID <<FK>>
  link_status : enum
  created_at : timestamp
}

roles ||--o{ account_roles
account ||--o{ account_roles
roles ||--o{ role_permissions
permissions ||--o{ role_permissions
account ||--o{ parent_profiles
account ||--o{ teacher_profiles
account ||--o{ school_representative_profiles
account ||--o{ sales_staff_profiles
account ||--o{ tour_operator_profiles
account ||--o{ tour_guide_profiles
account ||--o{ tour_manager_profiles
account ||--o{ admin_profiles
schools ||--o{ classes
schools ||--o{ teacher_profiles
schools ||--o{ school_representative_profiles
students ||--o{ student_class_enrollments
classes ||--o{ student_class_enrollments
parent_profiles ||--o{ parent_child_links
students ||--o{ parent_child_links
@enduml
```

**Figure 2.2: Booking and Operation Planning ERD**

```plantuml
@startuml
title Booking and Operation Planning ERD
hide circle
skinparam linetype ortho
skinparam classAttributeIconSize 0

entity "destinations" as destinations {
  *id : UUID <<PK>>
  name : varchar
  address : text
  capacity : int
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "activities" as activities {
  *id : UUID <<PK>>
  destination_id : UUID <<FK>>
  name : varchar
  description : text
  duration_minutes : int
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "tour_packages" as tour_packages {
  *id : UUID <<PK>>
  destination_id : UUID <<FK>>
  name : varchar
  target_grade : varchar
  description : text
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "tour_package_items" as tour_package_items {
  *id : UUID <<PK>>
  package_id : UUID <<FK>>
  destination_id : UUID <<FK>>
  activity_id : UUID <<FK>>
  sequence_no : int
  estimated_duration_minutes : int
}

entity "tour_request_items" as tour_request_items {
  *id : UUID <<PK>>
  tour_request_id : UUID <<FK>>
  destination_id : UUID <<FK>>
  activity_id : UUID <<FK>>
  created_at : timestamp
  updated_at : timestamp
}

entity "transport_providers" as transport_providers {
  *id : UUID <<PK>>
  name : varchar
  contact_phone : varchar
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "vehicles" as vehicles {
  *id : UUID <<PK>>
  provider_id : UUID <<FK>>
  license_plate : varchar <<UK>>
  vehicle_type : enum
  seat_capacity : int
  driver_name : varchar
  driver_phone : varchar
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "tour_requests" as tour_requests {
  *id : UUID <<PK>>
  requested_by_profile_id : UUID <<FK>>
  created_by_sales_profile_id : UUID <<FK>>
  package_id : UUID <<FK>>
  request_type : enum
  expected_student_count : int
  desired_date : date
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "bookings" as bookings {
  *id : UUID <<PK>>
  tour_request_id : UUID <<FK>>
  confirmed_by_profile_id : UUID <<FK>>
  status : enum
  confirmed_at : timestamp
  created_at : timestamp
  updated_at : timestamp
}

entity "contracts" as contracts {
  *id : UUID <<PK>>
  booking_id : UUID <<FK>>
  uploaded_by_sales_profile_id : UUID <<FK>>
  file_id : UUID <<FK>>
  contract_no : varchar <<UK>>
  contract_type : enum
  status : enum
  signed_at : timestamp
  created_at : timestamp
  updated_at : timestamp
}

entity "invoices" as invoices {
  *id : UUID <<PK>>
  booking_id : UUID <<FK>>
  amount : decimal
  due_date : date
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "payments" as payments {
  *id : UUID <<PK>>
  invoice_id : UUID <<FK>>
  amount : decimal
  method : varchar
  evidence_file_id : UUID <<FK>>
  status : enum
  paid_at : timestamp
  created_at : timestamp
}

entity "operation_plans" as operation_plans {
  *id : UUID <<PK>>
  booking_id : UUID <<FK>>
  prepared_by_operator_profile_id : UUID <<FK>>
  approved_by_manager_profile_id : UUID <<FK>>
  status : enum
  frozen_at : timestamp
  created_at : timestamp
  updated_at : timestamp
}

entity "itinerary_items" as itinerary_items {
  *id : UUID <<PK>>
  operation_plan_id : UUID <<FK>>
  destination_id : UUID <<FK>>
  activity_id : UUID <<FK>>
  title : varchar
  start_time : timestamp
  end_time : timestamp
  sequence_no : int
  status : enum
}

entity "tour_groups" as tour_groups {
  *id : UUID <<PK>>
  operation_plan_id : UUID <<FK>>
  name : varchar
  guide_profile_id : UUID <<FK>>
  teacher_profile_id : UUID <<FK>>
  vehicle_id : UUID <<FK>>
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "tour_participants" as tour_participants {
  *id : UUID <<PK>>
  operation_plan_id : UUID <<FK>>
  student_id : UUID <<FK>>
  participant_code : varchar
  participation_status : enum
  boarding_status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "tour_group_members" as tour_group_members {
  *id : UUID <<PK>>
  tour_group_id : UUID <<FK>>
  tour_participant_id : UUID <<FK>>
  assigned_at : timestamp
  status : enum
}

entity "operation_checklists" as operation_checklists {
  *id : UUID <<PK>>
  operation_plan_id : UUID <<FK>>
  item_name : varchar
  status : enum
  checked_at : timestamp
}

entity "file_resources" as file_resources {
  *id : UUID <<PK>>
  owner_account_id : UUID <<FK>>
  file_name : varchar
  file_url : text
  content_type : varchar
  size_bytes : bigint
  storage_provider : enum
  status : enum
  created_at : timestamp
}

destinations ||--o{ activities
destinations ||--o{ tour_package_items
tour_packages ||--o{ tour_package_items
tour_requests ||--o{ tour_request_items
destinations ||--o{ tour_request_items
transport_providers ||--o{ vehicles
tour_requests ||--o{ bookings
bookings ||--o{ contracts
file_resources ||--o{ contracts
bookings ||--o{ invoices
invoices ||--o{ payments
bookings ||--o{ operation_plans
operation_plans ||--o{ itinerary_items
operation_plans ||--o{ tour_groups
vehicles ||--o{ tour_groups
operation_plans ||--o{ tour_participants
tour_groups ||--o{ tour_group_members
tour_participants ||--o{ tour_group_members
operation_plans ||--o{ operation_checklists
@enduml
```

**Figure 2.3: Authorization, Attendance and Face Data ERD**

```plantuml
@startuml
title Authorization, Attendance and Face Data ERD
hide circle
skinparam linetype ortho
skinparam classAttributeIconSize 0

entity "students" as students {
  *id : UUID <<PK>>
  full_name : varchar
  personal_identifier_hash : varchar
  personal_identifier_last4 : varchar
  school_internal_code : varchar
  date_of_birth : date
  gender : enum
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "tour_participants" as tour_participants {
  *id : UUID <<PK>>
  operation_plan_id : UUID <<FK>>
  student_id : UUID <<FK>>
  participant_code : varchar
  participation_status : enum
  boarding_status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "file_resources" as file_resources {
  *id : UUID <<PK>>
  owner_account_id : UUID <<FK>>
  file_name : varchar
  file_url : text
  content_type : varchar
  size_bytes : bigint
  storage_provider : enum
  status : enum
  created_at : timestamp
}

entity "student_documents" as student_documents {
  *id : UUID <<PK>>
  student_id : UUID <<FK>>
  tour_participant_id : UUID <<FK>>
  file_id : UUID <<FK>>
  document_type : enum
  review_status : enum
  reviewed_by_account_id : UUID <<FK>>
  reviewed_at : timestamp
  note : text
  created_at : timestamp
  updated_at : timestamp
}

entity "authorization_records" as authorization_records {
  *id : UUID <<PK>>
  operation_plan_id : UUID <<FK>>
  roster_student_id : UUID <<FK>>
  scope : enum
  authorized : boolean
  confirmation_channel : varchar
  confirmed_at : timestamp
  consent_proof : jsonb
  superseded_at : timestamp
  created_at : timestamp
}

entity "parent_links" as parent_links {
  *id : UUID <<PK>>
  operation_plan_id : UUID <<FK>>
  roster_student_id : UUID <<FK>>
  link_type : varchar
  status : varchar
  attrs : jsonb
  created_at : timestamp
  updated_at : timestamp
}

entity "health_notes" as health_notes {
  *id : UUID <<PK>>
  student_id : UUID <<FK>>
  created_by_account_id : UUID <<FK>>
  note_type : enum
  encrypted_note : text
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

' Current implementation note: face_enrollments/face_samples/face_embeddings
' are conceptual legacy entities. Physical implementation uses
' booking_roster_students + face_embedding as defined in
' 04-Implement/face-filter/KTBMS-FACE-MEDIA-SHARED-CORE.md.
entity "face_enrollments" as face_enrollments {
  *id : UUID <<PK>>
  student_id : UUID <<FK>>
  created_by_account_id : UUID <<FK>>
  status : enum
  sample_count : int
  enrolled_at : timestamp
  created_at : timestamp
  updated_at : timestamp
}

entity "face_samples" as face_samples {
  *id : UUID <<PK>>
  enrollment_id : UUID <<FK>>
  image_file_url : text
  cropped_face_url : text
  quality_score : decimal
  liveness_score : decimal
  pose_yaw : decimal
  pose_pitch : decimal
  pose_roll : decimal
  created_at : timestamp
}

entity "face_embeddings" as face_embeddings {
  *id : UUID <<PK>>
  sample_id : UUID <<FK>>
  model_name : varchar
  model_version : varchar
  embedding_dimension : int
  embedding_vector : vector
  vector_hash : varchar
  storage_type : enum
  created_at : timestamp
}

entity "attendance_sessions" as attendance_sessions {
  *id : UUID <<PK>>
  operation_plan_id : UUID <<FK>>
  itinerary_item_id : UUID <<FK>>
  tour_group_id : UUID <<FK>>
  checkpoint_name : varchar
  session_type : enum
  created_by_account_id : UUID <<FK>>
  created_at : timestamp
  closed_at : timestamp
}

entity "attendance_records" as attendance_records {
  *id : UUID <<PK>>
  session_id : UUID <<FK>>
  tour_participant_id : UUID <<FK>>
  student_id : UUID <<FK>>
  status : enum
  method : enum
  confidence_score : decimal
  confirmed_by_account_id : UUID <<FK>>
  note : text
  created_at : timestamp
}

entity "offline_operations" as offline_operations {
  *id : UUID <<PK>>
  actor_account_id : UUID <<FK>>
  operation_plan_id : UUID <<FK>>
  operation_type : enum
  payload_json : text
  sync_status : enum
  created_at : timestamp
  synced_at : timestamp
}

students ||--o{ health_notes
students ||--o{ face_enrollments
face_enrollments ||--o{ face_samples
face_samples ||--o{ face_embeddings
students ||--o{ tour_participants
file_resources ||--o{ student_documents
students ||--o{ student_documents
tour_participants ||--o{ student_documents
tour_participants ||--o{ authorization_records
operation_plans ||--o{ authorization_records
operation_plans ||--o{ parent_links
attendance_sessions ||--o{ attendance_records
tour_participants ||--o{ attendance_records
students ||--o{ attendance_records
@enduml
```

**Figure 2.4: Vehicle and Selected Student Tracking ERD**

```plantuml
@startuml
title Vehicle and Selected Student Tracking ERD
hide circle
skinparam linetype ortho
skinparam classAttributeIconSize 0

entity "operation_plans" as operation_plans {
  *id : UUID <<PK>>
  booking_id : UUID <<FK>>
  prepared_by_operator_profile_id : UUID <<FK>>
  approved_by_manager_profile_id : UUID <<FK>>
  status : enum
  frozen_at : timestamp
  created_at : timestamp
  updated_at : timestamp
}

entity "vehicles" as vehicles {
  *id : UUID <<PK>>
  provider_id : UUID <<FK>>
  license_plate : varchar <<UK>>
  vehicle_type : enum
  seat_capacity : int
  driver_name : varchar
  driver_phone : varchar
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "tour_participants" as tour_participants {
  *id : UUID <<PK>>
  operation_plan_id : UUID <<FK>>
  student_id : UUID <<FK>>
  participant_code : varchar
  participation_status : enum
  boarding_status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "gps_devices" as gps_devices {
  *id : UUID <<PK>>
  device_code : varchar <<UK>>
  qr_code_value : varchar <<UK>>
  imei : varchar
  sim_number : varchar
  device_type : enum
  status : enum
  battery_level : int
  last_seen_at : timestamp
  created_at : timestamp
  updated_at : timestamp
}

entity "tracker_assignments" as tracker_assignments {
  *id : UUID <<PK>>
  device_id : UUID <<FK>>
  operation_plan_id : UUID <<FK>>
  target_type : enum
  vehicle_id : UUID <<FK>>
  tour_participant_id : UUID <<FK>>
  assigned_by_account_id : UUID <<FK>>
  reason : text
  assigned_at : timestamp
  unassigned_at : timestamp
  status : enum
}

entity "device_replacement_logs" as device_replacement_logs {
  *id : UUID <<PK>>
  operation_plan_id : UUID <<FK>>
  target_type : enum
  target_assignment_id : UUID <<FK>>
  old_device_id : UUID <<FK>>
  new_device_id : UUID <<FK>>
  replaced_by_account_id : UUID <<FK>>
  replacement_reason : enum
  note : text
  sync_status : enum
  replaced_at : timestamp
}

entity "telemetry_events" as telemetry_events {
  *id : UUID <<PK>>
  device_id : UUID <<FK>>
  assignment_id : UUID <<FK>>
  latitude : decimal
  longitude : decimal
  accuracy_meters : decimal
  source_type : enum
  battery_level : int
  signal_quality : int
  recorded_at : timestamp
  received_at : timestamp
}

entity "tracking_alerts" as tracking_alerts {
  *id : UUID <<PK>>
  assignment_id : UUID <<FK>>
  alert_type : enum
  severity : enum
  message : text
  status : enum
  created_at : timestamp
  resolved_at : timestamp
}

operation_plans ||--o{ tour_participants
gps_devices ||--o{ tracker_assignments
operation_plans ||--o{ tracker_assignments
vehicles ||--o{ tracker_assignments
tour_participants ||--o{ tracker_assignments
tracker_assignments ||--o{ device_replacement_logs
gps_devices ||--o{ device_replacement_logs
tracker_assignments ||--o{ telemetry_events
gps_devices ||--o{ telemetry_events
tracker_assignments ||--o{ tracking_alerts
@enduml
```

**Figure 2.5: Incident, Media, Notification and Report ERD**

```plantuml
@startuml
title Incident, Media, Notification and Report ERD
hide circle
skinparam linetype ortho
skinparam classAttributeIconSize 0

entity "operation_plans" as operation_plans {
  *id : UUID <<PK>>
  booking_id : UUID <<FK>>
  prepared_by_operator_profile_id : UUID <<FK>>
  approved_by_manager_profile_id : UUID <<FK>>
  status : enum
  frozen_at : timestamp
  created_at : timestamp
  updated_at : timestamp
}

entity "tour_groups" as tour_groups {
  *id : UUID <<PK>>
  operation_plan_id : UUID <<FK>>
  name : varchar
  guide_profile_id : UUID <<FK>>
  teacher_profile_id : UUID <<FK>>
  vehicle_id : UUID <<FK>>
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "tour_participants" as tour_participants {
  *id : UUID <<PK>>
  operation_plan_id : UUID <<FK>>
  student_id : UUID <<FK>>
  participant_code : varchar
  participation_status : enum
  boarding_status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "incidents" as incidents {
  *id : UUID <<PK>>
  operation_plan_id : UUID <<FK>>
  tour_group_id : UUID <<FK>>
  tour_participant_id : UUID <<FK>>
  reported_by_account_id : UUID <<FK>>
  severity : enum
  incident_type : enum
  description : text
  status : enum
  created_at : timestamp
  updated_at : timestamp
  resolved_at : timestamp
}

entity "incident_updates" as incident_updates {
  *id : UUID <<PK>>
  incident_id : UUID <<FK>>
  updated_by_account_id : UUID <<FK>>
  update_note : text
  status : enum
  created_at : timestamp
}

entity "media_items" as media_items {
  *id : UUID <<PK>>
  operation_plan_id : UUID <<FK>>
  tour_group_id : UUID <<FK>>
  uploaded_by_account_id : UUID <<FK>>
  file_url : text
  media_type : enum
  visibility_status : enum
  review_status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "media_review_requests" as media_review_requests {
  *id : UUID <<PK>>
  media_item_id : UUID <<FK>>
  requested_by_account_id : UUID <<FK>>
  reason : text
  status : enum
  reviewed_by_account_id : UUID <<FK>>
  created_at : timestamp
  reviewed_at : timestamp
}

entity "media_student_tags" as media_student_tags {
  *id : UUID <<PK>>
  media_item_id : UUID <<FK>>
  tour_participant_id : UUID <<FK>>
  tag_status : enum
  tagged_by_account_id : UUID <<FK>>
  created_at : timestamp
}

entity "livestream_sessions" as livestream_sessions {
  *id : UUID <<PK>>
  operation_plan_id : UUID <<FK>>
  tour_group_id : UUID <<FK>>
  started_by_account_id : UUID <<FK>>
  livekit_room_id : varchar
  status : enum
  started_at : timestamp
  ended_at : timestamp
  recording_url : text
}

entity "notifications" as notifications {
  *id : UUID <<PK>>
  type : enum
  title : varchar
  content : text
  priority : enum
  created_at : timestamp
}

entity "notification_recipients" as notification_recipients {
  *id : UUID <<PK>>
  notification_id : UUID <<FK>>
  recipient_account_id : UUID <<FK>>
  channel : enum
  delivery_status : enum
  read_at : timestamp
  sent_at : timestamp
  created_at : timestamp
}

entity "notification_templates" as notification_templates {
  *id : UUID <<PK>>
  code : varchar <<UK>>
  channel : enum
  title_template : varchar
  body_template : text
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "audit_logs" as audit_logs {
  *id : UUID <<PK>>
  actor_account_id : UUID <<FK>>
  action : varchar
  target_type : varchar
  target_id : UUID
  ip_address : varchar
  user_agent : text
  created_at : timestamp
}

entity "report_exports" as report_exports {
  *id : UUID <<PK>>
  operation_plan_id : UUID <<FK>>
  requested_by_account_id : UUID <<FK>>
  report_type : enum
  file_url : text
  status : enum
  created_at : timestamp
  completed_at : timestamp
}

entity "feedbacks" as feedbacks {
  *id : UUID <<PK>>
  operation_plan_id : UUID <<FK>>
  submitted_by_account_id : UUID <<FK>>
  rating : int
  comment : text
  target_type : enum
  created_at : timestamp
}

operation_plans ||--o{ tour_groups
operation_plans ||--o{ tour_participants
operation_plans ||--o{ incidents
tour_groups ||--o{ incidents
tour_participants ||--o{ incidents
incidents ||--o{ incident_updates
operation_plans ||--o{ media_items
tour_groups ||--o{ media_items
media_items ||--o{ media_review_requests
media_items ||--o{ media_student_tags
tour_participants ||--o{ media_student_tags
operation_plans ||--o{ livestream_sessions
tour_groups ||--o{ livestream_sessions
notifications ||--o{ notification_recipients
operation_plans ||--o{ report_exports
operation_plans ||--o{ feedbacks
@enduml
```

## 2.3 Table Descriptions

| No | Table | Description |
|---:|---|---|
| 01 | `account` | Stores authenticated user accounts and login identity information.<br>Primary keys: `id`<br>Foreign keys: `-` |
| 02 | `roles` | Defines system roles used by RBAC.<br>Primary keys: `id`<br>Foreign keys: `-` |
| 03 | `permissions` | Defines granular permissions by module/action.<br>Primary keys: `id`<br>Foreign keys: `-` |
| 04 | `account_roles` | Maps accounts to roles.<br>Primary keys: `account_id, role_id`<br>Foreign keys: `account_id, role_id, assigned_by_account_id` |
| 05 | `role_permissions` | Maps roles to permissions.<br>Primary keys: `role_id, permission_id`<br>Foreign keys: `role_id, permission_id` |
| 06 | `parent_profiles` | Stores parent or guardian profile data linked to an account.<br>Primary keys: `id`<br>Foreign keys: `account_id` |
| 07 | `teacher_profiles` | Stores teacher or school supervisor profile data.<br>Primary keys: `id`<br>Foreign keys: `account_id, school_id` |
| 08 | `school_representative_profiles` | Stores school representative profile data.<br>Primary keys: `id`<br>Foreign keys: `account_id, school_id` |
| 09 | `sales_staff_profiles` | Stores sales staff profile data.<br>Primary keys: `id`<br>Foreign keys: `account_id` |
| 10 | `tour_operator_profiles` | Stores tour operator staff profile data.<br>Primary keys: `id`<br>Foreign keys: `account_id` |
| 11 | `tour_guide_profiles` | Stores tour guide profile data.<br>Primary keys: `id`<br>Foreign keys: `account_id` |
| 12 | `tour_manager_profiles` | Stores tour manager profile data.<br>Primary keys: `id`<br>Foreign keys: `account_id` |
| 13 | `admin_profiles` | Stores administrator profile data.<br>Primary keys: `id`<br>Foreign keys: `account_id` |
| 14 | `schools` | Stores school master data.<br>Primary keys: `id`<br>Foreign keys: `-` |
| 15 | `classes` | Stores class/group information under a school.<br>Primary keys: `id`<br>Foreign keys: `school_id` |
| 16 | `students` | Stores student identity and privacy-safe identifiers. It no longer stores tour_group_id.<br>Primary keys: `id`<br>Foreign keys: `-` |
| 17 | `student_class_enrollments` | Maps students to school classes over time.<br>Primary keys: `id`<br>Foreign keys: `student_id, class_id` |
| 18 | `parent_child_links` | Stores verified links between parents and students.<br>Primary keys: `id`<br>Foreign keys: `parent_profile_id, student_id` |
| 19 | `health_notes` | Stores permitted health, allergy, medication, or safety notes.<br>Primary keys: `id`<br>Foreign keys: `student_id, created_by_account_id` |
| 20 | `face_enrollments` | Conceptual legacy entity for face enrollment sessions. Current implementation uses `booking_roster_students` enrollment/profile fields.<br>Primary keys: `id`<br>Foreign keys: `student_id, created_by_account_id` |
| 21 | `face_samples` | Conceptual legacy entity for face image metadata. Current implementation stores image metadata in `document_metadata` and profile URL on `booking_roster_students`.<br>Primary keys: `id`<br>Foreign keys: `enrollment_id` |
| 22 | `face_embeddings` | Conceptual legacy entity for face recognition vectors. Current implementation uses `face_embedding.roster_student_id -> booking_roster_students.id`.<br>Primary keys: `id`<br>Foreign keys: `sample_id` |
| 23 | `destinations` | Stores destination partner and venue information.<br>Primary keys: `id`<br>Foreign keys: `-` |
| 24 | `activities` | Stores activities available at destinations.<br>Primary keys: `id`<br>Foreign keys: `destination_id` |
| 25 | `tour_packages` | Stores reusable tour package definitions.<br>Primary keys: `id`<br>Foreign keys: `destination_id` |
| 26 | `tour_package_items` | Stores package itinerary/destination items.<br>Primary keys: `id`<br>Foreign keys: `package_id, destination_id, activity_id` |
| 27 | `tour_request_items` | Stores requested destinations or activities for a tour request.<br>Primary keys: `id`<br>Foreign keys: `tour_request_id, destination_id, activity_id` |
| 28 | `transport_providers` | Stores transport supplier information.<br>Primary keys: `id`<br>Foreign keys: `-` |
| 29 | `tour_requests` | Stores school-led tour requests.<br>Primary keys: `id`<br>Foreign keys: `requested_by_profile_id, created_by_sales_profile_id, package_id` |
| 30 | `bookings` | Stores confirmed booking records converted from school requests.<br>Primary keys: `id`<br>Foreign keys: `tour_request_id, confirmed_by_profile_id` |
| 31 | `invoices` | Stores invoices for school bookings.<br>Primary keys: `id`<br>Foreign keys: `booking_id` |
| 32 | `payments` | Stores payment/refund tracking records.<br>Primary keys: `id`<br>Foreign keys: `invoice_id, evidence_file_id` |
| 33 | `vehicles` | Stores vehicles, capacity, driver data, and operational status.<br>Primary keys: `id`<br>Foreign keys: `provider_id` |
| 34 | `contracts` | Stores contract metadata and linked contract file resources.<br>Primary keys: `id`<br>Foreign keys: `booking_id, uploaded_by_sales_profile_id, file_id` |
| 35 | `operation_plans` | Stores operational plan for a confirmed tour booking.<br>Primary keys: `id`<br>Foreign keys: `booking_id, prepared_by_operator_profile_id, approved_by_manager_profile_id` |
| 36 | `itinerary_items` | Stores detailed timetable and checkpoint/activity items.<br>Primary keys: `id`<br>Foreign keys: `operation_plan_id, destination_id, activity_id` |
| 37 | `tour_groups` | Stores operational groups for supervision, vehicle assignment, attendance, and handover. It is not a GPS tracking target.<br>Primary keys: `id`<br>Foreign keys: `operation_plan_id, guide_profile_id, teacher_profile_id, vehicle_id` |
| 38 | `tour_participants` | Stores tour-specific student participation records.<br>Primary keys: `id`<br>Foreign keys: `operation_plan_id, student_id` |
| 39 | `tour_group_members` | Maps tour participants into operational groups.<br>Primary keys: `id`<br>Foreign keys: `tour_group_id, tour_participant_id` |
| 40 | `operation_checklists` | Stores readiness checklist items before tour execution.<br>Primary keys: `id`<br>Foreign keys: `operation_plan_id` |
| 41 | `file_resources` | Stores uploaded file metadata across documents, contracts, evidence, and reports.<br>Primary keys: `id`<br>Foreign keys: `owner_account_id` |
| 42 | `student_documents` | Stores student/tour-related document records and review status.<br>Primary keys: `id`<br>Foreign keys: `student_id, tour_participant_id, file_id, reviewed_by_account_id` |
| 43 | `authorization_records` | Stores FACE_ATTENDANCE decisions (authorized true/false) per roster student and operation plan. Channels include `PARENT_ONLINE` and `DEADLINE_TIMEOUT`. Primary keys: `id`. Foreign keys: `operation_plan_id, roster_student_id`. |
| 44 | `parent_links` | Trip-scoped parent invitation/consent delivery state (`attrs.consentStatus`, tokens). Primary keys: `id`. Foreign keys: `operation_plan_id, roster_student_id`. |
| 45 | `attendance_sessions` | Stores checkpoint/activity attendance sessions.<br>Primary keys: `id`<br>Foreign keys: `operation_plan_id, itinerary_item_id, tour_group_id, created_by_account_id` |
| 46 | `attendance_records` | Stores student attendance results and manual/face confirmation information.<br>Primary keys: `id`<br>Foreign keys: `session_id, tour_participant_id, student_id, confirmed_by_account_id` |
| 47 | `offline_operations` | Stores offline actions pending synchronization.<br>Primary keys: `id`<br>Foreign keys: `actor_account_id, operation_plan_id` |
| 48 | `gps_devices` | Stores GPS/LBS device inventory, QR identification values, SIM/IMEI, and status.<br>Primary keys: `id`<br>Foreign keys: `-` |
| 49 | `tracker_assignments` | Stores active/historical tracker assignment to a vehicle or selected student only.<br>Primary keys: `id`<br>Foreign keys: `device_id, operation_plan_id, vehicle_id, tour_participant_id, assigned_by_account_id` |
| 50 | `device_replacement_logs` | Stores QR-based tracker replacement history in the field.<br>Primary keys: `id`<br>Foreign keys: `operation_plan_id, target_assignment_id, old_device_id, new_device_id, replaced_by_account_id` |
| 51 | `telemetry_events` | Stores GPS/LBS telemetry data accepted from devices.<br>Primary keys: `id`<br>Foreign keys: `device_id, assignment_id` |
| 52 | `tracking_alerts` | Stores tracking-related alerts such as low battery, offline device, or abnormal movement.<br>Primary keys: `id`<br>Foreign keys: `assignment_id` |
| 53 | `incidents` | Stores incident records during field execution.<br>Primary keys: `id`<br>Foreign keys: `operation_plan_id, tour_group_id, tour_participant_id, reported_by_account_id` |
| 54 | `incident_updates` | Stores incident handling timeline updates.<br>Primary keys: `id`<br>Foreign keys: `incident_id, updated_by_account_id` |
| 55 | `media_items` | Stores uploaded tour media metadata.<br>Primary keys: `id`<br>Foreign keys: `operation_plan_id, tour_group_id, uploaded_by_account_id` |
| 56 | `media_review_requests` | Stores moderation decisions for uploaded media.<br>Primary keys: `id`<br>Foreign keys: `media_item_id, requested_by_account_id, reviewed_by_account_id` |
| 57 | `media_student_tags` | Stores optional links between media and roster students for face-tagged galleries and parent visibility.<br>Primary keys: `id`<br>Foreign keys: `media_item_id, tour_participant_id / roster_student_id, tagged_by_account_id` |
| 58 | `livestream_sessions` | Stores livestream room, recording, and retention metadata.<br>Primary keys: `id`<br>Foreign keys: `operation_plan_id, tour_group_id, started_by_account_id` |
| 59 | `notifications` | Stores notification message metadata.<br>Primary keys: `id`<br>Foreign keys: `-` |
| 60 | `notification_recipients` | Stores per-recipient notification delivery/read status.<br>Primary keys: `id`<br>Foreign keys: `notification_id, recipient_account_id` |
| 61 | `notification_templates` | Stores reusable notification templates.<br>Primary keys: `id`<br>Foreign keys: `-` |
| 62 | `audit_logs` | Stores security and business audit records.<br>Primary keys: `id`<br>Foreign keys: `actor_account_id` |
| 63 | `report_exports` | Stores report export jobs and files.<br>Primary keys: `id`<br>Foreign keys: `operation_plan_id, requested_by_account_id` |
| 64 | `feedbacks` | Stores post-tour feedback records.<br>Primary keys: `id`<br>Foreign keys: `operation_plan_id, submitted_by_account_id` |

---

# 3. Detailed Design

The detailed design focuses on the main workflows that have high business value and direct impact on safety, consent, and field operation. End-to-end flow:

```mermaid
flowchart LR
  booking[Booking_Proposal_Contract] --> prep[Roster_Consent_OpPlan]
  prep --> ready[APPROVED_lock_READY]
  ready --> field[IN_PROGRESS_Attendance_Tracking]
  field --> close[Closing_COMPLETED]
```

## 3.1 Authentication and Account Management

This feature handles login, account access, RBAC validation, profile access, and audit logging. All protected APIs require a valid JWT and role/permission checks.

### 3.1.1 Class Diagram

**Figure 3.1: Authentication and Account Management Class Diagram**

> **Relationship legend:** `<|--` extends · `<|..` implements · `-->` association · `o--` aggregation · `..>` dependency

```plantuml
@startuml
title Authentication and Account Management - Class Diagram
skinparam classAttributeIconSize 0
skinparam ClassHeaderBackgroundColor #D5E8F0
hide circle

interface "JpaRepository<T,ID>" as JpaRepository <<Spring>> {
  + save(entity: T): T
  + findById(id: ID): Optional<T>
  + findAll(): List<T>
  + delete(entity: T): void
}

abstract class OncePerRequestFilter <<Spring Security>> {
  # {abstract} doFilterInternal(...): void
}

enum AccountStatus {
  ACTIVE
  LOCKED
  SUSPENDED
  DEACTIVATED
  ANONYMIZED
  PENDING_SCHOOL_REVIEW
}

enum AccountRole {
  PARENT
  ADMIN
  SCHOOL_REPRESENTATIVE
  SALES_STAFF
  TOUR_MANAGER
  TOUR_OPERATOR_STAFF
  TEACHER
  TOUR_GUIDE
}

enum AuthProvider {
  LOCAL
  GOOGLE
}

class Account <<Entity>> {
  - id: UUID
  - phoneNumber: String
  - email: String
  - passwordHash: String
  - authProvider: AuthProvider
  - fullName: String
  - status: AccountStatus
  - mustChangePassword: boolean
  - termsAcceptedAt: Instant
  - invitationActivatedAt: Instant
  - createdAt: Instant
  - updatedAt: Instant
}

class Role <<Entity>> {
  - id: UUID
  - code: String
  - name: String
  - description: String
  - systemRole: boolean
  - permissions: List<String>
}

class Permission <<Entity>> {
  - id: UUID
  - code: String
  - name: String
  - description: String
  --
  + {static} stableId(code: String): UUID
}

class AccountRoleAssignment <<Entity>> {
  - id: AccountRoleId
  - account: Account
  - role: Role
  - assignedAt: Instant
}

class AuditLog <<Entity>> {
  - id: UUID
  - domain: String
  - action: String
  - actorAccountId: UUID
  - targetId: UUID
  - targetType: String
  - fromStatus: String
  - toStatus: String
  - reason: String
  - payload: String
  - createdAt: Instant
  --
  + {static} of(...): AuditLog
}

Account "1" o-- "0..*" AccountRoleAssignment
Role "1" o-- "0..*" AccountRoleAssignment
Account ..> AccountStatus
Account ..> AuthProvider
Role ..> AccountRole : code

interface AccountRepository {
  + findByEmail(email: String): Optional<Account>
  + findByPhoneNumber(phone: String): Optional<Account>
}
interface RoleRepository {
  + findByCode(code: String): Optional<Role>
}
interface AccountRoleAssignmentRepository {
  + findByAccountId(accountId: UUID): List<AccountRoleAssignment>
}
interface AuditLogRepository {
  + findByActorAccountId(actorId: UUID): List<AuditLog>
}

JpaRepository <|-- AccountRepository
JpaRepository <|-- RoleRepository
JpaRepository <|-- AccountRoleAssignmentRepository
JpaRepository <|-- AuditLogRepository
AccountRepository ..> Account : manages
RoleRepository ..> Role : manages
AccountRoleAssignmentRepository ..> AccountRoleAssignment : manages
AuditLogRepository ..> AuditLog : manages

class AuthController <<RestController>> {
  --
  + sendRegisterOtp(request): ApiResponse
  + register(request): ApiResponse
  + login(request): ApiResponse
  + googleLogin(request): ApiResponse
  + session(auth): ApiResponse
  + refresh(request): ApiResponse
  + logout(request): ApiResponse
}

class ProfileController <<RestController>> {
  --
  + getOwnProfile(auth): ApiResponse
  + updateOwnProfile(auth, request): ApiResponse
}

class AccountAdminController <<RestController>> {
  --
  + listAccounts(...): ApiResponse
  + createStaffAccount(request): ApiResponse
  + lockAccount(accountId): ApiResponse
  + unlockAccount(accountId): ApiResponse
  + changeRole(accountId, roleCode): ApiResponse
}

class AuthService <<Service>> {
  - accountRepository: AccountRepository
  - jwtTokenProvider: JwtTokenProvider
  - jwtBlacklistService: JwtBlacklistService
  - passwordEncoder: PasswordEncoder
  - auditLogRepository: AuditLogRepository
  --
  + sendRegisterOtp(request): void
  + register(request): AuthResponse
  + login(request): AuthResponse
  + googleLogin(request): AuthResponse
  + refresh(request): AuthResponse
  + logout(request): void
  + getSession(accountId): SessionResponse
  + resetPassword(request): void
}

class ProfileService <<Service>> {
  - accountRepository: AccountRepository
  --
  + getOwnProfile(accountId: UUID): ProfileResponse
  + updateOwnProfile(accountId: UUID, request): ProfileResponse
}

class AccountManagementService <<Service>> {
  - accountRepository: AccountRepository
  - roleRepository: RoleRepository
  - assignmentRepository: AccountRoleAssignmentRepository
  --
  + listAccounts(...): Page<Account>
  + createStaffAccount(request): Account
  + lockAccount(accountId: UUID): Account
  + unlockAccount(accountId: UUID): Account
  + changeRole(accountId: UUID, roleCode: String): Account
}

class JwtTokenProvider <<Component>> {
  - properties: JwtProperties
  - accessKey: SecretKey
  --
  + generateAccessToken(account, roles): String
  + generateChallengeToken(...): String
  + parse(token: String): Claims
  + extractJti(token: String): String
}

class JwtBlacklistService <<Service>> {
  - redisTemplate: RedisTemplate
  --
  + blacklist(jti: String, ttl: Duration): void
  + isBlacklisted(jti: String): boolean
}

class JwtAuthenticationFilter {
  - jwtTokenProvider: JwtTokenProvider
  - jwtBlacklistService: JwtBlacklistService
  --
  # doFilterInternal(...): void
}

OncePerRequestFilter <|-- JwtAuthenticationFilter

AuthController --> AuthService
ProfileController --> ProfileService
AccountAdminController --> AccountManagementService
AuthService --> JwtTokenProvider
AuthService --> JwtBlacklistService
AuthService --> AccountRepository
AuthService --> AuditLogRepository
ProfileService --> AccountRepository
AccountManagementService --> AccountRepository
AccountManagementService --> RoleRepository
AccountManagementService --> AccountRoleAssignmentRepository
JwtAuthenticationFilter --> JwtTokenProvider
JwtAuthenticationFilter --> JwtBlacklistService
@enduml
```

### 3.1.2 Class Specifications

| Class | Responsibility |
|---|---|
| `AuthController` | Receives login, register OTP, Google login, refresh, logout, and session API requests. |
| `AuthService` | Authenticates accounts, validates credentials, checks status, and coordinates token generation. |
| `JwtTokenProvider` | Generates and validates JWT access / challenge tokens. |
| `JwtAuthenticationFilter` | Extends `OncePerRequestFilter`; parses Bearer JWT and populates SecurityContext. |
| `AccountManagementService` | Admin account CRUD: lock/unlock, staff create, role change. |
| `ProfileService` | Own-profile read/update for the authenticated account. |
| `AuditLog` | Records sensitive authentication and account actions. |

### 3.1.3 Login Sequence Diagram

**Figure 3.2: Login Sequence Diagram**

```plantuml
@startuml
title Login Sequence
actor User
participant "AuthController" as C
participant "AuthService" as S
participant "AccountRepository" as R
participant "PasswordEncoder" as P
participant "JwtTokenProvider" as J
participant "AuditLogService" as A

User -> C: submit email/password
C -> S: authenticate(credentials)
S -> R: findByEmail(email)
R --> S: account
S -> P: matches(raw, passwordHash)
P --> S: true
S -> J: generateAccessToken(account, roles)
J --> S: JWT
S -> A: recordLoginSuccess(account)
S --> C: token response
C --> User: authenticated session
@enduml
```

## 3.2 School Booking, Contract and Operation Planning

This feature covers commercial booking (ONLINE / OFFLINE channels), contract review and signed-file upload, seeding an operation plan from a confirmed booking, operational preparation (vehicles, guides, trackers, insurance, prep tasks), and locking the plan to **READY** after Tour Manager approval and READY-gate validation.

### 3.2.1 Class Diagram

**Figure 3.3: Booking, Contract and Operation Planning Class Diagram**

> **Relationship legend:** `<|--` extends · `<|..` implements · `-->` association · `o--` aggregation · `..>` dependency

```plantuml
@startuml
title Booking Contract and Operation Planning - Class Diagram
skinparam classAttributeIconSize 0
skinparam ClassHeaderBackgroundColor #D5E8F0
hide circle

interface "JpaRepository<T,ID>" as JpaRepository <<Spring>> {
  + save(entity: T): T
  + findById(id: ID): Optional<T>
}

enum BookingStatus {
  DRAFT
  PENDING
  IN_CONSULTATION
  PROPOSAL_SENT
  ACCEPTED
  CONFIRMED
  ONGOING
  CANCELLED
  COMPLETED
}

enum ContractStatus {
  DRAFT
  PENDING_REVIEW
  APPROVED_FOR_SIGNING
  SIGNED
  REJECTED
  SUBMITTED
  APPROVED
}

enum OperationPlanStatus {
  PENDING_PLANNING
  PLANNING
  IN_REVIEW
  APPROVED
  READY
  IN_PROGRESS
  COMPLETED
  CANCELLED
}

class Booking <<Entity>> {
  - id: UUID
  - schoolId: UUID
  - tourPackageId: UUID
  - salesStaffProfileId: UUID
  - status: BookingStatus
  - channel: String
  - expectedStudentCount: Integer
  - desiredTourDate: LocalDate
  - versions: List<BookingVersion>
  - createdAt: Instant
  - updatedAt: Instant
}

class Contract <<Entity>> {
  - id: UUID
  - bookingVersionId: UUID
  - status: ContractStatus
  - signedDocumentId: UUID
  - confirmedTotalAmount: BigDecimal
  - confirmedDepositAmount: BigDecimal
  - revenueRecognizedAt: Instant
  - createdAt: Instant
  - updatedAt: Instant
}

class OperationPlan <<Entity>> {
  - id: UUID
  - bookingId: UUID
  - bookingVersionId: UUID
  - status: OperationPlanStatus
  - plannedDate: LocalDate
  - rosterLockedAt: Instant
  - leadOperatorStaffProfileId: UUID
  - parentConsentPackage: Map<String,Object>
  - createdAt: Instant
  - updatedAt: Instant
}

class OperationVehicle <<Entity>> {
  - id: UUID
  - operationPlanId: UUID
  - vehicleId: UUID
  - seatCapacity: Integer
  - plateNumber: String
  - driverName: String
  - tourGuideProfileId: UUID
  - trackerDeviceCode: String
}

Booking ..> BookingStatus
Contract ..> ContractStatus
OperationPlan ..> OperationPlanStatus
Booking "1" o-- "0..*" Contract : via BookingVersion
Booking "1" --> "0..1" OperationPlan : seeds
OperationPlan "1" o-- "0..*" OperationVehicle

interface BookingRepository {
  + findByStatus(status: BookingStatus): List<Booking>
}
interface ContractRepository {
  + findByBookingVersionId(versionId: UUID): Optional<Contract>
}
interface OperationPlanRepository {
  + findByBookingId(bookingId: UUID): Optional<OperationPlan>
  + findByStatus(status: OperationPlanStatus): List<OperationPlan>
}
interface OperationVehicleRepository {
  + findByOperationPlanId(planId: UUID): List<OperationVehicle>
}

JpaRepository <|-- BookingRepository
JpaRepository <|-- ContractRepository
JpaRepository <|-- OperationPlanRepository
JpaRepository <|-- OperationVehicleRepository
BookingRepository ..> Booking : manages
ContractRepository ..> Contract : manages
OperationPlanRepository ..> OperationPlan : manages
OperationVehicleRepository ..> OperationVehicle : manages

interface BookingService {
  + create(request): Booking
  + findById(id: UUID): Booking
  + findAll(...): Page<Booking>
  + claim(id: UUID, staffId: UUID): Booking
  + decline(id: UUID, reason: String): Booking
  + cancel(id: UUID, reason: String): Booking
}
class BookingServiceImpl {
  - bookingRepository: BookingRepository
  - bookingStateMachine: BookingStateMachine
  --
  + create(request): Booking
  + claim(id, staffId): Booking
  + cancel(id, reason): Booking
}
BookingService <|.. BookingServiceImpl

interface ContractService {
  + createDraft(bookingVersionId: UUID): Contract
  + attachSignedFile(contractId: UUID, fileId: UUID): Contract
  + submitReview(contractId: UUID): Contract
  + finalizeSignedContract(contractId: UUID): Contract
  + findById(id: UUID): Contract
}
class ContractServiceImpl {
  - contractRepository: ContractRepository
  --
  + createDraft(bookingVersionId): Contract
  + finalizeSignedContract(contractId): Contract
}
ContractService <|.. ContractServiceImpl

interface BookingStateMachine {
  + transition(booking: Booking, event: String): BookingStatus
}
class BookingStateMachineImpl {
  --
  + transition(booking, event): BookingStatus
}
BookingStateMachine <|.. BookingStateMachineImpl

interface OperationPlanService {
  + ensureForConfirmedBooking(bookingId: UUID): OperationPlan
  + getDetail(planId: UUID): OperationPlanDetail
  + claim(planId: UUID, staffId: UUID): OperationPlan
  + submitForReview(planId: UUID): OperationPlan
  + review(planId: UUID, approve: boolean): OperationPlan
  + lockToReady(planId: UUID): OperationPlan
  + startManually(planId: UUID): OperationPlan
  + completeManually(planId: UUID): OperationPlan
  + checkReady(planId: UUID): ReadyCheckResponse
}
class OperationPlanServiceImpl {
  - operationPlanRepository: OperationPlanRepository
  - stateMachine: OperationPlanStateMachine
  - readyValidator: OperationPlanReadyValidator
  - operationVehicleService: OperationVehicleService
  --
  + lockToReady(planId): OperationPlan
  + checkReady(planId): ReadyCheckResponse
}
OperationPlanService <|.. OperationPlanServiceImpl

interface OperationPlanStateMachine {
  + transition(plan: OperationPlan, event: String): OperationPlanStatus
  + recordLeadReassignment(planId: UUID, from: UUID, to: UUID): void
  + recordRosterLock(planId: UUID): void
}
class OperationPlanStateMachineImpl {
  --
  + transition(plan, event): OperationPlanStatus
}
OperationPlanStateMachine <|.. OperationPlanStateMachineImpl

class OperationPlanReadyValidator <<Component>> {
  --
  + check(plan: OperationPlan): ReadyCheckResponse
}

interface OperationVehicleService {
  + findByPlan(planId: UUID): List<OperationVehicle>
  + create(planId: UUID, request): OperationVehicle
  + assignGuide(vehicleId: UUID, guideProfileId: UUID): OperationVehicle
  + assignTracker(vehicleId: UUID, deviceCode: String): OperationVehicle
  + assignStudent(vehicleId: UUID, rosterStudentId: UUID): void
}
class OperationVehicleServiceImpl {
  - operationVehicleRepository: OperationVehicleRepository
  --
  + assignTracker(vehicleId, deviceCode): OperationVehicle
}
OperationVehicleService <|.. OperationVehicleServiceImpl

class BookingController <<RestController>> {
  --
  + create(request): ApiResponse
  + findAll(...): ApiResponse
  + claim(id): ApiResponse
  + cancel(id): ApiResponse
}
class ContractController <<RestController>> {
  --
  + createDraft(request): ApiResponse
  + attachSignedFile(...): ApiResponse
  + submitReview(id): ApiResponse
  + finalizeSignedContract(id): ApiResponse
}
class OperationPlanController <<RestController>> {
  --
  + findQueue(...): ApiResponse
  + claim(planId): ApiResponse
  + submit(planId): ApiResponse
  + review(planId, approve): ApiResponse
  + lock(planId): ApiResponse
  + readyCheck(planId): ApiResponse
  + start(planId): ApiResponse
  + complete(planId): ApiResponse
}

BookingController --> BookingService
ContractController --> ContractService
OperationPlanController --> OperationPlanService
BookingServiceImpl --> BookingRepository
BookingServiceImpl --> BookingStateMachine
ContractServiceImpl --> ContractRepository
OperationPlanServiceImpl --> OperationPlanRepository
OperationPlanServiceImpl --> OperationPlanStateMachine
OperationPlanServiceImpl --> OperationPlanReadyValidator
OperationPlanServiceImpl --> OperationVehicleService
OperationVehicleServiceImpl --> OperationVehicleRepository
@enduml
```

### 3.2.2 Class Specifications

| Class | Responsibility |
|---|---|
| `BookingService` / `BookingServiceImpl` | Manages bookings by channel (`ONLINE` / `OFFLINE`), proposals (`BookingVersion`), and commercial status transitions. |
| `ContractService` / `ContractServiceImpl` | Builds contracts from templates, routes TM review when required, accepts signed PDF upload, and finalizes confirmation. |
| `OperationPlanService` / `OperationPlanServiceImpl` | Owns plan lifecycle actions: claim, submit, review, `lockToReady`, start, complete. |
| `OperationPlanStateMachine` / `Impl` | Enforces status transitions: `PENDING_PLANNING` → `PLANNING` → `IN_REVIEW` → `APPROVED` → `READY` → `IN_PROGRESS` → `COMPLETED` (+ `CANCELLED`). |
| `OperationPlanReadyValidator` | Evaluates hard READY gates (roster, vehicles, guides, trackers, insurance G16, consent G-CONSENT, prep, execution items, coordinates, etc.) and soft FACE-enrollment signals. |
| `OperationVehicleService` / `Impl` | Assigns vehicles, guides, and reserved trackers; activates trackers when the plan reaches READY. |

### 3.2.3 Operation Plan Status and READY Lock Sequence

**Figure 3.4: Approve Plan and Lock to READY Sequence Diagram**

```plantuml
@startuml
title Approve Operation Plan and Lock to READY
actor "Tour Operator" as Ops
actor "Tour Manager" as TM
participant "OperationPlanController" as C
participant "OperationPlanService" as S
participant "OperationPlanStateMachine" as SM
participant "OperationPlanReadyValidator" as V
participant "OperationVehicleService" as Veh

Ops -> C: submitForReview(planId)
C -> S: submitForReview
S -> SM: transition(SUBMIT)
SM --> S: status = IN_REVIEW

TM -> C: review(approve=true)
C -> S: review
S -> SM: transition(APPROVE)
SM --> S: status = APPROVED

Ops -> C: lockToReady(planId)
C -> S: lockToReady
S -> V: check(plan)
alt any hard gate failed
  V --> S: ready=false + failed gates
  S --> C: OPPLAN_READY_PRECONDITION_FAILED
else all hard gates passed
  V --> S: ready=true
  S -> SM: transition(LOCK)
  SM --> S: status = READY
  S -> Veh: activateReservedTrackers(planId)
  S --> C: plan detail READY
end
@enduml
```

**Hard gates (examples):** `G11-roster`, `G11-group`, `G11-vehicle`, `G11-guide`, `G11-tracker`, `G-COORD`, `G16-insurance` (≥1 VERIFIED insurance document), `G-CONSENT` (FACE record or consent deadline already passed), `G-PREP`, `G-EXECUTION-ITEMS`. Face enrollment completeness is a **soft signal only** and does not block READY.

**Contract note:** ONLINE bookings matching a standard template under threshold may auto-approve for signing; OFFLINE and non-standard contracts require Tour Manager review before signed upload is finalized.

## 3.3 Roster and Parent FACE Consent

Roster import creates ACTIVE `booking_roster_students` after booking confirmation. Parent FACE consent is collected via Ops-dispatched public links (email/SMS), OTP verification, and opt-in to `FACE_ATTENDANCE`. GPS/media/livestream are acknowledged as mandatory tour terms in the same package. Unanswered FACE after `deadlineAt` is auto-declined by `FaceConsentDeadlineJob`.

### 3.3.1 Class Diagram

**Figure 3.5: Roster and Parent FACE Consent Class Diagram**

> **Relationship legend:** `<|--` extends · `<|..` implements · `-->` association · `o--` aggregation · `..>` dependency

```plantuml
@startuml
title Roster and Parent FACE Consent - Class Diagram
skinparam classAttributeIconSize 0
skinparam ClassHeaderBackgroundColor #D5E8F0
hide circle

interface "JpaRepository<T,ID>" as JpaRepository <<Spring>> {
  + save(entity: T): T
  + findById(id: ID): Optional<T>
}

interface Persistable<ID> <<Spring Data>> {
  + getId(): ID
  + isNew(): boolean
}

enum AuthorizationScope {
  FACE_ATTENDANCE
  MEDIA_VISIBILITY
  LIVESTREAM_ACCESS
}

enum ParentTripLinkStatus {
  ACTIVE
  EXPIRED
  REVOKED
}

enum RosterStatus {
  ACTIVE
  ANONYMIZED
  DELETED
}

class BookingRosterStudent <<Entity>> {
  - id: UUID
  - operationPlan: OperationPlan
  - schoolId: UUID
  - encryptedFullName: String
  - encryptedPhone: String
  - className: String
  - rosterStatus: RosterStatus
  - retentionExpiresAt: Instant
  --
  + anonymize(): void
  + markDeleted(): void
  + updateFromImport(...): void
  + getId(): UUID
  + isNew(): boolean
}
Persistable <|.. BookingRosterStudent
BookingRosterStudent ..> RosterStatus

class AuthorizationRecord <<Entity>> {
  - id: UUID
  - operationPlanId: UUID
  - rosterStudentId: UUID
  - scope: AuthorizationScope
  - authorized: boolean
  - confirmationChannel: String
  - confirmedByAccountId: UUID
  - confirmedAt: Instant
  - supersededAt: Instant
  - consentProof: String
}
AuthorizationRecord ..> AuthorizationScope

class ParentTripLink <<Entity>> {
  - id: UUID
  - parentProfileId: UUID
  - operationPlanId: UUID
  - rosterStudentId: UUID
  - status: ParentTripLinkStatus
  - guardianName: String
  - contactPhone: String
  - linkedAt: Instant
  - expiresAt: Instant
  - revokedAt: Instant
}
ParentTripLink ..> ParentTripLinkStatus

BookingRosterStudent "1" o-- "0..*" AuthorizationRecord : rosterStudentId
BookingRosterStudent "1" o-- "0..*" ParentTripLink : rosterStudentId

interface AuthorizationRecordRepository {
  + findActiveByPlanAndStudentAndScope(...): Optional<AuthorizationRecord>
  + findByOperationPlanId(planId: UUID): List<AuthorizationRecord>
}
interface BookingRosterStudentRepository {
  + findByOperationPlanId(planId: UUID): List<BookingRosterStudent>
  + findByOperationPlanIdAndRosterStatus(...): List<BookingRosterStudent>
}
interface ParentTripLinkRepository {
  + findByOperationPlanIdAndParentProfileId(...): List<ParentTripLink>
  + findByRosterStudentId(studentId: UUID): List<ParentTripLink>
}

JpaRepository <|-- AuthorizationRecordRepository
JpaRepository <|-- BookingRosterStudentRepository
JpaRepository <|-- ParentTripLinkRepository
AuthorizationRecordRepository ..> AuthorizationRecord : manages
BookingRosterStudentRepository ..> BookingRosterStudent : manages
ParentTripLinkRepository ..> ParentTripLink : manages

class ParentConsentController <<RestController>> {
  --
  + dispatch(planId, request): ApiResponse
  + statuses(planId): ApiResponse
  + open(token: String): ApiResponse
  + sendOtp(token: String): ApiResponse
  + submit(token: String, request): ApiResponse
}

class RosterController <<RestController>> {
  --
  + importRoster(...): ApiResponse
  + getImportStatus(batchId: UUID): ApiResponse
}

class AuthorizationRecordController <<RestController>> {
  --
  + list(planId: UUID): ApiResponse
  + recordByStaff(request): ApiResponse
  + recordBySchool(request): ApiResponse
}

class RosterImportService <<Service>> {
  - bookingRosterStudentRepository: BookingRosterStudentRepository
  --
  + importRoster(planId: UUID, file): ImportResult
  + startAsyncImport(planId: UUID, file): UUID
  + getImportStatus(batchId: UUID): ImportStatus
}

class ParentConsentInvitationService <<Service>> {
  - authorizationRecordService: AuthorizationRecordService
  - parentTripLinkRepository: ParentTripLinkRepository
  --
  + createAndDispatch(planId: UUID, request): DispatchResult
  + statuses(planId: UUID): List<ConsentStatusDto>
  + open(token: String): ConsentOpenResponse
  + sendOtp(token: String): void
  + submit(token: String, scopes): List<AuthorizationRecord>
}

class AuthorizationRecordService <<Service>> {
  - authorizationRecordRepository: AuthorizationRecordRepository
  --
  + listActive(planId: UUID): List<AuthorizationRecord>
  + recordParentFaceConsent(...): AuthorizationRecord
  + recordByStaff(request): AuthorizationRecord
  + recordBySchool(request): AuthorizationRecord
}

class ConsentGateService <<Service>> {
  - authorizationRecordRepository: AuthorizationRecordRepository
  --
  + isAuthorized(planId: UUID, rosterStudentId: UUID,\n        scope: AuthorizationScope): boolean
  + isFaceAttendanceDeclined(planId: UUID, rosterStudentId: UUID): boolean
  + anyAuthorized(planId: UUID, scope: AuthorizationScope): boolean
}

class FaceConsentDeadlineService <<Service>> {
  - authorizationRecordRepository: AuthorizationRecordRepository
  - parentTripLinkRepository: ParentTripLinkRepository
  --
  + autoDeclineOverdueFaceConsents(): int
}

class FaceConsentDeadlinePolicy <<Component>> {
  --
  + defaultDeadline(plannedDate: LocalDate): Instant
  + latestAllowedDeadline(...): Instant
  + validateDeadline(deadlineAt: Instant): void
}

ParentConsentController --> ParentConsentInvitationService
RosterController --> RosterImportService
AuthorizationRecordController --> AuthorizationRecordService
ParentConsentInvitationService --> AuthorizationRecordService
ParentConsentInvitationService --> ParentTripLinkRepository
ConsentGateService --> AuthorizationRecordRepository
FaceConsentDeadlineService --> AuthorizationRecordRepository
FaceConsentDeadlineService --> ParentTripLinkRepository
FaceConsentDeadlineService --> FaceConsentDeadlinePolicy
RosterImportService --> BookingRosterStudentRepository
AuthorizationRecordService --> AuthorizationRecordRepository
@enduml
```

### 3.3.2 Class Specifications

| Class | Responsibility |
|---|---|
| `RosterImportService` | Imports roster into `booking_roster_students` for a confirmed booking / operation plan. |
| `ParentConsentInvitationService` | Creates consent package on the plan, dispatches parent links, opens token, sends OTP, records FACE choices. |
| `AuthorizationRecordService` | Persists immutable `authorization_records` for FACE_ATTENDANCE. |
| `ConsentGateService` | Answers whether FACE enrollment/attendance is allowed for a roster student. |
| `FaceConsentDeadlineService` | Materializes FACE declines (`DEADLINE_TIMEOUT`) for overdue packages. |
| `BookingRosterStudent` | Roster row implementing `Persistable<UUID>`; supports anonymize/delete for retention. |

### 3.3.3 Dispatch and Parent Submit Sequence

**Figure 3.6: Parent FACE Consent Sequence Diagram**

```plantuml
@startuml
title Parent FACE Consent Dispatch and Submit
actor "Tour Operator" as Ops
actor Parent
participant "ParentConsentController" as C
participant "ParentConsentInvitationService" as S
participant "AuthorizationRecordService" as Authz
participant "Email/SMS" as Notify

Ops -> C: POST consent-package/dispatch
C -> S: createAndDispatch(planId, package + rosterStudentIds)
S -> S: save parent_consent_package.deadlineAt on plan
S -> Notify: queue consent links
S --> C: queued count

Parent -> C: GET /public/consents/{token}
C -> S: open(token)
Parent -> C: POST otp
C -> S: sendOtp(token)
Parent -> C: POST submit(FACE_ATTENDANCE true/false)
C -> S: submit(token, scopes)
S -> Authz: record FACE_ATTENDANCE
S --> C: authorization records
@enduml
```

**READY impact:** gate `G-CONSENT` fails while ACTIVE students lack a FACE record **and** the package deadline is still in the future. After deadline (or after each student responds), the gate passes. Declined FACE blocks teacher-assisted face enrollment for that student.

## 3.4 Vehicle Tracking and QR-based Device Replacement

This feature manages GPS/LBS device inventory, credentials (`credentialRef` + HMAC secret + MQTT identity), QR-based assignment/replacement, REST and MQTT telemetry ingest (protocol v2), vehicle tracking, optional selected-student trackers, and realtime fan-out to web/mobile tracking screens.

### 3.4.1 Class Diagram

**Figure 3.7: Vehicle Tracking and QR Device Replacement Class Diagram**

> **Relationship legend:** `<|--` extends · `<|..` implements · `-->` association · `o--` aggregation · `..>` dependency

```plantuml
@startuml
title Vehicle Tracking and Telemetry - Class Diagram
skinparam classAttributeIconSize 0
skinparam ClassHeaderBackgroundColor #D5E8F0
hide circle

interface "JpaRepository<T,ID>" as JpaRepository <<Spring>> {
  + save(entity: T): T
  + findById(id: ID): Optional<T>
}

enum AssignmentTargetType {
  VEHICLE
  SELECTED_STUDENT
  GROUP
}

enum IngestionSource {
  REST
  MQTT
}

enum EventType {
  POSITION
  HEARTBEAT
  SOS
}

class GpsDevice <<Entity>> {
  - id: UUID
  - deviceCode: String
  - credentialRef: String
  - credentialStatus: String
  - signalStatus: String
  - deviceStatus: String
  - batteryLevel: Integer
  - lastSeenAt: Instant
  - ingestionHighestSequenceNo: Long
  - createdAt: Instant
  - updatedAt: Instant
}

class GpsDeviceCredential <<Entity>> {
  - id: UUID
  - deviceId: UUID
  - credentialRef: String
  - encryptedSecret: String
  - status: String
  - protocolVersion: Integer
  - mqttUsername: String
  - mqttClientId: String
  - encryptedMqttPassword: String
  - brokerSyncStatus: String
  - createdAt: Instant
  - rotatedAt: Instant
}

class TrackerAssignment <<Entity>> {
  - id: UUID
  - deviceId: UUID
  - operationPlanId: UUID
  - operationVehicleId: UUID
  - rosterStudentId: UUID
  - targetType: String
  - active: boolean
  - replaced: boolean
  - schoolConfirmedAuthorization: boolean
  - lastLocation: String <<jsonb>>
  - geofenceStates: String <<jsonb>>
  - assignedAt: Instant
}

class TelemetryEvent <<Entity>> {
  - id: UUID
  - deviceId: UUID
  - credentialId: UUID
  - assignmentId: UUID
  - ingestionSource: String
  - sourceType: String
  - eventType: String
  - latitude: BigDecimal
  - longitude: BigDecimal
  - accuracyMeters: BigDecimal
  - protocolVersion: Integer
  - nonceHash: String
  - signatureHash: String
  - qualityStatus: String
  - recordedAt: Instant
  - receivedAt: Instant
}

class TrackingAlert <<Entity>> {
  - id: UUID
  - operationPlanId: UUID
  - assignmentId: UUID
  - deviceId: UUID
  - alertType: String
  - severity: String
  - status: String
  - dedupeKey: String
  - title: String
  - message: String
  - firstOccurredAt: Instant
}

TrackerAssignment ..> AssignmentTargetType
TelemetryEvent ..> IngestionSource
TelemetryEvent ..> EventType
GpsDevice "1" o-- "0..*" GpsDeviceCredential
GpsDevice "1" o-- "0..*" TrackerAssignment
GpsDevice "1" o-- "0..*" TelemetryEvent
TrackerAssignment "1" o-- "0..*" TrackingAlert

interface GpsDeviceRepository {
  + findByDeviceCode(code: String): Optional<GpsDevice>
  + findByCredentialRef(ref: String): Optional<GpsDevice>
}
interface GpsDeviceCredentialRepository {
  + findByCredentialRef(ref: String): Optional<GpsDeviceCredential>
  + findByMqttUsernameAndStatus(username: String, status: String): Optional<GpsDeviceCredential>
  + findByDeviceIdAndStatusAndCredentialRef(...): Optional<GpsDeviceCredential>
}
interface TrackerAssignmentRepository {
  + findByDeviceIdAndActiveTrue(deviceId: UUID): Optional<TrackerAssignment>
  + findByOperationPlanIdAndActiveTrue(planId: UUID): List<TrackerAssignment>
}
interface TelemetryEventRepository {
  + findByDeviceIdOrderByRecordedAtDesc(deviceId: UUID): List<TelemetryEvent>
}
interface TrackingAlertRepository {
  + findByOperationPlanIdAndDedupeKeyAndStatus(...): Optional<TrackingAlert>
}

JpaRepository <|-- GpsDeviceRepository
JpaRepository <|-- GpsDeviceCredentialRepository
JpaRepository <|-- TrackerAssignmentRepository
JpaRepository <|-- TelemetryEventRepository
JpaRepository <|-- TrackingAlertRepository
GpsDeviceRepository ..> GpsDevice : manages
GpsDeviceCredentialRepository ..> GpsDeviceCredential : manages
TrackerAssignmentRepository ..> TrackerAssignment : manages
TelemetryEventRepository ..> TelemetryEvent : manages
TrackingAlertRepository ..> TrackingAlert : manages

class TelemetryIngestRequest <<DTO>> {
  + deviceCode: String
  + credentialRef: String
  + protocolVersion: Integer
  + latitude: BigDecimal
  + longitude: BigDecimal
  + recordedAt: Instant
  + nonce: String
  + signature: String
}

class TrackingAdminController <<RestController>> {
  --
  + assignTracker(request, auth): ApiResponse
  + unassignTracker(assignmentId): ApiResponse
  + replaceTracker(request, auth): ApiResponse
  + replacementPreview(request): ApiResponse
}

class TrackingDeviceAdminController <<RestController>> {
  --
  + registerDevice(request): ApiResponse
  + rotateCredential(deviceCode): ApiResponse
  + getProvisioningBundle(deviceCode): ApiResponse
  + revokeDevice(deviceCode): ApiResponse
}

class TelemetryController <<RestController>> {
  --
  + ingestTelemetry(request: TelemetryIngestRequest): ApiResponse
  + ingestBatch(request): ApiResponse
}

class LocationSnapshotController <<RestController>> {
  --
  + locations(operationPlanId: UUID): ApiResponse
  + location(assignmentId: UUID): ApiResponse
  + route(...): ApiResponse
}

class DeviceRegistryService <<Service>> {
  - gpsDeviceRepository: GpsDeviceRepository
  - gpsDeviceCredentialRepository: GpsDeviceCredentialRepository
  - cryptoService: DeviceCredentialCryptoService
  --
  + registerDevice(request): DeviceProvisioningResult
  + rotateCredential(deviceCode: String): DeviceProvisioningResult
  + revealProvisioningBundle(deviceCode: String): ProvisioningBundleResponse
  + revokeDevice(deviceCode: String): GpsDevice
}

class TrackerAssignmentService <<Service>> {
  - trackerAssignmentRepository: TrackerAssignmentRepository
  - gpsDeviceRepository: GpsDeviceRepository
  --
  + assignTracker(request, actorId: UUID): TrackerAssignmentResponse
  + unassignTracker(assignmentId: UUID): void
  + getAssignmentsByOperationPlan(planId: UUID): List<TrackerAssignmentResponse>
}

class TrackerReplacementService <<Service>> {
  --
  + replaceTracker(request, actorId: UUID): TrackerAssignmentResponse
  + previewReplacement(request): ReplacementPreview
}

class TelemetryIngestService <<Service>> {
  - gpsDeviceRepository: GpsDeviceRepository
  - gpsDeviceCredentialRepository: GpsDeviceCredentialRepository
  - telemetryEventRepository: TelemetryEventRepository
  - signatureVerifier: TelemetrySignatureVerifier
  - telemetrySyncProcessor: TelemetrySyncProcessor
  --
  + ingestTelemetry(request: TelemetryIngestRequest): TelemetryIngestResponse
}

class TelemetrySignatureVerifier <<Component>> {
  --
  + verify(request, secret: String): boolean
  + sign(request, secret: String): String
  + canonicalPayload(request): String
  + resolvedProtocolVersion(request): int
}

class TelemetrySyncProcessor <<Service>> {
  - geofenceCheckpointService: GeofenceCheckpointService
  - trackingAlertService: TrackingAlertService
  - trackingSseService: TrackingSseService
  --
  + processTelemetry(event: TelemetryEvent, device: GpsDevice): void
}

class GeofenceCheckpointService <<Service>> {
  --
  + recordArrivalIfEligible(...): boolean
}

class TrackingAlertService <<Service>> {
  - trackingAlertRepository: TrackingAlertRepository
  --
  + getAlertsByPlan(planId: UUID, status: String): List<TrackingAlert>
  + acknowledgeAlert(alertId: UUID, actorId: UUID): TrackingAlert
  + resolveAlert(alertId: UUID, actorId: UUID, note: String): TrackingAlert
}

class TrackingSnapshotService <<Service>> {
  --
  + locationsForPlan(planId: UUID): List<TrackerLocationView>
  + snapshot(planId: UUID): TrackingSnapshotResponse
}

class DeviceCredentialCryptoService <<Service>> {
  --
  + generateSecret(): String
  + encryptSecret(plain: String): String
  + decryptSecret(encrypted: String): String
}

class MqttTelemetryListener <<Component>> {
  - telemetryIngestService: TelemetryIngestService
  - credentialRepository: GpsDeviceCredentialRepository
  --
  + handleMessage(topic: String, payload: String): void
}

TrackingAdminController --> TrackerAssignmentService
TrackingAdminController --> TrackerReplacementService
TrackingDeviceAdminController --> DeviceRegistryService
TelemetryController --> TelemetryIngestService
LocationSnapshotController --> TrackingSnapshotService
MqttTelemetryListener --> TelemetryIngestService
TelemetryIngestService --> TelemetrySignatureVerifier
TelemetryIngestService --> TelemetrySyncProcessor
TelemetryIngestService --> GpsDeviceCredentialRepository
TelemetryIngestService --> GpsDeviceRepository
TelemetryIngestService --> TelemetryEventRepository
TelemetryIngestService ..> TelemetryIngestRequest : consumes
TelemetrySyncProcessor --> GeofenceCheckpointService
TelemetrySyncProcessor --> TrackingAlertService
DeviceRegistryService --> GpsDeviceRepository
DeviceRegistryService --> GpsDeviceCredentialRepository
DeviceRegistryService --> DeviceCredentialCryptoService
TrackerAssignmentService --> TrackerAssignmentRepository
TrackerAssignmentService --> GpsDeviceRepository
TrackingAlertService --> TrackingAlertRepository
@enduml
```

### 3.4.2 Class Specifications

| Class | Responsibility |
|---|---|
| `DeviceRegistryService` | Registers devices and issues ACTIVE credentials (`credentialRef`, secret, `mqttUsername=device_{code.lower}`, MQTT password, topic). |
| `TrackerAssignmentService` | Assigns devices to `VEHICLE` or `SELECTED_STUDENT` targets; supports QR replacement via `TrackerReplacementService`. |
| `TelemetryIngestService` | Validates coordinates/time, resolves credential (v2 requires `credentialRef`), verifies HMAC, persists telemetry, updates device cursor, fans out location updates. |
| `MqttTelemetryListener` | Parses MQTT topic device identity, loads ACTIVE credential by `mqttUsername`, forces trusted `deviceCode`, then ingests. |
| `TelemetrySignatureVerifier` | Builds canonical v1/v2 payload and verifies Base64URL HMAC-SHA256 signatures. |
| `GeofenceCheckpointService` | Records idempotent `ARRIVAL` / `GEOFENCE` checkpoint events when a vehicle tracker enters the CURRENT geofence. |

### 3.4.3 Replace Tracker by QR Scan Sequence Diagram

**Figure 3.8: Replace Tracker by QR Scan Sequence Diagram**

```plantuml
@startuml
title Replace Tracker by QR Scan Sequence
actor "Tour Guide" as Guide
participant "Mobile App" as App
participant "TrackingAdminController" as C
participant "TrackerReplacementService" as S
participant "GpsDeviceRepository" as D
participant "TrackerAssignmentRepository" as A
participant "DeviceReplacementLogRepository" as L

Guide -> App: scan QR on spare device
App -> C: replace tracker(target, qrCodeValue, reason)
C -> S: replaceTracker(request, actorId)
S -> D: findByDeviceCode / resolve QR payload
D --> S: newDevice
S -> A: close old assignment / create new active assignment
S -> L: save replacement log
S --> C: replacement result
C --> App: success
@enduml
```

### 3.4.4 Telemetry Ingestion Sequence Diagram

**Figure 3.9: MQTT / REST Telemetry Ingestion Sequence Diagram**

```plantuml
@startuml
title Telemetry Ingestion Sequence
participant "GPS Device / Emulator" as Device
participant "Mosquitto" as MQTT
participant "MqttTelemetryListener" as L
participant "TelemetryController" as C
participant "TelemetryIngestService" as S
participant "TelemetrySignatureVerifier" as Sig
participant "RealtimeGateway" as RT

alt MQTT path
  Device -> MQTT: publish topic .../devices/device_{code}/telemetry
  MQTT -> L: payload
  L -> S: ingestTelemetry(request)
else REST path
  Device -> C: POST /telemetry
  C -> S: ingestTelemetry(request)
end
S -> Sig: verify HMAC (v2 + credentialRef)
Sig --> S: ok
S -> S: persist telemetry_event + update device
S -> RT: publish location.updated
S --> Device: accepted
@enduml
```

## 3.5 Attendance and Field Execution

This feature supports checkpoint attendance, manual headcount, face matching suggestions, and overrides. Face enrollment and face-assisted attendance are gated by `ConsentGateService` on active `FACE_ATTENDANCE` authorization (not school paper confirmation). Explicit FACE decline blocks teacher enrollment for that student.

### 3.5.1 Class Diagram

**Figure 3.10: Attendance and Field Execution Class Diagram**

> **Relationship legend:** `<|--` extends · `<|..` implements · `-->` association · `o--` aggregation · `..>` dependency  
> Note: attendance sessions/records are JDBC tables (no JPA entity); shown as `<<Table>>` logical classes.

```plantuml
@startuml
title Attendance and Field Execution - Class Diagram
skinparam classAttributeIconSize 0
skinparam ClassHeaderBackgroundColor #D5E8F0
hide circle

enum AuthorizationScope {
  FACE_ATTENDANCE
}

enum SessionStatus {
  OPEN
  CLOSED
}

enum AttendanceFinalStatus {
  PENDING
  PRESENT
  ABSENT
}

class AttendanceSession <<Table>> {
  - id: UUID
  - tourId: UUID
  - schoolId: UUID
  - operationCheckpointId: UUID
  - operationVehicleId: UUID
  - operationPlanItemId: UUID
  - sessionType: String
  - status: SessionStatus
  - startedByAccountId: UUID
  - startedAt: Instant
  - sessionName: String
}

class AttendanceRecord <<Table>> {
  - id: UUID
  - sessionId: UUID
  - checkpointId: UUID
  - rosterStudentId: UUID
  - finalStatus: AttendanceFinalStatus
  - method: String
  - confidence: BigDecimal
  - overriddenByAccountId: UUID
  - recordedAt: Instant
}

class FaceAttendanceMatchLog <<Entity>> {
  - id: UUID
  - tourId: UUID
  - checkpointId: UUID
  - attendanceSessionId: UUID
  - matchedRosterStudentId: UUID
  - confidence: BigDecimal
  - result: String
  - createdAt: Instant
}

AttendanceSession ..> SessionStatus
AttendanceRecord ..> AttendanceFinalStatus
AttendanceSession "1" o-- "0..*" AttendanceRecord
AttendanceSession "1" o-- "0..*" FaceAttendanceMatchLog

interface "JpaRepository<T,ID>" as JpaRepository <<Spring>> {
  + save(entity: T): T
}
interface FaceAttendanceMatchLogRepository {
  + findByAttendanceSessionId(sessionId: UUID): List<FaceAttendanceMatchLog>
}
JpaRepository <|-- FaceAttendanceMatchLogRepository
FaceAttendanceMatchLogRepository ..> FaceAttendanceMatchLog : manages

class AttendanceSessionController <<RestController>> {
  --
  + listActiveTours(auth): ApiResponse
  + startSession(request, auth): ApiResponse
  + getResults(sessionId: UUID): ApiResponse
  + overrideRecord(sessionId, request, auth): ApiResponse
  + closeSession(sessionId: UUID, auth): ApiResponse
}

class FaceVectorController <<RestController>> {
  --
  + enroll(request, auth): ApiResponse
  + enrollMultiAngle(request, auth): ApiResponse
  + captureAttendance(request, auth): ApiResponse
  + search(request): ApiResponse
  + listOfflineFaceTemplates(planId: UUID): ApiResponse
}

class AttendanceSessionService <<Service>> {
  - consentGateService: ConsentGateService
  - faceVectorService: FaceVectorService
  - jdbcTemplate: JdbcTemplate
  --
  + listActiveTours(accountId: UUID): List<ActiveTourDto>
  + startSession(request, actorId: UUID): AttendanceSession
  + getResults(sessionId: UUID): AttendanceResultsDto
  + overrideRecord(sessionId: UUID, request, actorId: UUID): AttendanceRecord
  + closeSession(sessionId: UUID, actorId: UUID): AttendanceSession
  + syncOffline(commands, actorId: UUID): SyncResult
}

class FaceVectorService <<Service>> {
  - consentGateService: ConsentGateService
  - faceAttendanceMatchLogRepository: FaceAttendanceMatchLogRepository
  --
  + getStatus(rosterStudentId: UUID): FaceStatusDto
  + enroll(request, actorId: UUID): EnrollResult
  + enrollMultiAngle(request, actorId: UUID): EnrollResult
  + captureAttendance(request, actorId: UUID): MatchResult
  + search(request): List<MatchCandidate>
  + listOfflineFaceTemplates(planId: UUID): List<FaceTemplateDto>
  + listStudentsNeedingFaceEnroll(planId: UUID): List<RosterStudentDto>
}

class ConsentGateService <<Service>> {
  --
  + isAuthorized(planId: UUID, rosterStudentId: UUID,\n        scope: AuthorizationScope): boolean
  + isFaceAttendanceDeclined(planId: UUID, rosterStudentId: UUID): boolean
}
ConsentGateService ..> AuthorizationScope

class AuditLog <<Entity>> {
  - id: UUID
  - domain: String
  - action: String
  - actorAccountId: UUID
  - payload: String
}

AttendanceSessionController --> AttendanceSessionService
FaceVectorController --> FaceVectorService
AttendanceSessionService --> ConsentGateService
AttendanceSessionService --> FaceVectorService
AttendanceSessionService ..> AttendanceSession : JDBC CRUD
AttendanceSessionService ..> AttendanceRecord : JDBC CRUD
AttendanceSessionService ..> AuditLog : writes override/close
FaceVectorService --> ConsentGateService
FaceVectorService --> FaceAttendanceMatchLogRepository
@enduml
```

### 3.5.2 Class Specifications

| Class | Responsibility |
|---|---|
| `AttendanceSessionController` | HTTP API for start/close session, results, overrides, and field checklists. |
| `AttendanceSessionService` | Creates sessions, records presence (JDBC), closes sessions, and applies manual overrides. |
| `FaceVectorService` | Enrolls faces and matches attendance images; asserts FACE consent before teacher enrollment. |
| `ConsentGateService` | Returns whether FACE_ATTENDANCE is authorized for a roster student on the plan. |
| `FaceAttendanceMatchLog` | Persists face-match suggestions / confidence for audit. |

### 3.5.3 Face Attendance Sequence Diagram

**Figure 3.11: Face Attendance Sequence Diagram**

```plantuml
@startuml
title Face Attendance Sequence
actor Teacher
participant "Mobile App" as App
participant "AttendanceSessionController" as C
participant "AttendanceSessionService" as S
participant "ConsentGateService" as Gate
participant "FaceVectorService" as Face
participant "Jdbc Attendance Tables" as R

Teacher -> App: start face attendance
App -> C: upload captured faces
C -> S: processFaceAttendance(session, images)
S -> Gate: isAuthorized(plan, student, FACE_ATTENDANCE)
Gate --> S: allowed / denied
S -> Face: match faces against enrollments
Face --> S: match suggestions
S -> R: save attendance_records (JDBC)
S --> C: result with confidence
C --> App: suggestions for confirm
@enduml
```

## 3.6 Media, Livestream, Incident and Notification

Media upload/moderation, livestream access, incident reporting, and notifications. Parent visibility uses parent–child trip links and role/assignment rules. GPS/media/livestream participation is covered by mandatory tour terms (acknowledged in consent), not per-scope MEDIA/LIVESTREAM authorization rows. Incident APIs may expose `tourInstanceId` as an alias of `operation_plans.id`.

### 3.6.1 Class Diagram

**Figure 3.12: Media, Livestream, Incident and Notification Class Diagram**

> **Relationship legend:** `<|--` extends · `<|..` implements · `-->` association · `o--` aggregation · `..>` dependency

```plantuml
@startuml
title Media Livestream Incident Notification - Class Diagram
skinparam classAttributeIconSize 0
skinparam ClassHeaderBackgroundColor #D5E8F0
hide circle

interface "JpaRepository<T,ID>" as JpaRepository <<Spring>> {
  + save(entity: T): T
  + findById(id: ID): Optional<T>
}

enum IncidentStatus {
  OPEN
  ACKNOWLEDGED
  ESCALATED
  RESOLVED
}

enum IncidentSeverity {
  LOW
  MEDIUM
  HIGH
  CRITICAL
}

enum IncidentType {
  MEDICAL
  BEHAVIORAL
  INJURY
  LOST_STUDENT
  DELAY
  PROPERTY_DAMAGE
}

enum MediaStatus {
  PENDING_REVIEW
  APPROVED
  REJECTED
  HIDDEN
}

enum NotificationType {
  BOOKING_UPDATE
  ATTENDANCE_ALERT
  INCIDENT_ALERT
  TRACKER_ALERT
  TOUR_READY
  SYSTEM
}

enum NotificationPriority {
  LOW
  NORMAL
  HIGH
  CRITICAL
}

class IncidentReport <<Entity>> {
  - id: UUID
  - tourId: UUID
  - reporterId: UUID
  - reporterRole: String
  - incidentType: IncidentType
  - severity: IncidentSeverity
  - status: IncidentStatus
  - title: String
  - description: String
  - affectedStudentIds: List<UUID>
  - acknowledgedByAccountId: UUID
  - acknowledgedAt: Instant
  - resolvedByAccountId: UUID
  - resolvedAt: Instant
  - createdAt: Instant
}
IncidentReport ..> IncidentStatus
IncidentReport ..> IncidentSeverity
IncidentReport ..> IncidentType

class TourMedia <<Entity>> {
  - id: UUID
  - tourId: UUID
  - uploaderAccountId: UUID
  - documentMetadataId: UUID
  - incidentId: UUID
  - mediaType: String
  - status: MediaStatus
  - faceProcessingStatus: String
  - createdAt: Instant
}
TourMedia ..> MediaStatus
IncidentReport "0..1" o-- "0..*" TourMedia : evidence / linked media

class Notification <<Entity>> {
  - id: UUID
  - type: NotificationType
  - priority: NotificationPriority
  - category: String
  - title: String
  - body: String
  - referenceId: UUID
  - referenceType: String
  - payload: Map<String,Object>
  - sourceEvent: String
  - createdAt: Instant
}
class NotificationRecipient <<Entity>> {
  - id: UUID
  - notification: Notification
  - accountId: UUID
  - deliveryStatus: String
  - readAt: Instant
  - deliveredAt: Instant
}
Notification ..> NotificationType
Notification ..> NotificationPriority
Notification "1" o-- "1..*" NotificationRecipient

interface IncidentReportRepository {
  + findByTourId(tourId: UUID): List<IncidentReport>
  + findByIdempotencyKey(key: String): Optional<IncidentReport>
}
interface TourMediaRepository {
  + findByTourIdAndStatus(tourId: UUID, status: MediaStatus): List<TourMedia>
}
interface NotificationRepository {
  + findById(id: UUID): Optional<Notification>
}
interface NotificationRecipientRepository {
  + findByAccountId(accountId: UUID, pageable: Pageable): Page<NotificationRecipient>
  + countByAccountIdAndReadAtIsNull(accountId: UUID): long
}

JpaRepository <|-- IncidentReportRepository
JpaRepository <|-- TourMediaRepository
JpaRepository <|-- NotificationRepository
JpaRepository <|-- NotificationRecipientRepository
IncidentReportRepository ..> IncidentReport : manages
TourMediaRepository ..> TourMedia : manages
NotificationRepository ..> Notification : manages
NotificationRecipientRepository ..> NotificationRecipient : manages

interface IncidentService {
  + createIncident(request, actorId: UUID): IncidentReport
  + attachEvidence(incidentId: UUID, mediaId: UUID): IncidentReport
  + handleMissingStudent(request, actorId: UUID): IncidentReport
  + getIncidentById(id: UUID): IncidentReport
  + getIncidentsByTour(tourId: UUID): List<IncidentReport>
}
class IncidentServiceImpl {
  - incidentReportRepository: IncidentReportRepository
  - notificationService: NotificationService
  --
  + createIncident(request, actorId): IncidentReport
  + handleMissingStudent(request, actorId): IncidentReport
}
IncidentService <|.. IncidentServiceImpl

class IncidentReviewService <<Service>> {
  - incidentReportRepository: IncidentReportRepository
  --
  + acknowledge(incidentId: UUID, actorId: UUID): IncidentReport
  + escalate(incidentId: UUID, actorId: UUID): IncidentReport
  + resolve(incidentId: UUID, actorId: UUID, note: String): IncidentReport
}

class TourMediaService <<Service>> {
  - tourMediaRepository: TourMediaRepository
  - storageService: StorageService
  - notificationService: NotificationService
  --
  + upload(tourId: UUID, file, actorId: UUID): TourMedia
  + getTourTimeline(tourId: UUID, viewerId: UUID): List<TourMedia>
  + moderate(mediaId: UUID, approve: boolean, actorId: UUID): TourMedia
  + hideByPolicy(mediaId: UUID): TourMedia
}

class LivestreamAccessService <<Service>> {
  --
  + assertCanStartGuide(accountId: UUID, planId: UUID): void
  + assertCanWatch(accountId: UUID, sessionId: UUID): void
  + canWatchSession(accountId: UUID, sessionId: UUID): boolean
  + parentAllowedByAudience(...): boolean
  + resolveNotificationRecipientAccountIds(...): Set<UUID>
}

class NotificationService <<Service>> {
  - notificationRepository: NotificationRepository
  - notificationRecipientRepository: NotificationRecipientRepository
  - realtimePublisher: NotificationRealtimePublisher
  - fcmPushService: FcmPushService
  --
  + createInApp(type, priority, title, body, recipients, ...): UUID
  + listInbox(accountId: UUID, filter, page, size): NotificationPage
  + unreadCount(accountId: UUID): UnreadCountResponse
  + markRead(accountId: UUID, recipientId: UUID): NotificationResponse
  + markAllRead(accountId: UUID): long
}

class FcmPushService <<Service>> {
  --
  + isReady(): boolean
  + pushToAccounts(accountIds: Set<UUID>, notification: NotificationResponse): void
}

class NotificationRealtimePublisher <<Component>> {
  --
  + subscribe(accountId: UUID, unread: long): SseEmitter
  + publishCreated(accountId: UUID, notification, unread: long): void
}

class IncidentController <<RestController>> {
  --
  + create(request, auth): ApiResponse
  + listByTour(tourId: UUID): ApiResponse
  + attachEvidence(...): ApiResponse
}
class IncidentManagementController <<RestController>> {
  --
  + acknowledge(incidentId, auth): ApiResponse
  + escalate(incidentId, auth): ApiResponse
  + resolve(incidentId, auth): ApiResponse
}
class TourMediaController <<RestController>> {
  --
  + upload(...): ApiResponse
  + getTourTimeline(tourId: UUID): ApiResponse
  + moderate(mediaId: UUID, request): ApiResponse
}
class NotificationController <<RestController>> {
  --
  + listInbox(...): ApiResponse
  + unreadCount(auth): ApiResponse
  + stream(auth): SseEmitter
  + markRead(recipientId): ApiResponse
  + registerDeviceToken(request): ApiResponse
}

IncidentController --> IncidentService
IncidentManagementController --> IncidentReviewService
TourMediaController --> TourMediaService
NotificationController --> NotificationService
NotificationController --> NotificationRealtimePublisher
IncidentServiceImpl --> IncidentReportRepository
IncidentServiceImpl --> NotificationService
IncidentReviewService --> IncidentReportRepository
TourMediaService --> TourMediaRepository
TourMediaService --> NotificationService
TourMediaService ..> LivestreamAccessService : audience rules (related)
NotificationService --> NotificationRepository
NotificationService --> NotificationRecipientRepository
NotificationService --> NotificationRealtimePublisher
NotificationService --> FcmPushService
@enduml
```

### 3.6.2 Class Specifications

| Class | Responsibility |
|---|---|
| `IncidentService` / `Impl` | Field create/list incident, attach evidence, missing-student workflow. |
| `IncidentReviewService` | Tour Manager acknowledge / escalate / resolve. |
| `TourMediaService` | Upload, timeline visibility, moderation, policy hide/delete. |
| `LivestreamAccessService` | Guide start / watch permission by role, audience, assignment. |
| `NotificationService` | In-app create, inbox, unread, mark-read; fans out SSE + optional FCM. |
| `FcmPushService` | Optional Firebase push when enabled + credentials present. |

### 3.6.3 Incident Reporting Sequence Diagram

**Figure 3.13: Incident Reporting and Escalation Sequence Diagram**

```plantuml
@startuml
title Incident Reporting and Escalation Sequence
actor "Tour Guide" as Guide
participant "Mobile App" as App
participant "IncidentController" as C
participant "IncidentService" as S
participant "AttendanceSessionService" as Attendance
participant "TrackingService" as Tracking
participant "NotificationService" as N
participant "IncidentRepository" as R

Guide -> App: create incident report
App -> C: submit incident with evidence
C -> S: createIncident(request)
S -> Attendance: get latest attendance status
S -> Tracking: get last vehicle / selected tracker location
S -> R: save incident (operation_plan_id)
S -> N: notify Tour Manager / School / Ops
S --> C: incident created
C --> App: incident id/status
@enduml
```

### 3.6.4 Media Visibility Sequence Diagram

**Figure 3.14: Media Visibility Sequence Diagram**

```plantuml
@startuml
title Media Upload Moderation and Parent Visibility
actor "Tour Guide" as Guide
actor Parent
participant "MediaController" as C
participant "MediaService" as S
participant "LivestreamAccessService" as LiveAccess
participant "MediaRepository" as R
participant "StorageService" as Storage

Guide -> C: upload media
C -> S: create media item
S -> Storage: store file
S -> R: save media PENDING_REVIEW
note right: Ops/TM moderation required before parent gallery

Parent -> C: view media timeline
C -> S: listVisibleMedia(parent, plan)
S -> S: filter by trip link / tagged child / role
S -> R: query approved media
S --> C: visible media only
C --> Parent: media timeline

note over LiveAccess
Livestream join uses LivestreamAccessService
(role, audience, assignment) — not MEDIA consent rows.
end note
@enduml
```

### 3.6.5 Design Notes

| Area | Design Note |
|---|---|
| Incident evidence | Images, videos, attendance snapshots, and tracking references are stored as file resources and linked to incident records. |
| Missing student support | Combines latest attendance, assigned vehicle/group, last known vehicle location, and selected tracker data if available. |
| Media visibility | Visible after approval within trip-link / role / tag scope. Mandatory tour terms cover processing; FACE decline does not hide all media by itself. |
| Livestream | Controlled by tour status, actor assignment, and `LivestreamAccessService`. |
| Notification | Critical alerts use priority and fallback policy. Per-recipient delivery state is stored in `notification_recipients`. |

## 3.7 Blog, News and Announcements

Public and admin content for marketing articles, news, and announcements is served by the blog module on the web portal and Spring Boot blog APIs. It is orthogonal to tour safety workflows: published content is read by guests; CRUD and moderation are permission-gated for Admin / marketing roles. Detailed class/sequence design follows `KTBMS-BLOG-EDS-001` in the implementation package and is omitted here to keep Report 4 focused on booking → consent → READY → field execution.

---

# End of Report 4
