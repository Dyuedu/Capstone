-- =====================================================================
-- DEPRECATED (2026-08): seed gắn gps_devices / tracker_assignments.
-- Tracking hiện dùng GPS điện thoại HDV trên operation_vehicles.tour_guide_profile_id.
-- Giữ file chỉ để tham chiếu lịch sử — không chạy trên schema mới.
-- =====================================================================

-- =====================================================================
-- VentourKids — SEED: sự cố + GPS cho guide1 (Tour L)
-- Schema: scripts/public_backup.sql / public_structure_only.sql
--
-- Prerequisite (BẮT BUỘC): chạy trước
--   06-Testing/seed_data_example/seed_livestream_tour_guide.sql
-- Tour L phải tồn tại (plan a11e5000-…000004, booking …000001).
--
-- Mục đích:
--   - Màn hình Theo dõi: marker xe 51L-0001 + 1 HS (Lê Minh An)
--   - Màn hình Báo cáo sự cố: 3 báo cáo mẫu (OPEN / ACKNOWLEDGED / RESOLVED)
--
-- Password: 123456
-- Login HDV:    guide1.seed@seed.vn / 123456
-- Login parent: parent.demo@seed.vn / 123456
--
-- tourId (operation_plan_id): a11e5000-0000-4000-8000-000000000004
-- bookingId (incident.tour_id): a11e5000-0000-4000-8000-000000000001
-- GPS xe:     GPS-SEED-L-VEH
-- GPS học sinh: GPS-SEED-L-STU  (Lê Minh An)
--
-- Chạy trên Supabase SQL Editor: dán toàn bộ file này rồi Run.
-- Hoặc: psql <conn> -f 06-Testing/seed_data_example/seed_incident_gps_tour_guide.sql
-- =====================================================================

BEGIN;

DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM public.operation_plans
     WHERE id = 'a11e5000-0000-4000-8000-000000000004'
  ) THEN
    RAISE EXCEPTION
      'Tour L chưa có. Chạy seed_livestream_tour_guide.sql trước (plan a11e5000-…000004).';
  END IF;
END $$;

-- ─── 0) Cleanup cụm a11e6000 ───
DELETE FROM public.telemetry_events
WHERE device_id IN (
  'a11e6000-0000-4000-8000-000000000001',
  'a11e6000-0000-4000-8000-000000000002'
);

DELETE FROM public.tracking_alerts
WHERE id = 'a11e6000-0000-4000-8000-000000000040'
   OR assignment_id IN (
     'a11e6000-0000-4000-8000-000000000010',
     'a11e6000-0000-4000-8000-000000000011'
   );

DELETE FROM public.incident_reports
WHERE id IN (
  'a11e6000-0000-4000-8000-000000000030',
  'a11e6000-0000-4000-8000-000000000031',
  'a11e6000-0000-4000-8000-000000000032'
);

DELETE FROM public.tracker_assignments
WHERE id IN (
  'a11e6000-0000-4000-8000-000000000010',
  'a11e6000-0000-4000-8000-000000000011'
);

DELETE FROM public.gps_device_credentials
WHERE device_id IN (
  'a11e6000-0000-4000-8000-000000000001',
  'a11e6000-0000-4000-8000-000000000002'
);

DELETE FROM public.gps_devices
WHERE id IN (
  'a11e6000-0000-4000-8000-000000000001',
  'a11e6000-0000-4000-8000-000000000002'
);

-- ─── 1) GPS devices ───
INSERT INTO public.gps_devices (
  id, created_at, updated_at, credential_ref, credential_status,
  device_code, signal_status, provisioning_status, device_status,
  last_seen_at, last_position_recorded_at, last_heartbeat_at,
  battery_level, signal_quality
) VALUES
  (
    'a11e6000-0000-4000-8000-000000000001',
    NOW() - INTERVAL '2 hours', NOW(),
    'seed-l-veh-cred', 'ACTIVE',
    'GPS-SEED-L-VEH', 'ONLINE', 'READY', 'IN_USE',
    NOW() - INTERVAL '2 minutes',
    NOW() - INTERVAL '2 minutes',
    NOW() - INTERVAL '2 minutes',
    88, 4
  ),
  (
    'a11e6000-0000-4000-8000-000000000002',
    NOW() - INTERVAL '2 hours', NOW(),
    'seed-l-stu-cred', 'ACTIVE',
    'GPS-SEED-L-STU', 'ONLINE', 'READY', 'IN_USE',
    NOW() - INTERVAL '3 minutes',
    NOW() - INTERVAL '3 minutes',
    NOW() - INTERVAL '3 minutes',
    72, 3
  );

UPDATE public.operation_vehicles
   SET tracker_device_code = 'GPS-SEED-L-VEH',
       updated_at = NOW()
 WHERE id = 'a11e5000-0000-4000-8000-000000000005';

-- ─── 2) Assignments + last_location (map đọc field này) ───
INSERT INTO public.tracker_assignments (
  id, active, assigned_at, created_at, updated_at,
  operation_plan_id, replaced, target_type, device_id,
  operation_vehicle_id, roster_student_id, assigned_by_account_id,
  version, target_id, school_confirmed_authorization,
  eta_by_checkpoint, geofence_states, last_location
) VALUES
  (
    'a11e6000-0000-4000-8000-000000000010',
    true, NOW() - INTERVAL '90 minutes', NOW(), NOW(),
    'a11e5000-0000-4000-8000-000000000004',
    false, 'VEHICLE',
    'a11e6000-0000-4000-8000-000000000001',
    'a11e5000-0000-4000-8000-000000000005',
    NULL,
    '9f19b19f-9228-5c0c-8de8-e0d0a15e10c1',
    0,
    'a11e5000-0000-4000-8000-000000000005',
    true,
    '{}'::jsonb, '{}'::jsonb,
    jsonb_build_object(
      'assignmentId', 'a11e6000-0000-4000-8000-000000000010',
      'targetType', 'VEHICLE',
      'targetId', 'a11e5000-0000-4000-8000-000000000005',
      'operationVehicleId', 'a11e5000-0000-4000-8000-000000000005',
      'deviceId', 'a11e6000-0000-4000-8000-000000000001',
      'deviceCode', 'GPS-SEED-L-VEH',
      'latitude', 21.040900,
      'longitude', 105.798800,
      'headingDegrees', 95,
      'batteryLevel', 88,
      'signalStatus', 'ONLINE',
      'recordedAt', (NOW() - INTERVAL '2 minutes')::text,
      'locationSource', 'DEVICE'
    )
  ),
  (
    'a11e6000-0000-4000-8000-000000000011',
    true, NOW() - INTERVAL '90 minutes', NOW(), NOW(),
    'a11e5000-0000-4000-8000-000000000004',
    false, 'SELECTED_STUDENT',
    'a11e6000-0000-4000-8000-000000000002',
    NULL,
    'a11e5000-0000-4000-8000-000000000030',
    '9f19b19f-9228-5c0c-8de8-e0d0a15e10c1',
    0,
    'a11e5000-0000-4000-8000-000000000030',
    true,
    '{}'::jsonb, '{}'::jsonb,
    jsonb_build_object(
      'assignmentId', 'a11e6000-0000-4000-8000-000000000011',
      'targetType', 'SELECTED_STUDENT',
      'targetId', 'a11e5000-0000-4000-8000-000000000030',
      'rosterStudentId', 'a11e5000-0000-4000-8000-000000000030',
      'deviceId', 'a11e6000-0000-4000-8000-000000000002',
      'deviceCode', 'GPS-SEED-L-STU',
      'latitude', 21.041350,
      'longitude', 105.799150,
      'headingDegrees', 40,
      'batteryLevel', 72,
      'signalStatus', 'ONLINE',
      'recordedAt', (NOW() - INTERVAL '3 minutes')::text,
      'locationSource', 'DEVICE'
    )
  );

-- ─── 3) Telemetry trail: trường → bảo tàng ───
INSERT INTO public.telemetry_events (
  id, assignment_id, device_id, event_id, event_type,
  ingestion_source, source_type, latitude, longitude,
  filtered_latitude, filtered_longitude,
  accuracy_meters, heading_degrees, battery_level, signal_quality,
  nonce_hash, signature_hash, protocol_version,
  received_at, recorded_at, sequence_no, buffered, quality_status, processed_at
) VALUES
  (
    'a11e6000-0000-4000-8000-000000000020',
    'a11e6000-0000-4000-8000-000000000010',
    'a11e6000-0000-4000-8000-000000000001',
    'a11e6000-0000-4000-8000-000000000120',
    'POSITION', 'REST', 'GPS',
    21.002500, 105.800000, 21.002500, 105.800000,
    12.5, 10, 92, 4,
    'seed-l-veh-nonce-1', 'seed-l-veh-sig-1', 1,
    NOW() - INTERVAL '80 minutes', NOW() - INTERVAL '80 minutes',
    1, false, 'ACCEPTED', NOW() - INTERVAL '80 minutes'
  ),
  (
    'a11e6000-0000-4000-8000-000000000021',
    'a11e6000-0000-4000-8000-000000000010',
    'a11e6000-0000-4000-8000-000000000001',
    'a11e6000-0000-4000-8000-000000000121',
    'POSITION', 'REST', 'GPS',
    21.021700, 105.799400, 21.021700, 105.799400,
    10.0, 8, 90, 4,
    'seed-l-veh-nonce-2', 'seed-l-veh-sig-2', 1,
    NOW() - INTERVAL '40 minutes', NOW() - INTERVAL '40 minutes',
    2, false, 'ACCEPTED', NOW() - INTERVAL '40 minutes'
  ),
  (
    'a11e6000-0000-4000-8000-000000000022',
    'a11e6000-0000-4000-8000-000000000010',
    'a11e6000-0000-4000-8000-000000000001',
    'a11e6000-0000-4000-8000-000000000122',
    'POSITION', 'REST', 'GPS',
    21.040900, 105.798800, 21.040900, 105.798800,
    8.0, 95, 88, 4,
    'seed-l-veh-nonce-3', 'seed-l-veh-sig-3', 1,
    NOW() - INTERVAL '2 minutes', NOW() - INTERVAL '2 minutes',
    3, false, 'ACCEPTED', NOW() - INTERVAL '2 minutes'
  ),
  (
    'a11e6000-0000-4000-8000-000000000023',
    'a11e6000-0000-4000-8000-000000000011',
    'a11e6000-0000-4000-8000-000000000002',
    'a11e6000-0000-4000-8000-000000000123',
    'POSITION', 'REST', 'GPS',
    21.041350, 105.799150, 21.041350, 105.799150,
    15.0, 40, 72, 3,
    'seed-l-stu-nonce-1', 'seed-l-stu-sig-1', 1,
    NOW() - INTERVAL '3 minutes', NOW() - INTERVAL '3 minutes',
    1, false, 'ACCEPTED', NOW() - INTERVAL '3 minutes'
  );

INSERT INTO public.tracking_alerts (
  id, operation_plan_id, assignment_id, device_id,
  alert_type, severity, status, dedupe_key,
  title, message, evidence,
  first_occurred_at, last_occurred_at, created_at, updated_at
) VALUES (
  'a11e6000-0000-4000-8000-000000000040',
  'a11e5000-0000-4000-8000-000000000004',
  'a11e6000-0000-4000-8000-000000000010',
  'a11e6000-0000-4000-8000-000000000001',
  'GPS_SIGNAL_LOST', 'WARNING', 'RESOLVED',
  'seed-l-gps-signal-lost',
  'Mất tín hiệu GPS điện thoại HDV',
  'Seed: mất POSITION hơn 90 giây rồi tín hiệu trở lại.',
  '{"checkpointId":"a11e5000-0000-4000-8000-000000000011","deviceCode":"GPS-SEED-L-VEH"}'::jsonb,
  NOW() - INTERVAL '20 minutes',
  NOW() - INTERVAL '20 minutes',
  NOW() - INTERVAL '20 minutes',
  NOW() - INTERVAL '20 minutes'
);

-- ─── 4) Sự cố mẫu (tour_id = booking, tour_instance_id = plan) ───
INSERT INTO public.incident_reports (
  id, tour_id, tour_instance_id, operation_plan_id,
  reporter_id, reporter_role, incident_type, severity, status,
  title, description, incident_time, location_text, latitude, longitude,
  affected_student_ids, affected_roster_student_ids,
  last_checkpoint_id, last_tracker_snapshot,
  acknowledged_by, acknowledged_at, resolved_by, resolved_at, resolution_note,
  is_offline_created, idempotency_key, tracking_snapshots, evidences,
  created_at, updated_at
) VALUES
  (
    'a11e6000-0000-4000-8000-000000000030',
    'a11e5000-0000-4000-8000-000000000001',
    'a11e5000-0000-4000-8000-000000000004',
    'a11e5000-0000-4000-8000-000000000004',
    '9f19b19f-9228-5c0c-8de8-e0d0a15e10c1',
    'TOUR_GUIDE', 'DELAY', 'MEDIUM', 'OPEN',
    'Xe đến bảo tàng chậm 15 phút',
    'Kẹt xe đường Nguyễn Văn Huyên. Đã thông báo GVCN. Học sinh vẫn trên xe, an toàn.',
    NOW() - INTERVAL '45 minutes',
    'Đường Nguyễn Văn Huyên, Cầu Giấy',
    21.021700, 105.799400,
    '[]', '{}'::uuid[],
    'a11e5000-0000-4000-8000-000000000010',
    NULL,
    NULL, NULL, NULL, NULL, NULL,
    false, 'seed-l-inc-delay',
    '[]'::jsonb, '[]'::jsonb,
    NOW() - INTERVAL '45 minutes', NOW() - INTERVAL '45 minutes'
  ),
  (
    'a11e6000-0000-4000-8000-000000000031',
    'a11e5000-0000-4000-8000-000000000001',
    'a11e5000-0000-4000-8000-000000000004',
    'a11e5000-0000-4000-8000-000000000004',
    '9f19b19f-9228-5c0c-8de8-e0d0a15e10c1',
    'TOUR_GUIDE', 'MEDICAL', 'HIGH', 'ACKNOWLEDGED',
    'HS Lê Minh An đau bụng nhẹ',
    'Học sinh báo đau bụng sau khi tới bảo tàng. Đã cho nghỉ tại khu chờ, theo dõi. Phụ huynh đã được thông báo.',
    NOW() - INTERVAL '25 minutes',
    'Khu chờ Bảo tàng Dân tộc học',
    21.040900, 105.798800,
    '["a11e5000-0000-4000-8000-000000000030"]',
    ARRAY['a11e5000-0000-4000-8000-000000000030']::uuid[],
    'a11e5000-0000-4000-8000-000000000011',
    NULL,
    '584580c1-c732-5c25-9b71-2811062d9916',
    NOW() - INTERVAL '20 minutes',
    NULL, NULL, NULL,
    false, 'seed-l-inc-medical',
    '[]'::jsonb, '[]'::jsonb,
    NOW() - INTERVAL '25 minutes', NOW() - INTERVAL '20 minutes'
  ),
  (
    'a11e6000-0000-4000-8000-000000000032',
    'a11e5000-0000-4000-8000-000000000001',
    'a11e5000-0000-4000-8000-000000000004',
    'a11e5000-0000-4000-8000-000000000004',
    '9f19b19f-9228-5c0c-8de8-e0d0a15e10c1',
    'TOUR_GUIDE', 'OTHER', 'LOW', 'RESOLVED',
    'HS làm rơi bình nước',
    'Võ Gia Linh làm rơi bình nước ở sảnh. Đã lau sàn, không ai bị thương.',
    NOW() - INTERVAL '15 minutes',
    'Sảnh Bảo tàng Dân tộc học',
    21.040900, 105.798800,
    '["a11e5000-0000-4000-8000-000000000033"]',
    ARRAY['a11e5000-0000-4000-8000-000000000033']::uuid[],
    'a11e5000-0000-4000-8000-000000000011',
    NULL,
    '584580c1-c732-5c25-9b71-2811062d9916',
    NOW() - INTERVAL '12 minutes',
    '9f19b19f-9228-5c0c-8de8-e0d0a15e10c1',
    NOW() - INTERVAL '10 minutes',
    'Đã dọn vệ sinh, học sinh ổn. Đóng sự cố.',
    false, 'seed-l-inc-other',
    '[]'::jsonb, '[]'::jsonb,
    NOW() - INTERVAL '15 minutes', NOW() - INTERVAL '10 minutes'
  );

COMMIT;

-- ─── Verify ───
SELECT device_code, device_status, signal_status, battery_level
FROM public.gps_devices
WHERE id IN (
  'a11e6000-0000-4000-8000-000000000001',
  'a11e6000-0000-4000-8000-000000000002'
);

SELECT target_type, last_location->>'deviceCode' AS device_code,
       last_location->>'latitude' AS lat,
       last_location->>'longitude' AS lng
FROM public.tracker_assignments
WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004'
  AND active = true;

SELECT status, severity, incident_type, title
FROM public.incident_reports
WHERE tour_instance_id = 'a11e5000-0000-4000-8000-000000000004'
ORDER BY created_at DESC;

-- Kỳ vọng:
-- GPS: 2 device ONLINE IN_USE, 2 assignment active (VEHICLE + SELECTED_STUDENT)
-- Sự cố: DELAY/OPEN, MEDICAL/ACKNOWLEDGED, OTHER/RESOLVED
-- Guide app (Đang chạy): Theo dõi thấy 2 marker; Báo cáo sự cố thấy 3 dòng
