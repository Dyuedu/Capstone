BEGIN TRANSACTION READ ONLY;

DO $$
DECLARE
    issue_count bigint;
    baseline_count bigint;
    current_count bigint;
    baseline_record record;
BEGIN
    FOR baseline_record IN
        SELECT object_name, row_count
          FROM tracking_refactor_baseline
         WHERE migration_key = 'tracking-v2-expand'
    LOOP
        baseline_count := baseline_record.row_count;
        EXECUTE format('SELECT count(*) FROM %I', baseline_record.object_name) INTO current_count;
        IF current_count < baseline_count THEN
            RAISE EXCEPTION 'Verification failed: %.% lost rows (before %, after %)',
                'public', baseline_record.object_name, baseline_count, current_count;
        END IF;
    END LOOP;

    SELECT count(*) INTO issue_count
      FROM tracker_assignments
     WHERE target_type = 'VEHICLE' AND operation_vehicle_id IS NULL;
    IF issue_count > 0 THEN
        RAISE EXCEPTION 'Verification failed: % vehicle assignments were not backfilled', issue_count;
    END IF;

    SELECT count(*) INTO issue_count
      FROM tracker_assignments
     WHERE target_type = 'SELECTED_STUDENT' AND roster_student_id IS NULL;
    IF issue_count > 0 THEN
        RAISE EXCEPTION 'Verification failed: % student assignments were not backfilled', issue_count;
    END IF;

    SELECT count(*) INTO issue_count
      FROM latest_tracker_locations latest
      LEFT JOIN telemetry_events event ON event.id = latest.telemetry_event_id
     WHERE event.id IS NULL;
    IF issue_count > 0 THEN
        RAISE EXCEPTION 'Verification failed: % latest locations reference missing telemetry', issue_count;
    END IF;

    SELECT count(*) INTO issue_count
      FROM operation_vehicle_rosters roster
      JOIN booking_roster_students student ON student.id = roster.roster_student_id
     WHERE student.operation_plan_id <> roster.operation_plan_id;
    IF issue_count > 0 THEN
        RAISE EXCEPTION 'Verification failed: % vehicle roster rows cross operation plans', issue_count;
    END IF;

    SELECT count(*) INTO issue_count
      FROM tracker_assignments assignment
      JOIN operation_vehicles vehicle ON vehicle.id = assignment.operation_vehicle_id
     WHERE assignment.operation_plan_id <> vehicle.operation_plan_id;
    IF issue_count > 0 THEN
        RAISE EXCEPTION 'Verification failed: % tracker assignments reference a vehicle in another operation plan', issue_count;
    END IF;

    SELECT count(*) INTO issue_count
      FROM latest_tracker_locations latest
      JOIN tracker_assignments assignment ON assignment.id = latest.assignment_id
     WHERE latest.device_id <> assignment.device_id
        OR latest.operation_plan_id IS DISTINCT FROM assignment.operation_plan_id;
    IF issue_count > 0 THEN
        RAISE EXCEPTION 'Verification failed: % latest-location rows do not match their assignment', issue_count;
    END IF;

    SELECT count(*) INTO issue_count
      FROM (
          SELECT device_id FROM tracker_assignments WHERE active GROUP BY device_id HAVING count(*) > 1
      ) duplicate;
    IF issue_count > 0 THEN
        RAISE EXCEPTION 'Verification failed: % devices have duplicate active assignments', issue_count;
    END IF;
END $$;

SELECT 'operation_vehicles' object_name, count(*) row_count FROM operation_vehicles
UNION ALL SELECT 'operation_staff_assignments', count(*) FROM operation_staff_assignments
UNION ALL SELECT 'operation_checkpoints', count(*) FROM operation_checkpoints
UNION ALL SELECT 'tracker_assignments', count(*) FROM tracker_assignments
UNION ALL SELECT 'telemetry_events', count(*) FROM telemetry_events
UNION ALL SELECT 'latest_tracker_locations', count(*) FROM latest_tracker_locations
UNION ALL SELECT 'tracking_alerts', count(*) FROM tracking_alerts;

SELECT baseline.object_name,
       baseline.row_count AS before_count,
       CASE baseline.object_name
           WHEN 'gps_devices' THEN (SELECT count(*) FROM gps_devices)
           WHEN 'gps_device_credentials' THEN (SELECT count(*) FROM gps_device_credentials)
           WHEN 'tracker_assignments' THEN (SELECT count(*) FROM tracker_assignments)
           WHEN 'telemetry_events' THEN (SELECT count(*) FROM telemetry_events)
           WHEN 'tracking_audit_events' THEN (SELECT count(*) FROM tracking_audit_events)
       END AS after_count
  FROM tracking_refactor_baseline baseline
 WHERE baseline.migration_key = 'tracking-v2-expand'
 ORDER BY baseline.object_name;

COMMIT;

