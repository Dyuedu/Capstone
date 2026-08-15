-- Apply only after reviewing preview_parent_trip_link_expiry_repair.sql and taking a fresh backup.
BEGIN;

WITH candidates AS (
    SELECT pl.id, pl.created_at, b.desired_tour_date
    FROM parent_links pl
    JOIN operation_plans op ON op.id = pl.operation_plan_id
    JOIN bookings b ON b.id = op.booking_id
    WHERE pl.link_type = 'TRIP'
      AND pl.parent_profile_id IS NOT NULL
      AND pl.status = 'EXPIRED'
      AND pl.revoked_at IS NULL
      AND op.status NOT IN ('COMPLETED', 'CANCELLED')
      AND pl.expires_at < ((b.desired_tour_date + 7)::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh')
), repaired AS (
    UPDATE parent_links pl
    SET status = 'ACTIVE',
        expires_at = GREATEST(
            candidates.created_at + INTERVAL '7 days',
            ((candidates.desired_tour_date + 7)::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh')
        ),
        updated_at = now()
    FROM candidates
    WHERE pl.id = candidates.id
    RETURNING pl.id, pl.parent_profile_id, pl.operation_plan_id, pl.roster_student_id,
              pl.status, pl.expires_at, pl.updated_at
)
SELECT *
FROM repaired
ORDER BY operation_plan_id, roster_student_id;

COMMIT;
