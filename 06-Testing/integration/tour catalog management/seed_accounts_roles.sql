-- =====================================================================
-- Seed accounts + gán roles + user_profiles (idempotent)
-- Password mọi account: 123456  (BCrypt $2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu)
--
-- Nguồn chuẩn: public_backup.sql (Supabase dump 2026-08-07)
--   • RBAC role code SCHOOL_REPRESENTATIVE  ≠ roles.code / account_roles
--   • user_profiles.role_type SCHOOL_REP      (entity @SQLRestriction)
--   • ADMIN seed = admin.demo@seed.vn         (không dùng admin.seed — không có trong DB)
--
-- Prerequisite: bảng roles đã có (app boot RbacBootstrapRunner / Flyway).
-- Chạy:
--   psql "<POSTGRES_URL>" -f seed_accounts_roles.sql
--   hoặc paste vào Supabase SQL Editor / DBeaver.
-- =====================================================================

BEGIN;

-- Fail fast nếu roles chưa seed
DO $$
DECLARE
  missing text;
BEGIN
  SELECT string_agg(c, ', ' ORDER BY c)
  INTO missing
  FROM (VALUES
    ('ADMIN'),
    ('SALES_STAFF'),
    ('TOUR_MANAGER'),
    ('TOUR_OPERATOR_STAFF'),
    ('SCHOOL_REPRESENTATIVE'),
    ('TOUR_GUIDE'),
    ('TEACHER'),
    ('PARENT')
  ) AS need(c)
  WHERE NOT EXISTS (SELECT 1 FROM public.roles r WHERE r.code = need.c);

  IF missing IS NOT NULL THEN
    RAISE EXCEPTION
      'Missing roles in public.roles: %. Start the API once so RbacBootstrapRunner seeds roles, then re-run this script.',
      missing;
  END IF;
END $$;

-- School (cần cho SCHOOL_REP.school_id) — khớp public_backup.sql
INSERT INTO public.schools (
  id, address_line, created_at, email, name, phone, status, updated_at, school_code, latitude, longitude
) VALUES (
  '57fa2c8a-be20-5ae9-85ec-e2203d87ef47',
  '12 Nguyễn Trãi, Thanh Xuân, Hà Nội',
  '2026-08-05 01:00:00+00',
  'contact@seedschool.vn',
  'Trường Tiểu học Nguyễn Seed',
  '+84243900001',
  'ACTIVE',
  '2026-08-05 01:00:00+00',
  'SEED-SCHOOL-01',
  21.0025,
  105.8000
)
ON CONFLICT (id) DO UPDATE SET
  status = 'ACTIVE',
  school_code = EXCLUDED.school_code,
  updated_at = EXCLUDED.updated_at;

-- School gắn teacher.xe01 (có trong dump; optional cho catalog TC)
INSERT INTO public.schools (
  id, address_line, created_at, email, name, phone, status, updated_at
) VALUES (
  'd0bcfe41-faf0-462f-9598-e31e24641d0e',
  'Vĩnh Lại, Hải Phòng',
  '2026-06-27 20:38:04.837097+00',
  'unghoe@school.edu.vn',
  'THCS Ứng Hòe',
  '0387911232',
  'ACTIVE',
  '2026-06-27 20:38:04.837097+00'
)
ON CONFLICT (id) DO NOTHING;

-- ---------------------------------------------------------------------
-- Accounts (đúng UUID / email / phone như public_backup.sql)
-- password_hash = BCrypt("123456")
--
-- ON CONFLICT (id) không đủ: email/username/phone có thể đang gắn account UUID khác
-- → giải phóng unique keys trước, rồi mới upsert theo id.
-- ---------------------------------------------------------------------

-- Xóa account seed sai (không tồn tại trong dump)
DELETE FROM public.account_roles WHERE account_id = 'a0000000-0000-4000-8000-00000000ad01';
DELETE FROM public.user_profiles WHERE account_id = 'a0000000-0000-4000-8000-00000000ad01';
DELETE FROM public.accounts WHERE id = 'a0000000-0000-4000-8000-00000000ad01';

-- Park accounts chiếm email/username/phone seed nhưng khác UUID chuẩn
WITH seed AS (
  SELECT * FROM (VALUES
    ('dd000000-0000-4000-8000-0000000000ad'::uuid, 'admin.demo@seed.vn',     'admin.demo',     '+84931000010'),
    ('ed4f2ee2-d84f-55ad-8c68-93ab3b1e29b2'::uuid, 'sale.seed@seed.vn',      'sale.seed',      '+84931000001'),
    ('584580c1-c732-5c25-9b71-2811062d9916'::uuid, 'tm.seed@seed.vn',        'tm.seed',        '+84931000002'),
    ('14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2'::uuid, 'ops.seed@seed.vn',       'ops.seed',       '+84931000003'),
    ('32ab9e96-e2a1-5422-a997-ac42de8d87c0'::uuid, 'schoolrep.seed@seed.vn', 'schoolrep.seed', '+84931000004'),
    ('9f19b19f-9228-5c0c-8de8-e0d0a15e10c1'::uuid, 'guide1.seed@seed.vn',    'guide1.seed',    '+84931000005'),
    ('5a23ed8e-2cc0-5bbb-be18-474479719fe0'::uuid, 'guide2.seed@seed.vn',    'guide2.seed',    '+84931000006'),
    ('acf3b91f-c96a-5080-ac9c-e9c955421499'::uuid, 'teacher.seed@seed.vn',   'teacher.seed',   '+84931000007'),
    ('3ad1820c-b61f-5078-acda-d83a8fc673a6'::uuid, 'parent.me@seed.vn',      'parent.me',      '+84931000008'),
    ('77c6a4d3-f714-5411-93d0-c14e937f6837'::uuid, 'parent.demo@seed.vn',    'parent.demo',    '+84931000009'),
    ('c1a10001-a7e3-4000-8000-000000000001'::uuid, 'teacher.xe01@seed.vn',   'teacher.xe01',   '+84931000233')
  ) AS t(id, email, username, phone)
)
UPDATE public.accounts a
SET
  email = CASE
    WHEN EXISTS (
      SELECT 1 FROM seed s
      WHERE lower(s.email) = lower(a.email) AND s.id <> a.id
    ) THEN 'archived+' || a.id::text || '@orphan.local'
    ELSE a.email
  END,
  username = CASE
    WHEN EXISTS (
      SELECT 1 FROM seed s
      WHERE s.username = a.username AND s.id <> a.id
    ) THEN 'archived_' || replace(a.id::text, '-', '')
    ELSE a.username
  END,
  phone_number = CASE
    WHEN EXISTS (
      SELECT 1 FROM seed s
      WHERE s.phone = a.phone_number AND s.id <> a.id
    ) THEN NULL
    ELSE a.phone_number
  END,
  updated_at = NOW()
WHERE EXISTS (
  SELECT 1 FROM seed s
  WHERE s.id <> a.id
    AND (
      lower(s.email) = lower(a.email)
      OR s.username = a.username
      OR s.phone = a.phone_number
    )
);

INSERT INTO public.accounts (
  id, phone_number, email, username, password_hash, full_name, status, auth_provider,
  terms_accepted_at, terms_version, created_at, updated_at, must_change_password
) VALUES
  ('dd000000-0000-4000-8000-0000000000ad', '+84931000010', 'admin.demo@seed.vn',     'admin.demo',     '$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu', 'Quản Trị Demo',               'ACTIVE', 'LOCAL', '2026-08-06 19:12:31.03197+00', '2026', '2026-08-06 19:12:31.03197+00', '2026-08-06 19:12:31.03197+00', false),
  ('ed4f2ee2-d84f-55ad-8c68-93ab3b1e29b2', '+84931000001', 'sale.seed@seed.vn',      'sale.seed',      '$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu', 'Trần Sale Seed',              'ACTIVE', 'LOCAL', '2026-08-05 01:00:00+00', '2026', '2026-08-05 01:00:00+00', '2026-08-05 01:00:00+00', false),
  ('584580c1-c732-5c25-9b71-2811062d9916', '+84931000002', 'tm.seed@seed.vn',        'tm.seed',        '$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu', 'Nguyễn Manager Seed',         'ACTIVE', 'LOCAL', '2026-08-05 01:00:00+00', '2026', '2026-08-05 01:00:00+00', '2026-08-05 01:00:00+00', false),
  ('14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2', '+84931000003', 'ops.seed@seed.vn',       'ops.seed',       '$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu', 'Lê Operator Seed',            'ACTIVE', 'LOCAL', '2026-08-05 01:00:00+00', '2026', '2026-08-05 01:00:00+00', '2026-08-05 01:00:00+00', false),
  ('32ab9e96-e2a1-5422-a997-ac42de8d87c0', '+84931000004', 'schoolrep.seed@seed.vn', 'schoolrep.seed', '$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu', 'Phạm Hiệu Phó Seed',          'ACTIVE', 'LOCAL', '2026-08-05 01:00:00+00', '2026', '2026-08-05 01:00:00+00', '2026-08-05 01:00:00+00', false),
  ('9f19b19f-9228-5c0c-8de8-e0d0a15e10c1', '+84931000005', 'guide1.seed@seed.vn',    'guide1.seed',    '$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu', 'Võ Hướng Dẫn 1',              'ACTIVE', 'LOCAL', '2026-08-05 01:00:00+00', '2026', '2026-08-05 01:00:00+00', '2026-08-05 01:00:00+00', false),
  ('5a23ed8e-2cc0-5bbb-be18-474479719fe0', '+84931000006', 'guide2.seed@seed.vn',    'guide2.seed',    '$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu', 'Đỗ Hướng Dẫn 2',              'ACTIVE', 'LOCAL', '2026-08-05 01:00:00+00', '2026', '2026-08-05 01:00:00+00', '2026-08-05 01:00:00+00', false),
  ('acf3b91f-c96a-5080-ac9c-e9c955421499', '+84931000007', 'teacher.seed@seed.vn',   'teacher.seed',   '$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu', 'Hoàng Cô Chủ Nhiệm',          'ACTIVE', 'LOCAL', '2026-08-05 01:00:00+00', '2026', '2026-08-05 01:00:00+00', '2026-08-05 01:00:00+00', false),
  ('3ad1820c-b61f-5078-acda-d83a8fc673a6', '+84931000008', 'parent.me@seed.vn',      'parent.me',      '$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu', 'Phụ Huynh Của Bạn (Tester)',  'ACTIVE', 'LOCAL', '2026-08-05 01:00:00+00', '2026', '2026-08-05 01:00:00+00', '2026-08-05 01:00:00+00', false),
  ('77c6a4d3-f714-5411-93d0-c14e937f6837', '+84931000009', 'parent.demo@seed.vn',    'parent.demo',    '$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu', 'Phụ Huynh Demo',              'ACTIVE', 'LOCAL', '2026-08-05 01:00:00+00', '2026', '2026-08-05 01:00:00+00', '2026-08-05 01:00:00+00', false),
  ('c1a10001-a7e3-4000-8000-000000000001', '+84931000233', 'teacher.xe01@seed.vn',   'teacher.xe01',   '$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu', 'Vũ GVCN Xe 01',               'ACTIVE', 'LOCAL', '2026-08-06 20:41:35.377898+00', '2026-06-22-v1', '2026-08-06 20:41:35.377898+00', '2026-08-06 20:41:35.377898+00', false)
ON CONFLICT (id) DO UPDATE SET
  email = EXCLUDED.email,
  username = EXCLUDED.username,
  phone_number = EXCLUDED.phone_number,
  full_name = EXCLUDED.full_name,
  password_hash = EXCLUDED.password_hash,
  status = 'ACTIVE',
  must_change_password = false,
  updated_at = EXCLUDED.updated_at;

-- ---------------------------------------------------------------------
-- account_roles (resolve role_id by code — an toàn khi UUID role khác môi trường)
-- ---------------------------------------------------------------------
INSERT INTO public.account_roles (account_id, role_id, assigned_at)
SELECT m.account_id, r.id, m.assigned_at
FROM (VALUES
  ('dd000000-0000-4000-8000-0000000000ad'::uuid, 'ADMIN',                  '2026-08-06 19:12:31.03197+00'::timestamptz),
  ('ed4f2ee2-d84f-55ad-8c68-93ab3b1e29b2'::uuid, 'SALES_STAFF',            '2026-08-05 01:00:00+00'::timestamptz),
  ('584580c1-c732-5c25-9b71-2811062d9916'::uuid, 'TOUR_MANAGER',           '2026-08-05 01:00:00+00'::timestamptz),
  ('14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2'::uuid, 'TOUR_OPERATOR_STAFF',    '2026-08-05 01:00:00+00'::timestamptz),
  ('32ab9e96-e2a1-5422-a997-ac42de8d87c0'::uuid, 'SCHOOL_REPRESENTATIVE',  '2026-08-05 01:00:00+00'::timestamptz),
  ('9f19b19f-9228-5c0c-8de8-e0d0a15e10c1'::uuid, 'TOUR_GUIDE',             '2026-08-05 01:00:00+00'::timestamptz),
  ('5a23ed8e-2cc0-5bbb-be18-474479719fe0'::uuid, 'TOUR_GUIDE',             '2026-08-05 01:00:00+00'::timestamptz),
  ('acf3b91f-c96a-5080-ac9c-e9c955421499'::uuid, 'TEACHER',                '2026-08-05 01:00:00+00'::timestamptz),
  ('3ad1820c-b61f-5078-acda-d83a8fc673a6'::uuid, 'PARENT',                 '2026-08-05 01:00:00+00'::timestamptz),
  ('77c6a4d3-f714-5411-93d0-c14e937f6837'::uuid, 'PARENT',                 '2026-08-05 01:00:00+00'::timestamptz),
  ('c1a10001-a7e3-4000-8000-000000000001'::uuid, 'TEACHER',                '2026-08-06 20:41:35.377898+00'::timestamptz)
) AS m(account_id, role_code, assigned_at)
JOIN public.roles r ON r.code = m.role_code
ON CONFLICT (account_id, role_id) DO NOTHING;

-- Sửa profile role_type sai (seed cũ ghi SCHOOL_REPRESENTATIVE)
UPDATE public.user_profiles
SET role_type = 'SCHOOL_REP', updated_at = NOW()
WHERE id = '765cee19-d98b-5163-9aba-1e0365ee2b79'
  AND role_type = 'SCHOOL_REPRESENTATIVE';

-- ---------------------------------------------------------------------
-- user_profiles (unified) — role_type SCHOOL_REP (không phải SCHOOL_REPRESENTATIVE)
-- ---------------------------------------------------------------------
INSERT INTO public.user_profiles (
  id, account_id, role_type, school_id, contact_email, contact_phone,
  full_name, position_title, guide_code, status, created_at, updated_at
) VALUES
  ('779eb566-5b81-59d9-b0e1-6a725eb0b951', 'ed4f2ee2-d84f-55ad-8c68-93ab3b1e29b2', 'SALES_STAFF',          NULL,                                   'sale.seed@seed.vn',      '+84931000001', 'Trần Sale Seed',             NULL,                   NULL,         'ACTIVE', '2026-08-05 01:00:00+00', '2026-08-05 01:00:00+00'),
  ('6f07d4d6-0f8b-5744-9a10-a26f5943fca9', '584580c1-c732-5c25-9b71-2811062d9916', 'TOUR_MANAGER',         NULL,                                   'tm.seed@seed.vn',        '+84931000002', 'Nguyễn Manager Seed',        NULL,                   NULL,         'ACTIVE', '2026-08-05 01:00:00+00', '2026-08-05 01:00:00+00'),
  ('86758cb2-c764-5b9a-a12f-8e116aa74002', '14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2', 'TOUR_OPERATOR_STAFF',  NULL,                                   'ops.seed@seed.vn',       '+84931000003', 'Lê Operator Seed',           NULL,                   NULL,         'ACTIVE', '2026-08-05 01:00:00+00', '2026-08-05 01:00:00+00'),
  ('765cee19-d98b-5163-9aba-1e0365ee2b79', '32ab9e96-e2a1-5422-a997-ac42de8d87c0', 'SCHOOL_REP',           '57fa2c8a-be20-5ae9-85ec-e2203d87ef47', 'schoolrep.seed@seed.vn', '+84931000004', 'Phạm Hiệu Phó Seed',         'Hiệu phó',             NULL,         'ACTIVE', '2026-08-05 01:00:00+00', '2026-08-05 01:00:00+00'),
  ('2b5748e5-9319-53f1-9b32-9fbc6f18f511', '9f19b19f-9228-5c0c-8de8-e0d0a15e10c1', 'TOUR_GUIDE',           NULL,                                   'guide1.seed@seed.vn',    '+84931000005', 'Võ Hướng Dẫn 1',             NULL,                   'HDV-GUIDE1', 'ACTIVE', '2026-08-05 01:00:00+00', '2026-08-05 01:00:00+00'),
  ('4662033a-c21f-5552-b789-080237580cef', '5a23ed8e-2cc0-5bbb-be18-474479719fe0', 'TOUR_GUIDE',           NULL,                                   'guide2.seed@seed.vn',    '+84931000006', 'Đỗ Hướng Dẫn 2',             NULL,                   'HDV-GUIDE2', 'ACTIVE', '2026-08-05 01:00:00+00', '2026-08-05 01:00:00+00'),
  ('9fe82bd0-3052-593b-bd1d-d1bfbd7c12c0', 'acf3b91f-c96a-5080-ac9c-e9c955421499', 'TEACHER',              NULL,                                   'teacher.seed@seed.vn',   '+84931000007', 'Hoàng Cô Chủ Nhiệm',         NULL,                   NULL,         'ACTIVE', '2026-08-05 01:00:00+00', '2026-08-05 01:00:00+00'),
  ('1cbf1320-5033-57e2-a913-cdff8f56f3eb', '3ad1820c-b61f-5078-acda-d83a8fc673a6', 'PARENT',               NULL,                                   'parent.me@seed.vn',      '+84931000008', 'Phụ Huynh Của Bạn (Tester)', NULL,                   NULL,         'ACTIVE', '2026-08-05 01:00:00+00', '2026-08-05 01:00:00+00'),
  ('4091c3a8-e530-5207-959e-80b19053a027', '77c6a4d3-f714-5411-93d0-c14e937f6837', 'PARENT',               NULL,                                   'parent.demo@seed.vn',    '+84931000009', 'Phụ Huynh Demo',             NULL,                   NULL,         'ACTIVE', '2026-08-05 01:00:00+00', '2026-08-05 01:00:00+00'),
  ('c1a10001-a7e3-4000-8000-000000000002', 'c1a10001-a7e3-4000-8000-000000000001', 'TEACHER',              'd0bcfe41-faf0-462f-9598-e31e24641d0e', 'teacher.xe01@seed.vn',   '+84931000233', 'Vũ GVCN Xe 01',              'Giáo viên chủ nhiệm',  NULL,         'ACTIVE', '2026-08-06 20:41:35.377898+00', '2026-08-06 20:41:35.377898+00')
ON CONFLICT (id) DO UPDATE SET
  role_type = EXCLUDED.role_type,
  school_id = EXCLUDED.school_id,
  status = 'ACTIVE',
  contact_email = EXCLUDED.contact_email,
  contact_phone = EXCLUDED.contact_phone,
  full_name = EXCLUDED.full_name,
  position_title = EXCLUDED.position_title,
  guide_code = EXCLUDED.guide_code,
  updated_at = EXCLUDED.updated_at;

COMMIT;

-- ---------------------------------------------------------------------
-- Verify
-- ---------------------------------------------------------------------
SELECT
  a.email,
  a.phone_number,
  r.code AS role,
  up.role_type AS profile_role,
  a.status
FROM public.accounts a
JOIN public.account_roles ar ON ar.account_id = a.id
JOIN public.roles r ON r.id = ar.role_id
LEFT JOIN public.user_profiles up ON up.account_id = a.id
WHERE a.email LIKE '%@seed.vn'
ORDER BY r.code, a.email;

SELECT r.code, r.permissions
FROM public.roles r
WHERE r.code IN ('ADMIN', 'TOUR_MANAGER', 'SALES_STAFF', 'SCHOOL_REPRESENTATIVE')
ORDER BY r.code;
