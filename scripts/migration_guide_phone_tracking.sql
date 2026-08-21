-- Guide-phone tracking: finish GPS hardware removal and align schema with HDV-on-vehicle model.
-- Safe to re-run (IF EXISTS / IF NOT EXISTS guards).

-- ---------------------------------------------------------------------------
-- 1. Drop remaining hardware tables (if any live DB still has them)
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS public.device_replacement_logs CASCADE;
DROP TABLE IF EXISTS public.tracker_assignments CASCADE;
DROP TABLE IF EXISTS public.gps_device_credentials CASCADE;
DROP TABLE IF EXISTS public.gps_devices CASCADE;

-- ---------------------------------------------------------------------------
-- 2. operation_vehicles: drop tracker_device_code
-- ---------------------------------------------------------------------------
DROP INDEX IF EXISTS public.uq_operation_vehicles_plan_tracker_code;

ALTER TABLE public.operation_vehicles
    DROP COLUMN IF EXISTS tracker_device_code;

-- ---------------------------------------------------------------------------
-- 3. telemetry_events: guide + vehicle linkage; drop SOS / MQTT
-- ---------------------------------------------------------------------------
ALTER TABLE public.telemetry_events
    ADD COLUMN IF NOT EXISTS operation_vehicle_id uuid;

-- Drop old CHECKs so we can rewrite them
ALTER TABLE public.telemetry_events DROP CONSTRAINT IF EXISTS ck_telemetry_event_type;
ALTER TABLE public.telemetry_events DROP CONSTRAINT IF EXISTS telemetry_events_ingestion_source_check;

-- Normalize historical rows before new CHECKs
UPDATE public.telemetry_events
SET event_type = 'POSITION'
WHERE event_type = 'SOS';

UPDATE public.telemetry_events
SET ingestion_source = 'REST'
WHERE ingestion_source = 'MQTT';

ALTER TABLE public.telemetry_events
    ADD CONSTRAINT ck_telemetry_event_type
    CHECK (((event_type)::text = ANY ((ARRAY['POSITION'::character varying, 'HEARTBEAT'::character varying])::text[])));

ALTER TABLE public.telemetry_events
    ADD CONSTRAINT telemetry_events_ingestion_source_check
    CHECK (((ingestion_source)::text = ('REST'::character varying)::text));

-- Optional FK (nullable — historical rows may lack vehicle)
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'fk_telemetry_operation_vehicle'
    ) THEN
        ALTER TABLE public.telemetry_events
            ADD CONSTRAINT fk_telemetry_operation_vehicle
            FOREIGN KEY (operation_vehicle_id) REFERENCES public.operation_vehicles(id) ON DELETE SET NULL;
    END IF;
END $$;

CREATE INDEX IF NOT EXISTS idx_telemetry_plan_guide_recorded
    ON public.telemetry_events (operation_plan_id, tour_guide_id, recorded_at DESC);

CREATE INDEX IF NOT EXISTS idx_telemetry_plan_vehicle_recorded
    ON public.telemetry_events (operation_plan_id, operation_vehicle_id, recorded_at DESC);

-- ---------------------------------------------------------------------------
-- 4. tracking_alerts: tour_guide_id + trim device/ETA/SOS alert types
-- ---------------------------------------------------------------------------
ALTER TABLE public.tracking_alerts
    ADD COLUMN IF NOT EXISTS tour_guide_id uuid;

DELETE FROM public.tracking_alerts
WHERE alert_type IN ('SOS', 'ETA_DELAY', 'DEVICE_REPLACED', 'OFFLINE');

ALTER TABLE public.tracking_alerts DROP CONSTRAINT IF EXISTS ck_tracking_alert_type;

ALTER TABLE public.tracking_alerts
    ADD CONSTRAINT ck_tracking_alert_type
    CHECK (((alert_type)::text = ANY ((ARRAY[
        'LOW_BATTERY'::character varying,
        'GEOFENCE_ENTER'::character varying,
        'GEOFENCE_EXIT'::character varying,
        'STUDENT_SEPARATION'::character varying,
        'STOP_TOO_LONG'::character varying,
        'SPEEDING'::character varying,
        'ARRIVED'::character varying,
        'DEPARTED'::character varying
    ])::text[])));

-- Soft-clean related inbox notifications (best-effort)
DELETE FROM public.notifications
WHERE category = 'TRACKING_ALERT'
  AND (
    (payload->>'alertType') IN ('SOS', 'ETA_DELAY', 'DEVICE_REPLACED', 'OFFLINE')
    OR title ILIKE '%SOS%'
    OR title ILIKE '%ETA%'
    OR body ILIKE '%ETA%'
  );
