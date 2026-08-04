-- =============================================================================
-- Rollback operation plan → APPROVED để test hard gate G-CONSENT
-- =============================================================================
-- Nguồn: scripts/public_backup.sql
-- Plan mẫu trong backup:
--   operation_plans.id = 9b54d09a-3bb1-45f3-84c8-46d135e6549e  (IN_PROGRESS)
--   bookings.id        = d383afdf-671f-47c3-869c-748c40a9817d  (ONGOING)
--
-- Mục tiêu sau khi chạy:
--   - plan.status = APPROVED  → Ops/TM có thể bấm Lock READY và thấy validator
--   - booking.status = CONFIRMED
--   - Xóa authorization_records FACE (và scope cũ) → G-CONSENT FAIL
--   - Reset parent_links.consentStatus = PENDING (panel Đồng thuận)
--   - Giữ roster lock / xe / HDV / prep / bảo hiểm để các gate khác vẫn pass
--
-- Chạy:
--   psql "$POSTGRES_URL" -v ON_ERROR_STOP=1 -f scripts/rollback_opplan_to_approved_for_consent_gate.sql
--
-- Đổi plan khác: sửa giá trị trong CTE target bên dưới.
-- =============================================================================

BEGIN;

CREATE TEMP TABLE target_plan ON COMMIT DROP AS
SELECT
    p.id AS plan_id,
    p.booking_id,
    p.status AS plan_status_before,
    b.status AS booking_status_before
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

-- 3) Xóa ủy quyền FACE (+ scope cũ GPS/MEDIA/LIVESTREAM nếu còn) để G-CONSENT fail
DELETE FROM public.authorization_records ar
USING target_plan t
WHERE ar.operation_plan_id = t.plan_id;

-- 4) Reset trạng thái consent trên parent_links (TRIP)
UPDATE public.parent_links pl
SET attrs = (COALESCE(pl.attrs, '{}'::jsonb)
        || jsonb_build_object(
            'consentStatus', 'PENDING',
            'consentRespondedAt', NULL
        )),
    updated_at = now()
FROM target_plan t
WHERE pl.operation_plan_id = t.plan_id
  AND pl.link_type = 'TRIP'
  AND pl.status = 'ACTIVE';

-- 5) Plan → APPROVED; booking → CONFIRMED; xóa cờ pre-trip
UPDATE public.operation_plans p
SET status = 'APPROVED',
    pretrip_checklist_confirmed_at = NULL,
    pretrip_checklist_confirmed_by = NULL,
    updated_at = now()
FROM target_plan t
WHERE p.id = t.plan_id
  AND p.status IN ('READY', 'IN_PROGRESS', 'APPROVED');

UPDATE public.bookings b
SET status = 'CONFIRMED',
    updated_at = now()
FROM target_plan t
WHERE b.id = t.booking_id
  AND b.status IN ('ONGOING', 'CONFIRMED', 'COMPLETED');

-- 6) Audit trail (không bắt buộc cho app, tiện truy vết test)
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
    'APPROVED',
    'SQL rollback for G-CONSENT hard-gate test (scripts/rollback_opplan_to_approved_for_consent_gate.sql)',
    jsonb_build_object(
        'bookingId', t.booking_id,
        'bookingFrom', t.booking_status_before,
        'bookingTo', 'CONFIRMED',
        'clearedFaceAuth', true
    ),
    now()
FROM target_plan t;

-- 7) Kiểm tra nhanh: số HS ACTIVE thiếu FACE record (= expected G-CONSENT remaining)
SELECT
    t.plan_id,
    p.status AS plan_status,
    b.status AS booking_status,
    (SELECT COUNT(*) FROM public.booking_roster_students brs
      WHERE brs.operation_plan_id = t.plan_id AND brs.roster_status = 'ACTIVE') AS active_students,
    (SELECT COUNT(*) FROM public.booking_roster_students brs
      WHERE brs.operation_plan_id = t.plan_id
        AND brs.roster_status = 'ACTIVE'
        AND NOT EXISTS (
            SELECT 1 FROM public.authorization_records ar
            WHERE ar.operation_plan_id = brs.operation_plan_id
              AND ar.roster_student_id = brs.id
              AND ar.scope = 'FACE_ATTENDANCE'
              AND ar.superseded_at IS NULL
        )) AS g_consent_unresolved,
    (SELECT COUNT(*) FROM public.parent_links pl
      WHERE pl.operation_plan_id = t.plan_id
        AND pl.link_type = 'TRIP'
        AND pl.status = 'ACTIVE'
        AND COALESCE(pl.attrs->>'consentStatus', 'PENDING') = 'PENDING') AS consent_pending_links
FROM target_plan t
JOIN public.operation_plans p ON p.id = t.plan_id
JOIN public.bookings b ON b.id = t.booking_id;

COMMIT;

-- Sau khi chạy:
-- 1. Mở Ops workspace plan → tab Tiến độ / Sẵn sàng
-- 2. Ready-check phải fail G-CONSENT: "N học sinh chưa có phản hồi/ủy quyền khuôn mặt."
-- 3. Tab Đồng thuận → Ghi ủy quyền giấy (hoặc PH submit) → G-CONSENT pass → Lock READY
