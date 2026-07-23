# CAPSTONE PROJECT REPORT

# Report 4 - Software Design Document

## VentourKids - Kids' Tour Booking and Monitoring System (KTBMS)

**Hanoi, June 2026**

---

# Table of Contents

- [I. Record of Changes](#i-record-of-changes)
- [II. Software Design Document](#ii-software-design-document)
  - [1. System Design](#1-system-design)
    - [1.1 System Architecture](#11-system-architecture)
    - [1.2 Package Diagram](#12-package-diagram)
  - [2. Database Design](#2-database-design)
    - [3. Detailed Design](#3-detailed-design)
    - [3.1 Account Registration Authentication Lifecycle](#31-account-registration-authentication-lifecycle)
    - [3.2 School Booking and Operation Planning](#32-school-booking-and-operation-planning)
    - [3.3 Roster and School-Managed Authorization](#33-roster-and-school-managed-authorization)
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

*A - Added M - Modified D - Deleted*

---

# II. Software Design Document

# 1. System Design

This document describes the technical design of VentourKids after the revised project scope. The main design decisions are:

- Parent dynamic consent is not implemented in the MVP. The system stores school-managed paper authorization records.
- Student group GPS tracking is not implemented. Student groups remain operational units for supervision, attendance, and media grouping only.
- Vehicle GPS/LBS tracking is the default location layer.
- Selected individual trackers are assigned only to students who require higher supervision and have valid authorization.
- QR codes on physical GPS/LBS devices are used for device assignment and device replacement.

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
- No dynamic parent consent in MVP.
- Authorization is school-managed paper confirmation.
- GPS/LBS tracking targets vehicles by default.
- Individual tracker is assigned only to selected students.
- QR code identifies devices during assignment/replacement.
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
| 06 | Object Storage | Stores uploaded files such as contracts, paper authorization evidence, face samples, media, and incident evidence. |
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
| 04 | `ventourkids-api.school` | School, class, student, parent-child linking, roster import, and school-side authorization records. |
| 05 | `ventourkids-api.booking` | Tour request, proposal, booking, contract, invoice, payment, and refund tracking. |
| 06 | `ventourkids-api.operation` | Operation plan, itinerary, vehicle assignment, tour groups, guide assignment, checklist, and plan locking. |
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

The database is designed around bounded contexts: identity and RBAC, school/student roster, booking and operation planning, school-managed authorization, attendance, vehicle tracking, selected student tracking, media/livestream, incident, notification, and audit/reporting.

## 2.1 Revised ERD Scope

The ERD has been revised according to the new project scope:

| No | Change Area | Design Decision |
|---:|---|---|
| 01 | Consent / Authorization | Dynamic parent consent is replaced by `student_tour_authorizations`, which records school-managed paper authorization status. |
| 02 | Student grouping | `students.tour_group_id` is removed. Student grouping is now tour-specific through `tour_participants` and `tour_group_members`. |
| 03 | GPS tracking | `tracker_assignments` supports `VEHICLE` and `SELECTED_STUDENT` targets only. Student groups are not GPS tracking targets. |
| 04 | Device QR | `gps_devices.qr_code_value` identifies physical devices during assignment and replacement. |
| 05 | Device replacement | `device_replacement_logs` records old/new devices, reason, actor, timestamp, and sync status. |
| 06 | Notifications | `notification_recipients` stores per-recipient delivery/read status instead of duplicating status in the notification master record. |
| 07 | Media visibility | `media_student_tags` supports authorization-aware media visibility checks. |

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

entity "student_tour_authorizations" as student_tour_authorizations {
  *id : UUID <<PK>>
  tour_participant_id : UUID <<FK>> <<UK>>
  participation_authorized : boolean
  face_attendance_allowed : boolean
  media_allowed : boolean
  livestream_allowed : boolean
  selected_tracker_allowed : boolean
  health_info_provided : boolean
  source_type : enum
  confirmed_by_account_id : UUID <<FK>>
  confirmed_at : timestamp
  evidence_file_id : UUID <<FK>>
  status : enum
  created_at : timestamp
  updated_at : timestamp
}

entity "authorization_history" as authorization_history {
  *id : UUID <<PK>>
  authorization_id : UUID <<FK>>
  changed_by_account_id : UUID <<FK>>
  previous_status : enum
  new_status : enum
  change_reason : text
  changed_at : timestamp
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
tour_participants ||--o{ student_tour_authorizations
file_resources ||--o{ student_tour_authorizations
student_tour_authorizations ||--o{ authorization_history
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
| 43 | `student_tour_authorizations` | Stores school-managed paper authorization status for participation, face attendance, media, livestream, and selected tracker assignment.<br>Primary keys: `id`<br>Foreign keys: `tour_participant_id, confirmed_by_account_id, evidence_file_id` |
| 44 | `authorization_history` | Stores auditable authorization status changes.<br>Primary keys: `id`<br>Foreign keys: `authorization_id, changed_by_account_id` |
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
| 57 | `media_student_tags` | Stores optional links between media and tour participants for authorization-aware visibility checks.<br>Primary keys: `id`<br>Foreign keys: `media_item_id, tour_participant_id, tagged_by_account_id` |
| 58 | `livestream_sessions` | Stores livestream room, recording, and retention metadata.<br>Primary keys: `id`<br>Foreign keys: `operation_plan_id, tour_group_id, started_by_account_id` |
| 59 | `notifications` | Stores notification message metadata.<br>Primary keys: `id`<br>Foreign keys: `-` |
| 60 | `notification_recipients` | Stores per-recipient notification delivery/read status.<br>Primary keys: `id`<br>Foreign keys: `notification_id, recipient_account_id` |
| 61 | `notification_templates` | Stores reusable notification templates.<br>Primary keys: `id`<br>Foreign keys: `-` |
| 62 | `audit_logs` | Stores security and business audit records.<br>Primary keys: `id`<br>Foreign keys: `actor_account_id` |
| 63 | `report_exports` | Stores report export jobs and files.<br>Primary keys: `id`<br>Foreign keys: `operation_plan_id, requested_by_account_id` |
| 64 | `feedbacks` | Stores post-tour feedback records.<br>Primary keys: `id`<br>Foreign keys: `operation_plan_id, submitted_by_account_id` |

---

# 3. Detailed Design

The detailed design focuses on the main workflows that have high business value and direct impact on safety, authorization, and field operation.

## 3.1 Authentication and Account Management

This feature handles login, account access, RBAC validation, profile access, and audit logging. All protected APIs require a valid JWT and role/permission checks.

### 3.1.1 Class Diagram

**Figure 3.1: Authentication and Account Management Class Diagram**

```plantuml
@startuml
title Authentication and Account Management - Class Diagram
skinparam classAttributeIconSize 0
class AccountController
class AuthController
class AccountService
class AuthService
class JwtTokenProvider
class RolePermissionService
class AccountRepository
class RoleRepository
class PermissionRepository
class AuditLogService

AuthController --> AuthService
AccountController --> AccountService
AuthService --> JwtTokenProvider
AuthService --> AccountRepository
AuthService --> RolePermissionService
AccountService --> AccountRepository
RolePermissionService --> RoleRepository
RolePermissionService --> PermissionRepository
AccountService --> AuditLogService
@enduml
```

### 3.1.2 Class Specifications

| Class | Responsibility |
|---|---|
| `AuthController` | Receives login, reset password, and token-related API requests. |
| `AuthService` | Authenticates accounts, validates credentials, checks status, and coordinates token generation. |
| `JwtTokenProvider` | Generates and validates JWT tokens. |
| `RolePermissionService` | Loads roles and permissions for access control decisions. |
| `AuditLogService` | Records sensitive authentication and account actions. |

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

## 3.2 School Booking and Operation Planning

This feature converts a confirmed school booking into an executable operation plan. It includes itinerary preparation, vehicle assignment, tour guide assignment, operational groups, checklists, and plan locking.

### 3.2.1 Class Diagram

**Figure 3.3: Booking and Operation Planning Class Diagram**

```plantuml
@startuml
title Booking and Operation Planning - Class Diagram
skinparam classAttributeIconSize 0
class BookingController
class OperationPlanController
class BookingService
class OperationPlanService
class VehicleAssignmentService
class GuideAssignmentService
class PlanLockService
class BookingRepository
class OperationPlanRepository
class VehicleRepository
class TourGroupRepository

BookingController --> BookingService
OperationPlanController --> OperationPlanService
BookingService --> BookingRepository
OperationPlanService --> OperationPlanRepository
OperationPlanService --> VehicleAssignmentService
OperationPlanService --> GuideAssignmentService
OperationPlanService --> PlanLockService
VehicleAssignmentService --> VehicleRepository
GuideAssignmentService --> TourGroupRepository
@enduml
```

### 3.2.2 Class Specifications

| Class | Responsibility |
|---|---|
| `BookingService` | Manages school requests, bookings, contracts, and payment-related state transitions. |
| `OperationPlanService` | Creates and updates operation plans for confirmed bookings. |
| `VehicleAssignmentService` | Validates vehicle availability and capacity. |
| `GuideAssignmentService` | Assigns guides to vehicles or operational groups. |
| `PlanLockService` | Prevents uncontrolled changes after the operation plan is locked. |

### 3.2.3 Create Operation Plan Sequence Diagram

**Figure 3.4: Create Operation Plan Sequence Diagram**

```plantuml
@startuml
title Create Operation Plan Sequence
actor "Tour Operator Staff" as Operator
participant "OperationPlanController" as C
participant "OperationPlanService" as S
participant "BookingRepository" as B
participant "VehicleRepository" as V
participant "TourGroupRepository" as G
participant "NotificationService" as N

Operator -> C: create operation plan
C -> S: createPlan(request)
S -> B: getConfirmedBooking(bookingId)
B --> S: booking
S -> V: validateVehicleCapacity(vehicleIds)
V --> S: vehicles
S -> G: createOperationalGroups(plan, vehicles, guides)
G --> S: groups
S -> S: create itinerary/checklists
S -> N: notifyTourManagerForReview(plan)
S --> C: operation plan detail
C --> Operator: plan created
@enduml
```

## 3.3 Roster and School-Managed Authorization

This feature replaces dynamic parent consent. Schools collect paper consent/commitment forms outside the system. The system stores authorization status and uses it for operational checks such as face attendance, media visibility, livestream access, and selected tracker assignment.

### 3.3.1 Class Diagram

**Figure 3.5: Roster and School-Managed Authorization Class Diagram**

```plantuml
@startuml
title Roster and School-Managed Authorization - Class Diagram
skinparam classAttributeIconSize 0
class RosterController
class AuthorizationController
class RosterImportService
class StudentService
class TourParticipantService
class AuthorizationService
class DocumentService
class FileStorageService
class StudentRepository
class TourParticipantRepository
class AuthorizationRepository

RosterController --> RosterImportService
AuthorizationController --> AuthorizationService
RosterImportService --> StudentService
RosterImportService --> TourParticipantService
RosterImportService --> DocumentService
DocumentService --> FileStorageService
StudentService --> StudentRepository
TourParticipantService --> TourParticipantRepository
AuthorizationService --> AuthorizationRepository
AuthorizationService --> DocumentService
@enduml
```

### 3.3.2 Class Specifications

| Class | Responsibility |
|---|---|
| `RosterImportService` | Imports student roster and creates or updates student records. |
| `TourParticipantService` | Creates tour-specific student participation records. |
| `AuthorizationService` | Records school-confirmed authorization status and validates authorization rules. |
| `DocumentService` | Manages uploaded paper evidence and student document status. |
| `FileStorageService` | Stores files and returns file metadata. |

### 3.3.3 Confirm Paper Authorization Sequence Diagram

**Figure 3.6: Confirm Paper Authorization Sequence Diagram**

```plantuml
@startuml
title Confirm Paper Authorization Sequence
actor "School Representative" as SchoolRep
participant "AuthorizationController" as C
participant "AuthorizationService" as S
participant "TourParticipantRepository" as P
participant "FileStorageService" as F
participant "AuthorizationRepository" as R
participant "AuditLogService" as A
participant "NotificationService" as N

SchoolRep -> C: confirm authorization status
C -> S: updateAuthorization(request)
S -> P: findTourParticipant(student, tour)
P --> S: participant
alt evidence file provided
  S -> F: store evidence file
  F --> S: fileResource
end
S -> R: save student_tour_authorization
S -> A: record authorization change
S -> N: notify related actors
S --> C: updated authorization
C --> SchoolRep: confirmation result
@enduml
```

## 3.4 Vehicle Tracking and QR-based Device Replacement

This feature manages GPS/LBS device inventory, QR-based device assignment, telemetry ingestion, vehicle tracking, selected student tracking, and field replacement.

### 3.4.1 Class Diagram

**Figure 3.7: Vehicle Tracking and QR Device Replacement Class Diagram**

```plantuml
@startuml
title Vehicle Tracking and QR Device Replacement - Class Diagram
skinparam classAttributeIconSize 0
class TrackerController
class TelemetryController
class TrackerAssignmentService
class DeviceRegistryService
class QRDeviceService
class TelemetryService
class TrackingAlertService
class TrackerAssignmentRepository
class GpsDeviceRepository
class TelemetryRepository
class DeviceReplacementLogRepository

TrackerController --> TrackerAssignmentService
TrackerAssignmentService --> QRDeviceService
TrackerAssignmentService --> DeviceRegistryService
TrackerAssignmentService --> TrackerAssignmentRepository
TrackerAssignmentService --> DeviceReplacementLogRepository
TelemetryController --> TelemetryService
TelemetryService --> GpsDeviceRepository
TelemetryService --> TrackerAssignmentRepository
TelemetryService --> TelemetryRepository
TelemetryService --> TrackingAlertService
@enduml
```

### 3.4.2 Class Specifications

| Class | Responsibility |
|---|---|
| `DeviceRegistryService` | Registers and manages GPS/LBS device inventory. |
| `QRDeviceService` | Resolves QR code values to valid device records. |
| `TrackerAssignmentService` | Assigns devices to vehicles or selected students and performs replacement. |
| `TelemetryService` | Accepts telemetry, validates device credentials, and stores location data. |
| `TrackingAlertService` | Generates alerts for low battery, offline status, invalid telemetry, or abnormal movement. |

### 3.4.3 Replace Tracker by QR Scan Sequence Diagram

**Figure 3.8: Replace Tracker by QR Scan Sequence Diagram**

```plantuml
@startuml
title Replace Tracker by QR Scan Sequence
actor "Tour Guide" as Guide
participant "Mobile App" as App
participant "TrackerController" as C
participant "TrackerAssignmentService" as S
participant "QRDeviceService" as QR
participant "GpsDeviceRepository" as D
participant "TrackerAssignmentRepository" as A
participant "DeviceReplacementLogRepository" as L
participant "NotificationService" as N

Guide -> App: scan QR on spare device
App -> C: replace tracker(target, qrCodeValue, reason)
C -> S: replaceDevice(request)
S -> QR: resolveDevice(qrCodeValue)
QR -> D: findByQrCodeValue(qrCodeValue)
D --> QR: newDevice
QR --> S: valid available device
S -> A: findActiveAssignment(target)
A --> S: oldAssignment
S -> A: close old assignment
S -> A: create new active assignment
S -> L: save replacement log
S -> N: notify Tour Manager
S --> C: replacement result
C --> App: success
App --> Guide: tracker replaced
@enduml
```

### 3.4.4 Telemetry Ingestion Sequence Diagram

**Figure 3.9: Telemetry Ingestion Sequence Diagram**

```plantuml
@startuml
title Telemetry Ingestion Sequence
participant "GPS/LBS Device" as Device
participant "TelemetryController" as C
participant "TelemetryService" as S
participant "GpsDeviceRepository" as D
participant "TrackerAssignmentRepository" as A
participant "TelemetryRepository" as T
participant "TrackingAlertService" as Alert
participant "RealtimeGateway" as RT

Device -> C: POST telemetry payload
C -> S: ingest(payload)
S -> D: validate device code/credential
D --> S: gpsDevice
S -> A: find active vehicle or selected-student assignment
A --> S: assignment
S -> T: save telemetry_event
S -> Alert: evaluate battery/signal/geofence
S -> RT: publish location update
S --> C: accepted
C --> Device: 200 OK
@enduml
```

## 3.5 Attendance and Field Execution

This feature supports checkpoint attendance, manual headcount, face attendance suggestions, attendance result review, and manual override. Face attendance depends on school-confirmed authorization status.

### 3.5.1 Class Diagram

**Figure 3.10: Attendance and Field Execution Class Diagram**

```plantuml
@startuml
title Attendance and Field Execution - Class Diagram
skinparam classAttributeIconSize 0
class AttendanceController
class FaceAttendanceController
class AttendanceService
class FaceRecognitionService
class AuthorizationValidationService
class ManualOverrideService
class AttendanceRepository
class FaceEnrollmentRepository
class AuditLogService

AttendanceController --> AttendanceService
FaceAttendanceController --> AttendanceService
AttendanceService --> AuthorizationValidationService
AttendanceService --> FaceRecognitionService
AttendanceService --> ManualOverrideService
AttendanceService --> AttendanceRepository
FaceRecognitionService --> FaceEnrollmentRepository
AttendanceService --> AuditLogService
@enduml
```

### 3.5.2 Class Specifications

| Class | Responsibility |
|---|---|
| `AttendanceService` | Creates sessions, saves attendance records, and closes sessions. |
| `FaceRecognitionService` | Calls CompreFace and interprets face matching result. |
| `AuthorizationValidationService` | Checks whether face attendance is allowed for each participant. |
| `ManualOverrideService` | Handles manual correction with reason and audit log. |
| `AttendanceRepository` | Persists attendance session and record data. |

### 3.5.3 Face Attendance Sequence Diagram

**Figure 3.11: Face Attendance Sequence Diagram**

```plantuml
@startuml
title Face Attendance Sequence
actor Teacher
participant "Mobile App" as App
participant "AttendanceController" as C
participant "AttendanceService" as S
participant "AuthorizationValidationService" as Authz
participant "CompreFace Client" as Face
participant "AttendanceRepository" as R
participant "AuditLogService" as A

Teacher -> App: start face attendance
App -> C: upload captured faces
C -> S: processFaceAttendance(session, images)
S -> Authz: check face attendance authorization
Authz --> S: allowed participants
S -> Face: match faces against enrollments
Face --> S: match suggestions
S -> R: save attendance records
S -> A: record attendance action
S --> C: result with confidence
C --> App: attendance suggestions
App --> Teacher: review and confirm
@enduml
```

## 3.6 Media, Livestream, Incident and Notification

This feature covers media upload and moderation, livestream access, incident reporting, escalation, missing-student support, and notification delivery. Visibility is controlled by role, linked child access, tour assignment, and school-confirmed authorization records.

### 3.6.1 Incident Reporting Sequence Diagram

**Figure 3.12: Incident Reporting and Escalation Sequence Diagram**

```plantuml
@startuml
title Incident Reporting and Escalation Sequence
actor "Tour Guide" as Guide
participant "Mobile App" as App
participant "IncidentController" as C
participant "IncidentService" as S
participant "AttendanceService" as Attendance
participant "TrackingService" as Tracking
participant "NotificationService" as N
participant "IncidentRepository" as R

Guide -> App: create incident report
App -> C: submit incident with evidence
C -> S: createIncident(request)
S -> Attendance: get latest attendance status
S -> Tracking: get last vehicle/selected tracker location
S -> R: save incident
S -> N: notify Tour Manager, Teacher, School
S --> C: incident created
C --> App: incident id/status
@enduml
```

### 3.6.2 Media Visibility Validation Sequence Diagram

**Figure 3.13: Media Visibility Validation Sequence Diagram**

```plantuml
@startuml
title Media Visibility Validation Sequence
actor "Tour Guide" as Guide
actor Parent
participant "MediaController" as C
participant "MediaService" as S
participant "AuthorizationValidationService" as Authz
participant "MediaRepository" as R
participant "StorageService" as Storage

Guide -> C: upload media
C -> S: create media item
S -> Storage: store file
S -> R: save media with PENDING_REVIEW
Parent -> C: view media timeline
C -> S: list visible media(parent, tour)
S -> Authz: filter by linked child, role, and authorization
Authz --> S: allowed visibility scope
S -> R: query approved media
S --> C: visible media only
C --> Parent: media timeline
@enduml
```

### 3.6.3 Design Notes

| Area | Design Note |
|---|---|
| Incident evidence | Images, videos, attendance snapshots, and tracking references are stored as file resources and linked to incident records. |
| Missing student support | The system combines latest attendance status, assigned vehicle/group, last known vehicle location, and selected tracker data if available. |
| Media visibility | Media is visible only after approval and only within the authorization and access scope. |
| Livestream | Live sessions are optional and controlled by tour status, actor assignment, and authorization policy. |
| Notification | Critical alerts use notification priority and fallback policy. Per-recipient delivery state is stored in `notification_recipients`. |

---

# End of Report 4
