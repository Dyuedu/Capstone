-- Xoa du lieu cua tour package "Tham quan cac co so cua FPT".
--
-- Pham vi:
--   * tour package, itinerary, package images va document metadata cua package;
--   * tat ca booking su dung package va operation plan phat sinh tu cac booking do;
--   * du lieu van hanh phu thuoc (incident, tracking, livestream/media, roster,
--     consent/invitation, closing, notification/audit) theo cac khoa tren;
--   * cac ai_message trong backup co chua ten tour.
--
-- Khong xoa account, profile, school, vehicle, tracker/device, destination,
-- activity hay S3 object vat ly vi chung co the duoc dung boi du lieu khac.
--
-- AN TOAN: file dang ket thuc bang ROLLBACK. Chay xem ket qua truoc, sau do doi
-- ROLLBACK cuoi file thanh COMMIT khi da backup DB va chac chan muon xoa.

BEGIN;

CREATE TEMP TABLE _fpt_package_ids (
    id uuid PRIMARY KEY
) ON COMMIT DROP;

INSERT INTO _fpt_package_ids (id)
SELECT id
FROM public.tour_packages
WHERE id = '26574332-fc20-4db6-a134-c916c7d09062'::uuid
  AND name = 'Tham quan các cơ sở của FPT';

DO $$
BEGIN
    IF (SELECT count(*) FROM _fpt_package_ids) <> 1 THEN
        RAISE EXCEPTION 'Khong tim thay dung 1 tour package FPT; dung xoa de tranh sai pham vi.';
    END IF;
END $$;

CREATE TEMP TABLE _fpt_booking_ids (
    id uuid PRIMARY KEY
) ON COMMIT DROP;

INSERT INTO _fpt_booking_ids (id)
SELECT id
FROM public.bookings
WHERE tour_package_id IN (SELECT id FROM _fpt_package_ids);

CREATE TEMP TABLE _fpt_plan_ids (
    id uuid PRIMARY KEY
) ON COMMIT DROP;

INSERT INTO _fpt_plan_ids (id)
SELECT id
FROM public.operation_plans
WHERE booking_id IN (SELECT id FROM _fpt_booking_ids);

-- Xoa cac ban ghi khong co FK cascade, hoac co JSON payload tham chieu den tour.
DELETE FROM public.ai_message
WHERE content ILIKE '%Tham quan các cơ sở của FPT%';

DELETE FROM public.notifications
WHERE reference_id::text IN (
          SELECT id::text FROM _fpt_package_ids
          UNION ALL SELECT id::text FROM _fpt_booking_ids
          UNION ALL SELECT id::text FROM _fpt_plan_ids
      )
   OR payload::text LIKE '%26574332-fc20-4db6-a134-c916c7d09062%'
   OR payload::text LIKE '%Tham quan các cơ sở của FPT%'
   OR title ILIKE '%Tham quan các cơ sở của FPT%'
   OR body ILIKE '%Tham quan các cơ sở của FPT%';

DELETE FROM public.audit_logs
WHERE target_id::text IN (
          SELECT id::text FROM _fpt_package_ids
          UNION ALL SELECT id::text FROM _fpt_booking_ids
          UNION ALL SELECT id::text FROM _fpt_plan_ids
      )
   OR payload::text LIKE '%26574332-fc20-4db6-a134-c916c7d09062%'
   OR payload::text LIKE '%Tham quan các cơ sở của FPT%';

-- Cac FK den operation_plans trong backup khong phai deu ON DELETE CASCADE.
DELETE FROM public.incident_reports
WHERE operation_plan_id IN (SELECT id FROM _fpt_plan_ids)
   OR tour_id IN (SELECT id FROM _fpt_booking_ids);

DELETE FROM public.tour_media
WHERE tour_id IN (SELECT id FROM _fpt_plan_ids);

DELETE FROM public.vehicle_journeys
WHERE operation_plan_id IN (SELECT id FROM _fpt_plan_ids);

DELETE FROM public.tracker_assignments
WHERE operation_plan_id IN (SELECT id FROM _fpt_plan_ids);

DELETE FROM public.tracking_alerts
WHERE operation_plan_id IN (SELECT id FROM _fpt_plan_ids);

DELETE FROM public.parent_invitations
WHERE operation_plan_id IN (SELECT id FROM _fpt_plan_ids);

DELETE FROM public.trip_field_grants
WHERE operation_plan_id IN (SELECT id FROM _fpt_plan_ids);

DELETE FROM public.operation_vehicle_rosters
WHERE operation_plan_id IN (SELECT id FROM _fpt_plan_ids);

-- Cac bang con co ON DELETE CASCADE (roster, checkpoint, plan item, vehicle,
-- authorization record, closing checklist...) duoc xoa cung operation plan.
DELETE FROM public.operation_plans
WHERE id IN (SELECT id FROM _fpt_plan_ids);

DELETE FROM public.roster_import_batches
WHERE booking_id IN (SELECT id FROM _fpt_booking_ids);

DELETE FROM public.booking_versions
WHERE booking_id IN (SELECT id FROM _fpt_booking_ids);

DELETE FROM public.bookings
WHERE id IN (SELECT id FROM _fpt_booking_ids);

-- itinerary item khong co ON DELETE CASCADE trong public_backup.sql.
DELETE FROM public.tour_package_itinerary_item
WHERE tour_package_id IN (SELECT id FROM _fpt_package_ids);

-- tour_package_images co cascade; xoa explicit de de doc va de kiem chung count.
DELETE FROM public.tour_package_images
WHERE tour_package_id IN (SELECT id FROM _fpt_package_ids);

-- Xoa metadata DB sau khi da xoa FK tour_package_images.
-- Lenh nay KHONG xoa object vat ly tren S3.
DELETE FROM public.document_metadata
WHERE object_key LIKE 'tour-packages/26574332-fc20-4db6-a134-c916c7d09062/%';

DELETE FROM public.tour_packages
WHERE id IN (SELECT id FROM _fpt_package_ids);

-- Kiem chung trong transaction: moi count phai bang 0.
SELECT
    (SELECT count(*) FROM public.tour_packages
      WHERE id = '26574332-fc20-4db6-a134-c916c7d09062'::uuid) AS remaining_packages,
    (SELECT count(*) FROM public.bookings
      WHERE tour_package_id = '26574332-fc20-4db6-a134-c916c7d09062'::uuid) AS remaining_bookings,
    (SELECT count(*) FROM public.operation_plans
      WHERE booking_id IN (SELECT id FROM _fpt_booking_ids)) AS remaining_operation_plans,
    (SELECT count(*) FROM public.tour_package_itinerary_item
      WHERE tour_package_id = '26574332-fc20-4db6-a134-c916c7d09062'::uuid) AS remaining_itinerary_items,
    (SELECT count(*) FROM public.tour_package_images
      WHERE tour_package_id = '26574332-fc20-4db6-a134-c916c7d09062'::uuid) AS remaining_package_images;

ROLLBACK;
