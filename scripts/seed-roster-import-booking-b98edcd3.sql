-- Mock booking for testing student roster import with account:
-- b98edcd3-8bb8-48fe-a6ec-d5c41b7240b4
--
-- Usage:
--   psql "$DATABASE_URL" -f scripts/seed-roster-import-booking-b98edcd3.sql
--
-- This script is idempotent. It assumes the account, school representative
-- profile, role, and school already exist in supabase_backup.sql.

DO $$
DECLARE
    v_account_id uuid := 'b98edcd3-8bb8-48fe-a6ec-d5c41b7240b4';
    v_profile_id uuid := '07c9b2cb-a184-4de6-a346-e36900bac07f';
    v_school_id uuid := 'd0bcfe41-faf0-462f-9598-e31e24641d0e';
    v_booking_id uuid := 'b98edcd3-0000-4000-8000-00000000b001';
    v_operation_plan_id uuid := 'b98edcd3-0000-4000-8000-00000000f001';
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM public.accounts
        WHERE id = v_account_id
    ) THEN
        RAISE EXCEPTION 'Account % does not exist. Restore supabase_backup.sql first.', v_account_id;
    END IF;

    IF NOT EXISTS (
        SELECT 1
        FROM public.account_roles ar
        JOIN public.roles r ON r.id = ar.role_id
        WHERE ar.account_id = v_account_id
          AND r.code = 'SCHOOL_REPRESENTATIVE'
    ) THEN
        RAISE EXCEPTION 'Account % does not have SCHOOL_REPRESENTATIVE role.', v_account_id;
    END IF;

    IF NOT EXISTS (
        SELECT 1
        FROM public.school_representative_profiles
        WHERE id = v_profile_id
          AND account_id = v_account_id
          AND school_id = v_school_id
    ) THEN
        RAISE EXCEPTION 'School representative profile % is not linked to account % and school %.',
            v_profile_id, v_account_id, v_school_id;
    END IF;

    INSERT INTO public.bookings (
        id,
        confirmed_by_profile_id,
        status,
        confirmed_at,
        created_at,
        updated_at,
        desired_tour_date,
        expected_student_count,
        sales_staff_profile_id,
        school_representative_profile_id,
        special_requirements,
        target_grade,
        tour_package_id,
        version,
        academic_year,
        school_id,
        tour_request_id
    )
    VALUES (
        v_booking_id,
        NULL,
        'CONFIRMED',
        NULL,
        '2026-07-11 15:30:00+00',
        '2026-07-11 15:30:00+00',
        DATE '2026-08-15',
        25,
        NULL,
        v_profile_id,
        'Mock booking for student roster import by account b98edcd3-8bb8-48fe-a6ec-d5c41b7240b4',
        'Khoi 6',
        NULL,
        1,
        '2026-2027',
        v_school_id,
        NULL
    )
    ON CONFLICT (id) DO UPDATE
    SET status = EXCLUDED.status,
        updated_at = now(),
        desired_tour_date = EXCLUDED.desired_tour_date,
        expected_student_count = EXCLUDED.expected_student_count,
        school_representative_profile_id = EXCLUDED.school_representative_profile_id,
        special_requirements = EXCLUDED.special_requirements,
        target_grade = EXCLUDED.target_grade,
        academic_year = EXCLUDED.academic_year,
        school_id = EXCLUDED.school_id;

    INSERT INTO public.operation_plans (
        id,
        booking_id,
        booking_version_id,
        created_at,
        status,
        updated_at
    )
    VALUES (
        v_operation_plan_id,
        v_booking_id,
        NULL,
        now(),
        'PENDING_PLANNING',
        now()
    )
    ON CONFLICT (booking_id) DO UPDATE
    SET status = CASE
            WHEN operation_plans.status IN ('COMPLETED', 'CANCELLED') THEN 'PENDING_PLANNING'
            ELSE operation_plans.status
        END,
        updated_at = now();

    RAISE NOTICE 'Roster import mock booking is ready: %, operation plan: %', v_booking_id, v_operation_plan_id;
END $$;
