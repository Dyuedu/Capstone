-- Seed a real Hanoi educational tour package and attach it to booking:
--   b98edcd3-0000-4000-8000-00000000b001
--
-- Usage:
--   psql "$DATABASE_URL" -f scripts/seed-real-hanoi-tour-package-b98edcd3.sql
--
-- This script is idempotent. It uses fixed UUIDs and updates existing rows on
-- conflict so it can be re-run safely after restoring scripts/public_backup.sql.

BEGIN;

DO $$
DECLARE
    v_booking_id uuid := 'b98edcd3-0000-4000-8000-00000000b001';
    v_package_id uuid := 'b98edcd3-1000-4000-8000-00000000d001';
    v_manager_profile_id uuid := 'e04d6363-8724-4fae-8b23-6dc7e52064ea';

    v_dest_ethnology_id uuid := 'b98edcd3-2000-4000-8000-00000000d101';
    v_dest_literature_id uuid := 'b98edcd3-2000-4000-8000-00000000d102';
    v_dest_hoankiem_id uuid := 'b98edcd3-2000-4000-8000-00000000d103';
    v_dest_lunch_id uuid := 'b98edcd3-2000-4000-8000-00000000d104';

    v_act_ethnology_id uuid := 'b98edcd3-3000-4000-8000-00000000a101';
    v_act_literature_id uuid := 'b98edcd3-3000-4000-8000-00000000a102';
    v_act_hoankiem_id uuid := 'b98edcd3-3000-4000-8000-00000000a103';
    v_act_lunch_id uuid := 'b98edcd3-3000-4000-8000-00000000a104';
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM public.bookings
        WHERE id = v_booking_id
    ) THEN
        RAISE EXCEPTION 'Booking % does not exist. Restore public_backup.sql or run the roster booking seed first.', v_booking_id;
    END IF;

    IF NOT EXISTS (
        SELECT 1
        FROM public.tour_manager_profiles
        WHERE id = v_manager_profile_id
    ) THEN
        RAISE EXCEPTION 'Tour manager profile % does not exist. Restore public_backup.sql first.', v_manager_profile_id;
    END IF;

    INSERT INTO public.destinations (
        id,
        address,
        contact_full_name,
        created_at,
        email,
        last_updated_price,
        latitude,
        longitude,
        destination_name,
        phone,
        status,
        updated_at
    )
    VALUES
        (
            v_dest_ethnology_id,
            'Duong Nguyen Van Huyen, phuong Nghia Do, Ha Noi',
            'Phong Giao duc - Bao tang Dan toc hoc Viet Nam',
            now(),
            'information@vme.org.vn',
            40000.00,
            21.040600,
            105.798700,
            'Bao tang Dan toc hoc Viet Nam',
            '+842437562193',
            'ACTIVE',
            now()
        ),
        (
            v_dest_literature_id,
            '58 Quoc Tu Giam, phuong Van Mieu - Quoc Tu Giam, Ha Noi',
            'Ban quan ly Di tich Van Mieu - Quoc Tu Giam',
            now(),
            NULL,
            30000.00,
            21.028800,
            105.836000,
            'Van Mieu - Quoc Tu Giam',
            NULL,
            'ACTIVE',
            now()
        ),
        (
            v_dest_hoankiem_id,
            'Khu vuc Ho Hoan Kiem va Den Ngoc Son, quan Hoan Kiem, Ha Noi',
            'Ban quan ly Di tich Hoan Kiem',
            now(),
            NULL,
            30000.00,
            21.028570,
            105.850640,
            'Ho Hoan Kiem va Den Ngoc Son',
            NULL,
            'ACTIVE',
            now()
        ),
        (
            v_dest_lunch_id,
            '614 Lac Long Quan, phuong Nhat Tan, quan Tay Ho, Ha Noi',
            'Bo phan dat tiec doan hoc sinh',
            now(),
            'sentayho@nhahangsen.vn',
            120000.00,
            21.074480,
            105.815680,
            'Nha hang Sen Tay Ho',
            '19006607',
            'ACTIVE',
            now()
        )
    ON CONFLICT (id) DO UPDATE
    SET address = EXCLUDED.address,
        contact_full_name = EXCLUDED.contact_full_name,
        email = EXCLUDED.email,
        last_updated_price = EXCLUDED.last_updated_price,
        latitude = EXCLUDED.latitude,
        longitude = EXCLUDED.longitude,
        destination_name = EXCLUDED.destination_name,
        phone = EXCLUDED.phone,
        status = EXCLUDED.status,
        updated_at = now();

    INSERT INTO public.activity_templates (
        id,
        created_at,
        detail,
        name,
        status,
        updated_at,
        destination_id,
        kind
    )
    VALUES
        (
            v_act_ethnology_id,
            now(),
            'Hoc sinh tham quan trung bay ve 54 dan toc Viet Nam, ghi chep hien vat, trang phuc, nha san va khong gian van hoa ngoai troi.',
            'Kham pha van hoa 54 dan toc Viet Nam',
            'ACTIVE',
            now(),
            v_dest_ethnology_id,
            'NORMAL'
        ),
        (
            v_act_literature_id,
            now(),
            'Tham quan Khue Van Cac, bia tien si, khu Thai Hoc; tim hieu truyen thong hieu hoc va lich su giao duc Viet Nam.',
            'Tim hieu Van Mieu - Quoc Tu Giam',
            'ACTIVE',
            now(),
            v_dest_literature_id,
            'NORMAL'
        ),
        (
            v_act_hoankiem_id,
            now(),
            'Di bo quanh Ho Hoan Kiem, tham quan Den Ngoc Son, cau The Huc va thuc hien hoat dong tong ket/chup anh lop.',
            'Hoat dong lich su - van hoa quanh Ho Hoan Kiem',
            'ACTIVE',
            now(),
            v_dest_hoankiem_id,
            'NORMAL'
        ),
        (
            v_act_lunch_id,
            now(),
            'Dung bua trua theo suat dat truoc, nghi ngoi va kiem tra si so truoc khi tiep tuc lich trinh buoi chieu.',
            'An trua va nghi giua ngay',
            'ACTIVE',
            now(),
            v_dest_lunch_id,
            'NORMAL'
        )
    ON CONFLICT (id) DO UPDATE
    SET detail = EXCLUDED.detail,
        name = EXCLUDED.name,
        status = EXCLUDED.status,
        updated_at = now(),
        destination_id = EXCLUDED.destination_id,
        kind = EXCLUDED.kind;

    INSERT INTO public.tour_packages (
        id,
        base_price,
        created_at,
        created_by_staff_profile_id,
        description,
        duration_days,
        max_capacity,
        min_capacity,
        name,
        status,
        target_grade,
        updated_at,
        updated_by_staff_profile_id
    )
    VALUES (
        v_package_id,
        350000.00,
        now(),
        v_manager_profile_id,
        'Chuong trinh tham quan mot ngay tai Ha Noi danh cho hoc sinh khoi 6, ket hop giao duc lich su, van hoa va ky nang quan sat bao tang.',
        1,
        1000,
        30,
        'Ha Noi Heritage Discovery - Khoi 6',
        'PUBLISHED',
        'Khoi 6',
        now(),
        v_manager_profile_id
    )
    ON CONFLICT (id) DO UPDATE
    SET base_price = EXCLUDED.base_price,
        description = EXCLUDED.description,
        duration_days = EXCLUDED.duration_days,
        max_capacity = EXCLUDED.max_capacity,
        min_capacity = EXCLUDED.min_capacity,
        name = EXCLUDED.name,
        status = EXCLUDED.status,
        target_grade = EXCLUDED.target_grade,
        updated_at = now(),
        updated_by_staff_profile_id = EXCLUDED.updated_by_staff_profile_id;

    INSERT INTO public.tour_package_itinerary_item (
        id,
        created_at,
        start_time,
        updated_at,
        activity_id,
        tour_package_id,
        kind,
        title,
        description,
        sort_order
    )
    VALUES
        (
            'b98edcd3-4000-4000-8000-000000001001',
            now(),
            '2026-08-15 07:00:00+07',
            now(),
            NULL,
            v_package_id,
            'PICKUP',
            'Don hoc sinh tai truong',
            'Tap trung, diem danh, pho bien noi quy an toan va khoi hanh tu truong.',
            0
        ),
        (
            'b98edcd3-4000-4000-8000-000000001002',
            now(),
            '2026-08-15 08:30:00+07',
            now(),
            v_act_ethnology_id,
            v_package_id,
            'NORMAL',
            'Bao tang Dan toc hoc Viet Nam',
            'Tham quan co huong dan va hoat dong hoc tap theo nhom ve da dang van hoa Viet Nam.',
            1
        ),
        (
            'b98edcd3-4000-4000-8000-000000001003',
            now(),
            '2026-08-15 11:30:00+07',
            now(),
            v_act_lunch_id,
            v_package_id,
            'NORMAL',
            'An trua va nghi giua ngay',
            'Dung bua trua theo suat dat truoc, nghi ngoi va kiem tra si so truoc khi di chuyen.',
            2
        ),
        (
            'b98edcd3-4000-4000-8000-000000001004',
            now(),
            '2026-08-15 13:00:00+07',
            now(),
            v_act_literature_id,
            v_package_id,
            'NORMAL',
            'Van Mieu - Quoc Tu Giam',
            'Tim hieu khong gian truong dai hoc dau tien cua Viet Nam va truyen thong khoa bang.',
            3
        ),
        (
            'b98edcd3-4000-4000-8000-000000001005',
            now(),
            '2026-08-15 15:00:00+07',
            now(),
            v_act_hoankiem_id,
            v_package_id,
            'NORMAL',
            'Ho Hoan Kiem va Den Ngoc Son',
            'Hoat dong tong ket hanh trinh, quan sat khong gian di san trung tam Ha Noi va chup anh lop.',
            4
        ),
        (
            'b98edcd3-4000-4000-8000-000000001006',
            now(),
            '2026-08-15 16:30:00+07',
            now(),
            NULL,
            v_package_id,
            'DROPOFF',
            'Tra hoc sinh ve truong',
            'Ket thuc chuong trinh, ban giao hoc sinh va gui thong bao tong ket cho nha truong/phu huynh.',
            5
        )
    ON CONFLICT (id) DO UPDATE
    SET start_time = EXCLUDED.start_time,
        updated_at = now(),
        activity_id = EXCLUDED.activity_id,
        tour_package_id = EXCLUDED.tour_package_id,
        kind = EXCLUDED.kind,
        title = EXCLUDED.title,
        description = EXCLUDED.description,
        sort_order = EXCLUDED.sort_order;

    UPDATE public.bookings
    SET tour_package_id = v_package_id,
        target_grade = 'Khoi 6',
        updated_at = now()
    WHERE id = v_booking_id;

    RAISE NOTICE 'Seeded tour package % and mapped it to booking %.', v_package_id, v_booking_id;
END $$;

COMMIT;

SELECT
    b.id AS booking_id,
    b.tour_package_id,
    tp.name AS tour_package_name,
    count(tpi.id) AS itinerary_item_count
FROM public.bookings b
JOIN public.tour_packages tp ON tp.id = b.tour_package_id
LEFT JOIN public.tour_package_itinerary_item tpi ON tpi.tour_package_id = tp.id
WHERE b.id = 'b98edcd3-0000-4000-8000-00000000b001'
GROUP BY b.id, b.tour_package_id, tp.name;
