-- =============================================================================
-- Vá lịch trình booking ACCEPTED từ tour package, rồi xóa checkpoint op-plan
-- để seed lại khi mở workspace (seedCheckpointsIfEmpty).
--
-- Target:
--   booking  307b810c-a164-4161-870d-2557b657961b
--   version  d51ceb3e-a720-4460-b350-304a2385c4a2
--   plan     ef9a782f-4b43-4888-a088-d49e1e1c6a5b
--   package  b98edcd3-1000-4000-8000-00000000d001
--
-- Giờ tuyệt đối = planned_date (hoặc desired_tour_date) + time_of_day package,
-- timezone Asia/Ho_Chi_Minh → Instant ISO-8601 trong JSONB.
--
-- Chạy:
--   psql "$POSTGRES_URL_NATIVE" -v ON_ERROR_STOP=1 -f scripts/fix_opplan_itinerary_from_package.sql
-- Sau đó: mở lại Op-plan Workspace tab Lịch trình (API getDetail → backfill seed).
-- =============================================================================

BEGIN;

DO $$
DECLARE
  v_booking_id uuid := '307b810c-a164-4161-870d-2557b657961b';
  v_version_id uuid := 'd51ceb3e-a720-4460-b350-304a2385c4a2';
  v_plan_id    uuid := 'ef9a782f-4b43-4888-a088-d49e1e1c6a5b';
  v_package_id uuid := 'b98edcd3-1000-4000-8000-00000000d001';
  v_tour_date date;
  v_itinerary jsonb;
BEGIN
  SELECT COALESCE(op.planned_date, b.desired_tour_date)
    INTO v_tour_date
  FROM public.bookings b
  LEFT JOIN public.operation_plans op ON op.booking_id = b.id
  WHERE b.id = v_booking_id;

  IF v_tour_date IS NULL THEN
    RAISE EXCEPTION 'Không tìm thấy ngày tour cho booking %', v_booking_id;
  END IF;

  IF NOT EXISTS (
      SELECT 1 FROM public.booking_versions
      WHERE id = v_version_id AND booking_id = v_booking_id AND status = 'ACCEPTED'
  ) THEN
    RAISE EXCEPTION 'Booking version ACCEPTED % không tồn tại', v_version_id;
  END IF;

  -- Copy từ tour_package_itinerary_item → shape BookingItineraryItem JSONB
  SELECT COALESCE(jsonb_agg(item ORDER BY sort_order), '[]'::jsonb)
    INTO v_itinerary
  FROM (
    SELECT
      jsonb_build_object(
        'id', gen_random_uuid(),
        'kind', t.kind,
        'title', t.title,
        'description', t.description,
        'sortOrder', t.sort_order,
        'activityId', t.activity_id,
        'startDatetime',
          CASE
            WHEN t.time_of_day IS NULL THEN NULL
            ELSE to_char(
              ((v_tour_date + (GREATEST(t.day_no, 1) - 1) * INTERVAL '1 day')
                + t.time_of_day)
                AT TIME ZONE 'Asia/Ho_Chi_Minh',
              'YYYY-MM-DD"T"HH24:MI:SS"Z"'
            )
          END,
        'createdAt', NULL,
        'updatedAt', NULL,
        'bookingVersion', NULL
      ) AS item,
      t.sort_order
    FROM public.tour_package_itinerary_item t
    WHERE t.tour_package_id = v_package_id
    ORDER BY t.sort_order, t.day_no, t.time_of_day
  ) s;

  IF jsonb_array_length(v_itinerary) = 0 THEN
    RAISE EXCEPTION 'Package % không có itinerary item', v_package_id;
  END IF;

  -- NORMAL phải có activityId (cùng rule createProposal)
  IF EXISTS (
      SELECT 1
      FROM jsonb_array_elements(v_itinerary) e
      WHERE e->>'kind' = 'NORMAL' AND (e->>'activityId') IS NULL
  ) THEN
    RAISE EXCEPTION 'Có dòng NORMAL thiếu activityId trong package itinerary';
  END IF;

  UPDATE public.booking_versions
  SET itinerary = v_itinerary,
      updated_at = now()
  WHERE id = v_version_id;

  -- Seed xe nếu JSONB đang trống (number_of_vehicles=20 trên version này)
  UPDATE public.booking_versions bv
  SET vehicles = jsonb_build_array(
          jsonb_build_object(
            'vehicleType', COALESCE(NULLIF(bv.vehicle_type, ''), 'Xe 45 chỗ'),
            'quantity', GREATEST(COALESCE(bv.number_of_vehicles, 1), 1),
            'note', NULL,
            'sortOrder', 0
          )
        ),
      updated_at = now()
  WHERE bv.id = v_version_id
    AND (bv.vehicles IS NULL OR bv.vehicles = '[]'::jsonb);

  -- Xóa plan items neo checkpoint (FK) rồi checkpoint; boarding ATTENDANCE sẽ seed lại khi mở detail
  DELETE FROM public.operation_plan_items
  WHERE operation_plan_id = v_plan_id;

  DELETE FROM public.operation_checkpoint_events e
  USING public.operation_checkpoints c
  WHERE e.checkpoint_id = c.id
    AND c.operation_plan_id = v_plan_id;

  DELETE FROM public.operation_checkpoints
  WHERE operation_plan_id = v_plan_id;

  -- Xe: chỉ seed khi trống — nếu đã có xe thì giữ
  -- (operation_vehicles hiện 0 trên plan này)

  RAISE NOTICE 'Updated itinerary (% stops) for version %; cleared checkpoints on plan %; tour_date=%',
    jsonb_array_length(v_itinerary), v_version_id, v_plan_id, v_tour_date;
END $$;

COMMIT;

-- Kiểm tra nhanh
SELECT
  bv.id AS version_id,
  jsonb_array_length(bv.itinerary) AS itinerary_stops,
  bv.itinerary->0->>'kind' AS first_kind,
  bv.itinerary->0->>'title' AS first_title,
  bv.itinerary->1->>'title' AS second_title,
  bv.itinerary->1->>'activityId' AS second_activity,
  bv.itinerary->1->>'startDatetime' AS second_start,
  jsonb_array_length(bv.vehicles) AS vehicle_lines
FROM public.booking_versions bv
WHERE bv.id = 'd51ceb3e-a720-4460-b350-304a2385c4a2';

SELECT count(*) AS remaining_checkpoints
FROM public.operation_checkpoints
WHERE operation_plan_id = 'ef9a782f-4b43-4888-a088-d49e1e1c6a5b';
