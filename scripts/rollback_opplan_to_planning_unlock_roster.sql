-- =============================================================================
-- Rollback operation plan → PLANNING, chưa chốt danh sách
-- =============================================================================
-- Nguồn: scripts/public_backup.sql
-- Plan mẫu trong backup:
--   operation_plans.id = 9b54d09a-3bb1-45f3-84c8-46d135e6549e
--   bookings.id        = d383afdf-671f-47c3-869c-748c40a9817d
--
-- Timeline trong backup (rút gọn):
--   PENDING_PLANNING → PLANNING → (import roster) → ROSTER_LOCKED → IN_REVIEW
--   → APPROVED → READY → IN_PROGRESS / booking ONGOING
--
-- Mục tiêu sau khi chạy:
--   - plan.status = PLANNING          → Ops đang lên kế hoạch
--   - roster_locked_at = NULL         → chưa chốt danh sách (được re-import)
--   - school_roster_confirmed_* = NULL → chưa xác nhận sĩ số BR-55
--   - booking.status = CONFIRMED
--   - Dọn runtime (điểm danh / livestream / tracker active)
--   - Giữ roster HS/GV, xe, HDV, prep, bảo hiểm để test lại chốt DS
--
-- Chạy:
--   psql "$POSTGRES_URL" -v ON_ERROR_STOP=1 -f scripts/rollback_opplan_to_planning_unlock_roster.sql
--
-- Đổi plan khác: sửa giá trị trong CTE target bên dưới.
-- =============================================================================

BEGIN;

CREATE TEMP TABLE target_plan ON COMMIT DROP AS
SELECT
    p.id AS plan_id,
    p.booking_id,
    p.status AS plan_status_before,
    b.status AS booking_status_before,
    p.roster_locked_at AS roster_locked_before,
    p.school_roster_confirmed_at AS school_confirmed_before
FROM public.operation_plans p
JOIN public.bookings b ON b.id = p.booking_id
WHERE p.id = '9b54d09a-3bb1-45f3-84c8-46d135e6549e'::uuid;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM target_plan) THEN
        RAISE EXCEPTION 'Plan không tồn tại — sửa CTE target_plan.plan_id cho khớp DB hiện tại.';
    END IF;
END $$;

-- 1) Dọn runtime tour (điểm danh / livestream nếu có)
DELETE FROM public.attendance_records ar
USING public.attendance_sessions s, target_plan t
WHERE ar.session_id = s.id
  AND s.tour_id = t.plan_id;

DELETE FROM public.attendance_sessions s
USING target_plan t
WHERE s.tour_id = t.plan_id;

DELETE FROM public.livestream_session_audiences a
USING public.livestream_sessions s, target_plan t
WHERE a.session_id = s.id
  AND s.tour_id = t.plan_id;

DELETE FROM public.livestream_sessions s
USING target_plan t
WHERE s.tour_id = t.plan_id;

-- 2) Tracker live chỉ active từ READY — tắt lại (giữ reservation trên operation_vehicles)
UPDATE public.tracker_assignments ta
SET active = false,
    updated_at = now()
FROM target_plan t
WHERE ta.operation_plan_id = t.plan_id
  AND ta.active IS TRUE;

-- 3) Plan → PLANNING; mở lại chốt DS + BR-55; xóa cờ pre-trip
UPDATE public.operation_plans p
SET status = 'PLANNING',
    roster_locked_at = NULL,
    school_roster_confirmed_at = NULL,
    school_roster_confirmed_by = NULL,
    school_roster_confirmation_channel = NULL,
    school_roster_confirmation_note = NULL,
    pretrip_checklist_confirmed_at = NULL,
    pretrip_checklist_confirmed_by = NULL,
    updated_at = now()
FROM target_plan t
WHERE p.id = t.plan_id
  AND p.status IN (
      'PLANNING', 'IN_REVIEW', 'APPROVED', 'READY', 'IN_PROGRESS', 'COMPLETED'
  );

UPDATE public.bookings b
SET status = 'CONFIRMED',
    updated_at = now()
FROM target_plan t
WHERE b.id = t.booking_id
  AND b.status IN ('ONGOING', 'CONFIRMED', 'COMPLETED');

-- 4) Audit trail
INSERT INTO public.audit_logs (
    id, domain, action, actor_account_id, target_id, target_type,
    from_status, to_status, reason, payload, created_at
)
SELECT
    gen_random_uuid(),
    'OPERATION_PLAN',
    'STATUS_CHANGE',
    NULL,
    t.plan_id,
    'OPERATION_PLAN',
    t.plan_status_before::text,
    'PLANNING',
    'SQL rollback to PLANNING + unlock roster (scripts/rollback_opplan_to_planning_unlock_roster.sql)',
    jsonb_build_object(
        'bookingId', t.booking_id,
        'bookingFrom', t.booking_status_before,
        'bookingTo', 'CONFIRMED',
        'clearedRosterLockedAt', t.roster_locked_before IS NOT NULL,
        'clearedSchoolRosterConfirm', t.school_confirmed_before IS NOT NULL
    ),
    now()
FROM target_plan t;

-- 5) Kiểm tra nhanh
SELECT
    t.plan_id,
    p.status AS plan_status,
    b.status AS booking_status,
    p.roster_locked_at,
    p.school_roster_confirmed_at,
    p.school_roster_confirmation_channel,
    (SELECT COUNT(*) FROM public.booking_roster_students brs
      WHERE brs.operation_plan_id = t.plan_id AND brs.roster_status = 'ACTIVE') AS active_students,
    (SELECT COUNT(*) FROM public.booking_roster_accompanying bra
      WHERE bra.operation_plan_id = t.plan_id AND bra.roster_status = 'ACTIVE') AS active_adults
FROM target_plan t
JOIN public.operation_plans p ON p.id = t.plan_id
JOIN public.bookings b ON b.id = t.booking_id;

COMMIT;

-- Sau khi chạy:
-- 1. Mở Ops workspace plan → status "Đang lên kế hoạch"
-- 2. Tab Học sinh: được import / sửa (roster_locked_at trống)
-- 3. Có thể xác nhận sĩ số (BR-55) rồi chốt danh sách lại
