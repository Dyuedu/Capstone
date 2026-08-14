-- Demo fixture: complete the closing checklist for THCS Ứng Hòe.
-- Plan: 9b54d09a-3bb1-45f3-84c8-46d135e6549e
--
-- This intentionally prepares the checklist as READY_TO_COMPLETE only.
-- It does NOT set operation_plans.status = COMPLETED; use the "Hoàn tất chuyến"
-- action in the UI afterwards so the normal closing/report workflow is exercised.
--
-- Source checked: scripts/public_backup.sql (snapshot 2026-08-10).

BEGIN;

DO $$
DECLARE
    v_plan_id uuid := '9b54d09a-3bb1-45f3-84c8-46d135e6549e';
    -- Existing Guide account that reported the target incident in the backup.
    v_actor_id uuid := 'a0000000-0000-4000-8000-000000000006';
    v_school_id uuid;
    v_roster_count integer;
    v_final_session_id uuid;
    v_handover jsonb;
BEGIN
    -- Guard against using the fixture on a plan that is not currently running.
    PERFORM 1
    FROM public.operation_plans
    WHERE id = v_plan_id
      AND status = 'IN_PROGRESS';

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Plan % must exist and be IN_PROGRESS', v_plan_id;
    END IF;

    -- The final-attendance gate must refer to an actual closed session.
    SELECT s.id
    INTO v_final_session_id
    FROM public.attendance_sessions s
    WHERE s.tour_id = v_plan_id
      AND s.status = 'CLOSED'
    ORDER BY s.closed_at DESC NULLS LAST, s.updated_at DESC
    LIMIT 1;

    IF v_final_session_id IS NULL THEN
        RAISE EXCEPTION 'Plan % has no CLOSED attendance session', v_plan_id;
    END IF;

    SELECT count(*)
    INTO v_roster_count
    FROM public.booking_roster_students rs
    WHERE rs.operation_plan_id = v_plan_id
      AND rs.roster_status = 'ACTIVE';

    IF v_roster_count = 0 THEN
        RAISE EXCEPTION 'Plan % has no ACTIVE roster students', v_plan_id;
    END IF;

    SELECT rs.school_id
    INTO v_school_id
    FROM public.booking_roster_students rs
    WHERE rs.operation_plan_id = v_plan_id
      AND rs.roster_status = 'ACTIVE'
    ORDER BY rs.created_at
    LIMIT 1;

    -- Resolve the source record first. The API refreshes this gate from
    -- incident_reports and treats OPEN, ACKNOWLEDGED and ESCALATED as blocking.
    UPDATE public.incident_reports
    SET status = 'RESOLVED',
        resolved_by = v_actor_id,
        resolved_at = now(),
        resolution_note = 'Demo closing: đã xác minh học sinh an toàn và bàn giao cho nhà trường.',
        updated_at = now()
    WHERE tour_instance_id = v_plan_id
      AND status IN ('OPEN', 'ACKNOWLEDGED', 'ESCALATED');

    -- Complete the execution-source data as well. Completion is checked per
    -- required ATTENDANCE item *and* every vehicle that has an active roster.
    -- First close a previously-open session (Xe 02 / first boarding item).
    UPDATE public.attendance_sessions s
    SET status = 'CLOSED',
        closed_by = v_actor_id,
        closed_at = now(),
        summary = coalesce(s.summary, '{}'::jsonb) || jsonb_build_object(
            'pending', 0,
            'present', coalesce((s.summary ->> 'total')::integer, 0),
            'absent', 0,
            'late', 0
        ),
        updated_at = now()
    WHERE s.tour_id = v_plan_id
      AND s.status = 'OPEN';

    UPDATE public.attendance_records r
    SET final_status = 'PRESENT',
        method = 'MANUAL_OVERRIDE',
        override_reason = 'Demo closing checklist fixture',
        overridden_by = v_actor_id,
        overridden_at = now(),
        updated_at = now()
    FROM public.attendance_sessions s
    WHERE r.session_id = s.id
      AND s.tour_id = v_plan_id
      AND s.closed_by = v_actor_id
      AND s.closed_at >= now() - interval '1 minute'
      AND r.final_status = 'PENDING';

    -- Seed a CLOSED manual session only where the required item/vehicle pair
    -- still has none. This mirrors the precise completion predicate in
    -- OperationPlanExecutionService.findIncompleteRequiredAttendanceItems().
    INSERT INTO public.attendance_sessions (
        id, tour_id, school_id, session_type, status, started_by, closed_by,
        started_at, closed_at, summary, created_at, updated_at,
        operation_checkpoint_id, operation_vehicle_id, operation_plan_item_id, session_name
    )
    SELECT
        gen_random_uuid(),
        v_plan_id,
        v_school_id,
        'MANUAL',
        'CLOSED',
        v_actor_id,
        v_actor_id,
        now(),
        now(),
        jsonb_build_object(
            'total', vehicle_roster.student_count,
            'present', vehicle_roster.student_count,
            'absent', 0,
            'pending', 0,
            'late', 0,
            'overridden', vehicle_roster.student_count
        ),
        now(),
        now(),
        i.anchor_checkpoint_id,
        v.id,
        i.id,
        '[Demo closing] ' || i.title
    FROM public.operation_plan_items i
    CROSS JOIN public.operation_vehicles v
    CROSS JOIN LATERAL (
        SELECT count(*)::integer AS student_count
        FROM public.operation_vehicle_rosters vr
        WHERE vr.operation_vehicle_id = v.id
          AND vr.active = true
    ) vehicle_roster
    WHERE i.operation_plan_id = v_plan_id
      AND i.item_kind = 'ATTENDANCE'
      AND i.required = true
      AND v.operation_plan_id = v_plan_id
      AND vehicle_roster.student_count > 0
      AND NOT EXISTS (
          SELECT 1
          FROM public.attendance_sessions s
          WHERE s.operation_plan_item_id = i.id
            AND s.operation_vehicle_id = v.id
            AND s.status = 'CLOSED'
      );

    -- Confirm handover for every vehicle; this includes Xe số 02 (30G-606.19),
    -- which was the remaining unconfirmed vehicle in the backup.
    SELECT jsonb_agg(
        jsonb_build_object(
            'operationVehicleId', ov.id,
            'label', coalesce(ov.external_label, 'Xe'),
            'plateNumber', ov.plate_number,
            'confirmed', true,
            'confirmedSource', 'MANUAL',
            'confirmedAt', extract(epoch FROM clock_timestamp()),
            'confirmedBy', v_actor_id
        )
        ORDER BY ov.created_at, ov.id
    )
    INTO v_handover
    FROM public.operation_vehicles ov
    WHERE ov.operation_plan_id = v_plan_id;

    IF v_handover IS NULL OR v_handover = '[]'::jsonb THEN
        RAISE EXCEPTION 'Plan % has no operation vehicles', v_plan_id;
    END IF;

    UPDATE public.tour_closing_checklists c
    SET status = 'READY_TO_COMPLETE',
        gates = c.gates || jsonb_build_object(
            'finalAttendance', jsonb_build_object(
                'ok', true,
                'sessionId', v_final_session_id,
                'expected', v_roster_count,
                'present', v_roster_count,
                'absent', 0,
                'pending', 0,
                'discrepancies', '[]'::jsonb,
                'confirmedAt', extract(epoch FROM clock_timestamp()),
                'confirmedBy', v_actor_id
            ),
            'handover', jsonb_build_object('ok', true, 'byVehicle', v_handover),
            'incidents', jsonb_build_object(
                'ok', true,
                'openCount', 0,
                'openIncidentIds', '[]'::jsonb,
                'refreshedAt', extract(epoch FROM clock_timestamp())
            )
        ),
        updated_at = now()
    WHERE c.operation_plan_id = v_plan_id
      AND c.status NOT IN ('COMPLETED', 'REJECTED');

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Mutable closing checklist not found for plan %', v_plan_id;
    END IF;
END $$;

-- Confirm all 4 hard gates before committing.
SELECT
    c.operation_plan_id,
    c.status AS checklist_status,
    c.gates #>> '{finalAttendance,ok}' AS final_attendance_ok,
    c.gates #>> '{handover,ok}' AS handover_ok,
    c.gates #>> '{devices,ok}' AS devices_ok,
    c.gates #>> '{incidents,ok}' AS incidents_ok,
    (
        SELECT count(*)
        FROM public.incident_reports ir
        WHERE ir.tour_instance_id = c.operation_plan_id
          AND ir.status IN ('OPEN', 'ACKNOWLEDGED', 'ESCALATED')
    ) AS blocking_incident_count
FROM public.tour_closing_checklists c
WHERE c.operation_plan_id = '9b54d09a-3bb1-45f3-84c8-46d135e6549e';

-- Must return no rows before using the UI action. This is the same predicate
-- used by OperationPlanExecutionService to block final completion.
SELECT i.id AS incomplete_required_attendance_item_id, i.title
FROM public.operation_plan_items i
WHERE i.operation_plan_id = '9b54d09a-3bb1-45f3-84c8-46d135e6549e'
  AND i.item_kind = 'ATTENDANCE'
  AND i.required = true
  AND EXISTS (
      SELECT 1
      FROM public.operation_vehicles v
      WHERE v.operation_plan_id = i.operation_plan_id
        AND EXISTS (
            SELECT 1
            FROM public.operation_vehicle_rosters vr
            WHERE vr.operation_vehicle_id = v.id
              AND vr.active = true
        )
        AND NOT EXISTS (
            SELECT 1
            FROM public.attendance_sessions s
            WHERE s.operation_plan_item_id = i.id
              AND s.operation_vehicle_id = v.id
              AND s.status = 'CLOSED'
        )
  )
ORDER BY i.sort_order;

COMMIT;
