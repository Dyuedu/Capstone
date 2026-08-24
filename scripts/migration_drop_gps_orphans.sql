-- Drop orphaned hardware GPS columns / scrub leftover permissions & notifications.
-- Safe to re-run (IF EXISTS / best-effort jsonb updates).

-- ---------------------------------------------------------------------------
-- 1. telemetry_events: drop IoT-only columns
-- ---------------------------------------------------------------------------
ALTER TABLE public.telemetry_events DROP CONSTRAINT IF EXISTS ck_telemetry_protocol_version;

ALTER TABLE public.telemetry_events
    DROP COLUMN IF EXISTS protocol_version,
    DROP COLUMN IF EXISTS firmware_version,
    DROP COLUMN IF EXISTS buffered,
    DROP COLUMN IF EXISTS signal_quality;

-- ---------------------------------------------------------------------------
-- 2. tour closing: remove devices gate from gates jsonb
-- ---------------------------------------------------------------------------
UPDATE public.tour_closing_checklists
SET gates = gates - 'devices'
WHERE gates ? 'devices';

-- ---------------------------------------------------------------------------
-- 3. notifications: remove hardware-era tracking alerts
-- ---------------------------------------------------------------------------
DELETE FROM public.notifications
WHERE (
    type IN ('TRACKER_ALERT', 'TRACKING_ALERT')
    OR category IN ('TRACKING_ALERT', 'DEVICE_OFFLINE')
  )
  AND (
    (payload->>'alertType') IN ('SOS', 'ETA_DELAY', 'DEVICE_OFFLINE', 'DEVICE_REPLACED', 'OFFLINE')
    OR reference_type IN ('DEVICE_OFFLINE', 'SOS', 'ETA_DELAY')
    OR title ILIKE '%SOS%'
    OR title ILIKE '%ETA%'
    OR title ILIKE '%thiết bị%'
    OR body ILIKE '%VTK-GPS%'
    OR (payload->>'deviceCode') ILIKE 'VTK-GPS%'
  );

-- ---------------------------------------------------------------------------
-- 4. roles: strip hardware GPS / tracker permission codes
-- ---------------------------------------------------------------------------
UPDATE public.roles
SET permissions = (
    SELECT COALESCE(jsonb_agg(to_jsonb(p)), '[]'::jsonb)
    FROM jsonb_array_elements_text(COALESCE(permissions, '[]'::jsonb)) AS p
    WHERE p NOT IN (
        'GPS_DEVICE_MANAGE',
        'TRACKER_VIEW',
        'TRACKER_MANAGE',
        'TRACKING_ASSIGN',
        'TRACKING_REPLACE'
    )
)
WHERE permissions IS NOT NULL;
