-- Xóa dữ liệu mock/test theo phạm vi nghiệp vụ, an toàn trong một transaction.
-- Chạy: psql "$POSTGRES_URL" -v ON_ERROR_STOP=1 -f scripts/cleanup_mock_test_data.sql
-- Tiêu chí: trường/package có name, code, email, description hoặc tags chứa mock/test.
-- Không xóa accounts, roles, danh mục điểm đến/hoạt động, xe registry hay tracker registry.

BEGIN;

ROLLBACK;

CREATE TEMP TABLE dead_schools ON
COMMIT
DROP AS
SELECT id
FROM public.schools
WHERE
    concat_ws(' ', name, school_code, email) ILIKE ANY (ARRAY['%mock%', '%test%']);

CREATE TEMP TABLE dead_packages ON
COMMIT
DROP AS
SELECT id
FROM public.tour_packages
WHERE
    concat_ws(
        ' ',
        name,
        description,
        tags::text
    ) ILIKE ANY (ARRAY['%mock%', '%test%']);

-- Một booking phải bị dọn nếu thuộc trường test/mock hoặc dùng tour package test/mock.
CREATE TEMP TABLE dead_bookings ON
COMMIT
DROP AS
SELECT b.id
FROM public.bookings b
WHERE
    b.school_id IN (
        SELECT id
        FROM dead_schools
    )
    OR b.tour_package_id IN (
        SELECT id
        FROM dead_packages
    );

CREATE TEMP TABLE dead_versions ON
COMMIT
DROP AS
SELECT id
FROM public.booking_versions
WHERE
    booking_id IN (
        SELECT id
        FROM dead_bookings
    );

CREATE TEMP TABLE dead_plans ON
COMMIT
DROP AS
SELECT id
FROM public.operation_plans
WHERE
    booking_id IN (
        SELECT id
        FROM dead_bookings
    );

CREATE TEMP TABLE dead_batches ON
COMMIT
DROP AS
SELECT id
FROM public.roster_import_batches
WHERE
    booking_id IN (
        SELECT id
        FROM dead_bookings
    );

CREATE TEMP TABLE dead_checkpoints ON
COMMIT
DROP AS
SELECT id
FROM public.operation_checkpoints
WHERE
    operation_plan_id IN (
        SELECT id
        FROM dead_plans
    );

CREATE TEMP TABLE dead_vehicles ON
COMMIT
DROP AS
SELECT id
FROM public.operation_vehicles
WHERE
    operation_plan_id IN (
        SELECT id
        FROM dead_plans
    );

CREATE TEMP TABLE dead_plan_items ON
COMMIT
DROP AS
SELECT id
FROM public.operation_plan_items
WHERE
    operation_plan_id IN (
        SELECT id
        FROM dead_plans
    );

CREATE TEMP TABLE dead_journeys ON
COMMIT
DROP AS
SELECT id
FROM public.vehicle_journeys
WHERE
    operation_plan_id IN (
        SELECT id
        FROM dead_plans
    )
    OR operation_vehicle_id IN (
        SELECT id
        FROM dead_vehicles
    );

CREATE TEMP TABLE dead_students ON
COMMIT
DROP AS
SELECT id
FROM public.booking_roster_students
WHERE
    school_id IN (
        SELECT id
        FROM dead_schools
    )
    OR operation_plan_id IN (
        SELECT id
        FROM dead_plans
    )
    OR import_batch_id IN (
        SELECT id
        FROM dead_batches
    );

CREATE TEMP TABLE dead_accompanying ON
COMMIT
DROP AS
SELECT id
FROM public.booking_roster_accompanying
WHERE
    school_id IN (
        SELECT id
        FROM dead_schools
    )
    OR operation_plan_id IN (
        SELECT id
        FROM dead_plans
    )
    OR import_batch_id IN (
        SELECT id
        FROM dead_batches
    );

CREATE TEMP TABLE dead_sessions ON
COMMIT
DROP AS
SELECT id
FROM public.attendance_sessions
WHERE
    school_id IN (
        SELECT id
        FROM dead_schools
    )
    OR tour_id IN (
        SELECT id
        FROM dead_bookings
    )
    OR operation_checkpoint_id IN (
        SELECT id
        FROM dead_checkpoints
    )
    OR operation_vehicle_id IN (
        SELECT id
        FROM dead_vehicles
    );

CREATE TEMP TABLE dead_livestreams ON
COMMIT
DROP AS
SELECT id
FROM public.livestream_sessions
WHERE
    tour_id IN (
        SELECT id
        FROM dead_bookings
    )
    OR operation_vehicle_id IN (
        SELECT id
        FROM dead_vehicles
    )
    OR checkpoint_id IN (
        SELECT id
        FROM dead_checkpoints
    );

CREATE TEMP TABLE dead_assignments ON
COMMIT
DROP AS
SELECT id
FROM public.tracker_assignments
WHERE
    operation_plan_id IN (
        SELECT id
        FROM dead_plans
    )
    OR operation_vehicle_id IN (
        SELECT id
        FROM dead_vehicles
    )
    OR roster_student_id IN (
        SELECT id
        FROM dead_students
    );

-- Dữ liệu sâu nhất / phụ thuộc roster, plan, xe và phiên điểm danh.
DELETE FROM public.attendance_records
WHERE
    session_id IN (
        SELECT id
        FROM dead_sessions
    )
    OR checkpoint_id IN (
        SELECT id
        FROM dead_checkpoints
    );

DELETE FROM public.livestream_session_audiences
WHERE
    session_id IN (
        SELECT id
        FROM dead_livestreams
    )
    OR operation_vehicle_id IN (
        SELECT id
        FROM dead_vehicles
    );

DELETE FROM public.operation_checkpoint_events
WHERE
    checkpoint_id IN (
        SELECT id
        FROM dead_checkpoints
    )
    OR journey_id IN (
        SELECT id
        FROM dead_journeys
    );

DELETE FROM public.tracking_alerts
WHERE
    operation_plan_id IN (
        SELECT id
        FROM dead_plans
    )
    OR assignment_id IN (
        SELECT id
        FROM dead_assignments
    );

DELETE FROM public.telemetry_events
WHERE
    assignment_id IN (
        SELECT id
        FROM dead_assignments
    );

DELETE FROM public.face_embedding
WHERE
    roster_student_id IN (
        SELECT id
        FROM dead_students
    );

DELETE FROM public.roster_student_medical
WHERE
    roster_student_id IN (
        SELECT id
        FROM dead_students
    );

DELETE FROM public.authorization_records
WHERE
    operation_plan_id IN (
        SELECT id
        FROM dead_plans
    )
    OR roster_student_id IN (
        SELECT id
        FROM dead_students
    );

DELETE FROM public.operation_vehicle_rosters
WHERE
    operation_plan_id IN (
        SELECT id
        FROM dead_plans
    )
    OR operation_vehicle_id IN (
        SELECT id
        FROM dead_vehicles
    )
    OR roster_student_id IN (
        SELECT id
        FROM dead_students
    );

DELETE FROM public.trip_field_grants
WHERE
    operation_plan_id IN (
        SELECT id
        FROM dead_plans
    )
    OR accompanying_id IN (
        SELECT id
        FROM dead_accompanying
    )
    OR operation_vehicle_id IN (
        SELECT id
        FROM dead_vehicles
    );

DELETE FROM public.parent_links
WHERE
    operation_plan_id IN (
        SELECT id
        FROM dead_plans
    )
    OR roster_student_id IN (
        SELECT id
        FROM dead_students
    )
    OR roster_accompanying_id IN (
        SELECT id
        FROM dead_accompanying
    );

DELETE FROM public.parent_invitations
WHERE
    operation_plan_id IN (
        SELECT id
        FROM dead_plans
    );

DELETE FROM public.media_face_matches
WHERE
    media_id IN (
        SELECT id
        FROM public.tour_media
        WHERE
            tour_id IN (
                SELECT id
                FROM dead_bookings
            )
            OR tour_id IN (
                SELECT id
                FROM dead_plans
            )
            OR checkpoint_id IN (
                SELECT id
                FROM dead_checkpoints
            )
            OR operation_vehicle_id IN (
                SELECT id
                FROM dead_vehicles
            )
    );

DELETE FROM public.tour_media
WHERE
    tour_id IN (
        SELECT id
        FROM dead_bookings
    )
    OR tour_id IN (
        SELECT id
        FROM dead_plans
    )
    OR checkpoint_id IN (
        SELECT id
        FROM dead_checkpoints
    )
    OR operation_vehicle_id IN (
        SELECT id
        FROM dead_vehicles
    );

DELETE FROM public.incident_reports
WHERE
    tour_id IN (
        SELECT id
        FROM dead_bookings
    )
    OR operation_plan_id IN (
        SELECT id
        FROM dead_plans
    )
    OR last_checkpoint_id IN (
        SELECT id
        FROM dead_checkpoints
    );

DELETE FROM public.tracker_assignments
WHERE
    id IN (
        SELECT id
        FROM dead_assignments
    );

DELETE FROM public.vehicle_journeys
WHERE
    id IN (
        SELECT id
        FROM dead_journeys
    );

DELETE FROM public.attendance_sessions
WHERE
    id IN (
        SELECT id
        FROM dead_sessions
    );

DELETE FROM public.livestream_sessions
WHERE
    id IN (
        SELECT id
        FROM dead_livestreams
    );

DELETE FROM public.booking_roster_accompanying
WHERE
    id IN (
        SELECT id
        FROM dead_accompanying
    );

DELETE FROM public.booking_roster_students
WHERE
    id IN (
        SELECT id
        FROM dead_students
    );

DELETE FROM public.operation_checkpoints
WHERE
    id IN (
        SELECT id
        FROM dead_checkpoints
    );

DELETE FROM public.operation_plan_items
WHERE
    id IN (
        SELECT id
        FROM dead_plan_items
    );

DELETE FROM public.operation_vehicles
WHERE
    id IN (
        SELECT id
        FROM dead_vehicles
    );

DELETE FROM public.operation_plans
WHERE
    id IN (
        SELECT id
        FROM dead_plans
    );

DELETE FROM public.roster_import_batches
WHERE
    id IN (
        SELECT id
        FROM dead_batches
    );

-- Dữ liệu hợp đồng và phiên bản đề xuất.
DELETE FROM public.transactions
WHERE
    contract_id IN (
        SELECT id
        FROM public.contracts
        WHERE
            booking_version_id IN (
                SELECT id
                FROM dead_versions
            )
    );

DELETE FROM public.contracts
WHERE
    booking_version_id IN (
        SELECT id
        FROM dead_versions
    );

DELETE FROM public.booking_versions
WHERE
    id IN (
        SELECT id
        FROM dead_versions
    );

DELETE FROM public.bookings
WHERE
    id IN (
        SELECT id
        FROM dead_bookings
    );

-- Package mock/test (chỉ sau khi đã dọn tất cả booking sử dụng chúng).
DELETE FROM public.tour_package_images
WHERE
    tour_package_id IN (
        SELECT id
        FROM dead_packages
    );

DELETE FROM public.tour_package_itinerary_item
WHERE
    tour_package_id IN (
        SELECT id
        FROM dead_packages
    );

DELETE FROM public.tour_packages
WHERE
    id IN (
        SELECT id
        FROM dead_packages
    );

-- Cuối cùng mới xóa trường; account/profile được giữ lại để không xóa người dùng thật.
DELETE FROM public.schools WHERE id IN ( SELECT id FROM dead_schools );

SELECT 'deleted_test_mock_schools' AS metric, count(*) AS remaining
FROM dead_schools
UNION ALL
SELECT 'deleted_test_mock_packages', count(*)
FROM dead_packages
UNION ALL
SELECT 'deleted_related_bookings', count(*)
FROM dead_bookings;

COMMIT;