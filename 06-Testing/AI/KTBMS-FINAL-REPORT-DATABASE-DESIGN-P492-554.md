# 2. Database Design

## Overall

The KTBMS database is organized around the operational lifecycle of a school tour: identity and access control, school onboarding, catalog content, booking and contracts, operation planning, roster management, transport and tracker input, tracking and incidents, attendance, media/livestream, AI assistant data, and system policy configuration.

Figure 62: Database Design

Image Detail

## Identity Access

This sub-diagram covers account identity, role assignment, user profiles, audit trails, privacy requests, school master data, school representative onboarding, and uploaded document metadata.

1. accounts is the central identity record for authenticated and registered actors.
2. roles and account_roles implement role-based access assignment; permission payloads are stored in roles.permissions JSONB.
3. user_profiles stores role-specific profile information for school staff, guides, parents, and internal staff.
4. school_representative_registration_requests manages school representative registration review and revision workflow.
5. audit_logs and data_anonymization_requests provide traceability and privacy lifecycle support.
6. document_metadata stores uploaded file metadata reused by registration, catalog, booking, media, and evidence workflows.

Cross-domain note: user_profiles.school_id links Identity Access to School Management. Account identifiers are referenced across booking, operations, attendance, media, tracking, livestream, AI, and administration features.

Figure 63: Database Design - Identity Access

Image Detail

### Table Descriptions

| No | Table | Description |
| ---: | --- | --- |
| 01 | `accounts` | Central identity record for authenticated users.<br>- Primary keys: id<br>- Foreign keys: none |
| 02 | `roles` | System role definitions and JSONB permission payload.<br>- Primary keys: id<br>- Foreign keys: none |
| 03 | `account_roles` | Many-to-many assignment between accounts and roles.<br>- Primary keys: account_id, role_id<br>- Foreign keys: account_id -> accounts.id, role_id -> roles.id |
| 04 | `user_profiles` | Role-specific profile information for actors.<br>- Primary keys: id<br>- Foreign keys: account_id -> accounts.id |
| 05 | `audit_logs` | Cross-system audit events and status transitions.<br>- Primary keys: id<br>- Foreign keys: actor_account_id -> accounts.id |
| 06 | `data_anonymization_requests` | Privacy and account anonymization workflow.<br>- Primary keys: id<br>- Foreign keys: requester_account_id -> accounts.id, target_account_id -> accounts.id |
| 07 | `schools` | School master data used by identity and booking domains.<br>- Primary keys: id<br>- Foreign keys: none |
| 08 | `school_representative_registration_requests` | School representative registration review workflow.<br>- Primary keys: id<br>- Foreign keys: account_id -> accounts.id, profile_id -> user_profiles.id, proof_document_id -> document_metadata.id, school_id -> schools.id, candidate_school_id -> schools.id |
| 09 | `document_metadata` | Shared uploaded-file metadata used as proof documents and media references.<br>- Primary keys: id<br>- Foreign keys: none |

## Tour Catalog and Content

This sub-diagram manages destination partners, reusable activities, published tour packages, package itinerary items, package images, and public blog content.

1. destinations stores venue and destination partner information.
2. activity_templates defines reusable activities that belong to destinations.
3. tour_packages represents catalog products that can be drafted, published, archived, or deactivated.
4. tour_package_itinerary_item composes package schedules from normal activities and pickup/dropoff placeholders.
5. tour_package_images links package media to document metadata and identifies cover images.
6. blog_posts stores news, announcements, policy updates, and tour story content.

Cross-domain note: Catalog data is consumed by booking and operation planning. Images and blogs connect to document metadata and account authorship.

Figure 64: Database Design - Tour Catalog and Content

Image Detail

### Table Descriptions

| No | Table | Description |
| ---: | --- | --- |
| 01 | `destinations` | Destination and venue master data.<br>- Primary keys: id<br>- Foreign keys: none |
| 02 | `activity_templates` | Reusable activities linked to destinations.<br>- Primary keys: id<br>- Foreign keys: destination_id -> destinations.id |
| 03 | `tour_packages` | Reusable tour package definitions.<br>- Primary keys: id<br>- Foreign keys: none |
| 04 | `tour_package_itinerary_item` | Ordered itinerary items for tour packages.<br>- Primary keys: id<br>- Foreign keys: activity_id -> activity_templates.id, tour_package_id -> tour_packages.id |
| 05 | `tour_package_images` | Package image metadata and cover ordering.<br>- Primary keys: id<br>- Foreign keys: tour_package_id -> tour_packages.id, document_metadata_id -> document_metadata.id, created_by_account_id -> accounts.id |
| 06 | `blog_posts` | Public and admin blog content.<br>- Primary keys: id<br>- Foreign keys: author_id -> accounts.id |

## Booking and Contracts

This sub-diagram manages school trip requests, proposal versions, reusable contract templates, generated contracts, and payment transactions.

1. bookings is the main school trip request and sales workflow record.
2. booking_versions stores versioned proposal details and snapshots for each booking.
3. contract_templates stores reusable contract content and clause definitions.
4. contracts binds an accepted booking version to a generated or signed contract record.
5. transactions records payment and refund events associated with contracts.

Cross-domain note: Bookings link school representatives, schools, tour packages, operation plans, contracts, incidents, media, and payment records.

Figure 65: Database Design - Booking and Contracts

Image Detail

### Table Descriptions

| No | Table | Description |
| ---: | --- | --- |
| 01 | `bookings` | Main booking and trip request record.<br>- Primary keys: id<br>- Foreign keys: none |
| 02 | `booking_versions` | Versioned sales proposal details for each booking.<br>- Primary keys: id<br>- Foreign keys: booking_id -> bookings.id |
| 03 | `contract_templates` | Reusable contract template definitions.<br>- Primary keys: id<br>- Foreign keys: none |
| 04 | `contracts` | Contract generated from a booking version.<br>- Primary keys: id<br>- Foreign keys: booking_version_id -> booking_versions.id, contract_template_id -> contract_templates.id |
| 05 | `transactions` | Payment transaction records for contracts.<br>- Primary keys: id<br>- Foreign keys: contract_id -> contracts.id |

## Operations and Roster

This sub-diagram manages executable operation plans, checkpoints, assigned vehicles, vehicle rosters, imported students, accompanying participants, import batches, and parent links.

1. operation_plans converts an approved booking into an executable tour operation.
2. operation_checkpoints stores ordered stops and activities in the operation route.
3. operation_vehicles assigns physical vehicles and tour guides to the operation plan.
4. operation_vehicle_rosters maps students to vehicles for day-of-trip execution.
5. booking_roster_students and booking_roster_accompanying store imported participants and accompanying adults.
6. roster_import_batches stores import file metadata, validation results, and uploaded-by traceability.
7. parent_links links parent profiles to roster students or accompanying records.

Cross-domain note: Operations depend on bookings, schools, accounts, user profiles, transport vehicles, attendance, tracking, livestream, media, and incidents.

Figure 66: Database Design - Operations and Roster

Image Detail

### Table Descriptions

| No | Table | Description |
| ---: | --- | --- |
| 01 | `operation_plans` | Executable tour plan created from a booking.<br>- Primary keys: id<br>- Foreign keys: none |
| 02 | `operation_checkpoints` | Ordered stops and checkpoints in an operation plan.<br>- Primary keys: id<br>- Foreign keys: operation_plan_id -> operation_plans.id, activity_id -> activity_templates.id |
| 03 | `operation_vehicles` | Vehicles assigned to an operation plan.<br>- Primary keys: id<br>- Foreign keys: operation_plan_id -> operation_plans.id, vehicle_id -> vehicles.id, tour_guide_profile_id -> user_profiles.id |
| 04 | `operation_vehicle_rosters` | Student-to-vehicle assignment records.<br>- Primary keys: id<br>- Foreign keys: operation_plan_id -> operation_plans.id, roster_student_id -> booking_roster_students.id, assigned_by_account_id -> accounts.id |
| 05 | `booking_roster_students` | Imported roster students for a plan.<br>- Primary keys: id<br>- Foreign keys: school_id -> schools.id, import_batch_id -> roster_import_batches.id, profile_image_document_metadata_id -> document_metadata.id, operation_plan_id -> operation_plans.id |
| 06 | `booking_roster_accompanying` | Accompanying participants in a trip roster.<br>- Primary keys: id<br>- Foreign keys: school_id -> schools.id, import_batch_id -> roster_import_batches.id, operation_plan_id -> operation_plans.id, operation_vehicle_id -> operation_vehicles.id, account_id -> accounts.id, user_profile_id -> user_profiles.id |
| 07 | `roster_import_batches` | Metadata for roster import files and results.<br>- Primary keys: id<br>- Foreign keys: booking_id -> bookings.id, school_id -> schools.id, uploaded_by_account_id -> accounts.id |
| 08 | `parent_links` | Parent-to-child or trip roster links.<br>- Primary keys: id<br>- Foreign keys: parent_profile_id -> user_profiles.id, roster_accompanying_id -> booking_roster_accompanying.id |

## Transport and Tracking Input

This sub-diagram manages transport providers, vehicle registry data, GPS device inventory, device credentials, tracker assignment, and raw telemetry ingestion.

1. transport_providers stores partner transport company information.
2. vehicles stores physical vehicle records and capacity data.
3. gps_devices stores provisioned tracker devices and runtime status.
4. gps_device_credentials stores authentication credential metadata for devices.
5. tracker_assignments maps a GPS device to an operation plan and optional roster student context.
6. telemetry_events stores raw GPS/LBS events submitted by devices.

Cross-domain note: Tracking input connects transport assets with operation plans and roster students, then feeds journeys, checkpoint events, alerts, and incident response.

Figure 67: Database Design - Transport and Tracking Input

Image Detail

### Table Descriptions

| No | Table | Description |
| ---: | --- | --- |
| 01 | `transport_providers` | Transport company and provider master data.<br>- Primary keys: id<br>- Foreign keys: none |
| 02 | `vehicles` | Vehicle registry records.<br>- Primary keys: id<br>- Foreign keys: provider_id -> transport_providers.id |
| 03 | `gps_devices` | GPS device inventory and runtime state.<br>- Primary keys: id<br>- Foreign keys: none |
| 04 | `gps_device_credentials` | Device authentication credential metadata.<br>- Primary keys: id<br>- Foreign keys: device_id -> gps_devices.id |
| 05 | `tracker_assignments` | Device assignment to operation or student context.<br>- Primary keys: id<br>- Foreign keys: operation_plan_id -> operation_plans.id, device_id -> gps_devices.id, roster_student_id -> booking_roster_students.id, assigned_by_account_id -> accounts.id |
| 06 | `telemetry_events` | Raw tracking telemetry events from devices.<br>- Primary keys: id<br>- Foreign keys: assignment_id -> tracker_assignments.id, device_id -> gps_devices.id, credential_id -> gps_device_credentials.id |

## Tracking, Incident and Attendance

This sub-diagram manages live vehicle journeys, checkpoint arrival/departure events, tracking alerts, incident reports, attendance sessions, attendance records, and face embeddings.

1. vehicle_journeys records the movement lifecycle of assigned vehicles during a trip.
2. operation_checkpoint_events records actual checkpoint arrivals and departures.
3. tracking_alerts stores tracking anomalies and their acknowledgement or resolution state.
4. incident_reports stores operational incidents reported during a tour.
5. attendance_sessions opens and closes attendance-taking sessions per tour/checkpoint context.
6. attendance_records stores per-student attendance outcomes and manual override traceability.
7. face_embedding stores roster-student face vectors used for face attendance support.

Cross-domain note: This area depends on operation plans, checkpoints, vehicles, telemetry, accounts, roster students, and bookings.

Figure 68: Database Design - Tracking, Incident and Attendance

Image Detail

### Table Descriptions

| No | Table | Description |
| ---: | --- | --- |
| 01 | `vehicle_journeys` | Journey state for operation vehicles.<br>- Primary keys: id<br>- Foreign keys: operation_plan_id -> operation_plans.id, operation_vehicle_id -> operation_vehicles.id, started_by_account_id -> accounts.id, completed_by_account_id -> accounts.id |
| 02 | `operation_checkpoint_events` | Arrival and departure events at checkpoints.<br>- Primary keys: id<br>- Foreign keys: journey_id -> vehicle_journeys.id, checkpoint_id -> operation_checkpoints.id, telemetry_event_id -> telemetry_events.id, actor_account_id -> accounts.id |
| 03 | `tracking_alerts` | Tracking alerts and resolution metadata.<br>- Primary keys: id<br>- Foreign keys: operation_plan_id -> operation_plans.id, assignment_id -> tracker_assignments.id, device_id -> gps_devices.id, acknowledged_by_account_id -> accounts.id, resolved_by_account_id -> accounts.id |
| 04 | `incident_reports` | Operational incident reports.<br>- Primary keys: id<br>- Foreign keys: tour_id -> bookings.id, reporter_id -> accounts.id, last_checkpoint_id -> operation_checkpoints.id, acknowledged_by -> accounts.id, resolved_by -> accounts.id, operation_plan_id -> operation_plans.id |
| 05 | `attendance_sessions` | Attendance session header per tour/checkpoint.<br>- Primary keys: id<br>- Foreign keys: started_by -> accounts.id, closed_by -> accounts.id, operation_checkpoint_id -> operation_checkpoints.id |
| 06 | `attendance_records` | Per-student attendance result.<br>- Primary keys: id<br>- Foreign keys: session_id -> attendance_sessions.id, overridden_by -> accounts.id, checkpoint_id -> operation_checkpoints.id |
| 07 | `face_embedding` | Face vector data for roster students.<br>- Primary keys: id<br>- Foreign keys: roster_student_id -> booking_roster_students.id |

## Media, Livestream and AI

This sub-diagram manages tour media, livestream session metadata, livestream audience scope, AI chat conversations, AI messages, AI knowledge chunks, and configurable system policies.

1. tour_media stores uploaded tour media, moderation status, and storage/document linkage.
2. livestream_sessions stores live room/session metadata for tour contexts.
3. livestream_session_audiences defines which operation vehicles can access a livestream.
4. ai_conversation and ai_message store chatbot sessions and message history.
5. ai_knowledge_chunk stores indexed knowledge content and embeddings for retrieval.
6. system_policies stores configurable policy switches and JSONB policy payloads.

Cross-domain note: Media and livestream features connect to accounts, bookings, operation plans, operation checkpoints, operation vehicles, and document metadata. AI features connect to accounts and admin-managed policies.

Figure 69: Database Design - Media, Livestream and AI

Image Detail

### Table Descriptions

| No | Table | Description |
| ---: | --- | --- |
| 01 | `tour_media` | Tour media metadata and moderation status.<br>- Primary keys: id<br>- Foreign keys: tour_id -> bookings.id |
| 02 | `livestream_sessions` | Livestream room/session metadata.<br>- Primary keys: id<br>- Foreign keys: guide_id -> accounts.id, operation_vehicle_id -> operation_vehicles.id, checkpoint_id -> operation_checkpoints.id |
| 03 | `livestream_session_audiences` | Vehicle-level audience scope for livestreams.<br>- Primary keys: id<br>- Foreign keys: session_id -> livestream_sessions.id, operation_vehicle_id -> operation_vehicles.id |
| 04 | `ai_conversation` | AI chatbot conversation session.<br>- Primary keys: id<br>- Foreign keys: account_id -> accounts.id |
| 05 | `ai_message` | Messages inside AI conversations.<br>- Primary keys: id<br>- Foreign keys: conversation_id -> ai_conversation.id |
| 06 | `ai_knowledge_chunk` | AI knowledge chunks with embedding data.<br>- Primary keys: id<br>- Foreign keys: updated_by -> accounts.id |
| 07 | `system_policies` | Configurable policy records.<br>- Primary keys: id<br>- Foreign keys: updated_by -> accounts.id |

## Database Description Table

The following table summarizes all database tables used in the KTBMS Supabase schema before the detailed field-level descriptions.

| No | Table | Description |
| ---: | --- | --- |
| 01 | `accounts` | Stores the central login and identity information for every system actor, including authentication identifier, account status, accepted terms, provider type, and audit timestamps. |
| 02 | `roles` | Defines system roles used by RBAC, including role code, display name, system-role flag, description, and JSONB permission payload consumed by authorization checks. |
| 03 | `account_roles` | Maps accounts to roles as a many-to-many relationship so one account can hold multiple responsibilities across administration, school, operation, and mobile workflows. |
| 04 | `user_profiles` | Stores role-specific profile data for actors such as school representatives, guides, parents, and staff, including school linkage, contact details, guide code, license URL, and flexible attributes. |
| 05 | `audit_logs` | Records important system actions and status transitions with actor, target, domain, action, reason, payload, and timestamp for traceability and investigation. |
| 06 | `data_anonymization_requests` | Tracks privacy lifecycle requests where a requester asks to anonymize a target account, including request status, reason, resolver, resolution time, and created timestamp. |
| 07 | `schools` | Stores school master data used by onboarding, booking, roster, and operations, including school name, address, contact channels, code, verification status, and timestamps. |
| 08 | `school_representative_registration_requests` | Manages the school representative onboarding workflow, including account/profile linkage, selected or candidate school, proof document, review status, revision history, and approval metadata. |
| 09 | `document_metadata` | Stores metadata for uploaded objects across the system, including storage bucket, object key, MIME type, size, checksum, filename, visibility, provider, ETag, and version ID. |
| 10 | `destinations` | Stores destination partner and venue information used in tour catalogs, including address, contact person, email, phone, coordinates, current price, status, and timestamps. |
| 11 | `activity_templates` | Defines reusable activity templates under destinations so catalog and operation plans can compose itineraries consistently with activity name, detail, kind, status, and timestamps. |
| 12 | `tour_packages` | Stores reusable tour package products with pricing, capacity, duration, grade target, tags, description, publication status, and staff ownership metadata. |
| 13 | `tour_package_itinerary_item` | Stores ordered itinerary items for each tour package, linking normal activities or pickup/dropoff placeholders with time, title, description, kind, and sort order. |
| 14 | `tour_package_images` | Links uploaded document metadata to tour packages as gallery or cover images, including caption, sort order, cover flag, creator, and timestamps. |
| 15 | `blog_posts` | Stores public content such as news, announcements, policy updates, and tour stories with author data, slug, category, title, excerpt, content, media, status, and publish time. |
| 16 | `bookings` | Stores the main school tour request and sales workflow data, including customer context, requested package, dates, participant counts, location details, quotation status, and lifecycle status. |
| 17 | `booking_versions` | Stores versioned proposal snapshots for a booking so quotation details, itinerary, services, pricing, validity, and acceptance state can be preserved over time. |
| 18 | `contract_templates` | Stores reusable contract template definitions with template name, version, content, clause payload, active flag, and timestamps for controlled contract generation. |
| 19 | `contracts` | Stores generated or signed contract records linked to booking versions and templates, including contract number, status, file references, monetary amount, signing metadata, and audit timestamps. |
| 20 | `transactions` | Stores payment and refund records for contracts, including transaction type, amount, payment method, paid time, reference number, notes, and created timestamp. |
| 21 | `operation_plans` | Stores executable tour plans created from bookings, including operation code, assigned operator, service date, status, version, notes, and operational timestamps. |
| 22 | `operation_checkpoints` | Stores ordered checkpoints for an operation plan, including linked activity, checkpoint kind, title, scheduled start/end time, location, notes, and sequence information. |
| 23 | `operation_vehicles` | Stores vehicles assigned to operation plans, including vehicle linkage, tour guide profile, plate snapshot, capacity snapshot, assigned time, and operational status. |
| 24 | `operation_vehicle_rosters` | Maps roster students to operation vehicles for day-of-trip execution and supervision, including assigned-by account, assignment timestamp, active flag, and plan linkage. |
| 25 | `booking_roster_students` | Stores imported student roster records for an operation plan, including student identity fields, school linkage, guardian/contact data, profile image metadata, roster status, and anonymization fields. |
| 26 | `booking_roster_accompanying` | Stores accompanying participants such as teachers or parents, including role, account/profile linkage, contact data, vehicle assignment, roster status, provisioning status, and notes. |
| 27 | `roster_import_batches` | Stores metadata and results for roster import operations, including booking, school, uploaded file, uploaded-by actor, total/success/failed rows, status, error report, and timestamps. |
| 28 | `parent_links` | Stores relationships between parent profiles and roster participants or children, including link status, verification metadata, created timestamp, and optional accompanying roster linkage. |
| 29 | `transport_providers` | Stores transport company records used by vehicle assignment, including business code, provider name, address, email, phone, status, soft-delete metadata, and timestamps. |
| 30 | `vehicles` | Stores physical vehicle registry records linked to transport providers, including plate number, vehicle type, capacity, seat map, status, inspection/insurance data, and audit metadata. |
| 31 | `gps_devices` | Stores GPS tracker inventory and runtime state, including device code, serial number, IMEI, SIM data, status, QR value, battery/network metadata, and lifecycle timestamps. |
| 32 | `gps_device_credentials` | Stores authentication credential metadata for GPS devices, including credential key, secret hash, status, validity window, last used time, and rotation information. |
| 33 | `tracker_assignments` | Maps GPS devices to operation plans and optional roster students, including assignment status, target context, assigned-by actor, validity time range, and replacement metadata. |
| 34 | `telemetry_events` | Stores raw device telemetry submitted through REST or MQTT, including coordinates, accuracy, speed, heading, battery, signal, source type, event type, security hashes, and processing quality data. |
| 35 | `vehicle_journeys` | Stores live journey state for operation vehicles during a service date, including operation plan, assigned vehicle, status, departure/arrival/completion times, actors, version, and timestamps. |
| 36 | `operation_checkpoint_events` | Stores actual checkpoint arrival or departure events linked to journeys, checkpoints, telemetry, and actors, including event type, event time, location, notes, and status. |
| 37 | `tracking_alerts` | Stores tracking anomalies and alerts, including operation plan, assignment, device, alert type, severity, status, measured value, acknowledgement, resolution, and audit timestamps. |
| 38 | `incident_reports` | Stores operational incident reports for tours, including reporter, operation plan, last checkpoint, severity, incident type, description, status, acknowledgement, resolution, and timestamps. |
| 39 | `attendance_sessions` | Stores attendance session headers opened by staff or guides for a tour/checkpoint context, including session status, start/close actors, timestamps, note, and summary counters. |
| 40 | `attendance_records` | Stores per-student attendance outcomes inside a session, including checkpoint, roster student identifier, status, source, confidence score, override information, and timestamps. |
| 41 | `face_embedding` | Stores face vectors for roster students used by face attendance, including embedding payload, provider/model metadata, quality score, active flag, and timestamps. |
| 42 | `tour_media` | Stores media uploaded during tours, including uploader, media type, booking/tour linkage, checkpoint/activity/vehicle context, caption, moderation status, face processing data, and timestamps. |
| 43 | `livestream_sessions` | Stores livestream room metadata for tours, including LiveKit room ID, guide, operation vehicle/checkpoint context, audience scope, status, egress/recording URL, viewer count, and interactions. |
| 44 | `livestream_session_audiences` | Stores explicit vehicle-level audience access for livestream sessions when the audience scope is limited to selected operation vehicles. |
| 45 | `ai_conversation` | Stores AI assistant conversation sessions linked to accounts, including title, scope, creation/update timestamps, and active/archive state for chat history management. |
| 46 | `ai_message` | Stores messages inside AI conversations, including role, content, citations/context payload, token or model metadata, and timestamps for traceable assistant responses. |
| 47 | `ai_knowledge_chunk` | Stores indexed knowledge chunks used by the AI assistant, including source text, embedding vector, audience/scope metadata, language, status, and updater information. |
| 48 | `system_policies` | Stores configurable system policy values used by administrators and services, including category, code, name, text value, JSONB value, description, updater, and timestamps. |

Table 289: Database Description Table

## Data Dictionary

The following tables use the same descriptive structure as the reference report: table name, field name, data type, field size, P/F key flag, nullable flag, unique flag, and field description.

### accounts

Central identity record for authenticated users.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `phone_number` | varchar | 20 | - | Y | Y | Phone number. |
| 3 | `password_hash` | varchar | 255 | - | Y | N | Hashed password value used for local authentication. |
| 4 | `full_name` | varchar | 255 | - | Y | N | Full name of the person. |
| 5 | `status` | varchar | 64 | - | N | N | Lifecycle status of the record. |
| 6 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 7 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 8 | `username` | varchar | 50 | - | Y | Y | Username for login or display. |
| 9 | `email` | varchar | 254 | - | Y | N | Email address. |
| 10 | `terms_accepted_at` | timestamptz | - | - | Y | N | Timestamp for Terms accepted event. |
| 11 | `terms_version` | varchar | 40 | - | Y | N | Terms version. |
| 12 | `auth_provider` | varchar | 32 | - | N | N | Allowed values: LOCAL / GOOGLE / FACEBOOK. |

Table 290: accounts Description

### roles

System role definitions and JSONB permission payload.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `code` | varchar | 100 | - | N | Y | Unique business code identifier. |
| 3 | `name` | varchar | 150 | - | N | N | Display name. |
| 4 | `description` | varchar | 500 | - | Y | N | Free-text description or remarks. |
| 5 | `is_system_role` | bool | - | - | N | N | Indicates whether the role is maintained by the system. |
| 6 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 7 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 8 | `permissions` | jsonb | - | - | N | N | JSONB permission payload assigned to the role. |

Table 291: roles Description

### account_roles

Many-to-many assignment between accounts and roles.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `account_id` | uuid | 36 | P/F | N | N | Foreign key referencing accounts.id. |
| 2 | `role_id` | uuid | 36 | P/F | N | N | Foreign key referencing roles.id. |
| 3 | `assigned_at` | timestamptz | - | - | N | N | Timestamp for Assigned event. |

Table 292: account_roles Description

### user_profiles

Role-specific profile information for actors.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `account_id` | uuid | 36 | F | Y | N | Foreign key referencing accounts.id. |
| 3 | `role_type` | varchar | 40 | - | N | N | Role type. |
| 4 | `school_id` | uuid | 36 | - | Y | N | Identifier for related School. |
| 5 | `contact_email` | varchar | 254 | - | Y | N | Contact email. |
| 6 | `contact_phone` | varchar | 20 | - | Y | N | Contact phone. |
| 7 | `department` | varchar | 150 | - | Y | N | Department. |
| 8 | `full_name` | varchar | 150 | - | Y | N | Full name of the person. |
| 9 | `position_title` | varchar | 150 | - | Y | N | Position title. |
| 10 | `participation_reason` | varchar | 1000 | - | Y | N | Participation reason. |
| 11 | `created_by_account_id` | uuid | 36 | - | Y | N | Account ID of the user who created this record. |
| 12 | `guide_code` | varchar | 20 | - | Y | Y | Guide code. |
| 13 | `license_url` | varchar | 500 | - | Y | N | URL for license. |
| 14 | `status` | varchar | 20 | - | Y | N | Lifecycle status of the record. |
| 15 | `attrs` | jsonb | - | - | N | N | JSONB extension attributes for role-specific profile data. |
| 16 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 17 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |

Table 293: user_profiles Description

### audit_logs

Cross-system audit events and status transitions.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `domain` | varchar | 40 | - | N | N | Domain. |
| 3 | `action` | varchar | 80 | - | N | N | Action. |
| 4 | `actor_account_id` | uuid | 36 | F | Y | N | Foreign key referencing accounts.id. |
| 5 | `target_id` | uuid | 36 | - | Y | N | Identifier for related Target. |
| 6 | `target_type` | varchar | 40 | - | Y | N | Target type. |
| 7 | `from_status` | varchar | 40 | - | Y | N | From status. |
| 8 | `to_status` | varchar | 40 | - | Y | N | To status. |
| 9 | `reason` | text | - | - | Y | N | Business reason or explanation. |
| 10 | `payload` | jsonb | - | - | Y | N | JSONB payload containing additional event details. |
| 11 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |

Table 294: audit_logs Description

### data_anonymization_requests

Privacy and account anonymization workflow.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `requester_account_id` | uuid | 36 | F | N | N | Foreign key referencing accounts.id. |
| 3 | `target_account_id` | uuid | 36 | F | N | N | Foreign key referencing accounts.id. |
| 4 | `status` | varchar | 40 | - | N | N | Allowed values: REQUESTED / APPROVED / COMPLETED / REJECTED. |
| 5 | `reason` | varchar | 500 | - | Y | N | Business reason or explanation. |
| 6 | `resolved_by` | uuid | 36 | - | Y | N | Resolved by. |
| 7 | `resolved_at` | timestamptz | - | - | Y | N | Timestamp when the request, incident, or alert was resolved. |
| 8 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |

Table 295: data_anonymization_requests Description

### schools

School master data used by identity and booking domains.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `address_line` | varchar | 500 | - | N | N | Physical address line. |
| 3 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 4 | `email` | varchar | 255 | - | Y | N | Email address. |
| 5 | `name` | varchar | 255 | - | N | N | Display name. |
| 6 | `phone` | varchar | 30 | - | N | N | Phone number. |
| 7 | `status` | varchar | 50 | - | N | N | Allowed values: PENDING_VERIFICATION / ACTIVE / SUSPENDED / INACTIVE / MERGED_DUPLICATE. |
| 8 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 9 | `website_url` | varchar | 500 | - | Y | N | URL for website. |
| 10 | `school_code` | varchar | 64 | - | Y | Y | School code. |

Table 296: schools Description

### school_representative_registration_requests

School representative registration review workflow.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 3 | `final_rejection_reason` | varchar | 1000 | - | Y | N | Final rejection reason. |
| 4 | `last_resubmitted_at` | timestamptz | - | - | Y | N | Timestamp for Last resubmitted event. |
| 5 | `last_revision_email_sent_at` | timestamptz | - | - | Y | N | Timestamp for Last revision email sent event. |
| 6 | `last_revision_requested_at` | timestamptz | - | - | Y | N | Timestamp for Last revision requested event. |
| 7 | `reviewed_at` | timestamptz | - | - | Y | N | Timestamp for Reviewed event. |
| 8 | `reviewed_by_account_id` | uuid | 36 | - | Y | N | Identifier for related Reviewed by account. |
| 9 | `revision_count` | int4 | - | - | N | N | Count value for revision. |
| 10 | `revision_reason` | varchar | 1000 | - | Y | N | Revision reason. |
| 11 | `status` | varchar | 50 | - | N | N | Allowed values: PENDING_PHONE_VERIFICATION / PENDING_ADMIN_APPROVAL / REVISION_REQUIRED / APPROVED / FINAL_REJECTED / CANCELLED / EXPIRED. |
| 12 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 13 | `version` | int8 | - | - | N | N | Record version number for optimistic concurrency. |
| 14 | `account_id` | uuid | 36 | F | N | N | Foreign key referencing accounts.id. |
| 15 | `profile_id` | uuid | 36 | F | N | N | Foreign key referencing user_profiles.id. |
| 16 | `proof_document_id` | uuid | 36 | F | N | Y | Foreign key referencing document_metadata.id. |
| 17 | `school_id` | uuid | 36 | F | N | N | Foreign key referencing schools.id. |
| 18 | `existing_school_selected` | bool | - | - | Y | N | Existing school selected. |
| 19 | `candidate_school_id` | uuid | 36 | F | Y | N | Foreign key referencing schools.id. |

Table 297: school_representative_registration_requests Description

### document_metadata

Shared uploaded-file metadata used as proof documents and media references.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `bucket_name` | varchar | 255 | - | N | N | Object storage bucket name. |
| 3 | `checksum_sha256` | varchar | 64 | - | Y | N | SHA-256 checksum for file integrity verification. |
| 4 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 5 | `etag` | varchar | 255 | - | Y | N | Storage provider ETag value. |
| 6 | `mime_type` | varchar | 100 | - | N | N | MIME type of the stored file. |
| 7 | `object_key` | varchar | 1024 | - | N | N | Object storage key used to locate the file. |
| 8 | `original_filename` | varchar | 255 | - | Y | N | Original filename. |
| 9 | `size_bytes` | int8 | - | - | N | N | File size in bytes. |
| 10 | `storage_provider` | varchar | 50 | - | N | N | Storage provider. |
| 11 | `version_id` | varchar | 255 | - | Y | N | Identifier for related Version. |
| 12 | `visibility` | varchar | 20 | - | N | N | Visibility scope of the stored object. |

Table 298: document_metadata Description

### destinations

Destination and venue master data.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `address` | varchar | 500 | - | Y | N | Physical address. |
| 3 | `contact_full_name` | varchar | 200 | - | Y | N | Name value for contact full. |
| 4 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 5 | `email` | varchar | 254 | - | Y | N | Email address. |
| 6 | `last_updated_price` | numeric | 14,2 | - | Y | N | Last updated price. |
| 7 | `latitude` | float8 | - | - | Y | N | Geographic latitude coordinate. |
| 8 | `longitude` | float8 | - | - | Y | N | Geographic longitude coordinate. |
| 9 | `destination_name` | varchar | 200 | - | N | N | Name value for destination. |
| 10 | `phone` | varchar | 20 | - | Y | N | Phone number. |
| 11 | `status` | varchar | 20 | - | N | N | Allowed values: ACTIVE / INACTIVE. |
| 12 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |

Table 299: destinations Description

### activity_templates

Reusable activities linked to destinations.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 3 | `detail` | text | - | - | Y | N | Detail. |
| 4 | `name` | varchar | 200 | - | N | N | Display name. |
| 5 | `status` | varchar | 20 | - | N | N | Allowed values: ACTIVE / INACTIVE. |
| 6 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 7 | `destination_id` | uuid | 36 | F | N | N | Foreign key referencing destinations.id. |
| 8 | `kind` | varchar | 20 | - | N | N | Kind. |

Table 300: activity_templates Description

### tour_packages

Reusable tour package definitions.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `base_price` | numeric | 14,2 | - | Y | N | Base price. |
| 3 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 4 | `created_by_staff_profile_id` | uuid | 36 | - | N | N | Identifier for related Created by staff profile. |
| 5 | `description` | text | - | - | Y | N | Free-text description or remarks. |
| 6 | `duration_days` | int4 | - | - | Y | N | Duration days. |
| 7 | `max_capacity` | int4 | - | - | Y | N | Max capacity. |
| 8 | `min_capacity` | int4 | - | - | Y | N | Min capacity. |
| 9 | `name` | varchar | 200 | - | N | N | Display name. |
| 10 | `status` | varchar | 20 | - | N | N | Allowed values: DRAFT / PUBLISHED / ARCHIVED / DEACTIVATED. |
| 11 | `target_grade` | varchar | 100 | - | Y | N | Target grade. |
| 12 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 13 | `updated_by_staff_profile_id` | uuid | 36 | - | Y | N | Identifier for related Updated by staff profile. |

Table 301: tour_packages Description

### tour_package_itinerary_item

Ordered itinerary items for tour packages.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 3 | `start_time` | timestamptz | - | - | N | N | Start time. |
| 4 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 5 | `activity_id` | uuid | 36 | F | Y | N | Foreign key referencing activity_templates.id. |
| 6 | `tour_package_id` | uuid | 36 | F | N | N | Foreign key referencing tour_packages.id. |
| 7 | `kind` | varchar | 20 | - | N | N | Allowed values: NORMAL / PICKUP / DROPOFF. |
| 8 | `title` | varchar | 200 | - | Y | N | Title. |
| 9 | `description` | text | - | - | Y | N | Free-text description or remarks. |
| 10 | `sort_order` | int4 | - | - | N | N | Ordering number used for display or itinerary sequence. |

Table 302: tour_package_itinerary_item Description

### tour_package_images

Package image metadata and cover ordering.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `tour_package_id` | uuid | 36 | F | N | Y | Foreign key referencing tour_packages.id. |
| 3 | `document_metadata_id` | uuid | 36 | F | N | N | Foreign key referencing document_metadata.id. |
| 4 | `caption` | varchar | 500 | - | Y | N | Caption. |
| 5 | `sort_order` | int4 | - | - | N | N | Ordering number used for display or itinerary sequence. |
| 6 | `is_cover` | bool | - | - | N | N | Indicates whether the image is the cover image. |
| 7 | `created_by_account_id` | uuid | 36 | F | N | N | Foreign key referencing accounts.id. |
| 8 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 9 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |

Table 303: tour_package_images Description

### blog_posts

Public and admin blog content.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `author_id` | uuid | 36 | F | N | N | Foreign key referencing accounts.id. |
| 3 | `author_name` | varchar | 120 | - | N | N | Name value for author. |
| 4 | `category` | varchar | 30 | - | N | N | Allowed values: NEWS / ANNOUNCEMENT / POLICY_UPDATE / TOUR_STORY. |
| 5 | `content` | text | - | - | N | N | Content. |
| 6 | `cover_image_url` | varchar | 1000 | - | Y | N | URL for cover image. |
| 7 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 8 | `excerpt` | varchar | 500 | - | N | N | Excerpt. |
| 9 | `published_at` | timestamptz | - | - | Y | N | Timestamp for Published event. |
| 10 | `slug` | varchar | 180 | - | N | Y | Slug. |
| 11 | `status` | varchar | 20 | - | N | N | Allowed values: DRAFT / PUBLISHED / ARCHIVED. |
| 12 | `title` | varchar | 200 | - | N | N | Title. |
| 13 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 14 | `media` | jsonb | - | - | N | N | Media. |

Table 304: blog_posts Description

### bookings

Main booking and trip request record.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `confirmed_by_profile_id` | uuid | 36 | - | Y | N | Identifier for related Confirmed by profile. |
| 3 | `status` | varchar | 40 | - | N | N | Lifecycle status of the record. |
| 4 | `confirmed_at` | timestamptz | - | - | Y | N | Timestamp for Confirmed event. |
| 5 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 6 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 7 | `desired_tour_date` | date | - | - | N | N | Desired tour date. |
| 8 | `expected_student_count` | int4 | - | - | N | N | Count value for expected student. |
| 9 | `sales_staff_profile_id` | uuid | 36 | - | Y | N | Identifier for related Sales staff profile. |
| 10 | `school_representative_profile_id` | uuid | 36 | - | N | N | Identifier for related School representative profile. |
| 11 | `special_requirements` | varchar | 2000 | - | Y | N | Special requirements. |
| 12 | `target_grade` | varchar | 40 | - | Y | N | Target grade. |
| 13 | `tour_package_id` | uuid | 36 | - | Y | N | Identifier for related Tour package. |
| 14 | `version` | int8 | - | - | N | N | Record version number for optimistic concurrency. |
| 15 | `academic_year` | varchar | 20 | - | Y | N | Academic year. |
| 16 | `school_id` | uuid | 36 | - | Y | N | Identifier for related School. |
| 17 | `tour_request_id` | uuid | 36 | - | Y | N | Identifier for related Tour request. |
| 18 | `channel` | varchar | 20 | - | N | N | Channel. |

Table 305: bookings Description

### booking_versions

Versioned sales proposal details for each booking.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 3 | `deposit_amount` | numeric | 14,2 | - | N | N | Deposit amount. |
| 4 | `number_of_students` | int4 | - | - | N | N | Number of students. |
| 5 | `number_of_tour_guides` | int4 | - | - | Y | N | Number of tour guides. |
| 6 | `number_of_trackers` | int4 | - | - | Y | N | Number of trackers. |
| 7 | `position_title` | varchar | 100 | - | Y | N | Position title. |
| 8 | `price_per_student` | numeric | 14,2 | - | N | N | Price per student. |
| 9 | `representative_full_name` | varchar | 200 | - | Y | N | Name value for representative full. |
| 10 | `representative_gender` | varchar | 20 | - | Y | N | Representative gender. |
| 11 | `status` | varchar | 40 | - | N | N | Allowed values: SENT / ACCEPTED / VOID. |
| 12 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 13 | `version_no` | int4 | - | - | N | N | Version no. |
| 14 | `booking_id` | uuid | 36 | F | N | N | Foreign key referencing bookings.id. |
| 15 | `deposit_percent` | numeric | 5,2 | - | Y | N | Deposit percent. |
| 16 | `number_of_vehicles` | int4 | - | - | N | N | Number of vehicles. |
| 17 | `other_info` | varchar | 2000 | - | Y | N | Other info. |
| 18 | `vehicle_type` | varchar | 100 | - | Y | N | Vehicle type. |
| 19 | `decision_source` | varchar | 30 | - | Y | N | Decision source. |
| 20 | `decision_note` | varchar | 1000 | - | Y | N | Decision note. |
| 21 | `decided_at` | timestamptz | - | - | Y | N | Timestamp for Decided event. |
| 22 | `vehicles` | jsonb | - | - | N | N | Vehicles. |
| 23 | `additional_items` | jsonb | - | - | N | N | Additional items. |
| 24 | `itinerary` | jsonb | - | - | N | N | Itinerary. |

Table 306: booking_versions Description

### contract_templates

Reusable contract template definitions.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `content` | text | - | - | Y | N | Content. |
| 3 | `name` | varchar | 200 | - | N | N | Display name. |
| 4 | `version` | int4 | - | - | N | N | Record version number for optimistic concurrency. |
| 5 | `status` | varchar | 20 | - | N | N | Lifecycle status of the record. |
| 6 | `created_at` | timestamptz | - | - | Y | N | Timestamp when the record was created. |
| 7 | `updated_at` | timestamptz | - | - | Y | N | Timestamp when the record was last updated. |
| 8 | `clauses` | jsonb | - | - | N | N | Clauses. |

Table 307: contract_templates Description

### contracts

Contract generated from a booking version.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `status` | varchar | 40 | - | N | N | Allowed values: DRAFT / PENDING_REVIEW / APPROVED_FOR_SIGNING / SIGNED / REJECTED. |
| 3 | `signed_file_id` | uuid | 36 | - | Y | N | Identifier for related Signed file. |
| 4 | `signed_file_name` | varchar | 255 | - | Y | N | Name value for signed file. |
| 5 | `signed_file_url` | varchar | 1000 | - | Y | N | URL for signed file. |
| 6 | `signed_at` | timestamptz | - | - | Y | N | Timestamp for Signed event. |
| 7 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 8 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 9 | `content` | text | - | - | Y | N | Content. |
| 10 | `rejection_reason` | varchar | 2000 | - | Y | N | Rejection reason. |
| 11 | `reviewed_at` | timestamptz | - | - | Y | N | Timestamp for Reviewed event. |
| 12 | `reviewed_by_tour_manager_profile_id` | uuid | 36 | - | Y | N | Identifier for related Reviewed by tour manager profile. |
| 13 | `signed_document_id` | uuid | 36 | - | Y | N | Identifier for related Signed document. |
| 14 | `submitted_at` | timestamptz | - | - | Y | N | Timestamp for Submitted event. |
| 15 | `booking_version_id` | uuid | 36 | F | N | Y | Foreign key referencing booking_versions.id. |
| 16 | `contract_template_id` | uuid | 36 | F | Y | N | Foreign key referencing contract_templates.id. |
| 17 | `template_version` | int4 | - | - | Y | N | Template version. |
| 18 | `clauses` | jsonb | - | - | Y | N | Clauses. |
| 19 | `variables` | jsonb | - | - | Y | N | Variables. |

Table 308: contracts Description

### transactions

Payment transaction records for contracts.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `amount` | numeric | 14,2 | - | N | N | Amount. |
| 3 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 4 | `type` | varchar | 40 | - | N | N | Allowed values: DEPOSIT / BALANCE / REFUND. |
| 5 | `contract_id` | uuid | 36 | F | N | N | Foreign key referencing contracts.id. |

Table 309: transactions Description

### operation_plans

Executable tour plan created from a booking.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `booking_id` | uuid | 36 | - | N | Y | Identifier for related Booking. |
| 3 | `booking_version_id` | uuid | 36 | - | Y | N | Identifier for related Booking version. |
| 4 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 5 | `status` | varchar | 40 | - | N | N | Allowed values: PENDING_PLANNING / PLANNING / IN_REVIEW / APPROVED / READY / IN_PROGRESS / COMPLETED / CANCELLED. |
| 6 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 7 | `planned_date` | date | - | - | Y | N | Planned date. |
| 8 | `roster_locked_at` | timestamptz | - | - | Y | N | Timestamp for Roster locked event. |
| 9 | `lead_operator_staff_profile_id` | uuid | 36 | - | Y | N | Identifier for related Lead operator staff profile. |
| 10 | `tracking_policy` | jsonb | - | - | Y | N | Tracking policy. |
| 11 | `prep_tasks` | jsonb | - | - | N | N | Prep tasks. |
| 12 | `staff` | jsonb | - | - | N | N | Staff. |

Table 310: operation_plans Description

### operation_checkpoints

Ordered stops and checkpoints in an operation plan.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `operation_plan_id` | uuid | 36 | F | N | N | Foreign key referencing operation_plans.id. |
| 3 | `sort_order` | int4 | - | - | N | N | Ordering number used for display or itinerary sequence. |
| 4 | `kind` | varchar | 20 | - | N | N | Allowed values: NORMAL / PICKUP / DROPOFF / MEAL. |
| 5 | `activity_id` | uuid | 36 | F | Y | N | Foreign key referencing activity_templates.id. |
| 6 | `name` | varchar | 200 | - | N | N | Display name. |
| 7 | `description` | text | - | - | Y | N | Free-text description or remarks. |
| 8 | `planned_start` | timestamptz | - | - | Y | N | Planned start. |
| 9 | `planned_end` | timestamptz | - | - | Y | N | Planned end. |
| 10 | `latitude` | float8 | - | - | Y | N | Geographic latitude coordinate. |
| 11 | `longitude` | float8 | - | - | Y | N | Geographic longitude coordinate. |
| 12 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 13 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |

Table 311: operation_checkpoints Description

### operation_vehicles

Vehicles assigned to an operation plan.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `operation_plan_id` | uuid | 36 | F | N | N | Foreign key referencing operation_plans.id. |
| 3 | `vehicle_type` | varchar | 100 | - | N | N | Vehicle type. |
| 4 | `vehicle_id` | uuid | 36 | F | Y | N | Foreign key referencing vehicles.id. |
| 5 | `seat_capacity` | int4 | - | - | Y | N | Seat capacity. |
| 6 | `plate_number` | varchar | 20 | - | Y | N | Plate number. |
| 7 | `driver_name` | varchar | 150 | - | Y | N | Name value for driver. |
| 8 | `driver_phone` | varchar | 20 | - | Y | N | Driver phone. |
| 9 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 10 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 11 | `tour_guide_profile_id` | uuid | 36 | F | Y | N | Foreign key referencing user_profiles.id. |
| 12 | `tracker_device_code` | varchar | 50 | - | Y | N | Tracker device code. |

Table 312: operation_vehicles Description

### operation_vehicle_rosters

Student-to-vehicle assignment records.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `operation_plan_id` | uuid | 36 | F | N | N | Foreign key referencing operation_plans.id. |
| 3 | `operation_vehicle_id` | uuid | 36 | - | N | N | Identifier for related Operation vehicle. |
| 4 | `roster_student_id` | uuid | 36 | F | N | N | Foreign key referencing booking_roster_students.id. |
| 5 | `assigned_by_account_id` | uuid | 36 | F | Y | N | Foreign key referencing accounts.id. |
| 6 | `active` | bool | - | - | N | N | Active. |
| 7 | `assigned_at` | timestamptz | - | - | N | N | Timestamp for Assigned event. |
| 8 | `unassigned_at` | timestamptz | - | - | Y | N | Timestamp for Unassigned event. |
| 9 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 10 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |

Table 313: operation_vehicle_rosters Description

### booking_roster_students

Imported roster students for a plan.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `school_id` | uuid | 36 | F | N | N | Foreign key referencing schools.id. |
| 3 | `import_batch_id` | uuid | 36 | F | N | N | Foreign key referencing roster_import_batches.id. |
| 4 | `row_number` | int4 | - | - | N | N | Row number. |
| 5 | `full_name_encrypted` | varchar | 512 | - | N | N | Full name encrypted. |
| 6 | `full_name_masked` | varchar | 160 | - | Y | N | Full name masked. |
| 7 | `date_of_birth_encrypted` | varchar | 255 | - | Y | N | Date of birth encrypted. |
| 8 | `gender` | varchar | 20 | - | Y | N | Gender. |
| 9 | `student_code_hash` | varchar | 128 | - | Y | N | Student code hash. |
| 10 | `roster_identity_hash` | varchar | 128 | - | N | N | Roster identity hash. |
| 11 | `class_name` | varchar | 80 | - | N | N | Name value for class. |
| 12 | `normalized_class_name` | varchar | 80 | - | N | N | Name value for normalized class. |
| 13 | `parent_name_encrypted` | varchar | 512 | - | Y | N | Parent name encrypted. |
| 14 | `parent_phone_encrypted` | varchar | 255 | - | Y | N | Parent phone encrypted. |
| 15 | `parent_phone_masked` | varchar | 32 | - | Y | N | Parent phone masked. |
| 16 | `notes_encrypted` | varchar | 1000 | - | Y | N | Notes encrypted. |
| 17 | `roster_status` | varchar | 32 | - | N | N | Allowed values: ACTIVE / ANONYMIZED / DELETED. |
| 18 | `retention_expires_at` | timestamptz | - | - | N | N | Timestamp for Retention expires event. |
| 19 | `anonymized_at` | timestamptz | - | - | Y | N | Timestamp for Anonymized event. |
| 20 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 21 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 22 | `student_id` | uuid | 36 | - | Y | N | Identifier for related Student. |
| 23 | `class_id` | uuid | 36 | - | Y | N | Identifier for related Class. |
| 24 | `profile_image_url` | text | - | - | Y | N | URL for profile image. |
| 25 | `profile_image_document_metadata_id` | uuid | 36 | F | Y | N | Foreign key referencing document_metadata.id. |
| 26 | `profile_image_uploaded_at` | timestamptz | - | - | Y | N | Timestamp for Profile image uploaded event. |
| 27 | `parent_phone_hash` | varchar | 128 | - | Y | N | Parent phone hash. |
| 28 | `identity_number_hash` | varchar | 128 | - | Y | N | Identity number hash. |
| 29 | `fallback_key_hash` | varchar | 128 | - | Y | N | Fallback key hash. |
| 30 | `operation_plan_id` | uuid | 36 | F | N | N | Foreign key referencing operation_plans.id. |
| 31 | `consents` | jsonb | - | - | N | N | Consents. |
| 32 | `face_samples` | jsonb | - | - | N | N | Face samples. |

Table 314: booking_roster_students Description

### booking_roster_accompanying

Accompanying participants in a trip roster.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `school_id` | uuid | 36 | F | N | N | Foreign key referencing schools.id. |
| 3 | `import_batch_id` | uuid | 36 | F | N | N | Foreign key referencing roster_import_batches.id. |
| 4 | `operation_plan_id` | uuid | 36 | F | N | N | Foreign key referencing operation_plans.id. |
| 5 | `row_number` | int4 | - | - | Y | N | Row number. |
| 6 | `participant_role` | varchar | 30 | - | N | N | Allowed values: TEACHER / ACCOMPANYING_PARENT / TOUR_GUIDE / MEDICAL_STAFF. |
| 7 | `full_name_encrypted` | varchar | 512 | - | N | N | Full name encrypted. |
| 8 | `full_name_masked` | varchar | 160 | - | Y | N | Full name masked. |
| 9 | `phone_encrypted` | varchar | 255 | - | Y | N | Phone encrypted. |
| 10 | `phone_masked` | varchar | 20 | - | Y | N | Phone masked. |
| 11 | `phone_hash` | varchar | 128 | - | Y | N | Phone hash. |
| 12 | `accompanying_identity_hash` | varchar | 128 | - | N | N | Accompanying identity hash. |
| 13 | `assigned_class_name` | varchar | 80 | - | Y | N | Name value for assigned class. |
| 14 | `operation_vehicle_id` | uuid | 36 | F | Y | N | Foreign key referencing operation_vehicles.id. |
| 15 | `roster_status` | varchar | 32 | - | N | N | Allowed values: ACTIVE / WITHDRAWN / ANONYMIZED / DELETED. |
| 16 | `account_provision_status` | varchar | 30 | - | N | N | Allowed values: PENDING / PROVISIONED / LINKED_EXISTING / FAILED / NOT_REQUIRED. |
| 17 | `retention_expires_at` | timestamptz | - | - | N | N | Timestamp for Retention expires event. |
| 18 | `anonymized_at` | timestamptz | - | - | Y | N | Timestamp for Anonymized event. |
| 19 | `account_id` | uuid | 36 | F | Y | N | Foreign key referencing accounts.id. |
| 20 | `user_profile_id` | uuid | 36 | F | Y | N | Foreign key referencing user_profiles.id. |
| 21 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 22 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |

Table 315: booking_roster_accompanying Description

### roster_import_batches

Metadata for roster import files and results.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `booking_id` | uuid | 36 | F | N | N | Foreign key referencing bookings.id. |
| 3 | `school_id` | uuid | 36 | F | N | N | Foreign key referencing schools.id. |
| 4 | `uploaded_by_account_id` | uuid | 36 | F | Y | N | Foreign key referencing accounts.id. |
| 5 | `file_name` | varchar | 255 | - | N | N | Name value for file. |
| 6 | `file_hash` | varchar | 128 | - | N | N | File hash. |
| 7 | `status` | varchar | 32 | - | N | N | Allowed values: STARTED / SUCCESS / PARTIAL_SUCCESS / FAILED / REJECTED / ANONYMIZED. |
| 8 | `total_rows` | int4 | - | - | N | N | Total rows. |
| 9 | `success_rows` | int4 | - | - | N | N | Success rows. |
| 10 | `failed_rows` | int4 | - | - | N | N | Failed rows. |
| 11 | `failure_code` | varchar | 80 | - | Y | N | Failure code. |
| 12 | `retention_expires_at` | timestamptz | - | - | N | N | Timestamp for Retention expires event. |
| 13 | `anonymized_at` | timestamptz | - | - | Y | N | Timestamp for Anonymized event. |
| 14 | `started_at` | timestamptz | - | - | N | N | Timestamp when the process or session started. |
| 15 | `completed_at` | timestamptz | - | - | Y | N | Timestamp for Completed event. |

Table 316: roster_import_batches Description

### parent_links

Parent-to-child or trip roster links.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `link_type` | varchar | 20 | - | N | N | Allowed values: CHILD / TRIP. |
| 3 | `parent_profile_id` | uuid | 36 | F | Y | N | Foreign key referencing user_profiles.id. |
| 4 | `parent_user_id` | uuid | 36 | - | Y | N | Identifier for related Parent user. |
| 5 | `student_id` | uuid | 36 | - | Y | N | Identifier for related Student. |
| 6 | `roster_student_id` | uuid | 36 | - | Y | N | Identifier for related Roster student. |
| 7 | `operation_plan_id` | uuid | 36 | - | Y | N | Identifier for related Operation plan. |
| 8 | `school_id` | uuid | 36 | - | Y | N | Identifier for related School. |
| 9 | `status` | varchar | 32 | - | Y | N | Lifecycle status of the record. |
| 10 | `link_status` | varchar | 20 | - | Y | N | Link status. |
| 11 | `student_display_name` | varchar | 150 | - | Y | N | Name value for student display. |
| 12 | `guardian_name` | varchar | 160 | - | Y | N | Name value for guardian. |
| 13 | `relationship` | varchar | 80 | - | Y | N | Relationship. |
| 14 | `contact_phone` | varchar | 40 | - | Y | N | Contact phone. |
| 15 | `note` | text | - | - | Y | N | Note. |
| 16 | `linked_at` | timestamptz | - | - | Y | N | Timestamp for Linked event. |
| 17 | `expires_at` | timestamptz | - | - | Y | N | Timestamp for Expires event. |
| 18 | `revoked_at` | timestamptz | - | - | Y | N | Timestamp for Revoked event. |
| 19 | `revoked_reason` | text | - | - | Y | N | Revoked reason. |
| 20 | `verified_by_system` | bool | - | - | Y | N | Verified by system. |
| 21 | `attrs` | jsonb | - | - | N | N | JSONB extension attributes for role-specific profile data. |
| 22 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 23 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 24 | `roster_accompanying_id` | uuid | 36 | F | Y | N | Foreign key referencing booking_roster_accompanying.id. |

Table 317: parent_links Description

### transport_providers

Transport company and provider master data.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `name` | varchar | 200 | - | N | N | Display name. |
| 3 | `contact_person_full_name` | varchar | 200 | - | Y | N | Name value for contact person full. |
| 4 | `contact_person_gender` | varchar | 10 | - | Y | N | Contact person gender. |
| 5 | `contact` | varchar | 200 | - | Y | N | Contact. |
| 6 | `address` | varchar | 500 | - | Y | N | Physical address. |
| 7 | `status` | varchar | 20 | - | N | N | Allowed values: ACTIVE / INACTIVE. |
| 8 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 9 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |

Table 318: transport_providers Description

### vehicles

Vehicle registry records.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `plate_number` | varchar | 20 | - | N | Y | Plate number. |
| 3 | `provider_id` | uuid | 36 | F | N | N | Foreign key referencing transport_providers.id. |
| 4 | `status` | varchar | 20 | - | N | N | Allowed values: ACTIVE / INACTIVE. |
| 5 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 6 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 7 | `type_name` | varchar | 100 | - | Y | N | Name value for type. |
| 8 | `seat_capacity` | int4 | - | - | Y | N | Seat capacity. |
| 9 | `last_updated_price` | numeric | 14,2 | - | Y | N | Last updated price. |

Table 319: vehicles Description

### gps_devices

GPS device inventory and runtime state.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `created_at` | timestamptz | - | - | Y | N | Timestamp when the record was created. |
| 3 | `credential_ref` | varchar | 160 | - | N | N | Credential ref. |
| 4 | `credential_status` | varchar | 20 | - | N | N | Allowed values: ACTIVE / ROTATED / REVOKED / EXPIRED. |
| 5 | `device_code` | varchar | 80 | - | N | Y | Device code. |
| 6 | `last_authenticated_at` | timestamptz | - | - | Y | N | Timestamp for Last authenticated event. |
| 7 | `last_seen_at` | timestamptz | - | - | Y | N | Timestamp for Last seen event. |
| 8 | `tracker_state` | varchar | 20 | - | N | N | Allowed values: ACTIVE / STALE / OFFLINE / LOW_BATTERY / REPLACED / UNASSIGNED / LAST_KNOWN. |
| 9 | `updated_at` | timestamptz | - | - | Y | N | Timestamp when the record was last updated. |
| 10 | `provisioning_status` | varchar | 30 | - | N | N | Allowed values: PROVISIONING / READY / BROKER_SYNC_FAILED / REVOKED. |
| 11 | `broker_sync_error` | varchar | 1000 | - | Y | N | Broker sync error. |
| 12 | `last_message_received_at` | timestamptz | - | - | Y | N | Timestamp for Last message received event. |
| 13 | `last_position_recorded_at` | timestamptz | - | - | Y | N | Timestamp for Last position recorded event. |
| 14 | `last_heartbeat_at` | timestamptz | - | - | Y | N | Timestamp for Last heartbeat event. |
| 15 | `battery_level` | int4 | - | - | Y | N | Battery level. |
| 16 | `signal_quality` | int4 | - | - | Y | N | Signal quality. |
| 17 | `ingestion_boot_id` | uuid | 36 | - | Y | N | Identifier for related Ingestion boot. |
| 18 | `ingestion_highest_sequence_no` | int8 | - | - | Y | N | Ingestion highest sequence no. |
| 19 | `ingestion_highest_recorded_at` | timestamptz | - | - | Y | N | Timestamp for Ingestion highest recorded event. |
| 20 | `ingestion_last_received_at` | timestamptz | - | - | Y | N | Timestamp for Ingestion last received event. |
| 21 | `ingestion_firmware_version` | varchar | 80 | - | Y | N | Ingestion firmware version. |
| 22 | `ingestion_sequence_gap_count` | int8 | - | - | Y | N | Count value for ingestion sequence gap. |

Table 320: gps_devices Description

### gps_device_credentials

Device authentication credential metadata.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `device_id` | uuid | 36 | F | N | Y | Foreign key referencing gps_devices.id. |
| 3 | `credential_ref` | varchar | 160 | - | N | Y | Credential ref. |
| 4 | `encrypted_secret` | text | - | - | N | N | Encrypted secret. |
| 5 | `secret_hash` | varchar | 96 | - | N | N | Secret hash. |
| 6 | `status` | varchar | 20 | - | N | N | Allowed values: ACTIVE / ROTATED / REVOKED / EXPIRED. |
| 7 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 8 | `rotated_at` | timestamptz | - | - | Y | N | Timestamp for Rotated event. |
| 9 | `revoked_at` | timestamptz | - | - | Y | N | Timestamp for Revoked event. |
| 10 | `protocol_version` | int4 | - | - | N | N | Protocol version. |
| 11 | `key_version` | varchar | 40 | - | N | N | Key version. |
| 12 | `mqtt_client_id` | varchar | 160 | - | Y | Y | Identifier for related Mqtt client. |
| 13 | `mqtt_username` | varchar | 160 | - | Y | Y | Mqtt username. |
| 14 | `encrypted_mqtt_password` | text | - | - | Y | N | Encrypted mqtt password. |
| 15 | `mqtt_password_hash` | varchar | 96 | - | Y | N | Mqtt password hash. |
| 16 | `broker_sync_status` | varchar | 30 | - | N | N | Allowed values: PENDING / SYNCED / FAILED / NOT_REQUIRED. |
| 17 | `broker_sync_attempts` | int4 | - | - | N | N | Broker sync attempts. |
| 18 | `broker_sync_next_attempt_at` | timestamptz | - | - | Y | N | Timestamp for Broker sync next attempt event. |
| 19 | `broker_synced_at` | timestamptz | - | - | Y | N | Timestamp for Broker synced event. |
| 20 | `grace_expires_at` | timestamptz | - | - | Y | N | Timestamp for Grace expires event. |
| 21 | `revealed_at` | timestamptz | - | - | Y | N | Timestamp for Revealed event. |

Table 321: gps_device_credentials Description

### tracker_assignments

Device assignment to operation or student context.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `active` | bool | - | - | N | N | Active. |
| 3 | `assigned_at` | timestamptz | - | - | Y | N | Timestamp for Assigned event. |
| 4 | `created_at` | timestamptz | - | - | Y | N | Timestamp when the record was created. |
| 5 | `operation_plan_id` | uuid | 36 | F | Y | N | Foreign key referencing operation_plans.id. |
| 6 | `replaced` | bool | - | - | N | N | Replaced. |
| 7 | `replaced_at` | timestamptz | - | - | Y | N | Timestamp for Replaced event. |
| 8 | `selected_tracker_reason` | varchar | 255 | - | Y | N | Selected tracker reason. |
| 9 | `target_type` | varchar | 30 | - | N | N | Allowed values: VEHICLE / SELECTED_STUDENT / GROUP. |
| 10 | `updated_at` | timestamptz | - | - | Y | N | Timestamp when the record was last updated. |
| 11 | `device_id` | uuid | 36 | F | N | Y | Foreign key referencing gps_devices.id. |
| 12 | `operation_vehicle_id` | uuid | 36 | - | Y | Y | Identifier for related Operation vehicle. |
| 13 | `roster_student_id` | uuid | 36 | F | Y | Y | Foreign key referencing booking_roster_students.id. |
| 14 | `assigned_by_account_id` | uuid | 36 | F | Y | N | Foreign key referencing accounts.id. |
| 15 | `version` | int8 | - | - | N | N | Record version number for optimistic concurrency. |
| 16 | `target_id` | uuid | 36 | - | Y | N | Identifier for related Target. |
| 17 | `school_confirmed_authorization` | bool | - | - | Y | N | School confirmed authorization. |
| 18 | `eta_by_checkpoint` | jsonb | - | - | N | N | Eta by checkpoint. |
| 19 | `geofence_states` | jsonb | - | - | N | N | Geofence states. |
| 20 | `last_location` | jsonb | - | - | Y | N | Last location. |

Table 322: tracker_assignments Description

### telemetry_events

Raw tracking telemetry events from devices.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `accuracy_meters` | numeric | 38,2 | - | Y | N | Accuracy meters. |
| 3 | `assignment_id` | uuid | 36 | F | Y | N | Foreign key referencing tracker_assignments.id. |
| 4 | `battery_level` | int4 | - | - | Y | N | Battery level. |
| 5 | `event_id` | uuid | 36 | - | Y | N | Identifier for related Event. |
| 6 | `ingestion_source` | varchar | 10 | - | N | N | Allowed values: REST / MQTT. |
| 7 | `latitude` | numeric | 9,6 | - | Y | N | Geographic latitude coordinate. |
| 8 | `longitude` | numeric | 9,6 | - | Y | N | Geographic longitude coordinate. |
| 9 | `nonce_hash` | varchar | 96 | - | N | N | Nonce hash. |
| 10 | `received_at` | timestamptz | - | - | N | N | Timestamp for Received event. |
| 11 | `recorded_at` | timestamptz | - | - | N | N | Timestamp for Recorded event. |
| 12 | `sequence_no` | int8 | - | - | Y | N | Sequence no. |
| 13 | `signal_quality` | int4 | - | - | Y | N | Signal quality. |
| 14 | `signature_hash` | varchar | 96 | - | N | N | Signature hash. |
| 15 | `source_type` | varchar | 20 | - | N | N | Allowed values: GPS / LBS. |
| 16 | `device_id` | uuid | 36 | F | N | N | Foreign key referencing gps_devices.id. |
| 17 | `protocol_version` | int4 | - | - | N | N | Protocol version. |
| 18 | `credential_id` | uuid | 36 | F | Y | N | Foreign key referencing gps_device_credentials.id. |
| 19 | `boot_id` | uuid | 36 | - | Y | N | Identifier for related Boot. |
| 20 | `event_type` | varchar | 20 | - | N | N | Allowed values: POSITION / HEARTBEAT / SOS. |
| 21 | `speed_kph` | numeric | 7,2 | - | Y | N | Speed kph. |
| 22 | `heading_degrees` | numeric | 6,2 | - | Y | N | Heading degrees. |
| 23 | `altitude_meters` | numeric | 10,2 | - | Y | N | Altitude meters. |
| 24 | `firmware_version` | varchar | 80 | - | Y | N | Firmware version. |
| 25 | `buffered` | bool | - | - | N | N | Buffered. |
| 26 | `filtered_latitude` | numeric | 9,6 | - | Y | N | Filtered latitude. |
| 27 | `filtered_longitude` | numeric | 9,6 | - | Y | N | Filtered longitude. |
| 28 | `derived_speed_kph` | numeric | 7,2 | - | Y | N | Derived speed kph. |
| 29 | `quality_status` | varchar | 30 | - | N | N | Allowed values: UNPROCESSED / ACCEPTED / DEGRADED / OUTLIER. |
| 30 | `quality_flags` | jsonb | - | - | N | N | Quality flags. |
| 31 | `processed_at` | timestamptz | - | - | Y | N | Timestamp for Processed event. |

Table 323: telemetry_events Description

### vehicle_journeys

Journey state for operation vehicles.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `operation_plan_id` | uuid | 36 | F | N | N | Foreign key referencing operation_plans.id. |
| 3 | `operation_vehicle_id` | uuid | 36 | F | N | Y | Foreign key referencing operation_vehicles.id. |
| 4 | `service_date` | date | - | - | N | N | Service date. |
| 5 | `status` | varchar | 30 | - | N | N | Allowed values: READY / BOARDING / IN_TRANSIT / AT_CHECKPOINT / ARRIVED / COMPLETED / CANCELLED. |
| 6 | `departed_at` | timestamptz | - | - | Y | N | Timestamp for Departed event. |
| 7 | `arrived_at` | timestamptz | - | - | Y | N | Timestamp for Arrived event. |
| 8 | `completed_at` | timestamptz | - | - | Y | N | Timestamp for Completed event. |
| 9 | `started_by_account_id` | uuid | 36 | F | Y | N | Foreign key referencing accounts.id. |
| 10 | `completed_by_account_id` | uuid | 36 | F | Y | N | Foreign key referencing accounts.id. |
| 11 | `version` | int8 | - | - | N | N | Record version number for optimistic concurrency. |
| 12 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 13 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |

Table 324: vehicle_journeys Description

### operation_checkpoint_events

Arrival and departure events at checkpoints.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `journey_id` | uuid | 36 | F | N | N | Foreign key referencing vehicle_journeys.id. |
| 3 | `checkpoint_id` | uuid | 36 | F | N | N | Foreign key referencing operation_checkpoints.id. |
| 4 | `telemetry_event_id` | uuid | 36 | F | Y | N | Foreign key referencing telemetry_events.id. |
| 5 | `actor_account_id` | uuid | 36 | F | Y | N | Foreign key referencing accounts.id. |
| 6 | `event_type` | varchar | 40 | - | N | N | Allowed values: ARRIVAL / DEPARTURE. |
| 7 | `source` | varchar | 20 | - | N | N | Allowed values: GUIDE / GEOFENCE / SYSTEM. |
| 8 | `idempotency_key` | varchar | 120 | - | Y | Y | Idempotency key. |
| 9 | `occurred_at` | timestamptz | - | - | N | N | Timestamp for Occurred event. |
| 10 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |

Table 325: operation_checkpoint_events Description

### tracking_alerts

Tracking alerts and resolution metadata.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `operation_plan_id` | uuid | 36 | F | N | N | Foreign key referencing operation_plans.id. |
| 3 | `assignment_id` | uuid | 36 | F | Y | N | Foreign key referencing tracker_assignments.id. |
| 4 | `device_id` | uuid | 36 | F | Y | N | Foreign key referencing gps_devices.id. |
| 5 | `alert_type` | varchar | 40 | - | N | N | Allowed values: OFFLINE / LOW_BATTERY / GEOFENCE_ENTER / GEOFENCE_EXIT / STUDENT_SEPARATION / STOP_TOO_LONG / SPEEDING / ETA_DELAY / SOS / ARRIVED / DEPARTED / DEVICE_REPLACED. |
| 6 | `severity` | varchar | 20 | - | N | N | Allowed values: INFO / WARNING / CRITICAL. |
| 7 | `status` | varchar | 20 | - | N | N | Allowed values: OPEN / ACKNOWLEDGED / RESOLVED / SUPPRESSED. |
| 8 | `dedupe_key` | varchar | 240 | - | N | Y | Dedupe key. |
| 9 | `title` | varchar | 200 | - | N | N | Title. |
| 10 | `message` | varchar | 1000 | - | N | N | Message. |
| 11 | `evidence` | jsonb | - | - | N | N | Evidence. |
| 12 | `first_occurred_at` | timestamptz | - | - | N | N | Timestamp for First occurred event. |
| 13 | `last_occurred_at` | timestamptz | - | - | N | N | Timestamp for Last occurred event. |
| 14 | `acknowledged_by_account_id` | uuid | 36 | F | Y | N | Foreign key referencing accounts.id. |
| 15 | `acknowledged_at` | timestamptz | - | - | Y | N | Timestamp when the alert or incident was acknowledged. |
| 16 | `resolved_by_account_id` | uuid | 36 | F | Y | N | Foreign key referencing accounts.id. |
| 17 | `resolved_at` | timestamptz | - | - | Y | N | Timestamp when the request, incident, or alert was resolved. |
| 18 | `resolution_note` | varchar | 1000 | - | Y | N | Resolution note. |
| 19 | `escalation_level` | int4 | - | - | N | N | Escalation level. |
| 20 | `next_escalation_at` | timestamptz | - | - | Y | N | Timestamp for Next escalation event. |
| 21 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 22 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |

Table 326: tracking_alerts Description

### incident_reports

Operational incident reports.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `tour_id` | uuid | 36 | F | N | N | Foreign key referencing bookings.id. |
| 3 | `tour_instance_id` | uuid | 36 | - | Y | N | Identifier for related Tour instance. |
| 4 | `reporter_id` | uuid | 36 | F | N | N | Foreign key referencing accounts.id. |
| 5 | `reporter_role` | varchar | 30 | - | N | N | Reporter role. |
| 6 | `incident_type` | varchar | 30 | - | N | N | Incident type. |
| 7 | `severity` | varchar | 20 | - | N | N | Severity. |
| 8 | `status` | varchar | 20 | - | N | N | Lifecycle status of the record. |
| 9 | `title` | varchar | 300 | - | N | N | Title. |
| 10 | `description` | text | - | - | Y | N | Free-text description or remarks. |
| 11 | `incident_time` | timestamptz | - | - | N | N | Incident time. |
| 12 | `location_text` | varchar | 500 | - | Y | N | Location text. |
| 13 | `latitude` | float8 | - | - | Y | N | Geographic latitude coordinate. |
| 14 | `longitude` | float8 | - | - | Y | N | Geographic longitude coordinate. |
| 15 | `affected_student_ids` | text | - | - | Y | N | Affected student ids. |
| 16 | `last_checkpoint_id` | uuid | 36 | F | Y | N | Foreign key referencing operation_checkpoints.id. |
| 17 | `last_tracker_snapshot` | text | - | - | Y | N | Last tracker snapshot. |
| 18 | `acknowledged_by` | uuid | 36 | F | Y | N | Foreign key referencing accounts.id. |
| 19 | `acknowledged_at` | timestamptz | - | - | Y | N | Timestamp when the alert or incident was acknowledged. |
| 20 | `resolved_by` | uuid | 36 | F | Y | N | Foreign key referencing accounts.id. |
| 21 | `resolved_at` | timestamptz | - | - | Y | N | Timestamp when the request, incident, or alert was resolved. |
| 22 | `resolution_note` | text | - | - | Y | N | Resolution note. |
| 23 | `is_offline_created` | bool | - | - | N | N | Boolean flag indicating whether offline created. |
| 24 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 25 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 26 | `operation_plan_id` | uuid | 36 | F | Y | N | Foreign key referencing operation_plans.id. |
| 27 | `idempotency_key` | varchar | 120 | - | Y | Y | Idempotency key. |
| 28 | `tracking_snapshots` | jsonb | - | - | N | N | Tracking snapshots. |
| 29 | `evidences` | jsonb | - | - | N | N | Evidences. |

Table 327: incident_reports Description

### attendance_sessions

Attendance session header per tour/checkpoint.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `tour_id` | uuid | 36 | - | N | N | Identifier for related Tour. |
| 3 | `school_id` | uuid | 36 | - | Y | N | Identifier for related School. |
| 4 | `session_type` | varchar | 30 | - | N | N | Allowed values: FACE / MANUAL / MIXED. |
| 5 | `status` | varchar | 30 | - | N | N | Allowed values: OPEN / CLOSED / CANCELLED. |
| 6 | `started_by` | uuid | 36 | F | N | N | Foreign key referencing accounts.id. |
| 7 | `closed_by` | uuid | 36 | F | Y | N | Foreign key referencing accounts.id. |
| 8 | `started_at` | timestamptz | - | - | N | N | Timestamp when the process or session started. |
| 9 | `closed_at` | timestamptz | - | - | Y | N | Timestamp when the process or session was closed. |
| 10 | `summary` | jsonb | - | - | Y | N | Summary. |
| 11 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 12 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 13 | `operation_checkpoint_id` | uuid | 36 | F | Y | N | Foreign key referencing operation_checkpoints.id. |

Table 328: attendance_sessions Description

### attendance_records

Per-student attendance result.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `session_id` | uuid | 36 | F | N | N | Foreign key referencing attendance_sessions.id. |
| 3 | `student_id` | uuid | 36 | - | N | N | Identifier for related Student. |
| 4 | `final_status` | varchar | 30 | - | N | N | Allowed values: PENDING / PRESENT / ABSENT / LATE. |
| 5 | `method` | varchar | 40 | - | N | N | Allowed values: FACE_RECOGNITION / LOW_CONFIDENCE / NOT_MATCHED / MANUAL_REQUIRED / MANUAL_OVERRIDE / OFFLINE_SYNC. |
| 6 | `confidence` | numeric | 8,6 | - | Y | N | Confidence. |
| 7 | `source_match_log_id` | uuid | 36 | - | Y | N | Identifier for related Source match log. |
| 8 | `override_reason` | text | - | - | Y | N | Override reason. |
| 9 | `overridden_by` | uuid | 36 | F | Y | N | Foreign key referencing accounts.id. |
| 10 | `overridden_at` | timestamptz | - | - | Y | N | Timestamp for Overridden event. |
| 11 | `recorded_at` | timestamptz | - | - | Y | N | Timestamp for Recorded event. |
| 12 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 13 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 14 | `checkpoint_id` | uuid | 36 | F | Y | N | Foreign key referencing operation_checkpoints.id. |

Table 329: attendance_records Description

### face_embedding

Face vector data for roster students.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `roster_student_id` | uuid | 36 | F | N | N | Foreign key referencing booking_roster_students.id. |
| 3 | `embedding` | vector | - | - | N | N | Embedding. |
| 4 | `quality_score` | numeric | 5,4 | - | Y | N | Quality score. |
| 5 | `is_primary` | bool | - | - | N | N | Boolean flag indicating whether primary. |
| 6 | `status` | varchar | 30 | - | N | N | Allowed values: ACTIVE / REVOKED / DELETED. |
| 7 | `created_at` | timestamp | - | - | N | N | Timestamp when the record was created. |

Table 330: face_embedding Description

### tour_media

Tour media metadata and moderation status.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `activity_id` | uuid | 36 | - | Y | N | Identifier for related Activity. |
| 3 | `caption` | varchar | 500 | - | Y | N | Caption. |
| 4 | `captured_at` | timestamptz | - | - | Y | N | Timestamp for Captured event. |
| 5 | `checkpoint_id` | uuid | 36 | - | Y | N | Identifier for related Checkpoint. |
| 6 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 7 | `document_metadata_id` | uuid | 36 | - | N | N | Identifier for related Document metadata. |
| 8 | `face_processing_error` | varchar | 500 | - | Y | N | Face processing error. |
| 9 | `face_processing_status` | varchar | 32 | - | N | N | Allowed values: NOT_REQUIRED / PROCESSING / COMPLETED / FAILED. |
| 10 | `media_type` | varchar | 16 | - | N | N | Allowed values: IMAGE / VIDEO. |
| 11 | `rejection_reason` | varchar | 500 | - | Y | N | Rejection reason. |
| 12 | `reviewed_at` | timestamptz | - | - | Y | N | Timestamp for Reviewed event. |
| 13 | `reviewed_by_account_id` | uuid | 36 | - | Y | N | Identifier for related Reviewed by account. |
| 14 | `status` | varchar | 32 | - | N | N | Allowed values: PENDING_REVIEW / APPROVED / REJECTED / HIDDEN / DELETED. |
| 15 | `tour_id` | uuid | 36 | F | N | N | Foreign key referencing bookings.id. |
| 16 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 17 | `uploader_account_id` | uuid | 36 | - | N | N | Identifier for related Uploader account. |
| 18 | `uploader_role` | varchar | 64 | - | N | N | Uploader role. |
| 19 | `face_matches` | jsonb | - | - | N | N | Face matches. |
| 20 | `operation_vehicle_id` | uuid | 36 | - | Y | N | Identifier for related Operation vehicle. |
| 21 | `group_id` | uuid | 36 | - | Y | N | Identifier for related Group. |

Table 331: tour_media Description

### livestream_sessions

Livestream room/session metadata.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `tour_id` | uuid | 36 | - | N | N | Identifier for related Tour. |
| 3 | `guide_id` | uuid | 36 | F | N | N | Foreign key referencing accounts.id. |
| 4 | `livekit_room_id` | varchar | 255 | - | N | Y | Identifier for related Livekit room. |
| 5 | `egress_id` | varchar | 255 | - | Y | N | Identifier for related Egress. |
| 6 | `status` | varchar | 32 | - | N | N | Allowed values: PENDING / LIVE / ENDED / ERROR. |
| 7 | `s3_url` | varchar | 255 | - | Y | N | URL for s3. |
| 8 | `viewer_count` | int4 | - | - | N | N | Count value for viewer. |
| 9 | `started_at` | timestamptz | - | - | Y | N | Timestamp when the process or session started. |
| 10 | `ended_at` | timestamptz | - | - | Y | N | Timestamp for Ended event. |
| 11 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 12 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 13 | `title` | varchar | 255 | - | Y | N | Title. |
| 14 | `description` | text | - | - | Y | N | Free-text description or remarks. |
| 15 | `thumbnail_url` | text | - | - | Y | N | URL for thumbnail. |
| 16 | `interactions` | jsonb | - | - | N | N | Interactions. |
| 17 | `operation_vehicle_id` | uuid | 36 | F | Y | N | Foreign key referencing operation_vehicles.id. |
| 18 | `checkpoint_id` | uuid | 36 | F | Y | N | Foreign key referencing operation_checkpoints.id. |
| 19 | `audience_scope` | varchar | 32 | - | N | N | Allowed values: VEHICLE / SELECTED_VEHICLES / TOUR. |

Table 332: livestream_sessions Description

### livestream_session_audiences

Vehicle-level audience scope for livestreams.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `session_id` | uuid | 36 | F | N | N | Foreign key referencing livestream_sessions.id. |
| 3 | `operation_vehicle_id` | uuid | 36 | F | N | N | Foreign key referencing operation_vehicles.id. |
| 4 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |

Table 333: livestream_session_audiences Description

### ai_conversation

AI chatbot conversation session.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `account_id` | uuid | 36 | F | Y | N | Foreign key referencing accounts.id. |
| 3 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 4 | `session_id` | varchar | 64 | - | N | Y | Identifier for related Session. |
| 5 | `status` | varchar | 16 | - | N | N | Lifecycle status of the record. |
| 6 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |

Table 334: ai_conversation Description

### ai_message

Messages inside AI conversations.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `content` | text | - | - | N | N | Content. |
| 3 | `conversation_id` | uuid | 36 | F | N | N | Foreign key referencing ai_conversation.id. |
| 4 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 5 | `grounded` | bool | - | - | Y | N | Grounded. |
| 6 | `response_type` | varchar | 32 | - | Y | N | Response type. |
| 7 | `role` | varchar | 16 | - | N | N | Role. |

Table 335: ai_message Description

### ai_knowledge_chunk

AI knowledge chunks with embedding data.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `answer` | text | - | - | N | N | Answer. |
| 3 | `audience` | text | - | - | N | N | Audience. |
| 4 | `chunk_key` | varchar | 64 | - | N | Y | Chunk key. |
| 5 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 6 | `enabled` | bool | - | - | N | N | Enabled. |
| 7 | `placeholder` | bool | - | - | N | N | Placeholder. |
| 8 | `question` | text | - | - | N | N | Question. |
| 9 | `section` | varchar | 120 | - | N | N | Section. |
| 10 | `sort_order` | int4 | - | - | N | N | Ordering number used for display or itinerary sequence. |
| 11 | `source_ref` | varchar | 64 | - | Y | N | Source ref. |
| 12 | `source_type` | varchar | 32 | - | N | N | Source type. |
| 13 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 14 | `updated_by` | uuid | 36 | F | Y | N | Foreign key referencing accounts.id. |
| 15 | `embedding` | vector | - | - | Y | N | Embedding. |
| 16 | `embedding_model` | varchar | 64 | - | Y | N | Embedding model. |
| 17 | `embedding_content_hash` | varchar | 64 | - | Y | N | Embedding content hash. |

Table 336: ai_knowledge_chunk Description

### system_policies

Configurable policy records.

| No | Field Name | Data Type | Field Size | P/F Key | Nullable | Unique | Description |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `id` | uuid | 36 | P | N | N | Primary key, uniquely identifies each record. |
| 2 | `category` | varchar | 80 | - | N | N | Category. |
| 3 | `code` | varchar | 80 | - | N | Y | Unique business code identifier. |
| 4 | `created_at` | timestamptz | - | - | N | N | Timestamp when the record was created. |
| 5 | `description` | varchar | 500 | - | Y | N | Free-text description or remarks. |
| 6 | `name` | varchar | 150 | - | N | N | Display name. |
| 7 | `updated_at` | timestamptz | - | - | N | N | Timestamp when the record was last updated. |
| 8 | `updated_by` | uuid | 36 | F | Y | N | Foreign key referencing accounts.id. |
| 9 | `value_text` | varchar | 500 | - | N | N | Text value of the configurable policy. |
| 10 | `value_jsonb` | jsonb | - | - | Y | N | JSONB policy or configuration payload. |

Table 337: system_policies Description

# 3. Detailed Design

Overall Class diagram

Figure 70: Class diagram

Detail
