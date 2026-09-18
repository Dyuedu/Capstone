-- =====================================================================
-- VentourKids — SEED: Tour SẮP TỚI dành cho TEACHER (GVCN)
--
-- Mục đích:
--   - Teacher thấy tour ở tab "Sắp tới"
--   - Có thể xem lịch trình + đăng ký khuôn mặt (prep)
--   - KHÔNG điểm danh / vận hành đến ngày đi
--
-- Login TEACHER: teacher.seed@seed.vn / 123456
-- (cũng gán guide1 để lịch trình xe đầy đủ)
--
-- tourId:    c11e9000-0000-4000-8000-000000000004
-- vehicleId: c11e9000-0000-4000-8000-000000000005
-- Ngày đi:   CURRENT_DATE + 5
-- Status:    booking CONFIRMED + plan READY
--
-- Chạy: psql <conn> -f 06-Testing/seed_data_example/seed_upcoming_tour_teacher.sql
-- =====================================================================

ROLLBACK;
BEGIN;

DELETE FROM public.trip_field_grants
WHERE id IN (
  'c11e9000-0000-4000-8000-000000000053',
  'c11e9000-0000-4000-8000-000000000054'
);

DELETE FROM public.authorization_records
WHERE operation_plan_id = 'c11e9000-0000-4000-8000-000000000004';

DELETE FROM public.parent_links
WHERE operation_plan_id = 'c11e9000-0000-4000-8000-000000000004';

DELETE FROM public.booking_roster_accompanying
WHERE operation_plan_id = 'c11e9000-0000-4000-8000-000000000004';

DELETE FROM public.operation_vehicle_rosters
WHERE operation_plan_id = 'c11e9000-0000-4000-8000-000000000004';

DELETE FROM public.booking_roster_students
WHERE operation_plan_id = 'c11e9000-0000-4000-8000-000000000004';

DELETE FROM public.operation_plan_items
WHERE operation_plan_id = 'c11e9000-0000-4000-8000-000000000004';

DELETE FROM public.operation_checkpoints
WHERE operation_plan_id = 'c11e9000-0000-4000-8000-000000000004';

DELETE FROM public.operation_vehicles
WHERE operation_plan_id = 'c11e9000-0000-4000-8000-000000000004';

DELETE FROM public.roster_import_batches
WHERE id = 'c11e9000-0000-4000-8000-000000000006';

DELETE FROM public.operation_plans
WHERE id = 'c11e9000-0000-4000-8000-000000000004';

DELETE FROM public.contracts
WHERE id = 'c11e9000-0000-4000-8000-000000000003';

DELETE FROM public.booking_versions
WHERE id = 'c11e9000-0000-4000-8000-000000000002';

DELETE FROM public.bookings
WHERE id = 'c11e9000-0000-4000-8000-000000000001';

INSERT INTO public.accounts (id, phone_number, email, username, password_hash, full_name, status, auth_provider, terms_accepted_at, terms_version, created_at, updated_at) VALUES
  ('ed4f2ee2-d84f-55ad-8c68-93ab3b1e29b2','+84931000001','sale.seed@seed.vn','sale.seed','$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu','Trần Sale Seed','ACTIVE','LOCAL',NOW(),'2026',NOW(),NOW()),
  ('584580c1-c732-5c25-9b71-2811062d9916','+84931000002','tm.seed@seed.vn','tm.seed','$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu','Nguyễn Manager Seed','ACTIVE','LOCAL',NOW(),'2026',NOW(),NOW()),
  ('14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2','+84931000003','ops.seed@seed.vn','ops.seed','$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu','Lê Operator Seed','ACTIVE','LOCAL',NOW(),'2026',NOW(),NOW()),
  ('32ab9e96-e2a1-5422-a997-ac42de8d87c0','+84931000004','schoolrep.seed@seed.vn','schoolrep.seed','$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu','Phạm Hiệu Phó Seed','ACTIVE','LOCAL',NOW(),'2026',NOW(),NOW()),
  ('9f19b19f-9228-5c0c-8de8-e0d0a15e10c1','+84931000005','guide1.seed@seed.vn','guide1.seed','$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu','Võ Hướng Dẫn 1','ACTIVE','LOCAL',NOW(),'2026',NOW(),NOW()),
  ('acf3b91f-c96a-5080-ac9c-e9c955421499','+84931000007','teacher.seed@seed.vn','teacher.seed','$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu','Hoàng Cô Chủ Nhiệm','ACTIVE','LOCAL',NOW(),'2026',NOW(),NOW())
ON CONFLICT (id) DO NOTHING;

INSERT INTO public.account_roles (account_id, role_id, assigned_at)
SELECT a.id, r.id, NOW()
FROM (VALUES
  ('ed4f2ee2-d84f-55ad-8c68-93ab3b1e29b2'::uuid, 'SALES_STAFF'),
  ('584580c1-c732-5c25-9b71-2811062d9916'::uuid, 'TOUR_MANAGER'),
  ('14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2'::uuid, 'TOUR_OPERATOR_STAFF'),
  ('32ab9e96-e2a1-5422-a997-ac42de8d87c0'::uuid, 'SCHOOL_REPRESENTATIVE'),
  ('9f19b19f-9228-5c0c-8de8-e0d0a15e10c1'::uuid, 'TOUR_GUIDE'),
  ('acf3b91f-c96a-5080-ac9c-e9c955421499'::uuid, 'TEACHER')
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
  ('200e3e6f-cebc-5222-a2b1-569960153bc5',NOW(),'Tham quan bảo tàng dân tộc học','Tham quan Bảo tàng','ACTIVE',NOW(),'27be8245-6896-51f2-82f1-b581d09a38e5','NORMAL')
ON CONFLICT (id) DO NOTHING;

INSERT INTO public.user_profiles (id, account_id, role_type, school_id, contact_email, contact_phone, full_name, position_title, guide_code, status, created_at, updated_at) VALUES
  ('779eb566-5b81-59d9-b0e1-6a725eb0b951','ed4f2ee2-d84f-55ad-8c68-93ab3b1e29b2','SALES_STAFF',NULL,'sale.seed@seed.vn','+84931000001','Trần Sale Seed',NULL,NULL,'ACTIVE',NOW(),NOW()),
  ('6f07d4d6-0f8b-5744-9a10-a26f5943fca9','584580c1-c732-5c25-9b71-2811062d9916','TOUR_MANAGER',NULL,'tm.seed@seed.vn','+84931000002','Nguyễn Manager Seed',NULL,NULL,'ACTIVE',NOW(),NOW()),
  ('86758cb2-c764-5b9a-a12f-8e116aa74002','14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2','TOUR_OPERATOR_STAFF',NULL,'ops.seed@seed.vn','+84931000003','Lê Operator Seed',NULL,NULL,'ACTIVE',NOW(),NOW()),
  ('765cee19-d98b-5163-9aba-1e0365ee2b79','32ab9e96-e2a1-5422-a997-ac42de8d87c0','SCHOOL_REP','57fa2c8a-be20-5ae9-85ec-e2203d87ef47','schoolrep.seed@seed.vn','+84931000004','Phạm Hiệu Phó Seed','Hiệu phó',NULL,'ACTIVE',NOW(),NOW()),
  ('2b5748e5-9319-53f1-9b32-9fbc6f18f511','9f19b19f-9228-5c0c-8de8-e0d0a15e10c1','TOUR_GUIDE',NULL,'guide1.seed@seed.vn','+84931000005','Võ Hướng Dẫn 1',NULL,'HDV-GUIDE1','ACTIVE',NOW(),NOW()),
  ('9fe82bd0-3052-593b-bd1d-d1bfbd7c12c0','acf3b91f-c96a-5080-ac9c-e9c955421499','TEACHER',NULL,'teacher.seed@seed.vn','+84931000007','Hoàng Cô Chủ Nhiệm',NULL,NULL,'ACTIVE',NOW(),NOW())
ON CONFLICT (id) DO UPDATE
SET status = 'ACTIVE', updated_at = NOW();

INSERT INTO public.tour_packages (id, base_price, created_at, created_by_staff_profile_id, description, duration_days, max_capacity, min_capacity, name, status, target_grade, updated_at)
VALUES ('0c46d52f-3194-5129-97c4-0bbba0606d91',850000,NOW(),'779eb566-5b81-59d9-b0e1-6a725eb0b951','Gói tham quan Bảo tàng Dân tộc học 1 ngày',1,90,20,'Tour Bảo tàng Dân tộc học','PUBLISHED','Khối 4',NOW())
ON CONFLICT (id) DO NOTHING;

-- Tour T — CONFIRMED + READY, ngày = hôm nay + 5 (trong cửa sổ Sắp tới 30 ngày + prep face ~7 ngày)
INSERT INTO public.bookings (
  id, status, created_at, updated_at, desired_tour_date, expected_student_count,
  sales_staff_profile_id, school_representative_profile_id, tour_package_id,
  version, academic_year, school_id, channel, confirmed_at
) VALUES (
  'c11e9000-0000-4000-8000-000000000001',
  'CONFIRMED',
  NOW() - INTERVAL '1 day',
  NOW(),
  CURRENT_DATE + 5,
  3,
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
  'c11e9000-0000-4000-8000-000000000002',
  NOW() - INTERVAL '1 day', NOW(),
  765000, 3, 850000, 30, 'ACCEPTED', 1,
  'c11e9000-0000-4000-8000-000000000001',
  1, 1, 0
);

INSERT INTO public.contracts (id, status, created_at, updated_at, booking_version_id, signed_at)
VALUES (
  'c11e9000-0000-4000-8000-000000000003',
  'SIGNED',
  NOW() - INTERVAL '1 day', NOW(),
  'c11e9000-0000-4000-8000-000000000002',
  NOW() - INTERVAL '1 day'
);

INSERT INTO public.operation_plans (
  id, booking_id, booking_version_id, created_at, status, updated_at, planned_date,
  roster_locked_at, lead_operator_staff_profile_id, tracking_policy, prep_tasks, staff,
  insurance_documents, school_roster_confirmed_at, school_roster_confirmed_by,
  school_roster_confirmation_channel, parent_consent_package,
  pretrip_checklist_confirmed_at, pretrip_checklist_confirmed_by
) VALUES (
  'c11e9000-0000-4000-8000-000000000004',
  'c11e9000-0000-4000-8000-000000000001',
  'c11e9000-0000-4000-8000-000000000002',
  NOW() - INTERVAL '1 day',
  'READY',
  NOW(),
  CURRENT_DATE + 5,
  NOW() - INTERVAL '12 hours',
  '86758cb2-c764-5b9a-a12f-8e116aa74002',
  '{}'::jsonb,
  '[{"id":"c11e9000-0000-4000-8000-0000000000a1","title":"GVCN chuẩn bị HS trên xe","source":"MANUAL","status":"DONE","category":"OTHER","quantity":3,"important":true}]'::jsonb,
  '[{"accountId":"14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2","role":"TOUR_OPERATOR_STAFF","active":true,"claimedAt":null},{"accountId":"584580c1-c732-5c25-9b71-2811062d9916","role":"TOUR_MANAGER","active":true,"claimedAt":null}]'::jsonb,
  '[]'::jsonb,
  NOW() - INTERVAL '12 hours',
  '32ab9e96-e2a1-5422-a997-ac42de8d87c0',
  'PORTAL',
  '{"title":"Đồng thuận dữ liệu chuyến đi","version":"trip-consent-teacher-upcoming","noticeText":"Xác nhận điều khoản vận hành.","scopeDescriptions":{"FACE_ATTENDANCE":"Điểm danh khuôn mặt."}}'::jsonb,
  NOW() - INTERVAL '6 hours',
  '14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2'
);

INSERT INTO public.operation_vehicles (
  id, operation_plan_id, vehicle_type, seat_capacity, plate_number,
  driver_name, driver_phone, created_at, updated_at, tour_guide_profile_id, external_label
) VALUES (
  'c11e9000-0000-4000-8000-000000000005',
  'c11e9000-0000-4000-8000-000000000004',
  'Xe 45 chỗ', 45, '29B-TC.05',
  'Tài xế Teacher Upcoming', '+84931000035',
  NOW() - INTERVAL '1 day', NOW(),
  '2b5748e5-9319-53f1-9b32-9fbc6f18f511',
  'Xe GVCN Sắp tới'
);

INSERT INTO public.roster_import_batches (
  id, booking_id, school_id, uploaded_by_account_id, file_name, file_hash, status,
  total_rows, success_rows, failed_rows, retention_expires_at, started_at, completed_at
) VALUES (
  'c11e9000-0000-4000-8000-000000000006',
  'c11e9000-0000-4000-8000-000000000001',
  '57fa2c8a-be20-5ae9-85ec-e2203d87ef47',
  '32ab9e96-e2a1-5422-a997-ac42de8d87c0',
  'teacher_upcoming_roster.xlsx', 'seedhash-teacher-up', 'SUCCESS',
  3, 3, 0, CURRENT_DATE + INTERVAL '120 days', NOW() - INTERVAL '1 day', NOW() - INTERVAL '1 day'
);

INSERT INTO public.operation_checkpoints (
  id, operation_plan_id, sort_order, kind, activity_id, name, description,
  planned_start, latitude, longitude, created_at, updated_at
) VALUES
  ('c11e9000-0000-4000-8000-000000000011','c11e9000-0000-4000-8000-000000000004',0,'PICKUP',NULL,'Đón tại trường','Sắp tới — GVCN chuẩn bị',
   (CURRENT_DATE + 5) + TIME '07:00',21.0025,105.8,NOW(),NOW()),
  ('c11e9000-0000-4000-8000-000000000012','c11e9000-0000-4000-8000-000000000004',1,'NORMAL','200e3e6f-cebc-5222-a2b1-569960153bc5','Bảo tàng Dân tộc học',NULL,
   (CURRENT_DATE + 5) + TIME '08:30',21.0409,105.7988,NOW(),NOW()),
  ('c11e9000-0000-4000-8000-000000000015','c11e9000-0000-4000-8000-000000000004',2,'DROPOFF',NULL,'Trả về trường',NULL,
   (CURRENT_DATE + 5) + TIME '16:00',21.0025,105.8,NOW(),NOW());

INSERT INTO public.operation_plan_items (
  id, operation_plan_id, item_kind, anchor_checkpoint_id, activity_id, required,
  title, planned_start, planned_end, sort_order, created_at, updated_at,
  operation_vehicle_id, attendance_config, livestream_config
) VALUES
  (
    'c11e9000-0000-4000-8000-000000000021',
    'c11e9000-0000-4000-8000-000000000004',
    'ATTENDANCE',
    'c11e9000-0000-4000-8000-000000000011',
    NULL, true,
    'Điểm danh đón (teacher upcoming)',
    (CURRENT_DATE + 5) + TIME '07:00',
    (CURRENT_DATE + 5) + TIME '07:30',
    0, NOW(), NOW(),
    'c11e9000-0000-4000-8000-000000000005',
    '{"perVehicle":true,"legType":"PICKUP","attendanceMode":"FACE","faceRecognitionRequired":true}'::jsonb,
    '{}'::jsonb
  ),
  (
    'c11e9000-0000-4000-8000-000000000024',
    'c11e9000-0000-4000-8000-000000000004',
    'ATTENDANCE',
    'c11e9000-0000-4000-8000-000000000015',
    NULL, true,
    'Điểm danh trả (teacher upcoming)',
    (CURRENT_DATE + 5) + TIME '16:00',
    (CURRENT_DATE + 5) + TIME '16:30',
    1, NOW(), NOW(),
    'c11e9000-0000-4000-8000-000000000005',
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
  ('c11e9000-0000-4000-8000-000000000031','57fa2c8a-be20-5ae9-85ec-e2203d87ef47','c11e9000-0000-4000-8000-000000000006',1,
   'Nguyễn GVCN An','Nguyễn ***','2016-03-15','M','rih-tu-0','4A','4a',
   'PH Nguyễn GVCN','+84931000009','099***000','306d43fdf49e234ca5dd31f16f1c2415bd166984699fee5054eccda5ce8aa0d9',
   'ACTIVE',CURRENT_DATE + INTERVAL '120 days','c11e9000-0000-4000-8000-000000000004',NOW(),NOW()),
  ('c11e9000-0000-4000-8000-000000000032','57fa2c8a-be20-5ae9-85ec-e2203d87ef47','c11e9000-0000-4000-8000-000000000006',2,
   'Trần GVCN Bình','Trần ***','2016-07-20','F','rih-tu-1','4A','4a',
   'PH Trần GVCN','+84931000009','099***001','306d43fdf49e234ca5dd31f16f1c2415bd166984699fee5054eccda5ce8aa0d9',
   'ACTIVE',CURRENT_DATE + INTERVAL '120 days','c11e9000-0000-4000-8000-000000000004',NOW(),NOW()),
  ('c11e9000-0000-4000-8000-000000000033','57fa2c8a-be20-5ae9-85ec-e2203d87ef47','c11e9000-0000-4000-8000-000000000006',3,
   'Lê GVCN Cường','Lê ***','2016-11-05','M','rih-tu-2','4A','4a',
   'PH Lê GVCN','+84931000009','099***002','306d43fdf49e234ca5dd31f16f1c2415bd166984699fee5054eccda5ce8aa0d9',
   'ACTIVE',CURRENT_DATE + INTERVAL '120 days','c11e9000-0000-4000-8000-000000000004',NOW(),NOW());

INSERT INTO public.operation_vehicle_rosters (
  id, operation_plan_id, operation_vehicle_id, roster_student_id,
  assigned_by_account_id, active, assigned_at, created_at, updated_at
) VALUES
  ('c11e9000-0000-4000-8000-000000000041','c11e9000-0000-4000-8000-000000000004','c11e9000-0000-4000-8000-000000000005','c11e9000-0000-4000-8000-000000000031','14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2',true,NOW(),NOW(),NOW()),
  ('c11e9000-0000-4000-8000-000000000042','c11e9000-0000-4000-8000-000000000004','c11e9000-0000-4000-8000-000000000005','c11e9000-0000-4000-8000-000000000032','14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2',true,NOW(),NOW(),NOW()),
  ('c11e9000-0000-4000-8000-000000000043','c11e9000-0000-4000-8000-000000000004','c11e9000-0000-4000-8000-000000000005','c11e9000-0000-4000-8000-000000000033','14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2',true,NOW(),NOW(),NOW());

-- GVCN + Guide trên cùng xe
INSERT INTO public.booking_roster_accompanying (
  id, school_id, import_batch_id, operation_plan_id, row_number, participant_role,
  full_name_encrypted, full_name_masked, phone_encrypted, phone_masked, accompanying_identity_hash,
  assigned_class_name, operation_vehicle_id, roster_status, account_provision_status,
  retention_expires_at, account_id, user_profile_id, created_at, updated_at
) VALUES
  ('c11e9000-0000-4000-8000-000000000051','57fa2c8a-be20-5ae9-85ec-e2203d87ef47','c11e9000-0000-4000-8000-000000000006',
   'c11e9000-0000-4000-8000-000000000004',1,'HOMEROOM_TEACHER',
   'Hoàng Cô Chủ Nhiệm','Hoàng ***','+84931000007','093***007','aih-tu-T',
   '4A','c11e9000-0000-4000-8000-000000000005','ACTIVE','LINKED_EXISTING',
   CURRENT_DATE + INTERVAL '120 days','acf3b91f-c96a-5080-ac9c-e9c955421499','9fe82bd0-3052-593b-bd1d-d1bfbd7c12c0',NOW(),NOW()),
  ('c11e9000-0000-4000-8000-000000000052','57fa2c8a-be20-5ae9-85ec-e2203d87ef47','c11e9000-0000-4000-8000-000000000006',
   'c11e9000-0000-4000-8000-000000000004',2,'TOUR_GUIDE',
   'Võ Hướng Dẫn 1','Võ ***','+84931000005','093***005','aih-tu-G',
   '4A','c11e9000-0000-4000-8000-000000000005','ACTIVE','LINKED_EXISTING',
   CURRENT_DATE + INTERVAL '120 days','9f19b19f-9228-5c0c-8de8-e0d0a15e10c1','2b5748e5-9319-53f1-9b32-9fbc6f18f511',NOW(),NOW());

INSERT INTO public.trip_field_grants (
  id, account_id, operation_plan_id, accompanying_id, participant_role,
  operation_vehicle_id, vehicle_scope, capabilities, status, starts_at, expires_at, created_at, updated_at
) VALUES
  (
    'c11e9000-0000-4000-8000-000000000053',
    'acf3b91f-c96a-5080-ac9c-e9c955421499',
    'c11e9000-0000-4000-8000-000000000004',
    'c11e9000-0000-4000-8000-000000000051',
    'HOMEROOM_TEACHER',
    'c11e9000-0000-4000-8000-000000000005',
    'ASSIGNED_VEHICLE',
    '["FACE_ENROLLMENT_CAPTURE","FACE_ATTENDANCE_OPERATE","LIVESTREAM_VIEW","MEDIA_UPLOAD"]'::jsonb,
    'ACTIVE', NOW() - INTERVAL '1 day', CURRENT_DATE + INTERVAL '120 days', NOW(), NOW()
  ),
  (
    'c11e9000-0000-4000-8000-000000000054',
    '9f19b19f-9228-5c0c-8de8-e0d0a15e10c1',
    'c11e9000-0000-4000-8000-000000000004',
    'c11e9000-0000-4000-8000-000000000052',
    'TOUR_GUIDE',
    'c11e9000-0000-4000-8000-000000000005',
    'ASSIGNED_VEHICLE',
    '["LIVESTREAM_VIEW","ATTENDANCE_OPERATE","MEDIA_UPLOAD"]'::jsonb,
    'ACTIVE', NOW() - INTERVAL '1 day', CURRENT_DATE + INTERVAL '120 days', NOW(), NOW()
  );

-- PH đã đồng thuận FACE nhưng CHƯA có face_embedding → Teacher thấy trong "Đăng ký khuôn mặt"
-- confirmed_by = parent.demo account (có trong seed_data / livestream); nếu chưa có thì NULL vẫn OK
INSERT INTO public.accounts (id, phone_number, email, username, password_hash, full_name, status, auth_provider, terms_accepted_at, terms_version, created_at, updated_at)
VALUES (
  '77c6a4d3-f714-5411-93d0-c14e937f6837','+84931000009','parent.demo@seed.vn','parent.demo',
  '$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu','Phụ Huynh Demo','ACTIVE','LOCAL',NOW(),'2026',NOW(),NOW()
)
ON CONFLICT (id) DO NOTHING;

INSERT INTO public.account_roles (account_id, role_id, assigned_at)
SELECT '77c6a4d3-f714-5411-93d0-c14e937f6837'::uuid, r.id, NOW()
FROM public.roles r WHERE r.code = 'PARENT'
ON CONFLICT (account_id, role_id) DO NOTHING;

INSERT INTO public.authorization_records (
  id, operation_plan_id, roster_student_id, scope, authorized,
  confirmation_channel, confirmation_note, confirmed_by, confirmed_at, created_at
) VALUES
  ('c11e9000-0000-4000-8000-000000000071','c11e9000-0000-4000-8000-000000000004','c11e9000-0000-4000-8000-000000000031',
   'FACE_ATTENDANCE', true, 'PARENT_ONLINE', 'Đồng ý điểm danh khuôn mặt',
   '77c6a4d3-f714-5411-93d0-c14e937f6837', NOW() - INTERVAL '12 hours', NOW()),
  ('c11e9000-0000-4000-8000-000000000072','c11e9000-0000-4000-8000-000000000004','c11e9000-0000-4000-8000-000000000032',
   'FACE_ATTENDANCE', true, 'PARENT_ONLINE', 'Đồng ý điểm danh khuôn mặt',
   '77c6a4d3-f714-5411-93d0-c14e937f6837', NOW() - INTERVAL '12 hours', NOW()),
  ('c11e9000-0000-4000-8000-000000000073','c11e9000-0000-4000-8000-000000000004','c11e9000-0000-4000-8000-000000000033',
   'FACE_ATTENDANCE', true, 'PARENT_ONLINE', 'Đồng ý điểm danh khuôn mặt',
   '77c6a4d3-f714-5411-93d0-c14e937f6837', NOW() - INTERVAL '12 hours', NOW());

COMMIT;

SELECT
  b.status AS booking_status,
  b.desired_tour_date,
  op.status AS plan_status,
  op.planned_date,
  ov.external_label,
  bra.participant_role,
  a.email
FROM public.operation_plans op
JOIN public.bookings b ON b.id = op.booking_id
JOIN public.operation_vehicles ov ON ov.operation_plan_id = op.id
JOIN public.booking_roster_accompanying bra ON bra.operation_plan_id = op.id
JOIN public.accounts a ON a.id = bra.account_id
WHERE op.id = 'c11e9000-0000-4000-8000-000000000004'
ORDER BY bra.row_number;

-- Kỳ vọng Teacher app:
-- tab Sắp tới · "Xe GVCN Sắp tới" / Tour Bảo tàng
-- Đăng ký khuôn mặt: 3 HS (đã FACE_ATTENDANCE, chưa có embedding)
-- xem lịch trình OK; điểm danh khóa đến ngày đi
