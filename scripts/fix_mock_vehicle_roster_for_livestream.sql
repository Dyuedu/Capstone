-- Fix livestream VEHICLE scope: assign students to a tour bus in operation_vehicle_rosters.
-- Do NOT use hard-coded roster_student_id UUIDs — Supabase may differ from public_backup.sql.
--
-- Step 1 (optional): inspect what exists for parent unichim1@gmail.com
-- SELECT pl.operation_plan_id, pl.roster_student_id, brs.full_name_masked, ov.id AS vehicle_id, ov.plate_number
-- FROM parent_links pl
-- JOIN accounts a ON a.id = pl.parent_user_id AND a.email = 'unichim1@gmail.com'
-- JOIN booking_roster_students brs ON brs.id = pl.roster_student_id
-- LEFT JOIN operation_vehicles ov ON ov.operation_plan_id = pl.operation_plan_id
-- WHERE pl.link_type = 'TRIP' AND pl.status = 'ACTIVE';

-- Step 2: assign each linked active student to the first bus on their tour (skip if already assigned)
INSERT INTO public.operation_vehicle_rosters (
    id,
    operation_plan_id,
    operation_vehicle_id,
    roster_student_id,
    assigned_by_account_id,
    active,
    assigned_at,
    created_at,
    updated_at
)
SELECT
    gen_random_uuid(),
    pl.operation_plan_id,
    vehicle.id,
    pl.roster_student_id,
    NULL,
    true,
    now(),
    now(),
    now()
FROM parent_links pl
JOIN booking_roster_students brs
    ON brs.id = pl.roster_student_id
   AND brs.roster_status = 'ACTIVE'
JOIN LATERAL (
    SELECT ov.id
    FROM operation_vehicles ov
    WHERE ov.operation_plan_id = pl.operation_plan_id
    ORDER BY ov.created_at ASC NULLS LAST, ov.id ASC
    LIMIT 1
) vehicle ON true
WHERE pl.link_type = 'TRIP'
  AND pl.status = 'ACTIVE'
  AND (pl.expires_at IS NULL OR pl.expires_at > now())
  AND pl.roster_student_id IS NOT NULL
  AND NOT EXISTS (
      SELECT 1
      FROM operation_vehicle_rosters ovr
      WHERE ovr.operation_plan_id = pl.operation_plan_id
        AND ovr.roster_student_id = pl.roster_student_id
        AND ovr.active = true
  );

-- Step 3 (optional): verify unichim1 can be matched to a vehicle for livestream
-- SELECT DISTINCT ov.operation_vehicle_id
-- FROM parent_links pl
-- JOIN accounts a ON a.id = pl.parent_user_id AND a.email = 'unichim1@gmail.com'
-- JOIN operation_vehicle_rosters ovr
--   ON ovr.roster_student_id = pl.roster_student_id
--  AND ovr.operation_plan_id = pl.operation_plan_id
--  AND ovr.active = true
-- WHERE pl.link_type = 'TRIP' AND pl.status = 'ACTIVE';
