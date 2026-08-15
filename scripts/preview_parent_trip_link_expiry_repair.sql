-- Read-only preview for TRIP links that were expired before the supported minimum.
-- Run this against the target database and retain the output with the deployment record.
WITH candidates AS (
    SELECT
        pl.id AS link_id,
        pl.parent_profile_id,
        pl.operation_plan_id,
        pl.roster_student_id,
        pl.status AS current_status,
        pl.expires_at AS current_expires_at,
        b.desired_tour_date,
        GREATEST(
            pl.created_at + INTERVAL '7 days',
            ((b.desired_tour_date + 7)::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh')
        ) AS repaired_expires_at
    FROM parent_links pl
    JOIN operation_plans op ON op.id = pl.operation_plan_id
    JOIN bookings b ON b.id = op.booking_id
    WHERE pl.link_type = 'TRIP'
      AND pl.parent_profile_id IS NOT NULL
      AND pl.status = 'EXPIRED'
      AND pl.revoked_at IS NULL
      AND op.status NOT IN ('COMPLETED', 'CANCELLED')
      AND pl.expires_at < ((b.desired_tour_date + 7)::timestamp AT TIME ZONE 'Asia/Ho_Chi_Minh')
)
SELECT *
FROM candidates
ORDER BY desired_tour_date, link_id;
