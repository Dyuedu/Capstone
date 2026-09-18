-- =====================================================================
-- VentourKids — SEED: Sales demo funnel (SALES_STAFF)
--
-- Login WEB: sale.seed@seed.vn / 123456
-- account:  ed4f2ee2-d84f-55ad-8c68-93ab3b1e29b2
-- profile:  779eb566-5b81-59d9-b0e1-6a725eb0b951
--
-- Demo trên portal:
--   /dashboard              — KPI funnel
--   /sales/bookings         — hàng đợi booking
--   /sales/bookings/new     — tạo booking offline (live)
--   /sales/bookings/:id/proposal/new  — tạo đề xuất (PENDING / IN_CONSULTATION)
--   /sales/bookings/:id/contract/upload — upload HĐ (ACCEPTED)
--   /sales/contract-revenue — doanh thu (booking CONFIRMED có revenue)
--   /sales/analytics
--
-- Booking seed (gán sale.seed):
--   S1 PENDING          — nhận xử lý / tạo proposal / từ chối
--   S2 IN_CONSULTATION  — tạo / cập nhật đề xuất
--   S3 PROPOSAL_SENT    — chờ trường chấp nhận (+ version SENT)
--   S4 ACCEPTED         — upload hợp đồng (+ version ACCEPTED)
--   S5 OFFLINE PROPOSAL_SENT — upload HĐ không qua portal trường
--   S6 CONFIRMED        — đã chốt + contract SIGNED + revenue (analytics)
--
-- Chạy: psql <conn> -f 06-Testing/seed_data_example/seed_sales_demo.sql
-- =====================================================================

ROLLBACK;
BEGIN;

-- ─── Cleanup cụm d11e5a1e ───
DELETE FROM public.contracts
WHERE id IN (
  'd11e5a1e-0000-4000-8000-000000000063',
  'd11e5a1e-0000-4000-8000-000000000053'
);

DELETE FROM public.booking_versions
WHERE id IN (
  'd11e5a1e-0000-4000-8000-000000000032',
  'd11e5a1e-0000-4000-8000-000000000042',
  'd11e5a1e-0000-4000-8000-000000000052',
  'd11e5a1e-0000-4000-8000-000000000062'
);

DELETE FROM public.bookings
WHERE id IN (
  'd11e5a1e-0000-4000-8000-000000000001',
  'd11e5a1e-0000-4000-8000-000000000002',
  'd11e5a1e-0000-4000-8000-000000000003',
  'd11e5a1e-0000-4000-8000-000000000004',
  'd11e5a1e-0000-4000-8000-000000000005',
  'd11e5a1e-0000-4000-8000-000000000006'
);

-- ─── Account Sale + School Rep + master ───
INSERT INTO public.accounts (id, phone_number, email, username, password_hash, full_name, status, auth_provider, terms_accepted_at, terms_version, created_at, updated_at) VALUES
  ('ed4f2ee2-d84f-55ad-8c68-93ab3b1e29b2','+84931000001','sale.seed@seed.vn','sale.seed','$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu','Trần Sale Seed','ACTIVE','LOCAL',NOW(),'2026',NOW(),NOW()),
  ('32ab9e96-e2a1-5422-a997-ac42de8d87c0','+84931000004','schoolrep.seed@seed.vn','schoolrep.seed','$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu','Phạm Hiệu Phó Seed','ACTIVE','LOCAL',NOW(),'2026',NOW(),NOW()),
  ('584580c1-c732-5c25-9b71-2811062d9916','+84931000002','tm.seed@seed.vn','tm.seed','$2a$10$d4Z5d0r71i5zMQjHXog71uTjI/YqvIeLXQN2rjaukpZw4ix5h8eNu','Nguyễn Manager Seed','ACTIVE','LOCAL',NOW(),'2026',NOW(),NOW())
ON CONFLICT (id) DO UPDATE
SET status = 'ACTIVE', password_hash = EXCLUDED.password_hash, updated_at = NOW();

INSERT INTO public.account_roles (account_id, role_id, assigned_at)
SELECT a.id, r.id, NOW()
FROM (VALUES
  ('ed4f2ee2-d84f-55ad-8c68-93ab3b1e29b2'::uuid, 'SALES_STAFF'),
  ('32ab9e96-e2a1-5422-a997-ac42de8d87c0'::uuid, 'SCHOOL_REPRESENTATIVE'),
  ('584580c1-c732-5c25-9b71-2811062d9916'::uuid, 'TOUR_MANAGER')
) AS a(id, role_code)
JOIN public.roles r ON r.code = a.role_code
ON CONFLICT (account_id, role_id) DO NOTHING;

INSERT INTO public.schools (id, address_line, created_at, email, name, phone, status, updated_at, school_code, latitude, longitude)
VALUES ('57fa2c8a-be20-5ae9-85ec-e2203d87ef47','12 Nguyễn Trãi, Thanh Xuân, Hà Nội',NOW(),'contact@seedschool.vn','Trường Tiểu học Nguyễn Seed','+84243900001','ACTIVE',NOW(),'SEED-SCHOOL-01',21.0025,105.8000)
ON CONFLICT (id) DO NOTHING;

INSERT INTO public.user_profiles (id, account_id, role_type, school_id, contact_email, contact_phone, full_name, position_title, guide_code, status, created_at, updated_at) VALUES
  ('779eb566-5b81-59d9-b0e1-6a725eb0b951','ed4f2ee2-d84f-55ad-8c68-93ab3b1e29b2','SALES_STAFF',NULL,'sale.seed@seed.vn','+84931000001','Trần Sale Seed',NULL,NULL,'ACTIVE',NOW(),NOW()),
  ('765cee19-d98b-5163-9aba-1e0365ee2b79','32ab9e96-e2a1-5422-a997-ac42de8d87c0','SCHOOL_REP','57fa2c8a-be20-5ae9-85ec-e2203d87ef47','schoolrep.seed@seed.vn','+84931000004','Phạm Hiệu Phó Seed','Hiệu phó',NULL,'ACTIVE',NOW(),NOW()),
  ('6f07d4d6-0f8b-5744-9a10-a26f5943fca9','584580c1-c732-5c25-9b71-2811062d9916','TOUR_MANAGER',NULL,'tm.seed@seed.vn','+84931000002','Nguyễn Manager Seed',NULL,NULL,'ACTIVE',NOW(),NOW())
ON CONFLICT (id) DO UPDATE
SET status = 'ACTIVE', updated_at = NOW();

INSERT INTO public.tour_packages (id, base_price, created_at, created_by_staff_profile_id, description, duration_days, max_capacity, min_capacity, name, status, target_grade, updated_at)
VALUES ('0c46d52f-3194-5129-97c4-0bbba0606d91',850000,NOW(),'779eb566-5b81-59d9-b0e1-6a725eb0b951','Gói tham quan Bảo tàng Dân tộc học 1 ngày',1,90,20,'Tour Bảo tàng Dân tộc học','PUBLISHED','Khối 4',NOW())
ON CONFLICT (id) DO NOTHING;

-- ═══════════════════════════════════════════════════════════════════
-- S1 — PENDING (ONLINE): nhận booking / tạo đề xuất / từ chối
-- ═══════════════════════════════════════════════════════════════════
INSERT INTO public.bookings (
  id, status, created_at, updated_at, desired_tour_date, expected_student_count,
  sales_staff_profile_id, school_representative_profile_id, tour_package_id,
  version, academic_year, school_id, channel, target_grade, special_requirements
) VALUES (
  'd11e5a1e-0000-4000-8000-000000000001',
  'PENDING',
  NOW() - INTERVAL '2 hours', NOW(),
  CURRENT_DATE + 21,
  40,
  '779eb566-5b81-59d9-b0e1-6a725eb0b951',
  '765cee19-d98b-5163-9aba-1e0365ee2b79',
  '0c46d52f-3194-5129-97c4-0bbba0606d91',
  0, '2025-2026', '57fa2c8a-be20-5ae9-85ec-e2203d87ef47', 'ONLINE', 'Khối 4',
  '[DEMO S1] Booking mới — Sale nhận và tạo đề xuất'
);

-- ═══════════════════════════════════════════════════════════════════
-- S2 — IN_CONSULTATION: đang tư vấn, tạo/sửa proposal
-- ═══════════════════════════════════════════════════════════════════
INSERT INTO public.bookings (
  id, status, created_at, updated_at, desired_tour_date, expected_student_count,
  sales_staff_profile_id, school_representative_profile_id, tour_package_id,
  version, academic_year, school_id, channel, target_grade, special_requirements
) VALUES (
  'd11e5a1e-0000-4000-8000-000000000002',
  'IN_CONSULTATION',
  NOW() - INTERVAL '1 day', NOW(),
  CURRENT_DATE + 28,
  35,
  '779eb566-5b81-59d9-b0e1-6a725eb0b951',
  '765cee19-d98b-5163-9aba-1e0365ee2b79',
  '0c46d52f-3194-5129-97c4-0bbba0606d91',
  0, '2025-2026', '57fa2c8a-be20-5ae9-85ec-e2203d87ef47', 'ONLINE', 'Khối 4',
  '[DEMO S2] Đang tư vấn — cần tạo đề xuất'
);

-- ═══════════════════════════════════════════════════════════════════
-- S3 — PROPOSAL_SENT + version SENT (chờ trường)
-- ═══════════════════════════════════════════════════════════════════
INSERT INTO public.bookings (
  id, status, created_at, updated_at, desired_tour_date, expected_student_count,
  sales_staff_profile_id, school_representative_profile_id, tour_package_id,
  version, academic_year, school_id, channel, target_grade, special_requirements
) VALUES (
  'd11e5a1e-0000-4000-8000-000000000003',
  'PROPOSAL_SENT',
  NOW() - INTERVAL '3 days', NOW(),
  CURRENT_DATE + 35,
  42,
  '779eb566-5b81-59d9-b0e1-6a725eb0b951',
  '765cee19-d98b-5163-9aba-1e0365ee2b79',
  '0c46d52f-3194-5129-97c4-0bbba0606d91',
  0, '2025-2026', '57fa2c8a-be20-5ae9-85ec-e2203d87ef47', 'ONLINE', 'Khối 4',
  '[DEMO S3] Đã gửi đề xuất — chờ trường chấp nhận (login schoolrep)'
);

INSERT INTO public.booking_versions (
  id, created_at, updated_at, deposit_amount, number_of_students, price_per_student,
  deposit_percent, status, version_no, booking_id,
  number_of_vehicles, number_of_tour_guides, number_of_trackers,
  vehicle_type, other_info, vehicles, itinerary, additional_items,
  representative_full_name, position_title
) VALUES (
  'd11e5a1e-0000-4000-8000-000000000032',
  NOW() - INTERVAL '2 days', NOW(),
  10710000, 42, 850000, 30, 'SENT', 1,
  'd11e5a1e-0000-4000-8000-000000000003',
  2, 2, 0,
  'Xe 45 chỗ',
  'Đề xuất demo — 2 xe, 2 HDV',
  '[{"vehicleType":"Xe 45 chỗ","quantity":2,"note":"Có tài xế"}]'::jsonb,
  '[{"day":1,"title":"Tham quan Bảo tàng Dân tộc học","note":"Sáng đón — chiều trả"}]'::jsonb,
  '[]'::jsonb,
  'Phạm Hiệu Phó Seed', 'Hiệu phó'
);

-- ═══════════════════════════════════════════════════════════════════
-- S4 — ACCEPTED + version ACCEPTED (upload hợp đồng)
-- ═══════════════════════════════════════════════════════════════════
INSERT INTO public.bookings (
  id, status, created_at, updated_at, desired_tour_date, expected_student_count,
  sales_staff_profile_id, school_representative_profile_id, tour_package_id,
  version, academic_year, school_id, channel, target_grade, special_requirements
) VALUES (
  'd11e5a1e-0000-4000-8000-000000000004',
  'ACCEPTED',
  NOW() - INTERVAL '5 days', NOW(),
  CURRENT_DATE + 40,
  30,
  '779eb566-5b81-59d9-b0e1-6a725eb0b951',
  '765cee19-d98b-5163-9aba-1e0365ee2b79',
  '0c46d52f-3194-5129-97c4-0bbba0606d91',
  0, '2025-2026', '57fa2c8a-be20-5ae9-85ec-e2203d87ef47', 'ONLINE', 'Khối 5',
  '[DEMO S4] Trường đã chấp nhận — Sale upload HĐ đã ký'
);

INSERT INTO public.booking_versions (
  id, created_at, updated_at, deposit_amount, number_of_students, price_per_student,
  deposit_percent, status, version_no, booking_id,
  number_of_vehicles, number_of_tour_guides, number_of_trackers,
  vehicle_type, other_info, vehicles, itinerary, additional_items,
  decision_source, decided_at, representative_full_name, position_title
) VALUES (
  'd11e5a1e-0000-4000-8000-000000000042',
  NOW() - INTERVAL '4 days', NOW(),
  7650000, 30, 850000, 30, 'ACCEPTED', 1,
  'd11e5a1e-0000-4000-8000-000000000004',
  1, 1, 0,
  'Xe 45 chỗ',
  'Đề xuất đã được trường chấp nhận',
  '[{"vehicleType":"Xe 45 chỗ","quantity":1}]'::jsonb,
  '[{"day":1,"title":"Tour Bảo tàng"}]'::jsonb,
  '[]'::jsonb,
  'SCHOOL_ONLINE', NOW() - INTERVAL '1 day',
  'Phạm Hiệu Phó Seed', 'Hiệu phó'
);

-- ═══════════════════════════════════════════════════════════════════
-- S5 — OFFLINE + PROPOSAL_SENT (upload HĐ không cần school portal)
-- ═══════════════════════════════════════════════════════════════════
INSERT INTO public.bookings (
  id, status, created_at, updated_at, desired_tour_date, expected_student_count,
  sales_staff_profile_id, school_representative_profile_id, tour_package_id,
  version, academic_year, school_id, channel, target_grade, special_requirements
) VALUES (
  'd11e5a1e-0000-4000-8000-000000000005',
  'PROPOSAL_SENT',
  NOW() - INTERVAL '4 days', NOW(),
  CURRENT_DATE + 45,
  25,
  '779eb566-5b81-59d9-b0e1-6a725eb0b951',
  '765cee19-d98b-5163-9aba-1e0365ee2b79',
  '0c46d52f-3194-5129-97c4-0bbba0606d91',
  0, '2025-2026', '57fa2c8a-be20-5ae9-85ec-e2203d87ef47', 'OFFLINE', 'Khối 3',
  '[DEMO S5] Offline — Sale tạo booking hộ, upload HĐ khi đã thống nhất'
);

INSERT INTO public.booking_versions (
  id, created_at, updated_at, deposit_amount, number_of_students, price_per_student,
  deposit_percent, status, version_no, booking_id,
  number_of_vehicles, number_of_tour_guides, number_of_trackers,
  vehicle_type, other_info, vehicles, itinerary, additional_items
) VALUES (
  'd11e5a1e-0000-4000-8000-000000000052',
  NOW() - INTERVAL '3 days', NOW(),
  6375000, 25, 850000, 30, 'SENT', 1,
  'd11e5a1e-0000-4000-8000-000000000005',
  1, 1, 0,
  'Xe 29 chỗ',
  'Offline proposal',
  '[{"vehicleType":"Xe 29 chỗ","quantity":1}]'::jsonb,
  '[]'::jsonb,
  '[]'::jsonb
);

-- ═══════════════════════════════════════════════════════════════════
-- S6 — CONFIRMED + SIGNED contract + revenue (analytics / contract-revenue)
-- ═══════════════════════════════════════════════════════════════════
INSERT INTO public.bookings (
  id, status, created_at, updated_at, desired_tour_date, expected_student_count,
  sales_staff_profile_id, school_representative_profile_id, tour_package_id,
  version, academic_year, school_id, channel, target_grade, special_requirements, confirmed_at
) VALUES (
  'd11e5a1e-0000-4000-8000-000000000006',
  'CONFIRMED',
  NOW() - INTERVAL '20 days', NOW(),
  CURRENT_DATE + 60,
  36,
  '779eb566-5b81-59d9-b0e1-6a725eb0b951',
  '765cee19-d98b-5163-9aba-1e0365ee2b79',
  '0c46d52f-3194-5129-97c4-0bbba0606d91',
  0, '2025-2026', '57fa2c8a-be20-5ae9-85ec-e2203d87ef47', 'ONLINE', 'Khối 4',
  '[DEMO S6] Đã xác nhận — dùng xem doanh thu / analytics',
  NOW() - INTERVAL '10 days'
);

INSERT INTO public.booking_versions (
  id, created_at, updated_at, deposit_amount, number_of_students, price_per_student,
  deposit_percent, status, version_no, booking_id,
  number_of_vehicles, number_of_tour_guides, number_of_trackers,
  vehicle_type, other_info, vehicles, itinerary, additional_items,
  decision_source, decided_at, representative_full_name, position_title
) VALUES (
  'd11e5a1e-0000-4000-8000-000000000062',
  NOW() - INTERVAL '18 days', NOW(),
  9180000, 36, 850000, 30, 'ACCEPTED', 1,
  'd11e5a1e-0000-4000-8000-000000000006',
  1, 1, 0,
  'Xe 45 chỗ',
  'Confirmed demo booking',
  '[{"vehicleType":"Xe 45 chỗ","quantity":1}]'::jsonb,
  '[{"day":1,"title":"Tour Bảo tàng"}]'::jsonb,
  '[]'::jsonb,
  'SCHOOL_ONLINE', NOW() - INTERVAL '12 days',
  'Phạm Hiệu Phó Seed', 'Hiệu phó'
);

INSERT INTO public.contracts (
  id, status, created_at, updated_at, booking_version_id, signed_at,
  confirmed_total_amount, confirmed_deposit_amount, confirmed_currency,
  amounts_confirmed_at, amounts_confirmed_by, revenue_recognized_at,
  signed_file_name, signed_file_url
) VALUES (
  'd11e5a1e-0000-4000-8000-000000000063',
  'SIGNED',
  NOW() - INTERVAL '11 days', NOW(),
  'd11e5a1e-0000-4000-8000-000000000062',
  NOW() - INTERVAL '11 days',
  30600000, 9180000, 'VND',
  NOW() - INTERVAL '10 days',
  'ed4f2ee2-d84f-55ad-8c68-93ab3b1e29b2',
  NOW() - INTERVAL '10 days',
  'hop-dong-demo-s6.pdf',
  'https://example.invalid/contracts/demo-s6.pdf'
);

-- Heal revenue trên Tour A/B (nếu đã chạy seed_data.sql) — không lỗi nếu không có
UPDATE public.contracts c
SET
  confirmed_total_amount = COALESCE(c.confirmed_total_amount, 5100000),
  confirmed_deposit_amount = COALESCE(c.confirmed_deposit_amount, 1530000),
  confirmed_currency = COALESCE(c.confirmed_currency, 'VND'),
  amounts_confirmed_at = COALESCE(c.amounts_confirmed_at, NOW() - INTERVAL '5 days'),
  amounts_confirmed_by = COALESCE(c.amounts_confirmed_by, 'ed4f2ee2-d84f-55ad-8c68-93ab3b1e29b2'::uuid),
  revenue_recognized_at = COALESCE(c.revenue_recognized_at, NOW() - INTERVAL '5 days'),
  updated_at = NOW()
WHERE c.status = 'SIGNED'
  AND c.booking_version_id IN (
    SELECT bv.id FROM public.booking_versions bv
    JOIN public.bookings b ON b.id = bv.booking_id
    WHERE b.sales_staff_profile_id = '779eb566-5b81-59d9-b0e1-6a725eb0b951'
      AND b.status = 'CONFIRMED'
  );

COMMIT;

-- ─── Verify ───
SELECT
  b.id,
  b.status,
  b.channel,
  b.desired_tour_date,
  b.expected_student_count,
  b.special_requirements,
  bv.status AS version_status,
  bv.version_no,
  c.status AS contract_status,
  c.confirmed_total_amount,
  c.revenue_recognized_at IS NOT NULL AS has_revenue
FROM public.bookings b
LEFT JOIN public.booking_versions bv ON bv.booking_id = b.id AND bv.status <> 'VOID'
LEFT JOIN public.contracts c ON c.booking_version_id = bv.id
WHERE b.sales_staff_profile_id = '779eb566-5b81-59d9-b0e1-6a725eb0b951'
  AND b.id::text LIKE 'd11e5a1e%'
ORDER BY
  CASE b.status
    WHEN 'PENDING' THEN 1
    WHEN 'IN_CONSULTATION' THEN 2
    WHEN 'PROPOSAL_SENT' THEN 3
    WHEN 'ACCEPTED' THEN 4
    WHEN 'CONFIRMED' THEN 5
    ELSE 9
  END,
  b.channel;
