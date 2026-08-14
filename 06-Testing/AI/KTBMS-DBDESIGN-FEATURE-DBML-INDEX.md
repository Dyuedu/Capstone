# KTBMS Database Design Feature DBML Index

Generated from `KTBMS-FINAL-REPORT-DATABASE-DESIGN-P492-554.docx` and the Supabase schema-backed `KTBMS-APP-OVERVIEW-DBDIAGRAM.dbml`.

| No | Feature | DBML file | Core tables | Context tables |
| ---: | --- | --- | --- | --- |
| 01 | Identity Access | `KTBMS-DBDESIGN-01-IDENTITY-ACCESS.dbml` | `accounts`, `roles`, `account_roles`, `user_profiles`, `audit_logs`, `data_anonymization_requests`, `schools`, `school_representative_registration_requests`, `document_metadata` | None |
| 02 | Tour Catalog and Content | `KTBMS-DBDESIGN-02-TOUR-CATALOG-CONTENT.dbml` | `destinations`, `activity_templates`, `tour_packages`, `tour_package_itinerary_item`, `tour_package_images`, `blog_posts` | `accounts`, `document_metadata` |
| 03 | Booking and Contracts | `KTBMS-DBDESIGN-03-BOOKING-CONTRACTS.dbml` | `bookings`, `booking_versions`, `contract_templates`, `contracts`, `transactions` | `tour_packages`, `schools`, `user_profiles` |
| 04 | Operations and Roster | `KTBMS-DBDESIGN-04-OPERATIONS-ROSTER.dbml` | `operation_plans`, `operation_checkpoints`, `operation_vehicles`, `operation_vehicle_rosters`, `booking_roster_students`, `booking_roster_accompanying`, `roster_import_batches`, `parent_links` | `accounts`, `activity_templates`, `bookings`, `document_metadata`, `schools`, `user_profiles`, `vehicles` |
| 05 | Transport and Tracking Input | `KTBMS-DBDESIGN-05-TRANSPORT-TRACKING-INPUT.dbml` | `transport_providers`, `vehicles`, `gps_devices`, `gps_device_credentials`, `tracker_assignments`, `telemetry_events` | `accounts`, `booking_roster_students`, `operation_plans` |
| 06 | Tracking, Incident and Attendance | `KTBMS-DBDESIGN-06-TRACKING-INCIDENT-ATTENDANCE.dbml` | `vehicle_journeys`, `operation_checkpoint_events`, `tracking_alerts`, `incident_reports`, `attendance_sessions`, `attendance_records`, `face_embedding` | `accounts`, `booking_roster_students`, `bookings`, `gps_devices`, `operation_checkpoints`, `operation_plans`, `operation_vehicles`, `telemetry_events`, `tracker_assignments` |
| 07 | Media, Livestream and AI | `KTBMS-DBDESIGN-07-MEDIA-LIVESTREAM-AI.dbml` | `tour_media`, `livestream_sessions`, `livestream_session_audiences`, `ai_conversation`, `ai_message`, `ai_knowledge_chunk`, `system_policies` | `accounts`, `bookings`, `operation_checkpoints`, `operation_vehicles` |

Notes:

- Each file keeps the feature core tables from the report section and adds only the cross-domain context tables needed to display useful in-diagram relationships.
- The files are DBML artifacts for dbdiagram.io; the source database remains Supabase PostgreSQL.
