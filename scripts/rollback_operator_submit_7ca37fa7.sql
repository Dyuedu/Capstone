-- =============================================================================
-- Rollback: Operator gửi kế hoạch vận hành (SUBMIT)
-- Plan: 7ca37fa7-522e-442a-a243-f326567f7fc1
--
-- Theo public_backup.sql:
--   PENDING_PLANNING → PLANNING          @ 2026-08-15 23:47:50
--   ROSTER_LOCKED (vẫn PLANNING)         @ 2026-08-16 00:05:37
--   PLANNING → IN_REVIEW (operator gửi)  @ 2026-08-16 00:07:27
--     audit_logs.id = c458fb94-d3fb-4d63-8d2c-19386bf069fc
--     actor_account_id = a0000000-0000-4000-8000-000000000004
--
-- Submit chỉ đổi status PLANNING → IN_REVIEW + audit.
-- Rollback = IN_REVIEW → PLANNING (+ audit). Giữ roster_locked / xe / checkpoint.
-- =============================================================================

-- 0) Kiểm tra
SELECT id, status, planned_date, roster_locked_at, updated_at
FROM public.operation_plans
WHERE id = '7ca37fa7-522e-442a-a243-f326567f7fc1';

SELECT id, action, from_status, to_status, actor_account_id, reason, created_at
FROM public.audit_logs
WHERE target_id = '7ca37fa7-522e-442a-a243-f326567f7fc1'
  AND domain = 'OPERATION_PLAN'
ORDER BY created_at;


-- 1) Rollback IN_REVIEW → PLANNING
BEGIN;

DO $$
DECLARE
  plan_uuid uuid := '7ca37fa7-522e-442a-a243-f326567f7fc1';
  cur_status text;
BEGIN
  SELECT status::text INTO cur_status
  FROM public.operation_plans
  WHERE id = plan_uuid
  FOR UPDATE;

  IF cur_status IS NULL THEN
    RAISE EXCEPTION 'Plan % not found', plan_uuid;
  END IF;

  IF cur_status <> 'IN_REVIEW' THEN
    RAISE EXCEPTION
      'Rollback operator submit aborted: expected IN_REVIEW, current status=%',
      cur_status;
  END IF;

  UPDATE public.operation_plans
  SET status = 'PLANNING',
      updated_at = NOW()
  WHERE id = plan_uuid;

  INSERT INTO public.audit_logs (
    id,
    domain,
    action,
    actor_account_id,
    target_id,
    target_type,
    from_status,
    to_status,
    reason,
    payload,
    created_at
  ) VALUES (
    gen_random_uuid(),
    'OPERATION_PLAN',
    'STATUS_CHANGE',
    NULL,
    plan_uuid,
    'OPERATION_PLAN',
    'IN_REVIEW',
    'PLANNING',
    'Manual SQL rollback: undo operator submit (restore pre-submit PLANNING)',
    jsonb_build_object(
      'source', 'scripts/rollback_operator_submit_7ca37fa7.sql',
      'originalSubmitAuditId', 'c458fb94-d3fb-4d63-8d2c-19386bf069fc'
    ),
    NOW()
  );
END $$;

SELECT id, status, roster_locked_at, updated_at
FROM public.operation_plans
WHERE id = '7ca37fa7-522e-442a-a243-f326567f7fc1';

SELECT id, from_status, to_status, reason, created_at
FROM public.audit_logs
WHERE target_id = '7ca37fa7-522e-442a-a243-f326567f7fc1'
  AND domain = 'OPERATION_PLAN'
ORDER BY created_at DESC
LIMIT 5;

COMMIT;
