BEGIN;

CREATE TABLE IF NOT EXISTS tracking_refactor_baseline (
    migration_key varchar(80) NOT NULL,
    object_name varchar(80) NOT NULL,
    row_count bigint NOT NULL,
    captured_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (migration_key, object_name)
);

INSERT INTO tracking_refactor_baseline (migration_key, object_name, row_count)
SELECT 'tracking-v2-expand', baseline.object_name, baseline.row_count
FROM (
    SELECT 'gps_devices'::varchar AS object_name, count(*) AS row_count FROM gps_devices
    UNION ALL SELECT 'gps_device_credentials', count(*) FROM gps_device_credentials
    UNION ALL SELECT 'tracker_assignments', count(*) FROM tracker_assignments
    UNION ALL SELECT 'telemetry_events', count(*) FROM telemetry_events
    UNION ALL SELECT 'tracking_audit_events', count(*) FROM tracking_audit_events
) baseline
ON CONFLICT (migration_key, object_name) DO NOTHING;

CREATE TABLE IF NOT EXISTS operation_vehicles (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    operation_plan_id uuid NOT NULL,
    booking_version_vehicle_id uuid,
    vehicle_code varchar(80) NOT NULL,
    plate_number varchar(30),
    vehicle_type varchar(100) NOT NULL,
    capacity integer,
    status varchar(20) NOT NULL DEFAULT 'ACTIVE',
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS operation_staff_assignments (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    operation_plan_id uuid NOT NULL,
    account_id uuid NOT NULL,
    duty_role varchar(40) NOT NULL,
    status varchar(20) NOT NULL DEFAULT 'ACTIVE',
    assigned_by_account_id uuid,
    assigned_at timestamptz NOT NULL DEFAULT now(),
    valid_from timestamptz NOT NULL DEFAULT now(),
    valid_until timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS operation_vehicle_rosters (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    operation_plan_id uuid NOT NULL,
    operation_vehicle_id uuid NOT NULL,
    roster_student_id uuid NOT NULL,
    assigned_by_account_id uuid,
    active boolean NOT NULL DEFAULT true,
    assigned_at timestamptz NOT NULL DEFAULT now(),
    unassigned_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS vehicle_journeys (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    operation_plan_id uuid NOT NULL,
    operation_vehicle_id uuid NOT NULL,
    service_date date NOT NULL,
    status varchar(30) NOT NULL DEFAULT 'READY',
    departed_at timestamptz,
    arrived_at timestamptz,
    completed_at timestamptz,
    started_by_account_id uuid,
    completed_by_account_id uuid,
    version bigint NOT NULL DEFAULT 0,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS operation_checkpoints (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    operation_plan_id uuid NOT NULL,
    source_item_id uuid,
    checkpoint_type varchar(30) NOT NULL,
    sequence_no integer NOT NULL,
    name varchar(200) NOT NULL,
    address varchar(500),
    latitude numeric(9,6),
    longitude numeric(9,6),
    radius_meters integer NOT NULL DEFAULT 100,
    location_status varchar(20) NOT NULL DEFAULT 'READY',
    geocode_attempts integer NOT NULL DEFAULT 0,
    next_geocode_attempt_at timestamptz NOT NULL DEFAULT now(),
    geocode_error varchar(500),
    planned_arrival_at timestamptz,
    planned_departure_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

ALTER TABLE operation_checkpoints
    ADD COLUMN IF NOT EXISTS geocode_attempts integer NOT NULL DEFAULT 0,
    ADD COLUMN IF NOT EXISTS next_geocode_attempt_at timestamptz NOT NULL DEFAULT now(),
    ADD COLUMN IF NOT EXISTS geocode_error varchar(500);

CREATE TABLE IF NOT EXISTS operation_checkpoint_events (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    journey_id uuid NOT NULL,
    checkpoint_id uuid NOT NULL,
    telemetry_event_id uuid,
    actor_account_id uuid,
    event_type varchar(40) NOT NULL,
    source varchar(20) NOT NULL,
    idempotency_key varchar(120),
    occurred_at timestamptz NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS operation_tracking_policies (
    operation_plan_id uuid PRIMARY KEY,
    stale_seconds integer NOT NULL DEFAULT 300,
    offline_seconds integer NOT NULL DEFAULT 900,
    stop_seconds integer NOT NULL DEFAULT 900,
    speed_limit_kph numeric(6,2) NOT NULL DEFAULT 80,
    checkpoint_radius_meters integer NOT NULL DEFAULT 100,
    school_radius_meters integer NOT NULL DEFAULT 150,
    selected_student_radius_meters integer NOT NULL DEFAULT 100,
    eta_delay_minutes integer NOT NULL DEFAULT 10,
    updated_by_account_id uuid,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS device_ingestion_state (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    device_id uuid NOT NULL,
    boot_id uuid NOT NULL,
    highest_sequence_no bigint NOT NULL DEFAULT -1,
    highest_recorded_at timestamptz,
    last_received_at timestamptz NOT NULL,
    firmware_version varchar(80),
    sequence_gap_count bigint NOT NULL DEFAULT 0,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS latest_tracker_locations (
    assignment_id uuid PRIMARY KEY,
    telemetry_event_id uuid NOT NULL,
    device_id uuid NOT NULL,
    operation_plan_id uuid,
    target_type varchar(30) NOT NULL,
    target_id uuid NOT NULL,
    latitude numeric(9,6) NOT NULL,
    longitude numeric(9,6) NOT NULL,
    accuracy_meters numeric(10,2),
    speed_kph numeric(7,2),
    battery_level integer,
    signal_quality integer,
    quality_status varchar(30) NOT NULL,
    recorded_at timestamptz NOT NULL,
    received_at timestamptz NOT NULL,
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS tracking_processing_outbox (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    telemetry_event_id uuid NOT NULL,
    aggregate_key varchar(120) NOT NULL,
    event_type varchar(80) NOT NULL,
    payload jsonb NOT NULL,
    status varchar(20) NOT NULL DEFAULT 'PENDING',
    attempts integer NOT NULL DEFAULT 0,
    available_at timestamptz NOT NULL DEFAULT now(),
    processed_at timestamptz,
    last_error varchar(1000),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS tracking_geofence_states (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    operation_plan_id uuid NOT NULL,
    assignment_id uuid NOT NULL,
    fence_type varchar(30) NOT NULL,
    fence_reference_id uuid,
    inside boolean NOT NULL,
    consecutive_samples integer NOT NULL DEFAULT 0,
    candidate_since timestamptz,
    last_transition_at timestamptz,
    last_evaluated_at timestamptz NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS tracking_alerts (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    operation_plan_id uuid NOT NULL,
    assignment_id uuid,
    device_id uuid,
    alert_type varchar(40) NOT NULL,
    severity varchar(20) NOT NULL,
    status varchar(20) NOT NULL DEFAULT 'OPEN',
    dedupe_key varchar(240) NOT NULL,
    title varchar(200) NOT NULL,
    message varchar(1000) NOT NULL,
    evidence jsonb NOT NULL DEFAULT '{}'::jsonb,
    first_occurred_at timestamptz NOT NULL,
    last_occurred_at timestamptz NOT NULL,
    acknowledged_by_account_id uuid,
    acknowledged_at timestamptz,
    resolved_by_account_id uuid,
    resolved_at timestamptz,
    resolution_note varchar(1000),
    escalation_level integer NOT NULL DEFAULT 0,
    next_escalation_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS tracking_eta_snapshots (
    assignment_id uuid PRIMARY KEY,
    checkpoint_id uuid NOT NULL,
    distance_meters numeric(12,2),
    duration_seconds numeric(12,2),
    estimated_arrival_at timestamptz,
    delayed boolean NOT NULL DEFAULT false,
    provider_status varchar(30) NOT NULL,
    origin_latitude numeric(9,6) NOT NULL,
    origin_longitude numeric(9,6) NOT NULL,
    calculated_at timestamptz NOT NULL,
    last_successful_at timestamptz,
    updated_at timestamptz NOT NULL DEFAULT now()
);

ALTER TABLE tracking_eta_snapshots
    ADD COLUMN IF NOT EXISTS last_successful_at timestamptz;

CREATE TABLE IF NOT EXISTS notification_deliveries (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tracking_alert_id uuid NOT NULL,
    recipient_account_id uuid NOT NULL,
    channel varchar(20) NOT NULL,
    status varchar(20) NOT NULL DEFAULT 'PENDING',
    attempt_count integer NOT NULL DEFAULT 0,
    provider_message_id varchar(255),
    last_error varchar(1000),
    next_attempt_at timestamptz NOT NULL DEFAULT now(),
    sent_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS incident_affected_students (
    incident_id uuid NOT NULL,
    roster_student_id uuid NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (incident_id, roster_student_id)
);

CREATE TABLE IF NOT EXISTS incident_tracking_snapshots (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    incident_id uuid NOT NULL UNIQUE,
    encrypted_snapshot text NOT NULL,
    encryption_key_version varchar(40) NOT NULL,
    captured_from timestamptz NOT NULL,
    captured_to timestamptz NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

ALTER TABLE gps_devices
    ADD COLUMN IF NOT EXISTS provisioning_status varchar(30) NOT NULL DEFAULT 'READY',
    ADD COLUMN IF NOT EXISTS broker_sync_error varchar(1000),
    ADD COLUMN IF NOT EXISTS last_message_received_at timestamptz,
    ADD COLUMN IF NOT EXISTS last_position_recorded_at timestamptz,
    ADD COLUMN IF NOT EXISTS last_heartbeat_at timestamptz,
    ADD COLUMN IF NOT EXISTS battery_level integer,
    ADD COLUMN IF NOT EXISTS signal_quality integer;

ALTER TABLE gps_device_credentials
    ADD COLUMN IF NOT EXISTS protocol_version integer NOT NULL DEFAULT 1,
    ADD COLUMN IF NOT EXISTS key_version varchar(40) NOT NULL DEFAULT 'v1',
    ADD COLUMN IF NOT EXISTS mqtt_client_id varchar(160),
    ADD COLUMN IF NOT EXISTS mqtt_username varchar(160),
    ADD COLUMN IF NOT EXISTS encrypted_mqtt_password text,
    ADD COLUMN IF NOT EXISTS mqtt_password_hash varchar(96),
    ADD COLUMN IF NOT EXISTS broker_sync_status varchar(30) NOT NULL DEFAULT 'NOT_REQUIRED',
    ADD COLUMN IF NOT EXISTS broker_sync_attempts integer NOT NULL DEFAULT 0,
    ADD COLUMN IF NOT EXISTS broker_sync_next_attempt_at timestamptz DEFAULT now(),
    ADD COLUMN IF NOT EXISTS broker_synced_at timestamptz,
    ADD COLUMN IF NOT EXISTS grace_expires_at timestamptz,
    ADD COLUMN IF NOT EXISTS revealed_at timestamptz;

ALTER TABLE tracker_assignments
    ADD COLUMN IF NOT EXISTS operation_vehicle_id uuid,
    ADD COLUMN IF NOT EXISTS roster_student_id uuid,
    ADD COLUMN IF NOT EXISTS assigned_by_account_id uuid,
    ADD COLUMN IF NOT EXISTS version bigint NOT NULL DEFAULT 0;

ALTER TABLE telemetry_events
    ADD COLUMN IF NOT EXISTS protocol_version integer NOT NULL DEFAULT 1,
    ADD COLUMN IF NOT EXISTS credential_id uuid,
    ADD COLUMN IF NOT EXISTS boot_id uuid,
    ADD COLUMN IF NOT EXISTS event_type varchar(20) NOT NULL DEFAULT 'POSITION',
    ADD COLUMN IF NOT EXISTS speed_kph numeric(7,2),
    ADD COLUMN IF NOT EXISTS heading_degrees numeric(6,2),
    ADD COLUMN IF NOT EXISTS altitude_meters numeric(10,2),
    ADD COLUMN IF NOT EXISTS firmware_version varchar(80),
    ADD COLUMN IF NOT EXISTS buffered boolean NOT NULL DEFAULT false,
    ADD COLUMN IF NOT EXISTS filtered_latitude numeric(9,6),
    ADD COLUMN IF NOT EXISTS filtered_longitude numeric(9,6),
    ADD COLUMN IF NOT EXISTS derived_speed_kph numeric(7,2),
    ADD COLUMN IF NOT EXISTS quality_status varchar(30) NOT NULL DEFAULT 'UNPROCESSED',
    ADD COLUMN IF NOT EXISTS quality_flags jsonb NOT NULL DEFAULT '[]'::jsonb,
    ADD COLUMN IF NOT EXISTS processed_at timestamptz;

ALTER TABLE telemetry_events ALTER COLUMN latitude DROP NOT NULL;
ALTER TABLE telemetry_events ALTER COLUMN longitude DROP NOT NULL;

ALTER TABLE tracking_audit_events
    ADD COLUMN IF NOT EXISTS ip_address varchar(64),
    ADD COLUMN IF NOT EXISTS user_agent varchar(512),
    ADD COLUMN IF NOT EXISTS details jsonb NOT NULL DEFAULT '{}'::jsonb;

ALTER TABLE attendance_sessions ADD COLUMN IF NOT EXISTS operation_checkpoint_id uuid;
ALTER TABLE incident_reports ADD COLUMN IF NOT EXISTS operation_plan_id uuid;
ALTER TABLE incident_reports ADD COLUMN IF NOT EXISTS idempotency_key varchar(120);

COMMIT;

