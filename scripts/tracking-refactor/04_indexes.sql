-- Run this file outside an explicit transaction.

CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS uq_operation_vehicle_code
    ON operation_vehicles (operation_plan_id, lower(vehicle_code));
CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS uq_active_operation_staff
    ON operation_staff_assignments (operation_plan_id, account_id, duty_role)
    WHERE status = 'ACTIVE';
CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS uq_active_vehicle_roster_student
    ON operation_vehicle_rosters (operation_plan_id, roster_student_id)
    WHERE active;
CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS uq_active_vehicle_journey
    ON vehicle_journeys (operation_vehicle_id) WHERE status <> 'COMPLETED';
CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS uq_operation_checkpoint_sequence
    ON operation_checkpoints (operation_plan_id, sequence_no);
CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS uq_checkpoint_source_item
    ON operation_checkpoints (source_item_id) WHERE source_item_id IS NOT NULL;
CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS uq_checkpoint_event_idempotency
    ON operation_checkpoint_events (idempotency_key) WHERE idempotency_key IS NOT NULL;
CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS uq_device_ingestion_boot
    ON device_ingestion_state (device_id, boot_id);
CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS uq_device_boot_sequence
    ON telemetry_events (device_id, boot_id, sequence_no)
    WHERE boot_id IS NOT NULL AND sequence_no IS NOT NULL;
CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS uq_active_assignment_vehicle
    ON tracker_assignments (operation_vehicle_id)
    WHERE active AND operation_vehicle_id IS NOT NULL;
CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS uq_active_assignment_roster_student
    ON tracker_assignments (roster_student_id)
    WHERE active AND roster_student_id IS NOT NULL;
CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS uq_active_assignment_group
    ON tracker_assignments (target_type, target_id)
    WHERE active AND target_type = 'GROUP';
CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS uq_gps_credential_mqtt_client_id
    ON gps_device_credentials (mqtt_client_id) WHERE mqtt_client_id IS NOT NULL;
CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS uq_gps_credential_mqtt_username
    ON gps_device_credentials (mqtt_username) WHERE mqtt_username IS NOT NULL;
CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS uq_processing_outbox_event
    ON tracking_processing_outbox (telemetry_event_id, event_type);
CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS uq_geofence_state
    ON tracking_geofence_states (assignment_id, fence_type, fence_reference_id);
CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS uq_open_tracking_alert
    ON tracking_alerts (dedupe_key) WHERE status IN ('OPEN', 'ACKNOWLEDGED');
CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS uq_notification_delivery
    ON notification_deliveries (tracking_alert_id, recipient_account_id, channel);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_telemetry_device_recorded_v2
    ON telemetry_events (device_id, recorded_at DESC);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_telemetry_assignment_recorded_v2
    ON telemetry_events (assignment_id, recorded_at DESC) WHERE assignment_id IS NOT NULL;
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_telemetry_recorded_brin
    ON telemetry_events USING brin (recorded_at);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_outbox_dispatch
    ON tracking_processing_outbox (status, available_at, created_at);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_alert_plan_status
    ON tracking_alerts (operation_plan_id, status, last_occurred_at DESC);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_alert_escalation
    ON tracking_alerts (next_escalation_at) WHERE status IN ('OPEN', 'ACKNOWLEDGED');
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_eta_checkpoint
    ON tracking_eta_snapshots (checkpoint_id, calculated_at DESC);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_notification_retry
    ON notification_deliveries (status, next_attempt_at);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_staff_assignment_plan_status
    ON operation_staff_assignments (operation_plan_id, duty_role, status);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_vehicle_roster_vehicle_active
    ON operation_vehicle_rosters (operation_vehicle_id, active);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_checkpoint_event_journey_occurred
    ON operation_checkpoint_events (journey_id, occurred_at DESC);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_checkpoint_geocode_retry
    ON operation_checkpoints (location_status, next_geocode_attempt_at)
    WHERE location_status = 'PENDING_GEOCODE';
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_gps_credential_broker_retry
    ON gps_device_credentials (broker_sync_status, broker_sync_next_attempt_at, created_at)
    WHERE broker_sync_status IN ('PENDING', 'FAILED');
CREATE UNIQUE INDEX CONCURRENTLY IF NOT EXISTS uq_incident_idempotency
    ON incident_reports (idempotency_key) WHERE idempotency_key IS NOT NULL;
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_ingestion_logs_received_brin
    ON telemetry_ingestion_logs USING brin (received_at);

