BEGIN;

DO $$
DECLARE
    definition record;
BEGIN
    FOR definition IN
        SELECT *
          FROM (VALUES
              ('operation_vehicles', 'fk_operation_vehicles_plan', 'operation_plan_id', 'operation_plans', 'id'),
              ('operation_vehicles', 'fk_operation_vehicles_booking_vehicle', 'booking_version_vehicle_id', 'booking_version_vehicles', 'id'),
              ('operation_staff_assignments', 'fk_operation_staff_plan', 'operation_plan_id', 'operation_plans', 'id'),
              ('operation_staff_assignments', 'fk_operation_staff_account', 'account_id', 'accounts', 'id'),
              ('operation_staff_assignments', 'fk_operation_staff_assigned_by', 'assigned_by_account_id', 'accounts', 'id'),
              ('operation_vehicle_rosters', 'fk_vehicle_roster_plan', 'operation_plan_id', 'operation_plans', 'id'),
              ('operation_vehicle_rosters', 'fk_vehicle_roster_vehicle', 'operation_vehicle_id', 'operation_vehicles', 'id'),
              ('operation_vehicle_rosters', 'fk_vehicle_roster_student', 'roster_student_id', 'booking_roster_students', 'id'),
              ('operation_vehicle_rosters', 'fk_vehicle_roster_assigned_by', 'assigned_by_account_id', 'accounts', 'id'),
              ('vehicle_journeys', 'fk_journey_plan', 'operation_plan_id', 'operation_plans', 'id'),
              ('vehicle_journeys', 'fk_journey_vehicle', 'operation_vehicle_id', 'operation_vehicles', 'id'),
              ('vehicle_journeys', 'fk_journey_started_by', 'started_by_account_id', 'accounts', 'id'),
              ('vehicle_journeys', 'fk_journey_completed_by', 'completed_by_account_id', 'accounts', 'id'),
              ('operation_checkpoints', 'fk_checkpoint_plan', 'operation_plan_id', 'operation_plans', 'id'),
              ('operation_checkpoints', 'fk_checkpoint_source_item', 'source_item_id', 'booking_itinerary_items', 'id'),
              ('operation_checkpoint_events', 'fk_checkpoint_event_journey', 'journey_id', 'vehicle_journeys', 'id'),
              ('operation_checkpoint_events', 'fk_checkpoint_event_checkpoint', 'checkpoint_id', 'operation_checkpoints', 'id'),
              ('operation_checkpoint_events', 'fk_checkpoint_event_telemetry', 'telemetry_event_id', 'telemetry_events', 'id'),
              ('operation_checkpoint_events', 'fk_checkpoint_event_actor', 'actor_account_id', 'accounts', 'id'),
              ('operation_tracking_policies', 'fk_tracking_policy_plan', 'operation_plan_id', 'operation_plans', 'id'),
              ('operation_tracking_policies', 'fk_tracking_policy_updated_by', 'updated_by_account_id', 'accounts', 'id'),
              ('tracker_assignments', 'fk_tracker_assignment_vehicle', 'operation_vehicle_id', 'operation_vehicles', 'id'),
              ('tracker_assignments', 'fk_tracker_assignment_roster_student', 'roster_student_id', 'booking_roster_students', 'id'),
              ('tracker_assignments', 'fk_tracker_assignment_assigned_by', 'assigned_by_account_id', 'accounts', 'id'),
              ('telemetry_events', 'fk_telemetry_assignment', 'assignment_id', 'tracker_assignments', 'id'),
              ('telemetry_events', 'fk_telemetry_credential', 'credential_id', 'gps_device_credentials', 'id'),
              ('device_ingestion_state', 'fk_ingestion_state_device', 'device_id', 'gps_devices', 'id'),
              ('latest_tracker_locations', 'fk_latest_location_assignment', 'assignment_id', 'tracker_assignments', 'id'),
              ('latest_tracker_locations', 'fk_latest_location_telemetry', 'telemetry_event_id', 'telemetry_events', 'id'),
              ('latest_tracker_locations', 'fk_latest_location_device', 'device_id', 'gps_devices', 'id'),
              ('latest_tracker_locations', 'fk_latest_location_plan', 'operation_plan_id', 'operation_plans', 'id'),
              ('tracking_processing_outbox', 'fk_processing_outbox_telemetry', 'telemetry_event_id', 'telemetry_events', 'id'),
              ('tracking_geofence_states', 'fk_geofence_plan', 'operation_plan_id', 'operation_plans', 'id'),
              ('tracking_geofence_states', 'fk_geofence_assignment', 'assignment_id', 'tracker_assignments', 'id'),
              ('tracking_alerts', 'fk_tracking_alert_plan', 'operation_plan_id', 'operation_plans', 'id'),
              ('tracking_alerts', 'fk_tracking_alert_assignment', 'assignment_id', 'tracker_assignments', 'id'),
              ('tracking_alerts', 'fk_tracking_alert_device', 'device_id', 'gps_devices', 'id'),
              ('tracking_alerts', 'fk_tracking_alert_ack_account', 'acknowledged_by_account_id', 'accounts', 'id'),
              ('tracking_alerts', 'fk_tracking_alert_resolve_account', 'resolved_by_account_id', 'accounts', 'id'),
              ('tracking_eta_snapshots', 'fk_tracking_eta_assignment', 'assignment_id', 'tracker_assignments', 'id'),
              ('tracking_eta_snapshots', 'fk_tracking_eta_checkpoint', 'checkpoint_id', 'operation_checkpoints', 'id'),
              ('notification_deliveries', 'fk_notification_alert', 'tracking_alert_id', 'tracking_alerts', 'id'),
              ('notification_deliveries', 'fk_notification_recipient', 'recipient_account_id', 'accounts', 'id'),
              ('incident_affected_students', 'fk_incident_student_incident', 'incident_id', 'incident_reports', 'id'),
              ('incident_affected_students', 'fk_incident_student_roster', 'roster_student_id', 'booking_roster_students', 'id'),
              ('incident_tracking_snapshots', 'fk_incident_snapshot_incident', 'incident_id', 'incident_reports', 'id'),
              ('attendance_sessions', 'fk_attendance_checkpoint', 'operation_checkpoint_id', 'operation_checkpoints', 'id'),
              ('incident_reports', 'fk_incident_report_operation_plan', 'operation_plan_id', 'operation_plans', 'id')
          ) AS definitions(table_name, constraint_name, column_name, reference_table, reference_column)
    LOOP
        IF NOT EXISTS (
            SELECT 1
              FROM pg_constraint
             WHERE conname = definition.constraint_name
               AND conrelid = to_regclass('public.' || definition.table_name)
        ) THEN
            EXECUTE format(
                'ALTER TABLE %I ADD CONSTRAINT %I FOREIGN KEY (%I) REFERENCES %I (%I) NOT VALID',
                definition.table_name,
                definition.constraint_name,
                definition.column_name,
                definition.reference_table,
                definition.reference_column);
        END IF;
    END LOOP;
END $$;

DO $$
DECLARE
    definition record;
BEGIN
    FOR definition IN
        SELECT table_name, constraint_name
          FROM (VALUES
              ('operation_vehicles', 'fk_operation_vehicles_plan'),
              ('operation_vehicles', 'fk_operation_vehicles_booking_vehicle'),
              ('operation_staff_assignments', 'fk_operation_staff_plan'),
              ('operation_staff_assignments', 'fk_operation_staff_account'),
              ('operation_staff_assignments', 'fk_operation_staff_assigned_by'),
              ('operation_vehicle_rosters', 'fk_vehicle_roster_plan'),
              ('operation_vehicle_rosters', 'fk_vehicle_roster_vehicle'),
              ('operation_vehicle_rosters', 'fk_vehicle_roster_student'),
              ('operation_vehicle_rosters', 'fk_vehicle_roster_assigned_by'),
              ('vehicle_journeys', 'fk_journey_plan'),
              ('vehicle_journeys', 'fk_journey_vehicle'),
              ('vehicle_journeys', 'fk_journey_started_by'),
              ('vehicle_journeys', 'fk_journey_completed_by'),
              ('operation_checkpoints', 'fk_checkpoint_plan'),
              ('operation_checkpoints', 'fk_checkpoint_source_item'),
              ('operation_checkpoint_events', 'fk_checkpoint_event_journey'),
              ('operation_checkpoint_events', 'fk_checkpoint_event_checkpoint'),
              ('operation_checkpoint_events', 'fk_checkpoint_event_telemetry'),
              ('operation_checkpoint_events', 'fk_checkpoint_event_actor'),
              ('operation_tracking_policies', 'fk_tracking_policy_plan'),
              ('operation_tracking_policies', 'fk_tracking_policy_updated_by'),
              ('tracker_assignments', 'fk_tracker_assignment_vehicle'),
              ('tracker_assignments', 'fk_tracker_assignment_roster_student'),
              ('tracker_assignments', 'fk_tracker_assignment_assigned_by'),
              ('telemetry_events', 'fk_telemetry_assignment'),
              ('telemetry_events', 'fk_telemetry_credential'),
              ('device_ingestion_state', 'fk_ingestion_state_device'),
              ('latest_tracker_locations', 'fk_latest_location_assignment'),
              ('latest_tracker_locations', 'fk_latest_location_telemetry'),
              ('latest_tracker_locations', 'fk_latest_location_device'),
              ('latest_tracker_locations', 'fk_latest_location_plan'),
              ('tracking_processing_outbox', 'fk_processing_outbox_telemetry'),
              ('tracking_geofence_states', 'fk_geofence_plan'),
              ('tracking_geofence_states', 'fk_geofence_assignment'),
              ('tracking_alerts', 'fk_tracking_alert_plan'),
              ('tracking_alerts', 'fk_tracking_alert_assignment'),
              ('tracking_alerts', 'fk_tracking_alert_device'),
              ('tracking_alerts', 'fk_tracking_alert_ack_account'),
              ('tracking_alerts', 'fk_tracking_alert_resolve_account'),
              ('tracking_eta_snapshots', 'fk_tracking_eta_assignment'),
              ('tracking_eta_snapshots', 'fk_tracking_eta_checkpoint'),
              ('notification_deliveries', 'fk_notification_alert'),
              ('notification_deliveries', 'fk_notification_recipient'),
              ('incident_affected_students', 'fk_incident_student_incident'),
              ('incident_affected_students', 'fk_incident_student_roster'),
              ('incident_tracking_snapshots', 'fk_incident_snapshot_incident'),
              ('attendance_sessions', 'fk_attendance_checkpoint'),
              ('incident_reports', 'fk_incident_report_operation_plan')
          ) AS definitions(table_name, constraint_name)
    LOOP
        IF EXISTS (
            SELECT 1
              FROM pg_constraint
             WHERE conname = definition.constraint_name
               AND conrelid = to_regclass('public.' || definition.table_name)
               AND NOT convalidated
        ) THEN
            EXECUTE format(
                'ALTER TABLE %I VALIDATE CONSTRAINT %I',
                definition.table_name,
                definition.constraint_name);
        END IF;
    END LOOP;
END $$;

DO $$
DECLARE
    definition record;
BEGIN
    FOR definition IN
        SELECT *
          FROM (VALUES
              ('tracker_assignments', 'ck_tracker_assignment_concrete_target',
               '(target_type = ''VEHICLE'' AND operation_vehicle_id IS NOT NULL AND roster_student_id IS NULL) OR (target_type = ''SELECTED_STUDENT'' AND operation_vehicle_id IS NULL AND roster_student_id IS NOT NULL) OR (target_type = ''GROUP'' AND operation_vehicle_id IS NULL AND roster_student_id IS NULL)'),
              ('telemetry_events', 'ck_telemetry_event_type',
               'event_type IN (''POSITION'', ''HEARTBEAT'', ''SOS'')'),
              ('telemetry_events', 'ck_telemetry_position_coordinates',
               'event_type <> ''POSITION'' OR (latitude IS NOT NULL AND longitude IS NOT NULL)'),
              ('telemetry_events', 'ck_telemetry_protocol_version',
               'protocol_version BETWEEN 1 AND 2'),
              ('telemetry_events', 'ck_telemetry_measurements',
               '(accuracy_meters IS NULL OR accuracy_meters >= 0) AND (speed_kph IS NULL OR speed_kph >= 0) AND (derived_speed_kph IS NULL OR derived_speed_kph >= 0) AND (heading_degrees IS NULL OR (heading_degrees >= 0 AND heading_degrees < 360))'),
              ('telemetry_events', 'ck_telemetry_quality_status',
               'quality_status IN (''UNPROCESSED'', ''ACCEPTED'', ''DEGRADED'', ''OUTLIER'')'),
              ('operation_vehicles', 'ck_operation_vehicle_capacity',
               'capacity IS NULL OR capacity > 0'),
              ('operation_staff_assignments', 'ck_operation_staff_duty_role',
               'duty_role IN (''TOUR_MANAGER'', ''TOUR_OPERATOR_STAFF'', ''TOUR_GUIDE'')'),
              ('operation_staff_assignments', 'ck_operation_staff_validity',
               'valid_until IS NULL OR valid_until > valid_from'),
              ('vehicle_journeys', 'ck_vehicle_journey_status',
               'status IN (''READY'', ''BOARDING'', ''IN_TRANSIT'', ''AT_CHECKPOINT'', ''ARRIVED'', ''COMPLETED'', ''CANCELLED'')'),
              ('operation_checkpoints', 'ck_checkpoint_coordinates',
               '(latitude IS NULL AND longitude IS NULL) OR (latitude BETWEEN -90 AND 90 AND longitude BETWEEN -180 AND 180)'),
              ('operation_checkpoints', 'ck_checkpoint_radius',
               'radius_meters > 0'),
              ('operation_checkpoints', 'ck_checkpoint_location_status',
               'location_status IN (''READY'', ''PENDING_GEOCODE'')'),
              ('operation_checkpoint_events', 'ck_checkpoint_event_type',
               'event_type IN (''ARRIVAL'', ''DEPARTURE'')'),
              ('operation_checkpoint_events', 'ck_checkpoint_event_source',
               'source IN (''GUIDE'', ''GEOFENCE'', ''SYSTEM'')'),
              ('operation_tracking_policies', 'ck_tracking_policy_thresholds',
               'stale_seconds > 0 AND offline_seconds > stale_seconds AND stop_seconds > 0 AND speed_limit_kph > 0 AND checkpoint_radius_meters > 0 AND school_radius_meters > 0 AND selected_student_radius_meters > 0 AND eta_delay_minutes >= 0'),
              ('latest_tracker_locations', 'ck_latest_location_coordinates',
               'latitude BETWEEN -90 AND 90 AND longitude BETWEEN -180 AND 180'),
              ('tracking_alerts', 'ck_tracking_alert_status',
               'status IN (''OPEN'', ''ACKNOWLEDGED'', ''RESOLVED'', ''SUPPRESSED'')'),
              ('tracking_alerts', 'ck_tracking_alert_severity',
               'severity IN (''INFO'', ''WARNING'', ''CRITICAL'')'),
              ('tracking_alerts', 'ck_tracking_alert_type',
               'alert_type IN (''OFFLINE'', ''LOW_BATTERY'', ''GEOFENCE_ENTER'', ''GEOFENCE_EXIT'', ''STUDENT_SEPARATION'', ''STOP_TOO_LONG'', ''SPEEDING'', ''ETA_DELAY'', ''SOS'', ''ARRIVED'', ''DEPARTED'', ''DEVICE_REPLACED'')'),
              ('gps_devices', 'ck_gps_device_provisioning_status',
               'provisioning_status IN (''PROVISIONING'', ''READY'', ''BROKER_SYNC_FAILED'', ''REVOKED'')'),
              ('gps_device_credentials', 'ck_gps_credential_broker_sync_status',
               'broker_sync_status IN (''PENDING'', ''SYNCED'', ''FAILED'', ''NOT_REQUIRED'')')
          ) AS definitions(table_name, constraint_name, expression)
    LOOP
        IF NOT EXISTS (
            SELECT 1
              FROM pg_constraint
             WHERE conname = definition.constraint_name
               AND conrelid = to_regclass('public.' || definition.table_name)
        ) THEN
            EXECUTE format(
                'ALTER TABLE %I ADD CONSTRAINT %I CHECK (%s) NOT VALID',
                definition.table_name,
                definition.constraint_name,
                definition.expression);
        END IF;
    END LOOP;
END $$;

DO $$
DECLARE
    constraint_record record;
BEGIN
    FOR constraint_record IN
        SELECT conrelid::regclass AS table_name, conname
          FROM pg_constraint
         WHERE conname LIKE 'ck\_%' ESCAPE '\'
           AND conrelid IN (
               'tracker_assignments'::regclass,
               'telemetry_events'::regclass,
               'operation_vehicles'::regclass,
               'operation_staff_assignments'::regclass,
               'vehicle_journeys'::regclass,
               'operation_checkpoints'::regclass,
               'operation_checkpoint_events'::regclass,
               'operation_tracking_policies'::regclass,
               'latest_tracker_locations'::regclass,
               'tracking_alerts'::regclass,
               'gps_devices'::regclass,
               'gps_device_credentials'::regclass)
           AND NOT convalidated
    LOOP
        EXECUTE format(
            'ALTER TABLE %s VALIDATE CONSTRAINT %I',
            constraint_record.table_name,
            constraint_record.conname);
    END LOOP;
END $$;

ALTER TABLE tracking_audit_events DROP CONSTRAINT IF EXISTS ck_tracking_audit_action;
ALTER TABLE tracking_audit_events ADD CONSTRAINT ck_tracking_audit_action CHECK (action IN (
    'VIEW_LOCATION', 'VIEW_SELECTED_STUDENT_LAST_KNOWN', 'VIEW_SELECTED_STUDENT_TRAIL',
    'VIEW_RAW_TELEMETRY', 'VIEW_INCIDENT_TRACE', 'STREAM_OPENED', 'STREAM_CLOSED',
    'GPS_DEVICE_REGISTERED', 'GPS_DEVICE_CREDENTIAL_ROTATED', 'GPS_DEVICE_PROVISIONING_REVEALED',
    'GPS_DEVICE_BROKER_SYNC_RETRIED', 'GPS_DEVICE_REVOKED', 'TRACKER_ASSIGNED',
    'TRACKER_REPLACED', 'ALERT_ACKNOWLEDGED', 'ALERT_RESOLVED', 'TRACKING_POLICY_UPDATED', 'INCIDENT_CREATED',
    'VIEW_INCIDENT_SNAPSHOT'
));

COMMIT;
