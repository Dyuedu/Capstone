-- =====================================================================
-- Invite & Activate — seed hỗ trợ INV-01…07
-- Prerequisite:
--   1) seed_accounts_roles (ops/schoolrep/parent.demo…)
--   2) seed_livestream_tour_guide.sql (plan a11e5000-…0004 + school/booking)
--
-- Thêm:
--   - 2 HS roster SĐT mới (chưa có account) → INV-01/02/03
--   - 1 accompanying ACCOMPANYING_PARENT SĐT QA 0869005193 → INV-05 SMS
-- Không seed raw invite token (hash-only + SMS).
-- =====================================================================

BEGIN;

-- Plan livestream Tour L
-- operation_plan_id = a11e5000-0000-4000-8000-000000000004
-- school_id         = 57fa2c8a-be20-5ae9-85ec-e2203d87ef47
-- import_batch      = a11e5000-0000-4000-8000-000000000006
-- vehicle           = a11e5000-0000-4000-8000-000000000005

-- Phone hashes = StudentIdentityService.phoneLookupHash
-- = SHA-256("PARENT_PHONE|" + số dạng 0xxxxxxxxx)  — KHÔNG phải hash E.164 thô
-- 0931120001 → 3ca8031e65749325a0d5db48d93e1159b1abed659e6e613de114f1d065a9688c
-- 0931120002 → 46780349db1672814f651a5e90945ea61206aec21a2b6ded747ee5bb71f87ed4
-- 0869005193 → 6b45783dc94ef2b20ee22566c2702faa21a5030ded38eace9ba0ed603c0bf10b  (QA — INV-03)

-- ─── Cleanup invite-test accounts / invitations (re-run safe) ───
-- Chỉ xoá account seed giả (+8493112…). KHÔNG xoá account thật của QA (+84869005193).
DO $$
DECLARE
  v_ids uuid[];
BEGIN
  SELECT array_agg(a.id) INTO v_ids
  FROM public.accounts a
  WHERE a.phone_number IN ('+84931120001', '+84931120002', '+84931120003')
     OR lower(a.email) LIKE 'inv.parent.%@seed.vn'
     OR lower(a.email) LIKE 'inv.field.%@seed.vn';

  IF v_ids IS NOT NULL AND array_length(v_ids, 1) IS NOT NULL THEN
    DELETE FROM public.trip_field_grants WHERE account_id = ANY (v_ids);
    DELETE FROM public.parent_invitations WHERE account_id = ANY (v_ids);
    DELETE FROM public.parent_links WHERE parent_user_id = ANY (v_ids);
    DELETE FROM public.user_profiles WHERE account_id = ANY (v_ids);
    DELETE FROM public.account_roles WHERE account_id = ANY (v_ids);
    DELETE FROM public.accounts WHERE id = ANY (v_ids);
    RAISE NOTICE 'Cleaned % invite-test account(s).', array_length(v_ids, 1);
  END IF;
END $$;

DELETE FROM public.operation_vehicle_rosters
WHERE roster_student_id IN (
  'a11e5000-0000-4000-8000-000000000091',
  'a11e5000-0000-4000-8000-000000000092',
  'a11e5000-0000-4000-8000-000000000096'
);

DELETE FROM public.parent_links
WHERE roster_student_id IN (
  'a11e5000-0000-4000-8000-000000000091',
  'a11e5000-0000-4000-8000-000000000092',
  'a11e5000-0000-4000-8000-000000000096'
);

DELETE FROM public.booking_roster_students
WHERE id IN (
  'a11e5000-0000-4000-8000-000000000091',
  'a11e5000-0000-4000-8000-000000000092',
  'a11e5000-0000-4000-8000-000000000096'
);

DELETE FROM public.trip_field_grants
WHERE accompanying_id = 'a11e5000-0000-4000-8000-000000000093';

DELETE FROM public.parent_invitations pi
WHERE pi.operation_plan_id = 'a11e5000-0000-4000-8000-000000000004'
  AND pi.account_id IN (
    SELECT a.id FROM public.accounts a
    WHERE a.phone_number IN ('+84931120001', '+84931120002', '+84931120003', '+84869005193')
  );

DELETE FROM public.booking_roster_accompanying
WHERE id = 'a11e5000-0000-4000-8000-000000000093';

-- ─── Roster: HS seed giả + HS INV-03 khớp SĐT QA (OTP về máy thật) ───
INSERT INTO public.booking_roster_students (
  id, school_id, import_batch_id, row_number,
  full_name_encrypted, full_name_masked, date_of_birth_encrypted, gender,
  roster_identity_hash, class_name, normalized_class_name,
  parent_name_encrypted, parent_phone_encrypted, parent_phone_masked, parent_phone_hash,
  identity_number_hash, fallback_key_hash,
  roster_status, retention_expires_at, operation_plan_id, created_at, updated_at
) VALUES
  ('a11e5000-0000-4000-8000-000000000091', '57fa2c8a-be20-5ae9-85ec-e2203d87ef47',
   'a11e5000-0000-4000-8000-000000000006', 91,
   'Nguyễn Invite An', 'Nguyễn ***', '2016-05-01', 'M',
   'rih-INV-01', '4B', '4b',
   'PH Nguyễn Invite An', '+84931120001', '093***001',
   '3ca8031e65749325a0d5db48d93e1159b1abed659e6e613de114f1d065a9688c',
   NULL, NULL,
   'ACTIVE', CURRENT_DATE + INTERVAL '120 days',
   'a11e5000-0000-4000-8000-000000000004', NOW(), NOW()),
  ('a11e5000-0000-4000-8000-000000000092', '57fa2c8a-be20-5ae9-85ec-e2203d87ef47',
   'a11e5000-0000-4000-8000-000000000006', 92,
   'Trần Invite Bình', 'Trần ***', '2016-08-12', 'F',
   'rih-INV-02', '4B', '4b',
   'PH Trần Invite Bình', '+84931120002', '093***002',
   '46780349db1672814f651a5e90945ea61206aec21a2b6ded747ee5bb71f87ed4',
   NULL, NULL,
   'ACTIVE', CURRENT_DATE + INTERVAL '120 days',
   'a11e5000-0000-4000-8000-000000000004', NOW(), NOW()),
  -- INV-03: mã định danh UI = INV03OTP096
  ('a11e5000-0000-4000-8000-000000000096', '57fa2c8a-be20-5ae9-85ec-e2203d87ef47',
   'a11e5000-0000-4000-8000-000000000006', 96,
   'Nguyễn OTP Liên Kết', 'Nguyễn ***', '2016-03-20', 'M',
   'rih-INV-03-OTP', '4B', '4b',
   'PH QA OTP', '+84869005193', '086***193',
   '6b45783dc94ef2b20ee22566c2702faa21a5030ded38eace9ba0ed603c0bf10b',
   '1b157e77d454648a3f923400907fb459bc54ec92a3f5e5a1a92536f93d752e5f',
   'bbe191937cd26c51e96d5bad4c732cfe5d3f84ff7d0ffe6b18e29a7ea933e22b',
   'ACTIVE', CURRENT_DATE + INTERVAL '120 days',
   'a11e5000-0000-4000-8000-000000000004', NOW(), NOW())
ON CONFLICT (id) DO UPDATE
SET full_name_encrypted = EXCLUDED.full_name_encrypted,
    date_of_birth_encrypted = EXCLUDED.date_of_birth_encrypted,
    parent_phone_encrypted = EXCLUDED.parent_phone_encrypted,
    parent_phone_masked = EXCLUDED.parent_phone_masked,
    parent_phone_hash = EXCLUDED.parent_phone_hash,
    identity_number_hash = EXCLUDED.identity_number_hash,
    fallback_key_hash = EXCLUDED.fallback_key_hash,
    roster_status = 'ACTIVE',
    updated_at = NOW();

INSERT INTO public.operation_vehicle_rosters (
  id, operation_plan_id, operation_vehicle_id, roster_student_id,
  assigned_by_account_id, active, assigned_at, created_at, updated_at
) VALUES
  ('a11e5000-0000-4000-8000-000000000094',
   'a11e5000-0000-4000-8000-000000000004',
   'a11e5000-0000-4000-8000-000000000005',
   'a11e5000-0000-4000-8000-000000000091',
   '14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2', true, NOW(), NOW(), NOW()),
  ('a11e5000-0000-4000-8000-000000000095',
   'a11e5000-0000-4000-8000-000000000004',
   'a11e5000-0000-4000-8000-000000000005',
   'a11e5000-0000-4000-8000-000000000092',
   '14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2', true, NOW(), NOW(), NOW()),
  ('a11e5000-0000-4000-8000-000000000097',
   'a11e5000-0000-4000-8000-000000000004',
   'a11e5000-0000-4000-8000-000000000005',
   'a11e5000-0000-4000-8000-000000000096',
   '14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2', true, NOW(), NOW(), NOW())
ON CONFLICT (id) DO NOTHING;

-- ─── INV-05: accompanying parent — SĐT QA thật để nhận SMS invite ───
INSERT INTO public.booking_roster_accompanying (
  id, school_id, import_batch_id, operation_plan_id, row_number, participant_role,
  full_name_encrypted, full_name_masked, phone_encrypted, phone_masked, phone_hash,
  accompanying_identity_hash,
  assigned_class_name, operation_vehicle_id, roster_status, account_provision_status,
  retention_expires_at, account_id, user_profile_id, created_at, updated_at
) VALUES (
  'a11e5000-0000-4000-8000-000000000093',
  '57fa2c8a-be20-5ae9-85ec-e2203d87ef47',
  'a11e5000-0000-4000-8000-000000000006',
  'a11e5000-0000-4000-8000-000000000004',
  93,
  'ACCOMPANYING_PARENT',
  'Lê PH Đi Kèm Invite', 'Lê ***',
  '+84869005193', '086***193',
  'e3aa2e9332ee4bb555b0914959e16f323f5bfdee1c29174d7999cda01eac43de',
  'aih-INV-FIELD',
  '4B',
  'a11e5000-0000-4000-8000-000000000005',
  'ACTIVE',
  'PENDING',
  CURRENT_DATE + INTERVAL '120 days',
  NULL,
  NULL,
  NOW(),
  NOW()
)
ON CONFLICT (id) DO UPDATE
SET phone_encrypted = EXCLUDED.phone_encrypted,
    phone_masked = EXCLUDED.phone_masked,
    phone_hash = EXCLUDED.phone_hash,
    participant_role = 'ACCOMPANYING_PARENT',
    -- Giữ account đã activate (INV-05); chỉ reset provision nếu chưa gắn account
    account_provision_status = COALESCE(booking_roster_accompanying.account_provision_status, EXCLUDED.account_provision_status),
    account_id = COALESCE(booking_roster_accompanying.account_id, EXCLUDED.account_id),
    user_profile_id = COALESCE(booking_roster_accompanying.user_profile_id, EXCLUDED.user_profile_id),
    roster_status = 'ACTIVE',
    updated_at = NOW();

COMMIT;

-- Verify
SELECT id, full_name_encrypted, parent_phone_encrypted, roster_status
FROM booking_roster_students
WHERE id IN (
  'a11e5000-0000-4000-8000-000000000091',
  'a11e5000-0000-4000-8000-000000000092',
  'a11e5000-0000-4000-8000-000000000096'
);

SELECT id, participant_role, phone_encrypted, account_provision_status
FROM booking_roster_accompanying
WHERE id = 'a11e5000-0000-4000-8000-000000000093';

-- INV-05 tip: history cần op.status/booking COMPLETED + tour_media APPROVED + media_face_matches.
-- Không auto-complete plan livestream ở đây (tránh phá LIVE tests).
