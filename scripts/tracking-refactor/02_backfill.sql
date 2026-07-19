BEGIN;

INSERT INTO operation_vehicles (
    id, operation_plan_id, vehicle_code, vehicle_type, status, created_at, updated_at)
SELECT DISTINCT
    ta.target_id,
    ta.operation_plan_id,
    'LEGACY-' || upper(substr(ta.target_id::text, 1, 8)),
    'LEGACY',
    'ACTIVE',
    coalesce(ta.created_at, now()),
    now()
FROM tracker_assignments ta
WHERE ta.target_type = 'VEHICLE'
  AND ta.operation_plan_id IS NOT NULL
ON CONFLICT (id) DO NOTHING;

UPDATE tracker_assignments
   SET operation_vehicle_id = target_id
 WHERE target_type = 'VEHICLE'
   AND operation_vehicle_id IS NULL;

UPDATE tracker_assignments
   SET roster_student_id = target_id
 WHERE target_type = 'SELECTED_STUDENT'
   AND roster_student_id IS NULL;

UPDATE telemetry_events te
   SET credential_id = credentials.id
  FROM gps_devices d
  JOIN gps_device_credentials credentials
    ON credentials.device_id = d.id
   AND credentials.credential_ref = d.credential_ref
 WHERE te.device_id = d.id
   AND te.credential_id IS NULL;

UPDATE telemetry_events
   SET filtered_latitude = latitude,
       filtered_longitude = longitude,
       quality_status = CASE
           WHEN accuracy_meters IS NOT NULL AND accuracy_meters > 100 THEN 'DEGRADED'
           ELSE 'ACCEPTED'
       END,
       processed_at = coalesce(processed_at, received_at)
 WHERE event_type = 'POSITION'
   AND filtered_latitude IS NULL
   AND latitude IS NOT NULL
   AND longitude IS NOT NULL;

UPDATE gps_devices d
   SET last_message_received_at = latest.last_received,
       last_position_recorded_at = latest.last_recorded,
       battery_level = latest.battery,
       signal_quality = latest.signal
  FROM (
      SELECT DISTINCT ON (device_id)
             device_id,
             received_at AS last_received,
             recorded_at AS last_recorded,
             battery_level AS battery,
             signal_quality AS signal
        FROM telemetry_events
       ORDER BY device_id, recorded_at DESC, received_at DESC
  ) latest
 WHERE d.id = latest.device_id;

UPDATE tracking_eta_snapshots
   SET last_successful_at = calculated_at
 WHERE last_successful_at IS NULL
   AND provider_status = 'READY';

INSERT INTO latest_tracker_locations (
    assignment_id, telemetry_event_id, device_id, operation_plan_id,
    target_type, target_id, latitude, longitude, accuracy_meters, speed_kph,
    battery_level, signal_quality, quality_status, recorded_at, received_at, updated_at)
SELECT DISTINCT ON (te.assignment_id)
       te.assignment_id,
       te.id,
       te.device_id,
       ta.operation_plan_id,
       ta.target_type,
       ta.target_id,
       coalesce(te.filtered_latitude, te.latitude),
       coalesce(te.filtered_longitude, te.longitude),
       te.accuracy_meters,
       coalesce(te.derived_speed_kph, te.speed_kph),
       te.battery_level,
       te.signal_quality,
       te.quality_status,
       te.recorded_at,
       te.received_at,
       now()
  FROM telemetry_events te
  JOIN tracker_assignments ta ON ta.id = te.assignment_id
 WHERE te.assignment_id IS NOT NULL
   AND te.latitude IS NOT NULL
   AND te.longitude IS NOT NULL
 ORDER BY te.assignment_id, te.recorded_at DESC, te.received_at DESC
ON CONFLICT (assignment_id) DO UPDATE
SET telemetry_event_id = excluded.telemetry_event_id,
    device_id = excluded.device_id,
    operation_plan_id = excluded.operation_plan_id,
    target_type = excluded.target_type,
    target_id = excluded.target_id,
    latitude = excluded.latitude,
    longitude = excluded.longitude,
    accuracy_meters = excluded.accuracy_meters,
    speed_kph = excluded.speed_kph,
    battery_level = excluded.battery_level,
    signal_quality = excluded.signal_quality,
    quality_status = excluded.quality_status,
    recorded_at = excluded.recorded_at,
    received_at = excluded.received_at,
    updated_at = now()
WHERE excluded.recorded_at > latest_tracker_locations.recorded_at;

INSERT INTO operation_tracking_policies (operation_plan_id)
SELECT id FROM operation_plans
ON CONFLICT (operation_plan_id) DO NOTHING;

INSERT INTO operation_checkpoints (
    operation_plan_id, source_item_id, checkpoint_type, sequence_no, name, address,
    latitude, longitude, radius_meters, location_status, planned_arrival_at)
SELECT op.id,
       item.id,
       CASE item.kind
           WHEN 'PICKUP' THEN 'SCHOOL_PICKUP'
           WHEN 'DROPOFF' THEN 'SCHOOL_DROPOFF'
           ELSE 'DESTINATION'
       END,
       row_number() OVER (PARTITION BY op.id ORDER BY item.start_datetime, item.id),
       CASE WHEN item.kind IN ('PICKUP', 'DROPOFF') THEN school.name ELSE destination.destination_name END,
       CASE WHEN item.kind IN ('PICKUP', 'DROPOFF') THEN school.address_line ELSE destination.address END,
       CASE WHEN item.kind IN ('PICKUP', 'DROPOFF') THEN NULL ELSE destination.latitude END,
       CASE WHEN item.kind IN ('PICKUP', 'DROPOFF') THEN NULL ELSE destination.longitude END,
       CASE WHEN item.kind IN ('PICKUP', 'DROPOFF') THEN 150 ELSE 100 END,
       CASE
           WHEN item.kind IN ('PICKUP', 'DROPOFF') THEN 'PENDING_GEOCODE'
           WHEN destination.latitude IS NULL OR destination.longitude IS NULL THEN 'PENDING_GEOCODE'
           ELSE 'READY'
       END,
       item.start_datetime
  FROM operation_plans op
  JOIN bookings booking ON booking.id = op.booking_id
  JOIN booking_itinerary_items item ON item.booking_version_id = op.booking_version_id
  LEFT JOIN activity_templates activity ON activity.id = item.activity_id
  LEFT JOIN destinations destination ON destination.id = activity.destination_id
  LEFT JOIN schools school ON school.id = booking.school_id
 WHERE NOT EXISTS (
     SELECT 1 FROM operation_checkpoints checkpoint WHERE checkpoint.source_item_id = item.id
 );

COMMIT;
