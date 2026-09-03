-- =====================================================================
-- Xóa booking 214de062-20b2-44fc-b02d-0e9713b88473 và dữ liệu con
-- =====================================================================
-- Nguồn đối chiếu: scripts/public_backup_0309.sql (snapshot 2026-09-03)
-- Chạy thủ công trên Supabase SQL Editor (một lần, cả file).
--
-- Backup ghi nhận:
--   Booking ACCEPTED — Tour Làng Văn Hóa, Khối 3, ngày 2026-09-20
--   Trường: ff6f5912-5d7a-4eb9-9a15-b0f7cf744a71 (Cao Phong)
--   Sale:   dab6e5a2-b71e-41b7-b4c9-00b0d2c30c27
--   Versions:
--     031198d3-408d-40c5-863a-785c99d5d76e  VOID v1
--     c8bae50a-f988-4ee1-8388-a9b8456ab217  ACCEPTED v2
--   Transfer:       e4f05702-c337-4428-9998-72e9a5572025
--   Cancellation:   7bcc29bd-738a-4293-addf-d3f41c700297  REQUESTED
--   Không có contract / operation_plan / roster trong backup.
--
-- Script resolve ID động từ booking_id — nếu live đã tạo thêm plan/HĐ/roster
-- thì vẫn xóa hết con. Không xóa account, school, tour package, profile.
-- Bảng tùy chọn (transactions, livestream, face_*) được skip nếu chưa có.
-- =====================================================================

BEGIN;

CREATE TEMP TABLE _target ON COMMIT DROP AS
SELECT '214de062-20b2-44fc-b02d-0e9713b88473'::uuid AS booking_id;

CREATE TEMP TABLE _versions ON COMMIT DROP AS
SELECT id FROM public.booking_versions
WHERE booking_id IN (SELECT booking_id FROM _target);

CREATE TEMP TABLE _plans ON COMMIT DROP AS
SELECT id FROM public.operation_plans
WHERE booking_id IN (SELECT booking_id FROM _target);

CREATE TEMP TABLE _contracts ON COMMIT DROP AS
SELECT id FROM public.contracts
WHERE booking_version_id IN (SELECT id FROM _versions);

CREATE TEMP TABLE _cancellations ON COMMIT DROP AS
SELECT id FROM public.tour_cancellations
WHERE booking_id IN (SELECT booking_id FROM _target)
   OR operation_plan_id IN (SELECT id FROM _plans)
   OR contract_id IN (SELECT id FROM _contracts);

-- Preview (trong BEGIN vẫn in ra)
SELECT 'bookings' AS tbl, count(*) AS n
FROM public.bookings WHERE id IN (SELECT booking_id FROM _target)
UNION ALL
SELECT 'booking_versions', count(*) FROM _versions
UNION ALL
SELECT 'contracts', count(*) FROM _contracts
UNION ALL
SELECT 'operation_plans', count(*) FROM _plans
UNION ALL
SELECT 'tour_cancellations', count(*) FROM _cancellations
UNION ALL
SELECT 'booking_transfer_histories', count(*)
FROM public.booking_transfer_histories
WHERE booking_id IN (SELECT booking_id FROM _target)
UNION ALL
SELECT 'notifications', count(*)
FROM public.notifications
WHERE reference_id IN (SELECT booking_id FROM _target)
   OR reference_id IN (SELECT id FROM _versions)
   OR reference_id IN (SELECT id FROM _contracts)
   OR reference_id IN (SELECT id FROM _plans)
   OR reference_id IN (SELECT id FROM _cancellations)
   OR (payload->>'bookingId') = (SELECT booking_id::text FROM _target)
UNION ALL
SELECT 'audit_logs', count(*)
FROM public.audit_logs
WHERE target_id IN (SELECT booking_id FROM _target)
   OR target_id IN (SELECT id FROM _versions)
   OR target_id IN (SELECT id FROM _contracts)
   OR target_id IN (SELECT id FROM _plans)
   OR target_id IN (SELECT id FROM _cancellations);

-- ---------------------------------------------------------------------
-- 1) Runtime / con của plan (nếu live đã tạo plan sau backup)
-- ---------------------------------------------------------------------
DELETE FROM public.attendance_records
WHERE session_id IN (
  SELECT id FROM public.attendance_sessions
  WHERE tour_id IN (SELECT id FROM _plans)
     OR operation_checkpoint_id IN (
       SELECT id FROM public.operation_checkpoints
       WHERE operation_plan_id IN (SELECT id FROM _plans)
     )
     OR operation_vehicle_id IN (
       SELECT id FROM public.operation_vehicles
       WHERE operation_plan_id IN (SELECT id FROM _plans)
     )
)
   OR checkpoint_id IN (
     SELECT id FROM public.operation_checkpoints
     WHERE operation_plan_id IN (SELECT id FROM _plans)
   )
   OR student_id IN (
     SELECT id FROM public.booking_roster_students
     WHERE operation_plan_id IN (SELECT id FROM _plans)
   );

DELETE FROM public.attendance_sessions
WHERE tour_id IN (SELECT id FROM _plans)
   OR operation_checkpoint_id IN (
     SELECT id FROM public.operation_checkpoints
     WHERE operation_plan_id IN (SELECT id FROM _plans)
   )
   OR operation_vehicle_id IN (
     SELECT id FROM public.operation_vehicles
     WHERE operation_plan_id IN (SELECT id FROM _plans)
   )
   OR operation_plan_item_id IN (
     SELECT id FROM public.operation_plan_items
     WHERE operation_plan_id IN (SELECT id FROM _plans)
   );

DELETE FROM public.media_face_matches
WHERE media_id IN (
  SELECT id FROM public.tour_media
  WHERE tour_id IN (SELECT id FROM _plans)
     OR operation_vehicle_id IN (
       SELECT id FROM public.operation_vehicles
       WHERE operation_plan_id IN (SELECT id FROM _plans)
     )
     OR checkpoint_id IN (
       SELECT id FROM public.operation_checkpoints
       WHERE operation_plan_id IN (SELECT id FROM _plans)
     )
)
   OR student_id IN (
     SELECT id FROM public.booking_roster_students
     WHERE operation_plan_id IN (SELECT id FROM _plans)
   );

DELETE FROM public.operation_checkpoint_events
WHERE checkpoint_id IN (
    SELECT id FROM public.operation_checkpoints
    WHERE operation_plan_id IN (SELECT id FROM _plans)
  )
   OR journey_id IN (
     SELECT id FROM public.vehicle_journeys
     WHERE operation_plan_id IN (SELECT id FROM _plans)
   )
   OR telemetry_event_id IN (
     SELECT id FROM public.telemetry_events
     WHERE operation_plan_id IN (SELECT id FROM _plans)
   );

DELETE FROM public.tour_media
WHERE tour_id IN (SELECT id FROM _plans)
   OR operation_vehicle_id IN (
     SELECT id FROM public.operation_vehicles
     WHERE operation_plan_id IN (SELECT id FROM _plans)
   )
   OR checkpoint_id IN (
     SELECT id FROM public.operation_checkpoints
     WHERE operation_plan_id IN (SELECT id FROM _plans)
   );

DELETE FROM public.tracking_alerts
WHERE operation_plan_id IN (SELECT id FROM _plans);

DELETE FROM public.telemetry_events
WHERE operation_plan_id IN (SELECT id FROM _plans)
   OR operation_vehicle_id IN (
     SELECT id FROM public.operation_vehicles
     WHERE operation_plan_id IN (SELECT id FROM _plans)
   );

DELETE FROM public.vehicle_journeys
WHERE operation_plan_id IN (SELECT id FROM _plans);

DELETE FROM public.incident_reports
WHERE operation_plan_id IN (SELECT id FROM _plans)
   OR tour_id IN (SELECT id FROM _plans)
   OR tour_id IN (SELECT booking_id FROM _target)
   OR last_checkpoint_id IN (
     SELECT id FROM public.operation_checkpoints
     WHERE operation_plan_id IN (SELECT id FROM _plans)
   );

-- ---------------------------------------------------------------------
-- 2) Face / livestream / transactions (có thể chưa có trên DB)
-- ---------------------------------------------------------------------
DO $$
DECLARE
  v_booking uuid := '214de062-20b2-44fc-b02d-0e9713b88473';
BEGIN
  IF to_regclass('public.face_enrollment_capture') IS NOT NULL THEN
    EXECUTE $q$
      DELETE FROM public.face_enrollment_capture
      WHERE roster_student_id IN (
        SELECT s.id FROM public.booking_roster_students s
        JOIN public.operation_plans p ON p.id = s.operation_plan_id
        WHERE p.booking_id = $1
      )
    $q$ USING v_booking;
  END IF;

  IF to_regclass('public.face_sample_submissions') IS NOT NULL THEN
    EXECUTE $q$
      DELETE FROM public.face_sample_submissions
      WHERE student_id IN (
        SELECT s.id FROM public.booking_roster_students s
        JOIN public.operation_plans p ON p.id = s.operation_plan_id
        WHERE p.booking_id = $1
      )
    $q$ USING v_booking;
  END IF;

  IF to_regclass('public.livestream_session_audiences') IS NOT NULL THEN
    EXECUTE $q$
      DELETE FROM public.livestream_session_audiences
      WHERE operation_vehicle_id IN (
        SELECT v.id FROM public.operation_vehicles v
        JOIN public.operation_plans p ON p.id = v.operation_plan_id
        WHERE p.booking_id = $1
      )
         OR session_id IN (
           SELECT ls.id FROM public.livestream_sessions ls
           WHERE ls.tour_id IN (
             SELECT id FROM public.operation_plans WHERE booking_id = $1
           )
         )
    $q$ USING v_booking;
  END IF;

  IF to_regclass('public.livestream_sessions') IS NOT NULL THEN
    EXECUTE $q$
      DELETE FROM public.livestream_sessions
      WHERE tour_id IN (SELECT id FROM public.operation_plans WHERE booking_id = $1)
         OR operation_vehicle_id IN (
           SELECT v.id FROM public.operation_vehicles v
           JOIN public.operation_plans p ON p.id = v.operation_plan_id
           WHERE p.booking_id = $1
         )
    $q$ USING v_booking;
  END IF;

  IF to_regclass('public.transactions') IS NOT NULL THEN
    EXECUTE $q$
      DELETE FROM public.transactions
      WHERE contract_id IN (
        SELECT c.id FROM public.contracts c
        JOIN public.booking_versions bv ON bv.id = c.booking_version_id
        WHERE bv.booking_id = $1
      )
    $q$ USING v_booking;
  END IF;
END $$;

DELETE FROM public.face_embedding
WHERE roster_student_id IN (
  SELECT id FROM public.booking_roster_students
  WHERE operation_plan_id IN (SELECT id FROM _plans)
);

DELETE FROM public.roster_student_medical
WHERE roster_student_id IN (
  SELECT id FROM public.booking_roster_students
  WHERE operation_plan_id IN (SELECT id FROM _plans)
);

-- ---------------------------------------------------------------------
-- 3) Consent, grant, roster
-- ---------------------------------------------------------------------
DELETE FROM public.parent_invitations
WHERE operation_plan_id IN (SELECT id FROM _plans);

DELETE FROM public.trip_field_grants
WHERE operation_plan_id IN (SELECT id FROM _plans);

DELETE FROM public.parent_links
WHERE operation_plan_id IN (SELECT id FROM _plans);

DELETE FROM public.authorization_records
WHERE operation_plan_id IN (SELECT id FROM _plans);

DELETE FROM public.booking_roster_accompanying
WHERE operation_plan_id IN (SELECT id FROM _plans);

DELETE FROM public.operation_vehicle_rosters
WHERE operation_plan_id IN (SELECT id FROM _plans);

DELETE FROM public.booking_roster_students
WHERE operation_plan_id IN (SELECT id FROM _plans);

-- ---------------------------------------------------------------------
-- 4) Plan graph / settlement / cancellation / roster import
-- ---------------------------------------------------------------------
DELETE FROM public.operation_plan_items
WHERE operation_plan_id IN (SELECT id FROM _plans);

DELETE FROM public.operation_checkpoints
WHERE operation_plan_id IN (SELECT id FROM _plans);

DELETE FROM public.operation_vehicles
WHERE operation_plan_id IN (SELECT id FROM _plans);

DELETE FROM public.tour_closing_checklists
WHERE operation_plan_id IN (SELECT id FROM _plans);

DELETE FROM public.tour_settlements
WHERE operation_plan_id IN (SELECT id FROM _plans)
   OR booking_id IN (SELECT booking_id FROM _target)
   OR contract_id IN (SELECT id FROM _contracts);

DELETE FROM public.tour_cancellations
WHERE id IN (SELECT id FROM _cancellations);

DELETE FROM public.roster_import_batches
WHERE booking_id IN (SELECT booking_id FROM _target);

DELETE FROM public.operation_plans
WHERE id IN (SELECT id FROM _plans);

-- ---------------------------------------------------------------------
-- 5) Thông báo / audit / transfer
-- ---------------------------------------------------------------------
DELETE FROM public.notification_recipients
WHERE notification_id IN (
  SELECT id FROM public.notifications
  WHERE reference_id IN (SELECT booking_id FROM _target)
     OR reference_id IN (SELECT id FROM _versions)
     OR reference_id IN (SELECT id FROM _contracts)
     OR reference_id IN (SELECT id FROM _plans)
     OR reference_id IN (SELECT id FROM _cancellations)
     OR (payload->>'bookingId') = (SELECT booking_id::text FROM _target)
);

DELETE FROM public.notifications
WHERE reference_id IN (SELECT booking_id FROM _target)
   OR reference_id IN (SELECT id FROM _versions)
   OR reference_id IN (SELECT id FROM _contracts)
   OR reference_id IN (SELECT id FROM _plans)
   OR reference_id IN (SELECT id FROM _cancellations)
   OR (payload->>'bookingId') = (SELECT booking_id::text FROM _target);

DELETE FROM public.audit_logs
WHERE target_id IN (SELECT booking_id FROM _target)
   OR target_id IN (SELECT id FROM _versions)
   OR target_id IN (SELECT id FROM _contracts)
   OR target_id IN (SELECT id FROM _plans)
   OR target_id IN (SELECT id FROM _cancellations);

DELETE FROM public.booking_transfer_histories
WHERE booking_id IN (SELECT booking_id FROM _target);

-- ---------------------------------------------------------------------
-- 6) Hợp đồng / version / booking
-- ---------------------------------------------------------------------
DELETE FROM public.contracts
WHERE id IN (SELECT id FROM _contracts);

DELETE FROM public.booking_versions
WHERE id IN (SELECT id FROM _versions);

DELETE FROM public.bookings
WHERE id IN (SELECT booking_id FROM _target);

COMMIT;

-- Verify: tất cả phải = 0
SELECT 'bookings' AS tbl, count(*) AS remaining
FROM public.bookings
WHERE id = '214de062-20b2-44fc-b02d-0e9713b88473'
UNION ALL
SELECT 'booking_versions', count(*)
FROM public.booking_versions
WHERE booking_id = '214de062-20b2-44fc-b02d-0e9713b88473'
UNION ALL
SELECT 'operation_plans', count(*)
FROM public.operation_plans
WHERE booking_id = '214de062-20b2-44fc-b02d-0e9713b88473'
UNION ALL
SELECT 'tour_cancellations', count(*)
FROM public.tour_cancellations
WHERE booking_id = '214de062-20b2-44fc-b02d-0e9713b88473'
UNION ALL
SELECT 'booking_transfer_histories', count(*)
FROM public.booking_transfer_histories
WHERE booking_id = '214de062-20b2-44fc-b02d-0e9713b88473'
UNION ALL
SELECT 'notifications', count(*)
FROM public.notifications
WHERE reference_id = '214de062-20b2-44fc-b02d-0e9713b88473'
   OR payload->>'bookingId' = '214de062-20b2-44fc-b02d-0e9713b88473'
UNION ALL
SELECT 'audit_logs', count(*)
FROM public.audit_logs
WHERE target_id = '214de062-20b2-44fc-b02d-0e9713b88473';
