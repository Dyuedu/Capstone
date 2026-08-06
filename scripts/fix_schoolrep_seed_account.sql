-- =====================================================================
-- Fix School Representative account: schoolrep.seed@seed.vn
-- Run on Supabase SQL Editor (schema: public)
--
-- Root cause of "Tài khoản chưa có hồ sơ tương ứng với vai trò hiện tại":
--   API reads user_profiles with role_type = 'SCHOOL_REP'
--   (NOT 'SCHOOL_REPRESENTATIVE' — common mistake in old seed scripts).
--
-- Password (if account created here): 123456
--   BCrypt: $2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu
-- Idempotent: safe to run multiple times.
-- =====================================================================

BEGIN;

-- Fixed IDs (match 06-Testing/seed_data_example/seed_data.sql)
-- Change only if your Supabase already uses different UUIDs for this email.
DO $$
DECLARE
  v_account_id   uuid := '32ab9e96-e2a1-5422-a997-ac42de8d87c0';
  v_profile_id   uuid := '765cee19-d98b-5163-9aba-1e0365ee2b79';
  v_school_id    uuid := '57fa2c8a-be20-5ae9-85ec-e2203d87ef47';
  v_email        text := 'schoolrep.seed@seed.vn';
  v_phone        text := '+84931000004';
  v_full_name    text := 'Phạm Hiệu Phó Seed';
  v_position     text := 'Hiệu phó';
  v_role_id      uuid;
  v_found_account uuid;
BEGIN
  -- Prefer existing account by email (keeps your real account id if different from seed UUID)
  SELECT id INTO v_found_account
  FROM public.accounts
  WHERE lower(email) = lower(v_email)
  LIMIT 1;

  IF v_found_account IS NOT NULL THEN
    v_account_id := v_found_account;
  END IF;

  -- 1) School (school_id NOT NULL on school rep profile)
  INSERT INTO public.schools (
    id, name, address_line, phone, email, status, school_code, latitude, longitude, created_at, updated_at
  ) VALUES (
    v_school_id,
    'Trường Tiểu học Nguyễn Seed',
    '12 Nguyễn Trãi, Thanh Xuân, Hà Nội',
    '+84243900001',
    'contact@seedschool.vn',
    'ACTIVE',
    'SEED-SCHOOL-01',
    21.0025,
    105.8000,
    now(),
    now()
  )
  ON CONFLICT (id) DO UPDATE SET
    name = EXCLUDED.name,
    status = 'ACTIVE',
    updated_at = now();

  -- 2) Account
  INSERT INTO public.accounts (
    id, phone_number, email, username, password_hash, full_name, status, auth_provider,
    terms_accepted_at, terms_version, created_at, updated_at
  ) VALUES (
    v_account_id,
    v_phone,
    v_email,
    'schoolrep.seed',
    '$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu',
    v_full_name,
    'ACTIVE',
    'LOCAL',
    now(),
    '2026',
    now(),
    now()
  )
  ON CONFLICT (id) DO UPDATE SET
    email = EXCLUDED.email,
    phone_number = EXCLUDED.phone_number,
    full_name = EXCLUDED.full_name,
    status = 'ACTIVE',
    updated_at = now();

  -- If account existed under another id but same email, skip id conflict above — ensure ACTIVE
  UPDATE public.accounts
  SET status = 'ACTIVE', updated_at = now()
  WHERE lower(email) = lower(v_email);

  -- Re-resolve account id after upsert
  SELECT id INTO v_account_id FROM public.accounts WHERE lower(email) = lower(v_email) LIMIT 1;

  -- 3) Role SCHOOL_REPRESENTATIVE on account_roles
  SELECT r.id INTO v_role_id FROM public.roles r WHERE r.code = 'SCHOOL_REPRESENTATIVE' LIMIT 1;
  IF v_role_id IS NULL THEN
    RAISE EXCEPTION 'Role SCHOOL_REPRESENTATIVE not found in public.roles — run RBAC bootstrap / migrations first.';
  END IF;

  INSERT INTO public.account_roles (account_id, role_id, assigned_at)
  VALUES (v_account_id, v_role_id, now())
  ON CONFLICT (account_id, role_id) DO NOTHING;

  -- 4) Fix wrong profile role_type (SCHOOL_REPRESENTATIVE → SCHOOL_REP)
  UPDATE public.user_profiles
  SET
    role_type = 'SCHOOL_REP',
    school_id = COALESCE(school_id, v_school_id),
    full_name = COALESCE(NULLIF(trim(full_name), ''), v_full_name),
    position_title = COALESCE(NULLIF(trim(position_title), ''), v_position),
    contact_email = COALESCE(contact_email, v_email),
    contact_phone = COALESCE(contact_phone, v_phone),
    status = COALESCE(status, 'ACTIVE'),
    attrs = COALESCE(attrs, '{}'::jsonb),
    updated_at = now()
  WHERE account_id = v_account_id
    AND role_type IN ('SCHOOL_REPRESENTATIVE', 'SCHOOL_REP');

  -- 5) Insert profile if still missing
  IF NOT EXISTS (
    SELECT 1 FROM public.user_profiles
    WHERE account_id = v_account_id AND role_type = 'SCHOOL_REP'
  ) THEN
    INSERT INTO public.user_profiles (
      id, account_id, role_type, school_id, contact_email, contact_phone,
      full_name, position_title, status, attrs, created_at, updated_at
    ) VALUES (
      v_profile_id,
      v_account_id,
      'SCHOOL_REP',
      v_school_id,
      v_email,
      v_phone,
      v_full_name,
      v_position,
      'ACTIVE',
      '{}'::jsonb,
      now(),
      now()
    )
    ON CONFLICT (id) DO UPDATE SET
      account_id = EXCLUDED.account_id,
      role_type = 'SCHOOL_REP',
      school_id = EXCLUDED.school_id,
      full_name = EXCLUDED.full_name,
      position_title = EXCLUDED.position_title,
      updated_at = now();
  END IF;

  -- Remove duplicate wrong-type row if both existed (rare)
  DELETE FROM public.user_profiles
  WHERE account_id = v_account_id
    AND role_type = 'SCHOOL_REPRESENTATIVE'
    AND EXISTS (
      SELECT 1 FROM public.user_profiles p2
      WHERE p2.account_id = v_account_id AND p2.role_type = 'SCHOOL_REP'
    );
END $$;

COMMIT;

-- ---------------------------------------------------------------------
-- Verify (run separately after COMMIT):
-- ---------------------------------------------------------------------
-- SELECT a.id, a.email, a.status, r.code AS role
-- FROM public.accounts a
-- JOIN public.account_roles ar ON ar.account_id = a.id
-- JOIN public.roles r ON r.id = ar.role_id
-- WHERE lower(a.email) = 'schoolrep.seed@seed.vn';
--
-- SELECT up.id, up.role_type, up.full_name, up.position_title, s.name AS school_name
-- FROM public.user_profiles up
-- JOIN public.accounts a ON a.id = up.account_id
-- LEFT JOIN public.schools s ON s.id = up.school_id
-- WHERE lower(a.email) = 'schoolrep.seed@seed.vn';
--
-- Expected: role = SCHOOL_REPRESENTATIVE, profile role_type = SCHOOL_REP
