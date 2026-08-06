-- =====================================================================
-- Gán account TEACHER cho GVCN phụ trách Xe số 01
-- Op plan: 9b54d09a-3bb1-45f3-84c8-46d135e6549e
--
-- Context (từ scripts/public_backup.sql):
--   Xe số 01 = operation_vehicles.id 9f96b5d8-3dfa-4519-9f91-a0e138048f42
--   GVCN ACTIVE = booking_roster_accompanying.id 48630a4b-7c10-44b7-9411-cf7a0782fb04
--   account_id / user_profile_id đang NULL, account_provision_status = PENDING
--
-- Script tạo (hoặc tái dùng) account + TEACHER profile, gắn vào roster,
-- và mở trip_field_grant ACTIVE cho xe đó.
--
-- Login sau khi chạy (nếu tạo account mới):
--   email: teacher.xe01@seed.vn
--   phone: +84931000233
--   password: 123456
--
-- Idempotent. Chạy trên Supabase SQL Editor (schema public).
-- Chạy TRƯỚC scripts/confirm_vehicle_inspection_xe01_opplan.sql
-- =====================================================================
ROLLBACK

BEGIN;

DO $$
DECLARE
  v_op_plan_id    uuid := '9b54d09a-3bb1-45f3-84c8-46d135e6549e';
  v_vehicle_id    uuid;
  v_accompanying  uuid;
  v_school_id     uuid;
  v_account_id    uuid;
  v_profile_id    uuid;
  v_grant_id      uuid := 'c1a10001-a7e3-4000-8000-000000000003';
  v_role_id       uuid;
  v_email         text := 'teacher.xe01@seed.vn';
  v_phone         text := '+84931000233';
  v_username      text := 'teacher.xe01';
  v_full_name     text := 'Vũ GVCN Xe 01';
  -- BCrypt for "123456" (same as other seed scripts)
  v_password_hash text := '$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu';
  v_existing_acc  uuid;
  v_tour_date     date;
  v_expires_at    timestamptz;
  v_caps          jsonb := '["LIVESTREAM_VIEW","LIVESTREAM_PUBLISH","ATTENDANCE_OPERATE","MEDIA_UPLOAD","FACE_ENROLLMENT_CAPTURE"]'::jsonb;
BEGIN
  -- 1) Resolve Xe số 01 on this op plan
  SELECT ov.id INTO v_vehicle_id
  FROM public.operation_vehicles ov
  WHERE ov.operation_plan_id = v_op_plan_id
    AND lower(btrim(ov.external_label)) IN ('xe số 01', 'xe số 1', 'xe 01', 'xe 1')
  ORDER BY ov.created_at
  LIMIT 1;

  IF v_vehicle_id IS NULL THEN
    RAISE EXCEPTION 'Không tìm thấy Xe số 01 trên op plan %', v_op_plan_id;
  END IF;

  -- 2) Resolve ACTIVE HOMEROOM_TEACHER / TEACHER on that vehicle
  SELECT bra.id, bra.school_id, bra.account_id
  INTO v_accompanying, v_school_id, v_existing_acc
  FROM public.booking_roster_accompanying bra
  WHERE bra.operation_plan_id = v_op_plan_id
    AND bra.operation_vehicle_id = v_vehicle_id
    AND bra.roster_status = 'ACTIVE'
    AND bra.participant_role IN ('HOMEROOM_TEACHER', 'TEACHER')
  ORDER BY
    CASE bra.participant_role WHEN 'HOMEROOM_TEACHER' THEN 0 ELSE 1 END,
    bra.created_at DESC
  LIMIT 1;

  IF v_accompanying IS NULL THEN
    RAISE EXCEPTION 'Không tìm thấy GVCN/TEACHER ACTIVE trên Xe số 01 (vehicle %)', v_vehicle_id;
  END IF;

  -- 3) Resolve / create TEACHER account
  IF v_existing_acc IS NOT NULL THEN
    v_account_id := v_existing_acc;
  ELSE
    SELECT id INTO v_account_id
    FROM public.accounts
    WHERE lower(email) = lower(v_email)
    LIMIT 1;

    IF v_account_id IS NULL THEN
      v_account_id := 'c1a10001-a7e3-4000-8000-000000000001';

      INSERT INTO public.accounts (
        id, phone_number, password_hash, full_name, status,
        created_at, updated_at, username, email,
        terms_accepted_at, terms_version, auth_provider,
        must_change_password, invitation_activated_at
      ) VALUES (
        v_account_id,
        v_phone,
        v_password_hash,
        v_full_name,
        'ACTIVE',
        now(),
        now(),
        v_username,
        v_email,
        now(),
        '2026-06-22-v1',
        'LOCAL',
        false,
        now()
      )
      ON CONFLICT (id) DO UPDATE SET
        phone_number = EXCLUDED.phone_number,
        email = EXCLUDED.email,
        username = COALESCE(public.accounts.username, EXCLUDED.username),
        full_name = EXCLUDED.full_name,
        status = 'ACTIVE',
        must_change_password = false,
        invitation_activated_at = COALESCE(public.accounts.invitation_activated_at, now()),
        updated_at = now();

      SELECT id INTO v_account_id
      FROM public.accounts
      WHERE lower(email) = lower(v_email)
      LIMIT 1;
    END IF;
  END IF;

  UPDATE public.accounts
  SET status = 'ACTIVE',
      must_change_password = false,
      invitation_activated_at = COALESCE(invitation_activated_at, now()),
      updated_at = now()
  WHERE id = v_account_id;

  -- 4) TEACHER role
  SELECT r.id INTO v_role_id FROM public.roles r WHERE r.code = 'TEACHER' LIMIT 1;
  IF v_role_id IS NULL THEN
    RAISE EXCEPTION 'Role TEACHER not found in public.roles';
  END IF;

  INSERT INTO public.account_roles (account_id, role_id, assigned_at)
  VALUES (v_account_id, v_role_id, now())
  ON CONFLICT (account_id, role_id) DO NOTHING;

  -- 5) TEACHER user_profiles
  SELECT up.id INTO v_profile_id
  FROM public.user_profiles up
  WHERE up.account_id = v_account_id AND up.role_type = 'TEACHER'
  LIMIT 1;

  IF v_profile_id IS NULL THEN
    v_profile_id := 'c1a10001-a7e3-4000-8000-000000000002';
    INSERT INTO public.user_profiles (
      id, account_id, role_type, school_id, contact_email, contact_phone,
      full_name, position_title, status, attrs, created_at, updated_at
    ) VALUES (
      v_profile_id,
      v_account_id,
      'TEACHER',
      v_school_id,
      v_email,
      v_phone,
      v_full_name,
      'Giáo viên chủ nhiệm',
      'ACTIVE',
      '{}'::jsonb,
      now(),
      now()
    )
    ON CONFLICT (account_id, role_type) DO UPDATE SET
      school_id = COALESCE(EXCLUDED.school_id, public.user_profiles.school_id),
      full_name = COALESCE(NULLIF(trim(public.user_profiles.full_name), ''), EXCLUDED.full_name),
      contact_email = COALESCE(public.user_profiles.contact_email, EXCLUDED.contact_email),
      contact_phone = COALESCE(public.user_profiles.contact_phone, EXCLUDED.contact_phone),
      status = 'ACTIVE',
      updated_at = now();

    SELECT up.id INTO v_profile_id
    FROM public.user_profiles up
    WHERE up.account_id = v_account_id AND up.role_type = 'TEACHER'
    LIMIT 1;
  ELSE
    UPDATE public.user_profiles
    SET school_id = COALESCE(school_id, v_school_id),
        contact_email = COALESCE(contact_email, v_email),
        contact_phone = COALESCE(contact_phone, v_phone),
        full_name = COALESCE(NULLIF(trim(full_name), ''), v_full_name),
        status = 'ACTIVE',
        updated_at = now()
    WHERE id = v_profile_id;
  END IF;

  -- 6) Link roster accompanying row
  UPDATE public.booking_roster_accompanying
  SET account_id = v_account_id,
      user_profile_id = v_profile_id,
      account_provision_status = 'LINKED_EXISTING',
      updated_at = now()
  WHERE id = v_accompanying;

  -- 7) ACTIVE trip_field_grant for this vehicle
  SELECT b.desired_tour_date INTO v_tour_date
  FROM public.operation_plans op
  JOIN public.bookings b ON b.id = op.booking_id
  WHERE op.id = v_op_plan_id
  LIMIT 1;

  -- date + interval is valid; avoid `timestamp AT time zone + interval`
  -- (AT TIME ZONE would parse `+ interval` as the zone expression).
  IF v_tour_date IS NOT NULL THEN
    v_expires_at := (v_tour_date + interval '2 days')::timestamptz;
  ELSE
    v_expires_at := now() + interval '3 days';
  END IF;

  UPDATE public.trip_field_grants
  SET status = 'EXPIRED',
      updated_at = now()
  WHERE accompanying_id = v_accompanying
    AND status = 'ACTIVE'
    AND account_id IS DISTINCT FROM v_account_id;

  IF EXISTS (
    SELECT 1 FROM public.trip_field_grants
    WHERE accompanying_id = v_accompanying AND status = 'ACTIVE'
  ) THEN
    UPDATE public.trip_field_grants
    SET account_id = v_account_id,
        operation_vehicle_id = v_vehicle_id,
        vehicle_scope = 'ASSIGNED_VEHICLE',
        capabilities = v_caps,
        status = 'ACTIVE',
        expires_at = v_expires_at,
        updated_at = now()
    WHERE accompanying_id = v_accompanying
      AND status = 'ACTIVE';
  ELSE
    INSERT INTO public.trip_field_grants (
      id, account_id, operation_plan_id, accompanying_id, participant_role,
      operation_vehicle_id, vehicle_scope, capabilities, status,
      starts_at, expires_at, invitation_id, created_at, updated_at
    ) VALUES (
      v_grant_id,
      v_account_id,
      v_op_plan_id,
      v_accompanying,
      'HOMEROOM_TEACHER',
      v_vehicle_id,
      'ASSIGNED_VEHICLE',
      v_caps,
      'ACTIVE',
      now(),
      v_expires_at,
      NULL,
      now(),
      now()
    )
    ON CONFLICT (id) DO UPDATE SET
      account_id = EXCLUDED.account_id,
      accompanying_id = EXCLUDED.accompanying_id,
      operation_vehicle_id = EXCLUDED.operation_vehicle_id,
      vehicle_scope = 'ASSIGNED_VEHICLE',
      capabilities = EXCLUDED.capabilities,
      status = 'ACTIVE',
      expires_at = EXCLUDED.expires_at,
      updated_at = now();
  END IF;

  RAISE NOTICE 'Linked teacher account % (profile %) to accompanying % on vehicle % (Xe số 01)',
    v_account_id, v_profile_id, v_accompanying, v_vehicle_id;
END $$;

COMMIT;

-- ---------------------------------------------------------------------
-- Verify:
-- ---------------------------------------------------------------------
-- SELECT bra.id, bra.participant_role, bra.full_name_masked, bra.account_provision_status,
--        a.email, a.phone_number, a.full_name, ov.external_label
-- FROM booking_roster_accompanying bra
-- JOIN operation_vehicles ov ON ov.id = bra.operation_vehicle_id
-- LEFT JOIN accounts a ON a.id = bra.account_id
-- WHERE bra.operation_plan_id = '9b54d09a-3bb1-45f3-84c8-46d135e6549e'
--   AND bra.roster_status = 'ACTIVE'
--   AND bra.participant_role IN ('HOMEROOM_TEACHER', 'TEACHER');