-- Missing-student incident fixture for scripts/public_backup.sql
--
-- Safe default: the script ends with ROLLBACK.  Inspect the final SELECT first;
-- replace ROLLBACK with COMMIT only when this fixture must remain in the test DB.
-- Prerequisite: an IN_PROGRESS operation plan with >= 2 vehicles, >= 3 ACTIVE
-- roster students, and two AVAILABLE GPS devices which have no active assignment.

BEGIN;

DO $$
DECLARE
    v_plan uuid;
    v_vehicle_a uuid;
    v_vehicle_b uuid;
    v_student_tracked uuid;
    v_student_no_tracker uuid;
    v_student_other_vehicle uuid;
    v_actor uuid;
    v_vehicle_device uuid;
    v_student_device uuid;
    v_vehicle_assignment uuid := gen_random_uuid();
    v_student_assignment uuid := gen_random_uuid();
    v_checkpoint uuid;
BEGIN
    SELECT op.id INTO v_plan
    FROM operation_plans op
    WHERE op.status = 'IN_PROGRESS'
      AND (SELECT count(*) FROM operation_vehicles ov WHERE ov.operation_plan_id = op.id) >= 2
      AND (SELECT count(*) FROM booking_roster_students brs
           WHERE brs.operation_plan_id = op.id AND brs.roster_status = 'ACTIVE') >= 3
    ORDER BY op.planned_date DESC NULLS LAST
    LIMIT 1;
    IF v_plan IS NULL THEN RAISE EXCEPTION 'Need an IN_PROGRESS plan with two vehicles and three active roster students'; END IF;

    SELECT id INTO v_vehicle_a FROM operation_vehicles WHERE operation_plan_id = v_plan ORDER BY external_label NULLS LAST, id LIMIT 1;
    SELECT id INTO v_vehicle_b FROM operation_vehicles WHERE operation_plan_id = v_plan AND id <> v_vehicle_a ORDER BY external_label NULLS LAST, id LIMIT 1;
    SELECT account_id INTO v_actor FROM user_profiles up
      JOIN operation_vehicles ov ON ov.tour_guide_profile_id = up.id
      WHERE ov.id = v_vehicle_a LIMIT 1;
    IF v_actor IS NULL THEN RAISE EXCEPTION 'Vehicle A requires a tour guide account'; END IF;

    SELECT roster_student_id INTO v_student_tracked FROM operation_vehicle_rosters
      WHERE operation_plan_id = v_plan AND operation_vehicle_id = v_vehicle_a AND active ORDER BY assigned_at LIMIT 1;
    SELECT roster_student_id INTO v_student_no_tracker FROM operation_vehicle_rosters
      WHERE operation_plan_id = v_plan AND operation_vehicle_id = v_vehicle_a AND active AND roster_student_id <> v_student_tracked ORDER BY assigned_at LIMIT 1;
    SELECT roster_student_id INTO v_student_other_vehicle FROM operation_vehicle_rosters
      WHERE operation_plan_id = v_plan AND operation_vehicle_id = v_vehicle_b AND active ORDER BY assigned_at LIMIT 1;
    IF v_student_no_tracker IS NULL OR v_student_other_vehicle IS NULL THEN RAISE EXCEPTION 'Each vehicle needs active roster students'; END IF;

    SELECT gd.id INTO v_vehicle_device FROM gps_devices gd
      WHERE gd.device_status = 'AVAILABLE' AND NOT EXISTS (SELECT 1 FROM tracker_assignments ta WHERE ta.device_id = gd.id AND ta.active)
      ORDER BY gd.created_at LIMIT 1;
    SELECT gd.id INTO v_student_device FROM gps_devices gd
      WHERE gd.device_status = 'AVAILABLE' AND gd.id <> v_vehicle_device
        AND NOT EXISTS (SELECT 1 FROM tracker_assignments ta WHERE ta.device_id = gd.id AND ta.active)
      ORDER BY gd.created_at LIMIT 1;
    IF v_vehicle_device IS NULL OR v_student_device IS NULL THEN RAISE EXCEPTION 'Need two AVAILABLE unassigned GPS devices'; END IF;

    UPDATE tracker_assignments SET active = false, updated_at = now()
      WHERE active AND (operation_vehicle_id = v_vehicle_a OR roster_student_id IN (v_student_tracked, v_student_no_tracker));

    INSERT INTO tracker_assignments (id, active, assigned_at, created_at, operation_plan_id, replaced, target_type, updated_at,
      device_id, operation_vehicle_id, roster_student_id, assigned_by_account_id, target_id, last_location)
    VALUES
      (v_vehicle_assignment, true, now(), now(), v_plan, false, 'VEHICLE', now(), v_vehicle_device, v_vehicle_a, NULL, v_actor, v_vehicle_a,
       jsonb_build_object('latitude', 21.028511, 'longitude', 105.804817, 'recordedAt', now())),
      (v_student_assignment, true, now(), now(), v_plan, false, 'SELECTED_STUDENT', now(), v_student_device, NULL, v_student_tracked, v_actor, v_student_tracked,
       jsonb_build_object('latitude', 21.027900, 'longitude', 105.805100, 'recordedAt', now()));

    INSERT INTO telemetry_events (id, assignment_id, device_id, ingestion_source, source_type, event_type, latitude, longitude,
      nonce_hash, signature_hash, protocol_version, quality_status, quality_flags, recorded_at, received_at)
    SELECT gen_random_uuid(), v_student_assignment, v_student_device, 'MQTT', 'GPS', 'POSITION',
      21.027500 + step * 0.000080, 105.804500 + step * 0.000100,
      md5(random()::text), md5(random()::text), 2, 'ACCEPTED', '[]'::jsonb,
      now() - ((12 - step) * interval '5 minutes'), now() - ((12 - step) * interval '5 minutes')
    FROM generate_series(0, 12) step;

    SELECT id INTO v_checkpoint FROM operation_checkpoints WHERE operation_plan_id = v_plan ORDER BY sort_order LIMIT 1;
    IF v_checkpoint IS NOT NULL THEN
      INSERT INTO attendance_sessions (id, tour_id, status, started_by, closed_by, started_at, closed_at, operation_checkpoint_id, operation_vehicle_id, session_type)
      VALUES (gen_random_uuid(), v_plan, 'CLOSED', v_actor, v_actor, now() - interval '15 minutes', now() - interval '10 minutes', v_checkpoint, v_vehicle_a, 'MANUAL')
      RETURNING id INTO STRICT v_checkpoint;
      INSERT INTO attendance_records (id, session_id, student_id, final_status, method, recorded_at, checkpoint_id)
      VALUES (gen_random_uuid(), v_checkpoint, v_student_tracked, 'PRESENT', 'MANUAL_OVERRIDE', now() - interval '10 minutes',
              (SELECT operation_checkpoint_id FROM attendance_sessions WHERE id = v_checkpoint));
    END IF;

    RAISE NOTICE 'Fixture plan=% tracked_student=% no_tracker_student=% other_vehicle_student=% actor=%',
      v_plan, v_student_tracked, v_student_no_tracker, v_student_other_vehicle, v_actor;
END $$;

-- Copy the NOTICE UUIDs into the API requests below.  The first request verifies
-- personal trail; the second verifies no personal tracker while vehicle GPS exists.
-- POST /api/v1/incidents/missing-student
-- {"tourId":"<plan>","missingStudentId":"<tracked_student>","lastSeenDescription":"Test personal tracker trail"}
-- {"tourId":"<plan>","missingStudentId":"<no_tracker_student>","lastSeenDescription":"Test vehicle-only context"}

-- Verify before commit/rollback.
SELECT ta.target_type, ta.roster_student_id, ta.operation_vehicle_id, count(te.id) AS telemetry_points
FROM tracker_assignments ta LEFT JOIN telemetry_events te ON te.assignment_id = ta.id
WHERE ta.created_at >= now() - interval '5 minutes'
GROUP BY ta.target_type, ta.roster_student_id, ta.operation_vehicle_id;

ROLLBACK;
