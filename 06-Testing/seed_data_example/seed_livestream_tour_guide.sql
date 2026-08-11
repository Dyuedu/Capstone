-- =====================================================================
-- VentourKids — SEED: Tour L livestream day for guide1
-- Schema: scripts/public_backup.sql / public_structure_only.sql
--
-- Mục đích kiểm chứng:
--   - Guide THẤY tour ở tab "Đang chạy" (planned_date = CURRENT_DATE, IN_PROGRESS)
--   - PICKUP attendance CLOSED → mở livestream tại Bảo tàng
--   - Grant LIVESTREAM_PUBLISH cho guide1
--   - Parent demo xem livestream (parent_links + LIVESTREAM_ACCESS)
--
-- Password: 123456
-- Login HDV:    guide1.seed@seed.vn / 123456
-- Login parent: parent.demo@seed.vn / 123456
--
-- tourId (operation_plan_id): a11e5000-0000-4000-8000-000000000004
-- vehicleId:                  a11e5000-0000-4000-8000-000000000005
-- LIVESTREAM Bảo tàng:        a11e5000-0000-4000-8000-000000000022
-- Ngày đi:                    CURRENT_DATE
--
-- Prerequisite (khuyến nghị):
--   Đã có schema từ scripts/public_backup.sql
--   Script này upsert account/master tối thiểu — an toàn re-run.
--
-- Chạy: psql <conn> -f 06-Testing/seed_data_example/seed_livestream_tour_guide.sql
-- =====================================================================

ROLLBACK;
BEGIN;

-- ─── 0) Cleanup re-run (chỉ ID cụm a11e5000 + GPS/sự cố a11e6000) ───
DELETE FROM public.livestream_session_audiences
WHERE session_id IN (
  SELECT id FROM public.livestream_sessions
  WHERE operation_plan_item_id IN (
          SELECT id FROM public.operation_plan_items
           WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004'
        )
     OR operation_vehicle_id = 'a11e5000-0000-4000-8000-000000000005'
     OR tour_id IN (
          'a11e5000-0000-4000-8000-000000000004',
          'a11e5000-0000-4000-8000-000000000001'
        )
);

DELETE FROM public.livestream_sessions
WHERE operation_plan_item_id IN (
        SELECT id FROM public.operation_plan_items
         WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004'
      )
   OR operation_vehicle_id = 'a11e5000-0000-4000-8000-000000000005'
   OR tour_id IN (
        'a11e5000-0000-4000-8000-000000000004',
        'a11e5000-0000-4000-8000-000000000001'
      );

DELETE FROM public.telemetry_events
WHERE assignment_id IN (
  SELECT id FROM public.tracker_assignments
   WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004'
)
   OR device_id IN (
  SELECT device_id FROM public.tracker_assignments
   WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004'
);

DELETE FROM public.tracking_alerts
WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004';

DELETE FROM public.tracker_assignments
WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004';

DELETE FROM public.incident_reports
WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004'
   OR tour_instance_id = 'a11e5000-0000-4000-8000-000000000004'
   OR tour_id = 'a11e5000-0000-4000-8000-000000000001';

DELETE FROM public.tour_media
WHERE tour_id = 'a11e5000-0000-4000-8000-000000000004';

DELETE FROM public.tour_closing_checklists
WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004';

DELETE FROM public.operation_checkpoint_events
WHERE journey_id IN (
  SELECT id FROM public.vehicle_journeys
  WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004'
);
DELETE FROM public.vehicle_journeys
WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004';

DELETE FROM public.attendance_records
WHERE session_id IN (
  SELECT id FROM public.attendance_sessions
  WHERE tour_id = 'a11e5000-0000-4000-8000-000000000004'
     OR operation_plan_item_id IN (
          SELECT id FROM public.operation_plan_items
           WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004'
        )
);
DELETE FROM public.attendance_sessions
WHERE tour_id = 'a11e5000-0000-4000-8000-000000000004'
   OR operation_plan_item_id IN (
        SELECT id FROM public.operation_plan_items
         WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004'
      );

DELETE FROM public.authorization_records
WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004';

DELETE FROM public.parent_links
WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004';

DELETE FROM public.trip_field_grants
WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004';

DELETE FROM public.booking_roster_accompanying
WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004';

DELETE FROM public.operation_vehicle_rosters
WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004';

DELETE FROM public.booking_roster_students
WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004';

DELETE FROM public.operation_plan_items
WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004';

DELETE FROM public.operation_checkpoints
WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004';

DELETE FROM public.operation_vehicles
WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004';

DELETE FROM public.roster_import_batches
WHERE id = 'a11e5000-0000-4000-8000-000000000006';

DELETE FROM public.operation_plans
WHERE id = 'a11e5000-0000-4000-8000-000000000004';

DELETE FROM public.contracts
WHERE id = 'a11e5000-0000-4000-8000-000000000003';

DELETE FROM public.booking_versions
WHERE id = 'a11e5000-0000-4000-8000-000000000002';

DELETE FROM public.bookings
WHERE id = 'a11e5000-0000-4000-8000-000000000001';

-- ─── 1) Accounts tối thiểu (reuse seed_data.sql IDs) ───
INSERT INTO public.accounts (id, phone_number, email, username, password_hash, full_name, status, auth_provider, terms_accepted_at, terms_version, created_at, updated_at) VALUES
  ('ed4f2ee2-d84f-55ad-8c68-93ab3b1e29b2','+84931000001','sale.seed@seed.vn','sale.seed','$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu','Trần Sale Seed','ACTIVE','LOCAL',NOW(),'2026',NOW(),NOW()),
  ('584580c1-c732-5c25-9b71-2811062d9916','+84931000002','tm.seed@seed.vn','tm.seed','$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu','Nguyễn Manager Seed','ACTIVE','LOCAL',NOW(),'2026',NOW(),NOW()),
  ('14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2','+84931000003','ops.seed@seed.vn','ops.seed','$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu','Lê Operator Seed','ACTIVE','LOCAL',NOW(),'2026',NOW(),NOW()),
  ('32ab9e96-e2a1-5422-a997-ac42de8d87c0','+84931000004','schoolrep.seed@seed.vn','schoolrep.seed','$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu','Phạm Hiệu Phó Seed','ACTIVE','LOCAL',NOW(),'2026',NOW(),NOW()),
  ('9f19b19f-9228-5c0c-8de8-e0d0a15e10c1','+84931000005','guide1.seed@seed.vn','guide1.seed','$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu','Võ Hướng Dẫn 1','ACTIVE','LOCAL',NOW(),'2026',NOW(),NOW()),
  ('acf3b91f-c96a-5080-ac9c-e9c955421499','+84931000007','teacher.seed@seed.vn','teacher.seed','$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu','Hoàng Cô Chủ Nhiệm','ACTIVE','LOCAL',NOW(),'2026',NOW(),NOW()),
  ('77c6a4d3-f714-5411-93d0-c14e937f6837','+84931000009','parent.demo@seed.vn','parent.demo','$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu','Phụ Huynh Demo','ACTIVE','LOCAL',NOW(),'2026',NOW(),NOW())
ON CONFLICT (id) DO NOTHING;

INSERT INTO public.account_roles (account_id, role_id, assigned_at)
SELECT a.id, r.id, NOW()
FROM (VALUES
  ('ed4f2ee2-d84f-55ad-8c68-93ab3b1e29b2'::uuid, 'SALES_STAFF'),
  ('584580c1-c732-5c25-9b71-2811062d9916'::uuid, 'TOUR_MANAGER'),
  ('14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2'::uuid, 'TOUR_OPERATOR_STAFF'),
  ('32ab9e96-e2a1-5422-a997-ac42de8d87c0'::uuid, 'SCHOOL_REPRESENTATIVE'),
  ('9f19b19f-9228-5c0c-8de8-e0d0a15e10c1'::uuid, 'TOUR_GUIDE'),
  ('acf3b91f-c96a-5080-ac9c-e9c955421499'::uuid, 'TEACHER'),
  ('77c6a4d3-f714-5411-93d0-c14e937f6837'::uuid, 'PARENT')
) AS a(id, role_code)
JOIN public.roles r ON r.code = a.role_code
ON CONFLICT (account_id, role_id) DO NOTHING;

INSERT INTO public.schools (id, address_line, created_at, email, name, phone, status, updated_at, school_code, latitude, longitude)
VALUES ('57fa2c8a-be20-5ae9-85ec-e2203d87ef47','12 Nguyễn Trãi, Thanh Xuân, Hà Nội',NOW(),'contact@seedschool.vn','Trường Tiểu học Nguyễn Seed','+84243900001','ACTIVE',NOW(),'SEED-SCHOOL-01',21.0025,105.8000)
ON CONFLICT (id) DO NOTHING;

INSERT INTO public.destinations (id, address, created_at, destination_name, phone, status, updated_at, latitude, longitude)
VALUES ('27be8245-6896-51f2-82f1-b581d09a38e5','1 Nguyễn Văn Huyên, Cầu Giấy, Hà Nội',NOW(),'Bảo tàng Dân tộc học','+84243756000','ACTIVE',NOW(),21.0409,105.7988)
ON CONFLICT (id) DO NOTHING;

INSERT INTO public.activity_templates (id, created_at, detail, name, status, updated_at, destination_id, kind) VALUES
  ('200e3e6f-cebc-5222-a2b1-569960153bc5',NOW(),'Tham quan bảo tàng dân tộc học','Tham quan Bảo tàng','ACTIVE',NOW(),'27be8245-6896-51f2-82f1-b581d09a38e5','NORMAL'),
  ('acdfc974-61e2-5092-81d0-4af2336e3dfc',NOW(),'Hoạt động ngoài trời tại khuôn viên','Hoạt động ngoài trời','ACTIVE',NOW(),'27be8245-6896-51f2-82f1-b581d09a38e5','NORMAL')
ON CONFLICT (id) DO NOTHING;

INSERT INTO public.user_profiles (id, account_id, role_type, school_id, contact_email, contact_phone, full_name, position_title, guide_code, status, created_at, updated_at) VALUES
  ('779eb566-5b81-59d9-b0e1-6a725eb0b951','ed4f2ee2-d84f-55ad-8c68-93ab3b1e29b2','SALES_STAFF',NULL,'sale.seed@seed.vn','+84931000001','Trần Sale Seed',NULL,NULL,'ACTIVE',NOW(),NOW()),
  ('6f07d4d6-0f8b-5744-9a10-a26f5943fca9','584580c1-c732-5c25-9b71-2811062d9916','TOUR_MANAGER',NULL,'tm.seed@seed.vn','+84931000002','Nguyễn Manager Seed',NULL,NULL,'ACTIVE',NOW(),NOW()),
  ('86758cb2-c764-5b9a-a12f-8e116aa74002','14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2','TOUR_OPERATOR_STAFF',NULL,'ops.seed@seed.vn','+84931000003','Lê Operator Seed',NULL,NULL,'ACTIVE',NOW(),NOW()),
  ('765cee19-d98b-5163-9aba-1e0365ee2b79','32ab9e96-e2a1-5422-a997-ac42de8d87c0','SCHOOL_REP','57fa2c8a-be20-5ae9-85ec-e2203d87ef47','schoolrep.seed@seed.vn','+84931000004','Phạm Hiệu Phó Seed','Hiệu phó',NULL,'ACTIVE',NOW(),NOW()),
  ('2b5748e5-9319-53f1-9b32-9fbc6f18f511','9f19b19f-9228-5c0c-8de8-e0d0a15e10c1','TOUR_GUIDE',NULL,'guide1.seed@seed.vn','+84931000005','Võ Hướng Dẫn 1',NULL,'HDV-GUIDE1','ACTIVE',NOW(),NOW()),
  ('9fe82bd0-3052-593b-bd1d-d1bfbd7c12c0','acf3b91f-c96a-5080-ac9c-e9c955421499','TEACHER',NULL,'teacher.seed@seed.vn','+84931000007','Hoàng Cô Chủ Nhiệm',NULL,NULL,'ACTIVE',NOW(),NOW()),
  ('4091c3a8-e530-5207-959e-80b19053a027','77c6a4d3-f714-5411-93d0-c14e937f6837','PARENT',NULL,'parent.demo@seed.vn','+84931000009','Phụ Huynh Demo',NULL,NULL,'ACTIVE',NOW(),NOW())
ON CONFLICT (id) DO UPDATE
SET status = 'ACTIVE', updated_at = NOW();

INSERT INTO public.tour_packages (id, base_price, created_at, created_by_staff_profile_id, description, duration_days, max_capacity, min_capacity, name, status, target_grade, updated_at)
VALUES ('0c46d52f-3194-5129-97c4-0bbba0606d91',850000,NOW(),'779eb566-5b81-59d9-b0e1-6a725eb0b951','Gói tham quan Bảo tàng Dân tộc học 1 ngày',1,90,20,'Tour Bảo tàng Dân tộc học','PUBLISHED','Khối 4',NOW())
ON CONFLICT (id) DO NOTHING;

-- ─── 3) Tour L — ONGOING + IN_PROGRESS, ngày = hôm nay ───
INSERT INTO public.bookings (
  id, status, created_at, updated_at, desired_tour_date, expected_student_count,
  sales_staff_profile_id, school_representative_profile_id, tour_package_id,
  version, academic_year, school_id, channel, confirmed_at
) VALUES (
  'a11e5000-0000-4000-8000-000000000001',
  'ONGOING',
  NOW() - INTERVAL '1 day',
  NOW(),
  CURRENT_DATE,
  4,
  '779eb566-5b81-59d9-b0e1-6a725eb0b951',
  '765cee19-d98b-5163-9aba-1e0365ee2b79',
  '0c46d52f-3194-5129-97c4-0bbba0606d91',
  0,
  '2025-2026',
  '57fa2c8a-be20-5ae9-85ec-e2203d87ef47',
  'ONLINE',
  NOW() - INTERVAL '1 day'
);

INSERT INTO public.booking_versions (
  id, created_at, updated_at, deposit_amount, number_of_students, price_per_student,
  deposit_percent, status, version_no, booking_id,
  number_of_vehicles, number_of_tour_guides, number_of_trackers
) VALUES (
  'a11e5000-0000-4000-8000-000000000002',
  NOW() - INTERVAL '1 day', NOW(),
  1020000, 4, 850000, 30, 'ACCEPTED', 1,
  'a11e5000-0000-4000-8000-000000000001',
  1, 1, 1
);

INSERT INTO public.contracts (id, status, created_at, updated_at, booking_version_id, signed_at)
VALUES (
  'a11e5000-0000-4000-8000-000000000003',
  'SIGNED',
  NOW() - INTERVAL '1 day', NOW(),
  'a11e5000-0000-4000-8000-000000000002',
  NOW() - INTERVAL '1 day'
);

INSERT INTO public.operation_plans (
  id, booking_id, booking_version_id, created_at, status, updated_at, planned_date,
  roster_locked_at, lead_operator_staff_profile_id, tracking_policy, prep_tasks, staff,
  insurance_documents, school_roster_confirmed_at, school_roster_confirmed_by,
  school_roster_confirmation_channel, parent_consent_package,
  pretrip_checklist_confirmed_at, pretrip_checklist_confirmed_by
) VALUES (
  'a11e5000-0000-4000-8000-000000000004',
  'a11e5000-0000-4000-8000-000000000001',
  'a11e5000-0000-4000-8000-000000000002',
  NOW() - INTERVAL '1 day',
  'IN_PROGRESS',
  NOW(),
  CURRENT_DATE,
  NOW() - INTERVAL '12 hours',
  '86758cb2-c764-5b9a-a12f-8e116aa74002',
  '{}'::jsonb,
  '[{"id":"a11e5000-0000-4000-8000-0000000000b1","title":"Chuẩn bị livestream","source":"MANUAL","status":"DONE","category":"OTHER","quantity":4,"important":true}]'::jsonb,
  '[{"accountId":"14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2","role":"TOUR_OPERATOR_STAFF","active":true,"claimedAt":null},{"accountId":"584580c1-c732-5c25-9b71-2811062d9916","role":"TOUR_MANAGER","active":true,"claimedAt":null}]'::jsonb,
  '[]'::jsonb,
  NOW() - INTERVAL '12 hours',
  '32ab9e96-e2a1-5422-a997-ac42de8d87c0',
  'PORTAL',
  '{"title":"Đồng thuận dữ liệu chuyến đi","version":"trip-consent-livestream","noticeText":"Xác nhận điều khoản vận hành.","scopeDescriptions":{"FACE_ATTENDANCE":"Điểm danh khuôn mặt.","LIVESTREAM_ACCESS":"Xem livestream chuyến đi."}}'::jsonb,
  NOW() - INTERVAL '6 hours',
  '14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2'
);

INSERT INTO public.operation_vehicles (
  id, operation_plan_id, vehicle_type, seat_capacity, plate_number,
  driver_name, driver_phone, created_at, updated_at, tour_guide_profile_id, external_label
) VALUES (
  'a11e5000-0000-4000-8000-000000000005',
  'a11e5000-0000-4000-8000-000000000004',
  'Xe 45 chỗ', 45, '51L-0001',
  'Tài xế Livestream Seed', '+84931000051',
  NOW() - INTERVAL '1 day', NOW(),
  '2b5748e5-9319-53f1-9b32-9fbc6f18f511',
  'Xe Livestream 01'
);

INSERT INTO public.roster_import_batches (
  id, booking_id, school_id, uploaded_by_account_id, file_name, file_hash, status,
  total_rows, success_rows, failed_rows, retention_expires_at, started_at, completed_at
) VALUES (
  'a11e5000-0000-4000-8000-000000000006',
  'a11e5000-0000-4000-8000-000000000001',
  '57fa2c8a-be20-5ae9-85ec-e2203d87ef47',
  '32ab9e96-e2a1-5422-a997-ac42de8d87c0',
  'livestream_roster.xlsx', 'seedhash-livestream', 'SUCCESS',
  4, 4, 0, CURRENT_DATE + INTERVAL '120 days', NOW() - INTERVAL '1 day', NOW() - INTERVAL '1 day'
);

-- Checkpoints: PICKUP departed → Bảo tàng (current) → ngoài trời → DROPOFF
INSERT INTO public.operation_checkpoints (
  id, operation_plan_id, sort_order, kind, activity_id, name, description,
  planned_start, latitude, longitude, created_at, updated_at
) VALUES
  ('a11e5000-0000-4000-8000-000000000010','a11e5000-0000-4000-8000-000000000004',0,'PICKUP',NULL,'Đón tại trường','Điểm danh đón — đã đóng',
   CURRENT_DATE + TIME '07:00',21.0025,105.8,NOW(),NOW()),
  ('a11e5000-0000-4000-8000-000000000011','a11e5000-0000-4000-8000-000000000004',1,'NORMAL','200e3e6f-cebc-5222-a2b1-569960153bc5','Bảo tàng','Livestream VEHICLE — điểm hiện tại',
   CURRENT_DATE + TIME '09:00',21.0409,105.7988,NOW(),NOW()),
  ('a11e5000-0000-4000-8000-000000000012','a11e5000-0000-4000-8000-000000000004',2,'NORMAL','acdfc974-61e2-5092-81d0-4af2336e3dfc','Sân chơi ngoài trời','Livestream TOUR — điểm tiếp theo',
   CURRENT_DATE + TIME '11:00',21.0409,105.7988,NOW(),NOW()),
  ('a11e5000-0000-4000-8000-000000000013','a11e5000-0000-4000-8000-000000000004',3,'DROPOFF',NULL,'Trả về trường',NULL,
   CURRENT_DATE + TIME '16:00',21.0025,105.8,NOW(),NOW());

INSERT INTO public.operation_plan_items (
  id, operation_plan_id, item_kind, anchor_checkpoint_id, activity_id, required,
  title, planned_start, planned_end, sort_order, created_at, updated_at,
  operation_vehicle_id, attendance_config, livestream_config
) VALUES
  (
    'a11e5000-0000-4000-8000-000000000020',
    'a11e5000-0000-4000-8000-000000000004',
    'ATTENDANCE',
    'a11e5000-0000-4000-8000-000000000010',
    NULL, true,
    'Điểm danh đón',
    CURRENT_DATE + TIME '07:00',
    CURRENT_DATE + TIME '07:30',
    0, NOW(), NOW(),
    'a11e5000-0000-4000-8000-000000000005',
    '{"perVehicle":true,"legType":"PICKUP","attendanceMode":"FACE","faceRecognitionRequired":true}'::jsonb,
    '{}'::jsonb
  ),
  (
    'a11e5000-0000-4000-8000-000000000022',
    'a11e5000-0000-4000-8000-000000000004',
    'LIVESTREAM',
    'a11e5000-0000-4000-8000-000000000011',
    '200e3e6f-cebc-5222-a2b1-569960153bc5', false,
    'Livestream bảo tàng (xe 51L-0001)',
    CURRENT_DATE + TIME '09:15',
    CURRENT_DATE + TIME '09:45',
    1, NOW(), NOW(),
    'a11e5000-0000-4000-8000-000000000005',
    '{}'::jsonb,
    '{"audienceScope":"VEHICLE","maxDurationMinutes":30}'::jsonb
  ),
  (
    'a11e5000-0000-4000-8000-000000000023',
    'a11e5000-0000-4000-8000-000000000004',
    'LIVESTREAM',
    'a11e5000-0000-4000-8000-000000000012',
    'acdfc974-61e2-5092-81d0-4af2336e3dfc', false,
    'Livestream sân chơi (cả đoàn)',
    CURRENT_DATE + TIME '11:15',
    CURRENT_DATE + TIME '11:35',
    2, NOW(), NOW(),
    NULL,
    '{}'::jsonb,
    '{"audienceScope":"TOUR","maxDurationMinutes":20}'::jsonb
  ),
  (
    'a11e5000-0000-4000-8000-000000000021',
    'a11e5000-0000-4000-8000-000000000004',
    'ATTENDANCE',
    'a11e5000-0000-4000-8000-000000000013',
    NULL, true,
    'Điểm danh trả',
    CURRENT_DATE + TIME '16:00',
    CURRENT_DATE + TIME '16:30',
    3, NOW(), NOW(),
    'a11e5000-0000-4000-8000-000000000005',
    '{"perVehicle":true,"legType":"DROPOFF","attendanceMode":"FACE","faceRecognitionRequired":true}'::jsonb,
    '{}'::jsonb
  );

INSERT INTO public.booking_roster_students (
  id, school_id, import_batch_id, row_number,
  full_name_encrypted, full_name_masked, date_of_birth_encrypted, gender,
  roster_identity_hash, class_name, normalized_class_name,
  parent_name_encrypted, parent_phone_encrypted, parent_phone_masked, parent_phone_hash,
  roster_status, retention_expires_at, operation_plan_id, created_at, updated_at
) VALUES
  ('a11e5000-0000-4000-8000-000000000030','57fa2c8a-be20-5ae9-85ec-e2203d87ef47','a11e5000-0000-4000-8000-000000000006',1,
   'Lê Minh An','Lê ***','2015-03-01','M','rih-L-0','5A','5a',
   'PH Lê Minh An','+84931000009','099***000','306d43fdf49e234ca5dd31f16f1c2415bd166984699fee5054eccda5ce8aa0d9',
   'ACTIVE',CURRENT_DATE + INTERVAL '120 days','a11e5000-0000-4000-8000-000000000004',NOW(),NOW()),
  ('a11e5000-0000-4000-8000-000000000031','57fa2c8a-be20-5ae9-85ec-e2203d87ef47','a11e5000-0000-4000-8000-000000000006',2,
   'Phạm Ngọc Hà','Phạm ***','2015-06-12','F','rih-L-1','5A','5a',
   'PH Phạm Ngọc Hà','+84931000009','099***001','306d43fdf49e234ca5dd31f16f1c2415bd166984699fee5054eccda5ce8aa0d9',
   'ACTIVE',CURRENT_DATE + INTERVAL '120 days','a11e5000-0000-4000-8000-000000000004',NOW(),NOW()),
  ('a11e5000-0000-4000-8000-000000000032','57fa2c8a-be20-5ae9-85ec-e2203d87ef47','a11e5000-0000-4000-8000-000000000006',3,
   'Trần Quốc Huy','Trần ***','2015-09-08','M','rih-L-2','5A','5a',
   'PH Trần Quốc Huy','+84931000009','099***002','306d43fdf49e234ca5dd31f16f1c2415bd166984699fee5054eccda5ce8aa0d9',
   'ACTIVE',CURRENT_DATE + INTERVAL '120 days','a11e5000-0000-4000-8000-000000000004',NOW(),NOW()),
  ('a11e5000-0000-4000-8000-000000000033','57fa2c8a-be20-5ae9-85ec-e2203d87ef47','a11e5000-0000-4000-8000-000000000006',4,
   'Võ Gia Linh','Võ ***','2015-11-20','F','rih-L-3','5A','5a',
   'PH Võ Gia Linh','+84931000009','099***003','306d43fdf49e234ca5dd31f16f1c2415bd166984699fee5054eccda5ce8aa0d9',
   'ACTIVE',CURRENT_DATE + INTERVAL '120 days','a11e5000-0000-4000-8000-000000000004',NOW(),NOW());

INSERT INTO public.operation_vehicle_rosters (
  id, operation_plan_id, operation_vehicle_id, roster_student_id,
  assigned_by_account_id, active, assigned_at, created_at, updated_at
) VALUES
  ('a11e5000-0000-4000-8000-000000000040','a11e5000-0000-4000-8000-000000000004','a11e5000-0000-4000-8000-000000000005','a11e5000-0000-4000-8000-000000000030','14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2',true,NOW(),NOW(),NOW()),
  ('a11e5000-0000-4000-8000-000000000041','a11e5000-0000-4000-8000-000000000004','a11e5000-0000-4000-8000-000000000005','a11e5000-0000-4000-8000-000000000031','14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2',true,NOW(),NOW(),NOW()),
  ('a11e5000-0000-4000-8000-000000000042','a11e5000-0000-4000-8000-000000000004','a11e5000-0000-4000-8000-000000000005','a11e5000-0000-4000-8000-000000000032','14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2',true,NOW(),NOW(),NOW()),
  ('a11e5000-0000-4000-8000-000000000043','a11e5000-0000-4000-8000-000000000004','a11e5000-0000-4000-8000-000000000005','a11e5000-0000-4000-8000-000000000033','14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2',true,NOW(),NOW(),NOW());

INSERT INTO public.booking_roster_accompanying (
  id, school_id, import_batch_id, operation_plan_id, row_number, participant_role,
  full_name_encrypted, full_name_masked, phone_encrypted, phone_masked, accompanying_identity_hash,
  assigned_class_name, operation_vehicle_id, roster_status, account_provision_status,
  retention_expires_at, account_id, user_profile_id, created_at, updated_at
) VALUES
  ('a11e5000-0000-4000-8000-000000000050','57fa2c8a-be20-5ae9-85ec-e2203d87ef47','a11e5000-0000-4000-8000-000000000006',
   'a11e5000-0000-4000-8000-000000000004',1,'HOMEROOM_TEACHER',
   'Hoàng Cô Chủ Nhiệm','Hoàng ***','+84931000007','093***007','aih-L-T',
   '5A','a11e5000-0000-4000-8000-000000000005','ACTIVE','LINKED_EXISTING',
   CURRENT_DATE + INTERVAL '120 days','acf3b91f-c96a-5080-ac9c-e9c955421499','9fe82bd0-3052-593b-bd1d-d1bfbd7c12c0',NOW(),NOW()),
  ('a11e5000-0000-4000-8000-000000000051','57fa2c8a-be20-5ae9-85ec-e2203d87ef47','a11e5000-0000-4000-8000-000000000006',
   'a11e5000-0000-4000-8000-000000000004',2,'TOUR_GUIDE',
   'Võ Hướng Dẫn 1','Võ ***','+84931000005','093***005','aih-L-G',
   '5A','a11e5000-0000-4000-8000-000000000005','ACTIVE','LINKED_EXISTING',
   CURRENT_DATE + INTERVAL '120 days','9f19b19f-9228-5c0c-8de8-e0d0a15e10c1','2b5748e5-9319-53f1-9b32-9fbc6f18f511',NOW(),NOW());

INSERT INTO public.trip_field_grants (
  id, account_id, operation_plan_id, accompanying_id, participant_role,
  operation_vehicle_id, vehicle_scope, capabilities, status, starts_at, expires_at, created_at, updated_at
) VALUES
  (
    'a11e5000-0000-4000-8000-000000000054',
    '9f19b19f-9228-5c0c-8de8-e0d0a15e10c1',
    'a11e5000-0000-4000-8000-000000000004',
    'a11e5000-0000-4000-8000-000000000051',
    'TOUR_GUIDE',
    'a11e5000-0000-4000-8000-000000000005',
    'ASSIGNED_VEHICLE',
    '["LIVESTREAM_PUBLISH","LIVESTREAM_VIEW","ATTENDANCE_OPERATE","FACE_ATTENDANCE_OPERATE","FACE_ENROLLMENT_CAPTURE","MEDIA_UPLOAD"]'::jsonb,
    'ACTIVE', NOW() - INTERVAL '2 hours', CURRENT_DATE + INTERVAL '1 day', NOW(), NOW()
  );

INSERT INTO public.parent_links (
  id, link_type, parent_profile_id, parent_user_id, roster_student_id,
  operation_plan_id, school_id, status, link_status, student_display_name,
  relationship, linked_at, created_at, updated_at
) VALUES
  ('a11e5000-0000-4000-8000-000000000060','TRIP','4091c3a8-e530-5207-959e-80b19053a027','77c6a4d3-f714-5411-93d0-c14e937f6837',
   'a11e5000-0000-4000-8000-000000000030','a11e5000-0000-4000-8000-000000000004',
   '57fa2c8a-be20-5ae9-85ec-e2203d87ef47','ACTIVE','ACTIVE','Lê Minh An','Cha/Mẹ',NOW(),NOW(),NOW()),
  ('a11e5000-0000-4000-8000-000000000061','TRIP','4091c3a8-e530-5207-959e-80b19053a027','77c6a4d3-f714-5411-93d0-c14e937f6837',
   'a11e5000-0000-4000-8000-000000000031','a11e5000-0000-4000-8000-000000000004',
   '57fa2c8a-be20-5ae9-85ec-e2203d87ef47','ACTIVE','ACTIVE','Phạm Ngọc Hà','Cha/Mẹ',NOW(),NOW(),NOW()),
  ('a11e5000-0000-4000-8000-000000000062','TRIP','4091c3a8-e530-5207-959e-80b19053a027','77c6a4d3-f714-5411-93d0-c14e937f6837',
   'a11e5000-0000-4000-8000-000000000032','a11e5000-0000-4000-8000-000000000004',
   '57fa2c8a-be20-5ae9-85ec-e2203d87ef47','ACTIVE','ACTIVE','Trần Quốc Huy','Cha/Mẹ',NOW(),NOW(),NOW()),
  ('a11e5000-0000-4000-8000-000000000063','TRIP','4091c3a8-e530-5207-959e-80b19053a027','77c6a4d3-f714-5411-93d0-c14e937f6837',
   'a11e5000-0000-4000-8000-000000000033','a11e5000-0000-4000-8000-000000000004',
   '57fa2c8a-be20-5ae9-85ec-e2203d87ef47','ACTIVE','ACTIVE','Võ Gia Linh','Cha/Mẹ',NOW(),NOW(),NOW());

INSERT INTO public.authorization_records (
  id, operation_plan_id, roster_student_id, scope, authorized,
  confirmation_channel, confirmation_note, confirmed_by, confirmed_at, created_at
) VALUES
  ('a11e5000-0000-4000-8000-000000000070','a11e5000-0000-4000-8000-000000000004','a11e5000-0000-4000-8000-000000000030','FACE_ATTENDANCE',true,'PARENT_ONLINE','Đồng ý điểm danh khuôn mặt','77c6a4d3-f714-5411-93d0-c14e937f6837',NOW(),NOW()),
  ('a11e5000-0000-4000-8000-000000000071','a11e5000-0000-4000-8000-000000000004','a11e5000-0000-4000-8000-000000000031','FACE_ATTENDANCE',true,'PARENT_ONLINE','Đồng ý điểm danh khuôn mặt','77c6a4d3-f714-5411-93d0-c14e937f6837',NOW(),NOW()),
  ('a11e5000-0000-4000-8000-000000000072','a11e5000-0000-4000-8000-000000000004','a11e5000-0000-4000-8000-000000000032','FACE_ATTENDANCE',true,'PARENT_ONLINE','Đồng ý điểm danh khuôn mặt','77c6a4d3-f714-5411-93d0-c14e937f6837',NOW(),NOW()),
  ('a11e5000-0000-4000-8000-000000000073','a11e5000-0000-4000-8000-000000000004','a11e5000-0000-4000-8000-000000000033','FACE_ATTENDANCE',true,'PARENT_ONLINE','Đồng ý điểm danh khuôn mặt','77c6a4d3-f714-5411-93d0-c14e937f6837',NOW(),NOW()),
  ('a11e5000-0000-4000-8000-000000000080','a11e5000-0000-4000-8000-000000000004','a11e5000-0000-4000-8000-000000000030','LIVESTREAM_ACCESS',true,'PARENT_ONLINE','Đồng ý xem livestream','77c6a4d3-f714-5411-93d0-c14e937f6837',NOW(),NOW()),
  ('a11e5000-0000-4000-8000-000000000081','a11e5000-0000-4000-8000-000000000004','a11e5000-0000-4000-8000-000000000031','LIVESTREAM_ACCESS',true,'PARENT_ONLINE','Đồng ý xem livestream','77c6a4d3-f714-5411-93d0-c14e937f6837',NOW(),NOW()),
  ('a11e5000-0000-4000-8000-000000000082','a11e5000-0000-4000-8000-000000000004','a11e5000-0000-4000-8000-000000000032','LIVESTREAM_ACCESS',true,'PARENT_ONLINE','Đồng ý xem livestream','77c6a4d3-f714-5411-93d0-c14e937f6837',NOW(),NOW()),
  ('a11e5000-0000-4000-8000-000000000083','a11e5000-0000-4000-8000-000000000004','a11e5000-0000-4000-8000-000000000033','LIVESTREAM_ACCESS',true,'PARENT_ONLINE','Đồng ý xem livestream','77c6a4d3-f714-5411-93d0-c14e937f6837',NOW(),NOW());

-- Pickup CLOSED (4/4 PRESENT) — điều kiện mở livestream
INSERT INTO public.attendance_sessions (
  id, tour_id, school_id, session_type, status,
  started_by, closed_by, started_at, closed_at, summary,
  created_at, updated_at,
  operation_checkpoint_id, operation_vehicle_id, operation_plan_item_id, session_name
) VALUES (
  'a11e5000-0000-4000-8000-000000000090',
  'a11e5000-0000-4000-8000-000000000004',
  '57fa2c8a-be20-5ae9-85ec-e2203d87ef47',
  'FACE', 'CLOSED',
  '9f19b19f-9228-5c0c-8de8-e0d0a15e10c1',
  '9f19b19f-9228-5c0c-8de8-e0d0a15e10c1',
  NOW() - INTERVAL '90 minutes',
  NOW() - INTERVAL '80 minutes',
  '{"total":4,"present":4,"absent":0,"late":0,"pending":0}'::jsonb,
  NOW() - INTERVAL '90 minutes',
  NOW() - INTERVAL '80 minutes',
  'a11e5000-0000-4000-8000-000000000010',
  'a11e5000-0000-4000-8000-000000000005',
  'a11e5000-0000-4000-8000-000000000020',
  'Điểm danh đón'
);

INSERT INTO public.attendance_records (
  id, session_id, student_id, final_status, method, confidence,
  recorded_at, created_at, updated_at, checkpoint_id
) VALUES
  ('a11e5000-0000-4000-8000-000000000091','a11e5000-0000-4000-8000-000000000090','a11e5000-0000-4000-8000-000000000030','PRESENT','FACE_RECOGNITION',0.91,NOW() - INTERVAL '85 minutes',NOW(),NOW(),'a11e5000-0000-4000-8000-000000000010'),
  ('a11e5000-0000-4000-8000-000000000092','a11e5000-0000-4000-8000-000000000090','a11e5000-0000-4000-8000-000000000031','PRESENT','FACE_RECOGNITION',0.91,NOW() - INTERVAL '85 minutes',NOW(),NOW(),'a11e5000-0000-4000-8000-000000000010'),
  ('a11e5000-0000-4000-8000-000000000093','a11e5000-0000-4000-8000-000000000090','a11e5000-0000-4000-8000-000000000032','PRESENT','FACE_RECOGNITION',0.91,NOW() - INTERVAL '85 minutes',NOW(),NOW(),'a11e5000-0000-4000-8000-000000000010'),
  ('a11e5000-0000-4000-8000-000000000094','a11e5000-0000-4000-8000-000000000090','a11e5000-0000-4000-8000-000000000033','PRESENT','FACE_RECOGNITION',0.91,NOW() - INTERVAL '85 minutes',NOW(),NOW(),'a11e5000-0000-4000-8000-000000000010');

INSERT INTO public.vehicle_journeys (
  id, operation_plan_id, operation_vehicle_id, service_date, status,
  departed_at, arrived_at, started_by_account_id, version, created_at, updated_at
) VALUES (
  'a11e5000-0000-4000-8000-0000000000a0',
  'a11e5000-0000-4000-8000-000000000004',
  'a11e5000-0000-4000-8000-000000000005',
  CURRENT_DATE,
  'AT_CHECKPOINT',
  NOW() - INTERVAL '80 minutes',
  NOW() - INTERVAL '20 minutes',
  '9f19b19f-9228-5c0c-8de8-e0d0a15e10c1',
  0, NOW(), NOW()
);

INSERT INTO public.operation_checkpoint_events (
  id, journey_id, checkpoint_id, actor_account_id, event_type, source,
  idempotency_key, occurred_at, created_at
) VALUES
  ('a11e5000-0000-4000-8000-0000000000a1',
   'a11e5000-0000-4000-8000-0000000000a0',
   'a11e5000-0000-4000-8000-000000000010',
   '9f19b19f-9228-5c0c-8de8-e0d0a15e10c1',
   'DEPARTURE', 'GUIDE',
   'seed-tour-l-pickup-depart',
   NOW() - INTERVAL '80 minutes', NOW()),
  ('a11e5000-0000-4000-8000-0000000000a2',
   'a11e5000-0000-4000-8000-0000000000a0',
   'a11e5000-0000-4000-8000-000000000011',
   '9f19b19f-9228-5c0c-8de8-e0d0a15e10c1',
   'ARRIVAL', 'GUIDE',
   'seed-tour-l-museum-arrive',
   NOW() - INTERVAL '20 minutes', NOW());

COMMIT;

-- ─── Verify ───
SELECT
  b.id AS booking_id,
  b.status AS booking_status,
  b.desired_tour_date,
  op.id AS plan_id,
  op.status AS plan_status,
  op.planned_date,
  ov.plate_number,
  ov.tour_guide_profile_id
FROM public.bookings b
JOIN public.operation_plans op ON op.booking_id = b.id
JOIN public.operation_vehicles ov ON ov.operation_plan_id = op.id
WHERE op.id = 'a11e5000-0000-4000-8000-000000000004';

SELECT item_kind, title, livestream_config
FROM public.operation_plan_items
WHERE operation_plan_id = 'a11e5000-0000-4000-8000-000000000004'
ORDER BY sort_order;

-- Kỳ vọng:
-- booking_status = ONGOING
-- desired_tour_date / planned_date = CURRENT_DATE
-- plan_status = IN_PROGRESS
-- plate = 51L-0001, guide = Võ Hướng Dẫn 1 (guide1)
-- Guide app: tab Đang chạy → mở livestream item …000022 tại Bảo tàng
