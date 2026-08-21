-- =============================================================================
-- Rollback: Tour Manager duyệt kế hoạch vận hành
-- Plan: 78b92479-c07c-4583-8294-ddaf2aa8b662
--
-- Theo public_backup.sql:
--   PLANNING → IN_REVIEW  (operator submit)  @ 2026-08-15 23:13:55
--   IN_REVIEW → APPROVED  (TM approve)       @ 2026-08-15 23:15:27
--     audit_logs.id = 0223e42e-22fe-4e8e-bdec-8ed9ce85a56d
--     actor_account_id = a0000000-0000-4000-8000-000000000003
--
-- Approve trong code chỉ: validate resources + set status APPROVED + audit.
-- Rollback = đưa status về IN_REVIEW (+ audit rollback). Không đụng roster/xe/consent.
--
-- Cách dùng trên Supabase:
--   1) Chạy khối "0) Kiểm tra"
--   2) Nếu status = APPROVED → chạy khối BEGIN..COMMIT
--   3) Nếu READY trở lên → xem OPTIONAL cuối file
-- =============================================================================

-- 0) Kiểm tra trạng thái hiện tại + lịch sử duyệt
SELECT id, status, planned_date, roster_locked_at, updated_at
FROM public.operation_plans
WHERE id = '78b92479-c07c-4583-8294-ddaf2aa8b662';

SELECT id, action, from_status, to_status, actor_account_id, reason, created_at
FROM public.audit_logs
WHERE target_id = '78b92479-c07c-4583-8294-ddaf2aa8b662'
  AND domain = 'OPERATION_PLAN'
ORDER BY created_at;


-- 1) Rollback APPROVED → IN_REVIEW
BEGIN;

DO $$
DECLARE
  plan_uuid uuid := '78b92479-c07c-4583-8294-ddaf2aa8b662';
  cur_status text;
BEGIN
  SELECT status::text INTO cur_status
  FROM public.operation_plans
  WHERE id = plan_uuid
  FOR UPDATE;

  IF cur_status IS NULL THEN
    RAISE EXCEPTION 'Plan % not found', plan_uuid;
  END IF;

  IF cur_status <> 'APPROVED' THEN
    RAISE EXCEPTION
      'Rollback TM approve aborted: expected APPROVED, current status=% (use READY optional block if needed)',
      cur_status;
  END IF;

  UPDATE public.operation_plans
  SET status = 'IN_REVIEW',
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
    'APPROVED',
    'IN_REVIEW',
    'Manual SQL rollback: undo Tour Manager approve (restore pre-approval IN_REVIEW)',
    jsonb_build_object(
      'source', 'scripts/rollback_tm_approve_78b92479.sql',
      'originalApproveAuditId', '0223e42e-22fe-4e8e-bdec-8ed9ce85a56d'
    ),
    NOW()
  );
END $$;

-- Xác nhận trong transaction (xem rồi COMMIT hoặc ROLLBACK)
SELECT id, status, updated_at
FROM public.operation_plans
WHERE id = '78b92479-c07c-4583-8294-ddaf2aa8b662';

SELECT id, from_status, to_status, reason, created_at
FROM public.audit_logs
WHERE target_id = '78b92479-c07c-4583-8294-ddaf2aa8b662'
  AND domain = 'OPERATION_PLAN'
ORDER BY created_at DESC
LIMIT 5;

COMMIT;


-- =============================================================================
-- OPTIONAL — live đã READY, muốn lùi thẳng về IN_REVIEW
-- =============================================================================
/*
BEGIN;

DO $$
DECLARE
  plan_uuid uuid := '78b92479-c07c-4583-8294-ddaf2aa8b662';
  cur_status text;
BEGIN
  SELECT status::text INTO cur_status
  FROM public.operation_plans
  WHERE id = plan_uuid
  FOR UPDATE;

  IF cur_status IS NULL THEN
    RAISE EXCEPTION 'Plan % not found', plan_uuid;
  END IF;

  IF cur_status NOT IN ('APPROVED', 'READY') THEN
    RAISE EXCEPTION 'Optional rollback aborted: status=% (only APPROVED/READY supported)', cur_status;
  END IF;

  UPDATE public.operation_plans
  SET status = 'IN_REVIEW',
      updated_at = NOW()
  WHERE id = plan_uuid;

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
    cur_status,
    'IN_REVIEW',
    'Manual SQL rollback: undo TM approve/READY → IN_REVIEW',
    jsonb_build_object('source', 'scripts/rollback_tm_approve_78b92479.sql', 'from', cur_status),
    NOW()
  );
END $$;

COMMIT;
*/
