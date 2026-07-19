DO $$
BEGIN
    IF current_setting('ventourkids.allow_tracking_contract', true) IS DISTINCT FROM 'true' THEN
        RAISE EXCEPTION USING MESSAGE =
            'Legacy contract is disabled. Set ventourkids.allow_tracking_contract=true only after every application instance has stopped reading legacy tracking columns.';
    END IF;
END $$;

BEGIN;

DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM tracker_assignments
         WHERE (target_type = 'VEHICLE' AND operation_vehicle_id IS NULL)
            OR (target_type = 'SELECTED_STUDENT' AND roster_student_id IS NULL)
    ) THEN
        RAISE EXCEPTION 'Cannot contract schema while unresolved tracker assignments exist';
    END IF;
END $$;

ALTER TABLE tracker_assignments DROP COLUMN IF EXISTS school_confirmed_authorization;
ALTER TABLE tracker_assignments DROP COLUMN IF EXISTS target_id;

COMMIT;
