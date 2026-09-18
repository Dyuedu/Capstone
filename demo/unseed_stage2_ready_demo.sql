-- =====================================================================
-- VentourKids - UNSEED Stage 2 Demo
-- =====================================================================
-- Xóa toàn bộ dữ liệu do demo/seed_stage2_ready_demo.sql tạo ra.
-- Chạy thủ công trên Supabase SQL Editor (một lần, trong transaction).
--
-- Phạm vi:
--   - Namespace ID: d2e50000-0000-4000-8000-xxxxxxxxxxxx
--   - Booking:          d2e50000-0000-4000-8000-000000000001
--   - Booking version:  d2e50000-0000-4000-8000-000000000002
--   - Contract:         d2e50000-0000-4000-8000-000000000003
--   - Operation plan:   d2e50000-0000-4000-8000-000000000004
--
-- Không xóa:
--   account, school, tour package, role — seed chỉ tái sử dụng dữ liệu sẵn có.
--
-- An toàn:
--   Chỉ đụng row thuộc namespace d2e5... hoặc FK trỏ tới booking/plan demo.
--   Bảng tùy chọn (face_enrollment_capture, ...) được skip nếu chưa tồn tại.
-- =====================================================================

BEGIN;

-- Preview trước khi xóa (chạy riêng nếu muốn xem; trong BEGIN vẫn in ra)
SELECT 'operation_plans' AS tbl, count(*) AS n
FROM public.operation_plans
WHERE id = 'd2e50000-0000-4000-8000-000000000004'
UNION ALL
SELECT 'bookings', count(*)
FROM public.bookings
WHERE id = 'd2e50000-0000-4000-8000-000000000001'
UNION ALL
SELECT 'booking_roster_students', count(*)
FROM public.booking_roster_students
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
UNION ALL
SELECT 'namespace_ids', count(*)
FROM (
  SELECT id FROM public.operation_plans WHERE id::text LIKE 'd2e50000-0000-4000-8000-%'
  UNION ALL
  SELECT id FROM public.bookings WHERE id::text LIKE 'd2e50000-0000-4000-8000-%'
) s;

-- ---------------------------------------------------------------------
-- 1) Runtime / con của plan (điểm danh, media, GPS, sự cố)
-- ---------------------------------------------------------------------
DELETE FROM public.attendance_records
WHERE session_id IN (
  SELECT id FROM public.attendance_sessions
  WHERE tour_id = 'd2e50000-0000-4000-8000-000000000004'
)
   OR checkpoint_id IN (
     SELECT id FROM public.operation_checkpoints
     WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   )
   OR student_id IN (
     SELECT id FROM public.booking_roster_students
     WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
        OR id::text LIKE 'd2e50000-0000-4000-8000-%'
   );

DELETE FROM public.attendance_sessions
WHERE tour_id = 'd2e50000-0000-4000-8000-000000000004'
   OR operation_checkpoint_id IN (
     SELECT id FROM public.operation_checkpoints
     WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   )
   OR operation_vehicle_id IN (
     SELECT id FROM public.operation_vehicles
     WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   )
   OR operation_plan_item_id IN (
     SELECT id FROM public.operation_plan_items
     WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   );

DELETE FROM public.media_face_matches
WHERE media_id IN (
  SELECT id FROM public.tour_media
  WHERE tour_id = 'd2e50000-0000-4000-8000-000000000004'
     OR operation_vehicle_id IN (
       SELECT id FROM public.operation_vehicles
       WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
     )
     OR checkpoint_id IN (
       SELECT id FROM public.operation_checkpoints
       WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
     )
)
   OR student_id IN (
     SELECT id FROM public.booking_roster_students
     WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   );

DELETE FROM public.operation_checkpoint_events
WHERE checkpoint_id IN (
    SELECT id FROM public.operation_checkpoints
    WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
  )
   OR journey_id IN (
     SELECT id FROM public.vehicle_journeys
     WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   )
   OR telemetry_event_id IN (
     SELECT id FROM public.telemetry_events
     WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   );

DELETE FROM public.tour_media
WHERE tour_id = 'd2e50000-0000-4000-8000-000000000004'
   OR operation_vehicle_id IN (
     SELECT id FROM public.operation_vehicles
     WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   )
   OR checkpoint_id IN (
     SELECT id FROM public.operation_checkpoints
     WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   );

DELETE FROM public.tracking_alerts
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004';

DELETE FROM public.telemetry_events
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   OR operation_vehicle_id IN (
     SELECT id FROM public.operation_vehicles
     WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   );

DELETE FROM public.vehicle_journeys
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004';

DELETE FROM public.incident_reports
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   OR tour_id IN (
     'd2e50000-0000-4000-8000-000000000004',
     'd2e50000-0000-4000-8000-000000000001'
   )
   OR last_checkpoint_id IN (
     SELECT id FROM public.operation_checkpoints
     WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   );

-- ---------------------------------------------------------------------
-- 2) Face / retention (bảng có thể chưa có trên prod)
-- ---------------------------------------------------------------------
DO $$
BEGIN
  IF to_regclass('public.face_enrollment_capture') IS NOT NULL THEN
    DELETE FROM public.face_enrollment_capture
    WHERE roster_student_id IN (
      SELECT id FROM public.booking_roster_students
      WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
         OR id::text LIKE 'd2e50000-0000-4000-8000-%'
    );
  END IF;

  IF to_regclass('public.face_sample_submissions') IS NOT NULL THEN
    DELETE FROM public.face_sample_submissions
    WHERE student_id IN (
      SELECT id FROM public.booking_roster_students
      WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
         OR id::text LIKE 'd2e50000-0000-4000-8000-%'
    );
  END IF;
END $$;

DELETE FROM public.face_embedding
WHERE roster_student_id IN (
  SELECT id FROM public.booking_roster_students
  WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
     OR id::text LIKE 'd2e50000-0000-4000-8000-%'
);

DELETE FROM public.roster_student_medical
WHERE roster_student_id IN (
  SELECT id FROM public.booking_roster_students
  WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
     OR id::text LIKE 'd2e50000-0000-4000-8000-%'
);

-- ---------------------------------------------------------------------
-- 3) Consent, grant, roster
-- ---------------------------------------------------------------------
DELETE FROM public.parent_invitations
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004';

DELETE FROM public.trip_field_grants
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   OR id::text LIKE 'd2e50000-0000-4000-8000-%';

DELETE FROM public.parent_links
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   OR id::text LIKE 'd2e50000-0000-4000-8000-%';

DELETE FROM public.authorization_records
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   OR id::text LIKE 'd2e50000-0000-4000-8000-%';

DELETE FROM public.booking_roster_accompanying
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   OR id::text LIKE 'd2e50000-0000-4000-8000-%';

DELETE FROM public.operation_vehicle_rosters
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   OR id::text LIKE 'd2e50000-0000-4000-8000-%';

DELETE FROM public.booking_roster_students
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   OR id::text LIKE 'd2e50000-0000-4000-8000-%';

-- ---------------------------------------------------------------------
-- 4) Plan graph (item, checkpoint, xe)
-- ---------------------------------------------------------------------
DELETE FROM public.operation_plan_items
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   OR id::text LIKE 'd2e50000-0000-4000-8000-%';

DELETE FROM public.operation_checkpoints
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   OR id::text LIKE 'd2e50000-0000-4000-8000-%';

DELETE FROM public.operation_vehicles
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   OR id::text LIKE 'd2e50000-0000-4000-8000-%';

DELETE FROM public.tour_closing_checklists
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004';

DELETE FROM public.tour_settlements
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   OR booking_id = 'd2e50000-0000-4000-8000-000000000001'
   OR contract_id = 'd2e50000-0000-4000-8000-000000000003';

DELETE FROM public.tour_cancellations
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   OR booking_id = 'd2e50000-0000-4000-8000-000000000001'
   OR contract_id = 'd2e50000-0000-4000-8000-000000000003';

DELETE FROM public.roster_import_batches
WHERE id = 'd2e50000-0000-4000-8000-000000000006'
   OR booking_id = 'd2e50000-0000-4000-8000-000000000001';

DELETE FROM public.operation_plans
WHERE id = 'd2e50000-0000-4000-8000-000000000004'
   OR booking_id = 'd2e50000-0000-4000-8000-000000000001';

-- ---------------------------------------------------------------------
-- 5) Booking / hợp đồng / thông báo phát sinh khi demo
--     Các bảng này không nằm trong seed gốc và có thể chưa có trên DB.
-- ---------------------------------------------------------------------
DO $$
BEGIN
  IF to_regclass('public.transactions') IS NOT NULL THEN
    DELETE FROM public.transactions
    WHERE contract_id = 'd2e50000-0000-4000-8000-000000000003';
  END IF;

  IF to_regclass('public.booking_transfer_histories') IS NOT NULL THEN
    DELETE FROM public.booking_transfer_histories
    WHERE booking_id = 'd2e50000-0000-4000-8000-000000000001';
  END IF;

  IF to_regclass('public.notification_recipients') IS NOT NULL
     AND to_regclass('public.notifications') IS NOT NULL THEN
    DELETE FROM public.notification_recipients
    WHERE notification_id IN (
      SELECT id FROM public.notifications
      WHERE reference_id IN (
        'd2e50000-0000-4000-8000-000000000001',
        'd2e50000-0000-4000-8000-000000000002',
        'd2e50000-0000-4000-8000-000000000003',
        'd2e50000-0000-4000-8000-000000000004'
      )
    );
  END IF;

  IF to_regclass('public.notifications') IS NOT NULL THEN
    DELETE FROM public.notifications
    WHERE reference_id IN (
      'd2e50000-0000-4000-8000-000000000001',
      'd2e50000-0000-4000-8000-000000000002',
      'd2e50000-0000-4000-8000-000000000003',
      'd2e50000-0000-4000-8000-000000000004'
    );
  END IF;

  IF to_regclass('public.audit_logs') IS NOT NULL THEN
    DELETE FROM public.audit_logs
    WHERE target_id IN (
      'd2e50000-0000-4000-8000-000000000001',
      'd2e50000-0000-4000-8000-000000000002',
      'd2e50000-0000-4000-8000-000000000003',
      'd2e50000-0000-4000-8000-000000000004'
    )
       OR target_id::text LIKE 'd2e50000-0000-4000-8000-%';
  END IF;
END $$;

DELETE FROM public.contracts
WHERE id = 'd2e50000-0000-4000-8000-000000000003'
   OR booking_version_id IN (
     SELECT id FROM public.booking_versions
     WHERE booking_id = 'd2e50000-0000-4000-8000-000000000001'
        OR id = 'd2e50000-0000-4000-8000-000000000002'
   );

DELETE FROM public.booking_versions
WHERE id = 'd2e50000-0000-4000-8000-000000000002'
   OR booking_id = 'd2e50000-0000-4000-8000-000000000001';

DELETE FROM public.bookings
WHERE id = 'd2e50000-0000-4000-8000-000000000001';

COMMIT;

-- Verify: tất cả phải = 0
SELECT 'operation_plans' AS tbl, count(*) AS remaining
FROM public.operation_plans
WHERE id = 'd2e50000-0000-4000-8000-000000000004'
UNION ALL
SELECT 'bookings', count(*)
FROM public.bookings
WHERE id = 'd2e50000-0000-4000-8000-000000000001'
UNION ALL
SELECT 'booking_versions', count(*)
FROM public.booking_versions
WHERE id = 'd2e50000-0000-4000-8000-000000000002'
UNION ALL
SELECT 'contracts', count(*)
FROM public.contracts
WHERE id = 'd2e50000-0000-4000-8000-000000000003'
UNION ALL
SELECT 'namespace_any', count(*)
FROM (
  SELECT id FROM public.operation_plans WHERE id::text LIKE 'd2e50000-0000-4000-8000-%'
  UNION ALL
  SELECT id FROM public.bookings WHERE id::text LIKE 'd2e50000-0000-4000-8000-%'
  UNION ALL
  SELECT id FROM public.booking_roster_students WHERE id::text LIKE 'd2e50000-0000-4000-8000-%'
) s;
