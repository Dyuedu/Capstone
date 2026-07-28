-- =============================================================================
-- Xóa toàn bộ booking mock/test và dữ liệu liên quan, chỉ giữ lại 1 booking.
--
--   Booking được giữ: 307b810c-a164-4161-870d-2557b657961b
--
-- Chạy:
--   psql "$POSTGRES_URL" -v ON_ERROR_STOP=1 -f scripts/cleanup_mock_bookings.sql
--
-- Toàn bộ nằm trong 1 transaction: lỗi ở bất kỳ bước nào sẽ rollback sạch.
-- Muốn xem trước số dòng bị xóa mà không commit, đổi COMMIT ở cuối thành ROLLBACK.
--
-- KHÔNG đụng tới: accounts, user_profiles, roles, schools, vehicles, gps_devices,
-- destinations, activity_templates, tour_packages, contract_templates,
-- document_metadata, blog_posts, ai_* (master data + tài khoản đăng nhập).
-- =============================================================================

BEGIN;

-- -----------------------------------------------------------------------------
-- 0. Tập ID cần xóa (đóng bao theo quan hệ khóa ngoại)
-- -----------------------------------------------------------------------------
CREATE TEMP TABLE keep_booking (id uuid PRIMARY KEY) ON COMMIT DROP;
INSERT INTO keep_booking (id) VALUES ('307b810c-a164-4161-870d-2557b657961b');

-- Dừng ngay nếu booking cần giữ không tồn tại (tránh xóa nhầm sạch bảng).
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM public.bookings b JOIN keep_booking k ON k.id = b.id) THEN
        RAISE EXCEPTION 'Booking cần giữ % không tồn tại — hủy toàn bộ thao tác xóa.',
            (SELECT id FROM keep_booking);
    END IF;
END $$;

CREATE TEMP TABLE dead_bookings ON COMMIT DROP AS
SELECT b.id FROM public.bookings b
WHERE b.id NOT IN (SELECT id FROM keep_booking);

CREATE TEMP TABLE dead_plans ON COMMIT DROP AS
SELECT p.id FROM public.operation_plans p
WHERE p.booking_id IN (SELECT id FROM dead_bookings);

CREATE TEMP TABLE dead_versions ON COMMIT DROP AS
SELECT v.id FROM public.booking_versions v
WHERE v.booking_id IN (SELECT id FROM dead_bookings);

CREATE TEMP TABLE dead_contracts ON COMMIT DROP AS
SELECT c.id FROM public.contracts c
WHERE c.booking_version_id IN (SELECT id FROM dead_versions);

CREATE TEMP TABLE dead_batches ON COMMIT DROP AS
SELECT rb.id FROM public.roster_import_batches rb
WHERE rb.booking_id IN (SELECT id FROM dead_bookings);

CREATE TEMP TABLE dead_checkpoints ON COMMIT DROP AS
SELECT cp.id FROM public.operation_checkpoints cp
WHERE cp.operation_plan_id IN (SELECT id FROM dead_plans);

CREATE TEMP TABLE dead_vehicles ON COMMIT DROP AS
SELECT ov.id FROM public.operation_vehicles ov
WHERE ov.operation_plan_id IN (SELECT id FROM dead_plans);

CREATE TEMP TABLE dead_students ON COMMIT DROP AS
SELECT s.id FROM public.booking_roster_students s
WHERE s.operation_plan_id IN (SELECT id FROM dead_plans)
   OR s.import_batch_id IN (SELECT id FROM dead_batches);

CREATE TEMP TABLE dead_accompanying ON COMMIT DROP AS
SELECT a.id FROM public.booking_roster_accompanying a
WHERE a.operation_plan_id IN (SELECT id FROM dead_plans)
   OR a.import_batch_id IN (SELECT id FROM dead_batches);

CREATE TEMP TABLE dead_journeys ON COMMIT DROP AS
SELECT j.id FROM public.vehicle_journeys j
WHERE j.operation_plan_id IN (SELECT id FROM dead_plans)
   OR j.operation_vehicle_id IN (SELECT id FROM dead_vehicles);

CREATE TEMP TABLE dead_assignments ON COMMIT DROP AS
SELECT ta.id FROM public.tracker_assignments ta
WHERE ta.operation_plan_id IN (SELECT id FROM dead_plans)
   OR ta.operation_vehicle_id IN (SELECT id FROM dead_vehicles)
   OR ta.roster_student_id IN (SELECT id FROM dead_students);

CREATE TEMP TABLE dead_telemetry ON COMMIT DROP AS
SELECT te.id FROM public.telemetry_events te
WHERE te.assignment_id IN (SELECT id FROM dead_assignments);

CREATE TEMP TABLE dead_attendance_sessions ON COMMIT DROP AS
SELECT s.id FROM public.attendance_sessions s
WHERE s.tour_id IN (SELECT id FROM dead_bookings)
   OR s.operation_checkpoint_id IN (SELECT id FROM dead_checkpoints)
   OR s.operation_vehicle_id IN (SELECT id FROM dead_vehicles);

CREATE TEMP TABLE dead_livestreams ON COMMIT DROP AS
SELECT ls.id FROM public.livestream_sessions ls
WHERE ls.tour_id IN (SELECT id FROM dead_bookings)
   OR ls.operation_vehicle_id IN (SELECT id FROM dead_vehicles)
   OR ls.checkpoint_id IN (SELECT id FROM dead_checkpoints);

CREATE TEMP TABLE dead_invitations ON COMMIT DROP AS
SELECT pi.id FROM public.parent_invitations pi
WHERE pi.operation_plan_id IN (SELECT id FROM dead_plans);

-- -----------------------------------------------------------------------------
-- 1. Lá sâu nhất: điểm danh, livestream, sự kiện checkpoint, telemetry, cảnh báo
-- -----------------------------------------------------------------------------
DELETE FROM public.attendance_records
WHERE session_id IN (SELECT id FROM dead_attendance_sessions)
   OR checkpoint_id IN (SELECT id FROM dead_checkpoints);

DELETE FROM public.livestream_session_audiences
WHERE session_id IN (SELECT id FROM dead_livestreams)
   OR operation_vehicle_id IN (SELECT id FROM dead_vehicles);

-- Phải xóa trước telemetry_events (FK telemetry_event_id) và vehicle_journeys.
DELETE FROM public.operation_checkpoint_events
WHERE checkpoint_id IN (SELECT id FROM dead_checkpoints)
   OR journey_id IN (SELECT id FROM dead_journeys)
   OR telemetry_event_id IN (SELECT id FROM dead_telemetry);

DELETE FROM public.telemetry_events
WHERE id IN (SELECT id FROM dead_telemetry);

DELETE FROM public.tracking_alerts
WHERE operation_plan_id IN (SELECT id FROM dead_plans)
   OR assignment_id IN (SELECT id FROM dead_assignments);

DELETE FROM public.face_embedding
WHERE roster_student_id IN (SELECT id FROM dead_students);

-- -----------------------------------------------------------------------------
-- 2. Phân công / quyền truy cập gắn với plan, xe, học sinh
-- -----------------------------------------------------------------------------
DELETE FROM public.operation_vehicle_rosters
WHERE operation_plan_id IN (SELECT id FROM dead_plans)
   OR operation_vehicle_id IN (SELECT id FROM dead_vehicles)
   OR roster_student_id IN (SELECT id FROM dead_students);

DELETE FROM public.trip_field_grants
WHERE operation_plan_id IN (SELECT id FROM dead_plans)
   OR accompanying_id IN (SELECT id FROM dead_accompanying)
   OR operation_vehicle_id IN (SELECT id FROM dead_vehicles)
   OR invitation_id IN (SELECT id FROM dead_invitations);

-- parent_links.roster_student_id / operation_plan_id không có FK → phải dọn tay.
DELETE FROM public.parent_links
WHERE operation_plan_id IN (SELECT id FROM dead_plans)
   OR roster_student_id IN (SELECT id FROM dead_students)
   OR roster_accompanying_id IN (SELECT id FROM dead_accompanying);

DELETE FROM public.parent_invitations
WHERE id IN (SELECT id FROM dead_invitations);

DELETE FROM public.tracker_assignments
WHERE id IN (SELECT id FROM dead_assignments);

DELETE FROM public.vehicle_journeys
WHERE id IN (SELECT id FROM dead_journeys);

DELETE FROM public.attendance_sessions
WHERE id IN (SELECT id FROM dead_attendance_sessions);

DELETE FROM public.livestream_sessions
WHERE id IN (SELECT id FROM dead_livestreams);

DELETE FROM public.tour_media
WHERE tour_id IN (SELECT id FROM dead_bookings)
   OR checkpoint_id IN (SELECT id FROM dead_checkpoints)
   OR operation_vehicle_id IN (SELECT id FROM dead_vehicles);

DELETE FROM public.incident_reports
WHERE tour_id IN (SELECT id FROM dead_bookings)
   OR operation_plan_id IN (SELECT id FROM dead_plans)
   OR last_checkpoint_id IN (SELECT id FROM dead_checkpoints);

-- -----------------------------------------------------------------------------
-- 3. Roster (học sinh / người đi kèm) và lô import
-- -----------------------------------------------------------------------------
DELETE FROM public.booking_roster_accompanying
WHERE id IN (SELECT id FROM dead_accompanying);

DELETE FROM public.booking_roster_students
WHERE id IN (SELECT id FROM dead_students);

-- -----------------------------------------------------------------------------
-- 4. Kế hoạch vận hành
-- -----------------------------------------------------------------------------
DELETE FROM public.operation_checkpoints
WHERE id IN (SELECT id FROM dead_checkpoints);

DELETE FROM public.operation_vehicles
WHERE id IN (SELECT id FROM dead_vehicles);

DELETE FROM public.operation_plans
WHERE id IN (SELECT id FROM dead_plans);

DELETE FROM public.roster_import_batches
WHERE id IN (SELECT id FROM dead_batches);

-- -----------------------------------------------------------------------------
-- 5. Hợp đồng, giao dịch, phiên bản đề xuất
-- -----------------------------------------------------------------------------
DELETE FROM public.transactions
WHERE contract_id IN (SELECT id FROM dead_contracts);

DELETE FROM public.contracts
WHERE id IN (SELECT id FROM dead_contracts);

DELETE FROM public.booking_versions
WHERE id IN (SELECT id FROM dead_versions);

-- -----------------------------------------------------------------------------
-- 6. Thông báo / audit trỏ tới dữ liệu đã xóa (reference_id, target_id lỏng, không FK)
-- -----------------------------------------------------------------------------
DELETE FROM public.notifications
WHERE reference_id IN (
        SELECT id FROM dead_bookings
        UNION ALL SELECT id FROM dead_plans
        UNION ALL SELECT id FROM dead_versions
        UNION ALL SELECT id FROM dead_contracts
        UNION ALL SELECT id FROM dead_batches
        UNION ALL SELECT id FROM dead_invitations);

DELETE FROM public.audit_logs
WHERE target_id IN (
        SELECT id FROM dead_bookings
        UNION ALL SELECT id FROM dead_plans
        UNION ALL SELECT id FROM dead_versions
        UNION ALL SELECT id FROM dead_contracts
        UNION ALL SELECT id FROM dead_batches);

-- -----------------------------------------------------------------------------
-- 7. Booking
-- -----------------------------------------------------------------------------
DELETE FROM public.bookings
WHERE id IN (SELECT id FROM dead_bookings);

-- -----------------------------------------------------------------------------
-- 8. Rác mock treo lơ lửng có sẵn trong dump: livestream/tour_media/incident trỏ
--    tới booking không còn tồn tại. Các FK này khai báo NOT VALID nên Postgres
--    không chặn, dữ liệu vẫn hiện trên trang Livestream/Replay.
--    Bỏ khối này nếu muốn giữ nguyên các bản ghi treo.
-- -----------------------------------------------------------------------------
DELETE FROM public.livestream_session_audiences
WHERE session_id IN (
        SELECT ls.id FROM public.livestream_sessions ls
        WHERE NOT EXISTS (SELECT 1 FROM public.bookings b WHERE b.id = ls.tour_id));

DELETE FROM public.livestream_sessions ls
WHERE NOT EXISTS (SELECT 1 FROM public.bookings b WHERE b.id = ls.tour_id);

DELETE FROM public.tour_media m
WHERE NOT EXISTS (SELECT 1 FROM public.bookings b WHERE b.id = m.tour_id);

DELETE FROM public.incident_reports i
WHERE NOT EXISTS (SELECT 1 FROM public.bookings b WHERE b.id = i.tour_id);

DELETE FROM public.attendance_records ar
WHERE NOT EXISTS (SELECT 1 FROM public.attendance_sessions s WHERE s.id = ar.session_id);

DELETE FROM public.attendance_sessions s
WHERE NOT EXISTS (SELECT 1 FROM public.bookings b WHERE b.id = s.tour_id);

DELETE FROM public.face_embedding fe
WHERE NOT EXISTS (SELECT 1 FROM public.booking_roster_students s WHERE s.id = fe.roster_student_id);

-- -----------------------------------------------------------------------------
-- 9. Kiểm tra kết quả
-- -----------------------------------------------------------------------------
SELECT 'bookings'                     AS table_name, count(*) FROM public.bookings
UNION ALL SELECT 'booking_versions',            count(*) FROM public.booking_versions
UNION ALL SELECT 'contracts',                   count(*) FROM public.contracts
UNION ALL SELECT 'transactions',                count(*) FROM public.transactions
UNION ALL SELECT 'operation_plans',             count(*) FROM public.operation_plans
UNION ALL SELECT 'operation_checkpoints',       count(*) FROM public.operation_checkpoints
UNION ALL SELECT 'operation_vehicles',          count(*) FROM public.operation_vehicles
UNION ALL SELECT 'operation_vehicle_rosters',   count(*) FROM public.operation_vehicle_rosters
UNION ALL SELECT 'roster_import_batches',       count(*) FROM public.roster_import_batches
UNION ALL SELECT 'booking_roster_students',     count(*) FROM public.booking_roster_students
UNION ALL SELECT 'booking_roster_accompanying', count(*) FROM public.booking_roster_accompanying
UNION ALL SELECT 'vehicle_journeys',            count(*) FROM public.vehicle_journeys
UNION ALL SELECT 'operation_checkpoint_events', count(*) FROM public.operation_checkpoint_events
UNION ALL SELECT 'tracker_assignments',         count(*) FROM public.tracker_assignments
UNION ALL SELECT 'telemetry_events',            count(*) FROM public.telemetry_events
UNION ALL SELECT 'tracking_alerts',             count(*) FROM public.tracking_alerts
UNION ALL SELECT 'attendance_sessions',         count(*) FROM public.attendance_sessions
UNION ALL SELECT 'attendance_records',          count(*) FROM public.attendance_records
UNION ALL SELECT 'livestream_sessions',         count(*) FROM public.livestream_sessions
UNION ALL SELECT 'tour_media',                  count(*) FROM public.tour_media
UNION ALL SELECT 'incident_reports',            count(*) FROM public.incident_reports
UNION ALL SELECT 'parent_invitations',          count(*) FROM public.parent_invitations
UNION ALL SELECT 'parent_links',                count(*) FROM public.parent_links
UNION ALL SELECT 'trip_field_grants',           count(*) FROM public.trip_field_grants
ORDER BY table_name;

-- Đổi thành ROLLBACK; để chạy thử mà không ghi.
COMMIT;
