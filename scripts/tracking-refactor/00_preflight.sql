BEGIN TRANSACTION READ ONLY;

DO $$
DECLARE
    missing_tables text;
    issue_count bigint;
BEGIN
    SELECT string_agg(required_table, ', ')
      INTO missing_tables
      FROM unnest(ARRAY[
          'accounts', 'bookings', 'booking_roster_students', 'operation_plans',
          'booking_itinerary_items', 'booking_version_vehicles', 'attendance_sessions',
          'incident_reports',
          'gps_devices', 'gps_device_credentials', 'tracker_assignments',
          'telemetry_events', 'tracking_audit_events'
      ]) AS required(required_table)
     WHERE to_regclass('public.' || required_table) IS NULL;

    IF missing_tables IS NOT NULL THEN
        RAISE EXCEPTION 'Tracking refactor cannot start. Missing tables: %', missing_tables;
    END IF;

    IF to_regprocedure('gen_random_uuid()') IS NULL THEN
        RAISE EXCEPTION 'Tracking refactor requires gen_random_uuid(). Enable a PostgreSQL version/extension that provides it';
    END IF;

    SELECT count(*) INTO issue_count
      FROM operation_plans op
      LEFT JOIN bookings b ON b.id = op.booking_id
     WHERE b.id IS NULL;
    IF issue_count > 0 THEN
        RAISE EXCEPTION 'Found % operation_plans without a booking', issue_count;
    END IF;

    SELECT count(*) INTO issue_count
      FROM (
          SELECT device_id
            FROM tracker_assignments
           WHERE active
           GROUP BY device_id
          HAVING count(*) > 1
      ) duplicates;
    IF issue_count > 0 THEN
        RAISE EXCEPTION 'Found % devices with multiple active assignments', issue_count;
    END IF;

    SELECT count(*) INTO issue_count
      FROM (
          SELECT target_type, target_id
            FROM tracker_assignments
           WHERE active
           GROUP BY target_type, target_id
          HAVING count(*) > 1
      ) duplicates;
    IF issue_count > 0 THEN
        RAISE EXCEPTION 'Found % targets with multiple active assignments', issue_count;
    END IF;

    SELECT count(*) INTO issue_count
      FROM tracker_assignments ta
      LEFT JOIN operation_plans op ON op.id = ta.operation_plan_id
     WHERE ta.active AND (ta.operation_plan_id IS NULL OR op.id IS NULL);
    IF issue_count > 0 THEN
        RAISE EXCEPTION 'Found % active assignments without a valid operation plan', issue_count;
    END IF;

    SELECT count(*) INTO issue_count
      FROM tracker_assignments ta
      LEFT JOIN booking_roster_students rs
        ON rs.id = ta.target_id
       AND rs.operation_plan_id = ta.operation_plan_id
     WHERE ta.target_type = 'SELECTED_STUDENT'
       AND rs.id IS NULL;
    IF issue_count > 0 THEN
        RAISE EXCEPTION 'Found % selected-student assignments that do not reference the plan roster', issue_count;
    END IF;
END $$;

SELECT 'gps_devices' AS object_name, count(*) AS row_count FROM gps_devices
UNION ALL SELECT 'tracker_assignments', count(*) FROM tracker_assignments
UNION ALL SELECT 'telemetry_events', count(*) FROM telemetry_events
UNION ALL SELECT 'tracking_audit_events', count(*) FROM tracking_audit_events;

COMMIT;

