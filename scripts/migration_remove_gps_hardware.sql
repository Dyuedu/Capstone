-- Legacy first-pass GPS hardware removal.
-- Prefer scripts/migration_guide_phone_tracking.sql for the full guide-phone cutover
-- (drops tracker_device_code, SOS/MQTT/OFFLINE alerts, adds operation_vehicle_id).

-- Drop legacy tables and their constraints/foreign keys automatically via CASCADE
DROP TABLE IF EXISTS public.tracker_assignments CASCADE;
DROP TABLE IF EXISTS public.gps_device_credentials CASCADE;
DROP TABLE IF EXISTS public.gps_devices CASCADE;

-- Modify telemetry_events table to reflect the new design
ALTER TABLE public.telemetry_events
    -- Remove old hardware IoT specific columns
    DROP COLUMN IF EXISTS nonce_hash,
    DROP COLUMN IF EXISTS sequence_no,
    DROP COLUMN IF EXISTS signature_hash,
    DROP COLUMN IF EXISTS device_id,
    DROP COLUMN IF EXISTS credential_id,
    DROP COLUMN IF EXISTS boot_id,
    DROP COLUMN IF EXISTS assignment_id,
    
    -- Add new tracking columns for the guide's app
    ADD COLUMN IF NOT EXISTS tour_guide_id uuid,
    ADD COLUMN IF NOT EXISTS operation_plan_id uuid;

-- Note: We add tour_guide_id without NOT NULL first to avoid breaking existing rows if any exist.
-- If you need it to be NOT NULL, you can run the following after ensuring existing rows have a valid UUID:
-- ALTER TABLE public.telemetry_events ALTER COLUMN tour_guide_id SET NOT NULL;
