-- =====================================================================
-- School Rep Registration — seed / cleanup hỗ trợ SCH-01…SCH-04
-- Schema: scripts/public_backup.sql
--
-- Flow đăng ký tự tạo request + OTP (Redis) — KHÔNG seed OTP.
-- File này chỉ:
--   1) Đảm bảo có ≥1 trường ACTIVE để test chọn "Trường có sẵn"
--   2) Cleanup số/email test để chạy lại SCH-01 không bị AUTH_PHONE_EXISTS
--
-- Chạy trước khi test (tuỳ chọn): psql / Supabase SQL Editor
-- =====================================================================

BEGIN;

-- ─── 1) Trường ACTIVE mẫu (cho path "Trường có sẵn") ───
INSERT INTO public.schools (
  id, name, address_line, phone, email, website_url, status,
  latitude, longitude, school_code, created_at, updated_at
) VALUES (
  'b0a1c001-0000-4000-8000-000000000001',
  'Trường Tiểu học SCH Test',
  '10 Trần Phú, Ba Đình, Hà Nội',
  '+842438000001',
  'office@sch-test.vn',
  'https://sch-test.example.vn',
  'ACTIVE',
  21.0352,
  105.8342,
  'SCH-TEST-01',
  NOW(),
  NOW()
)
ON CONFLICT (id) DO UPDATE
SET name = EXCLUDED.name,
    address_line = EXCLUDED.address_line,
    phone = EXCLUDED.phone,
    email = EXCLUDED.email,
    status = 'ACTIVE',
    updated_at = NOW();

-- ─── 2) Cleanup tài khoản / request test (để chạy lại SCH-01) ───
-- Số/email dùng trong test plan — đổi nếu bạn dùng bộ khác.
-- Phone E.164: +84931110001 … +84931110004, +84931110008

DO $$
DECLARE
  v_account_ids uuid[];
BEGIN
  SELECT array_agg(a.id) INTO v_account_ids
  FROM public.accounts a
  WHERE lower(a.email) LIKE 'sch.rep.%@seed.vn'
     OR a.phone_number IN (
          '+84931110001', '+84931110002', '+84931110003', '+84931110004',
          '+84931110008'
        );

  IF v_account_ids IS NULL OR array_length(v_account_ids, 1) IS NULL THEN
    RAISE NOTICE 'No SCH test accounts to cleanup.';
    RETURN;
  END IF;

  DELETE FROM public.school_representative_registration_requests
  WHERE account_id = ANY (v_account_ids);

  -- Profile SCHOOL_REP gắn account test
  DELETE FROM public.user_profiles
  WHERE account_id = ANY (v_account_ids)
    AND role_type = 'SCHOOL_REP';

  DELETE FROM public.account_roles
  WHERE account_id = ANY (v_account_ids);

  DELETE FROM public.accounts
  WHERE id = ANY (v_account_ids);

  RAISE NOTICE 'Cleaned % SCH test account(s).', array_length(v_account_ids, 1);
END $$;

COMMIT;

-- Verify
SELECT id, name, status, address_line, phone
FROM public.schools
WHERE id = 'b0a1c001-0000-4000-8000-000000000001';
