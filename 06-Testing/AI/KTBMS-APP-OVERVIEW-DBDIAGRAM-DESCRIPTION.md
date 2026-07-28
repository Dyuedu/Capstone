# KTBMS - App Overview DB Diagram Description

## Identity Access

This sub-diagram covers account identity, RBAC role assignment, user profiles, audit logs, and privacy requests.

Related tables: `accounts`, `roles`, `account_roles`, `user_profiles`, `audit_logs`, `data_anonymization_requests`, `schools`, `school_representative_registration_requests`, `document_metadata`.

1. `accounts` is the central identity table for all actors in the system.
2. `roles` and `account_roles` assign system roles to accounts. The current schema stores permission data in `roles.permissions` JSONB.
3. `user_profiles` stores role-specific data such as school, role type, guide info, contact details, and extra attributes.
4. `school_representative_registration_requests` manages school representative onboarding and approval.
5. `audit_logs` records important system actions for traceability.
6. `data_anonymization_requests` tracks privacy and account data lifecycle requests.

Cross-domain note: `user_profiles.school_id` links Identity Access to School Management, while account IDs are referenced across booking, operations, attendance, media, tracking, livestream, and AI features.

Figure 6: Database Design - Identity Access

### Table Descriptions

| No | Table | Description |
| --- | --- | --- |
| 01 | `accounts` | Central identity record for authenticated users.<br>- Primary keys: `id`<br>- Foreign keys: none |
| 02 | `roles` | System role definitions and JSONB permission payload.<br>- Primary keys: `id`<br>- Foreign keys: none |
| 03 | `account_roles` | Many-to-many assignment between accounts and roles.<br>- Primary keys: `account_id`, `role_id`<br>- Foreign keys: `account_id`, `role_id` |
| 04 | `user_profiles` | Role-specific profile information for actors.<br>- Primary keys: `id`<br>- Foreign keys: `account_id` |
| 05 | `audit_logs` | Cross-system audit events and status transitions.<br>- Primary keys: `id`<br>- Foreign keys: `actor_account_id` |
| 06 | `data_anonymization_requests` | Privacy and account anonymization workflow.<br>- Primary keys: `id`<br>- Foreign keys: `requester_account_id`, `target_account_id` |
| 07 | `schools` | School master data used by identity and booking domains.<br>- Primary keys: `id`<br>- Foreign keys: none |
| 08 | `school_representative_registration_requests` | School representative registration review workflow.<br>- Primary keys: `id`<br>- Foreign keys: `account_id`, `profile_id`, `school_id`, `candidate_school_id`, `proof_document_id` |
| 09 | `document_metadata` | Shared uploaded-file metadata used as proof documents and media references.<br>- Primary keys: `id`<br>- Foreign keys: none |

## Tour Catalog & Content

This sub-diagram manages destinations, activities, reusable tour packages, package images, and public blog content.

Related tables: `destinations`, `activity_templates`, `tour_packages`, `tour_package_itinerary_item`, `tour_package_images`, `blog_posts`, `document_metadata`, `accounts`.

1. `destinations` stores destination partner/location information.
2. `activity_templates` defines reusable activities under each destination.
3. `tour_packages` represents publishable tour products.
4. `tour_package_itinerary_item` composes a package itinerary from activities and custom items.
5. `tour_package_images` links package images to uploaded document metadata.
6. `blog_posts` stores content articles authored by accounts.

Cross-domain note: Catalog records are consumed by booking and operation planning. Images and blogs connect to `document_metadata` and `accounts`.

Figure 7: Database Design - Tour Catalog & Content

### Table Descriptions

| No | Table | Description |
| --- | --- | --- |
| 01 | `destinations` | Destination/venue master data.<br>- Primary keys: `id`<br>- Foreign keys: none |
| 02 | `activity_templates` | Reusable activities linked to destinations.<br>- Primary keys: `id`<br>- Foreign keys: `destination_id` |
| 03 | `tour_packages` | Reusable tour package definitions.<br>- Primary keys: `id`<br>- Foreign keys: none |
| 04 | `tour_package_itinerary_item` | Ordered itinerary items for tour packages.<br>- Primary keys: `id`<br>- Foreign keys: `tour_package_id`, `activity_id` |
| 05 | `tour_package_images` | Package image metadata and cover ordering.<br>- Primary keys: `id`<br>- Foreign keys: `tour_package_id`, `document_metadata_id`, `created_by_account_id` |
| 06 | `blog_posts` | Public/admin blog content.<br>- Primary keys: `id`<br>- Foreign keys: `author_id` |

## Booking & Contracts

This sub-diagram manages booking requests, proposal versions, contract templates, contract records, and payment transactions.

Related tables: `bookings`, `booking_versions`, `contract_templates`, `contracts`, `transactions`, `tour_packages`, `schools`, `user_profiles`.

1. `bookings` is the main school trip request record.
2. `booking_versions` stores versioned proposal data for a booking.
3. `contract_templates` stores reusable contract content and clauses.
4. `contracts` binds an accepted proposal version to a generated/signed contract.
5. `transactions` stores contract payment records.

Cross-domain note: Bookings link school representatives, schools, packages, operation plans, media, incidents, and contracts.

Figure 8: Database Design - Booking & Contracts

### Table Descriptions

| No | Table | Description |
| --- | --- | --- |
| 01 | `bookings` | Main booking/trip request record.<br>- Primary keys: `id`<br>- Foreign keys: none enforced in current dump |
| 02 | `booking_versions` | Versioned sales proposal details for each booking.<br>- Primary keys: `id`<br>- Foreign keys: `booking_id` |
| 03 | `contract_templates` | Reusable contract template definitions.<br>- Primary keys: `id`<br>- Foreign keys: none |
| 04 | `contracts` | Contract generated from a booking version.<br>- Primary keys: `id`<br>- Foreign keys: `booking_version_id`, `contract_template_id` |
| 05 | `transactions` | Payment transaction records for contracts.<br>- Primary keys: `id`<br>- Foreign keys: `contract_id` |

## Operations & Roster

This sub-diagram manages approved trip operations, checkpoints, vehicles, roster imports, student roster records, accompanying participants, and parent links.

Related tables: `operation_plans`, `operation_checkpoints`, `operation_vehicles`, `operation_vehicle_rosters`, `booking_roster_students`, `booking_roster_accompanying`, `roster_import_batches`, `parent_links`.

1. `operation_plans` converts a booking into an executable tour operation.
2. `operation_checkpoints` defines ordered operational stops.
3. `operation_vehicles` stores vehicle rows assigned to the plan.
4. `operation_vehicle_rosters` maps students to vehicles.
5. `booking_roster_students` stores imported student roster data.
6. `booking_roster_accompanying` stores non-student participants such as teachers or accompanying parents.
7. `parent_links` links parent profiles to roster students or accompanying records.

Cross-domain note: Operations depend on bookings, schools, accounts, user profiles, transport vehicles, attendance, tracking, livestream, and media.

Figure 9: Database Design - Operations & Roster

### Table Descriptions

| No | Table | Description |
| --- | --- | --- |
| 01 | `operation_plans` | Executable tour plan created from a booking.<br>- Primary keys: `id`<br>- Foreign keys: none enforced in current dump |
| 02 | `operation_checkpoints` | Ordered stops/checkpoints in an operation plan.<br>- Primary keys: `id`<br>- Foreign keys: `operation_plan_id`, `activity_id` |
| 03 | `operation_vehicles` | Vehicles assigned to an operation plan.<br>- Primary keys: `id`<br>- Foreign keys: `operation_plan_id`, `vehicle_id`, `tour_guide_profile_id` |
| 04 | `operation_vehicle_rosters` | Student-to-vehicle assignments.<br>- Primary keys: `id`<br>- Foreign keys: `operation_plan_id`, `roster_student_id`, `assigned_by_account_id` |
| 05 | `booking_roster_students` | Imported roster students for a plan.<br>- Primary keys: `id`<br>- Foreign keys: `operation_plan_id`, `school_id`, `import_batch_id`, `profile_image_document_metadata_id` |
| 06 | `booking_roster_accompanying` | Accompanying participants in a trip roster.<br>- Primary keys: `id`<br>- Foreign keys: `account_id`, `import_batch_id`, `operation_plan_id`, `school_id`, `user_profile_id`, `operation_vehicle_id` |
| 07 | `roster_import_batches` | Metadata for roster import files and results.<br>- Primary keys: `id`<br>- Foreign keys: `booking_id`, `school_id`, `uploaded_by_account_id` |
| 08 | `parent_links` | Parent-to-child/trip roster links.<br>- Primary keys: `id`<br>- Foreign keys: `parent_profile_id`, `roster_accompanying_id` |

## Transport & Tracking Input

This sub-diagram manages transport providers, physical vehicles, GPS devices, device credentials, tracker assignments, and raw telemetry ingestion.

Related tables: `transport_providers`, `vehicles`, `gps_devices`, `gps_device_credentials`, `tracker_assignments`, `telemetry_events`.

1. `transport_providers` stores transport partner data.
2. `vehicles` stores vehicle registry records.
3. `gps_devices` stores provisioned GPS device status.
4. `gps_device_credentials` stores secure credential metadata for GPS devices.
5. `tracker_assignments` maps devices to operation plans and roster students.
6. `telemetry_events` stores GPS/LBS telemetry submitted by devices.

Cross-domain note: Tracking input connects transport assets with operation plans and roster students, then feeds journeys, checkpoint events, alerts, and incidents.

Figure 10: Database Design - Transport & Tracking Input

### Table Descriptions

| No | Table | Description |
| --- | --- | --- |
| 01 | `transport_providers` | Transport company/provider master data.<br>- Primary keys: `id`<br>- Foreign keys: none |
| 02 | `vehicles` | Vehicle registry records.<br>- Primary keys: `id`<br>- Foreign keys: `provider_id` |
| 03 | `gps_devices` | GPS device inventory and runtime state.<br>- Primary keys: `id`<br>- Foreign keys: none |
| 04 | `gps_device_credentials` | Device authentication credential metadata.<br>- Primary keys: `id`<br>- Foreign keys: `device_id` |
| 05 | `tracker_assignments` | Device assignment to operation/student context.<br>- Primary keys: `id`<br>- Foreign keys: `operation_plan_id`, `roster_student_id`, `device_id`, `assigned_by_account_id` |
| 06 | `telemetry_events` | Raw tracking telemetry events from devices.<br>- Primary keys: `id`<br>- Foreign keys: `assignment_id`, `credential_id`, `device_id` |

## Tracking, Incident & Attendance

This sub-diagram manages live journeys, checkpoint events, tracking alerts, incidents, attendance sessions, attendance records, and face embeddings.

Related tables: `vehicle_journeys`, `operation_checkpoint_events`, `tracking_alerts`, `incident_reports`, `attendance_sessions`, `attendance_records`, `face_embedding`.

1. `vehicle_journeys` records vehicle movement lifecycle during a trip.
2. `operation_checkpoint_events` records arrival/departure events at checkpoints.
3. `tracking_alerts` stores tracking anomalies and alert resolution.
4. `incident_reports` stores incidents reported during operations.
5. `attendance_sessions` opens/closes attendance-taking sessions.
6. `attendance_records` stores per-student attendance outcomes.
7. `face_embedding` stores roster-student face vectors for recognition.

Cross-domain note: This area depends on operation plans, checkpoints, vehicles, telemetry, accounts, roster students, and bookings.

Figure 11: Database Design - Tracking, Incident & Attendance

### Table Descriptions

| No | Table | Description |
| --- | --- | --- |
| 01 | `vehicle_journeys` | Journey state for operation vehicles.<br>- Primary keys: `id`<br>- Foreign keys: `operation_plan_id`, `operation_vehicle_id`, `started_by_account_id`, `completed_by_account_id` |
| 02 | `operation_checkpoint_events` | Arrival/departure events at checkpoints.<br>- Primary keys: `id`<br>- Foreign keys: `actor_account_id`, `checkpoint_id`, `journey_id`, `telemetry_event_id` |
| 03 | `tracking_alerts` | Tracking alerts and resolution metadata.<br>- Primary keys: `id`<br>- Foreign keys: `acknowledged_by_account_id`, `assignment_id`, `device_id`, `operation_plan_id`, `resolved_by_account_id` |
| 04 | `incident_reports` | Operational incident reports.<br>- Primary keys: `id`<br>- Foreign keys: `operation_plan_id`, `acknowledged_by`, `last_checkpoint_id`, `reporter_id`, `resolved_by`, `tour_id` |
| 05 | `attendance_sessions` | Attendance session header per tour/checkpoint.<br>- Primary keys: `id`<br>- Foreign keys: `started_by`, `closed_by`, `operation_checkpoint_id` |
| 06 | `attendance_records` | Per-student attendance result.<br>- Primary keys: `id`<br>- Foreign keys: `session_id`, `checkpoint_id`, `overridden_by` |
| 07 | `face_embedding` | Face vector data for roster students.<br>- Primary keys: `id`<br>- Foreign keys: `roster_student_id` |

## Media, Livestream & AI

This sub-diagram manages tour media, livestream sessions, livestream audiences, AI chat conversations, AI messages, AI knowledge chunks, and system policies.

Related tables: `tour_media`, `livestream_sessions`, `livestream_session_audiences`, `ai_conversation`, `ai_message`, `ai_knowledge_chunk`, `system_policies`.

1. `tour_media` stores approved/rejected media uploaded during operations.
2. `livestream_sessions` stores live session metadata for tours.
3. `livestream_session_audiences` defines which operation vehicles can view a livestream.
4. `ai_conversation` and `ai_message` store chatbot sessions and messages.
5. `ai_knowledge_chunk` stores searchable AI knowledge and embeddings.
6. `system_policies` stores configurable system policy switches.

Cross-domain note: Media and livestream features connect to accounts, bookings, operation plans, operation checkpoints, operation vehicles, and document metadata. AI features connect to accounts and policy/admin configuration.

Figure 12: Database Design - Media, Livestream & AI

### Table Descriptions

| No | Table | Description |
| --- | --- | --- |
| 01 | `tour_media` | Tour media metadata and moderation status.<br>- Primary keys: `id`<br>- Foreign keys: `tour_id`, `document_metadata_id` |
| 02 | `livestream_sessions` | Livestream room/session metadata.<br>- Primary keys: `id`<br>- Foreign keys: `checkpoint_id`, `operation_vehicle_id`, `guide_id` |
| 03 | `livestream_session_audiences` | Vehicle-level audience scope for livestreams.<br>- Primary keys: `id`<br>- Foreign keys: `operation_vehicle_id`, `session_id` |
| 04 | `ai_conversation` | AI chatbot conversation session.<br>- Primary keys: `id`<br>- Foreign keys: `account_id` |
| 05 | `ai_message` | Messages inside AI conversations.<br>- Primary keys: `id`<br>- Foreign keys: `conversation_id` |
| 06 | `ai_knowledge_chunk` | AI knowledge chunks with embedding data.<br>- Primary keys: `id`<br>- Foreign keys: `updated_by` |
| 07 | `system_policies` | Configurable policy records.<br>- Primary keys: `id`<br>- Foreign keys: `updated_by` |
