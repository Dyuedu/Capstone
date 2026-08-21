-- =============================================================================
-- Rollback: về TRƯỚC khi chốt danh sách (roster lock)
-- Plan: 7ca37fa7-522e-442a-a243-f326567f7fc1
-- Booking: d86ce42f-4080-4baa-9c52-c21fc85de7c7
--
-- Theo public_backup.sql (timeline):
--   PLANNING + ROSTER_LOCKED              @ 2026-08-16 00:05:37
--     audit = d992a26c-1cfc-4256-b0f2-020438065a4e
--   … sau đó có submit / approve / READY / IN_PROGRESS + booking ONGOING
--
-- Mục tiêu sau rollback:
--   operation_plans.status = PLANNING
--   roster_locked_at = NULL
--   (PHONE_PROXY confirm gắn lúc lock được xóa)
--   parent_consent_package = {}
--   booking = CONFIRMED (nếu đang ONGOING)
--   tracker VEHICLE active → inactive + gps_devices AVAILABLE
--
-- KHÔNG xóa roster học sinh / xe đã gán (vẫn sửa được sau khi mở khóa).
-- =============================================================================

-- 0) Kiểm tra
SELECT id, status, planned_date, roster_locked_at,
       school_roster_confirmed_at, school_roster_confirmation_channel,
       parent_consent_package ? 'deadlineAt' AS has_consent_package,
       updated_at
FROM public.operation_plans
WHERE id = '7ca37fa7-522e-442a-a243-f326567f7fc1';

SELECT id, status, updated_at
FROM public.bookings
WHERE id = 'd86ce42f-4080-4baa-9c52-c21fc85de7c7';

SELECT id, action, from_status, to_status, created_at
FROM public.audit_logs
WHERE target_id = '7ca37fa7-522e-442a-a243-f326567f7fc1'
  AND domain = 'OPERATION_PLAN'
ORDER BY created_at;

SELECT id, active, target_type, device_id, operation_vehicle_id, roster_student_id
FROM public.tracker_assignments
WHERE operation_plan_id = '7ca37fa7-522e-442a-a243-f326567f7fc1'
  AND active = true;


-- 1) Rollback
BEGIN;

DO $$
DECLARE
  plan_uuid    uuid := '7ca37fa7-522e-442a-a243-f326567f7fc1';
  booking_uuid uuid := 'd86ce42f-4080-4baa-9c52-c21fc85de7c7';
  cur_status   text;
  booking_status text;
  from_status  text;
BEGIN
  SELECT status::text INTO cur_status
  FROM public.operation_plans
  WHERE id = plan_uuid
  FOR UPDATE;

  IF cur_status IS NULL THEN
    RAISE EXCEPTION 'Plan % not found', plan_uuid;
  END IF;

  IF cur_status = 'COMPLETED' THEN
    RAISE EXCEPTION 'Plan is COMPLETED — refuse automatic unlock rollback';
  END IF;

  from_status := cur_status;

  -- A) Mở khóa roster + về PLANNING
  UPDATE public.operation_plans
  SET status = 'PLANNING',
      roster_locked_at = NULL,
      -- Confirm PHONE_PROXY thường được stamp trong lúc lock (OFFLINE booking)
      school_roster_confirmed_at = CASE
        WHEN school_roster_confirmation_channel = 'PHONE_PROXY' THEN NULL
        ELSE school_roster_confirmed_at
      END,
      school_roster_confirmed_by = CASE
        WHEN school_roster_confirmation_channel = 'PHONE_PROXY' THEN NULL
        ELSE school_roster_confirmed_by
      END,
      school_roster_confirmation_channel = CASE
        WHEN school_roster_confirmation_channel = 'PHONE_PROXY' THEN NULL
        ELSE school_roster_confirmation_channel
      END,
      school_roster_confirmation_note = CASE
        WHEN school_roster_confirmation_channel = 'PHONE_PROXY' THEN NULL
        ELSE school_roster_confirmation_note
      END,
      parent_consent_package = '{}'::jsonb,
      pretrip_checklist_confirmed_at = NULL,
      pretrip_checklist_confirmed_by = NULL,
      updated_at = NOW()
  WHERE id = plan_uuid;

  -- B) Booking: ONGOING → CONFIRMED (đồng bộ khi plan từng IN_PROGRESS)
  SELECT status::text INTO booking_status
  FROM public.bookings
  WHERE id = booking_uuid
  FOR UPDATE;

  IF booking_status = 'ONGOING' THEN
    UPDATE public.bookings
    SET status = 'CONFIRMED',
        updated_at = NOW()
    WHERE id = booking_uuid;

    INSERT INTO public.audit_logs (
      id, domain, action, actor_account_id, target_id, target_type,
      from_status, to_status, reason, payload, created_at
    ) VALUES (
      gen_random_uuid(),
      'BOOKING',
      'STATUS_CHANGE',
      NULL,
      booking_uuid,
      'BOOKING',
      'ONGOING',
      'CONFIRMED',
      'Manual SQL rollback: undo TOUR_STARTED while unlocking roster',
      jsonb_build_object(
        'source', 'scripts/rollback_before_roster_lock_7ca37fa7.sql',
        'operationPlanId', plan_uuid
      ),
      NOW()
    );
  END IF;

  -- C) Tắt tracker assignment active (READY+) + trả GPS AVAILABLE
  UPDATE public.tracker_assignments ta
  SET active = false,
      updated_at = NOW()
  WHERE ta.operation_plan_id = plan_uuid
    AND ta.active = true;

  UPDATE public.gps_devices gd
  SET device_status = 'AVAILABLE',
      updated_at = NOW()
  WHERE gd.device_status = 'IN_USE'
    AND gd.id IN (
      SELECT DISTINCT ta.device_id
      FROM public.tracker_assignments ta
      WHERE ta.operation_plan_id = plan_uuid
    )
    AND NOT EXISTS (
      SELECT 1
      FROM public.tracker_assignments other
      WHERE other.device_id = gd.id
        AND other.active = true
    );

  -- D) Audit plan
  INSERT INTO public.audit_logs (
    id, domain, action, actor_account_id, target_id, target_type,
    from_status, to_status, reason, payload, created_at
  ) VALUES (
    gen_random_uuid(),
    'OPERATION_PLAN',
    'STATUS_CHANGE',
    NULL,
    plan_uuid,
    'OPERATION_PLAN',
    from_status,
    'PLANNING',
    'Manual SQL rollback: unlock roster (restore pre-roster-lock PLANNING)',
    jsonb_build_object(
      'source', 'scripts/rollback_before_roster_lock_7ca37fa7.sql',
      'originalRosterLockAuditId', 'd992a26c-1cfc-4256-b0f2-020438065a4e',
      'cleared', jsonb_build_array(
        'roster_locked_at',
        'phone_proxy_school_confirm_if_any',
        'parent_consent_package',
        'pretrip_checklist',
        'active_tracker_assignments'
      )
    ),
    NOW()
  );
END $$;

-- Xác nhận
SELECT id, status, roster_locked_at,
       school_roster_confirmation_channel,
       parent_consent_package,
       updated_at
FROM public.operation_plans
WHERE id = '7ca37fa7-522e-442a-a243-f326567f7fc1';

SELECT id, status FROM public.bookings
WHERE id = 'd86ce42f-4080-4baa-9c52-c21fc85de7c7';

SELECT id, active, target_type, device_id
FROM public.tracker_assignments
WHERE operation_plan_id = '7ca37fa7-522e-442a-a243-f326567f7fc1'
ORDER BY assigned_at;

COMMIT;
