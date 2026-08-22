-- Drop partner garage + vehicle registry. Keep operation_vehicles (HDV assignment + phone GPS).
BEGIN;

ALTER TABLE IF EXISTS public.operation_vehicles
    DROP CONSTRAINT IF EXISTS fk_operation_vehicles_vehicle;

ALTER TABLE IF EXISTS public.operation_vehicles
    DROP COLUMN IF EXISTS vehicle_id;

DROP TABLE IF EXISTS public.vehicles;
DROP TABLE IF EXISTS public.transport_providers;

UPDATE public.roles
SET permissions = COALESCE((
    SELECT jsonb_agg(to_jsonb(p) ORDER BY p)
    FROM jsonb_array_elements_text(permissions) AS p
    WHERE p NOT IN (
        'TRANSPORT_PROVIDER_VIEW',
        'TRANSPORT_PROVIDER_MANAGE',
        'VEHICLE_VIEW',
        'VEHICLE_MANAGE'
    )
), '[]'::jsonb)
WHERE permissions IS NOT NULL;

COMMIT;
