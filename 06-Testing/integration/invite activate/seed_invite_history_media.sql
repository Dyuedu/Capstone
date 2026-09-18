-- =====================================================================
-- Invite/Parent — seed INV-05 / INV-10 / INV-11
-- Tour COMPLETED + media APPROVED (face match) cho parent.demo
--
-- Prerequisite:
--   1) seed_accounts_roles / livestream seed (parent.demo@seed.vn tồn tại)
--   2) School + tour package từ livestream seed (reuse IDs bên dưới)
--
-- Không đụng plan livestream IN_PROGRESS (a11e5000-…0004).
--
-- Login test: parent.demo@seed.vn / 123456
-- Tour history id: b11e6000-0000-4000-8000-000000000004
-- Student (media):  b11e6000-0000-4000-8000-000000000031  (Nguyễn History An)
--
-- Chạy: psql / SQL editor
-- =====================================================================

BEGIN;

-- Reuse master từ livestream seed
-- school: 57fa2c8a-be20-5ae9-85ec-e2203d87ef47
-- package: 0c46d52f-3194-5129-97c4-0bbba0606d91
-- parent.demo account: 77c6a4d3-f714-5411-93d0-c14e937f6837
-- phone hash +84931000009:
--   306d43fdf49e234ca5dd31f16f1c2415bd166984699fee5054eccda5ce8aa0d9

-- ─── Cleanup re-run ───
DELETE FROM public.media_face_matches
WHERE media_id IN (
  'b11e6000-0000-4000-8000-000000000081',
  'b11e6000-0000-4000-8000-000000000082',
  'b11e6000-0000-4000-8000-000000000083'
);

DELETE FROM public.tour_media
WHERE id IN (
  'b11e6000-0000-4000-8000-000000000081',
  'b11e6000-0000-4000-8000-000000000082',
  'b11e6000-0000-4000-8000-000000000083'
);

DELETE FROM public.document_metadata
WHERE id IN (
  'b11e6000-0000-4000-8000-000000000071',
  'b11e6000-0000-4000-8000-000000000072',
  'b11e6000-0000-4000-8000-000000000073'
);

DELETE FROM public.parent_links
WHERE id IN (
  'b11e6000-0000-4000-8000-000000000061',
  'b11e6000-0000-4000-8000-000000000062'
);

DELETE FROM public.operation_vehicle_rosters
WHERE id IN (
  'b11e6000-0000-4000-8000-000000000041',
  'b11e6000-0000-4000-8000-000000000042'
);

DELETE FROM public.booking_roster_students
WHERE id IN (
  'b11e6000-0000-4000-8000-000000000031',
  'b11e6000-0000-4000-8000-000000000032'
);

DELETE FROM public.operation_vehicles
WHERE id = 'b11e6000-0000-4000-8000-000000000005';

DELETE FROM public.operation_plans
WHERE id = 'b11e6000-0000-4000-8000-000000000004';

DELETE FROM public.contracts
WHERE id = 'b11e6000-0000-4000-8000-000000000003';

DELETE FROM public.booking_versions
WHERE id = 'b11e6000-0000-4000-8000-000000000002';

DELETE FROM public.roster_import_batches
WHERE id = 'b11e6000-0000-4000-8000-000000000006';

DELETE FROM public.bookings
WHERE id = 'b11e6000-0000-4000-8000-000000000001';

-- ─── Booking + plan COMPLETED (cách đây 7 ngày) ───
INSERT INTO public.bookings (
  id, status, created_at, updated_at, desired_tour_date, expected_student_count,
  sales_staff_profile_id, school_representative_profile_id, tour_package_id,
  version, academic_year, school_id, channel, confirmed_at
) VALUES (
  'b11e6000-0000-4000-8000-000000000001',
  'COMPLETED',
  NOW() - INTERVAL '10 days',
  NOW() - INTERVAL '7 days',
  (CURRENT_DATE - INTERVAL '7 days'),
  2,
  '779eb566-5b81-59d9-b0e1-6a725eb0b951',
  '765cee19-d98b-5163-9aba-1e0365ee2b79',
  '0c46d52f-3194-5129-97c4-0bbba0606d91',
  0,
  '2025-2026',
  '57fa2c8a-be20-5ae9-85ec-e2203d87ef47',
  'ONLINE',
  NOW() - INTERVAL '10 days'
);

INSERT INTO public.booking_versions (
  id, created_at, updated_at, deposit_amount, number_of_students, price_per_student,
  deposit_percent, status, version_no, booking_id,
  number_of_vehicles, number_of_tour_guides, number_of_trackers
) VALUES (
  'b11e6000-0000-4000-8000-000000000002',
  NOW() - INTERVAL '10 days',
  NOW() - INTERVAL '7 days',
  510000, 2, 850000, 30, 'ACCEPTED', 1,
  'b11e6000-0000-4000-8000-000000000001',
  1, 1, 1
);

INSERT INTO public.contracts (id, status, created_at, updated_at, booking_version_id, signed_at)
VALUES (
  'b11e6000-0000-4000-8000-000000000003',
  'SIGNED',
  NOW() - INTERVAL '10 days',
  NOW() - INTERVAL '7 days',
  'b11e6000-0000-4000-8000-000000000002',
  NOW() - INTERVAL '10 days'
);

INSERT INTO public.operation_plans (
  id, booking_id, booking_version_id, created_at, status, updated_at, planned_date,
  roster_locked_at, lead_operator_staff_profile_id, tracking_policy, prep_tasks, staff,
  insurance_documents, school_roster_confirmed_at, school_roster_confirmed_by,
  school_roster_confirmation_channel, parent_consent_package,
  pretrip_checklist_confirmed_at, pretrip_checklist_confirmed_by
) VALUES (
  'b11e6000-0000-4000-8000-000000000004',
  'b11e6000-0000-4000-8000-000000000001',
  'b11e6000-0000-4000-8000-000000000002',
  NOW() - INTERVAL '10 days',
  'COMPLETED',
  NOW() - INTERVAL '7 days',
  (CURRENT_DATE - INTERVAL '7 days'),
  NOW() - INTERVAL '10 days',
  '86758cb2-c764-5b9a-a12f-8e116aa74002',
  '{}'::jsonb,
  '[]'::jsonb,
  '[{"accountId":"14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2","role":"TOUR_OPERATOR_STAFF","active":true}]'::jsonb,
  '[]'::jsonb,
  NOW() - INTERVAL '10 days',
  '32ab9e96-e2a1-5422-a997-ac42de8d87c0',
  'PORTAL',
  '{}'::jsonb,
  NOW() - INTERVAL '10 days',
  '14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2'
);

INSERT INTO public.operation_vehicles (
  id, operation_plan_id, vehicle_type, seat_capacity, plate_number,
  driver_name, driver_phone, created_at, updated_at, tour_guide_profile_id, external_label
) VALUES (
  'b11e6000-0000-4000-8000-000000000005',
  'b11e6000-0000-4000-8000-000000000004',
  'Xe 45 chỗ', 45, '29B-HIST.01',
  'Tài xế History Seed', '+84931000011',
  NOW() - INTERVAL '10 days', NOW() - INTERVAL '7 days',
  '2b5748e5-9319-53f1-9b32-9fbc6f18f511',
  'Xe History'
);

INSERT INTO public.roster_import_batches (
  id, booking_id, school_id, uploaded_by_account_id, file_name, file_hash, status,
  total_rows, success_rows, failed_rows, retention_expires_at, started_at, completed_at
) VALUES (
  'b11e6000-0000-4000-8000-000000000006',
  'b11e6000-0000-4000-8000-000000000001',
  '57fa2c8a-be20-5ae9-85ec-e2203d87ef47',
  '32ab9e96-e2a1-5422-a997-ac42de8d87c0',
  'history_roster.xlsx', 'seedhash-history-01', 'SUCCESS',
  2, 2, 0, CURRENT_DATE + INTERVAL '120 days',
  NOW() - INTERVAL '10 days', NOW() - INTERVAL '10 days'
);

-- 2 HS — parent.demo phone (đã ACTIVE)
INSERT INTO public.booking_roster_students (
  id, school_id, import_batch_id, row_number,
  full_name_encrypted, full_name_masked, date_of_birth_encrypted, gender,
  roster_identity_hash, class_name, normalized_class_name,
  parent_name_encrypted, parent_phone_encrypted, parent_phone_masked, parent_phone_hash,
  roster_status, retention_expires_at, operation_plan_id, created_at, updated_at
) VALUES
  ('b11e6000-0000-4000-8000-000000000031', '57fa2c8a-be20-5ae9-85ec-e2203d87ef47',
   'b11e6000-0000-4000-8000-000000000006', 1,
   'Nguyễn History An', 'Nguyễn ***', '2016-03-15', 'M',
   'rih-HIST-01', '4A', '4a',
   'PH Nguyễn History An', '+84931000009', '093***009',
   '306d43fdf49e234ca5dd31f16f1c2415bd166984699fee5054eccda5ce8aa0d9',
   'ACTIVE', CURRENT_DATE + INTERVAL '120 days',
   'b11e6000-0000-4000-8000-000000000004', NOW() - INTERVAL '10 days', NOW() - INTERVAL '7 days'),
  ('b11e6000-0000-4000-8000-000000000032', '57fa2c8a-be20-5ae9-85ec-e2203d87ef47',
   'b11e6000-0000-4000-8000-000000000006', 2,
   'Trần History Bình', 'Trần ***', '2016-07-20', 'F',
   'rih-HIST-02', '4A', '4a',
   'PH Trần History Bình', '+84931000009', '093***009',
   '306d43fdf49e234ca5dd31f16f1c2415bd166984699fee5054eccda5ce8aa0d9',
   'ACTIVE', CURRENT_DATE + INTERVAL '120 days',
   'b11e6000-0000-4000-8000-000000000004', NOW() - INTERVAL '10 days', NOW() - INTERVAL '7 days');

INSERT INTO public.operation_vehicle_rosters (
  id, operation_plan_id, operation_vehicle_id, roster_student_id,
  assigned_by_account_id, active, assigned_at, created_at, updated_at
) VALUES
  ('b11e6000-0000-4000-8000-000000000041',
   'b11e6000-0000-4000-8000-000000000004',
   'b11e6000-0000-4000-8000-000000000005',
   'b11e6000-0000-4000-8000-000000000031',
   '14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2', true,
   NOW() - INTERVAL '10 days', NOW() - INTERVAL '10 days', NOW() - INTERVAL '7 days'),
  ('b11e6000-0000-4000-8000-000000000042',
   'b11e6000-0000-4000-8000-000000000004',
   'b11e6000-0000-4000-8000-000000000005',
   'b11e6000-0000-4000-8000-000000000032',
   '14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2', true,
   NOW() - INTERVAL '10 days', NOW() - INTERVAL '10 days', NOW() - INTERVAL '7 days');

-- Parent links — profile PARENT thật của parent.demo (không hard-code profile UUID)
INSERT INTO public.parent_links (
  id, link_type, parent_profile_id, parent_user_id, roster_student_id,
  operation_plan_id, school_id, status, link_status, student_display_name,
  relationship, linked_at, expires_at, revoked_at, created_at, updated_at
)
SELECT
  v.link_id,
  'TRIP',
  up.id,
  up.account_id,
  v.roster_student_id,
  'b11e6000-0000-4000-8000-000000000004',
  '57fa2c8a-be20-5ae9-85ec-e2203d87ef47',
  'ACTIVE',
  'ACTIVE',
  v.display_name,
  'Cha/Mẹ',
  NOW() - INTERVAL '10 days',
  NULL,
  NULL,
  NOW() - INTERVAL '10 days',
  NOW() - INTERVAL '7 days'
FROM (VALUES
  ('b11e6000-0000-4000-8000-000000000061'::uuid,
   'b11e6000-0000-4000-8000-000000000031'::uuid, 'Nguyễn History An'),
  ('b11e6000-0000-4000-8000-000000000062'::uuid,
   'b11e6000-0000-4000-8000-000000000032'::uuid, 'Trần History Bình')
) AS v(link_id, roster_student_id, display_name)
JOIN public.user_profiles up
  ON up.account_id = '77c6a4d3-f714-5411-93d0-c14e937f6837'
 AND up.role_type = 'PARENT';

-- ─── Document metadata + tour media ───
-- Ảnh có thể không load được từ S3 thật; UI vẫn list caption / count (fallback URL).
INSERT INTO public.document_metadata (
  id, bucket_name, checksum_sha256, created_at, etag, mime_type, object_key,
  original_filename, size_bytes, storage_provider, version_id, visibility
) VALUES
  ('b11e6000-0000-4000-8000-000000000071', 'ventourkids-seed', repeat('a', 64),
   NOW() - INTERVAL '7 days', NULL, 'image/jpeg',
   'seed/history/an-approved-1.jpg', 'an-approved-1.jpg', 1024, 'S3', NULL, 'PRIVATE'),
  ('b11e6000-0000-4000-8000-000000000072', 'ventourkids-seed', repeat('b', 64),
   NOW() - INTERVAL '7 days', NULL, 'image/jpeg',
   'seed/history/an-approved-2.jpg', 'an-approved-2.jpg', 2048, 'S3', NULL, 'PRIVATE'),
  ('b11e6000-0000-4000-8000-000000000073', 'ventourkids-seed', repeat('c', 64),
   NOW() - INTERVAL '7 days', NULL, 'image/jpeg',
   'seed/history/an-rejected.jpg', 'an-rejected.jpg', 512, 'S3', NULL, 'PRIVATE');

INSERT INTO public.tour_media (
  id, activity_id, caption, captured_at, checkpoint_id, created_at,
  document_metadata_id, face_processing_error, face_processing_status, media_type,
  rejection_reason, reviewed_at, reviewed_by_account_id, status, tour_id, updated_at,
  uploader_account_id, uploader_role, face_matches, operation_vehicle_id, group_id, interactions, incident_id
) VALUES
  -- APPROVED — hiện trên gallery parent (INV-05/11)
  ('b11e6000-0000-4000-8000-000000000081', NULL,
   'History seed — ảnh An #1 (APPROVED)', NOW() - INTERVAL '7 days' + INTERVAL '2 hours', NULL,
   NOW() - INTERVAL '7 days',
   'b11e6000-0000-4000-8000-000000000071', NULL, 'COMPLETED', 'IMAGE',
   NULL, NOW() - INTERVAL '7 days', '14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2', 'APPROVED',
   'b11e6000-0000-4000-8000-000000000004', NOW() - INTERVAL '7 days',
   '9f19b19f-9228-5c0c-8de8-e0d0a15e10c1', 'TOUR_GUIDE', '[]'::jsonb,
   'b11e6000-0000-4000-8000-000000000005', NULL, '{"likes":[],"comments":[]}'::jsonb, NULL),
  ('b11e6000-0000-4000-8000-000000000082', NULL,
   'History seed — ảnh An #2 (APPROVED)', NOW() - INTERVAL '7 days' + INTERVAL '3 hours', NULL,
   NOW() - INTERVAL '7 days',
   'b11e6000-0000-4000-8000-000000000072', NULL, 'COMPLETED', 'IMAGE',
   NULL, NOW() - INTERVAL '7 days', '14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2', 'APPROVED',
   'b11e6000-0000-4000-8000-000000000004', NOW() - INTERVAL '7 days',
   '9f19b19f-9228-5c0c-8de8-e0d0a15e10c1', 'TOUR_GUIDE', '[]'::jsonb,
   'b11e6000-0000-4000-8000-000000000005', NULL, '{"likes":[],"comments":[]}'::jsonb, NULL),
  -- REJECTED — không được hiện cho parent
  ('b11e6000-0000-4000-8000-000000000083', NULL,
   'History seed — ảnh An (REJECTED — không hiện)', NOW() - INTERVAL '7 days' + INTERVAL '1 hour', NULL,
   NOW() - INTERVAL '7 days',
   'b11e6000-0000-4000-8000-000000000073', NULL, 'COMPLETED', 'IMAGE',
   'Seed reject — không đủ điều kiện duyệt', NOW() - INTERVAL '7 days',
   '14d3d340-c7e8-5ea0-9244-06cb9fe4fdd2', 'REJECTED',
   'b11e6000-0000-4000-8000-000000000004', NOW() - INTERVAL '7 days',
   '9f19b19f-9228-5c0c-8de8-e0d0a15e10c1', 'TOUR_GUIDE', '[]'::jsonb,
   'b11e6000-0000-4000-8000-000000000005', NULL, '{"likes":[],"comments":[]}'::jsonb, NULL);

INSERT INTO public.media_face_matches (
  id, media_id, student_id, student_display_name, confidence, bounding_box,
  provider, provider_face_id, match_status, created_at
) VALUES
  ('b11e6000-0000-4000-8000-000000000091',
   'b11e6000-0000-4000-8000-000000000081',
   'b11e6000-0000-4000-8000-000000000031',
   'Nguyễn History An', 0.94, NULL, 'InsightFace', 'seed-face-an-1', 'MATCHED',
   NOW() - INTERVAL '7 days'),
  ('b11e6000-0000-4000-8000-000000000092',
   'b11e6000-0000-4000-8000-000000000082',
   'b11e6000-0000-4000-8000-000000000031',
   'Nguyễn History An', 0.91, NULL, 'InsightFace', 'seed-face-an-2', 'MATCHED',
   NOW() - INTERVAL '7 days'),
  -- REJECTED media cũng có match — vẫn không hiện vì status media != APPROVED
  ('b11e6000-0000-4000-8000-000000000093',
   'b11e6000-0000-4000-8000-000000000083',
   'b11e6000-0000-4000-8000-000000000031',
   'Nguyễn History An', 0.88, NULL, 'InsightFace', 'seed-face-an-rej', 'MATCHED',
   NOW() - INTERVAL '7 days');

COMMIT;

-- Verify
SELECT op.id AS tour_id, op.status AS plan_status, b.status AS booking_status, b.desired_tour_date
FROM operation_plans op
JOIN bookings b ON b.id = op.booking_id
WHERE op.id = 'b11e6000-0000-4000-8000-000000000004';

SELECT pl.student_display_name, pl.status, brs.id AS roster_student_id
FROM parent_links pl
JOIN booking_roster_students brs ON brs.id = pl.roster_student_id
WHERE pl.operation_plan_id = 'b11e6000-0000-4000-8000-000000000004';

SELECT tm.caption, tm.status, count(mfm.id) AS face_matches
FROM tour_media tm
LEFT JOIN media_face_matches mfm ON mfm.media_id = tm.id
WHERE tm.tour_id = 'b11e6000-0000-4000-8000-000000000004'
GROUP BY tm.id, tm.caption, tm.status
ORDER BY tm.caption;

-- Cách test nhanh:
-- 1) Login parent.demo@seed.vn / 123456 (Web + Mobile)
-- 2) INV-10: dashboard thấy tour live (nếu có livestream seed) + lịch sử
-- 3) INV-05 Web: /parent/tours/b11e6000-0000-4000-8000-000000000004/history?child=b11e6000-0000-4000-8000-000000000031
--    → 1 dòng tour; media APPROVED × 2; không thấy REJECTED
-- 4) INV-11 Mobile: history → detail → media lightbox cùng child/tour
