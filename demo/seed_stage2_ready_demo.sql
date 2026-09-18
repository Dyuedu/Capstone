-- =====================================================================
-- VentourKids - SEED Stage 2 Demo: Operation Plan READY
-- =====================================================================
-- Mục đích:
--   Chuẩn bị một tour riêng cho Stage 2 ở trạng thái READY để demo vận hành.
--   Ưu tiên tái sử dụng dữ liệu có sẵn trong Supabase:
--     - Chuẩn hóa account demo cần dùng để đăng nhập nhanh.
--     - Không tạo tour package mới.
--     - Chỉ tạo booking/contract/operation plan demo vì DB hiện chưa có plan READY.
--
-- Tour Stage 2 dùng lại:
--   Tour Văn Miếu Quốc Tử Giám - Công viên Thủ Lệ
--   tour_package_id = 4fe1765c-451d-4f2b-995f-f872069870c0
--
-- Account dùng demo:
--   Sales:           giaphotboycp123@gmail.com
--   Đại diện trường: thuthaox7@gmail.com
--   Điều hành:       giappqhe186239@fpt.edu.vn
--   Quản lý tour:    thanhgiongfhd@gmail.com
--   HDV xe 01:       trunkvtv123@gmail.com
--   HDV xe 02:       tuananhtenvip@gmail.com
--   HDV xe 03:       duyhvhe180050@fpt.edu.vn
--   Giáo viên:       tuananhhercules@gmail.com, he186184tranxuanchien@gmail.com, 0367743796.fhd@gmail.com
--   Phụ huynh:       hoangduy20407@gmail.com, daohoang2911@gmail.com
--
-- Mật khẩu email/password: Hoangduy@07
-- Phụ huynh vẫn giữ provider GOOGLE nhưng được seed password để đăng nhập nhanh bằng email/password.
--
-- Namespace ID: d2e50000-0000-4000-8000-xxxxxxxxxxxx
-- Operation Plan ID: d2e50000-0000-4000-8000-000000000004
-- Ngày vận hành: CURRENT_DATE + 2.
-- Idempotent: có thể chạy lại; script chuẩn hóa account demo và chỉ xoá/tạo lại dữ liệu tour thuộc namespace demo này.
-- =====================================================================

BEGIN;

-- 0) Account demo để đăng nhập nhanh
-- password_hash = BCrypt("Hoangduy@07")
DO $$
DECLARE
  missing text;
BEGIN
  SELECT string_agg(c, ', ' ORDER BY c)
  INTO missing
  FROM (VALUES
    ('ADMIN'),
    ('SALES_STAFF'),
    ('SCHOOL_REPRESENTATIVE'),
    ('TOUR_OPERATOR_STAFF'),
    ('TOUR_MANAGER'),
    ('TOUR_GUIDE'),
    ('TEACHER'),
    ('PARENT')
  ) AS need(c)
  WHERE NOT EXISTS (SELECT 1 FROM public.roles r WHERE r.code = need.c);

  IF missing IS NOT NULL THEN
    RAISE EXCEPTION
      'Missing roles in public.roles: %. Start API once so RBAC roles are seeded, then re-run this script.',
      missing;
  END IF;
END $$;

WITH demo_accounts AS (
  SELECT * FROM (VALUES
    ('a0000000-0000-4000-8000-000000000001'::uuid, 'admin@test.vn',                         'Test Admin',                'LOCAL'),
    ('d2e50000-0000-4000-8000-000000000901'::uuid, 'giaphotboycp123@gmail.com',             'Giáp Phan Quang',           'LOCAL'),
    ('d2e50000-0000-4000-8000-000000000902'::uuid, 'duyfa93@gmail.com',                     'Hoàng Văn Duy',             'LOCAL'),
    ('8d065b6d-67c4-42d9-ae95-78a82ae7429c'::uuid, 'thuthaox7@gmail.com',                   'Bùi Thị Thu Thảo',          'LOCAL'),
    ('d2e50000-0000-4000-8000-000000000903'::uuid, 'giapnetherite6767@gmail.com',           'Đại Diện Trường Demo',      'LOCAL'),
    ('e8e8432e-44d5-4df8-9f13-986c51dc98d9'::uuid, 'giappqhe186239@fpt.edu.vn',             'Phan Quang Giáp',           'LOCAL'),
    ('d2e50000-0000-4000-8000-000000000904'::uuid, '01687911232.fhd@gmail.com',             'Phạm Văn Long',             'LOCAL'),
    ('d2e50000-0000-4000-8000-000000000905'::uuid, 'thanhgiongfhd@gmail.com',               'Tour Manager Demo',         'LOCAL'),
    ('d2e50000-0000-4000-8000-000000000906'::uuid, 'anhcpthe186751@fpt.edu.vn',             'Cao Phan Tuấn Anh',         'LOCAL'),
    ('81a6916b-328f-4672-8ec0-4e85db0e3898'::uuid, 'trunkvtv123@gmail.com',                 'Trần Khánh Vinh',           'LOCAL'),
    ('ce956a8b-e6aa-45b1-9f5e-24019a51b750'::uuid, 'tuananhtenvip@gmail.com',               'Tuấn Anh',                  'LOCAL'),
    ('49f66f33-9a9e-4309-af3b-6a4126d1706f'::uuid, 'duyhvhe180050@fpt.edu.vn',              'Hoàng Văn Duy',             'LOCAL'),
    ('1f9c3021-2923-4de7-8b5f-c2097eb0f6be'::uuid, 'tuananhhercules@gmail.com',             'Lâm Thị Kim Oanh',          'LOCAL'),
    ('f36bc432-3314-4af9-afb8-6689be18e561'::uuid, 'he186184tranxuanchien@gmail.com',       'Trương Văn Phúc',           'LOCAL'),
    ('849fe2ea-0e16-4093-a1af-70fb4a2a7bce'::uuid, '0367743796.fhd@gmail.com',              'Đinh Thị Hạnh',             'LOCAL'),
    ('b1452ce8-35aa-4aa3-8ecf-71eb3ce89951'::uuid, 'hoangduy20407@gmail.com',               'Hoàng Duy',                 'GOOGLE'),
    ('15f9be7d-b57c-46cb-a9f8-0a7c8ceffe1f'::uuid, 'daohoang2911@gmail.com',                'Hoàng Đào',                 'GOOGLE')
  ) AS t(id, email, full_name, auth_provider)
)
UPDATE public.accounts a
SET
  email = 'archived+' || replace(a.id::text, '-', '') || '@stage2-demo.local',
  updated_at = NOW()
WHERE EXISTS (
  SELECT 1 FROM demo_accounts d
  WHERE lower(d.email) = lower(a.email)
    AND d.id <> a.id
);

INSERT INTO public.accounts (
  id, phone_number, email, password_hash, full_name, status, auth_provider,
  terms_accepted_at, terms_version, created_at, updated_at, must_change_password,
  invitation_activated_at
)
SELECT
  d.id,
  NULL,
  d.email,
  '$2a$10$lQ0yx3bLSEQpQdHm2fJq5OcASOgs6ml8v3aAij3gaZze7u0usl19i',
  d.full_name,
  'ACTIVE',
  d.auth_provider,
  NOW(),
  '2026-09-demo',
  NOW(),
  NOW(),
  FALSE,
  NOW()
FROM (VALUES
    ('a0000000-0000-4000-8000-000000000001'::uuid, 'admin@test.vn',                         'Test Admin',                'LOCAL'),
    ('d2e50000-0000-4000-8000-000000000901'::uuid, 'giaphotboycp123@gmail.com',             'Giáp Phan Quang',           'LOCAL'),
    ('d2e50000-0000-4000-8000-000000000902'::uuid, 'duyfa93@gmail.com',                     'Hoàng Văn Duy',             'LOCAL'),
    ('8d065b6d-67c4-42d9-ae95-78a82ae7429c'::uuid, 'thuthaox7@gmail.com',                   'Bùi Thị Thu Thảo',          'LOCAL'),
    ('d2e50000-0000-4000-8000-000000000903'::uuid, 'giapnetherite6767@gmail.com',           'Đại Diện Trường Demo',      'LOCAL'),
    ('e8e8432e-44d5-4df8-9f13-986c51dc98d9'::uuid, 'giappqhe186239@fpt.edu.vn',             'Phan Quang Giáp',           'LOCAL'),
    ('d2e50000-0000-4000-8000-000000000904'::uuid, '01687911232.fhd@gmail.com',             'Phạm Văn Long',             'LOCAL'),
    ('d2e50000-0000-4000-8000-000000000905'::uuid, 'thanhgiongfhd@gmail.com',               'Tour Manager Demo',         'LOCAL'),
    ('d2e50000-0000-4000-8000-000000000906'::uuid, 'anhcpthe186751@fpt.edu.vn',             'Cao Phan Tuấn Anh',         'LOCAL'),
    ('81a6916b-328f-4672-8ec0-4e85db0e3898'::uuid, 'trunkvtv123@gmail.com',                 'Trần Khánh Vinh',           'LOCAL'),
    ('ce956a8b-e6aa-45b1-9f5e-24019a51b750'::uuid, 'tuananhtenvip@gmail.com',               'Tuấn Anh',                  'LOCAL'),
    ('49f66f33-9a9e-4309-af3b-6a4126d1706f'::uuid, 'duyhvhe180050@fpt.edu.vn',              'Hoàng Văn Duy',             'LOCAL'),
    ('1f9c3021-2923-4de7-8b5f-c2097eb0f6be'::uuid, 'tuananhhercules@gmail.com',             'Lâm Thị Kim Oanh',          'LOCAL'),
    ('f36bc432-3314-4af9-afb8-6689be18e561'::uuid, 'he186184tranxuanchien@gmail.com',       'Trương Văn Phúc',           'LOCAL'),
    ('849fe2ea-0e16-4093-a1af-70fb4a2a7bce'::uuid, '0367743796.fhd@gmail.com',              'Đinh Thị Hạnh',             'LOCAL'),
    ('b1452ce8-35aa-4aa3-8ecf-71eb3ce89951'::uuid, 'hoangduy20407@gmail.com',               'Hoàng Duy',                 'GOOGLE'),
    ('15f9be7d-b57c-46cb-a9f8-0a7c8ceffe1f'::uuid, 'daohoang2911@gmail.com',                'Hoàng Đào',                 'GOOGLE')
) AS d(id, email, full_name, auth_provider)
ON CONFLICT (id) DO UPDATE SET
  phone_number = NULL,
  email = EXCLUDED.email,
  password_hash = EXCLUDED.password_hash,
  full_name = EXCLUDED.full_name,
  status = 'ACTIVE',
  auth_provider = EXCLUDED.auth_provider,
  terms_accepted_at = EXCLUDED.terms_accepted_at,
  terms_version = EXCLUDED.terms_version,
  must_change_password = FALSE,
  invitation_activated_at = EXCLUDED.invitation_activated_at,
  updated_at = NOW();

INSERT INTO public.account_roles (account_id, role_id, assigned_at)
SELECT m.account_id, r.id, NOW()
FROM (VALUES
  ('a0000000-0000-4000-8000-000000000001'::uuid, 'ADMIN'),
  ('d2e50000-0000-4000-8000-000000000901'::uuid, 'SALES_STAFF'),
  ('d2e50000-0000-4000-8000-000000000902'::uuid, 'SALES_STAFF'),
  ('8d065b6d-67c4-42d9-ae95-78a82ae7429c'::uuid, 'SCHOOL_REPRESENTATIVE'),
  ('d2e50000-0000-4000-8000-000000000903'::uuid, 'SCHOOL_REPRESENTATIVE'),
  ('e8e8432e-44d5-4df8-9f13-986c51dc98d9'::uuid, 'TOUR_OPERATOR_STAFF'),
  ('d2e50000-0000-4000-8000-000000000904'::uuid, 'TOUR_OPERATOR_STAFF'),
  ('d2e50000-0000-4000-8000-000000000905'::uuid, 'TOUR_MANAGER'),
  ('d2e50000-0000-4000-8000-000000000906'::uuid, 'TOUR_MANAGER'),
  ('81a6916b-328f-4672-8ec0-4e85db0e3898'::uuid, 'TOUR_GUIDE'),
  ('ce956a8b-e6aa-45b1-9f5e-24019a51b750'::uuid, 'TOUR_GUIDE'),
  ('49f66f33-9a9e-4309-af3b-6a4126d1706f'::uuid, 'TOUR_GUIDE'),
  ('1f9c3021-2923-4de7-8b5f-c2097eb0f6be'::uuid, 'TEACHER'),
  ('f36bc432-3314-4af9-afb8-6689be18e561'::uuid, 'TEACHER'),
  ('849fe2ea-0e16-4093-a1af-70fb4a2a7bce'::uuid, 'TEACHER'),
  ('b1452ce8-35aa-4aa3-8ecf-71eb3ce89951'::uuid, 'PARENT'),
  ('15f9be7d-b57c-46cb-a9f8-0a7c8ceffe1f'::uuid, 'PARENT')
) AS m(account_id, role_code)
JOIN public.roles r ON r.code = m.role_code
ON CONFLICT (account_id, role_id) DO NOTHING;

CREATE TEMP TABLE stage2_demo_profiles ON COMMIT DROP AS
SELECT * FROM (VALUES
  ('d2e50000-0000-4000-8000-000000001900','a0000000-0000-4000-8000-000000000001','ADMIN','c2f409d3-1551-4a3c-b87f-824895abcece','admin@test.vn',NULL,'Test Admin','Quản trị hệ thống',NULL,'ACTIVE',NOW(),NOW(),'{"demo":"stage2-login"}'::jsonb),
  ('fbfe5c66-2bb2-40ee-a3d2-c53c4a329da0','d2e50000-0000-4000-8000-000000000901','SALES_STAFF','c2f409d3-1551-4a3c-b87f-824895abcece','giaphotboycp123@gmail.com',NULL,'Giáp Phan Quang','Nhân viên sales',NULL,'ACTIVE',NOW(),NOW(),'{"demo":"stage2-login","stage":"1-and-2"}'::jsonb),
  ('d2e50000-0000-4000-8000-000000001902','d2e50000-0000-4000-8000-000000000902','SALES_STAFF','c2f409d3-1551-4a3c-b87f-824895abcece','duyfa93@gmail.com',NULL,'Hoàng Văn Duy','Nhân viên sales dự phòng',NULL,'ACTIVE',NOW(),NOW(),'{"demo":"stage2-login"}'::jsonb),
  ('0a965db7-16db-44ba-916c-cc877bd8ffe3','8d065b6d-67c4-42d9-ae95-78a82ae7429c','SCHOOL_REP','c2f409d3-1551-4a3c-b87f-824895abcece','thuthaox7@gmail.com',NULL,'Bùi Thị Thu Thảo','Đại diện trường',NULL,'ACTIVE',NOW(),NOW(),'{"demo":"stage2-login","stage":"2"}'::jsonb),
  ('d2e50000-0000-4000-8000-000000001903','d2e50000-0000-4000-8000-000000000903','SCHOOL_REP','c2f409d3-1551-4a3c-b87f-824895abcece','giapnetherite6767@gmail.com',NULL,'Đại Diện Trường Demo','Đại diện trường',NULL,'ACTIVE',NOW(),NOW(),'{"demo":"stage2-login","stage":"1"}'::jsonb),
  ('889fc433-d430-4525-8c48-8874ca10a0fa','e8e8432e-44d5-4df8-9f13-986c51dc98d9','TOUR_OPERATOR_STAFF','c2f409d3-1551-4a3c-b87f-824895abcece','giappqhe186239@fpt.edu.vn',NULL,'Phan Quang Giáp','Điều hành tour',NULL,'ACTIVE',NOW(),NOW(),'{"demo":"stage2-login","stage":"2"}'::jsonb),
  ('d2e50000-0000-4000-8000-000000001904','d2e50000-0000-4000-8000-000000000904','TOUR_OPERATOR_STAFF','c2f409d3-1551-4a3c-b87f-824895abcece','01687911232.fhd@gmail.com',NULL,'Phạm Văn Long','Điều hành dự phòng',NULL,'ACTIVE',NOW(),NOW(),'{"demo":"stage2-login"}'::jsonb),
  ('9454a78d-6066-4dfa-89a7-28c144bde104','d2e50000-0000-4000-8000-000000000905','TOUR_MANAGER','c2f409d3-1551-4a3c-b87f-824895abcece','thanhgiongfhd@gmail.com',NULL,'Tour Manager Demo','Quản lý tour',NULL,'ACTIVE',NOW(),NOW(),'{"demo":"stage2-login","stage":"2"}'::jsonb),
  ('d2e50000-0000-4000-8000-000000001906','d2e50000-0000-4000-8000-000000000906','TOUR_MANAGER','c2f409d3-1551-4a3c-b87f-824895abcece','anhcpthe186751@fpt.edu.vn',NULL,'Cao Phan Tuấn Anh','Quản lý tour dự phòng',NULL,'ACTIVE',NOW(),NOW(),'{"demo":"stage2-login"}'::jsonb),
  ('e32a8a33-f536-434e-aecd-5333eb77c073','81a6916b-328f-4672-8ec0-4e85db0e3898','TOUR_GUIDE','c2f409d3-1551-4a3c-b87f-824895abcece','trunkvtv123@gmail.com',NULL,'Trần Khánh Vinh','Hướng dẫn viên xe 01','HDV-STAGE2-01','ACTIVE',NOW(),NOW(),'{"demo":"stage2-login","vehicle":"Xe 01"}'::jsonb),
  ('595248cc-1de8-4ff8-b4a4-54f0ea7d5fd7','ce956a8b-e6aa-45b1-9f5e-24019a51b750','TOUR_GUIDE','c2f409d3-1551-4a3c-b87f-824895abcece','tuananhtenvip@gmail.com',NULL,'Tuấn Anh','Hướng dẫn viên xe 02','HDV-STAGE2-02','ACTIVE',NOW(),NOW(),'{"demo":"stage2-login","vehicle":"Xe 02"}'::jsonb),
  ('7b48e741-867c-48dd-83bd-d25334007b71','49f66f33-9a9e-4309-af3b-6a4126d1706f','TOUR_GUIDE','c2f409d3-1551-4a3c-b87f-824895abcece','duyhvhe180050@fpt.edu.vn',NULL,'Hoàng Văn Duy','Hướng dẫn viên xe 03','HDV-STAGE2-03','ACTIVE',NOW(),NOW(),'{"demo":"stage2-login","vehicle":"Xe 03"}'::jsonb),
  ('17f9f816-1850-4e9b-a2be-d55f4569a716','1f9c3021-2923-4de7-8b5f-c2097eb0f6be','TEACHER','c2f409d3-1551-4a3c-b87f-824895abcece','tuananhhercules@gmail.com',NULL,'Lâm Thị Kim Oanh','Giáo viên xe 01',NULL,'ACTIVE',NOW(),NOW(),'{"demo":"stage2-login","vehicle":"Xe 01"}'::jsonb),
  ('d531e04f-8c92-46b1-b692-720c56e0e105','f36bc432-3314-4af9-afb8-6689be18e561','TEACHER','c2f409d3-1551-4a3c-b87f-824895abcece','he186184tranxuanchien@gmail.com',NULL,'Trương Văn Phúc','Giáo viên xe 02',NULL,'ACTIVE',NOW(),NOW(),'{"demo":"stage2-login","vehicle":"Xe 02"}'::jsonb),
  ('0afb79fc-7a63-44b6-83b9-d10bec047b49','849fe2ea-0e16-4093-a1af-70fb4a2a7bce','TEACHER','c2f409d3-1551-4a3c-b87f-824895abcece','0367743796.fhd@gmail.com',NULL,'Đinh Thị Hạnh','Giáo viên xe 03',NULL,'ACTIVE',NOW(),NOW(),'{"demo":"stage2-login","vehicle":"Xe 03"}'::jsonb),
  ('b8ef14a8-8711-41ee-93d6-3b34abfb0c93','b1452ce8-35aa-4aa3-8ecf-71eb3ce89951','PARENT','c2f409d3-1551-4a3c-b87f-824895abcece','hoangduy20407@gmail.com',NULL,'Hoàng Duy','Phụ huynh xe 01',NULL,'ACTIVE',NOW(),NOW(),'{"demo":"stage2-login","vehicle":"Xe 01","provider":"GOOGLE"}'::jsonb),
  ('5fe6bd48-bcaf-4927-9bf9-23c80e49dae5','15f9be7d-b57c-46cb-a9f8-0a7c8ceffe1f','PARENT','c2f409d3-1551-4a3c-b87f-824895abcece','daohoang2911@gmail.com',NULL,'Hoàng Đào','Phụ huynh xe 02-03',NULL,'ACTIVE',NOW(),NOW(),'{"demo":"stage2-login","vehicle":"Xe 02-03","provider":"GOOGLE"}'::jsonb)
) AS t(
  id, account_id, role_type, school_id, contact_email, contact_phone,
  full_name, position_title, guide_code, status, created_at, updated_at,
  attrs
);

UPDATE public.user_profiles up
SET
  account_id = dp.account_id::uuid,
  role_type = dp.role_type,
  school_id = dp.school_id::uuid,
  contact_email = dp.contact_email,
  contact_phone = dp.contact_phone,
  full_name = dp.full_name,
  position_title = dp.position_title,
  guide_code = dp.guide_code,
  status = dp.status,
  attrs = dp.attrs,
  updated_at = NOW()
FROM stage2_demo_profiles dp
WHERE up.id = dp.id::uuid;

INSERT INTO public.user_profiles (
  id, account_id, role_type, school_id, contact_email, contact_phone,
  full_name, position_title, guide_code, status, created_at, updated_at,
  attrs
)
SELECT
  dp.id::uuid,
  dp.account_id::uuid,
  dp.role_type,
  dp.school_id::uuid,
  dp.contact_email,
  dp.contact_phone,
  dp.full_name,
  dp.position_title,
  dp.guide_code,
  dp.status,
  dp.created_at,
  dp.updated_at,
  dp.attrs
FROM stage2_demo_profiles dp
ON CONFLICT (account_id) DO UPDATE SET
  id = EXCLUDED.id,
  account_id = EXCLUDED.account_id,
  role_type = EXCLUDED.role_type,
  school_id = EXCLUDED.school_id,
  contact_email = EXCLUDED.contact_email,
  contact_phone = EXCLUDED.contact_phone,
  full_name = EXCLUDED.full_name,
  position_title = EXCLUDED.position_title,
  guide_code = EXCLUDED.guide_code,
  status = 'ACTIVE',
  attrs = EXCLUDED.attrs,
  updated_at = NOW();

-- 1) Cleanup re-run theo namespace demo
DELETE FROM public.attendance_records
WHERE session_id IN (
  SELECT id FROM public.attendance_sessions
  WHERE tour_id = 'd2e50000-0000-4000-8000-000000000004'
)
   OR checkpoint_id IN (
     'd2e50000-0000-4000-8000-000000000010',
     'd2e50000-0000-4000-8000-000000000011',
     'd2e50000-0000-4000-8000-000000000012',
     'd2e50000-0000-4000-8000-000000000013',
     'd2e50000-0000-4000-8000-000000000014'
   );

DELETE FROM public.attendance_sessions
WHERE tour_id = 'd2e50000-0000-4000-8000-000000000004'
   OR operation_checkpoint_id IN (
     'd2e50000-0000-4000-8000-000000000010',
     'd2e50000-0000-4000-8000-000000000011',
     'd2e50000-0000-4000-8000-000000000012',
     'd2e50000-0000-4000-8000-000000000013',
     'd2e50000-0000-4000-8000-000000000014'
   )
   OR operation_vehicle_id IN (
     'd2e50000-0000-4000-8000-000000000005',
     'd2e50000-0000-4000-8000-000000000007',
     'd2e50000-0000-4000-8000-000000000008'
   )
   OR operation_plan_item_id IN (
     'd2e50000-0000-4000-8000-000000000201',
     'd2e50000-0000-4000-8000-000000000202',
     'd2e50000-0000-4000-8000-000000000203',
     'd2e50000-0000-4000-8000-000000000211',
     'd2e50000-0000-4000-8000-000000000212',
     'd2e50000-0000-4000-8000-000000000213',
     'd2e50000-0000-4000-8000-000000000221',
     'd2e50000-0000-4000-8000-000000000231',
     'd2e50000-0000-4000-8000-000000000232',
     'd2e50000-0000-4000-8000-000000000233'
   );

DELETE FROM public.media_face_matches
WHERE media_id IN (
  SELECT id FROM public.tour_media
  WHERE tour_id = 'd2e50000-0000-4000-8000-000000000004'
     OR operation_vehicle_id IN (
       'd2e50000-0000-4000-8000-000000000005',
       'd2e50000-0000-4000-8000-000000000007',
       'd2e50000-0000-4000-8000-000000000008'
     )
     OR checkpoint_id IN (
       'd2e50000-0000-4000-8000-000000000010',
       'd2e50000-0000-4000-8000-000000000011',
       'd2e50000-0000-4000-8000-000000000012',
       'd2e50000-0000-4000-8000-000000000013',
       'd2e50000-0000-4000-8000-000000000014'
     )
)
   OR student_id IN (
     SELECT id FROM public.booking_roster_students
     WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
);

DELETE FROM public.operation_checkpoint_events
WHERE checkpoint_id IN (
    'd2e50000-0000-4000-8000-000000000010',
    'd2e50000-0000-4000-8000-000000000011',
    'd2e50000-0000-4000-8000-000000000012',
    'd2e50000-0000-4000-8000-000000000013',
    'd2e50000-0000-4000-8000-000000000014'
  )
   OR journey_id IN (
     SELECT id FROM public.vehicle_journeys
     WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   )
   OR telemetry_event_id IN (
     SELECT id FROM public.telemetry_events
     WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   );

DELETE FROM public.tour_media
WHERE tour_id = 'd2e50000-0000-4000-8000-000000000004'
   OR operation_vehicle_id IN (
     'd2e50000-0000-4000-8000-000000000005',
     'd2e50000-0000-4000-8000-000000000007',
     'd2e50000-0000-4000-8000-000000000008'
   )
   OR checkpoint_id IN (
     'd2e50000-0000-4000-8000-000000000010',
     'd2e50000-0000-4000-8000-000000000011',
     'd2e50000-0000-4000-8000-000000000012',
     'd2e50000-0000-4000-8000-000000000013',
     'd2e50000-0000-4000-8000-000000000014'
   );

DELETE FROM public.tracking_alerts
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004';

DELETE FROM public.telemetry_events
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   OR operation_vehicle_id IN (
     'd2e50000-0000-4000-8000-000000000005',
     'd2e50000-0000-4000-8000-000000000007',
     'd2e50000-0000-4000-8000-000000000008'
   );

DELETE FROM public.vehicle_journeys
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004';

DELETE FROM public.parent_invitations
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004';

DELETE FROM public.tour_closing_checklists
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004';

DELETE FROM public.tour_settlements
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   OR booking_id = 'd2e50000-0000-4000-8000-000000000001'
   OR contract_id = 'd2e50000-0000-4000-8000-000000000003';

DELETE FROM public.tour_cancellations
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   OR booking_id = 'd2e50000-0000-4000-8000-000000000001'
   OR contract_id = 'd2e50000-0000-4000-8000-000000000003';

DELETE FROM public.incident_reports
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
   OR tour_id = 'd2e50000-0000-4000-8000-000000000001'
   OR last_checkpoint_id IN (
     'd2e50000-0000-4000-8000-000000000010',
     'd2e50000-0000-4000-8000-000000000011',
     'd2e50000-0000-4000-8000-000000000012',
     'd2e50000-0000-4000-8000-000000000013',
     'd2e50000-0000-4000-8000-000000000014'
   );

DELETE FROM public.trip_field_grants
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004';

DELETE FROM public.parent_links
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004';

DELETE FROM public.authorization_records
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004';

DELETE FROM public.booking_roster_accompanying
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004';

DELETE FROM public.operation_vehicle_rosters
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004';

DELETE FROM public.face_embedding
WHERE roster_student_id IN (
  SELECT id FROM public.booking_roster_students
  WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
);

DELETE FROM public.roster_student_medical
WHERE roster_student_id IN (
  SELECT id FROM public.booking_roster_students
  WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004'
);

DELETE FROM public.booking_roster_students
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004';

DELETE FROM public.operation_plan_items
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004';

DELETE FROM public.operation_checkpoints
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004';

DELETE FROM public.operation_vehicles
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004';

DELETE FROM public.roster_import_batches
WHERE id = 'd2e50000-0000-4000-8000-000000000006';

DELETE FROM public.operation_plans
WHERE id = 'd2e50000-0000-4000-8000-000000000004';

DELETE FROM public.contracts
WHERE id = 'd2e50000-0000-4000-8000-000000000003';

DELETE FROM public.booking_versions
WHERE id = 'd2e50000-0000-4000-8000-000000000002';

DELETE FROM public.bookings
WHERE id = 'd2e50000-0000-4000-8000-000000000001';

-- 1) Booking đã xác nhận + version đã được trường chấp nhận
INSERT INTO public.bookings (
  id, confirmed_by_profile_id, status, confirmed_at, created_at, updated_at,
  desired_tour_date, expected_student_count, sales_staff_profile_id,
  school_representative_profile_id, special_requirements, target_grade,
  tour_package_id, version, academic_year, school_id, channel,
  expected_teacher_count, expected_parent_count, declined_by_sales_ids,
  created_by_sales_profile_id
) VALUES (
  'd2e50000-0000-4000-8000-000000000001',
  '0a965db7-16db-44ba-916c-cc877bd8ffe3',
  'CONFIRMED',
  NOW() - INTERVAL '2 days',
  NOW() - INTERVAL '4 days',
  NOW(),
  CURRENT_DATE + 2,
  10,
  'fbfe5c66-2bb2-40ee-a3d2-c53c4a329da0',
  '0a965db7-16db-44ba-916c-cc877bd8ffe3',
  'Demo Stage 2: dữ liệu đã sẵn sàng vận hành, không dùng cho Stage 1.',
  'Khối 5',
  '4fe1765c-451d-4f2b-995f-f872069870c0',
  0,
  '2025-2026',
  'c2f409d3-1551-4a3c-b87f-824895abcece',
  'ONLINE',
  3,
  2,
  '[]'::jsonb,
  'fbfe5c66-2bb2-40ee-a3d2-c53c4a329da0'
);

INSERT INTO public.booking_versions (
  id, created_at, updated_at, deposit_amount, number_of_students,
  position_title, price_per_student, representative_full_name,
  representative_gender, status, version_no, booking_id, deposit_percent,
  other_info, decision_source, decision_note, decided_at, vehicles,
  additional_items, itinerary, number_of_teachers, number_of_parents,
  price_per_teacher, price_per_parent
) VALUES (
  'd2e50000-0000-4000-8000-000000000002',
  NOW() - INTERVAL '3 days',
  NOW(),
  750000,
  10,
  'Đại diện trường',
  250000,
  'Bùi Thị Thu Thảo',
  'FEMALE',
  'ACCEPTED',
  1,
  'd2e50000-0000-4000-8000-000000000001',
  30,
  'Version demo đã được chấp nhận để chuyển sang vận hành.',
  'SCHOOL_PORTAL',
  'Trường đã duyệt proposal demo Stage 2.',
  NOW() - INTERVAL '2 days',
  '[
    {"label":"Xe 01","plateNumber":"51B-123.45","seatCapacity":45,"driverName":"Nguyễn Văn Hùng","driverPhone":"0901000001"},
    {"label":"Xe 02","plateNumber":"52B-143.25","seatCapacity":45,"driverName":"Trần Văn Minh","driverPhone":"0901000002"},
    {"label":"Xe 03","plateNumber":"53B-76653","seatCapacity":45,"driverName":"Lê Quốc Bảo","driverPhone":"0901000003"}
  ]'::jsonb,
  '[]'::jsonb,
  jsonb_build_array(
    jsonb_build_object('id','ed11a610-2efc-4adb-a753-832169c7ac07','kind','PICKUP','title','Đón học sinh tại trường','sortOrder',0,'dayNo',1,'timeOfDay','06:00:00'),
    jsonb_build_object('id','115872a4-ce76-4d00-9909-37d0cbd8e19e','kind','NORMAL','title','Tham quan Văn Miếu Quốc Tử Giám','sortOrder',1,'dayNo',1,'timeOfDay','07:30:00','activityId','cc94a417-545d-4455-8e4f-806b6157cc3b'),
    jsonb_build_object('id','c282e54d-1870-4949-9beb-f31e04332dd7','kind','NORMAL','title','Dạo chơi, tham quan vườn thú','sortOrder',2,'dayNo',1,'timeOfDay','10:30:00','activityId','30b5ec1d-cb48-4564-940a-3bb0aba1fff5'),
    jsonb_build_object('id','1949a164-7f97-4aed-93f9-3819e7dbdd56','kind','NORMAL','title','Nghỉ trưa - ăn trưa - thư giãn','sortOrder',3,'dayNo',1,'timeOfDay','11:45:00','activityId','e997da36-05c0-42ce-bcbd-63c7bf83a5ad'),
    jsonb_build_object('id','1295bae0-0c6d-4639-8dde-f1e19c61df8b','kind','DROPOFF','title','Trả học sinh về trường','sortOrder',4,'dayNo',1,'timeOfDay','15:00:00')
  ),
  3,
  2,
  250000,
  250000
);

INSERT INTO public.contracts (
  id, status, signed_at, created_at, updated_at, content, submitted_at,
  booking_version_id, variables, confirmed_total_amount,
  confirmed_deposit_amount, confirmed_currency, amounts_confirmed_at,
  amounts_confirmed_by
) VALUES (
  'd2e50000-0000-4000-8000-000000000003',
  'SIGNED',
  NOW() - INTERVAL '2 days',
  NOW() - INTERVAL '2 days',
  NOW(),
  'Hợp đồng demo Stage 2 đã ký. Tour sẵn sàng chuyển sang vận hành.',
  NOW() - INTERVAL '2 days',
  'd2e50000-0000-4000-8000-000000000002',
  '{"demo":"stage2-ready"}'::jsonb,
  3750000,
  750000,
  'VND',
  NOW() - INTERVAL '2 days',
  'fbfe5c66-2bb2-40ee-a3d2-c53c4a329da0'
);

-- 2) Operation plan READY với checklist đầy đủ
INSERT INTO public.operation_plans (
  id, booking_id, booking_version_id, created_at, status, updated_at,
  planned_date, roster_locked_at, lead_operator_staff_profile_id,
  tracking_policy, prep_tasks, staff, insurance_documents,
  school_roster_confirmed_at, school_roster_confirmed_by,
  school_roster_confirmation_channel, school_roster_confirmation_note,
  parent_consent_package, pretrip_checklist_confirmed_at,
  pretrip_checklist_confirmed_by
) VALUES (
  'd2e50000-0000-4000-8000-000000000004',
  'd2e50000-0000-4000-8000-000000000001',
  'd2e50000-0000-4000-8000-000000000002',
  NOW() - INTERVAL '2 days',
  'READY',
  NOW(),
  CURRENT_DATE + 2,
  NOW() - INTERVAL '1 day',
  '889fc433-d430-4525-8c48-8874ca10a0fa',
  '{"gpsTracking":true,"vehicleScope":"ALL","startBeforeMinutes":30,"parentVisibility":true}'::jsonb,
  '[
    {"code":"VEHICLES_ASSIGNED","title":"Phân công xe và HDV","status":"DONE"},
    {"code":"ROSTER_IMPORTED","title":"Import danh sách học sinh","status":"DONE"},
    {"code":"ROSTER_LOCKED","title":"Khóa roster","status":"DONE"},
    {"code":"SCHOOL_CONFIRMED","title":"Trường xác nhận danh sách","status":"DONE"},
    {"code":"PARENT_CONSENT","title":"Xác nhận đồng thuận phụ huynh","status":"DONE"},
    {"code":"PRETRIP_CHECKLIST","title":"Checklist trước chuyến đi","status":"DONE"}
  ]'::jsonb,
  '[
    {"role":"TOUR_OPERATOR","profileId":"889fc433-d430-4525-8c48-8874ca10a0fa","email":"giappqhe186239@fpt.edu.vn"},
    {"role":"TOUR_MANAGER","profileId":"9454a78d-6066-4dfa-89a7-28c144bde104","email":"thanhgiongfhd@gmail.com"},
    {"role":"TOUR_GUIDE","profileId":"e32a8a33-f536-434e-aecd-5333eb77c073","email":"trunkvtv123@gmail.com","vehicle":"Xe 01"},
    {"role":"TOUR_GUIDE","profileId":"595248cc-1de8-4ff8-b4a4-54f0ea7d5fd7","email":"tuananhtenvip@gmail.com","vehicle":"Xe 02"},
    {"role":"TOUR_GUIDE","profileId":"7b48e741-867c-48dd-83bd-d25334007b71","email":"duyhvhe180050@fpt.edu.vn","vehicle":"Xe 03"}
  ]'::jsonb,
  '[{"fileName":"bao-hiem-stage2-ready.pdf","status":"VERIFIED","uploadedAt":"demo"}]'::jsonb,
  NOW() - INTERVAL '1 day',
  '0a965db7-16db-44ba-916c-cc877bd8ffe3',
  'SCHOOL_PORTAL',
  'Đại diện trường đã xác nhận roster trước demo.',
  '{"status":"COMPLETED","totalStudents":10,"authorizedCount":10,"channel":"PARENT_ONLINE","parentLogin":"GOOGLE"}'::jsonb,
  NOW() - INTERVAL '1 day',
  '889fc433-d430-4525-8c48-8874ca10a0fa'
);

-- 3) Xe, checkpoint, hạng mục vận hành
INSERT INTO public.operation_vehicles (
  id, operation_plan_id, vehicle_type, seat_capacity, plate_number,
  driver_name, driver_phone, created_at, updated_at, tour_guide_profile_id,
  external_label
) VALUES
  ('d2e50000-0000-4000-8000-000000000005','d2e50000-0000-4000-8000-000000000004','BUS_45',45,'51B-123.45','Nguyễn Văn Hùng','0901000001',NOW(),NOW(),'e32a8a33-f536-434e-aecd-5333eb77c073','Xe 01'),
  ('d2e50000-0000-4000-8000-000000000007','d2e50000-0000-4000-8000-000000000004','BUS_45',45,'52B-143.25','Trần Văn Minh','0901000002',NOW(),NOW(),'595248cc-1de8-4ff8-b4a4-54f0ea7d5fd7','Xe 02'),
  ('d2e50000-0000-4000-8000-000000000008','d2e50000-0000-4000-8000-000000000004','BUS_45',45,'53B-76653','Lê Quốc Bảo','0901000003',NOW(),NOW(),'7b48e741-867c-48dd-83bd-d25334007b71','Xe 03');

INSERT INTO public.operation_checkpoints (
  id, operation_plan_id, sort_order, kind, activity_id, name, description,
  planned_start, latitude, longitude, created_at, updated_at, destination_id
) VALUES
  ('d2e50000-0000-4000-8000-000000000010','d2e50000-0000-4000-8000-000000000004',0,'PICKUP',NULL,'Đón học sinh tại trường','Tập trung, kiểm xe và điểm danh lên xe.',(CURRENT_DATE + 2)::timestamp + TIME '06:00',20.7306,105.7781,NOW(),NOW(),NULL),
  ('d2e50000-0000-4000-8000-000000000011','d2e50000-0000-4000-8000-000000000004',1,'NORMAL','cc94a417-545d-4455-8e4f-806b6157cc3b','Tham quan Văn Miếu Quốc Tử Giám','Tham quan và làm lễ dâng hương.',(CURRENT_DATE + 2)::timestamp + TIME '07:30',21.0268,105.8354,NOW(),NOW(),NULL),
  ('d2e50000-0000-4000-8000-000000000012','d2e50000-0000-4000-8000-000000000004',2,'NORMAL','30b5ec1d-cb48-4564-940a-3bb0aba1fff5','Dạo chơi, tham quan vườn thú','Di chuyển sang Công viên Thủ Lệ.',(CURRENT_DATE + 2)::timestamp + TIME '10:30',21.0319,105.8052,NOW(),NOW(),NULL),
  ('d2e50000-0000-4000-8000-000000000013','d2e50000-0000-4000-8000-000000000004',3,'NORMAL','e997da36-05c0-42ce-bcbd-63c7bf83a5ad','Nghỉ trưa - ăn trưa - thư giãn','Ăn trưa theo đơn vị lớp.',(CURRENT_DATE + 2)::timestamp + TIME '11:45',21.0319,105.8052,NOW(),NOW(),NULL),
  ('d2e50000-0000-4000-8000-000000000014','d2e50000-0000-4000-8000-000000000004',4,'DROPOFF',NULL,'Trả học sinh về trường','Điểm danh trả và bàn giao học sinh.',(CURRENT_DATE + 2)::timestamp + TIME '15:00',20.7306,105.7781,NOW(),NOW(),NULL);

INSERT INTO public.operation_plan_items (
  id, operation_plan_id, item_kind, anchor_checkpoint_id, activity_id,
  required, title, planned_start, planned_end, sort_order, created_at,
  updated_at, operation_vehicle_id, attendance_config, livestream_config,
  vehicle_inspection_config, actual_headcount_config
) VALUES
  ('d2e50000-0000-4000-8000-000000000201','d2e50000-0000-4000-8000-000000000004','VEHICLE_INSPECTION','d2e50000-0000-4000-8000-000000000010',NULL,TRUE,'Kiểm tra xe 01 trước khi xuất phát',(CURRENT_DATE + 2)::timestamp + TIME '05:45',(CURRENT_DATE + 2)::timestamp + TIME '06:00',1,NOW(),NOW(),'d2e50000-0000-4000-8000-000000000005','{}'::jsonb,'{}'::jsonb,'{"requiredPhotos":true,"checklist":["plate","driver","seatbelt","firstAid"]}'::jsonb,'{}'::jsonb),
  ('d2e50000-0000-4000-8000-000000000202','d2e50000-0000-4000-8000-000000000004','VEHICLE_INSPECTION','d2e50000-0000-4000-8000-000000000010',NULL,TRUE,'Kiểm tra xe 02 trước khi xuất phát',(CURRENT_DATE + 2)::timestamp + TIME '05:45',(CURRENT_DATE + 2)::timestamp + TIME '06:00',2,NOW(),NOW(),'d2e50000-0000-4000-8000-000000000007','{}'::jsonb,'{}'::jsonb,'{"requiredPhotos":true,"checklist":["plate","driver","seatbelt","firstAid"]}'::jsonb,'{}'::jsonb),
  ('d2e50000-0000-4000-8000-000000000203','d2e50000-0000-4000-8000-000000000004','VEHICLE_INSPECTION','d2e50000-0000-4000-8000-000000000010',NULL,TRUE,'Kiểm tra xe 03 trước khi xuất phát',(CURRENT_DATE + 2)::timestamp + TIME '05:45',(CURRENT_DATE + 2)::timestamp + TIME '06:00',3,NOW(),NOW(),'d2e50000-0000-4000-8000-000000000008','{}'::jsonb,'{}'::jsonb,'{"requiredPhotos":true,"checklist":["plate","driver","seatbelt","firstAid"]}'::jsonb,'{}'::jsonb),
  ('d2e50000-0000-4000-8000-000000000211','d2e50000-0000-4000-8000-000000000004','ATTENDANCE','d2e50000-0000-4000-8000-000000000010',NULL,TRUE,'Điểm danh đón xe 01',(CURRENT_DATE + 2)::timestamp + TIME '06:00',(CURRENT_DATE + 2)::timestamp + TIME '06:20',11,NOW(),NOW(),'d2e50000-0000-4000-8000-000000000005','{"legType":"BOARDING","perVehicle":true,"attendanceMode":"BOARDING","faceRecognitionRequired":true}'::jsonb,'{}'::jsonb,'{}'::jsonb,'{}'::jsonb),
  ('d2e50000-0000-4000-8000-000000000212','d2e50000-0000-4000-8000-000000000004','ATTENDANCE','d2e50000-0000-4000-8000-000000000010',NULL,TRUE,'Điểm danh đón xe 02',(CURRENT_DATE + 2)::timestamp + TIME '06:00',(CURRENT_DATE + 2)::timestamp + TIME '06:20',12,NOW(),NOW(),'d2e50000-0000-4000-8000-000000000007','{"legType":"BOARDING","perVehicle":true,"attendanceMode":"BOARDING","faceRecognitionRequired":true}'::jsonb,'{}'::jsonb,'{}'::jsonb,'{}'::jsonb),
  ('d2e50000-0000-4000-8000-000000000213','d2e50000-0000-4000-8000-000000000004','ATTENDANCE','d2e50000-0000-4000-8000-000000000010',NULL,TRUE,'Điểm danh đón xe 03',(CURRENT_DATE + 2)::timestamp + TIME '06:00',(CURRENT_DATE + 2)::timestamp + TIME '06:20',13,NOW(),NOW(),'d2e50000-0000-4000-8000-000000000008','{"legType":"BOARDING","perVehicle":true,"attendanceMode":"BOARDING","faceRecognitionRequired":true}'::jsonb,'{}'::jsonb,'{}'::jsonb,'{}'::jsonb),
  ('d2e50000-0000-4000-8000-000000000221','d2e50000-0000-4000-8000-000000000004','ACTUAL_HEADCOUNT','d2e50000-0000-4000-8000-000000000010',NULL,TRUE,'Chốt sĩ số thực tế trước khi xuất phát',(CURRENT_DATE + 2)::timestamp + TIME '06:20',(CURRENT_DATE + 2)::timestamp + TIME '06:30',21,NOW(),NOW(),NULL,'{}'::jsonb,'{}'::jsonb,'{}'::jsonb,'{"purpose":"DEPARTURE","perVehicle":true,"includeStudents":true,"includeTeachers":true,"includeParents":true,"requiresSignedPhoto":true}'::jsonb),
  ('d2e50000-0000-4000-8000-000000000231','d2e50000-0000-4000-8000-000000000004','ATTENDANCE','d2e50000-0000-4000-8000-000000000014',NULL,TRUE,'Điểm danh trả xe 01',(CURRENT_DATE + 2)::timestamp + TIME '15:00',(CURRENT_DATE + 2)::timestamp + TIME '15:20',31,NOW(),NOW(),'d2e50000-0000-4000-8000-000000000005','{"legType":"ALIGHTING","perVehicle":true,"attendanceMode":"ALIGHTING","faceRecognitionRequired":false}'::jsonb,'{}'::jsonb,'{}'::jsonb,'{}'::jsonb),
  ('d2e50000-0000-4000-8000-000000000232','d2e50000-0000-4000-8000-000000000004','ATTENDANCE','d2e50000-0000-4000-8000-000000000014',NULL,TRUE,'Điểm danh trả xe 02',(CURRENT_DATE + 2)::timestamp + TIME '15:00',(CURRENT_DATE + 2)::timestamp + TIME '15:20',32,NOW(),NOW(),'d2e50000-0000-4000-8000-000000000007','{"legType":"ALIGHTING","perVehicle":true,"attendanceMode":"ALIGHTING","faceRecognitionRequired":false}'::jsonb,'{}'::jsonb,'{}'::jsonb,'{}'::jsonb),
  ('d2e50000-0000-4000-8000-000000000233','d2e50000-0000-4000-8000-000000000004','ATTENDANCE','d2e50000-0000-4000-8000-000000000014',NULL,TRUE,'Điểm danh trả xe 03',(CURRENT_DATE + 2)::timestamp + TIME '15:00',(CURRENT_DATE + 2)::timestamp + TIME '15:20',33,NOW(),NOW(),'d2e50000-0000-4000-8000-000000000008','{"legType":"ALIGHTING","perVehicle":true,"attendanceMode":"ALIGHTING","faceRecognitionRequired":false}'::jsonb,'{}'::jsonb,'{}'::jsonb,'{}'::jsonb);

-- 4) Roster 10 học sinh, khóa theo operation plan
INSERT INTO public.roster_import_batches (
  id, booking_id, school_id, uploaded_by_account_id, file_name, file_hash,
  status, total_rows, success_rows, failed_rows, retention_expires_at,
  started_at, completed_at
) VALUES (
  'd2e50000-0000-4000-8000-000000000006',
  'd2e50000-0000-4000-8000-000000000001',
  'c2f409d3-1551-4a3c-b87f-824895abcece',
  '8d065b6d-67c4-42d9-ae95-78a82ae7429c',
  'stage2-ready-roster.csv',
  'stage2-ready-roster-v1',
  'SUCCESS',
  10,
  10,
  0,
  NOW() + INTERVAL '365 days',
  NOW() - INTERVAL '1 day',
  NOW() - INTERVAL '1 day'
);

INSERT INTO public.booking_roster_students (
  id, school_id, import_batch_id, row_number, full_name_encrypted,
  full_name_masked, date_of_birth_encrypted, gender, student_code_hash,
  roster_identity_hash, class_name, normalized_class_name,
  parent_name_encrypted, parent_phone_encrypted, parent_phone_masked,
  notes_encrypted, roster_status, retention_expires_at, created_at,
  updated_at, operation_plan_id, face_samples, parent_email_encrypted,
  parent_email_hash
) VALUES
  ('d2e50000-0000-4000-8000-000000000101','c2f409d3-1551-4a3c-b87f-824895abcece','d2e50000-0000-4000-8000-000000000006',1,'Nguyễn An Nhiên','Nguyễn A. N.','2015-01-05','FEMALE','stage2-student-001','stage2-ready-identity-001','5A','5A','Hoàng Duy','0902000001','0902***001',NULL,'ACTIVE',NOW()+INTERVAL '365 days',NOW(),NOW(),'d2e50000-0000-4000-8000-000000000004','[{"provider":"DEMO","status":"READY","sampleId":"face-001"}]'::jsonb,'hoangduy20407@gmail.com','parent-email-hash-001'),
  ('d2e50000-0000-4000-8000-000000000102','c2f409d3-1551-4a3c-b87f-824895abcece','d2e50000-0000-4000-8000-000000000006',2,'Trần Minh Khôi','Trần M. K.','2015-02-12','MALE','stage2-student-002','stage2-ready-identity-002','5A','5A','Hoàng Duy','0902000001','0902***001',NULL,'ACTIVE',NOW()+INTERVAL '365 days',NOW(),NOW(),'d2e50000-0000-4000-8000-000000000004','[{"provider":"DEMO","status":"READY","sampleId":"face-002"}]'::jsonb,'hoangduy20407@gmail.com','parent-email-hash-001'),
  ('d2e50000-0000-4000-8000-000000000103','c2f409d3-1551-4a3c-b87f-824895abcece','d2e50000-0000-4000-8000-000000000006',3,'Lê Gia Hân','Lê G. H.','2015-03-18','FEMALE','stage2-student-003','stage2-ready-identity-003','5A','5A','Hoàng Duy','0902000001','0902***001',NULL,'ACTIVE',NOW()+INTERVAL '365 days',NOW(),NOW(),'d2e50000-0000-4000-8000-000000000004','[{"provider":"DEMO","status":"READY","sampleId":"face-003"}]'::jsonb,'hoangduy20407@gmail.com','parent-email-hash-001'),
  ('d2e50000-0000-4000-8000-000000000104','c2f409d3-1551-4a3c-b87f-824895abcece','d2e50000-0000-4000-8000-000000000006',4,'Phạm Bảo Nam','Phạm B. N.','2015-04-22','MALE','stage2-student-004','stage2-ready-identity-004','5A','5A','Hoàng Duy','0902000001','0902***001',NULL,'ACTIVE',NOW()+INTERVAL '365 days',NOW(),NOW(),'d2e50000-0000-4000-8000-000000000004','[{"provider":"DEMO","status":"READY","sampleId":"face-004"}]'::jsonb,'hoangduy20407@gmail.com','parent-email-hash-001'),
  ('d2e50000-0000-4000-8000-000000000105','c2f409d3-1551-4a3c-b87f-824895abcece','d2e50000-0000-4000-8000-000000000006',5,'Đỗ Nhật Minh','Đỗ N. M.','2015-05-09','MALE','stage2-student-005','stage2-ready-identity-005','5B','5B','Hoàng Đào','0902000002','0902***002',NULL,'ACTIVE',NOW()+INTERVAL '365 days',NOW(),NOW(),'d2e50000-0000-4000-8000-000000000004','[{"provider":"DEMO","status":"READY","sampleId":"face-005"}]'::jsonb,'daohoang2911@gmail.com','parent-email-hash-002'),
  ('d2e50000-0000-4000-8000-000000000106','c2f409d3-1551-4a3c-b87f-824895abcece','d2e50000-0000-4000-8000-000000000006',6,'Vũ Thanh Mai','Vũ T. M.','2015-06-11','FEMALE','stage2-student-006','stage2-ready-identity-006','5B','5B','Hoàng Đào','0902000002','0902***002',NULL,'ACTIVE',NOW()+INTERVAL '365 days',NOW(),NOW(),'d2e50000-0000-4000-8000-000000000004','[{"provider":"DEMO","status":"READY","sampleId":"face-006"}]'::jsonb,'daohoang2911@gmail.com','parent-email-hash-002'),
  ('d2e50000-0000-4000-8000-000000000107','c2f409d3-1551-4a3c-b87f-824895abcece','d2e50000-0000-4000-8000-000000000006',7,'Bùi Khánh Linh','Bùi K. L.','2015-07-19','FEMALE','stage2-student-007','stage2-ready-identity-007','5B','5B','Hoàng Đào','0902000002','0902***002',NULL,'ACTIVE',NOW()+INTERVAL '365 days',NOW(),NOW(),'d2e50000-0000-4000-8000-000000000004','[{"provider":"DEMO","status":"READY","sampleId":"face-007"}]'::jsonb,'daohoang2911@gmail.com','parent-email-hash-002'),
  ('d2e50000-0000-4000-8000-000000000108','c2f409d3-1551-4a3c-b87f-824895abcece','d2e50000-0000-4000-8000-000000000006',8,'Ngô Hải Đăng','Ngô H. Đ.','2015-08-25','MALE','stage2-student-008','stage2-ready-identity-008','5C','5C','Hoàng Đào','0902000002','0902***002',NULL,'ACTIVE',NOW()+INTERVAL '365 days',NOW(),NOW(),'d2e50000-0000-4000-8000-000000000004','[{"provider":"DEMO","status":"READY","sampleId":"face-008"}]'::jsonb,'daohoang2911@gmail.com','parent-email-hash-002'),
  ('d2e50000-0000-4000-8000-000000000109','c2f409d3-1551-4a3c-b87f-824895abcece','d2e50000-0000-4000-8000-000000000006',9,'Đặng Phương Anh','Đặng P. A.','2015-09-15','FEMALE','stage2-student-009','stage2-ready-identity-009','5C','5C','Hoàng Đào','0902000002','0902***002',NULL,'ACTIVE',NOW()+INTERVAL '365 days',NOW(),NOW(),'d2e50000-0000-4000-8000-000000000004','[{"provider":"DEMO","status":"READY","sampleId":"face-009"}]'::jsonb,'daohoang2911@gmail.com','parent-email-hash-002'),
  ('d2e50000-0000-4000-8000-000000000110','c2f409d3-1551-4a3c-b87f-824895abcece','d2e50000-0000-4000-8000-000000000006',10,'Cao Tuấn Kiệt','Cao T. K.','2015-10-03','MALE','stage2-student-010','stage2-ready-identity-010','5C','5C','Hoàng Đào','0902000002','0902***002',NULL,'ACTIVE',NOW()+INTERVAL '365 days',NOW(),NOW(),'d2e50000-0000-4000-8000-000000000004','[{"provider":"DEMO","status":"READY","sampleId":"face-010"}]'::jsonb,'daohoang2911@gmail.com','parent-email-hash-002');

INSERT INTO public.operation_vehicle_rosters (
  id, operation_plan_id, operation_vehicle_id, roster_student_id,
  assigned_by_account_id, active, assigned_at, created_at, updated_at
) VALUES
  ('d2e50000-0000-4000-8000-000000000301','d2e50000-0000-4000-8000-000000000004','d2e50000-0000-4000-8000-000000000005','d2e50000-0000-4000-8000-000000000101','e8e8432e-44d5-4df8-9f13-986c51dc98d9',TRUE,NOW(),NOW(),NOW()),
  ('d2e50000-0000-4000-8000-000000000302','d2e50000-0000-4000-8000-000000000004','d2e50000-0000-4000-8000-000000000005','d2e50000-0000-4000-8000-000000000102','e8e8432e-44d5-4df8-9f13-986c51dc98d9',TRUE,NOW(),NOW(),NOW()),
  ('d2e50000-0000-4000-8000-000000000303','d2e50000-0000-4000-8000-000000000004','d2e50000-0000-4000-8000-000000000005','d2e50000-0000-4000-8000-000000000103','e8e8432e-44d5-4df8-9f13-986c51dc98d9',TRUE,NOW(),NOW(),NOW()),
  ('d2e50000-0000-4000-8000-000000000304','d2e50000-0000-4000-8000-000000000004','d2e50000-0000-4000-8000-000000000005','d2e50000-0000-4000-8000-000000000104','e8e8432e-44d5-4df8-9f13-986c51dc98d9',TRUE,NOW(),NOW(),NOW()),
  ('d2e50000-0000-4000-8000-000000000305','d2e50000-0000-4000-8000-000000000004','d2e50000-0000-4000-8000-000000000007','d2e50000-0000-4000-8000-000000000105','e8e8432e-44d5-4df8-9f13-986c51dc98d9',TRUE,NOW(),NOW(),NOW()),
  ('d2e50000-0000-4000-8000-000000000306','d2e50000-0000-4000-8000-000000000004','d2e50000-0000-4000-8000-000000000007','d2e50000-0000-4000-8000-000000000106','e8e8432e-44d5-4df8-9f13-986c51dc98d9',TRUE,NOW(),NOW(),NOW()),
  ('d2e50000-0000-4000-8000-000000000307','d2e50000-0000-4000-8000-000000000004','d2e50000-0000-4000-8000-000000000007','d2e50000-0000-4000-8000-000000000107','e8e8432e-44d5-4df8-9f13-986c51dc98d9',TRUE,NOW(),NOW(),NOW()),
  ('d2e50000-0000-4000-8000-000000000308','d2e50000-0000-4000-8000-000000000004','d2e50000-0000-4000-8000-000000000008','d2e50000-0000-4000-8000-000000000108','e8e8432e-44d5-4df8-9f13-986c51dc98d9',TRUE,NOW(),NOW(),NOW()),
  ('d2e50000-0000-4000-8000-000000000309','d2e50000-0000-4000-8000-000000000004','d2e50000-0000-4000-8000-000000000008','d2e50000-0000-4000-8000-000000000109','e8e8432e-44d5-4df8-9f13-986c51dc98d9',TRUE,NOW(),NOW(),NOW()),
  ('d2e50000-0000-4000-8000-000000000310','d2e50000-0000-4000-8000-000000000004','d2e50000-0000-4000-8000-000000000008','d2e50000-0000-4000-8000-000000000110','e8e8432e-44d5-4df8-9f13-986c51dc98d9',TRUE,NOW(),NOW(),NOW());

-- 5) Người đi kèm, quyền field trip, phụ huynh Google và consent
INSERT INTO public.booking_roster_accompanying (
  id, school_id, import_batch_id, operation_plan_id, row_number,
  participant_role, full_name_encrypted, full_name_masked, phone_encrypted,
  phone_masked, phone_hash, accompanying_identity_hash, assigned_class_name,
  operation_vehicle_id, roster_status, account_provision_status,
  retention_expires_at, account_id, user_profile_id, created_at,
  updated_at, email_encrypted
) VALUES
  ('d2e50000-0000-4000-8000-000000000401','c2f409d3-1551-4a3c-b87f-824895abcece','d2e50000-0000-4000-8000-000000000006','d2e50000-0000-4000-8000-000000000004',1,'TOUR_GUIDE','Trần Khánh Vinh','Trần K. V.','0903000001','0903***001','phone-guide-001','stage2-guide-001',NULL,'d2e50000-0000-4000-8000-000000000005','ACTIVE','LINKED_EXISTING',NOW()+INTERVAL '365 days','81a6916b-328f-4672-8ec0-4e85db0e3898','e32a8a33-f536-434e-aecd-5333eb77c073',NOW(),NOW(),'trunkvtv123@gmail.com'),
  ('d2e50000-0000-4000-8000-000000000402','c2f409d3-1551-4a3c-b87f-824895abcece','d2e50000-0000-4000-8000-000000000006','d2e50000-0000-4000-8000-000000000004',2,'TOUR_GUIDE','Tuấn Anh','Tuấn A.','0903000002','0903***002','phone-guide-002','stage2-guide-002',NULL,'d2e50000-0000-4000-8000-000000000007','ACTIVE','LINKED_EXISTING',NOW()+INTERVAL '365 days','ce956a8b-e6aa-45b1-9f5e-24019a51b750','595248cc-1de8-4ff8-b4a4-54f0ea7d5fd7',NOW(),NOW(),'tuananhtenvip@gmail.com'),
  ('d2e50000-0000-4000-8000-000000000403','c2f409d3-1551-4a3c-b87f-824895abcece','d2e50000-0000-4000-8000-000000000006','d2e50000-0000-4000-8000-000000000004',3,'TOUR_GUIDE','Hoàng Văn Duy','Hoàng V. D.','0903000003','0903***003','phone-guide-003','stage2-guide-003',NULL,'d2e50000-0000-4000-8000-000000000008','ACTIVE','LINKED_EXISTING',NOW()+INTERVAL '365 days','49f66f33-9a9e-4309-af3b-6a4126d1706f','7b48e741-867c-48dd-83bd-d25334007b71',NOW(),NOW(),'duyhvhe180050@fpt.edu.vn'),
  ('d2e50000-0000-4000-8000-000000000411','c2f409d3-1551-4a3c-b87f-824895abcece','d2e50000-0000-4000-8000-000000000006','d2e50000-0000-4000-8000-000000000004',11,'HOMEROOM_TEACHER','Lâm Thị Kim Oanh','Lâm T. K. O.','0904000001','0904***001','phone-teacher-001','stage2-teacher-001','5A','d2e50000-0000-4000-8000-000000000005','ACTIVE','LINKED_EXISTING',NOW()+INTERVAL '365 days','1f9c3021-2923-4de7-8b5f-c2097eb0f6be','17f9f816-1850-4e9b-a2be-d55f4569a716',NOW(),NOW(),'tuananhhercules@gmail.com'),
  ('d2e50000-0000-4000-8000-000000000412','c2f409d3-1551-4a3c-b87f-824895abcece','d2e50000-0000-4000-8000-000000000006','d2e50000-0000-4000-8000-000000000004',12,'HOMEROOM_TEACHER','Trương Văn Phúc','Trương V. P.','0904000002','0904***002','phone-teacher-002','stage2-teacher-002','5B','d2e50000-0000-4000-8000-000000000007','ACTIVE','LINKED_EXISTING',NOW()+INTERVAL '365 days','f36bc432-3314-4af9-afb8-6689be18e561','d531e04f-8c92-46b1-b692-720c56e0e105',NOW(),NOW(),'he186184tranxuanchien@gmail.com'),
  ('d2e50000-0000-4000-8000-000000000413','c2f409d3-1551-4a3c-b87f-824895abcece','d2e50000-0000-4000-8000-000000000006','d2e50000-0000-4000-8000-000000000004',13,'HOMEROOM_TEACHER','Đinh Thị Hạnh','Đinh T. H.','0904000003','0904***003','phone-teacher-003','stage2-teacher-003','5C','d2e50000-0000-4000-8000-000000000008','ACTIVE','LINKED_EXISTING',NOW()+INTERVAL '365 days','849fe2ea-0e16-4093-a1af-70fb4a2a7bce','0afb79fc-7a63-44b6-83b9-d10bec047b49',NOW(),NOW(),'0367743796.fhd@gmail.com'),
  ('d2e50000-0000-4000-8000-000000000421','c2f409d3-1551-4a3c-b87f-824895abcece','d2e50000-0000-4000-8000-000000000006','d2e50000-0000-4000-8000-000000000004',21,'ACCOMPANYING_PARENT','Hoàng Duy','Hoàng D.','0902000001','0902***001','phone-parent-001','stage2-parent-001','5A','d2e50000-0000-4000-8000-000000000005','ACTIVE','LINKED_EXISTING',NOW()+INTERVAL '365 days','b1452ce8-35aa-4aa3-8ecf-71eb3ce89951','b8ef14a8-8711-41ee-93d6-3b34abfb0c93',NOW(),NOW(),'hoangduy20407@gmail.com'),
  ('d2e50000-0000-4000-8000-000000000422','c2f409d3-1551-4a3c-b87f-824895abcece','d2e50000-0000-4000-8000-000000000006','d2e50000-0000-4000-8000-000000000004',22,'ACCOMPANYING_PARENT','Hoàng Đào','Hoàng Đ.','0902000002','0902***002','phone-parent-002','stage2-parent-002','5B, 5C','d2e50000-0000-4000-8000-000000000007','ACTIVE','LINKED_EXISTING',NOW()+INTERVAL '365 days','15f9be7d-b57c-46cb-a9f8-0a7c8ceffe1f','5fe6bd48-bcaf-4927-9bf9-23c80e49dae5',NOW(),NOW(),'daohoang2911@gmail.com');

INSERT INTO public.trip_field_grants (
  id, account_id, operation_plan_id, accompanying_id, participant_role,
  operation_vehicle_id, vehicle_scope, capabilities, status, starts_at,
  expires_at, created_at, updated_at
) VALUES
  ('d2e50000-0000-4000-8000-000000000501','81a6916b-328f-4672-8ec0-4e85db0e3898','d2e50000-0000-4000-8000-000000000004','d2e50000-0000-4000-8000-000000000401','TOUR_GUIDE','d2e50000-0000-4000-8000-000000000005','ASSIGNED_VEHICLE','["ATTENDANCE_OPERATE","MEDIA_UPLOAD","FACE_ENROLLMENT_CAPTURE","GPS_TRACKING"]'::jsonb,'ACTIVE',(CURRENT_DATE + 2)::timestamp - INTERVAL '1 day',(CURRENT_DATE + 3)::timestamp,NOW(),NOW()),
  ('d2e50000-0000-4000-8000-000000000502','ce956a8b-e6aa-45b1-9f5e-24019a51b750','d2e50000-0000-4000-8000-000000000004','d2e50000-0000-4000-8000-000000000402','TOUR_GUIDE','d2e50000-0000-4000-8000-000000000007','ASSIGNED_VEHICLE','["ATTENDANCE_OPERATE","MEDIA_UPLOAD","FACE_ENROLLMENT_CAPTURE","GPS_TRACKING"]'::jsonb,'ACTIVE',(CURRENT_DATE + 2)::timestamp - INTERVAL '1 day',(CURRENT_DATE + 3)::timestamp,NOW(),NOW()),
  ('d2e50000-0000-4000-8000-000000000503','49f66f33-9a9e-4309-af3b-6a4126d1706f','d2e50000-0000-4000-8000-000000000004','d2e50000-0000-4000-8000-000000000403','TOUR_GUIDE','d2e50000-0000-4000-8000-000000000008','ASSIGNED_VEHICLE','["ATTENDANCE_OPERATE","MEDIA_UPLOAD","FACE_ENROLLMENT_CAPTURE","GPS_TRACKING"]'::jsonb,'ACTIVE',(CURRENT_DATE + 2)::timestamp - INTERVAL '1 day',(CURRENT_DATE + 3)::timestamp,NOW(),NOW()),
  ('d2e50000-0000-4000-8000-000000000511','1f9c3021-2923-4de7-8b5f-c2097eb0f6be','d2e50000-0000-4000-8000-000000000004','d2e50000-0000-4000-8000-000000000411','HOMEROOM_TEACHER','d2e50000-0000-4000-8000-000000000005','ASSIGNED_VEHICLE','["ATTENDANCE_OPERATE","MEDIA_UPLOAD","FACE_ENROLLMENT_CAPTURE"]'::jsonb,'ACTIVE',(CURRENT_DATE + 2)::timestamp - INTERVAL '1 day',(CURRENT_DATE + 3)::timestamp,NOW(),NOW()),
  ('d2e50000-0000-4000-8000-000000000512','f36bc432-3314-4af9-afb8-6689be18e561','d2e50000-0000-4000-8000-000000000004','d2e50000-0000-4000-8000-000000000412','HOMEROOM_TEACHER','d2e50000-0000-4000-8000-000000000007','ASSIGNED_VEHICLE','["ATTENDANCE_OPERATE","MEDIA_UPLOAD","FACE_ENROLLMENT_CAPTURE"]'::jsonb,'ACTIVE',(CURRENT_DATE + 2)::timestamp - INTERVAL '1 day',(CURRENT_DATE + 3)::timestamp,NOW(),NOW()),
  ('d2e50000-0000-4000-8000-000000000513','849fe2ea-0e16-4093-a1af-70fb4a2a7bce','d2e50000-0000-4000-8000-000000000004','d2e50000-0000-4000-8000-000000000413','HOMEROOM_TEACHER','d2e50000-0000-4000-8000-000000000008','ASSIGNED_VEHICLE','["ATTENDANCE_OPERATE","MEDIA_UPLOAD","FACE_ENROLLMENT_CAPTURE"]'::jsonb,'ACTIVE',(CURRENT_DATE + 2)::timestamp - INTERVAL '1 day',(CURRENT_DATE + 3)::timestamp,NOW(),NOW()),
  ('d2e50000-0000-4000-8000-000000000521','b1452ce8-35aa-4aa3-8ecf-71eb3ce89951','d2e50000-0000-4000-8000-000000000004','d2e50000-0000-4000-8000-000000000421','ACCOMPANYING_PARENT','d2e50000-0000-4000-8000-000000000005','ASSIGNED_VEHICLE','["ATTENDANCE_VIEW","MEDIA_VIEW","LOCATION_VIEW"]'::jsonb,'ACTIVE',(CURRENT_DATE + 2)::timestamp - INTERVAL '1 day',(CURRENT_DATE + 3)::timestamp,NOW(),NOW()),
  ('d2e50000-0000-4000-8000-000000000522','15f9be7d-b57c-46cb-a9f8-0a7c8ceffe1f','d2e50000-0000-4000-8000-000000000004','d2e50000-0000-4000-8000-000000000422','ACCOMPANYING_PARENT','d2e50000-0000-4000-8000-000000000007','ASSIGNED_VEHICLE','["ATTENDANCE_VIEW","MEDIA_VIEW","LOCATION_VIEW"]'::jsonb,'ACTIVE',(CURRENT_DATE + 2)::timestamp - INTERVAL '1 day',(CURRENT_DATE + 3)::timestamp,NOW(),NOW());

INSERT INTO public.parent_links (
  id, link_type, parent_profile_id, parent_user_id, roster_student_id,
  operation_plan_id, school_id, status, student_display_name, guardian_name,
  relationship, contact_phone, note, linked_at, verified_by_system, attrs,
  created_at, updated_at, roster_accompanying_id
) VALUES
  ('d2e50000-0000-4000-8000-000000000601','TRIP','b8ef14a8-8711-41ee-93d6-3b34abfb0c93','b1452ce8-35aa-4aa3-8ecf-71eb3ce89951','d2e50000-0000-4000-8000-000000000101','d2e50000-0000-4000-8000-000000000004','c2f409d3-1551-4a3c-b87f-824895abcece','ACTIVE','Nguyễn A. N.','Hoàng Duy','Phụ huynh','0902***001','Phụ huynh đăng nhập Google.',NOW(),TRUE,'{"loginProvider":"GOOGLE","demo":"stage2"}'::jsonb,NOW(),NOW(),'d2e50000-0000-4000-8000-000000000421'),
  ('d2e50000-0000-4000-8000-000000000602','TRIP','b8ef14a8-8711-41ee-93d6-3b34abfb0c93','b1452ce8-35aa-4aa3-8ecf-71eb3ce89951','d2e50000-0000-4000-8000-000000000102','d2e50000-0000-4000-8000-000000000004','c2f409d3-1551-4a3c-b87f-824895abcece','ACTIVE','Trần M. K.','Hoàng Duy','Phụ huynh','0902***001','Phụ huynh đăng nhập Google.',NOW(),TRUE,'{"loginProvider":"GOOGLE","demo":"stage2"}'::jsonb,NOW(),NOW(),'d2e50000-0000-4000-8000-000000000421'),
  ('d2e50000-0000-4000-8000-000000000603','TRIP','b8ef14a8-8711-41ee-93d6-3b34abfb0c93','b1452ce8-35aa-4aa3-8ecf-71eb3ce89951','d2e50000-0000-4000-8000-000000000103','d2e50000-0000-4000-8000-000000000004','c2f409d3-1551-4a3c-b87f-824895abcece','ACTIVE','Lê G. H.','Hoàng Duy','Phụ huynh','0902***001','Phụ huynh đăng nhập Google.',NOW(),TRUE,'{"loginProvider":"GOOGLE","demo":"stage2"}'::jsonb,NOW(),NOW(),'d2e50000-0000-4000-8000-000000000421'),
  ('d2e50000-0000-4000-8000-000000000604','TRIP','b8ef14a8-8711-41ee-93d6-3b34abfb0c93','b1452ce8-35aa-4aa3-8ecf-71eb3ce89951','d2e50000-0000-4000-8000-000000000104','d2e50000-0000-4000-8000-000000000004','c2f409d3-1551-4a3c-b87f-824895abcece','ACTIVE','Phạm B. N.','Hoàng Duy','Phụ huynh','0902***001','Phụ huynh đăng nhập Google.',NOW(),TRUE,'{"loginProvider":"GOOGLE","demo":"stage2"}'::jsonb,NOW(),NOW(),'d2e50000-0000-4000-8000-000000000421'),
  ('d2e50000-0000-4000-8000-000000000605','TRIP','5fe6bd48-bcaf-4927-9bf9-23c80e49dae5','15f9be7d-b57c-46cb-a9f8-0a7c8ceffe1f','d2e50000-0000-4000-8000-000000000105','d2e50000-0000-4000-8000-000000000004','c2f409d3-1551-4a3c-b87f-824895abcece','ACTIVE','Đỗ N. M.','Hoàng Đào','Phụ huynh','0902***002','Phụ huynh đăng nhập Google.',NOW(),TRUE,'{"loginProvider":"GOOGLE","demo":"stage2"}'::jsonb,NOW(),NOW(),'d2e50000-0000-4000-8000-000000000422'),
  ('d2e50000-0000-4000-8000-000000000606','TRIP','5fe6bd48-bcaf-4927-9bf9-23c80e49dae5','15f9be7d-b57c-46cb-a9f8-0a7c8ceffe1f','d2e50000-0000-4000-8000-000000000106','d2e50000-0000-4000-8000-000000000004','c2f409d3-1551-4a3c-b87f-824895abcece','ACTIVE','Vũ T. M.','Hoàng Đào','Phụ huynh','0902***002','Phụ huynh đăng nhập Google.',NOW(),TRUE,'{"loginProvider":"GOOGLE","demo":"stage2"}'::jsonb,NOW(),NOW(),'d2e50000-0000-4000-8000-000000000422'),
  ('d2e50000-0000-4000-8000-000000000607','TRIP','5fe6bd48-bcaf-4927-9bf9-23c80e49dae5','15f9be7d-b57c-46cb-a9f8-0a7c8ceffe1f','d2e50000-0000-4000-8000-000000000107','d2e50000-0000-4000-8000-000000000004','c2f409d3-1551-4a3c-b87f-824895abcece','ACTIVE','Bùi K. L.','Hoàng Đào','Phụ huynh','0902***002','Phụ huynh đăng nhập Google.',NOW(),TRUE,'{"loginProvider":"GOOGLE","demo":"stage2"}'::jsonb,NOW(),NOW(),'d2e50000-0000-4000-8000-000000000422'),
  ('d2e50000-0000-4000-8000-000000000608','TRIP','5fe6bd48-bcaf-4927-9bf9-23c80e49dae5','15f9be7d-b57c-46cb-a9f8-0a7c8ceffe1f','d2e50000-0000-4000-8000-000000000108','d2e50000-0000-4000-8000-000000000004','c2f409d3-1551-4a3c-b87f-824895abcece','ACTIVE','Ngô H. Đ.','Hoàng Đào','Phụ huynh','0902***002','Phụ huynh đăng nhập Google.',NOW(),TRUE,'{"loginProvider":"GOOGLE","demo":"stage2"}'::jsonb,NOW(),NOW(),'d2e50000-0000-4000-8000-000000000422'),
  ('d2e50000-0000-4000-8000-000000000609','TRIP','5fe6bd48-bcaf-4927-9bf9-23c80e49dae5','15f9be7d-b57c-46cb-a9f8-0a7c8ceffe1f','d2e50000-0000-4000-8000-000000000109','d2e50000-0000-4000-8000-000000000004','c2f409d3-1551-4a3c-b87f-824895abcece','ACTIVE','Đặng P. A.','Hoàng Đào','Phụ huynh','0902***002','Phụ huynh đăng nhập Google.',NOW(),TRUE,'{"loginProvider":"GOOGLE","demo":"stage2"}'::jsonb,NOW(),NOW(),'d2e50000-0000-4000-8000-000000000422'),
  ('d2e50000-0000-4000-8000-000000000610','TRIP','5fe6bd48-bcaf-4927-9bf9-23c80e49dae5','15f9be7d-b57c-46cb-a9f8-0a7c8ceffe1f','d2e50000-0000-4000-8000-000000000110','d2e50000-0000-4000-8000-000000000004','c2f409d3-1551-4a3c-b87f-824895abcece','ACTIVE','Cao T. K.','Hoàng Đào','Phụ huynh','0902***002','Phụ huynh đăng nhập Google.',NOW(),TRUE,'{"loginProvider":"GOOGLE","demo":"stage2"}'::jsonb,NOW(),NOW(),'d2e50000-0000-4000-8000-000000000422');

INSERT INTO public.authorization_records (
  id, operation_plan_id, roster_student_id, scope, authorized,
  confirmation_channel, confirmation_note, confirmed_by, confirmed_at,
  created_at, consent_proof
)
SELECT
  ('d2e50000-0000-4000-8000-0000000007' || LPAD(row_number::text, 2, '0'))::uuid,
  'd2e50000-0000-4000-8000-000000000004',
  id,
  'FACE_ATTENDANCE',
  TRUE,
  'PARENT_ONLINE',
  'Phụ huynh đã đồng thuận online trước demo Stage 2.',
  CASE WHEN row_number <= 4 THEN 'b8ef14a8-8711-41ee-93d6-3b34abfb0c93'::uuid ELSE '5fe6bd48-bcaf-4927-9bf9-23c80e49dae5'::uuid END,
  NOW() - INTERVAL '1 day',
  NOW(),
  jsonb_build_object('provider','GOOGLE','demo','stage2','studentRow',row_number)
FROM public.booking_roster_students
WHERE operation_plan_id = 'd2e50000-0000-4000-8000-000000000004';

COMMIT;

-- Verify sau khi chạy
SELECT
  op.id AS operation_plan_id,
  op.status AS plan_status,
  op.planned_date,
  b.status AS booking_status,
  tp.name AS tour_name,
  COUNT(DISTINCT ov.id) AS vehicle_count,
  COUNT(DISTINCT brs.id) AS student_count,
  COUNT(DISTINCT pl.id) AS parent_link_count,
  COUNT(DISTINCT ar.id) AS face_consent_count,
  COUNT(DISTINCT tfg.id) AS active_grant_count
FROM public.operation_plans op
JOIN public.bookings b ON b.id = op.booking_id
JOIN public.tour_packages tp ON tp.id = b.tour_package_id
LEFT JOIN public.operation_vehicles ov ON ov.operation_plan_id = op.id
LEFT JOIN public.booking_roster_students brs ON brs.operation_plan_id = op.id
LEFT JOIN public.parent_links pl ON pl.operation_plan_id = op.id
LEFT JOIN public.authorization_records ar ON ar.operation_plan_id = op.id
LEFT JOIN public.trip_field_grants tfg ON tfg.operation_plan_id = op.id AND tfg.status = 'ACTIVE'
WHERE op.id = 'd2e50000-0000-4000-8000-000000000004'
GROUP BY op.id, op.status, op.planned_date, b.status, tp.name;

SELECT
  a.email,
  a.auth_provider,
  a.status,
  a.must_change_password,
  string_agg(r.code, ', ' ORDER BY r.code) AS roles,
  up.role_type AS profile_role
FROM public.accounts a
JOIN public.account_roles ar ON ar.account_id = a.id
JOIN public.roles r ON r.id = ar.role_id
LEFT JOIN public.user_profiles up ON up.account_id = a.id
WHERE lower(a.email) IN (
  'admin@test.vn',
  'giaphotboycp123@gmail.com',
  'duyfa93@gmail.com',
  'thuthaox7@gmail.com',
  'giapnetherite6767@gmail.com',
  'giappqhe186239@fpt.edu.vn',
  '01687911232.fhd@gmail.com',
  'thanhgiongfhd@gmail.com',
  'anhcpthe186751@fpt.edu.vn',
  'trunkvtv123@gmail.com',
  'tuananhtenvip@gmail.com',
  'duyhvhe180050@fpt.edu.vn',
  'tuananhhercules@gmail.com',
  'he186184tranxuanchien@gmail.com',
  '0367743796.fhd@gmail.com',
  'hoangduy20407@gmail.com',
  'daohoang2911@gmail.com'
)
GROUP BY a.email, a.auth_provider, a.status, a.must_change_password, up.role_type
ORDER BY a.email;
